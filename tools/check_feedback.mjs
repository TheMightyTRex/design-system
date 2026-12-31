// Checks the Feedback button and Snaglist's window on site pages (DASH-1003): axe in five themes and at 175% text, at 1280 and
// 375 px, with the window shut and open; focus goes into the window, Tab stays in it, Escape closes it and focus returns to
// the button; the button does not overlap the header's other parts; reduced motion. Run in the Playwright image:
//   node tools/check_feedback.mjs BASE AXE_FILE [OUT_DIR]      (BASE such as http://127.0.0.1:8796)
import { chromium } from "playwright";
import fs from "node:fs";
const [base, axeFile, out] = process.argv.slice(2);
const AXE = fs.readFileSync(axeFile, "utf8");
const pages = ["index.html", "guides/accessibility.html", "components/menus-and-tabs.html", "resources/get-feedback.html", "search.html"];
const themes = { light: ["light", false], dark: ["dark", false], soft: ["dark", false, "soft"], hc: ["light", true], hcd: ["dark", true] };
const apply = ([m, c, s]) => { const h = document.documentElement; h.setAttribute("data-theme", m); s ? h.setAttribute("data-dark", s) : h.removeAttribute("data-dark"); h.classList.toggle("pref-contrast", c); };
const axeRun = () => axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21aa", "wcag22aa"] }).then((r) => r.violations.map((v) => `${v.id} x${v.nodes.length} ${v.nodes[0].target.join(" ")}`));
const inside = () => { const a = document.activeElement; return a?.tagName === "SNAG-LIST"; };
// The window is a modal dialog: the page behind it is inert, so Tab can only reach the window or the browser's own controls
// (then document.body). Focus on any other page element is a failure.
const onPage = () => { const a = document.activeElement; return !!a && a !== document.body && a.tagName !== "SNAG-LIST"; };
const b = await chromium.launch(); const bad = []; let n = 0;
for (const width of [1280, 375]) {
  const ctx = await b.newContext({ viewport: { width, height: 800 }, reducedMotion: "reduce" });
  const pg = await ctx.newPage();
  for (const p of pages) {
    const r0 = await pg.goto(`${base}/${p}`, { waitUntil: "load" }); if (!r0.ok()) { bad.push(`${p}: HTTP ${r0.status()}`); continue; }
    await pg.addScriptTag({ content: AXE });
    const btn = pg.locator("[data-snag-open]");
    if (!(await btn.isVisible())) { bad.push(`${p} ${width}: Feedback button not visible`); continue; }
    const box = await btn.boundingBox();
    const overlap = await pg.evaluate((bx) => [...document.querySelectorAll(".site-header .icon-btn, .site-header__brand, .site-header__tabs")].filter((e) => !e.matches("[data-snag-open]")).filter((e) => { const r = e.getBoundingClientRect(); return r.width && r.left < bx.x + bx.width && r.right > bx.x && r.top < bx.y + bx.height && r.bottom > bx.y; }).map((e) => e.className), box);
    if (overlap.length) bad.push(`${p} ${width}: button overlaps ${overlap}`);
    if (box.height < 44 || box.width < 44) bad.push(`${p} ${width}: button ${box.width}x${box.height} under 44`);
    for (const text of ["100", "175"]) {
      await pg.evaluate((t) => document.documentElement.classList.toggle("pref-text-175", t === "175"), text);
      const o = await pg.evaluate(() => document.documentElement.scrollWidth - innerWidth); if (o > 1) bad.push(`${p} ${width} ${text}%: sideways scroll ${o}px`);
      for (const [name, t] of Object.entries(themes)) {
        if (width === 375 && !["light", "hcd"].includes(name)) continue;
        if (text === "175" && !["light", "hcd"].includes(name)) continue;
        await pg.evaluate(apply, t);
        for (const v of await pg.evaluate(axeRun)) bad.push(`${p} ${width} ${text}% ${name} closed: ${v}`); n++;
        await btn.click(); await pg.waitForTimeout(300);
        if (!(await pg.evaluate(inside))) bad.push(`${p} ${width} ${text}% ${name}: focus not in the window`);
        for (const v of await pg.evaluate(axeRun)) bad.push(`${p} ${width} ${text}% ${name} open: ${v}`); n++;
        if (out && p === "index.html") await pg.screenshot({ path: `${out}/feedback-${width}-${text}-${name}.png` });
        // Tab stays inside the window, then Escape closes it and focus returns to the button.
        for (let i = 0; i < 25; i++) { await pg.keyboard.press("Tab"); if (await pg.evaluate(onPage)) { bad.push(`${p} ${width} ${name}: Tab reached the page behind the window at stop ${i}`); break; } }
        await pg.keyboard.press("Escape"); await pg.waitForTimeout(300);
        const back = await pg.evaluate(() => document.activeElement?.hasAttribute("data-snag-open"));
        if (!back) bad.push(`${p} ${width} ${name}: focus did not return to the button after Escape`);
        const open = await pg.evaluate(() => { const h = document.querySelector("snag-list"); return !!h?.shadowRoot?.querySelector("dialog[open], [role=dialog]:not([hidden])"); });
        if (open) bad.push(`${p} ${width} ${name}: window still open after Escape`);
      }
    }
    await pg.evaluate(() => document.documentElement.classList.remove("pref-text-175"));
  }
  await ctx.close();
}
console.log(`pages ${pages.length}, axe runs ${n}, problems ${bad.length}`); console.log(bad.join("\n")); await b.close(); process.exit(bad.length ? 1 : 0);
