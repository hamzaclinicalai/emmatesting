#!/usr/bin/env python3
"""Render the EMMA scroll-scrub hero video.

Draws a deterministic 'clinical infrastructure' pipeline animation
(inputs -> EMMA layer -> structured outputs -> enterprise integration)
frame by frame with PIL, then encodes it all-intra (keyframe every
frame) so browsers can seek to any scroll position instantly.
"""
import math
import os

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1280, 720
FPS = 30
DURATION = 14.0
N = int(FPS * DURATION)

OUT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "static", "video")
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

GREEN = (42, 255, 128)
GREEN_DIM = (30, 170, 91)
TEAL = (150, 216, 178)
BG_TOP = (2, 14, 11)
BG_BOT = (1, 8, 7)


def font(size, bold=False, mono=False):
    name = ("DejaVuSansMono%s.ttf" if mono else "DejaVuSans%s.ttf") % ("-Bold" if bold else "")
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_LABEL = font(15, bold=True)
F_SMALL = font(12)
F_MONO = font(13, mono=True)
F_MONO_BIG = font(17, mono=True, bold=True)
F_TITLE = font(24, bold=True)
F_NODE = font(14, bold=True)


def ease(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def window(p, start, end, fade=0.06):
    """Scene alpha: fade in after `start`, fade out before `end`."""
    if p < start or p > end:
        return 0.0
    a_in = ease((p - start) / fade) if fade else 1.0
    a_out = ease((end - p) / fade) if fade else 1.0
    return min(1.0, a_in, a_out)


def local(p, start, end):
    if end <= start:
        return 0.0
    return min(1.0, max(0.0, (p - start) / (end - start)))


def col(c, a):
    return (c[0], c[1], c[2], int(a * 255))


def rounded(d, box, r, outline=None, fill=None, width=1):
    d.rounded_rectangle(box, radius=r, outline=outline, fill=fill, width=width)


# Static background: vertical gradient + faint grid (built once).
def build_base():
    grad = np.zeros((H, W, 3), dtype=np.uint8)
    for y in range(H):
        t = y / H
        grad[y, :] = [int(a + (b - a) * t) for a, b in zip(BG_TOP, BG_BOT)]
    img = Image.fromarray(grad).convert("RGBA")
    grid = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(grid)
    for x in range(0, W, 80):
        d.line([(x, 0), (x, H)], fill=col(GREEN, 0.045), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=col(GREEN, 0.045), width=1)
    return Image.alpha_composite(img, grid)


BASE = build_base()


def phase_timestamp(p):
    total = 92 * 60  # a 1h32m procedure
    s = int(p * total)
    return "%02d:%02d:%02d" % (s // 3600, (s % 3600) // 60, s % 60)


PHASES = [  # (start, end, label) along the bottom procedural timeline
    (0.00, 0.16, "ACCESS"),
    (0.16, 0.42, "EXPOSURE"),
    (0.42, 0.68, "RESECTION"),
    (0.68, 0.86, "HEMOSTASIS"),
    (0.86, 1.00, "CLOSURE"),
]


def draw_chrome(d, p):
    """Persistent header + procedural timeline along the bottom."""
    d.text((48, 30), "EMMA®  —  PROCEDURAL INTELLIGENCE PIPELINE", font=F_LABEL, fill=col(TEAL, 0.85))
    t = "DEVICE AGNOSTIC  ·  OEM INTEGRATED"
    tw = d.textlength(t, font=F_SMALL)
    d.text((W - 48 - tw, 32), t, font=F_SMALL, fill=col(TEAL, 0.55))
    d.line([(48, 58), (W - 48, 58)], fill=col(GREEN, 0.16), width=1)

    # Timeline track
    x0, x1, y = 120, W - 120, 648
    d.line([(x0, y), (x1, y)], fill=col(GREEN, 0.14), width=4)
    fill_x = x0 + (x1 - x0) * p
    # Phase segments (only the portion already "reached")
    for ps, pe, label in PHASES:
        sx = x0 + (x1 - x0) * ps
        ex = x0 + (x1 - x0) * min(pe, p)
        if ex > sx:
            d.line([(sx, y), (ex, y)], fill=col(GREEN, 0.55), width=4)
        if p >= ps + 0.015:
            a = ease(local(p, ps + 0.015, ps + 0.06))
            d.line([(sx, y - 7), (sx, y + 7)], fill=col(GREEN, 0.5 * a), width=2)
            d.text((sx + 5, y + 12), label, font=F_SMALL, fill=col(TEAL, 0.55 * a))
    # Playhead + running procedure clock
    d.ellipse([fill_x - 5, y - 5, fill_x + 5, y + 5], fill=col(GREEN, 0.9))
    ts = phase_timestamp(p)
    tw = d.textlength(ts, font=F_MONO_BIG)
    tx = min(max(fill_x - tw / 2, x0), x1 - tw)
    d.text((tx, y - 34), ts, font=F_MONO_BIG, fill=col(GREEN, 0.85))


def scene_input(d, p, a, frame_idx):
    """Scene 1: multi-stream procedural video input."""
    lp = local(p, 0.0, 0.30)
    # Main viewport
    bx0, by0, bx1, by1 = 160, 120, 760, 520
    rounded(d, [bx0, by0, bx1, by1], 14, outline=col(GREEN, 0.5 * a), width=2, fill=col((1, 22, 16), 0.75 * a))
    # Corner brackets
    L = 26
    for cx, cy, dx, dy in [(bx0, by0, 1, 1), (bx1, by0, -1, 1), (bx0, by1, 1, -1), (bx1, by1, -1, -1)]:
        d.line([(cx + 8 * dx, cy + 8 * dy), (cx + (8 + L) * dx, cy + 8 * dy)], fill=col(GREEN, 0.9 * a), width=3)
        d.line([(cx + 8 * dx, cy + 8 * dy), (cx + 8 * dx, cy + (8 + L) * dy)], fill=col(GREEN, 0.9 * a), width=3)
    # Abstract field: dim concentric arcs suggesting an endoscopic view
    cx, cy = (bx0 + bx1) / 2, (by0 + by1) / 2 + 20
    for i, r in enumerate((70, 120, 175, 235)):
        d.arc([cx - r, cy - r * 0.72, cx + r, cy + r * 0.72], start=200 + i * 14, end=340 + i * 10,
              fill=col(TEAL, (0.30 - i * 0.05) * a), width=3)
    # Two instrument lines entering the field
    reach = ease(min(1.0, lp * 1.6))
    d.line([(bx0 + 30, by1 - 40), (bx0 + 30 + 250 * reach, by1 - 40 - 150 * reach)], fill=col(GREEN, 0.55 * a), width=4)
    d.line([(bx1 - 30, by1 - 60), (bx1 - 30 - 230 * reach, by1 - 60 - 130 * reach)], fill=col(GREEN, 0.40 * a), width=4)
    # Scanning line sweeps with local progress
    sy = by0 + 14 + (by1 - by0 - 28) * (0.5 - 0.5 * math.cos(lp * math.pi * 2))
    d.line([(bx0 + 12, sy), (bx1 - 12, sy)], fill=col(GREEN, 0.35 * a), width=2)
    # REC dot + label
    blink = 0.35 + 0.65 * (0.5 + 0.5 * math.sin(frame_idx * 0.35))
    d.ellipse([bx0 + 20, by0 + 18, bx0 + 32, by0 + 30], fill=col((255, 92, 92), blink * a))
    d.text((bx0 + 40, by0 + 17), "LIVE FEED  ·  1080p60", font=F_MONO, fill=col(TEAL, 0.8 * a))
    d.text((bx0, by0 - 30), "INPUT — PROCEDURAL VIDEO", font=F_TITLE, fill=col(GREEN, 0.9 * a))
    # Auxiliary streams
    labels = ["ENDOSCOPE", "ROOM CAMERA", "DEVICE TELEMETRY"]
    for i, lab in enumerate(labels):
        appear = ease(local(lp, 0.15 + i * 0.18, 0.35 + i * 0.18))
        if appear <= 0:
            continue
        ty0 = 150 + i * 125
        rounded(d, [830, ty0, 1120, ty0 + 92], 10, outline=col(GREEN, 0.4 * a * appear), width=2,
                fill=col((1, 22, 16), 0.7 * a * appear))
        d.text((848, ty0 + 12), lab, font=F_LABEL, fill=col(TEAL, 0.85 * a * appear))
        # Signal squiggle
        pts = []
        for x in range(0, 240, 6):
            yv = math.sin((x + frame_idx * 4) * 0.05 + i * 2) * 10 + math.sin(x * 0.02 + i) * 6
            pts.append((858 + x, ty0 + 58 + yv))
        d.line(pts, fill=col(GREEN, 0.5 * a * appear), width=2)
        d.line([(790, ty0 + 46), (826, ty0 + 46)], fill=col(GREEN, 0.35 * a * appear), width=2)


def scene_layer(d, p, a, frame_idx):
    """Scene 2: the EMMA processing layer."""
    lp = local(p, 0.24, 0.53)
    cx, cy = W / 2, 340
    bw, bh = 380, 260
    box = [cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2]
    pulse = 0.5 + 0.28 * math.sin(frame_idx * 0.18)
    rounded(d, box, 16, outline=col(GREEN, (0.45 + 0.35 * pulse) * a), width=3, fill=col((1, 24, 17), 0.82 * a))
    d.text((cx - d.textlength("EMMA® LAYER", font=F_TITLE) / 2, cy - bh / 2 - 44),
           "EMMA® LAYER", font=F_TITLE, fill=col(GREEN, 0.9 * a))
    # Converging input lines
    for i, sy in enumerate((200, 340, 480)):
        reach = ease(local(lp, 0.02 + i * 0.05, 0.28 + i * 0.05))
        if reach <= 0:
            continue
        x_start, x_end = 90, cx - bw / 2 - 14
        xe = x_start + (x_end - x_start) * reach
        d.line([(x_start, sy), (xe, sy + (cy - sy) * 0.0)], fill=col(GREEN, 0.4 * a), width=3)
        if reach >= 1.0:
            d.polygon([(x_end + 12, sy), (x_end, sy - 6), (x_end, sy + 6)], fill=col(GREEN, 0.6 * a))
    d.text((80, 152), "VIDEO / AUDIO / METADATA", font=F_SMALL, fill=col(TEAL, 0.6 * a))
    # Processing stages light up
    stages = ["Temporal segmentation", "Phase & event detection", "Procedural indexing", "Draft documentation"]
    for i, s in enumerate(stages):
        on = ease(local(lp, 0.25 + i * 0.14, 0.40 + i * 0.14))
        ry = cy - bh / 2 + 36 + i * 50
        rounded(d, [cx - bw / 2 + 28, ry, cx + bw / 2 - 28, ry + 36], 8,
                outline=col(GREEN, (0.18 + 0.4 * on) * a), width=2, fill=col((2, 34, 23), 0.5 * on * a))
        d.text((cx - bw / 2 + 46, ry + 8), s, font=F_LABEL, fill=col(TEAL, (0.45 + 0.5 * on) * a))
        if on >= 1.0:
            dcx = cx + bw / 2 - 48
            d.ellipse([dcx, ry + 12, dcx + 12, ry + 24], outline=col(GREEN, 0.9 * a), width=2)
            d.line([(dcx + 3, ry + 18), (dcx + 5.5, ry + 21), (dcx + 10, ry + 14)], fill=col(GREEN, 0.9 * a), width=2)
    # Outgoing line
    out = ease(local(lp, 0.75, 1.0))
    if out > 0:
        x_start = cx + bw / 2 + 14
        xe = x_start + (1190 - x_start) * out
        d.line([(x_start, cy), (xe, cy)], fill=col(GREEN, 0.4 * a), width=3)
        d.text((x_start + 10, cy - 26), "STRUCTURED OUTPUTS", font=F_SMALL, fill=col(TEAL, 0.6 * a * out))


def scene_outputs(d, p, a, frame_idx):
    """Scene 3: structured outputs — draft note, event timeline, analytics."""
    lp = local(p, 0.48, 0.78)
    d.text((160, 92), "STRUCTURED OUTPUTS", font=F_TITLE, fill=col(GREEN, 0.9 * a))
    # Draft op-note document
    dx0, dy0, dx1, dy1 = 160, 150, 600, 560
    rounded(d, [dx0, dy0, dx1, dy1], 12, outline=col(GREEN, 0.45 * a), width=2, fill=col((1, 22, 16), 0.8 * a))
    rounded(d, [dx0, dy0, dx1, dy0 + 40], 12, fill=col((2, 34, 23), 0.9 * a))
    d.text((dx0 + 18, dy0 + 10), "DRAFT PROCEDURE NOTE  ·  FOR CLINICIAN REVIEW", font=F_LABEL, fill=col(TEAL, 0.9 * a))
    # Redacted-style text lines appear progressively
    widths = [0.9, 0.75, 0.85, 0.6, 0.0, 0.8, 0.7, 0.9, 0.5, 0.0, 0.85, 0.65]
    n_show = lp * len(widths) * 1.3
    yy = dy0 + 64
    for i, wfrac in enumerate(widths):
        if i > n_show:
            break
        grow = ease(min(1.0, n_show - i))
        if wfrac == 0.0:
            yy += 14
            continue
        lw = (dx1 - dx0 - 44) * wfrac * grow
        rounded(d, [dx0 + 22, yy, dx0 + 22 + max(lw, 4), yy + 12], 6, fill=col(TEAL, 0.30 * a))
        yy += 26
    # Blinking caret at the write position
    if lp < 0.98:
        blink = (frame_idx // 8) % 2
        if blink:
            d.rectangle([dx0 + 24, min(yy, dy1 - 24), dx0 + 27, min(yy, dy1 - 24) + 14], fill=col(GREEN, 0.8 * a))
    # Event timeline card
    ex0, ey0, ex1, ey1 = 660, 150, 1120, 330
    rounded(d, [ex0, ey0, ex1, ey1], 12, outline=col(GREEN, 0.45 * a), width=2, fill=col((1, 22, 16), 0.8 * a))
    d.text((ex0 + 18, ey0 + 12), "TIME-STAMPED EVENTS", font=F_LABEL, fill=col(TEAL, 0.9 * a))
    ty = ey0 + 96
    d.line([(ex0 + 24, ty), (ex1 - 24, ty)], fill=col(GREEN, 0.25 * a), width=3)
    events = [(0.08, "00:04"), (0.26, "00:19"), (0.45, "00:38"), (0.62, "00:52"), (0.8, "01:13"), (0.93, "01:26")]
    for i, (fx, lab) in enumerate(events):
        on = ease(local(lp, 0.1 + i * 0.1, 0.22 + i * 0.1))
        if on <= 0:
            continue
        px = ex0 + 24 + (ex1 - ex0 - 48) * fx
        d.line([(px, ty - 12 * on), (px, ty + 12 * on)], fill=col(GREEN, 0.7 * a * on), width=3)
        d.text((px - 16, ty + 18), lab, font=F_MONO, fill=col(TEAL, 0.7 * a * on))
    # Analytics card
    ax0, ay0, ax1, ay1 = 660, 370, 1120, 560
    rounded(d, [ax0, ay0, ax1, ay1], 12, outline=col(GREEN, 0.45 * a), width=2, fill=col((1, 22, 16), 0.8 * a))
    d.text((ax0 + 18, ay0 + 12), "WORKFLOW ANALYTICS", font=F_LABEL, fill=col(TEAL, 0.9 * a))
    bars = [0.55, 0.8, 0.4, 0.95, 0.65, 0.75, 0.3, 0.85]
    bw = (ax1 - ax0 - 60) / len(bars)
    base_y = ay1 - 28
    for i, bh_ in enumerate(bars):
        grow = ease(local(lp, 0.3 + i * 0.05, 0.55 + i * 0.05))
        hpx = 105 * bh_ * grow
        bx = ax0 + 30 + i * bw
        rounded(d, [bx, base_y - hpx, bx + bw - 12, base_y], 4, fill=col(GREEN, (0.25 + 0.3 * bh_) * a))


def scene_enterprise(d, p, a, frame_idx):
    """Scene 4: enterprise / OEM integration fan-out."""
    lp = local(p, 0.74, 1.0)
    cx, cy = W / 2, 330
    d.text((cx - d.textlength("ENTERPRISE INTEGRATION", font=F_TITLE) / 2, 92),
           "ENTERPRISE INTEGRATION", font=F_TITLE, fill=col(GREEN, 0.9 * a))
    # Center node
    r = 66
    pulse = 0.5 + 0.28 * math.sin(frame_idx * 0.18)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col(GREEN, (0.5 + 0.3 * pulse) * a), width=3,
              fill=col((2, 30, 20), 0.85 * a))
    d.text((cx - d.textlength("EMMA®", font=F_TITLE) / 2, cy - 15), "EMMA®", font=F_TITLE, fill=col(GREEN, 0.95 * a))
    nodes = [
        ("OEM PLATFORMS", -420, -110), ("EHR SYSTEMS", 420, -110),
        ("QUALITY & TRAINING", -420, 130), ("ENTERPRISE ANALYTICS", 420, 130),
    ]
    for i, (lab, ox, oy) in enumerate(nodes):
        reach = ease(local(lp, 0.12 + i * 0.12, 0.38 + i * 0.12))
        if reach <= 0:
            continue
        nx, ny = cx + ox, cy + oy
        ang = math.atan2(oy, ox)
        sx, sy = cx + math.cos(ang) * (r + 6), cy + math.sin(ang) * (r + 6)
        exx, eyy = sx + (nx - sx) * reach, sy + (ny - sy) * reach
        d.line([(sx, sy), (exx, eyy)], fill=col(GREEN, 0.45 * a), width=3)
        if reach >= 1.0:
            tw = d.textlength(lab, font=F_NODE)
            bx0, by0 = nx - tw / 2 - 18, ny - 22
            bx1, by1 = nx + tw / 2 + 18, ny + 22
            rounded(d, [bx0, by0, bx1, by1], 10, outline=col(GREEN, 0.6 * a), width=2, fill=col((1, 24, 17), 0.9 * a))
            d.text((nx - tw / 2, ny - 9), lab, font=F_NODE, fill=col(TEAL, 0.95 * a))
    # Closing strapline
    tag = ease(local(lp, 0.62, 0.85))
    if tag > 0:
        t = "Device agnostic  ·  Procedure agnostic  ·  OEM integrated  ·  Enterprise deployable"
        tw = d.textlength(t, font=F_LABEL)
        d.text((cx - tw / 2, 545), t, font=F_LABEL, fill=col(GREEN, 0.9 * a * tag))


SCENES = [
    (scene_input, 0.00, 0.30),
    (scene_layer, 0.24, 0.55),
    (scene_outputs, 0.48, 0.80),
    (scene_enterprise, 0.74, 1.00),
]


def render_frame(i):
    p = i / (N - 1)
    img = BASE.copy()
    for fn, s, e in SCENES:
        a = window(p, s, e)
        if a <= 0:
            continue
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        fn(ImageDraw.Draw(layer), p, a, i)
        img = Image.alpha_composite(img, layer)
    chrome = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_chrome(ImageDraw.Draw(chrome), p)
    img = Image.alpha_composite(img, chrome)
    return np.asarray(img.convert("RGB"))


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    out_mp4 = os.path.join(OUT_DIR, "emma-scroll.mp4")
    out_webm = os.path.join(OUT_DIR, "emma-scroll.webm")
    # Keyframe every frame (-g 1) so browsers can seek to any scroll position instantly.
    w_mp4 = imageio.get_writer(
        out_mp4, fps=FPS, codec="libx264", quality=None, macro_block_size=None,
        ffmpeg_params=["-g", "1", "-crf", "26", "-pix_fmt", "yuv420p",
                       "-profile:v", "high", "-movflags", "+faststart"],
    )
    # VP9 fallback for browsers without H.264 (e.g. codec-free Chromium builds).
    w_webm = imageio.get_writer(
        out_webm, fps=FPS, codec="libvpx-vp9", quality=None, macro_block_size=None,
        ffmpeg_params=["-g", "1", "-crf", "34", "-b:v", "0", "-pix_fmt", "yuv420p",
                       "-cpu-used", "4", "-row-mt", "1"],
    )
    poster = None
    for i in range(N):
        frame = render_frame(i)
        if i == 10:
            poster = frame
        w_mp4.append_data(frame)
        w_webm.append_data(frame)
        if i % 60 == 0:
            print("frame %d/%d" % (i, N), flush=True)
    w_mp4.close()
    w_webm.close()
    Image.fromarray(poster).save(os.path.join(OUT_DIR, "emma-scroll-poster.jpg"), quality=82)
    print("done:", out_mp4, os.path.getsize(out_mp4) / 1e6, "MB;",
          out_webm, os.path.getsize(out_webm) / 1e6, "MB")


if __name__ == "__main__":
    main()
