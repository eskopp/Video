from common import *

TITLE = "Kartesische Koordinaten im Raum"
VIEW = (0.42, -0.6, np.array([-2.9, -0.2, 0]), 0.82)


def point_with_drops(camera, x, y, z):
    foot = camera.point(x, y, 0)
    tip = camera.point(x, y, z)
    return VGroup(
        DashedLine(foot, tip, color=COORD_Z, stroke_width=4),
        DashedLine(foot, camera.point(x, 0, 0), color=TEXT, stroke_width=2),
        DashedLine(foot, camera.point(0, y, 0), color=TEXT, stroke_width=2),
        Dot(tip, radius=0.11),
        eq("P", size=40).next_to(tip, UL, buff=0.08),
    )


def planes(camera, x, y, z):
    s, t = 4.4, H / 2
    return (
        camera.sheet([(x, -s, -t), (x, s, -t), (x, s, t), (x, -s, t)], COORD_X),
        camera.sheet([(-s, y, -t), (s, y, -t), (s, y, t), (-s, y, t)], COORD_Y),
        camera.sheet([(-s, -s, z), (s, -s, z), (s, s, z), (-s, s, z)], COORD_Z),
    )


def play(scene):
    camera = Camera3D()
    solid = always_redraw(lambda: camera.cylinder(1))
    scene.play(FadeIn(solid), run_time=0.8)
    opacity = ValueTracker(1)
    solid.clear_updaters()
    solid.add_updater(lambda m: m.become(camera.cylinder(opacity.get_value())))

    with scene.say(
        "Bisher lagen alle Punkte in einer Ebene. Kippen wir den Blick zurück, hat der "
        "Zylinder wieder eine Höhe."
    ):
        scene.play(
            *camera.to(*VIEW, run_time=3.5),
            opacity.animate(run_time=3.5).set_value(0.38),
        )

    axes = always_redraw(camera.axes)
    x, y, z = (ValueTracker(v) for v in POINT)

    def place():
        return x.get_value(), y.get_value(), z.get_value()

    dot = always_redraw(lambda: point_with_drops(camera, *place()))
    readout = always_redraw(
        lambda: column(
            eq("P", "=", "(", "x", ",", r"\;", "y", ",", r"\;", "z", ")", size=48),
            eq("x", "=", german(x.get_value()), size=52),
            eq("y", "=", german(y.get_value()), size=52),
            eq("z", "=", german(z.get_value()), size=52),
            top=2.4,
        )
    )
    with scene.say(
        "Eine dritte Achse, die z-Achse, steht senkrecht auf den beiden anderen. Jeder "
        "Punkt des Raums hat jetzt drei Zahlen."
    ):
        scene.play(FadeIn(axes), run_time=1.5)
        scene.play(FadeIn(dot, readout), run_time=1.2)

    walls = [always_redraw(lambda i=i: planes(camera, *place())[i]) for i in range(3)]
    with scene.say(
        "Hält man eine der drei Zahlen fest, entsteht eine Ebene. x konstant, y konstant "
        "und z konstant: Die drei Ebenen schneiden sich genau in P."
    ):
        for wall in walls:
            scene.play(FadeIn(wall), run_time=1.4)
            scene.add(dot)

    with scene.say("Verschiebt man eine Ebene, wandert der Punkt mit."):
        for tracker, value, back in ((x, -2.0, POINT[0]), (z, -1.5, POINT[2])):
            scene.play(tracker.animate.set_value(value), run_time=1.6)
            scene.play(tracker.animate.set_value(back), run_time=1.2)
        scene.play(camera.turn.animate(run_time=3).set_value(-0.9))
        scene.play(camera.turn.animate(run_time=2).set_value(VIEW[1]))

    for moving in (solid, axes, dot, *walls):
        moving.clear_updaters()
    scene.play(FadeOut(*walls, readout), run_time=0.8)
    scene.stage.update(solid3=solid, axes3=axes, dot3=dot)
