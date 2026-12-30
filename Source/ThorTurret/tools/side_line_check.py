"""How far every sideways line decal of a built .mwm stands off the metal, as the game stores it.

    python side_line_check.py <half width> <model.mwm> [...]     exits 1 when a line on the sides stands off or sinks

Reads the outer sides, bevelled corners included, of a square block. The .mwm holds the stored points, so no rounding
is guessed. A line face (Atlas4) fails when it floats (touches the metal nowhere, over 1 mm off) or sinks; one that
touches it and bridges a dip is counted, and so are other decals (vents, rivets, labels).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.expanduser(r"~\.agents\skills\se-dev-blender\scripts"))
import mwm_mesh  # noqa: E402

HALF = float(sys.argv[1])
SAMPLES = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3))
REACH = 0.015
LIMIT = 1.0         # mm: a floating line is a whole storage step off, 2.9 mm or more


def at_side(points):
    return max(abs(points[:, 0]).max(), abs(points[:, 2]).max()) > HALF - 0.12


def heights(corners, normal, metal, facing):
    """Gap in mm from each sample point down the decal's own normal to the nearest metal facing the same way."""
    found = []
    for sample in SAMPLES:
        p = sum(w * c for w, c in zip(sample, corners))
        drop = ((p - metal[:, 0]) * facing).sum(1) / (facing @ normal)
        foot = p - drop[:, None] * normal
        inside = np.minimum.reduce([
            np.einsum("ij,ij->i", np.cross(metal[:, (i + 1) % 3] - metal[:, i], foot - metal[:, i]), facing) for i in range(3)])
        hit = (inside > -2e-6) & (abs(drop) < REACH)
        if hit.any():
            found.append(drop[hit][np.argmin(abs(drop[hit]))] * 1000)
    return found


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
                if area < 1e-10 or not at_side(corners) or abs(normal[1] / area) > 0.1:
                    continue
                normal /= area
                near = ((low <= corners.max(0)) & (high >= corners.min(0))).all(1) & (facing @ normal > 0.7)
                # The .mwm winds its triangles the other way, so a gap in front of the metal comes out negative.
                gaps = [-g for g in heights(corners, normal, metal[near], facing[near])] if near.any() else []
                kind = "line" if material.startswith("Atlas4") else "other"
                kind += " at corner" if min(abs(normal[0]), abs(normal[2])) > 0.3 else ""
                kinds.setdefault(kind, []).append((min(gaps), max(gaps), corners.mean(0)) if gaps else (0.0, 0.0, corners.mean(0)))
        text = []
        for kind, faces in sorted(kinds.items()):
            floating = [f for f in faces if f[0] > LIMIT]
            sunk = [f for f in faces if f[0] < -LIMIT]
            bridging = [f for f in faces if -LIMIT <= f[0] <= LIMIT < f[1]]
            bad += len(floating + sunk) if kind.startswith("line") else 0
            text.append("%s: %d faces, %d floating, %d sunk, %d bridging, max gap %.1f mm" % (
                kind, len(faces), len(floating), len(sunk), len(bridging), max(f[1] for f in faces)))
            if 0 < len(floating + sunk) < len(faces) / 2:
                text[-1] += " e.g. %s" % [np.round(f[2], 2).tolist() for f in (floating + sunk)[:3]]
        print(os.path.basename(path)[:-4], "|", "; ".join(text) or "no side decals")
    print("FAIL: %d line faces stand off or sink" % bad if bad else "PASS")
    sys.exit(bool(bad))


main()
