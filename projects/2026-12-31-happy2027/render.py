#!/usr/bin/env python3
"""Render the Happy New Year 2027 creative coding video."""

import argparse
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from engine.renderer import Renderer, VideoWriter
from overlay.code_display import CodeOverlay
from scenes.firework_scene import FireworkScene, build_timeline


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview", action="store_true", help="540x960 preview")
    parser.add_argument("--4k", dest="four_k", action="store_true", help="4K resolution")
    parser.add_argument("--wide", action="store_true", help="16:9 widescreen")
    parser.add_argument("--output", default=None)
    parser.add_argument("--duration", type=float, default=None)
    parser.add_argument("--fps", type=int, default=60)
    args = parser.parse_args()

    is_wide = args.wide

    if is_wide:
        if args.four_k:
            W, H = 3840, 2160
            crf = 16
        elif args.preview:
            W, H = 960, 540
            crf = 23
        else:
            W, H = 1920, 1080
            crf = 18
        DURATION = args.duration or 20.0
    else:
        if args.preview:
            W, H = 540, 960
            crf = 23
        elif args.four_k:
            W, H = 2160, 3840
            crf = 16
        else:
            W, H = 1080, 1920
            crf = 18
        DURATION = args.duration or 15.0

    FPS = args.fps

    if is_wide:
        CODE_W = int(W * 0.35)
        ANIM_W = W - CODE_W
        ANIM_H = H
        CODE_H = H
    else:
        ANIM_H = int(H * 0.6)
        CODE_H = H - ANIM_H
        ANIM_W = W
        CODE_W = W

    if args.output:
        out_path = args.output
    else:
        build_dir = Path(__file__).resolve().parent / "build"
        build_dir.mkdir(exist_ok=True)
        fmt = "wide" if is_wide else "short"
        res = "preview" if args.preview else "4k" if args.four_k else "1080p"
        out_path = str(build_dir / f"happy_2027_{fmt}_{res}.mp4")

    code_path = Path(__file__).resolve().parent / "happy_2027.py"
    code_text = code_path.read_text()
    code_lines = code_text.split("\n")

    renderer = Renderer(ANIM_W, ANIM_H, FPS)
    scene = FireworkScene(renderer.ctx, ANIM_W, ANIM_H)
    overlay = CodeOverlay(CODE_W, CODE_H, code_text, font_size=max(14, CODE_W // 30))
    writer = VideoWriter(out_path, W, H, FPS, crf)

    timeline = build_timeline(code_lines, ANIM_W, ANIM_H, DURATION)
    total_chars = overlay.total_chars()
    total_frames = int(DURATION * FPS)

    typing_duration = DURATION - 2.0
    chars_per_second = total_chars / typing_duration

    print(f"Rendering {W}x{H} @ {FPS}fps, {DURATION}s -> {out_path}")
    if is_wide:
        print(f"Animation: {ANIM_W}x{ANIM_H}, Code: {CODE_W}x{CODE_H}")
    else:
        print(f"Animation: {ANIM_W}x{ANIM_H}, Code: {CODE_W}x{CODE_H}")
    print(f"Timeline: {len(timeline)} events, {total_chars} chars")

    t0 = time.time()
    current_event_idx = 0

    for frame in range(total_frames):
        t = frame / FPS

        while current_event_idx < len(timeline):
            ev = timeline[current_event_idx]
            if ev.time <= t:
                scene.process_events([ev], ev.time)
                current_event_idx += 1
            else:
                break

        dt = 1.0 / FPS
        scene.update(dt)

        renderer.begin_frame()
        scene.render(t)
        scene.add_water_reflections(t)
        renderer.end_frame()

        # render text-forming particles AFTER bloom so they stay crisp
        scene.render_text_particles(renderer.resolve_fbo)

        anim_rgba = renderer.read_resolve()

        chars_visible = int(t * chars_per_second)
        chars_visible = min(chars_visible, total_chars)

        current_line = overlay.line_for_char(chars_visible)
        visible_lines = CODE_H // overlay.line_height
        scroll = overlay.scroll_for_line(current_line, visible_lines)

        active_event = None
        for ev in timeline:
            if ev.time <= t and ev.time > t - 0.5:
                active_event = ev
        highlight = active_event.code_line if active_event else None

        code_rgba = overlay.render_frame(
            chars_visible=chars_visible,
            highlight_line=highlight,
            scroll_offset=scroll,
            filename="happy_2027.py",
        )

        if is_wide:
            anim_arr = np.frombuffer(anim_rgba, dtype=np.uint8).reshape((ANIM_H, ANIM_W, 4))
            code_arr = np.frombuffer(code_rgba, dtype=np.uint8).reshape((CODE_H, CODE_W, 4))
            combined_arr = np.concatenate([anim_arr, code_arr], axis=1)
            writer.write_frame(combined_arr.tobytes())
        else:
            combined = anim_rgba + code_rgba
            writer.write_frame(combined)

        if frame % (FPS * 2) == 0:
            elapsed = time.time() - t0
            pct = (frame + 1) / total_frames * 100
            fps_actual = (frame + 1) / max(elapsed, 0.001)
            eta = (total_frames - frame) / max(fps_actual, 0.001)
            print(
                f"  Frame {frame + 1}/{total_frames} ({pct:.0f}%) "
                f"@ {fps_actual:.1f} fps, ETA {eta:.0f}s"
            )

    writer.close()
    renderer.release()

    elapsed = time.time() - t0
    print(f"Done in {elapsed:.1f}s -> {out_path}")


if __name__ == "__main__":
    main()
