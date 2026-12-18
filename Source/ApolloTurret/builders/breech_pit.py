"""The pit the gun's rear end needs in the turning collar (version A) or cone (version B) when it tilts up.

The pit is measured from the gun itself: every edge of the elevation part is swung from level to MAX_ELEVATION and
the lowest height reached is kept for each 5 cm along the gun. Parts below the trunnion swing forward as they tilt, so
the pit starts ahead of the turning axis. The pit turns with the gun, so it lines up at every heading.
"""
import math
from dataclasses import dataclass
import bmesh
import bpy
from mathutils import Vector
from common import AXIS_Y, MAX_ELEVATION, SUBTYPE_ID, apply_box_uv, unique

PIT_MARGIN = 0.05           # clearance under and behind the swept gun
EDGE_SAMPLE = 0.04          # spacing of the points taken along each gun edge
BIN = 0.05
LINER = "PaintedMetal_Darker"  # (the owner: "The gun pit needs darker metal inside it", then of BlackMetal:
                               # "too dark, looks odd"; the scratched variant was busy at this size)

AHEAD = 0.8                 # how far ahead of the turning axis the sweep is followed
Profile = list[tuple[float, float]]     # (distance behind the turning axis, height), front to rear


@dataclass
class Pit:
    floor: Profile
    half_width: float


def under(ob, root) -> bool:
    while ob is not None:
        if ob is root:
            return True
        ob = ob.parent
    return False


def gun_points(elevation) -> list[Vector]:
    """World points along the edges of the elevation part's meshes at or behind the turning axis."""
    points = []
    for ob in bpy.data.scenes[SUBTYPE_ID].objects:
        if ob.type != 'MESH' or not under(ob, elevation):
            continue
        verts = [ob.matrix_world @ v.co for v in ob.data.vertices]
        for edge in ob.data.edges:
            a, b = verts[edge.vertices[0]], verts[edge.vertices[1]]
            if max(a.y, b.y) < AXIS_Y - 0.3:
                continue
            steps = max(1, math.ceil((b - a).length / EDGE_SAMPLE))
            points += [a.lerp(b, i / steps) for i in range(steps + 1)]
    return points


def lower_hull(profile: Profile) -> Profile:
    """The profile's lower convex hull: a tidy floor that is never above a measured point."""
    hull: Profile = []
    for p in sorted(profile):
        while len(hull) >= 2:
            (ax, az), (bx, bz) = hull[-2], hull[-1]
            if (bx - ax) * (p[1] - az) - (bz - az) * (p[0] - ax) > 0:
                break
            hull.pop()
        hull.append(p)
    return hull


def measure_pit(elevation, top_z: float, max_half_width: float) -> Pit:
    """What the gun sweeps below top_z between level and MAX_ELEVATION."""
    pivot = elevation.matrix_world.translation
    points = gun_points(elevation)
    lowest: dict[int, float] = {}
    half_width = 0.0
    for deg in range(0, int(MAX_ELEVATION) + 1):
        ca, sa = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        for p in points:
            dy, dz = p.y - pivot.y, p.z - pivot.z
            y, z = pivot.y + dy * ca + dz * sa, pivot.z - dy * sa + dz * ca
            if y < AXIS_Y - AHEAD or z > top_z:
                continue
            key = round((y - AXIS_Y) / BIN)
            lowest[key] = min(lowest.get(key, z), z)
            half_width = max(half_width, abs(p.x))
    floor = lower_hull([(key * BIN, z - PIT_MARGIN) for key, z in lowest.items()])
    return Pit(floor, min(half_width + PIT_MARGIN, max_half_width))


def raised_to(profile: Profile, floor_min: float) -> Profile:
    """The profile with everything below floor_min lifted to it, with a point where it crosses that height."""
    out: Profile = []
    for (ay, az), (by, bz) in zip(profile, profile[1:]):
        out.append((ay, max(az, floor_min)))
        if (az - floor_min) * (bz - floor_min) < 0:
            out.append((ay + (by - ay) * (floor_min - az) / (bz - az), floor_min))
    out.append((profile[-1][0], max(profile[-1][1], floor_min)))
    return out


def held_level(profile: Profile) -> Profile:
    """The profile kept at its lowest from there to the rear. Behind that point the swept floor rises again: the
    cone's face cut it off before it rose until common.FOOTPRINT widened the cone's foot, which left a ramp inside
    it."""
    low = min(range(len(profile)), key=lambda i: profile[i][1])
    return profile[:low + 1] + [(y, profile[low][1]) for y, _ in profile[low + 1:]]


def pit_outline(pit: Pit, floor_min: float, top_z: float, open_to: float = 0.0, level_rear: bool = False) -> Profile:
    """The pit's side view as a closed, convex outline: no deeper than floor_min and open to the rear, reaching at
    least open_to behind the turning axis so no wall is left standing behind it; with level_rear, level from its
    lowest point to the rear."""
    floor = raised_to(pit.floor, floor_min)
    if level_rear:
        floor = held_level(floor)
    front, rear = floor[0][0] - BIN / 2 - PIT_MARGIN, max(floor[-1][0] + BIN / 2 + PIT_MARGIN, open_to)
    return [(front, top_z + 0.2), (front, floor[0][1])] + floor + [(rear, floor[-1][1]), (rear, top_z + 0.2)]


def carve_pit(ob, pit: Pit, outline: Profile) -> None:
    """Remove what lies in the pit from a mesh that is not closed, which a boolean cannot cut: split its faces along
    the pit's planes and delete those inside. The cut is left open."""
    centre = Vector((0.0, AXIS_Y + sum(y for y, _ in outline) / len(outline),
                     sum(z for _, z in outline) / len(outline)))
    planes = [(Vector((x, 0, 0)), Vector((-x, 0, 0)).normalized()) for x in (-pit.half_width, pit.half_width)]
    for (ay, az), (by, bz) in zip(outline, outline[1:] + outline[:1]):
        if (ay, az) == (by, bz):
            continue
        co = Vector((0.0, AXIS_Y + ay, az))
        no = Vector((0.0, -(bz - az), by - ay)).normalized()
        planes.append((co, no if no.dot(centre - co) > 0 else -no))
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    lo = Vector((-pit.half_width, AXIS_Y + min(y for y, _ in outline), min(z for _, z in outline)))
    hi = Vector((pit.half_width, AXIS_Y + max(y for y, _ in outline), max(z for _, z in outline)))

    def near(face) -> bool:
        return all(min(v.co[k] for v in face.verts) < hi[k] and max(v.co[k] for v in face.verts) > lo[k]
                   for k in range(3))
    for co, no in planes:
        faces = [f for f in bm.faces if near(f)]
        geom = faces + unique(e for f in faces for e in f.edges) + unique(v for f in faces for v in f.verts)
        bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=co, plane_no=no)
    inside = [f for f in bm.faces if all(no.dot(f.calc_center_median() - co) > 0 for co, no in planes)]
    bmesh.ops.delete(bm, geom=inside, context='FACES')
    bm.transform(ob.matrix_world.inverted())
    bm.to_mesh(ob.data)
    bm.free()


def cut_pit(parts, pit: Pit, outline: Profile, parent) -> None:
    """Cut the pit out of the turning parts (one boolean each; the cutter stays out of the export). The cutter is
    parented to the turning part: left on the base, the pit stays behind when the turret is turned in the scene."""
    bm = bmesh.new()
    sides = [[bm.verts.new((x, AXIS_Y + y, z)) for y, z in outline] for x in (-pit.half_width, pit.half_width)]
    n = len(outline)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((sides[0][i], sides[0][j], sides[1][j], sides[1][i]))
    bm.faces.new(sides[0][::-1])
    bm.faces.new(sides[1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm)            # the cut faces take the cutter's UVs: without them the liner shows one texel
    me = bpy.data.meshes.new("Helper_PitCutter")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.get(LINER))
    helper = bpy.data.objects.new("Helper_PitCutter", me)
    bpy.data.scenes[SUBTYPE_ID].collection.objects.link(helper)
    helper.hide_render = True
    helper.display_type = 'WIRE'
    helper.parent = parent
    helper.matrix_parent_inverse = parent.matrix_world.inverted()
    for part in parts:
        mod = part.modifiers.new("BreechPit", 'BOOLEAN')
        mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', helper
        mod.material_mode = 'TRANSFER'
        # after the bevel, before the weighted normals
        part.modifiers.move(len(part.modifiers) - 1, min(1, len(part.modifiers) - 1))
