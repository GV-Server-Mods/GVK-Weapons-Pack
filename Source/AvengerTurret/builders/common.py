"""Shared dimensions, material helpers, and clean bmesh primitives for Avenger PD Turret (v3 Clean Unified Design)."""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

MATERIALS_BLEND = r"C:\SE_Assets\Materials\Materials.blend"
AVENGER_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))     # Source/AvengerTurret
REPO_DIR = os.path.dirname(os.path.dirname(AVENGER_DIR))
SENTINEL_BLEND = os.path.join(REPO_DIR, "Source", "SentinelTurret", "SentinelTurret.blend")
BLEND_PATH = os.path.join(AVENGER_DIR, "AvengerTurret.blend")
FREEZE_PATH = os.path.join(AVENGER_DIR, "AvengerTurret_before_freeze.blend")

# Block bounding box: 3x3x3 large grid (7.50 m cube, x,y,z in [-3.75, +3.75])
# Heights h measured from bottom mount face (z = -3.75 -> h = 0.00).
# Baseline reference (old AvengerTurretTest): h_pivot = 4.08 m, h_total = 6.96 m.
Z_BOTTOM = -3.75


def z_from_h(h):
    return Z_BOTTOM + h


def get_dims():
    """Avenger PD turret dimensions (metres; h = height above the block bottom, z = model space).

    Pivot height 4.05 m (old Avenger 4.08 m); radome top 6.91 m (old Avenger 6.96 m, must not exceed).
    """
    h_plinth_top = 2.50                 # z = -1.250
    h_az_base = 2.465                   # z = -1.285 (seated in 35 mm circular ring trench)
    h_coin_top = 2.68                   # z = -1.070 (squared-up crisp Sentinel coin wall)
    h_turntable_top = 2.78              # z = -0.970 (machined square-octagonal deck subframe top)
    h_pivot = 4.05                      # z = +0.300 (matches old Avenger 4.08 m; drum & guns centered here!)
    h_plate_bot = 4.67                  # z = +0.920
    h_plate_top = 4.91                  # z = +1.160 (exact 0.240 m Sentinel plate thickness!)
    h_radome_seam = 6.26                # z = +2.510
    h_radome_top = 6.91                 # z = +3.160 (widened X/Y only; same height <= 6.96 m!)
    gun_x = 1.75                        # side gun axis, |x| (owner, 2026-11-28: in from 1.77; 1.72 hits the plate edge at high pitch)
    recess = 0.20                       # barrel assembly sits this far back inside the mantlet cone (owner, 2026-11-28)

    return {
        "h_plinth_top": h_plinth_top,
        "h_az_base": h_az_base,
        "h_coin_top": h_coin_top,
        "h_turntable_top": h_turntable_top,
        "h_pivot": h_pivot,
        "h_plate_bot": h_plate_bot,
        "h_plate_top": h_plate_top,
        "h_radome_seam": h_radome_seam,
        "h_radome_top": h_radome_top,
        # Z coordinates
        "z_plinth_top": z_from_h(h_plinth_top),
        "z_az_base": z_from_h(h_az_base),
        "z_coin_top": z_from_h(h_coin_top),
        "z_turntable_top": z_from_h(h_turntable_top),
        "z_pivot": z_from_h(h_pivot),
        # Barrel axis, mantlet and well 6 cm above the trunnion axis, so the well's rim is 3.5 cm at the top as at the
        # sides (owner, 2026-11-29: "close the gap at the top of the gun pod"); the bottom barrel fires.
        "gun_z": z_from_h(h_pivot) + 0.06,
        "z_plate_bot": z_from_h(h_plate_bot),
        "z_plate_top": z_from_h(h_plate_top),
        "z_radome_seam": z_from_h(h_radome_seam),
        "z_radome_top": z_from_h(h_radome_top),
        # Plan / radial dimensions
        "plinth_half": 3.75,
        "trench_r_out": 2.82,            # owner, 2026-11-29: deck 12 cm smaller (was 2.94); plinth_trench.py vertex radius
        "turntable_r_out": 2.74,        # 5.48 m squared-up azimuth coin (was 2.86)
        "turntable_r_inner": 2.56,      # inner clamp-ring edge (was 2.62; drive bases reach r 2.52)
        # Azimuth body (build_azimuth_body.py)
        "z_deck": z_from_h(h_coin_top) + 0.014,   # top of Az_CoinDeckFloor
        "frame_x_in": 1.00,             # X side frame plate, inner / outer face (owner, 2026-11-28: out by its thickness)
        "frame_x_out": 1.18,
        "x_foot_y": 1.25,               # X leg centreline at the deck
        "x_member_w": 0.22,             # X leg width
        "x_hub_r": 0.44,                # plate arcs round the hub, inside the bearing housing
        "x_post_y": (0.62, 0.80),       # vertical post either side of the hub: inner, outer |y| (inside the plate chamfer)
        "x_post_rail": 0.08,            # top chord under the radome plate, over the post windows and the hub
        "x_sill_h": 0.14,               # sill between the feet
        "x_base_w": 0.07,               # bolted base flange: overhang either side of the frame, thickness
        "x_base_t": 0.03,
        "x_top_t": 0.03,                # bolted foot plate along the top of each frame, under the radome plate
        "knee_h": (0.83, 0.93),         # knee tie in each frame, depth below the trunnion axis
        # Front and rear cross ties and their outrigger tops, depth below the axis: one height and angle at both
        # ends, on the X frames' vertical posts (|y| 0.71, owner markup, 2026-11-29), over the ammo drums.
        "tie_h": (0.35, 0.45),
        "hub_boss": (0.91, 1.225, 0.38),    # bearing boss through the frame: x in, x out, radius
        "brg_housing": (0.97, 1.21, 0.465),  # housing ring the frame carries round the boss: x in, x out, radius
        "brace_foot_x": 1.52,           # angled outrigger braces: foot on the deck, |x| (owner, 2026-11-29: out 12 cm,
                                        # so the pads stand 12 cm off the frame base flanges; was 1.40, touching)
        "race_r": (0.19, 0.33),         # bearing race at the boss's outer end: bore, outer radius
        "bearing_x_in": 0.98,           # axle sleeves end here, inside the boss
        "motor": (0.36, 0.44, 0.40),    # TEFC-style motor on the shaft: frame core radius, fin envelope half-size, frame half length
        "motor_rail_x": 0.26,           # motor feet and the I-beam rails under the plate they bolt to: |x|
        # Twin ammo drums under the motor, axes along y: radius, front y, rear y, axis z. Moved 0.306 m back
        # (one band spacing; was -0.50..0.60) to make room for the front equipment box (owner, 2026-11-29); the
        # chute hoods and the Y splitter stay at y 0, now over each drum's front band.
        "ammo_drum": (0.38, -0.194, 0.906, -0.626),
        "ammo_drum_x": 0.57,            # drum axes |x|: 5 cm inboard of the X frames
        "drum_saddle_y": (-0.064, 0.776),  # saddle cradles under each drum, outboard of its outer bands
        # Angles round the trunnion axis are degrees from +y (rear) toward +z; -90 is straight down.
        "chute_outlet": (0.50, 0.61, 0.80, -0.155, 0.135),  # outlet hood on each drum top: |x| of base start, top start, face; top z; half depth
        "chute_exit_z": -0.21,          # chute centre where it leaves the hood's face, level
        "chute_dip": (1.07, -0.265),    # bottom of the dip under the bearing housing, level: |x|, z
        "chute_handles": (0.09, 0.09, 0.12, 0.12),  # Bezier handles: hood, into the dip, out of it, slot
        "chute_in": 0.14,               # how far it runs past the pod's inner face into the slot (hidden in the pod)
        # Feed slot on each pod's inner face (AvengerElevL/R). The chute stays at -90; in pod axes it
        # sits at -90 + pitch, so the slot spans pitch -15..+80 plus the chute's half width and the caps.
        "feed_slot_r": 0.515,           # slot centre radius (owner, 2026-11-28: out past the 0.465 m bearing housing; 2026-11-29: 1.5 cm up)
        "feed_slot_w": 0.11,            # black slot decal width (its dark floor is about 0.08)
        "feed_slot_arc": (-128.0, 13.0),
        "feed_plate_r": (0.445, 0.615), # raised arc plate that carries the slot; hangs below the pod under the axis
        "feed_plate_proud": 0.02,
        "body_max_x": 1.255,            # outermost fixed part near the trunnion axis (bearing race; clearance check)
        # Widened octagonal radome plate (2.60 x 2.60 x 0.24 m — exact Sentinel 24 cm thickness!)
        "plate_half_x": 1.30,
        "plate_half_y": 1.30,
        "plate_chamfer": 0.35,          # Sentinel's corner (0.311 of 1.15 m half width), scaled (owner, 2026-11-29; was 0.56)
        # Widened Sentinel-style straight vertical-wall radome (D=2.32 m main, 2.37 m lower skirt)
        "radome_r": 1.16,
        "radome_skirt_r": 1.185,
        # Beefed-up octagonal gun pods balancing Sentinel's thicker barrels & widened plate
        "gun_x": gun_x,
        "pod_inner_x": gun_x - 0.43,    # 0.86 m wide octagonal gun housing
        "pod_outer_x": gun_x + 0.43,
        "pod_y_front": -0.58,
        "pod_y_back": 0.62,             # 1.20 m deep armored housing
        "pod_half_z": 0.49,             # 0.98 m tall armored housing
        "pod_rim_chamfer": 0.025,       # one flat 45 deg chamfer round both ends of the body (owner, 2026-11-29)
        "pod_edge_chamfer": 0.015,      # flats on the body's eight long edges, cut this far back along each face
        # Sentinel mantlet + 1:1-diameter Sentinel 6-barrel cluster
        "mantlet_r": 0.413,             # old Sentinel mantlet (blockout only)
        "mantlet_cone": (0.36, 0.31, -1.04),   # cone mantlet: radius at the back (well floor), at the front, front y
        "mantlet_well": (0.395, 0.12),  # recess in the pod front the cone sits in: radius, depth
        "mantlet_bore": 0.28,           # bore in the cone face the rotor and barrel mounts sit in (rotor r 0.272)
        "mantlet_pivot_y": -0.58 + 0.12,  # toe-in axis: the pod's up axis through the well floor centre
        "mantlet_toe_deg": 10.0,        # toe-in limit; at 15 deg the barrels hit the radome at 80 deg pitch
        "shroud_r": 0.305,
        "barrel_recess": recess,
        "barrel_rotor_face": -1.10 + recess,  # front face of the gatling rotor (the bore floor sits just behind it)
        "barrel_y_start": -0.60 + recess,
        "barrel_y_mid_clamp": -2.25 + recess,
        "barrel_y_muzzle": -4.12 + recess,
        "barrel_pitch_r": 0.155,
        "barrel_tube_r": 0.050,
        "clamp_r": 0.250,
    }


def ensure_materials(names):
    missing = [n for n in names if n not in bpy.data.materials]
    if missing and os.path.exists(MATERIALS_BLEND):
        with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (src, dst):
            avail = set(src.materials)
            dst.materials = [n for n in missing if n in avail]
    return {n: bpy.data.materials.get(n) for n in names}


def seut_col(sc, col_type, index=0, ref=None):
    for c in bpy.data.collections:
        if (
            c.seut.scene is sc
            and c.seut.col_type == col_type
            and c.seut.type_index == index
            and (ref is None or c.seut.ref_col == ref)
        ):
            return c
    return None


def clear_collection_objects(col, prefix=None):
    objs = list(col.objects)
    for o in objs:
        if prefix and not o.name.startswith(prefix):
            continue
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def sort_bm_faces(bm):
    def fkey(f):
        c = f.calc_center_median()
        return (round(c.x, 4), round(c.y, 4), round(c.z, 4))
    rank = {f: i for i, f in enumerate(sorted(bm.faces, key=fkey))}
    bm.faces.sort(key=lambda f: rank[f])


def apply_box_uv(bm, scale=0.45):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale + 0.13, co.y * scale + 0.13
            elif ax >= ay and ax >= az:
                u, v = co.y * scale + 0.13, co.z * scale + 0.13
            else:
                u, v = co.x * scale + 0.13, co.z * scale + 0.13
            loop[uv_layer].uv = (u, v)


def apply_emissive_uv(bm):
    """Map Emissive faces to the bright plain patch of Emissive (u 0.40..0.50, v 0.26..0.32)."""
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        for i, loop in enumerate(f.loops):
            u = 0.42 if (i % 4 in (0, 3)) else 0.48
            v = 0.27 if (i % 4 in (0, 1)) else 0.31
            loop[uv_layer].uv = (u, v)


def apply_cylindrical_uv(bm, radius, z_ref, scale=0.42):
    """Seamless cylindrical UV mapping around Z (seam at +Y back so armor skins wrap cleanly across front/sides)."""
    uv_layer = bm.loops.layers.uv.verify()
    circ = 2.0 * math.pi * radius
    for f in bm.faces:
        n = f.normal
        if abs(n.z) > 0.85:
            for loop in f.loops:
                co = loop.vert.co
                loop[uv_layer].uv = (co.x * scale + 0.13, co.y * scale + 0.13)
        else:
            angs = [math.atan2(l.vert.co.x, -l.vert.co.y) for l in f.loops]
            if max(angs) - min(angs) > math.pi:
                angs = [a + 2.0 * math.pi if a < 0 else a for a in angs]
            for loop, a in zip(f.loops, angs):
                u = (a / (2.0 * math.pi)) * circ * scale + 0.5
                v = (loop.vert.co.z - z_ref) * scale + 0.1
                loop[uv_layer].uv = (u, v)


def contact_weights(bm, contact, angle_deg=50.0):
    """Bevel weights for finalize_obj(weighted=True): 1 on hard edges (faces more than angle_deg apart), 0 on
    every edge of a contact face, where the part sits on or in another one, so the joint closes with no bevel
    groove under it (owner, 2026-11-29: gussets). contact(face) -> bool."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bw = bm.edges.layers.float.get("bevel_weight_edge") or bm.edges.layers.float.new("bevel_weight_edge")
    lim = math.radians(angle_deg)
    for e in bm.edges:
        e[bw] = 1.0 if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > lim else 0.0
    n = 0
    for f in bm.faces:
        if contact(f):
            n += 1
            for e in f.edges:
                e[bw] = 0.0
    return n


def finalize_obj(
    bm, name, col, mat_name, part_tag,
    bevel_width=0.0, uv_scale=0.45, smooth_angle_deg=30.0,
    scratched_mat=None, custom_uv_fn=None, flat_chamfers=False, weighted=False
):
    # flat_chamfers: painted bevels on the hard edges only, so 45 deg chamfers cut into the mesh stay single
    # flat faces. Worn (scratched) edges are kept for the frame, braces and coin rim (owner, 2026-11-29).
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sort_bm_faces(bm)
    if custom_uv_fn:
        custom_uv_fn(bm)
    else:
        apply_box_uv(bm, scale=uv_scale)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()

    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob["part"] = part_tag

    mat = bpy.data.materials.get(mat_name)
    if mat:
        me.materials.append(mat)
    if scratched_mat and bevel_width > 0.0:
        smat = bpy.data.materials.get(scratched_mat)
        if smat:
            me.materials.append(smat)

    if bevel_width > 0.0:
        bev = ob.modifiers.new("Bevel", 'BEVEL')
        bev.width = bevel_width
        bev.segments = 1
        bev.limit_method = 'ANGLE'
        bev.angle_limit = math.radians(50.0 if flat_chamfers else 32.0)
        if weighted:
            bev.limit_method = 'WEIGHT'
        bev.harden_normals = False
        if scratched_mat and len(me.materials) >= 2:
            bev.material = 1

    sc = col.seut.scene if getattr(col, 'seut', None) and col.seut.scene else bpy.context.scene
    vl = sc.view_layers[0]
    vl.objects.active = ob
    for o in list(vl.objects):
        o.select_set(False)
    ob.select_set(True)
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    ov = {"scene": sc, "view_layer": vl, "active_object": ob, "selected_objects": [ob]}
    if win:
        ov["window"] = win
    with bpy.context.temp_override(**ov):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle_deg))
    wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    ob.select_set(False)
    return ob


def add_box(bm, sx, sy, sz, center=(0, 0, 0), rot=(0, 0, 0)):
    m = (
        Matrix.Translation(center)
        @ Matrix.Rotation(rot[2], 4, 'Z')
        @ Matrix.Rotation(rot[1], 4, 'Y')
        @ Matrix.Rotation(rot[0], 4, 'X')
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_strut(bm, p0, p1, width, height, up_hint=(0, 0, 1)):
    """Connect two 3D node points (p0 -> p1) with an exact endpoint-aligned rectangular steel beam."""
    v0 = Vector(p0)
    v1 = Vector(p1)
    d = v1 - v0
    length = d.length
    if length < 1e-5:
        return
    z_ax = d / length
    uh = Vector(up_hint)
    if abs(z_ax.dot(uh)) > 0.98:
        uh = Vector((1, 0, 0))
    x_ax = uh.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rot = Matrix((
        (x_ax.x, y_ax.x, z_ax.x, 0.0),
        (x_ax.y, y_ax.y, z_ax.y, 0.0),
        (x_ax.z, y_ax.z, z_ax.z, 0.0),
        (0.0,    0.0,    0.0,    1.0),
    ))
    ctr = 0.5 * (v0 + v1)
    m = Matrix.Translation(ctr) @ rot @ Matrix.Diagonal((width, height, length, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_extruded_poly_x(bm, x_center, thickness, outer_yz):
    """Extrude a clean planar polygon in YZ along X by `thickness`."""
    hx = 0.5 * thickness
    v0 = [bm.verts.new((x_center - hx, y, z)) for (y, z) in outer_yz]
    v1 = [bm.verts.new((x_center + hx, y, z)) for (y, z) in outer_yz]
    n = len(outer_yz)
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))


def add_extruded_ring_x(bm, x_center, thickness, outer_yz, inner_yz):
    """Build ONE single continuous manifold wall in YZ with a clean rectangular/trapezoidal portal
    cutout (ZERO overlapping/colliding separate bars!). outer_yz and inner_yz must have matching
    vertex count N in CCW order."""
    assert len(outer_yz) == len(inner_yz)
    n = len(outer_yz)
    hx = 0.5 * thickness
    o0 = [bm.verts.new((x_center - hx, y, z)) for (y, z) in outer_yz]
    o1 = [bm.verts.new((x_center + hx, y, z)) for (y, z) in outer_yz]
    i0 = [bm.verts.new((x_center - hx, y, z)) for (y, z) in inner_yz]
    i1 = [bm.verts.new((x_center + hx, y, z)) for (y, z) in inner_yz]
    for k in range(n):
        kn = (k + 1) % n
        # -X side face ring
        bm.faces.new((o0[k], i0[k], i0[kn], o0[kn]))
        # +X side face ring
        bm.faces.new((o1[k], o1[kn], i1[kn], i1[k]))
        # Outer rim wall
        bm.faces.new((o0[k], o0[kn], o1[kn], o1[k]))
        # Inner cutout wall
        bm.faces.new((i0[k], i1[k], i1[kn], i0[kn]))


def oct_xy_pts(hx, hy, chamfer, cx=0.0, cy=0.0):
    c = min(chamfer, hx - 0.01, hy - 0.01)
    return [
        (cx - hx + c, cy - hy),
        (cx + hx - c, cy - hy),
        (cx + hx,     cy - hy + c),
        (cx + hx,     cy + hy - c),
        (cx + hx - c, cy + hy),
        (cx - hx + c, cy + hy),
        (cx - hx,     cy + hy - c),
        (cx - hx,     cy - hy + c),
    ]


def chamfered_oct(x0, x1, z0, z1, ch, e):
    """oct_xy_pts over [x0, x1] x [z0, z1] with each of its eight corners cut e back along both edges: 16 points,
    anticlockwise. Point 2k + 1 to 2k + 2 is the octagon's edge k (0 the bottom); 2k to 2k + 1 cuts corner k."""
    o = oct_xy_pts(0.5 * (x1 - x0), 0.5 * (z1 - z0), ch, 0.5 * (x0 + x1), 0.5 * (z0 + z1))
    out = []
    for k, (cx, cz) in enumerate(o):
        for nx, nz in (o[k - 1], o[(k + 1) % 8]):
            L = math.hypot(nx - cx, nz - cz)
            out.append((cx + e * (nx - cx) / L, cz + e * (nz - cz) / L))
    return out


def inset_poly(pts, d):
    """A convex anticlockwise polygon with every edge moved d inward."""
    lines = []
    for (ax, az), (bx, bz) in zip(pts, pts[1:] + pts[:1]):
        L = math.hypot(bx - ax, bz - az)
        nx, nz = -(bz - az) / L, (bx - ax) / L                  # inward normal
        lines.append(((ax + d * nx, az + d * nz), ((bx - ax) / L, (bz - az) / L)))
    out = []
    for (p, u), (q, v) in zip(lines[-1:] + lines[:-1], lines):  # corner k between edge k - 1 and edge k
        den = u[0] * v[1] - u[1] * v[0]
        t = ((q[0] - p[0]) * v[1] - (q[1] - p[1]) * v[0]) / den
        out.append((p[0] + t * u[0], p[1] + t * u[1]))
    return out


def add_chamfered_prism_z(bm, hx, hy, chamfer, z0, z1, cx=0.0, cy=0.0):
    pts = oct_xy_pts(hx, hy, chamfer, cx, cy)
    v_bot = [bm.verts.new((x, y, z0)) for x, y in pts]
    v_top = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))


def add_lofted_oct_z(bm, sections):
    rings = []
    for sec in sections:
        hx, hy, ch, z = sec[0], sec[1], sec[2], sec[3]
        cx = sec[4] if len(sec) > 4 else 0.0
        cy = sec[5] if len(sec) > 5 else 0.0
        pts = oct_xy_pts(hx, hy, ch, cx, cy)
        rings.append([bm.verts.new((x, y, z)) for x, y in pts])
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    for r_idx in range(len(rings) - 1):
        r0, r1 = rings[r_idx], rings[r_idx + 1]
        for i in range(8):
            j = (i + 1) % 8
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))


def add_poly_loft_z(bm, sections):
    """Closed loft up z through (pts, z) sections, every pts the same count of (x, y) points, anticlockwise."""
    rings = [[bm.verts.new((x, y, z)) for x, y in pts] for pts, z in sections]
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    n = len(rings[0])
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))


def add_frustum_z(bm, r0, r1, z0, z1, segs=32, cx=0.0, cy=0.0, phase=0.0):
    v_bot = []
    v_top = []
    for i in range(segs):
        a = phase + 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        v_bot.append(bm.verts.new((cx + r0 * ca, cy + r0 * sa, z0)))
        v_top.append(bm.verts.new((cx + r1 * ca, cy + r1 * sa, z1)))
    bm.faces.new(list(reversed(v_bot)))
    bm.faces.new(v_top)
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((v_bot[i], v_bot[j], v_top[j], v_top[i]))


def lathe_pt(center, axis, r, t, a):
    """A point on a solid of revolution: radius r at angle a round the axis through center, t along it. Ring
    vertices of add_lathe and the ring seam decals that go on it share these angles."""
    cx, cy, cz = center
    c, s = r * math.cos(a), r * math.sin(a)
    return {'X': (cx + t, cy + c, cz + s), 'Y': (cx + c, cy + t, cz + s), 'Z': (cx + c, cy + s, cz + t)}[axis]


def round_segs(r):
    """Segments round a part of radius r, by se-dev-blender's triangle budget (2026-12-01 trim): 16 under 7.5 cm,
    24 under 15 cm, 32 under 25 cm, 40 up to 0.5 m, 48 above."""
    return 16 if r < 0.075 else 24 if r < 0.15 else 32 if r < 0.25 else 40 if r <= 0.5 else 48


def add_lathe(bm, prof, center=(0, 0, 0), axis='Z', segs=32):
    """One closed solid of revolution through prof, (radius, distance along the axis) from one end to the other,
    with ngon caps. A cap lathed with its cylinder leaves no groove between them (owner, 2026-11-29: decal seams in
    place of the mesh seams)."""
    rings = [[bm.verts.new(lathe_pt(center, axis, r, t, 2.0 * math.pi * i / segs)) for i in range(segs)] for r, t in prof]
    for ra, rb in zip(rings[:-1], rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((ra[i], ra[j], rb[j], rb[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def add_cyl_axis(bm, r0, r1, length, center=(0, 0, 0), axis='Y', segs=16, phase=0.0):
    if axis == 'Z':
        rot = Matrix.Rotation(phase, 4, 'Z')
    elif axis == 'Y':
        rot = Matrix.Rotation(math.radians(90.0), 4, 'X') @ Matrix.Rotation(phase, 4, 'Z')
    elif axis == 'X':
        rot = Matrix.Rotation(math.radians(90.0), 4, 'Y') @ Matrix.Rotation(phase, 4, 'Z')
    else:
        raise ValueError(axis)
    m = Matrix.Translation(center) @ rot
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False,
        segments=segs, radius1=r0, radius2=r1, depth=length, matrix=m,
    )
