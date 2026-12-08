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
- `docs/build.md` holds the build specification: Pi 5 and SSD as host, stock
  SV08 supply for main power, LRS-350-24 for the Hexa Distro Fusion, all-CAN
  EBB36 toolboards, five Dragonburner and Sherpa Mini tools, Cartographer V4,
  Fysetc CNC Shuttle, OptoTap, backpack-mounted Hexa.
- `docs/references.md` lists the 13 sources, read and noted: Stealthchanger and
  DraftShift documentation, three SV08 toolchanger builds, the Fysetc Hexa
  Distro Fusion wiki, the BTT EBB36 wiki and the Sovol wiki.
- Work goes through the GitHub repository only. A cloud session edits and pushes
  through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- No Klipper config files yet. `config/` does not exist.
- Six open items in `docs/build.md`: main board kept or replaced, CAN layout on
  the Hexa, Cartographer CAN or USB plus whether both probes are fitted, bed
  spacer height, power budget for five hotends, belt length and type.
- Power risk: five hotends at up to 5 A each is 25 A at 24 V, and the
  LRS-350-24 gives 14.6 A at 24 V. Not checked with PowerCalc yet.
- No source was read for the Fysetc CNC Shuttle or the OptoTap. The
  chirpy2605 diff link has no stated purpose yet.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing here has been tested on a printer.

## Next step

Next: settle open item 1 (does the stock mainboard MCU stay) and open item 2
(one CAN bus or six on the Hexa). Then add `config/printer.cfg` as the mainline
Klipper base from `Rappetor/Sovol-SV08-Mainline`, with the five `[extruder]` and
toolboard sections left as comments until the EBB36 UUIDs are known.
