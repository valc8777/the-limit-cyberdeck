"""Backing plate behind the case wall for one plain lid hinge (Everbilt 29197). The hinge's M4 screws go through its leaf and the wall into this plate, so they pull on metal, not on plastic."""
from lib import *
QTY = 2
T, ROW = 3, -3.5                # thickness, and the screw row off the plate's middle
HOLES = [(-18.4, ROW), (18.4, ROW)]
def build(l=50, w=14, t=T, holes=HOLES, title="Hinge backing plate, case", mat="6061-T6"):
    b = f"""  // Hinge holes 36.8 mm apart, scaled from a photo: mark them through the real hinge. Tap them M4 (drill 3.3)
  sketch plan on xy {{ outline = rect({n(l)}, {n(w)}, corner: 2) }}
  body = extrude(plan, {n(t)})
"""
    return part(title, b + frame("wall_side", (0, 0, t)) + f"  screws = hole(wall_side, at: {pts(holes)}, d: 3.3)\n" + frame("seat", (0, 0, t)), mat, "laser then drill", "#c2c7cf")
