"""Bring the Artemis gun into the Apollo scene and split it between the turret's parts.

The Artemis pre-freeze objects (live Bevel/WeightedNormal modifiers, vanilla materials) are appended, lifted by
Z_BORE and parented:
  - elevation: barrel, emissive rails and the whole coaxial breech (it pitches on the Artemis trunnion axles);
  - azimuth: the split drum (gunhouse), rear capacitor/fan booms, trunnion bearing housings, top sensor;
  - base: the slimmed vanilla bottom conveyor port and its detector (moved down to the new mount face).
Decal objects are split per face: faces in the central channel above the channel floor ride the elevation part.
The Artemis pedestal, the breech saddle post (the breech now hangs on its trunnions), and the subpart-borne
keypad and detectors are dropped; stage 2 puts the interaction points on the base.
"""
import bpy
import bmesh
from mathutils import Matrix
from common import ARTEMIS_BLEND, Z_BORE, Z_BOTTOM

ELEV = ["Barrel_EmissiveRails", "Barrel_ThreeBlades", "Breech_Coupler", "Breech_DorsalCore",
        "Breech_GroovedDrum", "Breech_LaunchRingEmissive", "Breech_RearCap", "Breech_SabotBore",
        "Breech_YokeShaft", "Breech_TrunnionAxles"]
AZ = ["Receiver_ArmorTrim", "Receiver_Core", "Receiver_Cowls", "Receiver_SensorAperture", "Receiver_SensorHoods",
      "Receiver_SensorHousing", "Receiver_SensorScanner", "Receiver_SensorYoke", "Receiver_ShadowRecesses",
      "Receiver_ShinyHardware", "Prongs_DrumsAndFins", "Prongs_Hull", "Prongs_ShadowCavities",
      "Breech_TrunnionHousings", "AmmoHatch_L_section_1"]
BASE = ["ConveyorPort_Bottom_section_1", "detector_conveyor_1"]
DECALS = ["Decals_BoxPanelLines", "Decals_DarkPortsBoltsVents", "Decals_DrumPanelsAndBolts", "Decals_DrumSeams",
          "Decals_StencilsAndSigns", "Decals_WarningsAndLugBolts"]
ROOT = "GVK_ArtemisRailgun"
CHANNEL_X = 0.535       # drum channel half-width is 0.54; blades reach 0.53
CHANNEL_FLOOR_Z = -0.70  # Artemis coords: breech bottom -0.51, channel floor discs from -0.905 down
PEDESTAL_Z = -1.07       # Artemis coords: below the drum bottom (-1.06) is the dropped Artemis pedestal


def _in_saddle(c):
    """Breech saddle post, its struts and centre trim (Artemis coords): replaced by the trunnion hanging."""
    return abs(c.x) < 0.30 and -0.93 < c.z < -0.35 and 2.15 < c.y < 2.85


def _keep_faces(ob, pred_world):
    """Delete the faces of ob whose world-space centre fails pred."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    mw = ob.matrix_world
    dead = [f for f in bm.faces if not pred_world(mw @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(me)
    bm.free()
    return len(me.polygons)


def import_gun(col, base_root, az_root, el_root):
    names = ELEV + AZ + BASE + DECALS + [ROOT]
    with bpy.data.libraries.load(ARTEMIS_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    objs = {o.name: o for o in dst.objects if o is not None}
    for o in objs.values():
        col.objects.link(o)
    bpy.context.view_layer.update()
    world = {n: o.matrix_world.copy() for n, o in objs.items()}

    # Saddle post and pedestal decals go first, in Artemis coordinates.
    for n in ("Receiver_Core", "Receiver_ArmorTrim"):
        _keep_faces(objs[n], lambda c: not _in_saddle(c))
    for n in DECALS:
        _keep_faces(objs[n], lambda c: c.z > PEDESTAL_Z and not _in_saddle(c))

    lift_gun = Matrix.Translation((0, 0, Z_BORE))
    lift_port = Matrix.Translation((0, 0, Z_BOTTOM - (-1.25)))

    def place(o, parent, lift, mw=None):
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
        o.matrix_world = lift @ (mw if mw is not None else world[o.name])

    for n in ELEV:
        place(objs[n], el_root, lift_gun)
    for n in AZ:
        place(objs[n], az_root, lift_gun)
    for n in BASE:
        place(objs[n], base_root, lift_port)

    # Split each decal object between the azimuth (outside the channel) and elevation (inside it) parts.
    def in_gun(c):
        return abs(c.x) < CHANNEL_X and c.z > CHANNEL_FLOOR_Z
    for n in DECALS:
        o = objs[n]
        el = o.copy()
        el.data = o.data.copy()
        col.objects.link(el)
        el.name = n + "_El"
        o.name = n + "_Az"
        if _keep_faces(el, in_gun):
            place(el, el_root, lift_gun, world[n])
        else:
            bpy.data.objects.remove(el)
        _keep_faces(o, lambda c: not in_gun(c))
        place(o, az_root, lift_gun, world[n])

    bpy.data.objects.remove(objs[ROOT])
    return objs
