"""Icon for the Avenger turret: the Thor's renderer and lighting (ThorTurret/tools/icon.py) at the Avenger's own angle.

    python icon.py <out.dds>

Writes BC7 sRGB with mipmaps, the format SE Icon Studio gave the first icon, with the ModSDK's texconv.
TEXCONV names another copy of it.
"""
import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ITEM = Path(__file__).resolve().parent.parent
TEXCONV = os.environ.get("TEXCONV", r"C:\Program Files (x86)\Steam\steamapps\common\SpaceEngineersModSDK"
                                    r"\Tools\TexturePacking\Tools\texconv.exe")

spec = importlib.util.spec_from_file_location("thor_icon", ITEM.parent / "ThorTurret/tools/icon.py")
thor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(thor)
thor.ANGLE = (thor.ANGLE.replace(thor.SUBTYPE, "GVK_AvengerTurret")
              .replace("math.radians(-35)", "math.radians(-25)").replace("math.radians(45)", "math.radians(28)"))
thor.SUBTYPE = "GVK_AvengerTurret"
thor.BLEND = ITEM / "AvengerTurret.blend"

if __name__ == "__main__":
    out = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory() as folder:
        png = Path(folder) / (out.stem + ".png")
        thor.render(png)
        subprocess.run([TEXCONV, "-nologo", "-y", "-f", "BC7_UNORM_SRGB", "-srgb", "-dx10", "-o", folder, str(png)],
                       check=True)
        out.write_bytes(png.with_suffix(".dds").read_bytes())
