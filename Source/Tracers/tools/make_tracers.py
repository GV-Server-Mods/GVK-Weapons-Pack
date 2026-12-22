"""Draw the gatling (25 mm) and autocannon (30 mm) tracer textures: corkscrew frames, the wisp trail and the shed spark.

x runs along the line (x=0 at the tracer's tail, x=1 at its head; for the spark x=0 is the head); y runs across the
camera-facing strip. SE adds texture RGB x Color as light whatever the alpha, so the glow lives in RGB and alpha only
hides what is behind; but pixels with alpha 0 are skipped, glow and all, so alpha stays above 0 under the glow.
Each frame is one look a burning round can have: its own length, corkscrew size, turns and twist, hue and brightness,
always brightest at the leading edge with the corkscrew dying out toward the tail. The ammo shows a random frame each
tick (TextureMode Chaos), as a real round's spin outruns 60 frames a second.
Usage: python make_tracers.py <out_dir>, then texconv -f BC7_UNORM and rename to lowercase .dds (see ../design.md).
"""
import sys
from dataclasses import dataclass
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
SWING_KINDS = ((0.3, 0.0, 0.02), (0.45, 0.03, 0.07), (0.25, 0.08, 0.13))
TURNS = (5.0, 8.0)  # turns along a full-length frame
LENGTH = (0.55, 1.0)  # lit share of the strip, from the head back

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


def tracer_frame(frame: Frame, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return light and alpha for one frame: hot at the head, fading and straightening toward the tail."""
    lit = np.clip((X - (1 - frame.length)) / frame.length, 0, 1)  # 0 where the light ends, 1 at the head
    angle = 2 * np.pi * frame.turns * X + frame.twist
    swing = frame.swing * lit ** 0.7 * (1 + 0.3 * np.tanh(smooth_noise(rng, 0.2)))
    distance = Y - (swing * np.sin(angle))[None, :]
    near = FAR_SIDE + (1 - FAR_SIDE) * (1 + np.cos(angle)) / 2
    flicker = 0.85 + 0.15 * np.tanh(smooth_noise(rng, 0.1))
    head = np.clip((1 - X) / 0.012, 0, 1) ** 0.5 * (1 + 0.5 * bell(X - 0.985, 0.03))
    envelope = (lit ** 1.4 * near * flicker * head)[None, :]
    light = (bell(distance, CORE) + 0.3 * bell(distance, GLOW)) * envelope
    alpha = np.clip(bell(distance, CORE * 1.2) + 0.1 * bell(distance, GLOW), 0, 1) * envelope
    return light, alpha


def wisp() -> tuple[np.ndarray, np.ndarray]:
    """Return the trail: a straight soft glow broken into wisps along its length (smoke doesn't spin)."""
    rng = np.random.default_rng(SEED + 100)
    breaks = (0.55 + 0.45 * np.tanh(1.5 * smooth_noise(rng, 0.08)))[None, :]
    light = (0.7 * bell(Y, CORE * 1.4) + 0.4 * bell(Y, GLOW * 1.2)) * breaks
    alpha = 0.6 * bell(Y, GLOW * 1.2) * breaks
    return light, alpha


def spark() -> tuple[np.ndarray, np.ndarray]:
    """Return a shed spark: a bright head at x=0 trailing off to nothing."""
    fade = np.clip(1 - X, 0, 1) ** 2 * np.clip(X / 0.04, 0, 1) ** 0.5
    light = bell(Y, 0.5) * fade[None, :]
    return light, light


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
        for k in range(FRAMES):
            light, alpha = tracer_frame(Frame.roll(rng), rng)
            brightness = rng.uniform(0.8, 1.0)
            spans = (calibre.red, calibre.green, calibre.blue)
            frame_tint = tuple(brightness * pick(rng, span) for span in spans)
            save(out_dir / f"GVK_Tracer{name}_{k}.png", light, alpha, frame_tint)
    save(out_dir / "GVK_TracerWisp.png", *wisp(), (1.0, 1.0, 1.0))
    save(out_dir / "GVK_TracerSpark.png", *spark(), (1.0, 1.0, 1.0))


if __name__ == "__main__":
    main()
