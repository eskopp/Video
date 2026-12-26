import subprocess
import sys
import urllib.request

from paths import ASSETS

TRACK = ASSETS / "music" / "underwater.mp3"
SOURCE = "https://opengameart.org/sites/default/files/Cleyton%20RX%20-%20Underwater.mp3"

silent, target = sys.argv[1], sys.argv[2]
if not TRACK.exists():
    TRACK.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(SOURCE, headers={"User-Agent": "video-render"})
    with urllib.request.urlopen(request) as response:
        TRACK.write_bytes(response.read())

probe = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0"]
length = float(subprocess.check_output([*probe, silent]))
# the track is shorter than the long film; -ss with -stream_loop broke the
# timestamps at the restart, so the second round is cross-faded in instead
music = (
    "[1:a]atrim=start=20,asetpts=PTS-STARTPTS[first];"
    "[first][2:a]acrossfade=d=4,"
    f"loudnorm=I=-28:TP=-3,afade=t=in:d=2,afade=t=out:st={length - 4}:d=4[music]"
)
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-i", silent, "-i", str(TRACK), "-i", str(TRACK)]
    + ["-filter_complex", music]
    + ["-map", "0:v", "-map", "[music]", "-t", str(length)]
    + ["-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", target],
    check=True,
)
