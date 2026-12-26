"""Rebuild the Anubis, render the critic views and write them to the work renders folder outside git
(C:/Users/blayl/source/reference/GVK_Weapons/anubis-turret/renders; set ANUBIS_RENDERS to change it).

    python Source/AnubisTurret/tools/run_round.py <round-tag> [--no-build] [--elev DEG] [--base] [--final]

Writes <tag>_sheet.png (top, side, front like the concept sheet), <tag>_persp.png and <tag>_radome.png; with
--base the base alone, with <tag>_deck.png, <tag>_pedestal.png and <tag>_drive.png close-ups.
The version, raise, pedestal variant and .blend come from the environment (ANUBIS_VERSION, ANUBIS_RISER,
ANUBIS_PEDESTAL, ANUBIS_BLEND; see builders/common.py).
"""
import os
import subprocess
import sys
import tempfile

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
REFERENCE = os.path.join(os.path.expanduser("~"), "source", "reference", "GVK_Weapons", "anubis-turret")
BLEND = os.environ.get("ANUBIS_BLEND", os.path.join(REFERENCE, "AnubisTurret.blend"))
OUT = os.environ.get("ANUBIS_RENDERS", os.path.join(REFERENCE, "renders"))

tag = sys.argv[1]
args = sys.argv[2:]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    lines = r.stdout.splitlines() + r.stderr.splitlines()
    print("\n".join(l for l in lines if l.startswith(("ANUBIS", "RENDERED", "SWEEP"))))
    if r.returncode or any("Traceback" in l for l in lines):
        print(r.stdout[-3000:], r.stderr[-3000:])
        sys.exit(1)


if "--no-build" not in args:
    run([BLENDER, "-b", "--python", os.path.join(HERE, "..", "builders", "build_all.py")])
tmp = tempfile.mkdtemp(prefix="anubis_")
extra = ["--elev", args[args.index("--elev") + 1]] if "--elev" in args else []
extra += [flag for flag in ("--base", "--final") if flag in args]
run([BLENDER, "-b", BLEND, "--python", os.path.join(HERE, "render_views.py"), "--", tmp, "--prefix", tag] + extra)
os.makedirs(OUT, exist_ok=True)
subprocess.run([sys.executable, os.path.join(HERE, "compose_sheet.py"), tmp, tag,
                os.path.join(OUT, tag + "_sheet.png")], check=True)
