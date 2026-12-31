"""Soft plugs for the port panel. Stand-in shapes until the connectors are chosen. Laid out in a row, caps down."""
from lib import *
QTY = 1
def build(squeeze=PRESS):
    b = f"""  sketch caps_plan on xy {{
    power = circle(d: 13, center: [0, 0])
    usb = rect(15, 9, center: [20, 0], corner: 3)
    net = rect(18, 15, center: [44, 0], corner: 3)
    sma_a = circle(d: 11, center: [66, 0])
    sma_b = circle(d: 11, center: [82, 0])
    net_2 = rect(18, 15, center: [44, 22], corner: 3)
    hdmi = rect(19, 10, center: [16, 22], corner: 3)
  }}
  caps = extrude(caps_plan, 2)
  // rough: power fits a 5.5 mm jack, usb a USB-C socket, net and net_2 the two Ethernet sockets, hdmi an HDMI socket
  sketch power_plan on xy(2) {{ outline = circle(d: {n(5.5+squeeze)}, center: [0, 0]) }}
  power_stem = extrude(power_plan, 8)
  sketch usb_plan on xy(2) {{ outline = rect({n(8.3+squeeze)}, {n(2.5+squeeze)}, center: [20, 0], corner: 1.2) }}
  usb_stem = extrude(usb_plan, 6)
  sketch net_plan on xy(2) {{ outline = rect({n(11.6+squeeze)}, {n(6.8+squeeze)}, center: [44, 0], corner: 0.5) }}
  net_stem = extrude(net_plan, 9)
  sketch net_2_plan on xy(2) {{ outline = rect({n(11.6+squeeze)}, {n(6.8+squeeze)}, center: [44, 22], corner: 0.5) }}
  net_2_stem = extrude(net_2_plan, 9)
  sketch hdmi_plan on xy(2) {{ outline = rect({n(13.9+squeeze)}, {n(4.45+squeeze)}, center: [16, 22], corner: 0.8) }}
  hdmi_stem = extrude(hdmi_plan, 7)
  // The antenna caps go over the socket's 6.35 mm thread when no antenna is fitted.
  sketch sma_plan on xy(2) {{
    a = circle(d: 11, center: [66, 0]) - circle(d: {n(6.35-squeeze)}, center: [66, 0])
    b = circle(d: 11, center: [82, 0]) - circle(d: {n(6.35-squeeze)}, center: [82, 0])
  }}
  sma_rings = extrude(sma_plan, 8)
"""
    return part("Port plugs", b + frame("seat", (0, 0, 0)), "TPU", "print", "#22252a")
