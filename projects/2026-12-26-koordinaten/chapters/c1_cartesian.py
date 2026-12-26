from common import *

TITLE = "Kartesische Koordinaten in der Ebene"


def play(scene):
    camera = Camera3D(0.38, -0.7, ORIGIN)
    solid = always_redraw(camera.cylinder)
    with scene.say(
        "Hier ist ein Zylinder. Er wird sich den ganzen Film über nicht verändern. "
        "Ändern wird sich nur, wie wir ihn beschreiben."
    ):
        scene.play(FadeIn(solid, scale=0.9), run_time=1.2)
        scene.play(camera.turn.animate.set_value(0.25), run_time=5)

    with scene.say(
        "Wir schauen von oben auf seine Grundfläche. Sie ist ein Kreis mit dem Radius vier."
    ):
        scene.play(*camera.to(PI / 2, 0, CENTRE, 1, run_time=3.5))
    solid.clear_updaters()

    axes = plane_axes()
    upright, level = uprights(0), levels()
    with scene.say(
        "Um jeden Punkt darauf zu benennen, legen wir zwei Achsen an, die senkrecht "
        "aufeinander stehen: die x-Achse und die y-Achse."
    ):
        scene.play(*[GrowArrow(a) for a in axes[0]], FadeIn(axes[1]), run_time=1.5)
        scene.play(
            LaggedStart(*[Create(line) for line in [*upright, *level]]), run_time=2.5
        )

    px, py = ValueTracker(POINT[0]), ValueTracker(POINT[1])
    dot = always_redraw(lambda: dot_at(px.get_value(), py.get_value()))
    drop = always_redraw(lambda: legs(px.get_value(), py.get_value()))
    readout = always_redraw(
        lambda: column(
            eq("P", "=", "(", "x", ",", r"\;", "y", ")", size=50),
            eq("x", "=", german(px.get_value()), size=56),
            eq("y", "=", german(py.get_value()), size=56),
            top=2.0,
        )
    )
    with scene.say(
        "Ein Punkt P bekommt zwei Zahlen: wie weit er in x-Richtung liegt und wie weit "
        "in y-Richtung."
    ):
        scene.play(FadeIn(dot, scale=2), run_time=0.7)
        scene.play(Create(drop), run_time=1.5)
        scene.play(FadeIn(readout), run_time=0.8)

    quadrants = VGroup(
        *[
            words(name, 40, MUTED).move_to(at(sx * 2.1, sy * 2.6))
            for name, sx, sy in (
                ("I", 1, 1),
                ("II", -1, 1),
                ("III", -1, -1),
                ("IV", 1, -1),
            )
        ]
    )
    with scene.say(
        "Bewegt sich der Punkt, ändern sich diese Zahlen. Ihre Vorzeichen verraten, in "
        "welchem der vier Viertel er liegt."
    ):
        scene.play(FadeIn(quadrants), run_time=0.6)
        for x, y in ((-2.4, 1.8), (-2.4, -1.8), (2.4, -1.8), POINT[:2]):
            scene.play(px.animate.set_value(x), py.animate.set_value(y), run_time=1.5)

    scene.play(FadeOut(quadrants, readout), run_time=0.6)
    for moving in (dot, drop):
        moving.clear_updaters()
    scene.stage.update(solid=solid, axes=axes, upright=upright, level=level)
    scene.stage.update(dot=dot, drop=drop)
