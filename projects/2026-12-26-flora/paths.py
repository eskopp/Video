from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "build" / HERE.name / "data"
MAPS = ROOT / "shared" / "assets" / "downloads" / "naturalearth"
LOCAL = HERE / "local"
