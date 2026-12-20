"""Draw the Griffin plume textures: an envelope that tapers to a point and a shock-diamond core.

Texture x runs along the flame (x=0 at the nozzle, P0); y runs across the camera-facing strip.
The shape lives in alpha and RGB stays near white, so the ammo definition's Color tints it.
Usage: python make_plume.py <out_dir>, then convert the PNGs to BC7 DDS (see ../design.md).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 512, 64
FRAMES = 4
CELLS = 5
# WeaponTrail.dds across its width: a tent centred 0.05 below the middle, reaching 0 at 0.73, peak alpha 0.945
TRAIL_CENTRE, TRAIL_HALF_WIDTH, TRAIL_PEAK = 0.05, 0.73, 0.945

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


def smooth_noise(rng: np.random.Generator, n: int, scale: float) -> np.ndarray:
    """Return n samples of noise that varies over roughly `scale` samples."""
    points = rng.normal(0, 1, int(n / scale) + 3)
    return np.interp(np.linspace(0, len(points) - 3, n), np.arange(len(points)), points)


def cross_profile(half_width: np.ndarray, softness: float) -> np.ndarray:
    """Return a projected-cylinder profile across the strip with a soft edge."""
    r = np.abs(Y) / np.maximum(half_width[None, :], 1e-4)
    return np.sqrt(np.clip(1 - r ** 2, 0, 1)) * np.clip((1 - r) / softness, 0, 1)


def envelope(rng: np.random.Generator) -> np.ndarray:
    """Orange outer flame: nozzle-wide, swells a little, then tapers to a point."""
    taper = np.clip(1 - (X - 0.18) / 0.82, 0, 1) ** 0.85
    swell = 0.34 + 0.28 * np.sin(np.clip(X / 0.18, 0, 1) * np.pi / 2)
    half_width = np.where(X < 0.18, swell, 0.62 * taper) * (1 + 0.05 * smooth_noise(rng, WIDTH, 24))
    falloff = (1 - X) ** 1.1 * (0.85 + 0.15 * smooth_noise(rng, WIDTH, 16))
    streaks = 1 + 0.12 * smooth_noise(rng, HEIGHT, 4)[:, None]
    return np.clip(cross_profile(half_width, 0.35) * falloff[None, :] * streaks, 0, 1)


def shock_core(rng: np.random.Generator) -> np.ndarray:
    """White core: pinches to a first node at the nozzle, then a chain of shrinking diamonds."""
    cell_lengths = 0.07 * 1.12 ** np.arange(CELLS + 2) * (1 + 0.03 * rng.normal(size=CELLS + 2))
    edges = np.concatenate([[0.0], np.cumsum(cell_lengths)])
    half_width = np.zeros(WIDTH)
    brightness = np.zeros(WIDTH)
    for i in range(CELLS + 1):
        in_cell = (X >= edges[i]) & (X < edges[i + 1])
        phase = (X[in_cell] - edges[i]) / (edges[i + 1] - edges[i])
        shape = 1 - phase if i == 0 else 1 - np.abs(2 * phase - 1)
        half_width[in_cell] = 0.45 * 0.88 ** i * shape
        brightness[in_cell] = 0.82 ** i * (0.9 + 0.1 * rng.random())
    end = edges[CELLS + 1]
    brightness *= np.clip((end - X) / 0.05, 0, 1)
    diamonds = cross_profile(half_width + 0.02, 0.6) * brightness[None, :]
    spine_fade = np.clip(1 - X / end, 0, 1)
    spine = cross_profile(0.07 * spine_fade + 1e-3, 0.8) * (0.25 * spine_fade)[None, :]
    return np.clip(np.maximum(diamonds, spine), 0, 1)


def smoke_lead_in(rng: np.random.Generator) -> np.ndarray:
    """Smoke that fades in and widens from the nozzle; its far end matches WeaponTrail.dds exactly."""
    ease = 1 - (1 - np.clip(X / 0.85, 0, 1)) ** 2
    half_width = 0.08 + (TRAIL_HALF_WIDTH - 0.08) * ease
    opacity = np.clip(X / 0.85, 0, 1) ** 1.6
    tent = TRAIL_PEAK * np.clip(1 - np.abs(Y - TRAIL_CENTRE) / half_width[None, :], 0, 1)
    billow = 1 + 0.15 * smooth_noise(rng, WIDTH, 20) * (1 - ease)
    return np.clip(tent * opacity[None, :] * billow[None, :], 0, 1)


def save(alpha: np.ndarray, path: Path) -> None:
    rgb = 0.75 + 0.25 * alpha
    rgba = np.dstack([rgb, rgb, rgb, alpha])
    Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA").save(path)


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    for frame in range(FRAMES):
        rng = np.random.default_rng(100 + frame)
        save(envelope(rng), out_dir / f"MD_GriffinPlume_{frame}.png")
        save(shock_core(rng), out_dir / f"MD_GriffinShockCore_{frame}.png")
    save(smoke_lead_in(np.random.default_rng(200)), out_dir / "MD_GriffinSmokeLeadIn.png")


if __name__ == "__main__":
    main()
