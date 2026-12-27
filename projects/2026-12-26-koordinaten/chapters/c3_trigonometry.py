from common import *

TITLE = "Sinus, Cosinus und Tangens"
PHI0 = np.arctan2(POINT[1], POINT[0])

ORIGIN_CIRCLE = np.array([-4.4, 0.0, 0.0])
AMPLITUDE = 1.75
START, END = -1.7, 6.3


def triangle(rho):
    x, y = polar_to_cartesian(rho, PHI0)
    area = Polygon(at(0, 0), at(x, 0), at(x, y), stroke_width=0)
    area.set_fill(RHO, 0.18)
    group = VGroup(area, path([at(0, 0), at(x, 0)], COORD_X, 9))
    group.add(path([at(x, 0), at(x, y)], COORD_Y, 9))
    group.add(path([at(0, 0), at(x, y)], RHO, 8))
    group.add(eq("x", size=46).next_to(at(x / 2, 0), DOWN, buff=0.18))
    group.add(eq("y", size=46).next_to(at(x, y / 2), RIGHT, buff=0.18))
    group.add(eq(r"\rho", size=46).move_to(at(x / 2, y / 2) + np.array([-0.2, 0.3, 0])))
    group.add(angle_arc(PHI0))
    group.add(Dot(at(x, y), radius=0.11, color=TEXT))
    return group


def on_circle(phi):
    return ORIGIN_CIRCLE + AMPLITUDE * np.array([np.cos(phi), np.sin(phi), 0])


def graph_x(phi):
    return START + (END - START) * phi / TAU


def curve(function, upto, color):
    """The graph from 0 to upto; it breaks where the value leaves the picture."""
    group, piece = VGroup(), []
    for phi in np.linspace(0, upto, max(2, int(upto * 120))):
        value = function(phi)
        if abs(value) <= 1.22:
            piece.append([graph_x(phi), AMPLITUDE * value, 0])
        elif len(piece) > 1:
            group.add(path(piece, color, 5))
            piece = []
        else:
            piece = []
    if len(piece) > 1:
        group.add(path(piece, color, 5))
    return group


def play(scene):
    if "solid" not in scene.stage:
        scene.add(disk(), plane_axes(), uprights(1), rays(1))
        scene.add(radius_arrow(3, PHI0), angle_arc(PHI0), dot_at(*POINT[:2]))

    rho = ValueTracker(3)
    shape = always_redraw(lambda: triangle(rho.get_value()))
    with scene.say(
        "Wie hängen die beiden Beschreibungen zusammen? In der Figur steckt ein "
        "rechtwinkliges Dreieck. Im ersten Quadranten ist x die Ankathete von phi, y "
        "die Gegenkathete, und rho die Hypotenuse."
    ):
        scene.clear(*scene.mobjects[:2], run_time=0.8)
        scene.play(FadeIn(shape), run_time=1.5)

    def ratio(top, bottom, value):
        return eq(r"{", top, r"\over", bottom, r"}", "=", german(value, 2), size=50)

    ratios = column(
        ratio("y", r"\rho", 0.6),
        ratio("x", r"\rho", 0.8),
        ratio("y", "x", 0.75),
        top=2.2,
    )
    with scene.say(
        "Vergrößert man das Dreieck, wachsen alle Seiten im selben Verhältnis. Die "
        "Quotienten bleiben gleich, sie hängen nur vom Winkel ab."
    ):
        scene.play(FadeIn(ratios), run_time=1)
        for value in (1.6, 4, 3):
            scene.play(rho.animate.set_value(value), run_time=1.6)

    names = column(
        eq(r"\sin", r"\varphi", "=", r"{", "y", r"\over", r"\rho", r"}", size=50),
        eq(r"\cos", r"\varphi", "=", r"{", "x", r"\over", r"\rho", r"}", size=50),
        eq(r"\tan", r"\varphi", "=", r"{", "y", r"\over", "x", r"}", size=50),
        top=2.2,
    )
    with scene.say("Diese drei Quotienten heißen Sinus, Cosinus und Tangens."):
        scene.play(FadeOut(ratios, shift=0.3 * UP), run_time=0.6)
        scene.play(FadeIn(names, shift=0.3 * UP), run_time=1)

    phi = ValueTracker(PHI0)
    circle = Circle(radius=AMPLITUDE, color=MUTED, stroke_width=3).move_to(
        ORIGIN_CIRCLE
    )
    cross = VGroup(
        path([ORIGIN_CIRCLE + 2.2 * LEFT, ORIGIN_CIRCLE + 2.2 * RIGHT], MUTED, 2),
        path([ORIGIN_CIRCLE + 2.2 * DOWN, ORIGIN_CIRCLE + 2.2 * UP], MUTED, 2),
    )

    def spoke():
        angle = phi.get_value()
        tip = on_circle(angle)
        foot = np.array([tip[0], 0, 0])
        arc = Arc(radius=0.4, angle=angle % TAU, arc_center=ORIGIN_CIRCLE, color=PHI)
        return VGroup(
            arc.set_stroke(width=6),
            path([ORIGIN_CIRCLE, tip], RHO, 5),
            path([ORIGIN_CIRCLE, foot], COORD_X, 8),
            path([foot, tip], COORD_Y, 8),
            Dot(tip, radius=0.1),
        )

    pointer = always_redraw(spoke)
    values = always_redraw(
        lambda: VGroup(
            eq(r"\cos", r"\varphi", "=", german(np.cos(phi.get_value()), 2), size=36),
            eq(r"\sin", r"\varphi", "=", german(np.sin(phi.get_value()), 2), size=36),
        )
        .arrange(DOWN, buff=0.2)
        .move_to(ORIGIN_CIRCLE + 3.1 * DOWN)
    )
    with scene.say(
        "Setzt man rho gleich eins, werden Sinus und Cosinus direkt zu Koordinaten. "
        "Cosinus phi ist der x-Wert, Sinus phi der y-Wert des Punktes auf dem Einheitskreis."
    ):
        scene.clear(run_time=0.8)
        scene.play(FadeIn(cross, circle, pointer, values), run_time=1.2)
        scene.play(phi.animate.set_value(PI / 3), run_time=2)
        scene.play(phi.animate.set_value(0.001), run_time=1.5)

    axis = VGroup(
        path([[START, 0, 0], [END + 0.3, 0, 0]], MUTED, 2),
        path([[START, -2.2, 0], [START, 2.2, 0]], MUTED, 2),
    )
    for quarter, name in enumerate(
        (r"90^\circ", r"180^\circ", r"270^\circ", r"360^\circ"), 1
    ):
        x = graph_x(quarter * PI / 2)
        axis.add(path([[x, -0.1, 0], [x, 0.1, 0]], MUTED, 3))
        axis.add(eq(name, size=36).move_to([x, -2.45, 0]))

    def title(*parts):
        return eq(*parts, size=48).move_to([2.3, 3.1, 0])

    def run(function, color, seconds, lead=True):
        trace = always_redraw(lambda: curve(function, phi.get_value(), color))
        extra = []
        if lead:

            def link():
                angle = phi.get_value()
                end = [graph_x(angle), AMPLITUDE * function(angle), 0]
                return DashedLine(on_circle(angle), end, color=MUTED, stroke_width=2)

            extra = [always_redraw(link)]
        scene.add(trace, *extra)
        scene.play(
            phi.animate.set_value(TAU - 0.001), run_time=seconds, rate_func=linear
        )
        trace.clear_updaters()
        scene.remove(*extra)
        return trace

    sine_name = title(r"\sin", r"\varphi")
    with scene.say(
        "Läuft der Punkt einmal um den Kreis, zeichnet seine Höhe die Sinuskurve."
    ):
        scene.play(FadeIn(axis, sine_name), run_time=0.8)
        sine = run(np.sin, COORD_Y, 6)

    cosine_name = title(r"\cos", r"\varphi")
    with scene.say(
        "Seine x-Koordinate, mit Vorzeichen, zeichnet die Cosinuskurve. Sie ist "
        "dieselbe Welle, um neunzig Grad verschoben."
    ):
        phi.set_value(0.001)
        scene.play(
            sine.animate.set_stroke(opacity=0.3),
            ReplacementTransform(sine_name, cosine_name),
        )
        cosine = run(np.cos, COORD_X, 5, lead=False)

    phi.set_value(0.001)
    tangent_line = path(
        [ORIGIN_CIRCLE + [AMPLITUDE, -2.3, 0], ORIGIN_CIRCLE + [AMPLITUDE, 2.3, 0]],
        MUTED,
        2,
    )

    def segment():
        angle = phi.get_value()
        height = np.clip(AMPLITUDE * np.tan(angle), -2.2, 2.2)
        foot = ORIGIN_CIRCLE + [AMPLITUDE, 0, 0]
        end = foot + [0, height, 0]
        start = ORIGIN_CIRCLE if np.cos(angle) > 0 else on_circle(angle)
        return VGroup(path([start, end], TEXT, 2, 0.6), path([foot, end], WRONG, 8))

    piece = always_redraw(segment)
    tangent_name = title(
        r"\tan",
        r"\varphi",
        "=",
        r"{",
        r"\sin",
        r"\varphi",
        r"\over",
        r"\cos",
        r"\varphi",
        r"}",
    )
    with scene.say(
        "Der Tangens ist das Verhältnis der beiden. Man sieht ihn als Abschnitt auf der "
        "Tangente rechts am Kreis."
    ):
        scene.play(
            FadeOut(values, sine, cosine),
            ReplacementTransform(cosine_name, tangent_name),
            FadeIn(tangent_line, piece),
            run_time=1.2,
        )
        scene.play(phi.animate.set_value(np.radians(50)), run_time=2)
        scene.play(phi.animate.set_value(0.001), run_time=1.5)

    poles = VGroup(
        *[
            DashedLine(
                [graph_x(a), -2.2, 0], [graph_x(a), 2.2, 0], color=WRONG, stroke_width=2
            )
            for a in (PI / 2, 3 * PI / 2)
        ]
    )
    with scene.say(
        "Nähert sich phi neunzig Grad, wird dieser Abschnitt beliebig lang. Dort ist der "
        "Tangens nicht definiert, und danach kommt er von unten zurück. Er wiederholt "
        "sich schon nach hundertachtzig Grad."
    ):
        scene.play(FadeIn(poles), run_time=0.8)
        run(np.tan, WRONG, 10, lead=False)

    scene.clear(run_time=0.8)
    scene.stage.clear()
