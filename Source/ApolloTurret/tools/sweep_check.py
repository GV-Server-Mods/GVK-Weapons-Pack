"""Elevation sweep: which azimuth or base meshes the pitching gun cuts into, angle by angle.

    blender.exe -b ApolloTurret.blend --python sweep_check.py -- [--min -20] [--max 50] [--step 2.5] [--headings 8]

Pairs that already touch at 0 degrees (trunnion axles in their housings) are listed once and skipped.
Prints SWEEP lines: angle, then the new (elevation object, other object) pairs that overlap. With --headings N the
turret is really turned to N evenly spaced headings (the azimuth empty is rotated and every mesh evaluated again),
so a part or a boolean cutter that should turn with the gun but was left on the base shows up as a hit.
"""
import math
import sys
from dataclasses import dataclass

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name: str, default: float) -> float:
    return float(argv[argv.index(name) + 1]) if name in argv else default


LO, HI, STEP = opt("--min", -20.0), opt("--max", 50.0), opt("--step", 2.5)
HEADINGS = int(opt("--headings", 1))
Pair = tuple[str, str]


@dataclass
class GunMesh:
    """A mesh of the elevation part with the turret at heading 0 and the gun level, in world space."""
    name: str
    verts: list[Vector]
    polys: list[tuple[int, ...]]

    def tree(self, move: Matrix) -> BVHTree:
        return BVHTree.FromPolygons([move @ v for v in self.verts], self.polys, epsilon=0.0)


def under(ob, root) -> bool:
    while ob is not None:
        if ob is root:
            return True
        ob = ob.parent
    return False


def world_mesh(ob) -> GunMesh:
    evaluated = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = evaluated.to_mesh()
    result = GunMesh(ob.name, [ob.matrix_world @ v.co for v in mesh.vertices],
                     [tuple(p.vertices) for p in mesh.polygons])
    evaluated.to_mesh_clear()
    return result


def about(point: Vector, angle: float, axis: str) -> Matrix:
    return Matrix.Translation(point) @ Matrix.Rotation(angle, 4, axis) @ Matrix.Translation(-point)


el = bpy.data.objects["subpart_ApolloElevation"]
az = bpy.data.objects["subpart_ApolloAzimuth"]
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH' and not o.name.startswith("Helper_")]
rest = [o for o in meshes if not under(o, el)]
gun = [world_mesh(o) for o in meshes if under(o, el)]
pivot = el.matrix_world.translation.copy()
axis = az.matrix_world.translation.copy()
angles = [LO + STEP * i for i in range(int((HI - LO) / STEP + 1e-6) + 1)]


def overlaps(trees: dict[str, BVHTree], turn: Matrix, deg: float) -> set[Pair]:
    move = turn @ about(pivot, math.radians(-deg), 'X')
    found = set()
    for part in gun:
        tree = part.tree(move)
        found |= {(part.name, name) for name, other in trees.items() if tree.overlap(other)}
    return found


def sweep_heading(heading: float) -> dict[float, set[Pair]]:
    """The turret turned to heading: the overlapping pairs at each elevation angle and with the gun level."""
    az.rotation_euler.z = math.radians(heading)
    bpy.context.view_layer.update()
    trees = {}
    for ob in rest:
        mesh = world_mesh(ob)
        trees[ob.name] = BVHTree.FromPolygons(mesh.verts, mesh.polys, epsilon=0.0)
    turn = about(axis, math.radians(heading), 'Z')
    return {deg: overlaps(trees, turn, deg) for deg in sorted(set(angles) | {0.0})}


headings = [360.0 * k / HEADINGS for k in range(HEADINGS)]
results = {heading: sweep_heading(heading) for heading in headings}
az.rotation_euler.z = 0.0
baseline = results[0.0][0.0]
print("SWEEP baseline (touching at 0, skipped): %s" % sorted(baseline))
for deg in angles:
    where: dict[Pair, list[float]] = {}
    for heading in headings:
        for pair in results[heading][deg] - baseline:
            where.setdefault(pair, []).append(heading)
    new = ["%s x %s%s" % (a, b, " at heading %s" % ",".join("%d" % h for h in hs) if HEADINGS > 1 else "")
           for (a, b), hs in sorted(where.items())]
    print("SWEEP %+6.1f %s" % (deg, "; ".join(new) if new else "clear"))
