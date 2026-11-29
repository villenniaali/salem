// Renderöi ottelupäivän kokoonpanografiikan PNG:ksi (1080x1350).
//
// Käyttö:  node marketing/kokoonpano/render.js ottelut/2026-11-29-pyynikin-pelikaanit.json
// Tulos:   marketing/kokoonpano/2026-11-29-pyynikin-pelikaanit.png
//
// Grafiikka lukee ottelutiedostosta myös kentät `koti_vieras` ("koti"/"vieras")
// ja `aloitusaika` (esim. "19.30"), jos ne on täytetty. Logo otetaan
// tiedostosta marketing/logo.png, jos se on olemassa; muuten näkyy paikkamerkki.
const fs = require("fs");
const path = require("path");
const { chromium } = require("playwright");

(async () => {
  const tiedosto = process.argv[2];
  if (!tiedosto) {
    console.error("Anna ottelutiedosto, esim. ottelut/2026-11-29-pyynikin-pelikaanit.json");
    process.exit(1);
  }
  const ottelu = JSON.parse(fs.readFileSync(tiedosto, "utf8"));
  const logoPolku = path.join(__dirname, "..", "logo.png");
  const asetukset = {
    logo: fs.existsSync(logoPolku)
      ? "data:image/png;base64," + fs.readFileSync(logoPolku).toString("base64")
      : null,
  };

  const selain = await chromium.launch();
  const sivu = await selain.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: 1 });
  await sivu.goto("file://" + path.join(__dirname, "pohja.html"), { waitUntil: "networkidle" });
  await sivu.evaluate(([o, a]) => window.piirra(o, a), [ottelu, asetukset]);
  await sivu.evaluate(() => document.fonts.ready);
  await sivu.waitForTimeout(200);

  const ulos = path.join(__dirname, path.basename(tiedosto, ".json") + ".png");
  await sivu.screenshot({ path: ulos });
  await selain.close();
  console.log("Tallennettu:", ulos);
})();
