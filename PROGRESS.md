# PROGRESS

Updated: 2026-12-08

## Tech stack

- Markdown documents plus Klipper `.cfg` files. No application code, build
  step, package manager or test suite yet.
- Nothing is installed or run from this tree. Klipper checks run against a
  separate Klipper checkout, not against this repository.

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
  duplicate sections and for tab characters. No Klipper has parsed it.
- Tool changing uses `klipper-toolchanger-easy` (KTC-easy), the jwellman80 fork
  that the Stealthchanger docs use. It is installed on the host with
  `git clone https://github.com/jwellman80/klipper-toolchanger-easy.git` and
  `./install.sh`, choice 2 (probe on the shuttle).
- `config/toolchanger/toolchanger-include.cfg` is our own include list, not the
  plugin's readonly one, so that `calibrate-offsets.cfg` stays out. That file
  needs `[tools_calibrate]`, and it and Axiscope both use the
  `probe_multi_axis` chip. `tool_detection.cfg` stays out too: it is for TAP.
- `config/toolchanger/toolchanger-config.cfg` has `[rounded_path]`,
  `[force_move]`, the Stealthchanger dock paths, `require_tool_present: True`,
  and `homing_override_config` set for sensorless X and Y.
- `config/toolchanger/tools/T0.cfg` to `T4.cfg` hold one tool each: its own
  EBB36 mcu, extruder, heater fan, part fan, `[tool]`, `[gcode_macro Tn]` and a
  `detection_pin` for its OptoTap. Values are placeholders.
- The mainline config uses `quad_gantry_level` with four Z steppers, not
  `z_tilt`. So QGL is the right section for this gantry.
- `docs/build.md` holds the build specification. Decided by the user: the stock
  SV08 mainboard stays and is the main MCU; Pi 5 with a 2.5" SSD is the host on
  USB; LRS-350-24 feeds the Hexa Distro Fusion, which feeds the five EBB36
  boards by CAN; one Cartographer V4 on USB on the shuttle is the Z probe for
  Z offset, QGL and the bed mesh; one OptoTap per tool checks docking and
  undocking only; five Dragonburner tools with Sherpa Mini extruders and X1C
  clone V2 hotends; Axiscope does the XY offsets and the sexball endstop does
  Z; each tool umbilical carries a 0.3 x 3 mm spring steel strip, and the
  Cartographer cable has its own umbilical on the shuttle.
- `docs/references.md` holds the links read for this build, each with a note.
- Work goes through the GitHub repository only. A cloud session edits and pushes
  through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- `config/printer.cfg` will not start. It includes `toolchanger.cfg` and needs
  `cartographer.cfg` for the Z endstop, and neither exists. The five tool files
  have `canbus_uuid: CHANGE_ME` and no dock positions.
- Nothing in this tree has been parsed by Klipper. The only checks so far are
  duplicate sections and tab characters in `printer.cfg`.
- The X/Y sensorless homing values, `homing_current: 1.1` and the dock paths come
  from the stock config and the Stealthchanger docs, not from this machine.
- The KTC-easy example for a Cartographer on the shuttle uses a `[scanner]`
  section with `canbus_uuid:`. This unit is on USB, so the section needs a
  `serial:` value. Not confirmed.
- Nine open items in `docs/build.md`: bed spacer height, power budget, belt
  length and type, OptoTap level and `detection_pin` polarity, the sexball
  switch pin and positions, whether the CNC mount fits around the metal opto
  trigger, CAN termination, where the Axiscope offsets are entered, and the USB
  serial for the Cartographer.
- Power risk: five hotends at up to 5 A each is 25 A at 24 V, and the
  LRS-350-24 gives 14.6 A at 24 V. Not checked with PowerCalc yet.
- No source was read for the Fysetc CNC Shuttle or the OptoTap.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing here has been tested on a printer.

## Next step

Next: write `config/cartographer.cfg` with `[mcu cartographer]` and a `serial:`
placeholder, so the probe exists for the Z endstop. Then read the CAN UUIDs of
the five EBB36 boards into the tool files, and add `[axiscope]` with the sexball
pin. Only then can Klipper parse the tree.
