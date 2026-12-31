"""Carries the X1206 battery board, with the Pi on top and the four cells hanging in the open middle.

To change cells: undo the four corner screws, lift the mount out and turn it over. The Pi stays screwed to it.
Hole places are from Geekworm's own file: 101 mm apart along the board, at 39 and 19 mm either side of its middle.
"""
from lib import *
QTY = 1
POSTS = [(a*50.5, y) for a in (-1, 1) for y in (39, -19)]
SCREWS = [(a*50.5, b*47) for a in (-1, 1) for b in (-1, 1)]
def build(stand=26, base=6):
    b = f"""  sketch plan on xy {{
    outer = rect(111, 104, corner: 4)
    cells = rect(91, 90, corner: 2)
    outline = outer - cells
  }}
  body = extrude(plan, {n(base)})
""" + screw_boss("posts", base, POSTS, stand - base, 9)
    b += "  // Gussets, because the posts are tall and thin.\n  sketch rib_plan on xy(6) {\n" + "".join(f"    r{i} = rect(3, 16, center: [{n(x)}, {n(y - (8 if y > 0 else -8))}])\n" for i, (x, y) in enumerate(POSTS)) + "  }\n  ribs = extrude(rib_plan, 12)\n"
    b += frame("post_top", (0, 0, stand)) + threaded_hole("board_screws", "post_top", POSTS, "M2.5", 8)
    b += frame("base_top", (0, 0, base)) + f"  deck_screws = hole(base_top, at: {pts(SCREWS)}, d: 3.4, counterbore_d: 6.5, counterbore_depth: 3)\n" + frame("seat", (0, 0, 0))
    return part("Pi and battery mount", b)
