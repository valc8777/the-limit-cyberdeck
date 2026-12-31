# Parts list and build notes

> Part of a **theoretical red team tool**: a design on paper, never built or used. For authorized testing and learning only. See the [README](../README.md).

What it is and how it works, on one page: [README.md](../README.md).

A backpack-worn Raspberry Pi 5 field rig: radios, SDR, RFID and hardware-debug tools, a touch screen, a 60% keyboard and a trackpad, in a 3D-printed clamshell case with shoulder straps. Build status: `planned`. Nothing here is recorded as bought.

**Design review 2026-12-21:** a second-model review found the first parts list and layout would not work (hub unpowered on battery, cases too small, too few USB ports). The core-build changes below come from it. Sizes marked "estimate" have not been measured.

Prices and stock were checked on 2026-12-21, and most again on 2026-12-28; re-check before ordering, since stock status changes fast and several items were already out of stock then. A linked price with a stock note was read from the seller page unless marked "listing only" (search result, may be old). Only test networks, devices and cards you own or have permission to test, and only transmit where you are licensed or permitted to.

## Core compute

| Part | What it does | Price |
| --- | --- | --- |
| Raspberry Pi 5 8GB | Main computer | [$175.00](https://www.pishop.us/product/raspberry-pi-5-8gb/), in stock |
| Geekworm X1001 V1.1 SSD board | Connects the NVMe drive. On the [X1206's own list of boards that fit](https://wiki.geekworm.com/X1206), goes over the Active Cooler, and comes with 17 mm spacers, the gap in the model. Takes 2230 to 2280 drives; 5 W at most through its ribbon. Replaces the official M.2 HAT+, which Geekworm doesn't list | [$13.00](https://geekworm.com/products/x1001), 612 in stock (2026-12-28) |
| Raspberry Pi SSD, 256 or 512 GB. Second choice: Samsung 970 EVO Plus | OS, tools, captures. Both are rated as fully working on a Pi 5 in [this list](https://pipci.jeffgeerling.com/). Avoid the drives on [Geekworm's list of ones that fail](https://wiki.geekworm.com/Template:NVMe_SSD_Incompatibility_List), such as WD Blue SN580, WD Black SN770, Corsair MP600 and Kingston NV3 | Official drive: **out of stock** at PiShop, Adafruit, SparkFun, CanaKit and iFixit (2026-12-28). Samsung 970 EVO Plus 250 GB: [$199.99](https://www.newegg.com/p/pl?d=samsung+970+evo+plus+nvme&N=4131) at Newegg, in stock. Cheaper start: run from an official [128 GB microSD card, $37.95](https://www.pishop.us/product/official-raspberry-pi-microsd-card-a2-v30-128gb-blank/), in stock, and add the SSD when prices drop |
| Raspberry Pi Active Cooler | Cooling | [$12.95](https://www.pishop.us/product/raspberry-pi-active-cooler/), in stock |

## Radio

| Part | What it does | Price |
| --- | --- | --- |
| HackRF Pro | 100 kHz-6 GHz transmit and receive, including sub-GHz remotes | [$400.00](https://www.sparkfun.com/hackrf-pro.html): in stock at [Hacker Warehouse](https://hackerwarehouse.com/product/hackrf-pro/) (2026-12-28), backorder at SparkFun |
| RTL-SDR Blog V3 | Second receiver (the V4 is discontinued; a V4L successor exists, not priced) | ~$43, listing only; stock not confirmed |
| ANT500 antenna (folded, stowed in the case, stationary use only) | 75 MHz-1 GHz | [$39.95](https://www.nooelec.com/store/ant500.html), can be ordered (2026-12-28) |
| 1090 MHz ADS-B antenna (modeled as a flat PCB strip under the lid) | Aircraft signals, outside the ANT500 range | [$9.95](https://www.nooelec.com/store/sdr/sdr-addons/1090mhz-ads-b-antenna-5dbi-sma.html), can be ordered (2026-12-28) |
| Antenna bulkhead pigtails: SMA (HackRF), SMA (RTL-SDR), 2x RP-SMA (Alfa, external) | Case-mounted antennas | ~$5 each x4, estimate; no matching listing found |

The model's ANT500 is one antenna, folded and kept inside the case (it extends to about 880 mm, so it's stationary-use only). The Alfa's two antennas are modeled sticking out through the right wall, at the adapter's height; their exact length is unconfirmed (see "Pouch 3D model status").

## Wi-Fi

| Part | What it does | Price |
| --- | --- | --- |
| Alfa AWUS036ACM (MT7612U) | 2.4/5 GHz monitor mode and injection, in-kernel Linux driver | [$46.97](https://store.rokland.com/products/alfa-awus036acm-802-11ac-dual-band-2-4-5-ghz-wifi-usb-adapter), in stock (2026-12-28) |

One radio: add a second adapter only if you need an access point and capture at once.

## Power, screen and case

| Part | What it does | Price |
| --- | --- | --- |
| [Geekworm X1206](https://wiki.geekworm.com/X1206), V2.0 | Battery board under the Pi: 5.1V, up to 6A. Holds all 4x 21700 cells on its underside, so no separate battery bay. Board 108 x 85 mm; about 53 mm tall with the Pi and NVMe board (Geekworm's 3D file) | [$55.00](https://geekworm.com/products/x1206), **39 in stock** (2026-12-28; it was sold out on 2026-12-21). Pick "X1206 V2.0" |
| 4x matched **EVE INR21700/50E** cells, **unprotected** (the board requires it) | Battery, about 73 Wh in total | $5.99 each, in stock at [18650battery.com](https://18650battery.com/products/eve-50e-21700-5000mah-15a-battery) and [IMR Batteries](https://imrbatteries.com/products/eve-50e-21700-5000mah-15a-battery) (2026-12-28); 18650 Battery Store is sold out. Buy all four together. Changed from the Samsung 50E on 2026-12-23: that one can be 70.8 mm long and the holder takes 70.5 mm. Measure the EVE's width too (up to 21.25 mm, holder stated for 21.1) |
| 2x DS18B20 temperature sensors and a 4.7 kOhm resistor | Let the Pi stop charging when the cells are outside 3 to 42 C (`battery_guard/`) | [$3.95 each](https://www.adafruit.com/product/374), in stock (2026-12-28) |
| Self-resetting heat switch, normally closed, opens at about 45 C, at least 5 A at 12 V **DC** | Cuts the 12 V input if the cells get hot while the Pi is off | Cantherm CS704525Y, about CA$8.60 at DigiKey, in stock (2026-12-23). Rated 15 A at 12 V DC. Opens at 45 C give or take 5; closes again about 20 C cooler |
| 12V supply, 5A | Charges and runs the deck: about 3.9 A at worst, so 3 A is too small. Do not also power the Pi's USB-C port | [$17.50](https://www.adafruit.com/product/4880) adjustable 3-12V 5A set to 12V, 25 in stock (2026-12-28). Or Geekworm's own fixed 12V 5A supply (PSU60), $17.00, sold with the X1206 |
| Powered USB 2.0 hub with **5V input** (for example Waveshare USB-HUB-7U) | Fed from the battery board | [$23.99](https://www.waveshare.com/usb-hub-7u.htm?sku=23077), can be ordered (2026-12-28) |
| [UUGear MEGA4](https://thepihut.com/products/mega4-4-port-usb-3-1-ppps-hub-for-raspberry-pi-4) switched USB hub (85 x 56 x 9 mm) | Added 2026-12-30. Plugs into the hub above and gives four more ports that software turns on and off one by one: the tool port, HDMI capture, Panda Wi-Fi and the small hub | £32.30 with UK tax, about $43, in stock at The Pi Hut (2026-12-28). No US shop found; the maker's own shop is out |
| [Adafruit CH334F small 4-port hub](https://www.adafruit.com/product/5997) (31.6 x 20.4 x 4.8 mm) | Added 2026-12-30. Splits one switched port between both nRF52840 dongles, the Tigard and the second Ethernet adapter. Its leads are **soldered on** | $4.95, in stock (2026-12-28) |
| Panel sockets on leads for HDMI and a second Ethernet port, angled USB, USB-C and HDMI plugs, five USB leads to solder | Added 2026-12-30. Bring the new tools' connections to the panel | Not priced |
| 2x Raspberry Pi Touch Display 2, 7" (189.5 x 120 x 15 mm each) | Stacked on the underside of the hinged lid. Buy one first and test with Kali; the second can be added later | [$81.95 each](https://www.pishop.us/product/raspberry-pi-touch-display-2/), in stock |
| Redragon K617 Fizz keyboard (61 keys, 292 x 99 x 36 mm, 0.43 kg), sunk about 14 mm into the deck, 4 mm under the closed lid's far screen | Input. Wired only, so no second battery or radio. USB-C socket on the left end, right-angle plug in the box. Keep its lights off or low: they aren't in the power budget. One shop lists 296 x 106 x 34 mm: measure it before printing | [$44.99](https://redragonshop.com/products/small-mechanical-keyboard) |
| Perixx PERIPAD-501 II trackpad (86 x 75 x 13 mm, 60 g, two buttons, USB) | Pointing, on the right of the tools. Its maker doesn't mention Linux: expect a plain pointer with tap and scroll, and use the touch screens for gestures. Test it before printing its holder | [$24.99](https://perixx.com/products/peripad-501) |
| Enclosure in PETG, 3D-printed clamshell, hinged lid over the keyboard | Housing | $15-50 in filament, estimate |
| 3x Noctua NF-A4x10 5V (3-pin, not the PWM one), 40x40x10 mm, on the right wall, blowing **out**, and one 2-way fan Y-lead | Airflow | $15.95 each at [Newegg](https://www.newegg.com/p/pl?d=noctua+NF-A4x10+5V&N=4131), sold by Noctua, in stock (2026-12-28) |
| Fine nylon mesh behind the air slots | Keeps dust out | Not priced, about $5 |
| 2x [Everbilt 29197](https://www.homedepot.com/p/Everbilt-2-in-Stainless-Steel-Non-Removable-Pin-Narrow-Utility-Hinge-2-Pack-29197/314151585) plain hinges (stainless, 2 x 1.5 in, sold as a pair) with M4 countersunk screws, 2 aluminum backing plates and 2 steel lid side plates | Join the lid to the case. They don't hold it at an angle: fully open (110 degrees) it rests on its two cords, and below upright it falls shut. Replaced the Sugatsune HG-TS15 friction hinges ($27.30 each) on 2026-12-25 for cost | $5.47 the pair, in stock (2026-12-28) |
| 4x stick-on rubber bumpers, 8 mm across, 2.2 mm tall | Soften the lid's landing; they sit in the two latch blocks | Under $5, estimate |
| 2x 2 mm lid cords, about 287 mm between the eyes with the lid at 110 degrees | Hold the lid open at 110 degrees | Under $5, estimate |
| 2x 25 mm webbing straps with buckles, round the closed deck | Keep lid and tray shut while worn; the magnets only line things up | About $10, estimate |
| Standoffs, screws, ties | Assembly | ~$10 |

### Screens: two 7" chosen 2026-12-22

I chose the 7" official Touch Display 2, then two of them, stacked (side by side is too wide). Raspberry Pi's [documentation](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html) lists the Pi 5 as supporting more than one. They use both camera/display ports, so no ribbon-cable camera. Two under Kali, with touch on both, is untested. The bigger options below were considered and are kept for reference:

| Option | Size | Thickness | Price | Note |
| --- | --- | --- | --- | --- |
| 7" Touch Display 2 (**chosen**) | 189.5 x 120 mm | 15 mm (official), as modeled | $81.95, in stock | DSI, no USB port used |
| 10.1" Multicomp Pro HDMI kit | 255 x 174 mm | ~9 mm | [about £142 ex VAT, UK](https://uk.farnell.com/multicomp-pro/touchscreen-10-1/touch-screen-display-10-1-raspberry/dp/3263444) | Thinnest bigger option found; Pi 5 support not individually confirmed |
| 13.3" CrowVi touch (Elecrow) | ~304 x 186 mm | ~10 mm | $124.90 | Largest practical fit in the lid (about 20 mm margin on each side); listed **out of stock**; runs over USB-C, not plain HDMI |
| 13.3" Waveshare FHD (HDMI/USB-C) | ~304 x 186 mm | not found | Not priced | Page says Pi 5/4B compatible |

If a bigger screen is picked, the keyboard sink depth and the screen's resting depth in the lid both need to be re-checked against its real thickness; only the 7" has been checked, in the model.

### Power and ports

The full wiring plan, with every cable, length and fuse, is in [wiring.md](wiring.md) (designed 2026-12-22, last changed 2026-12-30, not built). It also says which tools are wired in and why the rest aren't.

- 12V 5A supply -> 5 A fuse -> heat switch -> X1206 round jack -> Pi 5 (pogo pins) -> NVMe, HackRF, keyboard, trackpad
- X1206 5V output 1 -> 3 A fuse -> hub -> Alfa, RTL-SDR, add-ons. Check the hub does not feed power back into the Pi.
- Hub -> switched hub -> tool port on the panel, HDMI capture, Panda Wi-Fi, and a small hub -> 2x nRF52840, Tigard, second Ethernet (added 2026-12-30). A tap after the 3 A fuse feeds the switched hub.
- **Only one switched port on at a time, 0.5 A at most.** All of them together would draw about 7 A, more than the battery board can give.
- X1206 5V output 2 -> 2 A fuse -> splitter -> two screens, three fans
- GPIO 4 -> two temperature sensors between the cells
- A panel push button on the X1206's button header starts the deck; three quick presses turn it off
- Pi setting: `PSU_MAX_CURRENT=5000`, otherwise USB ports are limited to 600 mA.
- Ports: HackRF and keyboard direct to the Pi, HackRF on a different USB controller from the hub (check with `lsusb -t`). Everything else on the hub.
- Estimate with one screen: about 16W typical, 29W worst case; about 3.5 hours typical on 4x 5Ah cells. A second screen adds about 2.7W (estimate): about 3 hours typical, and the worst case can pass the board's 30.6W, so turn one screen off when both radios transmit. With the 2026-12-30 hubs the worst case is right at the board's 6A limit (about 5.5A with one screen off), shared with the hub output. Detail and sources: [power-budget.md](power-budget.md).

### Safety

- Unprotected cells need care (storage, transport, local rules). Charge between 0 and 45 C. A protected USB-C power bank design is the alternative and has not been worked out.
- Keep the Alfa and HackRF antennas at opposite ends. Do not transmit with another receiver's antenna connected nearby; an attenuator is safer.
- **USB gadget mode (HID/network emulation) needs a USB-C power/data splitter or a power-blocker cable; don't plug a plain cable in.** The X1206 feeds the Pi through its pogo pins, a separate unprotected path to the same 5V rail the USB-C port sits on. Don't also feed 5V in through the Pi 5's own USB-C socket (Geekworm's own wiki is explicit on this). Add a splitter or power-blocker cable (data-only, VBUS pin cut) before using HID or network-gadget mode.

### Check before buying

- SSD board: settled 2026-12-23. Use the Geekworm X1001, which is on the X1206's own list. Nobody has published a test of a particular SSD on this exact stack.
- Only hardware V2.0 of the X1206 takes 9-18V; V1.1 is 5V-only and 12V can damage it. Confirm the revision on arrival.
- X1206's own Debian trixie shutdown script is broken as shipped (the low-battery shutdown call and its `break` are both commented out). The copy with that restored turned out to be wrong too: it treats running on battery as a fault and would shut the deck down about 10 seconds after unplugging. Use [battery_guard/](../battery_guard/battery_guard.py) instead (its rules pass 20 tests with made-up readings; not run on real hardware).
- USB-HUB-7U is 5V input only over its own barrel jack, so it needs an XH2.54-to-barrel adapter cable to run off the X1206.
- HackRF Pro case size and power draw are not published where checked.
- Check the case fits the printer bed; closed outer size is 330 x 260 x 203 mm, so most home printers need it split (see "Case, as modeled" below).

## Pouch: hardware-debug and radio add-ons

Everything below is modeled as a rough box inside the case (sizes from a datasheet or listing where noted; heights are guesses unless a source is given). Limits on cellular work are under Software.

| Part | What it adds | Price | Notes |
| --- | --- | --- | --- |
| FT232H breakout | UART, SPI, I2C, JTAG. Also reads fast serial consoles (1.5 Mbaud) | [$14.95](https://www.adafruit.com/product/2264), **out of stock** at Adafruit (2026-12-28); a search listing shows it in stock at [DigiKey](https://www.digikey.com/en/products/detail/adafruit-industries-llc/2264/5761217) for the same price, not confirmed | — |
| [Tigard](https://www.crowdsupply.com/securinghw/tigard) | Variable-voltage (1.8-5.5V) UART/SPI/I2C/JTAG | ~$39 + shipping per Crowd Supply | The FT232H is 3.3V/5V-tolerant only. Modeled: 46 x 46 mm board (measured from the official KiCad file), 12 mm height estimated from its render, headers included |
| nRF52840 USB dongle x2 | Bluetooth LE advertisement sniffing; second one for Zigbee/Thread with Nordic's 802.15.4 sniffer firmware | ~$17.68 each at DigiKey, listing only | A plain nRF52840 does not follow live BLE connections (see Sonoff row) |
| Proxmark3 Easy | RFID and NFC, on cards and readers you own or are authorized to test | [$89.00](https://dangerousthings.com/products/proxmark3-easy), in stock (2026-12-28), pre-tested with current Iceman firmware | Cheaper clones exist but often ship the wrong flash chip for Iceman firmware; not recommended unless a listing confirms the 512KB chip |
| Pi 5 RTC battery | Correct clock in the field without internet | [$5.50](https://www.pishop.us/product/rtc-battery-for-raspberry-pi-5/), listing only | — |
| USB LoRa board running Meshtastic (candidate: Seeed XIAO ESP32S3 + Wio-SX1262 kit), with a 915 MHz sticker antenna (Molex 105262, 79 x 10 mm, U.FL) inside the front wall | Long-range, low-power LoRa. It had no antenna before 2026-12-23, and must not transmit without one | [$11.99](https://www.seeedstudio.com/Wio-SX1262-with-XIAO-ESP32S3-p-5982.html) for the kit, in stock (2026-12-28); antenna not priced | Modeled at 21 x 17.8 mm; not confirmed as the pick |
| USB Ethernet adapter | Second wired port | $15-20, estimate | — |
| USB GPS | Location tags and accurate time | [$29.95](https://www.adafruit.com/product/4279), 77 in stock (2026-12-28) | — |
| Raspberry Pi Pico 2 H | USB keyboard testing on your own machines | [$6.60](https://www.sparkfun.com/raspberry-pi-pico-2-with-headers.html) at SparkFun, in stock (2026-12-28); out of stock at Adafruit | — |
| Logic analyzer | Decodes board signals | $10-20, estimate | — |
| IR receiver and LED | TV-style remotes | [$5.95](https://www.adafruit.com/product/5990), **out of stock** (2026-12-28) | — |
| [Pomona 5250 SOIC-8 clip](https://www.digikey.co.uk/en/products/detail/pomona-electronics/5250/745102) | Reads flash chips with the FT232H | ~$21.99 at DigiKey, listing only | Needs jumper wires. Modeled: 44 mm open length x 11 mm, 10 mm height estimated; sources disagree on the exact jaw-opening figure |
| [HDMI to USB capture adapter](https://www.adafruit.com/product/4669) | See another computer's screen; type on it with the Pico | $19.95, in stock | — |
| Panda PAU0F (MT7921AU), only for a 6 GHz network | Wi-Fi 6E, or an access point while the Alfa captures | ~$30, not confirmed | Sources disagree on monitor mode and injection |
| USB-C power/data splitter or VBUS-blocker cable | Power and data path that is safe to use with HID or network-gadget mode | Not checked | Required before using HID or network-gadget mode (see Safety above) |
| Sonoff ZBDongle-P (CC2652P) with [Sniffle](https://github.com/nccgroup/Sniffle) firmware | Follows live Bluetooth LE connections across all PHYs, not just advertisements | [$19.90](https://itead.cc/product/sonoff-zigbee-3-0-usb-dongle-plus/), in stock (2026-12-28) | A genuinely different capability from the nRF52840's advertisement sniffing |
| [ACS ACR39U-U1](https://store.gototags.com/acs-acr39u-u1-smart-card-reader) contact smart-card reader | Reads ISO 7816 contact chip cards (SIM, EMV) you own or are authorized to test | $14.56, limited supply (2026-12-28) | Proxmark3 only covers RFID/contactless, a different interface entirely |
| [NanoVNA-H4](https://www.nooelec.com/store/nanovna-h4.html) | Checks antenna SWR/match and cable loss in the field | $134.95, standalone (no PC needed) | Buy from a listed reseller, not a marketplace clone |
| [Cynthion](https://greatscottgadgets.com/cynthion/) | USB 2.0 protocol analysis and device emulation | $209.95 at Adafruit, **out of stock** (2026-12-28) | Modeled in its case, 72 x 60 x 15 mm |
| [Chameleon Ultra](https://hackerwarehouse.com/product/chameleon-ultra/) | Live multi-slot RFID/NFC emulation, on cards and readers you own or are authorized to test | $130.00, **backordered** at HackerWarehouse (2026-12-28) | Proxmark3 Easy only reads/clones |
| [ESPKey](https://www.tindie.com/products/aprbrother/esp-rfid-tool-with-punch-down-connector-option/) | Sniffs/logs the Wiegand bus between a badge reader and its controller you own or are authorized to test | $20.10, **nearly sold out** (1 left on 2026-12-28, none with the punch-down connector) | Modeled: 16 x 20 mm board outline from its KiCad Edge.Cuts layer |
| [Heimakeji AB01 UHF RFID reader](https://www.newegg.com/p/1W7-00T2-02BP3) (desktop USB reader, 860-960 MHz EPC Gen2) | Toll tags, inventory tags, some vehicle fobs you own or are authorized to test | $31.74, in stock | Ships from China, ~2 week lead. A different band from the Proxmark3's LF/HF. Modeled at 105 x 70 x 11 mm, a generic-listing estimate; the exact "AB01" listing gives no size, and the seller also sells unrelated 125 kHz card copiers under the same code — confirm the listing is this UHF reader before buying |
| [JTAGulator](https://store.expliot.io/products/jtagulator) — or self-fab it (CC BY-SA 4.0, Gerbers at [grandideastudio/jtagulator](https://github.com/grandideastudio/jtagulator)) | Auto-discovers unknown JTAG/SWD/UART pinouts on a board you own or are authorized to test | $249.00 assembled, in stock (now made by EXPLIoT) | Self-fab substitute about $40-65 in parts and board fab, but needs real fine-pitch soldering skill and the MCU has long lead times |
| JMDHKK K18+ RF/bug detector | Scans a room for unknown planted wireless transmitters and hidden cameras by their emissions | $66.29, in stock | 3rd-party seller, ships from China, no reviews yet on this listing |
| [ChipWhisperer-Nano](https://www.newae.com/product-page/chipwhisperer-nano) | Hardware power-analysis and fault injection against cryptographic implementations on a chip you own | $60.00, no sold-out banner | — |
| CAN adapter (CANable 2.0), only if you work on cars | Car networks | $35.00, **sold out** (2026-12-28) | — |
| Crazyradio PA, or its successor Crazyradio 2.0 | 2.4 GHz wireless-HID protocol analysis on your own non-Bluetooth keyboards and mice (checking they resist Mousejack-class attacks) | PA: discontinued, selling above old MSRP secondhand. 2.0: price and stock not confirmed | — |
| [SouthOrd PXS-14 pick set](https://clksupplies.com/products/14-piece-polymer-handle-pick-set) | Manual lock picking, on pin-tumbler locks you own or have permission to test | $28.86, in stock | 14 picks and tension wrenches; no practice locks included |
| [Dangerfield MACHINA electric lock pick gun](https://www.lockpickworld.com/products/dangerfield-machina-electric-lock-pick-gun-the-finest-vibro-epg-for-locksmiths-and-lock-pickers) | Motorized kinetic picking, on pin-tumbler locks you own or have permission to test | $274.99, in stock (2026-12-28) | Pin-tumbler cylinders only, doesn't guarantee success against security pins |
| [ConFuzz](https://arxiv.org/abs/2402.09845) research rig: a Xilinx 7-Series/UltraScale(+) FPGA board (e.g. [Digilent Basys 3](https://digilent.com/shop/basys-3-artix-7-fpga-trainer-board-recommended-for-introductory-users/)) + JTAG cable | FPGA configuration-engine bitstream fuzzing research | $165.00 at Digilent (2026-12-28), not the ~$100 listed before; stock not shown | MIT-licensed, released as an IACR TCHES 2024 artifact |
| Jumper wires, test clips, USB serial cable, spare antennas, microSD reader | Basic test gear | Not modeled yet; not priced, estimate $20-40 for a basic kit | — |
| [Mission Darkness non-window Faraday bag](https://mosequipment.com/products/mission-darkness-non-window-faraday-bag-for-phones) | Blocks all radios on a device under test, so it can't connect to anything while you work on it | $23, in stock (phone size) | Not currently modeled or committed to a size; phone, tablet and laptop sizes exist and their published dimensions disagree across retailers — pick and confirm the SKU before buying |

Second nRF52840 dongle's size is the same as the first row above.

## Software

- OS: **Kali Linux ARM64**, checked 2026-12-21 (reasons below). Raspberry Pi OS is the fallback if Kali ever regresses on this board.
- SDR: SDR++, Gqrx, GNU Radio, `hackrf` and `rtl-sdr` packages
- Wi-Fi: aircrack-ng, airgeddon, bettercap, hostapd, hcxdumptool, reaver, [Kismet](https://www.kismetwireless.net/) (one console for Wi-Fi, BLE, Zigbee, rtl_433 and ADS-B sources at once, using the Alfa, RTL-SDR and a second nRF52840 flashed with Nordic's sniffer firmware)
- Bluetooth: tooling for the nRF52840 dongles; [Sniffle](https://github.com/nccgroup/Sniffle) on the Sonoff ZBDongle-P for connection-following
- General: Metasploit, Nmap, Burp Suite, John, hashcat (CPU only; no usable GPU path on the Pi 5's VideoCore VII; send large jobs to a desktop computer)
- Network/AD/web: NetExec, Impacket, Responder, Certipy, hydra, sqlmap, BloodHound, ffuf
- Extra signal decode, no new hardware: `noaa-apt` or SatDump (NOAA weather satellites, WXtoIMG is abandonware, don't use it), OP25 or SDRTrunk (P25/DMR digital trunked radio, DMR support partial/experimental in both; check local scanner/trunked-radio laws before monitoring)
- Cellular: [OCUDU](https://docs.ocudu.org/) (renamed and moved from srsRAN Project in December 2025), with these limits:
  - The HackRF Pro is half-duplex, so it cannot run a base station. That needs a full-duplex radio which isn't part of this design.
  - Receive-only use with a HackRF is unofficial and may not synchronise well; not tested with the Pro.
  - Whether a Pi 5 is fast enough is not checked.
  - **Cellular bands are licensed. Transmit only over cables or inside a shielded box with your own test SIMs, unless you hold a licence.** A full-duplex radio only removes the half-duplex limitation, not this legal one.
- Cellular, older networks: [Osmocom](https://osmocom.org/) tools, planned alongside OCUDU, mainly 2G. Not installed or tested.
  - [gr-gsm](https://github.com/ptrkrysik/gr-gsm/releases/tag/v0.43.0): receive and decode GSM with the RTL-SDR or HackRF. Removed from Kali on 2026-10-12 (it has gone in and out before); run it from a Debian container or build it.
  - OsmocomBB: GSM phone firmware. Needs a specific old phone (such as a Motorola C123), not on this list.
  - Osmocom base station (osmo-trx and the network software): needs a full-duplex radio, like OCUDU. The HackRF cannot run it.
  - Decode only your own phones and test network, and follow the transmit limits above.

ARM64 support checked 2026-12-21.

## Build notes, carried forward from the 2026-12-21 review

- **OS choice: use Kali, not Raspberry Pi OS.** Debian trixie (which Raspberry Pi OS is built on) ships `hackrf` 2024.02.1; the HackRF Pro needs 2026.01.1+. Kali rolling carries 2026.01.3.
- **Keep the Alfa for Wi-Fi monitoring.** Kali does support nexmon on the Pi 5's built-in Wi-Fi, but Kali's own post says injection "is not always stable... depends on device." Don't plan to drop the Alfa for it.
- **FT232H has no level shifting**, 3.3V logic, 5V-tolerant inputs only. The Tigard covers variable-voltage (1.8-5.5V) targets the bare FT232H can't.
- **Test data needs its own encrypted storage.** That isn't in the plan yet.
- **In the 3D model but not in the parts tables above:** a Throwing Star LAN Tap Pro (board 45 x 45 mm; 55 mm case is a listing figure) and a PureThermal 3 thermal camera board (25.8 x 28.9 mm). Add or drop them.
- **Size check 2026-12-22:** the HackRF Pro's board is 120 x 75 mm; its case size is unpublished, so the model uses the HackRF One's 124 x 80 x 18 mm. The Waveshare hub is 138 x 51 x 22.5 mm with its bracket. The RTL-SDR V3's case is 69 x 27 x 13 mm, modeled 98 mm long to allow for its plugs.
- RF noise from the Pi board affecting the RTL-SDR or GPS is plausible from other boards' reports, not confirmed for this one.

## Totals

Redone 2026-12-28 from the prices above, before tax and shipping. They mix pages read, search listings and estimates. **The earlier total of about $2,049 was too low:** it left out the $400 HackRF Pro and undercounted the pouch.

| Group | Total |
| --- | --- |
| Core compute, with the $200 Samsung SSD | about $401 (about $239 starting on a microSD card) |
| Radio, with the HackRF Pro and $20 of pigtails | about $513 |
| Wi-Fi | about $47 |
| Power, two 7" screens, case | about $316 |
| Two extra hubs (added 2026-12-30), without their leads and sockets | about $48 |
| Keyboard, trackpad, hinges | about $75 |
| Fans, sensors, heat switch, cords, bumpers, mesh, straps, screws | about $97 |
| **The deck itself** | **about $1,500** |
| Pouch, everything listed | about $1,840 |
| **Everything, as modeled** | **about $3,340** |

Not in the sums: the leads, plugs and panel sockets for the tools wired in on 2026-12-30, the steel and aluminum plates, the harness materials, the LoRa antenna, the USB-C data splitter, Crazyradio, the LAN tap and the thermal camera.

**Stock on 2026-12-28:** nothing now blocks the deck itself; the X1206 is back. The official SSD is out everywhere checked, so use a microSD card or the Samsung drive. In the pouch, FT232H (at Adafruit), the IR board, Cynthion and CANable are out, Chameleon Ultra is backordered, and ESPKey has one left. Not confirmed: RTL-SDR V3, the K18+ detector and Crazyradio, plus DigiKey and Crowd Supply, whose sites block automated checks (heat switch, nRF52840 dongles, Pomona clip, Tigard).

## Case, as modeled

Modeled in 3D, part by part; the model's text files are in `model/`. As currently built:

- **Footprint:** 330 x 260 mm, outer walls.
- **Main electronics bay:** base at z0-3, open cavity from about z3 to z72 holding the Pi stack, HackRF, hub, RTL-SDR, Alfa, battery bay, and the debug/radio pouch items above. No solid dividers inside. Parts sit on three open frames: the lower and main frames slide out of the back once the screw-on back plate (10x M4) is off, and the keyboard frame lifts out of the top. Frames take 18x M3 screws. Loads not calculated; parts are not yet fastened to the frames.
- **Keyboard tier:** z75-120, holding the sunk keyboard (Redragon K617), trackpad (Perixx PERIPAD-501 II, upright), Tigard, the Proxmark3 (turned a quarter turn on 2026-12-23 to make room), the GPS and the ADS-B strip. The Proxmark3 and the GPS came up here on 2026-12-23: one has to touch cards, the other has to see the sky. The UHF reader and the Pomona clip went down to the lower frame. Both fans sit on the right wall of the main tier, below it.
- **Lid:** a separate part, hinged on the back edge of the case, opening 0-110 degrees. The screen is mounted to its underside, facing the keyboard when closed. The lid adds 3 mm; the two screens hang inside the keyboard tier.
- **Straps:** two shoulder straps, swept along a path checked against a reference body mesh, anchored to the removable back plate, plus a padded hip belt that rises into a shaped lumbar support with a spine channel. Raised 35 mm on 2026-12-23 so the lumbar pad sits on the hollow of the back; check it on your own back.
- **Cover tray:** 330 x 260 x 70 mm, clips over the lid in transit and over the back as a ground stand. The harness packs inside it (calculated with `custom_parts/pack.py`, not tried with real parts: 64.7 mm high in a 67 mm tray, 2.3 mm spare, with the hip wings laid along the middle of the tray. Laid against one side they land on the webbing and it doesn't fit. The foam must lie flat); the lumbar pad and both hip wings must be made removable.
- **Airflow (settled 2026-12-23, after comparing more than 40 options):** three slim Noctua NF-A4x10 5V fans blow **out** through the right wall, which points down when worn. Fresh air comes in through four fields of slanted slots at the far end, beside the Pi, its cells and the Alfa, so the Pi and the cells get the coolest air first. Two 20 mm thick fans came close with everything working, but cope much worse when one stops. Fine mesh behind the slots keeps dust out (not drawn). The end that points up has no air openings, so rain can't fall in. Foam strips fill the gaps at the keyboard's ends.
- **Cooling figures (rough simulation, `custom_parts/air.py`, with the cables and a clean dust mesh in place):** about 28 W of heat with everything on. Every part stays within its limit up to about 29.7 C outside with the lid shut and 26.1 C with it open. Dusty mesh: 28.5 and 25.3. Fans at 70 %: 22.5 and 19.8. One fan stopped, its hole letting air back in: 21.0 and 18.7 at worst. (Rerun 2026-12-30 with the six extra tools wired in.) For comparison, lid open: two thick fans 24.5, or about 10 with one stopped; the first design 19.2. The cables cost about 3 C. The clean-mesh figures come from the last run of the built design and replace all earlier ones (28 and 24 in the model's own notes). Good for ranking options, not for exact temperatures: measure before relying on it. Not counted: heat lost through the case, and sun on the case.

This replaces the two case options (flat slab / clamshell) that were an open question; the clamshell-with-hinge direction was taken. The closed deck is 330 x 260 x 203 mm, or about 273 mm deep with the cover tray clipped on.

## Custom parts

![Main frame, with a screw arm for each holder](images/main-frame.png)

![A typical holder, for the Proxmark3](images/holder-example.png)

Designed 2026-12-22, not printed yet. Scripts, print files and checks are in `custom_parts/` (print files in `print/`, the seven big parts in `print/large/`). All sizes come from `devices.py`: correct a size there, rebuild, and the holder and its frame follow.

- 41 holders on the three frames and the back plate (three hang under the keyboard frame: the 5 V splitter and the two extra hubs), 1 Pi and battery mount, 1 antenna strip clip
- 1 cable cover in two pieces round the keyboard's tools (nine M3 x 20 countersunk screws and inserts)
- 2 aluminum hinge backing plates, 2 steel lid side plates (2.5 mm 304, from the hinge almost to the lid's front edge), 1 two-screen bezel, 1 blank screen panel, 2 ribbon guides, 1 port panel with TPU plugs, 3 fan brackets, 2 latch magnet blocks, 4 cord eyes, 4 aluminum strap plates
- Small parts fit a 256 mm bed. The seven big parts need about 350 mm, or a print service

Three model faults are fixed: lid latch magnets line up, tray magnets are flush, and the HackRF and RTL-SDR have separate antenna holes.

Still open:

- The hinges (Everbilt 29197) have no published drawing. Their hole places are scaled from the shop's photo (good to about 0.5 mm) and the leaf is assumed 1.5 mm thick. Hold a real hinge against the holes before drilling; `PIN` in `custom_parts/layout.py` moves both screw rows
- Port openings use common connector sizes, not chosen parts. The power switch hole is now 12.2 mm, for a push button
- Holders for wired devices have openings for their plugs. The clock battery sticks to the hinge wall, with no holder
- About half of the 41 device sizes are partly or wholly guessed. Measure each device before printing its holder
- **Strength (estimate, `custom_parts/strength.py`; target 2):** back plate 3.4 in a hard jolt (300 N and 140 N on the two top straps), 4.0 worn for weeks, 2.9 lifted by one strap (200 N). Lid with 3 kg (6.6 lb) leaning on its edge: 2.3 and 2.8 in two runs, up from 1.4 before its steel plates were made longer and thicker on 2026-12-28. The tool calls the lid figures estimates, not passes, and a poor print broke early in one run, so **still avoid leaning on the open lid**. Held half open it is well above the target. A poor print could break at about its normal load in some of these. Not calculated: the frames, the heat-set inserts, and the bezel's 1.7 mm centre bar
- Print the back plate and the lid with 6 walls and 40 % infill. The back plate's ten tabs also need twenty M3 x 25 countersunk screws from the outside, with nuts and washers inside: without them the tabs can peel off along the print's layers
- **Weight (estimate, `custom_parts/weight.py`):** about 21.4 lb (9.7 kg) with the tray, 20.1 lb (9.1 kg) without, 24.7 lb (11.2 kg) with the harness. More than a third of it is guessed

## Pouch 3D model status

Status key: **Size** = a size from a maker, retailer or datasheet is recorded (the source is named in the row). **Model** = a STEP file was found and where. "Not found" means the search turned up nothing usable. Sizes are not measured on the actual parts; several heights in the 3D model are visual estimates, not sourced.

| Item | Size | Model | Status |
| --- | --- | --- | --- |
| FT232H breakout | 23 x 38 x 4 mm (retailer listings) | No official/STEP; community OpenSCAD case built to measured dims (`github.com/andimoto/case_adafruit_ft232h`) | Outline only |
| nRF52840 USB dongle (x2) | Nordic dongle: 46 x 15.24 mm; MakerDiary MDK: 42 x 17.78 mm bare PCB, thickness listings disagree | No CAD link found | Size found; board choice open |
| Proxmark3 Easy | 86.6 x 54 mm; 6.2 mm at the thinnest, 15.8 mm with the LF antenna (seller spec sheets). Modeled at 15.8 mm | Community snap-shut case STL, fitted to the board (`printables.com/model/599323-proxmark-3-easy-box`) — a forum thread warns older case models don't match newer PM3 layouts, so check the revision | Model found, fit unconfirmed |
| Pi 5 RTC battery | 20.2 mm coin cell; 2.6-3.3 mm thick | Generic parametric CR1220 holder/retainer on flux.ai (`flux.ai/jharwinbarrozo/generic-coin-cell-holder~w7c` and `.../corynrobinson/generic-coin-cell-retainer~gd`); Harwin S8411-45R (a real CR1220 holder part) also has a manufacturer CAD download | Model found |
| USB LoRa board (Meshtastic) | 21 x 17.8 mm for the Seeed XIAO + Wio-SX1262 candidate | Not found | Modeled; part not confirmed |
| USB Ethernet adapter | 34 x 19 x 19 mm to 71 x 26 x 16 mm, depending on model | Not found | Size found; model not chosen |
| USB GPS | 30 x 30 x 7.9 mm to 50 x 38 x 17.5 mm, depending on model | Not found; checked the VK-172 (u-blox 7, a reasonable candidate) specifically -- no CAD exists for it either | Size found |
| Raspberry Pi Pico 2 H | — | Official STEP, confirmed; imports at 21.0 x 52.3 x 3.7 mm | Model confirmed |
| Logic analyzer | 54.7 x 27.4 x 14.1 mm (SparkFun); other sellers 50-55 mm long | Not found; these clones are typically sold bare-board, case-less (the real Saleae Logic has its own CNC aluminum case, not applicable here). One unverified lead, not opened: `makerworld.com/models/1945526` | Size found |
| IR receiver and LED | 25.3 x 17.7 x 7.1 mm | Not found | Size found |
| Pomona 5250 SOIC-8 clip | 44 mm length x 11 mm open width (sources disagree on the width); modeled at 10 mm height, a guess | Not found | Modeled, height unconfirmed |
| HDMI to USB capture adapter | 65 x 30 x 15 mm | Found for a specific brand, not the generic unit modeled here: Ugreen 2K HDMI capture card holder with STEP files (`printables.com/model/1788860`) -- only use if that's the actual unit bought | Size found; model found for one specific brand |
| Panda PAU0F | About 70 x 25 x 21 mm | Not found -- only an SMA-antenna adapter accessory for it turned up (`printables.com/model/1905796`), not the dongle body | Size found, approximate |
| USB-C splitter / VBUS blocker | 16 x 11 x 6 mm to 33 x 28 x 11.5 mm, depending on type | Not found | Size found; type not chosen |
| Sonoff ZBDongle-P | 87 x 25.5 x 13.5 mm; antenna 108 mm extra | Not found standalone -- only combo mounts that embed it alongside other hardware (e.g. a Pi-Zero-charger combo mount) | Size found |
| ACS ACR39U-U1 | 72.2 x 69.0 x 14.5 mm, confirmed in the maker's [January 2025 datasheet](https://acs.com.hk/download-manual/8475/TSP-ACR39U-2.05-EN.pdf); the reseller's 21.5 mm width is wrong | Not found | Size confirmed |
| NanoVNA-H4 | 133 x 75 x 18 mm (another source: 140 x 88 x 23 mm) | Community case built specifically for the H4 (`makerworld.com/en/models/2716462-nanovna-h4-litevna-case`) -- a separate "NanoVNA-H Box, Rugged" result is for the plain H, wrong variant, skip it | Model found, size still conflicting |
| Cynthion | 72 x 60 x 15 mm in its [current case](https://greatscottgadgets.com/2023/06-30-updated-cynthion-enclosure/); bare board 56 x 56 mm | No STEP | Modeled in its case |
| Chameleon Ultra | Not found | Not found | Pending |
| Tigard | 46 x 46 mm board, measured from the official KiCad file | No whole-board STEP; repo has only component-level connector models | Modeled from the measured outline |
| ESPKey | 16 x 20 mm board outline, from its KiCad Edge.Cuts layer | No STEP | Outline exported, modeled |
| Heimakeji AB01 UHF RFID reader | Not found for this exact listing; modeled at 105 x 70 x 11 mm from a generic UHF desktop reader | Not found | Modeled, size is a generic estimate |
| JTAGulator | 152.5 x 57.7 x 13.4 mm | No STEP; the official project site publishes DXF files for its acrylic case (an authoritative 2D outline) | Outline only |
| JMDHKK K18+ RF detector | 117 x 56 x 20 mm | Not found (checked GrabCAD; no hits for "K18"/JMDHKK) | Size found |
| Mission Darkness Faraday bag | SKU/size conflict resolved, not a sourcing error -- these are genuinely different products: the phone-sleeve style (MDFB-PS / MDFB-DSPS "Dry Shield") is 19 x 10.2 x 1.3 cm; the non-window bag (MDFB-S-NW) is 24.1 x 14 cm. Pick which one is wanted. | Not found (soft goods; unlikely any CAD exists) | Not modeled; pick the SKU first |
| ChipWhisperer-Nano | Not found | No 3D file found | Pending |
| Crazyradio PA / 2.0 | 58 x 16 x 6.5 mm (Bitcraze datasheet, with connectors) | Community printable case, originally from Thingiverse (`stlfinder.com/model/crazyradio-housing-FEgdzVFM/219735`, support files on Youmagine) -- unconfirmed whether it fits the PA variant or just the original Crazyradio | Outline/model found, variant fit unconfirmed |
| CAN adapter (CANable 2.0) | Not found for 2.0 (CANable Pro is 54 x 16 mm, a different board) | Not found | Pending |
| SouthOrd PXS-14 pick set | Case 152 x 57 mm (CLK Supplies listing); 20 mm thickness from a review | Not found | Modeled |
| Dangerfield MACHINA pick gun | 215 mm long, 33.5-35 mm diameter (Lock Pick World). Needle travel 0-8 mm | Not found (checked Cults3D, CGTrader, Printables, Thingiverse, GrabCAD under several name variants) | Partly checked |
| ConFuzz + Basys 3 FPGA board | 4.8 x 2.8 in (122 x 71 mm), Digilent datasheet; height not found | Digilent may have a STEP, not checked | Modeled |
| Test gear bundle | Not applicable | Not applicable | Not modeled; no single part to size |

Already found, from the layout work: RTL-SDR Blog V3 (GrabCAD STEP, not downloaded). HackRF One (GrabCAD STEP, a One, not the Pro). Alfa AWUS036ACM (datasheet box only, 62 x 85.3 x 24 mm).

## Makers' 3D files, not included

This project holds only its own shapes. Makers' files were used to check sizes, and aren't copied here. Get them from:

| Part | Where |
|---|---|
| Raspberry Pi 5, Pico, Touch Display 2 | Raspberry Pi's documentation: [boards](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html), [display](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html) |
| X1206 battery board | [Geekworm wiki](https://wiki.geekworm.com/X1206) |
| HackRF Pro board | [Great Scott Gadgets, hackrf](https://github.com/greatscottgadgets/hackrf) |
| Cynthion board | [Great Scott Gadgets, cynthion-hardware](https://github.com/greatscottgadgets/cynthion-hardware) |
| nRF52840 dongle | [Nordic's product page](https://www.nordicsemi.com/Products/Development-hardware/nRF52840-Dongle), under hardware files |
| Tigard board | [tigard-tools/tigard](https://github.com/tigard-tools/tigard) |
| Figure used to fit the harness | "Low Poly Male Base Mesh" by Shingox, CC0, on [OpenGameArt](https://opengameart.org/content/low-poly-male-base-mesh) |

## Sources

- [HackRF Pro, SparkFun](https://www.sparkfun.com/hackrf-pro.html)
- [RTL-SDR V3 vs V4](https://gophertrunk.org/rtl-sdr-blog-v3-vs-v4/)
- [ANT500, Great Scott Gadgets](https://greatscottgadgets.com/ant500/)
- [M.2 HAT+, SparkFun](https://www.sparkfun.com/raspberry-pi-m-2-hat.html)
- [Geekworm X1206](https://wiki.geekworm.com/X1206)
- [Touch Display 2](https://www.raspberrypi.com/documentation/accessories/touch-display-2.html)
- [Pi 5 USB power](https://pip-assets.raspberrypi.com/categories/685-app-notes-guides-whitepapers/documents/RP-009856-WP-1-USB%20Power%20delivery%20on%20Raspberry%20Pi%205.pdf)
- [Tigard board and KiCad files](https://github.com/tigard-tools/tigard)
