"""Shared building blocks: formulas, the plane, the camera and the narration."""

import json
import os
import re
import wave
from contextlib import contextmanager
from functools import lru_cache
from pathlib import Path

import numpy as np
from manim import *

from cylinder import HEIGHT, RADIUS, cylinder, project, depth, diffuse
from style import *
from transforms import polar_to_cartesian

UNIT = RADIUS / 4
# the cylinder in the units of the film: radius 4, height about 4.7
R, H = 4.0, HEIGHT / UNIT
CENTRE = np.array([-2.9, 0.0, 0.0])
RIGHT_X = 3.9
POINT = (2.4, 1.8, 1.5)
WORDS_PER_SECOND = 2.55
PACE = 0.85

COLOURS = {
    "x": COORD_X,
    "y": COORD_Y,
    "z": COORD_Z,
    r"\rho": RHO,
    r"\varphi": PHI,
    r"\theta": THETA,
}


@lru_cache(maxsize=None)
def glyphs(parts, size):
    formula = MathTex(*parts, font_size=size, color=TEXT)
    for part, piece in zip(parts, formula):
        base = part.split("^")[0].split("_")[0].strip()
        if base in COLOURS:
            piece.set_color(COLOURS[base])
    return formula


def eq(*parts, size=44):
    """A formula whose parts keep the colour of their coordinate."""
    return glyphs(parts, size).copy()


def words(content, size=34, color=TEXT):
    return Tex(content, font_size=size, color=color)


def german(value, digits=1):
    text = f"{value:.{digits}f}".replace(".", "{,}")
    return "0{,}0" if text in ("-0{,}0",) else text


def column(*rows, top=2.6, buff=0.45):
    group = VGroup(*rows).arrange(DOWN, buff=buff)
    if group.width > 5.8:
        group.scale_to_fit_width(5.8)
    return group.move_to([RIGHT_X, 0, 0]).align_to([0, top, 0], UP)


def at(x, y):
    return CENTRE + np.array([x, y, 0]) * UNIT


def path(points, color=TEXT, width=4, opacity=1.0):
    line = VMobject(stroke_color=color, stroke_width=width, stroke_opacity=opacity)
    return line.set_points_as_corners(list(points))


def plane_line(points, color, width=2, opacity=0.45):
    return path([at(*p) for p in points], color, width, opacity)


def curled(x, amount):
    """The line at x, bent step by step (amount 0 to 1) into the circle of radius |x|."""
    rho = abs(x)
    half = (1 - amount) * np.sqrt(16 - rho**2) + amount * PI * rho
    along = np.linspace(-half, half, 160)
    bend = max(amount, 1e-4) / rho
    points = np.column_stack(
        [rho - (1 - np.cos(bend * along)) / bend, np.sin(bend * along) / bend]
    )
    return points * [np.sign(x), 1]


def uprights(amount):
    """Vertical lines on both sides; each pair closes into one circle."""
    color = interpolate_color(ManimColor(COORD_X), ManimColor(RHO), amount)
    xs = (-3, -2, -1, 1, 2, 3, 3.98)
    return VGroup(*[plane_line(curled(x, amount), color) for x in xs])


def levels():
    halves = [(k, np.sqrt(16 - k**2)) for k in range(-3, 4)]
    return VGroup(*[plane_line([(-h, k), (h, k)], COORD_X) for k, h in halves])


def square_grid(start=0.0):
    """The cartesian grid, leaving out everything at angles below start."""
    lines = VGroup()
    along = np.linspace(-4.4, 4.4, 353)
    for k in range(-4, 5):
        fixed = np.full_like(along, k)
        for points, color in (((fixed, along), COORD_X), ((along, fixed), COORD_Y)):
            x, y = points
            keep = np.arctan2(y, x) % TAU >= start
            piece = []
            for px, py, kept in zip(x, y, keep):
                if kept:
                    piece.append((px, py))
                    continue
                if len(piece) > 1:
                    lines.add(plane_line(piece, color))
                piece = []
            if len(piece) > 1:
                lines.add(plane_line(piece, color))
    return lines


def rays(amount):
    """Fan out from the positive x axis, the way the angle phi grows."""
    ends = [polar_to_cartesian(4, amount * j * TAU / 12) for j in range(1, 12)]
    return VGroup(*[plane_line([(0, 0), end], PHI) for end in ends])


def sweep_arm(angle):
    tip = polar_to_cartesian(4.4, angle)
    marks = [
        Dot(at(*polar_to_cartesian(k, angle)), 0.07, color=RHO) for k in range(1, 5)
    ]
    return VGroup(path([at(0, 0), at(*tip)], PHI, 5), *marks)


def sweep_circles(angle):
    angles = np.linspace(0, angle, 200)
    return VGroup(
        *[
            plane_line([polar_to_cartesian(k, a) for a in angles], RHO, 3, 0.7)
            for k in range(1, 5)
        ]
    )


def sweep_spokes(angle):
    return VGroup(
        *[
            plane_line([(0, 0), polar_to_cartesian(4, j * TAU / 12)], PHI)
            for j in range(12)
            if j * TAU / 12 <= angle
        ]
    )


def disk():
    return cylinder(PI / 2, 0, CENTRE)


def plane_axes():
    axes = VGroup(
        Arrow(at(-4.6, 0), at(4.8, 0), buff=0, stroke_width=4, color=COORD_X),
        Arrow(at(0, -4.6), at(0, 4.8), buff=0, stroke_width=4, color=COORD_Y),
    )
    names = VGroup(
        eq("x").next_to(axes[0], RIGHT, buff=0.12),
        eq("y").next_to(axes[1], RIGHT, buff=0.1).align_to(axes[1], UP),
    )
    return VGroup(axes, names)


def dot_at(x, y, name="P", color=TEXT):
    away = np.array([x, y, 0])
    away = away / np.linalg.norm(away) if np.linalg.norm(away) > 0.1 else UR * 0.7
    label = eq(name, size=42).move_to(at(x, y) + 0.4 * away)
    return VGroup(Dot(at(x, y), radius=0.11, color=color), label)


def legs(x, y):
    """Projections onto both axes."""
    return VGroup(
        DashedLine(at(x, y), at(x, 0), color=TEXT, stroke_width=2),
        DashedLine(at(x, y), at(0, y), color=TEXT, stroke_width=2),
        path([at(0, 0), at(x, 0)], COORD_X, 9),
        path([at(0, 0), at(0, y)], COORD_Y, 9),
    )


def radius_arrow(rho, phi):
    x, y = polar_to_cartesian(rho, phi)
    side = np.array([-np.sin(phi), np.cos(phi), 0])
    label = eq(r"\rho", size=50).move_to(at(x / 2, y / 2) + 0.32 * side)
    return VGroup(path([at(0, 0), at(x, y)], RHO, 8), label.set_opacity(min(1, rho)))


def angle_arc(phi, radius=0.75):
    arc = Arc(radius=radius, angle=phi, arc_center=at(0, 0), color=PHI)
    middle = np.array([np.cos(phi / 2), np.sin(phi / 2), 0])
    label = eq(r"\varphi", size=46).move_to(at(0, 0) + (radius + 0.4) * middle)
    return VGroup(arc.set_stroke(width=7), label)


def shaded(colour, light):
    """A surface colour under the lamp that also lights the cylinder."""
    dark = interpolate_color(ManimColor(BACKGROUND), ManimColor(colour), 0.45)
    body = interpolate_color(dark, ManimColor(colour), light)
    return interpolate_color(body, ManimColor(TEXT), 0.5 * light**6)


class Camera3D:
    """Orthographic view; elevation pi/2 is the top view of the plane chapters."""

    def __init__(self, elevation=PI / 2, turn=0.0, centre=CENTRE, scale=1.0):
        self.elevation = ValueTracker(elevation)
        self.turn = ValueTracker(turn)
        self.x = ValueTracker(centre[0])
        self.y = ValueTracker(centre[1])
        self.scale = ValueTracker(scale)

    @property
    def centre(self):
        return np.array([self.x.get_value(), self.y.get_value(), 0])

    def __call__(self, points):
        x, y, z = (np.atleast_2d(points) * UNIT * self.scale.get_value()).T
        return project(
            x, y, z, self.elevation.get_value(), self.turn.get_value(), self.centre
        )

    def point(self, x, y, z):
        return self((x, y, z))[0]

    def to(self, elevation, turn, centre, scale, **kwargs):
        targets = zip(
            (self.elevation, self.turn, self.x, self.y, self.scale),
            (elevation, turn, centre[0], centre[1], scale),
        )
        return [t.animate(**kwargs).set_value(v) for t, v in targets]

    def cylinder(self, opacity=1.0):
        return cylinder(
            self.elevation.get_value(),
            self.turn.get_value(),
            self.centre,
            self.scale.get_value(),
            opacity,
        )

    def surface(self, faces, normals, colour):
        """Translucent faces, lit one by one and painted from back to front."""
        angles = self.elevation.get_value(), self.turn.get_value()
        order = np.argsort([depth(np.mean(f, axis=0), *angles)[0] for f in faces])
        group = VGroup()
        for i in order:
            towards = depth(normals[i], *angles)[0]
            normal = np.asarray(normals[i]) * (1 if towards >= 0 else -1)
            light = max(0.0, diffuse(normal, *angles))
            front = depth(np.mean(faces[i], axis=0), *angles)[0] >= 0
            face = Polygon(*self(faces[i]), stroke_width=0)
            face.set_fill(shaded(colour, light), 0.5 if front else 0.28)
            group.add(face)
        return group

    def wire(self, points, colour, width=2, opacity=0.6):
        """A line on a body: faint where it runs behind the centre."""
        angles = self.elevation.get_value(), self.turn.get_value()
        front = depth(points, *angles) >= -1e-9
        group, start = VGroup(), 0
        for i in range(1, len(points) + 1):
            if i == len(points) or front[i] != front[start]:
                piece = points[start : i + 1]
                if len(piece) > 1:
                    share = 1 if front[start] else 0.3
                    group.add(path(self(piece), colour, width, opacity * share))
                start = i
        return group

    def line(self, a, b, color=TEXT, width=4, opacity=1.0):
        return path(self([a, b]), color, width, opacity)

    def sheet(self, points, color, opacity=0.28):
        """A translucent piece of a coordinate surface."""
        outline = path([*self(points), self(points)[0]], color, 2, 0.8)
        return outline.set_fill(color, opacity)

    def axes(self, length=5.2):
        group = VGroup()
        for direction, name in zip(np.eye(3), ("x", "y", "z")):
            colour = COLOURS[name]
            reach = length if name != "z" else 4.2
            group.add(self.line(-reach * direction, reach * direction, colour, 3))
            tip = self.point(*(reach + 0.5) * direction)
            group.add(eq(name, size=40).move_to(tip))
        return group


def spoken_seconds(number, line):
    """The length of the own recording if there is one, else an estimate."""
    if folder := os.environ.get("VOICE"):
        with wave.open(f"{folder}/satz-{number:02d}.wav") as clip:
            return clip.getnframes() / clip.getframerate()
    return len(line.split()) / WORDS_PER_SECOND


class FilmScene(Scene):
    def setup(self):
        self.stage = {}
        self.lines = []
        self.chapter = ""
        self.offset = int(os.environ.get("SENTENCE_OFFSET", 0))

    def play(self, *animations, **kwargs):
        if "run_time" in kwargs:
            kwargs["run_time"] *= PACE
        super().play(*animations, **kwargs)

    @contextmanager
    def say(self, line):
        """Speak one sentence; the picture waits until there was time to say it."""
        start = self.renderer.time
        self.lines.append((start, self.chapter, line))
        yield
        needed = spoken_seconds(self.offset + len(self.lines), line) + 0.4
        rest = needed - (self.renderer.time - start)
        if rest > 0.1:
            self.wait(rest)

    def clear(self, *keep, run_time=0.8):
        gone = [m for m in self.mobjects if m not in keep]
        for mobject in gone:
            mobject.clear_updaters()
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=run_time)

    def write_narration(self, path):
        lines = ["# Sprechertext (wird selbst eingesprochen)", ""]
        chapter = ""
        for start, name, line in self.lines:
            if name != chapter:
                chapter = name
                lines += [f"## {chapter}", ""]
            lines += [f"**{int(start // 60)}:{int(start % 60):02d}** {line}", ""]
        total = self.renderer.time
        lines += [f"Gesamtlänge: {int(total // 60)}:{int(total % 60):02d}"]
        path.write_text("\n".join(lines) + "\n")

    def write_starts(self):
        if folder := os.environ.get("VOICE"):
            starts = [start for start, _, _ in self.lines]
            name = f"starts{os.environ.get('CHAPTER', '')}.json"
            Path(folder, name).write_text(json.dumps(starts))

    def write_subtitles(self, path):
        """One cue per part of a sentence, sharing its speaking time by word count."""

        def stamp(seconds):
            millis = round(seconds * 1000)
            minutes, millis = divmod(millis, 60_000)
            return f"00:{minutes:02d}:{millis // 1000:02d},{millis % 1000:03d}"

        cues = []
        starts = [start for start, _, _ in self.lines[1:]] + [self.renderer.time]
        for (start, _, line), following in zip(self.lines, starts):
            spoken = len(line.split()) / WORDS_PER_SECOND + 0.4
            length = min(spoken, following - start)
            for part in re.split(r"(?<=[.?!:,]) (?=(?:\S+ ){3})", line):
                share = length * len(part.split()) / len(line.split())
                cues.append(
                    f"{len(cues) + 1}\n{stamp(start)} --> {stamp(start + share)}\n{part}\n"
                )
                start += share
        path.write_text("\n".join(cues))
