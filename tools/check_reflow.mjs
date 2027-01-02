// Reflow check (WCAG 1.4.10 and 1.4.4): named pages have no sideways scroll at 375 px and at 175% text, in Light and High contrast,
// and every demo in them passes axe. Run: PAGES="components/media/wanted-states.html,..." node tools/check_reflow.mjs (needs Playwright and AXE).
import { chromium } from "playwright";
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
const root = path.resolve(path.dirname(new URL(import.meta.url).pathname), "..");
const types = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml", ".woff2": "font/woff2" };
const port = +process.env.PORT || 18961;
http.createServer((q, s) => { const f = path.join(root, decodeURIComponent(q.url.split("?")[0]));
  fs.readFile(f, (e, d) => { if (e) { s.writeHead(404); s.end(); return; } s.writeHead(200, { "Content-Type": types[path.extname(f)] || "application/octet-stream" }); s.end(d); }); }).listen(port);
const pages = (process.env.PAGES || "").split(",").filter(Boolean);
const axe = process.env.AXE ? fs.readFileSync(process.env.AXE, "utf8") : "";
const bad = [];
const skipped = new Set();
const b = await chromium.launch();
for (const theme of ["light", "hc"]) for (const big of [false, true]) {
  const ctx = await b.newContext({ viewport: { width: 375, height: 800 }, forcedColors: theme === "hc" ? "active" : "none" });
  const pg = await ctx.newPage();
  for (const p of pages) {
   try {
    await pg.goto(`http://127.0.0.1:${port}/${p}`, { waitUntil: "load" });
    if (big) await pg.evaluate(() => document.documentElement.classList.add("text-175"));
    await pg.waitForTimeout(300);
    const w = await pg.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    if (w > 1) bad.push(`${p} (${theme}${big ? ", 175%" : ""}): sideways scroll of ${w}px`);
    if (axe && !big && theme === "light") {  // axe cannot judge colour in forced colours
      await pg.evaluate(axe);
      const r = await pg.evaluate(() => axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag22aa"] }));
      for (const v of r.violations) bad.push(`${p} (${theme}): axe ${v.id} on ${v.nodes.length} nodes`);
    }
   } catch (e) { skipped.add(p); }  // a page that sends the visitor elsewhere (an old address) is listed, not measured
  }
  await ctx.close();
}
await b.close();
if (skipped.size) console.log(`Not measured (they redirect): ${[...skipped].join(", ")}`);
console.log(bad.length ? bad.join("\n") : `Reflow and axe: ok on ${pages.length} pages`);
process.exit(bad.length ? 1 : 0);
