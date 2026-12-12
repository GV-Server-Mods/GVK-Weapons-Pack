"""Lay render_compare.py's views of several versions out on one labelled sheet.

    python compose_compare.py <render_dir> <labels.json> <out.png>

labels.json: [{"prefix": "A", "title": "...", "lines": ["...", "..."]}, ...]; one block per entry, top to bottom,
all in the same framing. Each block: side, front and top at rest, then three-quarter at rest, the side at 45 degrees
up and two views from behind at 45 degrees up.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src, labels_path, out = sys.argv[1:4]
BG = (43, 56, 70)
LINE = (88, 104, 120)
TEXT = (225, 230, 235)
GAP, MARGIN = 26, 40
ROWS = [[("side", "SIDE, AT REST"), ("front", "FRONT"), ("top", "TOP")],
        [("persp", "THREE-QUARTER, AT REST"), ("side45", "SIDE, 45 UP"), ("behind45", "FROM BEHIND, 45 UP"),
         ("rear45", "REAR, 45 UP")]]
ROW_HEIGHT = [336, 500]


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


def load(prefix, name, height):
    im = Image.open(os.path.join(src, "%s_%s.png" % (prefix, name))).convert("RGBA")
    if im.height != height:
        im = im.resize((round(im.width * height / im.height), height), Image.LANCZOS)
    return im


with open(labels_path, encoding="utf-8") as f:
    blocks = json.load(f)
title_font, line_font, view_font = font(34), font(24), font(18)
laid = []
width = 0
for block in blocks:
    rows = [[(load(block["prefix"], name, h), caption) for name, caption in row] for row, h in zip(ROWS, ROW_HEIGHT)]
    width = max([width] + [sum(im.width for im, _ in row) + GAP * (len(row) - 1) for row in rows])
    laid.append((block, rows))
head = 50 + 32 * max(len(b["lines"]) for b in blocks)
block_h = head + sum(ROW_HEIGHT) + 2 * 34 + GAP
W = width + 2 * MARGIN
H = MARGIN + len(blocks) * block_h + (len(blocks) - 1) * GAP + MARGIN
sheet = Image.new("RGBA", (W, H), BG + (255,))
d = ImageDraw.Draw(sheet)
y = MARGIN
for block, rows in laid:
    d.rectangle((MARGIN - 18, y - 14, W - MARGIN + 18, y + block_h - 12), outline=LINE, width=2)
    d.text((MARGIN, y), block["title"], fill=TEXT, font=title_font)
    for i, line in enumerate(block["lines"]):
        d.text((MARGIN, y + 48 + 32 * i), line, fill=TEXT, font=line_font)
    row_y = y + head
    for row, h in zip(rows, ROW_HEIGHT):
        x = MARGIN
        for im, caption in row:
            sheet.alpha_composite(im, (x, row_y))
            d.text((x + im.width / 2 - d.textlength(caption, font=view_font) / 2, row_y + h + 6), caption,
                   fill=(170, 182, 194), font=view_font)
            x += im.width + GAP
        row_y += h + 34
    y += block_h + GAP
sheet.convert("RGB").save(out)
print(out, sheet.size)
