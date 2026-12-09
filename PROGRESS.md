# PROGRESS

Updated: 2026-12-09

## Tech stack

- Markdown documents plus Klipper `.cfg` files. No application code, build
  step, package manager or test suite yet.
- Nothing is installed or run from this tree. Klipper checks run against a
  separate Klipper checkout, not against this repository. Jinja2 in a temporary
  venv was used to render the start macro.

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
  `G28`, QGL and the mesh scan; the touch macro touches the bed once.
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
  `[force_move]`, the Stealthchanger dock paths, `require_tool_present: False`,
  and `homing_override_config` set for sensorless X and Y. False is needed
  because the printer starts with an empty shuttle.
- `config/toolchanger/tools/T0.cfg` to `T4.cfg` hold all five tools: own EBB36
  mcu, extruder, heater fan, part fan, `[tool]`, `[gcode_macro Tn]` and a
  `detection_pin` for the OptoTap. All five use `max_temp: 300`.
- `config/toolchanger/print_start.cfg` holds `PRINT_START` for five tools:
  bed heat, used tools to 150 C in pairs, `G28`, `QUAD_GANTRY_LEVEL_BASE`,
  `G28 Z`, `BED_MESH_CALIBRATE_BASE`, `T{first}`, the optional touch, then the
  first tool alone to its temperature and the other used tools in pairs. The
  touch step reads `variable_touch` (1 runs, 0 skips) and `variable_touch_macro`,
  and it checks that the macro name exists in the config before the call. The
  Sovol `START_PRINT` stays next to it.
- The heat order is two tools at a time: T0 with T1, T2 with T3, then T4. The
  first heater starts with `M104` and the second is waited for with `M109`, so
  at most two heaters are at full power. That is 156 W, or 45% of the 350 W
  supply.
- The start macro was rendered with Jinja2 in the Klipper delimiter style
  (`Environment('{%', '%}', '{', '}')`) for four cases: all five tools with T0
  first, only T3, T0 with T1 and T1 first, and T0 with T4 and T4 first. Each
  case gives the right heat commands and the right touch message.
- The extruder values come from the Annex Sherpa Mini config block:
  `rotation_distance: 22.67895`, `gear_ratio: 50:10` (5:1 with the 10 tooth
  motor), `microsteps: 16`, `full_steps_per_rotation: 200`, `run_current: 0.30`
  A RMS, `interpolate: True`.
- The motor on all five tools is the NEMA14 36 mm round pancake
  36BYG1204-A-6QHT: 1.8 degree, 200 full steps, 1 A rated, 10 tooth pinion.
- The hotends are Bambu Lab X1C types with a 100K NTC thermistor, beta 3950,
  and a 48 W, 24 V ceramic heater, which is 2 A each. The tool files use
  `sensor_type: Generic 3950`, `min_temp: 0`, `max_temp: 300`.
- The 300 C limit governs, not the 320 C in the TZ 2.0 listing. The heater
  cartridge and the NTC100 thermistor are both listed to 300 C, and the lowest
  rated part sets the limit. The TZ 2.0 figure is for the metal hot end only.
- The mainline config uses `quad_gantry_level` with four Z steppers, not
  `z_tilt`. So QGL is the right section for this gantry.
- `docs/build.md` holds the build specification, the power budget and heat
  order, the temperature limit, the `PRINT_START` notes and a first start
  checklist in nine steps. `docs/references.md` holds the links read, each with
  a note.
- Work goes through the GitHub repository only. A cloud session edits and pushes
  through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- `config/printer.cfg` cannot start yet. The mainboard serial, the probe serial,
  the five `canbus_uuid` values and the sexball pin are placeholders, and the
  three `zswitch_*_pos` values are 0.
- Nothing in this tree has been parsed by Klipper. The start macro is rendered
  by Jinja2 outside Klipper, and `printer.cfg` has only the duplicate section,
  tab and include order checks.
- The local copies of the tool files in this workspace are old and show
  `max_temp: 300` without the new comment. GitHub is the source of truth.
- With `max_temp: 300`, a target at or near 300 C will trip the limit on
  overshoot. Keep print targets at about 295 C or below.
- The 300 C figure is from the Bambu Lab store page and the thermistor range in
  the Bambu wiki listing, not from a data sheet for these five parts.
- The power numbers are a desk calculation, not a measurement. The 60 W of
  boards, fans and motors is an estimate. Check the real load with a clamp
  meter on the 24 V line during a cold start: one tool about 4.5 A, two about
  6.5 A.
- A touch that runs and fails still stops the start: Klipper stops on a macro
  error. The guarded name check only covers a macro that is missing or has
  another name. The fix is `variable_touch: 0`.
- The PID values in the tool files are from the KTC-easy example, not from this
  hotend. Run PID_CALIBRATE on each tool after the first heat.
- The temperature reading is not checked. `Generic 3950` matches the 100K 3950
  NTC that Bambu Lab uses, but a wrong type would read a false temperature.
- The X/Y sensorless homing values, `homing_current: 1.1` and the dock paths come
  from the stock config and the Stealthchanger docs, not from this machine.
- The Cartographer `x_offset` and `y_offset` are 0, and the mesh area is a guess
  for a 350 mm bed.
- The probe accelerometer stays commented out. A V4 uses PA0 and a V3 uses PA3;
  the wrong pin puts the board in a boot loop.
- Touch mode needs the nozzle at or below 150 C and metal within a few mm of the
  bed surface. The SV08 bed is a spring steel sheet, so it should work, but this
  is not checked.
- Seven open items in `docs/build.md`: bed spacer height, belt length and type,
  OptoTap level and `detection_pin` polarity, the sexball switch pin and
  positions, whether the CNC mount fits around the metal opto trigger, CAN
  termination, and where the Axiscope offsets are entered.
- No source was read for the Fysetc CNC Shuttle or the OptoTap.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing here has been tested on a printer.

## Next step

Next: read the probe serial from `ls /dev/serial/by-id/` and the five EBB36 CAN
UUIDs from `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0` into
`config/cartographer.cfg` and the tool files. Then follow the first start
checklist in `docs/build.md`, step 1 first.
