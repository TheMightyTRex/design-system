# Design system

Version 0.2, 26 November 2026. The design system of Starboard, its plug-ins and Stallboard (it began in November 2026 as Storyarr's, which was retired on 11 November 2026). The target every page moves towards. `COMPONENTS.md` lists what
exists today, and the redesign plan behind it is kept privately. Other guides cover other things:

- words are in `CONTENT-DESIGN.md`, and changelogs are in `CHANGELOGS.md`
- accessibility is in `ACCESSIBILITY.md`, `WCAG.md` and `ALT-TEXT.md`
- security checks, and how to report them, are in `SECURITY-CHECKS.md`
- the component reference is `LIBRARY.md`

**For AI agents:** when you build or touch UI, use these tokens, templates and components. If something you
need is missing, add it here first (and say so to TheMightyTRexUK) instead of inventing a one-off style.

## 1. Principles

1. **One way to do each job.** One status chip, one card, one side panel, one dialog, one toolbar.
2. **The same place every time.** Page title, section navigation, toolbar, content, side panel: same order on
   every page.
3. **Status first.** Every book shows its status with the same words, colour and icon wherever it appears.
4. **Calm by default.** Light theme, plenty of space, covers carry the colour; the interface stays quiet.
5. **Mica (owner, 18 November 2026, DASH-479).** Mica has calm neutral greys and 6px corners (`--radius`) on buttons,
   chips, cards, inputs, menus and dialogs. Cards have a light layered lift. There is one accent colour, which is Blue
   unless another is chosen.

    The dashboard card is the model for every container. It has a surface, an edge in `--color-divider` (the same
    colour as every rule) and Mica's corners. A grey band across the top holds its name and status, and its body sits
    under it; avatars, spinners and status dots stay round. The design before Mica is the Classic style in Starboard's Styles
    plug-in.

6. **Accessible is the baseline.** WCAG 2.2 AA in every theme; 44px controls; keyboard first.
7. **Inspired, not copied.** Audiobookshelf and Radarr are references for ideas only; no copied code or assets.

## 2. Tokens

One token file (`apps/web/src/tokens.css`, task UX-02) with **role names**, defined once per theme
(Light, Dark, Soft dark, High contrast and High contrast dark). Components use only these, and
Soft dark is Dark with `data-dark="soft"` on `<html>`. The token `--size-scale` (1, 1.15, 1.30 and 1.45 at 100%, 125%, 150% and 175% text) grows `--space-*` and control heights with the text. So controls stay in proportion at large text (`LIBRARY.md`, Foundations).

### Colour roles

| Token | Use |
|---|---|
| `--color-bg` | Page background |
| `--color-surface` | Panels, cards, header, side panel |
| `--color-surface-raised` | Dialogs, menus, toasts |
| `--color-surface-sunken` | Wells, code, empty cover placeholder |
| `--color-text` | Body text |
| `--color-text-muted` | Secondary text (still 4.5:1) |
| `--color-border` | Dividers and control borders (3:1 for controls) |
| `--color-accent`, `--color-accent-text` | Primary buttons, links, current item, focus ring |
| `--color-focus` | Focus outline (defaults to accent; stronger in high contrast) |
| `--status-success-bg/-fg` | In library |
| `--status-info-bg/-fg` | Downloading, Importing, Searching |
| `--status-neutral-bg/-fg` | Waiting, Not released, Wanted |
| `--status-warning-bg/-fg` | Needs attention |
| `--status-danger-bg/-fg` | Failed, danger actions (`.btn--danger`), errors |
| `--status-muted-bg/-fg` | Excluded, Not requested |

Map today's `--c-*` values onto these roles; delete the rest. Define the four undefined variables found in
`COMPONENTS.md` section 1 or replace them.

### Type

**One typeface everywhere: Atkinson Hyperlegible Next** (decided 1 November 2026, built in v0.4.8). It is set once as
`--font` on `:root` (`"Atkinson Hyperlegible Next Variable", system-ui, sans-serif`). It loads for everyone from
`@fontsource-variable/atkinson-hyperlegible-next`, and every `font-family` and `font:` rule uses `var(--font)`. There
are no serif headings and no monospace, so versions, paths and commands use it too.

Form controls inherit it. There is no Low-vision font switch any more, because the font is always on.

Base 16px (1rem), scaled by the Text size setting. Six steps only:

| Token | Size | Use |
|---|---|---|
| `--text-xs` | 0.75rem | Chip text, captions |
| `--text-sm` | 0.875rem | Secondary text, table cells, toolbar |
| `--text-md` | 1rem | Body |
| `--text-lg` | 1.25rem | Panel and section headings (h2) |
| `--text-xl` | 1.5rem | Page heading (h1) |
| `--text-2xl` | 2rem | Home and hero headings only |

Two h2 sizes are intended (owner, 10 December 2026). A page section heading is `--text-lg` (browse, wizard and list pages). A heading inside a settings section, a dashboard card or an install page is `--text-md` (the settings section head part). Do not set an h2 size in an app; pick the part.

Line height 1.5 for body, 1.25 for headings. Weights 400 and 600 only. Low-vision font swaps the family.

### Space, size, motion

- Space scale (4px grid): `--space-1` 4, `--space-2` 8, `--space-3` 12, `--space-4` 16, `--space-6` 24,
  `--space-8` 32, `--space-10` 40, `--space-12` 48.
- Control height `--control-h` 44px. `--control-h-compact` (32px, `.btn--compact`) only inside dense tables, never
  for the only way to act and never beside a 44px control.
- Radius `--radius` 6px (Mica); `--radius-round` 50% for avatars and dots.
- Hover on menus: `--color-hover` (the text colour at 7%, 9% in dark) with an edge in `--color-hover-edge`. The edge
  is the border colour, or the text colour in High contrast, and is at least 3:1 against the menu behind it. The
  current item keeps `--color-control-active` (the accent's soft tint) and the accent bar.
- Glass: `--glass-alpha` (92% light, 90% dark) and `--glass-filter` go on the header, side menu, menus, slide-outs and
  dialogs only. The wash across the page is `--page-tint` (3%). Glass is solid in High contrast, with Reduce
  transparency and without backdrop-filter.
- Theme: Light by default; Dark only when chosen; Match device follows the device through `SharedComponents.applyTheme`.
- Shadows: `--shadow-card` on cards, panels, settings sections and tables; `--shadow-raised` on menus, slide-outs, dialogs and toasts. None in High contrast.
- Focus ring width `--focus-w` 3px.
- **Names that are not tokens** (17 November 2026). An app's CSS uses only the names in `tokens.css`. A name that
  is not there falls back to whatever the app wrote after it, so the design system no longer decides. Use these
  instead:

    | Not a token | Use |
    |---|---|
    | `--radius-1`, `--radius-2`, `--radius-3`, `--radius-control` | `--radius` (6px, Mica) |
    | `--focus-width` | `--focus-w` |
    | `--weight-normal` | `--weight-regular` |
    | `--text-base` | `--text-md` |
    | `--font-mono` | `ui-monospace, monospace`, written out |

    `tools/check_tokens.py` lists every name an app's CSS uses that `tokens.css` does not have.

- Shadow `--shadow-raised` for dialogs and side panels only; none in high contrast (use borders).
- Motion `--motion-fast` 120ms, `--motion-panel` 200ms ease-out; both 0ms with Reduce motion.
- Cover sizes: `--cover-s` 96px wide (summary panel), `--cover-m` 128px (compact wall), `--cover-l` 176px
  (shelves). Aspect 2:3; audiobook squares are letterboxed, not cropped.

## 3. Shell

```
┌ Navigation ┬ Header: sub-menu (icons, current underlined) · search · actions · Display ┐
│ Library    │ Page heading (h1) · summary line                                         │
│ Discover   │ Toolbar: view switch · search in section · filters · sort · Customise    │
│ Activity   │ Content (template)                              │ Side panel (right)     │
│ Settings   │                                                 │ slides in on select    │
└────────────┴─────────────────────────────────────────────────┴────────────────────────┘
```

- **Side menu (2 January 2027, as in Starboard 1.1):** every page, in groups by task (Home, Your media, Find more, Downloads,
  Your server, Settings) as an accordion: one group open, the group of the current page first. It folds to icons on a desktop and
  is a drawer opened by the menu button on phones. The icon rail of earlier versions is retired (History, Shell (old)).
- **Header (2 January 2027):** the server's name is on the left; Help, Plug-in store, Feedback, Display and the person's own
  settings are on the right. A page's own pages are the level 2 menu in a second row (the tabs part, with More). Search is
  the first item of the side menu. Until 1.0 the sub-menu was on the left of row 1 (retired). Nothing else goes in the header. For now, page actions (the connection warning, the Lists menu on Discover)
  sit in a `.page-actions` row. It is at the top right of the page body, until the section toolbar takes them.

    Under 1100px the sub-menu drops to a full-width row under search. On phones it lives in the ☰ drawer. Tabs show
    a More menu when they do not fit.

- **One control height:** search and every header, toolbar, panel and menu control is `--control-h` (44px;
  an older name was `--control-height-large`). Never type 44px by hand; `--control-h-compact`
  (32px) is the compact size for dense tables only. Split or framed controls give the frame the height.
- **Page actions in the header are menus, not rows of buttons.** Related actions share one menu button (Lists: Add
  list, Refresh all lists, refresh one service). Menus open with focus on the first item, arrow keys move, and Escape
  closes and returns focus.
- **Menu names, renamed (TheMightyTRexUK, 4 November 2026):** use *side menu*, *level 1 menu* and *level 2 menu*. They
  replace main menu, 1st level and 2nd level.
- **Menu names (TheMightyTRexUK, 2 November 2026):**
    - *side menu* is the left menu of groups (it was the left rail, the main menu and the 1st level).
    - *level 2 menu* is header row 2, a page's own tabs: In my libraries, Authors...

    The side menu has an icon for each group and each page; the level 2 menu is names only.
    All icons live in `apps/web/src/navigation.ts`.

- **Section navigation:** level 2, in the header row, in every section. Never page tabs underneath as well.
- **Page heading:** one visible h1 on every page (no hidden h1s), with an optional one-line summary
  ("12 of 13 in your library · 3 excluded").
- **Section header and toolbar (level 3), design D, chosen 1 November 2026** (design D, from a
  private mock-up):
    1. **Heading row:** the section's h1 and a one-line summary with counts on the left, and the view switch on the
     right. For example, the switch is Covers or List, or List and detail or List.
    2. **Filter row:** search within the section comes first. Then come quick-filter chips with counts, which are
     buttons that are pressed or not (`aria-pressed`). Then come dropdown filter chips ("Media", "Library", "Genre"),
     which turn accent-coloured and show their value when set ("Media: Audiobooks"). At the far end are Sort ("Sort:
     Title", with Reverse) and Customise.
    3. **Applied filters row** (only when something is filtered): "Filtered by", one removable chip per active
     filter, Clear all, and "Showing N" at the end.
    4. Results.
  Missing pieces leave no gap. On phones the filter row scrolls sideways with back and forward buttons, and
  Sort and Customise stay visible.
- **Level 4:** only inside a side panel or an item page's tabs.

## 4. Page templates

| Template | Used by | Shape |
|---|---|---|
| **Collection** | Library Books, Discover shelves, a follow's bookshelf, search results | Toolbar, status filter chips with counts, cover wall or list (view switch), side panel on select |
| **List and detail** | Library Authors and Series, Following, Activity | Toolbar, list of rows on the left, the selected item's bookshelf or details on the right. On phones the detail opens as its own page |
| **Item page** | Book, author, series | Header (cover, title, status chip, main actions), then tabs: Book = Overview, Editions and files, History |
| **Settings group** | Settings (six groups: General, Accounts, Sources, Library, Downloads, System) | Group navigation in the header; sections as cards with a heading, one-line description, fields; save per section |
| **Home** | Home | Three bands: Needs you (Needs attention items), Happening now (downloads, searches), Coming soon (Not released, calendar); each item links to its page |
| **Wizard** | Onboarding, upgrade | Step list, one question per step, Back and Continue, Keep the defaults and finish |

## 5. Components

| Component | Replaces | Notes |
|---|---|---|
| **StatusChip** | Every status badge in `COMPONENTS.md` section 5 | Props: status (vocabulary), detail. Tone from the status tokens; icon plus text |
| **CoverCard** | `.book-card`, `.cover-wall-book`, discovery cards | Cover, title, author, StatusChip; whole card selects; no action buttons on the cover |
| **Row** | Request rows, follow rows, review cards | Cover thumbnail, title and secondary line, StatusChip, one primary action, overflow menu |
| **SidePanel** | BookSummary, `.book-drawer`, `.release-drawer` | Right side, under the header, 360 to 420px; Escape, or selecting outside it, closes it. Focus managed. Full screen on phones. **Header (standard, v0.4.8):** `.side-panel-header` from `apps/web/src/side-panel.css`: the panel's name in bold (`.side-panel-title`, 1rem, weight 700) and the close button (X, `aria-label` "Close …"), on a white bar (`--panel-header-bg`; the surface colour in dark) with a grey line under it (`--panel-header-line`), sticky while the panel scrolls, reaching the panel's edges (each panel sets `--panel-pad-top` and `--panel-pad-x`). Used by the My library summary ("Summary"), the bookshelf drawer ("Book") and the calendar day (the date) |
| **Dialog** | BookDialog and other `<dialog>`s | **Same header as SidePanel (2 November 2026):** `.side-panel-header` with the title in an h2 `.side-panel-title` (bold, 1rem) and the close X, white bar, grey line. Then body, buttons main-first; danger variant (`.btn--danger`). The Display dialog uses the same header |
| **Toolbar** | All filter bars | Slots in the order of section 3 |
| **FilterChips** | `.follow-status-filters`, `.activity-filters`, `.review-chips` | Buttons that are pressed or not (`aria-pressed`), with counts; "All" first |
| **Select** | Native selects and SelectMenu | One design; label always visible |
| **SectionNav** | `.page-tabs`, HeaderSubmenu, LibraryTabs | Links with `aria-current`, icon and label |
| **Tabs** | DetailTabs and BookDetail's copy | Real tabs with arrow keys, for item pages only. Built as `.tabs` (20 November 2026, `LIBRARY.md`) |
| **Button** | Assorted | Variants: primary, secondary, quiet, danger (`.btn--danger`). One primary per view |
| **EmptyState, LoadingState, ErrorState** | Notice, Empty, Loading | Words follow the content guide patterns |
| **Toast** | Assorted inline confirmations | `role="status"`; Undo where possible |
| **ProgressBar** | Download percentages | Text label always |
| **SummaryHeader** | `.wall-header`, follow headers | Title, kind line, progress bar of released books in library, counts, main actions |

### Use the part (27 December 2026, DASH-703)

A pattern needed in a second place goes into the design system first, as a gallery entry and a part; then each app uses it. An app may add a modifier or a layout to a part's class, never a class named for the same job (chip, badge, notice, banner, callout, toast, empty, crumbs, tab, card, tile, dialog, sheet, bar, saved, reset). Where no part fits, add one here first.

The guard is `tools/check_local_copies.py`, which `sync.py` copies into each app. It lists local copies (a rule equal to a library rule, a rule 90 per cent equal under another name, a class named for a part's job, a function named like a shared helper) against a ratchet baseline, `tools/local-copies-baseline.txt` in the app. Only a new finding fails, and the baseline may only shrink: remove its line with the fix. Every pull request template has the line "Use the part".

### Where status goes (2 November 2026)

One rule for every app, so a state is always in the same place relative to the thing it describes:

| Place | Pattern | Example |
|---|---|---|
| A heading (panel, page, slide-out) | `.title-status`: the chip straight after the name, centred on the heading's line. Details such as a version or a time go on the right or in the muted line, not in the chip | System, Overview: "Jellyfin ✓ Up to date", "Version 10.11.2" on the right |
| A list of things that each have a state | `.status-icon`: an icon straight after the name, the word in hidden text and a tooltip | Manage apps, What Starboard can access |
| A row with actions | The chip in `.row__side`, before the actions | Requests, downloads |
| A card | The chip in `.card__meta` | Apps |
| A stat tile | The chip under the value | Storage, Disks over 90% full |
| A cover | The chip in the cover's corner | Book walls |

- Never put status on a line of its own under a heading: it pushes the content down and reads as a separate item.
- At most two chips in one place (such as "Restart needed" and "Update available"); more belongs in a facts list.
- The chip says the state in the shared vocabulary (`guides/CONTENT-DESIGN.md`); it never holds a number or a date.

### Consistency rules (2 November 2026, from the design review)

- **One name for one action.** Re-reading status is **Check now**, everywhere: page heads, slide-outs, Updates and the actions of a plug-in. It is the same label before and after a first check (owner, 26 November 2026; it was Check again).
  **Run now** only starts a server job, and a slower job is named by what it does (Storage: **Sort by type again**).
- **One way to save settings.** Choices (option cards, selects, switches, radios) save as soon as they change, with a
  saved note beside the control (section 9). Text fields save with `.inline-save` (one field) or `.save-bar`
  (several); their Save button is secondary, and at most one primary button shows at a time. A slide-out or dialog that
  edits one thing (an app, a connection) keeps one Save as the primary button in its foot.
- **Buttons start on the left**, with the main action first, in every dialog, slide-out and wizard foot. A danger
  button in a slide-out and Skip this step in a wizard sit apart on the right (LIBRARY.md, Button).
- **Danger is shown before and after.** A button that opens a danger dialog is `.btn--danger`; delete and remove
  use the `trash-2` icon; the dialog's other button is **Cancel**.
- **One-of-several filters** are `.segmented`; filter chips are for filters that can be active together.
- **Headings at one level are one size.** Panel and section titles take the library's size for their level; do
  not resize them per page.
- **Chart text** follows Text size. SVG text uses `--text-xs` or `--text-sm` in a viewBox drawn at the real width, or
  sits in HTML beside the chart.
- **Every slide-out has the same header and body** (2 November 2026, TheMightyTRexUK). Every slide-out, including the
  phone menu, has its header in the page background (`--color-slide-header`, which is `--color-bg` in every theme).
  Its body and foot are on the raised surface, which is white in Light and the dark surface in Dark. Dialogs keep the
  plain panel header.

    **Display and accessibility** and **Release notes** are slide-outs, not dialogs.

- **Deliberate exception:** Starboard's Health first design fills a card that is not responding with the danger
  background, on top of the edge and chip. Trouble then stands out from across the room. Other designs
  use the plain card.

## 6. Filters and the address

Every filter, sort, view switch and on-and-off button that changes the page's address must start from
`currentParams()` (`apps/web/src/currentParams.ts`), the address as it is right now. Never build the next address from
`useSearchParams()`'s copy or from React Router's `setSearchParams(previous => …)`. Both are the copy from the last
render, so a quick second change drops the first (found 1 November 2026).

Links rendered on the page can use the
render-time copy, because they redraw with every change. The test `tests/ui/quick-filter-changes.spec.ts` makes two changes at
once and checks both stick.

## 7. Layout rules

**Rows of cards line up (owner, 9 December 2026).** In every row or grid of cards, tiles or option lists, the action button sits in one place on every card (the foot, one height). Pictures, titles, descriptions and meta line up across the row: "everything needs to align as much as possible". Use `.cards` (or `.stats`), which takes the rows from the grid with subgrid, never a fixed card height or margins.

Measure with `node tools/check_card_align.mjs` before showing a screen. It fails when a button top, a band, a title or a description sits at a different height on cards in one row. It checks at 100% and 150% text and at 375, 800 and 1280 px.

**Exception: the dashboard grid.** The cards in `.dash-grid` keep their different heights on purpose (owner, 9 December 2026). They are sized by what they show (a stat, a chart, a list), and the person arranges them. Their bands, titles and foot strips still follow the card parts, and `tools/check_card_align.mjs` leaves the grid out.

- Content max width 1440px; side panel pushes content on wide screens, overlays it under 1100px.
- Breakpoints: phone under 640px, tablet 640 to 1099px, desktop 1100px and up.
- Covers wall: auto-fill grid with `--cover-m` minimum; titles under covers, two lines maximum.
- Tables only for real tabular data (Activity history, logs); everything else uses Rows.
- Numbers in rows right-aligned; dates as in the content guide.
- **A state chip sits on its title's line** (12 November 2026). The title is on the left and the chip is at the right,
  centred on the line. Never put the chip on a line of its own under the title. Section headings, card headings, rows
  (in `row__side`), slide-out titles and sub-headings all follow it.

    In code, put `.title-chip` around the title and the chip. On a narrow screen the chip wraps under the title, still
    at the right.

## 8. Terminal

Every app also runs in a terminal, in the Run first script, the installer and the terminal set-up. A terminal wizard is
the browser wizard as text: same steps, words, answers and help (`WIZARD.md`, One
wizard, two ways to show it). The full rules are in `TERMINAL.md`, and the code is in `terminal/`.

- **Two ways to draw it.**
    - Boxed has a heading box ("App | step", "step 3 of 6") and a progress bar that ends where the box does. Then come the step and
    a menu fixed on the bottom two lines. The menu has b Back, ? Help, f Feedback, q Stop, and on the right what Enter
    does.
    - Plain is for screen readers, `--plain`, a window under 60 by 20, `TERM=dumb` or no terminal. It has numbered
    lines, never redrawn, with no colour, and the first line says which keys work.
- **Questions:** numbered answers, with the recommended one first, marked with a dot and "(recommended)". When someone
  comes back, it says "(your last answer)" instead. The default is in brackets, and Enter takes it.
- **Help** is a box over the step, titled "Help: " and the question; the step comes back as it was.
- **A job** has one bar, drawn in place. It shows the job, which job of how many, what it is doing, the timer, then
  how far it has got ("5 of 12 installed"). Only Ctrl+C works while it runs, and the wizard hides and drops other keys
  pressed meanwhile. A failure keeps the bar, marked, with the problem and the choices after it.
- **Feedback** is Snaglist's, drawn in the terminal: f from any question, or Report this problem after a failure.
  The report goes to the phone as a QR code that fits the window (`TERMINAL.md`, section 7), or as a link or a
  file. No answer is ever in it.
- **Every error has a number** (RF-01, IN-01) that the help centre explains.

## 9. Settings patterns

Approved by TheMightyTRexUK on 12 November 2026 (Starboard DASH-308 and DASH-310), revised on 19 December 2026 for
the shared renderer `settings-form`. Every Settings page, every plug-in's settings page and every settings slide-out
is built from these nine patterns and nothing else. Every group of plain fields is drawn by `settings-form` from a
settings schema (Library, Settings form), so the renderer, not a page, applies 9.1's rules. The
patterns page [Settings](../patterns/settings.html) shows each rule with a do and a do not; the gallery's Settings
patterns section shows each part.

| # | Pattern | Use it for | Code |
|---|---|---|---|
| 1 | **Section** | Each topic on a page: heading, one line about it, its state chip on the heading's line. A schema `group` is a section. Topic tabs first when a page has more than one topic (four sections or more by default). A page with fewer separate topics asks for them with `data-topic-min`. An "On this page" jump list is not used for separate topics (Library, Page topics: tabs, not a jump list) | `.settings-section`, `.settings-section__head`, `.title-chip`, `.topic-tabs` |
| 2 | **Setting rows** | One setting each: label and hint on the left, control on the right. In a group of choices only (switches, selects, folders, schedules), each change saves at once (9.1, rule 3). The saved note shows beside the control. A form that makes something new (an invitation, a library) gives each group `save: "group"`, so nothing is made until Save changes | `.settings-rows > .setting`, `.setting__text`, `.setting__control`, `.saved-note`; a number with a unit uses `.input-unit` |
| 3 | **Choice cards** | Two to four choices that each need a sentence | `.option-cards > .option-card` (radios) |
| 4 | **Location** | Every folder: the folder in words with free space, and the path small under it. Then Browse (opens in the right place), Set automatically (the right folder for this setting), and Enter a path under More options | `.location` |
| 5 | **Form with Save** | A group with any entered text (an address, a name, a number, a key). The whole group saves with one Save changes in the save bar at its foot. The bar also holds Test, when the values can be tested, and the saved note | `.form-stack`, `.save-bar`, `.saved-note`, `.tested` |
| 6 | **Status line and messages** | What is wrong or worth knowing: one sentence, then what to do, with at most one button | `.notice[data-tone]`, chip on the section's heading |
| 7 | **Empty and error states** | A list with nothing in it, or a part that could not load: what is missing and the one thing to do | `.empty` with one primary button |
| 8 | **Lists that open** | Things with several settings each (apps, sites, people): each row has its state chip and Edit, which opens a slide-out editor. Add is at the foot of the list. A long list of apps (Manage apps) shows the state as `.status-icon` after the name instead (section 5, Where status goes) | `.rows > .row`, `.row__side`, slide-out |
| 9 | **Danger zone** | Remove, delete, put back every default, clear: last on the page, its own section with a red edge. Each button opens a dialog that says what happens | `.settings-section--danger`, `.btn--danger`, danger dialog |

Rules:

- **No toast for a saved setting.** The saved note beside the control or the Save button says it ("Saved 16:31").
  A toast is for things that happen elsewhere or later, and for Undo after a Reset.
- **A unit is part of the control** (`20 | MB/s`), never only in the label or the hint.
- **A folder is never a bare text box.** Starboard knows the path each app uses for its folders; Browse shows the
  computer's folders and gives the app the path it uses.
- **More settings** are hidden until the page's small More settings switch is active, at the end of the heading's
  line. A location's path is always entered under its own More options, in Enter a path.
- **Slide-outs use the same patterns** inside; their one Save is the primary button in the foot.

### 9.1 The rules for every settings page (19 December 2026)

The research read GOV.UK, NHS, Apple HIG, Android (Material), Microsoft, Nielsen Norman Group, WCAG 2.2 and the
WAI-ARIA Authoring Practices. It is merged with what worked in the TV channel studio. Where they disagree, the rule takes the way that suits a keyboard-first, screen-reader-friendly,
lightweight app. Sources and the disagreements are listed on the [Settings](../patterns/settings.html) page.

1. **One schema is one page; each group is a section.** A page has a heading and one line about it; each group is a
   `section` with an h2 and one line. Up to five pages in an area use topic tabs; more than five, or two levels,
   use the settings workspace side tree. Every page and section has a stable address.

    *Why:* Apple asks for a stable settings frame that always shows where you are; Android groups 15 or more settings
    on their own screen. *Do:* "Networking" with the sections "Address" and "Remote access". *Do not:* thirty fields
    on one page with no headings, or tabs inside a tab.

2. **Find a setting from the Settings home.** One "Find a setting" box searches the labels, hints and section titles
   of every schema. Each result is a link that opens the page, the right tab and moves focus to the field, and the count
   is said politely. The index is made from the schema files when someone searches, and nothing is kept in memory.

    *Why:* Android advises search for deep settings, and 1.0 brings dozens of app pages. *Do:* "port" finds
    "Jellyfin, Networking, Port". *Do not:* a filter that hides rows on the page while someone enters letters.

3. **A group saves one way, never two.** A group of choices only (`switch`, `choice`, `choices`, `folder`,
   `schedule`, `time`, `window`, `order`) saves each change at once. It keeps focus on the control and shows the saved
   note beside it.

    A group with any entered text (`text`, `number`, `address`, `list`, `pairs`, `people`) saves as a
    whole with Save changes. In that group, a yes or no is a check box, not a switch.

    *Why:* Microsoft and Nielsen Norman Group say a switch takes effect at once; Nielsen Norman Group says never mix
    at-once controls with a Save button. GOV.UK checks entered answers when they are sent. *Do:* "Converting video"
    (two selects) saves at once; "Address" (server, port, Use HTTPS check box) saves with Save changes. *Do not:* a
    switch beside a text box that waits for Save, or a number that saves when focus leaves it.

4. **The save bar is the group's foot.** Save changes, then Test (when the group has one), then Discard changes, the
   count ("2 unsaved changes") and the saved note. It sticks to the foot of the window only while the group has
   unsaved changes and its own foot is out of view. Save is never inactive: with nothing changed it says "Nothing to
   save".

    *Why:* GOV.UK avoids inactive buttons because some people cannot tell why they do nothing. *Do:* "Save
    changes" with the count beside it. *Do not:* a grey Save that ignores Enter.

5. **Leaving with unsaved changes asks once.** A link, a tab, a tree leaf or Back opens a dialog: "Save your changes
   to Address?" with Save changes, Discard changes and Cancel (stays). Closing the browser tab uses the browser's own
   warning. Nothing asks when nothing changed.

    *Why:* Nielsen Norman Group's user control and freedom, and WCAG 3.3.4.
    *Do:* the dialog names the group. *Do not:* lose entered values without a word.

6. **Say where a value comes from, and Reset to the inherited value.** A page with levels names them in the schema
   (`levels`, `scope`). Each field that inherits shows an origin badge in words.

    Reset shows only on a value this page
    owns. It is named for its field and says what it gives back ("Reset size. Gives Medium, the network default"). After
    it, focus goes to the field, a status line says what happened and the toast offers Undo.

    A level with one member
    hides ("Station default"). A change at this level becomes an override when it is saved. A page without levels
    shows no badges; the hint may say the default ("Default: 8"), and putting back every default is a danger zone
    action.

    *Why:* WCAG 1.4.1 (never colour alone); Nielsen Norman Group: a Reset can be taken for Undo, so name it
    and offer Undo. *Do:* "Channel override" and "Reset size". *Do not:* a coloured dot alone, a bare "Reset", or a
    Reset on a value another level owns.

7. **More settings: one switch, one level.** Fields or groups marked `advanced` sit behind the page's More settings
   switch (part `more-rows`), never nested. A hidden field with an error or an override shows anyway, and the status
   line says why ("1 more setting shown: it has a problem"). Nothing most people need on first set-up goes there, and
   no required field without a default.

    *Why:* Nielsen Norman Group gives two levels as the practical limit; GOV.UK
    says never hide what most people need. *Do:* "Hardware decoding codecs" under More settings. *Do not:* "Server
    address" under More settings.

8. **Dependent fields follow their control.** A field with `show_if` comes straight after the field it depends on,
   and the change is said ("2 more settings shown"). Hidden, it leaves the Tab order and keeps its value.

    A setting that cannot be used for a reason elsewhere stays in view, inactive through `aria-disabled`. It shows the
    reason and a link to fix it (`unavailable` in the values).

    *Why:* Android places a dependent setting after its parent and says why
    it is unavailable. *Do:* "Most videos converted at once" appears after a graphics card is chosen. *Do not:* a
    setting that vanishes with no word about why.

9. **Risky settings ask; destructive actions live in the danger zone.** A setting that can cut people off (address,
   port, network, sign-in) carries `confirm` words and at least `gate: password`. Save opens a dialog that says what
   happens, with the outcome on the button ("Change the port"). Focus starts on Cancel, then it asks for the password.

    Ordinary settings never ask. Remove, delete, clear and put back every default are buttons in the danger
    zone, never fields.

    *Why:* Nielsen Norman Group: too many confirmations teach people to say yes without reading;
    WCAG 3.3.4. *Do:* "Change the port to 8097? Devices that use 8096 stop connecting until you change them too."
    *Do not:* "Are you sure?" with Yes and No.

10. **Secrets are never sent back.** The server sends `{"set": true}`, never the value. The secret field shows
    "Saved" and "Replace API key"; Replace opens the box with "Save API key" and "Keep the saved key". An empty Save
    is an error.

    "Remove API key" is offered only when the key is not required, and asks first. Paste is allowed,
    Show is named ("Show API key"), spellcheck is off and `autocomplete="new-password"`. A secret saves on its own,
    behind the password gate.

    *Why:* GOV.UK password input, and the three different masks Starboard uses today. *Do:*
    Saved, Replace, Keep. *Do not:* a box filled with dots, or "Leave empty to keep it".

11. **Say "needs restart" before and after.** A field with `needs_restart` says it in its hint ("Takes effect when
    Jellyfin restarts"). After a save, the group shows the Restart notice (Library, Restart where it is needed) with
    "Restart Jellyfin", which asks first. Nothing restarts by itself, and there is no standing Restart button.

    *Why:* a restart stops what people are watching, so they choose when. *Do:* the notice in the group that needs it.
    *Do not:* a restart the moment a box changes.

12. **Test checks what is on screen, without saving it.** A field or group with `test` has Test in its save bar (or
    beside a single field). Test checks the fields first (errors go to the error summary) and shows the busy state.
    It keeps focus on Test and says the result politely in `.tested` under it.

    A failure says which field to fix and
    links to it. The result clears when a tested field changes. Save never needs a passing test.

    *Why:* WCAG 4.1.3
    status messages; people want to try a key before they keep it. *Do:* "Connected to Jellyfin 10.11.2". *Do not:*
    a Test that saves, or a result in a toast.

13. **Errors: inline at once, the summary for a Save.** A field that saves at once and fails goes back to its saved
    value, shows its error and keeps focus. A failed Save puts the error summary, "There is a problem", at the top of that group and
    focuses it. The page title starts with "Error: " and the values are kept.

    A failure that is not one field's (the app did not answer) is a danger notice in the group, with what to do.
    Never a toast for a settings error.

    *Why:* GOV.UK and NHS error summary; our pages save one group at a time, so
    the summary sits with that group. *Do:* "Enter a port from 1 to 65535". *Do not:* "Invalid input".

14. **Help text: label, hint, error, control.** The hint is one sentence about what the setting does or changes,
    never the label again. Longer help is `help`: a "More about" link that opens the help slide-out. No placeholder
    text as help and no tooltip help.

    *Why:* GOV.UK's order, joined by `aria-describedby`; Android: supporting text
    says the state, longer help goes on its own screen. *Do:* "Small is 6% of the picture's height." *Do not:* a hint
    after the control, or a placeholder that disappears.

15. **A preview shows unsaved values, after the form.** A schema or group with `preview` uses the settings layout:
    the preview after the form in the page, sticky only in two columns. It shows the values on screen before they are
    saved; a polite status line says what changed after a pause.

    A control inside the preview only repeats a field in
    the form, with the same name. Only for settings people judge by eye.

    *Why:* Microsoft reflects a change as it
    happens; Apple keeps the result in view; WCAG 1.3.2 reading order. *Do:* the corner logo preview beside Branding.
    *Do not:* a preview for a server setting, or a preview that is the only way to set a value.

16. **Settings that live elsewhere are named, not copied.** A setting another app or page owns is listed in words
    with its value and a link ("Change it in Jellyfin"). It is never a second control.

    *Why:* Apple asks apps not to
    copy system settings, because two controls for one value confuse people. *Do:* the TV studio's "Kept in
    Starboard". *Do not:* a copy that saves to the same place.

17. **Accessibility for all of it.** A group is a `section` with a heading. Radios and check boxes sit in a
    `fieldset` with a `legend`; a single field never does. Ids come from the key (`f-<group>-<key>`).

    One polite
    announcer per page says saved notes, test results, shown fields, Reset and restart; the error summary is the only
    alert. Nothing secret is ever said.

    Focus stays on a control that saves at once, and on Save after a good Save. A
    failed Save moves it to the summary, and Reset and Undo move it to the field. Replace moves it into the box, and Keep
    returns it to Replace. A new page moves it to its h1.

    *Why:* WCAG 1.3.1, 2.4.3, 3.3.1, 4.1.3; GOV.UK fieldset.

### 9.2 From schema to page

`settings-form` reads one schema and its values and applies the rules in 9.1. Each schema field and what it draws:

| Schema | What the renderer does | Rule |
|---|---|---|
| `title`, `about`, `help` | Page h1 or topic tab, the line under it, the "More about" link | 1, 14 |
| `groups[]` (`id`, `title`, `about`) | A `section` with an h2 and its line; its save mode comes from its kinds | 1, 3 |
| `kind` | The control and the save mode (Library, Settings form) | 3 |
| `label`, `hint`, `required`, `min`, `max`, `pattern`, `max_length`, `unit` | Label, hint, error words, `required` star, unit beside the box | 13, 14 |
| `advanced` (field or group) | Behind More settings; shown anyway with an error or override | 7 |
| `show_if` | Placed after its control; hidden fields leave the Tab order | 8 |
| `gate` | The password or app admin dialog before the save goes | 9, 10 |
| `confirm` (new) | The dialog's words and outcome button before a risky save | 9 |
| `secret` kind | Saved, Replace, Keep; own Save | 10 |
| `needs_restart` | Hint line before; Restart notice after | 11 |
| `test` (field or group, group is new) | Test in the save bar; result in `.tested` | 12 |
| `cost` | The muted line under the hint (`.setting__cost`) | 14 |
| `levels`, `scope` (new) | Origin badges, Reset at this level, the level that hides | 6 |
| `inherits` (new, field) | `false` for a field that has no levels on a page that has them | 6 |
| `preview` (new, schema or group) | The settings layout with the preview after the form | 15 |
| Values: `origin`, `inherited` (new) | The badge words and what Reset gives back | 6 |
| Values: `unavailable` (new) | Inactive control with the reason and a link | 8 |
| Values: `elsewhere` (new) | Named in words with a link, no control | 16 |

The fields marked new are not yet in the schema in the control plan. The renderer `settings-form` needs them before it can draw
the TV studio, Alerts or any page with levels.

## 10. Repeated items: which one to use

Starboard DASH-309, 12 November 2026. Settings have their nine patterns (section 9); this section does the same for
the items every other page repeats. Pick by what the thing is, not by its appearance. The classes are in
`LIBRARY.md`; the gallery shows each one.

| Item | Use it for | Do not use it for | Code |
|---|---|---|---|
| **List rows** | A list of things that each have a state or an action: downloads, requests, apps, connections, jobs | Real tabular data (use a table); things people browse by picture (use cards or covers) | `.rows > .row`, `.row__title`, `.row__meta`, `.row__side` |
| **Row that opens** | A row whose details or settings live in a slide-out | A row with several unrelated buttons | `.row--opens`; the title is the button, the whole row is the target |
| **Cards** | One thing people pick from a few: an app, a disk, a plug-in in a catalogue. It opens its page or slide-out | A box to group content (use a panel); a list of more than about 24 (use rows) | `.cards > .card`, `.card__title`, `.card__meta`, `.card__actions` |
| **Panels** | Grouping parts of a page under one heading: Overview's parts, a dashboard area | One thing to select (use a card) | `.panel`, `.panel__head` |
| **Status chips** | A state in words: Running, Needs attention, Not answering | A number, a date or a count (use the meta line or a count badge); more than two in one place (use facts) | `.chip[data-tone]`, beside its title (section 7) |
| **Status icons** | The state of each thing in a long list of apps or permissions | A single heading's state (use a chip) | `.status-icon[data-tone]` |
| **Filter chips** | Filters that can be on together: Films, Series, Missing | One choice of several (use a segmented control) | `.filter-chips > .filter-chip[aria-pressed]` |
| **Segmented control** | One of two to five short choices that changes the view: Week or Month, Rows or Covers | Filters that combine | `.segmented` |
| **Toolbar** | Everything that changes what a list shows, on one line under its heading: search, filters, sort, view, then the count at the end | Actions on the items (use a selection bar or the row's own buttons) | `.toolbar`, `.toolbar__row`, `.toolbar__end`, `.toolbar__count` |
| **Selection bar** | Actions on several chosen items: Follow, Delete | One item's action (use the row) | `.selection-bar` |
| **Notices** | Something on this page people should know or fix: one sentence, then what to do, with at most one button | Something that happened elsewhere or later (use a toast); a saved setting (use a saved note) | `.notice[data-tone]` with an icon and `.notice__title` |
| **Toasts** | Something that happened that the page does not show: an update started, a file downloaded | A saved setting, an error that belongs to a field or row (show it there) | `SharedComponents.toast` |
| **Empty state** | A list or part with nothing in it, or that could not load: what is missing and the one thing to do | A loading list (use skeletons) | `.empty` with one primary button |
| **Dialogs** | A decision or a short task that must finish first: confirm a removal, a password, one or two fields | Details of an item, or editing something with several fields (use a slide-out); help (use a slide-out) | `<dialog class="dialog">`; danger: `.btn--danger` and Cancel |
| **Slide-outs** | Details of one item, editing it, or help, while the list stays in view | Something people return to or link to (use a page) | `.side-panel` |
| **Tables** | Real tabular data that people compare across columns: logs, history, a comparison | A list of things with actions (use rows) | `.table-wrap[data-stack] > .table`; stacks into cards on phones |

Rules:

- **One kind per list.** A list is all rows, all cards or one table, never a mix. A list that can be rows or covers
  says so with a segmented control in its toolbar.
- **The state is next to its name.** In a row it is the first thing in `.row__side`, and on a card it is in `.card__meta`.
  On a heading it is on the heading's line (section 7). Never put it on a line of its own.
- **Actions sit after the state.** A row has at most two buttons; more go in its slide-out or a menu button. A card
  has at most one button besides opening it.
- **A filter shows its count**, such as `Films 12`, and `All` comes first. The toolbar's count says how many are
  shown, such as `24 of 310`.
- **A notice says what to do.** Its title is the state ("Not answering"), its sentence says why and what to do, and
  its one button does that. Two notices in one place become one.
- **Feedback appears beside what it is about.** A saved setting: a saved note beside it. An error about a field or a row:
  on the field or row, and focus goes there. Only what happens elsewhere or later is a toast.
- **Dialogs are short.** Up to two fields. Anything longer is a slide-out with its one Save in the foot.
- **Words for state changes** are Turn on and Turn off, never Activate, Deactivate, Enable or Disable.

## 11. Load more as you scroll

UX-52, owner, 9 November 2026. A long list can load its next page as its end comes into view, so people browse
without pressing Show more each time. It is built on the Show more button, never instead of it.

**Use it for** long walls and lists people browse in order: a library wall, a history, a wanted list.

**Do not use it for** results people compare or come back to by position, or a table people sort and scan. Also avoid it for a list with
things after it that people need often. Use Show more alone, or pages, for those.

**How it behaves** (`SharedComponents.loadMore`, classes in `LIBRARY.md`):

- The list ends with `.load-more`: a count ("Showing 40 of 2,418 films") and a real button ("Show 40 more"). The
  button is in the page's markup, so it is there before any script and if script fails.
- One IntersectionObserver per list watches that box and loads the next page when it comes within 600px of the
  screen. No scroll handlers and no timers, so a list costs nothing while nobody scrolls.
- While loading, a visible line says "Loading the next 40". When done, a polite status says "40 more shown" (or
  "40 more films shown"). A whole list is never a live region.
- Focus never moves on its own. A keyboard user who Tabs through the list reaches the new items next.
- Pressing the button loads the next page and moves focus to the first new item, so reading carries on there.
- **The footer stays in reach.** It loads only when the end comes into view. After three pages in a row it pauses with
  "Paused here so you can reach the end of the page". The button starts a new run.
- **The button alone** is used when Reduce motion is active, or in a browser without IntersectionObserver. It is
  also used when the person's setting asks for it (an app offers one, saved per account).
- **The A to Z list keeps working.** Jumping to a letter not yet shown loads up to it, moves focus to its heading,
  and starts the count of pages again (`reset()`). Back to top is never covered.
- A list of thousands may keep only what is near the screen (Show earlier titles at the top), so memory stays low.

