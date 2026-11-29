#!/usr/bin/env python3
# pechand-version: 0.48.0 (2026-11-29)
"""Version stamps in the files of the repository.

Every source file carries one line "pechand-version: X.Y.Z (YYYY-MM-DD)" in a comment, near its
top: the version of the last change to that file and its date. The version is a heading of
CHANGELOG.md ("## [X.Y.Z] - date"). KiCad schematics carry it as the "rev" of their title block
(written by tools/electronics/kicad.py), the model also as `pechand_version`, the firmware also
as PECHAND_VERSION.

  python3 tools/version.py stamp   stamp every changed or new file with the newest changelog version
                                   (run after writing the changelog entry, before committing)
  python3 tools/version.py init    stamp every file with the version of its last commit (once)
  python3 tools/version.py check   fail if a file has no stamp or a malformed one
  python3 tools/version.py list    print file, version, date
"""
import datetime
import os
import re
import subprocess
import sys

STAMP = re.compile(r"pechand-version: (\d+\.\d+\.\d+) \((\d{4}-\d{2}-\d{2})\)")
KICAD = re.compile(r'\(rev "(\d+\.\d+\.\d+)"\)\s*\(date "(\d{4}-\d{2}-\d{2})"\)')
COMMENT = {".kicad_sch": None, ".scad": "// {} ", ".h": "// {} ", ".ino": "// {} ", ".py": "# {} ", ".sh": "# {} ",
           ".css": "/* {} */", ".md": "<!-- {} -->", ".html": "<!-- {} -->"}
EXCLUDE = ("exports/", "openscad/old/", "CHANGELOG.md")


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True, check=True).stdout


def newest():
    m = re.search(r"^## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})", open("CHANGELOG.md").read(), re.M)
    return m.group(1), m.group(2)


def files():
    names = git("ls-files").split() + git("ls-files", "--others", "--exclude-standard").split()
    return sorted(n for n in set(names) if os.path.splitext(n)[1] in COMMENT and not n.startswith(EXCLUDE) and os.path.exists(n))


def strip_stamps(text):
    """The content of a file without its version stamps, to tell real changes from stamp changes."""
    text = "\n".join(l for l in text.splitlines() if "pechand-version:" not in l and not KICAD.search(l))
    text = re.sub(r'pechand_version = "[^"]*";', "", text)
    return re.sub(r'#define PECHAND_VERSION "[^"]*"', "", text)


def changed():
    """Files whose content differs from the last commit in more than their version stamps."""
    out = git("status", "--porcelain", "--untracked-files=all")
    names = {line[3:].split(" -> ")[-1] for line in out.splitlines()}
    real = set()
    for n in names:
        try:
            before = subprocess.run(["git", "show", f"HEAD:{n}"], capture_output=True, text=True, check=True).stdout
        except subprocess.CalledProcessError:
            real.add(n)                      # new file
            continue
        if os.path.exists(n) and strip_stamps(open(n).read()) != strip_stamps(before):
            real.add(n)
    return real


def last_commit(name):
    out = git("log", "-1", "--format=%s%n%cs", "--", name).split("\n")
    m = re.search(r"\[(\d+\.\d+\.\d+)\]", out[0]) if out[0] else None
    return (m.group(1), out[1]) if m else None


def put(name, version, date):
    """Write or replace the stamp of one file; returns True if the file changed."""
    text = open(name).read()
    tag = f"pechand-version: {version} ({date})"
    if name.endswith(".kicad_sch"):
        new = KICAD.sub(f'(rev "{version}") (date "{date}")', text, count=1) if KICAD.search(text) else \
            text.replace("  (title_block\n", f'  (title_block\n    (rev "{version}") (date "{date}")\n', 1)
    elif STAMP.search(text):
        new = STAMP.sub(tag, text, count=1)
    else:
        line = COMMENT[os.path.splitext(name)[1]].format(tag).rstrip() + "\n"
        lines = text.splitlines(keepends=True)
        at = 1 if lines and (lines[0].startswith("#!") or lines[0].lower().startswith("<!doctype")) else 0
        new = "".join(lines[:at] + [line] + lines[at:])
    if name.endswith(".scad"):
        new = re.sub(r'^pechand_version = "[^"]*";', f'pechand_version = "{version}";', new, flags=re.M)
    if name.endswith(".h"):
        new = re.sub(r'^#define PECHAND_VERSION "[^"]*"', f'#define PECHAND_VERSION "{version}"', new, flags=re.M)
    if new != text:
        open(name, "w").write(new)
    return new != text


def stamp_of(name):
    text = open(name).read()
    return (KICAD if name.endswith(".kicad_sch") else STAMP).search(text)


def main(cmd):
    version, date = newest()
    if cmd == "check":
        bad = [n for n in files() if not stamp_of(n)]
        for n in bad:
            print("no version stamp:", n)
        print(f"{len(files()) - len(bad)} files stamped, {len(bad)} without a stamp")
        return 1 if bad else 0
    if cmd == "list":
        for n in files():
            m = stamp_of(n)
            print(f"{n:55s} {m.group(1) if m else '-':8s} {m.group(2) if m else ''}")
        return 0
    todo = changed()
    n = 0
    for name in files():
        if cmd == "stamp" and name not in todo:
            continue
        v = (version, date) if (name in todo or cmd == "stamp") else (last_commit(name) or (version, date))
        n += put(name, *v)
    print(f"{n} files stamped (newest version {version}, {date})")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("stamp", "init", "check", "list"):
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
