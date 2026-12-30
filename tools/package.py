#!/usr/bin/env python3
"""Write dist/channel-anything-X.Y.Z.zip: the skill folders, ready to unzip into a skills folder."""
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import version  # noqa: E402

ROOT = version.ROOT


def build(folder):
    number = version.problems()[0]
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f"channel-anything-{number}.zip"
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
        for skill in sorted(p.parent for p in ROOT.glob("skills/*/SKILL.md")):
            for f in sorted(skill.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    z.write(f, f.relative_to(ROOT / "skills").as_posix())
            z.write(ROOT / "LICENSE", f"{skill.name}/LICENSE")  # each folder can be copied on its own
    return target


if __name__ == "__main__":
    print(build(ROOT / "dist"))
