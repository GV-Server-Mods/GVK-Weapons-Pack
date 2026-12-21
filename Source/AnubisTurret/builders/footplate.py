"""The Anubis's footplate as built: the plate (build_plate) with the armour shrouds on its prow and its tail (shroud),
in the order the booleans and the decals need. The shrouds are joined before the plain surface is taken, so lines
drape over them; their vents are cut after, as the dark faces are sunk and raised, the dark slabs carried up onto
them. The terminal's recess is cut into the tail's top after the vents, and its mouth cuts the lines off as a dark
face's does. The underside's field (underside) is cut beside the conveyor port's pocket; its
lines and decals go on last.
"""
from build_plate import (Footprint, Plate, Surface, build_channel, build_pads, build_plate_mesh, build_port_pocket,
                         build_recesses, dark_patches, plate_decals, recess_holes, ring_face, surface_tree)
from decals import Decals
from shroud import (build_shroud, build_vent, capped, prow_shroud, shroud_decals, slab_borders, tail_shroud,
                    tail_terminal)
from terminal import build_terminal
from underside import build_field, under_panels, underside_decals


def build_footplate(col, parent, foot: Footprint) -> Plate:
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    if foot.channel:
        build_channel(plate_ob, foot, col, parent)
    build_port_pocket(plate_ob)
    panels = under_panels(plate)
    build_field(plate_ob, plate, panels)
    prow, tail = prow_shroud(plate), tail_shroud(plate)
    for shroud in (prow, tail):
        build_shroud(plate_ob, shroud)
    plain = surface_tree(plate_ob)
    for shroud in (prow, tail):
        build_vent(plate_ob, shroud)
    terminal = tail_terminal(tail)
    build_terminal(plate_ob, terminal, col, parent, after=tail.name + "Shroud")
    borders = slab_borders(prow, tail)
    ring, patches = ring_face(plate), capped(dark_patches(plate, borders), [prow, tail])
    build_recesses(plate_ob, [ring])
    build_pads(plate_ob, patches)
    dec = Decals(holes=recess_holes([ring] + [face for patch in patches for face in patch]) + (terminal.hole(),))
    surface = Surface(plain, surface_tree(plate_ob))
    plate_decals(plate, surface, dec, foot, borders)
    shroud_decals(dec, surface, prow, tail, borders)
    underside_decals(dec, panels)
    dec.finish("Plate_", col, parent)
    return plate
