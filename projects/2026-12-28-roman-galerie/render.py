"""Render the gallery film or the Short: camera moves, captions, music."""

import math
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from manim import tempconfig
from PIL import Image

import cards
import timeline
from camera import frame, pyramid
from captions import caption

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BUILD = ROOT / "build" / HERE.name
FINAL = "--4k" in sys.argv
SHORT = "--short" in sys.argv
FPS = 30
LONG_SIDE = 3840 if FINAL else 1280
SCREEN = (LONG_SIDE, LONG_SIDE * 9 // 16)
if SHORT:
    SCREEN = SCREEN[::-1]
SEGMENTS = timeline.SHORT if SHORT else timeline.FILM
FADE = timeline.SHORT_FADE if SHORT else timeline.FILM_FADE
CARDS = cards.SHORT if SHORT else cards.FILM
TEXT_FADE = 0.8
NAMES = sorted({name for name, _, _ in SEGMENTS})
WORKERS = 6 if FINAL else 12


def starts():
    at = 0.0
    for _, seconds, _ in SEGMENTS:
        yield at
        at += seconds - FADE


def total():
    return sum(seconds for _, seconds, _ in SEGMENTS) - FADE * (len(SEGMENTS) - 1)


def placed(key, levels):
    """A camera key in source pixels."""
    rows, columns = levels[0].shape[:2]
    if key is timeline.FULL:
        aspect = SCREEN[0] / SCREEN[1]
        return columns / 2, rows / 2, max(columns, rows * aspect) * 1.02
    u, v, width = key
    return u * columns, v * rows, width * columns


def smooth(t):
    return t * t * t * (t * (6 * t - 15) + 10)


def view(keys, progress):
    """Glide from key to key; a little linear share keeps the camera moving."""
    leg = min(int(progress * (len(keys) - 1)), len(keys) - 2)
    t = progress * (len(keys) - 1) - leg
    t = 0.85 * smooth(t) + 0.15 * t
    (x0, y0, w0), (x1, y1, w1) = keys[leg], keys[leg + 1]
    width = w0 * math.exp(t * math.log(w1 / w0))
    # panning in step with the zoom keeps one point fixed, so it feels natural
    share = (width - w0) / (w1 - w0) if abs(w1 - w0) > 0.05 * w0 else t
    return x0 + (x1 - x0) * share, y0 + (y1 - y0) * share, width


def picture(time, images, keys):
    canvas = None
    for index, start in enumerate(starts()):
        name, seconds, _ = SEGMENTS[index]
        if not start <= time < start + seconds:
            continue
        x, y, width = view(keys[index], (time - start) / seconds)
        shot = frame(images[name], x, y, width, SCREEN)
        if canvas is None:
            canvas = shot
        else:
            canvas = Image.blend(canvas, shot, smooth(min((time - start) / FADE, 1)))
    return canvas or Image.new("RGB", SCREEN)


def lettered(canvas, time, layers):
    for (start, seconds, *_), layer in zip(CARDS, layers):
        # the first caption of the Short is there from the first frame on
        fade_in = 1 if start == 0 else (time - start) / TEXT_FADE
        strength = min(fade_in, (start + seconds - time) / TEXT_FADE, 1)
        if strength <= 0:
            continue
        faded = layer.copy()
        faded.putalpha(layer.getchannel("A").point(lambda a: int(a * strength)))
        canvas.paste(faded, (0, 0), faded)
    return canvas


def typeset():
    """Once and in one process: parallel LaTeX runs would trip over each other."""
    with tempconfig({"media_dir": str(BUILD / "media")}):
        for number, (_, _, first, second) in enumerate(CARDS):
            caption(first, second, SCREEN).save(card_file(number))


def card_file(number):
    return BUILD / f"card-{SCREEN[0]}x{SCREEN[1]}-{number:02d}.png"


def chunk(number, first, last):
    images = {
        n: pyramid(HERE / "local" / "bilder" / f"{n}.jpg", BUILD / "levels" / n)
        for n in NAMES
    }
    keys = [[placed(k, images[name]) for k in ks] for name, _, ks in SEGMENTS]
    layers = [Image.open(card_file(n)).convert("RGBA") for n in range(len(CARDS))]
    target = BUILD / f"chunk-{SCREEN[0]}x{SCREEN[1]}-{number:03d}.mp4"
    command = ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24"]
    command += ["-s", f"{SCREEN[0]}x{SCREEN[1]}", "-r", str(FPS), "-i", "-"]
    command += ["-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"]
    command += ["-c:v", "libx264", "-preset", "medium", "-crf", "17" if FINAL else "21"]
    command += [
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
    ]
    encoder = subprocess.Popen([*command, target], stdin=subprocess.PIPE)
    for i in range(first, last):
        time = i / FPS
        canvas = lettered(picture(time, images, keys), time, layers)
        # fade from and to black at the very ends
        fade_in = 1 if SHORT else time / 1.0
        strength = min(fade_in, (total() - time) / 2.0, 1)
        if strength < 1:
            canvas = canvas.point(lambda v: int(v * max(strength, 0)))
        encoder.stdin.write(canvas.tobytes())
    encoder.stdin.close()
    if encoder.wait():
        raise RuntimeError(f"encoding chunk {number} failed")
    return target


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    typeset()
    frames = round(total() * FPS)
    size = FPS * 10
    ranges = [
        (n, f, min(f + size, frames)) for n, f in enumerate(range(0, frames, size))
    ]
    with ProcessPoolExecutor(WORKERS) as pool:
        chunks = list(pool.map(chunk, *zip(*ranges)))
    listing = BUILD / "chunks.txt"
    listing.write_text("".join(f"file '{c}'\n" for c in chunks))
    name = HERE.name + ("-short" if SHORT else "") + ("-4k" if FINAL else "-vorschau")
    target = ROOT / "videos" / f"{name}.mp4"
    length = total()
    sound = f"afade=t=in:d=0.5,afade=t=out:st={length - 3.5}:d=3.5,loudnorm=I=-18:TP=-2:LRA=11"
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        listing,
    ]
    command += ["-i", HERE / "local" / "musik" / "aria.flac", "-af", sound]
    command += [
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
    ]
    command += ["-ar", "48000", "-t", str(length), "-movflags", "+faststart", target]
    subprocess.run(command, check=True)
    for part in chunks:
        part.unlink()
    print(target, round(length, 1), "s")


if __name__ == "__main__":
    main()
