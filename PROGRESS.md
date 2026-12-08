# PROGRESS

Updated: 2026-12-08

## Tech stack

- Markdown documents plus Klipper `.cfg` files. No application code, build
  step, package manager or test suite yet.
- Nothing is installed or run from this tree. Klipper checks run against a
  separate Klipper checkout (`KLIPPER_DIR`), not against this repository.

## Scope

Klipper config, wiring notes and build record for one machine: a stock Sovol
SV08 converted to a 5-tool Stealthchanger. The full part list and the open
questions are in `docs/build.md`.

## What works

- Repository `CNCTrix/sovol-sv08-stealthchanger` exists on GitHub, private,
  default branch `main`, with GPL-3.0.
- `AGENTS.md` comes from `AGENTS-TEMPLATE.md` in `CNCTrix/CNCTrix`, with every
  placeholder replaced. `.gitignore` matches the shared CNCTrix one.
- `config/printer.cfg` starts from the Rappetor mainline `printer.cfg`. The
  mainboard motion, the four Z motors, `[quad_gantry_level]`, the bed and the
  fans are kept. The stock `extra_mcu` and every pin on it are removed, because
  five EBB36 boards replace the stock toolhead board. It is checked for
  duplicate sections (34, none) and for tab characters (none). No Klipper has
  parsed it.
- The mainline config uses `quad_gantry_level` with four Z steppers, not
  `z_tilt`. So QGL is the right section for this gantry.
- `docs/build.md` holds the build specification. Decided by the user:
  - the stock SV08 mainboard stays and is the main MCU; only the CB1 and eMMC
    go;
  - Pi 5 with a 2.5" SSD is the host, linked to the mainboard by USB;
  - stock SV08 supply for main power, LRS-350-24 for the Hexa Distro Fusion;
  - Hexa in a backpack position, feeding five EBB36 V1.2 toolboards by CAN;
  - one Cartographer V4, USB version, on the Fysetc CNC Shuttle, so it is not
    a CAN node;
  - the Cartographer is the Z probe: Z offset, QGL and bed mesh, one probe for
    all five tools;
  - one OptoTap PCB per tool, wired to that tool's EBB36. It checks docking and
    undocking, not Z, so it becomes `detection_pin` in `[tool]`. The metal
    optoTap trigger stays on the CNC shuttle, and the printed plate from the
    mount usermod is not used;
  - five Dragonburner tools with Sherpa Mini extruders and X1C clone V2
    hotends; DraftShift ModularDock for the five docks;
  - tool to tool offsets: Axiscope does the XY, and the sexball endstop switch
    does the Z. `[tools_calibrate]` and `calibrate_offsets.cfg` are not used,
    because Axiscope and the plugin's file both register the `probe_multi_axis`
    chip;
  - cable management: each tool umbilical carries a 0.3 x 3 mm flat spring
    steel strip, cut to length. The Cartographer cable has its own umbilical on
    the shuttle, held by the cekim-git CNCShuttleMount usermod, with a 1 mm
    piano wire arc of 62 mm to keep it off the bed.
- `docs/references.md` holds 23 links in 22 entries, read and noted.
- Work goes through the GitHub repository only. A cloud session edits and pushes
  through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- `config/printer.cfg` will not start. It includes `toolchanger.cfg` and needs
  `cartographer.cfg` for the Z endstop, and neither exists. It also has no
  `[extruder]`, because the five tools are not written yet.
- `config/printer.cfg` keeps the stock `[mcu]` serial placeholder and the stock
  X/Y sensorless homing values. Both need checking against the real machine.
- Eight open items in `docs/build.md`: bed spacer height, power budget, belt
  length and type, OptoTap level and `detection_pin` polarity, the sexball
  switch pin and positions, whether the CNC mount fits around the metal opto
  trigger, CAN termination, and where the Axiscope offsets are entered.
- Power risk: five hotends at up to 5 A each is 25 A at 24 V, and the
  LRS-350-24 gives 14.6 A at 24 V. Not checked with PowerCalc yet.
- No source was read for the Fysetc CNC Shuttle or the OptoTap. The chirpy2605
  diff link has no stated purpose yet.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing here has been tested on a printer.

## Next step

Next: write `config/cartographer.cfg` with `[mcu cartographer]` and a `serial:`
placeholder, so the probe exists for the Z endstop. Then `config/toolchanger.cfg`
with five tools, five CAN UUIDs and five `detection_pin` entries, and one
`[extruder]` section per tool on its own EBB36.
