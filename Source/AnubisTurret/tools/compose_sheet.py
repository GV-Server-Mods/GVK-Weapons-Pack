"""Compose the three orthographic Anubis renders into one sheet laid out like the concept sheet.

    python compose_sheet.py <render_dir> <prefix> <out.png>

Expects <prefix>_top.png, <prefix>_side.png and <prefix>_front.png from render_views.py (same 100 px/m scale).
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src, prefix, out = sys.argv[1:4]
BG = (43, 56, 70)
LINE = (88, 104, 120)
views = {k: Image.open(os.path.join(src, "%s_%s.png" % (prefix, k))).convert("RGBA") for k in ("top", "side", "front")}
top, side, front = views["top"], views["side"], views["front"]
W = 40 + side.width + 60 + front.width + 40
H = 40 + top.height + 70 + side.height + 70
sheet = Image.new("RGBA", (W, H), BG + (255,))
d = ImageDraw.Draw(sheet)
d.rectangle((15, 15, W - 15, H - 15), outline=LINE, width=2)
try:
    font = ImageFont.truetype("arial.ttf", 30)
except OSError:
    font = ImageFont.load_default()
spots = {"top": (40, 40), "side": (40, 40 + top.height + 70), "front": (40 + side.width + 60, 40 + top.height + 70)}
for k, (x, y) in spots.items():
    sheet.alpha_composite(views[k], (x, y))
    label = k.upper() + " VIEW"
    tw = d.textlength(label, font=font)
    d.text((x + views[k].width / 2 - tw / 2, y + views[k].height + 18), label, fill=(225, 230, 235), font=font)
sheet.convert("RGB").save(out)
print(out, sheet.size)
base = out[:-len("_sheet.png")] if out.endswith("_sheet.png") else out[:-4]
for k in ("persp", "radome", "low", "deck", "pedestal", "drive", "ring", "rear"):
    p = os.path.join(src, "%s_%s.png" % (prefix, k))
    if os.path.exists(p):
        im = Image.open(p).convert("RGBA")
        flat = Image.new("RGBA", im.size, BG + (255,))
        flat.alpha_composite(im)
        flat.convert("RGB").save("%s_%s.png" % (base, k))

