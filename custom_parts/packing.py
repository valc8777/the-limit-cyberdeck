"""Finds places for holders that don't touch. Run once; the result is stored in layout.json."""
import random, sys, time
from devices import SIZE
WALL, CLR, STRAP, GAP = 3, .2, 3, .6
def outer(n):
    l, w, h = SIZE[n]; return l + 2*(WALL+CLR), w + 2*(WALL+CLR)
def cell(n, rot):                       # keep-out: strap runs outside the long sides
    l, w = outer(n); l += GAP; w += STRAP
    return (w, l) if rot else (l, w)
def hit(a, b): return a[0] < b[2]-1e-6 and b[0] < a[2]-1e-6 and a[1] < b[3]-1e-6 and b[1] < a[3]-1e-6
def pack(items, region, fixed, avoid=lambda n: [], seconds=20, seed=1, want=None):
    """items: names. fixed: boxes. avoid(n): extra boxes for that item. want(n, box): ok or not."""
    R = random.Random(seed); t0 = time.time(); best = (0, {})
    x0, y0, x1, y1 = region
    while time.time() - t0 < seconds:
        order = sorted(items, key=lambda n: -cell(n, 0)[0]*cell(n, 0)[1]*R.uniform(.45, 1.6))
        flip = (R.random() < .5, R.random() < .5, R.random() < .5); placed = {}; boxes = list(fixed)
        for n in order:
            ob = boxes + avoid(n); c = None
            xs = sorted({x0, x1} | {b[0] for b in ob} | {b[2] for b in ob}); ys = sorted({y0, y1} | {b[1] for b in ob} | {b[3] for b in ob})
            for rot in (0, 1):
                w, d = cell(n, rot)
                for X in xs:
                    for x in (X, X - w):
                        if x < x0-1e-6 or x+w > x1+1e-6: continue
                        for Y in ys:
                            for y in (Y, Y - d):
                                if y < y0-1e-6 or y+d > y1+1e-6: continue
                                b = (x, y, x+w, y+d)
                                if want and not want(n, b): continue
                                if any(hit(b, o) for o in ob): continue
                                kx = (x - x0) if not flip[0] else (x1 - x - w); ky = (y - y0) if not flip[1] else (y1 - y - d)
                                k = (kx*1000+ky) if flip[2] else (ky*1000+kx)
                                if c is None or k < c[0]: c = (k, b, rot)
            if c is None: break
            boxes.append(c[1]); placed[n] = (round((c[1][0]+c[1][2])/2, 1), round((c[1][1]+c[1][3])/2, 1), c[2])
        if len(placed) > best[0]: best = (len(placed), placed)
        if best[0] == len(items): break
    return best[1], time.time() - t0
