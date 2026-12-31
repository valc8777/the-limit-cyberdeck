"""Keeps a screen's ribbon flat against the wall by the hinge. The ribbon slides freely, so it can feed out as the lid opens. The screen's power lead shares the slot."""
from lib import *
QTY = 2
HOLES = [(-17.5, 0), (17.5, 0)]
def build(slot=25, length=45, height=24, thick=8, gap=3.2):
    e = 3
    b = f"""  sketch plan on xy {{ outline = rect({n(length)}, {n(height)}, corner: 2) }}
  body = extrude(plan, {n(thick)})
  // Channel on the wall side, flared at both ends so the ribbon never bends over a sharp edge.
  sketch channel_plan on yz {{
    outline = polygon([[{n(-height/2-1)}, {n(thick+1)}], [{n(-height/2-1)}, {n(thick-gap-e)}], [{n(-height/2)}, {n(thick-gap-e)}], [{n(-height/2+e)}, {n(thick-gap)}], [{n(height/2-e)}, {n(thick-gap)}], [{n(height/2)}, {n(thick-gap-e)}], [{n(height/2+1)}, {n(thick-gap-e)}], [{n(height/2+1)}, {n(thick+1)}]])
  }}
  channel = cut(channel_plan, depth: {n(slot)}, both: true)
"""
    return part("Ribbon cable guide", b + frame("wall_side", (0, 0, thick)) + threaded_hole("inserts", "wall_side", HOLES, "M3", 6.5) + frame("seat", (0, 0, thick)))
