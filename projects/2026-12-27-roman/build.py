"""Render every scene, put the NASA clips between them and add the subtitles."""

import json
import os
import re
import subprocess
import sys
from pathlib import Path

import voice

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FINAL = "--4k" in sys.argv
BUILD = ROOT / "build" / HERE.name / ("4k" if FINAL else "")
NASA = HERE / "local" / "nasa"
WIDTH, HEIGHT, FPS = (3840, 2160, 30) if FINAL else (854, 480, 15)
ENCODE = [
    "-c:v",
    "libx264",
    "-crf",
    "18" if FINAL else "22",
    "-pix_fmt",
    "yuv420p",
    "-r",
    str(FPS),
]
ENCODE += ["-c:a", "aac", "-ar", "48000", "-ac", "2"]
TV_RANGE = "scale=out_range=tv,format=yuv420p"
FADE = 0.4
SUFFIX = "4k" if FINAL else "vorschau"
SILENCE = ["-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo"]


def scaled(pixels):
    """Sizes are written for the 480 pixel preview."""
    return round(pixels * min(WIDTH, HEIGHT) / 480)


def note_text(content):
    place = f"x={scaled(12)}:y={scaled(12)}"
    return (
        f"drawtext=text='{content}':fontcolor=white@0.8:fontsize={scaled(16)}:{place}"
    )


def ffmpeg(*args, cwd=None):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, cwd=cwd)


def duration(video):
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration"]
    return float(subprocess.check_output([*probe, "-of", "csv=p=0", video]))


def drawn(scene, spin=False, file="film.py"):
    command = [sys.executable, "-m", "manim", "-ql", "--fps", str(FPS)]
    command += ["-r", f"{WIDTH},{HEIGHT}"]
    command += ["--disable_caching", "--media_dir", BUILD, "-o", scene]
    env = os.environ | {"LINES": str(BUILD)}
    subprocess.run([*command, file, scene], cwd=HERE, env=env, check=True)
    picture = next(BUILD.glob(f"videos/{Path(file).stem}/*/{scene}.mp4"))
    target = BUILD / f"part-{scene}.mp4"
    if spin:
        # the telescope on black fills the left half; lighten lays it on the drawing
        mix = (
            f"[1:v]scale={scaled(468)}:-2,fps={FPS},format=gbrp[t];"
            f"color=black:s={WIDTH}x{HEIGHT}:r={FPS},format=gbrp[c];"
            f"[c][t]overlay=-{scaled(16)}:(H-h)/2:shortest=1:format=gbrp[left];"
            "[0:v]format=gbrp[m];[m][left]blend=all_mode=lighten:shortest=1[v]"
        )
        inputs = ["-i", picture, "-stream_loop", "-1", "-i", NASA / "roman-360-4k.mp4"]
        ffmpeg(
            *[*inputs, *SILENCE, "-filter_complex", mix, "-map", "[v]", "-map", "2:a"],
            *["-t", str(duration(picture)), *ENCODE, target],
        )
    else:
        ffmpeg("-i", picture, *SILENCE, "-shortest", *ENCODE, target)
    return target, json.loads((BUILD / f"{scene}.json").read_text())


def blender(name, lines, note, *extra):
    frames = BUILD / f"{name}-frames"
    command = ["blender", "-b", "--python-exit-code", "1"]
    command += ["-P", HERE / f"{name}_blender.py", "--"]
    command += [*extra, HERE / "local" / "model" / "roman.glb", frames]
    size = {"WIDTH": str(WIDTH), "HEIGHT": str(HEIGHT), "FPS": str(FPS)}
    # a 4K shot takes hours: keep finished frames when the build is run again
    done = frames / "done"
    if not (FINAL and done.exists()):
        subprocess.run(
            command, check=True, stdout=subprocess.DEVNULL, env=os.environ | size
        )
        done.touch()
    target = BUILD / f"part-{name}.mp4"
    text = note_text(note)
    if (frames / "counter.srt").exists():
        style = (
            "Alignment=7,FontSize=16,MarginV=24,MarginR=12,"
            "BorderStyle=3,OutlineColour=&H50000000"
        )
        text += f",subtitles={frames / 'counter.srt'}:force_style='{style}'"
    ffmpeg(
        *["-framerate", str(FPS), "-i", frames / "%04d.png", *SILENCE, "-vf", text],
        *["-shortest", *ENCODE, target],
    )
    return target, lines


def picture(name, image, crop, zoom, focus, lines, title=None):
    """A slow zoom into one of the first images; focus is where it ends up."""
    short = WIDTH < HEIGHT
    cues = [(voice.start_of(n, lines, short), n) for n in lines]
    seconds = cues[-1][0] + voice.seconds(lines[-1], short) + 0.6
    frames = round(seconds * FPS)
    oversample = 2.6 if FINAL else 4
    step = f"on/{frames - 1}"
    move = (
        f"crop={crop},scale={round(oversample * WIDTH)}:{round(oversample * HEIGHT)},"
        f"zoompan=z='{zoom[0]}*pow({zoom[1] / zoom[0]},{step})'"
        f":x='(0.5+{focus[0] - 0.5}*{step})*iw-iw/zoom/2'"
        f":y='(0.5+{focus[1] - 0.5}*{step})*ih-ih/zoom/2'"
        f":d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
    )
    credit = note_text("Bild\\: NASA, STScI, Caltech/IPAC")
    inputs = ["-i", NASA.parent / "bilder" / image, *SILENCE]
    graph = f"[0:v]{move},{credit},format=gbrp,{TV_RANGE}[v]"
    if title:
        inputs += ["-i", title]
        graph = (
            f"[0:v]{move},colorchannelmixer=rr=0.7:gg=0.7:bb=0.7,{credit},"
            f"format=gbrp[p];[2:v]format=gbrp[t];[p][t]blend=all_mode=screen,{TV_RANGE}[v]"
        )
    target = BUILD / f"part-{name}.mp4"
    ffmpeg(
        *[*inputs, "-filter_complex", graph, "-map", "[v]", "-map", "1:a"],
        *["-t", str(seconds), *ENCODE, target],
    )
    return target, cues


def clip(name, source, start, length, lines, sound=False):
    target = BUILD / f"part-{name}.mp4"
    picture = (
        f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
        f"crop={WIDTH}:{HEIGHT},fps={FPS}," + note_text("Quelle\\: NASA")
    )
    audio = [] if sound else SILENCE
    ffmpeg(
        *["-ss", str(start), "-t", str(length), "-i", source, *audio, "-vf", picture],
        *["-map", "0:v", "-map", "0:a" if sound else "1:a", "-t", str(length)],
        *[*ENCODE, target],
    )
    return target, lines


def stamp(seconds):
    millis = round(seconds * 1000)
    minutes, millis = divmod(millis, 60_000)
    return f"00:{minutes:02d}:{millis // 1000:02d},{millis % 1000:03d}"


def subtitles(parts):
    """One cue per half sentence, sharing its time by word count."""
    cues, offset = [], 0.0
    for video, lines in parts:
        for start, end, line in lines:
            pieces = re.split(r"(?<=(?<!\d)[.?!:,]) (?=(?:\S+ ){3})", line)
            at = offset + start
            for piece in pieces:
                share = (end - start) * len(piece.split()) / len(line.split())
                cues.append((at, at + share, piece))
                at += share
        offset += duration(video)
    return "\n".join(
        f"{n}\n{stamp(a)} --> {stamp(b)}\n{text}\n"
        for n, (a, b, text) in enumerate(cues, start=1)
    )


def voiced(video, cues):
    """Put the recordings on a part; a part that is too short keeps its last frame."""
    short = WIDTH < HEIGHT
    placed, free = [], 0.0
    for wanted, number in cues:
        start = max(wanted, free)
        end = start + voice.seconds(number, short)
        placed.append((start, end, number))
        free = end + 0.3
    if not placed:
        return video, []
    hold = max(free - duration(video), 0)
    inputs = ["-i", video]
    graph = [f"[0:v]tpad=stop_mode=clone:stop_duration={hold:.3f}[p]"]
    graph.append("[0:a]volume=0.25[a0]")
    for index, (start, _, number) in enumerate(placed, start=1):
        inputs += ["-i", voice.processed(number, short, BUILD / "voice")]
        graph.append(f"[{index}:a]adelay={round(start * 1000)}:all=1[a{index}]")
    mixed = "".join(f"[a{index}]" for index in range(len(placed) + 1))
    graph.append(f"{mixed}amix=inputs={len(placed) + 1}:normalize=0[a]")
    target = video.with_name(f"voice-{video.name}")
    ffmpeg(
        *[*inputs, "-filter_complex", ";".join(graph), "-map", "[p]", "-map", "[a]"],
        *["-t", f"{duration(video) + hold:.3f}", *ENCODE, target],
    )
    return target, [(start, end, voice.text(n, short)) for start, end, n in placed]


def faded(video):
    """Dip to black at both ends, the length stays as it was."""
    target = video.with_name(f"faded-{video.name}")
    out = duration(video) - FADE
    picture = f"{TV_RANGE},setsar=1,fade=t=in:d={FADE},fade=t=out:st={out:.3f}:d={FADE}"
    sound = f"afade=t=in:d={FADE},afade=t=out:st={out:.3f}:d={FADE}"
    ffmpeg("-i", video, "-vf", picture, "-af", sound, *ENCODE, target)
    return target


def join(parts):
    listing = BUILD / "parts.txt"
    listing.write_text("".join(f"file '{faded(video)}'\n" for video, _ in parts))
    joined = BUILD / "joined.mp4"
    ffmpeg("-f", "concat", "-safe", "0", "-i", listing, "-c", "copy", joined)
    (BUILD / "text.srt").write_text(subtitles(parts))
    return joined


def short():
    global WIDTH, HEIGHT, BUILD
    WIDTH, HEIGHT = (2160, 3840) if FINAL else (480, 854)
    BUILD = BUILD / "short"
    BUILD.mkdir(parents=True, exist_ok=True)
    parts = [
        picture(
            "anfang",
            "STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg",
            "967:1717:2266:1413",
            (1.0, 1.3),
            (0.5, 0.45),
            [1],
            title=drawn("ShortTitle", file="short.py")[0],
        ),
        clip(
            "start",
            HERE / "clips" / "roman-start.mp4",
            12,
            6,
            [(0.3, 2)],
            sound=True,
        ),
        drawn("ShortField", file="short.py"),
        picture(
            "zentrum",
            "gc-12.jpeg",
            "5568:9900:2813:1086",
            (1.0, 5.0),
            (0.45, 0.55),
            [5],
        ),
        picture(
            "schluss",
            "STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg",
            "2099:3731:1500:0",
            (2.5, 1.0),
            (0.5, 0.5),
            [6],
        ),
    ]
    parts = [voiced(*part) for part in parts]
    joined = join(parts)
    target = ROOT / "videos" / f"{HERE.name}-short-{SUFFIX}.mp4"
    style = "FontSize=10,MarginV=75,MarginL=20,MarginR=20"
    ffmpeg(
        *["-i", joined, "-vf", f"subtitles=text.srt:force_style='{style}'"],
        *[
            "-c:v",
            "libx264",
            "-crf",
            "19" if FINAL else "24",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "copy",
        ],
        *["-movflags", "+faststart", target],
        cwd=BUILD,
    )
    print(target, round(duration(target)), "s")


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    clips = HERE / "clips"
    parts = [
        picture(
            "anfang",
            "STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg",
            "3053:1717:1153:1413",
            (1.0, 1.35),
            (0.55, 0.45),
            [1, 2, 3],
            title=drawn("Title")[0],
        ),
        clip(
            "start",
            clips / "roman-start.mp4",
            4,
            18,
            [(0.5, 4), (9, 5)],
            sound=True,
        ),
        clip(
            "trennung",
            clips / "roman-trennung.mp4",
            0,
            9,
            [(0.5, 6)],
        ),
        drawn("Namesake"),
        clip(
            "zusammenbau",
            NASA / "roman-zusammenbau-4k.mp4",
            2,
            27,
            [(0.5, 9), (6.5, 10), (14.5, 11)],
        ),
        drawn("FieldOfView", spin=True),
        blender(
            "flight",
            [(0.5, 17), (4.5, 18), (9, 19), (13.5, 20)],
            "künstlerische Darstellung · nicht maßstäblich · Modell und Erdkarte\\: NASA",
            HERE / "local" / "textures" / "earth.jpg",
        ),
        blender(
            "l2",
            [(0.5, 21)],
            "nicht maßstäblich · Modell\\: NASA",
        ),
        drawn("Orbit"),
        drawn("Dither"),
        picture(
            "zentrum",
            "gc-12.jpeg",
            "9900:5568:893:5277",
            (1.0, 6.0),
            (0.4, 0.5),
            [29, 30, 31],
        ),
        drawn("Microlensing"),
        drawn("Supernova"),
        drawn("WeakLensing"),
        picture(
            "schluss",
            "STScI-01M9127D0NP9VQR3GVYXKY7AYM.jpg",
            "5300:2981:350:375",
            (4.0, 1.0),
            (0.5, 0.5),
            [39, 40, 41, 42],
            title=drawn("End")[0],
        ),
        drawn("Facts"),
        drawn("Sources"),
    ]
    parts = [voiced(*part) for part in parts]
    joined = join(parts)
    target = ROOT / "videos" / f"{HERE.name}-{SUFFIX}.mp4"
    # a subtitle track that the player can switch on, the picture stays clean
    ffmpeg(
        *["-i", joined, "-i", BUILD / "text.srt", "-vf", f"setsar=1,{TV_RANGE}"],
        *[
            "-c:v",
            "libx264",
            "-crf",
            "19" if FINAL else "23",
            "-c:a",
            "copy",
            "-c:s",
            "mov_text",
        ],
        *["-metadata:s:s:0", "language=deu", "-disposition:s:0", "0"],
        *["-movflags", "+faststart", target],
    )
    print(target, round(duration(target)), "s")


if __name__ == "__main__":
    short() if "--short" in sys.argv else main()
