"""The nose: a light block in the hull's opening, the gun housing in front of it, black end caps, a camera and a guard bar
beside it, and the small gun under it.

Metres, drawn where the concept has it; the public functions hand each piece over lifted by NOSE_LIFT. gun_yoke() turns and
gun_cradle() tilts in it; the rest never moves.
"""
import math

import bmesh
from mathutils import Matrix, Vector

from common import BLACK, GLASS, HULL, PLASTIC, UNDER, Part, Point3, chamfered, inset, shrink, subtract
from drone_hull import shoulder_z
from drone_size import BARREL_Z, CORNER, HALF_SPAN, MIRROR, MUZZLE, NOSE_LIFT, NOTCH, TURRET

SLOT, SLOT_EDGE = 0.008, 0.005      # the dark slot between block and housing; its dark band on the housing's sides, which shows it from beside
ROOF_SLOT = 0.011                   # it looks as wide as the sides from where the drone is seen
ROOF_FRONT = (0.906, 0.2088)        # y and z where the block's roof stops at the housing
WALL_Y = 0.974                      # the block's upright front, either side of the housing
DRUM_BACK, DRUM_FRONT, DRUM_LOW, DRUM_HALF = ROOF_FRONT[0] + ROOF_SLOT, 1.140, -0.105, 0.1395
DRUM_FOOT = ((-0.006, 0.0), (0.010, 0.008), (0.010, 0.022), (0.0, 0.052))        # its flared lower lip: out from the wall, up from the bottom
DRUM_ROOF = ((DRUM_BACK, 0.2045), (0.985, 0.164), (1.045, 0.127), (1.090, 0.097), (1.150, 0.052))        # y and z along the middle

PIN_Z = BARREL_Z - NOSE_LIFT        # the gun's tilting axis before the lift


def _lifted(part: Part) -> Part:
    raised = Part()
    raised.add(part, Matrix.Translation((0, 0, NOSE_LIFT)))
    return raised


def nose_mount() -> Part:
    """Everything on the nose that stays still."""
    part = Part()
    part.add(_block())
    _groove(part)
    part.add(_drum())
    _floor(part)
    _camera(part)
    for matrix in (None, MIRROR):
        part.add(_end_cap(), matrix)
    _guard(part)
    _radome_fairing(part)
    return _lifted(part)


SLOT_X, FOOT_X = DRUM_HALF + SLOT, DRUM_HALF + SLOT + 0.0105        # the slot's outer wall, and where it opens round the housing's flared foot
BACK = 0.9475                       # the block's wide front is this thick: from here to WALL_Y
CHEEK, CHEEK_FOOT = (0.1632, 0.790), (0.284, WALL_Y)        # the cheek's outer edge from above: straight from the roof's rear corner to the end cap
CHEEK_BACK = CHEEK[0] + (CHEEK_FOOT[0] - CHEEK[0]) * (BACK - CHEEK[1]) / (CHEEK_FOOT[1] - CHEEK[1])          # and where that edge passes BACK
BLOCK = {                           # the right half of the nose block; a b t q its flat cheek, b c t its leaning front
    "a": (0.1511, 0.790, 0.256), "b": (SLOT_X, *ROOF_FRONT), "q": (*CHEEK, 0.2391), "t": (*CHEEK_FOOT, -0.0125),
    "o": (*CHEEK, -0.112), "g": (*CHEEK_FOOT, -0.112), "h": (0.255, WALL_Y, -0.138),
    "k": (0.205, WALL_Y, -0.138), "m": (0.170, WALL_Y, -0.112),                                             # cut up in the middle, over the gun's ring
    "G": (CHEEK_BACK, BACK, -0.112), "H": (CHEEK_BACK - 0.029, BACK, -0.138),
    "c": (SLOT_X, WALL_Y, 0.014), "d": (SLOT_X, WALL_Y, -0.043), "f": (FOOT_X, WALL_Y, -0.076), "n": (FOOT_X, WALL_Y, -0.112)}        # down the slot
BLOCK |= {name.upper(): (x, BACK, z) for name, (x, _, z) in BLOCK.items() if name in "km"}
BLOCK |= {name.upper(): (x, ROOF_FRONT[0], z) for name, (x, _, z) in BLOCK.items() if name in "dfn"}
BLOCK_ACROSS = ("ab", "bDFN", "NnmMGo", "oqa")        # faces from side to side, by their right-hand corners
BLOCK_SIDE = ("abtq", "bct", "cdfnmkhgt", "qtgGo", "bcdD", "dfFD", "fnNF", "gGHh", "hHKk", "kKMm", "MKHG")
BLOCK_SLOT, BLOCK_HIDDEN = ("bDFN", "bcdD", "dfFD", "fnNF"), ("MKHG", "oqa", "NnmMGo", "qtgGo")


def _block() -> Part:
    """The solid that fills the hull's opening: a roof on from the nose, one flat cheek a side that widens down to the end cap,
    a front that leans, then stands upright, and a bay in it for the housing, the slot's width clear all round."""
    part = Part()
    right = {name: part.bm.verts.new(corner) for name, corner in BLOCK.items()}
    left = {name: part.bm.verts.new((-x, y, z)) for name, (x, y, z) in BLOCK.items()}
    made = [(names, part.bm.faces.new([right[n] for n in names] + [left[n] for n in reversed(names)])) for names in BLOCK_ACROSS]
    made += [(names, part.bm.faces.new([half[n] for n in names])) for half in (right, left) for names in BLOCK_SIDE]
    bmesh.ops.recalc_face_normals(part.bm, faces=[face for _, face in made])
    for names, face in made:
        face.material_index = part.slot(BLACK if names in BLOCK_SLOT else UNDER if names in BLOCK_HIDDEN else PLASTIC)
    part.turned([face for names, face in made if names in BLOCK_HIDDEN[:2]])          # out of sight, no bevels
    return part


def _groove(part: Part) -> None:
    """The black floor of the groove between hull and block: behind the roof, down each cheek, and along the hull's front edge."""
    (x0, y0), (x1, y1), _ = NOTCH
    inward = Vector((y0 - y1, x1 - x0)).normalized() * 0.030
    deep, thick = 0.022, 0.040
    for side in (1, -1):
        plan = [(x0 + 0.003, y0 - 0.003), (x1 + 0.003, y1 - 0.003), (x1 + inward.x, y1 - 0.003), (x0 + inward.x, y0 + inward.y)]
        tops = [(side * x, y, shoulder_z(x, y) - NOSE_LIFT - deep) for x, y in plan]
        part.turned(part.loft([[(x, y, z - thick) for x, y, z in tops], tops], BLACK))
        rim = [(0.200, -0.016), (0.2885, -0.019), (0.2885, -0.112), (0.257, -0.141), (0.200, -0.141)]
        part.turned(part.loft([[(side * x, y, z) for x, z in rim] for y in (0.938, 0.9478)], BLACK))
    part.turned(part.box((-x0, y0 - 0.005, 0.180), (x0, y0 + 0.014, 0.226), BLACK))


def _floor(part: Part) -> None:
    """The dark plate that closes the housing underneath; the gun's ring turns against it."""
    wall, _ = _drum_plan()
    edge = [place - out * 0.003 for place, out in zip(wall, _outward(wall)) if place.y > WALL_Y + 0.010]
    half = [(FOOT_X - 0.0015, ROOF_FRONT[0] + 0.001), (FOOT_X - 0.0015, WALL_Y - 0.004), (DRUM_HALF - 0.003, WALL_Y - 0.004), *((p.x, p.y) for p in edge)]
    part.prism([(x, y, -0.1145) for x, y in half + [(-x, y) for x, y in reversed(half)]], (0, 0, 0.0105), UNDER)


def _roof(y: float) -> float:
    """The drum's height along its middle."""
    for (a, low), (b, high) in zip(DRUM_ROOF, DRUM_ROOF[1:]):
        if y <= b:
            break
    return low + (high - low) * (y - a) / (b - a)


def _outward(places: list[Vector]) -> list[Vector]:
    """Which way each corner of a right-hand outline faces, back to front."""
    sides = [Vector((b.y - a.y, a.x - b.x)).normalized() for a, b in zip(places, places[1:])]
    return [Vector((1, 0)), *((a + b).normalized() for a, b in zip(sides, sides[1:])), (sides[-1] + Vector((0, 1))).normalized()]


def _drum_plan() -> tuple[list[Vector], list[float]]:
    """The cover's right side seen from above, back to front, and how round its top edge is there: hardly at the back, softly at the nose."""
    middle, power = 0.985, 2.5
    curve = [Vector((DRUM_HALF * math.cos(a) ** (2 / power), middle + (DRUM_FRONT - middle) * math.sin(a) ** (2 / power)))
             for a in (math.radians(d) for d in (8, 24, 40, 54, 68, 82))]
    plan = [Vector((DRUM_HALF, DRUM_BACK)), Vector((DRUM_HALF, 0.982)), *curve]
    return plan, [0.007 + 0.043 * max(0.0, (p.y - DRUM_BACK) / (DRUM_FRONT - DRUM_BACK)) ** 1.3 for p in plan]


def _drum() -> Part:
    """The motor cover in front of the collar: its roof falls steeply to a round front, its foot flares out over the gun."""
    part = Part()
    wall, rounds = _drum_plan()
    wall_out = _outward(wall)
    tops = [_roof((place - out * r).y) for place, out, r in zip(wall, wall_out, rounds)]

    def both(points: list[Point3]) -> list[Point3]:
        return points + [(-x, y, z) for x, y, z in reversed(points)]

    def rounded(angle: float) -> list[Point3]:
        return both([(*(place - out * r * (1 - math.cos(angle))), top - r * (1 - math.sin(angle)))
                     for place, out, r, top in zip(wall, wall_out, rounds, tops)])
    rings = [both([(*(place + out * by), DRUM_LOW + up) for place, out in zip(wall, wall_out)]) for by, up in DRUM_FOOT]
    rings.append(both([(*place, top - r - 0.050) for place, r, top in zip(wall, rounds, tops)]))
    rings += [rounded(math.radians(22.5 * k)) for k in range(5)]
    loops = [[part.bm.verts.new(p) for p in ring] for ring in rings]
    count = len(loops[0])
    top, back = loops[-1], [ring[0] for ring in loops] + [ring[-1] for ring in reversed(loops)]
    faces = [part.bm.faces.new((a[k], a[k + 1], b[k + 1], b[k])) for a, b in zip(loops, loops[1:]) for k in range(count - 1)]
    faces += [part.bm.faces.new((top[k], top[k + 1], top[count - 2 - k], top[count - 1 - k])) for k in range(count // 2 - 1)]
    faces += [part.bm.faces.new(loops[0][::-1]), part.bm.faces.new(back)]
    bmesh.ops.recalc_face_normals(part.bm, faces=faces)
    for face in faces:
        face.material_index = part.slot(PLASTIC)
    faces[-1].material_index = part.slot(BLACK)         # its back, down in the slot
    _slot_band(part)
    return part


def _front(z: float) -> float:
    """How far forward the block's front stands at a height."""
    (_, top_y, top_z), (_, fold_y, fold_z) = BLOCK["b"], BLOCK["c"]
    return fold_y + (top_y - fold_y) * max(0.0, z - fold_z) / (top_z - fold_z)


def _slot_band(part: Part) -> None:
    """Blacken the housing's sides a little way ahead of the block, so the slot shows from the side as it does from the front."""
    fold, top = (Vector((0, _front(z) + SLOT_EDGE, z)) for z in (BLOCK["c"][2], BLOCK["b"][2]))
    lean = Vector((1, 0, 0)).cross(top - fold)
    for way, high in ((lean, True), (Vector((0, 1, 0)), False)):
        walls = [f for f in part.bm.faces if _beside(f) and (max(v.co.z for v in f.verts) > fold.z if high else min(v.co.z for v in f.verts) < fold.z)]
        rim = {e for f in walls for e in f.edges} | {v for f in walls for v in f.verts}
        bmesh.ops.bisect_plane(part.bm, geom=[*walls, *rim], plane_co=fold, plane_no=way, dist=1e-5)
    for face in part.bm.faces:
        middle = face.calc_center_median()
        if _beside(face) and middle.y < _front(middle.z) + SLOT_EDGE:
            face.material_index = part.slot(BLACK)


def _beside(face: bmesh.types.BMFace) -> bool:
    """One of the housing's outer strips, back where the block stands beside it: its side, its soft upper edge or its foot."""
    return abs(face.calc_center_median().x) > DRUM_HALF - 0.012 and min(v.co.y for v in face.verts) < WALL_Y + SLOT_EDGE


CAMERA_X, CAMERA_Z, CAMERA_FRONT = 0.348, 0.105, 0.929         # its middle: just clear of the nose block's cheek
CAMERA_HALF, HOOD = (0.075, 0.041), 0.007    # half its width and height; how much bigger the hood is all round


def _camera(part: Part) -> None:
    """The camera on the right shoulder: a black box in a light hood, sunk into the hull's slope up to its last few centimetres."""
    (half, tall), x, z, front = CAMERA_HALF, CAMERA_X, CAMERA_Z, CAMERA_FRONT

    def section(grow: float, cut: float) -> list[tuple[float, float]]:
        return chamfered(x - half - grow, z - tall - grow, x + half + grow, z + tall + grow, cut)
    hood = section(HOOD, 0.015)
    part.loft([[(a, y, b - (down if b > z else 0.0)) for a, b in hood] for y, down in ((front - 0.309, 0.042), (front - 0.179, 0.0), (front - 0.054, 0.0))], PLASTIC)
    body = section(0.0, 0.012)
    part.turned(part.loft([[(a, y, b) for a, b in ring] for y, ring in ((front - 0.079, body), (front - 0.009, body), (front, shrink(body, 0.009)))], BLACK))
    glass, lens = front - 0.003, x - 0.018
    part.lathe((lens, glass, z), (0, 1, 0), ((0, 0.033, UNDER), (0.014, 0.033, UNDER), (0.017, 0.030, UNDER), (0.017, 0.0255, BLACK), (0.008, 0.0235, GLASS)), sides=16)
    part.lathe((x + 0.045, glass, z + 0.014), (0, 1, 0), ((0, 0.012, UNDER), (0.007, 0.012, UNDER), (0.009, 0.010, UNDER), (0.009, 0.0075, GLASS)), sides=10)


CAP_CORNER = [Vector((x, z)) * HALF_SPAN for x, z in CORNER]
CAP_EDGE = shrink([tuple(p) for p in CAP_CORNER], 0.005)
CAP_YS = (0.930, 1.068, 1.096)      # inside the hull, where the chamfer starts, the front rim
CAP_CHAMFERS = (0.030, 0.022, 0.030, 0.022)      # below, outside, above, inside: the same above and below, so the face stays isosceles
CAP_RIM, CAP_DEPTH = 0.006, 0.012
PORTS, PORT_R, PORT_SIDES = ((0.355, -0.088), (0.355, -0.158), (0.417, -0.123)), 0.0150, 12


def _end_cap() -> Part:
    """The right wing root's black end block: the root's own section carried straight on, its three ports in a sunk panel.

    An isosceles triangle lying on its side: tall by the gun, its tip cut off at the leading edge's height, as measured off the concept.
    """
    back, edge, front = CAP_YS
    face = inset(CAP_EDGE, CAP_CHAMFERS)
    block = Part()
    skin = block.loft([[(x, y, z) for x, z in ring] for y, ring in ((back, CAP_EDGE), (edge, CAP_EDGE), (front, face))], BLACK)
    for k in range(len(face)):          # the wide bevels, worn lighter than the block as in the concept
        skin[len(face) + k].material_index = block.slot(HULL if k == 2 else UNDER)
    block.turned(skin)
    panel = front - CAP_DEPTH
    cutter = Part()
    cutter.prism([(x, panel, z) for x, z in shrink(face, CAP_RIM)], (0, 0.050, 0), BLACK)
    for x, z in PORTS:
        cutter.rod((x, panel - 0.034, z), (x, panel + 0.010, z), PORT_R, BLACK, sides=PORT_SIDES)
    block = subtract(block, cutter)
    for x, z in PORTS:
        lip = ((-0.002, PORT_R + 0.006, UNDER), (0.006, PORT_R + 0.005, UNDER), (0.006, PORT_R - 0.0025, UNDER), (-0.004, PORT_R - 0.0025, UNDER))
        block.lathe((x, panel, z), (0, 1, 0), lip, sides=PORT_SIDES, caps=False)
    return block


GUARD_R, GUARD_SIDES = 0.032, 16


def _bend(before: Vector, corner: Vector, after: Vector, radius: float, steps: int = 4) -> list[Vector]:
    """A pipe bend: the arc that rounds a corner off at the given radius."""
    back, ahead = (before - corner).normalized(), (after - corner).normalized()
    half = back.angle(ahead) / 2
    middle = corner + (back + ahead).normalized() * (radius / math.sin(half))
    start, stop = (corner + way * (radius / math.tan(half)) - middle for way in (back, ahead))
    return [middle + start.slerp(stop, k / (steps - 1)) * radius for k in range(steps)]


def _guard(part: Part) -> None:
    """The guard bar round the drum, one round tube: straight forward out of the collar's face, then up and in to its level front."""
    foot_x, foot_z = 0.227, -0.098
    foot, low, high = (Vector(p) for p in ((foot_x, WALL_Y - 0.010, foot_z), (foot_x, 1.150, foot_z), (0.150, 1.332, 0.027)))
    right = [foot, *_bend(foot, low, high, 0.075), *_bend(low, high, Vector((-high.x, high.y, high.z)), 0.085)]
    path = right + [Vector((-p.x, p.y, p.z)) for p in reversed(right)]
    turns = [2 * math.pi * k / GUARD_SIDES for k in range(GUARD_SIDES)]
    rings = []
    for i, place in enumerate(path):
        ahead = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        side = ahead.cross(Vector((0, 0, 1))).normalized()
        up = side.cross(ahead)
        rings.append([place + (side * math.cos(a) + up * math.sin(a)) * GUARD_R for a in turns])
    part.loft(rings, HULL)
    for way in (1, -1):                 # a round collar where it meets the wall
        part.lathe((way * foot_x, WALL_Y - 0.004, foot_z), (0, 1, 0), ((0, 0.040, UNDER), (0.016, 0.038, UNDER)), sides=16)


RADOME_Y, RADOME_R = 0.770, 0.114
RADOME_SEAM, RADOME_DEEP = -0.298, 0.118            # where it leaves the chin, and how far its tip hangs below that
FAIRING = ((-0.105, (0.175, 0.300, 0.850), 0.060), (-0.240, (0.122, 0.540, 0.890), 0.048), (-0.290, (0.121, 0.639, 0.891), 0.047),
           (-0.298, (0.116, 0.645, 0.886), 0.045))       # height; half width, back and front; cut corners


def _radome_fairing(part: Part) -> None:
    """The faceted chin the radome sits in: it grows out of the belly's ridge and narrows to pass between the bay's rails."""
    rings = [[(x, y, z) for x, y in chamfered(-half, back, half, front, corner)] for z, (half, back, front), corner in FAIRING]
    fairing, well = Part(), Part()
    fairing.loft(rings, UNDER)
    well.rod((0, RADOME_Y, RADOME_SEAM - 0.05), (0, RADOME_Y, RADOME_SEAM + 0.030), RADOME_R + 0.0025, BLACK, sides=20)
    fairing.turned(fairing.bm.faces)
    part.add(subtract(fairing, well))


def radome() -> Part:
    """One smooth white shell, its rim sunk in the chin."""
    part, power = Part(), 2.3
    shell = [(-0.060, RADOME_R - 0.004, PLASTIC), (0.0, RADOME_R, PLASTIC)]
    for k in range(1, 7):
        down = math.sin(math.radians(90 * k / 6.4))
        shell.append((RADOME_DEEP * down, RADOME_R * (1 - down ** power) ** (1 / power), PLASTIC))
    part.lathe((0, RADOME_Y, RADOME_SEAM), (0, 0, -1), shell, sides=20)
    return _lifted(part)


ARM_IN, ARM_OUT = 0.068, 0.098              # the yoke's arms, sideways; pins and all pass between the bay's door rails
CROWN = -0.145                              # the underside of the plate the arms hang from
PIVOT_R = 0.046                             # the arms' round ends, which carry the gun


def gun_yoke() -> Part:
    """What turns under the drum: a ring, a crown and two arms down to the gun's pivots."""
    part = Part()
    y = TURRET.y
    part.lathe((0, y, -0.1155), (0, 0, -1), ((0, 0.100, UNDER), (0.011, 0.100, UNDER), (0.011, 0.092, BLACK), (0.020, 0.092, BLACK)), sides=14)
    plan = chamfered(-0.104, -0.066, 0.104, 0.092, 0.009)
    part.turned(part.loft([[(x, y + a, z) for x, a in (shrink(plan, by) if by else plan)]
                           for z, by in ((CROWN, 0.006), (CROWN + 0.006, 0.0), (CROWN + 0.020, 0.0))], UNDER))
    for matrix in (None, MIRROR):
        part.add(_arm(), matrix)
    return _lifted(part)


def _arm() -> Part:
    """The right arm, as on the Sentinel but hanging: broad at the crown, closing to a round boss the gun's pin sits in."""
    y, arm = TURRET.y, Part()
    boss = [(PIVOT_R * math.cos(a), PIN_Z + PIVOT_R * math.sin(a)) for a in (math.radians(186 + 21 * k) for k in range(9))]
    outline = [(-0.060, CROWN + 0.006), *boss, (0.058, CROWN + 0.006)]
    arm.prism([(ARM_IN, y + a, z) for a, z in outline], (ARM_OUT - ARM_IN, 0, 0), UNDER)
    pin = ((0, 0.041, HULL), (0.010, 0.039, HULL), (0.012, 0.0345, BLACK), (0.008, 0.0325, UNDER))
    arm.lathe((ARM_OUT - 0.002, y, PIN_Z), (1, 0, 0), pin, sides=12)
    arm.rod((ARM_OUT + 0.007, y, PIN_Z), (ARM_OUT + 0.017, y, PIN_Z), 0.0215, HULL, sides=6, flats=True)
    return arm


def tilt_matrix(down_deg: float) -> Matrix:
    """The gun turned down about its pins."""
    pivot = Matrix.Translation((0, TURRET.y, BARREL_Z))
    return pivot @ Matrix.Rotation(math.radians(-down_deg), 4, 'X') @ pivot.inverted()


def gun_cradle() -> Part:
    """The gun between the arms, tilting on its pins: gear case, drive motor, and the round drum the six barrels come out of."""
    part, y = Part(), TURRET.y
    case = chamfered(-0.054, -0.052, 0.054, 0.052, 0.020)
    part.turned(part.loft([[(x, y + a, PIN_Z + z) for x, z in (shrink(case, by) if by else case)]
                           for a, by in ((-0.050, 0.008), (-0.042, 0.0), (0.050, 0.0))], BLACK))
    part.turned(part.loft([[(x, y + a, z) for x, a in chamfered(-0.040, -0.036, 0.014, 0.010, 0.006)] for z in (PIN_Z + 0.040, PIN_Z + 0.062)], UNDER))
    for side in (1, -1):
        part.lathe((side * 0.052, y, PIN_Z), (side, 0, 0), ((0, 0.041, UNDER), (0.012, 0.041, UNDER)), sides=12)
    part.lathe((0, y - 0.048, PIN_Z), (0, -1, 0), ((0, 0.040, UNDER), (0.008, 0.038, BLACK), (0.018, 0.032, BLACK), (0.021, 0.024, UNDER)), sides=12)
    profile = ((0, 0.055, UNDER), (0.007, 0.063, UNDER), (0.056, 0.063, UNDER), (0.058, 0.0595, HULL), (0.072, 0.058, HULL), (0.072, 0.0567, BLACK),
               (0.062, 0.0560, BLACK))
    part.lathe((0, y + 0.046, PIN_Z), (0, 1, 0), profile, sides=14)
    _barrels(part, y + 0.100)
    return _lifted(part)


def _barrels(part: Part, start: float) -> None:
    """Six barrels in a cluster, held by a heavy clamp at the muzzle."""
    end, ring = MUZZLE.y, 0.0365
    part.rod((0, start, PIN_Z), (0, end - 0.050, PIN_Z), 0.0215, BLACK, sides=6)            # the spindle they turn on
    for k in range(6):
        a = math.pi * (k + 0.5) / 3
        x, z = ring * math.cos(a), PIN_Z + ring * math.sin(a)
        length = end - start
        part.lathe((x, start, z), (0, 1, 0), ((0, 0.0172, BLACK), (length, 0.0160, UNDER), (length, 0.0095, BLACK), (length - 0.016, 0.0080, BLACK)), sides=6)
    part.lathe((0, end - 0.112, PIN_Z), (0, 1, 0), ((0, 0.057, UNDER), (0.020, 0.057, BLACK), (0.033, 0.063, BLACK), (0.091, 0.063, BLACK), (0.098, 0.056, UNDER)), sides=14)
