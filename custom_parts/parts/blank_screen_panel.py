"""Fills the empty bay until there is a second screen. Four M2.5 screws and nuts through the bezel's lip."""
from lib import *
from parts.two_screen_bezel import BLANK
QTY = 1
def build(length=189.5, width=120, thick=3):
    b = f"""  sketch plan on xy {{ outline = rect({n(length)}, {n(width)}, corner: 1) }}
  body = extrude(plan, {n(thick)})
"""
    return part("Blank screen panel", b + frame("face", (0, 0, thick)) + clear_hole("screws", "face", BLANK, "M2.5") + frame("seat", (0, 0, 0)))
