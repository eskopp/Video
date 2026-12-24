"""Render a project's film: blender -b -P render.py -- --project NAME --mode MODE"""

import argparse
import importlib.util
import math
import subprocess
import sys
from pathlib import Path

import bpy

ROOT = Path(__file__).resolve().parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "shared" / "blender"))

MODES = {
    "preview": {"size": (640, 360), "fps": 8, "samples": 4},
    "final": {"size": (1920, 1080), "fps": 24, "samples": 16},
}
FADE_SECONDS = 0.8


def load_film(project):
    path = ROOT / "projects" / project / "scenes" / "film.py"
    spec = importlib.util.spec_from_file_location("film", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def configure(scene, mode):
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = mode["size"]
    scene.eevee.taa_render_samples = mode["samples"]
    scene.view_settings.view_transform = "Standard"
    scene.render.image_settings.file_format = "PNG"


def newest_source(project):
    sources = list((ROOT / "shared" / "blender").glob("*.py"))
    sources.append(ROOT / "projects" / project / "scenes" / "film.py")
    return max(path.stat().st_mtime for path in sources)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True)
    parser.add_argument("--mode", choices=MODES, required=True)
    parser.add_argument("--stills", action="store_true", help="one frame per shot")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :])

    mode = MODES[args.mode]
    build = ROOT / "build" / args.project
    frames = build / ("stills" if args.stills else f"{args.mode}-frames")
    frames.mkdir(parents=True, exist_ok=True)
    changed = newest_source(args.project)

    number = 0
    for build_shot, seconds in load_film(args.project).SHOTS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        configure(scene, mode)
        update = build_shot(scene)
        count = round(seconds * mode["fps"])
        wanted = [count * 2 // 3] if args.stills else range(count)
        for index in wanted:
            path = frames / f"{number + index:05d}.png"
            # Frames newer than the sources are kept, so a render can be resumed.
            if path.exists() and path.stat().st_mtime > changed:
                continue
            time = index / mode["fps"]
            update(time / seconds)
            fade = min(1.0, time / FADE_SECONDS, (seconds - time) / FADE_SECONDS)
            scene.view_settings.exposure = math.log2(max(fade, 0.001))
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
        number += count

    if args.stills:
        return
    if args.mode == "final":
        video = ROOT / "videos" / f"{args.project}.mp4"
        video.parent.mkdir(exist_ok=True)
    else:
        video = build / "preview.mp4"
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error"]
        + ["-framerate", str(mode["fps"]), "-i", str(frames / "%05d.png")]
        + ["-frames:v", str(number), "-c:v", "libx264", "-crf", "18"]
        + ["-pix_fmt", "yuv420p", "-movflags", "+faststart", str(video)],
        check=True,
    )
    print(f"Fertig: {video.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
