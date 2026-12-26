import pandas as pd
from manim import DOWN, LEFT, Integer, Line, Rectangle, VGroup, config

from common import MONTHS, german_date
from style import BACKGROUND, BORDER, MUTED, PLANT_NEW, TEXT
from text import tex

LEFT_END, RIGHT_END, AXIS_Y, ROW_Y = -6.5, 6.5, -3.5, -2.93


class Timeline(VGroup):
    """Bottom panel with the current date, the running totals and every month."""

    def __init__(self, times):
        super().__init__()
        self.start = times.min().to_period("M").to_timestamp()
        self.end = (times.max().to_period("M") + 1).to_timestamp()
        self.dates = {}
        panel = Rectangle(width=config.frame_width, height=1.45, stroke_width=0)
        panel.set_fill(BACKGROUND, 1).to_edge(DOWN, buff=0)
        axis = Line([LEFT_END, AXIS_Y, 0], [RIGHT_END, AXIS_Y, 0], color=BORDER)
        self.add(panel, axis)
        for month in pd.date_range(self.start, self.end, freq="MS"):
            x = self.x(month)
            self.add(Line([x, AXIS_Y, 0], [x, AXIS_Y - 0.1, 0], color=MUTED))
            if month < self.end:
                middle = (x + self.x(month + pd.offsets.MonthBegin())) / 2
                name = tex(MONTHS[month.month - 1][:3], 34, TEXT)
                self.add(name.move_to([middle, -3.77, 0]))
            if month.month == 1:
                self.add(tex(str(month.year), 30).move_to([x + 0.45, -3.27, 0]))
        self.passed = Line([LEFT_END, AXIS_Y, 0], [LEFT_END + 0.01, AXIS_Y, 0])
        self.passed.set_stroke(PLANT_NEW, 7)
        self.cursor = Line([0, AXIS_Y - 0.16, 0], [0, AXIS_Y + 0.16, 0])
        self.cursor.set_stroke(PLANT_NEW, 7)
        self.date = VGroup()
        self.found = Integer(0, font_size=40, color=PLANT_NEW)
        self.species = Integer(0, font_size=40, color=PLANT_NEW)
        self.add(self.passed, self.cursor, self.date, self.found, self.species)
        self.add(
            tex("Funde", 32, MUTED).move_to([3.8, ROW_Y, 0]),
            tex("Arten", 32, MUTED).move_to([6.1, ROW_Y, 0]),
        )
        note = tex("gestrichelt: Reihenfolge der Stationen, kein Reiseweg", 26)
        note.move_to([0, -2.32, 0]).to_edge(LEFT, buff=0.3)
        box = Rectangle(
            width=note.width + 0.2, height=note.height + 0.16, stroke_width=0
        )
        self.add(box.set_fill(BACKGROUND, 0.85).move_to(note), note)
        self.update_to(times.min(), 0, 0)

    def x(self, moment):
        share = (moment - self.start) / (self.end - self.start)
        return LEFT_END + share * (RIGHT_END - LEFT_END)

    def update_to(self, moment, found, species):
        x = self.x(moment)
        self.cursor.set_x(x)
        self.passed.put_start_and_end_on(
            [LEFT_END, AXIS_Y, 0], [max(x, LEFT_END + 0.01), AXIS_Y, 0]
        )
        key = german_date(moment)
        if key not in self.dates:
            label = tex(key, 40).move_to([0, ROW_Y, 0]).to_edge(LEFT, buff=0.6)
            self.dates[key] = label
        self.date.submobjects = [self.dates[key]]
        for number, value, right in (
            (self.found, found, 3.15),
            (self.species, species, 5.45),
        ):
            number.set_value(int(value)).set_color(PLANT_NEW)
            number.move_to([right, ROW_Y, 0], aligned_edge=[1, 0, 0])
