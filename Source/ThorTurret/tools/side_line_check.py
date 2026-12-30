"""How far the decals of a built .mwm stand off the metal, as the game stores it. Exits 1 when a line floats or sinks.

    python side_line_check.py <half width> <model.mwm> [...]    the outer sides of a square block, bevels included
    python side_line_check.py all <model.mwm> [...]             every face of the model: a turret's turning parts

The .mwm holds the stored points, so no rounding is guessed. A line face (Atlas4) fails when it floats (touches the metal
nowhere and stands off by more than the limit) or sinks. The limit is 1 mm on a
block's sides, whose metal lies on one stored plane. A turning part's slanted and rounded metal has its own points rounded
unevenly, so there it is nine tenths of a storage step. One that touches and bridges a dip is counted, and so are ones with
no metal found under them and other decals (vents, rivets, labels).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.expanduser(r"~\.agents\skills\se-dev-blender\scripts"))
import mwm_mesh  # noqa: E402

HALF = None if sys.argv[1] == "all" else float(sys.argv[1])
SAMPLES = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3))
REACH = 0.015
EDGE = 0.002        # metres: a point this far past the metal's edge still counts as over it, and a sliver this narrow is not judged
LIMIT = 1.0         # mm: a floating line is a whole storage step off, 2.9 mm or more
SLANT = 0.9         # and on a turning part this much of a step


def at_side(points):
    return HALF is None or max(abs(points[:, 0]).max(), abs(points[:, 2]).max()) > HALF - 0.12


def heights(corners, normal, metal, facing):
    """Gap in mm from each sample point down the decal's own normal to the nearest metal facing the same way."""
    found = []
    for sample in SAMPLES:
        p = sum(w * c for w, c in zip(sample, corners))
        drop = ((p - metal[:, 0]) * facing).sum(1) / (facing @ normal)
        foot = p - drop[:, None] * normal
        inside = np.minimum.reduce([
            np.einsum("ij,ij->i", np.cross(metal[:, (i + 1) % 3] - metal[:, i], foot - metal[:, i]), facing)
            / np.linalg.norm(metal[:, (i + 1) % 3] - metal[:, i], axis=1) for i in range(3)])
        hit = (inside > -EDGE) & (abs(drop) < REACH)
        if hit.any():
            found.append(drop[hit][np.argmin(abs(drop[hit]))] * 1000)
    return found


def step(corners):
    """The storage step in mm along the largest coordinate of these points (VRage.Import.PositionPacker)."""
    far = abs(corners).max()
    scale = max(np.floor(far), 1.0)
    return float(np.spacing(np.float16(far / scale))) * scale * 1000


def main():
    bad = 0
    for path in sys.argv[2:]:
        points, parts = mwm_mesh.read(path)
        points = np.array(points)
        metal = np.array([points[list(t)] for _, tech, tris in parts if "DECAL" not in tech for t in tris if at_side(points[list(t)])])
        facing = np.cross(metal[:, 1] - metal[:, 0], metal[:, 2] - metal[:, 0])
        size = np.linalg.norm(facing, axis=1)
        metal, facing = metal[size > 1e-10], facing[size > 1e-10] / size[size > 1e-10, None]
        low, high = metal.min(1) - 0.02, metal.max(1) + 0.02
        kinds = {}
        for material, tech, tris in parts:
            for t in tris if "DECAL" in tech else ():
                corners = points[list(t)]
                normal = np.cross(corners[1] - corners[0], corners[2] - corners[0])
                area = np.linalg.norm(normal)
                longest = max(np.linalg.norm(corners[i] - corners[i - 1]) for i in range(3))
                if area < longest * EDGE or not at_side(corners) or HALF and abs(normal[1] / area) > 0.1:
                    continue
                normal /= area
                near = ((low <= corners.max(0)) & (high >= corners.min(0))).all(1) & (facing @ normal > 0.7)
                # The .mwm winds its triangles the other way, so a gap in front of the metal comes out negative.
                gaps = [-g for g in heights(corners, normal, metal[near], facing[near])] if near.any() else []
                kind = "line" if material.startswith("Atlas4") else "other"
                kind += " at corner" if HALF and min(abs(normal[0]), abs(normal[2])) > 0.3 else ""
                limit = LIMIT if HALF else max(LIMIT, step(corners) * SLANT)
                kinds.setdefault(kind, []).append((min(gaps), max(gaps), corners.mean(0), limit) if gaps else (0.0, 0.0, corners.mean(0), None))
        text = []
        for kind, every in sorted(kinds.items()):
            faces = [f for f in every if f[3]]
            if not faces:
                text.append("%s: %d faces over no metal" % (kind, len(every)))
                continue
            floating = [f for f in faces if f[0] > f[3]]
            sunk = [f for f in faces if f[0] < -f[3]]
            bridging = [f for f in faces if -f[3] <= f[0] <= f[3] < f[1]]
            bad += len(floating + sunk) if kind.startswith("line") else 0
            text.append("%s: %d faces, %d floating, %d sunk, %d bridging, %d over no metal, mean gap %.1f, max %.1f mm" % (
                kind, len(every), len(floating), len(sunk), len(bridging), len(every) - len(faces), np.mean([f[0] for f in faces]), max(f[1] for f in faces)))
            if 0 < len(floating + sunk) < len(faces) / 2:
                text[-1] += " e.g. %s" % [np.round(f[2], 2).tolist() for f in (floating + sunk)[:3]]
        print(os.path.basename(path)[:-4], "|", "; ".join(text) or "no decals there")
    print("FAIL: %d line faces stand off or sink" % bad if bad else "PASS")
    sys.exit(bool(bad))


main()
