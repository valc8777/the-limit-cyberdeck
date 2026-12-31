import json, sys
from concurrent.futures import ProcessPoolExecutor
from packing import *
from parts import _holder
from plugs import ZONES, zones
MAIN = "hackrf usb_hub alfa rtl_sdr usb_ethernet sonoff_zbdongle_p hdmi_capture panda_pau0f crazyradio usbc_splitter ft232h espkey ir_receiver".split()
BIG = "nanovna_h4 k18_rf_detector uhf_reader pomona_clip lan_tap chipwhisperer_nano logic_analyzer purethermal_3 chameleon_ultra pico_2_h".split()
UNDER = "cynthion nrf52840_dongle_1 nrf52840_dongle_2 canable_2 lora_sx1262".split()
KEYS = "tigard proxmark3_easy usb_gps".split()       # placed by hand, like the hubs under the keyboard frame and, since 2026-12-28, cynthion, canable_2, usb_ethernet and hdmi_capture, in layout.py: both readers need to be near the surface
REG = (-160, -125, 160, 125)
PI = (-160.2, 20.8, -48.8, 125)               # Pi and battery mount, 111 x 104
FAN = (137, -34, 163, 31)                       # fan 1's bracket (it hangs above the RTL-SDR). Fan 2 (y 74 to 122) was added later, in space this search happened to leave free; add it before searching again
PANEL = (-163, -121, -130, 1)                 # room for plugs behind the port panel
def main_avoid(n): return [PANEL] if SIZE[n][2] + 6 > 26 else []
def main_want(n, b):
    if n == "hackrf": return b[2] > 60        # near its port on the right wall
    if n == "rtl_sdr": return b[2] > 60 and b[1] < 0
    if n == "alfa": return b[0] < -20         # near its ports on the left wall
    return True
BLK = [(x-6, y-5, x+6, y+5) for x in (-80, 80) for y in (-122.5, 122.5)] + [(-163, 14, -152.5, 26), (152.5, 94, 163, 106)]
ROWA = {"pick_case": (-80, -85.5, 0), "jtagulator": (80, -85.5, 0)}
rowbox = [(x-cell(n, 0)[0]/2, y-cell(n, 0)[1]/2, x+cell(n, 0)[0]/2, y+cell(n, 0)[1]/2) for n, (x, y, r) in ROWA.items()]
def low_avoid(n): return BLK if SIZE[n][2] > 16.5 else []
# underside of the lower frame: clear of the FPGA board and pick gun below, and of the frame's edge blocks
UFIX = [(-70, -8, 70, 90), (-75, -112, 155, -60), (-136, 116, -124, 130), (124, 116, 136, 130), (-163, 94, -152, 106), (152, -6, 163, 6), (-136,-130,-124,-116),(124,-130,136,-116)]
def screws(devs):
    out = [(-104.5+a, 73+b) for a in (-50.5, 50.5) for b in (-47, 47)]
    for d, (x, y, r) in devs.items():
        for a, b in _holder.shape(*SIZE[d])["screws"]: out.append((x-b, y+a) if r else (x+a, y+b))
    return out
def straps(devs):
    """Where the straps of tools 18.5 mm or taller pass right under the main frame."""
    z = []
    for d, (x, y, r) in devs.items():
        if SIZE[d][2] >= 18.5:
            s = _holder.shape(*SIZE[d]); a, b = s["strap"]/2+2, s["ow"]/2+3
            z.append((x-b, y-a, x+b, y+a) if r else (x-a, y-b, x+a, y+b))
    return z
def crossed(main, low):
    """Main-frame screw bosses that would sit on one of those straps (the frame's own bars can go elsewhere)."""
    H = [h for h in screws(main) if abs(h[0]) < 153.5 and abs(h[1]) < 118.5]
    return sum(any(z[0]-4.6 < x < z[2]+4.6 and z[1]-4.6 < y < z[3]+4.6 for z in straps(low)) for x, y in H)
def pack2(items, fixed, avoid, seed, want=None):
    """One quick try at placing holders and the room for their plugs. A plug may pass over a holder that is lower than it."""
    R = random.Random(seed); x0, y0, x1, y1 = REG; HB = [(*b, 99) for b in fixed]; ZB = []; placed = {}; flips = {}
    wired = lambda n: n in ZONES
    order = sorted(items, key=lambda n: -cell(n, 0)[0]*cell(n, 0)[1]*R.uniform(.45, 1.6)*(1.8 if wired(n) else 1))
    fl = (R.random() < .5, R.random() < .5, R.random() < .5)
    over = lambda p, q: p[0] < q[2]-1e-6 and q[0] < p[2]-1e-6 and p[1] < q[3]-1e-6 and q[1] < p[3]-1e-6
    for n in order:
        ob = [(*b, 99) for b in avoid(n)]; top = 7 + SIZE[n][2]; c = None
        X = sorted({x0, x1} | {v for b in HB+ob+ZB for v in (b[0], b[2])}); Y = sorted({y0, y1} | {v for b in HB+ob+ZB for v in (b[1], b[3])})
        poses = [(r, f) for r in (0, 1) for f in ((0, 1) if wired(n) else (0,))]
        for r, f in poses:
            w, d = cell(n, r); z0 = zones(n, (0, 0, r), f)
            xo = {-w/2, w/2} | {v for z in z0 for v in (z[0], z[2])}; yo = {-d/2, d/2} | {v for z in z0 for v in (z[1], z[3])}
            CX = {round(a-o, 2) for a in X for o in xo}; CY = {round(a-o, 2) for a in Y for o in yo}
            CX = [x for x in CX if x-w/2 >= x0-.01 and x+w/2 <= x1+.01 and all(x+z[0] >= -162 and x+z[2] <= 162 for z in z0)]
            CY = [y for y in CY if y-d/2 >= y0-.01 and y+d/2 <= y1+.01 and all(y+z[1] >= -126.8 and y+z[3] <= 126.8 for z in z0)]
            for x in CX:
                kx = (x-w/2-x0) if not fl[0] else (x1-x-w/2)
                for y in CY:
                    ky = (y-d/2-y0) if not fl[1] else (y1-y-d/2); k = (kx*1000+ky) if fl[2] else (ky*1000+kx)
                    if c and k >= c[0]: continue
                    b = (x-w/2, y-d/2, x+w/2, y+d/2, top)
                    if want and not want(n, b): continue
                    if any(over(b, o) for o in HB) or any(over(b, o) for o in ob) or any(over(b, q) and top > q[4] for q in ZB): continue
                    zz = [(q[0]+x, q[1]+y, q[2]+x, q[3]+y, q[4], q[5]) for q in z0]
                    if any(over(q, o) and o[4] > q[4] for q in zz for o in HB) or any(over(q, o) for q in zz for o in ZB): continue
                    c = (k, b, zz, (round(x, 1), round(y, 1), r), f)
        if c is None: return None
        HB.append(c[1]); ZB += c[2]; placed[n] = c[3]; flips[n] = c[4]
    return placed, flips
def run(a):
    """Tries layouts of both frames for a while; keeps the pair with the fewest crossed straps."""
    s, best, tries, mains, lows = a, None, 0, [], []; t0 = time.time()
    while time.time() - t0 < 45 and (best is None or best[0]):
        tries += 1
        m = pack2(MAIN, [PI, FAN], main_avoid, s*100000+tries, main_want)
        if m: mains.append(m)
        l = pack2(BIG, rowbox, low_avoid, s*100000+tries) if len(lows) < 6 or tries % 4 == 0 else None
        if l: lows.append(({**l[0], **ROWA}, l[1]))
        for M in ([m] if m else []):
            for l2 in lows:
                c = crossed(M[0], l2[0])
                if best is None or c < best[0]: best = (c, M, l2)
    return best, (tries, len(mains), len(lows))
if __name__ == "__main__":
    from layout_check import arms_clear
    u = pack2(UNDER, UFIX, lambda n: [], 1); k = 1
    while u is None and k < 400: k += 1; u = pack2(UNDER, UFIX, lambda n: [], k)
    print("under", u)
    with ProcessPoolExecutor(6) as ex: R = list(ex.map(run, range(1, 7)))
    print("tries, main fits, lower fits:", [k for _, k in R], "crossed straps:", [b and b[0] for b, _ in R])
    for c, m, l in sorted((b for b, _ in R if b), key=lambda b: b[0]):
        json.dump({"under": u[0], "main": m[0], "low": l[0], "flips": {**u[1], **m[1], **l[1]}}, open("layout_raw.json", "w"), indent=1)
        if c == 0 and arms_clear(): print("picked one with every strap clear"); break
