"""The spoken sentences: their text, recordings and lengths."""

import re
import subprocess
from functools import cache
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIRST, PAUSE = 0.5, 0.5
SOUND = (
    "highpass=f=80,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1:g=4,"
    "highshelf=f=8000:g=3,acompressor=threshold=-24dB:ratio=2.5:attack=10:release=150"
)
LOUDNESS = -16


def text(number, short=False):
    sheet = HERE / ("sprechtext_short.md" if short else "sprechtext.md")
    found = re.findall(r"(?m)^(\d+)\. (.*)$", sheet.read_text())
    return {int(n): sentence for n, sentence in found}[number]


def recording(number, short=False):
    name = f"short-{number:02d}" if short else f"satz-{number:02d}"
    return HERE / "local" / "saetze" / f"{name}.wav"


@cache
def seconds(number, short=False):
    probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration"]
    path = recording(number, short)
    return float(subprocess.check_output([*probe, "-of", "csv=p=0", path]))


def start_of(number, numbers, short=False):
    """When a sentence begins if `numbers` are spoken one after another."""
    before = numbers[: numbers.index(number)]
    return FIRST + sum(seconds(n, short) + PAUSE for n in before)


def processed(number, short, folder):
    """The recording with more clarity and the same loudness for every sentence."""
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / recording(number, short).name
    measure = ["ffmpeg", "-hide_banner", "-i", recording(number, short)]
    measure += ["-af", f"{SOUND},ebur128", "-f", "null", "-"]
    report = subprocess.run(measure, capture_output=True, text=True, check=True).stderr
    loudness = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])
    gain = f"volume={LOUDNESS - loudness:.1f}dB,alimiter=limit=0.84:level=false"
    command = ["ffmpeg", "-v", "error", "-y", "-i", recording(number, short)]
    command += ["-af", f"{SOUND},{gain}", "-ar", "48000", "-ac", "2", target]
    subprocess.run(command, check=True)
    return target
