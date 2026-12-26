from common import *

TITLE = "Vergleich"


def play(scene):
    centres = [np.array([x, 1.3, 0]) for x in (-4.7, 0, 4.7)]
    cameras = [Camera3D(0.42, -0.6, c, 0.65) for c in centres]
    solids = VGroup(*[camera.cylinder(1) for camera in cameras])
    with scene.say("Dreimal derselbe Zylinder."):
        scene.play(
            LaggedStart(*[FadeIn(s, scale=0.9) for s in solids], lag_ratio=0.3),
            run_time=2,
        )

    def under(index, name, *rows):
        group = VGroup(words(name, 34, MUTED), *rows).arrange(DOWN, buff=0.3)
        if group.width > 4.4:
            group.scale_to_fit_width(4.4)
        return group.move_to([centres[index][0], 0, 0]).align_to([0, -0.9, 0], UP)

    cartesian = under(
        0,
        "kartesisch",
        eq("x^2", "+", "y^2", r"\le", "R^2", size=42),
        eq(r"|", "z", r"|", r"\le", r"\tfrac{h}{2}", size=42),
    )
    cylindrical = under(
        1,
        "Zylinderkoordinaten",
        eq(r"\rho", r"\le", "R", size=42),
        eq(r"|", "z", r"|", r"\le", r"\tfrac{h}{2}", size=42),
    )
    spherical = under(
        2,
        "Kugelkoordinaten",
        eq("r", r"\sin", r"\theta", r"\le", "R", size=42),
        eq("r", r"|\cos", r"\theta", r"|", r"\le", r"\tfrac{h}{2}", size=42),
    )
    with scene.say(
        "Kartesisch: x Quadrat plus y Quadrat höchstens R Quadrat, und z zwischen Boden "
        "und Deckel."
    ):
        scene.play(FadeIn(cartesian, shift=0.2 * UP), run_time=1)
    with scene.say("In Zylinderkoordinaten reichen zwei ganz einfache Grenzen."):
        scene.play(FadeIn(cylindrical, shift=0.2 * UP), run_time=1)
    with scene.say(
        "In Kugelkoordinaten mischen sich Abstand und Winkel. Dafür wäre dort eine Kugel "
        "nur eine einzige Zeile: r höchstens R."
    ):
        scene.play(FadeIn(spherical, shift=0.2 * UP), run_time=1)
    with scene.say(
        "Der Körper ändert sich nie. Gute Koordinaten sind die, die zu seiner Form passen."
    ):
        turning = [ValueTracker(-0.6)]

        def spin(group, alpha):
            for camera, old in zip(cameras, group):
                camera.turn.set_value(-0.6 + alpha * 1.2)
                old.become(camera.cylinder(1))

        scene.play(UpdateFromAlphaFunc(solids, spin), run_time=6)
    message = words("Gleicher Körper, unterschiedliche mathematische Beschreibung.", 40)
    scene.play(Write(message.move_to([0, -3.35, 0])), run_time=2)
    scene.wait(3)
    scene.play(FadeOut(*scene.mobjects), run_time=1.2)
