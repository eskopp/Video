import os
from pathlib import Path

from chapters import (
    c1_classical,
    c2_schroedinger,
    c3_born,
    c4_ground_state,
    c5_radial,
    c6_shapes,
    c7_nodes,
    c8_summary,
)
from common import FilmScene

CHAPTERS = [
    c1_classical,
    c2_schroedinger,
    c3_born,
    c4_ground_state,
    c5_radial,
    c6_shapes,
    c7_nodes,
    c8_summary,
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
