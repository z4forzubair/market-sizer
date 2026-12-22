#!/usr/bin/env python3
"""Build dist/market-sizer.zip, the file people upload to Claude, ChatGPT or Gemini.

SKILL.md sits at the top level of the zip, because Gemini needs it there.
"""
import os
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "market-sizer")
ZIP = os.path.join(ROOT, "dist", "market-sizer.zip")


def skill_files():
    """Path inside the skill -> content, with the same line endings on every system."""
    out = {}
    for folder, dirs, names in os.walk(SKILL):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for n in names:
            if n != ".DS_Store":
                path = os.path.join(folder, n)
                with open(path, "rb") as f:
                    out[os.path.relpath(path, SKILL).replace(os.sep, "/")] = \
                        f.read().replace(b"\r\n", b"\n")
    return out


if __name__ == "__main__":
    os.makedirs(os.path.dirname(ZIP), exist_ok=True)
    with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(skill_files().items()):
            z.writestr(name, data)
    print(ZIP)
