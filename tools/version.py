#!/usr/bin/env python3
"""Keep one version number in every file, and read release notes from CHANGELOG.md.

  python tools/version.py check            every file agrees, and the changelog has an entry
  python tools/version.py check v1.2.3     the same, and equal to this tag
  python tools/version.py set 1.2.3        write a new number everywhere
  python tools/version.py notes 1.2.3      print the changelog entry
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PLUGIN = re.compile(r'("version": ")([^"]+)(")')
SKILL = re.compile(r'(?m)^(  version: ")([^"]+)(")')


def files():
    yield ROOT / ".claude-plugin/plugin.json", PLUGIN
    for skill in sorted(ROOT.glob("skills/*/SKILL.md")):
        yield skill, SKILL


def notes(version):
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    m = re.search(rf"(?ms)^## \[{re.escape(version)}\][^\n]*\n(.*?)(?=^## \[|^\[[^\]]+\]: |\Z)", text)
    return m[1].strip() if m else ""


def problems(tag=None):
    found = {}
    for path, pattern in files():
        m = pattern.search(path.read_text(encoding="utf-8"))
        found[path.relative_to(ROOT).as_posix()] = m[2] if m else "missing"
    versions = set(found.values())
    out = [] if len(versions) == 1 else ["versions differ: " + ", ".join(f"{k} {v}" for k, v in found.items())]
    version = found[".claude-plugin/plugin.json"]
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        out.append(f"{version} is not X.Y.Z")
    if tag and tag != f"v{version}":
        out.append(f"tag {tag} does not match version {version}")
    if not notes(version):
        out.append(f"CHANGELOG.md has no entry for {version}")
    return version, out


def main(argv):
    command, value = (argv + ["", ""])[:2]
    if command == "check":
        version, out = problems(value)
        print("\n".join(out) or f"{version} everywhere")
        return 1 if out else 0
    if command == "set" and re.fullmatch(r"\d+\.\d+\.\d+", value):
        for path, pattern in files():
            text = path.read_text(encoding="utf-8")
            path.write_bytes(pattern.sub(rf"\g<1>{value}\g<3>", text, count=1).encode("utf-8"))
        return 0
    if command == "notes" and notes(value.lstrip("v")):
        print(notes(value.lstrip("v")))
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
