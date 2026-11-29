# Salem Zealots

Joukkueen tilastot ja markkinointimateriaali.

## Rakenne

- `ottelut/` – yksi JSON-tiedosto per ottelu, nimellä `VVVV-KK-PP-vastustaja.json`.
  - `kokoonpano`: maalivahdit, kenttäpelaajat (numero, nimi tulospalvelun mukaan, `rooli` C/A, tarvittaessa `oikea_sukunimi` jos tulospalvelun nimi on eri) ja toimihenkilöt
  - `ketjut`: hyökkäysketjut pelinumeroina siinä järjestyksessä kuin ne annettiin
  - `puolustusparit` ja `aloittava_maalivahti`: pelinumeroina
  - `tulos`: `null` kunnes ottelu on pelattu, sitten esim. `{ "salem": 4, "vastustaja": 2 }`
  - `maalit` ja `pisteet`: täytetään ottelun jälkeen
- `marketing/kokoonpano/` – ottelupäivän kokoonpanografiikka somea varten (1080x1350 PNG).
  - Renderöinti: `node marketing/kokoonpano/render.js ottelut/<ottelu>.json` (vaatii Playwrightin)
  - Kellonaika ja koti/vieras näkyvät, kun ottelutiedostoon lisätään `"aloitusaika": "19.30"` ja `"koti_vieras": "koti"` tai `"vieras"`
  - Logo: tallenna `marketing/logo.png`, niin se korvaa paikkamerkin
