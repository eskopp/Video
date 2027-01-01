"""Firework scene with deterministic event timeline and code synchronization."""

import struct
from pathlib import Path

import moderngl
import numpy as np

from particles.fireworks import Particle, Shell, make_2027_forming_particles, make_text_particles

SHADERS = Path(__file__).resolve().parent.parent / "shaders"


class Event:
    __slots__ = ("time", "kind", "params", "code_line", "code_char")

    def __init__(self, time, kind, params=None, code_line=None, code_char=None):
        self.time = time
        self.kind = kind
        self.params = params or {}
        self.code_line = code_line
        self.code_char = code_char


def build_timeline(
    code_lines: list[str], width: int = 1080, height: int = 1152,
    duration: float = 30.0,
) -> list[Event]:
    events = []
    t = 1.0

    sx = width / 1080.0
    sy = height / 1152.0

    colors = [
        [0.3, 0.6, 1.0],
        [1.0, 0.3, 0.8],
        [0.2, 1.0, 0.5],
        [1.0, 0.8, 0.2],
        [0.8, 0.2, 1.0],
    ]
    patterns = ["chrysanthemum", "sphere", "ring", "palm", "willow"]

    char_offset = 0
    line_map = {}
    for i, line in enumerate(code_lines):
        line_map[i] = char_offset
        char_offset += len(line) + 1

    def _find_line(needle):
        for i, l in enumerate(code_lines):
            if needle in l:
                return i, line_map[i]
        return None, None

    launch_line, launch_char = _find_line("shell.launch(sky")
    burst_line, burst_char = _find_line("shell.launch(sky, fuse=1.0)")
    finale_line, finale_char = _find_line("sky.finale(YEAR)")
    render_line, render_char = _find_line("stage.render()")

    phase1_gap = max(0.4, duration / 40)
    for i, c in enumerate(colors):
        x = (200 + i * 170) * sx
        events.append(Event(
            t, "launch",
            {"x": x, "target_y": (700 + i * 40) * sy, "color": c, "fuse": 1.2,
             "pattern": patterns[i], "num_sparks": 300},
            code_line=launch_line, code_char=launch_char,
        ))
        t += phase1_gap

    t += duration * 0.05

    rng = np.random.default_rng(2027)
    num_shells = 5
    burst_gap = max(0.15, duration / 100)
    round_gap = max(0.8, duration * 0.04)
    finale_t = duration - 8.0
    round_duration = num_shells * burst_gap + round_gap
    num_rounds = max(2, round((finale_t - t) / round_duration))

    for burst in range(num_rounds):
        for j in range(num_shells):
            c = colors[j % len(colors)]
            x = rng.uniform(100 * sx, 980 * sx)
            events.append(Event(
                t, "launch",
                {"x": x, "target_y": rng.uniform(400, 850) * sy, "color": c,
                 "fuse": rng.uniform(0.6, 1.2),
                 "pattern": rng.choice(patterns),
                 "num_sparks": rng.integers(200, 400)},
                code_line=burst_line, code_char=burst_char,
            ))
            t += burst_gap
        t += round_gap

    t = max(t, finale_t)

    for _ in range(6):
        c = rng.choice(colors).tolist() if hasattr(colors[0], 'tolist') else rng.choice(colors)
        x = rng.uniform(100 * sx, 980 * sx)
        events.append(Event(
            t, "launch",
            {"x": x, "target_y": rng.uniform(500, 900) * sy, "color": c,
             "fuse": 0.6, "pattern": "chrysanthemum", "num_sparks": 400},
            code_line=burst_line, code_char=burst_char,
        ))
        t += 0.06

    t += 0.5

    events.append(Event(
        t, "finale",
        {"center_x": width * 0.5, "center_y": height * 0.5},
        code_line=finale_line, code_char=finale_char,
    ))
    t += 5.0

    events.append(Event(
        min(t, duration - 0.5), "end",
        code_line=render_line, code_char=render_char,
    ))

    return events


class FireworkScene:
    def __init__(self, ctx: moderngl.Context, width: int, height: int):
        self.ctx = ctx
        self.width = width
        self.height = height
        self.shells: list[Shell] = []
        self.particles: list[Particle] = []
        self.text_particles: list[Particle] = []
        self.rng = np.random.default_rng(42)

        vert_src = (SHADERS / "particles.vert").read_text()
        frag_src = (SHADERS / "particles.frag").read_text()
        self.particle_prog = ctx.program(
            vertex_shader=vert_src, fragment_shader=frag_src,
        )

        trail_vert = (SHADERS / "trails.vert").read_text()
        trail_frag = (SHADERS / "trails.frag").read_text()
        self.trail_prog = ctx.program(
            vertex_shader=trail_vert, fragment_shader=trail_frag,
        )

        city_vert = (SHADERS / "city.vert").read_text()
        city_frag = (SHADERS / "city.frag").read_text()
        self.city_prog = ctx.program(
            vertex_shader=city_vert, fragment_shader=city_frag,
        )

        self.quad_vbo = ctx.buffer(
            struct.pack("8f", -1, -1, 1, -1, -1, 1, 1, 1)
        )
        self.city_vao = ctx.vertex_array(
            self.city_prog, [(self.quad_vbo, "2f", "in_pos")]
        )

        self.horizon = 0.22

    def process_events(self, events: list[Event], current_time: float):
        for ev in events:
            if abs(ev.time - current_time) < 1.0 / 60:
                if ev.kind == "launch":
                    p = ev.params
                    shell = Shell(
                        p["x"], p["target_y"], p["color"], p["fuse"],
                        pattern=p.get("pattern", "sphere"),
                        num_sparks=p.get("num_sparks", 120),
                    )
                    self.shells.append(shell)
                elif ev.kind == "finale":
                    p = ev.params
                    pts = make_2027_forming_particles(
                        p["center_x"], p["center_y"],
                        self.rng, scale=1.0,
                        screen_w=self.width, screen_h=self.height,
                    )
                    self.text_particles.extend(pts)

    def update(self, dt: float):
        dead_shells = []
        for shell in self.shells:
            if shell.update(dt):
                self.particles.extend(shell.explode(self.rng))
                dead_shells.append(shell)
            else:
                trail_p = Particle(
                    shell.pos.copy(),
                    self.rng.uniform(-3, 3, size=2).astype(np.float32),
                    np.array([1.0, 0.8, 0.3]),
                    0.3, size=2.0,
                )
                self.particles.append(trail_p)
        for s in dead_shells:
            self.shells.remove(s)

        dead = []
        for p in self.particles:
            p.update(dt)
            if not p.alive:
                dead.append(p)
        for p in dead:
            self.particles.remove(p)

        dead_text = []
        for p in self.text_particles:
            p.update(dt)
            if not p.alive:
                dead_text.append(p)
        for p in dead_text:
            self.text_particles.remove(p)

    def render(self, time: float):
        self.city_prog["time"].value = time
        self.city_prog["horizon"].value = self.horizon
        self.city_vao.render(moderngl.TRIANGLE_STRIP)

        if not self.particles:
            return

        trail_data = []
        for p in self.particles:
            if len(p.trail) < 2:
                continue
            for i in range(len(p.trail) - 1):
                a1 = p.alpha * (i / len(p.trail))
                a2 = p.alpha * ((i + 1) / len(p.trail))
                trail_data.extend([
                    p.trail[i][0], p.trail[i][1],
                    p.color[0], p.color[1], p.color[2], a1,
                    p.trail[i + 1][0], p.trail[i + 1][1],
                    p.color[0], p.color[1], p.color[2], a2,
                ])

        if trail_data:
            trail_buf = self.ctx.buffer(
                np.array(trail_data, dtype=np.float32).tobytes()
            )
            trail_vao = self.ctx.vertex_array(
                self.trail_prog,
                [(trail_buf, "2f 3f 1f", "in_pos", "in_color", "in_alpha")],
            )
            self.trail_prog["resolution"].value = (
                float(self.width), float(self.height),
            )
            trail_vao.render(moderngl.LINES)
            trail_buf.release()

        positions = []
        colors = []
        alphas = []
        sizes = []
        for p in self.particles:
            positions.extend([p.pos[0], p.pos[1]])
            colors.extend([p.color[0], p.color[1], p.color[2]])
            alphas.append(p.alpha)
            sizes.append(p.size)

        if not positions:
            return

        pos_buf = self.ctx.buffer(
            np.array(positions, dtype=np.float32).tobytes()
        )
        col_buf = self.ctx.buffer(
            np.array(colors, dtype=np.float32).tobytes()
        )
        alpha_buf = self.ctx.buffer(
            np.array(alphas, dtype=np.float32).tobytes()
        )
        size_buf = self.ctx.buffer(
            np.array(sizes, dtype=np.float32).tobytes()
        )

        vao = self.ctx.vertex_array(
            self.particle_prog,
            [
                (pos_buf, "2f", "in_pos"),
                (col_buf, "3f", "in_color"),
                (alpha_buf, "1f", "in_alpha"),
                (size_buf, "1f", "in_size"),
            ],
        )
        self.particle_prog["resolution"].value = (
            float(self.width), float(self.height),
        )
        self.ctx.enable(moderngl.PROGRAM_POINT_SIZE)
        vao.render(moderngl.POINTS)

        pos_buf.release()
        col_buf.release()
        alpha_buf.release()
        size_buf.release()

    def add_water_reflections(self, time: float):
        """Add particle reflections to the water area."""
        horizon_px = self.height * (1.0 - self.horizon)
        reflected = []
        for p in self.particles:
            screen_y = self.height - p.pos[1]
            if screen_y < horizon_px:
                ref_y = 2 * horizon_px - screen_y
                wave = np.sin(p.pos[0] * 0.05 + time * 2) * 3
                ref_particle_y = self.height - (ref_y + wave)
                ref_alpha = p.alpha * 0.3 * max(0, 1.0 - (ref_y - horizon_px) / 300)
                if ref_alpha > 0.01:
                    reflected.append((p.pos[0], ref_particle_y, p.color, ref_alpha, p.size * 0.7))

        if not reflected:
            return

        positions = []
        colors = []
        alphas = []
        sizes = []
        for rx, ry, rc, ra, rs in reflected:
            positions.extend([rx, ry])
            colors.extend([rc[0] * 0.6, rc[1] * 0.6, rc[2] * 0.8])
            alphas.append(ra)
            sizes.append(rs)

        pos_buf = self.ctx.buffer(np.array(positions, dtype=np.float32).tobytes())
        col_buf = self.ctx.buffer(np.array(colors, dtype=np.float32).tobytes())
        alpha_buf = self.ctx.buffer(np.array(alphas, dtype=np.float32).tobytes())
        size_buf = self.ctx.buffer(np.array(sizes, dtype=np.float32).tobytes())

        vao = self.ctx.vertex_array(
            self.particle_prog,
            [
                (pos_buf, "2f", "in_pos"),
                (col_buf, "3f", "in_color"),
                (alpha_buf, "1f", "in_alpha"),
                (size_buf, "1f", "in_size"),
            ],
        )
        self.particle_prog["resolution"].value = (float(self.width), float(self.height))
        vao.render(moderngl.POINTS)
        pos_buf.release()
        col_buf.release()
        alpha_buf.release()
        size_buf.release()

    def render_text_particles(self, target_fbo):
        """Render text-forming particles directly to resolved FBO (no bloom)."""
        if not self.text_particles:
            return

        target_fbo.use()
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (moderngl.SRC_ALPHA, moderngl.ONE)

        positions = []
        colors = []
        alphas = []
        sizes = []
        for p in self.text_particles:
            positions.extend([p.pos[0], p.pos[1]])
            colors.extend([p.color[0], p.color[1], p.color[2]])
            alphas.append(p.alpha)
            sizes.append(p.size)

        if not positions:
            self.ctx.disable(moderngl.BLEND)
            return

        pos_buf = self.ctx.buffer(np.array(positions, dtype=np.float32).tobytes())
        col_buf = self.ctx.buffer(np.array(colors, dtype=np.float32).tobytes())
        alpha_buf = self.ctx.buffer(np.array(alphas, dtype=np.float32).tobytes())
        size_buf = self.ctx.buffer(np.array(sizes, dtype=np.float32).tobytes())

        vao = self.ctx.vertex_array(
            self.particle_prog,
            [
                (pos_buf, "2f", "in_pos"),
                (col_buf, "3f", "in_color"),
                (alpha_buf, "1f", "in_alpha"),
                (size_buf, "1f", "in_size"),
            ],
        )
        self.particle_prog["resolution"].value = (float(self.width), float(self.height))
        self.ctx.enable(moderngl.PROGRAM_POINT_SIZE)
        vao.render(moderngl.POINTS)
        pos_buf.release()
        col_buf.release()
        alpha_buf.release()
        size_buf.release()
        self.ctx.disable(moderngl.BLEND)
