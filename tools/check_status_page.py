#!/usr/bin/env python3
"""Checks the status page markup (templates/status-page.html and the gallery's demo): every uptime strip is a
role="img" with a label that counts its cells, every service row has a word chip, every group has a heading, and
the page has one h1. Run: python3 tools/check_status_page.py. Exits 1 on any problem."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parent.parent
problems = []
def check(name, text):
    for strip in re.finditer(r'<div class="uptime-strip"([^>]*)>(.*?)</div>', text, flags=re.S):
        attrs, inner = strip.groups()
        cells = inner.count('class="uptime-strip__cell"')
        label = re.search(r'aria-label="([^"]*)"', attrs)
        if 'role="img"' not in attrs or not label:
            problems.append(f"{name}: an uptime strip has no role=img and label"); continue
        hours = sum(int(n) for n in re.findall(r"(\d+) hours?", label.group(1).split(":", 1)[-1]))
        if hours != cells:
            problems.append(f"{name}: strip label counts {hours} hours but has {cells} cells ({label.group(1)})")
    for row in re.findall(r'<li class="status-row">(.*?)</li>', text, flags=re.S):
        if not re.search(r'class="chip"[^>]*>.*?(Up|Slow|Down)<', row, flags=re.S):
            problems.append(f"{name}: a service row has no Up, Slow or Down chip")
    for g in re.findall(r'<section class="status-group" aria-labelledby="([^"]+)"', text):
        if f'id="{g}"' not in text:
            problems.append(f"{name}: group heading {g} is missing")
tpl = (root / "templates/status-page.html").read_text()
check("templates/status-page.html", tpl)
if len(re.findall(r"<h1\b", tpl)) != 1:
    problems.append("templates/status-page.html: needs exactly one h1")
g = (root / "gallery.src.html").read_text()
check("gallery.src.html", g[g.index('id="status-page"'):g.index('id="rows"')])
print("\n".join(problems) or "Status page: strips, chips and headings are in order.")
sys.exit(1 if problems else 0)
