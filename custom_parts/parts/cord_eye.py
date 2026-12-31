"""Small eye for a 2 mm cord. One screw through the wall holds it. Four of them and two cords stop the lid at 110 degrees, so the hinges and the ribbons don't have to."""
from lib import *
QTY = 4
def build(length=16, width=10, tall=9, cord=3.2):
    b = f"""  sketch plan on xy {{ outline = rect({length}, {width}, center: [4, 0], corner: 2) }}
  body = extrude(plan, {tall})
  // The cord goes through here, across the part, and is tied off.
  sketch eye_plan on xz({width/2}) {{ outline = circle(d: {cord}, center: [8.4, {n(tall-3.6)}]) }}
  eye = cut(eye_plan, depth: {width})
"""
    return part("Lid cord eye", b + frame("wall_side", (0, 0, 0), (0, 0, -1)) + threaded_hole("insert", "wall_side", [(0, 0)], "M3", 6.5) + frame("seat", (0, 0, 0)))
