"""Set the SEUT icon camera angle on the shell scene and save. blender -b <blend> --python icon_angle.py -- <x deg> <z deg>"""
import math
import sys

import bpy

x, z = (float(v) for v in sys.argv[sys.argv.index("--") + 1:][:2])
sc = bpy.data.scenes["GVK_480mmShell"]
sc.seut.renderEmptyRotation = (math.radians(x), 0.0, math.radians(z))
sc.seut.renderEmptyLocation = (0.0, 0.0, 0.0)
bpy.ops.wm.save_mainfile()
print("ANGLE", tuple(sc.seut.renderEmptyRotation), sc.seut.renderDistance, sc.seut.renderZoom)
