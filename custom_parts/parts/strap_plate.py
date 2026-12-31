"""Load plate for a strap's end. Aluminum: cut and drill it, don't print it."""
from lib import *
QTY = 4
HOLES = [(a*22, b*12) for a in (-1, 1) for b in (-1, 1)]
def build(l=60, w=40, t=2):
    b = f"""  sketch plan on xy {{ outline = rect({l}, {w}, corner: 4) }}
  body = extrude(plan, {t})
"""
    return part("Strap load plate", b + frame("face", (0, 0, t)) + clear_hole("holes", "face", HOLES, "M4") + frame("seat", (0, 0, 0)), "6061-T6", "laser then drill", "#c2c7cf")
