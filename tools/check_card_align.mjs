// Card alignment check (the card-alignment rule, 9 December 2026): in every row of a card grid, the action button sits at
// the same place on every card (same distance from the card's foot), and pictures, headings and descriptions start at
// the same height. Measures with getBoundingClientRect at 100% and 150% text and at 375, 800 and 1280 px wide.
// Run with Playwright, from the repository folder:  node tools/check_card_align.mjs
// Env: BASE (default: serves this folder on port 18998), PAGES (comma list, default the gallery, components and patterns
// pages), WIDTHS (default 375,800,1280), SCALES (default 1,1.5), LOGIN_PASSWORD (Starboard: signs in first), TOL (px, 1.5),
// DISPLAY_JSON (Starboard: the Display choices to store, such as {"design":"tiles"}),
// CLICK (a selector pressed once after each page loads, to open a wizard step).
// Exits 1 on any finding.
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
let base = process.env.BASE;
if (!base) {
  const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
  http.createServer((req, res) => {
    const file = path.join(root, decodeURIComponent(req.url.split("?")[0]));
    fs.readFile(file, (err, data) => {
      if (err) { res.writeHead(404); res.end(); return; }
      res.writeHead(200, { "Content-Type": types[path.extname(file)] || "application/octet-stream" });
      res.end(data);
    });
  }).listen(18998);
  base = "http://127.0.0.1:18998";
}
const pages = process.env.PAGES ? process.env.PAGES.split(",") : ["gallery.html", ...["components", "patterns"].flatMap((d) =>
  fs.readdirSync(path.join(root, d), { recursive: true }).filter((f) => f.endsWith(".html") && f !== "index.html").map((f) => `${d}/${f}`))];
const widths = (process.env.WIDTHS || "375,800,1280").split(",").map(Number);
const scales = (process.env.SCALES || "1,1.5").split(",").map(Number);
const tol = Number(process.env.TOL || 1.5);

// Runs in the page: every row of two or more sibling cards that hold an action, and how far apart the parts sit.
function measure(tol) {
  const vis = (e) => { const r = e.getBoundingClientRect(); const s = getComputedStyle(e); return r.width > 4 && r.height > 4 && s.visibility !== "hidden" && s.position !== "absolute" && s.position !== "fixed"; };
  const name = (e) => e.tagName.toLowerCase() + (e.id ? "#" + e.id : "") + [...e.classList].slice(0, 2).map((c) => "." + c).join("");
  const ACTION = "button, a.btn, .btn, input[type=submit]";
  const found = [];
  found.checked = 0;
  const spread = (vals) => Math.max(...vals) - Math.min(...vals);
  const round = (n) => Math.round(n * 10) / 10;
  for (const grid of document.querySelectorAll("body *")) {
    if (!/grid|flex/.test(getComputedStyle(grid).display) || !vis(grid)) continue;
    // Page furniture and gallery demo frames are not rows of cards. .dash-grid is left out on purpose: dashboard cards of
    // different sizes have different heights by design until the owner decides otherwise (9 December 2026).
    if (/(^|\s)(g-demo|g-demo--row|wizard-layout|s-shell|site-header__bar|site-header__actions|tag-input|toolbar__row|option-cards|qr-card|dash-grid)(\s|$)/.test(grid.className)) continue;
    const kids = [...grid.children].filter(vis);
    if (kids.length < 2) continue;
    const rows = new Map();
    for (const k of kids) { const t = Math.round(k.getBoundingClientRect().top / 4); rows.set(t, [...(rows.get(t) || []), k]); }
    for (let row of rows.values()) {
      if (row.length < 2) continue;
      // A row of plain buttons or one-part items is not a row of cards: a card has text besides its button.
      const cardish = (k) => { const c = getComputedStyle(k); return k.children.length >= 2 && (parseFloat(c.borderTopWidth) > 0 || parseFloat(c.borderLeftWidth) > 0 || c.boxShadow !== "none" || c.backgroundColor !== "rgba(0, 0, 0, 0)"); };
      if (row.filter(cardish).length < 2) continue;
      row = row.filter(cardish);
      found.checked++;
      const actions = (k) => [...k.querySelectorAll(ACTION)].filter((b) => vis(b) && !b.closest("[class*=__title]"));
      const withAction = row.filter((k) => actions(k).length);
      const issues = [];
      if (withAction.length === row.length) {
        const feet = row.map((k) => { const b = actions(k).pop().getBoundingClientRect(); return round(k.getBoundingClientRect().bottom - b.bottom); });
        if (spread(feet) > tol) issues.push(`button from foot ${feet.join("/")}`);
        const tops = row.map((k) => Math.round(actions(k)[0].getBoundingClientRect().top));
        if (spread(tops) > tol) issues.push(`button tops ${tops.join("/")}`);
      }
      // The last part of every card (its action, meta or foot strip) ends the same distance from the card's foot.
      const isAction = (k) => k.lastElementChild && k.lastElementChild.matches(".card__actions, .card__meta, .card-foot, .stat__trend");
      const lasts = row.filter(isAction).map((k) => { const l = [...k.children].filter(vis).pop(); return round(k.getBoundingClientRect().bottom - l.getBoundingClientRect().bottom); });
      if (lasts.length > 1 && spread(lasts) > tol) issues.push(`last part from foot ${lasts.join("/")}`);
      const hs = row.map((k) => Math.round(k.getBoundingClientRect().height));
      if (spread(hs) > tol) issues.push(`heights ${hs.join("/")}`);
      const band = (k) => k.firstElementChild && k.firstElementChild.matches(".card-band, .card__top");
      const PARTS = { picture: "img, svg, picture, .cover, canvas, .app-icon, [class*=pic], [class*=thumb]", heading: "h1, h2, h3, h4, h5, h6, [class*=title]", text: "p, [class*=desc]", meta: "[class*=meta], small, .chip, time" };
      if (row.every(band)) { const bs = row.map((k) => Math.round(k.firstElementChild.getBoundingClientRect().height)); if (spread(bs) > tol) issues.push(`band heights ${bs.join("/")}`); }
      for (const [label, sel] of Object.entries(PARTS)) {
        const found1 = row.map((k) => [...k.querySelectorAll(sel)].find((x) => vis(x) && (label !== "picture" || x.getBoundingClientRect().width >= 32) && !x.closest(".card__actions, .card__meta, .card-foot, .stat__trend") && !x.closest(ACTION) && !(band(k) && k.firstElementChild.contains(x))));
        // Cards built differently (a chart card beside a text card) are compared only where the part is the same child of its card.
        const at = (k, e) => e && [...k.children].findIndex((c) => c === e || c.contains(e));
        if (new Set(row.map((k, i) => at(k, found1[i]))).size > 1) continue;
        const offs = found1.map((e, i) => e ? round(e.getBoundingClientRect().top - row[i].getBoundingClientRect().top) : null);
        if (offs.every((o) => o !== null) && spread(offs) > tol) issues.push(`${label} tops ${offs.join("/")}`);
      }
      if (issues.length) found.push({ grid: name(grid), cards: row.length, issues });
    }
  }
  return found;
}

const browser = await chromium.launch();
const all = [];
let checked = 0;
for (const width of widths) for (const scale of scales) {
  const context = await browser.newContext({ viewport: { width, height: 900 } });
  if (process.env.DISPLAY_JSON) await context.addInitScript((v) => { try { localStorage.setItem("starboard.display", v); } catch { /* fine */ } }, process.env.DISPLAY_JSON);
  const page = await context.newPage();
  if (process.env.LOGIN_PASSWORD) {
    await context.addInitScript(() => { try { sessionStorage.setItem("starboard.setup-wizard", JSON.stringify({ opened: true })); } catch { /* fine */ } });
    await page.goto(`${base}/login.html`); await page.fill("input[type=password]", process.env.LOGIN_PASSWORD); await page.keyboard.press("Enter");
    await page.waitForURL(/dashboard|index/);
  }
  for (const p of pages) {
    await page.goto(`${base}/${p}`, { waitUntil: "networkidle" }).catch(() => {});
    await page.evaluate((s) => document.documentElement.style.setProperty("--text-scale", s), scale);
    await page.waitForTimeout(500);
    if (process.env.CLICK) { await page.locator(process.env.CLICK).first().click({ timeout: 2000 }).catch(() => {}); await page.waitForTimeout(1500); }
    const tabs = await page.$$("[role=tab]");
    const rounds = Math.max(1, Math.min(tabs.length, 12));
    for (let i = 0; i < rounds; i++) {
      if (tabs.length) { try { await tabs[i].click({ timeout: 800 }); await page.waitForTimeout(150); } catch { /* hidden tab */ } }
      const got = await page.evaluate(`(() => { const f = (${measure})(${tol}); return { f: [...f], n: f.checked }; })()`);
      checked += got.n;
      for (const x of got.f) all.push({ page: p, width, scale, ...x });
    }
  }
  await context.close();
}
await browser.close();
const seen = new Set();
for (const f of all) {
  const key = `${f.page}|${f.grid}|${f.width}|${f.scale}|${f.issues.join(",")}`;
  if (seen.has(key)) continue;
  seen.add(key);
  console.log(`${f.page} ${f.width}px x${f.scale} ${f.grid} (${f.cards} cards): ${f.issues.join("; ")}`);
}
console.log(`${checked} card rows measured`);
console.log(seen.size ? `${seen.size} card rows out of line` : "Every card row lines up.");
process.exit(seen.size ? 1 : 0);
