"""Christmas supermoon 2026. All distances in km, see ../sources.md."""

import math

import stage

FULL_MOON = 356_742
FARTHEST_2026 = 406_134
PERIGEE = 356_648
APOGEE = 406_400
EARTH_RADIUS = 6_371
MOON_RADIUS = 1_737
SUN_RADIUS = 695_700
SUN_DISTANCE = 147_200_000
ECLIPTIC_LATITUDE = 3.89


def intro(scene):
    stage.stars(scene)
    view = stage.camera(scene, (0, -14, 0))
    moon = stage.moon(scene, 1.5)
    stage.sun(scene, (-0.5, -1, 0.2))
    stage.caption(view, "Der Weihnachts-Supermond", 0, -0.55, 0.09)
    stage.caption(view, "24. Dezember 2026", 0, -0.76, 0.05, stage.GOLD)

    def update(progress):
        moon.location.z = 0.9
        moon.rotation_euler.z = -0.25 + 0.25 * progress
        view.location.y = -15 + 2.5 * stage.smooth(progress)

    return update


def surface(scene):
    stage.stars(scene, 0.4)
    view = stage.camera(scene, (0, -12, 0))
    moon = stage.moon(scene, 2.0, (1.3, 0, 0))
    light = stage.sun(scene, (1, -0.2, 0))
    stage.caption(view, "Vollmond", -0.9, 0.3, 0.075, align="LEFT")
    stage.caption(
        view, "24. Dezember, 2:28 Uhr MEZ", -0.9, 0.12, 0.042, stage.GOLD, "LEFT"
    )
    stage.caption(view, "356 742 km entfernt", -0.9, -0.06, 0.042, align="LEFT")
    stage.caption(
        view, "Entfernung von Erdmitte\nzu Mondmitte", -0.9, -0.25, 0.028, align="LEFT"
    )

    def update(progress):
        angle = math.radians(80 - 76 * stage.smooth(progress * 1.25))
        stage.aim_sun(light, (math.sin(angle), -math.cos(angle), 0.07))
        moon.rotation_euler.z = -0.12 + 0.24 * progress

    return update


def orbit(scene):
    scale = 1 / 50_000
    a = (PERIGEE + APOGEE) / 2 * scale
    e = (APOGEE - PERIGEE) / (APOGEE + PERIGEE)
    b = a * math.sqrt(1 - e * e)
    center = -a * e

    def position(anomaly):
        return (center + a * math.cos(anomaly), b * math.sin(anomaly), 0)

    stage.stars(scene, 0.25)
    view = stage.camera(scene, (center, -18, 33), (center, -0.5, 0), lens=50)
    stage.sun(scene, (-1, -0.6, 0.5))
    earth_map = stage.textured("earth_december.jpg", glow=0.6)
    earth = stage.sphere(scene, 3 * EARTH_RADIUS * scale, earth_map)
    moon = stage.moon(scene, 3 * MOON_RADIUS * scale, glow=0.6)
    ring = [position(math.tau * i / 360) for i in range(360)]
    stage.line(scene, ring, stage.BLUE, 0.04, closed=True)
    stage.line(scene, [position(math.pi), position(0)], (0.12, 0.14, 0.18), 0.02)
    for anomaly in (0, math.pi):
        dot = stage.sphere(scene, 0.09, stage.material(stage.GOLD))
        dot.location = position(anomaly)
    stage.caption(
        view, "Die Mondbahn\nist eine Ellipse", -0.93, 0.74, 0.05, align="LEFT"
    )
    stage.caption(view, "Perigäum (erdnah)\n356 648 km", 0.79, 0.12, 0.033, stage.GOLD)
    stage.caption(view, "Apogäum (erdfern)\n406 400 km", -0.79, 0.12, 0.033)
    stage.caption(
        view,
        "Bahn maßstäblich,\nErde und Mond dreifach vergrößert",
        -0.93,
        -0.78,
        0.027,
        align="LEFT",
    )
    note = stage.caption(
        view,
        "Perigäum:\n24. Dezember, 9:30 Uhr MEZ,\nrund 7 Stunden nach Vollmond",
        0.93,
        -0.74,
        0.03,
        stage.GOLD,
        "RIGHT",
    )

    def update(progress):
        mean = math.tau * (stage.smooth(progress * 1.3) - 1)
        anomaly = mean
        for _ in range(8):
            anomaly = mean + e * math.sin(anomaly)
        moon.location = position(anomaly)
        moon.rotation_euler.z = anomaly - math.pi / 2
        earth.rotation_euler.z = 2 * progress
        stage.show(note, progress > 0.72)

    return update


def size(scene):
    stage.stars(scene, 0.25)
    view = stage.camera(scene, (0, -60, 0), lens=150)
    stage.sun(scene, (-0.15, -1, 0.1))
    large = 2.0
    small = large * FULL_MOON / FARTHEST_2026
    stage.moon(scene, small, (-3.4, 0, 0))
    stage.moon(scene, large, (3.4, 0, 0))
    outline = [
        (
            small * math.cos(math.tau * i / 180),
            -2.2,
            small * math.sin(math.tau * i / 180),
        )
        for i in range(180)
    ]
    ghost = stage.line(scene, outline, stage.BLUE, 0.035, closed=True)
    stage.caption(view, "31. Mai 2026\n406 134 km", -0.47, -0.66, 0.04)
    stage.caption(view, "24. Dezember 2026\n356 742 km", 0.47, -0.66, 0.04, stage.GOLD)
    stage.caption(view, "Fernster und nächster Vollmond des Jahres", 0, 0.82, 0.05)
    result = stage.caption(
        view, "14 % größerer Durchmesser, rund 30 % mehr Licht", 0, -0.89, 0.04
    )

    def update(progress):
        travel = stage.smooth((progress - 0.35) / 0.3)
        # The perspective shrinks the outline's distance to the camera slightly.
        ghost.scale = (0.963, 1, 0.963)
        ghost.location.x = -3.4 * 0.963 + 6.8 * 0.963 * travel
        stage.show(ghost, progress > 0.3)
        stage.show(result, progress > 0.66)

    return update


def shadow(scene):
    scale = 1 / 30_000
    distance = FULL_MOON * scale
    offset = distance * math.tan(math.radians(ECLIPTIC_LATITUDE))
    start, end = -distance / 2, distance / 2

    def cone(length, spread):
        near = EARTH_RADIUS * scale
        far = (EARTH_RADIUS + spread * length / scale) * scale
        return [
            (start, 0, near),
            (start + length, 0, far),
            (start + length, 0, -far),
            (start, 0, -near),
        ]

    stage.stars(scene, 0.2)
    view = stage.camera(scene, (0, -30, 0), lens=64)
    stage.sun(scene, (-1, -0.45, 0))
    reach = distance * 1.12
    penumbra = (SUN_RADIUS + EARTH_RADIUS) / SUN_DISTANCE
    umbra = -(SUN_RADIUS - EARTH_RADIUS) / SUN_DISTANCE
    soft = stage.material((0.12, 0.2, 0.4), alpha=0.35)
    core = stage.material((0.35, 0.08, 0.03), alpha=0.85)
    stage.polygon(scene, [(x, 0.02, z) for x, _, z in cone(reach, penumbra)], soft)
    stage.polygon(scene, cone(reach, umbra), core)
    earth_map = stage.textured("earth_december.jpg", glow=0.1)
    stage.sphere(scene, EARTH_RADIUS * scale, earth_map, (start, -0.3, 0))
    moon = stage.moon(scene, MOON_RADIUS * scale, (end, 0, offset), glow=0.5)
    stage.line(
        scene, [(start - 1.5, 0.05, 0), (end + 1.2, 0.05, 0)], (0.2, 0.22, 0.28), 0.015
    )
    stage.caption(view, "Warum gibt es keine Mondfinsternis?", 0, 0.8, 0.055)
    stage.caption(view, "Sonnenlicht →", -0.82, 0.3, 0.033, stage.GOLD)
    stage.caption(view, "Erde", -0.7, -0.22, 0.033)
    stage.caption(view, "Erdschatten", 0.3, -0.25, 0.033)
    stage.caption(view, "Ebene der Erdbahn", 0.78, -0.07, 0.028)
    circle = [
        (0.2 * math.cos(math.tau * i / 60), 0, 0.2 * math.sin(math.tau * i / 60))
        for i in range(60)
    ]
    marker = stage.line(scene, circle, stage.GOLD, 0.02, closed=True)
    flat = stage.caption(view, "Ohne Neigung läge er im Schatten", 0.55, 0.37, 0.033)
    label = stage.caption(view, "Mond: rund 24 000 km darüber", 0.55, 0.37, 0.033)
    stage.caption(view, "Seitenansicht, maßstäblich", 0, -0.86, 0.028)

    def update(progress):
        rise = stage.smooth((progress - 0.2) / 0.35)
        moon.location.z = offset * rise
        marker.location = moon.location
        stage.show(flat, progress < 0.2)
        stage.show(label, progress > 0.55)

    return update


def horizon(scene):
    stage.stars(scene, 0.35)
    view = stage.camera(scene, (0, -60, 0), lens=90)
    stage.sun(scene, (-0.3, -1, 0.2))
    moon = stage.moon(scene, 2.2, tint=(1.0, 0.72, 0.45), glow=0.15)
    black = stage.material((0.002, 0.003, 0.006))

    def ridge(x):
        return -4.6 + 0.9 * math.sin(0.23 * x + 1) + 0.4 * math.sin(0.71 * x)

    hills = [(x / 2, -2.5, ridge(x / 2)) for x in range(-40, 41)]
    stage.polygon(scene, hills + [(20, -2.5, -15), (-20, -2.5, -15)], black)
    for index in range(70):
        x = -14 + index * 0.41 + 0.17 * math.sin(index * 7.3)
        height = 0.45 + 0.35 * abs(math.sin(index * 2.9))
        base = ridge(x) - 0.1
        tree = [(x - height / 4, -2.6, base), (x + height / 4, -2.6, base)]
        stage.polygon(scene, tree + [(x, -2.6, base + height)], black)
    stage.caption(view, "Am Horizont wirkt er besonders groß.", 0, 0.78, 0.048)
    stage.caption(view, "Das ist die Mondtäuschung unserer Wahrnehmung.", 0, 0.6, 0.036)
    credits = stage.caption(
        view,
        "Daten: JPL Horizons · Mond: NASA SVS (LRO) · Sterne: NASA SVS · "
        "Erde: NASA Blue Marble",
        0,
        -0.9,
        0.026,
    )
    outlook = stage.caption(view, "Frohe Weihnachten", 0, -0.72, 0.055, stage.GOLD)

    def update(progress):
        moon.location = (1.5 * progress - 1, 0, -4.2 + 4.6 * stage.smooth(progress))
        stage.show(outlook, progress > 0.6)
        stage.show(credits, progress > 0.45)

    return update


SHOTS = [
    (intro, 12),
    (surface, 18),
    (orbit, 24),
    (size, 20),
    (shadow, 20),
    (horizon, 16),
]
