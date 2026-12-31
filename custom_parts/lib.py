"""Shared helpers. Each part's build() returns Partdown source (a small CAD language); save_stl() compiles it.

The compiler is the 3D Builds command. Point CAD_CLI at it if it isn't in the default place.
"""
import math, os, re, struct, subprocess, tempfile
from collections import Counter
from pathlib import Path
CLI = os.environ.get("CAD_CLI", str(Path.home() / ".cache/cad-cyberdeck.sh"))
WALL, SLIDE, PRESS = 3.0, 0.2, 0.1          # wall; clearance per side for sliding fits; on the diameter for press fits
BED = (256, 256, 256)                       # assumed: no printer was named
INSERT = {"M3": (4.0, 6.5), "M4": (5.6, 6.0)}   # heat-set insert hole: diameter, depth
CLEAR = {"M2.5": 2.8, "M3": 3.4, "M4": 4.5}
TAP = {"M2.5": 2.1}                         # screw cuts its own thread
HEAD = {"M3": 6.6}                          # countersunk head
n = lambda v: f"{v:.4g}" if abs(v) < 1000 else f"{v:.1f}"
pts = lambda ps: "[" + ", ".join(f"[{n(x)}, {n(y)}]" for x, y in ps) + "]"

def clearance_fit(size, kind="slide"):
    """Opening for something `size` wide. slide: 0.2 mm each side. press: 0.1 mm in all."""
    return size + (2 * SLIDE if kind == "slide" else PRESS)

def threaded_hole(name, plane, at, size="M3", depth=None):
    """Blind holes for heat-set inserts, or for a self-tapping M2.5, drilled down into the frame `plane`."""
    d, dep = INSERT.get(size, (TAP.get(size), 8))
    return f"  {name} = hole({plane}, at: {pts(at)}, d: {d}, depth: {n(depth or dep)})\n"

def clear_hole(name, plane, at, size="M3", sunk=False):
    return f"  {name} = hole({plane}, at: {pts(at)}, d: {CLEAR[size]}" + (f", countersink_d: {HEAD[size]}" if sunk else "") + ")\n"

def screw_boss(name, z, at, height, d=9):
    """Round bosses standing on height z."""
    c = "".join(f"    b{i} = circle(d: {n(d)}, center: [{n(x)}, {n(y)}])\n" for i, (x, y) in enumerate(at))
    return f"  sketch {name}_plan on xy({n(z)}) {{\n{c}  }}\n  {name} = extrude({name}_plan, {n(height)})\n"

def frame(name, origin, z=(0, 0, 1), x=(1, 0, 0)):
    v = lambda t: "[" + ", ".join(n(i) for i in t) + "]"
    return f"  frame {name} = place(origin: {v(origin)}, z: {v(z)}, x: {v(x)})\n"

def part(title, body, material="PETG", how="print", colour="#4a4f57"):
    mat = f'  material "{material}"' + (" (density: 1210 kg/m3)" if material == "TPU" else "")
    return f'partdown 2\npart "{title}" {{\n{mat}\n  made by {how}\n  color "{colour}"\n\n{body}}}\n'

def cad(files, *args, timeout=170):
    """Builds {file name: text} in a temporary folder and returns the command's output."""
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "project"; p.mkdir(); (p / "manifest.txt").write_text('{"kernel":1,"assets":1}')
        for f, s in files.items(): (p / (f + ".txt")).write_text(s)
        r = subprocess.run([CLI, str(p), *args], capture_output=True, text=True, timeout=timeout)
        return r.stdout + r.stderr

def solo(text):
    return {"x.part": text, "main.asm": 'partdown 2\nassembly "x" {\n  use x = part("x.part")\n}\n'}

def save_stl(text, path, picture=None):
    """Compiles one part, writes its STL lying on the bed (and a four-angle picture), then checks the mesh."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    a = ["--body", "x", "--stl", str(path), "--on-bed"]
    if picture: a += ["--picture", str(picture), "--view", "iso,under,front,top"]
    out = cad(solo(text), *a)
    errs = [l for l in out.splitlines() if l.startswith("ERROR") or "Fault found" in l]
    if not Path(path).exists(): return {"ok": False, "errors": errs or out.splitlines()[-4:]}
    return {**mesh_check(path), "errors": errs}

def read_stl(path):
    b = Path(path).read_bytes(); k = struct.unpack("<I", b[80:84])[0]
    assert len(b) == 84 + 50 * k, "not a binary STL"
    return [tuple(struct.unpack("<3f", b[84+50*i+12+12*j:84+50*i+24+12*j]) for j in range(3)) for i in range(k)]

def mesh_check(path, bed=BED):
    """Watertight: every edge is shared by exactly two triangles, running opposite ways. Volume must be positive."""
    T = read_stl(path); key = lambda v: tuple(round(c, 4) for c in v); E = Counter(); vol = 0
    for t in T:
        a, b, c = map(key, t)
        if a == b or b == c or a == c: continue
        for e in ((a, b), (b, c), (c, a)): E[e] += 1
        vol += (a[0]*(b[1]*c[2]-b[2]*c[1]) - a[1]*(b[0]*c[2]-b[2]*c[0]) + a[2]*(b[0]*c[1]-b[1]*c[0])) / 6
    bad = sum(1 for e, k in E.items() if E.get((e[1], e[0]), 0) != k)
    P = [v for t in T for v in t]; size = [max(v[i] for v in P) - min(v[i] for v in P) for i in range(3)]
    s = sorted(size[:2]); b = sorted(bed[:2])
    return {"watertight": bad == 0 and vol > 0, "open_edges": bad, "size": [round(v, 2) for v in size], "cm3": round(vol/1000, 2),
            "in_bed": s[0] <= b[0] and s[1] <= b[1] and size[2] <= bed[2]}
