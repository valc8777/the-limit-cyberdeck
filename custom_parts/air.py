"""Compares ways to cool the deck with the air model in air_flow.c.

python3 air.py mesh PROJECT        makes the two meshes: the case with no air openings, lid shut and lid open
python3 air.py run [K N] [NAME...] runs every Nth option from K (or the named ones), lid shut and open; about 1.5 minutes each on 4 threads
python3 air.py rank                the table, best first

Ranking rule, fixed before any result was seen: the hottest outside air at which every part stays within its limit, in the worse of lid shut and lid open.
Good for comparing options, not for exact temperatures: 3 mm cells, steady heat, no wind, no sun, not checked against a real case.
"""
import json, os, re, shutil, subprocess, sys, tempfile
from pathlib import Path
import layout as L
from devices import SIZE
from lib import CLI
HERE = Path(__file__).parent; OUT = HERE / "output/air"; RES = OUT / "results.jsonl"
def box(d):
    for devs, z, up in L.LEVELS.values():
        if d in devs:
            x, y, r = devs[d]; l, w, h = SIZE[d]; l, w = (w, l) if r else (l, w); a, b = sorted((z+3*up, z+up*(3+h))); return (x-l/2, y-w/2, a, x+l/2, y+w/2, b)
PB = L.PI_BOXES
# Watts of heat, everything on at once. The Pi's 10 W is Raspberry Pi's own full-load figure; the board's 3 W is about 10 % lost in conversion; the cells' 2 W is while charging. rough
HEAT = {"pi": (PB["pi_board"][:3] + PB["nvme_board"][3:5] + (52,), 10), "ssd": (PB["nvme_board"], 2.5), "battery_board": (PB["ups_board"], 3), "cells": (PB["pi_cells"], 2),
        "hackrf": (box("hackrf"), 2.5), "alfa": (box("alfa"), 3.5), "rtl_sdr": (box("rtl_sdr"), 1.4), "usb_hub": (box("usb_hub"), 1), "sonoff": (box("sonoff_zbdongle_p"), .5),
        "proxmark3": (box("proxmark3_easy"), .5), "lora": (box("lora_sx1262"), .5), "gps": (box("usb_gps"), .3),
        "switch_hub": (box("switch_hub"), .5), "switched_tool": (box("panda_pau0f"), 2.5)}      # the wired tools share 0.5 A by rule; the Panda stands for whichever is on
# The screens (5.4 W) are left out: with the lid open their heat goes to the room, and with it shut they should be off.
# Most air temperature allowed round each part, C. Cells 45 while charging. Pi 45: it slows down at 80 and runs about 35 above the air round it flat out with its cooler. SSD 55: 70 less 15 of its own. Others 50.
LIMIT = {"pi": 45, "cells": 45, "ssd": 55, "battery_board": 50, "alfa": 50, "hackrf": 50, "rtl_sdr": 50, "usb_hub": 50}
SOCKETS = [(-168, -122, 20, -161, 2, 60), (161, -66, 39, 165, -54, 51), (161, 46, 39, 165, 58, 51)]       # holes that a socket or plug fills in the real thing
THIN, THICK = (37, 10, 17.5, 8.2/3600), (37, 20, 22.2, 9.4/3600)      # Noctua NF-A4x10 and NF-A4x20, 5 V: opening, depth, most pressure Pa, most flow m3/s
FIELDS = {"low_h": (130, -154, -116, -26, -10), "low_f": (-130, -154, -116, -26, -10), "front_b": (-130, -154, -116, 33, 53)}      # tried, not built
SLOTS = 16                                                            # what a slanted slot field resists, in velocity heads. A clean mesh behind it adds about 4, a dusty one 20 or more. rough
def fan(n, wall, u, z, way, kind=THIN, scale=1.0):
    ax, c, s = {"right": (0, (162, u, z), -1), "left": (0, (-162, u, z), 1), "hinge": (1, (u, 127, z), -1), "front": (1, (u, -127, z), 1)}[wall]
    d, dep, pm, qm = kind; return f"fan {n} {ax} {c[0]} {c[1]} {c[2]} {d} {dep} {s*way} {pm*scale} {qm*scale**.5} 1.5\n"
def slots(only=None, drop=(), K=SLOTS):
    V = {**FIELDS, **L.VENTS}; t = ""
    for k, (y, x0, x1, z0, z1) in V.items():
        if k in drop or only and k not in only: continue
        a, b = sorted((y, y-3*(1 if y > 0 else -1))); t += f"vent {k} {x0} {a} {z0} {x1} {b} {z1} {K}\n"
    return t
LOW = ("low_h", "low_f"); FRONT = ("front_a", "front_b", "front_c", "low_f"); PANEL = "solid guide -50 -120 32 -47 28 63 1\n"
R = lambda y, way, kind=THIN, z=34.5, n="a": fan(n, "right", y, z, way, kind)
def two(way, kind=THIN): return R(0, way, kind, 40 if kind is THICK else 34.5) + R(98, way, kind, 38 if kind is THICK else 34.5, "b")
def final(scale=1.0): return fan("fan_1", "right", -1.4, 43.5, -1, THICK, scale)+fan("fan_2", "right", 101, 34.5, -1, THICK, scale)      # two thick fans, where their brackets fitted
def hole(y, z=34.5): return f"vent dead 162 {y-17} {z-17} 165 {y+17} {z+17} 16\n"      # a stopped fan and its grille let air back in. rough
def now(dead=None, scale=1.0): return "".join(hole(o[1], o[2]) if k == dead else fan(k, "right", o[1], o[2], L.FAN_WAY, THIN, scale) for k, (o, s) in L.FANS.items())
OPTIONS = {
 "2 slim in (the last design)": two(1)+slots(), "2 slim out": two(-1)+slots(), "1 in, 1 out": R(0, 1)+R(98, -1, n="b")+slots(), "1 in, by the hinge": R(98, 1)+slots(), "1 in, middle": R(0, 1)+slots(), "1 out, middle": R(0, -1)+slots(),
 "2 thick in": two(1, THICK)+slots(), "2 thick out": two(-1, THICK)+slots(), "3 slim in": two(1)+fan("c", "hinge", 122, 42, 1)+slots(), "3 slim in, one wall": R(-14, 1)+R(98, 1, n="b")+R(28, 1, n="c")+slots(), "3 slim out, one wall": R(-14, -1)+R(98, -1, n="b")+R(28, -1, n="c")+slots(),
 "2 slim in, middle one moved back": R(28, 1)+R(98, 1, n="b")+slots(), "2 slim in, middle one moved front": R(-33, 1)+R(98, 1, n="b")+slots(), "1 in right, 1 in hinge": R(0, 1)+fan("c", "hinge", 122, 42, 1)+slots(),
 "2 slim in, no low slots": two(1)+slots(drop=LOW), "2 slim in, hinge slots only": two(1)+slots(drop=FRONT), "2 slim in, wider slots": two(1)+slots(K=8), "2 slim in, guide panel": two(1)+slots()+PANEL,
 "2 slim out, no low slots": two(-1)+slots(drop=LOW), "2 slim out, hinge slots only": two(-1)+slots(drop=FRONT), "2 slim out, wider slots": two(-1)+slots(K=8), "2 slim out, guide panel": two(-1)+slots()+PANEL,
 "2 thick out, no low slots": two(-1, THICK)+slots(drop=LOW),
 # from here on with the fans where their brackets really fit
 "A: thick out, all slots": final()+slots(), "B: thick out, no low slots": final()+slots(drop=LOW), "C: B with wider slots": final()+slots(drop=LOW, K=8), "D: B with a guide panel": final()+slots(drop=LOW)+PANEL, "E: B without front_b": final()+slots(drop=LOW+("front_b",)),
 "F: B without front_c": final()+slots(drop=LOW+("front_c",)), "G: B with clean mesh": final()+slots(drop=LOW, K=20), "H: B with dusty mesh": final()+slots(drop=LOW, K=40), "I: B, fans slowed to 70 %": final(.49)+slots(drop=LOW), "J: B, one fan dead": fan("fan_1", "right", -1.4, 43.5, -1, THICK)+slots(drop=LOW),
 "K: E without front_c too": final()+slots(drop=LOW+("front_b", "front_c")), "L: E without hinge_b": final()+slots(drop=LOW+("front_b", "hinge_b")), "M: E without front_a, not front_b": final()+slots(drop=LOW+("front_a",)),
 "N: E with clean mesh": final()+slots(drop=LOW+("front_b",), K=20), "O: E with dusty mesh": final()+slots(drop=LOW+("front_b",), K=40), "P: E, one fan dead": fan("fan_1", "right", -1.4, 43.5, -1, THICK)+slots(drop=LOW+("front_b",)), "Q: E with clean mesh, fans slowed to 70 %": final(.49)+slots(drop=LOW+("front_b",), K=20),
 "R: E, one fan dead, its hole open": fan("fan_1", "right", -1.4, 43.5, -1, THICK)+hole(101, 34.5)+slots(drop=LOW+("front_b",), K=20),
 # built: three slim fans
 "S: 3 slim, clean mesh": now()+slots(drop=LOW+("front_b",), K=20), "T: 3 slim, dusty mesh": now()+slots(drop=LOW+("front_b",), K=40), "U: 3 slim, fans slowed to 70 %": now(scale=.49)+slots(drop=LOW+("front_b",), K=20),
 "V: 3 slim, hinge fan dead": now("fan_2")+slots(drop=LOW+("front_b",), K=20), "W: 3 slim, middle fan dead": now("fan_1")+slots(drop=LOW+("front_b",), K=20), "X: 3 slim, front fan dead": now("fan_3")+slots(drop=LOW+("front_b",), K=20),
}
def closed(P, Q, brackets=True):
    """Copies the design without its air openings, fans, tray, straps, wearer and harness, so the openings can be put in as numbers."""
    shutil.copytree(P, Q); f = Q / "shell.part.txt"; t = f.read_text(); names = "|".join(list(L.VENTS) + ["hinge_low", "front_low", "front_b"])
    t = re.sub(rf"^  (frame|sketch) ({names})_\d+_(at|plan)[^\n]*\n|^  ({names})_\d+ = cut[^\n]*\n", "", t, flags=re.M)
    t = re.sub(r"^  sketch fan_\d(_screws)?_plan on .*?^  fan_\d(_screws)? = cut[^\n]*\n", "", t, flags=re.M | re.S); f.write_text(t)
    drop = r"fan_\d|cover|pack_strap_\d|harness|person" + ("" if brackets else r"|fan_\d_bracket"); a = Q / "main.asm.txt"
    a.write_text(re.sub(rf"^  (use ({drop}) =|joint (({drop})_j|body) =|frame body_place)[^\n]*\n", "", a.read_text(), flags=re.M))
def meshes(P):
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        Q = Path(d) / "project"; closed(Path(P), Q, False); J = []
        for nm, pose in (("shut", []), ("open", ["--pose", "lid_hinge=110deg"])): J.append(subprocess.Popen([CLI, str(Q), "--stl", str(OUT / f"{nm}.stl"), *pose], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True))
        for j in J: print(*[l for l in j.communicate()[0].splitlines() if l.startswith("ERROR")][:4], sep="\n")
    for nm in ("shut", "open"): print(nm, (OUT / f"{nm}.stl").stat().st_size)
def program():
    exe = Path(tempfile.gettempdir()) / "cyberdeck_air"; src = HERE / "air_flow.c"
    if not exe.exists() or exe.stat().st_mtime < src.stat().st_mtime: subprocess.run(["cc", "-O3", "-ffast-math", "-mcpu=native", "-o", exe, src, "-lpthread", "-lm"], check=True)
    return exe
def solve(spec, lid, secs=.7, threads=4, dump=None, mesh=None):
    t = spec + "".join("solid x "+" ".join(map(str, b))+" 1\n" for b in SOCKETS) + "".join(f"heat {k} "+" ".join(map(str, b))+f" {w}\n" for k, (b, w) in HEAT.items())
    b = HEAT["pi"][0]; t += f"mix pi_cooler {b[0]-12} {b[1]-12} {b[2]-6} {b[3]+12} {b[4]+12} {b[5]+12} 1.5e-3\n" + ("top 120\n" if lid == "open" else "")
    with tempfile.TemporaryDirectory() as d:
        s = Path(d) / "spec"; s.write_text(t); o = subprocess.run([program(), mesh or OUT / f"{lid}.stl", s, str(secs), str(threads)] + ([dump] if dump else []), capture_output=True, text=True).stdout
    r = {"fans": {}, "clash": 0, "vents": {}, "part": {}}
    for w in map(str.split, o.splitlines()):
        if not w: continue
        if w[0] == "fan": r["fans"][w[1]] = float(w[2]); r["clash"] += int(w[3])
        elif w[0] in ("vent", "part"): r[w[0]+("s" if w[0] == "vent" else "")][w[1]] = tuple(map(float, w[2:]))
        elif w[0] in ("leak", "flow", "heat"): r[w[0]] = tuple(map(float, w[1:]))
    return r
def hot(r):
    k = {p: LIMIT[p]-v[3] for p, v in r["part"].items() if p in LIMIT}; w = min(k, key=k.get); return k[w], w
def table(res=RES):
    D = {}
    for l in Path(res).read_text().splitlines(): n, lid, r = json.loads(l); D.setdefault(n, {})[lid] = r
    print(f"{'option':34s} hottest day shut  open | m3/h | air above outside, shut (open): Pi, cells, board, SSD, Alfa | heat unaccounted W")
    for n, d in sorted(D.items(), key=lambda x: -min(hot(r)[0] for r in x[1].values())):
        s, o = d.get("shut"), d.get("open")
        if not s or not o: print(n, "unfinished"); continue
        f = lambda p: f"{s['part'][p][3]:.1f} ({o['part'][p][3]:.1f})"; print(f"{n:34s} {hot(s)[0]:9.1f} {hot(o)[0]:9.1f} {hot(o)[1]:5s} | {max(s['flow'][:2]):4.1f} | " + ", ".join(map(f, ("pi", "cells", "battery_board", "ssd", "alfa"))) + f" | {s['heat'][0]-s['heat'][1]-s['heat'][2]:.1f}")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "mesh": meshes(a[1])
    elif a[0] == "rank": table()
    else:
        a = a[1:]; k, n = (int(a.pop(0)), int(a.pop(0))) if a and a[0].isdigit() else (0, 1); names = [o for o in OPTIONS if not a or o in a or o[:2] in a][k::n]
        for nm in names:
            for lid in ("shut", "open"):
                r = solve(OPTIONS[nm], lid)
                with open(RES, "a") as f: f.write(json.dumps([nm, lid, r])+"\n")
                print(nm, lid, f"{hot(r)[0]:.1f} C, held back by {hot(r)[1]}", "BLOCKED" if r["clash"] else "", flush=True)
