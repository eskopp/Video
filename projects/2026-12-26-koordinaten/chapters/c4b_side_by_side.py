from common import *

TITLE = "Beide Systeme nebeneinander"
PHI0 = np.arctan2(POINT[1], POINT[0])
SIZE = 0.65
LEFT_PANEL = np.array([-3.55, 0.35, 0])
RIGHT_PANEL = np.array([3.55, 0.35, 0])


def spot(centre, x, y):
    return centre + np.array([x, y, 0]) * SIZE


def stroke(centre, points, color, width=2, opacity=1.0):
    return path([spot(centre, *p) for p in points], color, width, opacity)


def squares(centre):
    group = VGroup()
    for k in range(-4, 5):
        group.add(stroke(centre, [(k, -4.3), (k, 4.3)], COORD_X, 2, 0.4))
        group.add(stroke(centre, [(-4.3, k), (4.3, k)], COORD_Y, 2, 0.4))
    group.add(stroke(centre, [(-4.3, 0), (4.3, 0)], COORD_X, 4))
    group.add(stroke(centre, [(0, -4.3), (0, 4.3)], COORD_Y, 4))
    group.add(eq("x", size=34).move_to(spot(centre, 4.75, 0)))
    group.add(eq("y", size=34).move_to(spot(centre, 0, 4.75)))
    return group


def circles(centre):
    angles = np.linspace(0, TAU, 160)
    group = VGroup()
    for k in range(1, 5):
        ring = [polar_to_cartesian(k, a) for a in angles]
        group.add(stroke(centre, ring, RHO, 2, 0.55))
    for j in range(12):
        end = polar_to_cartesian(4, j * TAU / 12)
        group.add(stroke(centre, [(0, 0), end], PHI, 2, 0.45))
    group.add(stroke(centre, [(0, 0), (4.3, 0)], TEXT, 3))
    return group


def legs_in(centre, x, y):
    group = VGroup(
        stroke(centre, [(0, 0), (x, 0)], COORD_X, 8),
        stroke(centre, [(x, 0), (x, y)], COORD_Y, 8),
    )
    below_or_above = DOWN if y >= 0 else UP
    # below the axis the angle arc runs through the place of a short x label
    if abs(x) > (0.9 if y >= 0 else 2.2):
        group.add(
            eq("x", size=34).next_to(spot(centre, x / 2, 0), below_or_above, 0.12)
        )
    if abs(y) > 0.9:
        side = RIGHT if x >= 0 else LEFT
        group.add(eq("y", size=34).next_to(spot(centre, x, y / 2), side, 0.12))
    return group


def radius_in(centre, rho, phi):
    x, y = polar_to_cartesian(rho, phi)
    side = np.array([-np.sin(phi), np.cos(phi), 0])
    arc = Arc(radius=0.45, angle=phi % TAU, arc_center=centre, color=PHI)
    middle = np.array([np.cos((phi % TAU) / 2), np.sin((phi % TAU) / 2), 0])
    return VGroup(
        stroke(centre, [(0, 0), (x, y)], RHO, 7),
        arc.set_stroke(width=6),
        eq(r"\rho", size=36).move_to(spot(centre, x / 2, y / 2) + 0.28 * side),
        eq(r"\varphi", size=34).move_to(centre + 0.75 * middle),
    )


def play(scene):
    scene.clear()
    rho, phi = ValueTracker(3), ValueTracker(PHI0)

    def now():
        return polar_to_cartesian(rho.get_value(), phi.get_value())

    left, right = squares(LEFT_PANEL), circles(RIGHT_PANEL)
    names = VGroup(
        words("kartesisch", 34, MUTED).move_to([LEFT_PANEL[0], 3.75, 0]),
        words("polar", 34, MUTED).move_to([RIGHT_PANEL[0], 3.75, 0]),
    )
    drops = always_redraw(lambda: legs_in(LEFT_PANEL, *now()))
    arm = always_redraw(
        lambda: radius_in(RIGHT_PANEL, rho.get_value(), phi.get_value())
    )
    dots = always_redraw(
        lambda: VGroup(*[Dot(spot(c, *now()), 0.1) for c in (LEFT_PANEL, RIGHT_PANEL)])
    )

    def values():
        x, y = now()
        tangent = german(y / x, 2) if abs(y) < 20 * abs(x) else r"\text{--}"
        row = VGroup(
            eq("x", "=", r"\rho", r"\cos", r"\varphi", "=", german(x), size=42),
            eq("y", "=", r"\rho", r"\sin", r"\varphi", "=", german(y), size=42),
            eq(r"\tan", r"\varphi", "=", r"y/x", "=", tangent, size=42),
        )
        for formula, centre in zip(row, (-4.7, 0, 4.7)):
            formula.move_to([centre, -3.3, 0])
        return row

    with scene.say(
        "Links das Gitter aus Quadraten, rechts das Gitter aus Kreisen. Es ist derselbe "
        "Punkt, zweimal beschrieben."
    ):
        scene.play(FadeIn(left, right, names), run_time=1.2)
        scene.play(FadeIn(drops, arm, dots), run_time=1)

    with scene.say(
        "Wächst nur der Winkel, läuft er rechts auf einem Kreis. Links ändern sich dabei "
        "x und y gleichzeitig."
    ):
        scene.play(phi.animate.set_value(PHI0 + TAU), run_time=7)
    phi.set_value(PHI0)

    with scene.say(
        "Wächst nur der Radius, wachsen x und y im selben Verhältnis. Der Winkel bleibt."
    ):
        for value in (1.6, 4, 3):
            scene.play(rho.animate.set_value(value), run_time=1.3)

    carried = radius_in(RIGHT_PANEL, 3, PHI0)
    with scene.say(
        "Legen wir Radius und Winkel in das linke Bild, schließen sie mit x und y ein "
        "rechtwinkliges Dreieck."
    ):
        scene.play(
            Transform(carried, radius_in(LEFT_PANEL, 3, PHI0)),
            run_time=2,
            path_arc=-PI / 4,
        )
    triangle = always_redraw(
        lambda: radius_in(LEFT_PANEL, rho.get_value(), phi.get_value())
    )
    scene.remove(carried)
    scene.add(triangle, dots)

    shadow = legs_in(LEFT_PANEL, *now())
    with scene.say(
        "Und im rechten Bild sind x und y die Schatten des Radius: rho mal Cosinus phi "
        "und rho mal Sinus phi."
    ):
        scene.play(
            Transform(shadow, legs_in(RIGHT_PANEL, *now())),
            run_time=2,
            path_arc=PI / 4,
        )
        readout = always_redraw(values)
        scene.play(FadeIn(readout), run_time=1)
    projections = always_redraw(lambda: legs_in(RIGHT_PANEL, *now()))
    scene.remove(shadow)
    scene.add(projections, arm, dots)

    with scene.say(
        "Das gilt an jeder Stelle, auch dort, wo x oder y negativ werden. Und ihr "
        "Verhältnis ist immer der Tangens von phi."
    ):
        for radius, angle in ((3.6, 145), (2.2, 225), (4, 320), (3, 397)):
            scene.play(
                rho.animate.set_value(radius),
                phi.animate.set_value(np.radians(angle)),
                run_time=2,
                rate_func=linear,
            )

    for moving in (drops, arm, dots, triangle, projections, readout):
        moving.clear_updaters()
    scene.clear()
