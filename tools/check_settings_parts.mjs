// Checks the parts made for settings pages (DASH-855): axe (WCAG 2.2 AA, so contrast) on each part's demo in Light,
// Dark, Soft dark, High contrast and High contrast dark and at 175% text; no sideways scroll at 375 and 320; one control
// height; reading order and the Tab walk; focus after each action; and what each live region says. Run with Playwright
// and axe-core, from the repository folder:
//   AXE=/path/to/axe.min.js node tools/check_settings_parts.mjs        Exits 1 on any problem.
// Env: PARTS (default every part below, such as PARTS=secret-field,time-window), SHOTS (a folder: a picture of each
// part in Light and Dark), ROOT (the folder to serve; default this repository).
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const root = process.env.ROOT || path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const AXE = fs.readFileSync(process.env.AXE || "axe.min.js", "utf8");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2", ".json": "application/json" };
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(req.url.split("?")[0]));
  fs.readFile(file, (err, data) => { if (err) { res.writeHead(404); res.end(); return; } res.writeHead(200, { "Content-Type": types[path.extname(file)] || "application/octet-stream" }); res.end(data); });
}).listen(19932);
const base = "http://127.0.0.1:19932";
const problems = [];
const bad = (m) => { problems.push(m); console.log("FAIL", m); };
const ok = (m) => console.log("ok  ", m);
const expect = (cond, m, detail = "") => (cond ? ok(m) : bad(`${m}${detail ? `: ${detail}` : ""}`));
const themes = { light: ["light", false, false], dark: ["dark", false, false], soft: ["dark", false, true], hc: ["light", true, false], hcd: ["dark", true, false] };

// Each part: the page, the section, and a scenario of keyboard steps with what must follow.
const PARTS = {
  "secret-field": { page: "components/inputs/secret-field.html", run: secretKept },
  schedule: { page: "components/inputs/schedule.html", run: scheduleMonth },
  "time-window": { page: "components/inputs/time-window.html", run: timeWindow },
  pairs: { page: "components/settings-fields/pairs.html", run: pairs },
  "test-field": { page: "components/settings-fields/test-field.html", run: testField },
  dependent: { page: "components/settings-fields/dependent.html", run: dependent },
  "task-runner": { page: "components/settings-fields/task-runner.html", run: taskRunner },
  "people-grid": { page: "components/settings-fields/people-grid.html", run: peopleGrid },
  "settings-form": { page: "components/settings-form.html", run: settingsFormCheck },
};
const chosen = process.env.PARTS ? process.env.PARTS.split(",") : Object.keys(PARTS);

const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, bypassCSP: true });
const page = await ctx.newPage();
page.on("pageerror", (e) => bad(`script error: ${e}`));

const setTheme = (name, text = "100") => page.evaluate(([m, c, sd, tx]) => {
  const h = document.documentElement;
  h.setAttribute("data-theme", m);
  if (sd) h.setAttribute("data-dark", "soft"); else h.removeAttribute("data-dark");
  h.classList.toggle("pref-contrast", c);
  for (const z of ["125", "150", "175"]) h.classList.toggle(`pref-text-${z}`, tx === z);
}, [...themes[name], text]);
const focused = () => page.evaluate(() => {
  const a = document.activeElement;
  if (!a || a === document.body) return "body";
  const name = a.getAttribute("aria-label") || (a.id && document.querySelector(`label[for="${a.id}"]`)?.textContent) || a.closest("label")?.textContent || a.textContent || a.value || "";
  return `${a.tagName.toLowerCase()} ${name.replace(/\s+/g, " ").trim()}`.trim();
});
// The text a live region inside (or the shared one) holds once it settles.
const heard = async (scope) => {
  await page.waitForTimeout(120);
  return page.evaluate((s) => {
    const own = [...document.querySelectorAll(`${s} [role=status], ${s} [aria-live], ${s} [role=alert]`)].map((r) => r.textContent.trim()).filter(Boolean);
    const shared = ["toast-status", "toast-alert"].map((id) => document.getElementById(id)?.textContent.trim()).filter(Boolean);
    return [...own, ...shared].join(" | ");
  }, scope);
};
const tabWalk = (scope) => page.evaluate((s) => {
  const box = document.querySelector(s);
  const sel = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])';
  return [...box.querySelectorAll(sel)].filter((e) => e.offsetParent && !e.closest("[hidden], [inert]")).map((e) => {
    const name = e.getAttribute("aria-label") || (e.id && document.querySelector(`label[for="${e.id}"]`)?.textContent) || e.closest("label")?.textContent || e.textContent || "";
    return `${e.tagName.toLowerCase()}${e.type ? `[${e.type}]` : ""} ${name.replace(/\s+/g, " ").trim()}`;
  });
}, scope);

async function common(id, part) {
  const scope = `#${id} .g-demo`;
  await page.goto(`${base}/${part.page}#${id}`, { waitUntil: "load" });
  await page.addScriptTag({ content: AXE });
  for (const [name] of Object.entries(themes)) {
    for (const text of name === "light" ? ["100", "175"] : ["100"]) {
      await setTheme(name, text);
      const res = await page.evaluate(async (s) => (await window.axe.run({ include: [[s]] }, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] } })).violations.map((v) => `${v.id} x${v.nodes.length} (${v.nodes[0].target})`), scope);
      expect(!res.length, `${id}: axe in ${name}${text !== "100" ? ` at ${text}% text` : ""}`, res.join("; "));
    }
  }
  await setTheme("light");
  for (const w of [375, 320]) {
    await page.setViewportSize({ width: w, height: 900 });
    const wide = await page.evaluate((s) => [...document.querySelectorAll(`${s} *`)].filter((e) => e.offsetParent && e.getBoundingClientRect().right > innerWidth + 1).map((e) => `${e.tagName}.${e.className}`).slice(0, 3), scope);
    expect(!wide.length, `${id}: no sideways scroll at ${w}`, wide.join(", "));
  }
  await page.setViewportSize({ width: 1280, height: 900 });
  // One height for the controls side by side: buttons, boxes and selects at the shared token.
  const h = await page.evaluate((s) => {
    const probe = document.createElement("i"); probe.style.cssText = "display:block;height:var(--control-h)"; document.body.append(probe);
    const want = Math.round(probe.getBoundingClientRect().height); probe.remove();
    const odd = [...document.querySelectorAll(`${s} .btn:not(.btn--compact), ${s} .input, ${s} .select`)].filter((e) => e.offsetParent).map((e) => Math.round(e.getBoundingClientRect().height)).filter((x) => x !== want);
    return { want, odd };
  }, scope);
  expect(!h.odd.length, `${id}: controls are ${h.want}px (--control-h)`, `others: ${h.odd}`);
  // Reduced motion: nothing in the part moves for longer than a frame.
  await page.emulateMedia({ reducedMotion: "reduce" });
  const moving = await page.evaluate((s) => [...document.querySelectorAll(`${s} *`)].filter((e) => { const c = getComputedStyle(e); return parseFloat(c.transitionDuration) > 0.02 || (c.animationName !== "none" && parseFloat(c.animationDuration) > 0.02); }).map((e) => e.className).slice(0, 3), scope);
  expect(!moving.length, `${id}: still with reduced motion`, moving.join(", "));
  await page.emulateMedia({ reducedMotion: "no-preference" });
  if (process.env.SHOTS) {
    fs.mkdirSync(process.env.SHOTS, { recursive: true });
    await page.addStyleTag({ content: ".site-header, .g-subnav, [class*=subnav] { position: static !important; }" }); // the sticky header would cover the part
    for (const t of ["light", "dark"]) {
      await setTheme(t);
      await page.locator(`#${id}`).screenshot({ path: path.join(process.env.SHOTS, `${id}-${t}.png`) });
    }
    await setTheme("light");
  }
  return scope;
}

async function secretKept(scope) {
  const box = `${scope} [data-saved]`;
  const walk = await tabWalk(box);
  expect(walk.length === 2 && /Replace/.test(walk[0]) && /Remove/.test(walk[1]), "secret kept: Tab walk is Replace, Remove", walk.join(" > "));
  expect(await page.evaluate((b) => /Saved, not shown/.test(document.querySelector(b).textContent), box), "secret kept: says Saved, not shown");
  await page.focus(`${box} [data-secret-replace]`);
  await page.keyboard.press("Enter");
  expect(/input/.test(await focused()), "secret kept: Replace moves focus into the box", await focused());
  const w2 = await tabWalk(box);
  expect(w2.length === 3 && /input/.test(w2[0]) && /Save/.test(w2[1]) && /Keep/.test(w2[2]), "secret kept: Tab walk is box, Save, Keep", w2.join(" > "));
  expect(/Keep leaves the saved one/.test(await heard(box)), "secret kept: says what Keep does");
  await page.keyboard.type("new-value-123");
  await page.keyboard.press("Escape");
  expect(/Replace/.test(await focused()), "secret kept: Keep (Escape) returns focus to Replace", await focused());
  expect(/kept\. The saved one stays/.test(await heard(box)), "secret kept: Keep is said");
  expect(await page.evaluate((b) => document.querySelector(`${b} input`).value === "", box), "secret kept: the typed value left the page");
  await page.keyboard.press("Enter");
  await page.keyboard.press("Enter");
  expect(/Enter the new/.test(await page.evaluate((b) => document.querySelector(`${b} .field-error`)?.textContent || document.querySelector(b).parentElement.querySelector(".field-error")?.textContent || "", box)), "secret kept: an empty Save shows its error");
  await page.keyboard.type("new-value-123");
  await page.evaluate((b) => { window.__got = null; document.querySelector(b).addEventListener("secret-change", (e) => { window.__got = e.detail; }, { once: true }); }, box);
  await page.keyboard.press("Enter");
  const got = await page.evaluate(() => window.__got);
  expect(got && got.value === "new-value-123", "secret kept: Save sends the new value in secret-change");
  expect(/Replace/.test(await focused()), "secret kept: Save returns focus to Replace", await focused());
  const said = await heard(box);
  expect(!said.includes("new-value-123") && /replaced/.test(said), "secret kept: says replaced, never the value", said);
  await page.focus(`${box} [data-secret-clear]`);
  await page.keyboard.press("Enter");
  expect(/Cancel/.test(await focused()), "secret kept: Remove asks first, with focus on Cancel", await focused());
  await page.keyboard.press("Enter");
  expect(/Remove/.test(await focused()) || /Replace/.test(await focused()), "secret kept: Cancel returns focus", await focused());
  await page.focus(`${box} [data-secret-clear]`);
  await page.keyboard.press("Enter");
  await page.click(`${scope} .secret-field__ask .btn--danger`);
  expect(/Add/.test(await focused()), "secret kept: Remove returns focus to Replace, now Add", await focused());
  expect(/Not set/.test(await page.evaluate((b) => document.querySelector(b).textContent, box)) && /removed/.test(await heard(box)), "secret kept: says Not set and removed");
}

async function scheduleMonth(scope) {
  await page.selectOption(`${scope} [data-schedule-repeat]`, "month");
  const vis = await page.evaluate((s) => ({ date: !document.querySelector(`${s} [data-schedule-date]`).closest(".field").hidden, days: !document.querySelector(`${s} [data-schedule-days]`).closest("fieldset").hidden }), scope);
  expect(vis.date && !vis.days, "schedule: Every month shows the day of the month and hides the days");
  const walk = await tabWalk(scope);
  expect(/Repeat/.test(walk[0]) && /Day of the month/.test(walk[1]) && /Time/.test(walk[2]), "schedule: reading and Tab order is Repeat, Day of the month, Time", walk.join(" > "));
  await page.selectOption(`${scope} [data-schedule-date]`, "last");
  expect(/On the last day of every month at 07:00/.test(await heard(scope)), "schedule: last day read back in words", await heard(scope));
  await page.selectOption(`${scope} [data-schedule-date]`, "22");
  expect(/Every month on the 22nd at 07:00/.test(await heard(scope)), "schedule: 22nd read back in words", await heard(scope));
  const next = await page.evaluate(() => { const S = window.SharedComponents; const t = S.nextRun({ repeat: "month", date: "last", time: "03:00" }, new Date(2027, 1, 10)); return t.getDate(); });
  expect(next === 28, "schedule: the last day of February 2027 is the 28th", next);
  await page.selectOption(`${scope} [data-schedule-repeat]`, "week");
}

async function timeWindow(scope) {
  const walk = await tabWalk(scope);
  expect(/From/.test(walk[0]) && /To/.test(walk[1]) && /Monday/.test(walk[2]), "time window: Tab order is From, To, then the days", walk.slice(0, 3).join(" > "));
  expect(/Every night from 23:00 to 06:00 the next morning/.test(await heard(scope)), "time window: says it crosses midnight", await heard(scope));
  await page.fill(`${scope} [data-window-from]`, "01:00");
  await page.dispatchEvent(`${scope} [data-window-from]`, "change");
  const night = await heard(scope);
  expect(night.includes("Every night from 01:00 to 06:00") && !night.includes("next morning"), "time window: Every night from 01:00 to 06:00", night);
  await page.click(`${scope} .schedule__day:nth-child(6)`);
  await page.click(`${scope} .schedule__day:nth-child(7)`);
  expect(/Every weekday from 01:00 to 06:00/.test(await heard(scope)), "time window: Every weekday", await heard(scope));
  expect(/Saturday/.test(await focused()) || /Sunday/.test(await focused()), "time window: focus stays on the day", await focused());
  await page.fill(`${scope} [data-window-to]`, "01:00");
  await page.dispatchEvent(`${scope} [data-window-to]`, "change");
  expect(/same/.test(await heard(scope)), "time window: the same start and end is said", await heard(scope));
}

async function pairs(scope) {
  const walk = await tabWalk(scope);
  expect(/Remote path, row 1/.test(walk[0]) && /Local path, row 1/.test(walk[1]) && /Move up \/downloads/.test(walk[2]) && /Remove \/downloads/.test(walk[4]), "pairs: Tab walk is key, value, Move up, Move down, Remove, row by row", walk.slice(0, 5).join(" > "));
  expect(/Add a mapping/.test(walk[walk.length - 1]), "pairs: Add is last", walk[walk.length - 1]);
  await page.click(`${scope} [data-pairs-add]`);
  expect(/Remote path, row 4/.test(await focused()), "pairs: Add moves focus to the new row's first box", await focused());
  expect(/added as row 4/.test(await heard(scope)), "pairs: Add is said", await heard(scope));
  await page.keyboard.type("/media/films");
  await page.keyboard.press("Tab");
  await page.keyboard.type("/x");
  const errs = await page.evaluate((s) => window.SharedComponents.pairsErrors(document.querySelector(`${s} .pairs`)), scope);
  expect(errs.length === 1 && /Row 4 has the same remote path as row 2/.test(errs[0].message), "pairs: a key used twice is an error for the error summary", JSON.stringify(errs));
  await page.focus(`${scope} tbody tr:nth-child(2) [data-pairs-action=remove]`);
  await page.keyboard.press("Enter");
  expect(/Remote path, row 2/.test(await focused()), "pairs: Remove moves focus to the next row's first box", await focused());
  expect(/Removed \/media\/films\. 3 mappings left/.test(await heard(scope)), "pairs: Remove is said with the count", await heard(scope));
  await page.focus(`${scope} tbody tr:last-child [data-pairs-action=remove]`);
  await page.keyboard.press("Enter");
  expect(/Add a mapping/.test(await focused()), "pairs: removing the last row moves focus to Add", await focused());
  await page.focus(`${scope} tbody tr:nth-child(2) [data-pairs-action=up]`);
  await page.keyboard.press("Enter");
  expect(/Move up \/media\/series/.test(await focused()) && /moved to row 1 of 2/.test(await heard(scope)), "pairs: Move up keeps focus on the button and says the new row", `${await focused()} / ${await heard(scope)}`);
  await page.setViewportSize({ width: 375, height: 900 });
  const card = await page.evaluate((s) => getComputedStyle(document.querySelector(`${s} tbody tr`)).display, scope);
  expect(card === "grid", "pairs: a row is a card at 375", card);
  await page.setViewportSize({ width: 1280, height: 900 });
}

async function testField(scope) {
  await page.focus(`${scope} [data-test-run]`);
  await page.keyboard.press("Enter");
  const busy = await page.evaluate((s) => document.querySelector(`${s} [data-test-run]`).getAttribute("aria-busy"), scope);
  expect(busy === "true", "test field: Test is busy while it works");
  await page.waitForTimeout(1300);
  expect(/Test/.test(await focused()), "test field: focus stays on Test", await focused());
  expect(/Connected to Jellyfin/.test(await heard(scope)), "test field: the result is said politely", await heard(scope));
  await page.fill(`${scope} input`, "http://fail:8096");
  await page.click(`${scope} [data-test-run]`);
  await page.waitForTimeout(1300);
  const f = await page.evaluate((s) => ({ invalid: document.querySelector(`${s} input`).getAttribute("aria-invalid"), link: document.querySelector(`${s} .tested a`)?.textContent }), scope);
  expect(f.invalid === "true" && /Change the address/.test(f.link || ""), "test field: a failure marks the field and links to it", JSON.stringify(f));
  await page.click(`${scope} .tested a`);
  expect(/Jellyfin address/.test(await focused()), "test field: the link moves focus to the field", await focused());
}

async function dependent(scope) {
  const ctl = `${scope} select`;
  expect(await page.evaluate((c) => document.querySelector(c).getAttribute("aria-controls"), ctl), "dependent: the controlling field has aria-controls");
  let walk = await tabWalk(scope);
  expect(walk.length === 3 && /Graphics card/.test(walk[0]), "dependent: the group follows its field in the Tab order", walk.join(" > "));
  await page.fill(`${scope} #g-dep-streams`, "4");
  await page.selectOption(ctl, "none");
  expect(/2 settings hidden/.test(await heard(scope)), "dependent: hiding is said", await heard(scope));
  walk = await tabWalk(scope);
  expect(walk.length === 1, "dependent: hidden fields leave the Tab order", walk.join(" > "));
  await page.selectOption(ctl, "nvenc");
  expect(/2 more settings shown/.test(await heard(scope)), "dependent: showing is said", await heard(scope));
  expect(await page.inputValue(`${scope} #g-dep-streams`) === "4", "dependent: a hidden field keeps its value");
}

async function taskRunner(scope) {
  await page.focus("#g-runner-ok");
  await page.keyboard.press("Enter");
  await page.waitForTimeout(300);
  expect(/h2 Backing up/.test(await focused()), "task runner: opens with focus on its heading", await focused());
  const axeRes = await page.evaluate(async () => (await window.axe.run(document.querySelector("dialog.task-runner"), { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] } })).violations.map((v) => `${v.id} (${v.nodes[0].target})`));
  expect(!axeRes.length, "task runner: axe on the open dialog", axeRes.join("; "));
  await page.emulateMedia({ reducedMotion: "reduce" });
  const still = await page.evaluate(() => [...document.querySelectorAll("dialog.task-runner *")].filter((e) => { const c = getComputedStyle(e); return c.animationName !== "none" && parseFloat(c.animationDuration) > 0.02; }).length);
  expect(!still, "task runner: nothing turns with reduced motion", still);
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.waitForTimeout(4400); // the first step ends at 2.2 seconds, and the dialog asks every 2
  const said = await page.evaluate(() => document.querySelector("dialog.task-runner [role=status].visually-hidden").textContent);
  expect(/Stop the apps: Done/.test(said), "task runner: a step's change is said", said);
  await page.keyboard.press("Escape");
  await page.waitForTimeout(100);
  expect(/Run the backup example/.test(await focused()), "task runner: closing returns focus to the button", await focused());
  expect(/still running/.test(await page.textContent("#g-runner-line")), "task runner: the page line says it is still running");
  await page.click("#g-runner-line button");
  await page.waitForTimeout(6500);
  const end = await page.evaluate(() => ({ focus: document.activeElement?.className, text: document.activeElement?.textContent, line: document.getElementById("g-runner-line").textContent }));
  expect(/notice/.test(end.focus) && /Finished/.test(end.text), "task runner: at the end focus moves to the result", JSON.stringify(end));
  expect(/finished/.test(end.line), "task runner: the page line says it finished", end.line);
  await page.keyboard.press("Escape");
  await page.click("#g-runner-bad");
  await page.waitForTimeout(8500);
  const bad = await page.evaluate(() => ({ text: document.activeElement?.textContent, open: document.querySelector("dialog.task-runner details")?.open, said: document.querySelector("dialog.task-runner [role=status].visually-hidden").textContent }));
  expect(/Not everything finished/.test(bad.text) && bad.open && /Not everything finished/.test(bad.said), "task runner: a stop shows the result, says it and opens the details", JSON.stringify(bad));
  if (process.env.SHOTS) {
    for (const t of ["light", "dark"]) { await setTheme(t); await page.screenshot({ path: path.join(process.env.SHOTS, `task-runner-dialog-${t}.png`) }); }
    await setTheme("light");
  }
  await page.keyboard.press("Escape");
}

async function peopleGrid(scope) {
  const walk = await tabWalk(scope);
  expect(/Can watch: everyone/.test(walk[0]) && /Every right: Sam/.test(walk[4]) && /Can watch: Sam/.test(walk[5]), "people grid: Tab walk is the column boxes, then each person's row", walk.slice(0, 6).join(" > "));
  const mixed = await page.evaluate((s) => document.querySelector(`${s} input[data-row="sam"]`).indeterminate === false && document.querySelector(`${s} input[data-row="alex"]`).indeterminate === true, scope);
  expect(mixed, "people grid: a row with some ticked is mixed, a full row is not");
  await page.focus(`${scope} input[data-column="download"]`);
  await page.keyboard.press("Space");
  const col = await page.evaluate((s) => [...document.querySelectorAll(`${s} input[data-right="download"]`)].every((i) => i.checked), scope);
  expect(col, "people grid: the column box ticks the whole column");
  expect(/Can download: ticked for all 4 people/.test(await heard(scope)), "people grid: the whole column is said", await heard(scope));
  expect(/Can download: everyone/.test(await focused()), "people grid: focus stays on the column box", await focused());
  await page.focus(`${scope} input[data-row="jo"]`);
  await page.keyboard.press("Space");
  expect(/Every right ticked for Jo/.test(await heard(scope)), "people grid: the whole row is said", await heard(scope));
  const row = await page.evaluate((s) => getComputedStyle(document.querySelector(`${s} tbody tr`)).display, scope);
  expect(row === "table-row", "people grid: a table at 1280", row);
  await page.setViewportSize({ width: 375, height: 900 });
  const card = await page.evaluate((s) => getComputedStyle(document.querySelector(`${s} tbody tr`)).display, scope);
  expect(card === "block", "people grid: each person is a card at 375", card);
  await page.setViewportSize({ width: 1280, height: 900 });
}

async function settingsFormCheck(scope) {
  const form = `${scope} .settings-form`;
  const groups = await page.evaluate((f) => [...document.querySelectorAll(`${f} section.settings-section`)].map((s) => `${s.dataset.save}:${s.querySelector("h3")?.textContent}`), form);
  expect(groups.join() === "now:Converting video,group:Address,now:Download hours,group:Path mappings", "settings form: each group is a section with its heading and save mode", groups.join());
  const sets = await page.evaluate((f) => [...document.querySelectorAll(`${f} input[type=radio]`)].every((r) => r.closest("fieldset")?.querySelector("legend")), form);
  expect(sets, "settings form: radios sit in a fieldset with a legend");
  // At once: the choice saves, keeps focus, shows the saved note and the restart notice.
  await page.click(`${form} input[value=nvenc]`);
  await page.waitForTimeout(800);
  const now = await page.evaluate((f) => ({ note: !document.querySelector(`${f} [data-group=convert] .saved-note`).hidden, restart: !!document.querySelector(`${f} [data-group=convert] .restart-notice`) }), form);
  expect(now.note && /Nvidia/.test(await focused()), "settings form: a choice saves at once, keeps focus and shows the saved note", `${JSON.stringify(now)} ${await focused()}`);
  expect(now.restart && /Restart needed/.test(await heard(form)), "settings form: needs restart shows the Restart notice and says so", await heard(form));
  await page.click(`${form} input[value=none]`);
  expect(/1 setting hidden/.test(await heard(form)), "settings form: show_if hides the dependent field and says so", await heard(form));
  await page.click(`${form} input[value=vaapi]`);
  await page.waitForTimeout(700);
  // Restart asks first with focus on Cancel; then focus moves to the result.
  await page.click(`${form} .restart-notice .btn--primary`);
  expect(/Cancel/.test(await focused()), "settings form: Restart asks first, with focus on Cancel", await focused());
  await page.keyboard.press("Enter");
  expect(/Restart the example app/.test(await focused()), "settings form: Cancel returns focus to Restart", await focused());
  await page.keyboard.press("Enter");
  await page.click(`${form} .restart-notice__ask .btn--primary`);
  await page.waitForTimeout(800);
  expect(/restarted/.test(await page.evaluate(() => document.activeElement?.textContent || "")), "settings form: after the restart focus moves to the result", await focused());
  // With Save changes: the error summary, then a good save.
  const port = `${form} [data-key=port] input`;
  await page.fill(port, "70000");
  expect(/1 unsaved change/.test(await page.textContent(`${form} [data-group=address] .save-bar`)), "settings form: the save bar counts the changes");
  await page.click(`${form} [data-group=address] button[type=submit]`);
  const summary = await page.evaluate(() => ({ cls: document.activeElement?.className, text: document.activeElement?.textContent }));
  expect(/error-summary/.test(summary.cls) && /Enter port from 1 to 65535/.test(summary.text), "settings form: a failed Save moves focus to the error summary", JSON.stringify(summary));
  await page.fill(port, "8097");
  await page.click(`${form} [data-group=address] button[type=submit]`);
  await page.waitForTimeout(800);
  const good = await page.evaluate((f) => ({ note: !document.querySelector(`${f} [data-group=address] .save-bar .saved-note`).hidden, summary: document.querySelector(`${f} [data-group=address] .error-summary`)?.hidden ?? true }), form);
  expect(good.note && good.summary && /Save changes/.test(await focused()), "settings form: a good Save keeps focus on Save and shows the saved note", `${JSON.stringify(good)} ${await focused()}`);
  await page.click(`${form} [data-group=address] button[type=submit]`);
  expect(/Nothing to save/.test(await heard(form)), "settings form: Save with nothing changed says Nothing to save", await heard(form));
  // Test checks what is on screen.
  await page.fill(`${form} [data-key=server] input`, "http://fail:8096");
  await page.click(`${form} [data-key=server] [data-test-run]`);
  await page.waitForTimeout(800);
  const t = await page.evaluate((f) => ({ link: document.querySelector(`${f} [data-key=server] .tested a`)?.textContent, words: document.querySelector(`${f} [data-key=server] [data-test-run]`).textContent }), form);
  expect(/Change the server address/.test(t.link || "") && /Test Server address/.test(t.words), "settings form: a failed test links to its field and Test keeps its words", JSON.stringify(t));
  await page.click(`${form} [data-group=address] .btn--quiet:has-text("Discard changes")`);
  expect(/discarded/.test(await heard(form)), "settings form: Discard changes is said", await heard(form));
  // The secret saves on its own.
  await page.click(`${form} [data-key=api_key] [data-secret-replace]`);
  await page.keyboard.type("example-secret-value");
  await page.keyboard.press("Enter");
  await page.waitForTimeout(800);
  const said = await heard(form);
  expect(/API key/.test(await focused()) && /Replace/.test(await focused()) && !said.includes("example-secret-value"), "settings form: a secret saves on its own and focus returns to Replace", `${await focused()} / ${said}`);
  // More settings.
  const hidden = await page.evaluate((f) => document.querySelector(`${f} [data-key=tone_map]`).hidden, form);
  await page.click(`${form} [data-more-switch]`);
  const shown = await page.evaluate((f) => !document.querySelector(`${f} [data-key=tone_map]`).hidden, form);
  expect(hidden && shown && /More settings shown: 2/.test(await heard(form)), "settings form: advanced fields wait behind More settings", await heard(form));
}

for (const id of chosen) {
  const part = PARTS[id];
  if (!part) { bad(`no part called ${id}`); continue; }
  const scope = await common(id, part);
  await part.run(scope);
}
await browser.close();
server.close();
console.log(problems.length ? `${problems.length} problems` : "No problems");
process.exit(problems.length ? 1 : 0);
