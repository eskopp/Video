"""Vertical still image for the short."""

from common import *
from thumbnail import ORIGIN, figure, formulas, heading

config.frame_width, config.frame_height = 9, 16


class ShortThumbnail(Scene):
    def construct(self):
        centre = np.array([-0.1, 0.5, 0])
        grid = figure().shift(centre - ORIGIN).scale(1.08, about_point=centre)
        self.add(grid, heading(8).move_to([0, 5.9, 0]))
        self.add(formulas(110).move_to([0, -5.0, 0]))
