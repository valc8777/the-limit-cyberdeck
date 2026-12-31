"""Builds every part: STL and four-angle picture in output/, sizes in variants.json, checks in output/report.json."""
import importlib, json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from devices import DEVICES
from lib import save_stl
from parts._holder import shape
HERE = Path(__file__).parent
SINGLE = "hinge_plate_case hinge_plate_lid two_screen_bezel blank_screen_panel ribbon_cable_guide port_panel fan_bracket pi_battery_mount antenna_strip_clip latch_magnet_block cord_eye cable_cover_left cable_cover_right strap_plate port_plugs".split()
FAMILIES = "large_radio_holder small_main_frame_holder lower_frame_holder back_plate_holder keyboard_tier_holder".split()
def jobs():
    for m in SINGLE:
        M = importlib.import_module("parts." + m); yield m, M.build(), M.QTY
    for f in FAMILIES:
        M = importlib.import_module("parts." + f)
        for v in M.VARIANTS: yield f"{f}/{v}", M.build(v), 1
if __name__ == "__main__":
    only = sys.argv[1:]; J = [j for j in jobs() if not only or any(o in j[0] for o in only)]
    def run(j):
        name, text, qty = j; out = HERE / "output" / (name + ".stl"); out.parent.mkdir(parents=True, exist_ok=True)
        pic = HERE / "output/pictures" / (name.replace("/", "__") + ".png"); pic.parent.mkdir(parents=True, exist_ok=True)
        return name, {"qty": qty, **save_stl(text, out, pic)}
    with ThreadPoolExecutor(4) as ex: R = dict(ex.map(run, J))
    p = HERE / "output/report.json"
    old = json.loads(p.read_text()) if p.exists() and only else {}
    p.write_text(json.dumps({**old, **R}, indent=1))
    V = {f: {d[0]: dict(zip(("length", "width", "height"), d[2]), outside=[round(shape(*d[2])[k], 2) for k in ("ol", "ow")], strap=shape(*d[2])["strap"], size_from=d[3]) for d in DEVICES if d[1] == f} for f in FAMILIES}
    (HERE / "variants.json").write_text(json.dumps(V, indent=1))
    for k, r in R.items():
        if r.get("errors") or not r.get("watertight") or not r.get("in_bed"): print("PROBLEM", k, r)
    print(len(R), "parts,", sum(bool(r.get("watertight")) for r in R.values()), "watertight,", sum(bool(r.get("in_bed")) for r in R.values()), "within the bed")
