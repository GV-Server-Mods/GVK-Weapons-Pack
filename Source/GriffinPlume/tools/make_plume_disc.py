"""Draw the plume disc frames into cells 208-211 of Atlas_D_Greyscaled_01 (16 x 16 cells of 512 px).

A line flame is a camera-facing strip, so from straight behind it shrinks to a thin edge-on sliver. Each line-flame
missile's ammo particle has a "flame disc" emitter that fills that view: a flat particle across the flame's widest
point, turned with the missile (Rotation reference Local) and faded by viewing angle (Use Alpha Anisotropy), so it
shows from behind and vanishes edge-on from the side. The emitter's Color tints these frames.
A frame is a soft glow with a hot centre, a slightly ragged edge and faint radial streaks in its outer part.
Frames are premultiplied (RGB = shape, alpha = shape x FLAME_COVERAGE), like the flame textures.
Run it after make_smoke_frames.py (../../TuukkaPlume/tools), on that script's output.
Usage: python make_plume_disc.py <atlas_png_in> <atlas_png_out> [<preview_png>]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

CELL = 512
GRID = 16
FIRST_CELL = 208
FRAMES = 4
FLAME_COVERAGE = 1.6
EDGE_RADIUS = 0.85  # share of the cell's half-size where the glow ends, before the ragged edge


def ring_noise(rng: np.random.Generator, theta: np.ndarray, cells: int) -> np.ndarray:
    """Return smooth noise around the circle (wraps with no seam), about -1..1."""
    points = rng.normal(0, 1, cells)
    position = (theta / (2 * np.pi) % 1) * cells
    index = np.floor(position).astype(int) % cells
    blend = (1 - np.cos((position - np.floor(position)) * np.pi)) / 2
    return np.clip((points[index] * (1 - blend) + points[(index + 1) % cells] * blend) / 1.5, -1, 1)


def disc(rng: np.random.Generator) -> np.ndarray:
    """A soft round glow with a hot centre, a ragged edge and faint radial streaks in its outer part."""
    axis = np.linspace(-1.0, 1.0, CELL)
    x, y = np.meshgrid(axis, axis)
    r = np.hypot(x, y)
    theta = np.arctan2(y, x)
    edge = EDGE_RADIUS * (1 + 0.07 * ring_noise(rng, theta, 7) + 0.04 * ring_noise(rng, theta, 17))
    glow = np.clip(1 - (r / edge) ** 2, 0, 1) ** 1.3
    centre = 0.35 * np.exp(-(r / 0.25) ** 2)
    streaks = 1 + 0.15 * ring_noise(rng, theta, 22) * np.clip((r - 0.35) / 0.3, 0, 1)  # outer part only: no starburst
    cell_edge = np.clip((1 - r) / 0.1, 0, 1)
    return np.clip((0.8 * glow + centre) * streaks, 0, 1) * cell_edge


def to_rgba(shape: np.ndarray, grain_rng: np.random.Generator) -> np.ndarray:
    """Premultiplied RGBA with a one-step grain against banding; empty pixels stay 0."""
    cover = np.clip(shape * FLAME_COVERAGE, 0, 1)
    rgba = np.dstack([shape, shape, shape, cover]) * 255
    grain = (grain_rng.random(shape.shape) - grain_rng.random(shape.shape)) * (cover * 255 >= 2)
    rgba += grain[..., None]
    return np.clip(rgba.round(), 0, 255).astype(np.uint8)


def main() -> None:
    atlas_in, atlas_out = Path(sys.argv[1]), Path(sys.argv[2])
    atlas = np.array(Image.open(atlas_in).convert("RGBA"))
    if atlas.shape[:2] != (CELL * GRID, CELL * GRID):
        raise ValueError(f"expected a {CELL * GRID} px atlas, got {atlas.shape[1]} x {atlas.shape[0]}")
    grain_rng = np.random.default_rng(810)
    frames = [to_rgba(disc(np.random.default_rng(800 + frame)), grain_rng) for frame in range(FRAMES)]
    for frame, rgba in enumerate(frames):
        row, col = divmod(FIRST_CELL + frame, GRID)
        atlas[row * CELL:(row + 1) * CELL, col * CELL:(col + 1) * CELL] = rgba
    Image.fromarray(atlas, "RGBA").save(atlas_out)
    if len(sys.argv) > 3:
        Image.fromarray(np.hstack(frames), "RGBA").save(sys.argv[3])


if __name__ == "__main__":
    main()
