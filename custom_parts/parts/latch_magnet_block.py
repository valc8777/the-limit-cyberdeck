"""Holds a 10 x 1.5 magnet level with the top of the case wall. x 0 is the wall; two M2.5 screws come through it.
On each side of the magnet is a shallow recess for a stick-on rubber bumper, 8 mm across and 2.2 mm tall (3M SJ5302 size), so the lid lands softly."""
from lib import *
QTY = 2
MAG_D, MAG_H = 10, 1.5
SCREWS = [(-4.2, 2.2), (4.2, 2.2)]
BUMP_D, BUMP_H, PROUD = 8, 2.2, .4         # the bumper stands 0.4 mm proud and squashes level
def build(size=14, long=36, tall=6):
    b = f"""  sketch plan on xy {{ outline = rect({size}, {long}, center: [{n(size/2)}, 0]) }}
  body = extrude(plan, {tall})
  sketch magnet_plan on xy({tall}) {{ outline = circle(d: {n(clearance_fit(MAG_D, 'press'))}, center: [{n(size/2)}, 0]) }}
  magnet = cut(magnet_plan, depth: {MAG_H + .1})
  sketch bumper_plan on xy({tall}) {{
    a = circle(d: {BUMP_D + .5}, center: [{n(size/2)}, {n(long/2-5.5)}])
    b = circle(d: {BUMP_D + .5}, center: [{n(size/2)}, {n(5.5-long/2)}])
  }}
  bumpers = cut(bumper_plan, depth: {n(BUMP_H-PROUD)})
"""
    return part("Latch magnet block", b + frame("wall_side", (0, 0, 0), (-1, 0, 0), (0, -1, 0)) + threaded_hole("screws", "wall_side", SCREWS, "M2.5", 9) + frame("seat", (0, 0, 0)))
