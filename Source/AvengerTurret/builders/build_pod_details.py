"""Bolt-on detail on the octagonal gun pods (owner picked all nine pod ideas, 2026-11-29), on AvengerElevCenter.

Three ring seams (POD_SEAMS) split each pod into a 10 cm front band, two equal panels and a 10 cm rear band (owner,
2026-11-29: the old middle panel's decals doubled, from the owner's mockup). Each panel has a split X decal on the
outer face and dimple vents on both upper chamfers (build_decals). The rear panel has a spent-case ejection hood
under it, open downward, and two bolted lifting eyes on its top. The barrel drive fills the rear face: a ribbed
gearbox welded to a bolted flange and the drive motor above the pod axis. The gun axis sits 6 cm above the pod axis (common
gun_z); twin gas buffers fill the front face under the mantlet. Nothing goes on the inner face or the lower inner chamfer
(radome plate, trunnion collar, feed plate). Positions are written for the left pod (u = |x|) and mirrored.
build_decals lays the seams and the decals."""
import math
import bpy
import bmesh
import common as C

POD_SEAMS = (-0.48, 0.02, 0.52)                       # two 0.50 m panels, 10 cm bands at the ends
HOOD = dict(hu=0.12, y=(0.26, 0.34, 0.50), z=(-0.185, -0.262), mouth_u=0.085, mouth_y=(0.37, 0.475), ceil=-0.215)
EYE_U, EYE_Y = 0.09, 0.27                             # lifting eyes: off the pod centre line, along y
EYE_R, EYE_HOLE, EYE_T, EYE_C = 0.036, 0.018, 0.018, 0.052   # outer radius, hole, plate thickness, hole height
EYE_BASE = (0.10, 0.08, 0.015)
# Barrel drive on the rear face (owner, 2026-11-29: "more substantial" than the gusseted round cover; option B of
# three mockups): a bolted flange plate, a gearbox with tapered ribs and the drive motor above the gun axis in a
# two-cheek saddle, its terminal box outboard. Outlines are octagons (half width, half height, chamfer) round the
# gun axis; lengths run back from the rear face.
DRIVE_FLANGE, DRIVE_FLANGE_T = (0.33, 0.40, 0.12), 0.028
DRIVE_GEARBOX, DRIVE_GEARBOX_L = (0.26, 0.32, 0.07), 0.17         # finished like the pod body: gearbox_section
DRIVE_RIBS = (0.12, 0.13)                                         # rib offsets on the top and bottom, the sides
MOTOR_B, MOTOR_R, MOTOR_L = 0.10, 0.14, 0.175                     # axis above the gun axis, can radius and length
MOTOR_SEGS = 32                                                   # 48 until the 2026-12-01 triangle trim
TWIN_B, TWIN_A, TWIN_R, TWIN_L = -0.41, 0.10, 0.036, 0.16          # gas buffers: axis b, +-a, radius, cylinder length


def _ring(bm, sx, gx, zp, pts, y):
    return [bm.verts.new((sx * (gx + a), y, zp + b)) for a, b in pts]


def _loft(bm, sx, gx, zp, sections):
    """Closed loft along y through outlines of (a, b) points round the gun axis, one (pts, y) per section."""
    rings = [_ring(bm, sx, gx, zp, pts, y) for pts, y in sections]
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    n = len(rings[0])
    for r0, r1 in zip(rings[:-1], rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))


def _rib(bm, sx, gx, zp, p, n, prof, t):
    """Tapered rib standing off a face along its outward normal n (a, b) at p; prof is (height, y) points."""
    tx, tz = -n[1], n[0]
    vs = [[bm.verts.new((sx * (gx + p[0] + n[0] * h + tx * s), y, zp + p[1] + n[1] * h + tz * s)) for h, y in prof]
          for s in (-0.5 * t, 0.5 * t)]
    bm.faces.new(vs[0])
    bm.faces.new(vs[1][::-1])
    for k in range(len(prof)):
        m = (k + 1) % len(prof)
        bm.faces.new((vs[0][k], vs[1][k], vs[1][m], vs[0][m]))


def _on_outline(pts, deg):
    """Where the ray from the axis at deg meets the outline."""
    dx, dz = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    best = 9.0
    for (a0, b0), (a1, b1) in zip(pts, pts[1:] + pts[:1]):
        ex, ez = a1 - a0, b1 - b0
        den = dx * ez - dz * ex
        if abs(den) < 1e-9:
            continue
        t, s = (a0 * ez - b0 * ex) / den, (a0 * dz - b0 * dx) / den
        if t > 0.0 and -1e-9 <= s <= 1.0 + 1e-9:
            best = min(best, t)
    return best * dx, best * dz


def _between(rib_pts, outline):
    """Bolt spots on outline halfway (by angle) between neighbouring ribs."""
    angs = sorted(math.degrees(math.atan2(b, a)) % 360.0 for a, b in rib_pts)
    return [_on_outline(outline, 0.5 * (a0 + a1 + (360.0 if a1 < a0 else 0.0)))
            for a0, a1 in zip(angs, angs[1:] + angs[:1])]


def _flat_ribs(hx, hz, ta, tb):
    """Rib feet on an octagon's flats, as (point, outward normal): two on the top and bottom at +-ta, two on each
    side at +-tb."""
    return ([((s * ta, q * hz), (0.0, q)) for q in (-1, 1) for s in (-1, 1)] +
            [((q * hx, s * tb), (q, 0.0)) for q in (-1, 1) for s in (-1, 1)])


def gearbox_section(d):
    """The gearbox's outline round the gun axis, finished like the pod body (owner, 2026-11-29: match the pod ends'
    "large 1 step chamfer with shade smoothing"): flats on its long edges, so its rear chamfer shades as one band."""
    hx, hz, ch = DRIVE_GEARBOX
    return C.chamfered_oct(-hx, hx, -hz, hz, ch, d["pod_edge_chamfer"])


def motor_profile(d):
    """The drive motor's can and end bell as one lathe profile, (radius, y) from the front; the can's rear end is
    profile[1] (owner, 2026-11-29: a decal seam there, build_decals, in place of the mesh seam)."""
    ye = d["pod_y_back"] + DRIVE_GEARBOX_L + 0.015 + MOTOR_L        # the can's rear end
    return [(MOTOR_R, ye - MOTOR_L), (MOTOR_R, ye), (MOTOR_R - 0.022, ye + 0.023)]


def drive_parts(d):
    """The barrel drive as solids (bmesh a/h/k, kind, args) and bolt decals (a, b, y of their face, size), in (a, b)
    round the left pod's gun axis."""
    yb, o = d["pod_y_back"], C.oct_xy_pts
    fl, gb, mz = o(*DRIVE_FLANGE), DRIVE_GEARBOX, MOTOR_B
    yf, ym = yb + DRIVE_FLANGE_T, yb + DRIVE_GEARBOX_L - 0.003     # flange and gearbox rear faces (ym 3 mm in)
    sec, er = gearbox_section(d), d["pod_rim_chamfer"]              # the rear end: the pod ends' one flat 45 deg face
    solids = [("a", "loft", [(fl, yb - 0.005), (fl, yf)]),
              ("a", "loft", [(sec, yf - 0.005), (sec, ym + 0.003 - er), (C.inset_poly(sec, er), ym + 0.003)])]
    prof = ((-0.005, yf - 0.005), (0.06, yf - 0.005), (0.015, yb + 0.13), (-0.005, yb + 0.13))
    ribs = _flat_ribs(gb[0], gb[1], *DRIVE_RIBS)
    solids += [("a", "rib", (p, n, prof, 0.024)) for p, n in ribs]
    ye = ym + 0.018 + MOTOR_L                                       # motor can's rear end
    solids += [("a", "cyl", (MOTOR_R + 0.025, 0.025, ym + 0.0095, mz)),            # mounting flange
               ("h", "lathe", (motor_profile(d), mz, MOTOR_SEGS)),                  # can and end bell, one solid
               ("a", "cyl", (0.045, 0.02, ye + 0.029, mz)),                         # shaft cap
               ("h", "box", (0.12, 0.215, ym + 0.06, ym + 0.17, mz - 0.055, mz + 0.055)),   # terminal box
               ("k", "zcyl", (0.168, ym + 0.115, mz - 0.055, 0.018, 0.04))]                 # its cable gland
    for q in (-1, 1):                                               # saddle cheeks under the motor
        solids.append(("a", "cheek", (q * 0.095, 0.022, [(ym - 0.005, -0.13), (ym - 0.005, 0.03), (ym + 0.16, 0.03),
                                                         (ym + 0.16, -0.015)])))
    cover = o(0.15, 0.055, 0.02, 0.0, -0.215)                       # inspection cover under the motor
    solids.append(("a", "loft", [(cover, ym - 0.003), (cover, ym + 0.015)]))
    # Bolts: on the flange between the ribs, round the motor's mounting flange, on the inspection cover.
    bolts = [(a, b, yf, 0.028) for a, b in _between([p for p, _ in ribs], o(0.295, 0.36, 0.093))]
    rb = MOTOR_R + 0.0125
    bolts += [(rb * math.cos(math.radians(22.5 + 45.0 * k)), mz + rb * math.sin(math.radians(22.5 + 45.0 * k)), ym + 0.022, 0.018)
              for k in range(8)]
    bolts += [(a, b, ym + 0.015, 0.018) for a in (-0.125, 0.125) for b in (-0.19, -0.24)]
    return solids, bolts


def front_parts(d):
    """Twin gas buffers on the front face under the mantlet, as drive_parts (owner, 2026-11-29: the single gas
    cylinder looked "too phallic"; the twin idea from the first mockups, "done better"): a bolted base block with a
    chamfered front, two cylinders with base collars and gland rings, their piston rods and a crosshead yoke bolted
    across the rod ends. All of it stays below b -0.35, clear of the cone however it toes."""
    yf, b, o = d["pod_y_front"], TWIN_B, C.oct_xy_pts
    y1 = yf - 0.035                                   # the base block's front face
    y2 = y1 - TWIN_L                                  # the cylinders' front ends
    solids = [("a", "loft", [(o(0.18, 0.05, 0.025, 0.0, b), yf + 0.005), (o(0.18, 0.05, 0.025, 0.0, b), y1 - 0.01),
                             (o(0.17, 0.04, 0.02, 0.0, b), y1)])]
    for a in (-TWIN_A, TWIN_A):
        solids += [("h", "cyl", (TWIN_R, TWIN_L, y1 - 0.5 * TWIN_L, b, a)),
                   ("a", "cyl", (TWIN_R + 0.006, 0.016, y1 - 0.008, b, a)),         # base collar
                   ("a", "cyl", (TWIN_R + 0.004, 0.012, y2 + 0.006, b, a)),         # gland ring
                   ("k", "cyl", (0.017, 0.05, y2 - 0.025, b, a, 24)),               # piston rod
                   ("h", "cyl", (0.024, 0.012, y2 - 0.081, b, a, 6))]               # nut on the yoke
    yoke = o(0.15, 0.036, 0.016, 0.0, b)
    solids.append(("a", "loft", [(yoke, y2 - 0.05), (yoke, y2 - 0.075)]))
    return solids, [(a, b, y1, 0.018) for a in (-0.155, 0.0, 0.155)]


def _build_drive(bms, sx, gx, zp, solids):
    """Build drive_parts / front_parts solids into the armour (a), fittings (h) and hardware (k) bmeshes."""
    for key, kind, args in solids:
        bm = bms[key]
        if kind == "loft":
            _loft(bm, sx, gx, zp, args)
        elif kind == "rib":
            _rib(bm, sx, gx, zp, *args)
        elif kind == "cyl":                           # along y: r, length, y centre, b, then optional a and segments
            r, L, yc, b, a, segs = tuple(args) + (0.0, C.round_segs(args[0]))[len(args) - 4:]
            C.add_cyl_axis(bm, r, r, L, center=(sx * (gx + a), yc, zp + b), axis='Y', segs=segs)
        elif kind == "lathe":                         # round the gun axis line at b: (radius, y) profile, segments
            prof, b, segs = args
            C.add_lathe(bm, prof, center=(sx * gx, 0.0, zp + b), axis='Y', segs=segs)
        elif kind == "box":
            a0, a1, y0, y1, b0, b1 = args
            _box(bm, sx, gx + a0, gx + a1, y0, y1, zp + b0, zp + b1)
        elif kind == "zcyl":                          # gland hanging from b, with a hex nut at its top
            a, y, b, r, L = args
            C.add_cyl_axis(bm, r, r, L, center=(sx * (gx + a), y, zp + b - 0.5 * L), axis='Z', segs=16)
            C.add_cyl_axis(bm, r + 0.009, r + 0.009, 0.012, center=(sx * (gx + a), y, zp + b - 0.006), axis='Z', segs=6)
        elif kind == "cheek":                         # plate in the y-b plane at a, its outline (y, b)
            a, t, prof = args
            vs = [[bm.verts.new((sx * (gx + a + s), y, zp + b)) for y, b in prof] for s in (-0.5 * t, 0.5 * t)]
            bm.faces.new(vs[0])
            bm.faces.new(vs[1][::-1])
            for k in range(len(prof)):
                m = (k + 1) % len(prof)
                bm.faces.new((vs[0][k], vs[1][k], vs[1][m], vs[0][m]))


def pod_frame(d):
    """Left-pod outline values: inner and outer face u, bottom and top z, chamfer, axis u and z."""
    zp, hz = d["z_pivot"], d["pod_half_z"]
    return d["pod_inner_x"], d["pod_outer_x"], zp - hz, zp + hz, 0.22, d["gun_x"], zp


def pod_section(d):
    """The left pod's section in (u, z), anticlockwise from the bottom face's inner end: the octagon, or with flats
    on its long edges the 16 points of C.chamfered_oct."""
    x0, x1, zb, zt, ch, _, _ = pod_frame(d)
    el = d["pod_edge_chamfer"]
    if el > 0.0:
        return C.chamfered_oct(x0, x1, zb, zt, ch, el)
    return C.oct_xy_pts(0.5 * (x1 - x0), 0.5 * (zt - zb), ch, 0.5 * (x0 + x1), 0.5 * (zb + zt))


def pod_faces(d):
    """The six flat faces the details may use, as (name, p0, p1) edges in the (u, z) plane, anticlockwise round the
    axis on the left pod; the outward normal is (dz, -du)."""
    p = pod_section(d)
    k2 = len(p) // 8                                    # 2 points per corner with the edge flats, else 1
    return [(name, p[k2 * k + k2 - 1], p[k2 * k + k2]) for k, name in enumerate(("bot", "loc", "out", "uoc", "top", "uic"))]


def _box(bm, sx, u0, u1, y0, y1, z0, z1, rot_x=0.0):
    C.add_box(bm, u1 - u0, y1 - y0, z1 - z0, center=(sx * 0.5 * (u0 + u1), 0.5 * (y0 + y1), 0.5 * (z0 + z1)),
              rot=(rot_x, 0.0, 0.0))


def _eye(bm, sx, u, y, zt):
    """Lifting eye plate in the y-z plane: round top, straight sides down into its base, a round hole."""
    zc, hb = zt + EYE_C, EYE_C - EYE_BASE[2] + 0.003
    corner = math.degrees(math.atan2(-hb, EYE_R))
    angs = sorted({15.0 * k - 180.0 for k in range(24)} | {corner, -180.0 - corner})
    rings = []
    for a in angs:
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ro = EYE_R if s >= 0.0 else min(EYE_R / abs(c) if abs(c) > 1e-6 else 9.0, hb / -s)
        rings.append([(y + r * c, zc + r * s) for r in (EYE_HOLE, ro)])
    vs = [[[bm.verts.new((sx * (u + side * 0.5 * EYE_T), yy, zz)) for yy, zz in ring] for ring in rings]
          for side in (-1, 1)]
    n = len(angs)
    for k in range(n):
        m = (k + 1) % n
        a, b = vs[0], vs[1]
        for q in ((a[k][0], a[m][0], a[m][1], a[k][1]), (b[k][0], b[k][1], b[m][1], b[m][0]),
                  (a[k][1], a[m][1], b[m][1], b[k][1]), (a[k][0], b[k][0], b[m][0], a[m][0])):
            bm.faces.new(q)


def _hood(bm, sx, cx):
    """Ejection hood under the rear panel: sloped front, flat floor with a mouth, the cavity's ceiling last."""
    h = HOOD
    (ya, yb, yr), (z0, z1), mu, (m0, m1), zc = h["y"], h["z"], h["mouth_u"], h["mouth_y"], h["ceil"]
    prof = [(ya, z0), (yb, z1), (yr, z1), (yr, z0)]
    sides = [[bm.verts.new((sx * (cx + s * h["hu"]), y, z)) for y, z in prof] for s in (-1, 1)]
    a, b = sides
    bm.faces.new(a[::-1])
    bm.faces.new(b)
    for k in (0, 2, 3):
        m = (k + 1) % 4
        bm.faces.new((a[k], a[m], b[m], b[k]))
    hole = [bm.verts.new((sx * (cx + uu), yy, z1)) for uu, yy in ((-mu, m0), (mu, m0), (mu, m1), (-mu, m1))]
    floor = [a[1], b[1], b[2], a[2]]
    for k in range(4):
        m = (k + 1) % 4
        bm.faces.new((floor[k], floor[m], hole[m], hole[k]))
    top = [bm.verts.new((v.co.x, v.co.y, zc)) for v in hole]
    for k in range(4):
        m = (k + 1) % 4
        bm.faces.new((hole[k], top[k], top[m], hole[m]))
    bm.faces.new(top)


def build_pod_details(col, d):
    """Hood, lifting eyes, barrel drive and front fitting on both pods (cleared with the pods by
    build_gimbals_pods_and_sentinel_mantlets, which runs first)."""
    x0, x1, zb, zt, ch, gx, zp = pod_frame(d)
    drive = drive_parts(d)[0] + front_parts(d)[0]
    for side, sx in (("L", 1), ("R", -1)):
        bm_a, bm_h, bm_k = bmesh.new(), bmesh.new(), bmesh.new()

        # Barrel drive on the rear face, the front fitting under the mantlet.
        _build_drive({"a": bm_a, "h": bm_h, "k": bm_k}, sx, gx, zp, drive)

        # Ejection hood under the rear panel, and two bolted lifting eyes on the top.
        _hood(bm_h, sx, gx)
        for du in (-EYE_U, EYE_U):
            bl, bwid, bt = EYE_BASE
            _box(bm_h, sx, gx + du - 0.5 * bl, gx + du + 0.5 * bl, EYE_Y - 0.5 * bwid, EYE_Y + 0.5 * bwid, zt - 0.003, zt + bt)
            _eye(bm_h, sx, gx + du, EYE_Y, zt)

        # No bevel where the gearbox and ribs stand in the flange: they are welded there (build_welds).
        yc = d["pod_y_back"] + DRIVE_FLANGE_T - 0.005
        C.contact_weights(bm_a, lambda f: f.normal.y < -0.9 and abs(f.calc_center_median().y - yc) < 1e-4)
        C.finalize_obj(bm_a, f"El{side}_PodArmour", col, "PaintedMetal_Darker", "AvengerElevCenter",
                       bevel_width=0.005, flat_chamfers=True, weighted=True)
        ob_h = C.finalize_obj(bm_h, f"El{side}_PodFittings", col, "PaintedMetal_VeryDark", "AvengerElevCenter",
                              bevel_width=0.003)
        ob_h.data.materials.append(bpy.data.materials.get("BlackMetal"))
        for poly in ob_h.data.polygons:
            if abs(poly.center.z - HOOD["ceil"]) < 1e-4 and poly.normal.z < -0.9:
                poly.material_index = 1
        C.finalize_obj(bm_k, f"El{side}_PodHardware", col, "Metal_Dull", "AvengerElevCenter", bevel_width=0.002)
