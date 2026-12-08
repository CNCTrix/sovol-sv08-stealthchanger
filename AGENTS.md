# Agent rules — sovol-sv08-stealthchanger

These rules apply to every CNCTrix repository, present and future, and to its
checkout under `G:\Projects`. A new repository starts by copying this file to
`AGENTS.md` and replacing every `{{PLACEHOLDER}}`. A repository may add its own
rules below the shared ones; it may never weaken them.

## The machine these rules run on

- Every session runs on the user's PC, reached through Freebuff Desktop; that PC
  is the only machine. Its files and shell are unavailable while it is off,
  asleep or Desktop is closed.
- WSL2 with **Ubuntu 24.04.5 LTS** (distro `Ubuntu-24.04`, WSL 3.0.5.0, kernel
  6.18.58.1) is installed. BIOS virtualization was enabled and the PC restarted
  during that setup: treat Ubuntu as available, not hypothetical.
- Call it as `wsl.exe -d Ubuntu-24.04 -- bash -lc '...'`. The default user is
  `rob15` (uid 1000); `python3` 3.12 (pytest 7.4, numpy 1.26, matplotlib 3.6),
  `node` 24.23 and `npm` 11.21 are installed. Proven there: the pendant's
  `npm run verify` (175/175), corexy's pytest suite (394 passed) and its
  Playwright suite (131 passed, 16 deliberately skipped).
- `python` is a command too (package `python-is-python3`); corexy's Playwright
  config starts its server with `python`. Install Playwright browsers as
  `rob15` (`npx playwright install chromium webkit`), never as root: the
  download caches per user and root's copy is invisible to the suite.
- One command proves the Linux side: `bash tools/check-workspace.sh` from
  `CNCTrix-profile` (or its full path). It runs the pendant's `npm run verify`,
  corexy's pytest with `KLIPPER_DIR` set, and corexy's Playwright suite, and
  exits 0 only when all three pass; a missing prerequisite exits 2, a failing
  step exits 1. `PROJECTS_DIR` overrides the default `/mnt/g/Projects`.
- `wsl -u rob15` and `wsl -u root` need no password, so an agent never needs
  one. Only `sudo` inside the shell asks for it: use `wsl -u root` for
  admin work instead of asking the user for their password.
- One tree, three paths: `G:\Projects` (Windows), `/mnt/g/Projects` (WSL),
  `/g/Projects` (Git Bash). `/mnt` is slow, so keep builds and installs on the
  Windows side unless a task needs Linux.
- Never drive real hardware (Klipper host, CNC controller) from WSL: it gives no
  USB timing guarantees. Use it to build, test and script.

## Prove the workspace in one command

```bash
bash /mnt/g/Projects/CNCTrix-profile/tools/check-workspace.sh
```

- This is the agreed entry point. Run it, report its numbers, do not reinvent
  the three commands or restate them differently.
- From Windows: `wsl.exe -d Ubuntu-24.04 -- bash -lc 'bash /mnt/g/Projects/CNCTrix-profile/tools/check-workspace.sh'`.
- It covers five steps: the pendant's `npm run verify` (175/175), corexy's
  pytest with `KLIPPER_DIR` set (394 passed, 4 skipped), corexy's Playwright
  suite (131 passed, 16 skipped, deliberate), Klipper's Python smoke parse
  (212 files) and Klipper's `test/klippy` suite.
- Klipper's unit tests need MCU dictionaries, which only exist after a firmware
  build: `bash tools/build-klipper-dicts.sh` once (needs avr-gcc). Without them
  that step reports SKIPPED and is counted separately, never silently green.
- `tools/klipper-tests.sh` runs one `.test` file per invocation on purpose:
  upstream's harness aborts the whole run on the first failure and threw
  internal errors when many files shared one invocation.
- Exit 0 = every step ran and passed; 1 = a step failed and is named; 2 = a
  prerequisite is missing.

Shell traps on this machine, learned the hard way:

- Text inside `wsl ... -lc '...'` is expanded by the outer Windows shell, so
  `$?`, `$var` and loop variables come out empty and results look green when
  they are not. Put anything with variables or loops in a `.sh` file and run
  the file inside WSL.
- A `/mnt/...` argument passed straight to `wsl.exe` from Git Bash is rewritten
  into a Windows path; keep the path inside the quoted `-lc` string.
- Three views of one tree: `G:/Projects` (Windows), `/mnt/g/Projects` (WSL),
  `/g/Projects` (Git Bash).

## 1. Work only in the GitHub repository

- `G:\Projects` holds one clone per GitHub repository plus `_backups\`, and
  nothing else at the top level: no installers, archives, logs, generated files
  or scripts. Every project keeps its backups in `G:\Projects\_backups\<repo>\`,
  which is not a repository and is never committed; restore from it only what
  the ignore rules keep out of the repository. GitHub stays the source of truth,
  so a clone that is not committed and pushed is not backed up. Anything
  temporary belongs in the system temp folder.
- Backups are private and local only: nothing in `G:\Projects\_backups\` is committed,
  pushed, copied into a clone, attached to an issue or uploaded, and no backup
  content appears in a tracked file or commit message. These repositories are
  public, so a file that belongs in a backup does not belong in a tracked tree.
  Every repository ignores `_backups/`, so an accidental copy cannot be staged.


- This project is `CNCTrix/sovol-sv08-stealthchanger` and its clone is `G:\Projects\sovol-sv08-stealthchanger`.
- Work exclusively against the GitHub repository that is the current workspace,
  and edit it through that checkout.
- Never reference, search for, read, or write machine-specific paths outside
  `G:\Projects`. In particular the retired OneDrive copy
  `%USERPROFILE%\OneDrive\Documents\Default Project` must not be used for a
  session, edit or commit.
- The only source of truth is the tracked repository and `origin`. Use `git`
  and `gh` for status, history, issues and pushes.
- Pull from `origin` before starting and push every committed change, so the
  `G:\Projects` checkout and GitHub stay in step.
- Do not assume untracked local folders exist. Rebuild work from tracked files.

## 2. Start every session with PROGRESS.md

- Before answering, planning, or editing any file, read `PROGRESS.md` in the
  repository root.
- Treat it as the current state record. If it conflicts with chat memory or an
  old summary, trust `PROGRESS.md`.

## 3. End every turn by updating and publishing

- Update `PROGRESS.md` in place with any new verified facts, decisions, bugs,
  or next steps. Keep it under 200 lines. That limit is 200 lines in every
  CNCTrix repository and in its checkout under `G:\Projects`, not only here.
- Stage all changed tracked files, commit with a clear descriptive message,
  and push to `origin` on the current branch.
- If nothing changed, verify the tree is clean and do not create an empty
  commit.
- Never commit secrets, personal UUIDs, Wi-Fi credentials, or downloaded user
  configs.
- If a push fails, report the exact error and retry once only if it is safe.

## 4. Working alongside other agents

- Pull from `origin` before starting any task so you work on the latest shared state.
- Keep one topic per commit. Do not mix unrelated changes into a single commit.
- Never force-push. If a push is rejected, stop and report it; do not rewrite shared history.
- Treat `PROGRESS.md` as the shared handoff between agents. Record what you
  verified, what changed, and the exact next step there before finishing.

## 5. Code and verification rules

- Do not change source or config files unless the user asks.
- Do not claim physical validation from simulation. Say what was and was not
  tested.
- Use GitHub Issues for help requests, if the repository has them enabled.

## 6. Commit identity and private data

- Commit as `CNCTrix <198476193+CNCTrix@users.noreply.github.com>`. Never set
  the author or committer to a real name or a personal email address; check
  `git config user.email` before committing and fix it in this repository.
- Keep personal data out of tracked files, commit messages and commit authors:
  no real name, personal email, PC name or Windows profile path. Use
  `%USERPROFILE%` or repository-relative paths, and refer to the account as
  `CNCTrix`.
- History was scrubbed on 2026-12-07 in every CNCTrix repository; never
  reintroduce those values and do not try to recreate the removed commits.
- GitHub's secret scanning and push protection are not available on this
  account's private repositories, so scan locally before pushing:
  `node G:\Projects\_backups\_tools\scan.js` from `G:\Projects`. If a secret ever
  lands in a commit, remove it in a new commit, rotate the value and report it;
  never force-push shared history.

## 7. This repository

Add only what is specific to `sovol-sv08-stealthchanger`: stack, commands,
layout, tests. Nothing here may contradict sections 1-6.

- Stack: Markdown documents and Klipper `.cfg` files for a Sovol SV08 with a
  Stealthchanger toolchanger. No application code, build step or package
  manager yet.
- Run / test: none yet; there is nothing to build in this tree. Klipper checks
  run against a separate Klipper checkout (`KLIPPER_DIR`), not against this
  repository.
- Layout: `AGENTS.md`, `PROGRESS.md` and `README.md` in the root. Add `config/`
  for Klipper files and `docs/` for notes when the first real files land.
