"""One solid cylinder under an orthographic camera, drawn with plain Manim shapes."""

import numpy as np
from manim import TAU, VGroup, VMobject, ManimColor, color_gradient, interpolate_color
from manim import DR, RIGHT

from style import BACKGROUND, SURFACE, TEXT

RADIUS, HEIGHT = 3.0, 3.5
# direction towards the light, seen from the viewer: right, up, towards us
LIGHT = np.array([-0.5, 0.45, 0.74])


def project(x, y, z, elevation, turn, centre):
    """elevation 0 looks from the side, pi/2 straight down onto the xy plane."""
    xr = np.cos(turn) * x - np.sin(turn) * y
    yr = np.sin(turn) * x + np.cos(turn) * y
    up = np.sin(elevation) * yr + np.cos(elevation) * z
    return np.column_stack([xr, up, np.zeros_like(xr)]) + centre


def depth(points, elevation, turn):
    """How far each direction or point reaches towards the viewer."""
    x, y, z = np.atleast_2d(points).T
    yr = np.sin(turn) * x + np.cos(turn) * y
    return -np.cos(elevation) * yr + np.sin(elevation) * z


def diffuse(normal, elevation, turn):
    right, up, _ = project(*np.atleast_2d(normal).T, elevation, turn, 0)[0]
    return float(np.dot([right, up, depth(normal, elevation, turn)[0]], LIGHT))


# halfway between lamp and viewer: where a curved body shines
HALF = (LIGHT + [0, 0, 1]) / np.linalg.norm(LIGHT + [0, 0, 1])


def lit(diffuse, gloss=0.0):
    body = interpolate_color(
        ManimColor(BACKGROUND), ManimColor(SURFACE), 0.1 + 0.9 * diffuse
    )
    return interpolate_color(body, ManimColor(TEXT), 0.4 * gloss)


def polygon(points, **style):
    shape = VMobject(**style)
    shape.set_points_as_corners([*points, points[0]])
    return shape


def cylinder(elevation, turn, centre, scale=1.0, opacity=1.0):
    """Side and top face; the gradient gives a smooth body without any mesh."""
    front = np.linspace(TAU / 2, TAU, 120) - turn
    around = np.linspace(0, TAU, 240)

    def ring(angles, z):
        x, y = scale * RADIUS * np.cos(angles), scale * RADIUS * np.sin(angles)
        return project(x, y, np.full_like(x, scale * z), elevation, turn, centre)

    across = np.linspace(-1, 1, 61)
    normals = np.column_stack(
        [
            across,
            -np.sqrt(1 - across**2) * np.sin(elevation),
            np.sqrt(1 - across**2) * np.cos(elevation),
        ]
    )
    side = polygon(
        [*ring(front, HEIGHT / 2), *ring(front, -HEIGHT / 2)[::-1]], stroke_width=0
    )
    # measured against its own peak, so the highlight shows from every elevation
    shine = np.clip(normals @ HALF / max(normals @ HALF), 0, 1) ** 18
    side.set_fill(
        [lit(max(0, n @ LIGHT), gloss) for n, gloss in zip(normals, shine)], opacity
    )
    side.set_sheen_direction(RIGHT)

    # seen from above the top face turns dark, so that the grid reads well on it
    flat = np.clip((elevation - 0.6) / (TAU / 4 - 0.6), 0, 1)
    face_light = max(0, np.array([0, np.cos(elevation), np.sin(elevation)]) @ LIGHT)
    top = polygon(ring(around, HEIGHT / 2), stroke_width=3)
    shades = [lit(min(1, face_light + 0.15)), lit(max(0, face_light - 0.25))]
    top.set_fill([interpolate_color(c, lit(0.05), flat) for c in shades], opacity)
    top.set_sheen_direction(DR)
    top.set_stroke(TEXT, opacity=0.55)
    foot = VMobject().set_points_as_corners(ring(front, -HEIGHT / 2))
    foot.set_stroke(TEXT, width=2, opacity=0.45 * opacity)
    edge = VMobject().set_points_as_corners(ring(front, HEIGHT / 2))
    edge.set_stroke(TEXT, width=5, opacity=0.8 * opacity * (1 - flat))
    return VGroup(side, top, foot, edge)
