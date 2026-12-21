"""Draw the Tuukka plume textures: a long solid-motor flame that widens from the nozzle.

Texture x runs along the line (x=0 at the nozzle, P0); y runs across the camera-facing strip.
The ammo definition's Color tints the textures. They are premultiplied (RGB = light, alpha = how much sky is hidden):
SE billboards add texture RGB x Color as light whatever the alpha, and alpha only sets how much background is covered.
WeaponCore shows one frame per tick, so the 16 frames loop every 16 ticks. Every noise slides away from the nozzle in two
layers that cross-fade, each resetting while it is invisible, so the loop has no seam.
The trail smoke is the ammo's particle (MD_HeavyMissileSmoke), not a line. Ramp frames (MD_TuukkaPlumeRamp_*) play once at launch so the flame doesn't appear at full size
behind the launcher.
Usage: python make_plume.py <out_dir>, then convert the PNGs to BC7 DDS (see ../design.md).
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

FRAMES = 16
FLAME_COVERAGE = 1.6
NOZZLE_HALF_WIDTH = 0.22  # share of the strip's half-width at the nozzle: about the missile's diameter at Width 1.1
PEAK_AT = 0.72  # share of the length where the plume is widest
FLOW_CELLS = 8  # how many noise cells each layer slides back over one loop (half a cell a frame)
# Start-up at launch: the flame grows out of the nozzle and brightens. The ammo's Materials lists play these once
# (each step for RAMP_TICKS_PER_STEP ticks), then loop the 16 frames.
RAMP_STEPS = 15
RAMP_TICKS_PER_STEP = 2


@dataclass
class Strip:
    """Pixel coordinates of a texture: x 0..1 along the line, y -1..1 across it."""
    x: np.ndarray
    y: np.ndarray

    @classmethod
    def of_size(cls, width: int, height: int) -> "Strip":
        return cls(np.linspace(0.0, 1.0, width), np.linspace(-1.0, 1.0, height))


@dataclass
class NoiseGrid:
    """Random values on a coarse grid; cells_x along the line, cells_y across it."""
    values: np.ndarray
    cells_x: int
    cells_y: int

    @classmethod
    def random(cls, rng: np.random.Generator, cells_x: int, cells_y: int) -> "NoiseGrid":
        margin = int(np.ceil(FLOW_CELLS)) + 3
        return cls(rng.normal(0, 1, (cells_y + 2, cells_x + margin)), cells_x, cells_y)

    def sample(self, strip: Strip, flow: float) -> np.ndarray:
        """Return the noise slid `flow` cells toward the far end, eased between grid points, in about -1..1."""
        u = strip.x * self.cells_x - flow + int(np.ceil(FLOW_CELLS)) + 1
        v = (strip.y + 1) / 2 * self.cells_y
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu = (1 - np.cos((u - i) * np.pi)) / 2
        fv = ((1 - np.cos((v - j) * np.pi)) / 2)[:, None]
        g = self.values
        top = g[j][:, i] * (1 - fu) + g[j][:, i + 1] * fu
        bottom = g[j + 1][:, i] * (1 - fu) + g[j + 1][:, i + 1] * fu
        return np.clip((top * (1 - fv) + bottom * fv) / 1.5, -1, 1)


@dataclass
class FlowingNoise:
    """Two layers of one noise sliding back half a loop apart and cross-fading, so the loop has no seam."""
    a: NoiseGrid
    b: NoiseGrid

    @classmethod
    def random(cls, rng: np.random.Generator, cells_x: int, cells_y: int) -> "FlowingNoise":
        return cls(NoiseGrid.random(rng, cells_x, cells_y), NoiseGrid.random(rng, cells_x, cells_y))

    def sample(self, strip: Strip, frame: int) -> np.ndarray:
        """Return the mix for this frame, rescaled so its strength stays steady through the cross-fade."""
        phase = frame / FRAMES
        phase_b = (phase + 0.5) % 1
        weight_a = 1 - abs(2 * phase - 1)
        weight_b = 1 - weight_a
        mixed = self.a.sample(strip, phase * FLOW_CELLS) * weight_a + self.b.sample(strip, phase_b * FLOW_CELLS) * weight_b
        return mixed / np.sqrt(weight_a ** 2 + weight_b ** 2)


@dataclass
class FlameNoise:
    edges: FlowingNoise
    billows: FlowingNoise
    streaks: FlowingNoise
    flicker: list[NoiseGrid]

    @classmethod
    def random(cls, rng: np.random.Generator) -> "FlameNoise":
        return cls(FlowingNoise.random(rng, 9, 6), FlowingNoise.random(rng, 11, 7), FlowingNoise.random(rng, 4, 22),
                   [NoiseGrid.random(rng, 8, 7) for _ in range(FRAMES)])


def flame_half_width(x: np.ndarray) -> np.ndarray:
    """The flame's half-width as a share of its strip: nozzle width, widest at PEAK_AT."""
    grow = np.clip(x / PEAK_AT, 0, 1)
    return NOZZLE_HALF_WIDTH + (0.9 - NOZZLE_HALF_WIDTH) * (1 - (1 - grow) ** 1.6)


def flame(strip: Strip, noise: FlameNoise, frame: int) -> np.ndarray:
    """Widen from nozzle width to a ragged, streaked end; brightest at the nozzle.

    Billows, edge bulges and lengthwise streaks flow back; a flicker layer, new each frame, keeps it from looking even."""
    x, y = strip.x[None, :], strip.y[:, None]
    edges = noise.edges.sample(strip, frame)
    billows = noise.billows.sample(strip, frame)
    streaks = noise.streaks.sample(strip, frame)
    flicker = noise.flicker[frame].sample(strip, 0)
    middle = len(strip.y) // 2
    half_width = flame_half_width(strip.x) * (1 + 0.13 * strip.x * edges[middle] + 0.05 * flicker[middle])
    r = np.abs(y) / half_width[None, :]
    strip_edge = np.clip((1 - np.abs(y)) / 0.2, 0, 1)  # billows fade before the strip's edge instead of being cut flat
    body = np.clip(1 - r ** 2 + 0.25 * edges * x ** 0.6 + 0.15 * streaks * x ** 0.5, 0, 1) ** 0.7 * strip_edge
    tail_x = x * (1 - 0.06 * streaks)  # streaks end at different lengths, so the tail tapers raggedly
    strip_end = np.clip((1 - x) / 0.08, 0, 1)
    fade_end = np.clip((1 - tail_x) / (1 - PEAK_AT), 0, 1) ** 2.2 * strip_end
    brightness = (1 - 0.55 * x) * fade_end
    mottling = (1 + 0.42 * billows * np.clip(x * 5, 0, 1) + 0.42 * streaks * np.clip(x * 5, 0, 1) + 0.13 * flicker)
    return np.clip(body * brightness * mottling, 0, 1)


def save(light: np.ndarray, cover: np.ndarray, path: Path, rng: np.random.Generator) -> None:
    """Save as premultiplied RGBA: RGB is the light, alpha how much sky it hides.

    Color multiplies the texture many times over, so 8-bit steps would show as rings in faint areas;
    a fine grain of up to one step either way (triangular dither) breaks them up."""
    rgba = np.dstack([light, light, light, cover]) * 255
    grain = (rng.random(light.shape) - rng.random(light.shape)) * (cover * 255 >= 2)  # none outside: empty pixels stay 0
    rgba += grain[..., None]
    Image.fromarray(np.clip(rgba.round(), 0, 255).astype(np.uint8), "RGBA").save(path)


def shrink_along(image: np.ndarray, reach: float) -> np.ndarray:
    """The whole image squeezed into the first `reach` of its length (x), empty beyond: a shorter, complete plume."""
    width = image.shape[1]
    source = np.linspace(0.0, 1.0, width) / reach * (width - 1)
    inside = source <= width - 1
    left = np.clip(np.floor(source).astype(int), 0, width - 1)
    right = np.clip(left + 1, 0, width - 1)
    frac = (source - left)[None, :]
    squeezed = image[:, left] * (1 - frac) + image[:, right] * frac
    return squeezed * inside[None, :]


def ramp_step_share(step: int) -> float:
    """How far a ramp step is through the start-up, 0..1 (never 0, so the first step already shows a little)."""
    return (step + 1) / (RAMP_STEPS + 1)


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    flame_strip = Strip.of_size(1024, 256)
    flame_noise = FlameNoise.random(np.random.default_rng(300))
    grain_rng = np.random.default_rng(400)
    for frame in range(FRAMES):
        shape = flame(flame_strip, flame_noise, frame)
        save(shape, np.clip(shape * FLAME_COVERAGE, 0, 1), out_dir / f"MD_TuukkaPlume_{frame}.png", grain_rng)
    for step in range(RAMP_STEPS):
        share = ramp_step_share(step)
        frame = step * RAMP_TICKS_PER_STEP % FRAMES  # the loop frame due at this tick, so the flow carries on
        shape = shrink_along(flame(flame_strip, flame_noise, frame), 1 - (1 - share) ** 2) * share ** 0.5
        save(shape, np.clip(shape * FLAME_COVERAGE, 0, 1), out_dir / f"MD_TuukkaPlumeRamp_{step}.png", grain_rng)


if __name__ == "__main__":
    main()
