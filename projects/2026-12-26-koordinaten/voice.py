"""Own voice recordings: trim and level them, then lay them under the film."""

import json
import re
import subprocess
import sys
from pathlib import Path

RECORDINGS = Path(__file__).with_name("local") / "fuer-chatty"
LOUDNESS = -16.0
TRIM = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.15"


def ffmpeg(*args):
    done = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostdin", "-y", *args],
        check=True,
        capture_output=True,
        text=True,
    )
    return done.stderr


def prepare(folder):
    folder.mkdir(parents=True, exist_ok=True)
    for old in folder.glob("satz-*.wav"):
        old.unlink()
    for take in sorted(RECORDINGS.glob("satz-*.m4a")):
        clean = f"highpass=f=80,{TRIM},areverse,{TRIM},areverse"
        report = ffmpeg("-i", take, "-af", f"{clean},ebur128", "-f", "null", "-")
        level = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", report)[-1])
        gain = f"volume={LOUDNESS - level:.1f}dB,alimiter=limit=0.89:level=false"
        target = folder / f"{take.stem}.wav"
        ffmpeg("-i", take, "-af", f"{clean},{gain}", "-ac", "1", "-ar", "48000", target)


def mix(folder, video, target):
    starts = json.loads((folder / "starts.json").read_text())
    clips = [folder / f"satz-{n:02d}.wav" for n in range(1, len(starts) + 1)]
    missing = [clip.name for clip in clips if not clip.exists()]
    if missing:
        sys.exit(f"Aufnahmen fehlen: {', '.join(missing)}")
    delays = [
        f"[{n}]adelay={round(start * 1000)}[a{n}]"
        for n, start in enumerate(starts, start=1)
    ]
    labels = "".join(f"[a{n}]" for n in range(1, len(starts) + 1))
    graph = ";".join(delays) + f";{labels}amix=inputs={len(starts)}:normalize=0,loudnorm=I=-16:TP=-1.5,aresample=48000,apad[a]"
    inputs = [part for clip in clips for part in ("-i", clip)]
    ffmpeg(
        *["-i", video, *inputs, "-filter_complex", graph, "-map", "0:v", "-map", "[a]"],
        *["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", target],
    )


if __name__ == "__main__":
    command, *paths = sys.argv[1:]
    {"prepare": prepare, "mix": mix}[command](*map(Path, paths))
