"""Room for plugs at each device that is wired in for good. Everything else is plugged in only while it is used.

ZONES: device -> list of (name, side, offset along that side, how far it sticks out, width, height above the device's floor, thickness).
side is E or W (the short ends) or N or S (the long sides), with the device lying along x. A flip turns the device end for end.
Port places come from the makers' photos and files where found. rough: Proxmark3, GPS and LoRa ends, and every plug length
"""
from devices import SIZE
FLOOR, STANDS = 3, 3                                    # holder floor; the device's floor is this far above the frame
ZONES = {
    "hackrf": [("usb", "W", 0, 24, 14, 9, 9), ("ant", "E", 0, 20, 12, 9, 9)],
    "usb_hub": [("power", "E", -13, 22, 14, 11, 12), ("up", "E", 11, 26, 15, 11, 12)],
    "alfa": [("usb", "W", 0, 28, 20, 12, 10), ("ant_a", "N", 14, 16, 12, 12, 9), ("ant_b", "S", 14, 16, 12, 12, 9)],
    "rtl_sdr": [("usb", "W", 0, 28, 20, 6.5, 10), ("ant", "E", 0, 13, 12, 6.5, 9)],
    "sonoff_zbdongle_p": [("usb", "W", 0, 28, 20, 6.75, 10), ("ant", "E", 0, 13, 12, 6.75, 9)],
    "proxmark3_easy": [("usb", "E", 0, 10, 14, 5, 7)],      # a right-angle plug
    "usb_gps": [("usb", "E", 0, 22, 12, 4, 7)],
    "switch_hub": [("p1", "N", -30, 14, 16, 5, 8), ("p2", "N", 0, 14, 16, 5, 8), ("p3", "N", 30, 14, 16, 5, 8), ("p4", "W", 0, 14, 16, 5, 8), ("power", "W", -18, 14, 12, 4, 7), ("up", "E", -4, 37, 16, 5, 8)],      # read off the maker's photo; its own 7 mm plug goes into an extension's socket
    "mini_hub": [("d1", "W", -6.5, 3, 4, 2.5, 4), ("d2", "W", 0, 3, 4, 2.5, 4), ("d3", "W", 6.5, 3, 4, 2.5, 4), ("d4", "E", -5, 3, 4, 2.5, 4), ("up", "E", 5, 3, 4, 2.5, 4)],      # soldered, no plugs
    "nrf52840_dongle_1": [("usb", "E", 0, 28, 16.8, 4, 8)], "nrf52840_dongle_2": [("usb", "E", 0, 28, 16.8, 4, 8)],
    "tigard": [("usb", "W", 0, 12, 14, 5, 7)],              # a right-angle plug
    "hdmi_capture": [("usb", "E", 0, 14, 18, 7.5, 10), ("hdmi", "W", 0, 15, 22, 7.5, 12)],      # right-angle plugs
    "panda_pau0f": [("usb", "E", 0, 14, 18, 10.5, 10)],
    "usb_ethernet": [("usb", "E", 0, 8, 6, 9.5, 6), ("net", "W", 0, 26, 13, 9.5, 12)],
    "lora_sx1262": [("usb", "E", 0, 22, 12, 3, 6), ("ant", "W", 0, 5, 4, 3, 3)],
}
def spin(x, y, r, flip):
    if flip: x, y = -x, -y
    return (-y, x) if r else (x, y)
def port(d, name, pose, flip, up=1):
    """Where a socket is: place on the device's edge (x, y), the way its plug points, and its height above the frame. up -1: hangs upside down, so its y is mirrored."""
    for nm, side, off, out, wide, high, thick in ZONES[d]:
        if nm == name:
            l, w, h = SIZE[d]; o = {"E": (1, 0), "W": (-1, 0), "N": (0, 1), "S": (0, -1)}[side]
            p = (o[0]*l/2 + abs(o[1])*off, o[1]*w/2 + abs(o[0])*off)
            p, o = (p[0], up*p[1]), (o[0], up*o[1])
            a, b = spin(*p, pose[2], flip); v = spin(*o, pose[2], flip)
            return (pose[0]+a, pose[1]+b), v, FLOOR + high, (out, wide, thick)
def zones(d, pose, flip):
    """Keep-clear boxes for its plugs: x0, y0, x1, y1, bottom, top (heights above the frame)."""
    out = []
    for z in ZONES.get(d, []):
        (x, y), v, h, (L, wide, thick) = port(d, z[0], pose, flip)
        a, b = (x, y), (x+v[0]*L, y+v[1]*L); s = wide/2
        out.append((min(a[0], b[0]) - abs(v[1])*s, min(a[1], b[1]) - abs(v[0])*s, max(a[0], b[0]) + abs(v[1])*s, max(a[1], b[1]) + abs(v[0])*s, h - thick/2, h + thick/2))
    return out
