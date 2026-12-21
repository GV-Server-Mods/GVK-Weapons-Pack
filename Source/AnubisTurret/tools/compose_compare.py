"""Lay render_compare.py's views out on one labelled comparison sheet.

    python compose_compare.py <render_dir> <sheet.json> <out.png>

sheet.json: {"blocks": [{"title": "...", "lines": ["..."], "rows": [{"label": "...", "height": 336,
"views": [["B_h0_side", "SIDE"], ...]}]}]}. Blocks run top to bottom, each a framed group of rows; a view is the
render's file name without ".png" and the caption under it. Every image in a row is scaled to the row's height.
"""
import json
import os
import sys
from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont

BG = (43, 56, 70)
FRAME = (88, 104, 120)
TEXT = (225, 230, 235)
DIM = (170, 182, 194)
GAP, MARGIN, PAD = 26, 40, 18
TITLE_H, LINE_H, LABEL_H, CAPTION_H = 50, 32, 38, 58


def font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype("arial.ttf", size)
    except OSError:
        return ImageFont.load_default()


TITLE_FONT, LINE_FONT, LABEL_FONT, CAPTION_FONT = font(34), font(24), font(26), font(18)


@dataclass
class View:
    image: Image.Image
    caption: str


@dataclass
class Row:
    label: str
    height: int
    views: list[View]

    @property
    def width(self) -> int:
        return sum(v.image.width for v in self.views) + GAP * (len(self.views) - 1)

    @property
    def full_height(self) -> int:
        return (LABEL_H if self.label else 0) + self.height + CAPTION_H


@dataclass
class Block:
    title: str
    lines: list[str]
    rows: list[Row]

    @property
    def head(self) -> int:
        return TITLE_H + LINE_H * len(self.lines) + 10

    @property
    def height(self) -> int:
        return self.head + sum(r.full_height for r in self.rows) + GAP


def load_view(render_dir: str, name: str, caption: str, height: int) -> View:
    image = Image.open(os.path.join(render_dir, name + ".png")).convert("RGBA")
    if image.height != height:
        image = image.resize((round(image.width * height / image.height), height), Image.LANCZOS)
    return View(image, caption)


def load_row(render_dir: str, spec: dict) -> Row:
    views = [load_view(render_dir, name, caption, spec["height"]) for name, caption in spec["views"]]
    return Row(spec.get("label", ""), spec["height"], views)


def load_blocks(render_dir: str, sheet_path: str) -> list[Block]:
    with open(sheet_path, encoding="utf-8") as f:
        sheet = json.load(f)
    return [Block(b["title"], b.get("lines", []), [load_row(render_dir, r) for r in b["rows"]])
            for b in sheet["blocks"]]


def draw_row(sheet: Image.Image, draw: ImageDraw.ImageDraw, row: Row, y: int) -> None:
    if row.label:
        draw.text((MARGIN, y), row.label, fill=TEXT, font=LABEL_FONT)
        y += LABEL_H
    x = MARGIN
    for view in row.views:
        sheet.alpha_composite(view.image, (x, y))
        text_w = draw.textlength(view.caption, font=CAPTION_FONT)
        draw.text((x + view.image.width / 2 - text_w / 2, y + row.height + 6), view.caption, fill=DIM,
                  font=CAPTION_FONT)
        x += view.image.width + GAP


def draw_block(sheet: Image.Image, draw: ImageDraw.ImageDraw, block: Block, y: int) -> None:
    draw.rectangle((MARGIN - PAD, y - 14, sheet.width - MARGIN + PAD, y + block.height - 12), outline=FRAME, width=2)
    draw.text((MARGIN, y), block.title, fill=TEXT, font=TITLE_FONT)
    for i, line in enumerate(block.lines):
        draw.text((MARGIN, y + TITLE_H + LINE_H * i), line, fill=TEXT, font=LINE_FONT)
    row_y = y + block.head
    for row in block.rows:
        draw_row(sheet, draw, row, row_y)
        row_y += row.full_height


def compose(blocks: list[Block]) -> Image.Image:
    width = max(row.width for block in blocks for row in block.rows) + 2 * MARGIN
    height = 2 * MARGIN + sum(b.height for b in blocks) + GAP * (len(blocks) - 1)
    sheet = Image.new("RGBA", (width, height), BG + (255,))
    draw = ImageDraw.Draw(sheet)
    y = MARGIN
    for block in blocks:
        draw_block(sheet, draw, block, y)
        y += block.height + GAP
    return sheet


if __name__ == "__main__":
    render_dir, sheet_path, out_path = sys.argv[1:4]
    result = compose(load_blocks(render_dir, sheet_path))
    result.convert("RGB").save(out_path)
    print(out_path, result.size)
