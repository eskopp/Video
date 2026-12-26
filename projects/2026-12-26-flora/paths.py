from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DATA = ROOT / "build" / HERE.name / "data"
DOWNLOADS = ROOT / "shared" / "assets" / "downloads"
ASSETS = ROOT / "shared" / "assets"
MAPS = ASSETS / "naturalearth"
LOCAL = HERE / "local"
