"""Channel for the 1090 MHz strip antenna. Slide the strip in from one end; the nylon screws' heads keep it there. No metal near it."""
from lib import *
QTY = 1
SCREWS = [(-94.2, 0), (94.2, -8.8), (94.2, 8.8)]
def build(l=170, w=20, t=2, floor=WALL):
    iw = clearance_fit(w); ow = iw + 2*WALL; ch = t + 0.3
    tabs = "".join(f"    t{i}{j} = rect(12, 4, center: [{x}, {n(s*(iw/2+1))}])\n" for i, x in enumerate((-60, 0, 60)) for j, s in enumerate((-1, 1)))
    b = f"""  sketch plan on xy {{ outline = rect(200, {n(ow)}, corner: 3) }}
  body = extrude(plan, {n(floor+ch)})
  sketch channel_plan on xy({n(floor+ch)}) {{ outline = rect(210, {n(iw)}) }}
  channel = cut(channel_plan, depth: {n(ch)})
  // Room for the strip's antenna plug at this end.
  sketch plug_plan on xy({n(floor+ch)}) {{ outline = rect(17.5, 10.5, center: [92.75, 0]) }}
  plug_room = cut(plug_plan)
  // Six small tabs reach 1 mm over the strip.
  sketch tab_plan on xy({n(floor+ch)}) {{
{tabs}  }}
  tabs = extrude(tab_plan, 1.2)
"""
    return part("Antenna strip clip", b + frame("floor_top", (0, 0, floor)) + clear_hole("screws", "floor_top", SCREWS, "M3") + frame("seat", (0, 0, 0)))
