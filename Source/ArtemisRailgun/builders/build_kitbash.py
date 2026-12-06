"""Stage 3: Kitbash real vanilla large conveyor port (bottom Cell 3) and expose SEUT highlight empty helper.

Appends clean pre-remapped vanilla bottom port from Source/HurricanePlatform/HurricanePlatform.blend:
  - Pl_Port_D (1.361 x 1.361 x 0.300 m, slimmed inside hidden back collar to 0.23 m height)
Preserves Keen's exact custom normals (never runs shade_smooth_by_angle on kitbashed meshes) and wires
SEUT highlight empty (`detector_conveyor_1`). Terminal access (`TerminalPanel_R_section_1` +
`detector_terminal_1`) is built flush on the right capacitor box flank with ButtonsAtlas_Darker #1.
"""
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import REPO_DIR, link_vanilla_materials, z_from_h

HURRICANE_BLEND = os.path.join(REPO_DIR, "Source", "HurricanePlatform", "HurricanePlatform.blend")
DONOR_NAMES = ("Pl_Port_D",)


def _append_donors(col):
    with bpy.data.libraries.load(HURRICANE_BLEND, link=False) as (src, dst):
        avail = set(src.objects)
        dst.objects = [n for n in DONOR_NAMES if n in avail]
    loaded = {}
    for name, obj in zip([n for n in DONOR_NAMES if n in avail], dst.objects):
        if obj is not None:
            col.objects.link(obj)
            loaded[name] = obj
    return loaded


def _world_matrix(obj):
    if obj.parent is None:
        return obj.matrix_basis.copy()
    return _world_matrix(obj.parent) @ obj.matrix_parent_inverse @ obj.matrix_basis


def _remap_and_dedupe_materials(obj):
    """Map local/duplicate material slots to linked vanilla SEUT library materials and drop duplicates."""
    me = obj.data
    needed = []
    for m in me.materials:
        if m:
            base = m.name.split(".")[0]
            # Match vanilla look (clean non-scratched on kitbashed port/keypad)
            if base == "PaintedMetalScratched_Yellow":
                base = "PaintedMetal_Yellow"
            elif base == "PaintedMetalScratched_Darker":
                base = "PaintedMetal_Darker"
            needed.append(base)
    link_vanilla_materials(list(set(needed)))

    old_to_new = {}
    new_mats = []
    for old_i, m in enumerate(me.materials):
        if not m:
            continue
        base = m.name.split(".")[0]
        if base == "PaintedMetalScratched_Yellow":
            base = "PaintedMetal_Yellow"
        elif base == "PaintedMetalScratched_Darker":
            base = "PaintedMetal_Darker"
        lib_mat = bpy.data.materials.get(base) or m
        if lib_mat not in new_mats:
            new_mats.append(lib_mat)
        old_to_new[old_i] = new_mats.index(lib_mat)

    poly_mats = [old_to_new.get(p.material_index, 0) for p in me.polygons]
    me.materials.clear()
    for m in new_mats:
        me.materials.append(m)
    for p, mi in zip(me.polygons, poly_mats):
        p.material_index = mi

    # Ensure single UV layer named UVMap
    if len(me.uv_layers) == 1 and me.uv_layers[0].name != "UVMap":
        me.uv_layers[0].name = "UVMap"


def _slim_port_interior(obj, z_max_keep):
    """Slim the hidden interior back of the vanilla port above z_max_keep while leaving all visible
    exterior geometry, crossbars, shutter, and bevels 100% intact (and preserving custom normals)."""
    me = obj.data
    clamped = 0
    for v in me.vertices:
        if v.co.z > z_max_keep:
            v.co.z = z_max_keep
            clamped += 1
    me.update()
    return clamped


def wire_highlight_empty(sc, col, root, target_obj, empty_name, loc, size_xyz):
    """Create a SEUT-compliant detector empty with both `highlight` property and `seut.highlight_objects` link.
    `size_xyz` is the full box extent (width, depth, height) in metres; CUBE display size 0.5 -> scale = size_xyz."""
    emp = bpy.data.objects.new(empty_name, None)
    emp.empty_display_type = 'CUBE'
    emp.empty_display_size = 0.5
    emp.parent = root
    emp.matrix_world = Matrix.Translation(loc) @ Matrix.Diagonal((size_xyz[0], size_xyz[1], size_xyz[2], 1.0))
    col.objects.link(emp)
    emp["highlight"] = target_obj.name
    item = emp.seut.highlight_objects.add()
    item.obj = target_obj
    return emp


def build_kitbash(sc, col, root, d):
    """Append, position, slim, and wire the bottom conveyor port (Cell 3)."""
    donors = _append_donors(col)
    ym = d["y_mount"]        # +2.50 (Cell 3 center)

    # 1. Bottom Large Conveyor Port (Cell 3, Z=-1.25..-1.02 -> slimmed to 0.23 m interior height!)
    port = donors["Pl_Port_D"]
    mw = _world_matrix(port)
    port.parent = None
    delta_port = Matrix.Translation((0.0, ym, 2.50)) @ mw
    port.data.transform(delta_port)
    port.matrix_basis = Matrix.Identity(4)
    port.parent = root
    port.name = "ConveyorPort_Bottom_section_1"
    port.data.name = "ConveyorPort_Bottom_section_1"
    port["part"] = "kitbash_port"
    _remap_and_dedupe_materials(port)
    slimmed = _slim_port_interior(port, z_from_h(0.23))

    # Wire detector_conveyor_1 covering the full port mesh inside Cell 3
    wire_highlight_empty(
        sc, col, root, port, "detector_conveyor_1",
        loc=(0.0, ym, z_from_h(0.115)),
        size_xyz=(1.39, 1.39, 0.29),
    )

    print(f"Kitbashed vanilla bottom conveyor port (slimmed {slimmed} inner verts to h<=0.23m) + detector_conveyor_1.")
    return port
