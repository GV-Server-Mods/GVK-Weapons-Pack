"""Draw the Griffin plume textures: an envelope that tapers to a point and a shock-diamond core.

Texture x runs along the flame (x=0 at the nozzle, P0); y runs across the camera-facing strip.
The ammo definition's Color tints the textures. The flames are premultiplied (RGB = alpha): SE billboards add
texture RGB × Color as light whatever the alpha, and alpha only sets how much background is covered.
Usage: python make_plume.py <out_dir>, then convert the PNGs to BC7 DDS (see ../design.md).
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 1024, 256
FRAMES = 4
CELLS = 4
TRAIL_TEXTURE = Path(__file__).resolve().parents[3] / "Content" / "Textures" / "Particles" / "WeaponTrail.dds"
FULL_AT = 0.7  # share of the lead-in's length where it reaches the trail's full width and opacity
START_SCALE = 0.11  # width at the nozzle as a share of the trail's
FLAME_COVERAGE = 1.6  # flame alpha = shape × this: the bright body hides the sky so orange doesn't read as pink

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


def smooth_noise(rng: np.random.Generator, n: int, period: float) -> np.ndarray:
    """Return n samples of noise that varies over roughly `period` of the axis, eased between points (no kinks)."""
    points = rng.normal(0, 1, int(1 / period) + 3)
    position = np.linspace(0, len(points) - 3, n)
    index = np.floor(position).astype(int)
    blend = (1 - np.cos((position - index) * np.pi)) / 2
    return points[index] * (1 - blend) + points[index + 1] * blend


def cross_profile(half_width: np.ndarray, softness: float) -> np.ndarray:
    """Return a projected-cylinder profile across the strip with a soft edge."""
    r = np.abs(Y) / np.maximum(half_width[None, :], 1e-4)
    return np.sqrt(np.clip(1 - r ** 2, 0, 1)) * np.clip((1 - r) / softness, 0, 1)


def envelope(rng: np.random.Generator) -> np.ndarray:
    """Orange outer flame: nozzle-wide, swells a little, then tapers to a point."""
    taper = np.clip(1 - (X - 0.18) / 0.82, 0, 1) ** 0.85
    swell = 0.34 + 0.28 * np.sin(np.clip(X / 0.18, 0, 1) * np.pi / 2)
    half_width = np.where(X < 0.18, swell, 0.62 * taper) * (1 + 0.05 * smooth_noise(rng, WIDTH, 0.047))
    falloff = (1 - X) ** 0.6 * (0.85 + 0.15 * smooth_noise(rng, WIDTH, 0.031))
    streaks = 1 + 0.12 * smooth_noise(rng, HEIGHT, 0.0625)[:, None]
    return np.clip(cross_profile(half_width, 0.35) * falloff[None, :] * streaks, 0, 1)


def shock_core(rng: np.random.Generator) -> np.ndarray:
    """White core: pinches to a first node at the nozzle, then a chain of separate, shrinking diamonds.

    Gaps between diamonds are fully dark and each diamond dims toward its points, so they read as
    separate blobs over the orange flame instead of one bright band."""
    cell_lengths = 0.1 * 1.1 ** np.arange(CELLS + 2) * (1 + 0.03 * rng.normal(size=CELLS + 2))
    edges = np.concatenate([[0.0], np.cumsum(cell_lengths)])
    half_width = np.zeros(WIDTH)
    brightness = np.zeros(WIDTH)
    for i in range(CELLS + 1):
        in_cell = (X >= edges[i]) & (X < edges[i + 1])
        phase = (X[in_cell] - edges[i]) / (edges[i + 1] - edges[i])
        shape = 1 - phase if i == 0 else 1 - np.abs(2 * phase - 1)
        half_width[in_cell] = 0.5 * 0.9 ** i * shape
        brightness[in_cell] = 0.85 ** i * (0.9 + 0.1 * rng.random()) * (0.35 + 0.65 * shape)
    end = edges[CELLS + 1]
    brightness *= np.clip((end - X) / 0.05, 0, 1)
    return np.clip(cross_profile(half_width + 0.005, 0.25) * brightness[None, :], 0, 1)


def trail_profile(channel: int) -> np.ndarray:
    """Return one channel of WeaponTrail.dds across its width (averaged along it), sampled on Y."""
    values = np.asarray(Image.open(TRAIL_TEXTURE).convert("RGBA")).astype(float)[..., channel] / 255
    rows = np.linspace(-1.0, 1.0, values.shape[0])
    return np.interp(Y[:, 0], rows, values.mean(axis=1))


def smoke_lead_in(rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return (light, cover): smoke that fades in and widens from the nozzle; from FULL_AT on it is WeaponTrail.dds's
    own cross-section, light and coverage both, so the trail joins without a seam.

    Light ramps up with the fade-in, so the faint start adds no reddish haze."""
    light_profile, cover_profile = trail_profile(0), trail_profile(3)
    centre = float((Y[:, 0] * cover_profile).sum() / cover_profile.sum())
    ease = 1 - (1 - np.clip(X / FULL_AT, 0, 1)) ** 2
    scale = START_SCALE + (1 - START_SCALE) * ease
    source_y = (centre + (Y - centre) / scale[None, :]).ravel()
    light = np.interp(source_y, Y[:, 0], light_profile, left=0, right=0).reshape(HEIGHT, WIDTH)
    cover = np.interp(source_y, Y[:, 0], cover_profile, left=0, right=0).reshape(HEIGHT, WIDTH)
    opacity = np.clip(X / FULL_AT, 0, 1)[None, :]
    billow = 1 + 0.15 * smooth_noise(rng, WIDTH, 0.039)[None, :] * (1 - ease)[None, :]
    return np.clip(light * opacity, 0, 1), np.clip(cover * opacity * billow, 0, 1)


def save_rgba(light: np.ndarray, cover: np.ndarray, path: Path) -> None:
    rgba = np.dstack([light, light, light, cover])
    Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA").save(path)


def save(shape: np.ndarray, path: Path) -> None:
    """Save a flame. SE billboards add texture RGB × Color as light whatever the alpha, so its RGB is its shape and
    its alpha a stronger copy, so the body hides the sky."""
    save_rgba(shape, np.clip(shape * FLAME_COVERAGE, 0, 1), path)


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    for frame in range(FRAMES):
        rng = np.random.default_rng(100 + frame)
        save(envelope(rng), out_dir / f"MD_GriffinPlume_{frame}.png")
        save(shock_core(rng), out_dir / f"MD_GriffinShockCore_{frame}.png")
    save_rgba(*smoke_lead_in(np.random.default_rng(200)), out_dir / "MD_GriffinSmokeLeadIn.png")


if __name__ == "__main__":
    main()
