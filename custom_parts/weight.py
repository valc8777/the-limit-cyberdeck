"""Weight, balance point and hinge load of the whole deck. usage: python3 weight.py PROJECT

Printed parts are counted two ways: "printed" is a solid skin of 1.35 mm (three passes of a 0.4 mm nozzle) and 20 % fill inside, which is what a printer makes; "solid" is the upper limit.
Every bought item has a source: "maker", "listing" (a shop's figure) or "guess" (made here from its size). Weigh the real ones.
"""
import hashlib, json, math, re, struct, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import layout as L
from devices import SIZE
from lib import CLI
G = {  # grams, source
 "hackrf": (200, "listing"), "usb_hub": (300, "listing"), "alfa": (60, "maker"), "rtl_sdr": (35, "guess"), "cynthion": (50, "guess"), "sonoff_zbdongle_p": (35, "guess"), "hdmi_capture": (35, "guess"),
 "panda_pau0f": (45, "guess"), "crazyradio": (10, "guess"), "usbc_splitter": (15, "guess"), "ft232h": (6, "guess"), "espkey": (5, "guess"), "ir_receiver": (4, "guess"), "nanovna_h4": (200, "guess"),
 "jtagulator": (75, "guess"), "k18_rf_detector": (150, "guess"), "proxmark3_easy": (60, "guess"), "lan_tap": (45, "guess"), "pick_case": (250, "guess"), "chipwhisperer_nano": (40, "guess"), "logic_analyzer": (25, "guess"),
 "usb_gps": (25, "guess"), "usb_ethernet": (25, "guess"), "purethermal_3": (10, "guess"), "chameleon_ultra": (15, "guess"), "pico_2_h": (6, "guess"), "nrf52840_dongle_1": (4, "guess"), "nrf52840_dongle_2": (4, "guess"),
 "canable_2": (8, "guess"), "lora_sx1262": (8, "guess"), "acr39u_reader": (60, "guess"), "basys3": (120, "guess"), "machina_pick_gun": (400, "guess"), "ant500": (75, "guess"), "trackpad": (60, "maker"),
 "uhf_reader": (150, "guess"), "tigard": (18, "guess"), "pomona_clip": (15, "guess"), "power_splitter": (12, "guess"), "switch_hub": (29, "maker"), "mini_hub": (3, "listing")}
CELLS, BOARD, PI, SSD = 4*69, 130, 47+45, 10+15        # cells: maker's 69 g each; battery board, Pi with cooler, SSD with its board: guesses
SCREEN, KEYBOARD = 298, 430                             # screen: shop listings, 280 to 299 g; Redragon K617: maker
FAN = {10: 16, 20: 20}                                  # 20: maker; 10: guess
OTHER = {"cables and connectors": (640, (-30, 0, 20)), "screws and inserts": (330, (0, 0, 0)), "hinges, magnets, strap plates": (150, (0, 60, 0)), "antennas on the wall": (50, (-173, -16, 40)), "two closing straps": (70, (0, 0, 57)), "sensors, LoRa antenna, cords": (15, (-80, 0, 30))}
SOLID = "--solid" in sys.argv
DENS = {"PETG": 1.27, "ASA": 1.07, "TPU": 1.21}
HARNESS = 1500                                          # straps, padded belt, buckles: guess

SKIN, FILL = 0.135, .2
def props(fn):
    b = Path(fn).read_bytes(); n = struct.unpack("<I", b[80:84])[0]; V = A = 0; C = [0, 0, 0]
    for i in range(n):
        v = struct.unpack("<9f", b[96+50*i:132+50*i]); a, c, d = v[:3], v[3:6], v[6:]
        q = (a[0]*(c[1]*d[2]-c[2]*d[1])-a[1]*(c[0]*d[2]-c[2]*d[0])+a[2]*(c[0]*d[1]-c[1]*d[0]))/6; V += q
        u, w = [c[k]-a[k] for k in range(3)], [d[k]-a[k] for k in range(3)]; A += math.hypot(u[1]*w[2]-u[2]*w[1], u[2]*w[0]-u[0]*w[2], u[0]*w[1]-u[1]*w[0])/2
        for k in range(3): C[k] += q*(a[k]+c[k]+d[k])/4
    return V/1000, A/100, [x/V for x in C]
STORE = Path(__file__).parent / "output/volumes.json"        # so only changed parts are measured again
MEASURED = json.loads(STORE.read_text()) if STORE.exists() else {}
def volume(P, part):
    """printed volume in cm3 and centre of a part"""
    t = (P / (part + ".txt")).read_text(); key = hashlib.sha1(t.encode()).hexdigest()
    if key not in MEASURED:
        with tempfile.TemporaryDirectory() as d:
            q = Path(d) / "project"; q.mkdir(); (q / "manifest.txt").write_text('{"kernel":1,"assets":1}'); (q / "x.part.txt").write_text(t)
            (q / "main.asm.txt").write_text('partdown 2\nassembly "x" {\n  use x = part("x.part")\n}\n'); s = Path(d) / "x.stl"
            subprocess.run([CLI, str(q), "--body", "x", "--stl", str(s)], capture_output=True); MEASURED[key] = props(s)
    v, a, c = MEASURED[key]; m = re.search(r"made by print\(walls: (\d+), infill: (\d+)\)", t); k, f = (int(m[1])*.045, int(m[2])/100) if m else (SKIN, FILL)
    skin = min(v, a*k); return (v if SOLID else skin+(v-skin)*f), c
def place(c, o, z, x):
    y = (z[1]*x[2]-z[2]*x[1], z[2]*x[0]-z[0]*x[2], z[0]*x[1]-z[1]*x[0]); return tuple(o[i]+c[0]*x[i]+c[1]*y[i]+c[2]*z[i] for i in range(3))
def rows(P):
    """name, group, grams, place, source"""
    R = []; shell_plastic = DENS["PETG"]
    with ThreadPoolExecutor(2) as ex: list(ex.map(lambda q: volume(P, q), {"shell.part", "back_plate.part", "lid.part", "frame_main.part", "frame_lower.part", "frame_keys.part", "cover.part"} | {v[0] for k, v in L.placements().items() if not k.startswith(("screens", "strap_plate", "pack_strap", "hinge_"))}))
    STORE.write_text(json.dumps(MEASURED))
    for nm in ("shell", "back_plate", "lid", "frame_main", "frame_lower", "frame_keys"): v, c = volume(P, nm+".part"); R.append((nm, "lid" if nm == "lid" else "printed", v*shell_plastic, c, "model"))
    v, c = volume(P, "cover.part"); R.append(("cover tray", "tray", v*shell_plastic, (c[0], c[1], c[2]+123), "model"))
    for k, (f, on, o, z, x) in L.placements().items():
        if k.startswith("hinge_lid"):
            v, c = volume(P, f); v = MEASURED[hashlib.sha1((P / (f + ".txt")).read_text().encode()).hexdigest()][0]; R.append((k, "lid", v*DENS["PETG"]*7.9/1.27, place(c, o, z, x), "model")); continue
        if k == "screens" or k.startswith(("strap_plate", "pack_strap", "hinge_")): continue
        try: v, c = volume(P, f)
        except Exception as e: print("no volume for", f, e); continue
        R.append((k, "lid" if on == "lid" else "printed", v*DENS["PETG"], place(c, o, z, x), "model"))
    for lev, (devs, z, up) in L.LEVELS.items():
        for d, (x, y, r) in devs.items(): R.append((d, "tools", G[d][0], (x, y, z+up*(3+SIZE[d][2]/2)), G[d][1]))
    mid = lambda b: tuple((b[i]+b[i+3])/2 for i in range(3)); B = L.PI_BOXES
    R += [("four cells", "power and computer", CELLS, mid(B["pi_cells"]), "maker"), ("battery board", "power and computer", BOARD, mid(B["ups_board"]), "guess"), ("Pi 5 and cooler", "power and computer", PI, mid(B["pi_board"]), "guess"), ("SSD and its board", "power and computer", SSD, mid(B["nvme_board"]), "guess")]
    R += [(f"screen {i}", "lid", SCREEN, (0, y, 112), "listing") for i, y in ((1, 55), (2, -57))] + [("keyboard", "tools", KEYBOARD, (0, -75, 80), "listing")]
    dep = getattr(L, "FAN_DEPTH", 10); R += [(k, "power and computer", FAN[dep], o, "maker" if dep == 20 else "guess") for k, (o, s) in L.FANS.items()]
    R += [(k, "cables, screws, hinges", g, c, "guess") for k, (g, c) in OTHER.items()]
    return R
def report(P):
    R = rows(P); tot = lambda q: sum(r[2] for r in q); cg = lambda q: [sum(r[2]*r[3][i] for r in q)/tot(q) for i in range(3)]
    groups = {}
    for r in R: groups.setdefault(r[1], []).append(r)
    for g, q in groups.items(): print(f"{g:26s} {tot(q)/1000:5.2f} kg")
    worn = R; bare = [r for r in R if r[1] != "tray"]
    for t, q in (("deck with tray on the lid", worn), ("deck without the tray", bare)): c = cg(q); print(f"{t:26s} {tot(q)/1000:5.2f} kg, balance point x {c[0]:.0f}, y {c[1]:.0f}, z {c[2]:.0f} ({c[2]+80:.0f} mm from the back face)")
    print(f"with a {HARNESS/1000:.1f} kg harness      {(tot(worn)+HARNESS)/1000:5.2f} kg")
    lid = groups["lid"]; c = cg(lid); T = tot(lid)/1000*9.81*(L.PIN[0]-c[1])/1000; print(f"lid {tot(lid)/1000:.2f} kg, balance {L.PIN[0]-c[1]:.0f} mm from the hinge: {T:.2f} N m held level, {T*.342:.2f} N m at 110 degrees"); cords(T)
    src = {}
    for r in R: src[r[4]] = src.get(r[4], 0)+r[2]
    print("grams by source:", {k: round(v) for k, v in src.items()}); return R
def cords(T):
    """The lid cords: how long, and how hard they pull, with the lid resting on them at 110 degrees."""
    a = math.radians(110); py, pz = L.PIN; e = 8.4; case = (L.CORD_Y-e-py, 112-pz); lid = (L.CORD_Y-e-py, 114.6-pz)
    y, z = lid[0]*math.cos(a)+lid[1]*math.sin(a), -lid[0]*math.sin(a)+lid[1]*math.cos(a); d = math.dist((y, z), case); arm = abs(case[0]*z-case[1]*y)/d*1e-3
    print(f"lid cords: {d:.0f} mm between the eyes at 110 degrees; {T*.342/arm/2:.1f} N in each just holding the lid, {(T*.342+30*.24)/arm/2:.0f} N in each if someone leans on the lid's edge with 30 N")
if __name__ == "__main__":
    R = report(Path(sys.argv[1]))
    if "--all" in sys.argv:
        for r in sorted(R, key=lambda r: -r[2]): print(f"{r[0]:24s} {r[2]:6.0f} g  {tuple(round(v) for v in r[3])} {r[4]}")
