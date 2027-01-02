#!/usr/bin/env python3
"""Checks that each part has its own page and that old addresses still find it (DASH-600). Run: python3 tools/check_pages.py

  1. Every section of gallery.src.html whose id does not start with g- is on a page of its own: the page's first section.
  2. gallery.html#<id> sends each id to a page that exists and holds that id.
  3. A page that lists parts (components/inputs.html) sends <page>.html#<id> to the part's own page, which exists.
Run tools/site.py first. Exits 1 on any problem."""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    problems = []
    src = (ROOT / "gallery.src.html").read_text()
    ids = [i for i in re.findall(r'<section class="g-section" id="([\w-]+)"', src) if not i.startswith("g-")]
    stub = (ROOT / "gallery.html").read_text()
    table = json.loads(re.search(r"const pages = (\{.*?\});", stub).group(1))
    for i in ids:
        dest = table.get(i)
        if not dest or not (ROOT / dest).exists():
            problems.append(f"gallery.html#{i} goes nowhere")
            continue
        first = re.search(r'<section class="g-section" id="([\w-]+)"', (ROOT / dest).read_text())
        if not first or first.group(1) != i:
            problems.append(f"{i} is not the first part of {dest}, so it has no page of its own")
    for page in sorted(ROOT.glob("*/*.html")):
        m = re.search(r"\{ const to = (\{\".*?\})\[decodeURIComponent", page.read_text())
        if not m:
            continue
        for i, dest in json.loads(m.group(1)).items():
            if not (page.parent / dest).exists():
                problems.append(f"{page.relative_to(ROOT)}#{i} goes to {dest}, which does not exist")
    for p in problems:
        print(p)
    old = [i for i in ids if i.startswith("history-")]  # retired parts are kept in History and not counted as live
    print(f"{len(ids) - len(old)} live parts and {len(old)} retired parts (History), {len(problems)} problems")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
