import json
import os
from pathlib import Path

from chapters import (
    c1_cartesian,
    c2_polar,
    c3_trigonometry,
    c4_conversion,
    c4b_side_by_side,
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
    c4b_side_by_side,
    c5_space,
    c6_cylindrical,
    c7_spherical,
    c8_comparison,
]


class Film(FilmScene):
    def construct(self):
        only = os.environ.get("CHAPTER")
        chosen = [int(n) for n in only.split(",")] if only else []
        for number, chapter in enumerate(CHAPTERS, start=1):
            if chosen and number not in chosen:
                continue
            self.chapter = f"{number}. {chapter.TITLE}"
            chapter.play(self)
        if not only:
            self.write_narration(Path(__file__).with_name("narration.md"))
            if subtitles := os.environ.get("SUBTITLES"):
                self.write_subtitles(Path(subtitles))
            if voice := os.environ.get("VOICE"):
                starts = [start for start, _, _ in self.lines]
                Path(voice, "starts.json").write_text(json.dumps(starts))
