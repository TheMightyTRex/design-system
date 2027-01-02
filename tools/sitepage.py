"""The design system site's own pages: one header, main menu, phone menu, left menu, Display slide-out and
footer around a page's body, so every page of the site has the same menu. The logo, Display slide-out and
footer are copied from gallery.src.html, so they stay the same as the gallery's.

Used by resources/make.py, areas/make_index.py and the boards. Each writes a .src.html file; then run
tools/build.py to add the icons. Storyarr was retired on 11 November 2026; its boards are archived in
areas/archive/storyarr/ and are not part of the site's menus."""
import html, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
GALLERY = (ROOT / "gallery.src.html").read_text()
LOGO = re.search(r'<svg class="g-logo".*?</svg>', GALLERY).group(0)


def balanced_div(text, start):
    """The <div> that opens at `start`, up to its own closing tag: a slide-out is a div with role="dialog" inside its layer div."""
    depth, pos = 0, start
    for m in re.finditer(r"<div\b|</div>", text[start:]):
        depth += 1 if m.group().startswith("<div") else -1
        if depth == 0:
            return text[start:start + m.end()]
    raise ValueError("an unclosed div")


def layer(text, panel_id=None):
    """Each slide-out layer of the gallery (or the one with this id): id -> html."""
    found = {}
    for m in re.finditer(r'<div class="side-panel-layer" id="(g-[\w-]+)" hidden>', text):
        found[m.group(1)] = balanced_div(text, m.start())
    return found if panel_id is None else found[panel_id]


DISPLAY = layer(GALLERY, "g-panel-display")
FOOTER = re.findall(r'^<footer class="site-footer">.*</footer>$', GALLERY, re.M)[-1]

# Each app's own logo, as in the app.
STARBOARD_LOGO = ('<svg class="s-logo" viewBox="0 0 32 32" aria-hidden="true" focusable="false">'
                  '<rect x="3" y="3" width="12" height="12" fill="var(--color-logo-tile)"/>'
                  '<rect x="3" y="17" width="12" height="12" fill="var(--color-logo-tile)"/>'
                  '<rect x="17" y="17" width="12" height="12" fill="var(--color-logo-tile)"/>'
                  '<path d="M23 3.5l1.9 4.4 4.7.4-3.6 3.1 1.1 4.6-4.1-2.5-4.1 2.5 1.1-4.6-3.6-3.1 4.7-.4Z" fill="var(--color-logo-star)"/></svg>')
STORYARR_LOGO = ('<svg class="s-logo" viewBox="0 0 64 64" aria-hidden="true" focusable="false">'
                 '<rect width="64" height="64" fill="#c2552c"/>'
                 '<path d="M8 26c8-3 16-3 23 1v26c-7-4-15-4-23-1z" fill="#fff"/>'
                 '<path d="M56 26c-8-3-16-3-23 1v26c7-4 15-4 23-1z" fill="#fff"/>'
                 '<rect x="25" y="13" width="4" height="10" fill="#fff"/><rect x="30" y="7" width="4" height="16" fill="#fff"/>'
                 '<rect x="35" y="11" width="4" height="12" fill="#fff"/></svg>')

# The app whose boards the site shows, and the archived app (Storyarr, retired 11 November 2026), whose archive page uses
# the same layout.
APPS = {
    "starboard": {
        "name": "Starboard", "logo": STARBOARD_LOGO, "repo": "https://github.com/TheMightyTRex/starboard",
        "about": "An accessible dashboard for a home media server: the apps it runs, downloads, storage, disk "
                 "health and backups. Plain HTML and JavaScript, using the library as it is.",
    },
    "storyarr": {
        "name": "Storyarr", "logo": STORYARR_LOGO, "repo": "https://github.com/TheMightyTRex/storyarr",
        "about": "Retired on 11 November 2026. Its boards are kept here as a record: they are not updated, and they "
                 "use the library as it was.",
    },
}

# The main menu (header row 1), the same on every page of the site. Paths are from the site's root.
MAIN = [
    ("foundations", "foundations/index.html", "sliders-horizontal", "Foundations"),
    ("components", "components/index.html", "layout-grid", "Components"),
    ("patterns", "patterns/index.html", "list-checks", "Patterns"),
    ("guides", "guides/index.html", "book-open", "Guides"),
    ("boards", "areas/index.html", "monitor", "Boards"),
    ("resources", "resources/index.html", "wrench", "Resources"),
    ("history", "history/index.html", "archive", "History"),
]

# Each main menu item's own pages (header row 2), when it has more than one. site.py adds the foundations,
# components and patterns pages from its own list (PARTS), so the menu always matches the pages.
SUB = {
    "boards": [("areas/index-starboard.html", STARBOARD_LOGO, "Starboard"),
               ("areas/archive/storyarr/index-storyarr.html", "archive", "Storyarr archive")],
    "resources": [("resources/index.html", "house", "Overview"),
                  ("resources/tools.html", "wrench", "Tools"),
                  ("resources/outside-tools.html", "globe", "Outside tools"),
                  ("resources/make-a-change.html", "file-pen", "Make a change"),
                  ("resources/get-feedback.html", "send", "Get feedback")],
}
try:  # The generated list of the component pages, written by tools/site.py.
    import json as _json
    for _key, _pages in _json.loads((ROOT / "tools" / "site-menu.json").read_text()).items():
        SUB[_key] = [tuple(p) for p in _pages]
except FileNotFoundError:
    pass

CSS = """
  /* The site's own layout; not part of the library. */
  svg.i { width: var(--icon-md); height: var(--icon-md); }
  svg.i-lg { width: var(--icon-lg); height: var(--icon-lg); }
  .g-logo { flex: none; }
  svg.s-logo { flex: none; width: var(--icon-lg); height: var(--icon-lg); }
  .s-main { min-width: 0; }
  .site-header__actions { margin-inline-start: auto; }
  .site-header__tabs .tabs { flex: 1 1 auto; min-width: 0; }
  /* One long topic must not be wider than the row at large text on a phone: it is cut short here (its full name is the tab's title). Asked of the tabs part: DASH-1002. */
  .site-header__tabs .tabs__tab { max-width: calc(100vw - 8rem); overflow: hidden; text-overflow: ellipsis; }
  .s-main .page h2 { scroll-margin-top: calc(var(--header-h) + var(--tabs-h) + var(--space-4)); }
  .s-crumbs { padding: var(--space-3) var(--space-8) 0; font-size: var(--text-sm); }
  .s-pager { display: flex; flex-wrap: wrap; justify-content: space-between; gap: var(--space-3); padding: var(--space-6) var(--space-8); border-top: 1px solid var(--color-divider); margin-top: var(--space-8); }
  .s-pager a { display: grid; gap: 2px; padding: var(--space-3) var(--space-4); border: 1px solid var(--color-border); color: var(--color-text); text-decoration: none; min-width: 12rem; }
  .s-pager a:hover { background: var(--color-control-active); }
  .s-pager small { color: var(--color-text-muted); }
  .s-pager .s-next { margin-inline-start: auto; text-align: end; }
  .s-landing { display: grid; gap: var(--space-8); padding: var(--space-8); max-width: 1180px; }
  .s-landing { grid-template-columns: minmax(0, 1fr); }
  .s-cards { overflow-wrap: anywhere; }
  .s-doc { overflow-wrap: anywhere; }
  .s-landing ul.s-cards { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(260px, 100%), 1fr)); gap: var(--space-4); }
  .s-doc { padding: var(--space-8); max-width: 1000px; }
  .s-doc .prose { max-width: 80ch; }
  .s-doc table { border-collapse: collapse; width: 100%; font-size: var(--text-sm); }
  .s-doc th, .s-doc td { text-align: left; vertical-align: top; padding: var(--space-2) var(--space-3); border: 1px solid var(--color-divider); }
  .s-doc th { background: var(--color-surface-sunken); }
  .s-doc .s-scroll { overflow-x: auto; max-width: 100%; }
  .s-doc pre { overflow-x: auto; padding: var(--space-3); background: var(--color-surface-sunken); border: 1px solid var(--color-divider); }
  .s-doc code { overflow-wrap: anywhere; }
  .s-icons { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(auto-fill, minmax(min(150px, 100%), 1fr)); gap: var(--space-2); }
  .s-icons li { display: flex; align-items: center; gap: var(--space-2); padding: var(--space-2); border: 1px solid var(--color-divider); font-size: var(--text-xs); }
  @media (max-width: 860px) {
        .s-crumbs, .s-pager, .s-landing, .s-doc { padding-inline: var(--space-4); }
        .g-main { padding: var(--space-4); }
  }
"""

# Report a problem or idea (DASH-1003): Snaglist, copied unchanged from github.com/TheMightyTRex/snaglist. Its corner button is
# off: the header button opens it, so nothing covers the side menu, the topics or the page. Each report opens a prefilled
# GitHub issue on this repository; no token is on the page. The button stays hidden until the script has started.
FEEDBACK_BUTTON = (' <button class="icon-btn" type="button" data-snag-open hidden>{{i-lg:message-square-text}}'
                   '<span class="label">Feedback</span></button>')

SNAGLIST = """<script src="{root}snaglist.js" defer></script>
<script>
  // Snaglist starts when the page has loaded and follows the Display choice (dark or not).
  addEventListener("DOMContentLoaded", () => {
    const html = document.documentElement, open = document.querySelector("[data-snag-open]");
    if (!window.Snaglist || !open) return;
    const start = () => Snaglist.start({
      app: "Design system site", language: "en-GB", userToggle: false, launcher: false, labels: ["from the site"],
      theme: html.dataset.theme === "dark" || html.dataset.dark ? "dark" : "light",
      types: ["bug", "confusing", "display", "accessibility", "content", "feature", "idea", "other"],
      send: { github: { repo: "TheMightyTRex/design-system" }, qr: false },
    });
    if (!start()) return;
    open.hidden = false;
    open.addEventListener("click", () => Snaglist.open());
    new MutationObserver(start).observe(html, { attributes: true, attributeFilter: ["data-theme", "data-dark"] });
  });
</script>"""

SCRIPT = """<script>
  // The page's own topics (the tabs part in header row 2): the topic in view, or the one just chosen, is the current tab.
  (() => {
    const tabs = [...document.querySelectorAll('.site-header__tabs .tabs__tab[href^="#"]')].filter((a) => !a.closest("main"));  // not a header shown as a demo
    if (!tabs.length) return;
    const mark = (id) => tabs.forEach((a) => (a.getAttribute("href") === "#" + id ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current")));
    const spots = tabs.map((a) => document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1)))).filter(Boolean);
    let chosen = null; // A topic chosen by its tab or address stays current until the person scrolls, even when the page cannot bring it to the line.
    const choose = () => { chosen = spots.find((s) => s.id === decodeURIComponent(location.hash.slice(1))) || null; };
    const follow = () => {
      const line = document.querySelector(".site-header").getBoundingClientRect().bottom + 24;
      let here = null;
      for (const s of spots) if (s.getBoundingClientRect().top <= line) here = s;
      const at = (s) => (s ? spots.indexOf(s) : -1);
      if (chosen && at(chosen) >= at(here) && chosen.getBoundingClientRect().top < innerHeight * 0.6) here = chosen;  // chosen, and in view: the page may land it a little below the line
      else if (Math.ceil(scrollY + innerHeight) >= document.documentElement.scrollHeight - 2) {
        // At the bottom a short last topic cannot reach the line: the last topic in view is current.
        const shown = spots.filter((s) => s.getBoundingClientRect().top < innerHeight - 8);
        if (at(shown[shown.length - 1]) > at(here)) here = shown[shown.length - 1];
      }
      if (here) mark(here.id);
    };
    tabs.forEach((a) => a.addEventListener("click", () => { chosen = document.getElementById(decodeURIComponent(a.getAttribute("href").slice(1))); }));
    addEventListener("scroll", follow, { passive: true });
    addEventListener("resize", follow);
    addEventListener("hashchange", () => { choose(); follow(); });
    for (const t of ["wheel", "touchmove", "keydown"]) addEventListener(t, () => { chosen = null; }, { passive: true });
    choose();
    follow();
  })();
</script>"""


def _icon(icon):
    """A Lucide icon name, or an app's own logo as an SVG."""
    return icon if icon.startswith("<svg") else f"{{{{i:{icon}}}}}"


def _href(root, path):
    return path if path.startswith("http") else root + path


def _current(flag):
    return ' aria-current="page"' if flag else ""


ICON_FOR_LOGO = {"Starboard": "monitor"}  # An app's logo is a picture, not an icon name: its menu item uses a plain icon.
SEARCH_ID = "site-search"


def _menu_icon(icon, name=""):
    return ICON_FOR_LOGO.get(name, "monitor") if icon.startswith("<svg") else icon


def site_groups(root, main, current, extra=()):
    """The side menu's groups, one for each part of the site, from MAIN and SUB: the one place that says what is in the menu.
    extra: groups to add after the one this page is in, as (name, icon, [(href, label, icon)]), such as an app's boards."""
    out = []
    for key, path, icon, name in MAIN:
        pages = [(p, _menu_icon(i, n), n) for p, i, n in SUB.get(key, [])]
        if path not in [p for p, _, _ in pages]:
            pages.insert(0, (path, icon, f"All {name.lower()}"))  # the part's own page, such as All boards
        out.append((name, icon, [(_href(root, p), n, i, p == current) for p, i, n in pages], key == main))
        if key == main:
            out += [(n, i, [(h, l, ic, False) for h, l, ic in items], False) for n, i, items in extra]
    return out


def side_menu(root, main, current, extra=()):
    """The site's side menu (the side-nav part): Search first, then the groups by task. The group of this page starts open."""
    groups = []
    for name, icon, items, here in site_groups(root, main, current, extra):
        links = "".join(
            f'<li><a class="side-nav__link" href="{h}"{_current(cur)}>{{{{i:{ic}}}}}<span class="side-nav__label">{html.escape(l)}</span></a></li>'
            for h, l, ic, cur in items)
        groups.append(
            f'<details class="side-nav__group" name="site-nav"{" data-current open" if here else ""}><summary>'
            f'<span class="side-nav__count" aria-hidden="true"></span><span class="side-nav__icon">{{{{i-lg:{icon}}}}}</span>'
            f'<span class="side-nav__label">{html.escape(name)}<span class="visually-hidden">, {len(items)} {"page" if len(items) == 1 else "pages"}</span></span>'
            f'<span class="side-nav__chev">{{{{i:chevron-down}}}}</span></summary><ul class="side-nav__list">{links}</ul></details>')
    brand = LOGO.replace('<svg class="g-logo"', '<svg class="g-logo" width="28" height="28"', 1)
    return f"""<nav class="side-nav" id="site-nav" aria-label="Site menu" data-side-nav data-fold-key="design-system-side-nav-folded">
  <div class="side-nav__top"><a class="side-nav__brand" href="{root}index.html">{brand}<span class="side-nav__brand-name">Design system</span></a><button type="button" class="icon-btn side-nav__fold" data-side-nav-fold aria-expanded="true" aria-controls="site-nav" title="Fold the menu"><span class="i-fold">{{{{i-lg:panel-left-close}}}}</span><span class="i-unfold">{{{{i-lg:panel-left-open}}}}</span><span class="visually-hidden">Fold the menu</span></button></div>
  <form class="side-nav__search search-field" role="search" action="{root}search.html"><label class="visually-hidden" for="{SEARCH_ID}">Search the design system</label><input class="input" id="{SEARCH_ID}" name="q" type="search" placeholder="Search" autocomplete="off"><button type="submit" class="search-field__btn">{{{{i-lg:search}}}}<span class="visually-hidden">Search</span></button></form>
  {"".join(groups)}
</nav>
<div class="side-nav__backdrop" data-side-nav-backdrop hidden></div>"""


def page(*, root, main, current, title, body, topics=None, extra=(), css="", note="", script=""):
    """One page of the site, with the one side menu and header. root: the path from the page to the site's root ("../").
    main: the part of the site this page is in (its group starts open). current: the page's own path from the root.
    topics: [(href, name)], the page's own sections, shown as the tabs part in header row 2 (two or more).
    extra: more side menu groups for this page, as in site_groups."""
    row2 = ""
    if topics and len(topics) > 1:
        tabs = "".join(f'<a class="tabs__tab" href="{h}" title="{html.escape(n)}">{html.escape(n)}</a>' for h, n in topics)
        row2 = (f'\n  <div class="site-header__tabs"><nav class="tabs tabs--links tabs--overflow" aria-label="Topics on this page">'
                f'<div class="tabs__list">{tabs}</div></nav></div>')
    content = f'<main class="s-main" id="main" tabindex="-1">\n{body}\n</main>'
    return f"""<!doctype html>
<html lang="en-GB" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)} · TRex Design System</title>
<!-- {note or "Made by a script with tools/sitepage.py"}: change the source, not this file. -->
<link rel="stylesheet" href="{root}tokens.css">
<link rel="stylesheet" href="{root}components.css">
<style>{CSS}{css}</style>
</head>
<body class="with-side-nav">
<!--ICONS-->
<a class="skip-link" href="#main">Skip to main content</a>
{side_menu(root, main, current, extra)}
<header class="site-header">
  <div class="site-header__bar">
    <button type="button" class="icon-btn phone-menu-button" data-side-nav-open aria-expanded="false" aria-controls="site-nav">{{{{i-lg:menu}}}}<span class="visually-hidden">Menu</span></button>
    <a class="site-header__brand" href="{root}index.html" aria-label="TRex Design System home">{LOGO.replace('<svg class="g-logo"', '<svg class="g-logo" width="28" height="28"', 1)}<span>Design system</span></a>
    <div class="site-header__actions"><button class="icon-btn" type="button" data-opens="g-panel-display" aria-haspopup="dialog" aria-expanded="false">{{{{i-lg:sun}}}}<span class="label">Display</span></button>{FEEDBACK_BUTTON}</div>
  </div>{row2}
</header>
{content}
{FOOTER.replace("https://github.com/TheMightyTRex/design-system/tree/main/docs", root + "guides/index.html")}
{DISPLAY}
<script src="{root}components.js"></script>
{SCRIPT}
{SNAGLIST.replace("{root}", root)}
{script}
</body>
</html>
"""


# Boards ------------------------------------------------------------------------------------------------
# Each app's boards page works like the component gallery: an overview, the categories and boards in the left
# menu, and the chosen board shown in the page (an iframe, so each board keeps its own header, slide-outs and
# scripts). The address names the board (#my-library), so Back, links and a new tab all work.

BOARD_CSS = """
  .b-head { display: flex; gap: var(--space-4); align-items: center; }
  .b-head svg.s-logo, .b-card svg.s-logo { width: 56px; height: 56px; }
  .b-facts { display: flex; flex-wrap: wrap; gap: var(--space-2) var(--space-4); font-size: var(--text-sm); color: var(--color-text-muted); }
  .b-view { display: grid; grid-template-rows: auto minmax(0, 1fr); height: calc(100vh - var(--header-h) - var(--tabs-h)); }
  .b-view[hidden] { display: none; }
  .b-bar { display: flex; flex-wrap: wrap; gap: var(--space-2) var(--space-4); align-items: center; justify-content: space-between; padding: var(--space-3) var(--space-6); border-bottom: 1px solid var(--color-divider); }
  .b-bar h2 { font-size: var(--text-lg); }
  .b-bar .actions { gap: var(--space-2); }
  .b-frame { width: 100%; height: 100%; border: 0; background: var(--color-bg); }
  .b-cards { list-style: none; padding: 0; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(300px, 100%), 1fr)); gap: var(--space-4); }
  .b-card { display: grid; gap: var(--space-3); align-content: start; }
  .b-card .b-head h2 { font-size: var(--text-xl); }
  @media (max-width: 860px) { .b-bar { padding: var(--space-3) var(--space-4); } }
"""

BOARD_SCRIPT = """<script>
  // Show the board the address names (#my-library) in the page, or the overview when it names none.
  const prefix = document.body.dataset.prefix;
  const overview = document.getElementById("b-overview");
  const view = document.getElementById("b-view");
  const frame = view.querySelector("iframe");
  const heading = document.getElementById("b-title");
  const own = document.getElementById("b-own");
  const navLinks = [...document.querySelectorAll("#site-nav a[href^=\\"#\\"]")];
  const baseTitle = document.title;
  const nameOf = (slug) => navLinks.find((a) => a.getAttribute("href") === "#" + slug)?.textContent;
  function show(moveFocus) {
    const slug = decodeURIComponent(location.hash.slice(1));
    const name = slug && nameOf(slug);
    for (const a of navLinks) {
      if (a.getAttribute("href") === (name ? "#" + slug : "#")) {
        a.setAttribute("aria-current", "page");
        const group = a.closest("details");  // the group of the board shown opens
        if (group) { document.querySelectorAll("#site-nav details[data-current]").forEach((d) => d.removeAttribute("data-current")); group.open = true; group.setAttribute("data-current", ""); }
      } else a.removeAttribute("aria-current");
    }
    overview.hidden = !!name;
    view.hidden = !name;
    if (!name) { document.title = baseTitle; frame.removeAttribute("src"); return; }
    const src = prefix + slug + ".html";
    if (frame.getAttribute("src") !== src) frame.setAttribute("src", src);
    frame.title = name + " board";
    heading.textContent = name;
    own.href = src;
    document.title = name + " · " + baseTitle;
    window.scrollTo(0, 0);
    if (moveFocus) heading.focus();
  }
  addEventListener("hashchange", () => show(true));
  show(false);
  // The board follows this page's Display choices, and its own links stay in step with the address.
  const syncDisplay = () => {
    const doc = frame.contentDocument;
    if (!doc) return;
    doc.documentElement.className = document.documentElement.className;
    if (document.documentElement.dataset.theme) doc.documentElement.dataset.theme = document.documentElement.dataset.theme;
    else doc.documentElement.removeAttribute("data-theme");
    if (document.documentElement.dataset.dark) doc.documentElement.dataset.dark = document.documentElement.dataset.dark;
    else doc.documentElement.removeAttribute("data-dark");
  };
  new MutationObserver(syncDisplay).observe(document.documentElement, { attributes: true, attributeFilter: ["class", "data-theme", "data-dark"] });
  frame.addEventListener("load", () => {
    const doc = frame.contentDocument;
    if (!doc) return;
    syncDisplay();
    // A link back to the boards list leaves the frame.
    doc.querySelectorAll('a[href^="index-"]').forEach((a) => (a.target = "_top"));
    // Moving to another board inside the frame updates the address and the menu.
    const file = frame.contentWindow.location.pathname.split("/").pop();
    if (file.startsWith(prefix)) {
      const slug = file.slice(prefix.length).replace(/\\.html$/, "");
      if (nameOf(slug) && location.hash !== "#" + slug) { history.replaceState(null, "", "#" + slug); show(false); }
    }
  });
</script>"""


def boards_page(app, body, *, date, note, root="../", current=None):
    """An app's boards page. body holds the overview's notice and sections, with links to <app>-<slug>.html."""
    a = APPS[app]
    prefix = f"{app}-"
    # Links to boards open them in this page.
    body = re.sub(rf'href="{prefix}([\w-]+)\.html"', r'href="#\1"', body)
    groups = []
    for part in re.split(r"(?=<h2[ >])", body)[1:]:
        name = re.sub(r"<[^>]+>", "", re.match(r"<h2[^>]*>(.*?)</h2>", part, re.S).group(1)).strip()
        links = re.findall(r'class="(?:card__title|row__title)"><a href="(#[\w-]+)">(.*?)</a>', part)
        if links:
            groups.append((name, links))
    count = sum(len(links) for _, links in groups)
    # The overview and each category of boards are groups in the side menu (links to #slug show a board in the page).
    extra = [(f"{a['name']} boards", "monitor", [("#", "Overview", "layout-dashboard")])] + \
            [(g, "app-window", [(h, n, "app-window") for h, n in links]) for g, links in groups]
    main = f"""<div class="page" id="b-overview">
<div class="page-head"><div class="b-head">{a["logo"]}<div class="page-head__text"><h1>{a["name"]} boards</h1><p class="page-head__summary">{a["about"]}</p></div></div></div>
<p class="b-facts"><span>{count} boards</span><span>{date}</span><span>Built only from the shared component library</span><a href="{a["repo"]}">{a["name"]} on GitHub</a></p>
{body}
</div>
<section class="b-view" id="b-view" aria-labelledby="b-title" hidden>
  <div class="b-bar"><h2 id="b-title" tabindex="-1">Board</h2><div class="actions"><a class="btn btn--compact" href="#">{{{{i:arrow-left}}}}All {a["name"]} boards</a><a class="btn btn--compact" id="b-own" href="#">{{{{i:external-link}}}}Open on its own</a></div></div>
  <iframe class="b-frame" title="Board"></iframe>
</section>"""
    out = page(root=root, main="boards", current=current or f"areas/index-{app}.html", title=f"{a['name']} boards", body=main,
               extra=extra, css=BOARD_CSS, note=note, script=BOARD_SCRIPT)
    return out.replace('<body class="with-side-nav">', f'<body class="with-side-nav" data-prefix="{prefix}">', 1)


def boards_landing(counts):
    """The Boards landing page: both apps, each with its logo, what it is and how many boards it has."""
    cards = "".join(
        f'<li class="card b-card"><div class="b-head">{a["logo"]}<h2 class="card__title"><a href="{"archive/storyarr/index-storyarr.html" if key == "storyarr" else f"index-{key}.html"}">{a["name"]}{" (archive)" if key == "storyarr" else ""}</a></h2></div>'
        f'<p>{a["about"]}</p><p class="b-facts"><span>{counts[key]} boards</span></p></li>'
        for key, a in APPS.items())
    body = f"""<div class="page" style="max-width:1100px">
<div class="page-head"><div class="page-head__text"><h1>Boards</h1><p class="page-head__summary">Every area of Starboard as a full page, built only from the shared component library. The boards of Storyarr, which was retired on 11 November 2026, are kept in an archive.</p></div></div>
<ul class="b-cards">{cards}</ul>
<div class="prose">
<h2>What a board is</h2>
<p>A board is one page of an app, designed with the library before it is built. Each one starts with what changed and why, then shows the whole page at desktop width, then the part that changes on a phone.</p>
<p>Slide-outs, menus and dialogs work, so a board can be tried, not only read. Choose an app, then a category and a board in the menu.</p>
</div>
</div>"""
    return page(root="../", main="boards", current="areas/index.html", title="Boards", body=body, css=BOARD_CSS,
                note="Made by areas/make_index.py")
