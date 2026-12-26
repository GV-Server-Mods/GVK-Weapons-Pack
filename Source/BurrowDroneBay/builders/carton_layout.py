"""The cardboard box round the loose drone: its sizes, and where each of its panels lies on the box's one texture sheet.

Shared by the model (carton.py) and by the script that draws the sheet (tools/carton_sheet.py). Metres throughout.
"""
from dataclasses import dataclass

WIDE, LONG, HIGH = 3.64, 3.06, 1.04
FLAP = 0.56                         # how far the flaps reach
SHEET = 5.5                         # the square sheet's side
TEXTURE = "GVK_DroneCarton"


@dataclass(frozen=True)
class Region:
    """A panel's place on the sheet: its corner there and its own width and height; a turned one lies on its side."""
    x: float
    y: float
    w: float
    h: float
    turned: bool = False

    def uv(self, across: float, down: float) -> tuple[float, float]:
        """A point of the panel, seen from outside and measured from its upper left corner."""
        x, y = (self.x + self.h - down, self.y + across) if self.turned else (self.x + across, self.y + down)
        return x / SHEET, 1 - y / SHEET


REGIONS = {
    "top": Region(0.02, 0.02, WIDE, LONG),
    "side": Region(3.70, 0.02, LONG, HIGH, turned=True),                # both long sides share it
    "back": Region(0.02, 3.12, WIDE, HIGH),
    "flap_top": Region(0.02, 4.32, WIDE, FLAP),
    "flap_left": Region(0.02, 4.92, HIGH, FLAP),
    "flap_right": Region(1.22, 4.92, HIGH, FLAP),
    "duct_tape": Region(2.42, 4.92, 0.90, 0.16),
    "inside": Region(3.70, 3.12, 1.78, 2.16),
    "cut": Region(3.70, 5.36, 1.78, 0.05),                              # the corrugated edge of the board
}
