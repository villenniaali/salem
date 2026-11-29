# Salem Zealots

Joukkueen tilastot ja markkinointimateriaali.

## Rakenne

- `ottelut/` – yksi JSON-tiedosto per ottelu, nimellä `VVVV-KK-PP-vastustaja.json`.
  - `kokoonpano`: maalivahdit, kenttäpelaajat (numero, nimi tulospalvelun mukaan, `rooli` C/A, tarvittaessa `oikea_sukunimi` jos tulospalvelun nimi on eri) ja toimihenkilöt
  - `ketjut`: hyökkäysketjut pelinumeroina siinä järjestyksessä kuin ne annettiin
  - `puolustusparit` ja `aloittava_maalivahti`: pelinumeroina
  - `tulos`: `null` kunnes ottelu on pelattu, sitten esim. `{ "salem": 4, "vastustaja": 2 }`
  - `maalit` ja `pisteet`: täytetään ottelun jälkeen
