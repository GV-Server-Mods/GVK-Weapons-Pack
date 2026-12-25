"""Make the second and third parked drone out of the exported first one: the same models, their moving parts under other names.

    python copy_drones.py <mod folder>

WeaponCore finds a moving part by its name alone, so no two wings in the bay may share one. The copies differ from
the first drone's files only in those names, all of the same length, and use its distance models.
"""
import os
import sys

FOLDER = os.path.join("Models", "GVK_BurrowDroneBay")
FILES = ("GVK_BurrowDroneBay_Drone", "GVK_BurrowDroneBay_WingL", "GVK_BurrowDroneBay_WingR")
NAMES = (b"subpart_wing_l", b"subpart_wing_r", b"subpart_fin_l", b"subpart_fin_r", b"GVK_BurrowDroneBay_WingL", b"GVK_BurrowDroneBay_WingR")
MARKERS = {"GVK_BurrowDroneBay_Drone": 6, "GVK_BurrowDroneBay_WingL": 2, "GVK_BurrowDroneBay_WingR": 2}         # names each file must hold: every link's two, and its model's


def renamed(data: bytes, number: int) -> tuple[bytes, int]:
    """The file with every moving part's number changed, but not the names of its distance models."""
    count = 0
    for name in NAMES:
        old, new = name + b"1", name + str(number).encode()
        parts = data.split(old)
        joined = parts[0]
        for part in parts[1:]:
            keep = part.startswith(b"_LOD")
            joined += (old if keep else new) + part
            count += not keep
        data = joined
    return data, count


def main() -> None:
    folder = os.path.join(sys.argv[1], FOLDER)
    for file in FILES:
        with open(os.path.join(folder, f"{file}1.mwm"), "rb") as first:
            data = first.read()
        for number in (2, 3):
            copy, count = renamed(data, number)
            if count != MARKERS[file] or len(copy) != len(data):
                raise ValueError(f"{file}: {count} names changed, not {MARKERS[file]}")
            with open(os.path.join(folder, f"{file}{number}.mwm"), "wb") as out:
                out.write(copy)
            print(f"{file}{number}.mwm: {count} names")


if __name__ == "__main__":
    main()
