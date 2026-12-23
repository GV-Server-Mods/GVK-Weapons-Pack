"""Build the handheld hit effects as scaled, recoloured copies of the owner's MD_25_Hit.

Run: python Source/Tracers/tools/build_handheld_hits.py Content/Data/Particles
"""
import re
import sys
from dataclasses import dataclass
from typing import Callable

PARTICLES = sys.argv[1]
REF_SPEED = 1000.0
RICOCHET_RATIO = 0.3
HUE = (1.0, 0.5036, 0.0373)
RICOCHET_INTENSITY = 652.2
SPARK_INTENSITY = round(3738 * RICOCHET_INTENSITY / 2000, 1)
SPARK_HOT = (1.0, 0.7, 0.12)

Fn = Callable[[float], float]


@dataclass
class Target:
    name: str
    particle_id: int
    size: float
    speed: float


TARGETS = [
    Target("MD_Pistol_Hit", 1903220602, 0.35, 400),
    Target("MD_556_Hit", 1903220605, 0.4, 950),
    Target("MD_762_Hit", 1903220606, 0.45, 800),
]


def generation(text: str, name: str) -> str:
    m = re.search(rf'<ParticleGeneration Name="{name}".*?</ParticleGeneration>', text, re.S)
    assert m, name
    return m.group(0)


def prop(gen: str, name: str) -> str:
    m = re.search(rf'<Property AnimationType="\w+" Name="{re.escape(name)}" Type="\w+">.*?</Property>', gen, re.S)
    assert m, name
    return m.group(0)


def fmt(v: float) -> str:
    return f"{round(v, 4):g}"


def scale_floats(text: str, gen_name: str, prop_name: str, fn: Fn) -> str:
    gen = generation(text, gen_name)
    old = prop(gen, prop_name)
    new = re.sub(r"<ValueFloat>([^<]*)</ValueFloat>", lambda m: f"<ValueFloat>{fmt(fn(float(m.group(1))))}</ValueFloat>", old)
    return text.replace(gen, gen.replace(old, new))


def set_colours(text: str, gen_name: str, rgb_per_key: list[tuple[float, float, float]]) -> str:
    gen = generation(text, gen_name)
    old = prop(gen, "Color")
    vectors = re.findall(r"<ValueVector4>.*?</ValueVector4>", old, re.S)
    assert vectors, gen_name
    rgb_per_key = [rgb_per_key[min(i, len(rgb_per_key) - 1)] for i in range(len(vectors))]
    new = old
    for vec, rgb in zip(vectors, rgb_per_key):
        w = re.search(r"<W>([^<]*)</W>", vec).group(1)
        indent = re.search(r"\n(\s*)<X>", vec).group(1)
        nl = "\r\n" if "\r\n" in vec else "\n"
        body = nl.join(f"{indent}<{k}>{fmt(v)}</{k}>" for k, v in zip("XYZ", rgb))
        replacement = re.sub(r"<X>.*</Z>", lambda _: body.strip(), vec, flags=re.S)
        replacement = re.sub(r"<W>[^<]*</W>", f"<W>{w}</W>", replacement)
        new = new.replace(vec, replacement, 1)
    return text.replace(gen, gen.replace(old, new))


def build(source: str, t: Target) -> str:
    ratio = t.speed / REF_SPEED
    ricochet_speed = RICOCHET_RATIO * t.speed
    text = source.replace('Subtype="MD_25_Hit"', f'Subtype="{t.name}"')
    text = re.sub(r"<ParticleId>-?\d+</ParticleId>", f"<ParticleId>{t.particle_id}</ParticleId>", text, count=1)
    text = re.sub(r"<DistanceMax>[^<]*</DistanceMax>", "<DistanceMax>2000</DistanceMax>", text, count=1)
    # Handheld hits keep 3 s: only the 25 mm and 30 mm hits were shortened (hub GVK-Settings#908).
    text = re.sub(r"<DurationMin>[^<]*</DurationMin>", "<DurationMin>3</DurationMin>", text, count=1)
    for gen in ("Sparks", "Ricochet", "CentralSpark", "Smoke", "Chunks"):
        text = scale_floats(text, gen, "Radius", lambda v: v * t.size)
    for gen in ("Sparks", "Chunks"):
        text = scale_floats(text, gen, "Velocity", lambda v: v * ratio)
        text = scale_floats(text, gen, "Velocity var", lambda v: v * ratio)
    text = scale_floats(text, "Smoke", "Velocity", lambda v: v * t.size)
    text = scale_floats(text, "Smoke", "Velocity var", lambda v: v * t.size)
    text = scale_floats(text, "Ricochet", "Velocity", lambda v: ricochet_speed)
    text = scale_floats(text, "Ricochet", "Velocity var", lambda v: ricochet_speed)
    text = scale_floats(text, "Ricochet", "Color intensity", lambda v: RICOCHET_INTENSITY if v > 0 else 0)
    text = scale_floats(text, "Sparks", "Color intensity", lambda v: SPARK_INTENSITY if v > 0 else 0)
    ten_hue = tuple(10 * c for c in HUE)
    text = set_colours(text, "Ricochet", [ten_hue, ten_hue])
    text = set_colours(text, "Sparks", [SPARK_HOT, HUE])
    return text


def main() -> None:
    with open(f"{PARTICLES}/MD_25_Hit.sbc", encoding="utf-8", newline="") as f:
        source = f.read()
    for t in TARGETS:
        built = build(source, t)
        with open(f"{PARTICLES}/{t.name}.sbc", "w", encoding="utf-8", newline="") as f:
            f.write(built)
        print(t.name, "size", t.size, "ricochet", RICOCHET_RATIO * t.speed, "sparks x", t.speed / REF_SPEED)


main()
