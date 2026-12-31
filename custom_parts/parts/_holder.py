"""The one tray that all five holder families use. Long side along x.

Floor, 3 mm walls, open ends for cables, a groove under the floor for a strap that goes right round,
and countersunk M3 holes inside, so the screws sit under the device and take no extra room.
"""
from lib import *
from plugs import ZONES
def shape(l, w, h):
    """Sizes that others need too: outside, screw places, strap width."""
    il, iw = clearance_fit(l), clearance_fit(w)
    big = l >= 80 and w >= 45
    sx = il/2 - 3.6
    screws = [(a*sx, b*(iw/2-5)) for a in (-1, 1) for b in (-1, 1)] if big else [(-sx, 0), (sx, 0)]
    strap = 20 if l >= 50 else 10 if l >= 30 else 6
    return dict(il=il, iw=iw, ol=il+2*WALL, ow=iw+2*WALL, screws=screws, strap=strap, big=big)
def build(title, l, w, h, rim=None, floor=WALL, name=None):
    s = shape(l, w, h); rim = rim or max(min(h, 3), min(h/2, 12)); top = floor + rim
    gap = max(s["iw"] - 12, s["iw"] * .55) if w >= 25 else s["iw"] * .6; side = ""
    for nm, end, off, out, wide, high, thick in ZONES.get(name, []):          # room for the plugs of what is wired in for good
        if end in "EW": gap = max(gap, 2*abs(off) + wide + 1.5)
        else: side += f"    side_{nm} = rect({n(wide+1.5)}, {n(s['ow']+4)}, center: [{n(off)}, 0])\n    side_{nm}_turned = rect({n(wide+1.5)}, {n(s['ow']+4)}, center: [{n(-off)}, 0])\n"
    extra = "".join(" + " + q.split(" =")[0].strip() for q in side.splitlines())
    b = f"""  // rough: made to fit a {n(l)} x {n(w)} x {n(h)} mm device with {SLIDE} mm clearance a side. Measure the real one first.
  sketch base_plan on xy {{ outline = rect({n(s['ol'])}, {n(s['ow'])}, corner: 2) }}
  body = extrude(base_plan, {n(top)})
  sketch pocket_plan on xy({n(top)}) {{
    inside = rect({n(s['il'])}, {n(s['iw'])})
    cable_ends = rect({n(s['ol']+4)}, {n(gap)})
{side}    outline = inside + cable_ends{extra}
  }}
  pocket = cut(pocket_plan, depth: {n(rim)})
  // Groove for a {s['strap']} mm strap. It bridges when printed floor down.
  sketch groove_plan on xy(1.5) {{ outline = rect({n(s['strap']+1)}, {n(s['ow']+4)}) }}
  groove = cut(groove_plan, depth: 1.5)
"""
    if s["big"]:                                    # windows save plastic and let air through
        x0, x1 = s["strap"]/2 + 5, s["il"]/2 - 10
        if x1 - x0 > 8:
            b += f"  sketch window_plan on xy({n(floor)}) {{\n" + "".join(f"    w{i} = rect({n(x1-x0)}, {n(s['iw']-22)}, center: [{n(k*(x0+x1)/2)}, 0], corner: 3)\n" for i, k in enumerate((-1, 1))) + f"  }}\n  windows = cut(window_plan, depth: {n(floor)})\n"
    b += frame("floor_top", (0, 0, floor)) + clear_hole("screws", "floor_top", s["screws"], "M3", sunk=True) + frame("seat", (0, 0, 0))
    return part(title, b)
