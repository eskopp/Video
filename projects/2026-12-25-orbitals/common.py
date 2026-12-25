from contextlib import contextmanager

import numpy as np
from manim import *

from physics import sample
from style import *

WORDS_PER_SECOND = 2.4


def text(content, size=LABEL_SIZE, color=TEXT):
    return Tex(content, font_size=size, color=color)


def math(*parts, size=FORMULA_SIZE, color=TEXT):
    return MathTex(*parts, font_size=size, color=color)


class Graph(VGroup):
    """Labelled axes with their lower left corner at a fixed screen position."""

    def __init__(self, x_max, y_range, width, height, corner, x_name, y_name, x_ticks):
        super().__init__()
        self.x_max = x_max
        y_min, y_max = y_range
        self.axes = Axes(
            x_range=[0, x_max, x_max],
            y_range=[y_min, y_max, y_max - y_min],
            x_length=width,
            y_length=height,
            tips=False,
            axis_config={"color": TEXT, "stroke_width": THIN, "include_ticks": False},
        )
        self.axes.shift(np.array([*corner, 0]) - self.axes.c2p(0, y_min))
        self.add(self.axes)
        for value in x_ticks:
            foot = self.axes.c2p(value, 0)
            self.add(Line(foot + DOWN * 0.08, foot + UP * 0.08, stroke_width=THIN))
            self.add(math(str(value), size=30).next_to(foot, DOWN, buff=0.15))
        self.add(math(x_name, size=36).next_to(self.axes.c2p(x_max, 0), UR, buff=0.1))
        name = math(y_name, size=36, color=DENSITY)
        name.next_to(self.axes.c2p(0, y_max), UP, buff=0.2)
        self.add(name.align_to(self.axes, LEFT).shift(LEFT * 0.3))

    def curve(self, function, color=DENSITY, x_min=0.001, x_max=None):
        return self.axes.plot(
            function,
            x_range=[x_min, x_max or self.x_max, self.x_max / 300],
            color=color,
            stroke_width=6,
            use_smoothing=False,
        )


class Cloud(PMobject):
    """Orthographic view of a 3D point cloud; z points up on screen."""

    def __init__(self, xyz, signs, extent, radius, center=ORIGIN, **kwargs):
        # Point sizes are in pixels, so they must grow with the resolution.
        super().__init__(stroke_width=round(config.pixel_height / 120), **kwargs)
        self.xyz = xyz
        self.rgb = self.colors(signs)
        self.extent = extent
        self.radius = radius
        self.center_point = np.array(center, dtype=float)
        self.yaw = 0.0
        self.tilt = 0.0
        self.brightness = 1.0
        self.shown = len(xyz)
        self.redraw()

    @staticmethod
    def colors(signs):
        plus = color_to_rgb(PHASE_PLUS)
        minus = color_to_rgb(PHASE_MINUS)
        return np.where(signs[:, None] < 0, minus, plus)

    @classmethod
    def orbital(cls, name, radius, count=2600, **kwargs):
        xyz, signs, extent = cls.data(name, count)
        return cls(xyz, signs, extent, radius, **kwargs)

    @staticmethod
    def data(name, count=2600):
        xyz, signs = sample(name, count)
        extent = np.quantile(np.linalg.norm(xyz, axis=1), 0.96)
        return xyz, signs, extent

    def rotation(self):
        c, s = np.cos(self.yaw), np.sin(self.yaw)
        around_z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        c, s = np.cos(self.tilt), np.sin(self.tilt)
        around_x = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
        return around_x @ around_z

    def project(self, xyz):
        turned = np.atleast_2d(xyz) @ self.rotation().T
        flat = np.column_stack([turned[:, 0], turned[:, 2], np.zeros(len(turned))])
        return self.center_point + flat * self.radius / self.extent

    def redraw(self):
        self.reset_points()
        visible = self.xyz[: int(self.shown)]
        inside = np.linalg.norm(visible, axis=1) <= self.extent * 1.08
        visible = visible[inside]
        if not len(visible):
            return self
        depth = -(visible @ self.rotation().T)[:, 1]
        order = np.argsort(depth)
        shade = self.brightness * np.clip(0.75 + 0.25 * depth / self.extent, 0.45, 1)
        background = color_to_rgb(BACKGROUND)
        rgb = self.rgb[: int(self.shown)][inside]
        mixed = background + (rgb - background) * shade[:, None]
        rgbas = np.column_stack([mixed, np.ones(len(mixed))])
        self.add_points(self.project(visible)[order], rgbas=rgbas[order])
        return self

    def change(self, **targets):
        start = {}

        def update(cloud, alpha):
            if not start:
                start.update({key: np.copy(getattr(cloud, key)) for key in targets})
            for key, target in targets.items():
                value = (1 - alpha) * start[key] + alpha * np.asarray(target)
                setattr(cloud, key, value if value.ndim else float(value))
            cloud.redraw()

        return UpdateFromAlphaFunc(self, update)

    def morph(self, name, radius, **targets):
        xyz, signs, extent = self.data(name, len(self.xyz))
        return self.change(
            xyz=xyz, rgb=self.colors(signs), extent=extent, radius=radius, **targets
        )

    def start_swaying(self, amplitude=0.25):
        base = self.yaw
        elapsed = [0.0]

        def sway(cloud, dt):
            elapsed[0] += dt
            cloud.yaw = base + amplitude * np.sin(0.7 * elapsed[0])
            cloud.redraw()

        self.add_updater(sway)

    def start_spinning(self, speed=0.25):
        def spin(cloud, dt):
            cloud.yaw += speed * dt
            cloud.redraw()

        self.add_updater(spin)


class FilmScene(Scene):
    def setup(self):
        self.stage = {}
        self.lines = []
        self.chapter = ""
        self.caption_mobject = None

    @contextmanager
    def say(self, line):
        start = self.renderer.time
        self.lines.append((start, self.chapter, line))
        yield
        needed = len(line.split()) / WORDS_PER_SECOND + 0.6
        rest = needed - (self.renderer.time - start)
        if rest > 0.1:
            self.wait(rest)

    def caption(self, content, run_time=0.5):
        if self.caption_mobject:
            self.play(FadeOut(self.caption_mobject), run_time=run_time / 2)
            self.caption_mobject = None
        if content:
            self.caption_mobject = text(content, CAPTION_SIZE).to_edge(DOWN, buff=0.3)
            self.play(FadeIn(self.caption_mobject), run_time=run_time / 2)

    def take(self, key, build):
        """The object the previous chapter left, or a fresh one for single renders."""
        if key not in self.stage:
            self.stage[key] = build()
            self.add(self.stage[key])
        return self.stage[key]

    def clear_except(self, *keep, run_time=0.8):
        gone = [m for m in self.mobjects if m not in keep]
        for mobject in gone:
            mobject.clear_updaters()
        self.caption_mobject = None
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
        lines += [f"Gesamtlänge: {int(self.time // 60)}:{int(self.time % 60):02d}"]
        path.write_text("\n".join(lines) + "\n")

    @property
    def time(self):
        return self.renderer.time
