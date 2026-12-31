"""Firework particle system with gravity, drag, and glow trails."""

import numpy as np

GRAVITY = np.array([0.0, -9.81], dtype=np.float32)
DRAG = 0.98


class Particle:
    __slots__ = (
        "pos", "vel", "color", "life", "max_life", "size", "trail",
        "is_spark", "target", "target_strength",
    )

    def __init__(self, pos, vel, color, life, size=3.0, is_spark=False,
                 target=None):
        self.pos = np.array(pos, dtype=np.float32)
        self.vel = np.array(vel, dtype=np.float32)
        self.color = np.array(color, dtype=np.float32)
        self.life = life
        self.max_life = life
        self.size = size
        self.trail = [self.pos.copy()]
        self.is_spark = is_spark
        self.target = np.array(target, dtype=np.float32) if target is not None else None
        self.target_strength = 0.0

    def update(self, dt: float):
        if self.target is not None:
            self.target_strength = min(self.target_strength + dt * 3.0, 1.0)
            to_target = self.target - self.pos
            attract = to_target * self.target_strength * 15.0
            self.vel += attract * dt * 60.0
            self.vel *= 0.75
            self.pos += self.vel * dt
        else:
            gravity_scale = 0.3 if not self.is_spark else 1.0
            if self.is_spark and self.size > 8:
                gravity_scale = 0.05
            self.vel += GRAVITY * gravity_scale * dt
            self.vel *= DRAG
            self.pos += self.vel * dt
        self.life -= dt
        self.trail.append(self.pos.copy())
        if len(self.trail) > 25:
            self.trail.pop(0)

    @property
    def alive(self) -> bool:
        return self.life > 0

    @property
    def alpha(self) -> float:
        return max(0.0, self.life / self.max_life)


class Shell:
    __slots__ = ("pos", "vel", "color", "fuse", "pattern", "num_sparks", "_scale")

    def __init__(self, x, target_y, color, fuse, pattern="sphere", num_sparks=120):
        self._scale = max(target_y / 700.0, 0.5)
        self.pos = np.array([x, 0.0], dtype=np.float32)
        vy = target_y / fuse + 0.5 * 9.81 * 0.3 * fuse
        self.vel = np.array([0.0, vy], dtype=np.float32)
        self.color = np.array(color, dtype=np.float32)
        self.fuse = fuse
        self.pattern = pattern
        self.num_sparks = num_sparks

    def update(self, dt: float) -> bool:
        self.vel += GRAVITY * 0.3 * dt
        self.pos += self.vel * dt
        self.fuse -= dt
        return self.fuse <= 0

    def explode(self, rng: np.random.Generator) -> list[Particle]:
        particles = []
        if self.pattern == "sphere":
            particles = self._sphere_burst(rng)
        elif self.pattern == "ring":
            particles = self._ring_burst(rng)
        elif self.pattern == "chrysanthemum":
            particles = self._chrysanthemum(rng)
        elif self.pattern == "willow":
            particles = self._willow(rng)
        elif self.pattern == "palm":
            particles = self._palm(rng)
        s = self._scale
        for p in particles:
            p.vel *= s
        return particles

    def _sphere_burst(self, rng) -> list[Particle]:
        particles = []
        # radial rays
        num_rays = 50
        for i in range(num_rays):
            angle = 2 * np.pi * i / num_rays
            speed = rng.uniform(120, 200)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(2.0, 3.5)
            c = self.color * rng.uniform(0.8, 1.0)
            particles.append(
                Particle(self.pos.copy(), vel, c, life, size=rng.uniform(2, 5), is_spark=True)
            )
        for _ in range(self.num_sparks):
            angle = rng.uniform(0, 2 * np.pi)
            speed = rng.uniform(30, 150)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(1.5, 3.0)
            c = self.color * rng.uniform(0.7, 1.0)
            particles.append(
                Particle(self.pos.copy(), vel, c, life, size=rng.uniform(3, 8), is_spark=True)
            )
        return particles

    def _ring_burst(self, rng) -> list[Particle]:
        particles = []
        for i in range(self.num_sparks):
            angle = 2 * np.pi * i / self.num_sparks
            speed = rng.uniform(70, 100)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(2.0, 3.0)
            particles.append(
                Particle(self.pos.copy(), vel, self.color.copy(), life, size=rng.uniform(4, 8), is_spark=True)
            )
        return particles

    def _chrysanthemum(self, rng) -> list[Particle]:
        particles = []
        # outer starburst rays
        num_rays = rng.integers(60, 100)
        for i in range(num_rays):
            angle = 2 * np.pi * i / num_rays + rng.uniform(-0.03, 0.03)
            speed = rng.uniform(100, 220)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(2.5, 4.0)
            c = self.color * rng.uniform(0.8, 1.0)
            particles.append(
                Particle(self.pos.copy(), vel, c, life, size=rng.uniform(2, 5), is_spark=True)
            )
        # inner dense cloud
        for _ in range(self.num_sparks):
            angle = rng.uniform(0, 2 * np.pi)
            speed = rng.uniform(15, 120)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(2.0, 3.5)
            c = self.color * rng.uniform(0.6, 1.0)
            particles.append(
                Particle(self.pos.copy(), vel, c, life, size=rng.uniform(3, 8), is_spark=True)
            )
        return particles

    def _willow(self, rng) -> list[Particle]:
        particles = []
        for _ in range(self.num_sparks):
            angle = rng.uniform(0, 2 * np.pi)
            speed = rng.uniform(15, 90)
            vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
            life = rng.uniform(3.5, 5.5)
            c = np.array([1.0, 0.9, 0.5]) * rng.uniform(0.6, 1.0)
            particles.append(
                Particle(self.pos.copy(), vel, c, life, size=rng.uniform(3, 7), is_spark=True)
            )
        return particles

    def _palm(self, rng) -> list[Particle]:
        particles = []
        num_arms = rng.integers(5, 9)
        for arm in range(num_arms):
            base_angle = 2 * np.pi * arm / num_arms + rng.uniform(-0.1, 0.1)
            for _ in range(self.num_sparks // num_arms):
                angle = base_angle + rng.uniform(-0.2, 0.2)
                speed = rng.uniform(40, 140)
                vel = np.array([np.cos(angle) * speed, np.sin(angle) * speed])
                life = rng.uniform(2.5, 3.5)
                particles.append(
                    Particle(self.pos.copy(), vel, self.color.copy(), life, size=rng.uniform(3, 8), is_spark=True)
                )
        return particles


def _text_to_points(text: str, width: int, height: int) -> list[tuple[float, float]]:
    """Render text to a bitmap and extract point positions."""
    from PIL import Image, ImageDraw, ImageFont

    import glob
    candidates = [
        "/usr/share/fonts/TTF/FiraCode-Bold.ttf",
        "/usr/share/fonts/TTF/JetBrainsMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    candidates += glob.glob("/usr/share/fonts/**/*Bold*.ttf", recursive=True)
    font = None
    for path in candidates:
        try:
            font = ImageFont.truetype(path, height * 3 // 4)
            break
        except (OSError, IOError):
            continue
    if font is None:
        font = ImageFont.load_default(size=height // 2)

    img = Image.new("L", (width, height), 0)
    draw = ImageDraw.Draw(img)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    x = (width - tw) // 2 - bbox[0]
    y = (height - th) // 2 - bbox[1]
    draw.text((x, y), text, fill=255, font=font)

    pixels = np.array(img)
    points = []
    step = max(2, height // 60)
    for py in range(0, height, step):
        for px in range(0, width, step):
            if pixels[py, px] > 128:
                points.append((px / width, 1.0 - py / height))
    return points


def make_2027_forming_particles(
    center_x: float, center_y: float, rng: np.random.Generator,
    scale: float = 1.0, screen_w: int = 1080, screen_h: int = 1152,
) -> list[Particle]:
    """Exploding particles that converge into '2027' shape."""
    points = _text_to_points("2027", 1200, 400)
    particles = []

    spread_x = screen_w * 0.75 * scale
    spread_y = screen_h * 0.22 * scale

    golden_colors = [
        np.array([1.0, 0.85, 0.3]),
        np.array([1.0, 0.7, 0.2]),
        np.array([1.0, 0.95, 0.6]),
        np.array([1.0, 0.9, 0.5]),
    ]

    for px, py in points:
        target_x = center_x + (px - 0.5) * spread_x
        target_y = center_y + (py - 0.5) * spread_y

        angle = rng.uniform(0, 2 * np.pi)
        dist = rng.uniform(80, 250) * scale
        start_x = center_x + np.cos(angle) * dist
        start_y = center_y + np.sin(angle) * dist

        vel = rng.uniform(-3, 3, size=2).astype(np.float32)
        life = rng.uniform(8.0, 12.0)
        c = rng.choice(golden_colors).copy() * rng.uniform(0.8, 1.2)

        particles.append(
            Particle(
                np.array([start_x, start_y], dtype=np.float32), vel, c, life,
                size=rng.uniform(8, 16), is_spark=True,
                target=np.array([target_x, target_y]),
            )
        )

    return particles


def make_text_particles(
    text: str, center_x: float, center_y: float,
    rng: np.random.Generator, screen_w: int, screen_h: int,
    color: np.ndarray | None = None, scale: float = 1.0,
) -> list[Particle]:
    """Exploding particles that converge into text shape."""
    points = _text_to_points(text, 800, 120)
    particles = []
    if color is None:
        color = np.array([1.0, 1.0, 1.0], dtype=np.float32)

    spread_x = screen_w * 0.8 * scale
    spread_y = screen_h * 0.08 * scale

    for px, py in points:
        target_x = center_x + (px - 0.5) * spread_x
        target_y = center_y + (py - 0.5) * spread_y

        angle = rng.uniform(0, 2 * np.pi)
        dist = rng.uniform(80, 250) * scale
        start_x = center_x + np.cos(angle) * dist
        start_y = center_y + np.sin(angle) * dist

        vel = rng.uniform(-8, 8, size=2).astype(np.float32)
        life = rng.uniform(6.0, 8.0)
        c = color * rng.uniform(0.2, 0.35)

        particles.append(
            Particle(
                np.array([start_x, start_y], dtype=np.float32), vel, c, life,
                size=rng.uniform(3, 6), is_spark=True,
                target=np.array([target_x, target_y]),
            )
        )

    return particles
