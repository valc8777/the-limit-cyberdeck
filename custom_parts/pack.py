"""Test-packs the harness in its cover tray: python3 pack.py PROJECT   (no CAD tool needed)

Soft layers drape, so the height at a spot is the sum of the layers lying there. Sizes come from the model and from belt_flat.json (belt.py's true outlines, laid flat).
The straps stay sewn to the back panel's top edge, so each turns a corner and the left one crosses the right. An older version stacked them as neat blocks and wrongly found 7 mm to spare.
Order: straps folded at the top end, lower webbing back along both sides, lumbar pad, buckles, then the wings along the MIDDLE of the tray, thick ends together.
Two controls must fail: wings 6 mm too thick, and wings against one side, where they land on the webbing.
Guesses: hook-and-loop 3 mm a pair, webbing doubled at 6 mm, 2 mm of bulge at folds. Foam is taken as flat and not squashed. Repeat it with the real harness.
"""
import json, math, re, sys
from pathlib import Path
P = Path(sys.argv[1]); H = (P/"harness.part.txt").read_text(); C = (P/"cover.part.txt").read_text()
R = json.loads((Path(__file__).parent/"belt_flat.json").read_text())
DEEP = float(re.search(r"rim_outer = extrude\(rim_outer_plan, ([\d.]+)\)", C)[1]); IX, IY = (float(v)/2 for v in re.search(r"inside = rect\(([\d.]+), ([\d.]+)\)", C).groups())
W, T = (float(v) for v in re.search(r"pad_r_plan[^\n]*rect\((\d+), (\d+)", H).groups())       # padded strap: width, thickness
HOOK, STEP, POST = 3, 2, (147, 112)                  # corner posts start here
def path(nm):
    q = [tuple(map(float, s.split(","))) for s in re.findall(r"\[([-\d., ]+)\]", re.search(rf"  {nm} = sweep\([^\n]*spline\(\[(.*)\]\)\)", H)[1])]
    return sum(math.dist(a, b) for a, b in zip(q, q[1:]))
def at(s, table):
    """top, bottom and thickness of a pad, s mm from its thick end or from the spine"""
    t = sorted(table)
    for a, b in zip(t, t[1:]):
        if a[0] <= s <= b[0]: u = (s-a[0])/(b[0]-a[0]); return [p+u*(q-p) for p, q in zip(a[1:], b[1:])]
def box(x0, x1, y0, y1, t): return lambda x, y: t if x0 <= x <= x1 and y0 <= y <= y1 else 0
def lumbar(x, y):
    q = at(abs(y), R["lumbar"]); return q[2] if q and q[1] <= x-194 <= q[0] else 0
def wing(side, mid, extra):
    def f(x, y):
        q = at(side*x-2, R["wing"]); return q[2]+extra if q and q[1] <= y-mid-180 <= q[0] else 0
    return f
def layers(mid, extra):
    A, B = (-160, -160+W), (-160+W+1, -160+2*W+1); e = 109; pad = path("pad_r")
    r = pad-10-(80+e)-2*e; l = pad-40-(B[0]+W/2+160)-(80+e)                     # what is left of each strap after its first runs
    assert 0 < r < 2*e and 0 < l < 2*e, "the straps' lengths changed: plan their folds again"
    ws = [wing(s, mid, extra) for s in (-1, 1)]
    return [("back panel", box(-131, 145, -125, 125, 5.2)), ("lower webbing", lambda x, y: 6 if -75 <= x <= 145 and 87 <= abs(y) <= 112 else 0), ("load lifters", lambda x, y: 6 if -160 <= x <= -60 and 70 <= abs(y) <= 90 else 0),
            ("carry loop", box(-160, -131, -75, 75, 3.5)), ("straps' first corner", lambda x, y: T if -160 <= x <= -120 and 50 <= abs(y) <= 110 else 0), ("right strap, run 1", box(*A, -e, 110, T)), ("right strap, run 2", box(*A, -e, e, T)),
            ("right strap, end", box(*A, e-r, e, T)), ("left strap, crossing", box(-160, B[1], -110, -50, T)), ("left strap, run 1", box(*B, -110, e, T)), ("left strap, end", box(*B, e-l, e, T)),
            ("strap adjusters", lambda x, y: 7 if (-147 <= x <= -113 and 60 <= y <= 86) or (-86 <= x <= -52 and -36 <= y <= -10) else 0), ("fold bulge", lambda x, y: 2 if -160 <= x <= B[1] and 95 <= abs(y) <= 110 else 0),
            ("lumbar pad", lumbar), ("lumbar hook-and-loop", lambda x, y: HOOK if lumbar(x, y) else 0), ("left wing", ws[0]), ("right wing", ws[1]), ("wing hook-and-loop", lambda x, y: HOOK if abs(x) <= 62 and (ws[0](x, y) or ws[1](x, y)) else 0)]
LOOSE = [("hip buckle", 62, 50, 12), ("hip webbing, folded", 100, 38, 6), ("chest strap, folded", 100, 20, 6), ("chest buckle", 40, 30, 10), ("hip adjuster", 47, 26, 7), ("hip adjuster", 47, 26, 7)]
inside = lambda x, y: abs(x) <= IX and abs(y) <= IY and not (abs(x) > POST[0] and abs(y) > POST[1])
def pack(name, mid, extra=0):
    L = layers(mid, extra); h = {}; top = (0, 0, 0); out = 0
    for x in range(-166, 167, STEP):
        for y in range(-130, 131, STEP):
            h[x, y] = sum(f(x, y) for _, f in L); out += h[x, y] > 0 and not inside(x, y); top = max(top, (h[x, y], x, y))
    print(f"{name}: {top[0]:.1f} of {DEEP:g} mm at x {top[1]}, y {top[2]}, {out} spots outside the tray. {'FITS' if top[0] <= DEEP and not out else 'DOES NOT FIT'}\n   there: " + ", ".join(f"{n} {f(*top[1:]):.1f}" for n, f in L if f(*top[1:]))); return h
def loose(h):
    """Puts each loose piece at the lowest free spot, one after another."""
    for n, a, b, t in LOOSE:
        spots = [(max(h[x, y] for x in range(x0, x0+w+1, STEP) for y in range(y0, y0+d+1, STEP)), x0, y0, w, d) for w, d in ((a, b), (b, a)) for x0 in range(-160, 161-w, 8) for y0 in range(-126, 127-d, 8)
                 if all(inside(x, y) for x in (x0, x0+w) for y in (y0, y0+d))]
        z, x0, y0, w, d = min(spots); print(f"   {n}: top at {z+t:.0f} mm" + ("  DOES NOT FIT" if z+t > DEEP else ""))
        for x in range(x0, x0+w+1, STEP):
            for y in range(y0, y0+d+1, STEP): h[x, y] = z+t
if __name__ == "__main__":
    print(f"each strap {path('pad_r'):.0f} mm padded + {path('web_r'):.0f} mm webbing")
    loose(pack("wings along the middle", 0)); pack("control, wings 6 mm too thick", 0, 6); pack("control, wings against one side", -55)
