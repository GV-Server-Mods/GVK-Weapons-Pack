"""Draw the Tuukka plume textures: a long solid-motor flame that widens from the nozzle, with billows flowing back.

Texture x runs along the flame (x=0 at the nozzle, P0); y runs across the camera-facing strip.
The ammo definition's Color tints the textures. They are premultiplied (RGB = shape, alpha a stronger copy):
SE billboards add texture RGB x Color as light whatever the alpha, and alpha only sets how much background is covered.
WeaponCore shows one frame per tick, so the 8 frames loop every 8 ticks. The billows slide away from the nozzle in two
layers that cross-fade, each resetting while it is invisible, so the loop has no seam.
Usage: python make_plume.py <out_dir>, then convert the PNGs to BC7 DDS (see ../design.md).
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 1024, 256
FRAMES = 8
FLAME_COVERAGE = 1.6
NOZZLE_HALF_WIDTH = 0.22  # share of the strip's half-width at the nozzle: about the missile's diameter at Width 1.1
PEAK_AT = 0.72  # share of the length where the plume is widest
FLOW_CELLS = 4  # how many billow cells each layer slides back over one loop (half a cell a frame)

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


@dataclass
class NoiseGrid:
    """Random values on a coarse grid; cells_x across the flame's length, cells_y across its width."""
    values: np.ndarray
    cells_x: int
    cells_y: int

    @classmethod
    def random(cls, rng: np.random.Generator, cells_x: int, cells_y: int) -> "NoiseGrid":
        margin = int(np.ceil(FLOW_CELLS)) + 3
        return cls(rng.normal(0, 1, (cells_y + 2, cells_x + margin)), cells_x, cells_y)

    def sample(self, flow: float) -> np.ndarray:
        """Return the noise slid `flow` cells toward the far end, eased between grid points, in about -1..1."""
        u = X * self.cells_x - flow + int(np.ceil(FLOW_CELLS)) + 1
        v = (Y[:, 0] + 1) / 2 * self.cells_y
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu = (1 - np.cos((u - i) * np.pi)) / 2
        fv = ((1 - np.cos((v - j) * np.pi)) / 2)[:, None]
        g = self.values
        top = g[j][:, i] * (1 - fu) + g[j][:, i + 1] * fu
        bottom = g[j + 1][:, i] * (1 - fu) + g[j + 1][:, i + 1] * fu
        return np.clip((top * (1 - fv) + bottom * fv) / 1.5, -1, 1)


def flowing(grid_a: NoiseGrid, grid_b: NoiseGrid, frame: int) -> np.ndarray:
    """Cross-fade two sliding layers half a loop apart, keeping the noise's strength steady."""
    phase = frame / FRAMES
    phase_b = (phase + 0.5) % 1
    weight_a = 1 - abs(2 * phase - 1)
    weight_b = 1 - weight_a
    mixed = grid_a.sample(phase * FLOW_CELLS) * weight_a + grid_b.sample(phase_b * FLOW_CELLS) * weight_b
    return mixed / np.sqrt(weight_a ** 2 + weight_b ** 2)


@dataclass
class PlumeNoise:
    edges_a: NoiseGrid
    edges_b: NoiseGrid
    billows_a: NoiseGrid
    billows_b: NoiseGrid
    streaks_a: NoiseGrid
    streaks_b: NoiseGrid
    flicker: list[NoiseGrid]

    @classmethod
    def random(cls, rng: np.random.Generator) -> "PlumeNoise":
        return cls(NoiseGrid.random(rng, 5, 6), NoiseGrid.random(rng, 5, 6),
                   NoiseGrid.random(rng, 6, 9), NoiseGrid.random(rng, 6, 9),
                   NoiseGrid.random(rng, 3, 30), NoiseGrid.random(rng, 3, 30),
                   [NoiseGrid.random(rng, 6, 10) for _ in range(FRAMES)])


def plume(noise: PlumeNoise, frame: int) -> np.ndarray:
    """Widen from nozzle width to a ragged, streaked end; brightest at the nozzle.

    Long billows and thin lengthwise streaks flow back, so the flame reads as fast; a flicker layer, new each frame,
    keeps it from looking even."""
    edges = flowing(noise.edges_a, noise.edges_b, frame)
    billows = flowing(noise.billows_a, noise.billows_b, frame)
    streaks = flowing(noise.streaks_a, noise.streaks_b, frame)
    flicker = noise.flicker[frame].sample(0)
    grow = np.clip(X / PEAK_AT, 0, 1)
    half_width = NOZZLE_HALF_WIDTH + (0.9 - NOZZLE_HALF_WIDTH) * (1 - (1 - grow) ** 1.6)
    half_width = half_width * (1 + 0.08 * X * edges[HEIGHT // 2] + 0.04 * flicker[HEIGHT // 2])
    r = np.abs(Y) / half_width[None, :]
    strip_edge = np.clip((1 - np.abs(Y)) / 0.2, 0, 1)  # billows fade before the strip's edge instead of being cut flat
    body = np.clip(1 - r ** 2 + 0.3 * streaks * X[None, :] ** 0.5, 0, 1) ** 0.7 * strip_edge
    tail_x = X[None, :] * (1 - 0.1 * streaks)  # streaks end at different lengths, so the tail tapers raggedly
    strip_end = np.clip((1 - X[None, :]) / 0.08, 0, 1)  # the longest streaks fade out before the strip's end
    fade_end = np.clip((1 - tail_x) / (1 - PEAK_AT), 0, 1) ** 2.2 * strip_end
    brightness = (1 - 0.55 * X[None, :]) * fade_end
    mottling = (1 + 0.3 * billows * np.clip(X * 5, 0, 1)[None, :]
                + 0.6 * streaks * np.clip(X * 8, 0, 1)[None, :] + 0.12 * flicker)
    return np.clip(body * brightness * mottling, 0, 1)


def save(shape: np.ndarray, path: Path, rng: np.random.Generator) -> None:
    """Save as premultiplied RGBA: RGB is the shape, alpha a stronger copy so the body hides the sky.

    The flame's Color multiplies the texture up to 40x, so 8-bit steps would show as rings in faint areas;
    a fine grain of up to one step either way (triangular dither) breaks them up."""
    alpha = np.clip(shape * FLAME_COVERAGE, 0, 1)
    rgba = np.dstack([shape, shape, shape, alpha]) * 255
    grain = (rng.random(shape.shape) - rng.random(shape.shape)) * (shape * 255 >= 2)  # none outside the flame: empty pixels stay 0
    rgba[..., :3] += grain[..., None]
    rgba[..., 3] += grain
    Image.fromarray(np.clip(rgba.round(), 0, 255).astype(np.uint8), "RGBA").save(path)


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    noise = PlumeNoise.random(np.random.default_rng(300))
    grain_rng = np.random.default_rng(400)
    for frame in range(FRAMES):
        save(plume(noise, frame), out_dir / f"MD_TuukkaPlume_{frame}.png", grain_rng)


if __name__ == "__main__":
    main()
