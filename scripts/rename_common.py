#!/usr/bin/env python3
"""Rename Nek5000 inline COMMON blocks per source file.

Walks a Nek5000 core directory and rewrites
  COMMON /<NAME>/
into
  COMMON /<name>_<basename>/
for NAME in {CTMP0, CTMP1, SCRNS, SCRUZ, SCREV, SCRVH, SCRMG, SCRCH, SCRSF,
             SCRCG, SCRHI}, except in files that INCLUDE 'SCRCT'
(connect1.f, hrefine.f, map2.f, reader_rea.f), where the 5 SCRCT-shared
blocks {CTMP1, SCRMG, SCREV, SCRVH, SCRCH} are left untouched.

Usage: rename_common.py <path-to-Nek5000-core>
"""
import os
import re
import sys

TARGETS = ["CTMP0", "CTMP1", "SCRNS", "SCRUZ", "SCREV", "SCRVH",
           "SCRMG", "SCRCH", "SCRSF", "SCRCG", "SCRHI"]
KEEP_IF_SCRCT = {"CTMP1", "SCRMG", "SCREV", "SCRVH", "SCRCH"}

INC_SCRCT = re.compile(r"\s*[Ii][Nn][Cc][Ll][Uu][Dd][Ee]\s*['\"]SCRCT['\"]")


def includes_scrct(path):
    with open(path, errors="replace") as f:
        return any(INC_SCRCT.match(line) for line in f)


def rewrite(path):
    base = os.path.splitext(os.path.basename(path))[0]
    keep = KEEP_IF_SCRCT if includes_scrct(path) else set()
    with open(path, errors="replace") as f:
        text = f.read()
    changed = 0
    for name in TARGETS:
        if name in keep:
            continue
        pat = re.compile(r"(?i)(\bcommon\s*)/" + name + r"/")
        new_name = "/" + name.lower() + "_" + base + "/"
        text, n = pat.subn(lambda m: m.group(1) + new_name, text)
        changed += n
    if changed:
        with open(path, "w") as f:
            f.write(text)
    return changed


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(1)
    root = sys.argv[1]
    total_files = 0
    total_subs = 0
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if not fn.endswith(".f"):
                continue
            p = os.path.join(dirpath, fn)
            n = rewrite(p)
            if n:
                print(f"{p}: {n}")
                total_files += 1
                total_subs += n
    print(f"---\n{total_subs} substitutions across {total_files} files")


if __name__ == "__main__":
    main()
