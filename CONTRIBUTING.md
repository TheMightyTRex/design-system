# Contributing

Thank you for helping. This repository is the one source of the design system for Starboard, its plug-ins and Stallboard,
so a change here reaches every app.

## Before you start

- Pull the latest version: `git pull`.
- Read `docs/LIBRARY.md` and use an existing class before you write a new one.
- Run `tools/install-hooks.sh` once, so the privacy check runs before each commit.

## Words

Every word, in the components, the gallery, the guides and commit messages, follows the
[content design guide](docs/CONTENT-DESIGN.md). The rules people miss most often:

- British English (colour, organise, licence as a noun).
- Sentence case everywhere, including headings and buttons.
- No em dashes and no contractions.
- Name controls by their label, never by their position.

`python3 tools/check_words.py` finds the banned words in the text people read, and fails on each one.

`python3 tools/check_coverage.py` lists the block classes in `components.css` that Starboard, the plug-ins and Stallboard use. It fails on each one the gallery never shows in a live demo.

It finds the apps from `STARBOARD_WEB`, `PLUGINS_DIR` and `STALLBOARD_DIR`, given on the command line, in the environment or in `tools/paths.local.json`. It skips a folder that does not exist. Add a gallery section for it. A utility that needs no section, such as `stack-5`, is named in `tools/coverage-allowed.txt` with the reason.

`python3 tools/check_pages.py` checks that each part has its own page (run `tools/site.py` first) and that old addresses, `gallery.html#part` and a group page such as `components/inputs.html#fields`, still open it.

`python3 tools/check_on_this_page.py` fails a page that has an "On this page" list of jump links. A page with more than one topic uses page topics (tabs) instead. Only a long single-topic document may keep the list, and `tools/on-this-page-allowed.txt` names it with the reason.

## Rows of cards line up

In every row or grid of cards, the action button sits in the same place on every card (the foot). Pictures, titles, descriptions and meta line up across the row: build it with `.cards` (subgrid, `--card-rows`), never with fixed heights. Run `node tools/check_card_align.mjs` (Playwright) before you push; it exits 1 on a card row that is out of line. Add a card example with uneven content to the gallery for any new card part.

## Making a change

Follow [Make a change](https://themightytrex.github.io/design-system/resources/make-a-change.html). Pull, change the
library here, build, check five themes and 175% text, check contrast, record the decision in `docs/LIBRARY.md`, run
the privacy check and commit. Ask the owner before you push, or open a pull request. To test a change with people,
read [Get feedback](https://themightytrex.github.io/design-system/resources/get-feedback.html).

## Licences

By contributing, you agree that code is under the [MIT licence](LICENSE) and guides under
[CC BY 4.0](LICENSE-DOCS.md).
