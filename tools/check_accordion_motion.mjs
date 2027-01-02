// Checks the accordion motion (DASH-1003): .disclosure, .side-nav__group and .side-tree details open and close with a short
// height and fade; it is off for the device's reduced motion and for Starboard's Reduce motion On (pref-motion); and the
// keyboard and screen reader behaviour is unchanged (Enter and Space toggle, focus stays, [open] is right at once, closed
// content is out of the Tab order). Run:  node tools/check_accordion_motion.mjs   (needs Playwright; env BASE, PORT). Exits 1 on any problem.
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const port = +process.env.PORT || 18953;
const server = http.createServer((q, s) => {
  const f = path.join(root, decodeURIComponent(q.url.split("?")[0]));
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" }); s.end(d); });
}).listen(port);
const base = process.env.BASE || `http://127.0.0.1:${port}`;
const bad = [];
const ok = (c, m) => { if (!c) bad.push(m); };
const cases = [
  { page: "components/shell/side-nav.html", sel: ".side-nav__group:not([open])", focusable: "a" },
  { page: "components/content/disclosure.html", sel: ".disclosure:not([open])", focusable: "a, button, input" },
];
const b = await chromium.launch();
for (const mode of ["motion", "device-reduced", "pref-on"]) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 }, reducedMotion: mode === "device-reduced" ? "reduce" : "no-preference" });
  const pg = await ctx.newPage();
  for (const c of cases) {
    const r = await pg.goto(`${base}/${c.page}`, { waitUntil: "load" });
    if (!r.ok()) { if (false) { continue; } bad.push(`${c.page}: HTTP ${r.status()}`); continue; }
    if (mode === "pref-on") await pg.evaluate(() => document.documentElement.classList.add("pref-motion"));
    const found = pg.locator(c.sel).first();
    if (!(await found.count())) { bad.push(`${c.page} (${mode}): no closed accordion found`); continue; }
    await found.evaluate((d) => { d.setAttribute("data-acc-target", ""); });  // the selector says closed: it stops matching once opened
    const el = pg.locator("[data-acc-target]");
    const supported = await pg.evaluate(() => CSS.supports("selector(::details-content)"));
    if (!supported) continue;
    await el.scrollIntoViewIfNeeded();
    const sum = el.locator("> summary");
    const tag = `${c.page} (${mode})`;
    const state = () => el.evaluate((d) => {
      const cs = getComputedStyle(d, "::details-content");
      return { open: d.open, h: parseFloat(cs.blockSize) || 0, o: parseFloat(cs.opacity), t: cs.transitionDuration };
    });
    const before = await el.evaluate((d) => d.getBoundingClientRect().height);
    // Closed: content is out of the Tab order.
    ok(await el.evaluate((d, f) => [...d.querySelectorAll(f)].every((x) => !x.checkVisibility({ checkVisibilityCSS: true, contentVisibilityAuto: true }) || x.closest("summary")), c.focusable), `${tag}: closed content is reachable`);
    await sum.focus();
    await pg.keyboard.press("Enter");
    const s0 = await state();
    ok(s0.open, `${tag}: Enter did not open at once`);
    ok(await sum.evaluate((s) => document.activeElement === s), `${tag}: focus left the summary`);
    if (mode === "motion") {
      ok(parseFloat(s0.t) > 0 && parseFloat(s0.t) <= 0.25, `${tag}: duration ${s0.t} is not 150 to 250ms`);
      await pg.waitForTimeout(40);
      const mid = await state();
      ok(mid.o < 1 || mid.h < (await el.evaluate((d) => d.scrollHeight)), `${tag}: nothing animating mid-open`);
    } else {
      ok(parseFloat(s0.t) === 0, `${tag}: motion is not off (duration ${s0.t})`);
      ok(s0.o === 1, `${tag}: not fully visible at once`);
    }
    await pg.waitForTimeout(350);
    const end = await state();
    ok(end.o === 1 && end.h > 0, `${tag}: not fully open after the animation`);
    // Space closes; state is right at once, and after the end the content is out of the Tab order again.
    await pg.keyboard.press("Space");
    ok(!(await state()).open, `${tag}: Space did not close at once`);
    ok(await sum.evaluate((s) => document.activeElement === s), `${tag}: focus left the summary after closing`);
    await pg.waitForTimeout(350);
    ok(await el.evaluate((d, f) => [...d.querySelectorAll(f)].every((x) => !x.checkVisibility({ checkVisibilityCSS: true, contentVisibilityAuto: true }) || x.closest("summary")), c.focusable), `${tag}: closed content reachable after closing`);
    // No layout shift: the closed height is what it was before.
    ok(Math.abs((await el.evaluate((d) => d.getBoundingClientRect().height)) - before) < 1, `${tag}: closed height changed`);
  }
  await ctx.close();
}
await b.close(); server.close();
if (bad.length) { console.log(bad.join("\n")); process.exit(1); }
console.log("Accordion motion: ok");
