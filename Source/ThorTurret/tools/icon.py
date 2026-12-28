"""Icon for the Thor turret (design.md step 9), lit to match Keen's full colour icons and the Avenger's.

    python icon.py <out.png>

Renders ThorTurret.blend in a background Blender through se-dev-blender's icon_render_bg.py, with that skill's
Keen lighting (bpy-recipes/icons.md, "Full colour that matches Keen's icons") in place of SEUT's lift for blue icons;
the fill light and exposure are higher than there, set against GVK_AvengerTurret.dds.
Rendered at 4 times the size and shrunk, so decals and edges stay crisp at 128 px. The .blend is never written.
BLENDER and SE_DEV_BLENDER name other installs of Blender and the skill.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

SUBTYPE = "GVK_ThorTurret"
SIZE = 128
OVERSAMPLE = 4
FILL = 0.87
BLEND = Path(__file__).resolve().parent.parent / "ThorTurret.blend"
BLENDER = os.environ.get("BLENDER", r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe")
SKILL = Path(os.environ.get("SE_DEV_BLENDER", Path.home() / ".agents/skills/se-dev-blender"))

ANGLE = f"""
import bpy, math
bpy.data.scenes["{SUBTYPE}"].seut.renderEmptyRotation = (math.radians(-35), 0.0, math.radians(45))
"""
LIGHTING = """
sc.view_settings.view_transform, sc.view_settings.look = "Standard", "None"
sc.view_settings.exposure = 2.2
gains[2].default_value = gains[3].default_value = 1.0
bc.inputs[1].default_value, bc.inputs[2].default_value = 0.0, 0.25
for light in (o.data for o in col.objects if o.type == "LIGHT"):
    if light.name.startswith("Key"):
        light.energy *= 1.6
        light.color = (1.0, 0.95, 0.95)
    elif light.name.startswith("Fill"):
        light.energy *= 0.35
"""
FINAL_RENDER = "r.use_compositing = True\n"


def driver() -> str:
    """The skill's renderer with the Thor's angle first and the lighting just before its final render."""
    source = (SKILL / "scripts/icon_render_bg.py").read_text(encoding="utf-8")
    if source.count(FINAL_RENDER) != 1:
        sys.exit("icon_render_bg.py changed: find its final render again")
    return ANGLE + source.replace(FINAL_RENDER, LIGHTING + FINAL_RENDER)


def render(out: Path) -> None:
    from PIL import Image

    with tempfile.TemporaryDirectory() as folder:
        script, large = Path(folder) / "driver.py", Path(folder) / "large.png"
        script.write_text(driver(), encoding="utf-8")
        run = subprocess.run([BLENDER, "-b", str(BLEND), "--python-exit-code", "1", "--python", str(script), "--",
                              str(large), str(SIZE * OVERSAMPLE), SUBTYPE, "--subparts", "--fit", str(FILL)],
                             capture_output=True, text=True, encoding="utf-8", errors="replace")
        if run.returncode or not large.exists():
            sys.exit(run.stdout[-2000:] + run.stderr[-2000:])
        with Image.open(large) as image:
            image.convert("RGBA").resize((SIZE, SIZE), Image.Resampling.LANCZOS).save(out)


if __name__ == "__main__":
    render(Path(sys.argv[1]))
