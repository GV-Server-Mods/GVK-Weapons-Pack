"""Draw MD_MarmotTrailStart_0..5: the first pieces of the Marmot's smoke trail, which fade in and widen from nothing to WeaponTrail.

WeaponCore gives each piece of a trail one texture, for good, and can't fade a trail in. Texture x runs from a piece's
new end to its old end, so each picture is fainter towards the right, and its left edge matches the next one's right edge.
Usage: python make_trail_start.py <out_dir>, then texconv -f BC7_UNORM -m 1 and rename to lowercase .dds.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "WeaponTrail" / "tools"))
from make_trail import ALPHA_POWER, HALF_WIDTH, LIGHT_POWER, SIZE  # noqa: E402

PIECES = 6
FIRST_WIDTH = 0.35  # share of the trail's width where it begins


def grown(x: np.ndarray) -> np.ndarray:
    """0 to 1 with no kink at either end."""
    return x * x * (3 - 2 * x)


def piece(index: int) -> np.ndarray:
    """RGBA of one piece: index 0 is made first."""
    ramp = grown((index + np.linspace(1.0, 0.0, SIZE)) / PIECES)[None, :]
    width = HALF_WIDTH * (FIRST_WIDTH + (1 - FIRST_WIDTH) * ramp)
    y = np.abs(np.linspace(-1.0, 1.0, SIZE))[:, None] / width
    bell = np.cos(np.clip(y, 0, 1) * np.pi / 2)
    light, alpha = bell ** LIGHT_POWER * ramp, bell ** ALPHA_POWER * ramp
    return np.dstack([light, light, light, alpha])


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    for index in range(PIECES):
        Image.fromarray((piece(index) * 255).round().astype(np.uint8), "RGBA").save(out_dir / f"MD_MarmotTrailStart_{index}.png")


if __name__ == "__main__":
    main()
