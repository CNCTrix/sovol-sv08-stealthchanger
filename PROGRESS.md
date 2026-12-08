# PROGRESS

Updated: 2026-12-08

## Tech stack

- Markdown documents plus Klipper `.cfg` files. No application code, build
  step, package manager or test suite yet.
- Nothing is installed or run from this tree. Klipper checks run against a
  separate Klipper checkout (`KLIPPER_DIR`), not against this repository.

## What works

- Repository `CNCTrix/sovol-sv08-stealthchanger` exists on GitHub, private,
  default branch `main`, with GPL-3.0.
- `AGENTS.md` is copied from `AGENTS-TEMPLATE.md` in `CNCTrix/CNCTrix` with
  every placeholder replaced; local clone path is
  `G:\Projects\sovol-sv08-stealthchanger`.
- `README.md` gives the page title and the clone command. `.gitignore` matches
  the shared CNCTrix one and ignores `_backups/`.
- Work goes through the GitHub repository only for now. A cloud session edits
  and pushes through the GitHub API; the local clone is not needed for that.

## Bugs / known gaps

- Scope is not set. The repository has no configs, notes, BOM or measurements.
- No source has been read for the stock SV08 config, the Stealthchanger design
  or its toolchanger macros, so no value here is verified.
- The cloud session cannot see `G:\Projects`; `/mnt/g` and `/g` do not exist
  there. Clone with the command in `README.md` when a session runs on the PC.
- No hardware has been touched. Nothing in this repository has been tested on a
  printer.

## Next step

Next: set the scope in this file — name the parts the repository covers
(Klipper config, wiring, BOM, mount parts) — then add the stock SV08 config
files as the starting point for the conversion.
