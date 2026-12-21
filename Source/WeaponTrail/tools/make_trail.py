"""Draw WeaponTrail, the white trail texture every WeaponCore trail in the mod uses (Color tints it).

y runs across the trail; the texture is the same along it. SE billboards add texture RGB x Color as light whatever
the alpha, so RGB must fade to 0 at the edges too, or each edge shows as a hard line: the old texture faded only
its alpha and kept RGB full white to the edge. Both fade smoothly, with no slope at the edge or kink at the centre.
Usage: python make_trail.py <out_dir>, then texconv -f BC7_UNORM and rename to lowercase .dds (see ../design.md).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

SIZE = 64
HALF_WIDTH = 0.75  # share of the texture's half-height the trail fills: the old texture's footprint
ALPHA_POWER = 2.0  # cos^2: the same coverage as the old linear fade
LIGHT_POWER = 1.5  # light is a little wider than coverage, so the edges glow softly instead of darkening


def profile(power: float) -> np.ndarray:
    """Return a cosine bell across the texture, 1 at the centre and 0 from HALF_WIDTH out."""
    y = np.abs(np.linspace(-1.0, 1.0, SIZE)) / HALF_WIDTH
    return np.cos(np.clip(y, 0, 1) * np.pi / 2) ** power


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    light = np.repeat(profile(LIGHT_POWER)[:, None], SIZE, axis=1)
    alpha = np.repeat(profile(ALPHA_POWER)[:, None], SIZE, axis=1)
    rgba = np.dstack([light, light, light, alpha])
    Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA").save(out_dir / "WeaponTrail.png")


if __name__ == "__main__":
    main()
