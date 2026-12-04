#!/usr/bin/env python3
"""Render the editorial news card for make.fun news-image-20261204.

Build-time renderer: draws a 1024x1024 broadsheet news card (Phương án A2:
Broadsheet 2x2 from the editorial-news-card-design skill) with PIL and writes
entry.png next to this script. The grader entrypoint (main.py) copies that
PNG to /output/entry.png, because the sandbox runs the Python standard
library only.

Usage: python3 render_card.py [output_path]
"""

import math
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(ROOT, "fonts")
HERO_PATH = os.path.join(ROOT, "assets", "hero.jpg")

# ---------------------------------------------------------------- palette
PAPER = (245, 242, 235)   # #F5F2EB warm newsprint
INK = (20, 19, 16)        # #141310
RED = (166, 28, 36)       # #A61C24
BAND = (234, 229, 219)    # #EAE5DB also-today band
HAIR = (216, 210, 196)    # #D8D2C4 hairlines
GREY = (75, 70, 60)       # #4B463C sapo text
META_GREY = (107, 103, 92)  # #6B675C masthead meta
FAINT = (138, 133, 120)   # #8A8578 category labels / footer

W = H = 1024
PAD_X = 48
CONTENT_W = W - 2 * PAD_X  # 928

# ---------------------------------------------------------------- content
MASTHEAD = "THE DAILY BRIEF"
META_LINE = "WORLD • FRIDAY, DECEMBER 4, 2026"

LEAD_KICKER = "LEAD STORY"
LEAD_HEADLINE = "Russian Strikes Hit Kyiv Mall, Four Killed"
LEAD_SAPO = "Third straight day of aerial attacks on Ukraine's capital, officials say."

# (numeral, category, headline segments, sapo segments)
# segments: list of (text, style) where style is "serif", "serif_black",
# "sans" or "sans_bold"
STORIES = [
    ("02", "CLIMATE",
     [("Supersized El Niño to Persist Into 2027", "serif")],
     [("WMO warns of prolonged extreme weather risk worldwide.", "sans")]),
    ("03", "TECHNOLOGY",
     [("Nvidia Chief Admits AI Chips Diverted to China", "serif")],
     [("Jensen Huang tells US Senate smuggling used complex supply chains.", "sans")]),
    ("04", "ASIA",
     [("Kim Jong Un Ends Historic China Visit", "serif")],
     [("First North Korean state visit to Beijing in ", "sans"),
      ("44", "sans_bold"),
      (" years.", "sans")]),
    ("05", "DEFENSE",
     [("Trump Seeks ", "serif"),
      ("$1.5 Trillion", "serif_black"),
      (" Military Budget", "serif")],
     [("Proposal aims to match China's growing military spending.", "sans")]),
]

ALSO_TODAY = [
    ("turkey", "Turkey", "Magnitude 5.5 earthquake strikes Çorum province"),
    ("france", "France", "Ex-Assad aide detained over 2013 chemical attack"),
    ("india", "India", "Gukesh draws Game 7 at World Chess Championship"),
]

FOOTER = "Sources: The Hindu • Economic Times • Japan Times • Al Jazeera"

# ---------------------------------------------------------------- fonts
_font_cache = {}


def font(style, size):
    key = (style, size)
    if key in _font_cache:
        return _font_cache[key]
    files = {
        "display_black": "NotoSerifDisplay-Black.ttf",
        "display_bold": "NotoSerifDisplay-Bold.ttf",
        "serif": "NotoSerif-Bold.ttf",
        "serif_black": "NotoSerifDisplay-Black.ttf",
        "sans": "NotoSans-Regular.ttf",
        "sans_bold": "NotoSans-Bold.ttf",
        "sans_semi": "NotoSans-SemiBold.ttf",
    }
    f = ImageFont.truetype(os.path.join(FONTS, files[style]), size)
    _font_cache[key] = f
    return f


def line_height(f):
    ascent, descent = f.getmetrics()
    return ascent + descent


# ---------------------------------------------------------------- text utils
def tracked_width(draw, text, f, tracking):
    w = 0
    for ch in text:
        w += draw.textlength(ch, font=f) + tracking
    return w - tracking if text else 0


def draw_tracked(draw, x, y, text, f, fill, tracking, align="left"):
    total = tracked_width(draw, text, f, tracking)
    if align == "center":
        x = x - total / 2
    elif align == "right":
        x = x - total
    cx = x
    for ch in text:
        draw.text((cx, y), ch, font=f, fill=fill)
        cx += draw.textlength(ch, font=f) + tracking
    return total


def wrap_words(draw, words, max_w):
    """words: list of (word, font, fill). Returns list of lines (lists)."""
    lines, cur, cur_w = [], [], 0
    space_w = {}
    for word, f, fill in words:
        ww = draw.textlength(word, font=f)
        sw = space_w.setdefault(f, draw.textlength(" ", font=f))
        add = ww if not cur else sw + ww
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(word, f, fill)], ww
        else:
            cur.append((word, f, fill))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_rich(draw, x, y, segments, size_map, max_w, leading, fill=INK):
    """Draw wrapped rich text. segments: (text, style). size_map: style->size.
    Returns total height consumed."""
    words = []
    for text, style in segments:
        f = font(style, size_map[style])
        for w in text.split(" "):
            if w:
                words.append((w, f, fill))
    lines = wrap_words(draw, words, max_w)
    cy = y
    for line in lines:
        cx = x
        for i, (word, f, fl) in enumerate(line):
            if i:
                cx += draw.textlength(" ", font=f)
            draw.text((cx, cy), word, font=f, fill=fl)
            cx += draw.textlength(word, font=f)
        cy += leading
    return cy - y


# ---------------------------------------------------------------- flags
def draw_flag(draw, kind, x, y, w=30, h=20):
    """Tiny hand-drawn national flags, sharp corners, 1px border."""
    if kind == "france":
        third = w / 3
        draw.rectangle([x, y, x + third, y + h], fill=(0, 85, 164))
        draw.rectangle([x + third, y, x + 2 * third, y + h], fill=(255, 255, 255))
        draw.rectangle([x + 2 * third, y, x + w, y + h], fill=(239, 65, 53))
    elif kind == "india":
        third = h / 3
        draw.rectangle([x, y, x + w, y + third], fill=(255, 153, 51))
        draw.rectangle([x, y + third, x + w, y + 2 * third], fill=(255, 255, 255))
        draw.rectangle([x, y + 2 * third, x + w, y + h], fill=(19, 136, 8))
        cx, cy, r = x + w / 2, y + h / 2, h * 0.30
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(0, 0, 128), width=1)
        draw.ellipse([cx - 1, cy - 1, cx + 1, cy + 1], fill=(0, 0, 128))
    elif kind == "turkey":
        red = (227, 10, 23)
        draw.rectangle([x, y, x + w, y + h], fill=red)
        cx, cy, r = x + w * 0.40, y + h / 2, h * 0.32
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 255, 255))
        r2 = r * 0.82
        draw.ellipse([cx - r2 + r * 0.38, cy - r2, cx + r2 + r * 0.38, cy + r2], fill=red)
        sx, sy, sr = x + w * 0.68, y + h / 2, h * 0.20
        pts = []
        for i in range(10):
            ang = math.radians(-90 + i * 36)
            rad = sr if i % 2 == 0 else sr * 0.42
            pts.append((sx + rad * math.cos(ang), sy + rad * math.sin(ang)))
        draw.polygon(pts, fill=(255, 255, 255))
    draw.rectangle([x, y, x + w - 1, y + h - 1], outline=(160, 155, 140), width=1)


# ---------------------------------------------------------------- hero
def hero_band(width, height, y0_frac=0.15):
    """Cover-crop the hero photo to width x height without distortion."""
    img = Image.open(HERO_PATH).convert("RGB")
    scale = width / img.width
    scaled = img.resize((width, round(img.height * scale)), Image.LANCZOS)
    max_y0 = scaled.height - height
    y0 = max(0, min(round(scaled.height * y0_frac), max_y0))
    return scaled.crop((0, y0, width, y0 + height))


# ---------------------------------------------------------------- render
def render(out_path):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = PAD_X
    x1 = W - PAD_X
    y = 26

    # masthead
    f_title = font("display_black", 54)
    draw_tracked(d, W / 2, y, MASTHEAD, f_title, INK, 1, align="center")
    y += line_height(f_title) + 6

    f_meta = font("sans_bold", 16)
    draw_tracked(d, W / 2, y, META_LINE, f_meta, META_GREY, 3, align="center")
    y += line_height(f_meta) + 12

    # classic double rule: thick over thin
    d.rectangle([x0, y, x1, y + 5], fill=INK)
    d.rectangle([x0, y + 8, x1, y + 10], fill=INK)
    y += 10 + 18

    # hero photo, full width, sharp corners
    hero_h = 196
    img.paste(hero_band(CONTENT_W, hero_h), (x0, y))
    y += hero_h + 16

    # lead story
    f_kicker = font("sans_bold", 16)
    draw_tracked(d, x0, y, LEAD_KICKER, f_kicker, RED, 3)
    y += line_height(f_kicker) + 4

    f_lead = font("display_bold", 41)
    lead_w = d.textlength(LEAD_HEADLINE, font=f_lead)
    if lead_w <= CONTENT_W:
        d.text((x0, y), LEAD_HEADLINE, font=f_lead, fill=INK)
        y += line_height(f_lead) + 4
    else:
        y += draw_rich(d, x0, y, [(LEAD_HEADLINE, "display_bold")],
                       {"display_bold": 41}, CONTENT_W, 47) + 4

    f_sapo = font("sans", 19)
    y += draw_rich(d, x0, y, [(LEAD_SAPO, "sans")], {"sans": 19},
                   CONTENT_W, 25, fill=GREY) + 16

    # 2x2 grid
    d.rectangle([x0, y, x1, y + 1], fill=HAIR)
    y += 1
    col_w = CONTENT_W // 2
    cell_pad = 24
    row_h = 158
    f_num = font("display_black", 32)
    f_cat = font("sans_bold", 12)
    for idx, (num, cat, headline, sapo) in enumerate(STORIES):
        col = idx % 2
        row = idx // 2
        cx = x0 + col * col_w + (cell_pad if col else 0)
        cy = y + row * row_h + 12
        text_w = col_w - cell_pad
        # numeral + category
        d.text((cx, cy), num, font=f_num, fill=RED)
        num_w = d.textlength(num, font=f_num)
        draw_tracked(d, cx + num_w + 10, cy + 12, cat, f_cat, FAINT, 2)
        cy += line_height(f_num) + 2
        cy += draw_rich(d, cx, cy, headline,
                        {"serif": 22, "serif_black": 22}, text_w, 26)
        cy += 2
        draw_rich(d, cx, cy, sapo,
                  {"sans": 16, "sans_bold": 16}, text_w, 21, fill=GREY)
        if col == 0:
            d.rectangle([x0 + col_w, y + row * row_h + 12,
                         x0 + col_w + 1, y + (row + 1) * row_h - 10], fill=HAIR)
    y += 2 * row_h
    d.rectangle([x0, y - row_h, x1, y - row_h + 1], fill=HAIR)
    y += 18

    # also today band
    band_top = y
    band_h = 14 + 20 + 3 * 24 + 16
    d.rectangle([x0, band_top, x1, band_top + band_h], fill=BAND)
    d.rectangle([x0, band_top, x1, band_top + 2], fill=RED)
    by = band_top + 14
    draw_tracked(d, x0 + 20, by, "ALSO TODAY", f_kicker, RED, 3)
    by += line_height(f_kicker) + 4
    f_also = font("sans", 16)
    f_also_b = font("sans_bold", 16)
    for kind, place, brief in ALSO_TODAY:
        draw_flag(d, kind, x0 + 20, by + 1)
        tx = x0 + 20 + 30 + 10
        d.text((tx, by), place, font=f_also_b, fill=INK)
        tx += d.textlength(place, font=f_also_b)
        d.text((tx, by), " — " + brief, font=f_also, fill=GREY)
        by += 24
    y = band_top + band_h + 14

    # footer
    d.rectangle([x0, y, x1, y + 1], fill=HAIR)
    y += 9
    f_foot = font("sans", 14)
    fw = d.textlength(FOOTER, font=f_foot)
    d.text(((W - fw) / 2, y), FOOTER, font=f_foot, fill=FAINT)
    y += line_height(f_foot)

    img.save(out_path, "PNG", optimize=True)
    size = os.path.getsize(out_path)
    print(f"wrote {out_path}: {img.size[0]}x{img.size[1]}, {size} bytes, "
          f"content ends at y={y} (canvas {H})")
    return size


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "entry.png")
    render(out)
