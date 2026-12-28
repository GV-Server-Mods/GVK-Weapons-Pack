"""Draw the cardboard box's texture sheet: battered brown board with stencils, stains, tape and scuffs, all from code.

    python carton_sheet.py <folder> [--size 1024]

Writes GVK_DroneCarton_cm.tif, _ng.tif and _add.tif for SEUT to convert. The folder's path must contain Textures, since
SEUT keeps the path from there on. Needs numpy, Pillow and Windows' Stencil font.
"""
import argparse
import math
import os
import sys
import zlib
from collections.abc import Callable, Sequence

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
from carton_layout import REGIONS, SHEET, TEXTURE, Region  # noqa: E402

Array = np.ndarray
Color = tuple[int, int, int]

FINER = 2                           # drawn at this many times the size, then scaled down
STENCIL = r"C:\Windows\Fonts\STENCIL.TTF"
BOARD, BARE, INK, RED = (158, 112, 66), (196, 155, 106), (34, 26, 20), (140, 30, 22)
PACKING, DUCT = (150, 104, 54), (118, 120, 121)
FLUTE = 0.027                       # metres from wave to wave in the board
DULL, TAPED = 0.07, 0.40            # gloss: Keen's cloth lies between 0.05 and 0.13


class Panel:
    """One panel's picture: colour, gloss, and height in millimetres."""

    def __init__(self, region: Region, scale: float, seed: int) -> None:
        self.scale = scale
        self.size = max(4, round(region.w * scale)), max(4, round(region.h * scale))
        self.random = np.random.default_rng(seed)
        self.waves = 0.5 + 0.5 * np.sin(np.arange(self.size[0]) / scale / FLUTE * math.tau)[None, :].repeat(self.size[1], 0)
        self.wear = np.clip((self.noise((0.20, 1), (0.08, 1), (0.027, 0.9), (0.012, 0.7)) - 0.36) * 7, 0, 1)
        clouds = self.noise((1.70, 1), (0.67, 0.7), (0.30, 0.5), (0.13, 0.3))
        self.grain = self.noise((0.030, 1), (0.013, 1), (0.007, 0.8)) - 0.5
        tone = (0.80 + 0.34 * clouds + 0.14 * self.grain) * (0.972 + 0.042 * self.waves)
        self.color = np.array(BOARD, np.float32) * tone[..., None]
        self.gloss = np.full(tone.shape, DULL, np.float32)
        self.height = 0.7 * self.waves + 0.8 * self.grain
        self.darken(0.38 * np.clip((self.noise((1.0, 1), (0.40, 0.8), (0.167, 0.6), (0.067, 0.4)) - 0.54) * 4, 0, 1))

    def noise(self, *octaves: tuple[float, float]) -> Array:
        """Soft noise from 0 to 1 out of layers of (cell in metres, weight)."""
        total = np.zeros((self.size[1], self.size[0]), np.float32)
        for cell, weight in octaves:
            px = max(1.0, cell * self.scale)
            columns, rows = (math.ceil(side / px) + 3 for side in self.size)
            grid = Image.fromarray((self.random.random((rows, columns)) * 255).astype(np.uint8))
            grid = grid.resize((round(columns * px), round(rows * px)), Image.Resampling.BICUBIC)
            total += weight * np.asarray(grid.crop((round(px), round(px), round(px) + self.size[0], round(px) + self.size[1])), np.float32) / 255
        return total / sum(weight for _, weight in octaves)

    def mask(self, draw: Callable[[ImageDraw.ImageDraw], None], soft: float = 0.0) -> Array:
        image = Image.new("L", self.size, 0)
        draw(ImageDraw.Draw(image))
        return np.asarray(image.filter(ImageFilter.GaussianBlur(soft * self.scale)) if soft else image, np.float32) / 255

    def px(self, points: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
        """Metres from the panel's upper left corner to pixels."""
        return [(x * self.scale, y * self.scale) for x, y in points]

    def darken(self, amount: Array) -> None:
        self.color *= (1 - amount)[..., None]

    def lay(self, mask: Array, color: Color) -> None:
        self.color += (np.array(color, np.float32) - self.color) * mask[..., None]

    def stencil(self, text: str, middle: tuple[float, float], size: float, color: Color, lean: float = 0.0) -> None:
        font = ImageFont.truetype(STENCIL, round(size * self.scale))
        box = font.getbbox(text)
        word = Image.new("L", (round(box[2]) + 8, round(box[3]) + 8), 0)
        ImageDraw.Draw(word).text((4, 4), text, font=font, fill=255)
        word = word.rotate(lean, expand=True, resample=Image.Resampling.BICUBIC)
        page = Image.new("L", self.size, 0)
        page.paste(word, (round(middle[0] * self.scale - word.width / 2), round(middle[1] * self.scale - word.height / 2)), word)
        self.lay(np.asarray(page, np.float32) / 255 * self.wear * 0.86, color)

    def arrows_down(self, middle: tuple[float, float], size: float) -> None:
        """The two this-way-up arrows, the wrong way up."""
        shape = ((-0.42, -0.1), (0, -0.9), (0.42, -0.1), (0.17, -0.1), (0.17, 0.7), (-0.17, 0.7), (-0.17, -0.1))
        x, y = middle

        def draw(pen: ImageDraw.ImageDraw) -> None:
            for side in (-0.62, 0.62):
                pen.polygon(self.px([(x + (side + a) * size, y - b * size) for a, b in shape]), fill=255)
            pen.rectangle(self.px([(x - 1.25 * size, y - 0.91 * size), (x + 1.25 * size, y - 0.85 * size)]), fill=255)
        self.lay(self.mask(draw) * self.wear * 0.86, INK)

    def stain(self, middle: tuple[float, float], radius: float) -> None:
        """A dried puddle: a darker patch with a dark rim."""
        ys, xs = np.mgrid[0:self.size[1], 0:self.size[0]] / self.scale
        away = np.hypot(xs - middle[0], ys - middle[1]) + (self.noise((0.37, 1), (0.15, 0.6)) - 0.5) * 0.5
        rim = np.exp(-(((away - radius + 0.023) / 0.020) ** 2))
        self.darken(0.20 * np.clip((radius - away) / 0.033, 0, 1) + 0.34 * rim)

    def scuffs(self) -> None:
        """Places where the top paper has torn off and the waves show."""
        bare = np.clip((self.noise((0.43, 1), (0.167, 1), (0.053, 0.7), (0.017, 0.5)) - 0.68) * 26, 0, 1)
        self.color += (np.array(BARE, np.float32) * (0.82 + 0.30 * self.waves)[..., None] - self.color) * (0.75 * bare)[..., None]
        self.height += bare * (1.6 * self.waves - 1.4)

    def creases(self, count: int) -> None:
        width, height = (side / self.scale for side in self.size)
        for _ in range(count):
            place, way = self.random.random(2) * (width, height), self.random.random() * math.tau
            path = [tuple(place)]
            for _ in range(5):
                way += self.random.normal() * 0.35
                place = place + np.array([math.cos(way), math.sin(way)]) * self.random.uniform(0.05, 0.15)
                path.append(tuple(place))
            line = self.mask(lambda pen: pen.line(self.px(path), fill=230, width=max(1, round(0.008 * self.scale))), soft=0.004)
            self.darken(0.42 * line)
            self.height -= 3.0 * line

    def tape(self, outline: Sequence[tuple[float, float]], color: Color, cover: float) -> None:
        strip = self.mask(lambda pen: pen.polygon(self.px(outline), fill=255), soft=0.002)
        streaks = 0.88 + 0.24 * self.noise((0.20, 1), (0.012, 1))
        self.color += (np.array(color, np.float32) * streaks[..., None] - self.color) * (strip * cover)[..., None]
        self.gloss += (TAPED - self.gloss) * strip
        self.height += strip * (1.0 - 0.7 * self.height)

    def rubbed_edges(self) -> None:
        ys, xs = np.mgrid[0:self.size[1], 0:self.size[0]] / self.scale
        width, height = (side / self.scale for side in self.size)
        inward = np.minimum(np.minimum(xs, width - xs), np.minimum(ys, height - ys))
        self.darken(0.30 * np.clip(1 - inward / (0.02 + 0.07 * self.noise((0.20, 1), (0.05, 1))), 0, 1))


def draw_top(p: Panel) -> None:
    p.stencil("KEEP DRY", (0.90, 1.92), 0.373, INK, lean=6)
    p.stencil("THIS SIDE DOWN", (2.71, 0.92), 0.240, RED, lean=-3)
    p.stain((2.55, 2.20), 0.57)
    p.stain((0.18, 0.61), 0.40)
    p.scuffs()
    p.creases(4)
    p.tape([(1.74, -0.03), (1.90, -0.03), (1.907, 2.45), (1.84, 2.40), (1.79, 2.48), (1.744, 2.42)], PACKING, 0.72)


def draw_side(p: Panel) -> None:
    p.stencil("FRAGILE", (1.10, 0.42), 0.50, RED)
    p.arrows_down((2.57, 0.60), 0.293)
    p.stencil("1 x MARMOT DRONE   (NEW)", (1.16, 0.82), 0.158, INK)
    p.stain((1.90, 1.10), 0.63)
    p.scuffs()
    p.creases(5)


def draw_back(p: Panel) -> None:
    p.stencil("FRAGILE", (1.09, 0.58), 0.433, RED)
    p.scuffs()
    p.creases(4)
    p.tape([(1.74, 0), (1.90, 0), (1.90, 0.84), (1.82, 0.80), (1.74, 0.86)], PACKING, 0.72)


def draw_plain(p: Panel) -> None:
    p.scuffs()
    p.creases(3)


def draw_duct_tape(p: Panel) -> None:
    width, height = (side / p.scale for side in p.size)
    p.height[:] = 0
    p.tape([(-0.1, -0.1), (width + 0.1, -0.1), (width + 0.1, height + 0.1), (-0.1, height + 0.1)], DUCT, 1.0)
    p.darken(0.25 * np.clip((p.noise((0.20, 1), (0.04, 1)) - 0.5) * 4, 0, 1))
    p.creases(3)


def draw_cut(p: Panel) -> None:
    """The board seen edge on: two papers and the wave between them."""
    ys, xs = np.mgrid[0:p.size[1], 0:p.size[0]]
    down = ys / p.size[1]
    paper = (down < 0.16) | (down > 0.84) | (np.abs(down - 0.5 - 0.32 * np.sin(xs / p.scale / (2 * FLUTE) * math.tau)) < 0.15)
    p.color[:] = np.where(paper[..., None], BARE, (62, 42, 26))
    p.height[:] = np.where(paper, 0.0, -2.0)


DRAWN: dict[str, Callable[[Panel], None]] = {"top": draw_top, "side": draw_side, "back": draw_back, "duct_tape": draw_duct_tape, "cut": draw_cut}


def paste(sheet: Array, picture: Array, region: Region, scale: float, margin: int) -> None:
    """Put a panel's picture on the sheet, its border carried on outward so nothing else bleeds in at a distance."""
    if region.turned:
        picture = np.rot90(picture, -1)
    wide = np.pad(picture, ((margin, margin), (margin, margin), (0, 0)), mode="edge")
    top, left = round(region.y * scale) - margin, round(region.x * scale) - margin
    y0, x0 = max(0, top), max(0, left)
    y1, x1 = min(sheet.shape[0], top + wide.shape[0]), min(sheet.shape[1], left + wide.shape[1])
    sheet[y0:y1, x0:x1] = wide[y0 - top:y1 - top, x0 - left:x1 - left]


def draw_sheet(size: int) -> Array:
    """The whole sheet at the finished size: red, green, blue, gloss (0 to 1), height (millimetres)."""
    scale = size * FINER / SHEET
    sheet = np.zeros((size * FINER, size * FINER, 5), np.float32)
    sheet[..., :4] = (*BOARD, DULL)
    for name, region in REGIONS.items():
        panel = Panel(region, scale, zlib.crc32(name.encode()))
        DRAWN.get(name, draw_plain)(panel)
        if name not in ("inside", "duct_tape", "cut"):
            panel.rubbed_edges()
        paste(sheet, np.dstack([panel.color, panel.gloss, panel.height]), region, scale, margin=round(0.018 * scale))
    return sheet.reshape(size, FINER, size, FINER, 5).mean((1, 3))


def bumps(height: Array, scale: float) -> Array:
    """The normal map of a height picture, green up as in the game's own."""
    down, across = np.gradient(height / 1000 * scale)
    normal = np.dstack([-across, down, np.ones_like(height)])
    return normal / np.linalg.norm(normal, axis=2, keepdims=True) * 0.5 + 0.5


def save(folder: str, kind: str, color: Array, alpha: Array) -> None:
    """Both from 0 to 1."""
    pixels = (np.clip(np.dstack([color, alpha]), 0, 1) * 255).round().astype(np.uint8)
    Image.fromarray(pixels, "RGBA").save(os.path.join(folder, f"{TEXTURE}_{kind}.tif"))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("--size", type=int, default=1024)
    args = parser.parse_args()
    os.makedirs(args.folder, exist_ok=True)
    sheet = draw_sheet(args.size)
    none, full = np.zeros(sheet.shape[:2]), np.ones(sheet.shape[:2])
    save(args.folder, "cm", sheet[..., :3] / 255, none)                                     # no metal
    save(args.folder, "ng", bumps(sheet[..., 4], args.size / SHEET), sheet[..., 3])
    save(args.folder, "add", np.dstack([full, none, none]), none)                           # no glow, takes no paint


if __name__ == "__main__":
    main()
