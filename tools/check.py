#!/usr/bin/env python3
"""Consistency checks for this repository: python3 tools/check.py"""
import json
import os
import re
import sys
import zipfile

from build import ROOT, SKILL, ZIP, skill_files

NAME = "market-sizer"
MANIFESTS = (".claude-plugin/plugin.json", ".cursor-plugin/plugin.json", "plugin.json")
errors = []


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return f.read()


def main():
    manifests = {p: json.loads(read(p)) for p in MANIFESTS}
    for p, m in manifests.items():
        if m.get("name") != NAME:
            errors.append("%s: name must be %s" % (p, NAME))
    for key in ("version", "description"):
        if len({m.get(key) for m in manifests.values()}) != 1:
            errors.append("the manifests have different values for '%s'" % key)
    for p in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
        if [e.get("name") for e in json.loads(read(p)).get("plugins", [])] != [NAME]:
            errors.append("%s: expected one plugin, %s" % (p, NAME))

    text = read("skills/%s/SKILL.md" % NAME)
    front = re.match(r"---\n(.*?)\n---\n", text, re.S)
    meta = dict(line.split(": ", 1) for line in front.group(1).split("\n")) if front else {}
    if set(meta) != {"name", "description"}:
        errors.append("SKILL.md: keep only name and description, so every app accepts it")
    if meta.get("name") != NAME:
        errors.append("SKILL.md: name must be %s" % NAME)
    desc = meta.get("description", "")
    if not 0 < len(desc) <= 1024 or re.search(r"[<>]", desc):
        errors.append("SKILL.md: description must be 1 to 1024 characters with no angle brackets")
    for ref in set(re.findall(r"(?:references|scripts)/[\w.-]+\w", text)):
        if not os.path.isfile(os.path.join(SKILL, ref)):
            errors.append("SKILL.md: points to %s, which does not exist" % ref)

    try:
        with zipfile.ZipFile(ZIP) as z:
            packed = {n: z.read(n) for n in z.namelist()}
    except OSError:
        packed = None
    if packed != skill_files():
        errors.append("dist/market-sizer.zip is out of date: run python3 tools/build.py")

    print("\n".join("- " + e for e in errors) if errors else "ok")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
