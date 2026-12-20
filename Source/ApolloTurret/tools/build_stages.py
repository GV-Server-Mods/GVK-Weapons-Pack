"""Build stages BS1 to BS3 for the Apollo's base scene (se-dev-blender, block-scenes.md "Designing the stages").

A stage model has no subparts, so every stage shows the whole turret at rest, and detail grows from strip frames to
solids. Each part's proxy is the convex hull of its finished parts (corners within 10 cm merged, coplanar faces
joined); the footplate and the barrel are cut into bands along the block first, so their hulls follow the outline.
Hull triangles within 20 degrees of flat are paired into quads and big faces cut into panels; a frame is each panel's
rim, its edges offset 7 cm inward, 2 cm deep. A panel too small for its rim stays a plate, and one with a corner
under 35 degrees stays open. Nothing floats: the turning plate, the trunnion posts and bar, the breech and a centre column
are solid from BS1. One Construction mesh per stage, flat shaded, box UVs offset from the origin.

`capture` reads the one-scene build (block space, turret at rest) before `function_test.split_turret` moves the
turret's parts into their own scenes; `build` fills the base scene's BS collections afterwards.
"""
import math
from itertools import pairwise
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector

PANEL_XY, PANEL_Z = 1.5, 1.2
INSET, DEPTH = 0.07, 0.02
MERGE = 0.15
SEGMENTS = 16           # round parts as 16-sided prisms
MIN_CORNER = math.radians(35.0)
JOIN = math.radians(20.0)  # hull triangles this close to flat pair into quads, so fewer panels are slivers
SIDE_X = 0.54           # the barrel channel's half width: the drum halves and the prong boxes lie beyond it
AZIMUTH, ELEVATION = "subpart_ApolloAzimuth", "subpart_ApolloElevation"


@dataclass(frozen=True)
class Spec:
    name: str
    prefixes: tuple[str, ...]
    side: int = 0           # +1 or -1: only the points beyond SIDE_X on that side of the block
    band: float = 0.0       # cut into bands this long along the block before the hulls
    slices: int = 0         # a round part: revolved about the turning axis in this many height bands
    merge: float = MERGE
    open_bottom: bool = False   # its frame leaves out the faces looking down (the footplate's underside)


SPECS = (
    Spec("plate", ("Base_Plate",), band=2.0, merge=0.35, open_bottom=True),
    Spec("gear", ("Base_BullGear",), slices=1),
    Spec("cone", ("Az_Cone",), slices=2),
    Spec("turning_plate", ("Az_TurningPlate",), slices=1),
    Spec("drum_left", ("Receiver_Core", "Receiver_Cowls", "Receiver_ArmorTrim"), side=1, merge=0.30),
    Spec("drum_right", ("Receiver_Core", "Receiver_Cowls", "Receiver_ArmorTrim"), side=-1, merge=0.30),
    Spec("prongs_left", ("Prongs_Hull", "Prongs_DrumsAndFins"), side=1),
    Spec("prongs_right", ("Prongs_Hull", "Prongs_DrumsAndFins"), side=-1),
    Spec("breech", ("Breech_",)),
    Spec("barrel", ("Barrel_ThreeBlades",), band=1.5),
    Spec("radome", ("Az_RadomeShell", "Az_RadomeFace", "Az_RadomeBackPlate"), merge=0.30),
    Spec("radome_arm", ("Az_RadomeArm", "Az_RadomeMountBase", "Az_RadomeConduit")),
    Spec("pod", ("Receiver_Sensor",)),
)
STAGES = {
    1: {"solid": ("gear", "turning_plate", "posts", "trunnion", "breech", "column", "radome_arm"),
        "frame": ("plate", "cone", "drum_left", "drum_right", "prongs_left", "prongs_right", "barrel",
                  "radome")},
    2: {"solid": ("plate", "gear", "cone", "turning_plate", "posts", "trunnion", "breech", "radome_arm"),
        "frame": ("drum_left", "drum_right", "prongs_left", "prongs_right", "barrel", "radome")},
    3: {"solid": ("plate", "gear", "cone", "turning_plate", "posts", "trunnion", "breech", "drum_left", "drum_right",
                  "barrel", "radome_arm", "pod"),
        "frame": ("prongs_left", "prongs_right", "radome")},
}


@dataclass
class Proxies:
    hulls: dict[str, list[bmesh.types.BMesh]] = field(default_factory=dict)
    open_bottom: set[str] = field(default_factory=set)
    revolved: set[str] = field(default_factory=set)
    banded: set[str] = field(default_factory=set)


def points_of(objects: list[bpy.types.Object], dg: bpy.types.Depsgraph) -> bmesh.types.BMesh:
    """Every object's evaluated surface in block space, as one bmesh."""
    out = bmesh.new()
    for ob in objects:
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        part = bmesh.new()
        part.from_mesh(me)
        ev.to_mesh_clear()
        bmesh.ops.transform(part, matrix=ob.matrix_world, verts=part.verts)
        verts = {v: out.verts.new(v.co) for v in part.verts}
        for f in part.faces:
            try:
                out.faces.new([verts[v] for v in f.verts])
            except ValueError:
                continue
        part.free()
    return out


def hull(points: list[Vector], merge: float = MERGE) -> bmesh.types.BMesh:
    """The convex hull of points, corners within merge merged (twice), coplanar faces joined."""
    for _ in range(3):
        bm = bmesh.new()
        verts = [bm.verts.new(p) for p in points]
        res = bmesh.ops.convex_hull(bm, input=verts)
        loose = list({g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
        bmesh.ops.delete(bm, geom=loose, context='VERTS')
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=merge)
        points = [v.co.copy() for v in bm.verts]
        bm.free()
    bm = bmesh.new()
    res = bmesh.ops.convex_hull(bm, input=[bm.verts.new(p) for p in points])
    loose = list({g for g in res["geom_interior"] + res["geom_unused"] if isinstance(g, bmesh.types.BMVert)})
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def revolved(points: list[Vector], axis: Vector, slices: int) -> bmesh.types.BMesh:
    """A SEGMENTS-sided prism about the vertical axis through axis, in slices height bands, each ring as wide as the
    widest point of the bands beside it, so it holds every point."""
    zs = [p.z for p in points]
    z0, z1 = min(zs), max(zs)
    bounds = [z0 + (z1 - z0) * i / slices for i in range(slices + 1)]
    widest = []
    for a, b in pairwise(bounds):
        widest.append(max(math.hypot(p.x - axis.x, p.y - axis.y) for p in points if a - 1e-4 <= p.z <= b + 1e-4))
    radii = [widest[0]] + [max(widest[i], widest[i + 1]) for i in range(slices - 1)] + [widest[-1]]
    reach = 1.0 / math.cos(math.pi / SEGMENTS)     # the flats, not the corners, touch the circle
    bm = bmesh.new()
    rings = []
    for z, r in zip(bounds, radii):
        rings.append([bm.verts.new((axis.x + r * reach * math.cos(math.pi * (2 * i + 1) / SEGMENTS),
                                    axis.y + r * reach * math.sin(math.pi * (2 * i + 1) / SEGMENTS), z))
                      for i in range(SEGMENTS)])
    for lo, hi in pairwise(rings):
        for i in range(SEGMENTS):
            j = (i + 1) % SEGMENTS
            bm.faces.new((lo[i], lo[j], hi[j], hi[i]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def banded_hulls(src: bmesh.types.BMesh, band: float, merge: float) -> list[bmesh.types.BMesh]:
    """src cut at every band boundary along y (so each band has points on its cuts), one hull per band."""
    ys = [v.co.y for v in src.verts]
    lo, hi = min(ys), max(ys)
    count = max(1, round((hi - lo) / band))
    cuts = [lo + (hi - lo) * i / count for i in range(1, count)]
    for y in cuts:
        geom = src.verts[:] + src.edges[:] + src.faces[:]
        bmesh.ops.bisect_plane(src, geom=geom, plane_co=(0.0, y, 0.0), plane_no=(0.0, 1.0, 0.0))
    bounds = [lo] + cuts + [hi]
    out = []
    for a, b in pairwise(bounds):
        pts = [v.co.copy() for v in src.verts if a - 1e-4 <= v.co.y <= b + 1e-4]
        if len(pts) >= 4:
            out.append(hull(pts, merge))
    return out


def capture(scene: bpy.types.Scene) -> Proxies:
    """Each spec's hulls from the one-scene build, in block space, turret at rest."""
    dg = bpy.context.evaluated_depsgraph_get()
    meshes = [o for o in scene.objects if o.type == 'MESH' and not o.hide_render]
    axis = scene.objects[AZIMUTH].matrix_world.translation.copy()
    proxies = Proxies()
    for spec in SPECS:
        objects = [o for o in meshes if o.name.startswith(spec.prefixes)]
        if not objects:
            raise SystemExit("build stages: no parts for %s (%s)" % (spec.name, spec.prefixes))
        src = points_of(objects, dg)
        if spec.side:
            beyond = [v for v in src.verts if spec.side * v.co.x < SIDE_X]
            bmesh.ops.delete(src, geom=beyond, context='VERTS')
        if spec.slices:
            proxies.hulls[spec.name] = [revolved([v.co.copy() for v in src.verts], axis, spec.slices)]
            proxies.revolved.add(spec.name)
        elif spec.band:
            proxies.hulls[spec.name] = banded_hulls(src, spec.band, spec.merge)
            proxies.banded.add(spec.name)
        else:
            proxies.hulls[spec.name] = [hull([v.co.copy() for v in src.verts], spec.merge)]
        if spec.open_bottom:
            proxies.open_bottom.add(spec.name)
        src.free()
    add_supports(proxies, scene)
    return proxies


def cylinder(radius: float, depth: float, matrix: Matrix, segments: int = 16) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segments, radius1=radius, radius2=radius, depth=depth,
                          matrix=matrix)
    return bm


def box(lo: Vector, hi: Vector) -> bmesh.types.BMesh:
    bm = bmesh.new()
    size = hi - lo
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*size, 1.0)))
    return bm


def add_supports(proxies: Proxies, scene: bpy.types.Scene) -> None:
    """The load path the finished turret hides: a centre column from the bull gear up to the turning plate, a post
    under each trunnion from the turning plate, and the trunnion bar across the channel."""
    az = scene.objects[AZIMUTH].matrix_world.translation
    el = scene.objects[ELEVATION].matrix_world.translation
    plate_top = max(v.co.z for bm in proxies.hulls["turning_plate"] for v in bm.verts)
    plate_bottom = min(v.co.z for bm in proxies.hulls["turning_plate"] for v in bm.verts)
    gear_top = max(v.co.z for bm in proxies.hulls["gear"] for v in bm.verts)
    column_lo = gear_top - 0.10
    proxies.hulls["column"] = [cylinder(0.45, plate_bottom - column_lo,
                                        Matrix.Translation((az.x, az.y, (plate_bottom + column_lo) / 2)))]
    posts = []
    for side in (1, -1):
        x0, x1 = sorted((side * 0.45, side * 0.78))
        posts.append(box(Vector((x0, el.y - 0.33, plate_top)), Vector((x1, el.y + 0.33, el.z + 0.33))))
    proxies.hulls["posts"] = posts
    proxies.hulls["trunnion"] = [cylinder(0.18, 1.5, Matrix.Translation(el) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))]


def panelize(bm: bmesh.types.BMesh, along: bool = True) -> None:
    """Faces longer than a panel cut at every PANEL_XY (x, y) and PANEL_Z (z) step; along False leaves y to the
    part's bands."""
    for axis, step in ((0, PANEL_XY), (1, PANEL_XY), (2, PANEL_Z)):
        if axis == 1 and not along:
            continue
        co = [v.co[axis] for v in bm.verts]
        if max(co) - min(co) <= step * 1.2:
            continue
        normal = Vector((0.0, 0.0, 0.0))
        normal[axis] = 1.0
        k = math.ceil(min(co) / step)
        while k * step < max(co):
            point = Vector((0.0, 0.0, 0.0))
            point[axis] = k * step
            if min(co) + 0.15 < k * step < max(co) - 0.15:
                geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
                bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal)
            k += 1


def min_corner(f: bmesh.types.BMFace) -> float:
    return min(loop.calc_angle() for loop in f.loops)


def inset_points(pts: list[Vector], normal: Vector) -> list[Vector] | None:
    """The panel's corners moved INSET in from every edge, or None when the rim does not fit (the inner outline would
    cross an edge or turn over)."""
    n = len(pts)
    inner = []
    for i in range(n):
        e1 = (pts[i] - pts[i - 1]).normalized()
        e2 = (pts[(i + 1) % n] - pts[i]).normalized()
        in1, in2 = normal.cross(e1), normal.cross(e2)
        bisector = in1 + in2
        if bisector.length < 1e-6:
            return None
        bisector.normalize()
        inner.append(pts[i] + bisector * (INSET / max(bisector.dot(in1), 0.3)))
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        inward = normal.cross(b - a).normalized()
        if any((p - a).dot(inward) < INSET * 0.9 for p in inner):
            return None
    return inner


def add_face(bm: bmesh.types.BMesh, pts: list[Vector], facing: Vector) -> None:
    f = bm.faces.new([bm.verts.new(p) for p in pts])
    f.normal_update()
    if f.normal.dot(facing) < 0:
        f.normal_flip()


def add_plate(bm: bmesh.types.BMesh, pts: list[Vector], normal: Vector) -> None:
    add_face(bm, pts, normal)
    add_face(bm, [p - normal * DEPTH for p in pts], -normal)


def add_rim(bm: bmesh.types.BMesh, pts: list[Vector], inner: list[Vector], normal: Vector) -> None:
    """The rim's front and back strips and the wall round its opening."""
    centre = sum(inner, Vector()) / len(inner)
    back = -normal * DEPTH
    for i in range(len(pts)):
        j = (i + 1) % len(pts)
        add_face(bm, [pts[i], pts[j], inner[j], inner[i]], normal)
        add_face(bm, [pts[i] + back, pts[j] + back, inner[j] + back, inner[i] + back], -normal)
        mid = (inner[i] + inner[j]) / 2
        add_face(bm, [inner[i], inner[j], inner[j] + back, inner[i] + back], centre - mid)


def corners(f: bmesh.types.BMFace) -> list[Vector]:
    """f's corners, points within 5 mm of the one before dropped."""
    pts: list[Vector] = []
    for v in f.verts:
        if not pts or (v.co - pts[-1]).length > 0.005:
            pts.append(v.co.copy())
    if len(pts) > 1 and (pts[0] - pts[-1]).length <= 0.005:
        pts.pop()
    return pts


def frame(src: bmesh.types.BMesh, open_bottom: bool = False, cut: bool = True, along: bool = True) -> bmesh.types.BMesh:
    """A strip frame round each panel of src, DEPTH deep; a panel too small for its rim stays a plate, and one with a
    corner under 35 degrees stays open. A revolved part's sides are its panels already (cut False)."""
    bm = src.copy()
    if open_bottom:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.7], context='FACES_ONLY')
    if cut:
        bmesh.ops.join_triangles(bm, faces=bm.faces[:], angle_face_threshold=JOIN, angle_shape_threshold=math.pi)
        panelize(bm, along)
    bm.normal_update()
    out = bmesh.new()
    for f in bm.faces:
        pts = corners(f)
        if len(pts) < 3 or min_corner(f) < MIN_CORNER:
            continue
        inner = inset_points(pts, f.normal)
        if inner is None:
            add_plate(out, pts, f.normal)
        else:
            add_rim(out, pts, inner, f.normal)
    bm.free()
    return out


def box_uv(bm: bmesh.types.BMesh, scale: float = 0.40, origin: float = 0.37) -> None:
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                loop[uv].uv = (co.x * scale + origin, co.y * scale + origin)
            elif ax >= ay:
                loop[uv].uv = (co.y * scale + origin, co.z * scale + origin)
            else:
                loop[uv].uv = (co.x * scale + origin, co.z * scale + origin)


def tri_count(bm: bmesh.types.BMesh) -> int:
    return sum(len(f.verts) - 2 for f in bm.faces)


def append(dst: bmesh.types.BMesh, src: bmesh.types.BMesh) -> None:
    verts = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try:
            dst.faces.new([verts[v] for v in f.verts])
        except ValueError:
            continue


def stage_mesh(name: str, proxies: Proxies, stage: dict[str, tuple[str, ...]],
               material: bpy.types.Material) -> bpy.types.Mesh:
    bm = bmesh.new()
    counts: dict[str, int] = {}
    for key in stage["solid"]:
        for part in proxies.hulls[key]:
            append(bm, part)
            counts[key] = counts.get(key, 0) + tri_count(part)
    for key in stage["frame"]:
        for part in proxies.hulls[key]:
            framed = frame(part, key in proxies.open_bottom, key not in proxies.revolved, key not in proxies.banded)
            append(bm, framed)
            counts[key] = counts.get(key, 0) + tri_count(framed)
            framed.free()
    print("BUILD STAGE %s parts: %s" % (name, counts))
    bm.normal_update()
    box_uv(bm)
    for f in bm.faces:
        f.smooth = False
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    return me


def build(scene: bpy.types.Scene, proxies: Proxies, material: bpy.types.Material, seut_col) -> None:
    """BS1 to BS3 into scene's BS collections, one mesh each."""
    for index, stage in STAGES.items():
        col = seut_col(scene, 'bs', index)
        for ob in list(col.objects):
            bpy.data.objects.remove(ob)
        name = "%s_BS%d" % (scene.seut.subtypeId, index)
        ob = bpy.data.objects.new(name, stage_mesh(name, proxies, stage, material))
        col.objects.link(ob)
        print("BUILD STAGE %s: %d triangles" % (name, sum(len(p.vertices) - 2 for p in ob.data.polygons)))
