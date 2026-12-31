"""Cover plate that hides the cables around the tools beside the keyboard. Two pieces, printed face down, meeting in the middle of one tool opening.

Flat top with an opening round each tool, on short posts that stand on the keyboard frame. Drawn in deck coordinates; z 0 is the frame's top.
"""
from lib import *
from devices import SIZE
from parts import _holder
UNDER, THICK = 12.0, 2.5                      # clear height under the plate; its top ends up level with the tools
SEAM, GAP = -65, 0.2                          # where the two pieces meet, and half the gap between them
SCREWS = {"left": [(-156.5, -14), (-156.5, 72), (-80, -17.5), (-80, 82)],
          "right": [(-50, -17.5), (70, -17.5), (-44, 82), (72, 111.5), (150, 111.5), (156.5, -14)]}
FOOT = {"left": [], "right": [(-57, 121.5)]}  # stands on a leg of the frame, no screw
X0, X1, Y0, Y1 = -161, 161, -22.5, 126
AROUND, STRAP = 1.0, 2.5                      # room round each holder, and more where its strap comes up
def openings():
    import layout as L
    out = []
    for d, (x, y, r) in L.KEYS.items():
        s = _holder.shape(*SIZE[d]); a, b, w = s["ol"]/2+AROUND, s["ow"]/2+AROUND, s["strap"]/2+2
        for l, m in ((a, b), (w, b+STRAP)):
            l, m = (m, l) if r else (l, m); out.append((x-l, y-m, x+l, y+m))
    out += [(sx*24.5-24, 117.8, sx*24.5+24, Y1+5) for sx in (-1, 1)] + [(sx*120-26.5, 115.8, sx*120+26.5, Y1+5) for sx in (-1, 1)]      # ribbon guides and hinge blocks
    return out
def build(side):
    x0, x1 = (X0, SEAM-GAP) if side == "left" else (SEAM+GAP, X1); O = [o for o in openings() if o[2] > x0 and o[0] < x1]; S, F = SCREWS[side], FOOT[side]
    r = lambda o: f"rect({n(o[2]-o[0])}, {n(o[3]-o[1])}, center: [{n((o[0]+o[2])/2)}, {n((o[1]+o[3])/2)}])"
    b = f"  sketch plan on xy({n(UNDER)}) {{\n    whole = {r((x0, Y0, x1, Y1))}\n" + "".join(f"    o{i} = {r(o)}\n" for i, o in enumerate(O)) + "    outline = whole" + "".join(f" - o{i}" for i in range(len(O))) + f"\n  }}\n  body = extrude(plan, {n(THICK)})\n"
    b += "  // Posts down to the frame. The one without a screw only rests on it.\n" + screw_boss("posts", 0, S+F, UNDER, 8)
    return part(f"Cable cover, {side}", b + frame("face", (0, 0, UNDER+THICK)) + clear_hole("screws", "face", S, "M3", sunk=True) + frame("seat", (0, 0, 0)))
