"""Holds both 7 inch screens against the lid. Drawn face down: the 1 mm lip is at the bottom, the lid side on top."""
from lib import *
QTY = 1
GLASS = (189.32, 120.24, 15)                 # from Raspberry Pi's own 7 inch file (15 deep is the published figure)
W, H, LIP, OVER, RIM = 200, 248, 1.0, 3.0, 2.5
BAY = (clearance_fit(GLASS[0]), clearance_fit(GLASS[1]))
OFF = H/2 - RIM - BAY[1]/2                   # bay centres are this far from the middle
EARS = [(s*104, y) for s in (-1, 1) for y in (-108, -40, 28, 82, 108)]
BLANK = [(a*(BAY[0]/2 - 7), b*45) for a in (-1, 1) for b in (-1, 1)]   # from a bay's centre
SPARE = 0.6                                  # behind the screens' posts, so the far screen's ribbon can pass flat against the lid
def build(depth=GLASS[2]+SPARE):
    t = LIP + depth; r = lambda w, h, y, c: f"rect({n(w)}, {n(h)}, center: [0, {n(y)}], corner: {c})"
    b = f"""  sketch plan on xy {{ outline = rect({W}, {H}, corner: 3) }}
  body = extrude(plan, {n(t)})
""" + screw_boss("ears", 0, EARS, t, 11)
    pads = "".join(f"    p{k}{i} = rect(12, 12, center: [{n(x*(BAY[0]/2-6)/abs(x))}, {n(y+k*OFF)}])\n" for k in (-1, 1) for i, (x, y) in enumerate(BLANK)).replace("p-1", "q").replace("p1", "p")
    names = " - ".join(f"{c}{i}" for c in "pq" for i in range(4))
    b += f"""  sketch bay_plan on xy({n(t)}) {{
    near = {r(*BAY, OFF, 1)}
    far = {r(*BAY, -OFF, 1)}
  }}
  bays = cut(bay_plan, depth: {n(depth)})
  // The lip covers 3 mm of the screens' black border, and 12 mm at the four pads that also take the blank panel's screws.
  sketch view_plan on xy({n(LIP)}) {{
    near = {r(BAY[0]-2*OVER, BAY[1]-2*OVER, OFF, 4)}
    far = {r(BAY[0]-2*OVER, BAY[1]-2*OVER, -OFF, 4)}
{pads}    outline = (near + far) - {names}
  }}
  views = cut(view_plan, depth: {n(LIP)})
  // Ribbon cables leave over the edge nearest the hinge. The far screen's runs behind the near screen.
  sketch notch_plan on xy({n(t)}) {{
    edge_a = rect(26, 8, center: [-24.5, {n(H/2-1)}])
    edge_b = rect(26, 8, center: [24.5, {n(H/2-1)}])
    middle_a = rect(26, 8, center: [-24.5, 0])
    middle_b = rect(26, 8, center: [24.5, 0])
  }}
  notches = cut(notch_plan, depth: 6)
  // Two shallow pockets where the hinges' steel plates reach over the frame's corners.
  sketch plate_room_plan on xy({n(t)}) {{
    a = rect(7, 9.5, center: [-97.8, 120.2])
    b = rect(7, 9.5, center: [97.8, 120.2])
  }}
  plate_room = cut(plate_room_plan, depth: 2.9)
""" + frame("lid_side", (0, 0, t)) + threaded_hole("inserts", "lid_side", EARS, "M3", 7.5)
    b += frame("lip_top", (0, 0, LIP)) + clear_hole("blank_screws", "lip_top", [(x, y+k*OFF) for k in (-1, 1) for x, y in BLANK], "M2.5") + frame("seat", (0, 0, t))
    return part("Two-screen bezel", b)
