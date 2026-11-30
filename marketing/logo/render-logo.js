// Renderöi logo.svg -> logo.png (läpinäkyvä tausta, 2x) ja kopioi sen marketing/logo.png:ksi.
// Käyttö: node marketing/logo/render-logo.js
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");
(async () => {
  const svg = fs.readFileSync(path.join(__dirname, "logo.svg"), "utf8");
  const html = `<!doctype html><html><head>
    <link href="https://fonts.googleapis.com/css2?family=Bebas+Neue&display=swap" rel="stylesheet">
    <style>html,body{margin:0;background:transparent}svg{display:block}</style></head><body>${svg}</body></html>`;
  const selain = await chromium.launch();
  const sivu = await selain.newPage({ viewport: { width: 640, height: 440 }, deviceScaleFactor: 2 });
  await sivu.setContent(html, { waitUntil: "networkidle" });
  await sivu.evaluate(() => document.fonts.ready);
  const ulos = path.join(__dirname, "logo.png");
  await sivu.locator("svg").screenshot({ path: ulos, omitBackground: true });
  await selain.close();
  fs.copyFileSync(ulos, path.join(__dirname, "..", "logo.png"));
  console.log("Tallennettu:", ulos);
})();
