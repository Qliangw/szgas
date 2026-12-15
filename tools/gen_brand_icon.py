#!/usr/bin/env python3
"""Generate brand icons (custom_components/szgas/brand/).

火苗形状取自 Material Design Icons 的 `fire` 图标（Apache-2.0），
双子路径：外焰轮廓 + 内焰镂空，这里外层浅蓝、内层白。
蓝色系：燃气蓝焰主题。

用法: python tools/gen_brand_icon.py
输出: icon.png(256) logo.png(512) logo@2x.png(1024) icon.svg
"""

from __future__ import annotations

import re
from pathlib import Path

from PIL import Image, ImageDraw

OUT = Path(__file__).resolve().parent.parent / "custom_components/szgas/brand"

# @mdi/svg 7.4.47 `fire` 的 path d（原样提取，24x24 viewBox）
FIRE_PATH = (
    "M17.66 11.2C17.43 10.9 17.15 10.64 16.89 10.38C16.22 9.78 15.46 9.35 14.82 8.72"
    "C13.33 7.26 13 4.85 13.95 3C13 3.23 12.17 3.75 11.46 4.32C8.87 6.4 7.85 10.07 "
    "9.07 13.22C9.11 13.32 9.15 13.42 9.15 13.55C9.15 13.77 9 13.97 8.8 14.05"
    "C8.57 14.15 8.33 14.09 8.14 13.93C8.08 13.88 8.04 13.83 8 13.76C6.87 12.33 "
    "6.69 10.28 7.45 8.64C5.78 10 4.87 12.3 5 14.47C5.06 14.97 5.12 15.47 5.29 "
    "15.97C5.43 16.57 5.7 17.17 6 17.7C7.08 19.43 8.95 20.67 10.96 20.92C13.1 "
    "21.19 15.39 20.8 17.03 19.32C18.86 17.66 19.5 15 18.56 12.72L18.43 12.46"
    "C18.22 12 17.66 11.2 17.66 11.2"
    "M14.5 17.5C14.22 17.74 13.76 18 13.4 18.1C12.28 18.5 11.16 17.94 10.5 17.28"
    "C11.69 17 12.4 16.12 12.61 15.23C12.78 14.43 12.46 13.77 12.33 13C12.21 "
    "12.26 12.23 11.63 12.5 10.94C12.69 11.32 12.89 11.7 13.13 12C13.9 13 15.11 "
    "13.44 15.37 14.8C15.41 14.94 15.43 15.08 15.43 15.23C15.46 16.05 15.1 16.95 "
    "14.5 17.5H14.5Z"
)

# @mdi/svg 7.4.47 `fire` 的 path d（原样提取，24x24 viewBox）

# 园林八角门洞 + 燃气火苗
BG_TOP = (66, 165, 245)
BG_BOT = (13, 71, 161)
FLAME_OUT = (179, 229, 252)
FLAME_IN = (255, 255, 255)

import math


def octagon_pts(cx: float, cy: float, apothem: float) -> list[tuple[float, float]]:
    """平顶八角形顶点（园林门洞形）。apothem=边到中心距。"""
    r = apothem / math.cos(math.radians(22.5))
    return [
        (cx + r * math.cos(math.radians(22.5 + 45 * k)),
         cy + r * math.sin(math.radians(22.5 + 45 * k)))
        for k in range(8)
    ]

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)"


def _bezier(p0, p1, p2, p3, n=48):
    """三次贝塞尔采样（含终点）。"""
    pts = []
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        pts.append(
            (
                u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
                u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
            )
        )
    return pts


def path_polygons(d: str) -> list[list[tuple[float, float]]]:
    """SVG path (M/L/C/H/Z, 绝对坐标) -> 顶点列表（每段一条）。"""
    polys: list[list[tuple[float, float]]] = []
    poly: list[tuple[float, float]] = []
    cur = start = (0.0, 0.0)
    for cmd, args_str in re.findall(r"([MLCHZ])([^A-Za-z]*)", d):
        args = [float(v) for v in re.findall(_NUM, args_str)]
        if cmd == "M":
            if poly:
                polys.append(poly)
            cur = (args[0], args[1])
            start = cur
            poly = [cur]
        elif cmd == "C":
            for i in range(0, len(args) - 5, 6):
                poly.extend(
                    _bezier(cur, (args[i], args[i + 1]),
                            (args[i + 2], args[i + 3]), (args[i + 4], args[i + 5]))
                )
                cur = (args[i + 4], args[i + 5])
        elif cmd == "L":
            cur = (args[0], args[1])
            poly.append(cur)
        elif cmd == "H":
            cur = (args[0], cur[1])
            poly.append(cur)
        elif cmd == "Z":
            if poly:
                polys.append(poly)
            poly = []
    if poly:
        polys.append(poly)
    return polys


def render(size: int) -> Image.Image:
    """图标：蓝渐变满底圆角方 + 白色八角窗框（园林门洞）+ MDI fire 火苗。"""
    s = size / 256
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    bg = Image.new("RGBA", (size, size))
    for y in range(size):
        t = y / size
        row = tuple(int(BG_TOP[i] * (1 - t) + BG_BOT[i] * t) for i in range(3))
        ImageDraw.Draw(bg).line([(0, y), (size, y)], fill=row + (255,))
    mask = Image.new("L", (size, size), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, size - 1, size - 1], radius=int(48 * s), fill=255
    )
    img.paste(bg, (0, 0), mask)

    d = ImageDraw.Draw(img)
    # 八角窗框：白色描边（八条边用宽线，joint 圆角连接）
    oct256 = octagon_pts(128, 126, 86)
    pts = [(x * s, y * s) for x, y in oct256]
    w = int(9 * s)
    for i in range(8):
        d.line([pts[i], pts[(i + 1) % 8]], fill=FLAME_IN + (255,), width=w, joint="curve")

    # 火苗：MDI fire 双子路径，窗框内居中
    k = 7.6 * s
    off_x = (128 - 12.25 * 7.6) * s
    off_y = (124 - 12.0 * 7.6) * s
    polys = path_polygons(FIRE_PATH)
    draw_pts = [
        [(x * k + off_x, y * k + off_y) for x, y in p] for p in polys
    ]
    d.polygon(draw_pts[0], fill=FLAME_OUT + (255,))
    if len(draw_pts) > 1:
        d.polygon(draw_pts[1], fill=FLAME_IN + (255,))
    return img


def ascii_preview(path: Path, w=40) -> str:
    """终端自检用 ASCII 预览（亮度灰阶）。"""
    g = Image.open(path).convert("L").resize((w, w))
    px = g.load()
    ramp = " .:-=+*#%@"
    return "\n".join(
        "".join(ramp[min(9, px[x, y] * 10 // 256)] for x in range(w))
        for y in range(w)
    )


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    render(256).save(OUT / "icon.png")
    render(512).save(OUT / "logo.png")
    render(1024).save(OUT / "logo@2x.png")

    # 矢量版与 PNG 同源同色：蓝底圆角方 + 白色八角窗框 + 火苗
    inner_start = FIRE_PATH.index("M14.5")
    oct = " ".join(
        f"{x/256*24:.2f},{y/256*24:.2f}" for x, y in octagon_pts(128, 126, 86)
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24">
<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1">
<stop offset="0" stop-color="rgb{BG_TOP}"/><stop offset="1" stop-color="rgb{BG_BOT}"/>
</linearGradient></defs>
<rect width="24" height="24" rx="4.5" fill="url(#bg)"/>
<polygon points="{oct}" fill="none" stroke="#fff" stroke-width="0.84"
 stroke-linejoin="round"/>
<g transform="translate(3.29,3.07) scale(0.712)">
<path d="{FIRE_PATH}" fill="rgb{FLAME_OUT}" fill-rule="evenodd"/>
<path d="{FIRE_PATH[inner_start:]}" fill="#fff"/>
</g></svg>
"""
    (OUT / "icon.svg").write_text(svg, encoding="utf-8")
    print("written:", OUT)
    print(ascii_preview(OUT / "icon.png"))


if __name__ == "__main__":
    main()