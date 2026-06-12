#!/usr/bin/env python3
"""정지 webp -> 동작별 움직이는 APNG. 픽셀 유지(NEAREST), 바닥 고정.
THEME_ID만 본인 것에 맞추면 됨."""
import math, os, platform
from PIL import Image

THEME_ID = "poodle"   # ← 본인 테마 id(폴더명)

def userdata_assets():
    s = platform.system()
    if s == "Darwin":
        base = os.path.expanduser("~/Library/Application Support/clawd-on-desk")
    elif s == "Windows":
        base = os.path.join(os.environ.get("APPDATA", ""), "clawd-on-desk")
    else:
        base = os.path.expanduser("~/.config/clawd-on-desk")
    return os.path.join(base, "themes", THEME_ID, "assets")

SRC = userdata_assets()
CANVAS = 512

def load(name):
    return Image.open(os.path.join(SRC, name)).convert("RGBA")

def transform(base, bbox, dx, dy, sx, sy):
    left, top, right, bottom = bbox
    cw, ch = right - left, bottom - top
    nw, nh = max(1, round(cw * sx)), max(1, round(ch * sy))
    content = base.crop(bbox).resize((nw, nh), Image.NEAREST)
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    cx = (left + right) / 2 + dx
    nb = bottom + dy
    canvas.paste(content, (round(cx - nw / 2), round(nb - nh)), content)
    return canvas

def save_apng(frames, dur, out):
    frames[0].save(out, save_all=True, append_images=frames[1:],
                   duration=dur, loop=0, disposal=1, blend=0)

def build(name, out, N, dur, fn):
    base = load(name)
    bbox = base.getbbox()
    frames = []
    for i in range(N):
        t = i / N
        dx, dy, sx, sy = fn(i, N, t)
        frames.append(transform(base, bbox, dx, dy, sx, sy))
    save_apng(frames, dur, os.path.join(SRC, out))
    print(f"{out:26s} {N} frames @ {dur}ms")

# 동작 정의 -----------------------------------------------------------
def bob(A):
    def f(i, N, t):
        ph = 2 * math.pi * t
        return 0, -A * (0.5 - 0.5 * math.cos(ph)), 1.0, 1.0
    return f

def tilt_bob(A, T):
    def f(i, N, t):
        ph = 2 * math.pi * t
        return T * math.sin(ph), -A * (0.5 - 0.5 * math.cos(ph)), 1.0, 1.0
    return f

def hop(A):
    def f(i, N, t):
        h = abs(math.sin(math.pi * t * 2))   # 0..1 두 번 점프
        dy = -A * h
        sx = 1 + 0.10 * (1 - h)              # 바닥에서 납작
        sy = 1 - 0.10 * (1 - h)
        return 0, dy, sx, sy
    return f

def shake(A):
    def f(i, N, t):
        return round(A * math.sin(2 * math.pi * 2 * t)), 0, 1.0, 1.0
    return f

def pop(A):
    def f(i, N, t):
        s = 1 + A * math.sin(math.pi * min(t * 2, 1))
        return 0, 0, s, s
    return f

def breathe(A):
    def f(i, N, t):
        ph = 2 * math.pi * t
        k = 0.5 - 0.5 * math.cos(ph)
        return 0, -2 * k, 1 - 0.5 * A * k, 1 + A * k
    return f

def stretch(A):
    def f(i, N, t):
        ph = 2 * math.pi * t
        k = 0.5 - 0.5 * math.cos(ph)
        return 0, -4 * k, 1.0, 1 + A * k
    return f

JOBS = [
    ("poodle-idle.webp",         "poodle-idle.apng",         14, 120, bob(5)),
    ("poodle-thinking.webp",     "poodle-thinking.apng",     14, 140, tilt_bob(4, 2)),
    ("poodle-working.webp",      "poodle-working.apng",       8,  70, bob(4)),
    ("poodle-error.webp",        "poodle-error.apng",         8,  60, shake(3)),
    ("poodle-happy.webp",        "poodle-happy.apng",        10,  70, hop(16)),
    ("poodle-notification.webp", "poodle-notification.apng", 10,  80, pop(0.10)),
    ("poodle-sleeping.webp",     "poodle-sleeping.apng",     14, 200, breathe(0.05)),
    ("poodle-waking.webp",       "poodle-waking.apng",       12, 140, stretch(0.07)),
]

for src, out, N, dur, fn in JOBS:
    build(src, out, N, dur, fn)
print("DONE")
