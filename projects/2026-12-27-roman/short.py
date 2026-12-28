"""Drawn scenes of the vertical short, 8 units wide."""

from common import *
from detectors import DETECTORS

config.frame_width = 8
config.frame_height = 8 * config.pixel_height / config.pixel_width

UNIT = 1 / 410


class ShortTitle(Narrated):
    """Laid over the opening picture by build.py."""

    def construct(self):
        title = VGroup(
            words(r"\textbf{Nancy Grace}", 72), words(r"\textbf{Roman}", 72)
        ).arrange(DOWN, buff=0.25)
        self.add(title.shift(1.2 * UP))
        self.wait(5)


class ShortField(Narrated):
    short = True

    def construct(self):
        def on_sky(x, y):
            return np.array([x, y, 0]) * UNIT

        hubble = Rectangle(width=136 * UNIT, height=123 * UNIT, color=NUCLEUS)
        hubble.set_fill(NUCLEUS, 0.8).set_z_index(2)
        hubble_name = words("Hubble, Infrarotkamera", 40, NUCLEUS).shift(4.7 * DOWN)
        # the gap leaves room for the burnt-in captions
        pointer = VGroup(
            Line(hubble_name.get_top(), 3.6 * DOWN, color=NUCLEUS),
            Line(2.2 * DOWN, hubble.get_bottom(), color=NUCLEUS),
        )
        with self.say(3):
            self.play(FadeIn(hubble, scale=4), run_time=0.8)
            self.play(Create(pointer), FadeIn(hubble_name), run_time=0.6)

        detectors = VGroup(
            *[
                Polygon(*[on_sky(*p) for p in corners], color=ELECTRON, stroke_width=3)
                .set_fill(ELECTRON, 0.28)
                .set_z_index(1)
                for corners in DETECTORS
            ]
        )
        ratio = words(r"\textbf{200-mal so viel Himmel}", 52).shift(4.6 * UP)
        name = words("Roman, 18 Detektoren", 40, ELECTRON).shift(3.5 * UP)
        with self.say(4):
            self.play(
                LaggedStart(*[FadeIn(d, scale=0.6) for d in detectors], lag_ratio=0.12),
                FadeIn(name),
                run_time=2,
            )
            self.play(FadeIn(ratio, scale=1.3), run_time=0.8)
