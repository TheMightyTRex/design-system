#!/usr/bin/env python3
"""Fails on each library class an app uses that the gallery never shows.

It lists the block classes in components.css (a top-level .name, with no __ element or -- modifier), finds the ones
the apps use, and fails on each used class that gallery.src.html never shows, as a class in its markup or in its
demo script, or the library's own script builds it for a demo. The apps are:
  STARBOARD_WEB    Starboard's web folder (its *.html, js/ and css/)
  PLUGINS_DIR      the plug-ins repository (starboard-plugins)
  STALLBOARD_DIR   the Stallboard repository
Each path comes from the command line (NAME=path), then the environment, then tools/paths.local.json, then a folder
next to this repository. A path that does not exist is skipped, with a note.

A utility that needs no gallery page is named in tools/coverage-allowed.txt, one per line: the class, a tab, the reason.

Run: python3 tools/check_coverage.py [NAME=path ...] [--unused]. It prints each class that needs a gallery section
and exits 1 when there is one. With --unused it also lists the classes that no app uses and the gallery never shows."""
import json
import os
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = ("STARBOARD_WEB", "PLUGINS_DIR", "STALLBOARD_DIR")
SKIP_DIRS = {".git", "node_modules", "vendor", "dist", "build", "out", "archive", "target"}
# The library's own copies in each app (tools/sync.py writes them), which name every class.
COPIES = re.compile(r"(^|/)(components\.(css|js)|tokens\.css|palettes\.css|ds-components\.css|ds-tokens\.css|ds\.css)$"
                    r"|(^|/)(css|js)/parts/|(^|/)assets/ds/")
SUFFIXES = {".html", ".js", ".mjs", ".css", ".jsx", ".tsx", ".ts", ".vue", ".svelte", ".rs", ".py"}
# A class written in markup, in a script that sets classes, or in a selector.
CLASS_ATTR = re.compile(r"""class(?:Name)?\s*[=:]\s*\\?(["'`])(.*?)\\?\1""", re.S)
# In a script, a class set from an expression: class: frame ? "a a--b" : "a".
CLASS_EXPR = re.compile(r"""\bclass(?:Name)?\s*[:=]\s*([^,;\n}]+)""")
QUOTED = re.compile(r"""(["'`])(.*?)\1""")
CLASS_CALL = re.compile(r"""classList\.(?:add|remove|toggle|contains|replace)\(([^)]*)\)""")
SELECTOR = re.compile(r"(?<![\w$])\.(-?[a-zA-Z_][\w-]*)")
WORD = re.compile(r"[a-zA-Z_][\w-]*")


def blocks():
    css = re.sub(r"/\*.*?\*/", "", (ROOT / "components.css").read_text(), flags=re.S)
    found = set()
    # The class a selector starts with (.wizard-steps .is-now names the block wizard-steps, not is-now).
    for prelude in re.findall(r"([^{};]+)\{", css):
        for selector in prelude.split(","):
            m = re.match(r"\s*(?::(?:where|is)\()?\.(-?[a-zA-Z_][\w-]*)", selector)
            if m and "__" not in m.group(1) and "--" not in m.group(1):
                found.add(m.group(1))
    return found


# With nothing set, the apps are taken to sit next to this repository, as tools/paths.py does.
DEFAULTS = {"STARBOARD_WEB": ROOT.parent / "starboard/web", "PLUGINS_DIR": ROOT.parent / "starboard-plugins",
            "STALLBOARD_DIR": ROOT.parent / "stallboard"}


def paths(argv):
    local = ROOT / "tools" / "paths.local.json"
    saved = json.loads(local.read_text()) if local.exists() else {}
    given = dict(a.split("=", 1) for a in argv if "=" in a)
    out = {}
    for name in NAMES:
        value = given.get(name) or os.environ.get(name) or saved.get(name) or DEFAULTS[name]
        p = pathlib.Path(value).expanduser()
        if p.exists():
            out[name] = p
        else:
            print(f"check_coverage: {name} {p} does not exist, so it is skipped", file=sys.stderr)
    if not out:
        print("check_coverage: no app folder found, so nothing is checked", file=sys.stderr)
    return out


def files(name, base):
    if name == "STARBOARD_WEB":
        tops = [p for p in base.glob("*.html")] + [base / "js", base / "css"]
    else:
        tops = [base]
    for top in tops:
        if top.is_file():
            if not COPIES.search(top.relative_to(base).as_posix()):
                yield top
            continue
        if not top.is_dir():
            continue
        for p in top.rglob("*"):
            rel = p.relative_to(base).as_posix()
            if p.is_file() and p.suffix in SUFFIXES and not (set(p.relative_to(top).parts[:-1]) & SKIP_DIRS) \
                    and not COPIES.search(rel):
                yield p


def used_in(text, is_css):
    words = set()
    if is_css:
        return set(SELECTOR.findall(re.sub(r"/\*.*?\*/", "", text, flags=re.S)))
    for _, value in CLASS_ATTR.findall(text):
        words.update(WORD.findall(value))
    for expr in CLASS_EXPR.findall(text):
        for _, value in QUOTED.findall(expr):
            words.update(WORD.findall(value))
    for args in CLASS_CALL.findall(text):
        words.update(WORD.findall(args))
    for chunk in re.findall(r"""(?:querySelector(?:All)?|closest|matches)\(\s*["'`]([^"'`]*)""", text):
        words.update(SELECTOR.findall(chunk))
    return words


def shown_in_gallery():
    text = (ROOT / "gallery.src.html").read_text()
    words = set()
    for _, value in CLASS_ATTR.findall(text):
        words.update(WORD.findall(value))
    for script in re.findall(r"<script\b[^>]*>(.*?)</script>", text, re.S):
        words.update(WORD.findall(script))
    # The library's script builds some parts the gallery demos by calling it (the toast stack, the line chart).
    words.update(used_in((ROOT / "components.js").read_text(), False))
    return words


def allowed():
    here = ROOT / "tools" / "coverage-allowed.txt"
    out = set()
    if here.exists():
        for line in here.read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                out.add(line.split("\t", 1)[0].strip())
    return out


def main(argv):
    library = blocks()
    used = {}
    for name, base in paths(argv).items():
        for f in files(name, base):
            try:
                text = f.read_text(errors="replace")
            except OSError:
                continue
            for word in used_in(text, f.suffix == ".css") & library:
                used.setdefault(word, set()).add(name)
    shown = shown_in_gallery()
    ok = allowed()
    missing = sorted(c for c in used if c not in shown and c not in ok)
    for c in missing:
        print(f"{c}: used by {', '.join(sorted(used[c]))}, with no gallery section")
    if "--unused" in argv:
        for c in sorted(library - set(used) - shown - ok):
            print(f"unused: {c}")
    if missing:
        print(f"check_coverage: {len(missing)} used classes have no gallery section", file=sys.stderr)
        return 1
    print(f"check_coverage: every used class has a gallery section ({len(used)} used, {len(library)} in the library)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
