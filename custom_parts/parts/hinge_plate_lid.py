"""Steel plate under each side of the lid: the hinge's M4 screws pull on it, and its arm runs past the lid cord's eye almost to the front edge, so the plastic lid isn't bent at the hinge or where the steel ends. It used to stop at the cord, and the lid failed there when leaned on. Flat, and turned over for the left side."""
from lib import *
QTY = 2
T, ROW = 2.5, 0.5               # 3 mm would touch the hinge's backing plate in the case; this leaves 0.5 mm
HOLES = [(-18.4, ROW), (18.4, ROW)]
ARM = (10, 30, -204)           # its two sides, and how far it reaches at full width
TIP = (26, -244)               # narrower from there on, to pass the latch magnet blocks, and where it ends: 3 mm short of the case's front wall
SIDE = [(22, -80), (22, -152), (18, -192), (18, -234)]      # M3 screws through the lid. The second one holds the cord's eye, the others take a nut
def build():
    a, b, c = ARM; w, e = TIP
    s = f"""  // Hinge holes 36.8 mm apart, scaled from a photo: mark them through the real hinge. Tap them M4 (drill 3.3)
  sketch plan on xy {{ outline = rect(50, 10, corner: 2) + rect({b-a}, {n(-c-3)}, center: [{n((a+b)/2)}, {n((c-3)/2)}], corner: 2) + rect({w-a}, {n(c-e+6)}, center: [{n((a+w)/2)}, {n((c+e+6)/2)}], corner: 2) }}
  body = extrude(plan, {n(T)})
"""
    return part("Lid side plate", s + frame("lid_side", (0, 0, T)) + f"  screws = hole(lid_side, at: {pts(HOLES)}, d: 3.3)\n" + f"  arm_screws = hole(lid_side, at: {pts(SIDE)}, d: 3.4)\n" + frame("seat", (0, 0, T)), "304", "laser then drill", "#c2c7cf")
