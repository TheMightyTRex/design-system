# Design system: rules for AI agents

The one public source of the shared components, tokens, icons, content design and accessibility guides for Starboard, its plug-ins and Stallboard. Apps keep copies made by `tools/sync.py`; this repository is the source.

## Map

| Where | What it holds |
|---|---|
| `tokens.css` | Every colour, size, space and motion value, per theme |
| `components.css`, `components.js` | Every component and its behaviour (both very large: search, do not read whole) |
| `gallery.src.html` | Source of the component pages: every part, live. `tools/site.py` writes `components/`, `areas/` and the pages from it |
| `icons.svg`, `tools/icons.txt` | The icon sprite and the list of icons in it |
| `palettes/`, `fonts/`, `terminal/` | Accent palettes, the font, the terminal frame and QR encoder |
| `docs/` | `LIBRARY.md` (decisions), `CONTENT-DESIGN.md`, `ACCESSIBILITY.md`, `HELP-WRITING.md`, `WIZARD.md` |
| `guides/`, `patterns/`, `foundations/`, `resources/` | Guidance pages |
| `tools/` | Checks, `build.py`, `site.py`, `parts.py`, `sync.py`, `paths.py` |

## Commands

- Install the privacy hook once: `tools/install-hooks.sh`.
- After editing a `*.src.html`: `python3 tools/build.py`, then `python3 tools/site.py`.
- Checks (run the ones your change touches, all before merging): `python3 tools/check_words.py`, `check_coverage.py`, `check_pages.py`, `check_on_this_page.py`, `check_tokens.py`, `python3 tools/contrast.py`, `node tools/check_card_align.mjs`, `node tools/check_demos.mjs`, `node tools/check_accordion_motion.mjs`, and `PAGES=... node tools/check_reflow.mjs` (375 px, 175% text, axe). Node checks need Playwright on Node 20 or higher: run them in the Playwright Docker image.
- Preview a change in five themes and at 175% text before you push.
- Sync into the apps: set `STARBOARD_WEB`, `PLUGINS_DIR` and `STALLBOARD_DS` to the app worktrees, then run `python3 tools/sync.py --check`, then `python3 tools/sync.py`. `sync.py` has no `--help`: never pass it. Without the variables it writes into the shared checkouts.

## How to change it

- Work in your own git worktree off `origin/main` (the owner's standing instructions say where), never in the shared checkout; other sessions use it.
- There is no CI. Run the local checks above, open a pull request, then merge it (squash) yourself.
- After a merge, sync into a Starboard worktree and a starboard-plugins worktree (above), and open pull requests there. Starboard's `ds` step compares its copies with this repository.
- Record a decision in `docs/LIBRARY.md`. Add a gallery demo for every new part, including uneven content for cards.

## Rules for every change

- One pattern, one part: extend the existing part once; never add a one-off class in an app.
- Controls side by side share one height token. In every row of cards the buttons and all parts line up (`.cards`, subgrid).
- Lightweight first: small CSS and JavaScript; each large part loads only where used (`tools/parts.py`).
- Accessibility: axe, reading order, keyboard and Tab walk, focus after actions, live regions.
- Never change a copy inside an app; change it here and sync.
- Writing: British English, sentence case, no em dashes, no contractions, never "See" or "Look" in text people read (name the thing instead), short sentences. The guide is `docs/CONTENT-DESIGN.md` in the design system.
- No employer or work client names anywhere. Sign as TheMightyTRexUK (GitHub owner TheMightyTRex); never use a personal name in repositories, docs, commits or pages.
- Commits end with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- Releases, tags and anything on the live server need the owner's OK. Never release or tag on your own.
- Take the recommended choice on a question and record it as `[taken: recommended]` in the owner's decisions file.
