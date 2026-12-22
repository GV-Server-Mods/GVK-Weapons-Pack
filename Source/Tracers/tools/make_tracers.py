"""Draw the gatling (25 mm) and autocannon (30 mm) tracer textures: spiral frames, the wisp trail and the shed spark.

x runs along the line (x=0 at the tracer's tail, x=1 at its head; for the spark x=0 is the head); y runs across the
camera-facing strip. SE adds texture RGB x Color as light whatever the alpha, so the glow lives in RGB and alpha only
hides what is behind; but pixels with alpha 0 are skipped, glow and all, so alpha stays above 0 under the glow.
Each calibre's frames vary hue and brightness inside its colour; the ammo's Color sets the overall colour.
The spiral is a helix seen side on: a sine whose far half is dimmer. Frame k turns it k/FRAMES of a turn; the ammo picks
a random frame each tick (TextureMode Chaos), as a real round spins far faster than 60 frames a second.
Usage: python make_tracers.py <out_dir>, then texconv -f BC7_UNORM and rename to lowercase .dds (see ../design.md).
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 512, 64
FRAMES = 8
AMPLITUDE = 0.4  # spiral half-swing as a share of the strip's half-height
CORE = 0.12  # core half-thickness, same units
GLOW = 0.4  # soft glow half-thickness
FAR_SIDE = 0.45  # brightness of the helix's far half against its near half
SEED = 25

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


@dataclass(frozen=True)
class Calibre:
    """Turns of the spiral along one tracer, and per-frame colour multipliers (the strongest channel stays 1)."""

    turns: int
    red: tuple[float, float]
    green: tuple[float, float]
    blue: tuple[float, float]


CALIBRES = {
    "25": Calibre(turns=7, red=(1.0, 1.0), green=(0.35, 1.0), blue=(0.3, 0.8)),  # deep red to red-orange
    "30": Calibre(turns=6, red=(0.35, 1.0), green=(1.0, 1.0), blue=(0.3, 0.9)),  # yellow-green to blue-green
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


def tracer_frame(turns: int, k: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return light and alpha for spiral frame k: a hot head, an uneven body and a tail that fades into the trail."""
    angle = 2 * np.pi * (turns * X + k / FRAMES)
    distance = Y - (AMPLITUDE * np.sin(angle))[None, :]
    near = FAR_SIDE + (1 - FAR_SIDE) * (1 + np.cos(angle)) / 2
    along = 0.8 + 0.2 * np.tanh(smooth_noise(rng, 0.12))
    head = np.clip((1 - X) / 0.03, 0, 1) ** 0.5
    tail = np.clip(X / 0.3, 0, 1) ** 1.5
    envelope = (near * along * head * tail)[None, :]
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
            light, alpha = tracer_frame(calibre.turns, k, rng)
            brightness = rng.uniform(0.8, 1.0)
            spans = (calibre.red, calibre.green, calibre.blue)
            frame_tint = tuple(brightness * pick(rng, span) for span in spans)
            save(out_dir / f"GVK_Tracer{name}_{k}.png", light, alpha, frame_tint)
    save(out_dir / "GVK_TracerWisp.png", *wisp(), (1.0, 1.0, 1.0))
    save(out_dir / "GVK_TracerSpark.png", *spark(), (1.0, 1.0, 1.0))


if __name__ == "__main__":
    main()
