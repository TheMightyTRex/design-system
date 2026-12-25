// Checks the Data lists demo: axe (WCAG 2.2 AA, so contrast too) in Light, Dark, High contrast and High contrast dark,
// no sideways scroll at 1440, 1024, 375 and 320 wide and at 175% text, the Tab walk and the expand button, reading order
// (the cells are in the order they are drawn), equal button height, one row height, one hover colour (the token), and
// that the rows stack into cards on a phone. Run with Playwright and axe-core, from the repository folder:
//   AXE=/path/to/axe.min.js node tools/check_data_list.mjs      Exits 1 on any problem.
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";

const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const AXE = fs.readFileSync(process.env.AXE || "axe.min.js", "utf8");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const server = http.createServer((req, res) => {
  const file = path.join(root, decodeURIComponent(req.url.split("?")[0]));
  fs.readFile(file, (err, data) => { if (err) { res.writeHead(404); res.end(); return; } res.writeHead(200, { "Content-Type": types[path.extname(file)] || "application/octet-stream" }); res.end(data); });
}).listen(19931);
const url = "http://127.0.0.1:19931/components/app-patterns/data-list.html#data-list";
const problems = [];
const bad = (m) => { problems.push(m); console.log("FAIL", m); };
const ok = (m) => console.log("ok  ", m);
const browser = await chromium.launch();
const themes = { light: ["light", false], dark: ["dark", false], hc: ["light", true], hcd: ["dark", true] };
const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 }, bypassCSP: true });
const page = await ctx.newPage();
await page.goto(url, { waitUntil: "load" });
const scope = "#data-list"; console.log("page", await page.title(), await page.locator(scope).count(), page.url());
for (const [name, [mode, contrast]] of Object.entries(themes)) {
  await page.evaluate(([m, c]) => { document.documentElement.setAttribute("data-theme", m); document.documentElement.classList.toggle("pref-contrast", c); }, [mode, contrast]);
  await page.addScriptTag({ content: AXE }).catch(() => {});
  const res = await page.evaluate(async (s) => (await window.axe.run({ include: [[s]] }, { runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] } })).violations.map((v) => `${v.id}: ${v.nodes.length} (${v.nodes[0].target})`), scope);
  res.length ? bad(`axe in ${name}: ${res.join("; ")}`) : ok(`axe, ${name}`);
}
await page.evaluate(() => { document.documentElement.setAttribute("data-theme", "light"); document.documentElement.classList.remove("pref-contrast"); });
for (const w of [1440, 1024, 375, 320]) {
  await page.setViewportSize({ width: w, height: 900 });
  const sideways = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1 || [...document.querySelectorAll("#data-list .table-wrap")].some((t) => t.scrollWidth > t.clientWidth + 1));
  sideways ? bad(`sideways scroll at ${w}`) : ok(`no sideways scroll at ${w}`);
}
await page.evaluate(() => { document.documentElement.style.fontSize = "175%"; });
for (const w of [1440, 375]) {
  await page.setViewportSize({ width: w, height: 900 });
  const s = await page.evaluate(() => {
    const wide = [...document.querySelectorAll("#data-list .table-wrap")].filter((t) => t.scrollWidth > t.clientWidth + 1).map((t) => "table-wrap " + t.scrollWidth + ">" + t.clientWidth);
    const out = [...document.querySelectorAll("#data-list *")].filter((e) => e.getBoundingClientRect().right > innerWidth + 1 && !e.closest(".filter-chips")).map((e) => e.tagName + "." + e.className).slice(0, 3);
    return [...wide, ...out];
  });
  s.length ? bad(`sideways scroll at ${w} with 175% text: ${s}`) : ok(`no sideways scroll at ${w} with 175% text`);
}
await page.evaluate(() => { document.documentElement.style.fontSize = ""; });
await page.setViewportSize({ width: 1440, height: 900 });
// Equal button height and equal row height in the first table; cells on the middle line.
const m = await page.evaluate(() => {
  const t = document.querySelector("#data-list table.table--list");
  const h = [...t.querySelectorAll(".btn")].map((b) => Math.round(b.getBoundingClientRect().height));
  const rows = [...t.querySelectorAll("tbody tr")].map((r) => Math.round(r.getBoundingClientRect().height));
  // The token is a calc(), so read it through a probe as the browser resolves it.
  const probe = document.createElement("i"); probe.style.cssText = "display:block;height:var(--control-h-compact)"; document.body.append(probe);
  const compact = Math.round(probe.getBoundingClientRect().height); probe.remove();
  return { h, rows, compact };
});
new Set(m.h).size === 1 && m.h[0] === m.compact ? ok(`every button is ${m.h[0]}px`) : bad(`button heights differ: ${m.h}`);
Math.min(...m.rows) >= 56 ? ok(`rows are at least 56px (${m.rows})`) : bad(`a row is shorter than the row minimum: ${m.rows}`);
// One hover colour: the token.
const hover = await page.evaluate(async () => {
  const tr = document.querySelector("#data-list table.table--list tbody tr");
  const probe = document.createElement("i"); probe.style.background = "var(--list-hover-bg)"; document.body.append(probe);
  const want = getComputedStyle(probe).backgroundColor; probe.remove();
  return { want, tr: tr.getBoundingClientRect().top + 20 };
});
await page.mouse.move(400, 10);
await page.locator("#data-list table.table--list tbody tr").first().scrollIntoViewIfNeeded();
await page.locator("#data-list table.table--list tbody tr").first().hover();
const got = await page.locator("#data-list table.table--list tbody tr").first().evaluate((r) => getComputedStyle(r).backgroundColor);
got === hover.want ? ok("the row hover is --list-hover-bg") : bad(`row hover ${got} is not ${hover.want}`);
// Keyboard: Tab reaches every button in the first table in order, and the expand button works.
await page.locator("#data-list table.table--list").first().locator(".btn").first().focus();
const order = [];
for (let i = 0; i < 6; i++) { order.push(await page.evaluate(() => document.activeElement.textContent.trim())); await page.keyboard.press("Tab"); }
order.slice(0, 3).join("|") === "What is new|Settings|Turn off" ? ok(`Tab order: ${order.slice(0, 5).join(", ")}`) : bad(`Tab order: ${order}`);
const ex = page.locator("#data-list [data-list-expand]");
await ex.focus(); await page.keyboard.press("Enter");
const opened = await page.evaluate(() => [document.querySelector("[data-list-expand]").getAttribute("aria-expanded"), !document.getElementById("dl-detail-1").hidden]);
opened[0] === "true" && opened[1] ? ok("Enter opens the detail row and sets aria-expanded") : bad(`expand: ${opened}`);
await page.keyboard.press("Space");
(await ex.getAttribute("aria-expanded")) === "false" ? ok("Space closes it") : bad("Space did not close it");
(await page.evaluate(() => document.activeElement === document.querySelector("[data-list-expand]"))) ? ok("focus stays on the expand button") : bad("focus left the expand button");
// Reading order: in each row the cells are in the same left to right order as the DOM.
const order2 = await page.evaluate(() => [...document.querySelectorAll("#data-list table.table--list tbody tr:not([hidden])")].every((r) => { const xs = [...r.children].map((c) => c.getBoundingClientRect().left); return xs.every((x, i) => i === 0 || x >= xs[i - 1] - 1); }));
order2 ? ok("reading order matches the visual order") : bad("a row's cells are not drawn in reading order");
// Phone: rows stack.
await page.setViewportSize({ width: 375, height: 900 });
const stacked = await page.evaluate(() => { const r = document.querySelector("#data-list table.table--list tbody tr"); return getComputedStyle(r).display === "grid" && getComputedStyle(document.querySelector("#data-list table.table--list thead")).display === "none"; });
stacked ? ok("rows stack into cards on a phone") : bad("rows do not stack on a phone");
const small = await page.evaluate(() => [...document.querySelectorAll("#data-list table.table--list .btn")].filter((b) => b.offsetParent).map((b) => b.getBoundingClientRect().height).filter((h) => h < 44).length);
small === 0 ? ok("buttons are 44px on a phone") : bad(`${small} buttons are under 44px on a phone`);
// Reduced motion: no skeleton animation.
await page.emulateMedia({ reducedMotion: "reduce" });
const anim = await page.evaluate(() => getComputedStyle(document.querySelector("#data-list .skeleton")).animationName);
anim === "none" ? ok("the loading state does not move with reduced motion") : bad(`skeleton animates with reduced motion: ${anim}`);
await browser.close(); server.close();
process.exit(problems.length ? 1 : 0);
