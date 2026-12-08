# Build specification

Sovol SV08 converted to a 5-tool Stealthchanger. This file records the choices
for this machine. A choice marked **To confirm** is not checked yet.

## Printer base

- Stock Sovol SV08 frame, gantry, bed and motion.
- The stock toolhead is removed. Five Dragonburner tools go on the shuttle.

## Host

- Raspberry Pi 5, Klipper host. **To confirm**: 4 GB or 8 GB.
- 2.5" SATA SSD for the host system, not a micro SD card.
- The stock CB1 module and its eMMC are not used.
- **To confirm**: the stock SV08 mainboard stays in place as the main MCU
  (steppers, bed, chamber fan) or is replaced. The host and the main MCU are
  two different parts, so dropping the CB1 does not remove the main MCU.

## Power

- Stock SV08 power supply: printer main power (mainboard, steppers, bed).
- Mean Well LRS-350-24, 24 V: Fysetc Hexa Distro Fusion only. The Hexa then
  feeds all five toolheads.
- **To confirm** the power budget. Five EBB36 boards can each pull 5 A for the
  hotend. 5 x 5 A = 25 A at 24 V, and the LRS-350-24 gives 14.6 A at 24 V.
  Do not heat five hotends at the same time unless the numbers are checked with
  the DraftShift PowerCalc.

## CAN network

- All toolheads on CAN bus. No stock toolhead cable.
- Pi 5 has no CAN port. The Hexa Distro Fusion works as a USB to CAN bridge, so
  the Pi 5 links to the Hexa by USB, and the Hexa links to the toolboards by CAN.
- **To confirm**: the six CAN connectors on the Hexa are one bus, or six
  separate channels. This sets the number of `[canbus]` adapters in Klipper.
- 120 ohm termination at both ends of the bus. The Hexa has a 120 ohm resistor
  by default, removed by cutting the trace at JP1. The EBB36 has a 120R jumper.
- **To confirm**: node IDs and the UUID of each of the five EBB36 boards, plus
  the main MCU and the Cartographer.

## Toolheads (x5)

| Part | Detail |
| --- | --- |
| Toolhead | Dragonburner, five units |
| Extruder | Sherpa Mini, five units |
| Hotend | Bambu Lab X1C clone V2 |
| Toolhead board | Bigtreetech EBB36 V1.2, no MAX31865, five units |

EBB36 V1.2 facts from the BTT wiki: STM32G0B1CBT6 MCU, 12-24 V input at 6 A,
5 A hotend port, ADXL345 accelerometer, TMC2209 driver, CAN or USB.

## Probes and calibration

- Cartographer V4. **To confirm**: CAN or USB version.
- Voron Tap 5V/24V compatible PCB OptoTap.
- **To confirm**: both probes are fitted to every tool, or one probe type is
  used and the other is spare. Two probes on one tool need two Klipper probe
  sections and a clear rule for which one is active.
- Tool offset calibration between the five nozzles needs a calibration target.
  The Stealthchanger and SV08 multi-head builds use a sexball or sexbolt for
  `TOOL_CALIBRATE_TOOL_OFFSET`.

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

- Mainline Klipper from the Rappetor `Sovol-SV08-Mainline` project, flashed to
  the mainboard MCU.
- Klipper `klipper-toolchanger` plugin for tool change and calibration macros.
- Slicer: OrcaSlicer with a five-tool profile.

## Open items

1. Main board: keep the stock MCU, or replace it.
2. CAN layout on the Hexa: one bus or six channels.
3. Cartographer V4: CAN or USB, and whether both probes are used.
4. Bed spacer height, measured on this printer.
5. Power budget for five hotends on one 350 W supply.
6. Belt length and type.
