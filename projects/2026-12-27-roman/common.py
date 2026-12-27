import json
import os
from contextlib import contextmanager
from pathlib import Path

from manim import *

import voice
from style import *


def words(content, size=34, color=TEXT):
    return Tex(content, font_size=size, color=color)


class Narrated(Scene):
    short = False

    def setup(self):
        self.lines = []

    @contextmanager
    def say(self, number):
        """Show what belongs to one sentence and wait until it has been spoken."""
        start = self.renderer.time
        yield
        rest = start + voice.seconds(number, self.short) + 0.35 - self.renderer.time
        if rest > 0.1:
            self.wait(rest)
        self.lines.append((start, number))

    def tear_down(self):
        if folder := os.environ.get("LINES"):
            Path(folder, f"{type(self).__name__}.json").write_text(
                json.dumps(self.lines)
            )
