// Renderöi maskotti.svg -> maskotti.png (läpinäkyvä, 2x).
// Käyttö: node marketing/maskotti/render-maskotti.js
const path = require("path");
const { chromium } = require("playwright");
(async () => {
  const selain = await chromium.launch();
  const sivu = await selain.newPage({ viewport: { width: 400, height: 460 }, deviceScaleFactor: 2 });
  await sivu.goto("file://" + path.join(__dirname, "maskotti.svg"));
  await sivu.screenshot({ path: path.join(__dirname, "maskotti.png"), omitBackground: true });
  await selain.close();
  console.log("Tallennettu:", path.join(__dirname, "maskotti.png"));
})();
