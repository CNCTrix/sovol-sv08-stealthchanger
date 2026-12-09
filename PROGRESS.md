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
  five EBB36 boards replace the stock toolhead board.
- `config/cartographer.cfg` holds the Cartographer V4 on USB: `[mcu
  cartographer]` with `serial:`, `[cartographer]`, `[bed_mesh]` and the MCU
  temperature sensor. The include sits before `[stepper_z]`, which needs that
  order for `probe:z_virtual_endstop`, and `[stepper_z]` has
  `homing_retract_dist: 0` as the Cartographer docs ask.
- A USB probe and a CAN probe differ only in the transport: Klipper's `[mcu]`
  block takes `serial:` for USB. The plugin needs no USB option. The current
  plugin is `cartographer3d-plugin` and uses `[cartographer]`; the older plugin
  used `[scanner]`, and the docs now say to remove every `[scanner]` section.
- No `mode:` line. The old `[scanner]` plugin had `mode: touch`. The current
  plugin has no mode option: scan and touch are two optional sections,
  `[cartographer scan]` and `[cartographer touch]`, and both use defaults.
  `G28`, QGL and the mesh scan; `CARTOGRAPHER_TOUCH_HOME` touches the bed once.
- `printer.cfg` has an `[axiscope]` section: the sexball pin as `^!CHANGE_ME`
  (pullup and inversion for a normally open switch) and the three `zswitch_*_pos`
  values at 0. Axiscope does the tool XY offsets and the sexball Z.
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
- `config/toolchanger/tools/T0.cfg` to `T4.cfg` hold all five tools: own EBB36
  mcu, extruder, heater fan, part fan, `[tool]`, `[gcode_macro Tn]` and a
  `detection_pin` for the OptoTap.
- The extruder values come from the Annex Sherpa Mini config block:
  `rotation_distance: 22.67895`, `microsteps: 16`, `full_steps_per_rotation:
  200`, `run_current: 0.30` A RMS (Annex gives 0.30 as the low end and 0.35 as
  the high end), `interpolate: True`. Gear ratio is `50:8` for the 8 tooth
  Sherpa Mini motor and `50:10` for a 10 tooth motor.
- The motor on all five tools is the NEMA14 36 mm round pancake
  36BYG1204-A-6QHT: 1.8 degree, 200 full steps, 1 A rated.
- The mainline config uses `quad_gantry_level` with four Z steppers, not
  `z_tilt`. So QGL is the right section for this gantry.
- `docs/build.md` holds the build specification with the Sherpa values and the
  motor. `docs/references.md` holds the links read, each with a note.
- Work goes through the GitHub repository only. A cloud session edits and pushes
  through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- `config/printer.cfg` cannot start yet. The mainboard serial, the probe serial,
  the five `canbus_uuid` values and the sexball pin are placeholders, and the
  three `zswitch_*_pos` values are 0.
- Nothing in this tree has been parsed by Klipper. The only checks so far are
  duplicate sections and tab characters in `printer.cfg`, and the include order
  around `[stepper_z]`.
- The gear ratio assumes an 8 tooth pinion on the motor. The model number does
  not give the tooth count. It may also be a plain shaft motor, and the Sherpa
  Mini needs a pinion.
- The X/Y sensorless homing values, `homing_current: 1.1` and the dock paths come
  from the stock config and the Stealthchanger docs, not from this machine.
- The Cartographer `x_offset` and `y_offset` are 0, and the mesh area is a guess
  for a 350 mm bed.
- The probe accelerometer stays commented out. A V4 uses PA0 and a V3 uses PA3;
  the wrong pin puts the board in a boot loop.
- Touch mode needs the nozzle at or below 150 C and metal within a few mm of the
  bed surface. The SV08 bed is a spring steel sheet, so it should work, but this
  is not checked.
- The hotend `sensor_type` is still the one from the KTC-easy example. The X1C
  clone V2 thermistor is not confirmed.
- Nine open items in `docs/build.md`: bed spacer height, power budget, belt
  length and type, OptoTap level and `detection_pin` polarity, the sexball
  switch pin and positions, whether the CNC mount fits around the metal opto
  trigger, CAN termination, where the Axiscope offsets are entered, and the
  motor pinion.
- Power risk: five hotends at up to 5 A each is 25 A at 24 V, and the
  LRS-350-24 gives 14.6 A at 24 V. Not checked with PowerCalc yet.
- No source was read for the Fysetc CNC Shuttle or the OptoTap.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing here has been tested on a printer.

## Next step

Next: read the probe serial from `ls /dev/serial/by-id/` and the five EBB36 CAN
UUIDs from `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` into
`config/cartographer.cfg` and the tool files. Then the tree can be parsed by
Klipper on the printer. The pinion tooth count sets the gear ratio, so check it
when the motor is in hand.
