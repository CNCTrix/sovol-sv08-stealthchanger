# Build specification

Sovol SV08 converted to a 5-tool Stealthchanger. This file records the choices
for this machine. A choice marked **To confirm** is not checked yet.

## Printer base

- Stock Sovol SV08 frame, gantry, bed and motion.
- The stock mainboard stays in place and remains the main MCU: steppers, bed,
  heaters, fans. Only the CB1 host and its eMMC are removed.
- The stock toolhead is removed. Five Dragonburner tools go on the shuttle.

## Host

- Raspberry Pi 5, Klipper host, linked to the stock mainboard by USB.
  **To confirm**: 4 GB or 8 GB.
- 2.5" SATA SSD for the host system, not a micro SD card.
- The stock CB1 module and its eMMC are not used.
- Mainline Klipper is flashed to the mainboard MCU, from the Rappetor
  `Sovol-SV08-Mainline` project.

## Power

- Stock SV08 power supply: printer main power (mainboard, steppers, bed).
- Mean Well LRS-350-24, 24 V: Fysetc Hexa Distro Fusion only. The Hexa then
  feeds all five toolheads. The bed and the mainboard do not load it.
- LRS-350-24 from the datasheet: 24 V, 14.6 A, 350.4 W, 88% typical
  efficiency, built-in fan. Overload protection is 110 to 140% of the rated
  power (385 to 490 W) in hiccup mode, so it recovers when the load drops.
  The datasheet derates the output above a high ambient temperature, so keep
  it in open air, not in a closed bay next to the heated bed.
- The heater in the X1C hotend is a 48 W, 24 V ceramic heater, which is 2 A at
  24 V. That is this build's heater: confirmed. Bambu Lab lists 48 W and a
  resistance of 10.8 to 13.2 ohm; older units were 40 W.
- The 5 A figure is the EBB36 hotend port rating, not the heater. Five ports at
  5 A is 25 A, but five 48 W heaters is 10 A.
- A full-load test with all five heaters on, at 240 W, is not part of any
  normal start: the start heats two at a time (see Heat order).

### Power budget

Other load on the 24 V rail, per tool, estimated: EBB36 about 1 W, hotend fan
about 2 W, part fan about 4 W, extruder motor about 5 W. Call it 12 W, or 60 W
for five tools. The worst case is a cold start, when the heaters are at full
power and the fans run.

| Load | Heaters | Plus 60 W | Of 350 W |
| --- | --- | --- | --- |
| One tool heating | 48 W | 108 W | 31% |
| Two tools heating | 96 W | 156 W | 45% |
| Four tools heating | 192 W | 252 W | 72% |
| Five tools heating | 240 W | 300 W | 86% |

- Chosen limit: two heaters at once. That is 156 W, 45% of the supply, with
  194 W left for the rest.
- The rule behind it: keep the total at or below 80% of 350 W, which is 280 W.
  Two heaters leave more room than that rule asks for, and they cut the heat
  time in half against one at a time.
- Four heaters (252 W) is inside the 80% rule but too close for a start that
  also runs fans and motors. Five (300 W) is 86% and leaves no room for a part
  fan at full speed on top, so it stays out.
- Holding temperature is not the problem. A hotend holds its target on a low
  duty, roughly 25%. Five hotends at 220 C are about 60 W, plus 60 W of boards
  and fans, which is 120 W (34%). The 300 C limit does not change this: no
  print in this build holds a nozzle above about 300 C, and a higher target
  would raise the duty, not the heater rating.
- So the supply does not have to change for this build. Only the heat-up order
  has to stay inside the limit.

### Heat order

`PRINT_START` heats in pairs: T0 with T1, T2 with T3, then T4 on its own. The
first heater starts with `M104`, which returns at once, and the second one is
waited for with `M109`. A last `M109` on the first heater costs almost no time,
because it heated during the wait. So no more than two heaters are at full
power at one time, which is 156 W.

1. Bed from the stock supply. It does not use the LRS-350-24.
2. T0 with T1 to 150 C, then T2 with T3, then T4. Tools the print does not use
   are skipped, so a print with T0 and T1 only heats one pair.
3. Home, QGL, mesh, pick up the first tool, touch.
4. The first tool to its print temperature alone, so the print can start the
   moment the others are ready.
5. The other used tools to their print temperature, in pairs.

During a print the order is already safe: one tool heats for the next change
while the old one prints and the other three hold, so at most two heaters are
near full power (156 W).

- The 150 C warm-up is below the 300 C limit, so the touch step is never close
  to it. The limit only matters for the final temperatures.
- Wire the LRS-350-24 to the Hexa with 14 or 16 AWG. At 12.5 A the drop and the
  heat in an 18 AWG pair are too much for a permanent run.
- **To confirm**: the fuse or breaker on the LRS-350-24 input, and the mains
  plug rating, once the real load is measured.

## CAN network

- Five EBB36 toolboards on CAN bus. No stock toolhead cable. The Cartographer
  is on USB, see below.
- Pi 5 has no CAN port. The Hexa Distro Fusion works as a USB to CAN bridge, so
  the Pi 5 links to the Hexa by USB, and the Hexa links to the toolboards by CAN.
- CAN nodes: five EBB36 boards. One of the six Hexa CAN connectors stays free.
- **To confirm**: those six connectors are one bus, or six separate channels.
  One bus is the working assumption.
- 120 ohm termination at both ends: the Hexa has a 120 ohm resistor by default,
  removed at JP1; the last EBB36 uses its 120R jumper. The boards in the middle
  of the chain stay without a terminator.
- **To confirm**: node IDs and the UUID of each EBB36.

## Cartographer (USB)

- Cartographer V4, USB version, on the Fysetc CNC Shuttle. It is not per tool.
  It is the probe for Z offset, QGL and the bed mesh.
- The V4 uses an STM32G431 and ships with USB firmware. If this unit was already
  switched to CAN, switch it back to USB first, or it will not appear on USB.
- In `config/cartographer.cfg`: `[mcu cartographer]` with `serial:` and the
  `canbus_uuid:` line commented out, then `[cartographer]` with the offsets,
  `[bed_mesh]`, and the MCU temperature sensor.
- A USB probe and a CAN probe differ only in the transport. Klipper's `[mcu]`
  block takes `serial:` for USB and `canbus_uuid:` for CAN, so the plugin needs
  no USB option of its own. The KTC-easy example for a probe on the shuttle
  shows `canbus_uuid:` because that probe was on CAN.
- The serial comes from `ls /dev/serial/by-id/`; it starts with
  `usb-cartographer_cartographer_`.
- The plugin is `cartographer3d-plugin`. It uses `[cartographer]`. The older
  plugin used `[scanner]`, and the current docs say to remove every `[scanner]`
  section, so this build has none.
- There is no `mode:` line. The old `[scanner]` plugin took `mode: touch`. The
  current plugin has no mode option: scan and touch are two optional sections,
  `[cartographer scan]` and `[cartographer touch]`, and both use their defaults.
  `G28`, QGL and the mesh scan; the touch macro touches the bed once.
- The probe sections must load before `[stepper_z]`, or Klipper stops with
  "Unknown pin chip name 'probe'". The include sits near the top of
  `printer.cfg`.
- `[stepper_z]` needs `homing_retract_dist: 0` and no `position_endstop`. Both
  are set. The stock SV08 config had 5.0.
- The probe takes 5 V from the USB port, so it needs no 24 V feed and is not a
  CAN node.
- Mount: the DraftShift usermod `UserMods/cekim-git/CNCShuttleMount`, v1.2. A
  Beacon/Cartographer mount for a Fysetc or LDO CNC shuttle with a top brace. It
  offers several PCB leg heights and an optional rear support for the cable.
  It needs one M3x3x5 heat-set insert, not the Voron M3x4.5x5.
- **To confirm**: the `x_offset` and `y_offset` from the nozzle tip to the centre
  of the coil, and the mesh area, on this machine.
- **To confirm**: plug into the Pi 5 directly or into a Hexa USB port. The cable
  in the box is 1.8 m.

## Toolheads (x5)

| Part | Detail |
| --- | --- |
| Toolhead | Dragonburner, five units |
| Extruder | Sherpa Mini, five units |
| Extruder motor | NEMA14 36 mm round pancake, 36BYG1204-A-6QHT, 1.8 degree, 200 full steps, 1 A rated, 10 tooth pinion, five units |
| Hotend | Bambu Lab X1C type, the TZ 2.0 hardened nozzle version with a bimetallic heat break, five units |
| Hotend limit | 300 C. Explained in one place: see Hotend temperature limit, below |
| Flow | Up to 35 mm3/s with the TZ 2.0 hot end and a 0.4 mm nozzle, from the listing |
| Heater | 48 W, 24 V ceramic, 2 A each, listed to 300 C |
| Hotend thermistor | 100K NTC, beta 3950, listed to 300 C |
| Toolhead board | Bigtreetech EBB36 V1.2, no MAX31865, five units |
| Dock sensor | OptoTap PCB, one per tool |

EBB36 V1.2 facts from the BTT wiki: STM32G0B1CBT6 MCU, 12-24 V input at 6 A,
5 A hotend port, ADXL345 accelerometer, TMC2209 driver, CAN or USB.

- Each OptoTap connects to an input of its own EBB36. It reports that the tool
  is seated, it is not a Z probe.
- **To confirm**: the OptoTap logic level is set to match the EBB36 input.

### Sherpa Mini values

From the Annex config block:

- `rotation_distance: 22.67895`, for the 5 mm shaft driven Bondtech gearset.
- `gear_ratio: 50:10`, which is 5:1 for the Sherpa Mini with the 10 tooth
  motor. Annex gives `50:8` for the 8 tooth version, 6.25:1.
- `microsteps: 16`, `full_steps_per_rotation: 200` for a 1.8 degree motor.
- `run_current: 0.30` A RMS at the low end, `0.35` at the high end. The tool
  files use 0.30. Five extruders at 0.35 A would also be well inside the TMC2209
  limit.
- `interpolate: True`.

### Hotend temperature limit

This section is the only place that explains the limit. The tool files give the
value and point here; `docs/references.md` only says what each source gives.

The TZ 2.0 listing gives 320 C as the overall maximum temperature. Bambu Lab
gives 300 C for two parts in the same toolhead: the ceramic heater cartridge,
and the NTC100 thermistor, whose range is -10 to 300 C. The lowest rated part
sets the limit, so **300 C governs**. The five tool files use `max_temp: 300`.

- The 320 C figure is for the metal hot end only. It does not raise the limit
  of the heater or the sensor around it.
- Klipper stops the heater when the reading goes above `max_temp`. With 300 C
  set, do not set a print target above about 295 C, or normal overshoot will
  trip the limit.
- No filament in this build needs more than 300 C. PLA, PETG, ABS and ASA stay
  well below it. A print above 300 C would need a different heater, thermistor
  and hot end together.
- A higher target would not draw more power at full heat: a 48 W heater is
  48 W at any setting. It only changes how often the heater is on.
- **To confirm** after the first heat: the temperature reads close to room, and
  it rises with the heater. Compare the reading against a contact thermometer
  once, near 200 C, before the first high temperature print.

## Probes and calibration

- The Cartographer V4 on the shuttle, over USB, is the Z probe: Z offset, the
  gantry level (QGL) and the bed mesh. One probe, shared by all five tools.
- The OptoTap PCBs are not Z probes. Each one checks docking and undocking: the
  trigger on the shuttle shows the tool is fully seated. The signal goes to that
  tool's EBB36 and becomes the `detection_pin` of its `[tool]`, so the plugin can
  verify a pickup (`require_tool_present: False` plus `verify_tool_pickup`, and
  the `verify:1` step in the pickup path) and refuse a tool that is not there.
- `require_tool_present` is False on purpose. The printer starts with an empty
  shuttle, and True would stop the first `INITIALIZE_TOOLCHANGER`. The KTC-easy
  example gives the same advice for a probe on the shuttle.
- **To confirm**: the `detection_pin` polarity. The plugin reads a triggered pin
  as absent, and the opto trigger sits on the shuttle, so the pin may need a `!`.
- The gantry level is `[quad_gantry_level]`. The mainline config has four Z
  motors (`stepper_z` to `stepper_z3`) and no `z_tilt`, so QGL is correct.
- XY alignment: Axiscope (nic335), a camera and web interface for
  klipper-toolchanger. Align T0 on the crosshair, capture, then align each other
  tool and it gives the XY offset. It needs Klipper, klipper-toolchanger,
  Moonraker, a camera in Crowsnest and Mainsail, and SSH. It installs as a
  systemd service and appears in Mainsail, on port 3000.
- Camera: build the OV9726 module with four LEDs from the Printables parts, or
  buy the assembled CXC unit from Ember Prototypes.
- Z reference: the sexball probe. M5 threaded ball on a shaft, LDO/HartK Z
  endstop PCB and an endstop block. The robandwend SV08 build moves the bed
  forward 5 mm for it.
- Chosen route: Axiscope for XY and the sexball for Z, through the `[axiscope]`
  section in `printer.cfg` (`pin` and the three `zswitch_*_pos` values).
  Axiscope does the Z calibration for all five tools as well as the XY numbers.
- The sexball microswitch is normally open, so its pin needs the pullup and the
  inversion (`^!`).
- `[tools_calibrate]` and `calibrate-offsets.cfg` stay out of this config, and
  the include file says why: Axiscope and that file both use the
  `probe_multi_axis` chip, and Klipper stops with "Duplicate chip name" when two
  load. The Axiscope README gives the same fix.
- Offsets live per tool as `gcode_x_offset`, `gcode_y_offset` and
  `gcode_z_offset` in `[tool]`, with `SAVE_TOOL_PARAMETER` to keep them.
- **To confirm**: which mainboard pin the sexball switch uses, and the three
  values `zswitch_x_pos`, `zswitch_y_pos` and `zswitch_z_pos` for it.
- **To confirm**: does Axiscope write the tool offsets itself, or are the
  numbers copied into the tool files? The page shows the offset and does not
  say that it saves it.

## Cable management

- Five tool umbilicals: a PTFE tube for the filament plus the cable from the Hexa
  to the EBB36 of that tool. Each one carries a flat spring steel strip, 0.3 x
  3 mm, cut to length. It holds the umbilical in a controlled arc and lets it
  return to rest. DraftShift gives the same 3 x 0.3 mm size for its LDO kit.
- The Cartographer USB cable runs in its own umbilical, mounted to the shuttle.
  It cannot ride in a tool umbilical: each tool keeps its own umbilical in its
  dock and leaves it there when parked.
- The mount holds the cable in a wire-support block with a zip-tie, and the slack
  stays between the strain relief and the connector. To keep the cable off the
  bed it needs a support from the gantry to the block: 1 mm piano wire bent to a
  62 mm arc from the rear gantry to the X gantry, or a sleeve.
- Hexa in a backpack position on the rear of the frame. The DraftShift Fanny
  Pack is the standard holder, with a wire duct to the electronics bay.
- The mount's printed top plate replaces the CNC optoTap trigger, and this
  build does not use that plate. The metal trigger stays, because the per-tool
  OptoTap reads it.

## Toolchanger hardware

- Fysetc CNC Shuttle on the X carriage.
- DraftShift ModularDock for the five docks.
- 2020 extrusion across the top of the frame for the docks. The known SV08
  builds use a 420 mm length and printed corner brackets.
- Bed raise. The shuttle lifts the nozzle, so the bed needs spacers: the
  DraftShift SV08 build uses 9.5 mm, the robandwend build reports 15 mm.
  Measure on this machine before printing spacers.
- Longer X/Y belts. The stock 6 mm belts are too short for the shuttle.

## Software

- Mainline Klipper on the mainboard MCU. `config/printer.cfg` starts from the
  Rappetor mainline `printer.cfg`; the stock toolhead sections are removed.
- Probe: `config/cartographer.cfg`, included before `[stepper_z]`.
- Tool changing: `klipper-toolchanger-easy` (KTC-easy), the fork by jwellman80
  (averen) that the Stealthchanger docs use.
- The KTC-easy overview gives one prerequisite: a Klipper printer that already
  works. So the order is: mainline Klipper on the stock board and bed first, a
  first print, then the toolchanger software. This tree cannot start Klipper on
  its own, and is not meant to.
- The tool page says to set up one tool first. Do T0, dock it, check the
  OptoTap, then copy the file to T1 to T4.
- Install on the host, not from this repo:

      cd ~/ && git clone https://github.com/jwellman80/klipper-toolchanger-easy.git
      cd ~/klipper-toolchanger-easy && ./install.sh

  At the prompt, choose 2: `I will use a shuttle mounted
  Beacon/Cartographer/Eddy/etc as my Z probe`. Choice 1 is for TAP on each tool.
- The installer makes `~/printer_data/config/toolchanger/` with
  `readonly-configs/` (symlinked macros) and `tools/`. This repository keeps the
  files it owns in `config/toolchanger/`: `toolchanger-include.cfg`,
  `toolchanger-config.cfg`, `print_start.cfg` and `tools/T0.cfg` to `T4.cfg`.
  Copying `config/` onto the printer replaces the installer's copies of the
  config file and the tools.
- `printer.cfg` includes `toolchanger/toolchanger-include.cfg`. That is our own
  copy of the plugin's include list, because `calibrate-offsets.cfg` must stay
  out. `tool_detection.cfg` stays out too: it is for TAP, and this printer
  probes on the shuttle.
- KTC-easy needs `[force_move] enable_force_move: True`. Both that and
  `[rounded_path]` are in `toolchanger-config.cfg`.
- The plugin has its own homing: Y first, so the umbilical clears the X rail.
  `homing_override_config` is set for sensorless X and Y, as the stock SV08 uses.
  The stock config has no X or Y endstop switch.
- KTC-easy also gives deadband heating (`SET_TEMPERATURE_WITH_DEADBAND`), so a
  tool change does not wait for an exact temperature. The deadband is 4.0 C.
  It also gives `M104` and `M109` with a `T` parameter, and those two load after
  the Sovol copies, so the tool versions win.
- Add a Moonraker update manager entry for the plugin, as the install page shows,
  so it can update itself.

### PRINT_START

`config/toolchanger/print_start.cfg` holds the five tool start. The Sovol
`START_PRINT` stays in `sovol-macros.cfg`; this macro has a different name, so
both load and OrcaSlicer calls `PRINT_START`.

The order is:

1. `M140` and `M190` to the bed target. The bed is on the stock supply.
2. The tools this print uses warm to 150 C, in pairs, with `M104` straight
   followed by `M109`. No higher, because the touch probe needs the nozzle at
   150 C or below.
3. `G28`. The KTC-easy homing override homes Y, then X, then Z by scan. Scan
   does not touch the bed, so no tool is needed.
4. `QUAD_GANTRY_LEVEL_BASE`, `G28 Z`, `BED_MESH_CALIBRATE_BASE`. The `_BASE`
   names skip the Sovol overrides, the same way the Sovol macros call them.
5. `T{first}` to pick up the first tool.
6. The touch step, if it is on and the macro exists.
7. The first tool to its print temperature, then the other used tools in pairs.
   See the power section for why.

The touch step is optional, through two variables in the macro:

- `variable_touch: 1` runs it, `0` skips it.
- `variable_touch_macro: "CARTOGRAPHER_TOUCH_HOME"` is the name to call. Put
  the name of the installed plugin's macro here, if it differs.

Before the call the macro checks that the name is a real `[gcode_macro]` in the
config. If the name is not there, it prints a message and the start goes on
with the Z from scan homing. A touch that runs and fails still stops the start:
Klipper stops on a macro error. In that case set `variable_touch: 0` and start
again, and check the first layer height, because the Z then comes from scan
homing only.

Slicer start G-code for OrcaSlicer:

    PRINT_START BED=[bed_temperature_initial_layer_single] TOOL=[initial_tool] {if is_extruder_used[0]}T0_TEMP={first_layer_temperature[0]}{endif} {if is_extruder_used[1]}T1_TEMP={first_layer_temperature[1]}{endif} {if is_extruder_used[2]}T2_TEMP={first_layer_temperature[2]}{endif} {if is_extruder_used[3]}T3_TEMP={first_layer_temperature[3]}{endif} {if is_extruder_used[4]}T4_TEMP={first_layer_temperature[4]}{endif}

Before-layer-change G-code, to catch a tool that drops out:

    VERIFY_TOOL_DETECTED ASYNC=1

Before each tool change, from the KTC-easy example, so the new tool heats
while the old one is still printing:

    M104 S{temperature[next_extruder]} T[next_extruder]

- That `M104` starts one heater, and the old tool holds its temperature, so two
  heaters are near full power for a moment, which is 156 W or 45%.
- Not in the macro: a purge line. Use a brim or a skirt in OrcaSlicer, or add a
  prime line once the dock and bed positions are known.

### First start checklist

Do these in order. Stop at the first one that fails.

1. Mainline Klipper on the stock board and the stock config, with no
   toolchanger files. One test print. This is the KTC-easy prerequisite.
2. Install KTC-easy with choice 2, then copy `config/` to
   `~/printer_data/config/`.
3. Fill in the three kinds of serial: the mainboard, `[mcu cartographer]`, and
   the five `canbus_uuid` values of the EBB36 boards.
4. Set `variable_touch: 0` in `PRINT_START`. Restart. Klipper must reach ready
   with no error. If it stops on a duplicate chip name, `calibrate-offsets.cfg`
   got back into the include list.
5. `G28` with an empty shuttle. It must home Y, then X, then Z. If it stops in
   `INITIALIZE_TOOLCHANGER`, check `require_tool_present: False`.
6. `T0`, slowly (`params_path_speed` about 300). Then `VERIFY_TOOL_DETECTED T=0`.
   If a seated tool reads as absent, the `detection_pin` needs its `!` removed
   or added.
7. Bed to print temperature, then `QUAD_GANTRY_LEVEL` and
   `BED_MESH_CALIBRATE`. Check the mesh stays on the bed, and set `x_offset` and
   `y_offset` if the probe is not where the config says.
8. Heat T0 to 150 C and read the temperature. Check the 24 V line with a clamp
   meter while it heats: one tool is about 108 W, or 4.5 A; two tools are about
   156 W, or 6.5 A. Then set `variable_touch: 1` and run
   `CARTOGRAPHER_TOUCH_HOME` by hand. Only after this works, print.
9. PID_CALIBRATE on each tool, then the Axiscope XY offsets and the three
   sexball positions.

## Open items

1. Bed spacer height, measured on this printer.
2. Belt length and type.
3. OptoTap logic level, its input pin on the EBB36, and the `detection_pin`
   polarity.
4. The sexball switch pin and its three `zswitch` positions.
5. Check that the CNC shuttle mount fits with the metal optoTap trigger still in
   place. The mount was made to replace that trigger.
6. CAN termination on the Hexa with one connector free.
7. Where the Axiscope offsets are entered: by the tool, or by hand.
