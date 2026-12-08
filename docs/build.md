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
  feeds all five toolheads.
- **To confirm** the power budget. Five EBB36 boards can each pull 5 A for the
  hotend. 5 x 5 A = 25 A at 24 V, and the LRS-350-24 gives 14.6 A at 24 V.
  Do not heat five hotends at the same time unless the numbers are checked with
  the DraftShift PowerCalc.
- **To confirm**: where the Cartographer on the shuttle takes its power.

## CAN network

- All toolheads on CAN bus. No stock toolhead cable.
- Pi 5 has no CAN port. The Hexa Distro Fusion works as a USB to CAN bridge, so
  the Pi 5 links to the Hexa by USB, and the Hexa links to the toolboards by CAN.
- CAN nodes: five EBB36 toolboards plus one Cartographer. Six nodes on the six
  Hexa CAN connectors.
- **To confirm**: those six connectors are one bus, or six separate channels.
  One bus is the working assumption. Six channels would need six adapters.
- 120 ohm termination at both ends of the bus. The Hexa has a 120 ohm resistor
  by default, removed by cutting the trace at JP1. The EBB36 has a 120R jumper.
- **To confirm**: node IDs and the UUID of each EBB36, plus the Cartographer.

## Toolheads (x5)

| Part | Detail |
| --- | --- |
| Toolhead | Dragonburner, five units |
| Extruder | Sherpa Mini, five units |
| Hotend | Bambu Lab X1C clone V2 |
| Toolhead board | Bigtreetech EBB36 V1.2, no MAX31865, five units |
| Probe | OptoTap PCB, one per tool |

EBB36 V1.2 facts from the BTT wiki: STM32G0B1CBT6 MCU, 12-24 V input at 6 A,
5 A hotend port, ADXL345 accelerometer, TMC2209 driver, CAN or USB.

- Each OptoTap connects to the probe input of its own EBB36.
- **To confirm**: the OptoTap logic level is set to match the EBB36 input.

## Probes and calibration

- One Cartographer V4, CAN version, mounted on the Fysetc CNC Shuttle. It is not
  per tool. Bed mesh comes from this probe.
- Five OptoTap PCBs, one per toolhead, wired to the EBB36 boards.
- Klipper needs two roles: the shuttle probe for the bed mesh, and the tool probe
  for the Z offset of each tool. `TOOL_CALIBRATE_TOOL_OFFSET` from the
  toolchanger plugin compares a tool probe against the shuttle probe, so both
  are needed for five nozzles.
- **To confirm**: which probe is the reference for `z_offset`, and the order of
  the tool offset calibration.

## Toolchanger hardware

- Fysetc CNC Shuttle on the X carriage.
- DraftShift ModularDock for the five docks.
- 2020 extrusion across the top of the frame for the docks. The known SV08
  builds use a 420 mm length and printed corner brackets.
- Bed raise. The shuttle lifts the nozzle, so the bed needs spacers: the
  DraftShift SV08 build uses 9.5 mm, the robandwend build reports 15 mm.
  Measure on this machine before printing spacers.
- Longer X/Y belts. The stock 6 mm belts are too short for the shuttle.
- Hexa Distro Fusion in a backpack position, on the rear of the frame.

## Software

- Mainline Klipper on the mainboard MCU.
- Klipper `klipper-toolchanger` plugin for tool change and calibration macros.
  Docks and paths are tuned in `toolchanger.cfg`.
- Slicer: OrcaSlicer with a five-tool profile.

## Open items

1. CAN layout on the Hexa: one bus or six channels.
2. Bed spacer height, measured on this printer.
3. Power budget for five hotends on one 350 W supply.
4. Belt length and type.
5. Cartographer power source on the shuttle.
6. OptoTap logic level and the probe reference order.
