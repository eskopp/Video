"""Check the repository layout, the dependencies and the tracked files."""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIRECTORIES = ["projects", "shared/blender", "shared/manim", "shared/assets", "scripts"]
PROJECT_FILES = ["README.md", "storyboard.md", "narration.md", "sources.md", "Makefile"]
PROJECT_DIRECTORIES = ["assets", "scenes"]
GENERATED = re.compile(r"(\.(mp4|mov|mkv|webm|avi|gif|blend\d|pyc|log|tmp)$|^build/)")
ABSOLUTE_PATH = re.compile(r"""["'=\s](/home/|/data/|/Users/|[A-Z]:\\)""")


def tracked_files():
    output = subprocess.run(
        ["git", "ls-files"], cwd=ROOT, capture_output=True, text=True, check=True
    )
    return output.stdout.splitlines()


def main():
    errors = [
        f"Programm fehlt: {tool}"
        for tool in ("blender", "manim", "latex", "dvisvgm", "ffmpeg", "git", "make")
        if not shutil.which(tool)
    ]
    errors += [
        f"Ordner fehlt: {name}" for name in DIRECTORIES if not (ROOT / name).is_dir()
    ]
    for project in sorted((ROOT / "projects").iterdir()):
        for name in PROJECT_FILES:
            if not (project / name).is_file():
                errors.append(f"{project.name}: {name} fehlt")
        for name in PROJECT_DIRECTORIES:
            if not (project / name).is_dir():
                errors.append(f"{project.name}: Ordner {name} fehlt")
    errors += [
        f"Lose Datei im Hauptverzeichnis: {path.name}"
        for pattern in ("*.py", "*.blend")
        for path in ROOT.glob(pattern)
    ]
    for name in tracked_files():
        if GENERATED.search(name):
            errors.append(f"Generierte Datei ist versioniert: {name}")
        path = ROOT / name
        if path.suffix in (".py", ".mk", ".json") or path.name == "Makefile":
            if path != Path(__file__).resolve() and ABSOLUTE_PATH.search(
                path.read_text()
            ):
                errors.append(f"Absoluter Pfad in {name}")
    print("\n".join(errors) or "Alles in Ordnung.")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
