# TRex Design System: the component library

Version 1, 2 November 2026. One component library for every app, so they share one design and one behaviour.
It follows `DESIGN-SYSTEM.md` and the guides in this folder (`CONTENT-DESIGN.md`, `HELP-WRITING.md` and `ACCESSIBILITY.md`).
File names in the tables here are relative to the root of the repository.

**Open `components/index.html` in a browser**: every component in it works as it does in the apps. The component pages use the same
header and menus as the apps. The main menu and search are in row 1, and the component groups are in row 2. Display
opens the Display and accessibility slide-out, with theme, text size, reduced motion, high contrast, underlined links
and wider spacing.

Slide-outs, menus, the phone menu and the dialog all work in the gallery.

## Files

| File | What it is |
|---|---|
| `tokens.css` | Every colour, size, space and motion value, as role names, for Light, Dark, Soft dark (Dark with `data-dark="soft"`, DASH-716), High contrast and High contrast dark, plus the display preference classes |
| `components.css` | Every component, in `@layer shared`, using only the tokens |
| `components.js` | The behaviour every component must have (menus, slide-outs, dialogs, phone menu, filter chips, copy, help, display settings), in plain JavaScript |
| `icons.svg` | Lucide icons as an SVG sprite (`<use href="#i-book-open">`); `tools/icons.txt` lists them |
| `fonts/` | Atkinson Hyperlegible Next (OFL licence) |
| `gallery.src.html` | The source of the component pages in `components/`, `foundations/` and `patterns/` (edit it, then run `python3 tools/site.py`) |
| `contrast-report.txt` | Made by `tools/contrast.py` (not committed): measured contrast for every text and control pair in all five themes; all pass WCAG 2.2 AA |
| `accent-report.txt` | Made by `tools/check_accents.py --report accent-report.txt`: every token pair the components draw, for every accent colour, in all five themes, including the menu hover fill and its edge. All pass WCAG 2.2 AA |
| `areas/` | Design boards for Starboard's screens, using the library, with slide-outs where they fit |
| `tools/build.py` | Turns an icon name written in double braces, as in i, a colon and the name, into the icon, and `<!--ICONS-->` into the sprite for any `*.src.html` |
| `tools/icons.py` | Rebuilds `icons.svg` from Lucide (the `lucide-react` package; set its folder in `tools/paths.local.json`) |
| `service-logos.svg` | The brand logos for places (Google Drive, OneDrive, Dropbox, Backblaze B2, Amazon S3, WebDAV): artwork from simpleicons.org, CC0. Each stays its owner's trademark, shown to identify that service only |
| `tools/sync.py`, `tools/paths.py` | Copies the library into Starboard, Stallboard and the two plug-ins that carry a copy; `paths.py` says where the apps are (`tools/paths.local.json`, not committed) |

## Principles

1. **One design for every app.** Same tokens, same classes, same behaviour. An app may add its own components
   (the charts on Starboard) but builds them from the tokens.
2. **Accessible is the baseline.** WCAG 2.2 AA in every theme. Controls and targets are 44px, and the focus ring is a
   visible 3px. Status is always in words plus a shape or icon, never colour alone.

    Keyboard comes first. Everything works at 175% text and with wider spacing, and nothing moves when Reduce motion is
    active.

3. **Mica, calm and dense enough.** 6px corners, one typeface, card edges and rules in one colour, one accent
   colour, one primary button per view. The dashboard card is the model for panels, settings sections, tables,
   slide-outs and dialogs: a grey band on top, the body under it.
4. **Things open where they make sense.** Slide-out for the details or editing of one item in a list; dialog
   for a decision; page for something people return to. Read the section "Slide-out, dialog or page".

## Menu names

Names (TheMightyTRexUK, 4 November 2026: "Side menu, Level 1 menu and Level 2 Menu"). Changed on 30 December 2026
(DASH-943, the owner's final choice after mock-ups):

- **Side menu:** the full menu on the left, in every app that has many pages: the logo with the app's name, a button to
  fold it to icons only, Search, then every page grouped by task as an accordion (`.side-nav`). One group is open at a
  time and the group of the current page starts open. The group heading is a plain round dot, with no number in it (the page count is a visually hidden ", N pages" in the
  heading's name, so a screen reader still says it): filled for the open group, a ring for the others, with no group icon while the menu is wide (the icons return when it
  is folded). The group of the current page has its heading in the accent colour. The current page has a filled dot
  before its name on the sub-menu line, bold words and `aria-current="page"`. The folded state is kept in the browser
  (`localStorage`); folded, each name shows on hover and on keyboard focus. Starboard's groups, in one order everywhere
  (Films, TV, Music, Radio, Books, Audiobooks): Home, Your media, Find more, Downloads, Your server, Settings. The old
  icon rail (`.rail`) stays in the library for apps that keep it.
- **Level 1 menu:** header row 1. In an app with a side menu it no longer holds pages: it holds the server's name on the
  left (plain text, up to 10 characters, no icon) and, on the right, Help, Plug-in store, Feedback, Display as an icon
  button, and an icon button for the person's own settings (its name says whose: "Your settings, signed in as Sam").
  Display stays a button beside the person's settings, not inside a menu, so the row stays short and Display is one
  press away (choice recorded 30 December 2026).
- **Level 2 menu:** header row 2, a page's own tabs (Starboard: My library, Collections, Series, Authors, Stations, and
  the six media pages of Discover), only when the page has them.
- On phones the side menu is a drawer from a menu button in the header, with the same groups and Search at the top. The
  header shows the menu button, the logo and the icon buttons without their words. The app's name and the server name
  stay for screen readers. The level 2 menu stays under the header.
- New icons for the header (30 December 2026): `store`, `message-square-text`, `circle-user-round`.

## Components

### Foundations
| Component | Classes | Notes |
|---|---|---|
| Colour roles | `--color-*`, `--status-<tone>-bg/-fg`, `--chart-*`, `--series-1` to `--series-7`, `--series-empty` | Five themes; accent is one token (UX-02 board offers Indigo, Teal, Amber) |
| Accent colours | `palettes/teal.css`, `dusk.css`, `lime.css`, `rose.css`, `amber.css`, `graphite.css` (Blue, the default, is `tokens.css`; Teal is the colour before Mica) | An accent over Mica's neutral greys: load `tokens.css`, one palette, then `components.css`. Each sets the accent, its soft tint, the chosen item, the count and the logo, in Light, Dark, High contrast and High contrast dark. The high contrast ones use a stronger shade (7:1). Surfaces, text, focus, status colours and chart series stay the same. Written by `tools/palettes.py` and checked by `tools/check_accents.py`. For an app where people choose (Starboard's own style), `palettes/app-palettes.css` holds all six under `:root[data-palette="…"]`; `tools/sync.py` copies it to Starboard's `css/palettes.css` with `palettes.json`. An app's own styles still win |
| Type | `--text-xs` to `--text-2xl`, `--font`, `--font-mono` | One typeface; scales with Text size. `--font-mono` is the system's monospace face, for code, addresses and keys |
| Space and size | `--space-1` to `--space-12`, `--control-h` (44px), `--control-h-compact` (32px, dense tables only), `--header-h` (64px), `--tabs-h` (48px), `--size-scale`, `--radius` (6px), `--radius-sm` (4px), `--radius-md` (8px) | The pixel values are those at 100% text. At 125%, 150% and 175% text every height and space token is multiplied by `--size-scale`, which is 1 plus 60 percent of the text step (1.15, 1.30, 1.45; DASH-716). So a button, a field, the header and the gaps stay in proportion with their words, and 44px stays the least control height. Use the tokens, never a fixed height in px, for anything a person presses or reads. Icons and corner radii do not scale. `--radius-sm` and `--radius-md` are for Starboard's own small and large boxes; they do not follow `--radius` |
| Status words in text | `--color-success-text`, `--color-danger-text` | The colour of a status word that sits in a line of text, not a chip. Both are the text colour: the word and its icon carry the status. A style may set them to `--status-success-fg` and `--status-danger-fg` |
| Icons | `icons.svg`, `svg.i`, `.i-lg`, `.i-xl` | Lucide, 2px stroke, decorative beside words. 182 icons since DASH-700 (9 December 2026), 41 added: listed in `tools/icons.txt` |
| Utilities | `.nowrap`, `.clamp-2`, `.clamp-3`, `.visually-hidden`, `.skip-link`, `.muted`, `.small`, `.numeric`, `code`, `.code-block`, `.stack-1` to `.stack-5` | Stacks put children one under another with a 4, 8, 12, 16 or 20px gap |

### Shell
| Component | Classes | Notes |
|---|---|---|
| Icon rail (retired, History: Shell (old)) | `.rail`, `.rail__brand` and `.rail__name` (logo with the name underneath), `.rail__logo` (logo only), `.rail__search`, `.rail__end`, `.rail__version`, `.with-rail` | Both apps; hidden on phones. `.rail__search` comes straight after the brand. The app's version, "v0.9.1", sits at the bottom in `.rail__end > .rail__version`, a link to the app's update page. When a newer release is out, an `.update-dot` sits directly before the number inside the link and pulses gently (still when Reduce motion is active). The link's hidden text and title say "update available" with the version |
| Header | `.site-header`, `.site-header--no-rail` (pages without a rail: name and logo start row 1), `.site-header__bar`, `.site-header__brand`, `.site-header__search`, `.site-header__search-btn` (phones), `.site-header__server` (the server name, start of the level 1 menu), `.site-header__actions`, `.site-header__tabs` | Row 1: 1st level, search, Help, Display. Row 2: 2nd level, only when the page has tabs. Nothing else. Help opens the help centre article for the page you are on, not the help centre's front page. That is the article for what the page does, or the help index's section when no one article covers the page. Its hidden text names the article's subject ("Help with checking your disks' health (opens in a new tab)"). Every page with the header has its own link, kept in one list in the app. The app's build stops if a page has none or an article is missing |
| Page tabs, the level 2 menu (DASH-953) | `.site-header__tabs` holding `nav.tabs.tabs--links.tabs--overflow` > `.tabs__list` > `a.tabs__tab` (`aria-current="page"`) | The level 2 menu is the tabs part, the same one as every other row of tabs; there is no separate `.menu-tabs` (removed 31 December 2026, the owner's rule "one pattern, one part"). Names only, no icons. A tab that does not fit moves to More. The rule is in "One tabs part". |
| Count and update dot | `.count`, `.update-dot` | Meaning in hidden text |
| Count badge (DASH-961) | `.count-badge` with `data-state` (`none`, `count`, `over`, `attention`); `SharedComponents.countBadge(badge, n, { label, attention })`; token `--radius-full` | How many things wait, at the end of a side menu row (Queue, Wanted, Requests; 30 December 2026, TheMightyTRexUK). The number is the signal, never colour: the visible number is `aria-hidden` and the link holds a visually hidden ", 3 waiting", so the name reads "Queue, 3 waiting"; no live region. None is hidden, over 99 shows 99+, attention (needs you) has a 2px edge as well as the danger colours. Height is 60 percent of `--control-h-compact` (it is not a control: nothing presses it). In a folded side menu it is a dot at the icon's corner with the same name. An app shows one only where it has a cheap count |
| Filter bar (DASH-962) | `.filter-bar` (`__row`, `__search`, `__group`, `__field`, `__count`, `__toggle`), a `.side-panel-layer` holding `[data-filter-slot]`; `SharedComponents.setupFilterBars(root)`; event `filter-bar-change`; part `filter-bar` | Search, selects, chips, view size and the count in one toolbar (30 December 2026, TheMightyTRexUK). Replaces the Library bar, Discover filters, Finished, Wanted and the Queue sort menu; the plain `.toolbar` stays for lists with no filters. One height, `--control-h`; wraps to two rows and never scrolls sideways. At 720px and under the group (selects, chips, view size) moves into the slide-out, opened by "Filters (2)" (chips pressed plus selects off their `data-default`), so it is read once; search and the count stay. The count is a polite status line |
| Tabs that do not fit (DASH-963) | `.tabs--overflow` on `.tabs`, `.tabs--links` (link tabs: `nav` of `a.tabs__tab` with `aria-current="page"`), added by script `.tabs__bar`, `.tabs__more`, `.tabs__more-btn`; `SharedComponents.setupTabsOverflow(root)`; part `tabs-overflow`; the menu part's `setupMenus` is in the kit | Tabs that do not fit move to a last More tab that opens a menu (30 December 2026, TheMightyTRexUK). Needed by Backup (7 tabs), the Plug-in catalogue (6) and phones. One style for in-page tabs and link tabs: the same `.tabs__tab` height, current bar and focus ring. In-page tabs keep one Tab stop (the chosen tab, or More when the chosen tab is inside it); arrows, Home and End move across the visible tabs and More; Enter, Space or Down opens the menu (radio items for in-page tabs, links for link tabs). When the current tab is in More, More has the current bar and says so in hidden text. It fits again on resize. Replaces the sideways scroll of `.tabs__list` where the variant is used; the level 2 header row uses it too (DASH-953), and so do page topics. It is part of the core, not a part, because most pages have a level 2 menu |
| Scroll cue (DASH-964) | `[data-scroll-cue]` on a wrapper (`.scroll-cue`), a first child `.scroll-cue__strip`, `ol` or `ul`; added by script `.scroll-cue__btn`, `.scroll-cue__fade`; `--scroll-cue-bg`; `SharedComponents.setupScrollCues(root)`; part `scroll-cue` | A strip that scrolls sideways says so (30 December 2026, TheMightyTRexUK): an `aria-hidden` fade at each cut edge and Scroll left and Scroll right buttons, 44px (`--control-h`), shown only on the side that has more and never hover only. Used by the A to Z jump on screens narrower than 48em (`.az-jump[data-scroll-cue]`, replacing its edge shadow) and any chip row that cannot wrap. If a button goes while focused, focus moves to the other or to the strip |
| Phone menu button (live) and the phone menu drawer (retired, History: Shell (old)) | `.phone-menu-button`, `.phone-menu`, `.phone-menu__section > a` (an item with no 1st level), `.phone-menu__search`, `.phone-menu__section`, `.phone-menu__foot` | Drawer from the left; search, main menu, 1st level; the version and sign out at the foot |
| Page and page head | `.page`, `.page--narrow` (Sign in, Set up), `.section-head`, `.section-head__control`, `.page-head`, `.page-head__text`, `.page-head__summary` | One visible h1; page actions on the right |
| Settings: Updates | the 2nd level menu | Settings, Updates has three pages. Update settings has the version, how to update, what the app can access, and About. Releases has the Releases accordion. Restore has a Restore your settings accordion with the saved copies and Restore from a file, then Go back to an earlier version |
| Sign out | `.btn` with the `log-out` icon in `.page-head .actions` | On every Settings page, beside the page title, so it is always one step away on a computer. Not in the Settings menu: with it there the menu falls back to icons only. Phones keep Sign out at the foot of the phone menu as well |
| Footer | `.site-footer`, `.site-footer__app`, `.site-footer__brand`, `.site-footer__links`, `.site-footer__maker`, `.maker-mark` | On every page but Sign in and Set up. Left: app icon and name, then Help (only when the app has a help centre). Next is Discord support server, only when the app has one. It opens in a new tab, with the external-link icon and the hidden words "(opens in a new tab)". Then come Release notes (opens the release notes slide-out) and the app's GitHub repository. Last is About and updates, with "Upgrade available" when a newer release is out. The version is not in the footer: it is at the bottom of the side menu and the phone menu. Right: the dinosaur mark and TheMightyTRexUK, one link to the GitHub profile (copy the markup from the gallery) |
| Display button | `.icon-btn` (sun icon, `.label` Display), `aria-haspopup="dialog"`, opening a `.side-panel` titled Display and accessibility; inputs with `data-display`, `data-display-save`, `data-display-reset` | Last item in the header on every page. The choices and their order are in `ACCESSIBILITY.md` section 1 |
| Page banner | `.page-banner[data-tone]`, `.page-banner__text`, `.page-banner__actions`; `SharedComponents.pageBanner(title, { text, tone, action })` returns the function that takes it away | One message for the whole app that stays while its state lasts (Connection lost, Restart needed, Read only), directly after `.site-header`, before the page (20 November 2026). Not for one page (`.notice`) or a result (a toast); a restart of one app stays in its place (DASH-470). One at a time. It does not stick, so it never covers focus. `pageBanner()` says it once: danger through the alert region, the rest politely |
| Popover | `.popover-wrap`, `.popover[data-align="start"]` (`role="dialog"`, not modal, `aria-labelledby` its heading), `.popover__head`, `__body`, `__body--flush`, `__foot`; `[data-popover][aria-controls]` on the button; `popover-open` and `popover-close` events | A small layer from a button to read and act on without leaving the page (20 November 2026). Focus moves to its heading (or `[data-autofocus]`); Escape returns it to the button; a press outside or Tab out closes it. Full width under the header on phones. Not for actions alone (`.menu`), a task (slide-out or dialog) or help (help links) |
| Alerts centre | `.popover[data-alerts]`, `ul.alerts`, `li.alerts__item[data-unread][data-tone][data-id]`, `.alerts__unread` (hidden "Unread: "), `.alerts__title` (a link), `.alerts__time`, `.alerts__read` (icon button "Mark as read: <alert>"), `[data-alerts-read-all]`. The button holds `.count` with hidden " unread"; `alerts-read` event with `{ ids }` | Header button "Alerts" (Starboard's word, `CONTENT-DESIGN.md` section 5) opening the newest alerts, with All alerts in the foot (20 November 2026). Unread: a dot, bold words and hidden text. Opening one or Mark as read marks it; focus stays on the alert; Mark all as read keeps focus and says so |
| Command palette | `[data-command-palette]` on its button (`.btn.command-palette-open` with `kbd` Ctrl K), `[data-command]` on buttons it should list, `.command-palette`; `SharedComponents.commandPalette.items = () => [{ label, hint, keywords, href \| run }]` | Find a page or action by name and go with Enter (20 November 2026). Ctrl+K or Command+K also opens it, like the button; `data-no-shortcut` on `<html>` takes the shortcut away (an app's setting, WCAG 2.1.4). A dialog holding the combobox, always open; it lists the side menu, menu tabs and phone menu links unless the app gives its own. Never the only way to anything |

### Actions
| Component | Classes | Notes |
|---|---|---|
| Button | `.btn`, `.btn--primary`, `.btn--quiet`, `.btn--danger`, `.btn--compact` | One primary per view. Words say what happens. **Where buttons sit** (TheMightyTRexUK, 7 November 2026): in every dialog, slide-out and wizard foot the buttons start on the left, the main action first, then Cancel or Back. A slide-out's danger button (Remove app) and a wizard's Skip this step sit on their own on the right. On phones a dialog's buttons take the full width, the main action on top. Never right-aligned with the main action last |
| Icon button | `.icon-btn`, `.icon-btn--bare` | Always named, including the thing it acts on |
| Split button | `.split-btn` | Main action plus a menu of related ones |
| Menu button and menu | `.menu-wrap`, `.menu`, `.menu__label`, `role="menu"` items | Related actions in one button (the Lists menu); sort as `menuitemradio`. Something to read and act on is a popover instead |
| Copy button | `.copy-btn`, `data-copy` | Confirms in a status message. 44px square (`--control-h`) with a rounded edge and a hover fill. `.copy-btn--label` is a bordered, raised button that grows to fit its word and the icon, at least 44px high (DASH-700) |
| Print (DASH-700) | `@media print` in `components.css`, `.no-print` | Prints black on white: the header, rail, toasts, save bar, selection bar, slide-outs that are closed, phone menu and skip link are hidden, cards, `.device-code__card` and tables lose their shadows and are not split across pages. Add `.no-print` to anything else that should not print. An open slide-out prints on its own, its text flowing across pages, with each link's address after its text (DASH-716). One print section; add to it, do not add another. |
| Reduced transparency (DASH-700) | `@media (prefers-reduced-transparency: reduce)` in `tokens.css` | Sets `--glass-alpha: 100%` and `--glass-filter: none`, so the frosted layers are solid when the device asks for less transparency (the layer rules in `components.css` already did this for the default style) |
| Action row | `.actions` | |
| Library action row (owner, 26 November 2026) | `.series-head__actions` (an item page) or `#lib-actions` in the page head (a tab), with `.series-head__follow` for Following | One row, the same on every type. Every control is the `--control-h` height and wraps on a phone, with the main action first. **Order on an item page:** the main action (Play, Find it, Find wanted episodes (n) or Listen), then Follow or Following, Keep and Watched. Then Choose a download, Quality and folder, Open in Reelix, Change match and Delete (danger, last). **On a tab:** Find all wanted (n) first (primary), then Bring in media, Select several, Save this view as default. One primary button in the row. The words are the Library vocabulary in `CONTENT-DESIGN.md` section 6 and the Find all wanted pattern in section 7 |

### Inputs
| Component | Classes | Notes |
|---|---|---|
| Links that open a new tab | `a[target="_blank"]` with the `external-link` icon last | Every link that opens a new tab shows the `external-link` icon after its words and says "(opens in a new tab)" for screen readers. An example is a provider's site in a list (TheMightyTRexUK, 7 November 2026). Help that opens in a new tab uses `help-new-tab` in front instead |
| Play in another app (Starboard, DASH-480) | `a.btn` (`.btn--primary` when it is the page's main action) with the `play` icon first and the `external-link` icon last | A link that opens a film or episode in the media server's own player, in a new tab, styled as a button. Visible word "Play"; screen readers hear the item and the app as well: "Play The Lost Valley in Jellyfin (opens in a new tab)". Always the full 44px button, never `.btn--compact`, as it can be the only way to play. Only where the app has the item and an address a browser can open is known. That is the app's address for browsers. When its only address is local to the server (127.0.0.1), it is the page's host and the app's port, as other Open links do. Never an address only the server can reach, such as a container's name. Not in the app yet: no link, and words where it would be ("Not in Jellyfin yet"). No address can be made: one info notice names where to add it, with a link to that setting. It replaces links that would fail |
| Field | `.field`, `.field__label`, `.hint`, `.field-error`, `.field__required`, `.required-key` | Label first, then hint, then error that says how to fix it. **Required fields** (TheMightyTRexUK, 7 November 2026): a required field's label ends with `<span class="field__required" aria-hidden="true">*</span>` and its control has `required` (or `aria-required="true"` for a group of choices). The key, "* = Required" (`.required-key`), is not in the form. It goes at the bottom of the help slide-out opened from a form or step that has a required field. Most people know the star, and the help is where it is explained (TheMightyTRexUK, 7 November 2026). Optional fields are not marked |
| Text, select, text area | `.input`, `.select`, `.textarea` | 44px; `aria-invalid` shows the error border. `readonly` (TheMightyTRexUK, 10 November 2026): a sunken box with a dashed edge for a value the app filled in and uses itself. An example is the setup code from the installer's link. Its hint says so |
| Search field | `.search-field` | A box with a Search icon button inside it at the right (the default for every `input type="search"`, added by components.js; opt out with `data-no-search-icon`) |
| Input with unit | `.input-group`, `.input-group__unit` | |
| Checkbox and radio | `.check`, `.check__text`, `.check__hint` | 22px box, 44px row |
| Switch | `.switch` with `role="switch"` | For settings that apply at once |
| Segmented control | `.segmented` | Two to five short options (theme, text size, view, cover size) |
| Option cards | `.option-cards`, `.option-cards--row` (side by side), `.option-card` | Choices that need a line of explanation; text stays at the top of each card |
| Filter chips | `.filter-chips`, `.filter-chip` with `aria-pressed` | In toolbars |
| Sortable list | `.sortable`, `.sortable__row`, `.sortable__handle`, `.sortable__label`, `.sortable__meta`, `.sortable__moves` with `[data-move="up"]` and `[data-move="down"]`; `.sortable__row--marker`, `.sortable__row--off` | Rows in an order the person sets, such as Reelix's qualities best first (UX-51, TheMightyTRexUK, 10 November 2026). Move up and Move down on every row are the keyboard, screen reader and phone way; the handle drags with a mouse or finger. Each button's label names its row ("Move 1080p web up"). Buttons are always available: at an end the status says so. A marker row (Stop upgrading here) moves like any row. Each move announces the new place and fires `sortable-change` with `detail.order` (each row's `data-value`) |
| Applied filters | `.applied`, `.applied__item` | Each removable, plus Clear all |
| Form layout | `.form-grid`, `[data-span="all"]`, `fieldset` | |
| Folder picker | `.folder-field`, `.folder-places` with `.folder-place` (`__icon`, `__text`, `__name`, `__detail`), `.folder-pathbar`, `.folder-crumbs`, `.folder-list` (`role="listbox"`) with `.folder-row` (`__name`, `__meta`) | Idea A (TheMightyTRexUK, 16 November 2026): a slide-out that opens on places. These are This computer, each disk, and each network share and cloud service the page brings things in from. Then comes one list of folders with a path bar (Back, then where you are). Each folder shows its size and what is in it, counted after the list shows ("Counting…" until then). Use this folder (primary) chooses the folder you are in. Back goes up, and from the top of a place to the places. Up and Down move, Enter or Right opens, Left or Backspace goes up, letters jump. Places are buttons, one Tab stop each. Every page that picks a folder uses this one. A terminal draws it as a numbered list with the path at the top (`TERMINAL.md`) |
| Combobox (searchable select) | `.combobox[data-combobox][data-noun][data-noun-one]`, `.combobox__input` (`role="combobox"`, `aria-autocomplete="list"`, `aria-expanded`, `aria-controls`), `__toggle` (`tabindex="-1"`, "Show all <noun>"), `__popup`, `__list` (`role="listbox"`), `__option` (`role="option"`, `data-value`, `data-hint`, `data-keywords`), `__hint`, `__none`, a hidden input; `SharedComponents.combobox(box, { options, onChoose, always })`; `combobox-change` event | ARIA 1.2 list autocomplete without automatic choice (20 November 2026). Focus stays in the box; `aria-activedescendant` and the focus ring mark the option the arrows reach. Down opens, Up and Down move, Enter chooses, Escape closes, then clears, Tab leaves. An exact name is kept on leaving, anything else goes back. The match is underlined, "No <noun> match" shows, and the number found is said politely after a pause, from a status inside the box. For more than about 15 options; fewer is a select or radios |
| Tag input | `.tag-input[data-tag-input]`, `.tag-input__list` (named like the field), `__tag`, `__field`, a hidden input with the words joined by commas; `tags-change` event | Short free words (words to skip, tags), 20 November 2026. Enter or a comma adds (pasted commas add several); leaving the box adds what is in it; a word already there says so. Each tag's Remove button is named "Remove <word>"; focus goes to the next one, or the box. Backspace in an empty box moves to the last Remove. Changes said politely |
| Secret field | `.secret-field[data-secret][data-name]`, `.secret-field__input` (`type="password"`, `readonly`), `[data-secret-show]` (`aria-pressed`), `[data-secret-copy]`, `[data-secret-replace]`; `secret-change` event with `{ value }` | An API key, token or password the app keeps (20 November 2026). Show and Hide named with the thing ("Show API key"), said politely. Copy confirms in a toast without the value. Replace empties the box with Save and Cancel (Enter and Escape); an empty Save shows the field's error. Set the value with `input.value`, never in markup. It is never in an attribute, a message, the title or the console. **Kept state** (19 December 2026, DASH-855): for a key the server must not send back, `data-saved="set"` or `"not-set"` and `.secret-field__state` say "Saved, not shown" or "Not set" in words. Replace (Add when not set) opens the empty box with Save and Keep ("Keep the saved API key"). Keep cancels and says the saved one stays, and Remove (`[data-secret-clear]`, only for a key that is not required) asks first with focus on Cancel, then sends `{ value: "", clear: true }`. Focus: Replace into the box; Save, Keep and Remove back to Replace. `preventDefault()` on `secret-change` keeps the box open when a save fails; `event.detail.later()` gives `done(ok, message)` for a save that answers later |
| Schedule picker | `fieldset.schedule[data-schedule]`, `.schedule__row`, `.schedule__days` (a fieldset named Days), `.schedule__day` (checkbox valued 0 to 6, short name shown, full name for screen readers), `.schedule__words` (`role="status"`); `[data-schedule-repeat]` (day, week, month, hour), `-time`, `-minute`, `-days`, `-date` (1 to 28 or `last`), `-words`, `-next`; `scheduleWords()`, `nextRun()`, `schedule-change` event | How often, which days and what time, read back in words ("Every weekday at 07:00", "Every hour at 15 minutes past"). The next run shows too ("Next: tomorrow at 07:00"), 20 November 2026. 24-hour times. Days show only for On chosen days. The day of the month only for Every month (19 December 2026). Examples are "Every month on the 1st at 03:00" and "On the last day of every month at 03:00". The minute only for Every hour. Chosen days have a tick, not colour alone |
| Time window | `fieldset.time-window[data-time-window]`, `[data-window-from]`, `[data-window-to]`, the schedule's `.schedule__row`, `.schedule__days` and `.schedule__words`, `[data-window-words]`, `[data-window-next]`; `windowWords()`, `window-change` event with `{ from, to, days, overnight, words }` | A span that repeats, such as download hours (19 December 2026, DASH-855). Part `schedule`. Read back in words ("Every night from 01:00 to 06:00"); a window that crosses midnight says "the next morning". The same start and end is refused in words |
| Error summary | `.error-summary` (`role="alert"`, `tabindex="-1"`), `.error-summary__title`, `.error-summary__list`; `SharedComponents.showErrors(form, [{ field, message }])`, `clearErrors(form)`, `setFieldError(control, message)` | After GOV.UK (20 November 2026): at the top of a form after a failed submit, titled "There is a problem" and focused. The page title starts with "Error: ". Each link uses the field's own error words and moves focus to the field with its label (or legend) in view. `showErrors()` also writes each `.field-error` (with hidden "Error: "), `aria-invalid` and `aria-describedby`. For forms of more than one field; a single inline-save field keeps its own error |

### Content
| Component | Classes | Notes |
|---|---|---|
| Settings helpers | `.inline-save`, `.form-stack`, `.setting__cost` | A field and its Save on one line; fields one under another; the muted line saying what a setting costs |
| Icon on a phone | `.btn--icon-on-phone` on a button with an icon | At 720px wide or less, the icon only, words kept for screen readers. For a repeated action in a list row, such as Watched (19 November 2026) |
| Section group | `section.settings-section.settings-section--group` holding `section.settings-section` cards with h3 headings | One topic with several cards, such as a plug-in's General (State, Versions, Jobs, What it may do, Remove). Topic tabs give the group one tab (19 November 2026) |
| File picker | `.file-field` > `span.btn.file-field__button` (icon, words, `input[type=file]`) + `.file-field__name` (`.is-chosen` once a file is chosen) | Every file upload: a button in the site's style, "Choose a file", with the file's name and size beside it, then "Choose another file". The real input lies over the button, so keyboards and screen readers work as usual. The form's button says what happens, such as "Upload and check" (owner, 19 November 2026) |
| Status chip | `.chip[data-tone]` | Word, shape and colour: dot, diamond (warning), square (danger), ring (muted). On a phone, a chip with an icon in a list row (`.rows .row`) shows its icon only. Screen readers still read the words (19 November 2026) |
| Title with status | `.title-chip` (the title and one chip: Starboard uses this), `.title-status`, `.title-status__chips` (several chips after the name; no app uses it yet) | A heading's status chips straight after the name, centred on its line; never on a line under it (read "Where status goes") |
| Status icon | `.status-icon[data-tone]` with `tabindex="0"` and `data-tooltip` | In a list of things with a state: an icon after the name, the word in hidden text and the library's tooltip. The tooltip replaced `title` on 20 November 2026, so keyboards reach it |
| Tag | `.tag` | Format or kind, not status |
| Media type tag, type group, type cards (12 December 2026, DASH-755; part `media-types`) | `.tag.tag--type` (icon first), `.type-group`, `__head`, `__note`, `__more`; `.cards.type-cards` with `.type-card__title`, `__count`, `__facts`, `__note` | Where one list mixes media types (Search, All wanted), every item has its type tag (Film, Series, Music artist, Album, Book, Audiobook, Radio show). Each type has a group with its count and where it goes. Each type also has a card whose count, facts, note and action line up (five rows, subgrid). Buttons name the type and the place (Add the artist to Music) |
| Avatar, app icon | `.avatar`, `.app-icon`, `.app-icon--compact` (32px) | Initials on a tile when there is no logo; `.has-image` for a logo |
| Cover | `.cover`, `.cover--row` (48px in rows), `.cover__badge` | 2:3; square audio covers letterboxed; the card's border, 6px corner and shadow on every cover (23 November 2026) |
| Facts | `.facts` (`dl`) | Author first, then Series; names are links |
| Stat | `.stats`, `.stat[data-tone]`, `.stat__value`, `.stat__label` | Edge colour plus words |
| Progress and meter | `.progress[data-tone]`, `.progress--busy`, `.progress--running`, `.meter`, `.meter__label`, `creepProgress()`; `SharedComponents.progress({ label, value, max, tone, busy, valuetext, decorative, img, labelledby, id })` and `setProgress(bar, value, valuetext)` | Value always in words. Waiting standard (DASH-493, TheMightyTRexUK, 20 November 2026): a bar that is working is 14px with rounded ends and moving stripes. `.progress--busy`: the end is not known, a striped band runs along. `.progress--running`: a count that is still going (such as 4 of 5). It starts with a visible piece and `creepProgress(bar, done, total, eachMs)` eases onto each count and creeps towards the next. Taken off when it ends; still with less motion asked for |
| Waiting mark and busy button | `.wait`, `.wait__mark`, `.btn[aria-busy="true"]`; `SharedComponents.wait(words, { status, id })` returns the line | Waiting standard, option A, the ring: a short wait shows the ring with words, never a plain "Loading…". A busy button draws the ring before its doing word ("Testing"), keeps its size and has `aria-disabled`. After 0.3 seconds the place the answer goes shows its waiting state; the end replaces it with the result, and focus moves to an error. With less motion the ring fades instead of turning |
| Rows | `.rows`, `.row`, `.row--no-lead`, `.row--opens`, `.row__title`, `.row__meta`, `.row__side` | `.row--opens`: the whole row opens a slide-out |
| Rows with columns (DASH-793, TheMightyTRexUK, 15 December 2026) | `.rows--grid`, `.rows__head`, `.row--grid`, cells `.row__lead`, `.row__name`, `.row__bar`, `.row__done`, `.row__size`, `.row__speed`, `.row__time`, `.row__state`, `.row__facts` | A list of things that each have a name and a progress bar (the download queue). One grid with every row a subgrid, so bars start and end in the same place. Role table, row, columnheader and cell so a screen reader reads the column names. Lead, done, size, speed and time are optional: a column no row fills takes no width (`:has`). Under 720px wide the heads go and each row stacks (name and state, bar and percentage, facts in one line). Built on `.rows`, `.row`, `.progress` and `.chip`; replaces the `.row .progress { grid-column: 1 / -1 }` rule that put the bar under the row. A bar on its own, or a value against a limit, stays `.meter` with `.progress` |
| Group heading | `.group-heading` | Sentence case, no capitals |
| Table | `.table-wrap[data-stack]`, `.table`, `th[aria-sort]`, `th.numeric`, `.table--middle` | Real tables only; stack into cards on phones. A row's heading (`th scope="row"`) has the same style as its cells, in bold. `.table--middle` puts every cell on the row's middle line. Use it for a summary with a button on each row, such as a wizard's Check step with Change (7 November 2026). A table that scrolls sideways and takes focus (`tabindex="0"`) shows the focus ring. A sort heading (DASH-700) is `th[aria-sort] > button` with one icon. It is a 36px target that does not grow the heading row, with the words on the cells' edge and a hover fill. A dim arrow always shows (full strength when sorted), so nothing moves. Put `class="numeric"` on a number column's heading (the words keep the right edge, the arrow goes on their left), and `aria-sort="none"` on a sortable heading that is not sorted |
| Tables that line up | `.table.table--fixed` with the same `<colgroup>` in each; `col.col-id`, `.col-date`, `.col-state`, `.col-number`, `.col-quarter`, `.col-third`, and no class on the column that takes the rest | Several tables one after another, such as tasks by category or a menu by section, keep their columns in line (4 November 2026) |
| Notice and callout | `.notice[data-tone]` (`success`, `warning`, `danger`, `muted`; none is info), `.notice__title`, `.notice__body` | Icon and words; `role="status"` or `role="alert"`. A page that draws one in script calls `SharedComponents.notice(tone, title, text, { actions, after, icon, alert, id, tabindex, heading })`: one icon for each tone (`circle-check`, `info`, `triangle-alert`, `circle-alert`), `role="status"` unless `alert: true` (an error that blocks), no `data-tone` for info, and never a copy of it in the app. As a callout in long text, the title is the lead word. The words are Before you begin (info), Limitation (warning), Warning (danger, cannot be undone), Tip (success) and Example (muted) |
| Prose | `.prose`, `.prose__lead`, `.prose__kind` | Help topics, guides and release notes shown in an app (`HELP-WRITING.md`) |
| Counts and clock times | `SharedComponents.plural(n, one, many)` ("3 disks"; `many` is `one` and an s unless given; an array `[one, many]` works too; thousands separator), `SharedComponents.clock(date)` ("14:05"), `SharedComponents.num(n)` | One way to write a count and a time of day, so an app has no copy of its own |
| Time ago | `<time datetime>` with `.visually-hidden` exact time | "Updated 10 seconds ago" on screen, the exact time for screen readers |
| Dates and times | `SharedComponents.formatWhen(when, style, { seconds })`: `time` (14:05), `day` (26 Nov), `dayTime` (Thu 26 Nov, 14:05), `date` (26 November 2026), `weekday` (Thursday 26 November), `month` (November 2026), `at` (at 14:05, yesterday at 21:04, on 26 Nov at 14:05), `ago` (under two days, then `dayTime`) | One way to write a moment (DASH-601, 25 December 2026). The year shows only when it is not this year. A page script never calls `toLocaleString` with date options |
| Check now and the checked line | `SharedComponents.checkNow({ id, className, words })` returns the button; `SharedComponents.checkedLine(when, { lower })` is "Checked at 14:05" | The button says Check now before and after the first check, in apps and plug-ins. The line uses the `at` style |
| Empty state | `.empty`, `.empty__icon` | What, why, one next step |
| Loading | `.skeleton`, `.loading-bar[data-active]`, `aria-busy` | Skeletons in the shape of the content. The loading line (TheMightyTRexUK, 12 November 2026): on the header's lower edge, shown while something takes longer than a moment, until it has loaded. Chase: a long and a short bar follow each other across; since 20 November 2026 (option E) 6px with moving stripes. With Reduce motion it does not slide; it fades in and out across its width, so it still shows that something is happening |
| Toast (option C) | `.toasts`, `.toast[data-tone="success"\|"info"\|"warning"\|"danger"]`, `.toast__text`, `.toast__title`, `.toast__detail`, `.toast__action`, `.toast__close`; `SharedComponents.toast(title, { detail, tone, action })`, `toast.error(...)`, `toast.warning(...)` | Card in the corner (full width on phones), status edge and icon, up to three stacked; a new one never pushes out an error. Success and info 5 seconds (10 with an action), warning 10, error until closed; waits under the pointer or focus. Errors read out at once |
| Saved note (option D) | `.saved-note`; `SharedComponents.savedSlot(id)` makes it, `SharedComponents.savedHere(element or id, text)` shows it (`savedNote` is the same function) | Settings pages: "Saved at 16:31" beside the button that saved, instead of a toast; goes at the next change |
| Icons in built parts | `data-sprite` on the `components.js` script tag, or `window.SharedComponentsSprite` | The toast and saved note draw icons as `<use href="#i-name">`. An app whose icons are in a separate file names it (Starboard: `/icons/sprite.svg`), or the icons and Close button are blank |
| Help | `.help`, `.help__text` | A disclosure button, not a hover tooltip. A tooltip (`data-tooltip`) only names an icon; anything that explains is help |
| Disclosure | `.disclosure` (`details`), `.disclosure__body`, `.disclosure__meta` | SMART report, More settings, Restore your settings |
| Releases | `.disclosure.release`, `.release__date`, `.release__counts`, `.release__type[data-type="added|changed|deprecated|removed|fixed|security|settings"]`, `.releases-head` | Each release in its own accordion, newest first, the installed one open, with Open all. Summary: "Version 0.9.1" as a heading, an Installed chip, the date, and a count chip for each type of change. The chip tones are added success, changed info, fixed warning, security danger, and deprecated and removed muted. Body: each type with a bar in its colour, and every change as a bold title and one sentence. Then Your settings and the way back on a sunken background, and a link to the release on GitHub. On the app's Releases page (Settings, Updates); the footer's Release notes slide-out shows the same notes |
| Steps | `.steps`, `aria-current="step"`, `[data-done]` | Onboarding and upgrade wizard |
| Command | `.command` with `.code-block` and `.copy-btn` (`.copy-btn--label` shows the word Copy) | Commands to copy (How to upgrade); wizards use the labelled button |
| Line chart | `.chart`, `.chart__svg`, `.chart__grid`, `.chart__axis`, `.chart__line--1/--2`, `.chart__legend`, `.chart__swatch` | Second series dashed; always with a table view in a disclosure |
| Load more as you scroll (UX-52) | `.load-more`, `.load-more__count`, `.load-more__status`; `SharedComponents.loadMore(box, { load, items, noun, pageSize, auto, maxAuto, said })`, then `reset()` after a new search, filter or A to Z jump | A long list ends with a count and a real Show more button. One IntersectionObserver per list loads the next page as the end comes within 600px of the screen; no scroll handlers, no timers. While loading, "Loading the next 40" shows; then a polite status says "40 more shown" and focus stays where it was. After three pages in a row it pauses ("Paused here so you can reach the end of the page") until the button is pressed. So the footer stays in reach. The button alone is used with Reduce motion, when the app's setting asks for it, or without IntersectionObserver or script. Pressing it moves focus to the first new item. `DESIGN-SYSTEM.md` section 11 says when to use it |
| Log viewer | `.log-view[data-log-view][data-file]`, `__bar`, `__search`, `__count`, `__scroll` (`role="region"`, `tabindex="0"`, named), `__lines` (`ol`), `__line[data-level="error\|warning\|info\|debug"]`, `__time`, `__level`, `__text`, `__match`, `__earlier`, `[data-wrap]`; `.filter-chip`s with `[data-log-level]` and a `[data-count]`, `[data-log-follow]`, `[data-log-wrap]`, `[data-log-download]`; `SharedComponents.logView(box, { lines, maxLines, show, fileName })` returns `add(lines)` and `clear()` | An app's or job's log (20 November 2026). Lines are strings ("12:01:03 ERROR …") or `{ time, level, text }`. Keeps the newest 10,000 and draws only the newest 1,000 that match, with Show earlier lines. New lines are added on their own (never redrawing the list). Search marks each match and says how many; the level buttons carry their counts. Following keeps the newest line in view; scrolling up pauses it and the count line says so. New lines are never read out; new errors are, politely and only while following, gathered over 1.5 seconds. Download gives every line held, as text |
| Sparkline | `svg.sparkline[data-values][data-unit][data-period][data-min][data-max]` with `.sparkline__area` and `.sparkline__line`, `.stat__trend`; `SharedComponents.sparkline(svg, values, options)` | The shape of the last hour or day under a stat's value (20 November 2026), in `--chart-1`. Hidden from screen readers; `.stat__trend` says "Last hour: 18% to 42%, lowest 18%, highest 61%". For reading values or comparing, the line chart with its table |
| Gauge | `.gauge[data-value][data-max][data-unit][data-warn][data-danger]`, `.gauge__dial`, `__svg` (`aria-hidden`), `__track`, `__fill` (`pathLength="100"`, `stroke-dasharray`), `__value`, `__label`; `SharedComponents.gauge(el, value)` | One value against a known most, in a stat tile (20 November 2026). The value is in words in the middle. The arc's colour turns warning or danger at `data-warn` and `data-danger`, and the tile then carries a status chip, so the state is never colour alone |
| Pagination | `nav.pagination` (named for what it pages), `__summary`, `__pages`, `__link` (`aria-current="page"`, `rel="prev"`, `rel="next"`), `__gap` (`aria-hidden`), `__size` (Rows per page); `SharedComponents.pagination(nav, { page, pageSize, total, noun, sizes, href, onPage, onSize, focus })` | Tables people sort, compare or come back to by place (20 November 2026). It shows "Showing 21 to 40 of 312", Previous and Next (with hidden "page"), and rows per page. It also links the first, last and either side of this page. Links are 44px. In place, it says the new place politely and moves focus to the table's heading; from the server, real links. Walls and lists people browse use load more instead |
| Uptime strip, storage bar, bar list, task list | `.uptime-strip` (`__cell[data-state=warn\|down\|empty]`), `.stacked-bar` (`__seg`, `__legend`, `__swatch`), `.bar-list` (`__row`, `__head`, `__name`, `__value`, `__track`, `__fill`), `.task-list` (`__item[data-state=running\|done\|failed]`, `__title`, `__detail`) | Small drawings for a card on an overview page (taken from the 9 December 2026 kit, decision 12). The strip, the bar and each list bar are `role="img"` with the figures in the label. A cell that is not fine is shorter and another colour. Styles only, parts `starboard-patterns`. Template: `templates/app-shell.html` |
| Data page extras | `.filter-card`, `.bulk-bar` (`__count`, a polite status), `.pager-bar`, `.row-pick` | The pieces around a table people filter, tick and act on (9 December 2026, decision 8). The list is the standard data list (the kit's `.table--even` was not taken: the list check rejects it). The calm static table stays a plain `.table` with the normal row hover (`.table--no-hover` was not taken). Styles only, part `file-browser`. Template: `templates/data-table-page.html` |
| Status page | `.status-page`, `.status-head`, `.status-summary`, `.status-when`, `.status-group` (`__head`), `.status-count`, `.status-note`, `.status-kind`, `.status-rows`, `.status-row` (`__title`, `__strip`), with `.uptime-strip` | A read-only page of checks grouped by area, each service with a word chip and a 24-hour uptime strip. The owner chose it from five options (9 December 2026). The group chip shows its worst state. The strip is `role="img"` with the hours in its label and keeps 24 cells in one row. At large text or on a phone it goes under the name at full width. No focus stops but the skip link, no motion. `tools/check_status_page.py` checks the strips. Styles only, part `status-page`. Template: `templates/status-page.html` |
| Printable card | `.answer-list` (`__row`, `dt`, `dd`), `.credit-box` (`__lines`), `.no-print`, with the sign-in code card (`.device-code__card`) | A card that reads well on paper (9 December 2026, decision 10): black on white, no shadows, never split over two pages. Controls that mean nothing on paper carry `.no-print`. Needs the sign-in code card and the 44px copy button from adoption part 1 (#67). Styles only, part `printable-card`. Template: `templates/printable-card.html` |
| Tooltip | `data-tooltip="…"` on the thing; one `.tooltip` (`aria-hidden`) for the page | The name of something that shows only an icon (20 November 2026): an icon button, or a `.status-icon` with `tabindex="0"`. On hover after 0.3 seconds and at once on keyboard focus. The pointer can move onto it; Escape closes it without closing a dialog behind it (WCAG 1.4.13). Its words are already the thing's name, so it is hidden from screen readers and never holds anything needed to act. Replaces `title`. Help that explains stays in help links |

### Containers
| Component | Classes | Notes |
|---|---|---|
| Panel | `.panel[data-tone]`, `.panel__head` | Groups content |
| Card | `.cards`, `.card[data-tone]`, `.card__top`, `.card__title`, `.card__meta`, `.card__actions` | One thing. Whole card is the target. Opens its slide-out or page; **cards in a row line up** (9 December 2026): `.cards` and `.stats` give each card its rows from the grid (subgrid, `--card-rows`, default 4, stats 5), so bands, titles, descriptions and meta start at the same height and the action (`.card__actions`, a closing `.card__meta`, `.card-foot`) sits on the same line at the foot of every card. Never line cards up with heights or margins; `node tools/check_card_align.mjs` measures it; `.dash-grid` cards keep their varied heights by design |
| Card band (DASH-428) | `.has-band` on the card, `.card-band`, `.card-band__title` (the heading), `.card-band__sub`, `.card-band__side`, `.card-band__time`, `.card-foot` | A grey band across the top: the logo (`.app-icon--compact`), the name as the heading, the status chip at the right, and `.card-foot`, a lighter grey strip at the foot of the card, with when it last updated, so the band stays on one line (16 November 2026). Starboard's plug-in cards show this (design 2, "band with status", TheMightyTRexUK, 14 November 2026). The chip starts with hidden "Status: " and the time with hidden "Updated ", so each makes sense alone. The heading keeps its own line. When the side does not fit beside it, the side moves under it rather than squeezing it onto two lines (DASH-443) |
| Media card and grid | `.media-grid[data-size]`, `.media-card`, `.media-card__title`, `.media-card__meta`, `.media-row` | Books and films; Small, Medium, Large |
| A to Z jump list | `nav.az-jump > ol > li > a.az-jump__letter`, `[aria-disabled="true"]`, `[aria-current="location"]`, `.wall-letter` headings (`#letter-a`, `#letter-num`) | Over a long wall: # then A to Z from the sort title, accents folded. Letters with nothing shown but not choosable ("Q, no books" from the noun given to `azJump(nav, letters, noun)` or `data-noun`, or "Q, none"). Sticky under the header; 44px targets. One Tab stop with Arrow keys, Home and End. Focus moves to the heading after a jump. Sits in two even rows from 48em wide (so X, Y and Z are never hidden); on narrower screens it scrolls sideways with a soft edge on the side that has more (DASH-944). A link on its own in a list item, a card title or a small line is at least 24px high (`--target-min`, WCAG 2.5.8). `SharedComponents.azLetter`, `azJump`, `azGo` and the `az-jump` event |
| Section toolbar (design D) | `.toolbar`, `.toolbar__row`, `.toolbar__search`, `.toolbar__end`, `.toolbar__count` | Same on every list |
| Save bar | `.save-bar`, `.save-bar__text` | The foot of a group that saves with Save changes (DESIGN-SYSTEM.md 9.1, rule 4). It holds Save changes, Test, Discard changes, the count and the saved note. It sticks to the bottom only while there are unsaved changes and the foot is out of view. A group of choices only has no save bar: each change saves at once |
| Timeline | `.timeline`, `.timeline__item[data-tone]`, `.timeline__title`, `.timeline__meta` | A request's history, a backup run; newest first |
| List and detail | `.list-detail`, `.list-detail__list`, `.row[aria-current]` | Following: authors on the left, the chosen one on the right; list alone on phones |
| Item header | `.item-header`, `.item-header__art` (`--round` for people), `.item-header__text`, `.item-header__byline`, `.item-header__chips` | Book, author, series and narrator pages |
| Series header (UX-43) | `.series-head`, `.series-head__text`, `__name` (`.wordmark` with no logo), `__meta`, `__desc`, `__progress`, `__actions`, `__follow` (the framed Following list in the action row), `.cover-fan` | Series and radio show pages; the name stays the h1; the fan is hidden on phones |
| Solid-colour logo, wordmark | `.logo-mask` (`--logo`, `--logo-ratio`, `data-colour="accent"`), `.wordmark` | Any transparent logo as one colour through a CSS mask; the name set large when there is none |
| Logo slide-out (UX-43) | `.logo-saved`, `.logo-saved__row`, `.logo-saved__text`, `.logo-tabs`, `.logo-pane`, `.logo-step`, `.logo-candidates`, `.logo-candidate` (`__art`, `__text`), `.cover-pick`, `.logo-crop` (`__canvas`, `__controls`, `__readout`), `.range`, `.checker`, `.logo-drop`, `.logo-preview` (`__light`, `__dark`), `.inline-form` | From a cover, Find online, Upload your own; the saved copy and Remove |
| Back link, breadcrumbs | `.back-link`, `.breadcrumbs` | "Back to My library"; folder paths |
| Shelf | `.shelf`, `.shelf__head`, `.shelf__caption`, `.shelf__end`, `.shelf__track`; in use: `.shelf-scroller`, `.shelf-track`, `.shelf-edge`, `.shelf-arrow` | Discover shelves: one row that scrolls, arrows on computers. Starboard uses the four in-use classes; the `.shelf__*` ones are for a page that wants its own head and caption. Stallboard calls its two-column layout `.shelf` too, which clashes: it should be renamed `.store-layout` (open) |
| Calendar month | `.calendar` (a `table`), `td[data-outside]`, `td[aria-current="date"]`, `.calendar__day` | List view on phones |
| Selection bar | `.selection-bar`, `.selection-bar__text`, `.row--select`, `.cover--thumb` | Bulk actions (Wanted, series reading order) |
| Wizard | `.wizard`, `.wizard__foot`, `.steps--collapse`, `.steps__short`, `.wizard-layout`, `.wizard-main`, `.wizard-progress`, `.steps--sub`, `.wizard-paths`, `.wizard-summary` | Every job done in steps (set-up, upgrade, restore, migration). Rules in `docs/WIZARD.md`; steps become "Step 3 of 7" on phones |
| Site checks (29 December 2026) | `.check-list`, `.site-list`, `.site-row`, `.site-row__actions` | Part `site-checks` (styles only) | The plain-word results of testing a site (passed, failed, not run, each with why) and a list of sites with a state chip and actions. Used by the add a site wizard and Sites to search (DASH-936) |
| Wizard variants (28 November 2026) | `.wizard[data-wizard]`, `.wizard__step`, `.wizard__q`, `.wizard__check`, `.wizard-summary--check`, `.wizard__tag`, `.wizard__optional`, `.wizard__change`, `.wizard-preview*`, `.option-card--media`, `.desktop-notice` | Parts `wizard-steps` (needs `error-summary`), `wizard-preview`, `option-media`, `desktop-notice` (styles only) | The one wizard's variants: Check your answers, Run again, preview beside the step, media card in an option card, desktop only. `docs/WIZARD.md` section 15 |
| Sentence | `.sentence`, `.sentence__text`, `.sentence__select`, `.sentence__readback` | Part `sentence` | A setting read as one sentence with selects in the gaps |
| More rows | `.more`, `.more__switch`, `[data-more]` | Part `more-rows` | Show more settings, a switch that shows the rows marked as more |
| Wizard review aids | `.wizard-aside`, `.wizard-next`, `.wizard-tree`, `.wizard-tree-toggle` | What happens next and the decision tree: for testing only, shown while the app's testing setting is active, never in the finished product |
| Help links | `.help-links`, `.help-link` (a button), opening a slide-out (`.side-panel`) titled with the link's question | "What is…" and "Which one is right for me?" at the end of the part of a page they explain. Every piece of in-page help works this way: never a fold-out (`details`), never a dialog. Help that is an article in the help centre is shown in the slide-out too, with "Read it in the help centre" in its foot. **Two help icons, both square** (TheMightyTRexUK, 7 November 2026): `help` (a question mark in a square) for help that opens in the page, in a slide-out; `help-new-tab` (the square opening at the top right, with the new-tab arrow) for help that opens in a new tab. Examples are the header's Help and "Read it in the help centre". Never `circle-help` for help. A link that opens a new tab also says "(opens in a new tab)" for screen readers |
| Address | `.address` with `.copy-btn` (`data-copied="Address copied"`) | A server address as a link that opens in a new tab, with a copy button |
| Signing in to a service (DASH-452) | `.signin-card`, `.signin-steps`, `.signin-example`, `.signin-way`, `.qr-card` (`__code`, `__text`), `.device-code` (`__value`), `.signin-wait` (`__words`, with `.progress--busy`), `.test-checks` (`li[data-state="done|failed|waiting"]`, `__state`), `.tested[data-tone]` | A wizard step that signs in on a service's own page, on the phone or in this browser. On the phone: a QR code dark on white, and the page and code written out with Copy. It waits by itself in a polite live region. In this browser: the link, then the address it ends on pasted back. A test's checks; Test connection's result beside a place. Rules: `WIZARD.md` section 9. `.device-code` is a bordered sunken panel with the code (`__chars`, in the mono face) at the start and its Copy button (`__actions`) at the end; `.device-code__card` is the roomy card round it, and also what a printed sign-in card uses (DASH-700) |
| Restart where it is needed (Starboard, DASH-470) | `.notice[data-tone="warning"]` holding a `.btn--primary` "Restart <app>", a `.small` line that says what restarting does (`aria-describedby`), `.progress--busy` and a `.small[role="status"]` | Shown only while the app says Restart needed, in the place that says so, never as a standing button. It asks first (a careful confirm, starting on Cancel), then follows the app until it answers again. The polite status says so in words ("Jellyfin is restarting", "Still waiting: 40 seconds so far", "Jellyfin restarted and answers again"). The button keeps focus while it works (`aria-disabled`, as Show more) and focus moves to the result. A failure is an inline error beside the button, which works again. The notice becomes a success notice, "<app> restarted". It asks one small request every few seconds, only after the button is pressed, for at most 3 minutes |
| Settings rows | `.settings-section`, `.settings-section__head`, `.settings-rows`, `.setting`, `.setting--opens`, `.setting__text`, `.setting__label`, `.setting__hint`, `.setting__control`, `.settings-section__head--action` | Things with several fields open a slide-out |
| Panel header | `.panel-header`, `.panel-header__title`, `.panel-header__brand`, `.panel-header__actions` (Previous, Next) | The same bar on slide-outs, dialogs and the phone menu; on slide-outs and the phone menu it wears the page background (`--color-slide-header`) |
| Action list (Starboard, 19 November 2026) | `.action-list`, `.action-list__item`, `.action-list__hint`, `.file-kind` | Everything that can be done with one thing, in its slide-out, such as a download that needs attention. Each action is a button (with its icon) and one line under it that says what happens, tied to the button with `aria-describedby`. The actions that fix it first, under a heading such as Fix it. The ones that take it away or delete files in a second list under their own heading, the deleting ones `.btn--danger`, each asking first and naming what is deleted and how much space it frees. Only the actions that fit are shown; one primary. A result is said in the live region, and focus stays on the button, or goes back to the item's name when the slide-out closes. A file list is `.rows` with a `.tag.file-kind` (Media, Sample, Archive, Program, Other) and the size |
| Slide-out | `.side-panel-layer`, `.side-panel-backdrop`, `.side-panel`, `.side-panel--wide`, `.side-panel__body`, `.side-panel__foot`, `.side-panel__lead` | From the right; 420px, 640px wide, full width on phones; header in the page background, body and foot on the raised surface. While one is open, `components.js` makes every other child of `body` inert (toasts and live regions stay live), adds `body.is-layer-open` (the page does not scroll), focuses `[data-autofocus]` first, then Close, then the first control, then the panel itself, and gives the panel back its place on close (DASH-700) |
| Dialog | `.dialog` (`<dialog>`), `.dialog__body`, `.dialog__foot`, `.dialog--scroll`, `data-close-outside` | Decisions and short tasks only. `.dialog--scroll`: only the body scrolls, the header and foot stay in view. `data-close-outside`: a press outside closes it (help only, never a dialog with fields) |
| Tabs | `.tabs` (`data-activation="manual"`), `.tabs__list` (`role="tablist"`, named), `.tabs__tab` (`role="tab"`, `aria-selected`, `aria-controls`, a `.count` allowed), `.tabs__panel` (`role="tabpanel"`, `aria-labelledby`, `tabindex="0"`); `SharedComponents.setupTabs(root)`; `tabs-change` event | Real tabs for the parts of one item's page, as `DESIGN-SYSTEM.md` section 5 asks (20 November 2026). One Tab stop; Left and Right move round, Home and End go to the ends. A tab is chosen as focus reaches it, or by Enter or Space with the manual setting. A link to a panel's id opens it. Without script every panel shows. Moving between pages is the level 2 menu, never tabs. `.logo-tabs` can move to these |

## JavaScript: SharedComponents (26 November 2026)

`components.js` puts `window.SharedComponents` on the page. An app that wires its own behaviour loads the file with `data-manual` and calls what it needs. Functions that the component rows already name (`toast`, `pageBanner`, `showErrors`, `combobox` and the rest) are not repeated here.

| Function | What it does |
|---|---|
| `setup(root)` | Wires every component under `root` (the page by default). Runs by itself unless the file has `data-manual` |
| `applyTheme(value)` | Sets the theme on `<html>`: `light`, `dark`, `soft-dark` (sets `data-theme="dark"` and `data-dark="soft"`) or `system` to follow the device |
| `motionStill()` | True when the person asked for less movement (Reduce motion On, or Match device and the device asks). Every movement asks this, never the media query alone |
| `setupHeaderFit(root)`, `fitHeader(header)` | Fold the header's search, compact its actions, then crowd its menu. Go one step at a time, as the window, text size or a name changes. One resize observer, no timers |
| `setupSearchIcons(root)` | Adds the Search button inside every `input[type="search"]`, now and for any added later |
| `setupSortables(root)` | Wires `.sortable` lists: Move up and Move down buttons (`data-move`) and focus that stays on the button that moved |
| `setupTooltips()` | Shows `data-tooltip` text on hover and focus; Escape closes it, and it never covers what has focus |
| `setupSideTrees(root)`, `setupSolvers(root)`, `setupSearch(root)` | The help centre side tree, the problem solver and the search box |
| `creepProgress(bar, done, total, eachMs)` | Eases a progress bar onto the count and creeps towards the next one, never past 90%; only steps with less motion |
| `openLayer(idOrElement, opener, onClose, canClose)` | Opens a slide-out or dialog and returns its close function. `canClose()` is asked when Escape, Close or the backdrop shut it: return false to keep it open (for example to ask first). Closing by code with `close(false)` never asks |
| `savedNote`, `copyText`, `say(text, urgent)` | The saved note, copy to the clipboard, and a message in the shared polite region (the alert region when urgent). Never put a secret in it |
| `azLetter`, `azJump`, `azGo`, `loadMore` | The A to Z list and load more |
| `addSetup(run, first)` | A part adds its own set-up here; `setup()` runs it with the rest |
| `kit` | What a part may use: `focusable` (the selector for focusable elements), `announcer(id, role)` (a hidden live region), `toast`, `copyText`, `sprite(name)`, `escapeHtml(text)` (words made safe to put in HTML), `num(n)` (a number in British format), `fold(text)` (lower case without accents, to match search), `andList(list)` ("a, b and c"), `say`, `ownStatus(box)` (a part's own polite region, inside it, so a modal dialog still announces it) |

## Data lists (28 November 2026)

Owner, 28 November 2026: the update tables and the catalogue were messy and needed "a general layout that's even and not messy". Then: "The tables hover background on the plugins are not the same colour as others ... make it standard as possible". Before this, each list was its own CSS (the update list, the plug-in rows, the catalogue rows, the backups, keys and people lists). There were three different hovers: tables used the grey `--color-hover`, rows that open something used the accent tint, and plain rows had none.

**One layout.** A list that is a table is `.table-wrap[data-stack] > .table.table--fixed.table--list` with a caption. It has a `<colgroup>` from the set in Columns, and the first cell is a row heading (`th scope="row"`). The part is `data-list`.

| Variant | Use it for | Markup |
|---|---|---|
| Plain table | A few columns of facts | `.table--list`, plain cells |
| List with actions | A row you act on (Settings, Turn off, Install) | the last cell `td.list-actions > .list-actions__row` with `.btn` |
| Status and version | Plug-ins, apps, updates | `.list-status` (chips, one under another), `.list-version` with `.list-version__new` |
| Description | The catalogue | `.list-name__sub--wrap`, a `col-add` column (what it adds), one table for each group with the same colgroup |
| Summary (key and value) | The Check step, a plug-in's facts | add `.table--summary`: no header, no hover, the row heading is the key |
| Selectable rows | Choose updates | a checkbox in `.list-name`, wrapped in `<label class="list-name__pick">` (the tick stays 24px, its target is 44px; DASH-700), `tr[aria-selected="true"]`, and a selection bar |
| Expandable rows | Details on demand | `button[data-list-expand][aria-expanded][aria-controls]` and `tr.list-detail[hidden]`; focus stays on the button and the change is said |
| Empty and loading | No rows yet, or still reading | `tr.list-empty` with `.empty`; `tbody[aria-busy="true"]` with `.skeleton` cells (still with reduced motion) |

**Columns** come from one set; the name column (`col-name`) has no class and takes the rest. The others are `col-tick` 3rem, `col-state` 12rem, `col-version` 6rem, `col-date` 11rem, `col-number` 7rem, `col-image` 22% and `col-add` 28%. Action columns are `col-action` 9rem (one button), `col-actions` 13rem and `col-actions--wide` 19rem, and labels `col-label` 14rem. Several tables one after another use the same colgroup, so the columns line up down the page.

**Rows.** At least `--list-row-min` (3.5rem), cells padded `--space-3`, every cell on the middle line, a rule between rows and no zebra stripes. The name cell is the picture, the name (a link when it opens a page) and one line under it. That line is cut to one line with an ellipsis, with its whole text in `title`.

Text a person needs to decide by (a warning, what a plug-in may do) wraps instead (`.list-name__sub--wrap`) or goes in the status cell. Status chips never wrap. A version is left-aligned in equal-width numbers with the newer one under it. Actions sit at the right in one row; every `.btn` is `.btn--compact` (`--control-h-compact`, 32px), and 44px (`--control-h`) when the list stacks.

**Stacking.** When the list's own box is narrower than 50rem (a phone, or a wide screen at large text), each row becomes a card. The card shows the heading, then each cell with its `data-label`, then the actions at the left. It never scrolls sideways at 320px or at 175% text.

**One hover, chosen, focus, rule and header colour for every table and list row.** The tokens (tokens.css) are `--list-hover-bg` (`--color-hover`), `--list-selected-bg` (`--color-control-active`), `--list-rule` (`--color-divider`) and `--list-head-bg` (`--color-surface-sunken`). With them are `--list-row-min` and `--list-edge` (`--color-hover-edge`), shown on a chosen row that is hovered. The classes `.table`, `.row--opens` and `.row[aria-current]`, the folder list and the menu hover all use them.

A plug-in row, a download row and a log row are the same grey on hover in Light, Dark, High contrast and High contrast dark. In forced colours they get a 1px Highlight outline, 2px when chosen. A row that does nothing when pressed has no hover only if it is not in a table.

A page never sets its own. The check `python3 tools/check_lists.py` fails on a row rule that writes a colour out, or a state colour that is not a `--list-*` token. It also fails on a table class outside `table`, `table--fixed`, `table--middle`, `table--list`, `table--summary`, `table-wrap` and `table-wrap--scroll`. Any exception is named, with its reason, in `tools/lists-allowed.txt`, and the pre-commit hook runs the check.

**Filter, not a second list.** "Needs an update" is a filter (`.filter-chips`, `aria-pressed`) on the one list, with the count in each label and the new count said politely. **Last checked** is said once at the head of the page, because Starboard reads the catalogues together.

**Checks.** The command `AXE=axe.min.js node tools/check_data_list.mjs` runs the demo through axe (WCAG 2.2 AA, so contrast) in five themes. It checks for no sideways scroll at 1440, 1024, 375, 320 and 175% text, and the phone card layout with 44px buttons. It also checks the Tab order, the expand button, reading order, one button height, the row height, the hover colour and reduced motion.

## Parts (22 November 2026)

Some components are large and few pages use them. They are marked as parts in the two source files. An app that counts
every byte can then load them only where they are used (Starboard, lightweight first, DASH-507). The source files
still hold every component: the gallery, the boards and the help centre load them whole, and so can any app.

| Part | Compressed size | Needs |
|---|---|---|
| `log-view` | 4.6 KB | |
| `tabs` | 2.1 KB | |
| `combobox` | 3.7 KB | |
| `charts` (sparkline and gauge) | 2.6 KB | |
| `pagination` | 2.5 KB | |
| `error-summary` (also `setFieldError` and `clearErrors`) | 2.3 KB | |
| `secret-field` (with the kept state) | 2.9 KB | `error-summary` |
| `schedule` (with the time window) | 3.6 KB | |
| `tag-input` | 2.4 KB | |
| `popover` | 2.2 KB | |
| `alerts` | 2.0 KB | `popover` |
| `command-palette` | 2.4 KB | `combobox` |
| `extras` (styles only: split button, applied filters, timeline, shelf, the old help text) | 1.0 KB | |
| `media-extras` (styles only: show art, item header) | 0.6 KB | |
| `logo-picker` (styles only: choose, crop and save a logo) | 1.3 KB | |
| `wizard-review` (styles only: what happens next, the decision tree, the summary) | 1.3 KB | |
| `wizard-steps` (the shared wizard in script) | 4.9 KB | `error-summary` |
| `wizard-preview` | 2.6 KB | |
| `option-media` | 2.1 KB | |
| `sentence` | 1.4 KB | |
| `more-rows` | 1.4 KB | |
| `data-list` (styles and the expand button) | 2.9 KB | |
| `desktop-notice` (styles only) | 0.4 KB | |
| `media-types` (styles only: media type tag, type group, type cards) | 1.0 KB | |
| `picture-viewer` (a set of pictures that open larger in one dialog) | 3.6 KB | |
| `audio-trimmer` | 2.3 KB | |
| `schedule-grid` | 2.7 KB | |
| `break-board` | 2.4 KB | |
| `colour-picker` (styles only) | 0.5 KB | |
| `broadcast-studio` (preview stage, colour contrast, workspace side tree, media intake) | 5.0 KB | `colour-picker` for the colour field, `settings-patterns` |
| `settings-patterns` (origin badge, inheritance row with Reset and undo, level that hides, sticky preview, workspace) | 4.3 KB | |
| `settings-fields` (key and value list, test connection field, dependent field group) | 5.4 KB | `error-summary` |
| `task-runner` (a long job in a dialog: Starboard's taskJob, moved into the library) | 4.3 KB | the `.task-list` styles in `starboard-patterns` |
| `people-grid` (people and permission grid) | 2.8 KB | |
| `settings-form` (the settings renderer and the Restart notice) | 9.0 KB | `error-summary`, `secret-field`, `schedule`, `settings-fields`, `people-grid` |
| `page-topics` (styles only: tabs cut from a page's sections) | 1.0 KB | |
| `places` (styles only: places and service logos) | 0.8 KB | |
| `dashboard` (styles only: the dashboard grid and cards) | 1.1 KB | |
| `folds` (styles only: folding sections) | 0.6 KB | |
| `file-browser` (styles only) | 0.5 KB | |
| `slide-out-wizard` (styles only: a wizard in a slide-out) | 0.5 KB | |
| `status-page` (styles only: services grouped by area with a 24-hour strip) | 1.1 KB | |
| `printable-card` (styles only) | 0.7 KB | |
| `starboard-patterns` (styles only) | 1.2 KB | |
| `media-library` (styles only: the poster cards and Discover rows) | 5.2 KB | |

The core is everything else, 64.9 KB compressed where the whole is 114.2 KB (9 December 2026). The page banner and the tooltip stay in
the core, as any page can need them.

**For an app.** Make a `js/parts` folder in the app's web folder, then run `tools/sync.py`. It writes the core as
`css/components.css` and `js/components.js`, and each part as `css/parts/<name>.css` and `js/parts/<name>.js`. Without
that folder the app gets the whole files, as before.

An app that loads only some parts can list them in
`parts-used.json` in its web folder (`{"use": ["tabs", "log-view"]}`). The sync then writes only those. So a part the app
does not load is not copied back after the app removes it (Starboard, 27 November 2026).

On a page that uses a part, load its styles after `components.css`. Load its script after `components.js` and the
parts it needs, and before the page's own scripts. `SharedComponents.setup()` then sets the part up with everything
else. Its functions are on `SharedComponents` as before (`logView`, `showErrors`, `gauge` and so on).

**Parts no page loads.** `extras`, `media-extras`, `logo-picker` and `wizard-review` are styles-only parts. No page of Starboard, its plug-ins, Stallboard or Snaglist uses their components (found by searching each class, 26 November 2026). The gallery and the help centre still load them, and an app that wants one later loads `css/parts/<name>.css`. A part may be marked more than once: the pieces are put together in order.

**Marking a part.** In `components.css`, inside `@layer shared`, put `/* part: name */` before the part's rules and
`/* /part */` after them. The part's own Windows Contrast and less motion rules go inside. In `components.js`, put
`/* part: name; exports: a, b; setup: setupName; needs: other */` before and `/* /part */` after.

The `exports` are the functions put on `SharedComponents`. The function `SharedComponents.setup()` runs `setup`; add ` first`
when it must run before the core's own set-up. The `needs` list names parts whose exports this part uses. A part may use only its own names, the
helpers in `SharedComponents.kit` and what it needs.

A line outside a part that ends `// part` is left out of the core. `python3 tools/parts.py` checks all of this and
lists the sizes. Run it after any change to a part. A component belongs in the core when any page may need it without
warning. It belongs in a part when it is large and a page knows it will use it.

## Broadcast and studio (9 December 2026, DASH-699)

Eight parts for a desktop studio such as the TV channel plug-in, from the TV channel replacement. The schedule grid, break board, audio trimmer and colour picker are the kit's parts, with the keyboard and voice rules in the table added. The rest are new, and all keep the 44px control height, the 3px focus ring, the five themes and 175% text. Put `.desktop-notice` on a page made for a computer screen.

| Component | Classes | Rules |
|---|---|---|
| Preview stage | `.preview-stage`, `__frame`, `__corners`, `__corner`, `__moments` (`.filter-chip`), `__bar`, `__status` | A 16:9 frame with four 44px logo corner buttons (`aria-pressed`, named "Place logo top left"), a moment group, Pause motion and Replay preview, and a polite status line. The frame is dark in every theme and its focus ring is double. With less motion asked for, or paused, the caption rests; Replay preview runs one pass. |
| Inheritance row | Moved to the Settings patterns section (part `settings-patterns`) | One part for every page with levels, not only the TV studio. |
| Colour field | `.colour-fields`, `.colour-field`, `__controls`, `__hex`, `__fix` | A native colour input, a hex box, the contrast in words on a status chip, and an adjust button that shows only when it fails. 4.5:1 for text, 3:1 for large text and icons. |
| Schedule grid | `.schedule-grid-wrap`, `.schedule-grid`, `.schedule-cell`, `.schedule-slot`, `.schedule-tray` | Arrow keys move between cells. A programme is picked up (`aria-pressed`) from the tray or the grid. While one is held, each empty cell is named "Place X on Monday at 19:30"; Escape cancels and returns focus. Every step is in a live status line. |
| Break board | `[data-break-board]`, `.break-item`, `.break-timeline`, `.break-timeline__segment`, `.break-timeline__num`, `.break-timeline__legend` | Move earlier, Move later and Remove, each named for its item. Live status. Focus to the next item after a removal. A picture-only proportional bar with a numbered legend in words. Each piece carries its number and a different edge for each kind, so colour is never the only cue. |
| Workspace side tree | `.side-tree--workspace`, `__branch-btn`, `__children`, `__leaf` | Branch buttons with `aria-expanded` and `aria-controls`; the current leaf has `aria-current="page"`; never `role="menu"`. |
| Media intake | `.media-intake`, `__scope`, `__dropzone`, `__mount`, `__status` | Dropping is never the only way: a 44px Choose files button, a folder mount form, labels on every field, and a live status line. |
| Audio trimmer | `[data-audio-trimmer]`, `.waveform`, `.trim-times`, `.range-input` | The "Trim from" and "Trim to" text boxes work alone (enter 0:05). The sliders and the picture follow. A time outside the track is refused in words. |

## Settings patterns (9 December 2026, DASH-701)

One pattern, one part: no page makes its own version. A settings page with levels (a default, a group default, a per-item override) uses these, built on the existing parts and the toast. Part `settings-patterns` (4.3 KB compressed); the TV studio's inheritance row moved into it, so the TV page loads it too. Gallery: [Settings patterns](../components/settings-patterns.html).

| Component | Classes | Rules |
|---|---|---|
| Origin badge | `.chip[data-origin="default\|group\|override"]` | Says where a value comes from, in words. The page names the levels ("Pack default", "Network default", "Channel override"; or "Default", "Group default", "Override"; or "Server default", "App default", "Set for this person"). Shape repeats the level: dot, ring, square. Never colour alone. |
| Inheritance row, Reset and undo | `.inherit-row`, `.inherit-controls`, `.inherit-reset`, `.inherit-undo`, `.inherit-status` | One Reset for every field that inherits. It shows only on an override. Its accessible name holds the field name ("Reset programme title"); the script adds it if the markup leaves it out. After it, focus returns to the field and a status line says what happened. Works for text boxes, selects and checkboxes. Editing a field turns it into an override when the row has `data-override-label`. |
| Undo notice | The existing `toast` with an Undo action; or `data-undo="status"` for a status line with an Undo button | Offered after every Reset. Toasts are not changed. Undo restores the value and the badge and returns focus to the field. `data-undo="off"` turns it off. |
| Level that hides until needed | `[data-level-count]`, `.settings-level` with `data-level-min`, `data-label-one` and `data-label-many`, `data-level-source` | Show a level only when more than one member exists. With one, hide its heading and let the badge say "Default"; with two, show it and the badge says "Network default". The server renders the right state; the script follows a person's change and a status line says what appeared or went. |
| Settings with a live preview | `.settings-layout`, `__form`, `__aside`, `.settings-preview`, `__title`, `__body`, `__status`, `.settings-scroll` | The form first, the preview after it in the page (reading order). Two columns and sticky from 52rem stacked and not sticky under 52rem. `data-preview-text` and `data-preview-set` bind controls. A polite status line says "Preview updated: Message title is now ...". The preview shows sample content only. |
| Settings workspace | `.settings-workspace`, `__menu`, `__main`, `__panel`, with `.side-tree--workspace` | Task-named sections ("Where alerts go") in the workspace side tree; use it from more than five sections or two levels, otherwise page topics. Leaves are links (real pages) or, with `data-section`, switch a section on the page and move focus to it. A narrow page folds the tree into a Sections button. |

Where it applies: Alerts, Downloads, Apps and the Settings home in Starboard (the Settings pattern ideas note of 9 December 2026). It does not apply to a single value, one connection, one-off switches or danger actions.

### Settings form (19 December 2026)

Part `settings-form` draws a settings schema as a page section. It was built on 19 December 2026 (DASH-855) and is 9.0 KB compressed. It needs `error-summary`, `secret-field`, `schedule`, `settings-fields` and `people-grid`, and draws More settings itself.

`settingsForm({ schema, values, save, test, gate, restart, browse, heading, showTitle })` returns the section; put it in the page, then it is ready. The `save(changes, { group })` call answers `{ ok, errors: [{ key, message }], message, restart_needed }`. The `test({ key, group, values })` call answers `{ ok, message, key }`. The `gate(kind, { group, keys })` call answers true to go on (the app asks for its password; every secret asks).

`restart()` restarts the app from the Restart notice (`restartNotice({ app, run })`, exported too). The `browse(key)` call answers a folder path. A `pairs` field takes `columns` and `noun`; a `people` field takes `rights` and `people`. For now, `schedule`, `order` and `custom` are a slot (`[data-custom=key]`) the app fills with its own part.

Not drawn yet: `levels`, `scope`, `inherits`, `preview`, `confirm`, `unavailable` and `elsewhere` (section 9.2, new fields), and the leave-with-unsaved-changes dialog. It is the only way to draw a group of plain fields. App pages keep their own parts, such as charts and accounts, and use it for their settings. The rules are DESIGN-SYSTEM.md section 9.1; the patterns page is [Settings](../patterns/settings.html), and section 9.2 maps each schema field.

| Kind | Control | Saves | Focus after a save |
|---|---|---|---|
| `switch` | `.switch` with `role="switch"` in a settings row; a check box in a Save group | At once (in a Save group, with Save) | Stays on the control |
| `choice` | Radios up to 5 (with hints, in a fieldset), select up to 15, combobox from 16 | At once | Stays |
| `choices` | Check boxes in a fieldset with a legend | At once | Stays |
| `folder` | Location (`.location`), folder picker slide-out | At once | Back to Browse |
| `schedule`, `time`, `window` | Schedule picker, time input, time window | At once | Stays |
| `order` | Sortable list | At once | Stays on the moved item |
| `text`, `number`, `address` | `.input`; a unit with `.input-unit` | With the group's Save changes | Stays on Save; the saved note says it |
| `list`, `pairs` | Tag input; key and value list | With Save changes | Stays on Save |
| `people` | User and permission matrix | With Save changes | Stays on Save |
| `secret` | Secret field: Saved, Replace, Save and Keep | Its own Save, behind the gate | Back to Replace |
| `custom` | The plug-in's custom page | Its own | Its own |

| Piece | Classes | Rules |
|---|---|---|
| Group | `section.settings-section` with `data-save="now\|group"` | The renderer sets `data-save` from the kinds: `group` when any field is entered text. Never both in one group. |
| Save bar in a group | `.save-bar` as the group's last child | Save changes, Test, Discard changes, the count and the saved note. Sticky only while there are unsaved changes and the group's foot is out of view. |
| Leave with unsaved changes | The library's dialog | "Save your changes to Address?" with Save changes, Discard changes and Cancel. |
| Origin and Reset | `.inherit-row` (part `settings-patterns`) | Reset's description says what it gives back (`data-default-value` with the level's words). |
| Needs restart | `.setting__cost` line, then the Restart notice | The hint line before the change; the notice in the group after it. |
| Test | `.btn` in the save bar, `.tested[data-tone]` under it | Tests what is on screen; never saves; result cleared by a change. |
| Unavailable | `aria-disabled="true"` on the control, the reason in the hint | With a link to where it is fixed. |
| Set elsewhere | `.facts` row with a link | No control; "Change it in Jellyfin". |

## Settings fields, task runner and people grid (19 December 2026, DASH-855)

Parts made for settings pages and for the settings form, from the full-control plan (issue 90). Parts `settings-fields` (5.4 KB compressed, needs `error-summary`), `task-runner` and `people-grid`. Gallery: [Settings fields](../components/settings-fields.html).

| Component | Classes | Rules |
|---|---|---|
| Key and value list | `.pairs[data-pairs][data-noun]`, `[data-ordered]`, `__table`, `__row`, `__key`, `__value`, `__actions`, `__empty`, `__foot`, `[data-pairs-add]`; `pairsValue(box)`, `pairsErrors(box)`, `pairs-change` | A table with a caption and column headings. Each box is named by its column and row; Remove, Move up and Move down are named by the row's key. Add moves focus to the new row's first box; Remove to the next row's first box, or to Add after the last. A move keeps focus on its button. Each change is said politely. `pairsErrors` gives a row with a value and no key, and a key used twice, for `showErrors`. A box under 34rem shows each row as a card |
| Test connection field | `.test-field[data-test-field][data-name]`, `__row`, `[data-test-run]`, `.tested`; `test-run` event with `{ value, done(ok, message) }` | Test is busy (`aria-busy`) and says "Testing"; focus stays on Test. The result is a polite status with an icon and words. A failure marks the field with its error and links to it. No answer in 30 seconds (`data-timeout`) is a failure |
| Task runner | `taskRunner({ title, url or poll, intro, failedWord, returnTo, onResult, eachMs })` gives `{ open(), follow(), pageLine, dialog, running() }`; `.task-runner`, `__now`, `__result`, `__details`, `__log`, `__line`, with `.task-list` | Part `task-runner`, Starboard's `taskJob` moved into the library. A job is `{ tasks: [{ id, label, state, detail }], now, finished, ok, error, notes, log }`. A state is waiting, running (or working), done, failed or skipped. The dialog opens with focus on its heading. The bar follows the waiting standard. Each step's change is said once. At the end focus moves to the result and a stop opens Show the details. Close does not stop the work: focus goes back to the opener (or `returnTo`) and `pageLine` says it is still running, with Show progress. It asks every 2 seconds while open, every 15 seconds while closed, never after it ends |
| People and permission grid | `peopleGrid({ caption, rights, people, value, id })` builds `.people-grid[data-people-grid]`, `__table`, `__tick`, `__right`, `__name`; `peopleValue(box)`, `people-change` | Part `people-grid`. A real table: each box named "Can download: Sam". The box in a column heading ticks the column, and the box in a row heading the row. Each is mixed when some are ticked, and said politely. 24px boxes with a 44px target. One Save. A box under 40rem shows each person as a card |
| Dependent field group | `.dependent[data-depends-on="id"]`, `data-depends-value` or `data-depends-not` | Shown under its controlling field when it applies; the field gets `aria-controls`. The change is said ("2 more settings shown"); hidden fields keep their values, and the server still checks every field. Never the only way to a setting that matters |

## Text contrast: 7:1 (19 December 2026, issue 86)

Text meets the preferred 7:1, not only WCAG 2.2 AA's 4.5:1, in every theme and with every accent. That holds on cards, the page,
glass, hover fills, the page wash, the chosen-item tint, status tints and count badges. Borders of controls, hover
edges and the focus ring keep 3:1. `tools/contrast.py` and `tools/check_accents.py` fail any text pair under 7:1.

- Light: secondary text, links, count badges and status words are darker. Dark and Soft dark: they are lighter, so
  the accents in dark themes are paler than before.
- An accent's soft tint (the chosen item) mixes in more of the page until the accent and both text colours on it
  keep 7:1. This is `soft_tint` in `tools/palettes.py`. High contrast accents keep 7:1 on the hover fill too.
- No pair is kept at AA. If one ever has to be, it is written here with the reason.

## Page topics: tabs, not a jump list (owner decision, 28 November 2026)

A page that holds more than one topic uses **page topics** (`.topic-tabs`, the tabs Settings uses). An "On this page" list of jump links is not used for separate topics. The owner's words, on Backup/Logs: "The on this page should be separate tabs as standard". This applies to every library app (Starboard, Stallboard, Snaglist and the plug-ins' own pages), but the Reelix fork's interface is not restyled.

**Tabs or a jump list**

| The page is | Use |
|---|---|
| Several topics that people do one at a time or come back to separately (backups and logs, performance and pictures, lists and Discover rows) | Page topics: one tab for each topic |
| One long document about one subject, read from the top and searched with the browser's find. Examples are a help article, release notes or a guide in this library | A contents list is allowed. Call it "On this page" and keep it beside or before the article, never in front of a page of settings or controls |
| One topic with several cards | Neither. Use a section group (`section.settings-section--group`) or folding sections |
| Two or three parts of one thing in one panel | `.tabs`, not page topics |

Only a help article, release notes and the library's own guides are single-topic documents. A page of settings, tools or lists is never one, however long it is. When a page is in doubt, make it tabs.

**The rules**

1. **Labels** are plain nouns or short noun phrases in sentence case ("Where backups go", "Logs"). No verbs, no counts, no icon alone, no "and more". The label is the section's own heading, word for word, so the tab and the heading never disagree.
2. **Order** follows the order people do things: set up before run, run before review, review before remove. A rare or risky topic comes last. An action that needs a confirmation (such as deleting logs) is a button inside the topic it belongs to, never a tab.
3. **Address:** every tab has a stable address, the page's address, `#` and the section's id (`/settings-general-backup.html#bk-sb-h`). Choosing a tab sets it without adding a history step, so a copied link, a reload and a help link open the same tab. A link to anything inside a section opens that section's tab. When a page replaces an old in-page anchor, it keeps the old anchor working and opens the right tab.
4. **Default.** The first tab opens when the address names none. The last tab used is not remembered, in storage or otherwise, unless the page says so and says why.
5. **Keyboard:** the tablist is one Tab stop (the selected tab). Left and Right move between tabs and wrap, Home and End go to the first and last, and focus follows the arrow. Tab from the tablist goes into the panel, to its first control. The focus ring is visible on every tab.
6. **Roles:** `nav.topic-tabs` holds `role="tablist"` with an accessible name. Each tab is `role="tab"` with `aria-selected`, and `aria-controls` names the panel's id. Each panel is `role="tabpanel"`, with `aria-labelledby` naming the tab's id. A hidden panel is hidden from everyone (`.topic-off`, so also from the reading order), and its jobs and polling wait until it opens.
7. **Reading order.** Page heading, its summary, the tablist, then the open panel. Nothing sits between the tabs and their panel.
8. **Target size.** Each tab is at least 24px by 24px with space around it (the library's tabs are the full control height).
9. **Phones.** The tabs wrap onto a second line and never scroll sideways or run past the page edge, at 320px wide and 175% text.
10. **Find.** The browser's find-in-page only reaches the open tab. A page's own search lists each match with its tab's name and opens that tab. A page that must be searched as one whole is a document, not tabs.
11. **Phone and desktop.** Page topics are for shared pages, so they work on both a phone and a desktop.

**The check.** `tools/check_on_this_page.py` fails a page that has an "On this page" list or navigation. The exceptions are the files `tools/on-this-page-allowed.txt` names, each with its reason (help articles, release notes, this library's guides and reference pages, the plug-in store listing). Starboard has the same check in its tests. The demo is Page topics in the gallery, with the same behaviour a page's script gives.

## One saved notice, one ask dialog and the guard (27 December 2026, DASH-703, 705 and 711)

From the pattern audit of 9 December 2026 (fixes 1, 3 and 10), with the recommended choices taken:

- **Saved notice.** `SharedComponents.savedHere(where, text, options)` is the one way to say a setting saved. `where` is the note or its id (from `savedSlot`), or nothing: then the note goes beside the control used last on a settings page (`.page--settings`, or `options.page`), and with no such control the words go to the polite status region (`options.quiet` returns false instead, for an app's toast). It took in Starboard's `savedBeside` and `settingSaved`. `savedNote` stays as the same function for a note or an id. `SharedComponents.lastUsed()` gives the control used last, for an error beside it.
- **Ask dialog.** `SharedComponents.askDialog({ title, message, confirm, cancel, danger, careful, alert, fields, onClose })` builds the confirm dialog once and resolves true or false. It took in Starboard's `confirmDialog`; the password and choice dialogs pass their fields to it. `onClose(opener)` runs after focus goes back, for an app that finds a control drawn again.
- **The guard.** `tools/check_local_copies.py` with a ratchet baseline per app (DESIGN-SYSTEM.md, "Use the part"). Copied into Starboard by `sync.py`; the other repositories run it once their copies are checked (DASH-709).

## Slide-out, dialog or page

| Use | When | Examples |
|---|---|---|
| Slide-out | Details of one item in a list, or editing it, where keeping the list in view helps; longer reading beside the page | Book summary. A request. A download client, indexer, reading account or user. A log entry. An app, disk, download or backup run on Starboard. Release notes; Display and accessibility. A wizard's "What is…" help |
| Dialog | A decision or short task that must finish before going on; one or two fields | Confirm remove or reset; Add list; a password check before a download or restore |
| Page | Something people return to, link to or spend time in | Book, author, series and narrator pages; Disk health; each Settings section; Upgrade wizard |
| In place | A small change to a value already in view | Switches and selects in settings rows; filter chips; cover size |

**Slide-out widths** (TheMightyTRexUK, 7 November 2026): release notes and help take about half the screen
(`.side-panel--wide`, at least 640px). Every other slide-out takes about a third (at least 420px, `--panel-w`). On
phones both take the whole width.

Every slide-out, dialog and phone menu must behave in these ways:

- Focus moves in (to Close), and Tab stays inside.
- Escape and Close close it.
- A press outside closes a slide-out or menu.
- Focus returns to the opener, and the page behind does not scroll.

A slide-out's open item can be in the address, so Back closes it.

## Adopting the library

**Starboard** already uses these names. To adopt them, replace `css/tokens.css` with `tokens.css`. It adds panel
header, status edge, compact control and High contrast chart colours, and the High contrast dark page is now black.
Then move each page's classes to the library's where they differ:

- `.btn-primary` → `.btn--primary`, `.btn-quiet` → `.btn--quiet`, `.btn-danger` → `.btn--danger`
- `.filter` → `.filter-chip`, `.filters` → `.filter-chips`, `.seg` → `.segmented`
- `.design-option` → `.option-card`, `.dialog__head` and `.side-panel-header` → `.panel-header`
- `.app` → `.card`, `.app__icon` → `.app-icon`, `.status-pill` → `.chip`
- `.meter-row` → `.meter`, `.switch-row` → `.switch`

A private audit lists every duplicate to merge.

**Storyarr** (retired on 11 November 2026) adopted the library in steps, with aliases from its old role names. Its boards are archived in `areas/archive/storyarr/`; none of this applies to a new app.

**Adopted (2 November 2026):**

- **Starboard**, branch `shared-library` (commits 175a0c3 and 2129d68, not pushed). It loads `components.js` with
  `data-manual`, so there is no automatic set-up, because its page scripts wire their own behaviour. It builds
  slide-outs, confirm dialogs and More actions menus with helpers in `web/js/common.js`. They are `sidePanel()`,
  `confirmDialog()`, `menuButton()` and `renderKeyed()`. `renderKeyed()` updates rows in place so focus stays.

    Icons come from `web/icons/sprite.svg`.
**components.js changes:** `openLayer(idOrElement, opener, onClose)` now accepts an element, returns its
close function, cleans up its listeners and can be reopened safely. Loading the file with `data-manual`
(or setting `window.SharedComponentsManual = true` first) skips the automatic `setup()`.

**Keeping them in step** (TheMightyTRexUK, 2 November 2026: the library is shared by every app and kept up to date).
Change the component here first, never in an app. Follow the steps in
[Make a change](https://themightytrex.github.io/design-system/resources/make-a-change.html). Add the change to the
Decisions list in this file, commit it here and push, so every checkout picks it up.

**Decisions:**

- **Remove drop shadows** (TheMightyTRexUK, 23 November 2026, DASH-536: "add a setting to remove the all drop shadows with a note about it helping with performance").
    - `data-shadows="off"` on `<html>`, or on any element for its contents, sets `--shadow-card` and `--shadow-raised`
    to none. It does this in one rule at the end of `tokens.css`, so no component can forget it. The cover shading,
    cards, menus, slide-outs, dialogs, popovers and toasts all use those two tokens.
    - Borders, the inset accent bars and the hover edges stay, so nothing loses its edge.
    - The Display and accessibility slide-out has the switch (`data-display="shadows"`). `SharedComponents.setupDisplay` sets and clears the attribute. The note says "Drop shadows cost a little processor on every scroll; turning them off helps small and older computers".
    - An app applies the attribute before first paint, as it does the theme. The default follows the install: a small, Lite install starts with shadows off, and any other starts with them on. The default is the app's to set, and the library only provides the switch.
    - The one animated ring on the live indicator (`@keyframes` pulse) is an attention signal, not a shadow, and stays.
    - The help centre builder has the same switch in its own Display slide-out. It applies the switch in its head script, from its own choice or the app's `starboard.shadows`. The gallery shows both states.
- **Covers take the card shading** (TheMightyTRexUK, 23 November 2026, DASH-535: "Apply that to all covers").
    - The shared `.cover` rule has the card's 1px `--color-divider` border, the 6px corner and `--shadow-card`. A cover in a `.media-card` raises its border to `--color-border` on hover. So every kind of cover inherits it: library walls and rows, Discover, search results, Wanted, item pages, collections, books, plug-ins and the help centre.
    - The round cover keeps its circle, the series fan gets the 6px corner, and the action column sits inside the cover's border and corner.
    - Covers of 24px, 48px and a result's 64px keep the border and corner but no shadow, as the tokens have no lighter size.
    - High contrast keeps the border (the shadow token is none there), and dark themes keep the divider visible.
    - A grid that clips its overflow (a shelf that scrolls sideways) needs padding for the shadow, not a smaller shadow.
- **A Discord link in the footer** (TheMightyTRexUK, 22 November 2026, DASH-526: "I want a discord link on starboard footer as well as the help center").
    - An app with a Discord support server links to it after Help. The link reads "Discord support server", with the
    external-link icon and "(opens in a new tab)" in hidden words.
    - The help centre builder adds it to every page footer and to the front page when `help-centre.json` has `discord`.
- **Which item to use** (Starboard DASH-309, 12 November 2026): `DESIGN-SYSTEM.md` section 10 says what to use by what
  the thing is. The choices are rows, cards, chips, filters, toolbars, notices, toasts, dialogs or tables.
    - Accent teal (UX-02 option B).
    - Status chip style B, outline with icon (UX-04).
    - Shelves without scroll bars (UX-30 option A): `.shelf-scroller`, with arrows over an edge fade.
    - Covers always line up: `.media-card` titles take two lines.
    - Square radio art in the book shape (FEAT-R decision 2, fill 4): `.show-art`, with the label in the image's colour, and `.logo-tile`.
- **Every slide-out has the same header and body** (TheMightyTRexUK, 2 November 2026). Slide-out and phone menu
  headers use `--color-slide-header`, the page background, over a raised-surface body. Dialogs keep the plain header.
  Display and accessibility and Release notes are slide-outs.
- **App logos without a tile** (TheMightyTRexUK, 2 November 2026). `.app-icon.has-image` is only the image, with no border or background. Initials keep the tile.
- **The logo editor on every way to get a logo** (TheMightyTRexUK, 2 November 2026). From a cover, Find online and Upload your own all use the same box. It has Shape from lightness or transparency, four cleaning levels, and a small eraser and paintbrush on `.checker[data-tool]`. Found files show as plain pictures in `.logo-candidate__art > img`.
- **Nicer scroll bars** (TheMightyTRexUK, 2 November 2026). They are thin and square in every scrolling area, in `--color-scrollbar` (the border colour, or the text colour in High contrast) on a clear track. They stay visible, and only shelves hide theirs behind arrows.
- **UX notes for testing** (TheMightyTRexUK, 2 November 2026). Retired on 13 November 2026: `ux-notes.js` is no longer in the library, and each app copies in [Snaglist](https://github.com/TheMightyTRex/snaglist) instead. The sync script `sync.py` lists a leftover copy as retired.
- **Security checks the same in every app** (TheMightyTRexUK, 3 November 2026).
    - `docs/SECURITY-CHECKS.md` sets the checks. They are tests, live journeys, Trivy, ZAP on a private network,
    Gitleaks, Bandit and Semgrep, ShellCheck, Hadolint, CodeQL, a separate review and install tests. It also says how
    to sort findings.
    - Each app has a security page with a "Security checks for each release" table, and every release's notes have a Security section (`CONTENT-DESIGN.md`, release notes).
    - Starboard is the worked example.
- **Focus not obscured** (WCAG 2.2, 4 November 2026). The page keeps the sticky header (and row 2) and an open save
  bar clear when it scrolls, with `scroll-padding` on `:root`. We added `WCAG.md` and `ALT-TEXT.md` after the GOV.UK
  Service Manual and BBC GEL.
- **Search is always one button away** (TheMightyTRexUK, 4 November 2026: "update the design system to ensure there is a search button").
    - `.rail__search` is first in the rail, under the logo, and moves focus to the header's search box.
    - On phones, where the box is hidden, `.site-header__search-btn` in the header opens the same box as a row under the header. Escape or a press outside closes it and returns focus to the button that opened it.
    - Both use `data-search-open` and `aria-controls` (`setupSearch()` in `components.js`). There is no single-key shortcut (WCAG 2.1.4). The `radio` icon is added.
- **Wizard rules** (TheMightyTRexUK, 4 November 2026). `docs/WIZARD.md` sets one set of rules for every wizard, from the installer mock-up.
    - The first question asks which job, and each job has its own wizard.
    - Each step asks one question, and steps that do not apply are left out.
    - A step in parts has `.steps--sub`. It is as wide as the progress bar and has a line between parts. The parts are numbered 1, 2, 3, and each counts in the progress bar's total. On phones only the numbers show, with ticks for done parts.
    - "(recommended)" comes with a reason, never "easiest".
    - "What is…" help comes at the end of the part it explains, in a dialog that scrolls inside and closes on a press outside.
    - Addresses are links with copy, and a summary says what was set and skipped.
    - What happens next and the decision tree are review aids for testing only, never in the finished product.
    - Copying falls back to a hidden text box on plain http (`copyText()` in `components.js`), and a dialog returns focus to the button that opened it. Step numbers grow with Text size.
- **Changelogs** (TheMightyTRexUK, 5 November 2026). `docs/CHANGELOGS.md` sets one way to keep `CHANGELOG.md` in every project, after Keep a Changelog 1.1.0.
    - A changelog is for people, never a commit log, and it has an Unreleased section at the top.
    - Every version is listed newest first and linked, as `## [x.y.z] (day month year)`. Dates are written as in `CONTENT-DESIGN.md`, not year, month, day.
    - Changes go under Added, Changed, Deprecated, Removed, Fixed and Security only. Withdrawn releases are marked `[Withdrawn]`. In-app release notes use the same six types.
- **Terminal wizards and feedback** (TheMightyTRexUK, 5 November 2026). `docs/TERMINAL.md` sets how a wizard appears in a terminal.
    - A wizard is either boxed or plain. The boxed one has a heading box reading "App | step", a progress bar and a menu fixed on the bottom line with b Back, ? Help, f Feedback and q Stop. The plain one has numbered lines for screen readers and is never redrawn.
    - Help is a box over the step, and feedback is sent as a QR code sized to the window.
    - `docs/WIZARD.md` section 12 puts Snaglist on every wizard step and names the step. It has Show as a QR code for a
    computer that is not online yet.

## Help centre (7 November 2026; the standard since 14 November 2026)

Every app's help is Markdown in its own repository, published as web pages by one builder,
`tools/help_centre/build.py`, with this library's tokens, components, fonts and icons. Since 14 November 2026 every
help centre uses the standard the owner chose (Starboard DASH-436):

- the seven main items as top links
- a hub with a side menu that folds (areas, groups, every article)
- the journey, the newest thing and the problem solver card on the home page
- the latest version beside the heading
- articles with the flow chart first, then numbered answer cards
- a problem solver page
- plug-in mode for a plug-in collection

`docs/HELP-WRITING.md` section 11 is the full standard, with the flow chart format and the shape of
`help-centre.json`.

**Components** (in `components.css` and `components.js`, shown in the gallery under Help centre):

| Component | Classes | Rules |
|---|---|---|
| Top links | `nav.top-links > ul > li > a` | The seven main items, the current area with `aria-current="page"`. Hidden on tablets and phones, where the side menu carries them |
| Side tree | `.side-tree`, `.side-tree__home`, `.side-tree__label`, `details.side-tree__area`, `details.side-tree__group`, `.side-tree__tile`, `.side-tree__count`, `.side-tree__chev` | A side menu that folds three levels deep, built from `details` and `summary`, so it works with no script. The page you are on has `aria-current="page"` and its area and group are open. `setupSideTrees()` opens them if a page forgets and scrolls the link into view inside a menu marked `data-side-scroll`. Any app may use it for a long side menu |
| Journey | `section.journey`, `ol.journey__stages` (`--stages`), `li.journey__stage[data-tone="start|step|fix"]`, `.journey__marker`, `.journey__dot`, `.journey__n`, `h3.journey__label`, `ul.journey__cards`, `a.stage-card`, `.is-lead` | An ordered list, so a screen reader meets each stage, then its cards. The marker is decoration (`aria-hidden`); the label carries the number and the name. Stacks on phones with the path down the side |
| Flow chart | `figure.flow-chart`, `.flow-chart__scroll` (`role="region"`, `tabindex="0"`), `svg.flow-chart__svg` (`--flow-w`), `details.flow-chart__words` and the drawing classes `.flow-chart__start`, `__question`, `__answer`, `__next`, `__step`, `__link`, `__line`, `__head`, `__text`, `__sub`, `__label`, `__pill`, `__n` | Drawn by `tools/help_centre/flowchart.py`. The SVG has `role="img"` and a short name; the words under it are the full text equivalent. It grows with Text size and scrolls inside its own region when narrow |
| Answer card | `section.answer-card`, `.answer-card__band`, `.answer-card__n`, `.answer-card__body` | A numbered answer: the number and the heading (which keeps its id) on a grey band |
| Feature card | `section.feature-card`, `.feature-card__text`, `.feature-card__pic` | The newest thing, with a chip saying which version it is new in and a small chart or picture |
| Solver card and solver | `section.solver-card`, `.solver-card__tile`; `.solver[data-solver]`, `.solver__node`, `.solver__question`, `.solver__answers`, `.solver__choice`, `.solver__step`, `.solver__options`, `.solver__nav`, `.solver__progress` | With no script the solver is nested lists of links; `setupSolvers()` asks one question at a time, puts the focus on the new question and says it in a polite status. It offers Back (focus returns to the answer chosen) and Start again |
| Version badge | `a.version-badge > .chip + b` | The latest version, no date, linking to the release notes |
| Plug-in card and band | `ul.plugin-cards > li > article.card.has-band.plugin-card` (with `.card-band`, `.app-icon--compact`, `ul.plugin-card__links`); `.plugin-band`, `.plugin-band__name`, `.plugin-band__sub`, `.plugin-band__side` | The grey band design (DASH-428) for a plug-in in a list and at the top of its own pages. An `.app-icon` holds a sprite icon or the initials |

**Layout only in the help centre** (`tools/help_centre/help.css`) covers:

- the header bar and the hub grid
- the side menu's place and its phone overlay
- area and landing pages, the article and On this page
- the banner, search results and the footer

**Behaviour only in the help centre** (`tools/help_centre/help.js`) covers these:

- Menu on tablets and phones, where the page behind is inert while it is open
- Search moving the focus to the search box
- Display and accessibility
- the banner
- On this page following the article
- search

**Accessibility:** we checked on 14 November 2026 with axe-core 4.14 (WCAG 2.2 AA and best practice). The pages were
the home page, an article, the problem solver, an area page and plug-in pages of all three help centres. We checked
them in Light, Dark, High contrast, 175% text and at phone width. We also checked the reading order and a Tab walk
through the header, search, side menu and disclosures.

We checked focus after the menu and Display open and close, and the live regions.

**For each app:** add a `help-centre.json` at its root and a `<!-- help: <area> / <group> -->` line in each article
(`HELP-WRITING.md` section 11). Also add a workflow that checks out this repository and runs the builder. Starboard,
Snaglist and the plug-in collection use it. Build one here with `tools/help_centre/build.sh` from the app's folder.

## App patterns (moved into the library on 26 November 2026)

Owner decision, 26 November 2026: every Starboard pattern that other screens or plug-ins could reuse lives in the library. Each was built in Starboard first, so the values are Starboard's and an app that adopts one is drawn as before. The components pages show each one (App patterns). The larger ones are styles-only parts (`css/parts/<name>.css`; no script): an app loads one only on the pages that use it.

| Pattern | Classes | Part | Notes |
|---|---|---|---|
| Page topics | `nav.topic-tabs.tabs--overflow` > `.tabs__list[role="tablist"]` > `button.tabs__tab[role="tab"]`, `.topic-off`, `.settings-sections`, `.page--settings` | `page-topics` | A page with more than one topic, cut into tabs, one shown at a time. It is the standard in place of an "On this page" list (Page topics: tabs, not a jump list). The same appearance and More menu as `.tabs` (one part), but not `.tabs`: the page's script chooses the topic. The page's script builds the tablist; Starboard's is `topicTabs()` in `settings-core.js` |
| Data lists | `.table-wrap[data-stack]` > `.table.table--fixed.table--list` (`.table--summary`), `.list-name` (`__tick`, `__pick`, `__text`, `__main`, `__sub`, `__sub--wrap`), `.list-status`, `.list-version` (`__new`), `.list-actions` (`__row`), `.list-detail`, `.list-empty`, `.table-wrap--scroll`; `col-name`, `col-tick`, `col-state`, `col-version`, `col-date`, `col-number`, `col-image`, `col-add`, `col-actions`, `col-actions--wide`, `col-label`; `button[data-list-expand]` | `data-list` | The one layout for every list that is a table (28 November 2026): Replaces `.updates-table`; the variants are in the section on data lists |
| Places and service logos | `.places`, `.place*`, `.place-state`, `.tested`, `.place-adds`, `.place-add*` | `places` | Logos from `service-logos.svg`, one colour, always beside the name |
| Dashboard | `.dash-grid`, `.dash-card*`, `.dash-edit*`, `.dash-links`, `.dash-stat`, `.guide-card*`, `.spark-card*` | `dashboard` | Preset sizes; a small card hides the chip's words from sight only |
| Show once | `.show-once*`, `.recovery-codes` | core | One secret, Copy, Download, a notice |
| Wizard in a slide-out | `.panel-wizard*`, `.wizard-job*`, `.plain-list` | `slide-out-wizard` (`.plain-list` in core) | Three steps or fewer. Same rules as `docs/WIZARD.md`; `.plain-list` is a list reset: one bordered row per item, wrapping, with its words at the start and a chip or button at the end (DASH-700) |
| The media library | `.lib-wall`, `.lib-group*`, `.lib-card*`, `.network-card`, `.collection-card` (`.collection-card--group`), `.collection-ring`, `.lib-order`, `.discover-rows`, `.discover-row*`, `.discover-shelf` (`--wrap`), `.discover-card*` (`__links`) | `media-library` | Starboard's library.css word for word: walls, groups, networks, collections, episode rows and Discover's shelves. The group variant `.collection-card--group` is the same card for a folder of series: a Group chip and counts in place of the ring, two stacked edges (DASH-825). The Library and Discover boards use it. Merging its poster cards with `.media-card` is a later change. 28 December 2026 (TheMightyTRexUK): `.discover-shelf--wrap` is a real wrapping grid (row flow, columns auto-fill near 140px) whose cards span six subgrid rows (cover, title, line, second line, `.discover-card__links`, action), so the parts line up across a row; the plain shelf still scrolls. `.discover-card__links` holds quiet compact buttons (`.btn.btn--quiet.btn--compact`, an author or series that opens a search), never a bullet list. A `ul.filter-chips` has no bullet, margin or padding. A `.check` directly in a `.toolbar__row` (or in a group inside it) is `--control-h` tall, so a tick beside Show and a search box line up |
| Error page and Go back | `.error-page`, `.error-page__code`, `[data-history-back]` | core | The page for a missing, refused or broken address (401, 403, 404, 500, 503; DASH-697). It has a small code line, a plain heading, what to try, the way out first, then Go back. Go back goes to the page before this one and is hidden when there is none |
| Folding sections | `.fold-tools`, `.folds`, `.fold*` | `folds` | A plug-in's tables that fold |

Still in Starboard only, and why:

- The four poster cards are in the library as the `media-library` part, as Starboard has them. Merging them with `.media-card` is a later change. The unused `.cover-card`, `.cover-actions` and `.book-row` were removed on 26 November 2026.
- The class `.access-change` shows what Starboard can access, with the command to change it. The class `.job-run` is a server job with Run now, and `.release-notes` is the release notes slide-out.
- The storage charts use `--media-*`, which map to `--series-*`. Bring in (`.bring-*`) is the one screen that uses them.
- Starboard still has its own copy of each block in the table until it loads the part; delete the copy when it does.
- **Storyarr** (retired on 11 November 2026): the bookshelf and series views, and the library classes only it used. Examples are `.item-header`, `.list-detail` and the logo slide-out.
- **Plug-ins:** `tv-station` has its own time grid and drag-and-drop palette. Stallboard builds its own header, filters and tiles over the library, and redefines `.shelf`.

- 11 November 2026: `--font-heading` (headings h1 to h4) and `--color-rail` (the side menu) are optional, for Starboard's styles. Unset, nothing changes.
- 26 November 2026, defined: `--radius-sm`, `--radius-md`, `--font-mono`, `--color-success-text`, `--color-danger-text`, `.stack-3` and `.stack-5`. Also `.input--narrow`, `.select--compact`, `.field__error` (the same as `.field-error`) and `.btn--secondary` (drawn the same as `.btn`). The apps used them with no definition, so each took a fallback or nothing (audit of 26 November 2026).


## One tabs part (DASH-953, 31 December 2026)

Every row of tabs in the library is one part: `.tabs__list` of `.tabs__tab`, with the same height, the same current bar and focus ring, and a More menu when the tabs do not fit (`.tabs--overflow`, `setupTabsOverflow`, in the core). It comes in three forms, by what a tab does:

- **Link tabs** (`nav.tabs.tabs--links`): each tab is a page. The level 2 menu in the header (`.site-header__tabs`) is this form.
- **In-page tabs** (`.tabs`, `role="tablist"`): each tab is a panel of one item's page (`setupTabs`).
- **Page topics** (`nav.topic-tabs.tabs--overflow`): each tab is a topic of one long settings page; the page's script shows one topic.

A page does not build a fourth form. The A to Z jump (`.az-jump`, letters on a long wall) and the Settings home side tree (`.side-tree`, a tree of groups) are not tabs: one is an index into a list, the other a tree of settings, and they stay their own parts. Names only on tabs, no icons; no sideways scroll and no icons-only form (replaced by More, 31 December 2026). Live examples are on the gallery page Components, Menus and tabs.

- **Many tabs.** 6 or 7 is the guide. Join pages that belong together before adding tabs.
- **Do.** Short noun names in sentence case. The same order everywhere.
- **Do not.** Two tabs with the same name in one row. Use colour alone for the current tab.

### Accessibility of the level 2 menu

- **Semantics.** A `nav` with an accessible name, links, and `aria-current="page"` on the current one. Not `role="tablist"`: each item is a link to a page (WAI-ARIA Authoring Practices, Tabs; WCAG 1.3.1, 4.1.2). The icon is `aria-hidden`; the name is always text in the page, clipped when only the icon shows (2.5.3).
- **Keyboard.** Tab reaches every link (2.1.1, 2.4.3); Left, Right, Home and End move between links, and Enter opens. The focus ring is 3px at 3:1 (2.4.7, 1.4.11), and the focused tab shows its name and is scrolled clear of the fade. No sticky header hides it (2.4.11), and focus stays on the link when the row condenses, because only classes change; there is no trap.
- **Touch, zoom, colour, motion.** 44px targets (2.5.8) and no hover-only information. 175% text, wider spacing, 400% zoom and 320px: the row scrolls and keeps the current tab in view (1.4.4, 1.4.10, 1.4.12). Forced colours get a `Highlight` bar and outline, and the scroll into view is a jump, not an animation.
- **Announcements.** Run: the browser accessibility tree (role, name, current page, landmark) in Chromium. Expected, not run: NVDA, JAWS, VoiceOver and TalkBack say the landmark name, then "General, link, current page".
- **Tests.** axe in Light, Dark, High contrast and High contrast dark, at 100% and 175% text (clean on the gallery page, 26 November 2026). Tab and arrow walk on a row of 9, and minimum tab size at 320, 375, 430 and 768px. The current tab was tried first, middle and last. Not covered: a full pass with each screen reader.

## The site uses its own menu (DASH-1002, 31 December 2026)

The design system's own pages (gallery, guides, resources, boards) are built from the library's parts, the same ones the apps use. One function, `side_menu` in `tools/sitepage.py`, makes the menu for every page, and `page` makes the header, so the generators (`tools/site.py`, `resources/make.py`, `areas/make_index.py`) never write a menu of their own.

- **Sections of the site.** Foundations, Components, Patterns, Guides, Boards and Resources are groups of the side menu (`.side-nav`), with Search first. The group of the current page starts open and its page has `aria-current="page"`. The list of pages comes from `tools/site-menu.json`, which `tools/site.py` writes from its own list, so the menu always matches the pages.
- **A page's own sections.** Two or more sections are page topics: the tabs part (`nav.tabs.tabs--links.tabs--overflow`) in header row 2, named "Topics on this page". The topic in view is the current tab. There is no "On this page" list beside the page and no second menu in the page.
- **Boards.** An app's boards page adds its categories and boards as groups of the same side menu. A board opens in the page, and its group opens with it.
- **Phones.** The Menu button opens the side menu as a drawer. The site has no phone menu of its own.
- **Demos.** A live demo of the side menu inside a page (`.g-demo`) keeps its own fold button but does not take the page's Menu button and does not set the page's fold choice on load.
- **Check.** `AXE=/path/axe.min.js node tools/check_site_menu.mjs` runs axe on every page, then the landmarks, skip link, Tab walk, fold, drawer, topic tabs and menu links.

## Deep check of the site (DASH-1004, 31 December 2026)

- **Boards page prefix.** A boards page (`index-starboard.html`, the Storyarr archive index) names its boards by `data-prefix` on the body. `sitepage.boards_page` now sets it on `<body class="with-side-nav">`; before, it matched a bare `<body>` only, so every board loaded `undefinedlibrary-review.html` and gave a 404.
- **Topic tabs at the bottom.** When the page cannot scroll further, the topic tab chosen (by its tab or the address) is current if it is on screen, and otherwise the last topic on screen is. Scrolling, the keyboard or a touch gives control back to the position on the page.
- **Links up from a part's page.** A link in a gallery section that goes up to `resources/`, `patterns/`, `foundations/`, `guides/`, `areas/`, `templates/` or `components/` gains one level on a part's own page, so it is written once for the gallery and works on every page.
- **Search finds every page.** `tools/site.py` adds the boards overview pages, every board, the resources pages and the templates to `search-index.js`, as well as the pages made from the gallery.
- **Nothing makes a page wider than its window.** At 375 px and 175% text no page scrolls sideways. `.field`, `fieldset`, `.stack-1` to `.stack-5`, `.card` and `.settings-section` set `grid-template-columns: minmax(0, 1fr)`, so a wide control or a long word cannot widen a grid column; `.page-head__summary` and `.hint` break a long word at the edge (`overflow-wrap: anywhere`); a grid of cards uses `minmax(min(Npx, 100%), 1fr)`. A fixed width in a demo (the 390 px phone frame) has `max-width: 100%`.
- **A strip or table that scrolls can take focus.** A `.table-wrap` or a strip such as `.group-complete__strip` that can scroll sideways has `tabindex="0"`, a role of region (for a table) and a name, so a keyboard can scroll it (axe rule scrollable-region-focusable).
- **Tabs measure again when the text size changes.** The level 2 menu and page topics (`.tabs--overflow`) fit their tabs again when the `class` of the page changes, as the Display slide-out does for text size, because a larger text size widens each tab but not the bar.
- **The `.g-main` page body takes less padding on a phone,** so a demo has room at large text (`tools/sitepage.py`).
## Report a problem or idea on the site (DASH-1003, 31 December 2026)

Every site page built by `tools/sitepage.py` loads Snaglist (`snaglist.js` at the site's root, a copy kept unchanged) and shows a **Feedback** button in the header, the `.icon-btn` part beside Display, so it shares the control height. Snaglist's own corner button is off (`launcher: false`), so nothing covers the side menu, the page topics or the page. The button stays hidden until Snaglist has started. Reports go to GitHub only: `send.github.repo` is `TheMightyTRex/design-system`, the label is `from the site`, and the person posts the prefilled issue from their own account, so no token or key is ever on a page. The window is Snaglist's native modal dialog, in its dark theme when Display is dark. The retired Storyarr archive pages and the example boards do not load it. Checked by `tools/check_feedback.mjs`.

## Accordion motion (DASH-1003, 2 January 2027)

One pattern, one part: every `<details>` accordion (`.disclosure`, `.side-nav__group`, `.side-tree details`) opens and closes with a short height and fade (`--motion-panel`, 200ms). It is CSS only (`::details-content` with `interpolate-size`), so there is no script and no weight. The browser still sets `[open]` at once, so Enter, Space, focus and screen readers are unchanged, and closed content stays out of the Tab order (`content-visibility`). Browsers without `::details-content` open and close at once. The token is 0ms for the device's reduced-motion setting and for Reduce motion On, so nothing needs a second switch. Check: `node tools/check_accordion_motion.mjs`.

## Starboard patterns added since 1.0.0 (DASH-1058 to DASH-1062, 2 January 2027)

Starboard's UX changes of 31 December 2026 to 2 January 2027 are recorded as gallery sections, each made of existing parts (one pattern, one part):

- **Wanted and waiting items** (`wanted-states`): `.cover.is-wanted` with a chip that names the reason and no Add button. A greyed cover means wanted only. Slow lookups never hold the page: a polite line, "Still searching for <kinds>", changes only when a kind finishes.
- **A long search with results** (`search-all`): warning dialog, then a slide-out with `.wait`, `.progress`, one polite status line and Stop, closed through `openLayer`'s `canClose()`. Results are listed by outcome and are not kept.
- **A switch with a size limit** (`keep-setting`): a switch row and a list of sizes in one settings section.
- **Already covered:** the one tabs part, the side menu with group dots, the Update dot, the release notes slide-out, the plug-in set-up wizard (`WIZARD.md`, Step in script), the Feedback button and the loading space.

## History section (DASH-1067, 2 January 2027)

Retired parts are kept, not deleted, under History with the same sub-pages as where they were (Shell (old), Menus and tabs (old)). Every History page starts with the page banner part in the warning tone, says it is kept for history only and links to its replacement. A retired part leaves the menus of its old section, is not counted as a live part, and is listed last in search with "retired". Its CSS stays while a History demo needs it. To retire a part: move its gallery section to the end of `gallery.src.html`, rename its id with `history-`, add the banner, add a `history` entry to `PARTS` in `tools/site.py`.
