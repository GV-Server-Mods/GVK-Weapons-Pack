"""Draw the gatling (25 mm) and autocannon (30 mm) tracer textures: corkscrew frames and the wisp trail.

x runs along the line (x=0 at the tracer's tail, x=1 at its head); y runs across the
camera-facing strip. SE adds texture RGB x Color as light whatever the alpha, so the glow lives in RGB and alpha only
hides what is behind; but pixels with alpha 0 are skipped, glow and all, so alpha stays above 0 under the glow.
Each frame is one look a burning round can have: its own length, corkscrew size, turns and twist, hue and brightness,
always brightest at the leading edge; toward the tail it thins, breaks into short gaps (some with a fleck of
light jumping to one side) and its corkscrew dies out. The ammo shows a random frame each
tick (TextureMode Chaos), as a real round's spin outruns 60 frames a second.
Usage: python make_tracers.py <out_dir>, then texconv -f BC7_UNORM and rename to lowercase .dds (see ../design.md).
"""
import sys
from dataclasses import dataclass, replace
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 512, 128
FRAMES = 16
CORE = 0.12  # line half-thickness as a share of the strip's half-height
GLOW = 0.4  # soft glow half-thickness
FAR_SIDE = 0.7  # brightness of the corkscrew's far half against its near half
SEED = 25

# Corkscrew half-swing in the same units, as (share of frames, low, high): barely more than the line's width at most.
SWING_KINDS = ((0.3, 0.0, 0.02), (0.45, 0.04, 0.09), (0.25, 0.10, 0.17))
TURNS = (5.0, 8.0)  # turns along a full-length frame
LENGTH = (0.55, 1.0)  # lit share of the strip, from the head back
GAPS = (3, 8)  # short dark breaks per frame, more of them toward the tail
FLECK_SHARE = 0.5  # share of breaks whose light jumps to one side of the line

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


@dataclass(frozen=True)
class Calibre:
    """Per-frame colour multipliers (the strongest channel stays 1, so the ammo's Color sets the peak)."""

    red: tuple[float, float]
    green: tuple[float, float]
    blue: tuple[float, float]


@dataclass(frozen=True)
class Frame:
    """One look of a burning round."""

    swing: float
    turns: float
    twist: float
    length: float
    head_at: float = 1.0  # where along the strip the head sits; below 1 breaks up the evenly spaced chain of rounds

    @staticmethod
    def roll(rng: np.random.Generator) -> "Frame":
        shares = [kind[0] for kind in SWING_KINDS]
        _, low, high = SWING_KINDS[rng.choice(len(SWING_KINDS), p=shares)]
        return Frame(
            swing=float(rng.uniform(low, high)),
            turns=float(rng.uniform(*TURNS)),
            twist=float(rng.uniform(0, 2 * np.pi)),
            length=float(rng.uniform(*LENGTH)),
        )


CALIBRES = {
    "25": Calibre(red=(1.0, 1.0), green=(0.35, 1.0), blue=(0.3, 0.8)),  # deep red to red-orange
    "30": Calibre(red=(0.35, 1.0), green=(1.0, 1.0), blue=(0.3, 0.9)),  # yellow-green to blue-green
}


def smooth_noise(rng: np.random.Generator, period: float) -> np.ndarray:
    """Return noise along x that varies over about `period` of the length, eased between points (no kinks)."""
    points = rng.normal(0, 1, int(1 / period) + 3)
    position = np.linspace(0, len(points) - 3, WIDTH)
    index = np.floor(position).astype(int)
    blend = (1 - np.cos((position - index) * np.pi)) / 2
    return points[index] * (1 - blend) + points[index + 1] * blend


def bell(distance: np.ndarray, half_width: float) -> np.ndarray:
    """Return a cosine-squared bell, 1 on the line and 0 from half_width out."""
    return np.cos(np.clip(np.abs(distance) / half_width, 0, 1) * np.pi / 2) ** 2


def breaks(lit: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return a mask of short dark breaks along the line and the side flecks that light up beside some of them."""
    mask = np.ones(WIDTH)
    flecks = np.zeros((HEIGHT, WIDTH))
    weight = np.where(lit > 0, (1 - lit) ** 1.5 + 0.05, 0)
    for at in rng.choice(WIDTH, size=int(rng.integers(*GAPS)), p=weight / weight.sum()):
        width = rng.uniform(0.004, 0.018)
        mask *= 1 - rng.uniform(0.7, 1.0) * bell(X - X[at], width)
        if rng.random() < FLECK_SHARE:
            side = rng.choice((-1, 1)) * rng.uniform(0.1, 0.25)
            dash = bell(X - X[at] - rng.uniform(-0.5, 0.5) * width, width * rng.uniform(0.6, 1.2))
            flecks += 0.8 * bell(Y - side, CORE * 0.8) * dash[None, :]
    return mask, flecks


def tracer_frame(frame: Frame, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return light and alpha for one frame: hot at the head, thinning, breaking up and straightening toward the tail."""
    along = X + (1 - frame.head_at)  # 1 at this frame's head
    lit = np.clip((along - (1 - frame.length)) / frame.length, 0, 1)  # 0 where the light ends, 1 at the head
    angle = 2 * np.pi * frame.turns * X + frame.twist
    swing = frame.swing * lit ** 0.7 * (1 + 0.3 * np.tanh(smooth_noise(rng, 0.2)))
    distance = Y - (swing * np.sin(angle))[None, :]
    core = (CORE * (0.5 + 0.5 * lit ** 0.8))[None, :]
    near = FAR_SIDE + (1 - FAR_SIDE) * (1 + np.cos(angle)) / 2
    flicker = 1 + (0.15 + 0.35 * (1 - lit)) * np.tanh(smooth_noise(rng, 0.05))
    head = np.clip((1 - along) / 0.012, 0, 1) ** 0.5 * (1 + 0.5 * bell(along - 0.985, 0.03))
    mask, flecks = breaks(lit, rng)
    shade = lit ** 1.4 * near * flicker * head
    envelope = (shade * mask)[None, :]
    light = (bell(distance, core) + 0.3 * bell(distance, GLOW)) * envelope + flecks * shade[None, :]
    alpha = np.clip(bell(distance, core * 1.2) + 0.1 * bell(distance, GLOW), 0, 1) * envelope
    alpha = np.maximum(alpha, np.clip(flecks * shade[None, :], 0, 1))
    return light, alpha


def wisp() -> tuple[np.ndarray, np.ndarray]:
    """Return the trail: faint patchy haze drifting off the line, about half of it empty, so it never reads as a beam."""
    rng = np.random.default_rng(SEED + 100)
    noise = smooth_noise(rng, 0.12)
    noise = (noise - noise.mean()) / noise.std()  # centred, so about half the length is lit whatever the seed
    patches = (np.clip(np.tanh(1.2 * noise), 0, 1) ** 1.2)[None, :]
    drift = (0.08 * smooth_noise(rng, 0.3))[None, :]
    light = (0.25 * bell(Y - drift, CORE * 2.5) + 0.35 * bell(Y - drift, GLOW * 1.3)) * patches
    alpha = 0.4 * bell(Y - drift, GLOW * 1.3) * patches
    return light, alpha


def save(path: Path, light: np.ndarray, alpha: np.ndarray, tint: tuple[float, float, float]) -> None:
    rgba = np.dstack([np.clip(light * c, 0, 1) for c in tint] + [np.clip(alpha, 0, 1)])
    Image.fromarray((rgba * 255).round().astype(np.uint8), "RGBA").save(path)


def pick(rng: np.random.Generator, span: tuple[float, float]) -> float:
    return float(rng.uniform(*span))


def main() -> None:
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    for name, calibre in CALIBRES.items():
        rng = np.random.default_rng(SEED)
        shift_rng = np.random.default_rng(SEED + 1)  # its own stream, so shifting leaves every frame's look unchanged
        for k in range(FRAMES):
            frame = Frame.roll(rng)
            frame = replace(frame, head_at=float(shift_rng.uniform(frame.length, 1.0)))
            light, alpha = tracer_frame(frame, rng)
            brightness = rng.uniform(0.8, 1.0)
            spans = (calibre.red, calibre.green, calibre.blue)
            frame_tint = tuple(brightness * pick(rng, span) for span in spans)
            save(out_dir / f"GVK_Tracer{name}_{k}.png", light, alpha, frame_tint)
    save(out_dir / "GVK_TracerWisp.png", *wisp(), (1.0, 1.0, 1.0))


if __name__ == "__main__":
    main()
