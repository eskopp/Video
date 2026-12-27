"""Own voice recordings: clean them, render the film to their length, mix them in."""

import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
RATE = 48000
LOUDNESS = -18.0
PEAK = -1.5
MAX_LIMITING = 3.0
MAX_STILL = 1.2


def ffmpeg(*args):
    done = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-y", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stderr


def speech_bounds(take):
    """Start and end in seconds, without the clicks of starting and stopping."""
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", take, "-af", "highpass=f=100"]
        + ["-ac", "1", "-ar", str(RATE), "-f", "f32le", "-"],
        check=True,
        capture_output=True,
    ).stdout
    sound = np.frombuffer(raw, np.float32)
    blocks = sound[: len(sound) // 480 * 480].reshape(-1, 480)
    loud = np.sqrt((blocks**2).mean(axis=1)) > 10 ** (-42 / 20)
    edges = np.flatnonzero(np.diff(np.r_[0, loud.astype(int), 0]))
    runs = []
    for start, end in edges.reshape(-1, 2):
        if runs and start - runs[-1][1] < 25:
            runs[-1][1] = end
        else:
            runs.append([start, end])
    speech = [(start, end) for start, end in runs if end - start >= 15]
    return max(speech[0][0] / 100 - 0.15, 0), speech[-1][1] / 100 + 0.25


def prepare(recordings, folder):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("satz-*.wav"):
        old.unlink()
    for take in sorted(recordings.glob("satz-*.m4a")):
        start, end = speech_bounds(take)
        clean = (
            f"atrim={start:.2f}:{end:.2f},asetpts=PTS-STARTPTS,"
            "highpass=f=80,afftdn=nr=10:nf=-55,"
            "afade=d=0.05,areverse,afade=d=0.1,areverse"
        )
        report = ffmpeg(
            "-i", take, "-af", f"{clean},ebur128=peak=sample", "-f", "null", "-"
        )
        level = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])
        peak = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", report)[-1])
        gain = min(LOUDNESS - level, PEAK - peak + MAX_LIMITING)
        limit = f"alimiter=limit={10 ** (PEAK / 20):.3f}:level=false"
        ffmpeg(
            *["-i", take, "-af", f"{clean},volume={gain:.1f}dB,{limit}"],
            *["-ac", "1", "-ar", str(RATE), folder / f"{take.stem}.wav"],
        )


def duration(video):
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration"]
    return float(subprocess.check_output([*probe, "-of", "csv=p=0", video]))


def render(folder, quality):
    """All chapters at once, then joined; a single process takes hours in 4K."""
    narration = (HERE / "narration.md").read_text()
    counts = [part.count("\n**") for part in re.split(r"\n## ", narration)[1:]]

    def chapter(number):
        media = folder / f"kapitel{number}"
        env = os.environ | {
            "VOICE": str(folder),
            "CHAPTER": str(number),
            "SENTENCE_OFFSET": str(sum(counts[: number - 1])),
        }
        command = [sys.executable, "-m", "manim", f"-q{quality}", "--disable_caching"]
        command += ["--media_dir", media, "-o", "film", "film.py", "Film"]
        with open(folder / f"kapitel{number}.log", "w") as log:
            subprocess.run(
                command, cwd=HERE, env=env, check=True, stdout=log, stderr=log
            )
        return next(
            media.glob(f"videos/film/*{dict(k=60, m=30, l=15)[quality]}/film.mp4")
        )

    with ThreadPoolExecutor(len(counts)) as pool:
        videos = list(pool.map(chapter, range(1, len(counts) + 1)))

    starts, offset = [], 0.0
    for number, video in enumerate(videos, start=1):
        local = json.loads((folder / f"starts{number}.json").read_text())
        starts += [offset + start for start in local]
        offset += duration(video)
    (folder / "starts.json").write_text(json.dumps(starts))
    (folder / "chapters.txt").write_text("".join(f"file '{v}'\n" for v in videos))
    ffmpeg(
        *["-f", "concat", "-safe", "0", "-i", folder / "chapters.txt"],
        *["-c", "copy", folder / "film.mp4"],
    )


def dead_air(video, speech):
    """Stretches with a still picture and no voice, beyond MAX_STILL seconds."""
    report = ffmpeg("-i", video, "-vf", "freezedetect=n=-60dB:d=0.5", "-f", "null", "-")
    frozen = zip(
        re.findall(r"freeze_start: ([\d.]+)", report),
        re.findall(r"freeze_end: ([\d.]+)", report),
    )
    cuts = []
    for begin, end in frozen:
        silent_from = float(begin)
        for start, stop in speech:
            if stop <= silent_from or start >= float(end):
                continue
            if start - silent_from > MAX_STILL:
                cuts.append((silent_from + MAX_STILL, start))
            silent_from = stop
        # the still end card after the last sentence stays
        if silent_from < speech[-1][1] and float(end) - silent_from > MAX_STILL:
            cuts.append((silent_from + MAX_STILL, float(end)))
    return cuts


def mix(folder, video, target):
    starts = json.loads((folder / "starts.json").read_text())
    clips = [folder / f"satz-{n:02d}.wav" for n in range(1, len(starts) + 1)]
    missing = [clip.name for clip in clips if not clip.exists()]
    if missing:
        sys.exit(f"Aufnahmen fehlen: {', '.join(missing)}")
    speech = [(start, start + duration(clip)) for start, clip in zip(starts, clips)]
    cuts = dead_air(video, speech)
    picture = ["-map", "0:v", "-c:v", "copy"]
    if cuts:
        removed = "+".join(f"between(t,{a:.3f},{b - 0.001:.3f})" for a, b in cuts)
        picture = [
            "-map",
            "0:v",
            "-vf",
            f"select='not({removed})',setpts=N/FRAME_RATE/TB",
        ]
        picture += ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p"]
        starts = [s - sum(b - a for a, b in cuts if b <= s) for s in starts]
    delays = [
        f"[{n}]adelay={round(start * 1000)}[a{n}]"
        for n, start in enumerate(starts, start=1)
    ]
    labels = "".join(f"[a{n}]" for n in range(1, len(starts) + 1))
    graph = ";".join(delays) + f";{labels}amix=inputs={len(starts)}:normalize=0,apad[a]"
    inputs = [part for clip in clips for part in ("-i", clip)]
    target.parent.mkdir(parents=True, exist_ok=True)
    print(f"{len(cuts)} Pausen gekürzt, {sum(b - a for a, b in cuts):.1f} s")
    ffmpeg(
        *["-i", video, *inputs, "-filter_complex", graph, *picture, "-map", "[a]"],
        *[
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-movflags",
            "+faststart",
            "-shortest",
            target,
        ],
    )


if __name__ == "__main__":
    command, *args = sys.argv[1:]
    if command == "render":
        render(Path(args[0]).resolve(), args[1])
    else:
        {"prepare": prepare, "mix": mix}[command](*[Path(a).resolve() for a in args])
