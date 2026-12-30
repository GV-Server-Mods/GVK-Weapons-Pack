"""Export with se-dev-blender's export_scenes.py, with the lines lying on the metal as on Keen's Structural Platform.

    blender -b <file>.blend --python flush_export.py -- [scene ...] --sbc none [--mod <mod folder>]

For the Thor, the Avenger and the 3x3x1 and 5x5x1 Heavy Turret Mounts; other scenes export as usual. The game stores
positions 6 m from a block's centre in 5.9 mm steps (2.9 mm at 3 m), and the exporter's decal snap lifts every decal to
the step above the metal, so none sinks. On flat sides that gap shows, and the lines looked like they floated (owner,
2026-12-29). Keen's sit on the metal's own step: the game draws a decal a little nearer the camera
(Shaders/Geometry/Passes/GBuffer/VertexStage.hlsli adds 0.0001 to its depth), so a flush one shows whole.

After the snap, these decals go to the lowest stored point near their built place that is not inside the metal, on it or
bridging a dip in it as Keen's do: on a base, all that face sideways; on the Thor's turning parts, the Atlas lines and
plates, not its rivets or raised welds. FLUSH lines give the counts, and a buried face stops the export as before.
"""
import os

import bpy
import numpy as np
from mathutils import Vector

SCRIPTS = os.path.expanduser(r"~\.agents\skills\se-dev-blender\scripts")
LEVEL = 0.1         # a normal's z under this faces sideways
FLAT = 0.98         # and over this, up or down
TOUCH = 0.0003      # metres: nearer the metal than this is on it, deeper than this is buried
PASSES = 8
LOW = 5             # how much more a point's height off the metal counts than its distance along it
SLOPE = 1.5         # the same on a turning part's slanted metal, where a low point can lie well to the side
SMALL = 0.2         # metres: on a turning part, a decal no longer than this (a rivet) stays: moved, it turns lumpy
BASES = ("GVK_ThorTurret", "GVK_AvengerTurret", "GVK_HeavyTurretMount_5x5x1", "GVK_HeavyTurretMount_3x3x1")
HEADS = ("GVK_ThorTurret_Az", "GVK_ThorTurret_El")
ON = 0.00003        # metres of float noise on a stored plane


def positions(me, M):
    return np.array([M @ v.co for v in me.vertices], np.float32).reshape(-1, 3)


def side_faces(faces, before, every):
    """The faces looking sideways, and the slanted ones that carry a line on over a bevel, by index; or every face."""
    at = {v: tuple(np.round(before[v] * 1e5).astype(np.int64)) for corners, _ in faces.values() for v in corners}
    chosen = {i for i, (_, n) in faces.items() if every or abs(n.z) < LEVEL}
    slanted = {i for i, (_, n) in faces.items() if LEVEL <= abs(n.z) < FLAT}
    while True:
        spots = {at[v] for i in chosen for v in faces[i][0]}
        more = {i for i in slanted - chosen if any(at[v] in spots for v in faces[i][0])}
        if not more:
            return {i: faces[i] for i in chosen}, at
        chosen |= more


def weight(n, part):
    if part in HEADS and max(abs(x) for x in n) < FLAT:
        return SLOPE
    return LOW if part in HEADS or abs(n.z) < LEVEL else 0


def long_pieces(faces, before):
    """The faces of decals longer than SMALL, taking faces that share a point as one decal."""
    group = {}

    def root(k):
        while group.setdefault(k, k) != k:
            k = group[k]
        return k

    keys = {i: [tuple(np.round(before[v] * 1e4).astype(int)) for v in corners] for i, (corners, _) in faces.items()}
    for spots in keys.values():
        for k in spots[1:]:
            group[root(k)] = root(spots[0])
    pieces = {}
    for i, spots in keys.items():
        pieces.setdefault(root(spots[0]), []).append(i)
    long = set()
    for members in pieces.values():
        points = before[[v for i in members for v in faces[i][0]]]
        if np.linalg.norm(np.ptp(points, axis=0)) > SMALL:
            long |= set(members)
    return {i: f for i, f in faces.items() if i in long}


def flush(ns, col, built):
    """Put the sideways decals of one collection on the metal; built: {object: positions before the snap}.

    Returns {object: triangles still buried}, or None for a part it leaves alone.
    """
    metal, _, decals = ns["surfaces"](col)
    part = col.name[col.name.index("(") + 1:-1]
    if part not in BASES + HEADS:
        return None
    count = bridging = 0
    buried = {}
    for o, kind in decals:
        me, M = o.data, o.matrix_world
        turn, back = M.inverted_safe().transposed().to_3x3(), M.inverted_safe()
        now, before = positions(me, M), built[o.name]
        shading = [tuple(c.vector) for c in me.corner_normals]
        faces = {p.index: (tuple(p.vertices), (turn @ p.normal).normalized()) for p in me.polygons if kind(p.material_index) in ns["DEC"]
                 and (part in BASES or me.materials[p.material_index].name.startswith("Atlas"))}
        if part in HEADS:
            faces = long_pieces(faces, before)
        side, at = side_faces(faces, before, part in HEADS)
        spots = {}
        for corners, n in side.values():
            middle = before[list(corners)].mean(0)
            for v in corners:
                spot = spots.setdefault(at[v], [set(), [], 0.0, 0])
                spot[0].add(v)
                spot[1].append((n, before[v] + (middle - before[v]) * 0.02))
                spot[3] = max(spot[3], weight(n, part))      # a tip curled over an edge stays nearest its built place
        todo = set(spots)
        for _ in range(PASSES):
            for key in todo:
                verts, looks, lift, low = spots[key]
                old = before[min(verts)]
                under = [h for h in (ns["base"](metal, p, n) for n, p in looks) if h is not None]
                points = ns["grid"](old, 3)
                clear = np.logical_and.reduce([(points - h) @ n >= lift - ON for h, n in under]) if under else np.ones(len(points), bool)
                if clear.any():
                    height = sum(np.abs((points[clear] - h) @ n) for h, n in under) / max(len(under), 1)
                    now[list(verts)] = points[clear][np.argmin(np.linalg.norm(points[clear] - old, axis=1) + low * height)]
            bad, bridges = set(), 0
            for i, (corners, n) in side.items():
                samples = [sum(w * now[v] for w, v in zip(b, corners)) for b in ns["BARY"]]
                gaps = [(s - h[0]) @ np.array(n) for s, h in ((s, ns["base"](metal, s, n)) for s in samples) if h is not None]
                bridges += bool(gaps) and max(gaps) > TOUCH
                if gaps and min(gaps) < -TOUCH:
                    bad.add(i)
            todo = {at[v] for i in bad for v in side[i][0]}
            if not bad:
                break
            for key in todo:
                spots[key][2] += ns["RAISE"]
        for key in spots:
            for v in spots[key][0]:
                me.vertices[v].co = back @ Vector(now[v])
        if side:
            me.normals_split_custom_set(shading)
            me.update()
        rest = [i for i, (corners, g) in ns["gaps"](metal, o, kind).items()
                if g is not None and g < ns["KEEP"] and me.loop_triangles[i].polygon_index not in side]
        buried[o.name] = len(bad) + len(rest) if side else len(rest)
        count, bridging = count + len(side), bridging + (bridges if side else 0)
    if count:
        print("FLUSH %s: %d decal faces laid on the metal, %d of them bridge a dip in it, %d buried" % (
            col.name, count, bridging, sum(buried.values())))
    return buried


def install(export_prep):
    ns = export_prep._snap_ns()
    snap = ns["snap"]

    def snap_then_flush(col, **kw):
        built = {o.name: positions(o.data, o.matrix_world) for o in col.all_objects if o.type == "MESH"}
        report = snap(col, **kw)
        buried = flush(ns, col, built)
        if buried is None:
            return report
        return {name: (was, max(buried[name] - design, 0), design) for name, (was, _, design) in report.items()}

    ns["snap"] = snap_then_flush


if __name__ == "__main__":
    path = os.path.join(SCRIPTS, "export_scenes.py")
    text = open(path, encoding="utf-8").read()
    hook = "import export_prep  # noqa: E402\n"
    assert text.count(hook) == 1, "export_scenes.py changed: find where it loads export_prep"
    space = {"__name__": "__main__", "__file__": path, "flush_install": install}
    exec(compile(text.replace(hook, hook + "flush_install(export_prep)\n"), path, "exec"), space)
