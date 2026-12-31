"""Re-exports the seven big printed parts from a project folder to output/large/, and checks each mesh. usage: export_large.py PROJECT"""
import json, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from lib import solo, cad, mesh_check
P = Path(sys.argv[1]); O = Path(__file__).parent / "output/large"; O.mkdir(parents=True, exist_ok=True)
def go(k):
    f = O / f"{k}.stl"; out = cad(solo((P / f"{k}.part.txt").read_text()), "--body", "x", "--stl", str(f), "--picture", str(O / f"{k}.png"), "--view", "iso,under,front,top")
    return k, mesh_check(f, (350, 350, 350)), [l for l in out.splitlines() if l.startswith("ERROR") or "Fault" in l]
with ThreadPoolExecutor(3) as ex: R = list(ex.map(go, "shell back_plate frame_lower frame_main frame_keys lid cover".split()))
for r in R: print(*r)
(O / "report.json").write_text(json.dumps({k: m for k, m, _ in R}, indent=1))
