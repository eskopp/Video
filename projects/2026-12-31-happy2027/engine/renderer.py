"""Offscreen OpenGL renderer using ModernGL."""

import struct
import subprocess

import moderngl
import numpy as np


class Renderer:
    def __init__(self, width: int, height: int, fps: int = 60):
        self.width = width
        self.height = height
        self.fps = fps
        self.ctx = moderngl.create_standalone_context()
        self.fbo = self.ctx.framebuffer(
            color_attachments=[
                self.ctx.texture((width, height), 4, dtype="f2")
            ],
        )
        self.resolve_fbo = self.ctx.framebuffer(
            color_attachments=[
                self.ctx.texture((width, height), 4, dtype="f1")
            ],
        )
        self._quad_vao = self._make_quad()
        self._tonemap_prog = self._make_tonemap_program()
        self._bloom_prog = self._make_bloom_program()
        self._bloom_textures = [
            self.ctx.texture((width // 4, height // 4), 4, dtype="f2"),
            self.ctx.texture((width // 4, height // 4), 4, dtype="f2"),
        ]
        self._bloom_fbos = [
            self.ctx.framebuffer(color_attachments=[t])
            for t in self._bloom_textures
        ]
        self._compose_prog = self._make_compose_program()

    def _make_quad(self):
        prog = self.ctx.program(
            vertex_shader="""
            #version 330
            in vec2 in_pos;
            out vec2 uv;
            void main() {
                uv = in_pos * 0.5 + 0.5;
                gl_Position = vec4(in_pos, 0.0, 1.0);
            }
            """,
            fragment_shader="""
            #version 330
            in vec2 uv;
            out vec4 fragColor;
            uniform sampler2D tex;
            void main() {
                fragColor = texture(tex, uv);
            }
            """,
        )
        vbo = self.ctx.buffer(
            struct.pack("8f", -1, -1, 1, -1, -1, 1, 1, 1)
        )
        return self.ctx.vertex_array(prog, [(vbo, "2f", "in_pos")])

    def _make_tonemap_program(self):
        return self.ctx.program(
            vertex_shader="""
            #version 330
            in vec2 in_pos;
            out vec2 uv;
            void main() {
                uv = in_pos * 0.5 + 0.5;
                gl_Position = vec4(in_pos, 0.0, 1.0);
            }
            """,
            fragment_shader="""
            #version 330
            in vec2 uv;
            out vec4 fragColor;
            uniform sampler2D hdr_tex;
            uniform sampler2D bloom_tex;
            uniform float exposure;
            void main() {
                vec3 hdr = texture(hdr_tex, uv).rgb;
                vec3 bloom = texture(bloom_tex, uv).rgb;
                hdr += bloom * 0.8;
                vec3 mapped = vec3(1.0) - exp(-hdr * exposure);
                mapped = pow(mapped, vec3(1.0 / 2.2));
                fragColor = vec4(mapped, 1.0);
            }
            """,
        )

    def _make_bloom_program(self):
        return self.ctx.program(
            vertex_shader="""
            #version 330
            in vec2 in_pos;
            out vec2 uv;
            void main() {
                uv = in_pos * 0.5 + 0.5;
                gl_Position = vec4(in_pos, 0.0, 1.0);
            }
            """,
            fragment_shader="""
            #version 330
            in vec2 uv;
            out vec4 fragColor;
            uniform sampler2D tex;
            uniform vec2 direction;
            uniform float threshold;
            const float weights[5] = float[](0.227027, 0.1945946, 0.1216216, 0.054054, 0.016216);
            void main() {
                vec2 texel = 1.0 / textureSize(tex, 0);
                vec3 col = texture(tex, uv).rgb;
                if (threshold > 0.0) {
                    float brightness = dot(col, vec3(0.2126, 0.7152, 0.0722));
                    col = brightness > threshold ? col : vec3(0.0);
                }
                vec3 result = col * weights[0];
                for (int i = 1; i < 5; i++) {
                    result += texture(tex, uv + direction * texel * float(i)).rgb * weights[i];
                    result += texture(tex, uv - direction * texel * float(i)).rgb * weights[i];
                }
                fragColor = vec4(result, 1.0);
            }
            """,
        )

    def _make_compose_program(self):
        return self.ctx.program(
            vertex_shader="""
            #version 330
            in vec2 in_pos;
            out vec2 uv;
            void main() {
                uv = in_pos * 0.5 + 0.5;
                gl_Position = vec4(in_pos, 0.0, 1.0);
            }
            """,
            fragment_shader="""
            #version 330
            in vec2 uv;
            out vec4 fragColor;
            uniform sampler2D scene_tex;
            uniform sampler2D overlay_tex;
            uniform float split_y;
            void main() {
                if (uv.y > split_y) {
                    fragColor = texture(scene_tex, uv);
                } else {
                    vec4 ov = texture(overlay_tex, uv);
                    fragColor = ov;
                }
            }
            """,
        )

    def begin_frame(self):
        self.fbo.use()
        self.ctx.clear(0.0, 0.0, 0.0, 1.0)
        self.ctx.enable(moderngl.BLEND)
        self.ctx.blend_func = (
            moderngl.SRC_ALPHA,
            moderngl.ONE,
        )

    def end_frame(self) -> bytes:
        self.ctx.disable(moderngl.BLEND)
        bloom_vbo = self.ctx.buffer(
            struct.pack("8f", -1, -1, 1, -1, -1, 1, 1, 1)
        )

        bloom_vao = self.ctx.vertex_array(
            self._bloom_prog, [(bloom_vbo, "2f", "in_pos")]
        )

        self._bloom_fbos[0].use()
        self.fbo.color_attachments[0].use(0)
        self._bloom_prog["tex"].value = 0
        self._bloom_prog["direction"].value = (1.0, 0.0)
        self._bloom_prog["threshold"].value = 2.0
        bloom_vao.render(moderngl.TRIANGLE_STRIP)

        self._bloom_fbos[1].use()
        self._bloom_textures[0].use(0)
        self._bloom_prog["direction"].value = (0.0, 1.0)
        self._bloom_prog["threshold"].value = 0.0
        bloom_vao.render(moderngl.TRIANGLE_STRIP)

        for _ in range(2):
            self._bloom_fbos[0].use()
            self._bloom_textures[1].use(0)
            self._bloom_prog["direction"].value = (1.0, 0.0)
            self._bloom_prog["threshold"].value = 0.0
            bloom_vao.render(moderngl.TRIANGLE_STRIP)

            self._bloom_fbos[1].use()
            self._bloom_textures[0].use(0)
            self._bloom_prog["direction"].value = (0.0, 1.0)
            self._bloom_prog["threshold"].value = 0.0
            bloom_vao.render(moderngl.TRIANGLE_STRIP)

        self.resolve_fbo.use()
        tonemap_vbo = self.ctx.buffer(
            struct.pack("8f", -1, -1, 1, -1, -1, 1, 1, 1)
        )
        tonemap_vao = self.ctx.vertex_array(
            self._tonemap_prog, [(tonemap_vbo, "2f", "in_pos")]
        )
        self.fbo.color_attachments[0].use(0)
        self._bloom_textures[1].use(1)
        self._tonemap_prog["hdr_tex"].value = 0
        self._tonemap_prog["bloom_tex"].value = 1
        self._tonemap_prog["exposure"].value = 1.0
        tonemap_vao.render(moderngl.TRIANGLE_STRIP)

        return self.resolve_fbo

    def read_resolve(self) -> bytes:
        raw = self.resolve_fbo.color_attachments[0].read()
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(
            (self.height, self.width, 4)
        )
        return np.flipud(arr).tobytes()

    def compose_with_overlay(
        self, scene_rgba: bytes, overlay_rgba: bytes, split_y: float = 0.4
    ) -> bytes:
        scene_tex = self.ctx.texture(
            (self.width, self.height), 4, data=scene_rgba
        )
        overlay_tex = self.ctx.texture(
            (self.width, self.height), 4, data=overlay_rgba
        )
        out_fbo = self.ctx.framebuffer(
            color_attachments=[
                self.ctx.texture((self.width, self.height), 4, dtype="f1")
            ]
        )
        out_fbo.use()
        compose_vbo = self.ctx.buffer(
            struct.pack("8f", -1, -1, 1, -1, -1, 1, 1, 1)
        )
        compose_vao = self.ctx.vertex_array(
            self._compose_prog, [(compose_vbo, "2f", "in_pos")]
        )
        scene_tex.use(0)
        overlay_tex.use(1)
        self._compose_prog["scene_tex"].value = 0
        self._compose_prog["overlay_tex"].value = 1
        self._compose_prog["split_y"].value = split_y
        compose_vao.render(moderngl.TRIANGLE_STRIP)

        raw = out_fbo.color_attachments[0].read()
        arr = np.frombuffer(raw, dtype=np.uint8).reshape(
            (self.height, self.width, 4)
        )
        result = np.flipud(arr).tobytes()

        scene_tex.release()
        overlay_tex.release()
        out_fbo.release()

        return result

    def release(self):
        self.ctx.release()


class VideoWriter:
    def __init__(
        self,
        path: str,
        width: int,
        height: int,
        fps: int = 60,
        crf: int = 18,
    ):
        self.path = path
        self.width = width
        self.height = height
        cmd = [
            "ffmpeg",
            "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{width}x{height}",
            "-pix_fmt", "rgba",
            "-r", str(fps),
            "-i", "-",
            "-c:v", "libx264",
            "-preset", "medium",
            "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-movflags", "+faststart",
            path,
        ]
        self.proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)

    def write_frame(self, rgba_bytes: bytes):
        self.proc.stdin.write(rgba_bytes)

    def close(self):
        self.proc.stdin.close()
        self.proc.wait()
