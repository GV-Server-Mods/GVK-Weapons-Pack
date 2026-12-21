"""List the cells of Atlas_D_Greyscaled_01 that particles use, and compare two atlases cell by cell.

  python atlas_cells.py used                       cells the particle .sbc files point at, and the unused ones
                                                   (layers on another atlas, such as the game's Atlas_E_01, are skipped)
  python atlas_cells.py compare NEW.dds BASELINE.dds [--keep 64-127] [--check NEWCELLS=FILE.dds:REFCELLS ...]

`compare` decodes both files with texconv (SE Mod SDK, or the TEXCONV environment variable), then checks every used
cell at mips 0-7, where a cell is 4 px or more and its BC7 blocks are never shared. Cells not named by a --check are
compared with the same cell in BASELINE. A --check such as `224-227=orig.dds:68-71` compares those cells with another
file's cells instead (used for a restored or moved set; ranges are inclusive and must have the same length).
--keep names cells that no particle uses but that stay as they were (the smoke billow sets). Every other cell must be
blank (all channels 0) at every mip. Mips 8 and 9 (a cell is 2 px or 1 px) are reported separately because a BC7 block
shared with a changed cell is re-encoded; mips 10-13 have no per-cell pixels.
"""
import argparse
import os
import struct
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

import numpy as np

GRID = 16
CELL = 512
MATERIAL = "Atlas_D_Greyscaled_01"
EXACT_MIPS = range(0, 8)
LOW_MIPS = range(8, 10)
DEFAULT_TEXCONV = r"C:\Program Files (x86)\Steam\steamapps\common\SpaceEngineersModSDK\Tools\TexturePacking\Tools\texconv.exe"
PARTICLES = Path(__file__).resolve().parents[3] / "Content" / "Data" / "Particles"


@dataclass(frozen=True)
class Check:
    new_cells: list[int]
    ref_file: Path | None
    ref_cells: list[int]


def parse_range(text: str) -> list[int]:
    first, _, last = text.partition("-")
    return list(range(int(first), int(last or first) + 1))


def particle_cells(path: Path) -> dict[str, list[int]]:
    """Return {generation name: cells} for every generation in a particle file that uses the atlas."""
    out: dict[str, list[int]] = {}
    root = ET.fromstring(path.read_bytes().decode("utf-8-sig"))
    for generation in root.iter("ParticleGeneration"):
        props = {p.get("Name"): p for p in generation.iter("Property")}
        material = props.get("Material")
        if material is None or material.findtext("ValueString") != MATERIAL:
            continue
        columns = int(float(props["Array size"].findtext(".//X")))
        rows = int(float(props["Array size"].findtext(".//Y")))
        offset = int(props["Array offset"].findtext("ValueInt"))
        modulo = max(int(props["Array modulo"].findtext("ValueInt")), 1)
        name = f"{path.stem}/{generation.get('Name')}"
        if name in out:
            name = f"{name}#{len(out)}"
        out[name] = cells_of_grid(columns, rows, offset, modulo)
    mentions = path.read_text(encoding="utf-8-sig").count(MATERIAL)
    if mentions != len(out):
        raise ValueError(f"{path.name} names {MATERIAL} {mentions} times but {len(out)} generations were read")
    return out


def cells_of_grid(columns: int, rows: int, offset: int, modulo: int) -> list[int]:
    """Return the 16 x 16 cells covered by frames offset..offset+modulo-1 of a columns x rows grid."""
    cols_per_cell, rows_per_cell = GRID // columns, GRID // rows
    cells: set[int] = set()
    for frame in range(offset, offset + modulo):
        row, col = divmod(frame, columns)
        for y in range(row * rows_per_cell, (row + 1) * rows_per_cell):
            for x in range(col * cols_per_cell, (col + 1) * cols_per_cell):
                cells.add(y * GRID + x)
    return sorted(cells)


def used_cells() -> dict[str, list[int]]:
    out: dict[str, list[int]] = {}
    for path in sorted(PARTICLES.glob("*.sbc")):
        if MATERIAL in path.read_text(encoding="utf-8-sig"):
            out.update(particle_cells(path))
    return out


def decode(dds: Path, work: Path) -> list[np.ndarray]:
    """Decode a BC7 DDS to RGBA mips with texconv and return read-only views of each mip."""
    texconv = os.environ.get("TEXCONV", DEFAULT_TEXCONV)
    target = work / dds.stem
    target.mkdir(parents=True, exist_ok=True)
    subprocess.run([texconv, "-nologo", "-f", "R8G8B8A8_UNORM", "-y", "-o", str(target), str(dds)],
                   check=True, capture_output=True)
    raw = next(target.glob("*.DDS"), None) or next(target.glob("*.dds"))
    header = raw.read_bytes()[:148]
    fields = struct.unpack_from("<31I", header, 4)
    height, width, mips = fields[2], fields[3], fields[6]
    offset = 148 if header[84:88] == b"DX10" else 128
    data = np.memmap(raw, dtype=np.uint8, mode="r")
    out: list[np.ndarray] = []
    for mip in range(mips):
        w, h = max(width >> mip, 1), max(height >> mip, 1)
        out.append(data[offset:offset + w * h * 4].reshape(h, w, 4))
        offset += w * h * 4
    return out


def cell_pixels(mip: np.ndarray, level: int, cell: int) -> np.ndarray:
    size = max(CELL >> level, 1)
    row, col = divmod(cell, GRID)
    return mip[row * size:(row + 1) * size, col * size:(col + 1) * size]


def compare_cells(new: list[np.ndarray], ref: list[np.ndarray], new_cells: list[int], ref_cells: list[int],
                  levels: range) -> tuple[int, int]:
    """Return (cells with any difference, largest channel difference) over the given mips."""
    differing, largest = 0, 0
    for new_cell, ref_cell in zip(new_cells, ref_cells, strict=True):
        worst = 0
        for level in levels:
            diff = np.abs(cell_pixels(new[level], level, new_cell).astype(np.int16)
                          - cell_pixels(ref[level], level, ref_cell).astype(np.int16))
            worst = max(worst, int(diff.max()))
        differing += worst > 0
        largest = max(largest, worst)
    return differing, largest


def parse_check(text: str) -> Check:
    new_text, _, ref_text = text.partition("=")
    ref_file, _, ref_cells = ref_text.rpartition(":")
    return Check(parse_range(new_text), Path(ref_file), parse_range(ref_cells))


def blank_cells(new: list[np.ndarray], cells: list[int]) -> int:
    """Return how many of the cells hold any non-zero value at mips 0-9."""
    return sum(any(cell_pixels(new[level], level, cell).any() for level in range(10)) for cell in cells)


def run_compare(new_path: Path, baseline_path: Path, checks: list[Check], keep: list[int]) -> int:
    used = sorted({cell for cells in used_cells().values() for cell in cells})
    explicit = {cell for check in checks for cell in check.new_cells}
    identity = [cell for cell in sorted(set(used) | set(keep)) if cell not in explicit]
    emptied = [cell for cell in range(GRID * GRID) if cell not in set(used) | set(keep)]
    failures = 0
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        work = Path(tmp)
        decoded: dict[Path, list[np.ndarray]] = {}

        def load(path: Path) -> list[np.ndarray]:
            if path not in decoded:
                decoded[path] = decode(path, work / f"d{len(decoded)}")
            return decoded[path]

        new, baseline = load(new_path), load(baseline_path)
        jobs = [("used cells, same cell in baseline", identity, baseline, identity)]
        for check in checks:
            ref = load(check.ref_file) if check.ref_file else baseline
            jobs.append((f"cells {check.new_cells[0]}-{check.new_cells[-1]} vs {check.ref_file}", check.new_cells,
                         ref, check.ref_cells))
        for label, new_cells, ref, ref_cells in jobs:
            exact = compare_cells(new, ref, new_cells, ref_cells, EXACT_MIPS)
            low = compare_cells(new, ref, new_cells, ref_cells, LOW_MIPS)
            print(f"{label}: {len(new_cells)} cells, mips 0-7 {exact[0]} differing cells (max {exact[1]}), "
                  f"mips 8-9 {low[0]} differing (max {low[1]})")
            failures += exact[0]
        filled = blank_cells(new, emptied)
        print(f"blank cells: {len(emptied)} cells, {filled} not blank")
        failures += filled
    return 1 if failures else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("used")
    compare = sub.add_parser("compare")
    compare.add_argument("new", type=Path)
    compare.add_argument("baseline", type=Path)
    compare.add_argument("--check", action="append", default=[])
    compare.add_argument("--keep", default="")
    args = parser.parse_args()
    if args.command == "compare":
        return run_compare(args.new, args.baseline, [parse_check(c) for c in args.check],
                           parse_range(args.keep) if args.keep else [])
    by_particle = used_cells()
    used = sorted({cell for cells in by_particle.values() for cell in cells})
    for name, cells in by_particle.items():
        print(f"{name}: {cells[0]}-{cells[-1]} ({len(cells)} cells)")
    print(f"used {len(used)} of {GRID * GRID}; unused {GRID * GRID - len(used)}")
    print("unused:", [c for c in range(GRID * GRID) if c not in used])
    return 0


if __name__ == "__main__":
    sys.exit(main())
