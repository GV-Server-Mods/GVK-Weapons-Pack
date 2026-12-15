"""The Apollo's footplate as built: the plate (build_plate) with the armour shroud on its prow (shroud), in the order
the booleans and the decals need. The shroud is joined before the plain surface is taken, so lines drape over it;
its vent is cut after, as the dark faces are sunk and raised.
"""
from build_plate import (Footprint, Plate, Surface, build_channel, build_pads, build_plate_mesh, build_recesses,
                         dark_patches, plate_decals, recess_holes, ring_face, surface_tree)
from decals import Decals
from shroud import build_shroud, build_vent, make_shroud, shroud_decals


def build_footplate(col, parent, foot: Footprint) -> Plate:
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    if foot.channel:
        build_channel(plate_ob, foot, col, parent)
    shroud = make_shroud(plate)
    build_shroud(plate_ob, shroud)
    plain = surface_tree(plate_ob)
    build_vent(plate_ob, shroud)
    ring, patches = ring_face(plate), dark_patches(plate)
    build_recesses(plate_ob, [ring])
    build_pads(plate_ob, patches)
    dec = Decals(holes=recess_holes([ring] + [face for patch in patches for face in patch]))
    surface = Surface(plain, surface_tree(plate_ob))
    plate_decals(plate, surface, dec, foot)
    shroud_decals(dec, surface, shroud)
    dec.finish("Plate_", col, parent)
    return plate
