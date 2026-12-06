# -*- coding: utf-8 -*-
"""梗图卡片导出：Pillow 绘制单张 / 批量图集，支持配色与排版"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1350
FONT_CN = r"C:\Windows\Fonts\msyh.ttc"
FONT_CN_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"

# 可选配色：(顶部渐变, 底部渐变, 主色, 标签底)
PALETTES = {
    "橙粉": ((255, 154, 86), (255, 106, 136), (255, 90, 60), (255, 241, 236)),
    "青绿": ((72, 199, 163), (38, 158, 142), (20, 130, 112), (232, 248, 244)),
    "海洋蓝": ((86, 156, 255), (64, 108, 224), (48, 96, 210), (232, 240, 255)),
    "暗夜紫": ((126, 92, 214), (88, 64, 160), (110, 78, 200), (238, 232, 252)),
}


def _gradient_bg(w, h, top, bottom):
    img = Image.new("RGB", (w, h), top)
    dr = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        dr.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def _wrap(draw, text, font, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        trial = cur + ch
        if draw.textlength(trial, font=font) <= max_w:
            cur = trial
        else:
            lines.append(cur); cur = ch
    if cur:
        lines.append(cur)
    return lines


def _draw_one(zh: str, en: str, palette_name: str, layout: str):
    top, bottom, brand, tag_bg = PALETTES.get(palette_name, PALETTES["橙粉"])
    img = _gradient_bg(W, H, top, bottom)
    dr = ImageDraw.Draw(img)

    mx, my = 70, 110
    dr.rounded_rectangle([mx, my, W - mx, H - my], radius=48, fill=(255, 255, 255))

    f_tag = ImageFont.truetype(FONT_CN, 30)
    f_zh = ImageFont.truetype(FONT_CN, 40)
    f_en = ImageFont.truetype(FONT_CN_BOLD, 56)
    f_foot = ImageFont.truetype(FONT_CN, 26)

    tag = "现在就出发 · 散装英语"
    tw = dr.textlength(tag, font=f_tag)
    tx = (W - tw) / 2
    dr.rounded_rectangle([tx - 30, my + 50, tx + tw + 30, my + 104], radius=27, fill=tag_bg)
    dr.text((tx, my + 60), tag, font=f_tag, fill=brand)

    align_center = layout != "left"
    text_x = mx + 60 if not align_center else 0

    y = my + 200
    zh_lines = _wrap(dr, zh, f_zh, W - 2 * mx - 80)
    for line in zh_lines:
        lw = dr.textlength(line, font=f_zh)
        x = (W - lw) / 2 if align_center else text_x
        dr.text((x, y), line, font=f_zh, fill=(43, 35, 51))
        y += 58

    dr.line([(mx + 90, y + 30), (W - mx - 90, y + 30)], fill=(241, 230, 226), width=3)
    y += 80

    en_lines = _wrap(dr, en, f_en, W - 2 * mx - 80)
    for line in en_lines:
        lw = dr.textlength(line, font=f_en)
        x = (W - lw) / 2 if align_center else text_x
        dr.text((x, y), line, font=f_en, fill=brand)
        y += 76

    foot = "别管单词意思，大声念出来 —— 谜底就在发音上"
    fw = dr.textlength(foot, font=f_foot)
    dr.text(((W - fw) / 2, H - my - 90), foot, font=f_foot, fill=(122, 111, 134))
    return img


def make_card(zh: str, en: str, out_path: str, palette: str = "橙粉", layout: str = "center"):
    img = _draw_one(zh, en, palette, layout)
    img.save(out_path, "PNG")
    return out_path


def make_cards(items: list, out_dir: str, palette: str = "橙粉", layout: str = "center"):
    """批量导出图集。items: [{zh, en}]，返回保存路径列表。"""
    os.makedirs(out_dir, exist_ok=True)
    paths = []
    for i, it in enumerate(items, start=1):
        p = os.path.join(out_dir, f"散装梗图_{i:02d}.png")
        make_card(it["zh"], it["en"], p, palette, layout)
        paths.append(p)
    return paths


def make_grid(items: list, out_path: str, palette: str = "橙粉", layout: str = "center"):
    """把最多 9 条拼成一张 3x3 九宫格分享长图。items: [{zh, en}]。"""
    cells = [_draw_one(it["zh"], it["en"], palette, layout) for it in items[:9]]
    cell_w, cell_h = 360, 450
    gap, pad = 24, 40
    cols = 3
    rows = (len(cells) + cols - 1) // cols
    W = pad * 2 + cols * cell_w + (cols - 1) * gap
    H = pad * 2 + rows * cell_h + (rows - 1) * gap
    img = Image.new("RGB", (W, H), (247, 241, 238))
    for i, c in enumerate(cells):
        r, col = divmod(i, cols)
        c = c.resize((cell_w, cell_h))
        x = pad + col * (cell_w + gap)
        y = pad + r * (cell_h + gap)
        img.paste(c, (x, y))
    img.save(out_path, "PNG")
    return out_path
