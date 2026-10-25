// Renders layout_plan.svg to layout_plan.png with the pre-installed Chromium.
// usage: node render_png.js
const { chromium } = require('playwright');
const path = require('path');
const fs = require('fs');

(async () => {
  const svgPath = path.join(__dirname, 'layout_plan.svg');
  const svg = fs.readFileSync(svgPath, 'utf8');
  const w = parseInt(svg.match(/width="(\d+)"/)[1], 10);
  const h = parseInt(svg.match(/height="(\d+)"/)[1], 10);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1.5 });
  await page.setContent(`<html><body style="margin:0;background:#0f1218">${svg}</body></html>`);
  await page.screenshot({ path: path.join(__dirname, 'layout_plan.png'), fullPage: false });
  await browser.close();
  console.log(`layout_plan.png ${w}x${h} @1.5x`);
})();
