#!/usr/bin/env python3
"""Builds the design system site, one page for each part, from the sources. Run: python3 tools/site.py

  Sources                          Pages
  gallery.src.html                 foundations/*.html, components/*.html, patterns/*.html (PARTS below): a page for each
                                   group, and when a group has more than one part, a page for each part in a folder named
                                   for the group (components/inputs/fields.html); the group page then lists its parts
  docs/*.md                        guides/*.html (GUIDES below), with a left menu, contents and Previous and Next
  icons.svg                        foundations/icons.html
  tokens.css                       foundations/tokens.html (every token, by theme)
  (all of them)                    index.html (the landing page), search.html and search-index.js
  (the old address)                gallery.html: a stub that sends each old #section address to its new page

Change this script or its sources, never the pages. The header, menus, Display slide-out and footer come from
tools/sitepage.py, which the resources pages and the boards use too, so every page has the same menu.
Run it after any change to gallery.src.html or docs/*.md, then tools/build.py for the resources and boards.
It stops with an error when a gallery section belongs to no page, so a new section is never lost."""
import html
import json
import pathlib
import re
import sys

import markdown

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build  # noqa: E402
import sitepage  # noqa: E402

# Where each page starts in the gallery: (first section, area, file, name, icon, what it holds). A page runs to the
# section before the next start. The order here is the order of the menu and of Previous and Next.
PARTS = [
    ("colour", "foundations", "colour", "Colour", "sparkles", "Role names for every colour, and how a theme changes the values."),
    ("palettes", "foundations", "accent-colours", "Accent colours", "sliders-horizontal", "The accent colours and the rules they keep in every theme."),
    ("type", "foundations", "type-space-icons", "Type, space and icons", "layout-grid", "One typeface, the size and space scales and the icon sizes."),
    ("side-nav", "components", "shell", "Shell", "app-window", "The side menu and header, the phone menu, page head, footer, Display, banners, alerts and the command palette."),
    ("menu-rows", "components", "menus-and-tabs", "Menus and tabs", "list", "How a 2nd level menu row condenses to icons with the current tab in full, with live examples and its accessibility."),
    ("buttons", "components", "actions", "Actions", "play", "Buttons and menu buttons."),
    ("fields", "components", "inputs", "Inputs", "pencil", "Fields, choices, filters, combobox, tag input, secret field, schedule and the error summary."),
    ("status", "components", "content", "Content", "file-text", "Status, tooltips, facts, charts, rows, tables, notices, toasts, callouts, disclosure and the log viewer."),
    ("cards", "components", "containers", "Panels, cards and tabs", "layout-grid", "Panels and cards, and tabs."),
    ("media", "components", "media", "Covers, media and shelves", "film", "Covers and media cards, the A to Z list, load more, series header and shelf."),
    ("toolbar", "components", "settings-and-tools", "Settings and toolbars", "settings", "The section toolbar, settings rows, the save bar, settings patterns, the folder picker, timeline and calendar."),
    ("slide-out", "components", "slide-outs-and-dialogs", "Slide-outs and dialogs", "panel-right-open", "The slide-out and the dialog."),
    ("page-topics", "components", "app-patterns", "App patterns", "gauge", "Starboard's own patterns: page topics, the update list, places and service logos, the dashboard, show once, a wizard in a slide-out and folding sections."),
    ("preview-stage", "components", "broadcast-and-studio", "Broadcast and studio", "film", "A preview stage, colour field, schedule grid, break board, workspace side tree, media intake and audio trimmer, for a desktop studio."),
    ("origin-badge", "components", "settings-patterns", "Settings patterns", "sliders-horizontal", "An origin badge, and one Reset named for its field with an undo notice. Also a level that hides until needed, a sticky result preview and a settings workspace."),
    ("pairs", "components", "settings-fields", "Settings fields", "list-checks", "Parts made for settings pages: a key and value list, a test connection field and a dependent field group. Also the task runner and the people and permission grid."),
    ("settings-form", "components", "settings-form", "Settings form", "sliders-horizontal", "One settings schema drawn as a page: every kind, saving at once or with Save changes, secrets, needs restart, show if, Test and More settings."),
    ("which", "patterns", "choosing", "Choosing", "list-checks", "Slide-out, dialog or page, and which item to use."),
    ("wizard", "patterns", "wizard", "Wizard", "list-ordered", "Every job done in steps: the pieces, and signing in to a service."),
    ("terminal", "patterns", "terminal", "Terminal", "terminal", "How a wizard appears and behaves in a terminal."),
    ("events", "patterns", "lists-and-changes", "Lists and changes", "history", "The event list, what will change, earlier and later, and recent checks."),
    ("help-article", "patterns", "help", "Help", "circle-help", "The help article, the help centre and what is new."),
    ("retiring", "patterns", "dates", "Dates", "calendar", "Retiring something, dated changes and time ago."),
    ("set-form", "patterns", "settings", "Settings", "settings", "The rules every settings page keeps: saving by group, where a value comes from, secrets, errors, tests and previews, with the sources."),
    ("history-header", "history", "shell", "Shell (old)", "archive", "Retired: the icon rail with a two-row header, and the phone menu drawer. Replaced by the side menu and header."),
    ("history-menu-tabs", "history", "menus-and-tabs", "Menus and tabs (old)", "archive", "Retired: the icons-only level 2 menu. Replaced by the one tabs part with More."),
]
AREAS = {
    "foundations": ("Foundations", "Colour, accent colours, type, space and icons: the values every component uses."),
    "components": ("Components", "Every component of the shared library, live, with its markup and rules."),
    "history": ("History", "Retired components, kept for history only, with the same pages as where they were and a link to what replaced each."),
    "patterns": ("Patterns", "How components work together: choosing, the wizard, the terminal, help, dates and settings."),
}

# The guides: file in docs/, page name, group.
GUIDES = [
    ("DESIGN-SYSTEM", "Design system", "Design"), ("LIBRARY", "Component library", "Design"), ("COMPONENTS", "Components by area", "Design"),
    ("WIZARD", "Wizard", "Patterns"), ("TERMINAL", "Terminal", "Patterns"),
    ("CONTENT-DESIGN", "Content design", "Words"), ("HELP-WRITING", "Help writing", "Words"), ("CHANGELOGS", "Changelogs", "Words"),
    ("ALT-TEXT", "Alt text", "Words"), ("SCREENSHOTS", "Screenshots", "Words"),
    ("ACCESSIBILITY", "Accessibility", "Accessibility and security"), ("WCAG", "WCAG 2.2 AA", "Accessibility and security"),
    ("SECURITY-CHECKS", "Security checks", "Accessibility and security"),
    ("AI-CHECKS", "AI-triggered checks", "Accessibility and security"),
]
GUIDE_SLUG = {n: n.lower() for n, _, _ in GUIDES}

GALLERY = (ROOT / "gallery.src.html").read_text()
SITE_CSS = re.search(r"<style>(.*?)</style>", GALLERY, re.S).group(1)
# The page-shell rules of the old gallery are replaced by sitepage's; the demo rules stay.
SITE_CSS = re.sub(r"^\s*\.g-(shell|nav)[^\n]*\n", "", SITE_CSS, flags=re.M)
SITE_CSS = re.sub(r"@media \(max-width: 860px\) \{[^}]*(\{[^}]*\}[^}]*)*\}\s*", "", SITE_CSS)
SITE_CSS = re.sub(r"\n\s*\}\s*$", "\n", SITE_CSS)  # the cut above can leave the media block's closing brace behind, which hid every rule after it

# Nothing in a demo may stick to the window: in the apps the topic tabs, the A to Z list, the save bar and a table head stick
# under the app's header, but in a demo they would cover the demo's own text and the site's header as the page scrolls.
SITE_CSS += "\n  .g-demo :is(.topic-tabs, .save-bar, .table th, .table thead th) { position: static; }\n"
SITE_CSS += "  .g-demo .az-jump { position: relative; top: auto; }  /* not sticky, but still the box its scroll cue is placed in */\n"
SITE_CSS += "\n  .g-notes .g-note-h { font-size: var(--text-sm); font-weight: 700; margin-bottom: var(--space-1); }\n"

pages = []  # every page written: dicts for the search index and the stub


def sections():
    """Every gallery section in order: (id, html)."""
    out, pos = [], 0
    for m in re.finditer(r'<section class="g-section" id="([\w-]+)"', GALLERY):
        if m.start() < pos:
            continue  # inside the one before
        depth, i = 0, m.start()
        for t in re.finditer(r"<section\b|</section>", GALLERY[i:]):
            depth += 1 if t.group(0) == "<section" else -1
            if depth == 0:
                end = i + t.end()
                break
        out.append((m.group(1), GALLERY[i:end]))
        pos = end
    return out


def panels():
    """The slide-outs the demos open: id -> html."""
    tail = GALLERY[GALLERY.index("<!-- Slide-outs used by the demos -->"):GALLERY.index('<script src="components.js">')]
    out = {}
    for panel_id, html_ in sitepage.layer(tail).items():
        out[panel_id] = html_
    return out


def chunks():
    """The demo script, in pieces by section: id -> code. The old gallery menu code is dropped."""
    js = GALLERY[GALLERY.index("<script>\n  // @chunk colour"):GALLERY.rindex("</script>")]
    out = {}
    for m in re.finditer(r"  // @chunk ([\w-]+)\n(.*?)(?=  // @chunk |\Z)", js, re.S):
        out[m.group(1)] = m.group(2)
    out.pop("site-menu", None)
    return out


def esc(text):
    return html.escape(text, quote=True)


def crumbs(items):
    """A trail ending at the current page: items is [(name, path or None)], paths from the site root."""
    parts = []
    for name, path in items:
        parts.append(f'<li><a href="{path}">{esc(name)}</a></li>' if path else f'<li aria-current="page">{esc(name)}</li>')
    return f'<nav class="breadcrumbs s-crumbs" aria-label="Breadcrumb"><ol>{"".join(parts)}</ol></nav>'


def pager(prev, nxt):
    """Previous and Next links: each is (name, path) or None."""
    if not prev and not nxt:
        return ""
    a = f'<a class="s-prev" href="{prev[1]}" rel="prev"><small>Previous</small><span>{esc(prev[0])}</span></a>' if prev else ""
    b = f'<a class="s-next" href="{nxt[1]}" rel="next"><small>Next</small><span>{esc(nxt[0])}</span></a>' if nxt else ""
    return f'<nav class="s-pager" aria-label="Previous and next">{a}{b}</nav>'


def write(rel, text, *, expand=True):
    out, missing = build.expand(text) if expand else (text, [])
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(out)
    if missing:
        print(rel, "missing icons:", ", ".join(missing))


def main():
    secs = sections()
    sec_ids = [i for i, _ in secs]
    starts = [p[0] for p in PARTS]
    for s in starts:
        if s not in sec_ids:
            sys.exit(f"tools/site.py: PARTS starts at {s}, which is not a section of gallery.src.html")
    if sec_ids[0] != starts[0]:
        sys.exit(f"tools/site.py: section {sec_ids[0]} comes before the first page; add a page that starts at it")
    # Give each section to the page it falls in.
    owner, current = {}, None
    for i, _ in secs:
        current = i if i in starts else current
        owner[i] = current
    by_start = {}
    for i, h in secs:
        by_start.setdefault(owner[i], []).append((i, h))
    panel_html, script_chunks = panels(), chunks()

    # Each part has its own page (DASH-600). A page's parts are its sections whose id does not start with g-; a g- section
    # is a demo of the part before it and stays on that part's page. A page with one part is that part's page. A page
    # with more lists its parts as cards, and each part is <area>/<page>/<part>.html.
    site = []  # every page in reading order
    for part in PARTS:
        start, area, slug, name, icon, summary = part
        split = []
        for i, h in by_start[start]:
            if i.startswith("g-") and split:
                split[-1][1].append((i, h))
            else:
                split.append((i, [(i, h)]))
        group_rel = f"{area}/{slug}.html"
        if len(split) == 1:
            site.append({"rel": group_rel, "part": part, "name": name, "summary": summary, "secs": by_start[start], "kind": "page"})
            continue
        kids = [{"rel": f"{area}/{slug}/{i}.html", "part": part, "name": heading_of(s[0][1]), "summary": blurb_of(s[0][1]) or summary,
                 "secs": s, "kind": "part"} for i, s in split]
        site.append({"rel": group_rel, "part": part, "name": name, "summary": summary, "secs": [], "kind": "group", "kids": kids})
        site.extend(kids)
    # Where every id lives, so a link to #media from another page goes to the page that has it.
    page_of = {}
    for entry in site:
        for i, h in entry["secs"]:
            page_of[i] = entry["rel"]
            for m in re.finditer(r'\sid="([\w-]+)"', h):
                page_of.setdefault(m.group(1), entry["rel"])

    for entry in site:
        if entry["kind"] == "group":
            GROUPS[entry["part"][0]] = entry["kids"]

    # The header's second row for each area, and the guides' own pages.
    menu = {}
    for area in AREAS:
        menu[area] = [[f"{p[1]}/{p[2]}.html", p[4], p[3]] for p in PARTS if p[1] == area]
    # Tokens and Icons are foundations pages written by their own functions; the guides are the written rules (GUIDES).
    menu["foundations"] += [["foundations/tokens.html", "palette", "Tokens"], ["foundations/icons.html", "image", "Icons"]]
    menu["guides"] = [[f"guides/{n.lower()}.html", "book-open", title] for n, title, _ in GUIDES]
    (HERE / "site-menu.json").write_text(json.dumps(menu, indent=1) + "\n")
    importlib_reload()
    # Pages in reading order, for Previous and Next within an area.
    order = {a: [(p[3], f"{p[2]}.html") for p in PARTS if p[1] == a] for a in AREAS}

    for k, entry in enumerate(site):
        render(entry, site[k - 1] if k else None, site[k + 1] if k + 1 < len(site) else None, page_of, panel_html, script_chunks)

    foundations_extras()
    tokens_page()
    guides(page_of)
    landings(by_start)
    write_search_and_stub(page_of)
    print(len(pages), "pages")


RETIRED = ('<div class="page-banner" data-tone="warning" role="note">{{i:archive}}<p class="page-banner__text"><strong>Retired.</strong> '
           'This is kept for history only, as the design system retired it. Do not use it in new work.</p>'
           '<div class="page-banner__actions"><a class="btn" href="%s">%s</a></div></div>')
REPLACED_BY = {"shell": ("Go to Shell", "components/shell.html"), "menus-and-tabs": ("Go to Menus and tabs", "components/menus-and-tabs.html")}


def heading_of(h):
    return html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h2[^>]*>(.*?)</h2>", h, re.S).group(1))).strip()


def blurb_of(h):
    m = re.search(r"<header>.*?<p[^>]*>(.*?)</p>", h, re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", m.group(1))).strip() if m else ""


def render(entry, before, after, page_of, panel_html, script_chunks):
    """Writes one page of the site: a part, a page of one part, or a page that lists its parts."""
    rel, (start, area, slug, gname, icon, gsummary) = entry["rel"], entry["part"]
    name, summary = entry["name"], entry["summary"]
    root = "../" * rel.count("/")
    group_rel = f"{area}/{slug}.html"
    secs_here = entry["secs"]
    body_secs = "\n\n".join(h for _, h in secs_here)
    # The labels in the notes under each demo (Behaviour, Classes) are headings in the source; here they are
    # labels, so no heading is skipped.
    body_secs = re.sub(r"<div><h[34]>(.*?)</h[34]>", r'<div><p class="g-note-h">\1</p>', body_secs)
    # A part's page is one folder deeper than the gallery it was written for: a link up to another part of the site gains a level.
    if entry["kind"] == "part":
        up = lambda t: re.sub(r'((?:href|src)=")\.\./(?=(?:resources|patterns|foundations|guides|areas|templates|components)/)', r"\1../../", t)
        body_secs = up(body_secs)
    here_ids = set(re.findall(r'\sid="([\w-]+)"', body_secs))
    def fix(m):
        target = m.group(1)
        if target in here_ids or target not in page_of:
            return m.group(0)
        return f'href="{root}{page_of[target]}#{target}"'
    body_secs = re.sub(r'href="#([\w-]+)"', fix, body_secs)
    # The site header already holds the Display slide-out, so a demo that opens it uses that one (one id per page).
    used_panels = "".join(h for pid, h in panel_html.items() if pid != "g-panel-display" and f'data-opens="{pid}"' in body_secs)
    used_panels = re.sub(r'href="#([\w-]+)"', fix, used_panels)
    script = "".join(code for cid, code in script_chunks.items() if f'id="{cid}"' in body_secs)
    script = script.replace('.g-nav ol a', '.site-header__tabs a')
    trail = [("Home", f"{root}index.html"), (AREAS[area][0], f"{root}{area}/index.html")]
    if entry["kind"] == "part":
        group = [e for e in pages_of_group(entry)]
        sibs = [(e["name"], root + e["rel"]) for e in group]
        nav_head, trail = gname, trail + [(gname, root + group_rel), (name, None)]
    else:
        sibs = [(p[3], f"{root}{p[1]}/{p[2]}.html") for p in PARTS if p[1] == area]
        nav_head, trail = AREAS[area][0], trail + [(name, None)]
    links = [(f"#{i}", heading_of(h)) for i, h in secs_here] if len(secs_here) > 1 else []
    if entry["kind"] == "group":
        cards = "".join(f'<li class="card"><h2 class="card__title"><a href="{slug}/{e["rel"].rsplit("/", 1)[1]}">{esc(e["name"])}</a></h2>'
                        f'<p>{esc(e["summary"])}</p></li>' for e in entry["kids"])
        banner = RETIRED % (root + REPLACED_BY[slug][1], REPLACED_BY[slug][0]) if area == "history" else ""
        main_html = (f'<div class="s-landing">{banner}<div class="page-head"><div class="page-head__text"><h1>{esc(name)}</h1>'
                     f'<p class="page-head__summary">{esc(summary)} Each part has its own page.</p></div></div>'
                     f'<ul class="s-cards cards">{cards}</ul></div>')
        # The old addresses: inputs.html#fields opens the Fields page.
        moved = {i: e["rel"].split("/", 1)[1].split("/", 1)[1] for e in entry["kids"] for i, h in e["secs"]
                 for i in [i] + re.findall(r'\sid="([\w-]+)"', h)}
        moved = {i: f"{slug}/{f}" for i, f in moved.items()}
        script += ("\n  // An old address such as " + slug + ".html#part opens that part's own page.\n"
                   f"  {{ const to = {json.dumps(moved)}[decodeURIComponent(location.hash.slice(1))]; if (to) location.replace(to + location.hash); }}\n")
    else:
        main_html = (f'<div class="g-main"><div class="page-head"><div class="page-head__text"><h1>{esc(name)}</h1>'
                     f'<p class="page-head__summary">{esc(summary)}</p></div></div>\n{body_secs}\n</div>')
    script = f"<script>\n{script}\n</script>" if script.strip() else ""
    pg = lambda e: (e["name"], root + e["rel"]) if e else None
    body = crumbs(trail) + main_html + pager(pg(before), pg(after))
    text = sitepage.page(root=root, main=area, current=group_rel, title=name, body=body, topics=links, css=SITE_CSS,
                         note="Made by tools/site.py from gallery.src.html", script=script)
    text = text.replace("\n</body>", f"\n{used_panels}\n</body>", 1)
    write(rel, text)
    text_only = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body_secs))
    heads = re.findall(r"<h[23][^>]*>(.*?)</h[23]>", body_secs, re.S)
    pages.append({"title": name, "area": AREAS[area][0], "url": rel, "summary": summary,
                  "text": html.unescape(" ".join(re.sub(r"<[^>]+>", "", h) for h in heads)) + " " + html.unescape(text_only)[:1200]})


GROUPS = {}


def pages_of_group(entry):
    return GROUPS[entry["part"][0]]


def importlib_reload():
    """sitepage read site-menu.json when it was imported; read it again now it is written."""
    for key, items in json.loads((HERE / "site-menu.json").read_text()).items():
        sitepage.SUB[key] = [tuple(p) for p in items]


def foundations_extras():
    """The icons page: every icon in the sprite, from icons.svg."""
    names = sorted(re.findall(r'<symbol id="i-([\w-]+)"', (ROOT / "icons.svg").read_text()))
    items = "".join(f'<li>{{{{i:{n}}}}}<code>{n}</code></li>' for n in names)
    body = (f'<div class="g-main"><div class="page-head"><div class="page-head__text"><h1>Icons</h1>'
            f'<p class="page-head__summary">{len(names)} icons from Lucide, drawn at 16, 18 and 20px with a 2px stroke. Use one with '
            f'<code>&lt;use href="#i-&lt;name&gt;"&gt;</code>. Every icon sits beside words or has a name for screen readers.</p></div></div>'
            f'<section class="g-section" id="all-icons" aria-labelledby="all-icons-h"><header><h2 id="all-icons-h">All icons</h2></header>'
            f'<ul class="s-icons">{items}</ul></section></div>')
    rel = "foundations/icons.html"
    PARTS_F = [p for p in PARTS if p[1] == "foundations"]
    sibs = [(p[3], f"{p[2]}.html") for p in PARTS_F] + [("Tokens", "tokens.html"), ("Icons", "icons.html")]
    last = PARTS_F[-1]
    body = (crumbs([("Home", "../index.html"), ("Foundations", "../foundations/index.html"), ("Icons", None)]) + body +
            pager(("Tokens", "tokens.html"), ("Shell", "../components/shell.html")))
    write(rel, sitepage.page(root="../", main="foundations", current=rel, title="Icons", body=body, css=SITE_CSS,
                             note="Made by tools/site.py from icons.svg"))
    pages.append({"title": "Icons", "area": "Foundations", "url": rel, "summary": "Every icon in the sprite.", "text": " ".join(names)})


THEME_SELECTORS = [("Light", re.compile(r"^:root$")), ("Dark", re.compile(r'^:root\[data-theme="dark"\]$')),
                   ("High contrast", re.compile(r"^:root\.pref-contrast$")),
                   ("High contrast dark", re.compile(r'^:root\.pref-contrast\[data-theme="dark"\]'))]
TOKEN_GROUPS = [("Colour roles", ("--color-",)), ("Status tones", ("--status-",)), ("Charts and series", ("--chart-", "--series-", "--media-")),
                ("Type", ("--text-", "--font", "--weight-", "--leading-")), ("Space", ("--space-",)),
                ("Size, corners and layers", ("--control-", "--icon-", "--radius", "--header-", "--tabs-", "--rail-", "--focus-", "--z-")),
                ("Shadows and glass", ("--shadow-", "--glass-"))]


def read_tokens():
    """{name: {theme: value}} from tokens.css: the value each theme's block gives, in file order."""
    text = re.sub(r"/\*.*?\*/", "", (ROOT / "tokens.css").read_text(), flags=re.S)
    out = {}
    for sel, body in re.findall(r"([^{}@]+)\{([^{}]*)\}", text):
        sel = " ".join(sel.split())
        for theme, pattern in THEME_SELECTORS:
            if any(pattern.match(part.strip()) for part in sel.split(",")):
                for name, value in re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body):
                    out.setdefault(name, {})[theme] = " ".join(value.split())
    return out


def tokens_page():
    """The tokens page: every custom property in tokens.css, with its value in each theme, made from the file itself."""
    tokens = read_tokens()
    themes = [t for t, _ in THEME_SELECTORS]
    used, sections = set(), []
    def cell(name, theme):
        v = tokens[name].get(theme)
        if v is None:
            return '<td class="muted">same as Light</td>' if theme != "Light" else "<td></td>"
        sw = ""
        if re.match(r"^(#[0-9a-fA-F]{3,8}|rgba?\(|hsla?\()", v):
            sw = f'<span class="s-swatch" style="background:{v}" aria-hidden="true"></span>'
        return f"<td>{sw}<code>{esc(v)}</code></td>"
    for title, prefixes in TOKEN_GROUPS + [("Other tokens", ())]:
        names = [n for n in tokens if n not in used and (not prefixes or n.startswith(prefixes))]
        if not names:
            continue
        used.update(names)
        rows = "".join(f"<tr><th scope=\"row\"><code>{n}</code></th>{''.join(cell(n, t) for t in themes)}</tr>" for n in names)
        sid = re.sub(r"[^a-z]+", "-", title.lower()).strip("-")
        sections.append((sid, title, f'<section class="g-section" id="{sid}" aria-labelledby="{sid}-h"><header><h2 id="{sid}-h">{esc(title)}</h2></header>'
                         f'<div class="s-scroll" tabindex="0" role="region" aria-label="{esc(title)} tokens"><table class="table"><thead><tr><th scope="col">Token</th>'
                         + "".join(f'<th scope="col">{t}</th>' for t in themes) + f'</tr></thead><tbody>{rows}</tbody></table></div></section>'))
    css = SITE_CSS + """
  .s-swatch { display: inline-block; width: 1em; height: 1em; margin-right: var(--space-2); border: 1px solid var(--color-border); vertical-align: -0.15em; }
  .g-main .table td, .g-main .table th { vertical-align: top; }
  .g-main .s-scroll { overflow-x: auto; max-width: 100%; }
  .g-main .table th { position: static; }
  .g-main .s-scroll .table { min-width: 44rem; }
  .g-main code { overflow-wrap: anywhere; }
"""
    body = (f'<div class="g-main"><div class="page-head"><div class="page-head__text"><h1>Tokens</h1>'
            f'<p class="page-head__summary">{len(tokens)} tokens, made from <code>tokens.css</code> each time the site is built. Components use these names and nothing else, so a theme is a change of values. '
            'A value written "same as Light" is not set again in that theme. Palettes change only the accent roles.</p></div></div>'
            + "".join(sec for _, _, sec in sections) + "</div>")
    rel = "foundations/tokens.html"
    PARTS_F = [p for p in PARTS if p[1] == "foundations"]
    sibs = [(p[3], f"{p[2]}.html") for p in PARTS_F] + [("Tokens", "tokens.html"), ("Icons", "icons.html")]
    topics = [(f"#{i}", t) for i, t, _ in sections]
    body = (crumbs([("Home", "../index.html"), ("Foundations", "../foundations/index.html"), ("Tokens", None)]) + body +
            pager((PARTS_F[-1][3], f"{PARTS_F[-1][2]}.html"), ("Icons", "icons.html")))
    write(rel, sitepage.page(root="../", main="foundations", current=rel, title="Tokens", body=body, topics=topics, css=css,
                             note="Made by tools/site.py from tokens.css"))
    pages.append({"title": "Tokens", "area": "Foundations", "url": rel, "summary": "Every token, by theme.", "text": " ".join(tokens)})


def md_page(name):
    md = markdown.Markdown(extensions=["tables", "fenced_code", "toc", "sane_lists", "attr_list"], extension_configs={"toc": {"toc_depth": "2"}})
    text = (ROOT / "docs" / f"{name}.md").read_text()
    out = md.convert(text)
    toc = [(t["id"], re.sub(r"<[^>]+>", "", t["name"])) for t in md.toc_tokens[0]["children"]] if md.toc_tokens and md.toc_tokens[0]["level"] == 1 else \
          [(t["id"], re.sub(r"<[^>]+>", "", t["name"])) for t in md.toc_tokens if t["level"] == 2]
    title = re.search(r"<h1[^>]*>(.*?)</h1>", out, re.S)
    title = html.unescape(re.sub(r"<[^>]+>", "", title.group(1))) if title else name
    return out, toc, title


def guides(page_of):
    names = {n for n, _, _ in GUIDES}
    pages_list = [(title, f"{n.lower()}.html", group) for n, title, group in GUIDES]
    ordered = [(t, p) for t, p, _ in pages_list]
    for k, (n, title, group) in enumerate(GUIDES):
        out, toc, h1 = md_page(n)
        # Links between guides stay on the site; links to the gallery go to the new pages.
        def link(m):
            href = m.group(1)
            mm = re.match(r"(?:https://github\.com/TheMightyTRex/design-system/(?:blob|tree)/main/)?(?:\.\./)?(?:docs/)?([A-Z-]+)\.md(#[\w-]*)?$", href)
            if mm and mm.group(1) in names:
                return f'href="{mm.group(1).lower()}.html{mm.group(2) or ""}"'
            if href in ("../gallery.html", "gallery.html"):
                return 'href="../components/index.html"'
            if re.match(r"(?:\.\./)?gallery\.html#([\w-]+)", href):
                sid = re.match(r"(?:\.\./)?gallery\.html#([\w-]+)", href).group(1)
                return f'href="../{page_of[sid]}#{sid}"' if sid in page_of else 'href="../components/index.html"'
            return m.group(0)
        out = re.sub(r'href="([^"]+)"', link, out)
        out = re.sub(r"<h1[^>]*>.*?</h1>", "", out, count=1, flags=re.S)
        out = out.replace("<pre>", '<pre tabindex="0">')
        tables = iter(range(1, 999))
        out = re.sub(r"<table>.*?</table>", lambda m: f'<div class="s-scroll" tabindex="0" role="region" aria-label="Table {next(tables)}">{m.group(0)}</div>', out, flags=re.S)
        rel = f"guides/{n.lower()}.html"
        topics = [(f"#{i}", t) for i, t in toc if t != "Contents"]
        prev = (ordered[k - 1][0], ordered[k - 1][1]) if k else ("All guides", "index.html")
        nxt = (ordered[k + 1][0], ordered[k + 1][1]) if k + 1 < len(ordered) else None
        src = f"https://github.com/TheMightyTRex/design-system/blob/main/docs/{n}.md"
        body = (crumbs([("Home", "../index.html"), ("Guides", "index.html"), (title, None)]) +
                f'<div class="s-doc"><div class="page-head"><div class="page-head__text"><h1>{esc(h1)}</h1>'
                f'<p class="page-head__summary">{esc(group)} guide. <a href="{src}">Edit this guide on GitHub</a>.</p></div></div>'
                f'<div class="prose">\n{out}\n</div></div>' + pager(prev, nxt))
        write(rel, sitepage.page(root="../", main="guides", current=rel, title=title, body=body, topics=topics, css=SITE_CSS,
                                 note=f"Made by tools/site.py from docs/{n}.md"))
        plain = html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", out)))
        pages.append({"title": title, "area": "Guides", "url": rel, "summary": f"{group} guide", "text": plain[:2500]})
        if n == "AI-CHECKS":  # each check is found by its own name, not only through the guide
            pages.append({"title": "Accessibility check (AI-triggered)", "area": "Guides", "url": f"{rel}#5-the-accessibility-check",
                          "summary": "The standard check an AI assistant runs when asked: trigger phrases, steps for every assistive technology, report and prompt",
                          "text": "Accessibility check a11y check accessibility test screen reader NVDA Orca JAWS VoiceOver TalkBack Narrator keyboard switch voice control magnifier logical order needless repeats report template AI assistant prompt DASH-606"})
    # The guides landing page.
    cards = ""
    for g in dict.fromkeys(g for _, _, g in GUIDES):
        rows = "".join(f'<li class="row row--no-lead"><div><span class="row__title"><a href="{p}">{esc(t)}</a></span></div></li>'
                       for t, p, gg in pages_list if gg == g)
        gid = "g-" + re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-")  # the same on every run, so a rebuild changes nothing
        cards += f'<section class="stack-3" aria-labelledby="{gid}"><h2 id="{gid}">{esc(g)}</h2><ul class="rows">{rows}</ul></section>'
    body = (crumbs([("Home", "../index.html"), ("Guides", None)]) +
            f'<div class="s-landing"><div class="page-head"><div class="page-head__text"><h1>Guides</h1><p class="page-head__summary">The written rules: how to build, write and test. Each guide is one page.</p></div></div>{cards}</div>' +
            pager(None, (ordered[0][0], ordered[0][1])))
    write("guides/index.html", sitepage.page(root="../", main="guides", current="guides/index.html", title="Guides", body=body,
                                             css=SITE_CSS, note="Made by tools/site.py"))
    pages.append({"title": "Guides", "area": "Guides", "url": "guides/index.html", "summary": "All the guides.", "text": " ".join(t for t, _, _ in pages_list)})


def landings(by_start):
    for area, (name, about) in AREAS.items():
        group = [p for p in PARTS if p[1] == area]
        extra = [("Tokens", "tokens.html", "Every token, with its value in each theme."), ("Icons", "icons.html", "Every icon in the sprite.")] if area == "foundations" else []
        cards = "".join(
            f'<li class="card"><h2 class="card__title"><a href="{p[2]}.html">{esc(p[3])}</a></h2><p>{esc(p[5])}</p>'
            f'<p class="small muted">{len(by_start[p[0]])} section{"s" if len(by_start[p[0]]) != 1 else ""}</p></li>' for p in group)
        cards += "".join(f'<li class="card"><h2 class="card__title"><a href="{h}">{esc(t)}</a></h2><p>{esc(s)}</p></li>' for t, h, s in extra)
        rel = f"{area}/index.html"
        banner = (RETIRED % ("../components/index.html", "Go to Components")).replace("This is kept for history only, as the design system retired it.", "Everything here is kept for history only, as the design system retired it.") if area == "history" else ""
        body = (crumbs([("Home", "../index.html"), (name, None)]) +
                f'<div class="s-landing">{banner}<div class="page-head"><div class="page-head__text"><h1>{name}</h1><p class="page-head__summary">{esc(about)}</p></div></div>'
                f'<ul class="s-cards cards">{cards}</ul></div>' + pager(None, (group[0][3], f"{group[0][2]}.html")))
        write(rel, sitepage.page(root="../", main=area, current=rel, title=name, body=body, css=SITE_CSS, note="Made by tools/site.py"))
        pages.append({"title": name, "area": name, "url": rel, "summary": about, "text": " ".join(p[3] + " " + p[5] for p in group)})
    # Addresses that moved: the old Header and menus page is in History now, so an old link still lands somewhere useful.
    moved = ('<div class="s-landing"><div class="page-head"><div class="page-head__text"><h1>Header and menus moved</h1>'
             '<p class="page-head__summary">The icon rail and two-row header are retired. They are kept in History, and the side menu and header replace them.</p></div></div>'
             '<p><a class="btn btn--primary" href="side-nav.html">Open Side menu and header</a> <a class="btn" href="../../history/shell/history-header.html">Open Header and menus (old)</a></p></div>')
    write("components/shell/header.html", sitepage.page(root="../../", main="components", current="components/shell.html", title="Header and menus moved",
                                                       body=crumbs([("Home", "../../index.html"), ("Components", "../index.html"), ("Moved", None)]) + moved, css=SITE_CSS, note="Made by tools/site.py"))
    # Home.
    tiles = [("Foundations", "foundations/index.html", "Colour, accent colours, type, space and icons."),
             ("Components", "components/index.html", "Every component, live, with its markup and rules."),
             ("Patterns", "patterns/index.html", "Choosing, the wizard, the terminal, help and dates."),
             ("Guides", "guides/index.html", "Content design, help writing, accessibility, security and more, one page each."),
             ("Boards", "areas/index.html", "Whole pages of Starboard, built from the library, and an archive of the retired Storyarr's boards."),
             ("Resources", "resources/index.html", "Tools, outside tools, how to make a change and how to get feedback.")]
    cards = "".join(f'<li class="card"><h2 class="card__title"><a href="{h}">{t}</a></h2><p>{s}</p></li>' for t, h, s in tiles)
    body = (f'<div class="s-landing"><div class="page-head"><div class="page-head__text"><h1>TRex design system</h1>'
            f'<p class="page-head__summary">One design for Starboard and its plug-ins: tokens, components, behaviour and icons, with the rules for words, help and accessibility. Each part has its own page.</p></div></div>'
            f'<ul class="s-cards cards">{cards}</ul>'
            f'<p><a class="btn btn--primary" href="components/index.html">Open the components</a> <a class="btn" href="search.html">Search the site</a></p></div>')
    write("index.html", sitepage.page(root="", main="", current="index.html", title="Home", body=body, css=SITE_CSS,
                                      note="Made by tools/site.py").replace("\n</head>", "\n</head>", 1))
    pages.append({"title": "Home", "area": "Home", "url": "index.html", "summary": "The design system.", "text": ""})


SEARCH_SCRIPT = """<script src="search-index.js"></script>
<script>
  // Search: every word you type must appear in a page's title, headings or text. Best matches first.
  const form = document.getElementById("q-form");
  const input = document.getElementById("q");
  const out = document.getElementById("q-results");
  const count = document.getElementById("q-count");
  function run() {
    const words = input.value.toLowerCase().split(/\\s+/).filter(Boolean);
    out.replaceChildren();
    if (!words.length) { count.textContent = "Type a word to search all " + SITE_INDEX.length + " pages."; return; }
    const hits = [];
    for (const p of SITE_INDEX) {
      const title = p.title.toLowerCase(), text = (p.summary + " " + p.text).toLowerCase();
      if (!words.every((w) => title.includes(w) || text.includes(w))) continue;
      hits.push([words.reduce((s, w) => s + (title.includes(w) ? 10 : 0) + (text.includes(w) ? 1 : 0), 0), p]);
    }
    for (const h of hits) if (h[1].area === "History") h[0] = -1 / (1 + h[0]);  // retired pages come last
    hits.sort((a, b) => b[0] - a[0]);
    for (const [, p] of hits) {
      const li = document.createElement("li");
      li.className = "row row--no-lead";
      const at = (p.summary + " " + p.text).toLowerCase().indexOf(words[0]);
      const snippet = at > 0 ? "..." + (p.summary + " " + p.text).slice(Math.max(0, at - 40), at + 100) + "..." : p.summary;
      li.innerHTML = '<div><span class="row__title"><a></a></span><div class="row__meta"></div></div>';
      li.querySelector("a").textContent = p.title + " (" + p.area + (p.area === "History" ? ", retired" : "") + ")";
      li.querySelector("a").href = p.url;
      li.querySelector(".row__meta").textContent = snippet;
      out.append(li);
    }
    count.textContent = hits.length === 1 ? "1 page matches." : hits.length + " pages match.";
  }
  form.addEventListener("submit", (e) => { e.preventDefault(); history.replaceState(null, "", "?q=" + encodeURIComponent(input.value)); run(); });
  input.addEventListener("input", run);
  input.value = new URLSearchParams(location.search).get("q") || "";
  run();
</script>"""


def hand_built_entries():
    """Search entries for the pages nobody generates from the gallery: the boards, the resources and the templates."""
    def read(rel):
        raw = (ROOT / rel).read_text()
        title = re.sub(r"<[^>]+>", "", re.search(r"<h1[^>]*>(.*?)</h1>", raw, re.S).group(1)).strip()
        summary = re.search(r'class="page-head__summary">(.*?)</p>', raw, re.S)
        main = re.search(r"<main[^>]*>(.*?)</main>", raw, re.S)
        text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", main.group(1) if main else raw))).strip()
        return html.unescape(title), html.unescape(re.sub(r"<[^>]+>", "", summary.group(1))).strip() if summary else "", text
    out = []
    for rel, area, url in [("areas/index.html", "Boards", None), ("areas/index-starboard.html", "Boards", None),
                           ("areas/archive/storyarr/index-storyarr.html", "Boards", None)] + \
                          [(f"resources/{n}.html", "Resources", None) for n in ("index", "tools", "outside-tools", "make-a-change", "get-feedback")] + \
                          [(f"templates/{n}.html", "Resources", None) for n in ("app-shell", "data-table-page", "printable-card", "status-page")]:
        title, summary, text = read(rel)
        out.append({"title": title, "area": area, "url": rel, "summary": summary, "text": text[:1200]})
    for board in sorted((ROOT / "areas").glob("starboard-*.html")):  # A board opens in the boards page, inside the site's menu.
        raw = board.read_text()
        name = re.search(r"<title>([^<]*?) · Starboard board", raw)
        if name and not board.name.endswith(".src.html"):
            out.append({"title": html.unescape(name.group(1)) + " board", "area": "Boards", "url": f"areas/index-starboard.html#{board.stem[len('starboard-'):]}",
                        "summary": "A Starboard screen built only from the shared parts.", "text": ""})
    return out


def write_search_and_stub(page_of):
    index = [p for p in pages if p["url"] != "search.html"] + hand_built_entries()
    (ROOT / "search-index.js").write_text("// Made by tools/site.py: the pages searched by search.html.\nconst SITE_INDEX = " + json.dumps(index, ensure_ascii=False) + ";\n")
    body = (crumbs([("Home", "index.html"), ("Search", None)]) +
            '<div class="s-landing"><div class="page-head"><div class="page-head__text"><h1>Search</h1><p class="page-head__summary">Search every page of the design system.</p></div></div>'
            '<form id="q-form" role="search" class="search-field"><label for="q">Words to find</label><input class="input" id="q" type="search" autocomplete="off"> '
            '<button class="btn btn--primary" type="submit">Search</button></form>'
            '<p id="q-count" role="status" aria-live="polite"></p><ul class="rows" id="q-results"></ul></div>')
    write("search.html", sitepage.page(root="", main="", current="search.html", title="Search", body=body, css=SITE_CSS,
                                       note="Made by tools/site.py", script=SEARCH_SCRIPT))
    # The old gallery address. Old links such as gallery.html#buttons go to the page that now has the section.
    table = {k: v for k, v in page_of.items()}
    links = "".join(f'<li><a href="{p[1]}/{p[2]}.html">{esc(p[3])}</a> ({esc(AREAS[p[1]][0])})</li>' for p in PARTS)
    stub = f"""<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Components moved · TRex Design System</title>
<!-- Made by tools/site.py: the old address of the component gallery. -->
<noscript><meta http-equiv="refresh" content="0; url=components/index.html"></noscript>
<script>
  // gallery.html#buttons opens the page that now has the Buttons section.
  const pages = {json.dumps(table)};
  const id = decodeURIComponent(location.hash.slice(1));
  location.replace(pages[id] ? pages[id] + "#" + id : "components/index.html");
</script>
</head>
<body>
<h1>The component gallery has moved</h1>
<p>Each part now has its own page. <a href="index.html">Go to the home page</a>, or choose one:</p>
<ul>{links}</ul>
{sitepage.FOOTER.replace("https://github.com/TheMightyTRex/design-system/tree/main/docs", "guides/index.html")}
</body>
</html>
"""
    (ROOT / "gallery.html").write_text(stub)


if __name__ == "__main__":
    main()
