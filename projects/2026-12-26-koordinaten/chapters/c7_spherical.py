from common import *
from cylinder import LIGHT
from chapters.c5_space import VIEW
from chapters.c6_cylindrical import half_plane
from transforms import cartesian_to_spherical, cylinder_reach, spherical_to_cartesian

TITLE = "Kugelkoordinaten"
R0, THETA0, PHI0 = (float(v) for v in cartesian_to_spherical(*POINT))
EDGE = np.arctan(2 * R / H)


def ring(camera, radius, z, color, width=2, opacity=0.6):
    turn = np.linspace(0, TAU, 73)
    points = np.column_stack(
        [radius * np.cos(turn), radius * np.sin(turn), np.full(73, z)]
    )
    return camera.wire(points, color, width, opacity)


def globe(camera, r):
    """A lit ball r = const with circles of latitude and meridians."""
    size = r * UNIT * camera.scale.get_value()
    shade = VGroup()
    for i in range(16):
        step = i / 16
        disc = Circle(radius=size * (1 - 0.9 * step), stroke_width=0)
        disc.move_to(camera.centre + size * 0.9 * step * np.array([*LIGHT[:2], 0]))
        shade.add(disc.set_fill(shaded(TEXT, step), 0.06))
    rim = Circle(radius=size, color=TEXT).move_to(camera.centre).set_stroke(width=3)
    lines = VGroup(shade, rim)
    for theta in np.linspace(0, PI, 7)[1:-1]:
        lines.add(ring(camera, r * np.sin(theta), r * np.cos(theta), TEXT, 2, 0.6))
    polar = np.linspace(0, TAU, 73)
    for phi in np.linspace(0, PI, 7)[:-1]:
        x, y, z = spherical_to_cartesian(r, polar, phi)
        lines.add(camera.wire(np.column_stack([x, y, z]), TEXT, 2, 0.45))
    return lines


def cone(camera, theta, reach=4.6):
    turn = np.linspace(0, TAU, 65)
    faces = [
        [(0, 0, 0)] + [tuple(spherical_to_cartesian(reach, theta, t)) for t in (a, b)]
        for a, b in zip(turn[:-1], turn[1:])
    ]
    normals = [
        (np.cos(t) * np.cos(theta), np.sin(t) * np.cos(theta), -np.sin(theta))
        for t in (turn[:-1] + turn[1:]) / 2
    ]
    rim = ring(camera, reach * np.sin(theta), reach * np.cos(theta), THETA, 4, 1)
    return VGroup(camera.surface(faces, normals, THETA), rim)


def arc3(camera, radius, start, stop, color, theta_of=None):
    """An arc of theta (in the half plane phi) or of phi (in the xy plane)."""
    t = np.linspace(start, stop, 40)
    if theta_of is None:
        points = np.column_stack([radius * np.cos(t), radius * np.sin(t), 0 * t])
    else:
        x, y, z = spherical_to_cartesian(radius, t, theta_of)
        points = np.column_stack([x, y, z])
    return path(camera(points), color, 7)


def play(scene):
    camera = Camera3D(*VIEW)
    if "solid3" not in scene.stage:
        scene.stage.update(solid3=camera.cylinder(0.85), axes3=camera.axes())
        scene.add(*scene.stage.values())
    solid = scene.stage["solid3"]
    r, theta, phi = ValueTracker(R0), ValueTracker(THETA0), ValueTracker(PHI0)

    def place():
        return spherical_to_cartesian(r.get_value(), theta.get_value(), phi.get_value())

    def marker():
        tip = camera.point(*place())
        return VGroup(
            camera.line((0, 0, 0), place(), TEXT, 7),
            Dot(tip, radius=0.11),
            eq("P", size=40).next_to(tip, DR, buff=0.05),
            eq("r", size=44).move_to((tip + camera.centre) / 2 + 0.3 * DR),
        )

    dot = always_redraw(marker)
    readout = always_redraw(
        lambda: column(
            eq(
                "P",
                "=",
                "(",
                "r",
                ",",
                r"\;",
                r"\theta",
                ",",
                r"\;",
                r"\varphi",
                ")",
                size=48,
            ),
            eq("r", "=", german(r.get_value()), size=50),
            eq(
                r"\theta",
                "=",
                german(np.degrees(theta.get_value()), 0),
                r"^\circ",
                size=50,
            ),
            eq(
                r"\varphi",
                "=",
                german(np.degrees(phi.get_value()), 0),
                r"^\circ",
                size=50,
            ),
            top=2.6,
            buff=0.35,
        )
    )
    with scene.say(
        "Die dritte Möglichkeit misst vom Mittelpunkt aus. r ist der Abstand zum Ursprung."
    ):
        scene.play(solid.animate.become(camera.cylinder(0.45)), run_time=1)
        scene.play(FadeIn(dot, readout), run_time=1.2)

    ball = always_redraw(lambda: globe(camera, r.get_value()))
    with scene.say("r konstant ist eine Kugelschale um den Ursprung."):
        scene.play(FadeIn(ball), run_time=1.2)
        scene.play(r.animate.set_value(4.2), run_time=1.2)
        scene.play(r.animate.set_value(R0), run_time=1.2)

    bowl = always_redraw(lambda: cone(camera, theta.get_value()))
    tilt = always_redraw(
        lambda: VGroup(
            arc3(camera, 1.5, 0, theta.get_value(), THETA, phi.get_value()),
            eq(r"\theta", size=46).move_to(
                camera.point(
                    *spherical_to_cartesian(2.2, theta.get_value() / 2, phi.get_value())
                )
            ),
        )
    )
    cases = column(
        eq("0", r"\le", r"\theta", r"\le", r"\pi", size=40),
        eq(r"\theta", "=0,", r"\ \pi", r"\text{: Halbachse}", size=36),
        eq(r"\theta", r"=\pi/2", r"\text{: Ebene}", size=36),
        top=-1.3,
        buff=0.3,
    )
    with scene.say(
        "theta ist der Winkel zur positiven z-Achse. Bei konstantem theta entsteht "
        "normalerweise ein Kegel."
    ):
        scene.play(FadeOut(ball), FadeIn(tilt), run_time=1)
        scene.play(FadeIn(bowl, cases), run_time=1)
        scene.play(theta.animate.set_value(2.5), run_time=2)
        scene.play(theta.animate.set_value(THETA0), run_time=1.6)

    wing = always_redraw(lambda: half_plane(camera, phi.get_value()))
    swing = always_redraw(
        lambda: VGroup(
            arc3(camera, 2.0, 0, phi.get_value(), PHI),
            eq(r"\varphi", size=46).move_to(
                camera.point(
                    2.7 * np.cos(phi.get_value() / 2),
                    2.7 * np.sin(phi.get_value() / 2),
                    -0.4,
                )
            ),
        )
    )
    with scene.say(
        "phi ist derselbe Azimut wie vorher, und phi konstant ist wieder eine Halbebene."
    ):
        scene.play(FadeOut(bowl, cases), FadeIn(wing, swing), run_time=1)
        scene.play(phi.animate.set_value(PHI0 + 1.5), run_time=1.5)
        scene.play(phi.animate.set_value(PHI0), run_time=1.5)

    for moving in (dot, tilt, wing, swing):
        moving.clear_updaters()
    scene.play(FadeOut(readout, swing, tilt, dot, solid), run_time=0.8)

    # look straight at the half plane: it becomes a right triangle
    axes = scene.stage["axes3"]
    shown = ValueTracker(1)
    wing.add_updater(
        lambda m: m.become(half_plane(camera, PHI0)).fade(1 - shown.get_value())
    )
    centre = np.array([-5.0, -0.9, 0])
    with scene.say(
        "Schaut man genau auf diese Halbebene, liegt ein rechtwinkliges Dreieck vor uns."
    ):
        scene.play(FadeOut(axes), run_time=0.6)
        scene.play(
            *camera.to(0, -PHI0, centre, 1.7, run_time=2.5),
            shown.animate(run_time=2.5).set_value(0),
        )
    wing.clear_updaters()

    rho0, z0 = R0 * np.sin(THETA0), R0 * np.cos(THETA0)
    foot, corner, tip = (
        camera.point(0, 0, 0),
        camera.point(0, 0, z0),
        camera.point(*POINT),
    )
    triangle = VGroup(
        DashedLine(foot + 0.8 * DOWN, foot + 2.9 * UP, color=COORD_Z, stroke_width=3),
        eq("z").move_to(foot + 3.2 * UP),
        path([foot, foot + 4.4 * RIGHT], MUTED, 3),
        eq(r"\rho").move_to(foot + 4.7 * RIGHT),
        eq("P", size=40).next_to(tip, UR, buff=0.1),
        Polygon(foot, corner, tip, stroke_width=0).set_fill(TEXT, 0.12),
        path([foot, corner], COORD_Z, 9),
        path([corner, tip], RHO, 9),
        path([foot, tip], TEXT, 8),
        Arc(
            radius=0.7,
            start_angle=PI / 2,
            angle=-THETA0,
            arc_center=foot,
            color=THETA,
            stroke_width=7,
        ),
        eq(r"\theta", size=46).move_to(
            foot + 1.05 * np.array([np.sin(THETA0 / 2), np.cos(THETA0 / 2), 0])
        ),
        eq("z", size=46).next_to((foot + corner) / 2, LEFT, buff=0.2),
        eq(r"\rho", size=46).next_to((corner + tip) / 2, UP, buff=0.2),
        eq("r", size=46).move_to((foot + tip) / 2 + np.array([0.3, -0.3, 0])),
        Dot(tip, radius=0.11),
    )
    split = column(
        eq("z", "=", "r", r"\cos", r"\theta", size=54),
        eq(r"\rho", "=", "r", r"\sin", r"\theta", size=54),
        top=2.2,
    )
    with scene.say(
        "z ist r mal Cosinus theta, und der Abstand zur Achse, rho, ist r mal Sinus theta."
    ):
        scene.play(FadeOut(wing), FadeIn(triangle), run_time=1.5)
        scene.play(FadeIn(split), run_time=1.2)
    scene.wait(2)

    there = column(
        eq("x", "=", "r", r"\sin", r"\theta", r"\cos", r"\varphi", size=50),
        eq("y", "=", "r", r"\sin", r"\theta", r"\sin", r"\varphi", size=50),
        eq("z", "=", "r", r"\cos", r"\theta", size=50),
        top=2.4,
    )
    with scene.say(
        "Setzt man dieses rho in die Formeln der Ebene ein, folgen x, y und z aus r, "
        "theta und phi."
    ):
        scene.play(ReplacementTransform(split, there), run_time=2)
    scene.wait(3)

    back = column(
        eq("r", "=", r"\sqrt{", "x^2", "+", "y^2", "+", "z^2", "}", size=46),
        eq(r"\theta", "=", r"\arccos", r"{", "z", r"\over", "r", r"}", size=46),
        eq(r"\varphi", "=", r"\operatorname{atan2}(", "y", ",\\,", "x", ")", size=46),
        top=2.4,
    )
    with scene.say(
        "Zurück folgt r aus dem Pythagoras im Raum, theta aus dem Arkuscosinus von z "
        "durch r und phi wieder aus atan zwei."
    ):
        scene.play(FadeOut(there), run_time=0.6)
        for row in back:
            scene.play(FadeIn(row, shift=0.2 * UP), run_time=1)
    scene.wait(3)

    singular = column(
        eq(
            "r",
            "=0:",
            r"\ ",
            r"\theta",
            r",\ ",
            r"\varphi",
            r"\text{ unbestimmt}",
            size=36,
        ),
        eq(
            r"\text{auf der }",
            "z",
            r"\text{-Achse: }",
            r"\varphi",
            r"\text{ unbestimmt}",
            size=36,
        ),
        top=-1.4,
        buff=0.3,
    )
    with scene.say(
        "Im Ursprung sind beide Winkel unbestimmt. Auf der übrigen z-Achse ist nur "
        "phi unbestimmt."
    ):
        scene.play(FadeIn(singular), run_time=1)
    scene.wait(1.5)

    # the cylinder as seen in a cut through its axis
    scene.play(FadeOut(back, singular, triangle), run_time=0.8)
    middle = np.array([-3.0, 0.0, 0.0])

    def cut(x, z):
        return middle + np.array([x, z, 0]) * UNIT * 1.25

    section = Polygon(
        cut(-R, -H / 2),
        cut(R, -H / 2),
        cut(R, H / 2),
        cut(-R, H / 2),
        color=TEXT,
        stroke_width=3,
    ).set_fill(SURFACE, 0.5)
    spine = DashedLine(cut(0, -3.6), cut(0, 3.6), color=COORD_Z, stroke_width=3)
    angle = ValueTracker(0.001)

    def ray():
        t = angle.get_value()
        reach = float(cylinder_reach(t, R, H))
        end = cut(reach * np.sin(t), reach * np.cos(t))
        color = RHO if EDGE < t < PI - EDGE else COORD_Z
        arc = Arc(
            radius=0.6, start_angle=PI / 2, angle=-t, arc_center=middle, color=THETA
        )
        return VGroup(
            arc.set_stroke(width=7),
            eq(r"\theta", size=44).move_to(
                middle + 0.95 * np.array([np.sin(t / 2), np.cos(t / 2), 0])
            ),
            path([middle, end], color, 8),
            Dot(end, radius=0.1, color=color),
        )

    beam = always_redraw(ray)

    def trail():
        t = np.linspace(0.001, angle.get_value(), 200)
        reach = cylinder_reach(t, R, H)
        return path(
            [cut(a, b) for a, b in zip(reach * np.sin(t), reach * np.cos(t))], THETA, 6
        )

    traced = always_redraw(trail)
    with scene.say(
        "Und der Zylinder? Im Längsschnitt sieht man: Wie weit ein Strahl vom "
        "Mittelpunkt bis zur Oberfläche läuft, hängt von theta ab."
    ):
        scene.play(FadeIn(section, spine), run_time=1)
        scene.play(FadeIn(traced, beam), run_time=0.6)
        scene.play(angle.animate.set_value(PI - 0.001), run_time=6, rate_func=linear)

    edge = VGroup(
        *[
            DashedLine(middle, cut(R, sign * H / 2), color=MUTED, stroke_width=3)
            for sign in (1, -1)
        ]
    )
    cases = column(
        words("Deckel und Boden:", 32, COORD_Z),
        eq("r", r"\le", r"\dfrac{h/2}{|\cos\theta|}", size=48),
        words("Mantel:", 32, RHO),
        eq("r", r"\le", r"\dfrac{R}{\sin\theta}", size=48),
        words("Grenze an der Kante:", 32, MUTED),
        eq(r"\tan", r"\theta", r"=\pm\dfrac{2R}{h}", size=44),
        top=3.0,
        buff=0.3,
    )
    with scene.say(
        "Trifft er Deckel oder Boden, ist r höchstens die halbe Höhe durch den Betrag"
        " von Cosinus theta. Trifft er den Mantel, ist es R durch Sinus theta. Beide "
        "Grenzen gelten gleichzeitig, entscheidend ist die kleinere. An der Kante "
        "sind sie gleich."
    ):
        scene.play(FadeIn(edge), run_time=0.8)
        for first in (0, 2, 4):
            scene.play(FadeIn(cases[first : first + 2], shift=0.2 * UP), run_time=1)
            scene.wait(1.5)
    scene.wait(2.5)

    with scene.say(
        "Für diesen Körper sind Kugelkoordinaten also die umständlichste Wahl."
    ):
        scene.play(angle.animate.set_value(EDGE), run_time=2)

    for moving in (beam, traced):
        moving.clear_updaters()
    scene.clear(run_time=0.8)
    scene.stage.clear()
