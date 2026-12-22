"""Draw the gatling (25 mm) and autocannon (30 mm) tracer textures: weave frames, the wisp trail and the shed spark.

x runs along the line (x=0 at the tracer's tail, x=1 at its head; for the spark x=0 is the head); y runs across the
camera-facing strip. SE adds texture RGB x Color as light whatever the alpha, so the glow lives in RGB and alpha only
hides what is behind; but pixels with alpha 0 are skipped, glow and all, so alpha stays above 0 under the glow.
Each calibre's frames vary hue and brightness inside its colour; the ammo's Color sets the overall colour. The weave has WAVES whole waves per frame and frame k is shifted k/FRAMES of a wave, so a round cycling
through the frames (TextureMode Cycle, one frame per tick) twists, and rounds fired on different ticks twist out of step.
Usage: python make_tracers.py <out_dir>, then texconv -f BC7_UNORM and rename to lowercase .dds (see ../design.md).
"""
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image

WIDTH, HEIGHT = 512, 64
FRAMES = 8
WAVES = 2
AMPLITUDE = 0.5  # weave half-swing as a share of the strip's half-height
CORE = 0.12  # core half-thickness, same units
GLOW = 0.4  # soft glow half-thickness
SEED = 25

X = np.linspace(0.0, 1.0, WIDTH)
Y = np.linspace(-1.0, 1.0, HEIGHT)[:, None]


@dataclass(frozen=True)
class Tint:
    """Per-frame colour multipliers; the strongest channel stays 1 so the ammo's Color sets the peak."""

    red: tuple[float, float]
    green: tuple[float, float]
    blue: tuple[float, float]


TINTS = {
    "25": Tint(red=(1.0, 1.0), green=(0.35, 1.0), blue=(0.3, 0.8)),  # deep red to red-orange
    "30": Tint(red=(0.35, 1.0), green=(1.0, 1.0), blue=(0.3, 0.9)),  # yellow-green to blue-green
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


def tracer_frame(k: int, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Return light and alpha for weave frame k: a hot head, an uneven body and a tail that fades into the trail."""
    centre = AMPLITUDE * np.sin(2 * np.pi * (WAVES * X + k / FRAMES))
    distance = Y - centre[None, :]
    along = 0.8 + 0.2 * np.tanh(smooth_noise(rng, 0.12))
    head = np.clip((1 - X) / 0.03, 0, 1) ** 0.5
    tail = np.clip(X / 0.3, 0, 1) ** 1.5
    envelope = (along * head * tail)[None, :]
    light = (bell(distance, CORE) + 0.3 * bell(distance, GLOW)) * envelope
    alpha = np.clip(bell(distance, CORE * 1.2) + 0.1 * bell(distance, GLOW), 0, 1) * envelope
    return light, alpha


def wisp() -> tuple[np.ndarray, np.ndarray]:
    """Return the trail: the same weave, wider and softer, broken into wisps along its length."""
    rng = np.random.default_rng(SEED + 100)
    centre = AMPLITUDE * np.sin(2 * np.pi * WAVES * X)
    distance = Y - centre[None, :]
    breaks = (0.55 + 0.45 * np.tanh(1.5 * smooth_noise(rng, 0.08)))[None, :]
    light = (0.7 * bell(distance, CORE * 1.4) + 0.4 * bell(distance, GLOW * 1.2)) * breaks
    alpha = 0.6 * bell(distance, GLOW * 1.2) * breaks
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
    for calibre, tint in TINTS.items():
        rng = np.random.default_rng(SEED)
        for k in range(FRAMES):
            light, alpha = tracer_frame(k, rng)
            brightness = rng.uniform(0.8, 1.0)
            frame_tint = tuple(brightness * pick(rng, span) for span in (tint.red, tint.green, tint.blue))
            save(out_dir / f"GVK_Tracer{calibre}_{k}.png", light, alpha, frame_tint)
    save(out_dir / "GVK_TracerWisp.png", *wisp(), (1.0, 1.0, 1.0))
    save(out_dir / "GVK_TracerSpark.png", *spark(), (1.0, 1.0, 1.0))


if __name__ == "__main__":
    main()
