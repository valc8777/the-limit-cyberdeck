"""Writes the cable table in WIRING.md again from wiring.json, so the lengths there always match the model."""
import json, math, re, sys
from pathlib import Path
HERE = Path(__file__).parent; F = HERE.parent / "WIRING.md"
NAMES = {"panel.power": "Port panel, power jack", "x1206.12v_in": "Battery board, round jack", "x1206.5v_a": "Battery board, 5 V Out 1", "x1206.5v_b": "Battery board, 5 V Out 2", "usb_hub.power": "Hub, power jack", "block": "5 V splitter",
 "fan_1.y": "Fan 1's Y-lead", "fan_3.wire": "Fan 3, toward the front of the right wall", "guide.near": "Near screen", "guide.far": "Far screen", "x1206.button": "Battery board, power button header (PSW)", "panel.button": "Port panel button", "pi.gpio": "Pi, GPIO 4, 3.3 V and ground", "cells.temp": "Two temperature sensors between the cells", "heat_switch": "Heat switch under the cell by the hinge", "splice.12v": "Splice in the plus wire of P1, beside the board's jack", "lora_sticker": "Sticker antenna inside the front wall", "lora_sx1262.ant": "LoRa, antenna socket",
 "splice.5v": "Splice in P2, beside the hub's power plug", "switch_hub.power": "Switched hub, USB-C power", "hub.6": "Hub", "switch_hub.up": "Switched hub, uplink", "switch_hub.p1": "Switched hub, port 1", "switch_hub.p2": "Switched hub, port 2", "switch_hub.p3": "Switched hub, port 3", "switch_hub.p4": "Switched hub, port 4",
 "mini_hub.up": "Small hub, uplink", **{f"mini_hub.d{i}": f"Small hub, lead {i}" for i in (1, 2, 3, 4)}, "hdmi_capture.usb": "HDMI capture, USB", "hdmi_capture.hdmi": "HDMI capture, HDMI in", "panda_pau0f.usb": "Panda Wi-Fi", "nrf52840_dongle_1.usb": "nRF52840 no. 1", "nrf52840_dongle_2.usb": "nRF52840 no. 2",
 "tigard.usb": "Tigard", "usb_ethernet.usb": "Second Ethernet adapter, USB", "usb_ethernet.net": "Second Ethernet adapter, network socket", "panel.hdmi": "Port panel HDMI", "panel.ethernet_2": "Port panel, second Ethernet"}
def main():
    t = F.read_text(); C = {c["id"]: c for c in json.loads((HERE/"wiring.json").read_text())["cables"]}; n = 0
    for k, c in C.items():
        length = f"{math.ceil(c['length']/10)*10} mm"; m = re.search(rf"^\| {k} \|.*\|$", t, flags=re.M)
        if m: row = m.group(0).split(" | "); row[-1] = length + " |"; new = " | ".join(row)
        else: new = f"| {k} | {NAMES.get(c['start'], c['start'])} | {NAMES.get(c['end'], c['end'])} | {c['what']} | {length} |"
        if m: n += m.group(0) != new; t = t.replace(m.group(0), new)
        else: last = [x for x in re.finditer(r"^\| [PUADT]\d+ \|.*\|$", t, flags=re.M) if x.group(0)[2] <= k[0] or k[0] == "T" and x.group(0)[2] == "P"][-1]; t = t[:last.end()] + "\n" + new + t[last.end():]; n += 1
    F.write_text(t); print(n, "rows changed of", len(C))
if __name__ == "__main__": main()
