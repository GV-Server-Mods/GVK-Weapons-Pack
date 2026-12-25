"""Draw the first pieces of a soft trail, which fade in and widen from nothing to WeaponTrail (MD_TrailStart_*).

WeaponCore gives each piece of a trail one texture, for good, and can't fade a trail in. Texture x runs from a piece's
new end to its old end, so each picture is fainter towards the right. Which round uses which: ../design.md.
Usage: python make_trail_start.py <out_dir>, then texconv -f BC7_UNORM -m 1 and rename to lowercase .dds.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from make_trail import ALPHA_POWER, HALF_WIDTH, LIGHT_POWER, SIZE

STEPS = 6
FIRST_WIDTH = 0.35  # share of the trail's width where it begins

# How far the fade has come at a piece's old and new end: below 0 nothing shows, 1 is the full trail
PIECES: dict[str, tuple[float, float]] = {str(step): (step / STEPS, (step + 1) / STEPS) for step in range(STEPS)}
PIECES |= {"Whole": (0.0, 1.0), "Half": (-1.0, 1.0), "Blank": (-1.0, 0.0)}


def grown(x: np.ndarray) -> np.ndarray:
    """0 to 1 with no kink at either end."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def draw(old_end: float, new_end: float) -> np.ndarray:
    """RGBA of one piece."""
    ramp = grown(np.linspace(new_end, old_end, SIZE))[None, :]
    width = HALF_WIDTH * (FIRST_WIDTH + (1 - FIRST_WIDTH) * ramp)
    y = np.abs(np.linspace(-1.0, 1.0, SIZE))[:, None] / width
    bell = np.cos(np.clip(y, 0, 1) * np.pi / 2)
    light, alpha = bell**LIGHT_POWER * ramp, bell**ALPHA_POWER * ramp
    return np.dstack([light, light, light, alpha])


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, (old_end, new_end) in PIECES.items():
        rgba = (draw(old_end, new_end) * 255).round().astype(np.uint8)
        Image.fromarray(rgba, "RGBA").save(out_dir / f"MD_TrailStart_{name}.png")


if __name__ == "__main__":
    main()
