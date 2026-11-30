#!/usr/bin/env python3
# pechand-version: 0.49.0 (2026-11-30)
"""Version stamps in the files of the repository.

Every source file carries one line "pechand-version: X.Y.Z (YYYY-MM-DD)" in a comment, near its
top: the version of the last change to that file and its date. The version is a heading of
CHANGELOG.md ("## [X.Y.Z] - date"). KiCad schematics and boards (.kicad_sch, .kicad_pcb) carry it
as the "rev" and "date" of their title block, in whatever layout KiCad saved them (one line or
several, either order); the board prints it in its silkscreen through ${REVISION}. KiCad
footprints and symbol libraries (.kicad_mod, .kicad_sym) carry the stamp line inside a
description, and KiCad rule files (.kicad_dru) in a "#" comment. The model also carries it as
`pechand_version`, the firmware as PECHAND_VERSION.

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
KICAD = re.compile(r'\(rev "(\d+\.\d+\.\d+)"\)\s*\(date "(\d{4}-\d{2}-\d{2})"\)')   # kicad.py's one-line form
TITLE = re.compile(r"\(title_block\b(?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)")                       # a title block, any layout
REV = re.compile(r'\(rev "([^"]*)"\)')
DATE = re.compile(r'\(date "([^"]*)"\)')
TITLED = (".kicad_sch", ".kicad_pcb")      # stamp = title block rev + date
INLINE = (".kicad_mod", ".kicad_sym")      # stamp line inside a description; never inserted by this script
COMMENT = {".kicad_sch": None, ".kicad_pcb": None, ".kicad_mod": None, ".kicad_sym": None, ".kicad_dru": "# {} ", ".scad": "// {} ", ".h": "// {} ", ".ino": "// {} ", ".py": "# {} ", ".sh": "# {} ",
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


class Stamp:
    """Version and date of a stamp, as match groups 1 and 2 (like the regular expressions)."""
    def __init__(self, version, date):
        self.v = (None, version, date)

    def group(self, i):
        return self.v[i]


def title_stamp(text):
    """Rev and date of the first title block of a KiCad schematic or board, in any layout."""
    t = TITLE.search(text)
    if not t:
        return None
    r, d = REV.search(t.group(0)), DATE.search(t.group(0))
    if r and d and re.fullmatch(r"\d+\.\d+\.\d+", r.group(1)) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", d.group(1)):
        return Stamp(r.group(1), d.group(1))
    return None


def strip_stamps(text):
    """The content of a file without its version stamps, to tell real changes from stamp changes."""
    text = re.sub(r"pechand-version: \d+\.\d+\.\d+ \(\d{4}-\d{2}-\d{2}\)", "", text)
    t = TITLE.search(text)
    if t:
        block = DATE.sub('(date "")', REV.sub('(rev "")', t.group(0)))
        text = text[:t.start()] + block + text[t.end():]
    text = "\n".join(l for l in text.splitlines() if not KICAD.search(l))
    text = re.sub(r'pechand_version = "[^"]*";', "", text)
    return re.sub(r'#define PECHAND_VERSION "[^"]*"', "", text)


def changed():
    """Files whose content differs from the last commit in more than their version stamps."""
    out = git("status", "--porcelain", "--untracked-files=all")
    names = {line[3:].split(" -> ")[-1] for line in out.splitlines()}
    real = set()
    for n in names:
        if n.startswith(EXCLUDE) or os.path.splitext(n)[1] not in COMMENT:
            continue                         # only files that carry a stamp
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
    ext = os.path.splitext(name)[1]
    if ext in TITLED:
        new = set_title_stamp(text, version, date)
    elif STAMP.search(text):
        new = STAMP.sub(tag, text, count=1)
    elif ext in INLINE:
        return False                     # no place to insert one: written by the generator (check reports it)
    else:
        line = COMMENT[ext].format(tag).rstrip() + "\n"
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


def set_title_stamp(text, version, date):
    """Write rev and date into the title block, keeping its layout: values replaced where they are,
    missing entries added on lines of their own, a missing title block added after the paper line."""
    t = TITLE.search(text)
    if not t:
        m = re.search(r"^([ \t]*)\(paper [^)]*\)\n", text, re.M)
        at = m.end() if m else text.index("\n") + 1
        ind = m.group(1) if m else "  "
        return text[:at] + f'{ind}(title_block\n{ind}  (date "{date}")\n{ind}  (rev "{version}")\n{ind})\n' + text[at:]
    block = t.group(0)
    for rx, key, val in ((DATE, "date", date), (REV, "rev", version)):
        if rx.search(block):
            block = rx.sub(f'({key} "{val}")', block, count=1)
        else:
            ind = re.search(r"\n(\s+)\(", block)
            ind = ind.group(1) if ind else "    "
            block = block.replace("(title_block", f'(title_block\n{ind}({key} "{val}")', 1)
    return text[:t.start()] + block + text[t.end():]


def stamp_of(name):
    text = open(name).read()
    return title_stamp(text) if os.path.splitext(name)[1] in TITLED else STAMP.search(text)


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
