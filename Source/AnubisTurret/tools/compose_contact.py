"""Put render_contact.py's images on labelled sheets.

    python compose_contact.py <contact_dir>

Writes contact_sheet.png (side and three-quarter views at the clear, first-contact and maximum angles) and
contact_pit_sheet.png (the pit with and without the gun) next to the images.
"""
import json
import os
import sys
from PIL import Image, ImageDraw, ImageFont

src = sys.argv[1]
with open(os.path.join(src, "contact.json")) as f:
    data = json.load(f)
sweep = data["sweep"]
font = ImageFont.truetype("arial.ttf", 34)
small = ImageFont.truetype("arial.ttf", 26)
BG, INK, RED = (40, 54, 70), (235, 240, 245), (255, 90, 70)
CELL_W, CELL_H, PAD, CAPTION = 1100, 760, 24, 96


def cell(name):
    im = Image.open(os.path.join(src, name)).convert("RGB")
    im.thumbnail((CELL_W, CELL_H))
    return im


def sheet(rows, title, out_name):
    """rows: [(caption, colour, [image names])]"""
    cols = max(len(names) for _, _, names in rows)
    w = PAD + cols * (CELL_W + PAD)
    h = 80 + len(rows) * (CELL_H + CAPTION + PAD)
    out = Image.new("RGB", (w, h), BG)
    draw = ImageDraw.Draw(out)
    draw.text((PAD, 20), title, font=font, fill=INK)
    for r, (caption, colour, names) in enumerate(rows):
        y = 80 + r * (CELL_H + CAPTION + PAD)
        for i, line in enumerate(caption.split("\n")):
            draw.text((PAD, y + 8 + i * 40), line, font=font if i == 0 else small, fill=colour if i == 0 else INK)
        for c, name in enumerate(names):
            out.paste(cell(name), (PAD + c * (CELL_W + PAD), y + CAPTION))
    out.save(os.path.join(src, out_name))
    print(os.path.join(src, out_name), out.size)


depth = sweep["depth_below_plate_top"]
sheet([
    ("%.0f degrees up: last clear angle" % data["clear_deg"], INK, ["contact_clear_side.png", "contact_clear_quarter.png"]),
    ("%.1f degrees up: first contact (red ring)\nthe breech's underside meets the turning plate's top" %
     data["first_contact_deg"], RED, ["contact_first_side.png", "contact_first_quarter.png"]),
    ("%.0f degrees up: red is the gun inside the turning plate, gear ring and pedestal\n"
     "rear end %.2f m below the turning plate's top, %.2f m behind the turning axis (plate edge at %.2f m, gear ring at %.2f m)"
     % (data["max_deg"], depth, sweep["max_radius"], data["plate_radius"], data["gear_radius"]), RED,
     ["contact_max_side.png", "contact_max_quarter.png"]),
], "Anubis gun elevation: where the breech meets the base (turret cut away on the gun's left; blue = turning plate, "
   "dark = gear ring, grey = pedestal)", "contact_sheet.png")
sheet([
    ("The pit the gun's rear end sweeps at %.0f degrees up (5 cm clearance)\n"
     "%.2f m wide, through the turning plate, the gear ring and %.2f m into the pedestal"
     % (data["max_deg"], 2 * sweep["half_width"] + 0.1, data["pedestal_top_z"] - sweep["lowest_z"] + 0.05), RED,
     ["contact_pit_gun.png", "contact_pit_empty.png"]),
], "Anubis gun elevation: the pit needed for the Aryx turret's limit", "contact_pit_sheet.png")
