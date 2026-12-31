"""Ports on the deck's left wall (the top when worn). x runs along the wall. Every opening is a stand-in until connectors are chosen."""
from lib import *
QTY = 1
SCREWS = [(a*55, b*15) for a in (-1, 1) for b in (-1, 1)]
OPEN = 34                                     # height of the hole in the wall behind the panel
PORTS = {"power": (-42, 0), "button": (-24, 0), "usb_c": (-4, 9), "hdmi": (-4, -8), "ethernet": (19, 8.2), "ethernet_2": (19, -8.2), "sma_a": (44, -8), "sma_b": (44, 8)}
def build(length=120, height=40, thick=3):
    c = {k: f"center: [{x}, {y}]" for k, (x, y) in PORTS.items()}
    b = f"""  sketch plan on xy {{ outline = rect({n(length)}, {n(height)}, corner: 3) }}
  body = extrude(plan, {n(thick)})
  // rough: round 8.2 mm power jack, 12.2 mm push button, 9.6 x 3.8 USB-C, 15.4 x 6 HDMI, two 16.2 x 13.6 Ethernet, two 6.5 mm antenna sockets
  sketch port_plan on xy({n(thick)}) {{
    power = circle(d: 8.2, {c['power']})
    button = circle(d: 12.2, {c['button']})
    usb_c = rect(9.6, 3.8, {c['usb_c']}, corner: 1.8)
    hdmi = rect(15.4, 6, {c['hdmi']})
    ethernet = rect(16.2, 13.6, {c['ethernet']})
    ethernet_2 = rect(16.2, 13.6, {c['ethernet_2']})
    sma_a = circle(d: 6.5, {c['sma_a']})
    sma_b = circle(d: 6.5, {c['sma_b']})
  }}
  ports = cut(port_plan)
"""
    return part("Port panel", b + frame("outside", (0, 0, thick)) + clear_hole("screws", "outside", SCREWS, "M3", sunk=True) + frame("seat", (0, 0, 0)))
