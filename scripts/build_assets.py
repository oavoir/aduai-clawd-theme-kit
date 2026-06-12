#!/usr/bin/env python3
"""8컷 -> 단색배경 제거 + 정렬 + 512 정사각 webp.
경로/매핑/배경색만 본인 것에 맞게 고치면 어떤 캐릭터든 됨."""
from PIL import Image
import os, platform

THEME_ID = "poodle"   # ← 본인 테마 id(폴더명). prefs의 theme 값과 같아야 함.

# 입력: 8컷(또는 시트에서 자른 셀)이 든 폴더 ← 본인 경로로 수정
SRC = os.path.expanduser("~/Downloads/clawd-poodle-theme/cells")

def userdata_assets():
    s = platform.system()
    if s == "Darwin":
        base = os.path.expanduser("~/Library/Application Support/clawd-on-desk")
    elif s == "Windows":
        base = os.path.join(os.environ.get("APPDATA", ""), "clawd-on-desk")
    else:
        base = os.path.expanduser("~/.config/clawd-on-desk")
    return os.path.join(base, "themes", THEME_ID, "assets")

OUT = userdata_assets()   # 출력: <userData>/themes/<THEME_ID>/assets
os.makedirs(OUT, exist_ok=True)

# (소스파일, 출력이름)
JOBS = [
    ("1_idle.png",            "poodle-idle.webp"),
    ("2_thinking.png",        "poodle-thinking.webp"),
    ("3_working.png",         "poodle-working.webp"),
    ("4_error_fix.png",       "poodle-error.webp"),
    ("5_happy.png",           "poodle-happy.webp"),
    ("6_notification_fix.png","poodle-notification.webp"),
    ("7_sleeping.png",        "poodle-sleeping.webp"),
    ("8_waking.png",          "poodle-waking.webp"),
]

CANVAS = 512
HTARGET = 430   # 캐릭터 최대 높이
WMAX = 470      # 캐릭터 최대 너비
BASELINE = 496  # 캐릭터 바닥이 닿을 y

def is_bg(r, g, b):
    # 민트 그린: 초록이 빨강/파랑보다 충분히 우세 + 밝음
    return (g >= r + 12) and (g >= b + 12) and (g >= 120)

def remove_bg(im):
    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if is_bg(r, g, b):
                px[x, y] = (r, g, b, 0)
    return im

for src, outname in JOBS:
    p = os.path.join(SRC, src)
    im = remove_bg(Image.open(p))
    bbox = im.getbbox()
    if not bbox:
        print("WARN empty", src); continue
    char = im.crop(bbox)
    cw, ch = char.size
    scale = min(HTARGET / ch, WMAX / cw)
    nw, nh = max(1, round(cw * scale)), max(1, round(ch * scale))
    char = char.resize((nw, nh), Image.NEAREST)  # 픽셀아트 유지
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    x = (CANVAS - nw) // 2
    y = BASELINE - nh
    canvas.paste(char, (x, y), char)
    canvas.save(os.path.join(OUT, outname), "WEBP", lossless=True)
    print(f"{outname:28s} char {cw}x{ch} -> {nw}x{nh} @ ({x},{y})")

print("DONE ->", OUT)
