# References

Sources used for this build. A note says what the link gives, not what this
project claims.

## Stealthchanger system

- <https://stealthchanger.com> — main documentation. Covers the Shuttle and
  Backplate, Modular Dock, cable management (umbilical, Fanny Pack for the
  distribution board, wire duct), toolhead guides including Dragonburner, and
  the calibration tools. The constrained toolhead motion also works as a TAP
  probe.
- <https://github.com/DraftShift/StealthChanger> — CAD and printed parts for
  the toolchanger.
- <https://github.com/DraftShift/StealthChanger/tree/main/UserMods/cekim-git/CNCShuttleMount>
  — v1.2 Beacon/Cartographer mount for a Fysetc or LDO CNC shuttle with a top
  brace. Several PCB leg heights, optional rear cable support, and a printed
  plate that replaces the CNC optoTap trigger. Needs one M3x3x5 heat-set insert.
- <https://github.com/DraftShift/ModularDock> — dock CAD and the assembly
  guide PDF.
- <https://github.com/DraftShift/CableManagement> — umbilical, backpack and
  wire duct parts. The Stealthchanger cable management page gives the reason
  for the flat spring steel: a controlled arc that returns to rest, 3 x 0.3 mm,
  as supplied in the LDO Toolhead and Dock Kit.

## SV08 conversions

- <https://github.com/game8078/SV08-Stealthchanger> — full step list for the
  SV08: 420 mm 2020 top rail for the docks, 9.5 mm bed spacers, second power
  supply, mainline Klipper, CAN setup, longer belts, toolheads, docks, then
  tuning. Links the Rappetor mainline project and the Esoterical CAN guide.
- <https://teachingtechyt.github.io/sv08toolchanger.html> — build series with
  bills of material: LRS-350-24 supply replacement, ModularDock with SV08
  parts, mainline Klipper and toolchanger plugin, OrcaSlicer profile, and dock
  path tuning in `toolchanger.cfg` (`params_safe_y`, `params_close_y`,
  `params_changer_sc_path`, `params_dock_modular_path`).
- <https://github.com/robandwend/SV08-MultiHead-Conversion> — hardware files
  for a multi-head SV08, with the standard SV08 toolheads. Notes a 15 mm bed
  raise, sexball calibration with `TOOL_CALIBRATE_TOOL_OFFSET`, and links an
  active Klipper config at <https://github.com/robandwend/sv08-klipper>.

## Electronics

- <https://wiki.fysetc.com/docs/hexa_distro_fusion> — Hexa Distro Fusion:
  6 CAN connectors with STM32F072 USB-to-CAN bridge, 6 USB 2.0 ports on a
  USB2517 hub, 6 x 24 V outputs at 7.5 A each (25 A total), 4 ADC inputs,
  14 IO, 24 V to 5 V at 3 A. Input 11-24 V. 120 ohm termination by default,
  removed at JP1. 5 V source jumper: USB 5 V to flash, DC 5 V to run. DIN
  mount STL is linked.
- <https://www.meanwell.com/Upload/PDF/LRS-350/LRS-350-SPEC.PDF> — the LRS-350
  series datasheet. The 24 V model is 14.6 A and 350.4 W at 88% typical
  efficiency, with a built-in fan. Overload protection is 110 to 140% of the
  rated power in hiccup mode. The datasheet has a derating curve against the
  ambient temperature, so the supply needs open air.
- <https://docs.cartographer3d.com/cartographer-probe/installation-and-setup/software-configuration/klipper-setup/>
  — Cartographer Klipper setup. A USB probe uses `serial:` in
  `[mcu cartographer]`, a CAN probe uses `canbus_uuid:`. The serial comes from
  `ls /dev/serial/by-id/`.
- <https://docs.cartographer3d.com/cartographer-probe/reference/configuration-reference>
  — the current plugin's options: `[cartographer]`, `[cartographer scan]`,
  `[cartographer touch]`, `[bed_mesh]`, `[cartographer coil]`. There is no
  `mode:` option; scan and touch are separate sections with defaults.
- <https://docs.cartographer3d.com/cartographer-probe/classic-vs-survey-touch/>
  — scan against touch: `G28`, QGL and the mesh scan; `CARTOGRAPHER_TOUCH_HOME`
  touches the bed once to set the Z reference, with the nozzle at or below
  150 C and metal within a few mm of the bed surface.
- <https://docs.cartographer3d.com/cartographer-probe/firmware/switching-protocols>
  — switching a Cartographer between USB and CAN. The protocol is set by the
  bootloader and the firmware. V4 ships with USB firmware; the reverse switch
  needs the Katapult deployer or DFU recovery. A V4 is an STM32G431; a V3 is an
  STM32F042.
- <https://neo.bttwiki.com/en/docs/board-docs/ebb-series/ebb-36/> — EBB36 V1.2:
  STM32G0B1CBT6, 12-24 V in at 6 A, 5 A hotend output, ADXL345, TMC2209,
  CAN or USB.
- <https://wiki.sovol3d.com/en/SV08> — stock SV08 files, firmware and images,
  the open source repository link, OrcaSlicer profiles, and maintenance
  tutorials.

## Tool offset calibration

- <https://github.com/nic335/Axiscope> — camera-based XY alignment for the
  toolchanger plugin. Web interface on port 3000, systemd service, Moonraker
  integration. Optional automatic Z from an endstop switch through an
  `[axiscope]` section. Camera is a DIY OV9726 and four LED build, or the
  assembled CXC unit. Warns that it clashes with the plugin's
  `calibrate-offsets.cfg` over the `probe_multi_axis` chip name, and says to
  remove that include. KTC-easy adds the include itself, so this build uses its
  own include list without it.
- <https://stealthchanger.com/hardware/guides/calibration_tools/1_sexball/> —
  sexball probe: M5 threaded ball on a shaft, LDO/HartK Z endstop PCB, endstop
  block. The parts come in the LDO StealthChanger Base Kit.
- <https://github.com/jwellman80/klipper-toolchanger-easy> — KTC-easy, the
  fork that the Stealthchanger docs use and that this build runs. `install.sh`
  links the Python modules and macros, then asks for the Z probe: TAP per tool,
  or a probe on the shuttle. Tool files live in `toolchanger/tools/Tn.cfg` and
  hold `[mcu]`, `[extruder]`, `[tmc2209]`, `[heater_fan]`, `[fan_generic]`,
  `[tool]` and `[gcode_macro Tn]`. `[tool_probe]` is for TAP only;
  `detection_pin` in `[tool]` is the presence switch for other probes.
- <https://stealthchanger.com/software/ktc-easy/> — KTC-easy overview: per
  tool settings, tool detection, per tool calibration, rounded paths, and
  deadband heating. Its one prerequisite is a Klipper printer that works.
- <https://stealthchanger.com/software/ktc-easy/install> — install page: clone
  and `./install.sh`, the file layout under `~/printer_data/config/toolchanger/`,
  the `[include toolchanger/readonly-configs/toolchanger-include.cfg]` line, and
  the Moonraker update manager entry.
- <https://stealthchanger.com/software/ktc-easy/configuration/toolchanger> —
  the toolchanger config: `[rounded_path]`, `[force_move]`, `[toolchanger]`, the
  homing override, `_CALIBRATION_SWITCH` and `[tools_calibrate]`.
- <https://stealthchanger.com/software/ktc-easy/configuration/tool> — the tool
  file: `[mcu]`, `[extruder]`, `[tmc2209]`, `[heater_fan]`, `[fan_generic]`,
  `[tool]`, `[tool_probe]` and `[gcode_macro Tn]`.
- <https://github.com/viesturz/klipper-toolchanger> — the upstream plugin that
  KTC-easy forks: tools, offsets, rounded paths, tool probes.
  `tools_calibrate.md` covers `[tools_calibrate]`, `TOOL_LOCATE_SENSOR`,
  `TOOL_CALIBRATE_TOOL_OFFSET` and `TOOL_CALIBRATE_PROBE_OFFSET`.
  `toolchanger.md` lists the `[tool]` keys, including `gcode_x_offset`,
  `tool_probe` and `params_*`.

## Toolhead parts

- <https://github.com/Annex-Engineering/Sherpa_Mini-Extruder> — extruder CAD
  and assembly for the five Sherpa Mini units.
- <https://github.com/Annex-Engineering/ANNEX-Printer-Firmware/blob/main/Klipper_and_Klipper_Derivatives/Sherpa_Mini/Klipper_Config_Block.txt>
  — the Sherpa Mini Klipper block that the tool files use:
  `rotation_distance: 22.67895`, `gear_ratio: 50:10` for the 10 tooth motor
  (`50:8` for the 8 tooth one), `microsteps: 16`,
  `full_steps_per_rotation: 200`, `run_current: 0.30` A RMS (0.35 at the high
  end), `interpolate: True`.
- <https://wiki.bambulab.com/en/x1/troubleshooting/hmscode/0300_0200_0001_0007>
  — the Bambu Lab X1/X1C nozzle sensor is an NTC, 100K at 25 C. Replacement
  NTC100 parts for the X1 and X1C are sold as 100K NTC 3950, R25 = 100K and
  B25/50 = 3950 K, range -10 to 300 C. Klipper's name for that curve is
  `Generic 3950`, which the tool files use. That 300 C range is one of the two
  figures that set the hotend limit in `docs/build.md`.
- <https://us.store.bambulab.com/products/ceramic-heater-x1c> — the X1C ceramic
  heater: 24 V, 48 W, so 2 A at 24 V, with a resistance of 10.8 to 13.2 ohm.
  Top temperature 300 C, which is below the 320 C that the TZ 2.0 hotend
  listing gives. The lowest rated part governs, so 300 C set the tool files'
  `max_temp`. This is also the heater in the power budget: five at 10 A.

## Other

- <https://github.com/chirpy2605/voron/diffs/...> — a diff on the chirpy2605
  Voron repository, from a pull request by MartijnGevaert. Purpose for this
  build is not clear yet. **To check**: open the pull request and state what
  the change is.
- Rappetor mainline Klipper: <https://github.com/Rappetor/Sovol-SV08-Mainline>
- Axiscope camera holder: <https://www.printables.com/model/1099576-xy-nozzle-alignment-camera>
- CAN setup guide: <https://canbus.esoterical.online/>
- DraftShift power calculator: <https://github.com/DraftShift/PowerCalc>
