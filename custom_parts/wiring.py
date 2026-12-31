"""The deck's wiring: what connects to what, and a route for every cable that avoids everything in the case.

usage: python3 wiring.py PROJECT      routes the cables, writes wiring.json, and adds cables_*.part to PROJECT
Deck axes as in layout.py. Lengths are the routed run plus slack for the join and, where a frame has to slide out, a loop.
"""
import heapq, json, math, sys, time
from array import array
from pathlib import Path
import layout as L
from devices import SIZE, FAMILY
from plugs import ZONES, port, zones, spin
from parts import _holder
from lib import read_stl, n
HERE = Path(__file__).parent
RAW = json.loads((HERE / "layout_raw.json").read_text()); FLIP = {**RAW["flips"], "proxmark3_easy": 0}      # turned since: its socket faces the hinge
S = 3.0; X0, Y0, Z0 = -163.5, -130.5, -72; NX, NY, NZ = 110, 88, 65      # grid

# ---- sockets: place, way out, plug (length, width across, thickness). Pi and X1206 places are from Geekworm's file and drawing
px, py = L.PI; dz = 35                     # file height 0 sits at z 35
def dev(d, nm):
    lev = "keys" if d in L.KEYS else "main" if d in L.MAIN else "low" if d in L.LOW else "hung" if d in L.HUNG else "under"
    z, up = {"keys": (75, 1), "main": (3, 1), "low": (-30, 1), "under": (-38, -1), "hung": (66, -1)}[lev]
    (x, y), v, h, pl = port(d, nm, L.KEYS[d] if lev == "keys" else L.HUNG[d] if lev == "hung" else RAW[lev][d], FLIP.get(d, 0), up)
    return (x, y, z + up*h), (*v, 0), pl
def panel(nm, deep, w):
    a, b = L.PP.PORTS[nm]; return (-162, L.PANEL[0]+a, L.PANEL[1]+b), (1, 0, 0), (deep, w, w)
xh = lambda u, v: ((px+54-u, py+42.5-v, 32), (0, 0, 1), (12, 8, 6))
hub = RAW["main"]["usb_hub"]
def hub_port(k):
    """Seven ports on the hub's top, 14 mm apart, from Waveshare's drawing and photo. Right-angle plugs point off to the near side."""
    x, y = spin(-5.1 + (3-k)*14, -9.9, hub[2], FLIP["usb_hub"]); v = (*spin(0, -1, hub[2], FLIP["usb_hub"]), 0)
    return (hub[0]+x+v[0]*7, hub[1]+y+v[1]*7, 3+3+22.5+9), v, (14, 9, 7)
# Redragon K617: the socket is on its left end, about 30 mm from the back and 11 mm up (rough: read off the maker's photo). A right-angle plug turns the cable back along the side.
kb = (-L.KEYBOARD[0]/2, L.KEYBOARD_AT[1]+L.KEYBOARD[1]/2-30, 72)
pad = L.KEYS["trackpad"]
AT = {
    "panel.power": panel("power", 18, 11), "panel.button": panel("button", 22, 13), "panel.usb_c": panel("usb_c", 26, 12), **{f"panel.{k}": ((-148.3, L.PANEL[0]+a+7.5, L.PANEL[1]+b), (0, 1, 0), (.5, 5, 5), [-162, L.PANEL[0]+a-7.5, L.PANEL[1]+b-7.5, -134, L.PANEL[0]+a+7.5, L.PANEL[1]+b+7.5]) for k in ("ethernet", "ethernet_2") for a, b in [L.PP.PORTS[k]]},
    "panel.hdmi": ((-162, L.PANEL[0]+L.PP.PORTS["hdmi"][0], L.PANEL[1]+L.PP.PORTS["hdmi"][1]), (1, 0, 0), (28, 18, 11)),
    "panel.ant_a": panel("sma_a", 11, 9), "panel.ant_b": panel("sma_b", 11, 9),
    "wall.rtl_sdr": ((162, 52, 45), (-1, 0, 0), (14, 9, 9)), "wall.hackrf": ((152, -60, 45), (0, -1, 0), (6, 9, 9), [147, -66, 40.5, 162, -55.5, 49.5]),
    "x1206.12v_in": ((px+23.5, py-43.5, 34.5), (0, -1, 0), (34, 11, 11)), "x1206.5v_a": xh(13, 30.4), "x1206.5v_b": xh(24.5, 30.4), "x1206.button": xh(36, 30.4),
    "pi.usb3_top": ((px-25, py-45.4, 48.8), (0, -1, 0), (34, 15, 7)), "pi.usb3_low": ((px-25, py-45.4, 40.8), (0, -1, 0), (34, 15, 7)),
    "pi.usb2_top": ((px-7, py-45.4, 48.8), (0, -1, 0), (34, 15, 7)), "pi.usb2_low": ((px-7, py-45.4, 40.8), (0, -1, 0), (34, 15, 7)),
    "pi.ethernet": ((px-43.8, py-45.5, 43.7), (0, -1, 0), (26, 13, 11)),
    "pi.rtc": ((px-49.2, py+23.5, 37), (0, 0, 1), (6, 4, 3)),
    "keyboard.usb": ((kb[0]-5, kb[1]+4, kb[2]), (0, 1, 0), (10, 9, 7), [kb[0]-10, kb[1]-6, kb[2]-3.5, kb[0], kb[1]+14, kb[2]+3.5]), "trackpad.usb": ((pad[0]+43, pad[1], 84.5), (1, 0, 0), (12, 6, 5)),
    **{f"{k}.wire": ((147.3, o[1]-15.5, o[2]+15.5), (-1, 0, 0), (.5, 3, 3)) for k, (o, _) in L.FANS.items()}, "fan_1.y": ((143, L.FANS["fan_1"][0][1]-15.5, L.FANS["fan_1"][0][2]+22), (0, -1, 0), (1, 3, 3)),      # through the corner of each bracket's plate
    "cells.temp": ((-61.8, 62.4, 9), (0, 0, 1), (3, 3, 3)), "pi.gpio": ((px+3, py+31, 61), (1, 0, 0), (10, 8, 3)),      # sensor leads come up between the cells' ends and the mount's ring; the Pi's pins are passed up by the SSD board. rough
    "heat_switch": ((L.HEAT_SWITCH[0]+13, L.HEAT_SWITCH[1]-3.5, -5.2), (0, -1, 0), (3, 7, 5)), "splice.12v": ((px+23.5+14, py-43.5-20, 34.5), (0, -1, 0), (10, 9, 9)),      # the switch sits in the plus wire, spliced in beside the board's jack
    "lora_sticker": ((L.LORA_ANT[1]-3, -126.4, L.LORA_ANT[3]-7), (0, 1, 0), (1, 3, 3)),
    "strip.sma": ((L.CLIP[0]+85, L.CLIP[1], 79.3), (1, 0, 0), (14, 9, 8)),
    "rtc_battery": ((L.RTC[0]-10.1, 125.4, L.RTC[2]), (-1, 0, 0), (1, 2, 2)),
}
for d, zs in ZONES.items():
    for z in zs:
        (x, y, h), v, pl = dev(d, z[0]); AT[f"{d}.{z[0]}"] = ((x, y, h), v, pl)
        if z[0].startswith("ant") and d != "lora_sx1262":                              # right-angle plug, with its lead leaving upward
            q = (x+v[0]*7, y+v[1]*7); AT[f"{d}.{z[0]}"] = ((*q, h), (0, 0, 1), (6, 9, 9), [min(x, x+14*v[0])-(4.5 if v[1] else 0), min(y, y+14*v[1])-(4.5 if v[0] else 0), h-5, max(x, x+14*v[0])+(4.5 if v[1] else 0), max(y, y+14*v[1])+(4.5 if v[0] else 0), h+6])

_q = AT["proxmark3_easy.usb"][0]; AT["proxmark3_easy.usb"] = ((_q[0]+4, _q[1]+5, _q[2]), (1, 0, 0), (9, 8, 7), [_q[0]-6, _q[1], _q[2]-3.5, _q[0]+13, _q[1]+10, _q[2]+3.5])      # right-angle plug
def elbow(k, turn, reach):
    """Right-angle plug: the cable leaves along `turn`, `reach` mm from the socket's centre line."""
    p, v, (out, wide, thick) = AT[k][:3]; c = [p[i]+v[i]*out/2 for i in range(3)]; lo, hi = [], []
    for i in range(3):
        h = out/2 if v[i] else (thick if i == 2 else wide)/2; lo.append(c[i]-h); hi.append(c[i]+h)
        if turn[i] > 0: hi[i] = c[i]+reach
        if turn[i] < 0: lo[i] = c[i]-reach
    AT[k] = (tuple(c), turn, (reach, wide, thick), lo+hi)
DOWN, UP = (0, 0, -1), (0, 0, 1)
for k in ("p1", "p2", "p3", "power"): elbow("switch_hub."+k, DOWN, 18)      # they point down, into the open space above the main frame's tools
elbow("switch_hub.p4", (0, 1, 0), 16); elbow("panda_pau0f.usb", UP, 18); elbow("hdmi_capture.usb", UP, 18); elbow("hdmi_capture.hdmi", UP, 20); elbow("tigard.usb", (0, -1, 0), 14)
_q = AT["usb_hub.power"]; AT["splice.5v"] = ((_q[0][0]+14, _q[0][1]+_q[1][1]*8, _q[0][2]+4), (0, 0, 1), (8, 8, 8))      # beside the hub's power plug
for k in range(7): AT[f"hub.{k}"] = hub_port(k)
_b = L.HUNG["power_splitter"]                # wires go in on the side facing the hinge
for k, nm in ((-12, "b"), (-6, "in"), (0, "d"), (6, "c"), (12, "a")): AT[f"block.{nm}"] = ((_b[0]+k, _b[1]+10, 50.5), (0, 1, 0), (3, 4, 4))

AT["guide.near"] = ((35, 125.2, 77), (0, 0, -1), (2, 3, 2)); AT["guide.far"] = ((-14, 125.2, 77), (0, 0, -1), (2, 3, 2)); AT["park.strip"] = ((151, 62, 56), (-1, 0, 0), (12, 9, 8))
# id, group, from, to, outside diameter, tightest bend, slack to add, cable, note
P, U, A, D = "power", "usb", "antenna", "data"
CABLES = [
    ("P1", P, "panel.power", "x1206.12v_in", 4.5, 14, 120, "2-core 18 AWG, 5.5 x 2.1 mm panel jack to 5.5 x 2.1 mm plug, 5 A fuse", "12 V in"),
    ("P2", P, "x1206.5v_a", "usb_hub.power", 4.0, 12, 60, "2-core 22 AWG, XH2.54 to 5 V barrel plug, 3 A fuse", "Hub power"),
    ("P11", P, "splice.5v", "switch_hub.power", 4.0, 12, 60, "2-core 22 AWG, spliced into P2 after its fuse, to a right-angle USB-C power plug", "Switched hub power"),
    ("P3", P, "x1206.5v_b", "block.in", 4.0, 12, 60, "2-core 22 AWG, XH2.54 to the 5 V splitter, 2 A fuse", "Screens and fans"),
    ("P4", P, "block.a", "fan_1.wire", 3.0, 7, 120, "Fan lead with its 300 mm extension", "Fan 1, in the middle"),
    ("P5", P, "block.b", "fan_2.wire", 3.0, 7, 120, "Fan lead with its 300 mm extension", "Fan 2, by the hinge"),
    ("P10", P, "fan_1.y", "fan_3.wire", 3.0, 7, 60, "Second leg of a 2-way fan Y-lead, plugged in at fan 1", "Fan 3, toward the front"),
    ("P8", P, "block.c", "guide.near", 2.6, 8, 260, "Screen power lead, lengthened", "Near screen power"),
    ("P9", P, "block.d", "guide.far", 2.6, 8, 390, "Screen power lead, lengthened", "Far screen power"),
    ("P6", P, "x1206.button", "panel.button", 3.0, 9, 120, "2-core 26 AWG, XH2.54 to push button", "Power button"),
    ("P7", P, "pi.rtc", "rtc_battery", 1.6, 4, 40, "The battery's own lead, or a 2-pin JST-SH extension", "Clock battery"),
    ("T1", P, "cells.temp", "pi.gpio", 2.5, 8, 80, "3-core 28 AWG from both DS18B20 sensors, with a 4.7 kOhm resistor from data to 3.3 V", "Cell temperature"),
    ("T2", P, "splice.12v", "heat_switch", 4.5, 14, 60, "2-core 18 AWG: the plus wire goes to the heat switch and back, with insulated 6.3 mm push-on terminals", "Heat switch in the 12 V lead"),
    ("U1", U, "pi.usb3_top", "hackrf.usb", 4.5, 14, 60, "USB-A to USB-C, USB 2.0", "HackRF"),
    ("U2", U, "pi.usb3_low", "usb_hub.up", 4.5, 14, 60, "USB-A to USB-B", "Hub to Pi"),
    ("U3", U, "pi.usb2_top", "keyboard.usb", 4.0, 12, 150, "USB-A to right-angle USB-C", "Keyboard"),
    ("U4", U, "pi.usb2_low", "trackpad.usb", 3.5, 11, 90, "The trackpad's own lead (1.6 m), shortened or coiled", "Trackpad"),
    ("U5", U, "hub.0", "alfa.usb", 4.0, 12, 60, "USB-A extension, right-angle at the hub", "Alfa Wi-Fi"),
    ("U6", U, "hub.1", "sonoff_zbdongle_p.usb", 4.0, 12, 60, "USB-A extension, right-angle at the hub", "Sonoff"),
    ("U7", U, "hub.2", "usb_gps.usb", 3.5, 11, 150, "USB-A to the GPS's plug, right-angle at the hub", "GPS"),
    ("U8", U, "hub.3", "lora_sx1262.usb", 3.5, 11, 120, "USB-A to USB-C, right-angle at the hub", "LoRa"),
    ("U9", U, "hub.4", "proxmark3_easy.usb", 3.5, 11, 150, "USB-A to micro-USB, right-angle at both ends", "Proxmark3"),
    ("U10", U, "hub.5", "rtl_sdr.usb", 4.0, 12, 60, "USB-A extension, right-angle at the hub", "RTL-SDR"),
    ("U11", U, "switch_hub.p3", "panel.usb_c", 4.0, 12, 120, "USB-A to panel USB-C socket, down-angle at the switched hub", "Tool port"),
    ("U12", U, "hub.6", "switch_hub.up", 4.5, 14, 60, "USB-A extension, right-angle at the hub", "Hub to switched hub"),
    ("U13", U, "switch_hub.p2", "mini_hub.up", 3.5, 11, 30, "USB-A plug lead, down-angle, soldered to the small hub", "Switched hub to small hub"),
    ("U14", U, "switch_hub.p1", "hdmi_capture.usb", 4.0, 12, 60, "USB-A extension, down-angle at the hub, right-angle at the adapter", "HDMI capture"),
    ("U15", U, "switch_hub.p4", "panda_pau0f.usb", 4.0, 12, 60, "USB-A extension, right-angle at both ends", "Panda Wi-Fi"),
    ("U16", U, "mini_hub.d1", "nrf52840_dongle_1.usb", 3.5, 11, 120, "USB-A socket lead, soldered to the small hub", "nRF52840 no. 1"),
    ("U17", U, "mini_hub.d2", "nrf52840_dongle_2.usb", 3.5, 11, 120, "USB-A socket lead, soldered to the small hub", "nRF52840 no. 2"),
    ("U18", U, "mini_hub.d3", "tigard.usb", 3.5, 11, 40, "USB-C right-angle plug lead, soldered to the small hub", "Tigard"),
    ("U19", U, "mini_hub.d4", "usb_ethernet.usb", 3.5, 11, 60, "The adapter's own lead, or a USB-A socket lead, soldered to the small hub", "Second Ethernet"),
    ("A1", A, "alfa.ant_a", "panel.ant_b", 2.6, 13, 80, "RG316, RP-SMA to RP-SMA panel socket", "Alfa antenna 1"),
    ("A2", A, "alfa.ant_b", "panel.ant_a", 2.6, 13, 80, "RG316, RP-SMA to RP-SMA panel socket", "Alfa antenna 2"),
    ("A3", A, "hackrf.ant", "wall.hackrf", 2.6, 13, 80, "RG316, SMA to SMA panel socket, right-angle at both ends", "HackRF antenna"),
    ("A4", A, "rtl_sdr.ant", "wall.rtl_sdr", 2.6, 13, 80, "RG316, SMA to SMA panel socket", "RTL-SDR antenna"),
    ("A5", A, "strip.sma", "park.strip", 2.6, 13, 60, "RG316, SMA to SMA", "ADS-B strip lead, parked by the RTL-SDR's wall socket"),
    ("A6", A, "lora_sx1262.ant", "lora_sticker", 1.2, 5, 30, "The antenna's own thin lead, U.FL", "LoRa sticker antenna"),
    ("D1", D, "pi.ethernet", "panel.ethernet", 4.0, 12, 100, "Slim Cat 6 lead to panel socket, side exit at the panel", "Ethernet"),
    ("D4", D, "hdmi_capture.hdmi", "panel.hdmi", 4.5, 18, 80, "Slim HDMI lead to panel socket, right-angle at the adapter", "HDMI in"),
    ("D5", D, "usb_ethernet.net", "panel.ethernet_2", 4.0, 12, 80, "Slim Cat 6 lead to panel socket, side exit at the panel", "Second Ethernet"),
]
def placed_meshes(files):
    """Each part's surface in its own drawing's axes, with its seat. Not the print files: those are turned and centred for the printer's bed."""
    import hashlib, re
    from concurrent.futures import ThreadPoolExecutor
    from lib import cad, solo
    P = Path(sys.argv[1]); O = HERE / "output/placed"; O.mkdir(parents=True, exist_ok=True)
    def go(f):
        t = (P / (f + ".txt")).read_text(); s = O / f"{f[:-5]}-{hashlib.sha1(t.encode()).hexdigest()[:10]}.stl"
        if not s.exists():
            for old in O.glob(f"{f[:-5]}-??????????.stl"): old.unlink()
            cad(solo(t), "--body", "x", "--stl", str(s))
        m = re.search(r"frame seat = place\(origin: \[([^\]]+)\], z: \[0, 0, 1\], x: \[1, 0, 0\]\)", t); return f, (read_stl(s), [float(v) for v in m[1].split(",")])
    with ThreadPoolExecutor(3) as ex: return dict(ex.map(go, files))
def surfaces():
    """Every solid as triangles in deck axes (printed parts, from their print files) and as boxes (bought parts)."""
    T = []; B = []
    for f in ("shell", "back_plate", "frame_lower", "frame_main", "frame_keys"): T += read_stl(HERE / f"output/large/{f}.stl")
    put = [(k, v) for k, v in L.placements().items() if v[1] == "deck" and not k.startswith(("strap_plate", "pack_strap", "hinge_leaf"))]
    mesh = placed_meshes(sorted({v[0] for _, v in put}))
    for k, (file, on, o, z, x) in put:
        y = (z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]); tris, seat = mesh[file]
        for t in tris: T.append([[o[i]+(p[0]-seat[0])*x[i]+(p[1]-seat[1])*y[i]+(p[2]-seat[2])*z[i] for i in range(3)] for p in t])
    for lev, (devs, z, up) in L.LEVELS.items():
        for d, (x, y, r) in devs.items():
            l, w, h = SIZE[d]; l, w = (w, l) if r else (l, w); a, b = sorted((z+3*up, z+up*(3+h))); B.append((x-l/2, y-w/2, a, x+l/2, y+w/2, b))
    B += [tuple(q) for q in L.PI_BOXES.values()]
    B += [(-L.KEYBOARD[0]/2, L.KEYBOARD_AT[1]-L.KEYBOARD[1]/2, 61, L.KEYBOARD[0]/2, L.KEYBOARD_AT[1]+L.KEYBOARD[1]/2, 61+L.KEYBOARD[2]), (-100, -126, 105, 100, 126, 120), *[(s*154-7.9, -126.6, 84, s*154+7.9, -24.2, 94) for s in (-1, 1)], (L.CLIP[0]-85, L.CLIP[1]-10, 78, L.CLIP[0]+85, L.CLIP[1]+10, 80.2), (L.RTC[0]-10.1, 123.7, L.RTC[2]-10.1, L.RTC[0]+10.1, 127, L.RTC[2]+10.1)]
    for (x, y, z), s in L.FANS.values(): B.append((*sorted((x, x+(L.FAN_DEPTH+2)*s))[:1], y-20, z-20, sorted((x, x+(L.FAN_DEPTH+2)*s))[1], y+20, z+20))
    return T, B + ribbon_boxes()
def grid():
    """Solid cells for a quick look, and the exact surface points in each cell for a close one."""
    N = NX*NY*NZ; solid = bytearray(N); pts = {}; seen = set()
    def add(x, y, z):
        i, j, k = int((x-X0)//S), int((y-Y0)//S), int((z-Z0)//S)
        if 0 <= i < NX and 0 <= j < NY and 0 <= k < NZ:
            solid[(k*NY+j)*NX+i] = 1; key = (round(x), round(y), round(z))
            if key not in seen: seen.add(key); pts.setdefault((i, j, k), []).append((x, y, z))
    T, B = surfaces(); g = 1.8
    for a, b, c in T:
        m = max(math.dist(a, b), math.dist(b, c), math.dist(a, c)); k = max(1, math.ceil(m/g))
        if k > 12:                                                              # long thin triangles: rows across the short way
            q = sorted((a, b, c), key=lambda p: -sum(math.dist(p, o) for o in (a, b, c))); a, b, c = q
        ab = [b[w]-a[w] for w in range(3)]; ac = [c[w]-a[w] for w in range(3)]; la, lc = math.hypot(*ab), math.hypot(*ac); ka = max(1, math.ceil(la/g))
        for i in range(ka+1):
            u = i/ka; s = [a[w]+ab[w]*u for w in range(3)]; e = [a[w]+ac[w]*u for w in range(3)]; d = math.dist(s, e); kc = max(1, math.ceil(d/g))
            for j in range(kc+1): add(*[s[w]+(e[w]-s[w])*j/kc for w in range(3)])
    for x0, y0, z0, x1, y1, z1 in B:
        lo = (max(x0, X0), max(y0, Y0), max(z0, Z0)); hi = (min(x1, X0+S*NX-.01), min(y1, Y0+S*NY-.01), min(z1, Z0+S*NZ-.01))
        c0 = [int((lo[w]-(X0, Y0, Z0)[w])//S) for w in range(3)]; c1 = [int((hi[w]-(X0, Y0, Z0)[w])//S) for w in range(3)]
        for k in range(c0[2], c1[2]+1):
            for j in range(c0[1], c1[1]+1):
                q = (k*NY+j)*NX+c0[0]; solid[q:q+c1[0]-c0[0]+1] = bytes([1])*(c1[0]-c0[0]+1)
        k = [max(1, math.ceil((hi[w]-lo[w])/g)) for w in range(3)]
        for i in range(k[0]+1):
            for j in range(k[1]+1):
                for l in range(k[2]+1):
                    if i in (0, k[0]) or j in (0, k[1]) or l in (0, k[2]): add(lo[0]+(hi[0]-lo[0])*i/k[0], lo[1]+(hi[1]-lo[1])*j/k[1], lo[2]+(hi[2]-lo[2])*l/k[2])
    return solid, pts
OFFS = [(a, b, c, math.sqrt(a*a+b*b+c*c)) for a in (-1, 0, 1) for b in (-1, 0, 1) for c in (-1, 0, 1) if (a, b, c) != (0, 0, 0)]
def distance(solid, idx, far=4):
    """Straight-line distance from each cell to the nearest solid one, up to `far` cells."""
    N = len(solid); D2 = array("f", [far+1.0])*N; st = (1, NX, NX*NY); ring = {}
    front = []
    for q in range(N):
        if solid[q]:
            D2[q] = 0; i, j, k = q % NX, q//NX % NY, q//(NX*NY)
            if any(0 <= i+a < NX and 0 <= j+b < NY and 0 <= k+c < NZ and not solid[q+a+b*NX+c*NX*NY] for a, b, c in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))): front.append(q)
    heap = [(0.0, q) for q in front]; heapq.heapify(heap)
    while heap:
        d, q = heapq.heappop(heap)
        if d > D2[q] or d >= far: continue
        i, j, k = q % NX, q//NX % NY, q//(NX*NY)
        for a, b, c, w in OFFS:
            if 0 <= i+a < NX and 0 <= j+b < NY and 0 <= k+c < NZ:
                p = q+a+b*NX+c*NX*NY
                if d+w < D2[p]: D2[p] = d+w; heapq.heappush(heap, (d+w, p))
    return D2

def plug_box(p, v, pl):
    q = [p[i]+v[i]*pl[0] for i in range(3)]; a = [0, 0, 0]
    if v[2]: a = [pl[1]/2, pl[2]/2, 0]
    elif v[0]: a = [0, pl[1]/2, pl[2]/2]
    else: a = [pl[1]/2, 0, pl[2]/2]
    return [min(p[i], q[i])-a[i] for i in range(3)] + [max(p[i], q[i])+a[i] for i in range(3)]
_r = AT["rtl_sdr.usb"]; _x = plug_box(*_r); AT["rtl_sdr.usb"] = (*_r, [_x[0]+1.2, _x[1], _x[2], _x[3]-1.2, *_x[4:]])      # drawn 17.6 mm wide, a normal extension socket: the fan's bracket is beside it
_r = AT["lora_sx1262.ant"][0]; AT["lora_sx1262.ant"] = ((_r[0]+1.5, _r[1], _r[2]-.5), (0, 0, -1), (3, 3, 3))      # a U.FL plug is tiny, and the next holder is 5 mm away
def tightest(Q):
    """Smallest bend radius along a run of evenly spaced points, measured over about 12 mm."""
    best = 1e9
    for p, q, r in zip(Q, Q[2:], Q[4:]):
        x, y, z = math.dist(p, q), math.dist(q, r), math.dist(p, r); s = (x+y+z)/2; ar = max(0, s*(s-x)*(s-y)*(s-z))**.5
        if ar > 1e-6: best = min(best, x*y*z/(4*ar))
    return best
def spaced(P, step=3.0):
    L_ = [0]
    for p, q in zip(P, P[1:]): L_.append(L_[-1]+math.dist(p, q))
    m = max(6, round(L_[-1]/step)); out = []; k = 0
    for i in range(m+1):
        s = L_[-1]*i/m
        while k < len(P)-2 and L_[k+1] < s: k += 1
        u = (s-L_[k])/max(1e-9, L_[k+1]-L_[k]); out.append([P[k][c]+(P[k+1][c]-P[k][c])*u for c in range(3)])
    return out
# ---- ribbons: flat, folded, and placed by hand. Width 16 at the screens, 12 at the Pi. All in one plane at z 62 to 64 over the Pi stack
RIB = {"far": -24.5, "near": 24.5}
def ribbon(k):
    """Centre line of a screen's ribbon with the lid shut, from the Pi's socket to the screen's."""
    gx = RIB[k]; z = 62.4 if k == "far" else 63.6; y0 = 60.6 if k == "far" else 66.8; lid = 60.2 if k == "near" else -62.2; h = 47 if k == "far" else 48; D = 48
    return [(-150, y0, 40.6), (-150, y0, h), (-160.3, y0, h), (-160.3, y0, z), (gx-D, y0, z), (gx, y0+D, z), (gx, 125.7, z), (gx, 125.7, 104), (gx, 119, 117), (gx, lid, 117), (gx+8, lid, 113)]
def ribbon_boxes():
    B = []
    for k, gx in RIB.items():
        P = ribbon(k); m = 24
        for a, b in zip(P[3:6], P[4:7]):
            for i in range(m+1):
                x, y = a[0]+(b[0]-a[0])*i/m, a[1]+(b[1]-a[1])*i/m; B.append((max(-161.5, x-7), y-7, 61.6, x+7, min(126, y+7), 64.4))
        B += [(-162, P[0][1]-8, 46.5, -159, P[0][1]+8, 64), (-160, P[0][1]-7, 46.5, -143, P[0][1]+7, 49), (gx-8.5, 125, 62, gx+8.5, 126.8, 104)]
    return B
DIRS = [(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)]
def corners(P, R):
    """Corners of any angle rounded to radius R, as points about 2 mm apart. None if a straight piece is too short for its corners."""
    N = len(P); U = []
    for p, q in zip(P, P[1:]):
        d = math.dist(p, q)
        if d < .5: return None
        U.append([(q[k]-p[k])/d for k in range(3)])
    A = [math.acos(max(-1, min(1, sum(x*y for x, y in zip(u, w))))) for u, w in zip(U, U[1:])]
    if any(f > 1.62 for f in A): return None
    T = [0] + [R*math.tan(f/2) for f in A] + [0]; out = [P[0]]
    if any(math.dist(P[i], P[i+1]) + .05 < T[i] + T[i+1] for i in range(N-1)): return None
    for i in range(1, N-1):
        f = A[i-1]; s = [P[i][k]-U[i-1][k]*T[i] for k in range(3)]
        if f < .02: out.append(P[i]); continue
        w = [(U[i][k]-U[i-1][k]*math.cos(f))/math.sin(f) for k in range(3)]; m = max(2, round(f/.26))
        out += [[s[k]+U[i-1][k]*R*math.sin(f*j/m)+w[k]*R*(1-math.cos(f*j/m)) for k in range(3)] for j in range(m+1)]
    out.append(P[-1]); Q = [out[0]]
    for p, q in zip(out, out[1:]):
        d = math.dist(p, q); m = max(1, round(d/2)); Q += [[p[k]+(q[k]-p[k])*j/m for k in range(3)] for j in range(1, m+1)]
    return Q
def tidy(P, R, bend, bad, seen):
    """Takes out loops and needless corners: swaps any stretch for a straight line, one corner, or a 45 degree jog, while that is better and touches nothing."""
    def price(P, limit=1e9):
        V = []; D = []; slant = 0
        for p, q in zip(P, P[1:]):
            d = math.dist(p, q); m = min(abs(q[0]-p[0]), abs(q[1]-p[1]))              # m: how far it slants as seen from above
            if d < .5 or m > 20: return None
            if m > .5: slant += 25
            D.append(d); V.append([(q[k]-p[k])/d for k in range(3)])
        dots = [sum(x*y for x, y in zip(u, w)) for u, w in zip(V, V[1:])]; F = [math.acos(max(-1, min(1, c))) for c in dots]
        if any(f > 1.62 for f in F): return None
        X = [0] + [math.tan(f/2) for f in F] + [0]; fit = min([d/(x+y) for d, x, y in zip(D, X, X[1:]) if x+y > 1e-6], default=99)
        r = next((v for v in (bend, bend*.85, bend*.7, bend*.6) if v <= fit), None)                      # largest bend that fits, worked out before any slow test
        if r is None: return None
        c = sum(D) - sum(r*(2*x-f) for x, f in zip(X[1:], F)) + 22*sum(1 if v < .3 else .45 for v in dots) + 120*(1-r/bend) + slant
        if c >= limit: return None
        Q = corners(P, r)
        if Q is None: return None
        c += .3*2*sum(map(seen, Q)); h = 0
        if c >= limit: return None
        for p in Q[1:-1]:
            if bad(p):
                h += 1
                if c+1000*h >= limit: return None
        return c+1000*h, P, Q, r, h
    best = price(P)
    if best is None: return None
    better = True
    while better:
        better = False; P = best[1]; N = len(P)
        for i in range(N-1):
            for j in range(min(N-1, i+7), i+1, -1):
                a, b = P[i], P[j]; D = [b[k]-a[k] for k in range(3)]; mids = [[]]
                for m in range(1, 7): mids.append([[b[k] if m >> k & 1 else a[k] for k in range(3)]])                         # one corner
                for m in range(1, 7):
                    for o in range(1, 7):
                        if m & o == m and m != o: mids.append([[b[k] if m >> k & 1 else a[k] for k in range(3)], [b[k] if o >> k & 1 else a[k] for k in range(3)]])      # two corners
                g = max(range(3), key=lambda k: abs(D[k])); s = 1 if D[g] > 0 else -1; off = max(abs(D[k]) for k in range(3) if k != g)
                rest = [k for k in range(3) if k != g and abs(D[k]) > .5]
                if .5 < off < abs(D[g]) and len(rest) == 1 and (off < 20 or 2 in (g, rest[0])):      # only small slants as seen from above
                    for f in (0, .15, .3, .5, .7, .85, 1):                                                                       # 45 degree jog
                        x = (abs(D[g])-off)*f; p = list(a); p[g] += s*x; q = list(b); q[g] = p[g]+s*off; mids.append([v for v in (p, q) if math.dist(v, a) > .5 and math.dist(v, b) > .5])
                for mid in mids:
                    if (i == 0 and mid[:1] and False): continue
                    new = P[:i+1]+mid+P[j:]
                    if (i == 0 and not along(new[0], new[1], P[0], P[1])) or (j == N-1 and not along(new[-1], new[-2], P[-1], P[-2])): continue      # leave each socket straight
                    c = price(new, best[0]-.5)
                    if c: best = c; better = True
        P = best[1]
    return best
def along(a, b, c, d):
    u, w = [b[k]-a[k] for k in range(3)], [d[k]-c[k] for k in range(3)]; return sum(x*y for x, y in zip(u, w)) > .995*math.hypot(*u)*math.hypot(*w)
def exact(cells, a, b, ctr):
    """Grid corners moved to the sockets' true places: each axis keeps the start's value until the cable first runs along it, and takes the end's value after it last does."""
    P = [list(ctr(c)) for c in cells]; P[0], P[-1] = list(a), list(b); N = len(P)
    for k in range(3):
        runs = [i for i in range(N-1) if cells[i][k] != cells[i+1][k]]
        if runs:
            for i in range(runs[0]+1): P[i][k] = a[k]
            for i in range(runs[-1]+1, N): P[i][k] = b[k]
        else:                                                       # never runs this way: share the last millimetre along the longest piece
            j = max(range(N-1), key=lambda i: math.dist(ctr(cells[i]), ctr(cells[i+1])))
            for i in range(N): P[i][k] = a[k] if i <= j else b[k]
    return P
def searcher():
    """The compiled search. Needs a C compiler (cc); it is built into the temporary folder."""
    import ctypes, subprocess, tempfile
    so = Path(tempfile.gettempdir()) / "cyberdeck_route_search.dylib"; src = HERE / "route_search.c"
    if not so.exists() or so.stat().st_mtime < src.stat().st_mtime: subprocess.run(["cc", "-O2", "-shared", "-fPIC", "-o", str(so), str(src)], check=True)
    f = ctypes.CDLL(str(so)).route; f.argtypes = [ctypes.c_void_p] + [ctypes.c_int]*9 + [ctypes.c_float]*2 + [ctypes.c_void_p, ctypes.c_void_p]; return f
def cell(p): return int((p[0]-X0)//S), int((p[1]-Y0)//S), int((p[2]-Z0)//S)
def ctr(q): return [X0+(q[0]+.5)*S, Y0+(q[1]+.5)*S, Z0+(q[2]+.5)*S]
def inside(q): return 0 <= q[0] < NX and 0 <= q[1] < NY and 0 <= q[2] < NZ
def step(q): return (q[2]*NY+q[1])*NX+q[0]
def covers():
    """Highest thing that hides a cable from someone looking in with the lid open, per grid column."""
    top = [[-99]*NX for _ in range(NY)]; Q = [(-146, -124, 146, -25, 61), (L.CLIP[0]-100, L.CLIP[1]-13, L.CLIP[0]+100, L.CLIP[1]+13, 75)]
    for d, (x, y, r) in L.KEYS.items():
        s = _holder.shape(*SIZE[d]); l, w = (s["ow"], s["ol"]) if r else (s["ol"], s["ow"]); Q.append((x-l/2, y-w/2, x+l/2, y+w/2, 75))
    for q in Q:
        for j in range(NY):
            for i in range(NX):
                if q[0] < X0+(i+.5)*S < q[2] and q[1] < Y0+(j+.5)*S < q[3]: top[j][i] = max(top[j][i], q[4])
    return top
def route():
    """Straight runs and square corners. A cable prefers to run beside one already laid, and out of sight under the keyboard and tools."""
    import ctypes, pickle
    c = Path(sys.argv[1]).parent / "grid2.pickle"; top = covers(); find = searcher()
    newest = max(f.stat().st_mtime for f in [*(HERE/"output/placed").glob("*.stl"), *(HERE/"output/large").glob("*.stl"), HERE/"layout_raw.json", HERE/"layout.py", HERE/"wiring.py"])
    if c.exists() and c.stat().st_mtime > newest and "--fresh" not in sys.argv: DT, PT, CL = pickle.loads(c.read_bytes())
    else:
        s, PT = grid(); DT = distance(s, None); CL = array("f", [9.0])*len(DT)                # CL: exact distance from a cell's middle to the nearest surface
        for q in range(len(DT)):
            if DT[q] < 2:
                i, j, k = q % NX, q//NX % NY, q//(NX*NY); p = ctr((i, j, k)); L_ = [v for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for v in PT.get((i+x, j+y, k+z), ())]
                CL[q] = math.sqrt(min(((v[0]-p[0])**2+(v[1]-p[1])**2+(v[2]-p[2])**2 for v in L_), default=81)) if DT[q] or (i, j, k) in PT else 0
        c.write_bytes(pickle.dumps((DT, PT, CL)))
    N = len(DT); base = array("f", bytes(4*N))                                                # what a cell costs before any cable is laid
    for q in range(N): i, j, k = q % NX, q//NX % NY, q//(NX*NY); z = Z0+(k+.5)*S; base[q] = 1 + (0 if z < top[j][i] else .5 if z < 60 else 1.6) + (.35 if DT[q] > 3 else 0)
    static = {}
    def fixed(rad):
        if rad not in static:
            v = array("f", base)
            for q in range(N):
                if CL[q] < rad+.55: v[q] += 40
            static[rad] = v
        return static[rad]
    ends = {e: AT[e] for cb in CABLES for e in cb[2:4]}; boxes = {e: AT[e][3] if len(AT[e]) > 3 else plug_box(*AT[e]) for e in ends}; NEAR = {}
    done, res, kept = {}, {}, {}
    for k, c_ in json.loads((HERE/"wiring_curves.json").read_text()).items(): done[k] = (c_["points"] if c_.get("curve") else corners(c_["points"], c_["tightest"]), c_["dia"]/2); res[k] = c_      # three very short ones, kept as gentle curves
    ONLY = sys.argv[sys.argv.index("--only")+1].split(",") if "--only" in sys.argv else []      # re-lay just these, around the last result
    if "--polish" in sys.argv or ONLY:                                              # start from the last result instead of from nothing
        for c_ in json.loads((HERE/"wiring.json").read_text())["cables"]:
            if c_["id"] not in res and ONLY and c_["id"] not in ONLY: res[c_["id"]] = c_
            if c_["id"] not in ("",) + tuple(ONLY) and (c_["id"] not in done): done[c_["id"]] = (corners(c_["points"], c_["tightest"]) or c_["points"], c_["dia"]/2)
    def lay(cb, R, last):
        cid, grp, ea, eb, dia, bend, slack, what, note = cb; rad = dia/2; A0, va, pa = AT[ea][:3]; B0, vb, pb = AT[eb][:3]
        a = [A0[i]+va[i]*(pa[0]+.5) for i in range(3)]; b = [B0[i]+vb[i]*(pb[0]+.5) for i in range(3)]; free = 1 if grp == "power" else 2.5
        cost = array("f", fixed(rad)); near = {}
        for e, x in boxes.items():
            if e in (ea, eb): continue
            lo = cell([x[i]-rad-.4 for i in range(3)]); hi = cell([x[i+3]+rad+.4 for i in range(3)])
            for k in range(max(0, lo[2]), min(NZ, hi[2]+1)):
                for j in range(max(0, lo[1]), min(NY, hi[1]+1)):
                    for i in range(max(0, lo[0]), min(NX, hi[0]+1)):
                        p = ctr((i, j, k))
                        if all(x[w]-rad-.4 < p[w] < x[w+3]+rad+.4 for w in range(3)): cost[step((i, j, k))] += 40
        seen_ = {}
        for k_, (Q, r2) in done.items():
            if k_ == cid: continue
            m = rad+r2+.5; w = 3
            for p in Q:
                i, j, k = cell(p)
                for x in range(max(0, i-w), min(NX, i+w+1)):
                    for y in range(max(0, j-w), min(NY, j+w+1)):
                        for z in range(max(0, k-w), min(NZ, k+w+1)):
                            q = (x, y, z); d = math.dist(p, ctr(q)); o = seen_.get(q)
                            if o is None or d-m < o: seen_[q] = d-m
                            if d < m+3: near.setdefault(q, []).append((p, m))
        for q, d in seen_.items(): s = step(q); cost[s] += 200 if d < 0 else -.4 if d < 4 else 0       # beside another cable is cheaper
        def bad(p):
            q = cell(p)
            if not inside(q): return 3
            e = min(math.dist(p, a), math.dist(p, b)); k = 0
            if CL[step(q)] < rad+3.2 and e > free:
                L_ = NEAR.get(q)
                if L_ is None: L_ = NEAR[q] = [v for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) for v in PT.get((q[0]+x, q[1]+y, q[2]+z), ())]
                k += CL[step(q)] == 0 or any((v[0]-p[0])**2+(v[1]-p[1])**2+(v[2]-p[2])**2 < (rad+.5)**2 for v in L_)
            k += any(all(x[w]-rad-.4 < p[w] < x[w+3]+rad+.4 for w in range(3)) for e2, x in boxes.items() if e2 not in (ea, eb))
            return k + any(math.dist(p, v) < m for v, m in near.get(q, ()))
        ca, cb_ = cell(a), cell(b); da, db = DIRS.index(tuple(map(int, va))), DIRS.index(tuple(-int(x) for x in vb))
        for c0, v in ((ca, va), (cb_, vb)):                                 # the way out of a socket is always open for a few millimetres
            for k in range(2):
                q = [c0[i]+int(v[i])*k for i in range(3)]
                if inside(q): cost[step(q)] = min(cost[step(q)], 3)
        out = (ctypes.c_int*200)(); tot = ctypes.c_float(); best = None
        for attempt in range(8 if last else 2):
            m = find((ctypes.c_float*N).from_buffer(cost), NX, NY, NZ, step(ca), step(cb_), da, db, math.ceil(2*R/S), math.ceil((R+.5)/S), 32, 1.0, out, ctypes.byref(tot))
            if m < 0: break
            P = exact([ca]+[(q % NX, q//NX % NY, q//(NX*NY)) for q in out[:m]]+[cb_], a, b, ctr); r = R; Q = corners(P, r)
            if Q is None: r = R*.85; Q = corners(P, r)
            if Q is None: break
            hits = [p for p in Q[1:-1] if bad(p)]; o = tidy(P, r, bend, bad, lambda p: inside(cell(p)) and p[2] > top[cell(p)[1]][cell(p)[0]])
            if o is None: sc = len(hits)*1000 + tot.value + 200
            else: sc, P, Q, r = o[0], o[1], o[2], o[3]; left = [p for p in Q[1:-1] if bad(p)]; hits = left and (hits or left)
            if best is None or sc < best[0]: best = (sc, P, Q, r, hits)
            if not hits: break
            for h in hits:                                                  # keep the next try away from what this one touched
                i, j, k = cell(h)
                for x in (-1, 0, 1):
                    for y in (-1, 0, 1):
                        for z in (-1, 0, 1):
                            if inside((i+x, j+y, k+z)): cost[step((i+x, j+y, k+z))] += 12
        return best
    order = sorted([c for c in CABLES if c[0] not in res], key=lambda cb: (-cb[5], math.dist(AT[cb[2]][0], AT[cb[3]][0]))); t0 = time.time(); rounds = 2 if ONLY or "--polish" in sys.argv else 4
    for turn_ in range(rounds):
        for cb in order:
            cid, grp, ea, eb, dia, bend, slack, what, note = cb; best = None
            for R in (bend, bend*.8, bend*.65):
                o = lay(cb, R, R < bend*.7)
                if o and (best is None or o[0] < best[0]): best = o
                if best and not best[4]: break
            if '--slow' in sys.argv: print(turn_, cid, f'{time.time()-t0:.1f}', flush=True)
            if best is None: print(turn_, cid, note, "NO ROUTE", flush=True); continue
            if best[4] and not kept.get(cid, (1,))[0]: print(turn_, cid, 'keeps the route from the round before', flush=True); continue
            sc, P, Q, R, hits = best; kept[cid] = (len(hits),); run = sum(math.dist(p, q) for p, q in zip(Q, Q[1:])); done[cid] = (Q, dia/2); seen = sum(p[2] > top[cell(p)[1]][cell(p)[0]] for p in Q if inside(cell(p)))
            res[cid] = dict(id=cid, group=grp, start=ea, end=eb, dia=dia, bend=bend, tightest=math.floor(R*10-1)/10, run=round(run), length=round(run+slack), what=what, note=note, touching=len([p for p in hits]), points=[[round(c, 2) for c in p] for p in P])
            if turn_ == rounds-1 or hits: print(turn_, cid, note, f"run {run:.0f} corners {len(P)-2} radius {R:.0f} of {bend} touching {len(hits)} in view {seen*2} mm", [tuple(round(c) for c in p) for p in hits[:3]], flush=True)
        print(f"round {turn_}: {time.time()-t0:.0f} s, total {sum(c['run'] for c in res.values())} mm", flush=True)
    return list(res.values())
COLOUR = {P: "#d23b3b", U: "#2f7fd6", A: "#e0a100", D: "#2fa36b"}
def strip(nm, x0, y0, z0, x1, y1, z1):
    return f"  sketch {nm}_plan on xy({n(z0)}) {{ outline = rect({n(x1-x0)}, {n(y1-y0)}, center: [{n((x0+x1)/2)}, {n((y0+y1)/2)}]) }}\n  {nm} = extrude({nm}_plan, {n(z1-z0)})\n" + paint(nm, "#e8e4d8")
def paint(nm, c): return "".join(f'  color {nm}.{q} "{c}"\n' for q in ("sides", "start", "end"))
def ribbon_parts():
    """Two ribbons as flat strips: the case half, and the half that moves with the lid."""
    a = b = ""
    for k, gx in RIB.items():
        R_ = ribbon(k); y0, z = R_[0][1], R_[3][2]; t = .4; h, sx = (47, -160.6) if k == "far" else (48, -159.8)
        a += strip(k+"_up", -156, y0-t/2, 41, -144, y0+t/2, h) + strip(k+"_out", sx, y0-6, h, -144, y0+6, h+t) + strip(k+"_side", sx, y0-6, h, sx+t, y0+6, z+t)
        q = 6*math.tan(math.pi/8); (x1, _, _), (x2, y2, _) = R_[4], R_[5]
        c = [(sx, y0+6), (x1-q, y0+6), (x2-6, y2+q), (x2-6, 119), (x2-8, 119), (x2-8, 125.9), (x2+8, 125.9), (x2+8, 119), (x2+6, 119), (x2+6, y2-q), (x1+q, y0-6), (sx, y0-6)]
        a += f"  sketch {k}_run_plan on xy({n(z)}) {{ outline = polygon([{', '.join(f'[{n(p)}, {n(v)}]' for p, v in c)}]) }}\n  {k}_run = extrude({k}_run_plan, {t})\n" + paint(k+"_run", "#e8e4d8")
        a += strip(k+"_wall", gx-8, 125.5, z, gx+8, 125.9, 103)
        s = 1 if gx > 0 else -1; lid = 60.2 if k == "near" else -62.2
        b += strip(k+"_lid", gx-8, lid-8, 119.5, gx+8, 121, 119.9) + strip(k+"_end", *sorted((s*21.2, s*21.6))[:1], lid-8, 111.5, sorted((s*21.2, s*21.6))[1], lid+8, 119.9)
        head = "[35, 121, 117.5], [35, 98, 117.5], [31, 91, 117.5], [31, 81.2, 117.5], [6.6, 81.2, 117.5]" if k == "near" else f"[-14, 121, 117.5], [-14, {n(lid-21)}, 117.5], [-6.6, {n(lid-21)}, 117.5]"
        b += f"  {k}_power = tube(along: [{head}], d: 2.4, bend: 3)\n" + paint_tube(k+"_power", COLOUR[P])
    return a, b
def paint_tube(nm, c): return "".join(f'  color {nm}.{q} "{c}"\n' for q in ("walls", "start", "end"))
def write_parts(P, cables):
    """cables_power, _usb, _antenna and _data, plus the lid's half of the ribbons; one tube per cable and a block per plug."""
    head = lambda t: f'partdown 2\npart "{t}" {{\n  made by "bought"\n  // Routes made by custom_parts/wiring.py; change them there. rough: plug sizes are typical ones, and lengths of plugs vary\n'
    seat = "  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n"; ra, rb = ribbon_parts()
    for g, title in (("power", "Power cables"), (U, "USB cables"), (A, "Antenna cables"), (D, "Ethernet and screen ribbons")):
        b = head(title)
        for c in cables:
            if c["group"] != g: continue
            k = c["id"].lower()
            if c.get("curve"):
                Q = c["points"]; m = max(2, round(len(Q)/4)); S_ = [Q[round(i*(len(Q)-1)/m)] for i in range(m+1)]; path = f"spline([{', '.join('['+', '.join(f'{v:.1f}' for v in p)+']' for p in S_)}]), d: {c['dia']}"
            else: path = f"[{', '.join('['+', '.join(f'{v:.2f}' for v in p)+']' for p in c['points'])}], d: {c['dia']}" + (f", bend: {c['tightest']}" if len(c["points"]) > 2 else "")
            b += f"  // {c['id']} {c['note']}: {c['what']}\n  {k} = tube(along: {path})\n" + paint_tube(k, COLOUR[g])
            for e, nm in ((c["start"], k+"_a"), (c["end"], k+"_b")):
                if e.startswith(("guide", "park", "block", "fan", "rtc")): continue
                x = AT[e][3] if len(AT[e]) > 3 else plug_box(*AT[e]); b += strip(nm, *x).replace("#e8e4d8", "#30343a")
        (P/f"cables_{g}.part.txt").write_text(b + (ra if g == D else "") + seat)
    (P/"ribbons_lid.part.txt").write_text(head("Ribbons and power leads on the lid") + rb + seat)
    f = P/"main.asm.txt"; t = f.read_text(); import re
    t = re.sub(r"^  // Cables, one part per kind.*?^  // end of cables\n", "", t, flags=re.M | re.S); b = "  // Cables, one part per kind so each can be hidden. Routes come from custom_parts/wiring.py.\n"
    for k, on in (("cables_power", "shell.deck_origin"), ("cables_usb", "shell.deck_origin"), ("cables_antenna", "shell.deck_origin"), ("cables_data", "shell.deck_origin"), ("ribbons_lid", "lid.lid_origin")):
        b += f'  use {k} = part("{k}.part")\n  joint {k}_j = fixed({on}, {k}.seat, same_way: true)\n'
    k = t.index("  // Harness cover / ground stand"); f.write_text(t[:k] + b + "  // end of cables\n" + t[k:])
if __name__ == "__main__":
    if "--draw" in sys.argv: write_parts(Path(sys.argv[1]), json.loads((HERE/"wiring.json").read_text())["cables"]); sys.exit()
    t0 = time.time(); r = route(); order = [c[0] for c in CABLES]; r.sort(key=lambda c: order.index(c["id"]))
    (HERE/"wiring.json").write_text(json.dumps({"cables": r}, indent=1)); write_parts(Path(sys.argv[1]), r); print(f"{time.time()-t0:.0f} s")

