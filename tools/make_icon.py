# -*- coding: utf-8 -*-
"""生成应用图标 assets/app.png 与 assets/app.ico（多尺寸）"""
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
os.makedirs(ASSETS, exist_ok=True)

S = 1024
TOP = (255, 154, 86)    # 橙
BOTTOM = (255, 106, 136) # 粉
BRAND = (255, 90, 60)


def gradient_bg(size):
    img = Image.new("RGB", (size, size), TOP)
    dr = ImageDraw.Draw(img)
    for y in range(size):
        t = y / size
        r = int(TOP[0] + (BOTTOM[0] - TOP[0]) * t)
        g = int(TOP[1] + (BOTTOM[1] - TOP[1]) * t)
        b = int(TOP[2] + (BOTTOM[2] - TOP[2]) * t)
        dr.line([(0, y), (size, y)], fill=(r, g, b))
    return img


def rounded_mask(size, radius):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=radius, fill=255)
    return m


def main():
    img = gradient_bg(S)

    # 圆盘投影
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse([232, 258, 792, 818], fill=(120, 40, 60, 70))
    img = Image.alpha_composite(img.convert("RGBA"), shadow)

    dr = ImageDraw.Draw(img)

    # 白色圆盘
    cx, cy, r = 512, 470, 318
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))

    # 主字母 A
    arial = r"C:\Windows\Fonts\arialbd.ttf"
    font_a = ImageFont.truetype(arial, 380)
    txt = "A"
    bb = dr.textbbox((0, 0), txt, font=font_a)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    dr.text((cx - tw / 2 - bb[0], cy - th / 2 - bb[1] - 10), txt, font=font_a, fill=BRAND)

    # 底部声波条（代表开口朗读）
    bars = [0.5, 0.8, 1.0, 0.8, 0.5]
    bw = 26
    gap = 18
    total = len(bars) * bw + (len(bars) - 1) * gap
    x0 = cx - total / 2
    by = cy + 210
    for i, h in enumerate(bars):
        bh = int(70 * h)
        dr.rounded_rectangle([x0 + i * (bw + gap), by - bh, x0 + i * (bw + gap) + bw, by],
                             radius=10, fill=BRAND)

    # 点缀小星
    dr.ellipse([720, 170, 760, 210], fill=(255, 255, 255, 230))
    dr.ellipse([250, 230, 278, 258], fill=(255, 255, 255, 200))

    # 圆角方形裁边
    mask = rounded_mask(S, 220)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(img, (0, 0), mask)

    png_path = os.path.join(ASSETS, "app.png")
    ico_path = os.path.join(ASSETS, "app.ico")
    out.save(png_path)
    out.save(ico_path, sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("saved", png_path, ico_path)


if __name__ == "__main__":
    main()
