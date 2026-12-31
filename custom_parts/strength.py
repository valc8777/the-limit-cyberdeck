"""Stress tests of the two parts that carry load: the back plate (the whole pack hangs on it) and the lid. usage: python3 strength.py PROJECT

Uses the CAD tool's print solver: PETG, 6 walls, 40 % infill, target 2. It is a rough check, not proof: published tests put it between half and twice the real strength.
The lid is tested with the screen bezel held to it only at its ten screws, and with plastic bars standing in for the steel side plates, sized from hinge_plate_lid.py to bend as much as the plates would.
"""
import json, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import layout as L
from lib import CLI, n
from parts import two_screen_bezel as BZ, strap_plate as SP, hinge_plate_lid as HL
STEEL = 193/2.0                              # stiffness of 304 steel over printed PETG (2.0 GPa assumed)
P = Path(sys.argv[1]); PULL = 200            # N on one strap plate, straight off: about twice the deck's weight
bed = lambda t, z: t[:t.rindex("}")] + f"  frame print_bed = place(origin: [0, 0, {z}], z: [0, 0, 1], x: [1, 0, 0])\n}}\n"
def plate():
    t = bed((P/"back_plate.part.txt").read_text(), -80)
    side = [[x, y, -66] for y in (-119, 119) for x in (-100, 0, 100)] + [[x, y, -66] for x in (-155, 155) for y in (-100, 100)]
    screws = [{"name": f"Screw {i+1}", "faces": [p]} for i, p in enumerate(side)]
    bolts = [{"name": f"Bolt {i+1}", "faces": [[x+1.7, y, -74]], "between": {"z": [-80, -72]}} for i, (x, y) in enumerate(L.TAB_BOLTS)]
    strap = lambda y, v: {"name": "Strap left" if y < 0 else "Strap right", "faces": [[x, y+d, -74.5] for x in (-130, -106) for d in (-22, 22)], "newtons": v, "supports": False}
    return t, {"Hard jolt, worn": dict(seconds=0, down=[1, 0, 0], clamps=screws, forces=[strap(y, [-150, 0, -70]) for y in (-90, 90)]), "Worn for weeks": dict(seconds="1000 h", down=[1, 0, 0], clamps=screws, forces=[strap(y, [-50, 0, -23]) for y in (-90, 90)]),
               "Lifted by one strap": dict(seconds=0, down=[0, 0, 0], clamps=bolts, forces=[strap(90, [0, 0, -PULL])])}
def lid():
    t = bed((P/"lid.part.txt").read_text(), 120); E = [(x, y-1) for x, y in BZ.EARS]; c = lambda d, k: "".join(f"    {k}{i} = circle(d: {d}, center: [{x}, {y}])\n" for i, (x, y) in enumerate(E))
    # The steel side plates, as plastic bars that bend as little as plate and lid do together. The plate is only screwed on, so the two bend side by side: no credit for acting as one thick piece.
    bar = round((3**3 + STEEL*HL.T**3)**(1/3) - 3, 1); y0 = L.HINGE_ROW[1]-HL.ROW; (a0, a1, a2), (w, tip) = HL.ARM, HL.TIP; X = L.HINGE_X[1]
    R = lambda s, x0, x1, lo, hi: f"rect({x1-x0:g}, {hi-lo:g}, center: [{s*(x0+x1)/2:g}, {(lo+hi)/2:g}])"
    steel = " + ".join(R(s, *r) for s in (-1, 1) for r in ((X+a0, X+a1, y0+a2, 125.5), (X+a0, X+w, y0+tip, y0+a2+2), (X-18.5, X+25, 115.5, 125.5)))
    add = f"""  sketch arms_plan on xy({120.5-bar:g}) {{ outline = {steel} }}
  arms = extrude(arms_plan, {bar:g})
  sketch bz_plan on xy(103.4) {{
    o = rect(200, 248, center: [0, -1], corner: 3)
    a = rect(183.7, 114.6, center: [0, 60.18], corner: 4)
    b = rect(183.7, 114.6, center: [0, -62.18], corner: 4)
{c(11, "e")}    outline = o - a - b + {" + ".join(f"e{i}" for i in range(len(E)))}
  }}
  bz = extrude(bz_plan, 16.3)
  sketch posts_plan on xy(119) {{
{c(9, "p")}  }}
  posts = extrude(posts_plan, 1.2)
"""
    i = t.index("  sketch cover_transit_seats_plan"); t = t[:i] + add + t[i:]
    leaf = [{"name": f"{s} hinge", "faces": [[x, 122, 123]], "between": {"x": [x-25, x+25], "y": [115, 128]}} for s, x in (("Left", -120), ("Right", 120))]
    cords = [{"name": f"Cord {s}", "spot": [x, L.CORD_Y, 120.5-bar], "newtons": [0, 33.5, -19.9], "supports": False} for s, x in (("left", -L.CORD_X), ("right", L.CORD_X))]
    hand = [{"name": "Hand", "faces": [[0, -130, 121.5]], "between": {"x": [-50, 50]}}]     # plain hinges hold no weight at an angle, so a hand does
    return t, {"Held level by hand": dict(seconds=0, down=[0, 0, -1], clamps=leaf+hand, forces=[{"name": "Screens", "spot": [0, -1, 123], "newtons": [0, 0, -7], "supports": False}]),
               "Leaned on with 3 kg": dict(seconds=0, down=[0, 0, 0], clamps=leaf, forces=cords+[{"name": "Hand", "spot": [0, -122, 103.4], "newtons": [0, 0, 30], "supports": False}, {"name": "Screens", "spot": [0, -1, 123], "newtons": [0, 7, 3], "supports": False}])}
def units(spec):
    """The tests above are written in plain mm, N and hours; the tool wants a unit on every amount."""
    q = lambda v, u: [q(i, u) for i in v] if isinstance(v, list) else {k: q(i, u) for k, i in v.items()} if isinstance(v, dict) else v if v == 0 else f"{v:g} {u}"
    f = lambda d: {("force" if k == "newtons" else k): q(v, "N") if k == "newtons" else q(v, "mm") if k in ("faces", "spot", "between") else v for k, v in d.items()}
    return {**{k: v for k, v in spec.items() if k != "seconds"}, "loadDuration": spec["seconds"], "clamps": [f(c) for c in spec["clamps"]], "forces": [f(c) for c in spec["forces"]]}
def go(job):
    part, t, nm, spec = job
    with tempfile.TemporaryDirectory() as d:
        q = Path(d)/"project"; q.mkdir(); (q/"manifest.txt").write_text((P/"manifest.txt").read_text()); (q/f"{part}.part.txt").write_text(t); (q/"main.asm.txt").write_text(f'partdown 2\nassembly "x" {{\n  use {part} = part("{part}.part")\n}}\n')
        (q/"t.test.txt").write_text(json.dumps({"title": nm, "format": "5.0", "target": 2, "body": part, **units(spec)}))
        o = subprocess.run([CLI, str(q), "--test", "t", "--minutes", "20"], capture_output=True, text=True); o = o.stdout + o.stderr
    return f"{part:11s}{nm:22s}" + " ".join(l.strip()[:150] for l in o.splitlines() if re.search(r"Safety factor|fails first|NO ANSWER|ERROR", l))
if __name__ == "__main__":
    J = [(p, t, nm, s) for p, (t, T) in (("back_plate", plate()), ("lid", lid())) for nm, s in T.items()]
    with ThreadPoolExecutor(2) as ex:
        for r in ex.map(go, J): print(r, flush=True)
