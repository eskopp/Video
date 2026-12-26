"""Still image for the video platforms, rendered with `make thumbnail`."""

import numpy as np
from manim import DOWN, LEFT, RIGHT, Dot, VGroup

from common import DataScene
from style import PLANT, PLANT_NEW, TEXT
from text import tex

GOLDEN_ANGLE = np.pi * (3 - np.sqrt(5))
CENTRE = np.array([3.0, 0.0, 0.0])


def legend(color, words):
    return VGroup(Dot(radius=0.13, color=color), tex(words, 44)).arrange(
        RIGHT, buff=0.2
    )


class Thumbnail(DataScene):
    def construct(self):
        self.load()
        # most often seen species first, so they form the heart of the flower
        counts = self.obs.species.value_counts()
        dots = VGroup()
        for index, seen in enumerate(counts):
            angle = index * GOLDEN_ANGLE
            spot = np.array([np.cos(angle), np.sin(angle), 0])
            dots.add(
                Dot(
                    CENTRE + 0.188 * np.sqrt(index + 0.5) * spot,
                    radius=0.078,
                    color=PLANT_NEW if seen == 1 else PLANT,
                )
            )

        words = VGroup(
            tex(str(len(counts)), 300, TEXT),
            tex("Pflanzenarten", 90),
            legend(PLANT_NEW, f"{(counts == 1).sum()} nur einmal gesehen"),
            legend(PLANT, f"{(counts > 1).sum()} öfter"),
        ).arrange(DOWN, buff=0.35, aligned_edge=LEFT)
        words.to_edge(LEFT, buff=0.7)
        self.add(dots, words)
