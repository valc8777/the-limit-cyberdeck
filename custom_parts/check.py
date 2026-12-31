"""Assembly checks on a generated project: python3 check.py PROJECT [which ...]

lid: the open lid at 35, 75 and 110 degrees.  slide: each loaded frame part way out.  bolts: screw holes line up.
gaps: 0.2 mm all round the sliding parts (its last line is a control that must fail).  walls: thinnest wall of each new part.  fits: pocket sizes read back from the STL files.  blank: blank panel in the bezel.
"""
import importlib, json, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import layout as L
from devices import SIZE, FAMILY
from lib import cad, read_stl, SLIDE
from parts import _holder
P = Path(sys.argv[1]); F = {f.name[:-4]: f.read_text() for f in P.iterdir() if f.name.endswith((".part.txt", ".asm.txt", ".step.txt"))}
ASM = re.sub(r"^  (use (harness|person|cover|pack_strap_\d) =|joint (body|cover_j|pack_strap_\d_j) =|frame body_place)[^\n]*\n", "", F["main.asm"], flags=re.M)
def result(out):
    return [l[:330] for l in out.splitlines() if l.startswith(("CHECK", "ERROR", "OVERLAP"))]
def lid(a):
    t = ASM.replace("limit: 0..110 deg, at: 0 deg", f"limit: 0..110 deg, at: {a} deg"); assert t != ASM
    return f"lid at {a}", result(cad({**F, "main.asm": t}, "--check", "no_collisions(sweep: [])"))
def slide(level, dz):
    """Shell and everything fixed to it, plus one frame with its holders and devices moved by dz."""
    fr = {"main": "frame_main", "lower": "frame_lower", "keys": "frame_keys"}[level]
    lv = ["lower", "under"] if level == "lower" else ["keys", "hung"] if level == "keys" else [level]
    mine = {"h_"+d for k in lv for d in L.LEVELS[k][0]} | ({"pi_mount"} if level == "main" else {"strip_clip"} if level == "keys" else set())
    skip = {"cables_power", "cables_usb", "cables_antenna", "cables_data", "ribbons_lid",       # unplugged first
            "interior", "screens", "bezel", "lid", "cord_eye_lid_0", "cord_eye_lid_1", "back_plate", "frame_main", "frame_lower", "frame_keys", "hinge_lid_0", "hinge_lid_1", "hinge_leaf_lid_0", "hinge_leaf_lid_1", "strap_plate_0", "strap_plate_1", "strap_plate_2", "strap_plate_3", "cable_cover_left", "cable_cover_right"} | {k for k in L.placements() if k.startswith("h_") or k in ("pi_mount", "strip_clip")}
    if level == "keys": skip |= {"ribbon_guide_x"}
    out = []
    for l in ASM.splitlines():
        m = re.match(r"  (?:use|joint) (\w+?)(?:_j|_hinge)? = ", l); k = m and m[1]
        if k in skip and k not in mine and k != fr: continue
        if "lid.lid_hinge" in l: continue
        if m and l.startswith("  joint") and k in mine: l = re.sub(r"(origin: \[[^,]+, [^,]+, )([-\d.]+)", lambda q: q[1] + str(round(float(q[2])+dz, 3)), l)
        if l.startswith("  joint") and k == fr: l = f"  joint {k}_j = fixed(shell.deck_origin, {k}.origin_frame, same_way: true, offset_a: place(origin: [0, 0, {dz}], z: [0, 0, 1], x: [1, 0, 0]))"
        out.append(l)
    boxes = ""
    for k in lv:                                   # the devices themselves
        devs, z, up = L.LEVELS[k]
        for d, (x, y, r) in devs.items():
            a, b, h = SIZE[d]; a, b = (b, a) if r else (a, b); z0 = z+3*up+dz - (h if up < 0 else 0)
            boxes += f"  sketch {d}_p on xy({z0:.2f}) {{ outline = rect({a}, {b}, center: [{x}, {y}]) }}\n  {d} = extrude({d}_p, {h})\n"
    if level == "main": boxes += f"  sketch pi_p on xy({29+dz}) {{ outline = rect(108, 85, center: [{L.PI[0]}, {L.PI[1]}]) }}\n  pi_b = extrude(pi_p, 31)\n"
    t = "\n".join(out); k = t.rindex("}")
    t = t[:k] + '  use cargo = part("cargo.part")\n  joint cargo_j = fixed(shell.deck_origin, cargo.o, same_way: true)\n}\n'
    f = {**F, "main.asm": t, "cargo.part": 'partdown 2\npart "cargo" {\n' + boxes + "  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n"}
    return f"{level} frame moved {dz:+} mm", result(cad(f, "--check", "no_collisions(sweep: [])"))
def cover_off(dz):
    """The cable cover lifted straight up past everything, plugs still in, with the lid open."""
    t = ASM.replace("limit: 0..110 deg, at: 0 deg", "limit: 0..110 deg, at: 110 deg"); t, k = re.subn(r"(joint cable_cover_\w+_j = .*?origin: \[0, 0, )75", rf"\g<1>{75+dz}", t); assert k == 2
    return f"cable cover lifted {dz} mm", result(cad({**F, "main.asm": t}, "--check", "no_collisions(sweep: [])"))
def gap(fr, d, dz):
    """Moves one part sideways by d in x and y, just off its rest, with only the part it slides in. No contact means the gap is at least d all round."""
    host, use, on = ("bezel", "screens", "lid") if fr == "screens" else ("shell", fr, "shell")
    out = []
    for l in ASM.splitlines():
        m = re.match(r"  (?:use|joint) (\w+?)(?:_j|_hinge)? = ", l); k = m and m[1]
        if m and k not in ("shell", "deck", "deck_rot", "lid", host, fr): continue
        if l.startswith("  joint") and k == fr:
            a, f = ("lid.lid_origin", "seat") if fr == "screens" else ("shell.deck_origin", "origin_frame")
            l = f"  joint {k}_j = fixed({a}, {k}.{f}, same_way: true, offset_a: place(origin: [{d[0]}, {d[1]}, {dz}], z: [0, 0, 1], x: [1, 0, 0]))"
        out.append(l)
    G = {}
    if fr == "screens":                          # only the glass has to fit the bezel's pockets, and it checks far quicker
        from parts import two_screen_bezel as BZ
        z = 120 - BZ.SPARE - 15; b = "".join(f"  sketch g{i}_p on xy({z:.2f}) {{ outline = rect({BZ.GLASS[0]}, {BZ.GLASS[1]}, center: [0, {y}], corner: 8) }}\n  g{i} = extrude(g{i}_p, 1.5)\n" for i, y in enumerate((BZ.OFF-1, -BZ.OFF-1)))
        G = {"screens.part": 'partdown 2\npart "glass" {\n' + b + "  frame seat = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n"}
    return f"{fr} nudged {d}", result(cad({**F, **G, "main.asm": "\n".join(out)}, "--check", "no_collisions(sweep: [])"))
def bolts():
    pl = L.placements(); want = [("back_plate", "shell", 5), ("frame_main", "shell", 4), ("frame_lower", "shell", 4), ("frame_keys", "shell", 4), ("pi_mount", "frame_main", 4), ("strip_clip", "frame_keys", 3), ("cable_cover_left", "frame_keys", 4), ("cable_cover_right", "frame_keys", 6), ("port_panel", "shell", 4),
        ("fan_1_bracket", "shell", 2), ("fan_2_bracket", "shell", 2), ("fan_3_bracket", "shell", 2), ("bezel", "lid", 10), ("latch_left", "shell", 2), ("latch_right", "shell", 2)] + [(f"cord_eye_{w}_{i}", h, 1) for i in (0, 1) for w, h in (("case", "shell"), ("lid", "lid"))]
    want += [(f"hinge_case_{i}", "shell", 2) for i in (0, 1)] + [(f"hinge_lid_{i}", "lid", 6) for i in (0, 1)] + [(f"ribbon_guide_{i}", "shell", 2) for i in (0, 1)] + [(f"strap_plate_{i}", "back_plate", 4) for i in range(4)]
    host = {"main": "frame_main", "lower": "frame_lower", "under": "frame_lower", "back": "back_plate", "keys": "frame_keys", "hung": "frame_keys"}
    want += [("h_"+d, host[k], len(_holder.shape(*SIZE[d])["screws"])) for k, (devs, _, _) in L.LEVELS.items() for d in devs]
    # The first four count lines, not screws: two screws facing each other count once. side_screws() looks at each one.
    a = []
    for x, y, k in want: a += ["--check", f"bolts_on({x}, {y}) >= {k}"]
    r = [l for l in result(cad({**F, "main.asm": ASM}, *a))]
    bad = [l for l in r if "passes" not in l and "holds" not in l]
    return "screw holes", [f"{len(want)} pairs asked, {len(r)} answers, {sum(k for *_, k in want)} screws, {len(bad)} not lined up"] + bad[:12] + r[:1]
def side_screws():
    """Looks down every screw that comes in through a side wall. It must see the bottom of an insert hole, not a wall."""
    rays = []
    def add(fr, z, d, front=(), back=(), left=(), right=()):
        for x in front: rays.append((fr, d, (x, 140, z), (0, -1, 0), 10))
        for x in back: rays.append((fr, d, (x, -140, z), (0, 1, 0), 10))
        for y in left: rays.append((fr, d, (-175, y, z), (1, 0, 0), 10))
        for y in right: rays.append((fr, d, (175, y, z), (-1, 0, 0), 10))
    add("back_plate", -66, 9, (-100, 0, 100), (-100, 0, 100), (-100, 100), (-100, 100))
    add("frame_lower", -37.5, 7, (-130, 130), (-130, 130), (100,), (0,)); add("frame_main", -4.5, 7, (-80, 80), (-80, 80), (20,), (100,)); add("frame_keys", 67, 7, (-60, 60), (), (20, 110), L.KEYS_RIGHT)
    import tempfile
    q = tempfile.mktemp(suffix=".txt"); w = lambda v: (v[1], -v[0], v[2])        # deck axes to the assembly's
    Path(q).write_text("".join(" ".join(map(str, (*w(o), *w(v)))) + "\n" for _, _, o, v, _ in rays))
    keep = "\n".join(l for l in ASM.splitlines() if not (m := re.match(r"  (?:use|joint) (\w+?)(?:_j|_hinge)? = ", l)) or m[1] in ("shell", "deck_rot", "back_plate", "frame_lower", "frame_main", "frame_keys"))
    out = cad({**F, "main.asm": keep}, "--probe", q); hits = [l.split() for l in Path(q + ".out").read_text().splitlines() if not l.startswith("#")]
    bad = [(r[0], r[2], h[0]) for r, h in zip(rays, hits) if float(h[0]) - (10 if r[3][0] == 0 else 10) < r[1]]
    return "side wall screws", [f"{len(hits)} screws looked down, {len(bad)} blocked"] + [str(b) for b in bad] + [l for l in out.splitlines() if l.startswith("ERROR")]
def walls(name):
    M = importlib.import_module("parts." + name); from lib import solo
    r = cad({"x.part": M.build(*([M.VARIANTS[0]] if hasattr(M, "VARIANTS") else [])), "main.asm": 'partdown 2\nassembly "x" {\n  use x = part("x.part")\n}\n'}, "--only", "x.part", "--check", "min_wall >= 50 mm")
    return f"wall {name}", [l[:200] for l in result(r)]
def fits():
    bad = []; k = 0
    for d, (l, w, h) in SIZE.items():
        V = {(round(abs(a), 2), round(abs(b), 2)) for t in read_stl(f"output/{FAMILY[d]}/{d}.stl") for a, b, _ in t}
        P0 = [v for t in read_stl(f"output/{FAMILY[d]}/{d}.stl") for v in t]; cx, cy = [(max(v[i] for v in P0)+min(v[i] for v in P0))/2 for i in (0, 1)]
        X = {round(abs(v[0]-cx), 2) for v in P0}; Y = {round(abs(v[1]-cy), 2) for v in P0}; k += 1
        A = min(abs(x-(l/2+SLIDE)) for x in X | Y); B = min(abs(y-(w/2+SLIDE)) for y in X | Y)
        if A > .011 or B > .011: bad.append((d, A, B))
    return "pocket clearance", [f"{k} holders read back, {len(bad)} not {SLIDE} mm a side"] + [str(b) for b in bad]
def blank():
    from parts import two_screen_bezel as B, blank_screen_panel as K
    t = f'partdown 2\nassembly "b" {{\n  use bezel = part("a.part")\n  use blank = part("b.part")\n  frame p = place(origin: [0, {-B.OFF}, {B.LIP}], z: [0, 0, 1], x: [1, 0, 0])\n  joint j = fixed(p, blank.seat, same_way: true)\n}}\n'
    return "blank panel", result(cad({"a.part": B.build(), "b.part": K.build(), "main.asm": t}, "--check", "no_collisions(sweep: [])", "--check", "bolts_on(blank, bezel) >= 4"))
if __name__ == "__main__":
    which = sys.argv[2:] or ["lid", "slide", "cover", "gaps", "bolts", "walls", "fits", "blank"]; J = []
    if "lid" in which: J += [(lid, (a,)) for a in (35, 75, 110)]
    if "slide" in which: J += [(slide, a) for a in (("lower", -15), ("lower", -45), ("main", -20), ("main", -50), ("keys", 12), ("keys", 38))]
    if "cover" in which: J += [(cover_off, (a,)) for a in (8, 16, 35)]
    if "gaps" in which:
        J += [(gap, (f, (s*a, s*b), z)) for f, a, b, z in (("frame_main", .2, .2, -.5), ("frame_lower", .2, .2, -.5), ("frame_keys", .2, .2, .5)) for s in (1, -1)]
    if "gaps" in which or "screens" in which:
        J += [(gap, ("screens", (s*q, s*q), 0)) for s, q in ((1, .19), (-1, .19), (1, .5))]       # the last one is a control: must fail
    if "gaps" in which: J += [(gap, ("frame_main", (2, 0), -.5))]          # control: must fail
    if "slide_control" in which: J += [(slide, ("main", 9))]
    if "bolts" in which: J += [(bolts, ())]
    if "bolts" in which: J += [(side_screws, ())]
    if "walls" in which:
        from build_all import SINGLE
        J += [(walls, (m,)) for m in SINGLE + ["lower_frame_holder"] if m not in ("port_plugs", "strap_plate", "hinge_plate_case", "hinge_plate_lid")]
    if "fits" in which: J += [(fits, ())]
    if "blank" in which: J += [(blank, ())]
    def go(j):
        try: return j[0](*j[1])
        except Exception as e: return f"{j[0].__name__}{j[1]}", [f"FAILED TO RUN {type(e).__name__}: {str(e)[:200]}"]
    with ThreadPoolExecutor(4) as ex:
        for name, r in ex.map(go, J): print(f"{name}:", *(r or ["no answer"]), sep="\n   ")
