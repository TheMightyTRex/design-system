// Checks the design system site's own menu (side menu, header, page topics): on every page of the site: axe (WCAG 2.2 AA) in
// Light and Dark at 1280 and at 375 (and at 175% text), one main and the skip link first, the current page marked in the
// side menu, the Tab walk, the phone drawer (focus in, trapped, Escape closes and focus returns), the fold choice kept, and
// every menu link resolving. Run with Playwright and axe-core:  AXE=/path/axe.min.js node tools/check_site_menu.mjs
// Env: BASE (default: serves this folder on PORT, default 18951), PAGES (comma list, default every page). Exits 1 on any problem.
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const AXE = fs.readFileSync(process.env.AXE, "utf8");
let base = process.env.BASE, server;
if (!base) {
  const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
  server = http.createServer((q, s) => {
    const f = path.join(root, decodeURIComponent(q.url.split("?")[0]));
    fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" }); s.end(d); });
  }).listen(+process.env.PORT || 18951); base = `http://127.0.0.1:${+process.env.PORT || 18951}`;
}
const skip = (f) => /\/content\/|demo-pictures/.test(f);
const walk = (d) => fs.readdirSync(path.join(root, d), { withFileTypes: true }).flatMap((e) => e.isDirectory() ? (e.name === "archive" || e.name === "content" || e.name === "demo-pictures" ? [] : walk(path.join(d, e.name))) : e.name.endsWith(".html") && !e.name.endsWith(".src.html") && !skip(path.join(d, e.name)) ? [path.join(d, e.name)] : []);
const pages = process.env.PAGES ? process.env.PAGES.split(",") : [...new Set(["index.html", "search.html", ...["components", "patterns", "foundations", "guides", "resources"].flatMap(walk), "areas/index.html", "areas/index-starboard.html", "areas/archive/storyarr/index-storyarr.html"])];
const bad = [];
const b = await chromium.launch();
let n = 0;
for (const width of [1280, 375]) {
  const ctx = await b.newContext({ viewport: { width, height: 900 }, bypassCSP: true });
  const pg = await ctx.newPage();
  for (const p of pages) {
    const r0 = await pg.goto(`${base}/${p}`, { waitUntil: "load" });
    if (!r0.ok()) { bad.push(`${p}: HTTP ${r0.status()}`); continue; }
    await pg.addScriptTag({ content: AXE });
    const s = await pg.evaluate((p) => ({
      mains: document.querySelectorAll("main").length,
      skip: document.querySelector("a.skip-link")?.getAttribute("href"),
      navs: [...document.querySelectorAll("nav")].filter((n) => !n.getAttribute("aria-label") && !n.getAttribute("aria-labelledby")).length,
      current: document.querySelectorAll("#site-nav a[aria-current='page']").length,
      oldMenu: [...document.querySelectorAll(".s-nav, .phone-menu, .site-header .tabs[aria-label='Main']")].filter((e) => !e.closest("main")).length,
      open: !!document.querySelector("#site-nav details[open]") || p === "index.html" || p === "search.html",
      sideNavs: document.querySelectorAll("#site-nav").length,
    }), p);
    if (s.mains !== 1) bad.push(`${p}: ${s.mains} main landmarks`);
    if (s.skip !== "#main") bad.push(`${p}: skip link ${s.skip}`);
    if (s.navs) bad.push(`${p}: ${s.navs} nav without a name`);
    if (s.sideNavs !== 1) bad.push(`${p}: ${s.sideNavs} site menus`);
    if (s.oldMenu) bad.push(`${p}: an old menu part is still there`);
    if (!s.open) bad.push(`${p}: the group of this page is not open`);
    if (!["index.html", "search.html"].includes(p) && !p.startsWith("areas/") && s.current !== 1) bad.push(`${p}: ${s.current} current pages in the side menu`);
    for (const [theme, text] of width === 1280 ? [["light", 100], ["dark", 100], ["light", 175]] : [["light", 100], ["dark", 100], ["light", 175]]) {
      await pg.evaluate(([t, x]) => { document.documentElement.setAttribute("data-theme", t); document.documentElement.classList.toggle("pref-text-175", x === 175); }, [theme, text]);
      const v = await pg.evaluate(async () => (await axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] })).violations.map((x) => `${x.id} x${x.nodes.length} ${x.nodes[0].target.join(" ")}`));
      n++; for (const x of v) bad.push(`${p} ${width} ${text}% ${theme}: ${x}`);
    }
    if (width === 375) { const o = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth); if (o > 1) bad.push(`${p} 375: sideways scroll ${o}px`); }
  }
  if (process.env.AXE_ONLY) { await ctx.close(); continue; }
  // The Tab walk, fold and drawer on one page of each kind.
  for (const p of ["components/shell/side-nav.html", "guides/accessibility.html", "areas/index-starboard.html"]) {
    await pg.goto(`${base}/${p}`, { waitUntil: "load" });
    await pg.evaluate(() => { document.documentElement.setAttribute("data-theme", "light"); document.documentElement.classList.remove("pref-text-175"); });
    const stops = [];
    await pg.keyboard.press("Tab");
    const first = await pg.evaluate(() => document.activeElement.className);
    if (!first.includes("skip-link")) bad.push(`${p} ${width}: first Tab stop is ${first}`);
    for (let i = 0; i < 60; i++) { await pg.keyboard.press("Tab"); stops.push(await pg.evaluate(() => { const e = document.activeElement; const r = e.getBoundingClientRect(); return `${e.closest("#site-nav") ? "menu" : e.closest("header") ? "header" : e.closest("main") ? "main" : "other"}:${(e.getAttribute("aria-label") || e.textContent || e.className).trim().slice(0, 20)}@${Math.round(r.top)}`; })); }
    const order = stops.map((s) => s.split(":")[0]);
    const at = (k) => order.indexOf(k);
    if (width === 1280 && !(at("menu") < at("header") && at("header") < at("main"))) bad.push(`${p}: reading order is not menu, header, page (${order.slice(0, 30).join(",")})`);
    if (width === 1280) {
      const fold = pg.locator("[data-side-nav-fold]").first();
      await fold.click();
      if (!(await pg.evaluate(() => document.documentElement.classList.contains("side-nav-folded")))) bad.push(`${p}: fold did not fold`);
      await pg.reload({ waitUntil: "load" });
      if (!(await pg.evaluate(() => document.documentElement.classList.contains("side-nav-folded")))) bad.push(`${p}: the fold choice was not kept`);
      await pg.locator("[data-side-nav-fold]").first().click();
      if (!(await pg.evaluate(() => document.activeElement.hasAttribute("data-side-nav-fold")))) bad.push(`${p}: focus left the fold button after pressing it`);
    } else {
      const open = pg.locator("[data-side-nav-open]");
      await open.click(); await pg.waitForTimeout(400);
      const f = await pg.evaluate(() => ({ in: !!document.activeElement.closest("#site-nav"), id: document.activeElement.id, expanded: document.querySelector("[data-side-nav-open]").getAttribute("aria-expanded") }));
      if (!f.in || f.id !== "site-search" || f.expanded !== "true") bad.push(`${p} drawer: focus ${JSON.stringify(f)}`);
      for (let i = 0; i < 80; i++) { await pg.keyboard.press("Tab"); if (!(await pg.evaluate(() => !!document.activeElement.closest("#site-nav")))) { bad.push(`${p} drawer: Tab left the drawer`); break; } }
      await pg.keyboard.press("Escape"); await pg.waitForTimeout(300);
      const g = await pg.evaluate(() => ({ back: document.activeElement.hasAttribute("data-side-nav-open"), open: document.documentElement.classList.contains("side-nav-open") }));
      if (!g.back || g.open) bad.push(`${p} drawer: Escape ${JSON.stringify(g)}`);
    }
    if (width === 1280 && p === "components/shell/side-nav.html") console.log("Tab order, first stops:", stops.slice(0, 14).join(" | "));
  }
  // Topic tabs: a link goes to its section and is marked current.
  if (width === 1280) {
    await pg.goto(`${base}/guides/accessibility.html`, { waitUntil: "load" });
    const t = pg.locator(".site-header__tabs .tabs__tab").nth(2); const href = await t.getAttribute("href");
    await t.click(); await pg.waitForTimeout(400);
    const cur = await pg.evaluate(() => document.querySelector(".site-header__tabs [aria-current]")?.getAttribute("href"));
    if (cur !== href) bad.push(`topic tab ${href}: current is ${cur}`);
    // Every link in the menu resolves.
    const links = await pg.evaluate(() => [...document.querySelectorAll("#site-nav a[href]")].map((a) => a.href));
    for (const l of links) { const r = await ctx.request.get(l); if (!r.ok()) bad.push(`menu link ${l}: ${r.status()}`); }
  }
  await ctx.close();
}
await b.close(); server?.close();
console.log(`${pages.length} pages, ${n} axe runs`);
if (bad.length) { console.log(bad.slice(0, 80).join("\n")); console.log(`${bad.length} problems`); process.exit(1); }
console.log("Site menu check: no problems");
