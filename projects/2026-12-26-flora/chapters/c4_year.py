"""Year in review: one dot per species, regrouped again and again."""

import numpy as np
import pandas as pd
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    LaggedStart,
    Integer,
    Line,
    MoveAlongPath,
    Polygon,
    UpdateFromAlphaFunc,
    UpdateFromFunc,
    VGroup,
    VMobject,
    linear,
)

from common import MONTHS
from paths import DATA
from style import BORDER_FINE, DENSITY, MUTED, PLANT, PLANT_NEW, TEXT
from text import tex

GERMAN_ONLY = "Deutschland"


def spoke(month, rank):
    """Place of the rank-th dot of a month, on a clock starting at the top."""
    angle = PI / 2 - (month - 1) * PI / 6
    out = np.array([np.cos(angle), np.sin(angle), 0])
    side = np.array([-out[1], out[0], 0])
    row, column = divmod(rank, 5)
    return out * (1.4 + 0.135 * row) + side * 0.125 * (column - 2)


def grid(count, columns, step, centre):
    rows = int(np.ceil(count / columns))
    return [
        np.array(centre)
        + [
            (i % columns - (columns - 1) / 2) * step,
            ((rows - 1) / 2 - i // columns) * step,
            0,
        ]
        for i in range(count)
    ]


def stacks(groups, floor=-2.2, columns=8):
    """Columns of dots standing on a common floor, one per group."""
    places = []
    step = 0.34 if len(groups) > 3 else 0.44
    width = 11.5 / len(groups)
    for g, members in enumerate(groups):
        x = -5.75 + width * (g + 0.5)
        for i in range(len(members)):
            row, column = divmod(i, columns)
            places.append(
                np.array(
                    [x + (column - (columns - 1) / 2) * step, floor + row * step, 0]
                )
            )
    return places


def swirl(dots, order, places, lag=0.006):
    """Move dots one after another along arcs, so a regrouping reads as a flow."""
    moves = [dots[s].animate(path_arc=PI / 3).move_to(p) for s, p in zip(order, places)]
    return LaggedStart(*moves, lag_ratio=lag)


def regroup(scene, dots, groups, names, share_of, headline):
    order = [species for members in groups for species in members]
    places = stacks(groups)
    words = VGroup()
    width = 11.5 / len(groups)
    for g, (name, members) in enumerate(zip(names, groups)):
        x = -5.75 + width * (g + 0.5)
        share = round(100 * len(members) / share_of)
        words.add(
            tex(name, 36).move_to([x, -2.8, 0]),
            tex(rf"{len(members)} Arten, {share} %", 32, MUTED).move_to([x, -3.4, 0]),
        )
    title = tex(headline, 54).move_to([0, 3.4, 0])
    scene.play(swirl(dots, order, places), FadeIn(title), run_time=2.4)
    scene.play(
        LaggedStart(*[FadeIn(w, shift=0.3 * UP) for w in words], lag_ratio=0.15),
        run_time=1.2,
    )
    scene.wait(2.6)
    scene.play(FadeOut(words, title), run_time=0.4)


def play(scene):
    obs = scene.obs
    last = obs.time.max()
    year = obs[obs.time.dt.year == last.year]
    lists = pd.read_csv(DATA / "species.csv", dtype={"category": str}).set_index(
        "species"
    )

    first = year.dropna(subset=["species"]).drop_duplicates("species")
    ranks = first.groupby(first.time.dt.month).cumcount()
    dots = {
        row.species: Dot(spoke(row.time.month, rank), radius=0.065, color=PLANT)
        for row, rank in zip(first.itertuples(), ranks)
    }

    months = VGroup()
    for month in range(1, 13):
        angle = PI / 2 - (month - 1) * PI / 6
        place = 3.55 * np.array([np.cos(angle) * 1.12, np.sin(angle), 0])
        months.add(tex(MONTHS[month - 1][:3], 24, MUTED).move_to(place))
    centre = VGroup(
        tex("Mein Jahr", 30, MUTED), tex(str(last.year), 64, PLANT_NEW)
    ).arrange(DOWN, buff=0.1)
    new = tex("neue Art je Punkt, nach Monat", 24, MUTED).move_to([-4.9, 3.6, 0])
    scene.play(FadeIn(centre, months, new), run_time=0.8)
    scene.play(
        LaggedStart(*[FadeIn(d, scale=3) for d in dots.values()], lag_ratio=0.012),
        run_time=3.5,
    )
    scene.wait(1)

    species = list(dots)
    title = tex(f"{len(species)} Arten aus {len(year)} Funden", 46).move_to([0, 3.4, 0])
    scene.play(
        FadeOut(months, centre, new),
        *[
            dots[s].animate.set_width(0.24).move_to(p)
            for s, p in zip(species, grid(len(species), 23, 0.38, [0, -0.3, 0]))
        ],
        FadeIn(title),
        run_time=1.6,
    )
    scene.wait(1)

    german = set(year[year.country == GERMAN_ONLY].species.dropna())
    home = [s for s in species if s in german]
    abroad = [s for s in species if s not in german]
    there = tex(f"{len(home)} davon in Deutschland gesehen", 46).move_to(title)
    scene.play(FadeOut(title), run_time=0.4)
    scene.play(
        *[FadeOut(dots[s]) for s in abroad],
        *[
            dots[s].animate.set_width(0.34).move_to(p)
            for s, p in zip(home, grid(len(home), 11, 0.52, [0, -0.4, 0]))
        ],
        FadeIn(there),
        run_time=1.5,
    )
    scene.wait(1)

    protected = [s for s in home if lists.protected[s]]
    others = [s for s in home if not lists.protected[s]]
    percent = round(100 * len(protected) / len(home))
    share = Integer(0, unit=r"\%", font_size=110, color=DENSITY).move_to([-0.3, 1.8, 0])
    claim = tex("davon besonders geschützt", 42).move_to([-0.3, 0.7, 0])
    names = VGroup(
        *[
            (
                tex(lists.german[s].replace(" (Artengruppe)", ""), 24)
                if isinstance(lists.german[s], str)
                else tex(rf"\textit{{{s}}}", 24)
            )
            for s in protected
        ]
    ).arrange(DOWN, buff=0.13, aligned_edge=LEFT)
    if names.height > 6.2:
        names.scale_to_fit_height(6.2)
    names.move_to([4.6, 0, 0])
    law = tex(
        "Bundesartenschutzverordnung, gilt für wild wachsende Pflanzen", 22, MUTED
    ).move_to([0, -3.65, 0])
    scene.play(
        FadeOut(there),
        *[
            dots[s].animate.set_width(0.24).move_to(p)
            for s, p in zip(others, grid(len(others), 10, 0.34, [-4.7, 0, 0]))
        ],
        *[
            dots[s].animate.set_width(0.34).move_to(p).set_color(DENSITY)
            for s, p in zip(protected, grid(len(protected), 7, 0.45, [-0.3, -1.3, 0]))
        ],
        run_time=1.6,
    )

    def rise(number, alpha):
        number.set_value(int(round(alpha * percent))).set_color(DENSITY)
        number.move_to([-0.3, 1.8, 0])

    scene.play(UpdateFromAlphaFunc(share, rise), FadeIn(claim, law), run_time=1.6)
    scene.play(
        LaggedStart(*[FadeIn(n, shift=0.3 * LEFT) for n in names], lag_ratio=0.15),
        run_time=2,
    )
    scene.wait(2.5)
    scene.play(
        FadeOut(share, claim, names, law),
        *[dots[s].animate.set_width(0.25) for s in home],
        run_time=0.5,
    )

    category = lists.category.reindex(home)
    listed = {
        "ungefährdet": category.isin(["*"]),
        "Vorwarnliste": category.isin(["V"]),
        "gefährdet": category.isin(["0", "1", "2", "3", "G", "R"]),
    }
    groups = [list(category[mask].index) for mask in listed.values()]
    groups.append([s for s in home if not any(s in g for g in groups)])
    regroup(
        scene,
        dots,
        groups,
        [*listed, "nicht bewertet"],
        len(home),
        "Rote Liste Deutschland",
    )

    status = lists.status.reindex(home)
    native = list(status[status.str.startswith("I", na=False)].index)
    arrived = list(status[status.str.startswith("N", na=False)].index)
    rest = [s for s in home if s not in native + arrived]
    scene.play(
        *[dots[s].animate.set_color(PLANT).set_width(0.3) for s in home], run_time=0.3
    )
    regroup(
        scene,
        dots,
        [native, arrived, rest],
        ["heimisch", "eingewandert", "nicht in der Liste"],
        len(home),
        "Heimisch oder zugewandert?",
    )
    scene.play(*[FadeOut(dots[s]) for s in home], run_time=0.5)

    altitude(scene, year)


def altitude(scene, year):
    height = year.altitude.dropna().sort_values().to_numpy()
    x = np.linspace(-6, 6, len(height))
    y = -2.6 + 5 * height / height.max()
    top = [np.array([a, b, 0]) for a, b in zip(x, y)]
    ground = Line([-6, -2.6, 0], [6, -2.6, 0], color=BORDER_FINE)
    area = Polygon(*top, [6, -2.6, 0], [-6, -2.6, 0], stroke_width=0)
    area.set_fill(PLANT, 0.25)
    ridge = VMobject(color=PLANT_NEW, stroke_width=5).set_points_as_corners(top)
    title = tex("Wie hoch ich gesucht habe", 46).move_to([0, 3.4, 0])
    peak = Dot(top[-1], color=DENSITY, radius=0.09)
    best = tex(f"{int(height[-1])} m", 56, DENSITY).next_to(peak, LEFT, buff=0.3)
    middle = tex(
        f"Die Hälfte der Funde unter {int(np.median(height))} m", 30, TEXT
    ).move_to([0, -3.1, 0])
    note = tex("alle Funde des Jahres mit Höhenangabe, laut GPS", 22, MUTED)
    note.move_to([0, -3.6, 0])
    scene.play(FadeIn(title, ground, note), run_time=0.5)
    walker = Dot(top[0], color=DENSITY, radius=0.11)
    meters = Integer(0, unit=r"~\mathrm{m}", font_size=44, color=DENSITY)

    def read(number):
        value = (walker.get_y() + 2.6) / 5 * height.max()
        number.set_value(int(round(value, -1))).set_color(DENSITY)
        number.next_to(walker, UP + LEFT, buff=0.15)

    read(meters)
    scene.add(walker, meters)
    scene.play(
        Create(ridge, rate_func=linear),
        MoveAlongPath(walker, ridge, rate_func=linear),
        UpdateFromFunc(meters, read),
        run_time=4,
    )
    scene.play(FadeOut(walker, meters), run_time=0.3)
    scene.play(FadeIn(area, peak, best, middle), run_time=0.8)
    scene.wait(2.2)
    scene.play(
        FadeOut(title, ground, note, ridge, area, peak, best, middle), run_time=0.6
    )
