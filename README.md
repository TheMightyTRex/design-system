# TRex Design System

The design system for Starboard, its plug-ins and Stallboard.

One design system for the self-hosted apps, so they share one design, one voice and one behaviour. It holds the
shared component library (tokens, components, behaviour and icons), the design rules, the content design
guide and the accessibility guide.

## The apps that use it

- **[Starboard](https://github.com/TheMightyTRex/starboard):** an accessible dashboard for a home media
  server. Plain HTML and JavaScript; it uses the library as it is.
- **[Stallboard](https://github.com/TheMightyTRex/stallboard):** the store for Starboard plug-ins. It uses byte-for-byte copies of the library files.
- **Storyarr** (retired on 11 November 2026, archived): it used the library through its own React components. Its boards and examples stay as a record.

Each app keeps a copy of the library files, made by `tools/sync.py`, including the terminal frame and QR encoder. This repository is the source: never
change the copies inside the apps.

## What is in it

| Path | What it is |
|---|---|
| `palettes/` | Six more accent colours (Teal, Dusk, Lime, Rose, Amber, Graphite) over Mica's greys: load one after `tokens.css` |
| `tokens.css` | Every colour, size, space and motion value as role names, for Light, Dark, Soft dark, High contrast and High contrast dark |
| `components.css` | Every component, in `@layer shared`, using only the tokens |
| `components.js` | The behaviour every component must have (menus, slide-outs, dialogs, phone menu, filter chips, copy, help, display settings, tabs, combobox, log viewer, popovers, tooltips and the rest), in plain JavaScript |
| `tools/parts.py` | Makes the light form for an app: a core, and a file for each large component (a part), loaded only on the pages that use it (`docs/LIBRARY.md`, Parts) |
| `icons.svg` | Lucide icons as an SVG sprite (`<use href="#i-book-open">`); `tools/icons.txt` lists them |
| `fonts/` | Atkinson Hyperlegible Next, with its licence |
| `gallery.src.html` | The source of the component pages: every component, live (edit it, then run `python3 tools/site.py`) |
| `foundations/`, `components/`, `patterns/`, `guides/` | The site, one page for each part, made by `tools/site.py`: colour, type and icons; each group of components; the patterns; and each guide. `index.html` is the home page, `search.html` searches it, and `gallery.html` is the old address, which sends each old link to its new page |
| `areas/` | Design boards for each area of every app, built from the library. `index.html` is the Boards landing page; `index-starboard.html` shows Starboard's boards in the page, chosen from the menu, written by `areas/make_index.py` |
| `docs/LIBRARY.md` | The component reference: every class, the rule for slide-out, dialog or page, and how each app adopts the library |
| `docs/DESIGN-SYSTEM.md` | Principles, tokens, shell, page templates and consistency rules |
| `docs/COMPONENTS.md` | Every part of Starboard by area, and the library classes each uses |
| `docs/WIZARD.md` | Every job done in steps, in the browser and the terminal: one question per step, buttons, a job's progress, help in a slide-out, outside services, the Check table, feedback with Snaglist |
| `docs/TERMINAL.md` | How a wizard appears and behaves in a terminal: the frame, questions, the menu line, help boxes, job bars, plain mode for screen readers, and feedback as a QR code |
| `terminal/` | The terminal frame every app's terminal scripts use (`terminal-frame.sh`) and the QR code encoder for feedback (`qr.py`); `terminal/README.md` says how to use them |
| `docs/CONTENT-DESIGN.md` | How every word is written: voice, rules, words each app uses, status vocabulary, patterns |
| `docs/HELP-WRITING.md` | How help is written: tiers, kinds of topic, categories, layouts, screenshots |
| `docs/CHANGELOGS.md` | How every project keeps its changelog, after Keep a Changelog: Unreleased first, the six change types, links, withdrawn releases |
| `docs/ACCESSIBILITY.md` | The accessibility floor and how to test it |
| `docs/WCAG.md` | How the design system meets each point of WCAG 2.2 AA, after the GOV.UK Service Manual, and what each app must still do |
| `docs/ALT-TEXT.md` | How to write text descriptions (alt text) for every kind of image, after the BBC's guidance |
| `docs/SCREENSHOTS.md` | Screenshots in help: when one earns its place, made-up data only, the outline, arrow and step-number mark-up, and a short version for AI tools; `tools/annotate.js` draws and checks the mark-up |
| `docs/AI-CHECKS.md` | AI-triggered checks and the first one, the Accessibility check: trigger phrases, steps for every assistive technology, a prompt to copy and a checklist; `resources/accessibility-check-report-template.md` is its report |
| `docs/SECURITY-CHECKS.md` | The security checks every app run, how to sort what they find, and how to record the results and release notes |
| `resources/` | The Design resources and tools pages: what you can use, the tools, outside tools, how to make a change and how to get feedback |
| `tools/help_centre/` | The help centre builder every app's help uses: Markdown and `help-centre.json` in, the standard help centre out (`docs/HELP-WRITING.md` section 11) |
| `tools/` | Build, contrast, icon, sync, privacy and Plain English (`verbose-check.py`, warns only) scripts |

## Help centre components

The help centre standard (owner, 14 November 2026) added these components to `components.css` and
`components.js`. Each is in the gallery under **Help centre**, and `docs/LIBRARY.md` has its classes and rules.

| Component | What it is |
|---|---|
| Top links (`.top-links`) | The seven main items of a help centre as quick links in the header |
| Side tree (`.side-tree`) | A side menu that folds three levels deep (area, group, page), with the current page marked and open; works with no script |
| Journey (`.journey`, `.stage-card`) | Stages on a dashed path, each with a column of cards under it |
| Flow chart (`.flow-chart`) | A decision chart in SVG that follows every theme, with the same paths in words |
| Answer card (`.answer-card`) | A numbered answer with its number and heading on a grey band |
| Feature card (`.feature-card`) | The newest thing, with a chip and a small chart or picture |
| Solver card and solver (`.solver-card`, `.solver`) | The way into the problem solver, and the solver itself: one question at a time, lists of links with no script |
| Version badge (`.version-badge`) | The latest version beside a heading, with no date |
| Plug-in card and band (`.plugin-card`, `.plugin-band`) | A plug-in in the grey band design, in a list and at the top of its pages |

## Open the gallery

Open `index.html` in a browser; it needs no server and no build. Each part of the design system has its own page:
Foundations, Components, Patterns, Guides, Boards and Resources. Each page has Previous and Next, a search and a skip link.

Display, in the header, changes the theme (Light, Dark, Soft dark, High contrast and High contrast dark), the text size, wider
spacing and reduced motion. Menus, slide-outs, the phone menu and the dialog all work. The site is also published at
<https://themightytrex.github.io/design-system/>. The old address `gallery.html` still works: it sends each old link,
such as `gallery.html#buttons`, to the page that now has that section.

The boards open the same way: start at `areas/index.html`, choose an app, then a board in the menu. Each board
shows in the page; Open on its own shows it in the whole window.


## Design resources and tools

[Design resources and tools](https://themightytrex.github.io/design-system/resources/) lists everything here you can use, on five pages:

- [Overview](https://themightytrex.github.io/design-system/resources/): the gallery, tokens, palettes, icons, font, boards, guides and licences.
- [Tools in this repository](https://themightytrex.github.io/design-system/resources/tools.html): what each script does and the command that runs it.
- [Outside tools for accessibility and testing](https://themightytrex.github.io/design-system/resources/outside-tools.html): contrast checkers, automatic
  checks, screen readers, magnifiers and voice control.
- [Make a change](https://themightytrex.github.io/design-system/resources/make-a-change.html): the 10 steps from `git pull` to the change in every app.
- [Get feedback](https://themightytrex.github.io/design-system/resources/get-feedback.html): testing with real people, automatic checks, and feedback in the
  product with [Snaglist](https://github.com/TheMightyTRex/snaglist).

The pages are in `resources/`. Change the bodies in `resources/content/`, then run
`python3 resources/make.py` and `python3 tools/build.py`.

The site's header, main menu (Components, Boards, Guides, Resources), phone menu and footer come from
`tools/sitepage.py`, used by the resources pages and the Boards pages. The gallery keeps its own copy, because
its header also has search: change both when the main menu changes.

## Change a component and sync it

In short: pull first. Change the library here, never the copies in the apps. Build the gallery and check five themes
and 175% text. Run `tools/contrast.py` and `tools/check_accents.py` (0 failures each), then `tools/check_words.py`,
`tools/check_tokens.py` and `tools/check-private.sh`.

Commit, and ask before you push. Then run `tools/sync.py` and commit in each app.
[Make a change](https://themightytrex.github.io/design-system/resources/make-a-change.html) has every step, with its
command.

`tools/install-hooks.sh` adds a pre-commit check. The check stops banned words and private details from being
committed. Private details are home network addresses, email addresses, keys and the words in your own
`.private-words` file.

## Mica, the default design

Since 18 November 2026 (DASH-479) the design system's default is Mica. It has neutral greys, 6px corners, a light lift
on cards and menus, and one accent colour, which is Blue unless you choose another. The dashboard card is the model
for every container. The design before it (teal on blue-grey, square corners) is the Classic style in Starboard's
Styles plug-in.

## Accessibility floor

Everything here meets **WCAG 2.2 level AA** in every theme. In practice:

- 4.5:1 contrast for text, and 3:1 for control borders, card edges, the menu hover edge and the focus ring. This holds
  with every accent colour, and `tools/contrast.py` and `tools/check_accents.py` measure it.
- 44px controls and targets, and a visible 3px focus ring.
- Status in words plus a shape or an icon, never colour alone.
- Keyboard first: slide-outs and dialogs are named, keep focus inside, close with Escape and return focus.
- Everything works at 175% text and with wider spacing; nothing moves when Reduce motion is active.

`docs/ACCESSIBILITY.md` has the full checklist and how to test each item.

## Contributing

Read [CONTRIBUTING.md](CONTRIBUTING.md). Every word follows the [content design guide](docs/CONTENT-DESIGN.md).

## Licences

- Code (CSS, JavaScript, HTML and tools): [MIT](LICENSE).
- Guides and documentation (`docs/` and the Markdown files): [CC BY 4.0](LICENSE-DOCS.md).
- Font: Atkinson Hyperlegible Next, [SIL Open Font License 1.1](fonts/LICENSE-OFL.txt).
- Icons: [Lucide](https://lucide.dev), [ISC licence](licences/LUCIDE-ISC.txt); some Lucide icons come from
  Feather (MIT, in the same file).
- Colour themes Dusk, Lime, Rose and Amber: after [Hallmark](https://github.com/Nutlope/hallmark) by the Hallmark
  contributors, [MIT](licences/HALLMARK-MIT.txt). Colours only; no fonts or code are copied.
