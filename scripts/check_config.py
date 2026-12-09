#!/usr/bin/env python3
"""Offline checks for the Klipper configs. No printer, no Klipper needed.

Checks:
  1. no tab characters in any .cfg file
  2. no duplicate section in one file, and no duplicate section across the
     files this tree ships ([include] may repeat)
  3. every toolchanger/tools/Tn.cfg uses only its own EBBTn pin prefix, and its
     own tool number in [tool Tn] and [gcode_macro Tn]
  4. [gcode_macro PRINT_START] renders with Klipper's Jinja delimiters:
     Environment('{%', '%}', '{', '}'). Six cases are rendered and the output
     is checked for the right heat order, at most two heaters at once, and the
     right touch message

Usage:
    python3 scripts/check_config.py
    python3 scripts/check_config.py --root /path/to/config

Exit codes: 0 all checks pass, 1 a check failed, 2 the render check could not
run because jinja2 is missing.

Klipper checks nothing here. This script finds the mistakes that a text editor
and five hand-typed copies make, not the mistakes that only a printer shows.
"""

import argparse
import os
import re
import sys

SECTION = re.compile(r"^\[([^\]]+)\]")
PIN_CHIP = re.compile(r"\bEBBT(\d)\b")
TOOL_FILE = re.compile(r"^T(\d)\.cfg$")
REPEATABLE = {"include"}
TOUCH_MACRO = "CARTOGRAPHER_TOUCH_HOME"


class Report:
    def __init__(self):
        self.failed = 0
        self.passed = 0

    def ok(self, msg):
        self.passed += 1
        print("ok   " + msg)

    def bad(self, msg):
        self.failed += 1
        print("FAIL " + msg)


def cfg_files(root):
    for dirpath, dirnames, names in os.walk(root):
        dirnames.sort()
        for name in sorted(names):
            if name.endswith(".cfg"):
                yield os.path.join(dirpath, name)


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def check_tabs(root, report):
    bad = 0
    for path in cfg_files(root):
        for number, line in enumerate(read(path).splitlines(), 1):
            if "\t" in line:
                report.bad("%s:%d has a tab" % (os.path.relpath(path, root), number))
                bad += 1
    if not bad:
        report.ok("no tabs in any .cfg file")


def sections(text):
    """Yield (name, line number) for each section header, in order."""
    for number, line in enumerate(text.splitlines(), 1):
        match = SECTION.match(line.strip())
        if match:
            yield match.group(1).strip().lower(), number


def check_sections(root, report):
    seen = {}
    dup_in_file = 0
    dup_across = 0
    missing = 0
    for path in cfg_files(root):
        rel = os.path.relpath(path, root).replace(os.sep, "/")
        local = set()
        found = list(sections(read(path)))
        if not found:
            report.bad("%s has no section" % rel)
            missing += 1
        for name, number in found:
            if name in local and name not in REPEATABLE:
                report.bad("%s:%d repeats [%s]" % (rel, number, name))
                dup_in_file += 1
            local.add(name)
            if name in REPEATABLE:
                continue
            if name in seen and seen[name] != rel:
                report.bad("[%s] is in %s and in %s" % (name, seen[name], rel))
                dup_across += 1
            else:
                seen.setdefault(name, rel)
    if not (dup_in_file or dup_across or missing):
        report.ok("sections: %d unique, no duplicate in a file or across files"
                  % len(seen))


def check_tools(root, report):
    tdir = os.path.join(root, "toolchanger", "tools")
    if not os.path.isdir(tdir):
        report.bad("no toolchanger/tools directory under %s" % root)
        return
    files = sorted(n for n in os.listdir(tdir) if TOOL_FILE.match(n))
    if not files:
        report.bad("no Tn.cfg files in %s" % tdir)
        return
    bad = 0
    for name in files:
        index = TOOL_FILE.match(name).group(1)
        text = read(os.path.join(tdir, name))
        prefixes = set(PIN_CHIP.findall(text))
        if prefixes != {index}:
            report.bad("%s uses pin prefixes %s, its own is EBBT%s"
                       % (name, sorted(prefixes) or "none", index))
            bad += 1
            continue
        wanted = [
            ("[mcu EBBT%s]" % index, "[mcu EBBT%s]" % index),
            ("[tool T%s]" % index, "[tool T%s]" % index),
            ("[gcode_macro T%s]" % index, "[gcode_macro T%s]" % index),
            ("SELECT_TOOL T=%s" % index, "SELECT_TOOL T=%s" % index),
            ("tool_number: %s" % index, "tool_number: %s" % index),
            ("T%s_hotend_fan" % index, "heater fan name"),
            ("T%s_partfan" % index, "part fan name"),
        ]
        for needle, label in wanted:
            if needle not in text:
                report.bad("%s is missing %s" % (name, label))
                bad += 1
        if "max_temp: 300" not in text:
            report.bad("%s does not set max_temp: 300" % name)
            bad += 1
    if not bad:
        report.ok("tools: %d files, each uses only its own pin prefix" % len(files))


def macro_body(path):
    """Return the gcode lines of [gcode_macro PRINT_START]."""
    lines = read(path).splitlines()
    start = None
    for number, line in enumerate(lines):
        if line.strip().lower().startswith("[gcode_macro print_start]"):
            start = number
            break
    if start is None:
        raise ValueError("no [gcode_macro PRINT_START] in %s" % path)
    end = len(lines)
    for number in range(start + 1, len(lines)):
        if SECTION.match(lines[number].strip()):
            end = number
            break
    body = []
    in_gcode = False
    for line in lines[start:end]:
        if in_gcode:
            body.append(line)
        elif line.strip() == "gcode:":
            in_gcode = True
    if not body:
        raise ValueError("no gcode: block in [gcode_macro PRINT_START]")
    return "\n".join(body)


CASES = [
    dict(label="five tools, first T0", temps=[220, 220, 220, 220, 220],
         first=0, touch=1, macro=True),
    dict(label="only T3", temps=[0, 0, 0, 250, 0], first=3, touch=1, macro=True),
    dict(label="T0 with T1, first T1", temps=[210, 230, 0, 0, 0],
         first=1, touch=1, macro=True),
    dict(label="T0 with T4, first T4", temps=[200, 0, 0, 0, 260],
         first=4, touch=1, macro=True),
    dict(label="touch off", temps=[220, 0, 0, 0, 0], first=0, touch=0, macro=True),
    dict(label="touch macro missing", temps=[220, 0, 0, 0, 0],
         first=0, touch=1, macro=False),
]


def check_render(root, report):
    try:
        import jinja2
    except ImportError:
        print("skip render checks: jinja2 is not installed")
        print("     pip install jinja2   (or run it in a venv)")
        return False

    path = os.path.join(root, "toolchanger", "print_start.cfg")
    if not os.path.isfile(path):
        report.bad("no toolchanger/print_start.cfg under %s" % root)
        return True

    try:
        body = macro_body(path)
    except ValueError as err:
        report.bad(str(err))
        return True

    # Klipper's delimiters: blocks {% %}, values { }
    env = jinja2.Environment("{%", "%}", "{", "}")

    for case in CASES:
        temps = case["temps"]
        first = case["first"]
        params = {"BED": "60", "TOOL": str(first)}
        for index, temp in enumerate(temps):
            if temp:
                params["T%d_TEMP" % index] = str(temp)
        config = {"gcode_macro cartographer_touch_home": {}} if case["macro"] else {}
        context = {
            "params": params,
            "printer": {
                "gcode_macro PRINT_START": {
                    "touch": case["touch"],
                    "touch_macro": TOUCH_MACRO,
                },
                "configfile": {"config": config},
            },
            "action_respond_info": lambda text: "RESPOND " + text,
        }
        label = case["label"]
        try:
            rendered = env.from_string(body).render(**context)
        except Exception as err:  # noqa: BLE001 - report any template error
            report.bad("%s: render error: %s" % (label, err))
            continue

        commands = [line.split("#")[0].strip() for line in rendered.splitlines()]
        commands = [line for line in commands if line]

        if any("{" in line or "}" in line for line in commands):
            report.bad("%s: a brace was not rendered" % label)
            continue

        used = [i for i, t in enumerate(temps) if t]
        heat = [c for c in commands if c.startswith(("M104", "M109"))]
        missing = []
        for index in used:
            if not any(c.split()[1] == "T%d" % index for c in heat):
                missing.append(index)
        if missing:
            report.bad("%s: no heat command for T%s"
                       % (label, ", T".join(str(i) for i in missing)))
            continue
        wrong = [c for c in heat
                 if int(c.split()[1][1:]) not in used]
        if wrong:
            report.bad("%s: heats an unused tool: %s" % (label, wrong[0]))
            continue

        heating = set()
        peak = 0
        for command in heat:
            tool = command.split()[1]
            heating.add(tool)
            peak = max(peak, len(heating))
            if command.startswith("M109"):
                heating.discard(tool)
        if peak > 2:
            report.bad("%s: %d heaters start at once, the limit is 2"
                       % (label, peak))
            continue

        # The first tool must reach its print temperature first.
        finals = {}
        for position, command in enumerate(commands):
            if not command.startswith("M109"):
                continue
            parts = command.split()
            if len(parts) < 3:
                continue
            tool = int(parts[1][1:])
            try:
                target = int(parts[2].lstrip("S"))
            except ValueError:
                continue
            if 0 <= tool < 5 and temps[tool] and target == temps[tool]:
                finals.setdefault(tool, position)
        if first in finals:
            later = [t for t in finals if t != first and finals[t] < finals[first]]
            if later:
                report.bad("%s: T%s reaches its temperature before T%d"
                           % (label, ", T".join("T%d" % t for t in later), first))
                continue

        if case["touch"] and case["macro"]:
            if TOUCH_MACRO not in commands:
                report.bad("%s: touch macro was not called" % label)
                continue
        else:
            text = " ".join(commands)
            if "touch macro" not in text and "touch step off" not in text:
                report.bad("%s: no message about the touch step" % label)
                continue

        report.ok("render: %s -> %d commands, peak %d heaters" %
                  (label, len(commands), peak))

    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=None,
                        help="config directory to check (default: config/ next to this script)")
    args = parser.parse_args()

    here = os.path.dirname(os.path.abspath(__file__))
    root = args.root or os.path.join(os.path.dirname(here), "config")
    if not os.path.isdir(root):
        print("FAIL no config directory at %s" % root)
        return 1

    report = Report()
    print("checking %s" % root)
    check_tabs(root, report)
    check_sections(root, report)
    check_tools(root, report)
    rendered = check_render(root, report)

    print()
    print("%d passed, %d failed" % (report.passed, report.failed))
    if report.failed:
        return 1
    if not rendered:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
