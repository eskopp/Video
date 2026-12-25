"""Short preview: from measured points to a solid orbital body."""

import numpy as np
from manim import *

from body import OrbitalBody
from common import Cloud, FilmScene, math, text
from style import *

RADIUS = 3.0
ORBITALS = [("1s", "1s"), ("2pz", "2p_z"), ("3dxy", "3d_{xy}"), ("3dz2", "3d_{z^2}")]


class Showcase(FilmScene):
    def construct(self):
        note = text(
            r"Jede Fläche umschließt 90\,\% Aufenthaltswahrscheinlichkeit",
            32,
            CLASSICAL,
        ).to_edge(DOWN, buff=0.25)
        self.play(FadeIn(note), run_time=0.4)
        for name, label in ORBITALS:
            self.show(name, math(label, size=80).to_corner(UL))

    def show(self, name, label):
        body = self.body(name, radius=RADIUS, yaw=0.5, tilt=0.4, points=96)
        xyz, signs, _ = Cloud.data(name, 2600)
        cloud = Cloud(xyz, signs, body.extent, RADIUS)
        cloud.yaw, cloud.tilt = body.yaw, body.tilt
        cloud.shown = 0
        cloud.redraw()
        self.add(cloud)

        self.play(FadeIn(label), cloud.change(shown=len(xyz)), run_time=1.5)
        self.play(body.change(opacity=1), run_time=2)
        self.play(cloud.change(shown=0), run_time=1)
        self.remove(cloud)

        names = body.axis_names()
        self.play(FadeIn(names), run_time=0.4)
        self.play(
            body.change(yaw=body.yaw + 1.4, tilt=0.6, radius=RADIUS * 1.08),
            run_time=3.6,
            rate_func=smooth,
        )
        self.play(body.change(opacity=0), FadeOut(names, label), run_time=0.5)
        self.remove(body)
