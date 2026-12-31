"""Hip belt and lumbar support, shaped to the reference body, written into the harness part. RAISE moves all of it up the back.

usage: python3 belt.py HARNESS_IN BODY_STL HARNESS_OUT   (prints each piece's size laid flat, for the packing test in pack.py)
"""
import base64, json, math, re, struct, sys
from pathlib import Path
# TOP dips at 0 to 45 degrees so the lower shoulder straps pass 10 mm clear of the belt.
RAISE = 35                                    # mm above the first version, whose lumbar pad sat 35 mm below the hollow of the back
BODY_AT = (0, -152.4, -14.8)                  # where the assembly puts the body
CL, CAP, LOW = 2, 90.3, 94                    # gap to the body; outer face just into the back panel; a little more foam below the deck's edge
UP = lambda tab: [(a, v+RAISE) for a, v in tab]
TOP = UP([(-52,-197.5),(-43,-193),(-30,-184),(-10,-179),(0,-180),(15,-164),(30,-130),(45,-92),(60,-76),(72,-73),(82,-73),(94,-73)])
BOT = UP([(-52,-242.5),(-43,-247),(-30,-256),(-10,-264),(15,-266),(45,-266),(72,-263),(82,-259),(94,-258)])
TH = [(-52,10),(-43,14),(-30,20),(-10,25),(30,26),(94,28)]
ANGLES = [-52,-43,-30,-15,0,15,30,45,60,72,82,94]        # round the body from its middle: -90 front, 0 side, 90 back
SPLIT = 15                                    # the hip wings come off the lumbar pad here
SEAM = .7                                     # degrees, about 1 mm: the gap drawn between them
def lerp(a, tab):
    for (a0, v0), (a1, v1) in zip(tab, tab[1:]):
        if a0 <= a <= a1: return v0+(v1-v0)*(a-a0)/(a1-a0)
def load(p):
    raw = Path(p).read_bytes(); b = raw if len(raw) > 84 and 84+50*struct.unpack("<I", raw[80:84])[0] == len(raw) else base64.b64decode(raw.split(b"\n")[0])
    k = struct.unpack("<I", b[80:84])[0]; assert len(b) == 84+50*k
    return [[tuple(v+o for v, o in zip(struct.unpack("<3f", b[84+50*i+12+12*j:84+50*i+24+12*j]), BODY_AT)) for j in range(3)] for i in range(k)]
def slice_at(T, y):
    S = []
    for t in T:
        q = []
        for a, b in zip(t, t[1:]+t[:1]):
            if (a[1]-y)*(b[1]-y) < 0: u = (y-a[1])/(b[1]-a[1]); q.append((a[0]+u*(b[0]-a[0]), a[2]+u*(b[2]-a[2])))
        if len(q) == 2: S.append(q)
    return S
def ray(S, ang):
    dx, dz = math.cos(ang), math.sin(ang); best = 0
    for (x1, z1), (x2, z2) in S:
        ex, ez = x2-x1, z2-z1; det = ex*dz-ez*dx
        if abs(det) < 1e-9: continue
        fx, fz = x1, z1+175; r, s = (ex*fz-ez*fx)/det, (dx*fz-dz*fx)/det
        if -1e-6 <= s <= 1+1e-6 and r > best and abs(r*dx) < 200: best = r
    return best
def sections(T):
    cache = {}
    def body(a, y):
        S = cache.setdefault(round(y), None) or cache.__setitem__(round(y), slice_at(T, round(y))) or cache[round(y)]
        return max(ray(S, math.radians(a+d)) for d in (-6, -3, 0, 3, 6))
    F = (0, .25, .5, .75, 1); out = []
    for a in ANGLES:
        t = lerp(a, TH); yt, yb = lerp(a, TOP), lerp(a, BOT); h = yt-yb; c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); ys = [yb+h*k for k in F]
        if a >= 80: r = [(body(90, y)+CL)/s for y in ys]
        elif a >= 70: r = [((body(90, y)+CL)/s+body(a, y)+CL)/2 for y in ys]
        else: r = [body(a, y)+CL for y in ys]
        r = [(r[max(k-1, 0)]+2*r[k]+r[min(k+1, 4)])/4 if 0 < k < 4 else r[k] for k in range(5)]
        r = [v+1.6*4*k*(1-k) for v, k in zip(r, F)]
        if a <= -43:                          # the tips ease onto the curve of the front webbing
            q = 1/math.hypot(c/136, s/111); m = max(r[2], q-t/2); r = [max(v, m-1.2*abs(2*k-1)**2) for v, k in zip(r, F)]; t = max(t, q+4-m)
        cap = CAP/s if a >= 30 else 1e9; low = LOW/s if a >= 30 else 1e9
        if a >= 70: r = [max(v, cap-t-2)+.5*4*k*(1-k) for v, k in zip(r, F)]
        if a >= 80: r = [v+5*min(1, 1.6*k) for v, k in zip(r, F)]           # channel down the spine
        q = min(h*.2, 24); top, bot = min(r[4]+t*.5, cap-6), min(r[0]+t*.5, low-5); up, lo = min((r[3]+r[4])/2+t, cap), min((r[0]+r[1])/2+t, low)
        out.append((a, list(zip(r, ys))+[(top, yt), (up, yt-q), (lo, yb+q), (bot, yb)]))
    return out
def flat(sec):
    """Outline and thickness of each piece unrolled along its middle: lumbar pad (both halves) and one wing."""
    mid = [(a, sum(p[0] for p in P)/len(P), P[4][1], P[0][1], max(P[6][0]-(P[3][0]+P[4][0])/2, P[7][0]-(P[0][0]+P[1][0])/2)) for a, P in sec]; s = [0]
    for (a0, r0, *_), (a1, r1, *_) in zip(mid, mid[1:]): s.append(s[-1]+math.dist((r0*math.cos(math.radians(a0)), r0*math.sin(math.radians(a0))), (r1*math.cos(math.radians(a1)), r1*math.sin(math.radians(a1)))))
    k = ANGLES.index(SPLIT); e = s[-1]-mid[-1][1]*math.radians(4)          # the last section is 4 degrees past the spine
    return {"lumbar": [(round(e-v, 1), *(round(x, 1) for x in m[2:])) for v, m in zip(s[k:], mid[k:])], "wing": [(round(s[k]-v, 1), *(round(x, 1) for x in m[2:])) for v, m in zip(s[:k+1], mid[:k+1])]}
def pieces(sec):
    """The pad as three sewn pieces: the lumbar pad (both halves) and two hip wings. A 1 mm seam shows where hook-and-loop joins them; the wing stops SEAM degrees short of the lumbar pad."""
    f = lambda v: f"{v:.1f}"; k = ANGLES.index(SPLIT); (a0, P0), (a1, P1) = sec[k-1], sec[k]; u = 1-SEAM/(a1-a0)
    end = (a1-SEAM, [(p[0]+u*(q[0]-p[0]), p[1]+u*(q[1]-p[1])) for p, q in zip(P0, P1)]); names = []
    out = "  // Hip belt and lumbar support, in three sewn pieces so the harness packs into its tray: a lumbar pad, and two hip wings that come off it with hook-and-loop. One side is lofted through outlines that follow the body (measured from the reference mesh, 2 mm clear) and mirrored. The pad's middle sits on the hollow of the back. The belt is about 25 mm thick and 90 mm tall at the hips, tapers to 10 x 45 at the front, and rises behind to a rounded pad about 185 mm tall, with a channel down the spine. Made by custom_parts/belt.py.\n"
    for i, (a, P) in enumerate(sec[:k]+[end]+sec[k:]):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); nm = f"pad_sec_{i}"; names.append(nm)
        out += f"  frame {nm}_at = place(origin: [0, 0, -175], z: [{-s:.4f}, 0, {c:.4f}], x: [{c:.4f}, 0, {s:.4f}])\n  sketch {nm} on {nm}_at {{ outline = polygon([{', '.join(f'[{f(x)}, {f(y)}]' for x, y in P)}]) }}\n"
    out += f"  hip_wing_r = loft([{', '.join(names[:k+1])}])\n  hip_wing_l = mirror(hip_wing_r, across: yz)\n  lumbar_pad_r = loft([{', '.join(names[k+1:])}])\n  lumbar_pad_l = mirror(lumbar_pad_r, across: yz)\n"
    return out + "".join(f'  color {n}.{q} "{c}"\n' for n, c in (("hip_wing_r", "#5a5a5a"), ("lumbar_pad_r", "#444444")) for q in ("sides", "start", "end"))
def write(src, sec):
    out = pieces(sec)
    a, b = src.index("  // Hip belt and lumbar support"), src.index("  // Front webbing of the hip belt"); t = src[:a]+out+src[b:]
    now = -float(re.search(r"sketch hip_web_plan on xz\(([\d.]+)\)", t)[1]); d = -220+RAISE-now          # webbing, buckle and adjusters move with the belt
    mv = lambda m: f"{m[1]}{float(m[2])+d:g}]"; L = t.splitlines(); on = False
    for i, l in enumerate(L):
        if re.match(r"  sketch hip_buckle_\w+_plan", l): on = True
        if on: L[i] = re.sub(r"(\[-?[\d.]+, )(-?[\d.]+)\]", mv, l)
        if l == "  }": on = False
        if l.startswith("  frame hip_adj_"): L[i] = re.sub(r"(origin: \[-?[\d.]+, )(-?[\d.]+)", lambda m: f"{m[1]}{float(m[2])+d:g}", l)
        if l.startswith("  sketch hip_web_plan"): L[i] = l.replace(f"xz({-now:g})", f"xz({-now-d:g})")
    return "\n".join(L)+"\n"
if __name__ == "__main__":
    src, stl, dst = sys.argv[1:4]; sec = sections(load(stl)); Path(dst).write_text(write(Path(src).read_text(), sec)); R = flat(sec)
    (Path(__file__).parent/"belt_flat.json").write_text(json.dumps(R)); [print(k, *v, sep="\n   ") for k, v in R.items()]
