"""Where every part sits in the deck, and the design files made from that.

Deck axes: x along the 330 mm side, y along the 260 mm side (the hinge is at y 130), z up from the back plate.
usage: python3 layout.py OLD_PROJECT NEW_PROJECT   (reads the saved design, writes the updated one)
"""
import json, random, re, sys
from pathlib import Path
from devices import SIZE, FAMILY
from parts import _holder, two_screen_bezel as BZ, hinge_plate_case as HC, hinge_plate_lid as HL, ribbon_cable_guide as RG, fan_bracket as FB, pi_battery_mount as PM, antenna_strip_clip as AC, latch_magnet_block as LB, _cable_cover as CC, strap_plate as SP, port_panel as PP
from lib import n, pts, frame
HERE = Path(__file__).parent
RAW = json.loads((HERE / "layout_raw.json").read_text())
MAIN, LOW, UNDER = RAW["main"], {k: tuple(v) for k, v in RAW["low"].items()}, RAW["under"]
BACK = {"acr39u_reader": (-120, 0, 0), "basys3": (0, 40, 0), "machina_pick_gun": (35, -85.5, 0), "ant500": (-50, -53, 0)}
KEYS = {"trackpad": (88, 30, 0), "proxmark3_easy": (-5, 31, 1), "tigard": (-65, 40, 0), "usb_gps": (-130, 40, 1)}
HUNG = {"power_splitter": (-65, 34, 0), "switch_hub": (78, 34, 0), "mini_hub": (-10, 6.5, 0)}      # under the keyboard frame: the 5 V splitter above the battery board that feeds it, and the two extra USB hubs
# frame name: devices, height their holders stand on, which way up
LEVELS = {"main": (MAIN, 3, 1), "lower": (LOW, -30, 1), "under": (UNDER, -38, -1), "back": (BACK, -72, 1), "keys": (KEYS, 75, 1), "hung": (HUNG, 66, -1)}
PI, CLIP = (-104.5, 73), (-58, 103)
# The Pi 5 on its battery board, from Geekworm's file: x0, y0, z0, x1, y1, z1
PI_BOXES = {"pi_cells": (-144.5, 30.5, 4, -64.5, 115.5, 28.9), "ups_board": (-158.5, 30.5, 29, -50.5, 115.5, 30.6), "pi_board": (-158.5, 30.5, 35, -102.5, 115.5, 36.5),
            "pi_usb2": (-118.8, 27.6, 36.5, -104.2, 44.6, 53), "pi_usb3": (-136.7, 27.6, 36.5, -122.2, 44.6, 53), "pi_ethernet": (-156.3, 27.5, 37, -140.3, 48.7, 50.4), "nvme_board": (-158.5, 28.3, 53.5, -102.5, 115.5, 59.6)}
KEYBOARD, KEYBOARD_AT = (292, 99, 36), (0, -74.5)
RTC = (-88, 127, 50)                       # clock battery, stuck to the inside of the hinge wall
HINGE_X, GUIDE_X = (-120, 120), (-24.5, 24.5)
# Two plain 2 x 1.5 in stainless hinges (Everbilt 29197), on the outside of the corner. They don't hold the lid: at 110 degrees it leans past upright and rests on its two cords.
# rough: no drawing exists. Scaled from the shop's photo by the 2 in height: pin 3.2 mm off the mounting faces, screw rows 12.7 mm from the pin, holes 36.8 mm apart. Measure a real one before drilling.
TABS = [(sx*89.5, sy*121.5, 35, 10) for sx in (-1, 1) for sy in (-1, 1)] + [(0, sy*121.5, 30, 10) for sy in (-1, 1)] + [(sx*156.5, sy*100, 10, 30) for sx in (-1, 1) for sy in (-1, 1)]     # back plate
TAB_BOLTS = [(sx*x, sy*121.5) for sx in (-1, 1) for x in (78, 90) for sy in (-1, 1)] + [(x, sy*121.5) for x in (-10, 10) for sy in (-1, 1)] + [(sx*156.5, sy*y) for sx in (-1, 1) for y in (90, 110) for sy in (-1, 1)]
PIN = (130+3.2, 123+3.2); HINGE_ROW = (PIN[1]-12.7, PIN[0]-12.7)      # y and z of the pin; z of the row in the wall, y of the row in the lid
# Three slim 40 x 10 mm fans blow OUT of the wall that points down when the deck is worn. Fresh air comes in at the other end through slanted slots beside the Pi and its cells,
# so the hottest parts get the coolest air first. The best way found with air.py, and with one fan stopped it still cools far better than two thick fans do. The wall that points up when worn has no openings for air, so rain can't fall in.
FANS = {"fan_1": ((162, 19, 34.5), -1), "fan_2": ((162, 101, 34.5), -1), "fan_3": ((162, -30, 34.5), -1)}
FAN_WAY, FAN_DEPTH = -1, 10                # -1 out, 1 in
FAN_ACROSS = set()                         # fans with their bracket screws beside them instead of above and below
FAN_EAR = FB.EARS[1][0]
# Slot fields: wall (y), x0, x1, z0, z1. They miss the rails, the frames' screws, the keyboard ledge and the clock battery.
VENTS = {"hinge_a": (130, -158, -116, 8, 34), "hinge_b": (130, -158, -116, 37, 63), "front_a": (-130, -154, -116, 8, 30), "front_c": (-130, -103, -50, 8, 30)}
# Left out after comparing them in air.py: a field above front_a, and one in each wall of the lower tier. Without them more of the air passes the Pi.
SLOT, PITCH = 3.0, 5.5                     # slot width on the wall's face, and slot plus rib
def vent_slots(wall, x0, x1, z0, z1):
    """Slots at 45 degrees on the wall, also slanted 45 degrees through it, down and outward both when the deck lies flat and when it is worn. No straight view in."""
    w, h = (x1-x0)/2, (z1-z0)/2; r = 2**.5; out = []; k = int((w+h)/r/PITCH)+1
    for i in range(-k, k+1):
        b = i*PITCH; lo, hi = -1e9, 1e9                          # b: across the slots, along (1, -1)/r. a: along them, (1, 1)/r
        for q in (-SLOT/2, SLOT/2):
            lo = max(lo, -w*r-(b+q), -h*r+(b+q)); hi = min(hi, w*r-(b+q), h*r+(b+q))
        if hi-lo > 7: out.append(((lo+hi)/2, b, hi-lo))
    return out
def write_vents():
    """One tilted cut per slot, just deep enough for the wall, so nothing behind it is touched."""
    c = .5**.5; v = lambda q: "[" + ", ".join(f"{i:.4f}" for i in q) + "]"
    t = "  // Air in: slots cut at 45 degrees, slanting down and outward both flat on a table and worn on the back. Sizes and places in custom_parts/layout.py.\n"
    for nm, (y, *b) in VENTS.items():
        s = 1 if y > 0 else -1; cx, cz = (b[0]+b[1])/2, (b[2]+b[3])/2; a = (.5, s*c, -.5)
        for i, (u, q, L_) in enumerate(vent_slots(y, *b)):
            t += f"  frame {nm}_{i}_at = place(origin: {v((cx+(u+q)*c+a[0]*2.5, y+a[1]*2.5, cz+(u-q)*c+a[2]*2.5))}, z: {v(a)}, x: {v((c, 0, c))})\n  sketch {nm}_{i}_plan on {nm}_{i}_at {{ outline = rect({n(L_)}, {n(SLOT*c)}) }}\n  {nm}_{i} = cut({nm}_{i}_plan, depth: 8.1)\n"
    return t
def air_vents():
    """For air.py: each opening as a box through the wall, and how much it resists the air (0 = drawn as it is)."""
    V = {k: (x0, min(y, y-3*(1 if y > 0 else -1)), z0, x1, max(y, y-3*(1 if y > 0 else -1)), z1, 16) for k, (y, x0, x1, z0, z1) in VENTS.items()}
    return V | {k: (162, o[1]-20, o[2]-20, 165, o[1]+20, o[2]+20, 0) for k, (o, s) in FANS.items()}
PANEL = (-60, 40)
HEAT_SWITCH = (-79, 104.8)                 # the 45 C switch in the 12 V lead: under the cell by the hinge, clear of the frame's bars
KEYS_RIGHT = (32, 88)                      # the keyboard frame's two screws in the right wall, clear of the fan brackets
STRAP_X = (-30, 30)                        # two straps right round the case, over the lid and the tray
CORD_X, CORD_Y = 142, -32                               # lid cords: eyes on the side walls and under the lid
LORA_ANT = (-151, -72, -55, -45)           # sticker antenna (79 x 10 mm, Molex 105262) inside the front wall, clear of the metal tools: x0, x1, z0, z1
PLATES = [(x, y) for x in (-118, 118) for y in (-90, 90)]
LATCH_Y, LATCH_X = -104, 155

def turn(x, y, r): return (-y, x) if r else (x, y)
def hole_places(level):
    """Screw places of every holder on a frame, in deck x, y."""
    dev, _, up = LEVELS[level]; out = []
    for d, (x, y, r) in dev.items():
        for hx, hy in _holder.shape(*SIZE[d])["screws"]:
            a, b = turn(hx, hy, r); out.append((round(x+a, 2), round(y+b*up, 2), d))
    if level == "main": out += [(PI[0]+a, PI[1]+b, "pi_mount") for a, b in PM.SCREWS]
    return out
COVER_HOLES = [(x, y, "cable_cover") for s in ("left", "right") for x, y in CC.SCREWS[s]]      # each sits on the frame's border, on a bar or on a short arm
CLIP_HOLES = [(CLIP[0]+a, CLIP[1]+b, "antenna_strip_clip") for a, b in AC.SCREWS]

def strap_zones(devs, tall):
    """Where straps go over tall devices: x0, y0, x1, y1."""
    z = []
    for d, (x, y, r) in devs.items():
        if SIZE[d][2] >= tall:
            s = _holder.shape(*SIZE[d]); a, b = s["strap"]/2+2, s["ow"]/2+3
            z.append((x-b, y-a, x+b, y+a) if r else (x-a, y-b, x+a, y+b))
    return z

def struts(holes, along, lim, zones, count, border):
    """Bars in one direction, and a short arm from each screw boss to the nearest bar. Picks bars that keep the arms short and clear of straps."""
    i = 0 if along == "y" else 1; lo, hi = lim; best = None
    clash = lambda r: any(r[0] < z[2] and z[0] < r[2] and r[1] < z[3] and z[1] < r[3] for z in zones)
    def arms(bars):
        A, cost = [], 0
        for h in holes:
            if border(h): continue
            opts = []
            for b in bars + [lo, hi]:
                d = abs(h[i]-b)
                if d < .8: opts.append((0, None)); continue
                r = (min(h[0], b)-(4 if i else 0), min(h[1], b)-(0 if i else 0), 0, 0)
                r = (min(h[0], b), h[1]-4, max(h[0], b), h[1]+4) if i == 0 else (h[0]-4, min(h[1], b), h[0]+4, max(h[1], b))
                opts.append((d + (500 if clash(r) else 0), r))
            c, r = min(opts, key=lambda o: o[0]); cost += c + (30 if c > 32 else 0)
            if r: A.append(r)
        return A, cost
    grid = range(int(lo)+20, int(hi)-15, 4)
    bad = {b for b in grid if any((z[0]-3 < b < z[2]+3) if i == 0 else (z[1]-3 < b < z[3]+3) for z in zones)}
    ok = [b for b in grid if b not in bad]
    R = random.Random(4); seen = {}
    def score(bars):
        if bars not in seen:
            g = [b-a for a, b in zip((lo,)+bars, bars+(hi,))]
            A, c = arms(list(bars)); seen[bars] = (c + .15*max(g) + sum(300 for v in g if v < 18 or v > 90), A)
        return seen[bars]
    for _ in range(40):                              # start anywhere, then move one bar at a time while it helps
        cur = tuple(sorted(R.sample(ok, count))); c = score(cur)[0]; better = True
        while better:
            better = False
            for k in range(count):
                for b in ok:
                    if b in cur: continue
                    new = tuple(sorted(cur[:k] + (b,) + cur[k+1:])); s = score(new)[0]
                    if s < c - 1e-9: cur, c, better = new, s, True
        if best is None or c < best[0]: best = (c, cur, score(cur)[1])
    return best

def rects(rs, tag): return "".join(f"    {tag}{k} = rect({n(r[2]-r[0])}, {n(r[3]-r[1])}, center: [{n((r[0]+r[2])/2)}, {n((r[1]+r[3])/2)}])\n" for k, r in enumerate(rs))
def circles(hs, tag, d): return "".join(f"    {tag}{k} = circle(d: {d}, center: [{n(h[0])}, {n(h[1])}])\n" for k, h in enumerate(hs))

def grid_block(name, z, height, outer, window, bars, arms, holes, minus="", minus_names=()):
    names = [f"bar{k}" for k in range(len(bars))] + [f"arm{k}" for k in range(len(arms))] + [f"boss{k}" for k in range(len(holes))]
    groups = [names[k:k+10] for k in range(0, len(names), 10)]          # the builder refuses very long formulas
    lines = "".join(f"    set{k} = {' + '.join(g)}\n" for k, g in enumerate(groups))
    out = "((outer - window) + " + " + ".join(f"set{k}" for k in range(len(groups))) + ")" + "".join(f" - {m}" for m in minus_names)
    return f"  sketch {name}_plan on xy({n(z)}) {{\n    outer = {outer}\n    window = {window}\n{rects(bars, 'bar')}{rects(arms, 'arm')}{circles(holes, 'boss', 9)}{minus}{lines}    outline = {out}\n  }}\n  {name} = extrude({name}_plan, {n(height)})\n"

def write_frame(P, name, level, note):
    f = P / f"frame_{name}.part.txt"; t = f.read_text()
    a, b = t.index("  sketch grid_plan"), t.index("  sketch blocks_plan")
    if name == "keys": a = t.index("  sketch grid_plan"); b = t.index("  // Lip under")
    old = t[a:b]; notches = "".join(l + "\n" for l in old[old.index("ribs_plan"):].splitlines() if "notch_" in l and "rect(" in l) if "notch_" in old else ""
    nn = re.findall(r"(notch_\w+) =", notches)
    holes = hole_places(level); extra = hole_places("under") if name == "lower" else CLIP_HOLES + hole_places("hung") if name == "keys" else []
    if name == "keys":
        border = lambda h: h[1] > 108.5 or h[1] < -14.5 or abs(h[0]) > 153.5
        _, bars, arms = struts(holes + extra + COVER_HOLES, "x", (-18.5, 112.5), [], 3, border)
        bar = [(-160.5, y-3, 160.5, y+3) for y in bars]
        # The front edge is set back 10 mm so the frame lifts past the hinge blocks and ribbon guides. Two legs reach the wall for screws.
        bar += [(-67, 112, -53, 126.5), (53, 112, 67, 126.5)]
        outer, window = "rect(323, 139, center: [0, 47])", "rect(307, 123, center: [0, 47])"
        fan = "    fan = rect(19, 72, center: [-153.5, -54])\n"
        new = grid_block("grid", 72, 3, outer, window, bar, arms, holes+extra+COVER_HOLES) + grid_block("ribs", 66, 6, outer, window, bar, arms, holes+extra+COVER_HOLES, notches, nn)
        z = 75
    else:
        lim = (-157.5, 157.5); border = lambda h: abs(h[0]) > 153.5 or abs(h[1]) > 118.5
        zones = strap_zones(LOW, 18.5) if name == "main" else []
        gun = BACK["machina_pick_gun"]; skip = (gun[0]-109, gun[1]-19, gun[0]+109, gun[1]+19)
        if name == "lower": zones = [(gun[0]-13, skip[1], gun[0]+13, skip[3])]
        cost, bars, arms = struts(holes + extra, "y", lim, zones, 5 if name == "main" else 6, border)
        bar = [(x-3, -125.5, x+3, 125.5) for x in bars]
        outer, window = "rect(323, 253)", "rect(307, 237)"
        zg, zr, hr = (0, -6, 6) if name == "main" else (-33, -38, 5)
        if name == "lower":
            notches, nn = f"    skip = rect(218, 38, center: [{n(gun[0])}, {n(gun[1])}])\n", ["skip"]
            new = grid_block("grid", zg, 3, outer, window, bar, arms, holes+extra) + grid_block("ribs", zr, hr, outer, window, bar, arms, holes+extra, notches, nn)
        else: new = grid_block("grid", zg, 3, outer, window, bar, arms, holes, notches, nn) + grid_block("ribs", zr, hr, outer, window, bar, arms, holes, notches, nn)
        z = 3 if name == "main" else -30
    t = t[:a] + note + new + t[b:]
    ins = frame("top_face", (0, 0, z)) + f"  // Holes for M3 heat-set inserts, one under every holder screw.\n  holder_inserts = hole(top_face, at: {pts([h[:2] for h in holes])}, d: 4, depth: 6.5)\n"
    if name == "lower": ins += frame("under_face", (0, 0, -38), (0, 0, -1)) + f"  under_inserts = hole(under_face, at: {pts([(h[0], -h[1]) for h in extra])}, d: 4, depth: 6.5)\n"
    if name == "keys": ins += f"  // Plain holes for the antenna clip's nylon screws and nuts.\n  clip_holes = hole(top_face, at: {pts([h[:2] for h in CLIP_HOLES])}, d: 3.4)\n" + frame("under_face", (0, 0, 66), (0, 0, -1)) + f"  under_inserts = hole(under_face, at: {pts([(h[0], -h[1]) for h in hole_places('hung')])}, d: 4, depth: 6.5)\n  // Holes for M3 heat-set inserts under the cable cover's posts.\n  cover_inserts = hole(top_face, at: {pts([h[:2] for h in COVER_HOLES])}, d: 4, depth: 6.5)\n"
    if name == "keys" and "rect(280, 14" in t:                         # make room for the fan brackets: two blocks moved along the wall, and the lip a little shorter
        for i, y0, y1 in ((4, 20, KEYS_RIGHT[0]), (5, 110, KEYS_RIGHT[1])): t = sub(t, rf"center: \[157\.5, {y0}\]", f"center: [157.5, {y1}]")
        t = sub(t, r"(?<=insert_right_plan on yz\(162\) \{\n).*?(?=  \})", f"    h0 = circle(d: 4, center: [{KEYS_RIGHT[0]}, 67])\n    h1 = circle(d: 4, center: [{KEYS_RIGHT[1]}, 67])\n")
        t = sub(t, r"rect\(280, 14, center", "rect(272, 14, center"); t = sub(t, r"rect\(280, 6\.5, center", "rect(272, 6.5, center")
    k = t.index("  frame origin_frame"); t = t[:k] + ins + t[k:]; f.write_text(t)
    longest = max([max(r[2]-r[0], r[3]-r[1]) for r in arms] or [0]); print(f"{name}: bars at {[n(b) for b in bars]}, {len(arms)} arms, longest {longest:.0f} mm, {len(holes)} + {len(extra)} holes")

def sub(t, pattern, new, count=1):
    t2, k = re.subn(pattern, lambda m: new, t, flags=re.M | re.S); assert k == count, (pattern, k); return t2

def write_shell(P):
    f = P / "shell.part.txt"; t = f.read_text()
    for nm in "power_jack power_switch sma_left alfa_port kb_intake lid_latch_seats".split():
        t = sub(t, rf"^  sketch {nm}_plan on .*?^  \w+ = cut\({nm}_plan[^\n]*\n", "")
    t = sub(t, r"^  // Exhaust fan opening, 40 x 10 mm\n  sketch exhaust_plan .*?depth: 5\)\n", "")
    t = sub(t, r"^  // Magnets to hold the lid shut[^\n]*\n", "")
    t = sub(t, r"^  // rough: port positions are placeholders[^\n]*\n", "")
    grille = lambda nm, wall, y, z, dep: f"""  sketch {nm}_plan on yz({wall}) {{
    round = circle(d: 36, center: [{y}, {z}])
    b0 = rect(2.5, 40, center: [{y-9}, {z}])
    b1 = rect(2.5, 40, center: [{y}, {z}])
    b2 = rect(2.5, 40, center: [{y+9}, {z}])
    outline = round - b0 - b1 - b2
  }}
  {nm} = cut({nm}_plan, depth: {dep})
  sketch {nm}_screws_plan on yz({wall}) {{
    a = circle(d: 3.4, center: [{n(y-(FAN_EAR if nm in FAN_ACROSS else 0))}, {n(z-(0 if nm in FAN_ACROSS else FAN_EAR))}])
    b = circle(d: 3.4, center: [{n(y+(FAN_EAR if nm in FAN_ACROSS else 0))}, {n(z+(0 if nm in FAN_ACROSS else FAN_EAR))}])
  }}
  {nm}_screws = cut({nm}_screws_plan, depth: {dep})
"""
    py, pz = PANEL; grilles = "".join(grille(k, 166, o[1], o[2], 5) for k, (o, s) in FANS.items())
    hx = [x+a for x in HINGE_X for a, _ in HC.HOLES]; gx = [x+a for x in GUIDE_X for a, _ in RG.HOLES]
    new = f"""  // Opening behind the port panel (port_panel.part), with a boss inside each corner for its screws.
  sketch panel_open_plan on yz(-162) {{ outline = rect(100, {PP.OPEN}, center: [{py}, {pz}]) }}
  panel_open = cut(panel_open_plan, depth: 4)
  sketch panel_boss_plan on yz(-162.5) {{
""" + "".join(f"    p{i} = rect(9, 9, center: [{py+a}, {pz+b}])\n" for i, (a, b) in enumerate(PP.SCREWS)) + f"""  }}
  panel_bosses = extrude(panel_boss_plan, 6.5)
  sketch panel_insert_plan on yz(-157.5) {{
""" + "".join(f"    p{i} = circle(d: 4, center: [{py+a}, {pz+b}])\n" for i, (a, b) in enumerate(PP.SCREWS)) + f"""  }}
  panel_inserts = cut(panel_insert_plan, depth: 8)
  // Separate antenna holes for the RTL-SDR (y 52) and the HackRF (y -60), on the wall opposite the Alfa's. They used to share one.
  sketch radio_ports_plan on yz(166) {{
    rtl_sdr = circle(d: 6.5, center: [52, 45])
    hackrf = circle(d: 6.5, center: [-60, 45])
  }}
  radio_ports = cut(radio_ports_plan, depth: 5)
  // Round grilles and screw holes for the two fan brackets.
{grilles}{write_vents()}  // Screw holes for the hinges and the ribbon guides, through the hinge-side wall.
  sketch hinge_screws_plan on xz(-126.8) {{
{circles([(x, HINGE_ROW[0]) for x in hx], 'h', 4.5)}  }}
  hinge_screws = cut(hinge_screws_plan, depth: 3.7)
  // Countersunk, because a closing strap runs over them.
{frame('hinge_wall_out', (0, 130, 0), (0, 1, 0))}  guide_screws = hole(hinge_wall_out, at: {pts([(x, -90) for x in gx])}, d: 3.4, countersink_d: 6.6)
  // One screw hole a side for the lid cords' eyes.
  sketch cord_screws_plan on yz(166) {{ outline = circle(d: 3.4, center: [{CORD_Y}, 112]) }}
  cord_screw_right = cut(cord_screws_plan, depth: 5)
  sketch cord_screws_left_plan on yz(-162) {{ outline = circle(d: 3.4, center: [{CORD_Y}, 112]) }}
  cord_screw_left = cut(cord_screws_left_plan, depth: 4)
  // Screw holes for the two latch magnet blocks.
  sketch latch_right_plan on yz(166) {{
{circles([(LATCH_Y+a, 114+b) for a, b in LB.SCREWS], 'm', 2.8)}  }}
  latch_right = cut(latch_right_plan, depth: 5)
  sketch latch_left_plan on yz(-162) {{
{circles([(LATCH_Y+a, 114+b) for a, b in LB.SCREWS], 'm', 2.8)}  }}
  latch_left = cut(latch_left_plan, depth: 4)
"""
    t = sub(t, r"(?<=keys_screws_right_plan on yz\(165\.5\) \{\n).*?(?=  \})", f"    h0 = circle(d: 3.4, center: [{KEYS_RIGHT[0]}, 67])\n    h1 = circle(d: 3.4, center: [{KEYS_RIGHT[1]}, 67])\n")
    t = sub(t, r"(?<=frame lid_hinge_deck = place\(origin: \[0, )130, 120", f"{n(PIN[0])}, {n(PIN[1])}")
    k = t.index("  // Screw holes: M4 for the back plate"); t = t[:k] + new + t[k:]
    t = sub(t, r"^  frame lid_fan_frame = [^\n]*\n", frame("fan_1_frame", FANS["fan_1"][0], (-1, 0, 0), (0, 0, -1)))
    t = sub(t, r"^  frame intake_fan_frame = [^\n]*\n", "".join(frame(f"{k}_frame", FANS[k][0], (-1, 0, 0), (0, 0, -1)) for k in ("fan_2", "fan_3")))
    t = sub(t, r"^  // Exhaust fan on top of the lid[^\n]*\n", "  // Three fans on the inside of the right wall (the lower end when worn), behind their grilles, each held by fan_bracket.part. They blow out: the side with the struts and the name faces the wall.\n")
    t = sub(t, r"^  // Intake fan on the inside of the left wall[^\n]*\n", "")
    for nm in "front_vents back_intake lower_intake lower_exhaust t3_intake t3_exhaust kb_exhaust".split():      # the first set of slots, some of them right beside a fan
        t = sub(t, rf"^  sketch {nm}_plan on [^\n]*\n  {nm} = cut\([^\n]*\n", "")
    t = re.sub(r"^  // (Ports and vents\.|Airflow: intake slot|Lower-level airflow|Third-tier airflow|Keyboard-tier airflow)[^\n]*\n", "", t, flags=re.M)
    y, (za, zb) = PANEL[0] + PP.PORTS["sma_a"][0], (PANEL[1]-8, PANEL[1]+8)
    t = sub(t, r"^  frame ant_a_hinge_deck = [^\n]*\n", frame("ant_a_hinge_deck", (-173, y, za), (0, 0, -1), (-1, 0, 0)))
    t = sub(t, r"^  frame ant_b_hinge_deck = [^\n]*\n", frame("ant_b_hinge_deck", (-173, y, zb), (0, 0, -1), (-1, 0, 0)))
    t = re.sub(r"^  color (power_jack|power_switch|sma_ports|alfa_port|exhaust|kb_intake|lid_latch_seats)\.[^\n]*\n", "", t, flags=re.M)
    t = t.replace("  color rails.sides", '  color panel_bosses.sides "#8a8f98"\n  color panel_bosses.end "#8a8f98"\n  color rails.sides', 1)
    f.write_text(t)

def screens_text():
    z = 120 - BZ.SPARE - 15; b = ""
    for nm, y, s in (("near", BZ.OFF-1, 1), ("far", -BZ.OFF-1, -1)):
        r = lambda k, x, dy, w, h, z0, t, c="": f"  sketch {nm}_{k}_plan on xy({n(z0)}) {{ outline = rect({w}, {h}, center: [{n(s*x)}, {n(y+s*dy)}]{c}) }}\n  {nm}_{k} = extrude({nm}_{k}_plan, {t})\n"
        b += r("glass", 0, 0, *BZ.GLASS[:2], z, 1.5, ", corner: 8") + r("back", -3, 0, 164.8, 97.9, z+1.5, 4.32) + r("ribbon_socket", 16.5, 0, 8.9, 21.4, z+5.8, 2.7) + r("power_socket", 2.7, 21, 7.7, 5.2, z+5.8, 3.4)
        b += f"  sketch {nm}_posts_plan on xy({n(z+5.8)}) {{\n" + "".join(f"    p{i} = circle(d: 5, center: [{n(s*x)}, {n(y+dy)}])\n" for i, (x, dy) in enumerate([(-20.1, -24.5), (-20.1, 24.5), (37.8, -24.5), (37.8, 24.5)])) + f"  }}\n  {nm}_posts = extrude({nm}_posts_plan, 9.2)\n"
        for k in ("glass", "back", "ribbon_socket", "power_socket", "posts"): b += "".join(f'  color {nm}_{k}.{q} "{"#e6b800" if k == "glass" else "#b9bcc2"}"\n' for q in ("sides", "start", "end"))
    return b
def write_lid(P):
    f = P / "lid.part.txt"; t = f.read_text()
    t = sub(t, r"^  // Two Raspberry Pi Touch Display 2.*?^  screen = extrude[^\n]*\n", "")
    t = sub(t, r"^  // Magnets to hold the lid shut.*?^  lid_latch_seats = cut[^\n]*\n", f"""  // Latch magnets, straight above the ones in latch_magnet_block.part. They used to miss by 13.5 mm.
  sketch lid_latch_seats_plan on xy(121.6) {{
    seat_a = circle(d: 10.1, center: [-{LATCH_X}, {LATCH_Y}])
    seat_b = circle(d: 10.1, center: [{LATCH_X}, {LATCH_Y}])
  }}
  lid_latch_seats = cut(lid_latch_seats_plan, depth: 1.6)
  // Screw holes: countersunk for the screen bezel, plain for the hinge leaves.
{frame("top_face", (0, 0, 123))}  bezel_screws = hole(top_face, at: {pts([(x, y-1) for x, y in BZ.EARS])}, d: 3.4, countersink_d: 6.6)
  hinge_screws = hole(top_face, at: {pts([(x+a, HINGE_ROW[1]) for x in HINGE_X for a, _ in HL.HOLES])}, d: 4.5)
  // Screws for the steel side plates; the second pair also holds the cords' eyes
  cord_screws = hole(top_face, at: {pts([(s*(HINGE_X[1]+x), y+HINGE_ROW[1]-HL.ROW) for x, y in HL.SIDE for s in (-1, 1)])}, d: 3.4, countersink_d: 6.6)
""")
    t = sub(t, r"(?<=frame lid_hinge = place\(origin: \[0, )130, 120", f"{n(PIN[0])}, {n(PIN[1])}")
    t = t.replace("circle(d: 10,", "circle(d: 10.1,").replace("cut(cover_transit_seats_plan, depth: 1.5)", "cut(cover_transit_seats_plan, depth: 1.6)")
    t = re.sub(r"^  color screen\.[^\n]*\n", "", t, flags=re.M).replace("made by print\n", "made by print(walls: 6, infill: 40)\n", 1); f.write_text(t)
    (P / "screens.part.txt").write_text(f"""partdown 2
part "Two 7 inch screens" {{
  made by "bought"
  // Raspberry Pi Touch Display 2, 7 inch, from the maker's own file: glass, metal back, ribbon and power sockets, and the four posts that reach the lid.
  // The far screen is turned end for end, so its ribbon socket is on the other side.
{screens_text()}  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}}
""")

def write_cover_and_plate(P):
    f = P / "cover.part.txt"; t = f.read_text()
    t = sub(t, r"^  // 4 magnet bosses.*?^  magnets = extrude[^\n]*\n", f"""  // Four magnets, level with the posts' ends. They used to stick out and fill the pockets they were meant to meet.
  sketch magnets_plan on xy(1.6) {{
    mag_a = circle(d: 10.1, center: [-155, 120])
    mag_b = circle(d: 10.1, center: [155, 120])
    mag_c = circle(d: 10.1, center: [-155, -120])
    mag_d = circle(d: 10.1, center: [155, -120])
  }}
  magnets = cut(magnets_plan, depth: 1.6)
  // Room for the hinge leaves on top of the lid. 3.5 mm deep, for 1.5 mm leaves and their screw heads
  sketch hinge_room_plan on xy(3.5) {{
    a = rect(53, 5, center: [-120, 129])
    b = rect(53, 5, center: [120, 129])
  }}
  hinge_room = cut(hinge_room_plan, depth: 3.5)
""")
    t = re.sub(r"^  color magnets\.[^\n]*\n", "", t, flags=re.M); f.write_text(t)
    f = P / "back_plate.part.txt"; t = f.read_text()
    t = t.replace("on xy(-78.5) {", "on xy(-78.4) {").replace("circle(d: 10,", "circle(d: 10.1,").replace("cut(cover_magnet_seats_plan, depth: 1.5)", "cut(cover_magnet_seats_plan, depth: 1.6)")
    t = sub(t, r"^  // Low ribs the bottom layer.*?^  rest = extrude[^\n]*\n", """  // Two stiffening ribs, clear of the holders.
  sketch rest_plan on xy(-72) {
    r0 = rect(300, 6, center: [0, 95])
    r1 = rect(220, 6, center: [40, -20])
  }
  rest = extrude(rest_plan, 3)
""")
    # Longer tabs with rounded feet, each bolted through: the stress test pulled the old 14 mm ones off along the print's layers
    t = sub(t, r"^    b0 = rect.*?^    b9 = [^\n]*\n", "".join(f"    b{i} = rect({n(w)}, {n(h)}, center: [{n(x)}, {n(y)}])\n" for i, (x, y, w, h) in enumerate(TABS)))
    t = sub(t, r"^  tabs = extrude\(tabs_plan, 12\)\n", """  tabs = extrude(tabs_plan, 12)
  tab_rounds = fillet(edges(tabs.sides, back_pad.end), 5)
  sketch trim_plan on xy(-59) { outline = rect(340, 270) - rect(323, 253) }
  trim = cut(trim_plan, depth: 13)
""" + frame("under_face", (0, 0, -80), (0, 0, -1)) + f"  // M3 x 25 countersunk screws from the outside, nuts on top of the tabs, so the layers can't peel apart\n  tab_bolts = hole(under_face, at: {pts([(x, -y) for x, y in TAB_BOLTS])}, d: 3.4, countersink_d: 6.6)\n")
    t = t.replace("made by print\n", "made by print(walls: 6, infill: 40)\n", 1)
    ph = [(x+a*0+b, y+a) for x, y in PLATES for a, b in SP.HOLES]
    new = f"""  // Recesses on the outside for the four aluminum strap plates, and holes for their M4 heat-set inserts, put in from the inside.
  sketch strap_seat_plan on xy(-78) {{
""" + "".join(f"    s{i} = rect(40.4, 60.4, center: [{x}, {y}], corner: 4)\n" for i, (x, y) in enumerate(PLATES)) + f"""  }}
  strap_seats = cut(strap_seat_plan, depth: 2)
{frame("inner_face", (0, 0, -72))}  strap_inserts = hole(inner_face, at: {pts(ph)}, d: 5.6)
  // Two shallow channels for the straps that go round the whole case, so they lie flush under the back padding and can't slide sideways.
  sketch strap_channels_plan on xy(-78.4) {{
    a = rect(26.5, 260, center: [{STRAP_X[0]}, 0])
    b = rect(26.5, 260, center: [{STRAP_X[1]}, 0])
  }}
  strap_channels = cut(strap_channels_plan, depth: 1.6)
  // Holes for M3 heat-set inserts, one under every holder screw.
  holder_inserts = hole(inner_face, at: {pts([h[:2] for h in hole_places("back")])}, d: 4, depth: 6.5)
"""
    k = t.index("  frame origin_frame"); f.write_text(t[:k] + new + t[k:])

COL = {"#d9534f": "pi_cells ups_board pi_board pi_usb2 pi_usb3 pi_ethernet nvme_board rtc_battery power_splitter", "#3a7bd5": "hackrf rtl_sdr alfa panda_pau0f crazyradio sonoff_zbdongle_p nrf52840_dongle_1 nrf52840_dongle_2 lora_sx1262 adsb_strip ant500 uhf_reader usb_gps", "#2fa36b": "proxmark3_easy chameleon_ultra acr39u_reader espkey", "#8a6fd1": "keyboard trackpad"}
def write_interior(P):
    colour = {d: c for c, ds in COL.items() for d in ds.split()}
    b = '  made by "bought"\n\n  // Plain boxes for the bought parts, each sitting in its printed holder. rough: sizes and their sources are in custom_parts/devices.py; boxes only, no plugs or cables\n'
    def box(nm, l, w, x, y, z, h, down=False):
        c = colour.get(nm, "#c9a227")
        return f"  sketch {nm}_plan on xy({n(z-h if down else z)}) {{ outline = rect({n(l)}, {n(w)}, center: [{n(x)}, {n(y)}]) }}\n  {nm} = extrude({nm}_plan, {n(h)})\n" + "".join(f'  color {nm}.{s} "{c}"\n' for s in ("sides", "start", "end"))
    for lev, (devs, z, up) in LEVELS.items():
        for d, (x, y, r) in devs.items():
            l, w, h = SIZE[d]; l, w = (w, l) if r else (l, w); b += box(d, l, w, x, y, z+3*up, h, up < 0)
    b += "  // Raspberry Pi 5 on the Geekworm X1206, with their X1001 board and the SSD on 17 mm spacers on top. Board and hole places from Geekworm's file; four 21700 cells underneath\n"
    x0, y0, z0, x1, y1, z1 = PI_BOXES["pi_cells"]; Y = [y0+10.6+21.23*i for i in range(4)]; zc = z0+10.65
    b += box("cell_holder", x1-x0, y1-y0, (x0+x1)/2, (y0+y1)/2, 19, z1-19) + f"  sketch cells_plan on yz({n(x0+4.6)}) {{\n" + "".join(f"    c{i} = circle(d: 21.2, center: [{n(y)}, {n(zc)}])\n" for i, y in enumerate(Y)) + "  }\n  cells = extrude(cells_plan, 70.8)\n"
    b += "  // Two DS18B20 temperature sensors in the dips between the cells, on their open side, held with polyimide tape\n" + f"  sketch temp_sensors_plan on yz(-107) {{\n" + "".join(f"    s{i} = circle(d: 4.6, center: [{n((Y[k]+Y[k+1])/2)}, {n(zc-7.7)}])\n" for i, k in enumerate((0, 2))) + "  }\n  temp_sensors = extrude(temp_sensors_plan, 5)\n"
    b += "  // Heat switch in the 12 V lead, its metal cap against a cell, held with aluminum tape. Cantherm CS704525Y: opens at 45 C, 16.2 mm across, 12.3 mm deep, terminals out to the sides\n" + f"  sketch heat_switch_plan on xy({n(z0-12.4)}) {{ outline = circle(d: 16.2, center: [{n(HEAT_SWITCH[0])}, {n(HEAT_SWITCH[1])}]) }}\n  heat_switch = extrude(heat_switch_plan, 12.3)\n"
    b += box("heat_switch_tabs", 34, 6.3, *HEAT_SWITCH, z0-11, .8).replace("#c9a227", "#b8bcc2")
    b += "".join(f'  color {k}.{q} "{c}"\n' for k, c in (("heat_switch", "#1b1b1b"), ("cells", "#d9534f"), ("temp_sensors", "#1b1b1b")) for q in ("sides", "start", "end"))
    for k, (x0, y0, z0, x1, y1, z1) in list(PI_BOXES.items())[1:]: b += box(k, x1-x0, y1-y0, (x0+x1)/2, (y0+y1)/2, z0, z1-z0)
    b += "  // The clock's coin cell, held by its own sticky pad\n" + box("rtc_battery", 20.2, 3.3, RTC[0], RTC[1]-1.65, RTC[2]-10.1, 20.2)
    b += "  // Keyboard: Redragon K617 Fizz, 11.5 x 3.9 x 1.4 in from the maker. Its USB-C socket is on the left end. 8 mm under the closed screens\n" + box("keyboard", *KEYBOARD[:2], *KEYBOARD_AT, 61, KEYBOARD[2])
    b += "  // Soft foam strips in the gaps at the keyboard's two ends. They keep the fans' air under the keyboard when the lid is open, and hide the cables. Cut to fit the real keyboard\n"
    for nm, s in (("foam_left", -1), ("foam_right", 1)): b += box(nm, 15.8, 102.4, s*154, -75.4, 84, 10).replace("#c9a227", "#2b2d30")
    ax0, ax1, az0, az1 = LORA_ANT; b += "  // Sticker antenna for the LoRa radio, 915 MHz, on the inside of the front wall; upright when the deck is worn. Molex 105262, 79 x 10 mm\n" + box("lora_antenna", ax1-ax0, .3, (ax0+ax1)/2, -126.85, az0, az1-az0).replace("#c9a227", "#3a7bd5")
    b += "  // 1090 MHz strip antenna, 170 x 20 x 2 mm\n" + box("adsb_strip", 170, 20, *CLIP, 78.1, 2)
    (P / "interior.part.txt").write_text('partdown 2\npart "Backpack deck interior" {\n' + b + "\n  frame origin_frame = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n")

def generic_holder():
    """One adjustable holder file for the design; each use gives its own sizes."""
    t = _holder.build("Device holder", 80.0, 40.0, 10.0)
    return t

def hinge_leaf(case):
    """Half of a bought plain hinge, with its own knuckles: three on the case's half, two on the lid's, 0.4 mm apart."""
    y, z = PIN; row, p = (HINGE_ROW[0], z) if case else (HINGE_ROW[1], y); on = "xz(-131.5)" if case else "xy(123)"; K = (-20.3, 0, 20.3) if case else (-10.15, 10.15)
    # the leaf stops 4 mm short of the pin, and short necks run on to its knuckles
    b = f"  sketch leaf_plan on {on} {{\n    leaf = rect(50.8, 15.3, center: [0, {n(p-11.65)}])\n" + "".join(f"    n{i} = rect(9.7, 4.5, center: [{n(x)}, {n(p-2.25)}])\n" for i, x in enumerate(K))
    b += f"    a = circle(d: 5.2, center: [-18.4, {n(row)}])\n    b = circle(d: 5.2, center: [18.4, {n(row)}])\n    outline = leaf + " + " + ".join(f"n{i}" for i in range(len(K))) + " - a - b\n  }\n  leaf = extrude(leaf_plan, 1.5)\n"
    b += "".join(f"  sketch k{i}_plan on yz({n(x-4.85)}) {{ outline = circle(d: 6.4, center: [{n(y)}, {n(z)}]) }}\n  k{i} = extrude(k{i}_plan, 9.7)\n" for i, x in enumerate(K))
    c = "".join(f'  color {k}.{q} "#c2c7cf"\n' for k in ["leaf"] + [f"k{i}" for i in range(len(K))] for q in ("sides", "start", "end"))
    return f'partdown 2\npart "Plain hinge, {"case" if case else "lid"} half" {{\n  made by "bought"\n  // Everbilt 29197, stainless, 2 x 1.5 in. rough: hole places are scaled from the shop\'s photo, and the 1.5 mm leaf is assumed\n{b}{c}' + frame("seat", (0, 0, 0)) + "}\n"
PACK_STRAP = """partdown 2
part "Closing strap" {
  material "Nylon webbing"
  made by sew

  // 25 mm webbing right round the case, over the lid and the tray, with a side-release buckle on the front side. Keeps the lid shut and the tray on while walking; the magnets only place them.
  sketch loop_plan on yz(-12.5) {
    outer = rect(263.2, 274.4, center: [0, 57.4])
    inner = rect(260.4, 271.6, center: [0, 57.4])
    outline = outer - inner
  }
  loop = extrude(loop_plan, 25)
  // The buckle, for looks: a slotted body with two side windows
  sketch buckle_plan on xz(131.6) {
    body = rect(32, 52, center: [0, 88], corner: 4)
    window_a = rect(5, 14, center: [-11, 92])
    window_b = rect(5, 14, center: [11, 92])
    bar = rect(26, 3, center: [0, 68])
    outline = body - window_a - window_b - bar
  }
  buckle = extrude(buckle_plan, 9)
  color loop.sides "#2e3b2e"
  color loop.start "#2e3b2e"
  color loop.end "#2e3b2e"
  color buckle.sides "#1b1b1b"
  color buckle.start "#1b1b1b"
  color buckle.end "#1b1b1b"
  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
"""
FAN_PART = """partdown 2
part "Fan, 40 x 40 x 10 mm" {
  made by "bought"
  // Noctua NF-A4x10 5V: 40 x 40 x 10 mm from the maker, 12 with its rubber pads (assumed the same pads as the 20 mm one). Drawn simply; z 0 is the wall.
  sketch frame_plan on xy(1) {
    body = rect(40, 40, corner: 3)
    bore = circle(d: 37.5)
    outline = body - bore
  }
  body = extrude(frame_plan, 10)
  sketch hub_plan on xy(3) {
    hub = circle(d: 17)
    a = rect(37.9, 2.4)
    b = rect(2.4, 37.9)
    outline = hub + a + b
  }
  hub = extrude(hub_plan, 7)
  sketch pads_plan on xy {
    p0 = rect(6, 6, center: [16.5, 16.5])
    p1 = rect(6, 6, center: [-16.5, 16.5])
    p2 = rect(6, 6, center: [16.5, -16.5])
    p3 = rect(6, 6, center: [-16.5, -16.5])
  }
  pads = extrude(pads_plan, 12)
  color body.sides "#8B6F47"
  color body.start "#8B6F47"
  color body.end "#8B6F47"
  color hub.sides "#5b3a29"
  color hub.start "#5b3a29"
  color hub.end "#5b3a29"
  color pads.sides "#5b3a29"
  color pads.start "#5b3a29"
  color pads.end "#5b3a29"
  frame origin_frame = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
"""
def placements():
    """name: (part file, frame it hangs on, origin, z, x)."""
    U, X = (0, 0, 1), (1, 0, 0); out = {}
    for lev, (devs, z, up) in LEVELS.items():
        for d, (x, y, r) in devs.items():
            out["h_" + d] = (f"h_{d}.part", "deck", (x, y, z), (0, 0, up), (0, 1, 0) if r else X)
    out["pi_mount"] = ("pi_battery_mount.part", "deck", (*PI, 3), U, X)
    out["strip_clip"] = ("antenna_strip_clip.part", "deck", (*CLIP, 75), U, X)
    for s in ("left", "right"): out[f"cable_cover_{s}"] = (f"cable_cover_{s}.part", "deck", (0, 0, 75), U, X)
    out["port_panel"] = ("port_panel.part", "deck", (-165, *PANEL), (-1, 0, 0), (0, 1, 0))
    for k, (o, s) in FANS.items(): out[f"{k}_bracket"] = ("fan_bracket.part", "deck", o, (s, 0, 0), (0, -1, 0) if k in FAN_ACROSS else (0, 0, -1))
    for i, x in enumerate(HINGE_X):
        out[f"hinge_case_{i}"] = ("hinge_plate_case.part", "deck", (x, 127, HINGE_ROW[0]+HC.ROW), (0, 1, 0), X)
        out[f"hinge_lid_{i}"] = ("hinge_plate_lid.part", "lid", (x, HINGE_ROW[1]-HL.ROW, 120), U, X) if x > 0 else ("hinge_plate_lid.part", "lid", (x, HINGE_ROW[1]-HL.ROW, 120-HL.T), (0, 0, -1), (-1, 0, 0))
        out[f"hinge_leaf_case_{i}"] = ("hinge_leaf_case.part", "deck", (x, 0, 0), U, X)
        out[f"hinge_leaf_lid_{i}"] = ("hinge_leaf_lid.part", "lid", (x, 0, 0), U, X)
    for i, x in enumerate(GUIDE_X): out[f"ribbon_guide_{i}"] = ("ribbon_cable_guide.part", "deck", (x, 127, 90), (0, 1, 0), X)
    for i, s in enumerate((1, -1)):
        out[f"cord_eye_case_{i}"] = ("cord_eye.part", "deck", (162*s, CORD_Y, 112), (-s, 0, 0), (0, -1, 0))
        out[f"cord_eye_lid_{i}"] = ("cord_eye.part", "lid", (CORD_X*s, CORD_Y, 120-HL.T), (0, 0, -1), (0, -1, 0))
    for i, x in enumerate(STRAP_X): out[f"pack_strap_{i}"] = ("pack_strap.part", "deck", (x, 0, 0), U, X)
    out["latch_right"] = ("latch_magnet_block.part", "deck", (162, LATCH_Y, 114), U, (-1, 0, 0))
    out["latch_left"] = ("latch_magnet_block.part", "deck", (-162, LATCH_Y, 114), U, X)
    out["bezel"] = ("two_screen_bezel.part", "lid", (0, -1, 120), U, X)
    out["screens"] = ("screens.part", "lid", (0, 0, 0), U, X)
    for i, (x, y) in enumerate(PLATES): out[f"strap_plate_{i}"] = ("strap_plate.part", "deck", (x, y, -78), (0, 0, -1), (0, 1, 0))
    return out

def write_assembly(P):
    import importlib
    f = P / "main.asm.txt"; t = f.read_text()
    for u in ("pico2", "tigard"): t = sub(t, rf"^  use {u} = [^\n]*\n  joint {u}_j = [^\n]*\n", "")
    for old, new in (("lid_fan", "fan_1"), ("intake_fan", "fan_2")): t = sub(t, rf"^  use {old} = [^\n]*\n  joint {old}_j = [^\n]*\n", f'  use {new} = part("fan.part")\n  joint {new}_j = fixed(shell.{new}_frame, {new}.origin_frame, same_way: true)\n' + ('  use fan_3 = part("fan.part")\n  joint fan_3_j = fixed(shell.fan_3_frame, fan_3.origin_frame, same_way: true)\n' if new == "fan_2" else ""))
    t = re.sub(r"^  // (Real component models|Community STL model)[^\n]*\n", "", t, flags=re.M)
    t = re.sub(r", offset_a: place\(origin: \[0, (-2|1), \d+\], z: \[0, 1, 0\], x: \[1, 0, 0\]\)", "", t)
    f.write_text(t); write_parts_list(P)
def write_parts_list(P):
    import importlib
    f = P / "main.asm.txt"; t = f.read_text()
    b = "  // Printed holders, brackets and small parts. Places come from custom_parts/layout.py, so change them there and rebuild.\n"
    for k, (file, on, o, z, x) in placements().items():
        host = "shell.deck_origin" if on == "deck" else "lid.lid_origin"
        fr = lambda v: "[" + ", ".join(n(i) for i in v) + "]"
        b += f'  use {k} = part("{file}")\n  joint {k}_j = fixed({host}, {k}.seat, same_way: true, offset_a: place(origin: {fr(o)}, z: {fr(z)}, x: {fr(x)}))\n'
        if k.startswith("h_"): m = importlib.import_module("parts." + FAMILY[k[2:]]); (P / (file + ".txt")).write_text(m.build(k[2:]))
        elif file.startswith("hinge_leaf"): (P / (file + ".txt")).write_text(hinge_leaf(file == "hinge_leaf_case.part"))
        elif file == "pack_strap.part": (P / (file + ".txt")).write_text(PACK_STRAP)
        elif file != "screens.part": (P / (file + ".txt")).write_text(importlib.import_module("parts." + file[:-5]).build())
    k = t.index("  // Harness cover / ground stand"); f.write_text(t[:k] + b + t[k:])

def update(P):
    """Puts today's device places, sockets and screw holes into a design that layout.py has already rebuilt once. The lid, cover and back plate's shape are left alone."""
    import importlib
    gone = r"^  (frame (top|under)_face = |holder_inserts = |under_inserts = |clip_holes = |cover_inserts = |// Holes for M3 heat-set inserts|// Plain holes for the antenna clip|// Open grid)[^\n]*\n"
    for name, note in (("main", ""), ("lower", ""), ("keys", "")):
        f = P / f"frame_{name}.part.txt"; t = f.read_text(); note = re.search(r"^  // Open grid[^\n]*\n", t, flags=re.M)[0]; f.write_text(re.sub(gone, "", t, flags=re.M)); write_frame(P, name, name, note)
    f = P / "shell.part.txt"; f.write_text(sub(f.read_text(), r"(?<=sketch panel_open_plan on yz\(-162\) \{ outline = rect\(100, )\d+", str(PP.OPEN)))
    f = P / "back_plate.part.txt"; f.write_text(sub(f.read_text(), r"^  holder_inserts = [^\n]*", f"  holder_inserts = hole(inner_face, at: {pts([h[:2] for h in hole_places('back')])}, d: 4, depth: 6.5)"))
    write_interior(P)
    f = P / "main.asm.txt"; t = f.read_text(); a = t.index("  // Printed holders, brackets and small parts."); b = t.index("  // Cables, one part per kind")
    f.write_text(t[:a] + t[b:]); write_parts_list(P)
    used = set(re.findall(r'part\("(h_\w+\.part)"\)', f.read_text()))
    for q in P.glob("h_*.part.txt"):
        if q.name[:-4] not in used: q.unlink()

if __name__ == "__main__":
    import shutil
    if sys.argv[1] == "--update": update(Path(sys.argv[2])); sys.exit()
    old, P = Path(sys.argv[1]), Path(sys.argv[2]); P.mkdir(parents=True, exist_ok=True)
    for f in old.iterdir():
        if f.is_file() and not f.name.startswith(("pi5.", "pico2", "tigard")) and not f.name.endswith((".mesh.txt", ".step", ".stl")): shutil.copy(f, P / f.name)
    write_frame(P, "main", "main", "  // Open grid the holders screw to. Bars and short arms were placed so that every holder screw has a boss under it, and so that nothing crosses the straps of the tall tools below. Notched to slide along the shell's rails.\n")
    write_frame(P, "lower", "lower", "  // Open grid the holders screw to, on both faces: the big tools on top, four thin ones hanging underneath. Ribs are left out above the pick gun.\n")
    write_frame(P, "keys", "keys", "  // Open grid for the parts beside the keyboard; lifts out of the top with the lid open.\n")
    (P / "fan.part.txt").write_text(FAN_PART); (P / "nf_a4x10.step.txt").unlink(missing_ok=True)
    write_shell(P); write_lid(P); write_cover_and_plate(P); write_interior(P); write_assembly(P)
