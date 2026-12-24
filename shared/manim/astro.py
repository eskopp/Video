"""Reusable Manim parts: textured globes, stars, labels and shadow geometry."""

from functools import lru_cache
from pathlib import Path

import numpy as np
from manim import Dot, ImageMobject, Text, VGroup
from PIL import Image

DOWNLOADS = Path(__file__).resolve().parents[1] / "assets" / "downloads"
SKY = "#58a6e0"
AMBER = "#f2b447"
SHADOW = "#8c2f1b"
MUTED = "#8b93a1"


def label(text, size=28, color="#dfe3e8"):
    # Pango kerns badly at small sizes, so render large and scale down.
    return Text(text, font_size=48, color=color, line_spacing=0.6).scale(size / 48)


def stars(count=260, seed=7):
    random = np.random.default_rng(seed)
    return VGroup(
        *[
            Dot(
                [random.uniform(-7.1, 7.1), random.uniform(-4, 4), 0],
                radius=random.uniform(0.004, 0.018),
                fill_opacity=random.uniform(0.2, 0.7),
            )
            for _ in range(count)
        ]
    ).set_z_index(-10)


@lru_cache
def pixels(name, width):
    Image.MAX_IMAGE_PIXELS = None
    image = Image.open(DOWNLOADS / name)
    return np.asarray(image.resize((width, width // 2)), dtype=np.float32)


@lru_cache
def slopes(name, width):
    east, south = np.gradient(pixels(name, width))[::-1]
    return east, -south


def globe(texture, size=720, phase=0.0, longitude=0.0, relief=None, gain=1.0):
    """Orthographic view of a sphere lit at the given phase angle in radians."""
    axis = np.linspace(-1, 1, size, dtype=np.float32)
    x, y = np.meshgrid(axis, -axis)
    radius = np.hypot(x, y)
    z = np.sqrt(np.clip(1 - x**2 - y**2, 0, None))
    colors = pixels(texture, 2048)
    height, width = colors.shape[:2]
    lon = np.arctan2(x, z) + longitude
    lat = np.arcsin(np.clip(y, -1, 1))
    column = ((lon / (2 * np.pi) + 0.5) * width).astype(int) % width
    row = np.clip(((0.5 - lat / np.pi) * height).astype(int), 0, height - 1)
    normal_x, normal_y = x, y
    if relief:
        east, north = slopes(relief, 2048)
        normal_x = x - east[row, column] * 0.0002
        normal_y = y - north[row, column] * 0.0002
    incidence = np.clip(normal_x * np.sin(phase) + z * np.cos(phase), 0, None)
    # Lommel-Seeliger: a full moon has no darkened limb, unlike a matte ball.
    light = 2 * incidence / (incidence + z + 1e-6)
    # Keeps relief slopes on the night side dark.
    sunlit = np.clip((x * np.sin(phase) + z * np.cos(phase)) * 6 + 0.3, 0, 1)
    light = np.clip(light * sunlit, 0, 1.15)
    rgba = np.zeros((size, size, 4), dtype=np.uint8)
    rgba[..., :3] = np.clip(colors[row, column, :3] * (light * gain)[..., None], 0, 255)
    rgba[..., 3] = np.clip((1 - radius) * size / 2, 0, 1) * 255
    return rgba


def moon(radius, **options):
    options.setdefault("relief", "ldem_16_uint.tif")
    image = ImageMobject(globe("lroc_color_poles_4k.tif", **options))
    return image.scale_to_fit_height(2 * radius)


def earth(radius, **options):
    image = ImageMobject(globe("earth_december.jpg", **options))
    return image.scale_to_fit_height(2 * radius)


def tangent_lines(first, first_radius, second, second_radius, inner=False):
    """The two common tangents of circles on a horizontal axis, as point pairs."""
    gap = second[0] - first[0]
    cosine = (first_radius + (second_radius if inner else -second_radius)) / gap
    sine = np.sqrt(1 - cosine**2)
    for side in (1, -1):
        offset = np.array([cosine, side * sine, 0])
        yield (
            first + first_radius * offset,
            second + second_radius * offset * (-1 if inner else 1),
        )
