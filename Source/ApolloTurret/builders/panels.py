"""The pedestal's panel marks as decals. They are drawn on a patch: a flat pedestal face (version A, FlatPatch) or a
span of the turning cone (version B, revolved.ConePatch). A patch is addressed by (s, t) fractions, s across and t
from the foot to the top.
"""
from common import Face
from decals import SEAM_W, THIN_W, Decals

THIN = THIN_W
# Outlines in patch fractions, counter-clockwise.
FLAT_PANEL = [(0.10, 0.07), (0.20, 0.07), (0.27, 0.19), (0.73, 0.19), (0.80, 0.07), (0.90, 0.07), (0.90, 0.93),
              (0.70, 0.93), (0.66, 0.86), (0.34, 0.86), (0.30, 0.93), (0.10, 0.93)]
DIAG_PANEL = [(0.10, 0.07), (0.90, 0.07), (0.90, 0.55), (0.76, 0.70), (0.76, 0.93), (0.10, 0.93)]
FRONT_PANEL = [(0.22, 0.10), (0.78, 0.10), (0.78, 0.38), (0.89, 0.53), (0.89, 0.88), (0.77, 0.88), (0.72, 0.94),
               (0.28, 0.94), (0.23, 0.88), (0.11, 0.88), (0.11, 0.53), (0.22, 0.38)]


class FlatPatch:
    """A flat quad face; mirrored swaps left and right so a panel can be handed."""

    def __init__(self, face: Face, mirrored: bool = False):
        self.face, self.mirrored = face, mirrored

    def at(self, s: float, t: float):
        return self.face.at(1 - s if self.mirrored else s, t)

    def loop(self, dec: Decals, st, cut: float = 0.0, inset: float = 0.0, width: float = SEAM_W) -> None:
        dec.loop([self.at(s, t) for s, t in st], self.face.nrm, inset=inset, cut=cut, width=width)

    def seam(self, dec: Decals, st, width: float = SEAM_W) -> None:
        dec.seam([self.at(s, t) for s, t in st], self.face.nrm, width=width)

    def tick(self, dec: Decals, s: float, t: float, across: bool, length: float, width: float = THIN_W) -> None:
        along = self.at(s + 0.05, t) - self.at(s - 0.05, t) if across else self.at(s, t + 0.05) - self.at(s, t - 0.05)
        dec.tick(self.at(s, t), self.face.nrm, along, length, width)

    def bolt(self, dec: Decals, s: float, t: float) -> None:
        dec.bolt(self.at(s, t), self.face.nrm)

    def text(self, dec: Decals, s: float, t: float, string: str, height: float) -> None:
        up = (self.face.at(0.5, 1) - self.face.at(0.5, 0)).normalized()
        dec.text(self.at(s, t), self.face.nrm, up, string, height)


def flat_panel(dec: Decals, patch) -> None:
    """A side or rear panel: notched double outline, a thin line in each notch, four bolts, two edge ticks."""
    patch.loop(dec, FLAT_PANEL, cut=0.012)
    patch.loop(dec, FLAT_PANEL, inset=0.03, width=THIN)
    patch.tick(dec, 0.5, 0.895, True, 0.22)
    patch.tick(dec, 0.5, 0.13, True, 0.36)
    for s, t in ((0.165, 0.15), (0.835, 0.15), (0.165, 0.85), (0.835, 0.85)):
        patch.bolt(dec, s, t)
    for s in (0.05, 0.95):
        patch.tick(dec, s, 0.5, False, 0.16)


def diag_panel(dec: Decals, patch) -> None:
    """A diagonal panel: stepped double outline, a slim tick along each edge, a tab tick, three bolts."""
    patch.loop(dec, DIAG_PANEL, cut=0.012)
    patch.loop(dec, DIAG_PANEL, inset=0.03, width=THIN)
    for s in (0.185, 0.815):
        patch.tick(dec, s, 0.38, False, 0.20, 0.014)
    patch.tick(dec, 0.43, 0.965, True, 0.14)
    for s, t in ((0.19, 0.15), (0.81, 0.15), (0.19, 0.85)):
        patch.bolt(dec, s, t)


def front_panel(dec: Decals, patch) -> None:
    """The front panel: keyhole double outline with a raised tab, label, a seam across its waist, two low ticks, and
    the label strip at the foot."""
    patch.loop(dec, FRONT_PANEL, cut=0.012)
    patch.loop(dec, FRONT_PANEL, inset=0.03, width=THIN)
    patch.text(dec, 0.60, 0.80, "AZIMUTH DRIVE", 0.035)
    patch.seam(dec, [(0.255, 0.38), (0.745, 0.38)], width=THIN)
    for s in (0.31, 0.69):
        patch.tick(dec, s, 0.24, False, 0.09, 0.014)
    patch.loop(dec, [(0.34, 0.022), (0.66, 0.022), (0.66, 0.072), (0.34, 0.072)], cut=0.008, width=0.008)
    patch.text(dec, 0.5, 0.047, "TRAVERSE LOCK", 0.02)
