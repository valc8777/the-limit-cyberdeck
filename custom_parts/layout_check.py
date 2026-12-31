"""Is every strap of the tall lower tools clear of the main frame's bars and arms, with the layout now in layout_raw.json?"""
import subprocess, sys
CODE = """
import layout as L
z = L.strap_zones(L.LOW, 18.5); h = L.hole_places('main')
c, bars, arms = L.struts(h, 'y', (-157.5, 157.5), z, 5, lambda q: abs(q[0]) > 153.5 or abs(q[1]) > 118.5)
R = [(b-3, -126, b+3, 126) for b in bars] + arms
print(sum(r[0] < q[2] and q[0] < r[2] and r[1] < q[3] and q[1] < r[3] for r in R for q in z))
"""
def arms_clear(): return subprocess.run([sys.executable, "-c", CODE], capture_output=True, text=True).stdout.strip() == "0"
