import subprocess
import sys
import urllib.request

from paths import ROOT

TRACK = ROOT / "shared" / "assets" / "downloads" / "underwater.mp3"
SOURCE = "https://opengameart.org/sites/default/files/Cleyton%20RX%20-%20Underwater.mp3"

silent, target = sys.argv[1], sys.argv[2]
if not TRACK.exists():
    TRACK.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "video-render"})
    with urllib.request.urlopen(request) as response:
        TRACK.write_bytes(response.read())

probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0"]
length = float(subprocess.check_output([*probe, silent]))
sound = f"loudnorm=I=-28:TP=-3,afade=t=in:d=2,afade=t=out:st={length - 4}:d=4"
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-i", silent]
    + ["-stream_loop", "-1", "-ss", "20", "-i", str(TRACK)]
    + ["-map", "0:v", "-map", "1:a", "-af", sound, "-t", str(length)]
    + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", target],
    check=True,
)
