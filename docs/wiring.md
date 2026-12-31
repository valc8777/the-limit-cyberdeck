# Cyberdeck wiring

> Part of a **theoretical red team tool**: a design on paper, never built or used. For authorized testing and learning only. See the [README](../README.md).

Designed 2026-12-22, revised 2026-12-23 after a review of every part, and on 2026-12-30 to wire in six more tools. Nothing here has been built or measured on a bench. Have someone who knows lithium batteries and low-voltage wiring check it before the cells go in.

The routes are in the 3D model as colored cables: red power, blue USB, yellow antennas, green Ethernet, white screen ribbons. They come from [custom_parts/wiring.py](../custom_parts/wiring.py); correct a socket there and rerun it, and the routes and lengths follow. Cables run straight with square corners, side by side where they share a path, and out of sight under the keyboard and tools where there is room. The 5 V splitter hangs under the keyboard frame, above the battery board; the switched hub and the small hub hang under the same frame, to its right.

## How it connects

```
12 V 5 A supply -> panel jack -> 5 A fuse -> heat switch on a cell (45 C, opens when hot)
                     -> battery board (X1206 V2.0, four 21700 cells)
                                               |- pins under the Pi -> Pi 5 -> SSD
                                               |     |- blue USB 1 -> HackRF
                                               |     |- blue USB 2 -> hub (data)
                                               |     |- USB 2.0 -> keyboard, trackpad
                                               |     |- Ethernet -> panel
                                               |     |- two ribbons -> two screens
                                               |     |- GPIO 4 -> two temperature sensors between the cells
                                               |- 5 V Out 1 -> 3 A fuse -> hub power
                                               |     hub -> Alfa, RTL-SDR, Proxmark3, Sonoff, GPS, LoRa (-> sticker antenna)
                                               |     |- also feeds the switched hub's own 5 V input
                                               |     hub -> switched hub (MEGA4: software turns each port's power on and off)
                                               |           |- port 1 -> HDMI capture <- panel HDMI
                                               |           |- port 2 -> small hub -> nRF52840 no. 1, nRF52840 no. 2, Tigard, second Ethernet <- panel Ethernet 2
                                               |           |- port 3 -> panel USB-C (tool port)
                                               |           |- port 4 -> Panda Wi-Fi
                                               |- 5 V Out 2 -> 2 A fuse -> 5 V splitter -> two screens, three fans
                                               |- power button header -> panel button
```

Everything not listed is used one at a time: plug it into the panel's USB-C tool port, or carry it as a standalone tool.

![Side panel: power, button, USB-C, HDMI, two Ethernet, two antennas](images/port-panel.png)

## Which tools are wired in, and why

Wired on 2026-12-30, because each adds to something the deck already does and works from inside the case:

| Tool | What it adds | Where its other end is |
|---|---|---|
| nRF52840 dongle no. 1 | Bluetooth LE advertisements, while the Sonoff follows one connection | Radio, inside the case |
| nRF52840 dongle no. 2 | Zigbee and Thread | Radio, inside the case |
| Panda PAU0F | A second Wi-Fi radio, with 6 GHz | Radio, inside the case |
| USB Ethernet adapter | A second wired network port | Second Ethernet socket on the panel |
| HDMI capture | Another computer's screen in a window | HDMI socket on the panel |
| Tigard | Circuit boards: UART, SPI, I2C, JTAG | Its headers, beside the keyboard, reached with the lid open |

Left on the tool port, and why:

- **Needs your hands on its probes or target:** FT232H (the Tigard covers most of the same jobs), logic analyzer, JTAGulator, ChipWhisperer-Nano, Basys 3, CANable, Cynthion, Pomona clip, thermal camera, Pico 2 (its USB goes to the computer under test).
- **Has to be carried to the card or cable:** Chameleon Ultra, ACR39U, NanoVNA, UHF reader (its size and listing aren't confirmed either).
- **No link to a computer, or its own Wi-Fi:** K18+ detector, LAN tap, lock picks, pick gun, Faraday bag, ESPKey.
- **Adds little:** Crazyradio 2.0 uses the same chip as the nRF52840 dongles. The infrared board needs a window in the wall, and is out of stock.

## Cables

Lengths include slack for plugging in and for sliding a frame out.

| No. | From | To | Cable | Shortest length to buy or make |
|---|---|---|---|---|
| P1 | Port panel, power jack | Battery board, round jack | 2-core 18 AWG, 5.5 x 2.1 mm panel jack to 5.5 x 2.1 mm plug, 5 A fuse | 280 mm |
| P2 | Battery board, 5 V Out 1 | Hub, power jack | 2-core 22 AWG, XH2.54 to 5 V barrel plug, 3 A fuse | 210 mm |
| P3 | Battery board, 5 V Out 2 | 5 V splitter | 2-core 22 AWG, XH2.54 to the 5 V splitter, 2 A fuse | 110 mm |
| P4 | 5 V splitter | Fan 1, middle of the right wall | Fan lead with its 300 mm extension | 380 mm |
| P5 | 5 V splitter | Fan 2, by the hinge | Fan lead with its 300 mm extension | 390 mm |
| P10 | Fan 1's Y-lead | Fan 3, toward the front of the right wall | Second leg of a 2-way fan Y-lead, plugged in at fan 1 | 140 mm |
| P8 | 5 V splitter | Near screen | Screen power lead, lengthened | 440 mm |
| P9 | 5 V splitter | Far screen | Screen power lead, lengthened | 540 mm |
| P6 | Battery board, power button header (PSW) | Port panel button | 2-core 26 AWG, XH2.54 to push button | 350 mm |
| P7 | Pi, clock battery socket (J5) | Clock battery on the hinge wall | The battery's own lead, or a 2-pin JST-SH extension | 110 mm |
| U1 | Pi, upper blue USB | HackRF | USB-A to USB-C, USB 2.0 | 290 mm |
| U2 | Pi, lower blue USB | Hub, uplink | USB-A to USB-B | 340 mm |
| U3 | Pi, upper USB 2.0 | Keyboard, socket on its left end | USB-A to right-angle USB-C | 240 mm |
| U4 | Pi, lower USB 2.0 | Trackpad | The trackpad's own lead (1.6 m), shortened or coiled | 590 mm |
| U5 | Hub | Alfa Wi-Fi | USB-A extension, right-angle at the hub | 280 mm |
| U6 | Hub | Sonoff | USB-A extension, right-angle at the hub | 440 mm |
| U7 | Hub | GPS | USB-A to the GPS's plug, right-angle at the hub | 470 mm |
| U8 | Hub | LoRa | USB-A to USB-C, right-angle at the hub | 510 mm |
| U9 | Hub | Proxmark3 | USB-A to micro-USB, right-angle at both ends | 390 mm |
| U10 | Hub | RTL-SDR | USB-A extension, right-angle at the hub | 340 mm |
| U11 | Switched hub, port 3 | Port panel USB-C (tool port) | USB-A to panel USB-C socket, down-angle at the switched hub | 440 mm |
| A1 | Alfa, side socket | Port panel, upper or lower Wi-Fi socket | RG316, RP-SMA to RP-SMA panel socket | 270 mm |
| A2 | Alfa, other side socket | Port panel, the other Wi-Fi socket | RG316, RP-SMA to RP-SMA panel socket | 370 mm |
| A3 | HackRF | Right wall, HackRF socket | RG316, SMA to SMA panel socket, right-angle at both ends | 120 mm |
| A4 | RTL-SDR | Right wall, RTL-SDR socket | RG316, SMA to SMA panel socket | 250 mm |
| A5 | ADS-B strip antenna | Parked beside the RTL-SDR's wall socket | RG316, SMA to SMA | 200 mm |
| A6 | LoRa, antenna socket | Sticker antenna inside the front wall | The antenna's own thin lead, U.FL | 120 mm |
| D1 | Pi Ethernet | Port panel Ethernet | Slim Cat 6 lead to panel socket, side exit at the panel | 140 mm |
| D2 | Pi, display socket nearer the hinge | Near screen | Official Pi 5 display cable, Standard to Mini | 500 mm |
| D3 | Pi, the other display socket | Far screen | Same | 500 mm |
| D4 | HDMI capture, HDMI in | Port panel HDMI | Slim HDMI lead to panel socket, right-angle at the adapter | 330 mm |
| D5 | Second Ethernet adapter, network socket | Port panel, second Ethernet | Slim Cat 6 lead to panel socket, side exit at the panel | 420 mm |
| P11 | Splice in P2, beside the hub's power plug | Switched hub, USB-C power | 2-core 22 AWG, spliced into P2 after its fuse, to a right-angle USB-C power plug | 260 mm |
| T1 | Two temperature sensors between the cells | Pi, GPIO 4, 3.3 V and ground | 3-core 28 AWG from both DS18B20 sensors, with a 4.7 kOhm resistor from data to 3.3 V | 210 mm |
| T2 | Splice in the plus wire of P1, beside the board's jack | Heat switch under the cell by the hinge | 2-core 18 AWG: the plus wire goes to the heat switch and back, with insulated 6.3 mm push-on terminals | 220 mm |
| U12 | Hub | Switched hub, uplink | USB-A extension, right-angle at the hub | 440 mm |
| U13 | Switched hub, port 2 | Small hub, uplink | USB-A plug lead, down-angle, soldered to the small hub | 240 mm |
| U14 | Switched hub, port 1 | HDMI capture, USB | USB-A extension, down-angle at the hub, right-angle at the adapter | 200 mm |
| U15 | Switched hub, port 4 | Panda Wi-Fi | USB-A extension, right-angle at both ends | 120 mm |
| U16 | Small hub, lead 1 | nRF52840 no. 1 | USB-A socket lead, soldered to the small hub | 550 mm |
| U17 | Small hub, lead 2 | nRF52840 no. 2 | USB-A socket lead, soldered to the small hub | 520 mm |
| U18 | Small hub, lead 3 | Tigard | USB-C right-angle plug lead, soldered to the small hub | 140 mm |
| U19 | Small hub, lead 4 | Second Ethernet adapter, USB | The adapter's own lead, or a USB-A socket lead, soldered to the small hub | 250 mm |

Also needed: the switched hub (UUGear MEGA4), the small hub (Adafruit CH334F 4-port, product 5997; its five leads are soldered on), four angled USB-A plugs and a right-angle USB-C power plug at the switched hub, a right-angle HDMI plug and USB plug at the capture adapter, panel sockets for HDMI and the second Ethernet, seven right-angle USB-A adapters or cables at the hub (its ports point up and straight plugs would hit the keyboard), right-angle ends on the HackRF antenna lead (both), an Ethernet lead or panel socket with a side exit, two 5-way lever connectors for the 5 V splitter, three inline fuse holders, a 12 mm momentary push button, and cable ties.

## Current

Limits: the battery board gives 6 A at 5.1 V in total. The Pi's four USB ports share 1.6 A. Per-part figures and sources are in [power-budget.md](power-budget.md); figures marked * are estimates made here.

| Branch | Typical | Worst | Fuse and wire |
|---|---|---|---|
| Pi, SSD, HackRF, keyboard, trackpad* | 1.5 A | 2.4 A | Through the board's pins, no fuse |
| Hub: Alfa, RTL-SDR, Proxmark3, Sonoff*, GPS*, LoRa*, the two extra hubs*, and 0.5 A of switched tools* | 1.0 A | 2.3 A | 3 A, 22 AWG |
| Splitter: two screens, three fans (0.05 A each at most) | 1.25 A | 1.3 A | 2 A, 22 AWG |
| **Total at 5 V** | **3.75 A** | **6.0 A of 6 A** | |
| 12 V input while charging flat cells | | about 3.9 A | 5 A, 18 AWG |

The worst case leaves **no margin**, so two rules hold:

- **Turn one screen off when both radios transmit.** That brings the worst case down to about 5.5 A.
- **Never have more than 0.5 A of switched tools on at once**, counting whatever is in the tool port. Everything on together would draw about 7 A*, more than the board can give.

| Switched hub port | Draw when on* |
|---|---|
| 1, HDMI capture | 0.25 A |
| 2, small hub: two nRF52840 (0.03 A each), Tigard 0.1 A, Ethernet 0.2 A | 0.36 A |
| 3, tool port | up to 0.5 A |
| 4, Panda Wi-Fi | up to 0.5 A |

So one port at a time. The hub's own 0.064 A is the maker's figure; the others are estimates. Measure each one with a USB meter.

 Current through the Pi's own USB ports is at most about 0.65 A.

## Rules

- Never power the Pi through its own USB-C socket while it sits on the battery board.
- Check that the board is marked V2.0 before connecting 12 V. V1.1 takes 5 V only.
- Put each fuse close to where the power starts: the 5 A one at the panel jack, the other two at the battery board.
- The 12 V feed uses the board's round jack. Its small white 12 V socket is a type normally rated for about 3 A.
- With the hub powered but its data cable unplugged from the Pi, check with a meter that the data cable's plug carries no 5 V.
- Set `PSU_MAX_CURRENT=5000` and `usb_max_current_enable=1`, or the Pi limits its USB ports to 0.6 A in total.
- Check with `lsusb -t` that the HackRF and the hub are on different controllers.
- Switched hub: all four ports are on when power arrives. Set the Pi to turn them off as it starts, then switch on what you need, with [uhubctl](https://github.com/mvp/uhubctl), which lists this hub. The start-up script isn't written yet.
- P11 taps P2 after its 3 A fuse, so one fuse covers both hubs. Solder and insulate the splice.
- Feeding the switched hub's 5 V input must not push power back into the first hub or the Pi. Its maker says it doesn't; check with a meter as above.
- Keep GPIO 2, 3, 6 and 16 free; the battery board uses them. GPIO 4 is for the temperature sensors.
- One press of the panel button starts the deck; three quick presses switch it off. Shut the Pi down first.
- Never transmit without an antenna or a dummy load connected. That includes the LoRa board: fit its sticker antenna before it is powered.
- Clip a ferrite ring on the HackRF, hub and SSD-side cables. USB 3 raises radio noise around 2.4 GHz, which is why the HackRF is on a USB 2.0 cable.

## Battery safety

The battery board has no temperature sensor and its maker states no low-voltage cut-off, so the deck adds three layers. None has been tested on real parts.

1. **Sensors and software.** Two DS18B20 sensors sit in the grooves between the cells. [battery_guard](../battery_guard/battery_guard.py) allows charging only while both read 3 to 42 C (the makers' limits are 0 and 45), warns at 50 C, and shuts the Pi down below 3.20 V or at 57 C. Add `dtoverlay=w1-gpio` to `/boot/firmware/config.txt`; one 4.7 kOhm resistor between data and 3.3 V serves both sensors.
2. **A heat switch in the 12 V lead.** The software can't help while the Pi is off, and the board can still charge then. A Cantherm CS704525Y sits with its metal cap against the cell by the hinge, held with aluminum tape, in the plus wire only (T2). Rated 15 A at 12 V DC. It opens at 45 C give or take 5, and closes by itself about 20 C cooler, so on a warm day charging can stay off for a long time after it trips. Push-on 6.3 mm terminals, insulated. Its contact can add up to 0.05 ohm: if it feels warm at full charge, change it.
3. **Cells that fit.** Buy four matched **EVE INR21700/50E**, the type the board's maker recommends. The Samsung 50E can be 70.8 mm long and the holder takes 70.5 mm. The EVE is up to 21.25 mm across and the holder is stated for 21.1 mm: measure before pushing one in.

Don't use the board maker's own shutdown script. It counts running on battery as a fault and would switch the deck off within about 10 seconds of unplugging it.

## Taking it apart

Shut down, unplug the 12 V supply, take the cells out, then:

- **First, the cable cover:** nine countersunk screws; lift both pieces straight up. The keyboard's and trackpad's plugs are under it, so do this before removing either one
- **Keyboard frame up:** the two lid cords, then U3, U4, U7, U9, P3, P4, P5, P8, P9, P10, A5, and for the hubs under it P11, U11, U12, U14, U15, U16, U17, U19
- **Lower frame down:** U8, U16, U17, A6 (peel the sticker antenna's lead free)
- **Main frame down (after the lower frame):** P1, P3, P6, P7, P11, T1, T2, U3, U4, U12, U14, U15, U19, A1 to A4, D1, D4, D5, and both ribbons at the Pi
- **Lid off:** both lid cords, both ribbons and both screen power leads, at the screens

Both fans blow **out of** the case: the side with the struts and the name faces the grille in the wall. (Until 2026-12-23 they blew in.) Tie cables to the open frame bars, and keep them out of the space straight in front of the fans. Leave the slack loops loose.

## Ribbons

Each ribbon leaves the Pi, folds over the left edge of the SSD board, crosses above it, goes up through the guide by the hinge, and runs behind its screen. The runs are about 450 mm to the far screen and 370 mm to the near one. Opening the lid pulls about 15 mm more through the guide, so leave a loose loop above the SSD board. Folds must be flat 45 degree folds, made once.

## Measure before buying or printing

- Keyboard (Redragon K617): its outside size, since one shop lists 296 x 106 x 34 mm and the model uses the maker's 292 x 99 x 36; and where the socket sits on its left end
- Trackpad (Perixx PERIPAD-501 II): where its lead leaves the right-hand end. The model takes this from photos
- Hub: size of its 5 V power plug, and where its sockets sit
- Switched hub: where its sockets sit (read off a photo here), and the length of its own USB plug
- HDMI capture, Panda, USB Ethernet and Tigard: which end each socket is on, and its size
- Alfa: whether its 62 mm width includes the antenna sockets
- Cells: length and width against the holder, before the first one goes in
- Proxmark3, GPS, LoRa and strip antenna: which end the socket is on, and its type
- Screens: which way the ribbon and power sockets face, and their power plug
- 5 V splitter: lever connectors of the type drawn take wire of 24 AWG and thicker; fan leads may need a crimped sleeve
- Two screens at once is supported by Raspberry Pi's documentation but hasn't been tried with Kali

## Sources

- [Geekworm X1206](https://wiki.geekworm.com/X1206) and its [hardware page](https://wiki.geekworm.com/X1206_Hardware)
- [Raspberry Pi display cable](https://www.raspberrypi.com/products/display-cable/)
- [Raspberry Pi Touch Display 2](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html)
- [Raspberry Pi 5 USB power paper](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf)
- [UUGear MEGA4](https://thepihut.com/products/mega4-4-port-usb-3-1-ppps-hub-for-raspberry-pi-4) and [Adafruit CH334F 4-port hub](https://www.adafruit.com/product/5997)
- [Waveshare USB-HUB-7U](https://www.waveshare.com/usb-hub-7u.htm?sku=23077)
