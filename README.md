# The Limit

A theoretical red team tool: the design of a backpack computer for authorized security testing, built around a Raspberry Pi 5.

> **This is a theoretical red team tool.** It exists only as a design study and a 3D model. No working device exists, and it has never been used on anything. Red teaming means testing security with the owner's written permission; this design is meant for that and for learning, nothing else.

**Status: Design** (2026-12-30). Nothing is bought, printed, wired or measured. Sizes come from a 3D model and makers' listings; cooling, strength and weight are calculated and partly guessed.

![The deck with its lid open, from four sides](docs/images/deck-open.png)

## What it does

On paper, it:

- Opens like a clamshell: two 7 inch touch screens in the lid, a small keyboard and a trackpad below.
- Holds about 40 radios and test tools. 13 are wired in; the rest plug into one port on the side or work on their own.
- Receives and sends radio, tests Wi-Fi and wired networks, reads contactless cards and debugs circuit boards.
- Is worn as a backpack, and stands flat on its harness cover on the ground.

If anyone ever builds it: use it only on networks, devices, cards and locks you own or have written permission to test, and transmit only where you are licensed or allowed to. Jammers, GPS spoofing, covert implants and hidden microphones were left out on purpose.

## How it works

1. **Power:** four 21700 cells on a battery board under the Pi, charged from a 12 V supply. Fuses on each branch, and a heat switch that cuts charging.
2. **First USB hub:** the everyday radios, fed straight from the battery board.
3. **Switched hub:** software turns each port on and off. It feeds the tool port, HDMI capture, a second Wi-Fi radio, and a small hub with two nRF52840 dongles, a Tigard and a second Ethernet port.
4. **Frames:** tools sit in printed holders on three open frames. Two slide out of the back, one lifts out of the top.
5. **Cooling:** three slim fans blow out of the side that points down when worn.

More detail: [wiring](docs/wiring.md), [power](docs/power-budget.md), [parts and prices](docs/parts-list.md), [design log](docs/design-log.md).

## Main facts

| | |
|---|---|
| Closed size | 330 x 260 x 203 mm (13 x 10.2 x 8 in) |
| Weight | about 20 lb, 25 lb with cover and harness; more than a third is guessed |
| Battery | about 73 Wh: roughly 3 hours of normal use, on paper |
| Power | about 3.75 A typical, 6.0 A worst case, which is the battery board's limit |
| Cooling | in a rough simulation, fine up to about 29 C (84 F) outside with the lid shut, 26 C (79 F) open |
| Cost | about $1,500 for the deck, $3,340 with every tool; some parts have no price yet |

## Problems solved

These are solved on paper only.

- **More tools than USB ports or power:** a second hub switches its ports by software, so only what is in use draws power.
- **A lid that failed when leaned on:** the steel plates beside the screens stopped short. Longer, thicker ones raised the estimate from 1.4 to between 2.3 and 2.8, against a target of 2.
- **One dead fan overheating everything:** three slim fans cope better than two thick ones.
- **A shutdown script that did the opposite:** the battery board's script would have switched the deck off seconds after unplugging it. [battery_guard](battery_guard/) replaces it.

## What isn't done yet

- Measuring real parts. About half of the 41 holder sizes are partly or wholly guessed.
- The start-up script that turns the switched ports off. Until then, all four come on with the power.
- Checking that the hubs don't push power back into the Pi.
- Strength of the frames and screw inserts.
- Buying, printing, wiring and testing everything.

## Setup

There is nothing to run on a finished deck yet. To rebuild the model, `custom_parts/layout.py --update model` rewrites the parts it makes. The scripts that build, check or export shapes need the command-line tool of Anthropic's 3D Builds, which isn't included; set `CAD_CLI` to it. `print/` has ready-made files.

## Tests

- `cd battery_guard && python3 -m unittest test_battery_guard`: 20 tests with made-up battery readings pass.
- `custom_parts/check.py` on the 3D model: nothing touches inside with the lid from shut to 110 degrees, the frames slide out, and 206 screws line up. The harness is left out of that check: its straps are drawn 2 to 4 mm into the back plate where they bolt on.

## Safety

- The cells have no protection of their own. Have someone who knows lithium batteries check the battery, charging wiring and fuses before the cells go in.
- **Only one switched port on at a time**, 0.5 A at most. All of them together would overload the battery board.
- Avoid leaning on the open lid, and hang a test weight on the straps before wearing it.
- Have someone qualified check the whole design before anything is built, above all the battery, the charging wiring and the loads on the straps.

## Files here

| Path | What |
|---|---|
| `docs/` | Wiring, power, parts list, design log |
| `model/` | The 3D model as text (Partdown) |
| `print/` | Print files (STL) and the whole deck as one STEP file. The seven parts in `print/large/` need a 350 mm printer |
| `custom_parts/` | Scripts that make the holders, frames and cables, and check them |
| `battery_guard/` | Stops charging when the cells are too hot or cold, and shuts the deck down safely |

Left out: the figure used to fit the harness and makers' own 3D files. [Where to get them](docs/parts-list.md#makers-3d-files-not-included).

## License

[MIT](LICENSE)
