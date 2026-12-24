"""Download the external resources listed in a project's downloads.json."""

import hashlib
import json
import sys
import urllib.request
from pathlib import Path

TARGET = Path(__file__).resolve().parents[1] / "shared" / "assets" / "downloads"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(manifest):
    TARGET.mkdir(parents=True, exist_ok=True)
    for name, entry in json.loads(Path(manifest).read_text()).items():
        path = TARGET / name
        if path.exists() and digest(path) == entry["sha256"]:
            continue
        print(f"Lade {name}")
        partial = path.with_suffix(".tmp")
        urllib.request.urlretrieve(entry["url"], partial)
        if digest(partial) != entry["sha256"]:
            sys.exit(f"Prüfsumme von {name} passt nicht, siehe {partial}")
        partial.replace(path)


if __name__ == "__main__":
    main(sys.argv[1])
