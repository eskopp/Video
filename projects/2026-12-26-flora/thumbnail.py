"""Still image for the video platforms, rendered with `make thumbnail`."""

from manim import DEGREES, DOWN, LEFT, RIGHT, Group, Rectangle, VGroup, config

from common import DataScene, photo
from geo import View
from paths import LOCAL
from style import BACKGROUND, PLANT, PLANT_NEW, TEXT
from text import tex

# (position, tilt) of the photos listed in local/thumbnail.txt
PLACES = [
    ((2.0, 1.85), 5),
    ((5.0, 1.6), -4),
    ((2.3, -1.75), -5),
    ((5.2, -1.95), 4),
]


class Thumbnail(DataScene):
    def construct(self):
        self.load()
        world = self.map
        world.fallen[:] = 1
        world.legs = len(self.stations) - 1
        world.show(View(self.wide.lon, self.wide.lat, self.wide.width, 1.0, 0.0))
        shade = Rectangle(width=14.4, height=9, stroke_width=0)
        shade.set_sheen_direction(RIGHT)
        shade.set_fill([BACKGROUND, BACKGROUND, BACKGROUND], [0.9, 0.7, 0.15])
        self.add(world, shade)

        stamps = (LOCAL / "thumbnail.txt").read_text().splitlines()
        for stamp, ((x, y), tilt) in zip(stamps, PLACES):
            row = next(self.obs[self.obs.stamp == stamp].itertuples())
            picture = photo(row, 3.55)
            frame = Rectangle(
                width=picture.width + 0.16, height=picture.height + 0.16, stroke_width=0
            ).set_fill(TEXT, 1)
            card = Group(frame, picture).rotate(tilt * DEGREES).move_to([x, y, 0])
            self.add(card)

        words = VGroup(
            tex(str(self.obs.species.nunique()), 330, PLANT_NEW),
            tex("Pflanzenarten", 96),
            tex("einfach so", 76, PLANT),
            tex("nebenbei", 76, PLANT),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        words.to_edge(LEFT, buff=0.6)
        self.add(words)
