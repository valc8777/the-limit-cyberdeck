# Cyberdeck power budget

> Part of a **theoretical red team tool**: a design on paper, never built or used. For authorized testing and learning only. See the [README](../README.md).

Parts, prices and the gap review that this file backs up are in
[parts-list.md](parts-list.md);
see also the [README](../README.md).

Worked through 2026-12-21 against the Geekworm X1206 (6A shared limit, 5.1V
nominal, across the Pi's pogo-pin feed and the board's two USB-A outputs).
Figures are published specs where one exists; otherwise marked as an
estimate with its reasoning, not invented. Nothing here was bench-tested yet
— confirm with a real USB power meter before trusting these numbers in the
field.

## Per-part draw

| Part | Draw | Basis |
|---|---|---|
| Raspberry Pi 5 board | 800 mA typical active | [Official](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html); no official worst-case figure, 1200 mA used under "stress" as an estimate |
| HackRF Pro | 200 mA idle / 500 mA TX, estimate | No published draw for the Pro; based on HackRF One's official minimum-supply spec of 500 mA at 5V |
| RTL-SDR Blog V3 | 270-280 mA typical; up to ~460 mA with bias tee on | [Official datasheet](https://www.mouser.com/datasheet/2/813/RTL_SDR_Blog_V3_Datasheet-3305974.pdf) |
| Alfa AWUS036ACM | 300 mA RX / 700 mA TX, estimate | No published current figure (TX power only); based on comparable MT7612U-class adapters |
| Proxmark3 Easy | 100 mA typical / 130 mA active | Vendor/reseller spec sheets, not an official project doc |
| Nordic nRF52840 dongle | 20 mA idle / 30 mA active, estimate | No official figure; based on Nordic engineers' own forum replies |
| Raspberry Pi Touch Display 2 | ~540 mA, estimate | No official figure; derived from a Tom's Hardware measured-wattage delta |
| NVMe SSD (on the Geekworm X1001) | ~350-500 mA, estimate | No official figure; typical compact NVMe active-power range |
| Redragon K617 keyboard | 50 mA with its lights off; perhaps 200-400 mA with them bright, estimate | No published figure for this model; the lights are 61 colour LEDs |

## Totals

- **Typical mixed use: about 2.6A** (44% of the X1206's 6A) — comfortable margin.
- **Worst case, HackRF and Alfa both transmitting, everything else active: about 4.1A** (69% of 6A) — still has headroom on the X1206 itself.

**Updated 2026-12-22 for the wiring plan** (two screens, fans, all hub radios and one tool on the panel port): about 3.6A typical and 5.8A worst case of the 6A limit. Turn one screen off when both radios transmit. On 2026-12-23 a third slim fan was added (0.05 A each at most, from Noctua) and the total was rounded up to about 3.65A typical and 5.9A worst. The temperature sensors draw a few mA. **On 2026-12-30** six tools were wired in through a hub that switches each port's power. The two extra hubs add about 0.1 A; the tools share the 0.5 A already counted for the tool port, by the rule that only one switched port is on at a time. Total: about 3.75 A typical and 6.0 A worst, or 5.5 A with one screen off. **Keep the keyboard's lights off or low** (chosen 2026-12-23): they aren't in these totals, and at full brightness they could use up what is left of the 6A. The table by branch is in [wiring.md](wiring.md); the two totals above are for one screen and are superseded.

## The separate, tighter limit

The Pi 5's own USB-A ports share a 1.6A internal budget (only reached with a
genuine 5A/PD-class supply; a 3A supply caps it at 600 mA via
`PSU_MAX_CURRENT`). That budget applies only to devices plugged into the
**Pi's own** USB ports — not to the X1206's two dedicated USB-A outputs,
which draw straight from the shared 6A pool.

This plan already keeps the high-draw radios (Alfa, RTL-SDR, Proxmark3,
nRF52840, LoRa, GPS) on the powered hub, fed from the X1206's own 5V branch,
and only the HackRF Pro and keyboard on the Pi's own ports (about 0.55A) —
comfortably under the 1.6A cap. Don't move a radio onto a direct Pi port
without rechecking this split; it's the actual risk, not the 6A total.

## Sources

- [Raspberry Pi power supply docs](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html)
- [RTL-SDR Blog V3 datasheet](https://www.mouser.com/datasheet/2/813/RTL_SDR_Blog_V3_Datasheet-3305974.pdf)
- [HackRF minimum requirements](https://hackrf.readthedocs.io/en/latest/hackrf_minimum_requirements.html)
- [Tom's Hardware, Touch Display 2 review](https://www.tomshardware.com/raspberry-pi/raspberry-pi-touch-display-2-review-a-touch-of-class)
- [Geekworm X1206 wiki](https://wiki.geekworm.com/X1206)
