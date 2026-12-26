from common import *

TITLE = "Umrechnungen in der Ebene"
PHI0 = np.arctan2(POINT[1], POINT[0])
X, Y = POINT[:2]


def square(a, b, color):
    """The square on the side a-b, on the right side when walking from a to b."""
    a, b = np.array(a), np.array(b)
    side = b - a
    out = np.array([side[1], -side[0]])
    corners = [a, b, b + out, a + out]
    return Polygon(*[at(*c) for c in corners], color=color, stroke_width=3).set_fill(
        color, 0.3
    )


def play(scene):
    base = VGroup(disk(), plane_axes(), uprights(1).set_stroke(opacity=0.25))
    shape = VGroup(legs(X, Y), radius_arrow(3, PHI0), angle_arc(PHI0), dot_at(X, Y))
    scene.play(FadeIn(base, shape), run_time=1)

    cos = column(
        eq(r"\cos", r"\varphi", "=", r"{", "x", r"\over", r"\rho", r"}", size=50),
        eq(r"\sin", r"\varphi", "=", r"{", "y", r"\over", r"\rho", r"}", size=50),
        top=2.4,
    )
    solved = column(
        eq("x", "=", r"\rho", r"\cos", r"\varphi", size=54),
        eq("y", "=", r"\rho", r"\sin", r"\varphi", size=54),
        top=2.4,
    )
    with scene.say(
        "Damit können wir umrechnen. Aus Cosinus phi gleich x durch rho folgt: x ist rho "
        "mal Cosinus phi. Und genauso ist y gleich rho mal Sinus phi."
    ):
        scene.play(FadeIn(cos), run_time=1)
        scene.wait(2)
        scene.play(ReplacementTransform(cos, solved), run_time=1.8)

    numbers = column(
        eq("x", "=", "3", r"\cdot", "0{,}8", "=", "2{,}4", size=46),
        eq("y", "=", "3", r"\cdot", "0{,}6", "=", "1{,}8", size=46),
        top=0.0,
        buff=0.3,
    )
    with scene.say(
        "Für unseren Punkt: drei mal null Komma acht ist zwei Komma vier, und drei mal "
        "null Komma sechs ist eins Komma acht."
    ):
        scene.play(FadeIn(numbers, shift=0.2 * UP), run_time=1)

    squares = VGroup(
        square((0, 0), (X, 0), COORD_X),
        square((X, 0), (X, Y), COORD_Y),
        square((X, Y), (0, 0), RHO),
    )
    pythagoras = column(
        eq(r"\rho^2", "=", "x^2", "+", "y^2", size=54),
        eq(r"\rho", "=", r"\sqrt{", "x^2", "+", "y^2", "}", size=54),
        top=2.4,
    )
    with scene.say(
        "Zurück geht es mit dem Satz des Pythagoras. Die Quadrate über x und y sind "
        "zusammen so groß wie das Quadrat über rho."
    ):
        scene.play(FadeOut(solved, numbers), run_time=0.6)
        scene.play(
            LaggedStart(*[FadeIn(s) for s in squares], lag_ratio=0.6), run_time=2.5
        )
        scene.play(FadeIn(pythagoras), run_time=1)

    mirror = VGroup(
        DashedLine(at(-3.6, -2.7), at(3.6, 2.7), color=TEXT, stroke_width=3),
        path([at(0, 0), at(-X, -Y)], RHO, 8),
        dot_at(-X, -Y, "Q"),
    )
    same = column(
        eq(r"\tan", r"\varphi", "=", r"{", "y", r"\over", "x", r"}", size=50),
        eq("P:", r"{", "1{,}8", r"\over", "2{,}4", r"}", "=", "0{,}75", size=44),
        eq("Q:", r"{", "-1{,}8", r"\over", "-2{,}4", r"}", "=", "0{,}75", size=44),
        top=2.9,
        buff=0.3,
    )
    with scene.say(
        "Beim Winkel ist Vorsicht nötig. Der Quotient y durch x liefert den Tangens, "
        "aber ein Punkt und sein am Ursprung gespiegelter Punkt haben denselben "
        "Quotienten."
    ):
        scene.play(FadeOut(squares, pythagoras), run_time=0.6)
        scene.play(FadeIn(mirror), run_time=1.2)
        scene.play(FadeIn(same), run_time=1)

    wrong = column(
        eq(r"\arctan", "0{,}75", r"\approx", r"36{,}9^\circ", size=46),
        words(r"richtig für $P$, falsch für $Q$", 34, WRONG),
        top=-1.6,
        buff=0.25,
    )
    with scene.say(
        "Der Arkustangens antwortet für beide mit etwa siebenunddreißig Grad. Für Q ist "
        "das falsch: Sein Winkel ist minus hundertdreiundvierzig Grad."
    ):
        scene.play(FadeIn(wrong), run_time=1)
        turn = Arc(
            radius=1.0, angle=PHI0 - PI, arc_center=at(0, 0), color=PHI, stroke_width=7
        )
        value = eq(r"-143^\circ", size=36).move_to(at(1.0, -1.9))
        scene.play(Create(turn), FadeIn(value), run_time=1.5)

    corners = VGroup()
    for content, x, y in (
        (r"\arctan\tfrac{y}{x}", 2.0, 2.3),
        (r"\arctan\tfrac{y}{x}+\pi", -2.0, 2.3),
        (r"\arctan\tfrac{y}{x}-\pi", -2.0, -2.3),
        (r"\arctan\tfrac{y}{x}", 2.0, -2.3),
    ):
        label = eq(content, size=32).move_to(at(x, y))
        plate = BackgroundRectangle(
            label, color=BACKGROUND, fill_opacity=0.9, buff=0.08
        )
        corners.add(VGroup(plate, label))
    atan = column(
        eq(r"\varphi", "=", r"\operatorname{atan2}(", "y", ",\\,", "x", ")", size=56),
        top=2.2,
    )
    with scene.say(
        "Die Funktion atan zwei bekommt deshalb y und x einzeln und erkennt an den "
        "Vorzeichen den Quadranten. Rechts gilt der Arkustangens direkt, links oben "
        "kommt pi dazu, links unten wird pi abgezogen."
    ):
        scene.play(FadeOut(mirror, turn, value, same, wrong, shape), run_time=0.8)
        scene.play(FadeIn(atan), run_time=1)
        scene.play(
            LaggedStart(*[FadeIn(c) for c in corners], lag_ratio=0.8), run_time=4
        )

    special = column(
        eq("x=0,\\ ", "y", ">0:\\quad", r"\varphi", r"=+\tfrac{\pi}{2}", size=40),
        eq("x=0,\\ ", "y", "<0:\\quad", r"\varphi", r"=-\tfrac{\pi}{2}", size=40),
        eq("x=y=0:", r"\quad\text{kein Winkel, per Konvention }", "0", size=36),
        eq(r"-\pi<", r"\varphi", r"\le\pi", size=44),
        top=0.8,
        buff=0.4,
    )
    with scene.say(
        "Auf der y-Achse, wo x null ist, ergibt sich plus oder minus neunzig Grad. Im"
        " Ursprung ist der Winkel nicht definiert, auch wenn viele Programme dort "
        "null liefern. Außerhalb des Ursprungs liefert atan zwei einen Winkel "
        "zwischen minus pi und pi."
    ):
        for row in special:
            scene.play(FadeIn(row, shift=0.2 * UP), run_time=0.8)
            scene.wait(1)

    scene.clear(run_time=0.8)
