"""Buried-face check: the build's cull test (builders/cull.py) run again on a built .blend; the file is not saved.

    blender.exe -b AnubisTurret.blend --python check_buried.py

Live modifiers are applied in memory first, so it works on a build before or after its cull. Prints one BURIED line
per object with faces the cull would cut, then BURIED total (0 after a build).
"""
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "builders"))
from cull import apply_modifiers, find_buried  # noqa: E402

main = bpy.data.collections["Main (%s)" % bpy.context.scene.seut.subtypeId]
apply_modifiers([o for o in main.all_objects if o.type == 'MESH' and not o.hide_render])
found = find_buried(main)
for name, faces in sorted(found.items(), key=lambda kv: -len(kv[1])):
    print("BURIED %-40s faces %5d of %5d" % (name, len(faces), len(bpy.data.objects[name].data.polygons)))
print("BURIED total %d faces in %d objects" % (sum(len(f) for f in found.values()), len(found)))
