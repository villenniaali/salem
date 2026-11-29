# Salem Zealots

Joukkueen tilastot ja markkinointimateriaali.

## Rakenne

- `ottelut/` – yksi JSON-tiedosto per ottelu, nimellä `VVVV-KK-PP-vastustaja.json`.
  - `kokoonpano`: maalivahdit, kenttäpelaajat (numero, nimi, `rooli` C/A) ja toimihenkilöt
  - `tulos`: `null` kunnes ottelu on pelattu, sitten esim. `{ "salem": 4, "vastustaja": 2 }`
  - `maalit` ja `pisteet`: täytetään ottelun jälkeen
