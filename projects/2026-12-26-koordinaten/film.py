import os
from pathlib import Path

from chapters import (
    c1_cartesian,
    c2_polar,
    c3_trigonometry,
    c4_conversion,
    c5_space,
    c6_cylindrical,
    c7_spherical,
    c8_comparison,
)
from common import FilmScene

CHAPTERS = [
    c1_cartesian,
    c2_polar,
    c3_trigonometry,
    c4_conversion,
    c5_space,
    c6_cylindrical,
    c7_spherical,
    c8_comparison,
]


class Film(FilmScene):
    def construct(self):
        only = os.environ.get("CHAPTER")
        for number, chapter in enumerate(CHAPTERS, start=1):
            if only and int(only) != number:
                continue
            self.chapter = f"{number}. {chapter.TITLE}"
            chapter.play(self)
        if not only:
            self.write_narration(Path(__file__).with_name("narration.md"))
