"""Clamps a 40 x 40 x 10 fan (12 deep with its rubber pads) against a wall. The wall is at z 0. Two screws from outside, above and below the fan; prints with the open side up."""
from lib import *
QTY = 3
EARS = [(-27.1, 0), (27.1, 0)]              # close in, so the bracket fits between the main and keyboard frames
def build(fan=40, depth=12, wall=2, plate=2):
    i = clearance_fit(fan); o = i + 2*wall; t = depth + SLIDE + plate
    b = f"""  sketch plan on xy {{
    ring = rect({n(o)}, {n(o)}, corner: 2)
    ears = rect(62.2, 14, corner: 3)
    outline = ring + ears
  }}
  body = extrude(plan, {n(t)})
  sketch pocket_plan on xy({n(depth+SLIDE)}) {{ outline = rect({n(i)}, {n(i)}) }}
  pocket = cut(pocket_plan, depth: {n(depth+SLIDE)})
  sketch bore_plan on xy({n(t)}) {{ outline = circle(d: 37) }}
  bore = cut(bore_plan)
  // The lead leaves through a corner of the plate, into the case.
  sketch wire_plan on xy({n(t)}) {{ outline = rect(7, 7, center: [-15.5, 15.5]) }}
  wire = cut(wire_plan, depth: {n(plate+1)})
"""
    return part("Fan bracket", b + frame("wall_side", (0, 0, 0), (0, 0, -1)) + threaded_hole("inserts", "wall_side", EARS, "M3", 7.5) + frame("seat", (0, 0, 0)) + frame("print_bed", (0, 0, t)))
