"""Stage 4C (True In-Game DoK Reference Pass):
  - Coaxial cylindrical breech with DoK sculpted white dorsal armor sleeve (narrow dark centerline spine slot
    matching ref_dok_ingame_top.jpg!) + tightly ribbed 8-fin rear recoil damper
  - Hollow 36-seg white sabot launch tube with glowing Emissive3 inner accelerator collar ring (matching
    ref_dok_ingame_front/left/right/top where the front sabot collar glows bright blue with the blade rails!)
  - Lowered twin rear capacitor boxes (h=0.78..1.63):
      * Side warning stripes REMOVED (clean flat dark gunmetal armor flank detailed with crisp decals & panel lines!)
      * 3 recessed dark circular HV capacitor wells on BOTH TOP *AND* BOTTOM of each box (owner request!)
      * Slimmed underside manifold tucked cleanly between the boxes (|X|<=0.52) so all 3 bottom capacitors are visible!
      * True 5.5 cm deep recessed rear heat-sink radiator pocket with 8 angled blades + solid armored rear end-cap."""
import math
import os
import sys
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import (
    z_from_h, finalize_obj, add_box, add_cyl_y, add_cyl_z, apply_emissive_strip_uv, link_vanilla_materials,
)


def _add_lathe_y(bm, profile_yr, cz, segs=36, cap_start=True, cap_end=True):
    rings = []
    for (y, r) in profile_yr:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((r * math.cos(a), y, cz + r * math.sin(a))))
        rings.append(ring)
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])


def _add_tube_y(bm, y0, y1, cx, cz, r_in, r_out, segs=36):
    ib0, ob0, ib1, ob1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        dx, dz = math.cos(a), math.sin(a)
        ib0.append(bm.verts.new((cx + r_in * dx, y0, cz + r_in * dz)))
        ob0.append(bm.verts.new((cx + r_out * dx, y0, cz + r_out * dz)))
        ib1.append(bm.verts.new((cx + r_in * dx, y1, cz + r_in * dz)))
        ob1.append(bm.verts.new((cx + r_out * dx, y1, cz + r_out * dz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ob0[i], ob0[j], ob1[j], ob1[i]))
        bm.faces.new((ib0[j], ib0[i], ib1[i], ib1[j]))
        bm.faces.new((ob0[j], ob0[i], ib0[i], ib0[j]))
        bm.faces.new((ob1[i], ob1[j], ib1[j], ib1[i]))


def _add_tube_z(bm, z0, z1, cx, cy, r_in, r_out, segs=28):
    ib0, ob0, ib1, ob1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        dx, dy = math.cos(a), math.sin(a)
        ib0.append(bm.verts.new((cx + r_in * dx, cy + r_in * dy, z0)))
        ob0.append(bm.verts.new((cx + r_out * dx, cy + r_out * dy, z0)))
        ib1.append(bm.verts.new((cx + r_in * dx, cy + r_in * dy, z1)))
        ob1.append(bm.verts.new((cx + r_out * dx, cy + r_out * dy, z1)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ob0[i], ob0[j], ob1[j], ob1[i]))
        bm.faces.new((ib0[j], ib0[i], ib1[i], ib1[j]))
        bm.faces.new((ob0[j], ob0[i], ib0[i], ib0[j]))
        bm.faces.new((ob1[i], ob1[j], ib1[j], ib1[i]))


def _add_pipe(bm, p0, p1, radius, segs=14):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return
    z_ax = dv / L
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rot = Matrix((
        (x_ax.x, y_ax.x, z_ax.x, 0.0),
        (x_ax.y, y_ax.y, z_ax.y, 0.0),
        (x_ax.z, y_ax.z, z_ax.z, 0.0),
        (0.0,    0.0,    0.0,    1.0),
    ))
    m = Matrix.Translation(0.5 * (v0 + v1)) @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=L, matrix=m)


def _add_clamshell_half_y(bm, y_front_bot, y_front_top, y_back, cz, r_in, r_out, deg0, deg1, segs=18):
    """Build one sculpted chamfered white armored breech clamshell half around a recessed dark dorsal spine
    (directly matching ref_dok_ingame_top.jpg: two armored white halves with angled forward shoulder cut!)."""
    # Stations along angle from deg0 (near dorsal spine edge) to deg1 (side/bottom)
    # Front Y sweeps forward smoothly from y_front_top (at dorsal edge) to y_front_bot (at side) for DoK's chamfered edge!
    rings_in, rings_out = [], []
    y_stations = [0.0, 0.03, 0.97, 1.0]  # 0=front bevel, 0.03..0.97=full shell, 1.0=rear bevel
    for st in y_stations:
        r_cur = r_out - (0.012 if st in (0.0, 1.0) else 0.0)
        ri_cur = r_in
        r_in_ring, r_out_ring = [], []
        for i in range(segs + 1):
            frac = i / segs
            ang_deg = deg0 + (deg1 - deg0) * frac
            ang = math.radians(ang_deg)
            # Symmetric swept forward shoulder edge measured from top dorsal edge (|ang_deg| = 9.5 -> 75 deg!)
            t_side = min(1.0, max(0.0, (abs(ang_deg) - 9.5) / 65.0))
            y_f = y_front_top + (y_front_bot - y_front_top) * t_side
            y_cur = y_f + (y_back - y_f) * st
            dx, dz = math.sin(ang), math.cos(ang)  # ang=0 is straight UP (+Z)!
            r_in_ring.append(bm.verts.new((ri_cur * dx, y_cur, cz + ri_cur * dz)))
            r_out_ring.append(bm.verts.new((r_cur * dx, y_cur, cz + r_cur * dz)))
        rings_in.append(r_in_ring)
        rings_out.append(r_out_ring)

    # Outer & inner surfaces
    for s in range(len(y_stations) - 1):
        for i in range(segs):
            bm.faces.new((rings_out[s][i], rings_out[s + 1][i], rings_out[s + 1][i + 1], rings_out[s][i + 1]))
            bm.faces.new((rings_in[s][i + 1], rings_in[s + 1][i + 1], rings_in[s + 1][i], rings_in[s][i]))
    # Front & rear caps
    for i in range(segs):
        bm.faces.new((rings_in[0][i], rings_out[0][i], rings_out[0][i + 1], rings_in[0][i + 1]))
        bm.faces.new((rings_out[-1][i], rings_in[-1][i], rings_in[-1][i + 1], rings_out[-1][i + 1]))
    # Dorsal & ventral longitudinal bevel walls (closing the shell cleanly!)
    for s in range(len(y_stations) - 1):
        bm.faces.new((rings_in[s][0], rings_in[s + 1][0], rings_out[s + 1][0], rings_out[s][0]))
        bm.faces.new((rings_out[s][-1], rings_out[s + 1][-1], rings_in[s + 1][-1], rings_in[s][-1]))


def _make_cyl_y_uv_fn(cz, u_scale=0.45, v_scale=0.45):
    """Clean cylindrical UV mapping around the Y-axis so turned coil rings have zero box-projection UV seams."""
    def _uv_fn(bm):
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            c = f.calc_center_median()
            is_cap = abs(f.normal.y) > 0.78
            ang_c = math.atan2(c.z - cz, c.x)
            for l in f.loops:
                co = l.vert.co
                if is_cap:
                    l[uv_layer].uv = (co.x * u_scale + 0.5, (co.z - cz) * v_scale + 0.5)
                else:
                    ang = math.atan2(co.z - cz, co.x)
                    # Unwrap seam locally relative to face center so no quad wraps -pi -> +pi!
                    da = ang - ang_c
                    if da > math.pi:
                        ang -= 2.0 * math.pi
                    elif da < -math.pi:
                        ang += 2.0 * math.pi
                    r = math.hypot(co.x, co.z - cz)
                    l[uv_layer].uv = (co.y * u_scale + 0.13, ang * r * v_scale + 0.5)
    return _uv_fn


def _make_emissive_ring_uv_fn(cz, v_scale=0.178, u_scale=0.36):
    """Map an annular Emissive3 ring around Y at the EXACT 1:1 world texel density of `Barrel_EmissiveRails`
    (v_scale=0.178, u_scale=0.36, strictly inside EmissiveAtlas's scan-line top half [0.505, 0.995]):
      - `v` runs symmetrically around the circumference from top (+Z, ang=0) to bottom (-Z, |ang|=pi) so
        both sides meet seamlessly with ZERO 0/2*pi UV seam jump and exact physical scan-line spacing!
      - `u` runs orthogonally along the ring's (Y, r) cross-section profile (zero diagonal shear!)."""
    def _uv_fn(bm):
        uv_layer = bm.loops.layers.uv.verify()
        r_ref = 0.240
        for f in bm.faces:
            c = f.calc_center_median()
            # Symmetric angle in [-pi, +pi] measured from +Z (top) so abs(ang) is continuous across both top & bottom!
            ang_c = math.atan2(c.x, c.z - cz)
            for l in f.loops:
                co = l.vert.co
                ang = math.atan2(co.x, co.z - cz)
                # Keep angle continuous across the bottom +/-pi boundary relative to face center
                if ang - ang_c > math.pi:
                    ang -= 2.0 * math.pi
                elif ang - ang_c < -math.pi:
                    ang += 2.0 * math.pi
                arc_v = abs(ang) * r_ref
                v = 0.505 + min(0.490, arc_v * v_scale)
                # Orthogonal cross-section coordinate along (Y, r)
                r = math.hypot(co.x, co.z - cz)
                u_s = (0.165 - co.y) + (r_ref - r)
                u = u_s * u_scale + 0.50
                l[uv_layer].uv = (u, v)
    return _uv_fn


def _add_onepiece_capacitor_box(bm, sx, x_in, x_out, ys, zs, well_d, x_in_fwd=0.560, keypad_deboss=None):
    """Build ONE watertight manifold capacitor box hull extending seamlessly forward to Y=ys[0] (2.50 body midpoint!):
      - For iy==0 (Y=2.50..3.625 inside the circular drum), the inner wall sits tucked at |X|=x_in_fwd (0.560) so it
        NEVER overlaps or z-fights with the drum's |X|=0.540 canyon wall / ExhaustPipe panel; at Y=3.625 (iy=1) it
        steps flush to |X|=x_in (0.540) cleanly behind the drum corner!
      - 100% flush unbroken outer wall (|X|=x_out) all the way from Y=2.50 to Y=6.02 (rear 3rd bay carries boxed
        horizontal Atlas4_Darker seam-row vent decals matching the inner canyon wall!)
      - 3 carved top & 3 carved bottom recessed HV capacitor bays (iy in {2, 4, 6}, ix=1)
      - Optional simple recessed keypad deboss `(y0, y1, z0, z1, bev, depth)` carved cleanly into the -X outer flank (iy=2, iz=1)!
    Every coplanar surface shares 0-deg edges so Bevel(ANGLE/WEIGHT) touches ONLY true corners & carved bay rims!"""
    rail_w = 0.048
    xs = [x_in, x_in + rail_w, x_out - rail_w, x_out]
    nx, ny, nz = len(xs), len(ys), len(zs)  # 4, 9, 4
    bay_iys = (2, 4, 6)

    def _add_f(vs):
        bm.faces.new(vs if sx > 0 else list(reversed(vs)))

    # Create perimeter shell vertices indexed by (ix, iy, iz); split ix=0 at iy=1 into tucked ('fwd') & flush ('aft')
    V = {}
    def get_v(ix, iy, iz, fwd_in=False):
        key = (ix, iy, iz, fwd_in)
        if key not in V:
            xx = x_in_fwd if (ix == 0 and (iy == 0 or fwd_in)) else xs[ix]
            V[key] = bm.verts.new((sx * xx, ys[iy], zs[iz]))
        return V[key]

    # 1. Inner wall (ix = 0, facing -sx) & Outer wall (ix = 3, facing +sx)
    for iy in range(ny - 1):
        for iz in range(nz - 1):
            if iy == 0:
                # Forward tucked inner wall inside the circular drum (|X|=x_in_fwd, Y=2.50..3.596)
                _add_f((get_v(0, 0, iz), get_v(0, 0, iz + 1), get_v(0, 1, iz + 1, True), get_v(0, 1, iz, True)))
                # Tiny 20 mm rear-facing step quad at Y=3.596 connecting tucked x_in_fwd -> flush x_in behind drum corner!
                _add_f((get_v(0, 1, iz), get_v(0, 1, iz + 1), get_v(0, 1, iz + 1, True), get_v(0, 1, iz, True)))
            else:
                # Flush rear inner wall facing breech canyon (|X|=0.540, Y=3.596..6.02)
                _add_f((get_v(0, iy, iz), get_v(0, iy, iz + 1), get_v(0, iy + 1, iz + 1), get_v(0, iy + 1, iz)))
            # Outer wall (+sx): solid flat back to Y=6.02; carve ONLY keypad deboss on (iy=2, iz=1) if requested!
            if keypad_deboss is not None and iy == 2 and iz == 1:
                ky0, ky1, kz0, kz1, kb, kd = keypad_deboss
                # 4 outer corners of the iy=2, iz=1 wall quad (ordered: front-bot, rear-bot, rear-top, front-top)
                qo = [get_v(3, 2, 1), get_v(3, 3, 1), get_v(3, 3, 2), get_v(3, 2, 2)]
                # Outer bevel lip on the box face (|X|=x_out)
                kr = [
                    bm.verts.new((sx * x_out, ky0 - kb, kz0 - kb)),
                    bm.verts.new((sx * x_out, ky1 + kb, kz0 - kb)),
                    bm.verts.new((sx * x_out, ky1 + kb, kz1 + kb)),
                    bm.verts.new((sx * x_out, ky0 - kb, kz1 + kb)),
                ]
                # Recessed inner deboss floor (|X|=x_out - kd) -> clean 45-deg sloped deboss perimeter!
                ki = [
                    bm.verts.new((sx * (x_out - kd), ky0, kz0)),
                    bm.verts.new((sx * (x_out - kd), ky1, kz0)),
                    bm.verts.new((sx * (x_out - kd), ky1, kz1)),
                    bm.verts.new((sx * (x_out - kd), ky0, kz1)),
                ]
                for k_q in range(4):
                    k2 = (k_q + 1) % 4
                    _add_f((qo[k_q], qo[k2], kr[k2], kr[k_q]))   # flat outer armor surround
                    _add_f((kr[k_q], kr[k2], ki[k2], ki[k_q]))   # crisp simple 45-deg deboss bevel walls
                _add_f((ki[0], ki[1], ki[2], ki[3]))             # recessed flat back wall hosting vanilla Terminal screen!
                continue
            _add_f((get_v(3, iy, iz), get_v(3, iy + 1, iz), get_v(3, iy + 1, iz + 1), get_v(3, iy, iz + 1)))

    # 2. Front face (iy = 0, facing -Y at body midpoint Y=2.50!) & Rear face (iy = ny-1, facing +Y)
    for ix in range(nx - 1):
        for iz in range(nz - 1):
            _add_f((get_v(ix, 0, iz), get_v(ix + 1, 0, iz), get_v(ix + 1, 0, iz + 1), get_v(ix, 0, iz + 1)))
            _add_f((get_v(ix, ny - 1, iz), get_v(ix, ny - 1, iz + 1), get_v(ix + 1, ny - 1, iz + 1), get_v(ix + 1, ny - 1, iz)))

    # 3. Top face (iz = 3, facing +Z) & Bottom face (iz = 0, facing -Z) with 3 carved capacitor bays each!
    for ix in range(nx - 1):
        for iy in range(ny - 1):
            # Top face (+Z)
            if ix == 1 and iy in bay_iys:
                z_fl = zs[3] - well_d
                t00, t10, t11, t01 = get_v(1, iy, 3), get_v(2, iy, 3), get_v(2, iy + 1, 3), get_v(1, iy + 1, 3)
                b00 = bm.verts.new((sx * xs[1], ys[iy],     z_fl))
                b10 = bm.verts.new((sx * xs[2], ys[iy],     z_fl))
                b11 = bm.verts.new((sx * xs[2], ys[iy + 1], z_fl))
                b01 = bm.verts.new((sx * xs[1], ys[iy + 1], z_fl))
                _add_f((b00, b10, b11, b01))    # bay floor (+Z)
                _add_f((t00, t10, b10, b00))    # front wall (+Y)
                _add_f((t10, t11, b11, b10))    # outer wall (-sx)
                _add_f((t11, t01, b01, b11))    # rear wall (-Y)
                _add_f((t01, t00, b00, b01))    # inner wall (+sx)
            elif ix == 0 and iy == 0:
                _add_f((get_v(0, 0, 3), get_v(1, 0, 3), get_v(1, 1, 3), get_v(0, 1, 3, True)))
            elif ix == 0 and iy == 1:
                # Connect stepped iy=1 inner edge watertightly with ZERO collinear degenerate triangles!
                _add_f((get_v(0, 1, 3), get_v(0, 1, 3, True), get_v(1, 2, 3), get_v(0, 2, 3)))
                _add_f((get_v(0, 1, 3, True), get_v(1, 1, 3), get_v(1, 2, 3)))
            else:
                _add_f((get_v(ix, iy, 3), get_v(ix + 1, iy, 3), get_v(ix + 1, iy + 1, 3), get_v(ix, iy + 1, 3)))

            # Bottom face (-Z)
            if ix == 1 and iy in bay_iys:
                z_fl = zs[0] + well_d
                t00, t10, t11, t01 = get_v(1, iy, 0), get_v(2, iy, 0), get_v(2, iy + 1, 0), get_v(1, iy + 1, 0)
                b00 = bm.verts.new((sx * xs[1], ys[iy],     z_fl))
                b10 = bm.verts.new((sx * xs[2], ys[iy],     z_fl))
                b11 = bm.verts.new((sx * xs[2], ys[iy + 1], z_fl))
                b01 = bm.verts.new((sx * xs[1], ys[iy + 1], z_fl))
                _add_f((b00, b01, b11, b10))    # bay ceiling (-Z)
                _add_f((t10, t00, b00, b10))    # front wall (+Y)
                _add_f((t11, t10, b10, b11))    # outer wall (-sx)
                _add_f((t01, t11, b11, b01))    # rear wall (-Y)
                _add_f((t00, t01, b01, b00))    # inner wall (+sx)
            elif ix == 0 and iy == 0:
                _add_f((get_v(0, 0, 0), get_v(0, 1, 0, True), get_v(1, 1, 0), get_v(1, 0, 0)))
            elif ix == 0 and iy == 1:
                _add_f((get_v(0, 1, 0), get_v(0, 2, 0), get_v(1, 2, 0), get_v(0, 1, 0, True)))
                _add_f((get_v(0, 1, 0, True), get_v(1, 2, 0), get_v(1, 1, 0)))
            else:
                _add_f((get_v(ix, iy, 0), get_v(ix, iy + 1, 0), get_v(ix + 1, iy + 1, 0), get_v(ix + 1, iy, 0)))


def build_breech(col, root, d):
    zb = d["z_bore"]  # Exact vertical midpoint of capacitor boxes (h=1.205) -> symmetric top & bottom peek in side ortho!
    z_bore = d["z_bore"]

    bm_rear = bmesh.new()
    bm_vdark = bmesh.new()
    bm_vdark_lathe = bmesh.new()
    bm_coils = bmesh.new()
    bm_trun_cap = bmesh.new()
    bm_trun_steel = bmesh.new()
    bm_black = bmesh.new()
    bm_emissive = bmesh.new()

    # 1. CLEAN DARK STEPPED CYLINDRICAL REAR BREECH END-CAP (Y = 4.34..5.14, 60-seg silky smooth!)
    #    Both turned valleys matched to EXACT 52 mm flat floor & 14 mm depth so Atlas4_Darker #5 shows 100% full width!
    rear_prof = [
        (4.320, 0.425),
        (4.360, 0.452), (4.600, 0.452),
        (4.605, 0.438), (4.657, 0.438), (4.662, 0.446),
        (4.920, 0.446), (4.925, 0.432), (4.977, 0.432), (4.982, 0.438),
        (5.080, 0.438), (5.120, 0.392), (5.140, 0.345),
    ]
    _add_lathe_y(bm_rear, rear_prof, zb, segs=60)
    finalize_obj(bm_rear, "Breech_RearCap", col, "PaintedMetal_Darker", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=40.0, custom_uv_fn=_make_cyl_y_uv_fn(zb))

    # 2. ENLARGED WHITE ARMORED CLAMSHELL SLEEVE (Y = 2.86..4.34, R = 0.505 -> 3.5 cm clearance inside |X|=0.54 canyon!)
    #    Centered at h=1.205: top reaches h=1.710 (+8 cm above boxes) & bottom reaches h=0.700 (-8 cm below boxes)!
    _add_lathe_y(bm_vdark_lathe, [(2.82, 0.444), (4.36, 0.444)], zb, segs=60)
    bm_mid = bmesh.new()
    _add_clamshell_half_y(bm_mid, y_front_bot=2.88, y_front_top=3.02, y_back=4.34, cz=zb,
                          r_in=0.442, r_out=0.505, deg0=9.5, deg1=168.0, segs=32)
    _add_clamshell_half_y(bm_mid, y_front_bot=2.88, y_front_top=3.02, y_back=4.34, cz=zb,
                          r_in=0.442, r_out=0.505, deg0=-168.0, deg1=-9.5, segs=32)
    finalize_obj(bm_mid, "Breech_DorsalCore", col, "PaintedMetal_Colorable", "breech", parent=root, bevel_width=0.004, smooth_angle_deg=40.0)

    # Crisp 60-seg dark retention collar framing the rear of the white clamshell
    _add_lathe_y(bm_vdark_lathe, [(4.33, 0.444), (4.34, 0.512), (4.39, 0.512), (4.40, 0.444)], zb, segs=60)

    # 3. MASSIVE CENTERED 2x ELEVATION PIVOT BAR (Y = 2.50, D = 0.592 m) + CLEAN GROOVED BREECH DRUM!
    #    - Smooth cylindrical trunnion zone (Y=2.18..2.94, R=0.455) centered on Y=2.50 -> ZERO grooves intersect pivot bar
    #      and opens an 8.5..18 cm canyon span so the gleaming 2x Chrome elevation axle is unmistakably visible!
    #    - 4 EQUAL-WIDTH turned machined grooves FORWARD of pivot bar (exact 52 mm flat floor, 14 mm depth, 24 mm ribs ->
    #      100% identical width to rear cap valleys so all 6 Atlas4_Darker #5 bands display their full 48 mm width!)
    center_drum_prof = [
        (2.940, 0.430), (2.920, 0.455), (2.185, 0.455),
        # Valley 1 (Y=2.128..2.180, c=2.154, w=52mm, r=0.441)
        (2.180, 0.441), (2.128, 0.441), (2.123, 0.455), (2.099, 0.455),
        # Valley 2 (Y=2.042..2.094, c=2.068, w=52mm, r=0.441)
        (2.094, 0.441), (2.042, 0.441), (2.037, 0.455), (2.013, 0.455),
        # Valley 3 (Y=1.956..2.008, c=1.982, w=52mm, r=0.441)
        (2.008, 0.441), (1.956, 0.441), (1.951, 0.455), (1.927, 0.455),
        # Valley 4 (Y=1.870..1.922, c=1.896, w=52mm, r=0.441)
        (1.922, 0.441), (1.870, 0.441), (1.865, 0.455), (1.830, 0.455), (1.825, 0.448), (1.820, 0.405),
    ]
    _add_lathe_y(bm_coils, center_drum_prof, zb, segs=60)

    for sx in (-1.0, 1.0):
        y_tr = d["cowl_y_center"]  # 2.50 -> dead-center front/back in the circular body!
        # (a) Massive 2x-diameter machined Chrome elevation pivot bar (D=0.592 m, R=0.296, 48 segs) spanning deep into
        #     the curved R=0.455 breech drum (|X|=0.300) all the way into the wall bearing flange (|X|=0.528)!
        m_tj = Matrix.Translation((sx * 0.414, y_tr, zb)) @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
        bmesh.ops.create_cone(bm_trun_steel, cap_ends=True, cap_tris=False, segments=48, radius1=0.296, radius2=0.296, depth=0.228, matrix=m_tj)
        # (b) Crisp stepped machined Chrome center bearing ring (R=0.310, 20 mm wide) cleanly framed by exposed Chrome shaft!
        m_tr = Matrix.Translation((sx * 0.496, y_tr, zb)) @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
        bmesh.ops.create_cone(bm_trun_steel, cap_ends=True, cap_tris=False, segments=48, radius1=0.310, radius2=0.310, depth=0.020, matrix=m_tr)
        # (c) Sleek circular wall-mounted PaintedMetal_Darker bearing flange (R=0.328, only 18 mm proud of |X|=0.540 wall!)
        m_wf = Matrix.Translation((sx * 0.534, y_tr, zb)) @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
        bmesh.ops.create_cone(bm_trun_cap, cap_ends=True, cap_tris=False, segments=48, radius1=0.328, radius2=0.328, depth=0.024, matrix=m_wf)

    # 4. PURE-STEP BREECH -> DARKER METAL STEP COLLAR -> CHROME METALLIC RING -> FORWARD BARREL -> NECK -> 1.5x MUZZLE!
    #    Outer step collar (Y=1.825..1.778, R=0.430) in darker gunmetal (`PaintedMetal_VeryDark`, owner yellow markup!),
    #    stepping cleanly into the narrow gleaming Chrome metallic ring (Y=1.778..1.742, R=0.372) -> straight R=0.320 barrel!
    shaft_prof = [
        # Outer darker-metal step collar (R=0.430, Y=1.825..1.778, 6 mm chamfers!) -> steps cleanly inside R=0.372 Chrome ring
        (1.825, 0.395), (1.825, 0.424), (1.819, 0.430), (1.784, 0.430), (1.778, 0.424), (1.778, 0.320),
        # Straight dark forward barrel cylinder (R=0.320, Y=1.742..1.242) with crisp 6 mm chamfer & HARD 90-deg step down!
        (1.242, 0.320), (1.236, 0.314), (1.236, 0.225),
        # Narrowed straight dark neck-down waist (R=0.225, Y=1.236..1.000) -> hollowed inside r=0.178 back to Y=1.74
        # so NO PaintedMetal_VeryDark coin ever blocks the deep hollow pitch-black sabot bore!
        (1.000, 0.225), (1.000, 0.265), (1.000, 0.178), (1.740, 0.178),
    ]
    _add_lathe_y(bm_vdark_lathe, shaft_prof, zb, segs=60)

    # Crisp pure-step machined Chrome metallic transition ring (Y=1.778..1.742, R=0.372 -> 90-deg step to R=0.320!)
    _add_lathe_y(bm_trun_steel, [
        (1.780, 0.355), (1.780, 0.368), (1.774, 0.372), (1.747, 0.372), (1.742, 0.367), (1.742, 0.320),
    ], zb, segs=60)

    # 5. SINGLE-LATHE 48-SEG 1.5x HOLLOW WHITE PERFORATED SABOT MUZZLE (Y = +0.16 .. +0.98, R = 0.275!)
    #    Closed manifold hollow sleeve (inner wall r=0.176 stays strictly OUTSIDE BlackMetal bore r=0.172 -> ZERO bore block!)
    r_c = d["coupler_r"]  # 0.275 (D = 0.55 m, 1.5x original!)
    r_bore = 0.155
    coup_prof = [
        (0.980, 0.176),
        (0.980, r_c - 0.008), (0.972, r_c),
        (0.170, r_c), (0.162, r_c - 0.008), (0.162, 0.236),
        (0.174, 0.236), (0.174, 0.176),
        (0.980, 0.176),
    ]
    _add_lathe_y(bm_coup := bmesh.new(), coup_prof, z_bore, segs=48, cap_start=False, cap_end=False)
    bmesh.ops.remove_doubles(bm_coup, verts=bm_coup.verts, dist=0.0005)
    finalize_obj(bm_coup, "Breech_Coupler", col, "PaintedMetal_Colorable", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=38.0, custom_uv_fn=_make_cyl_y_uv_fn(z_bore))

    # Crisp 48-seg dark pure-step retention collars framing the 1.5x white muzzle (90-deg step from R=0.220 neck!)
    _add_lathe_y(bm_vdark_lathe, [
        (0.945, r_c), (0.945, r_c + 0.008), (0.950, r_c + 0.012), (0.996, r_c + 0.012), (1.002, r_c + 0.007), (1.002, 0.220),
    ], z_bore, segs=48)
    _add_lathe_y(bm_vdark_lathe, [
        (0.215, r_c), (0.215, r_c + 0.007), (0.220, r_c + 0.010), (0.260, r_c + 0.010), (0.265, r_c + 0.007), (0.265, r_c),
    ], z_bore, segs=48)

    # Closed manifold beveled hollow Emissive3 sabot launch ring (Y = 0.055 .. 0.165, inner bore R=0.160 frames BlackMetal!)
    ring_prof = [
        (0.165, 0.240),
        (0.072, 0.240),
        (0.055, 0.220),
        (0.055, 0.166),
        (0.070, 0.160),
        (0.165, 0.160),
        (0.165, 0.240),
    ]
    _add_lathe_y(bm_emissive, ring_prof, z_bore, segs=48, cap_start=False, cap_end=False)
    bmesh.ops.remove_doubles(bm_emissive, verts=bm_emissive.verts, dist=0.0005)

    # Deep 1.58 m closed manifold hollow muzzle bore cup (Y = 0.070 .. 1.65):
    # - Cylindrical bore sleeve uses `BlackMetal` (slot 0)
    # - Deep recessed back cap (Y = 1.65, 5.4x bore diameter deep!) uses non-DLC dead-matte `BlackMattePlastic`
    #   (slot 1, metal=0, gloss=19) so ZERO shiny metallic coin ever reflects light down the barrel & ZERO W012!
    link_vanilla_materials(["BlackMattePlastic"])
    bore_prof = [
        (1.680, 0.172),
        (0.168, 0.172),
        (0.168, 0.158),
        (0.074, 0.158),
        (0.070, 0.152),
        (0.074, 0.146),
        (1.650, 0.146),
    ]
    _add_lathe_y(bm_black, bore_prof, z_bore, segs=48, cap_start=True, cap_end=True)
    for f_bk in bm_black.faces:
        c_bk = f_bk.calc_center_median()
        if c_bk.y > 1.35 and math.hypot(c_bk.x, c_bk.z - z_bore) < 0.150:
            f_bk.material_index = 1

    finalize_obj(bm_vdark_lathe, "Breech_YokeShaft", col, "PaintedMetal_VeryDark", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=42.0, custom_uv_fn=_make_cyl_y_uv_fn(zb))
    finalize_obj(bm_coils, "Breech_GroovedDrum", col, "PaintedMetal_Darker", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=40.0, custom_uv_fn=_make_cyl_y_uv_fn(zb, u_scale=0.38, v_scale=0.38))
    finalize_obj(bm_trun_cap, "Breech_TrunnionHousings", col, "PaintedMetal_Darker", "breech", parent=root,
                 bevel_width=0.004, smooth_angle_deg=35.0)
    finalize_obj(bm_trun_steel, "Breech_TrunnionAxles", col, "Chrome", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=50.0, custom_uv_fn=_make_cyl_y_uv_fn(zb))
    bm_vdark.free()
    ob_bore = finalize_obj(bm_black, "Breech_SabotBore", col, "BlackMetal", "breech", parent=root,
                           bevel_width=0.0, smooth_angle_deg=35.0, custom_uv_fn=_make_cyl_y_uv_fn(z_bore))
    import bpy as _bpy_b
    mat_bm = _bpy_b.data.materials.get("BlackMattePlastic")
    if mat_bm:
        ob_bore.data.materials.append(mat_bm)
    finalize_obj(bm_emissive, "Breech_LaunchRingEmissive", col, "Emissive3", "breech", parent=root,
                 bevel_width=0.0, smooth_angle_deg=35.0, custom_uv_fn=_make_emissive_ring_uv_fn(z_bore))


def build_rear_prongs(sc, col, root, d):
    """Lowered twin rear capacitor boxes (h = 0.78 .. 1.63):
      - ONE-PIECE watertight manifold box hull per side (eliminates ALL 59-box split-shell physical V-grooves
        on inner walls, outer walls, and top/bottom frames — replaced by crisp Atlas4_Darker #3 seam decals!)
      - Simplified clean single chamfered 3D cylinder capacitor drum inside each top & bottom bay (hosting R3
        Atlas3_Darker #10 keyed circular decals instead of 4 nested 3D rings!)
      - Clean aft radiator pocket (Y = 5.10..5.76) with 8 unbroken 24-deg louvers + armored rear end-cap bumper
      - Clean underside breech manifold (Y = 3.54..4.48, zero overlap with Pedestal_Base's rear gusset!)"""
    bm_body = bmesh.new()
    bm_vdark = bmesh.new()
    bm_black = bmesh.new()
    bm_hw = bmesh.new()

    x_in, x_out = d["prong_x_in"], d["prong_x_out"]   # 0.54, 1.10
    pw = x_out - x_in                                 # 0.56 m
    px_c = 0.5 * (x_in + x_out)                       # 0.82 m
    h_bot, h_top = d["prong_h_bot"], d["prong_h_top"] # 0.78 .. 1.63
    ph = h_top - h_bot                                # 0.85 m
    pz_c = z_from_h(0.5 * (h_top + h_bot))
    well_d = 0.082
    h_well_top = h_top - well_d                       # 1.548 m
    h_well_bot = h_bot + well_d                       # 0.862 m
    rad_recess = 0.055

    # Exact grid stations for the one-piece watertight capacitor box hull:
    # Continues straight forward to exact body midpoint Y=2.50 (tangent & flush with R=1.246 drum at |X|=1.246!);
    # Bays: [3.66..4.37] (c=4.015), [4.45..5.16] (c=4.805), [5.24..5.95] (c=5.595); Radiator bay: [5.24..5.95]!
    ys_box = [d["prong_y_front"], 3.625, 3.66, 4.37, 4.45, 5.16, 5.24, 5.95, 6.02]
    zs_box = [z_from_h(h_bot), z_from_h(h_well_bot), z_from_h(h_well_top), z_from_h(h_top)]
    y_rad_start, y_rad_end = ys_box[6], ys_box[7]     # 5.24 .. 5.95
    rad_len = y_rad_end - y_rad_start
    rad_yc = 0.5 * (y_rad_start + y_rad_end)

    # Simple small recessed keypad deboss on right (-X) forward flank (Y=4.22 inside Zone 2 big panel, h=h_bore-0.045!)
    kp_yc = 4.22
    kp_zc = z_from_h(d["h_bore"] - 0.045)
    kp_deboss = (kp_yc - 0.078, kp_yc + 0.078, kp_zc - 0.130, kp_zc + 0.130, 0.009, 0.018)

    for sx in (-1.0, 1.0):
        # 1. ONE-PIECE WATERTIGHT MANIFOLD CAPACITOR BOX HULL (solid flat outer & inner flanks; rear 3rd bay carries
        #    boxed horizontal Atlas4_Darker seam-row decals on both sides instead of 3D louvers!)
        _add_onepiece_capacitor_box(
            bm_body, sx, x_in, x_out, ys_box, zs_box, well_d,
            keypad_deboss=(kp_deboss if sx < 0 else None),
        )

        # 2. SIMPLIFIED SINGLE CHAMFERED 3D CAPACITOR DRUMS ON TOP & BOTTOM (enlarged to fill 97% of 0.61 m bay width!)
        for is_top in (True, False):
            sgn = 1.0 if is_top else -1.0
            h_flr = h_well_top if is_top else h_well_bot
            for iy in range(3):
                yy = 4.015 + iy * 0.790
                # Dark recessed well floor liner
                add_box(bm_black, pw - 0.100, 0.702, 0.010, center=(sx * px_c, yy, z_from_h(h_flr + sgn * 0.005)))
                # ONE clean enlarged chamfered dark capacitor cylinder (D_base=0.592 m, D_face=0.564 m -> hosts D=0.540 m R3!)
                r_base, r_face = 0.296, 0.282
                r_bot_c = r_base if is_top else r_face
                r_top_c = r_face if is_top else r_base
                add_cyl_z(bm_vdark, r_bot_c, r_top_c, 0.056, center=(sx * px_c, yy, z_from_h(h_flr + sgn * 0.036)), segs=40)

        # 4. Solid Armored Rear End-Cap Bumper Flange (Y = 6.02 .. 6.246, flush with |X|=1.248 cell side & Y=6.246 back wall,
        #    stepping 3 cm proud on top, bottom & inner canyon flank!)
        bump_x_in = x_in - 0.030
        bump_x_out = min(1.248, x_out + 0.002)
        bump_len = d["prong_y_back"] - ys_box[-1]
        add_box(
            bm_body, bump_x_out - bump_x_in, bump_len, ph + 0.06,
            center=(sx * 0.5 * (bump_x_in + bump_x_out), d["prong_y_back"] - 0.5 * bump_len, pz_c),
        )

    # (Underside manifold box & transverse accumulator drum REMOVED — matches DoK source material cleanly so
    #  the curved bottom of the enlarged R=0.505 breech clamshell peeks 8 cm below the boxes in side ortho!)

    # Per-edge bevel weights: 8 mm on main box hulls & bumper, 2 mm on thin louvers & keypad deboss rim!
    bw_p = bm_body.edges.layers.float.new("bevel_weight_edge")
    for e in bm_body.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(32.0):
            mid = 0.5 * (e.verts[0].co + e.verts[1].co)
            in_kp_deboss = (mid.x < -(x_out - 0.025)) and (4.11 < mid.y < 4.33) and (kp_zc - 0.15 < mid.z < kp_zc + 0.15)
            min_adj = min(le.calc_length() for v in e.verts for le in v.link_edges)
            if in_kp_deboss:
                e[bw_p] = 0.25
            else:
                e[bw_p] = 1.0 if min_adj > 0.020 else 0.25
    finalize_obj(bm_body, "Prongs_Hull", col, "PaintedMetal_VeryDark", "prongs", parent=root,
                 bevel_width=0.008, bevel_limit_method='WEIGHT')
    finalize_obj(bm_vdark, "Prongs_DrumsAndFins", col, "PaintedMetal_VeryDark", "prongs", parent=root, bevel_width=0.003)
    finalize_obj(bm_black, "Prongs_ShadowCavities", col, "BlackMetal", "prongs", parent=root, bevel_width=0.0)
    bm_hw.free()
    # (Flush interactive terminal control panel `TerminalPanel_R_section_1` + `detector_terminal_1` is built in build_decals.py!)
