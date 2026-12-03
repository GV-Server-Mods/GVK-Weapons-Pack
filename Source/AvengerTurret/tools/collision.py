"""Collision for the frozen Avenger (stage 10; an editor; HurricanePlatform/tools/collision.py's method).

Turret subparts get no physics, so every shape is in the main scene's `Collision - Main (GVK_AvengerTurret)`, each
object at the origin with its points in block space, with real UVs. The head turns, so its shapes are hull prisms
on the azimuth axis, the same at every azimuth:
- Collision_Base: box, the plinth cell (7.5 x 7.5 x 2.5 m)
- Collision_Turntable: 24-sided prism, the turntable coin (r 2.74), plinth top to the coin top
- Collision_Body: 24-sided hull, r 2.2 (the pods' outer faces) from the coin top to z 0.66, then in to r 1.3 at z 0.90
- Collision_Radome: 24-sided hull through the radome's profile, widened to r 1.3 from the plate (z 0.92) to z 2.10

The sight's line of sight sets the shapes [HARD, HANDOFF.md, "Line of sight from the sight"; WC AiTargeting.cs]:
WC casts its LOS rays from `scope_sight` (aiming never uses it), and a ray that starts in or crosses the turret's own
collision drops the target. The sight sits inside Collision_Radome, under the radome's overhang, so `scope_sight` is
on the sight 1.22 m ahead of its tilt axis (0.95 m past `muzzle_sight`): the shortest arm that stays 5 cm clear of
every shape at every pitch. A shorter arm swings into the radome as the sight pitches up (0.75 m from 67 degrees,
0.5 m from 39). Owner, 2026-12-02: in front of the sight, like a gun's scope past its muzzle. WC turns to a grid
target before its first LOS ray, so only a missile behind or beside the head waits until it leaves the head's shadow
or the turret turns, as on any turret. The scope stays inside the block's box, since WC pulls a scope outside it back
along its direction (EntityRun.cs). check() sweeps the scope over the sight's pitch at every azimuth. The forward rays
pass over Collision_Body, so the pods' tops (z 0.88) and the radome plate are left out. The barrels and gun scopes
reach past the block and get none.

    blender -b AvengerTurret.blend --python tools/collision.py

It builds the shapes, prints check(), and saves. Running it again replaces them.
"""
import math

import bmesh
import bpy
from mathutils import Matrix, Vector

P = "GVK_AvengerTurret"
DECK, COIN_TOP = -1.25, -1.07
SIDES = 24
SIGHT_AXIS = Vector((0.0, -0.90, 1.69))     # sight tilt axis, block space; the sight looks along -Y at azimuth 0
SCOPE_ARM = 1.22                            # scope_sight ahead of the tilt axis, on the sight (owner, 2026-12-02)
EL_PIVOT = Vector((0.0, 0.0, 0.30))         # pods' elevation axis
GUN_SCOPES = (Vector((1.75, -4.08, 0.205)), Vector((-1.75, -4.08, 0.205)), Vector((0.0, -4.08, 0.205)))
EL_RANGE = (-15, 80)
# Outer profile of Az_RadomeShell in block space (r, z), read from AvengerTurret_before_freeze.blend, 2026-12-01.
# Every second level is enough for a hull that stays inside it.
DOME = ((1.16, 2.528), (1.072, 2.77), (0.82, 2.975), (0.444, 3.112), (0.226, 3.148))


def ring(r, z, n=SIDES):
    return [Vector((r * math.cos(2 * math.pi * (i + 0.5) / n), r * math.sin(2 * math.pi * (i + 0.5) / n), z))
            for i in range(n)]


def hull(rings):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for r, z in rings for p in ring(r, z)]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def box(lo, hi):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((lo + hi) / 2) @ Matrix.Diagonal((*(hi - lo), 1)))
    return bm


def shapes():
    return [
        ("Collision_Base", box(Vector((-3.75, -3.75, -3.75)), Vector((3.75, 3.75, DECK))), "BOX"),
        ("Collision_Turntable", hull([(2.74, DECK), (2.74, COIN_TOP)]), "CONVEX_HULL"),
        ("Collision_Body", hull([(2.2, COIN_TOP), (2.2, 0.66), (1.3, 0.90)]), "CONVEX_HULL"),
        ("Collision_Radome", hull([(1.3, 0.92), (1.3, 2.10)] + list(DOME)), "CONVEX_HULL"),
    ]


def box_uv(bm, per_m=0.4, origin=0.37):
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    bm.normal_update()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co[a] * per_m + origin, lp.vert.co[b] * per_m + origin)


def walk(lc):
    yield lc
    for c in lc.children:
        yield from walk(c)


def collection(sc):
    return next(c for c in sc.collection.children_recursive if c.name.startswith("Collision - Main"))


def build():
    sc = bpy.data.scenes[P]
    col = collection(sc)
    made = []
    for name, bm, shape in shapes():
        box_uv(bm)
        me = bpy.data.meshes.new(name + "_new")
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.get(name)
        if o is None:
            o = bpy.data.objects.new(name, me)
            col.objects.link(o)
        else:
            old = o.data
            o.data = me
            if old.users == 0:
                bpy.data.meshes.remove(old)
        me.name = name
        o.matrix_world = Matrix()
        made.append((o, shape))
    vl = sc.view_layers[0]
    lc = next(lc for lc in list(walk(vl.layer_collection)) if lc.collection is col)
    lc.hide_viewport = False
    try:
        for o, shape in made:
            if o.rigid_body is None:
                with bpy.context.temp_override(scene=sc, view_layer=vl, object=o, active_object=o,
                                               selected_objects=[o], selected_editable_objects=[o]):
                    bpy.ops.rigidbody.object_add(type="ACTIVE")
            o.rigid_body.collision_shape = shape
    finally:
        lc.hide_viewport = True     # hidden: it sits on Main in the viewport
    return [(o.name, o.rigid_body.collision_shape, len(o.data.polygons)) for o, _ in made]


def planes(o):
    me = o.data
    return [(me.vertices[f.vertices[0]].co.copy(), f.normal.copy()) for f in me.polygons]


def inside(p, pl, eps=1e-6):
    return all((p - c).dot(n) <= eps for c, n in pl)


def ray_hits(p, d, pl, t_max):
    """True if the ray p + t d, 0 < t < t_max, enters the convex shape (Cyrus-Beck clip)."""
    t0, t1 = 0.0, t_max
    for c, n in pl:
        den, num = n.dot(d), n.dot(c - p)
        if abs(den) < 1e-12:
            if num < 0:
                return False
            continue
        t = num / den
        if den < 0:
            t0 = max(t0, t)
        else:
            t1 = min(t1, t)
        if t0 >= t1:
            return False
    return True


def sight_dir(az, el):
    """The sight's forward in block space at a turret azimuth and sight pitch (degrees)."""
    e = math.radians(el)
    return Matrix.Rotation(math.radians(az), 3, "Z") @ Vector((0.0, -math.cos(e), math.sin(e)))


def scope_at(az, el):
    return Matrix.Rotation(math.radians(az), 3, "Z") @ SIGHT_AXIS + sight_dir(az, el) * SCOPE_ARM


def check(step=5):
    """Sight LOS: scope_sight over the sight's pitch at every azimuth, inside a shape or not, its clearance (a lower
    bound) and whether it is in the block's box; the ray along the sight's forward, out 12 m, against every shape.
    shadow_pct: rays from the scope at level pitch toward every direction at -15..80 degrees that hit a shape (a missile
    there waits until it leaves the shadow or the turret turns). Gun scopes: inside a shape over the pods' elevation
    range at every azimuth. Bounds against the block's box; UVs."""
    sc = bpy.data.scenes[P]
    objs = list(collection(sc).objects)
    pls = {o.name: planes(o) for o in objs}
    half = Vector((sc.seut.bBox_X, sc.seut.bBox_Y, sc.seut.bBox_Z)) * 1.25
    hits, held, clear, in_box = {}, [], 99.0, True
    for az in range(0, 360, step):
        for el in range(EL_RANGE[0], EL_RANGE[1] + 1):
            p, d = scope_at(az, el), sight_dir(az, el)
            held += [(az, el, n) for n, pl in pls.items() if inside(p, pl)]
            clear = min(clear, min(max((p - c).dot(n) for c, n in pl) for pl in pls.values()))
            in_box = in_box and all(abs(p[i]) < half[i] for i in range(3))
            for n, pl in pls.items():
                if ray_hits(p, d, pl, 12.0):
                    hits.setdefault(n, []).append((az, el))
    p0, shadow, rays = scope_at(0, 0), 0, 0
    for rz in range(0, 360, step):
        for re in range(EL_RANGE[0], EL_RANGE[1] + 1, step):
            e, a = math.radians(re), math.radians(rz)
            d = Vector((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)))
            rays += 1
            shadow += any(ray_hits(p0, d, pl, 12.0) for pl in pls.values())
    gun_in = []
    for s in GUN_SCOPES:
        v = s - EL_PIVOT
        for el in range(EL_RANGE[0], EL_RANGE[1] + 1):
            pe = EL_PIVOT + Matrix.Rotation(-math.radians(el), 3, "X") @ v     # positive elevation raises the front
            for az in range(0, 360, 5):
                p = Matrix.Rotation(math.radians(az), 3, "Z") @ pe
                gun_in += [(el, az, n) for n, pl in pls.items() if inside(p, pl)]
    out_of_box = [o.name for o in objs if any(abs(v.co[i]) > half[i] + 1e-6 for v in o.data.vertices for i in range(3))]
    uv_ok = all(o.data.uv_layers and not all(abs(d.uv.x) < 1e-6 and abs(d.uv.y) < 1e-6 for d in o.data.uv_layers[0].data)
                for o in objs)
    return dict(sight_hits={n: (len(h), h[:3]) for n, h in hits.items()}, scope_inside_a_shape=held[:5],
                scope_clearance_m=round(clear, 3), scope_in_box=in_box, shadow_pct=round(100.0 * shadow / rays, 1),
                gun_scopes_inside=gun_in[:5], out_of_box=out_of_box, uvs=uv_ok, objects=len(objs),
                at_origin=all(o.matrix_world == Matrix() for o in objs),
                faces={o.name: len(o.data.polygons) for o in objs})


if __name__ == "__main__":
    print("COLLISION", build())
    print("CHECK", check())
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
