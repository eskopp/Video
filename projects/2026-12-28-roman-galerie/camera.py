"""Smooth camera over images far larger than the screen."""

import subprocess
from pathlib import Path

import numpy as np
from PIL import Image

HEADER = 64  # bytes before the raw pixels in a vips .v file


def pyramid(source, folder):
    """Halve an image until it is screen sized; the levels are memory mapped."""
    folder.mkdir(parents=True, exist_ok=True)
    levels = [folder / "1.v"]
    if not levels[0].exists():
        vips("copy", source, levels[0])
    while min(size(levels[-1])) > 2000:
        smaller = folder / f"{2 ** len(levels)}.v"
        if not smaller.exists():
            vips("shrink", levels[-1], smaller, "2", "2")
        levels.append(smaller)
    return [mapped(level) for level in levels]


def vips(*args):
    """Write to a temporary name so that an interrupted run is not reused."""
    operation, source, target, *rest = args
    partial = target.with_name(f"partial-{target.name}")
    subprocess.run(["vips", operation, source, partial, *rest], check=True)
    partial.rename(target)


def size(image):
    def field(name):
        return int(subprocess.check_output(["vipsheader", "-f", name, image]))

    return field("width"), field("height")


def mapped(level):
    width, height = size(level)
    bands = (Path(level).stat().st_size - HEADER) // (width * height)
    pixels = np.memmap(level, np.uint8, "r", HEADER, (height, width, bands))
    return pixels[:, :, :3]


def frame(levels, centre_x, centre_y, width, screen):
    """The view `width` source pixels wide around a centre; outside is black."""
    out_w, out_h = screen
    level = 0
    while level + 1 < len(levels) and width / 2 ** (level + 1) >= out_w:
        level += 1
    pixels, factor = levels[level], 2**level
    view_w = width / factor
    view_h = view_w * out_h / out_w
    left = centre_x / factor - view_w / 2
    top = centre_y / factor - view_h / 2
    rows, columns = pixels.shape[:2]
    x0, y0 = max(int(left) - 4, 0), max(int(top) - 4, 0)
    x1 = min(int(left + view_w) + 5, columns)
    y1 = min(int(top + view_h) + 5, rows)
    zoom = out_w / view_w
    inside_left = max(left, 0)
    inside_top = max(top, 0)
    inside_right = min(left + view_w, columns)
    inside_bottom = min(top + view_h, rows)
    target = (
        round((inside_left - left) * zoom),
        round((inside_top - top) * zoom),
        round((inside_right - left) * zoom),
        round((inside_bottom - top) * zoom),
    )
    part = Image.fromarray(np.ascontiguousarray(pixels[y0:y1, x0:x1])).resize(
        (target[2] - target[0], target[3] - target[1]),
        Image.Resampling.LANCZOS,
        box=(inside_left - x0, inside_top - y0, inside_right - x0, inside_bottom - y0),
    )
    canvas = Image.new("RGB", screen)
    canvas.paste(part, target[:2])
    return canvas
