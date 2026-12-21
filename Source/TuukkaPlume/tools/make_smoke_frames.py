"""Draw the Tuukka trail smoke frames into cells 64-127 (billows) and 144-207 (streaks) of Atlas_D_Greyscaled_01.
The sheet is 16 x 16 cells of 512 px; every other cell is blank or used by another particle (Source/ParticleAtlas/design.md).

GPU particles pick a frame by age and play each sequence once over a particle's life, so every particle of one age
shows the same frame; a second emitter on a second set adds variety.
- Two 32-frame billow sets (cells 96-127 and 64-95) for camera-facing puffs with random rotation: irregular,
  many-lobed clouds with no clear outline that start dense, then spread, churn and tear into wisps as they fade.
- Two 32-frame streak sets (cells 144-175 and 176-207) for the streak emitter. A streak can't rotate, so these are
  flat-toned with an even, smooth outline (nothing to repeat along the trail's edges): a full-width soft blob that
  starts short at the thruster end of the frame (the top), then lengthens and settles to the centre as it dissipates. The game stretches the
  frame's vertical axis along the velocity from the particle's spawn point (Render.hlsl, Globals.hlsli UnpackUV),
  about speed x Streak multiplier / 2 times longer than wide.
Frames are premultiplied like the vanilla atlas: RGB is grey times density, so it falls to 0 with alpha.
Straight RGB makes every particle a glowing grey square. No baked light direction; the particle's Color tints them
and the game lights them.
Usage: python make_smoke_frames.py <atlas_png_in> <atlas_png_out> [<frames_preview_dir>]
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

CELL = 512
GRID = 16
FRAMES = 32
BILLOW_A_FIRST_CELL = 96
BILLOW_B_FIRST_CELL = 64
STREAK_A_FIRST_CELL = 144
STREAK_B_FIRST_CELL = 176
STREAK_TONE = 0.85
SIDE_ROUGHNESS = 0.3  # how far the streak's left and right sides wobble, as a fraction of its half-width


@dataclass
class Noise3D:
    """Smooth value noise on a periodic lattice, sampled at (x, y, z) in lattice units."""
    lattice: np.ndarray

    @classmethod
    def random(cls, rng: np.random.Generator, size: int = 64) -> "Noise3D":
        return cls(rng.random((size, size, size)) * 2 - 1)

    def sample(self, x: np.ndarray, y: np.ndarray, z: float) -> np.ndarray:
        n = self.lattice.shape[0]
        xi, yi, zi = np.floor(x).astype(int), np.floor(y).astype(int), int(np.floor(z))
        fx, fy, fz = smooth(x - xi), smooth(y - yi), smooth(np.array(z - zi))
        x0, x1, y0, y1 = xi % n, (xi + 1) % n, yi % n, (yi + 1) % n
        z0, z1 = zi % n, (zi + 1) % n
        g = self.lattice

        def layer(zk: int) -> np.ndarray:
            top = g[x0, y0, zk] * (1 - fx) + g[x1, y0, zk] * fx
            bottom = g[x0, y1, zk] * (1 - fx) + g[x1, y1, zk] * fx
            return top * (1 - fy) + bottom * fy

        return layer(z0) * (1 - fz) + layer(z1) * fz


def smooth(t: np.ndarray) -> np.ndarray:
    return t * t * t * (t * (t * 6 - 15) + 10)


@dataclass
class Field:
    """Fractal noise with domain warping: the warp curls the smoke so it looks churned, not just blotchy."""
    base: Noise3D
    warp_x: Noise3D
    warp_y: Noise3D

    @classmethod
    def random(cls, rng: np.random.Generator) -> "Field":
        return cls(Noise3D.random(rng), Noise3D.random(rng), Noise3D.random(rng))

    def sample(self, x: np.ndarray, y: np.ndarray, z: float, warp: float, octaves: int = 5) -> np.ndarray:
        wx = fbm(self.warp_x, x * 0.5, y * 0.5, z * 0.7, 3)
        wy = fbm(self.warp_y, x * 0.5, y * 0.5, z * 0.7 + 17.3, 3)
        return fbm(self.base, x + warp * wx, y + warp * wy, z, octaves)


def fbm(noise: Noise3D, x: np.ndarray, y: np.ndarray, z: float, octaves: int) -> np.ndarray:
    total, amplitude, scale, norm = np.zeros_like(x), 1.0, 1.0, 0.0
    for octave in range(octaves):
        total += amplitude * noise.sample(x * scale + octave * 31.7, y * scale + octave * 47.1, z * scale)
        norm += amplitude
        amplitude *= 0.55
        scale *= 2.03
    return total / norm


def smoothstep(edge0: float, edge1: float, x: np.ndarray) -> np.ndarray:
    t = np.clip((x - edge0) / (edge1 - edge0), 0, 1)
    return t * t * (3 - 2 * t)


@dataclass
class Frame:
    light: np.ndarray
    density: np.ndarray

    def to_rgba(self) -> np.ndarray:
        premultiplied = self.light * self.density
        rgba = np.dstack([premultiplied, premultiplied, premultiplied, self.density])
        return (np.clip(rgba, 0, 1) * 255).round().astype(np.uint8)


U = np.linspace(-1.0, 1.0, CELL)[None, :]
V = np.linspace(-1.0, 1.0, CELL)[:, None]


def billow(field: Field, shade: Field, t: float) -> Frame:
    """An irregular cloud that grows, churns and tears into wisps over its life (t 0..1)."""
    radius = 0.5 + 0.38 * (1 - (1 - t) ** 2)
    r = np.sqrt(U ** 2 + V ** 2) / radius
    scale = 2.6 / radius  # features grow with the cloud, so it expands rather than the noise sliding through it
    x, y = np.broadcast_to(U * scale, (CELL, CELL)), np.broadcast_to(V * scale, (CELL, CELL))
    churn = field.sample(x, y, 1.5 * t, warp=0.9 + 1.2 * t)
    body = np.exp(-2.2 * r ** 2) + 0.75 * churn
    tear = -0.15 + 0.35 * t ** 1.5  # the threshold rises, so the cloud breaks into wisps and holes as it ages
    # A wide ramp, not a sharp threshold: no clear outline, so overlapping puffs merge instead of reading as balls.
    density = smoothstep(tear, tear + 1.1, body) ** 1.4 * smoothstep(1.0, 0.7, np.sqrt(U ** 2 + V ** 2))
    density *= 0.95 - 0.25 * t
    light = 0.8 + 0.2 * shade.sample(x * 1.3, y * 1.3, 1.5 * t + 5.0, warp=0.6, octaves=3)
    return Frame(light, density)


def streak(field: Field, t: float) -> Frame:
    """A flat-toned length of smoke for a streak (t 0..1 over its life). Flat tone and only mild roughness: a streak
    can't rotate, so strong shading or ragged edges repeat along the trail (owner, 2026-12-21). The left and right
    sides wobble a little, finely along the length, so the stretched streak keeps some plume detail at its edges;
    the ends stay smooth to overlap the next streak. It starts at the thruster end (the top: the streak runs from the
    particle's spawn point along its velocity, Render.hlsl) so the smoke appears at the flame, then spreads and
    settles to the cell centre as it dissipates."""
    # Full width from the start: a streak already reads thin, so it must not start narrower (owner, 2026-12-21).
    half_width = 0.85
    half_length = 0.45 + 0.4 * (1 - (1 - t) ** 2)
    centre = -0.72 * (1 - t) ** 1.5
    x = np.broadcast_to(U * 3.0 / half_width, (CELL, CELL))
    y = np.broadcast_to((V - centre) * 3.0 / half_length, (CELL, CELL))
    churn = field.sample(x, y, 1.5 * t, warp=0.6 + 1.0 * t, octaves=3)
    # Fine along the length (the streak stretches it out), coarse across so the left and right sides differ.
    side_x = np.broadcast_to(U * 2.0, (CELL, CELL))
    side_y = np.broadcast_to((V - centre) * 10.0, (CELL, CELL))
    wobble = field.sample(side_x, side_y, 1.5 * t + 7.0, warp=0.5, octaves=3)
    local_width = half_width * (1 + SIDE_ROUGHNESS * wobble)
    envelope = np.exp(-2.0 * ((U / local_width) ** 2 + ((V - centre) / half_length) ** 2))
    # The churn only shades the inside (scaled by the envelope), so the outline keeps just the side wobble.
    body = envelope * (1 + (0.25 + 0.3 * t) * churn)
    edges = smoothstep(1.0, 0.85, np.abs(U)) * smoothstep(1.0, 0.92, np.abs(V))
    density = smoothstep(0.05, 0.8, body) * edges * (0.9 - 0.3 * t)
    return Frame(np.full((CELL, CELL), STREAK_TONE), density)


def paste(atlas: np.ndarray, cell: int, frame: Frame) -> None:
    row, col = divmod(cell, GRID)
    atlas[row * CELL:(row + 1) * CELL, col * CELL:(col + 1) * CELL] = frame.to_rgba()


def main() -> None:
    atlas_in, atlas_out = Path(sys.argv[1]), Path(sys.argv[2])
    preview_dir = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    atlas = np.array(Image.open(atlas_in).convert("RGBA"))
    if atlas.shape[:2] != (CELL * GRID, CELL * GRID):
        raise ValueError(f"expected a {CELL * GRID} px atlas, got {atlas.shape[1]} x {atlas.shape[0]}")
    rng = np.random.default_rng(700)
    fields_a, fields_b, shade = Field.random(rng), Field.random(rng), Field.random(rng)
    for f in range(FRAMES):
        t = f / (FRAMES - 1)
        frame_a, frame_b = billow(fields_a, shade, t), billow(fields_b, shade, t)
        paste(atlas, BILLOW_A_FIRST_CELL + f, frame_a)
        paste(atlas, BILLOW_B_FIRST_CELL + f, frame_b)
        if preview_dir is not None:
            preview_dir.mkdir(parents=True, exist_ok=True)
            Image.fromarray(frame_a.to_rgba(), "RGBA").save(preview_dir / f"billowA_{f:02d}.png")
            Image.fromarray(frame_b.to_rgba(), "RGBA").save(preview_dir / f"billowB_{f:02d}.png")
    streak_rng = np.random.default_rng(900)
    for first_cell, name in ((STREAK_A_FIRST_CELL, "streakA"), (STREAK_B_FIRST_CELL, "streakB")):
        field = Field.random(streak_rng)
        for f in range(FRAMES):
            frame = streak(field, f / (FRAMES - 1))
            paste(atlas, first_cell + f, frame)
            if preview_dir is not None:
                Image.fromarray(frame.to_rgba(), "RGBA").save(preview_dir / f"{name}_{f:02d}.png")
    Image.fromarray(atlas, "RGBA").save(atlas_out)


if __name__ == "__main__":
    main()
