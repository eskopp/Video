import os

from chapters import c1_hook, c2_journey, c3_insight, c4_year, c5_end
from common import DataScene

CHAPTERS = [c1_hook, c2_journey, c3_insight, c4_year, c5_end]


class Film(DataScene):
    def construct(self):
        self.load()
        only = os.environ.get("CHAPTER")
        for chapter in [CHAPTERS[int(only) - 1]] if only else CHAPTERS:
            chapter.play(self)
