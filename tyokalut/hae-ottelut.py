#!/usr/bin/env python3
"""Hakee Salem Zealotsin pelatut ottelut tulospalvelu.leijonat.fi:stä ja
lisää puuttuvat ottelut tiedostoon data/tilastot.js.

Käyttö (repon juuresta):
    python3 tyokalut/hae-ottelut.py             # näyttää puuttuvat ottelut
    python3 tyokalut/hae-ottelut.py --kirjoita  # lisää ne tilastot.js:ään
    python3 tyokalut/hae-ottelut.py --ottelu 2731002   # tulostaa yhden ottelun

Ottelu tunnistetaan lisätyksi, jos sen ottelunumero ("ott.nr 2731002") löytyy
tilastot.js:stä. Pelaajat yhdistetään kauden pelaaja-id:ihin sukunimen (ja
tarvittaessa etunimen) perusteella. Tuntematon pelaaja jää riville TODO-merkinnällä.
Vain Python 3:n vakiokirjasto tarvitaan.
"""

import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

PERUS = "https://tulospalvelu.leijonat.fi"
KAUSI = 2027  # talvisarja 2026–27
LOHKO = 1538  # Harrastesarja 4 lohko 1
SALEM = 1368623061
TIEDOSTO = Path(__file__).resolve().parent.parent / "data" / "tilastot.js"

# Tulospalvelun nimi -> kauden pelaaja-id, kun sukunimi ei riitä.
ALIAKSET = {
    "SYVÄNEN Jesse": "jesse",  # oikealta nimeltään Jesse Ramsten
    "SAINIO Ville-Matti": "sainio",
    "BEZEK Christopher": "chris",
}


def hae(polku):
    pyynto = urllib.request.Request(PERUS + polku, headers={"accept": "application/json"})
    with urllib.request.urlopen(pyynto, timeout=60) as vastaus:
        return json.load(vastaus)


def aika(sekunnit):
    return "%02d:%02d" % (sekunnit // 60, sekunnit % 60)


def nimi_etu_suku(tp_nimi):
    """'NIEMI-KORPI Sami' -> 'Sami Niemi-Korpi'."""
    osat = tp_nimi.strip().split(" ")
    etu = osat[-1]
    suku = " ".join(osat[:-1])
    suku = "-".join(o.capitalize() for o in suku.split("-"))
    suku = " ".join(o[:1].upper() + o[1:] for o in suku.split(" "))
    return f"{etu} {suku}".strip()


def js(arvo):
    return json.dumps(arvo, ensure_ascii=False, separators=(", ", ": "))


def lue_kauden_pelaajat(teksti):
    """Palauttaa ensimmäisen kauden pelaajat: [(id, numero, nimi)]."""
    alku = teksti.index("pelaajat: [")
    loppu = teksti.index("],", alku)
    pelaajat = []
    for m in re.finditer(r'\{ id: "([^"]+)",(?: numero: (\d+),)? nimi: "([^"]+)"', teksti[alku:loppu]):
        pelaajat.append((m.group(1), int(m.group(2)) if m.group(2) else None, m.group(3)))
    return pelaajat


class Tunnistin:
    def __init__(self, pelaajat):
        self.pelaajat = pelaajat
        self.numerot = {pid: nro for pid, nro, _ in pelaajat}

    def __call__(self, tp_nimi):
        if tp_nimi in ALIAKSET:
            return ALIAKSET[tp_nimi]
        etu, suku = nimi_etu_suku(tp_nimi).split(" ", 1)
        osumat = [p for p in self.pelaajat if p[2].lower().endswith(" " + suku.lower())]
        if len(osumat) > 1:
            osumat = [p for p in osumat if p[2].lower().startswith(etu.lower())]
        if len(osumat) == 1:
            return osumat[0][0]
        return None


def ottelu_js(peli_id, tunnista):
    raportti = hae(f"/gamereport/getgamereportdata?gameid={peli_id}&season={KAUSI}")
    kokoonpanot = hae(f"/game/helpers/getrosters?gameid={peli_id}&season={KAUSI}")
    peli = raportti["GamesUpdate"][0]
    koti = peli["HomeTeam"]["Id"] == SALEM
    oma, vas = (peli["HomeTeam"], peli["AwayTeam"]) if koti else (peli["AwayTeam"], peli["HomeTeam"])
    puuttuu = []

    def pid(tp_nimi):
        tunnus = tunnista(tp_nimi)
        if tunnus is None:
            puuttuu.append(tp_nimi)
            return f"TODO {tp_nimi}"
        return tunnus

    # Pelanneet ja poikkeavat pelinumerot
    rosteri = kokoonpanot["HomeTeamGameRoster" if koti else "AwayTeamGameRoster"]["Players"]
    pelanneet, numerohuomiot = [], []
    for p in sorted(rosteri, key=lambda p: int(p.get("JerseyNr") or 0)):
        tunnus = pid(f"{p['LastName']} {p['FirstName']}")
        pelanneet.append(tunnus)
        vakio = tunnista.numerot.get(tunnus)
        if vakio is not None and p.get("JerseyNr") is not None and int(p["JerseyNr"]) != vakio:
            numerohuomiot.append(f"{nimi_etu_suku(p['LastName'] + ' ' + p['FirstName']).split(' ')[0]} #{p['JerseyNr']}")

    maalit, vas_maalit, jaahyt, vas_jaahyt = [], [], [], []
    for e in raportti["GameLogsUpdate"]:
        oma_tapahtuma = e["TeamId"] == SALEM
        if e["Type"] == "Goal":
            erikois = (e.get("GoalType") or e.get("GoalSpecialTypeFI") or "").strip().upper()
            syottajat = [e[k] for k in ("FirstAssistName", "SecondAssistName") if (e.get(k) or "").strip()]
            if oma_tapahtuma:
                rivi = f'{{ aika: "{aika(e["GameTime"])}", maali: {js(pid(e["ScorerName"]))}, syotot: {js([pid(s) for s in syottajat])}'
                rivi += f', erikois: "{erikois}" }}' if erikois else " }"
                maalit.append(rivi)
            else:
                rivi = f'{{ aika: "{aika(e["GameTime"])}", maali: {js(nimi_etu_suku(e["ScorerName"]))}, syotot: {js([nimi_etu_suku(s) for s in syottajat])}'
                rivi += f', erikois: "{erikois}" }}' if erikois else " }"
                vas_maalit.append(rivi)
        elif e["Type"] == "Penalty":
            syy = e.get("PenaltyReasonsAbbreviation") or ""
            nimi = (e.get("Name") or "").strip()
            minuutit = e.get("PenaltyMinutesNumber") or 0
            if oma_tapahtuma:
                if nimi:
                    jaahyt.append(f'{{ pelaaja: {js(pid(nimi))}, min: {minuutit}, aika: "{aika(e["GameTime"])}", syy: "{syy}" }}')
                else:
                    jaahyt.append(f'{{ min: {minuutit}, aika: "{aika(e["GameTime"])}", syy: "{syy}" }} /* joukkuerangaistus */')
            else:
                osa = f'pelaaja: {js(nimi_etu_suku(nimi))}, ' if nimi else ""
                vas_jaahyt.append(f'{{ aika: "{aika(e["GameTime"])}", {osa}min: {minuutit}, syy: "{syy}" }}')

    # Erät: viimeinen alkio on koko ottelun summa.
    yhteenveto = raportti["PeriodSummary"]
    erat = []
    for rivi in yhteenveto["PeriodGoals"][:-1]:
        k, v = (int(x) for x in rivi["Goals"].split("-"))
        erat.append([k, v] if koti else [v, k])

    maalivahdit, vas_mv = [], None
    for joukkue in raportti["GoalkeeperSummary"]:
        on_oma = joukkue["TeamName"] == "Salem Zealots"
        for mv in joukkue["TeamGoalkeepers"]:
            torj = {t["Period"]: t["Saves"] for t in mv["GkSaves"]}
            eratorj = [torj[k] for k in sorted(torj) if k != 0]
            yht = torj.get(0, sum(eratorj))
            if on_oma:
                maalivahdit.append(
                    f'{{ pelaaja: {js(pid(mv["GkName"]))}, torjunnat: {yht}, paastetyt: {vas["Goals"]}, erat: {js(eratorj)} }}'
                )
            else:
                vas_mv = f'{{ nimi: {js(nimi_etu_suku(mv["GkName"]))}, torjunnat: {yht}, erat: {js(eratorj)} }}'
    if len(maalivahdit) > 1:
        puuttuu.append("useampi maalivahti: tarkista päästetyt maalit")

    pv, kk, vv = peli["StartDate"].split(".")
    jatkoaika = int(peli.get("FinishedType") or 1) != 1
    kommentti = f"Ott.nr {peli_id}."
    if numerohuomiot:
        kommentti += " Pöytäkirjassa " + ", ".join(numerohuomiot) + "."
    if jatkoaika:
        kommentti += " TODO tarkista jatkoaika/voittolaukaukset."

    s = " " * 8
    t = s + "  "
    u = t + "  "
    osat = [
        f"{s}{{",
        f'{t}pvm: "{vv}-{kk}-{pv}",',
        f"{t}vastustaja: {js(vas['Name'])},",
        f"{t}koti: {'true' if koti else 'false'},",
        f"{t}omat: {oma['Goals']},",
        f"{t}vastustajan: {vas['Goals']},",
        f"{t}jatkoaika: {'true' if jatkoaika else 'false'},",
        f"{t}// {kommentti}",
        f"{t}paikka: {js(peli['Arena'])},",
    ]
    if peli.get("Spectators"):
        osat.append(f"{t}yleiso: {peli['Spectators']},")
    osat.append(f"{t}erat: {js(erat)}, // omat–vastustajan erittäin")
    osat.append(f"{t}pelanneet: {js(pelanneet)},")

    def lista(nimi, rivit):
        if not rivit:
            return [f"{t}{nimi}: [],"]
        return [f"{t}{nimi}: ["] + [f"{u}{r}," for r in rivit] + [f"{t}],"]

    osat += lista("maalit", maalit)
    osat += lista("vastustajanMaalit", vas_maalit)
    osat.append(f"{t}jaahyt: [{', '.join(jaahyt)}],")
    osat += lista("vastustajanJaahyt", vas_jaahyt)
    osat.append(f"{t}maalivahdit: [{', '.join(maalivahdit)}],")
    if vas_mv:
        osat.append(f"{t}vastustajanMaalivahti: {vas_mv},")
    osat.append(f"{s}}},")
    return "\n".join(osat), puuttuu


def salemin_pelatut_ottelut():
    data = hae(
        f"/helpers/getgames?dwl=0&season={KAUSI}&subSerieId={LOHKO}&teamid=0&districtid=0"
        "&gamedays=-1&dog=2026-09-01&levelid=-1"
    )
    pelit = data[0]["Games"] if isinstance(data, list) else data
    return [
        p for p in pelit
        if SALEM in (p.get("HomeTeam"), p.get("AwayTeam"))
        or "Salem Zealots" in (p.get("HomeTeamAbbrv"), p.get("AwayTeamAbbrv"))
        if int(p.get("GameStatus") or 0) == 2  # 2 = päättynyt
    ]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--kirjoita", action="store_true", help="lisää puuttuvat ottelut tilastot.js:ään")
    ap.add_argument("--ottelu", type=int, help="tulosta vain tämä ottelu (ottelunumero)")
    args = ap.parse_args()

    teksti = TIEDOSTO.read_text(encoding="utf-8")
    tunnista = Tunnistin(lue_kauden_pelaajat(teksti))

    if args.ottelu:
        lohko, puuttuu = ottelu_js(args.ottelu, tunnista)
        print(lohko)
        for p in puuttuu:
            print(f"HUOM: {p}", file=sys.stderr)
        return

    uudet = [p for p in salemin_pelatut_ottelut() if f"ott.nr {p['GameID']}" not in teksti.lower()]
    if not uudet:
        print("Kaikki pelatut ottelut ovat jo tilastoissa.")
        return

    lohkot, huomiot = [], []
    for p in uudet:
        lohko, puuttuu = ottelu_js(p["GameID"], tunnista)
        lohkot.append(lohko)
        huomiot += [f"{p['GameID']}: {x}" for x in puuttuu]
        print(f"Uusi ottelu {p['GameDate']} {p['HomeTeamAbbrv']} {p['HomeGoals']}–{p['AwayGoals']} {p['AwayTeamAbbrv']} ({p['GameID']})")

    if args.kirjoita:
        # Lisätään ensimmäisen kauden ottelulistan loppuun.
        alku = teksti.index("ottelut: [")
        loppu = teksti.index("\n      ],", alku)
        teksti = teksti[:loppu] + "\n" + "\n".join(lohkot) + teksti[loppu:]
        TIEDOSTO.write_text(teksti, encoding="utf-8")
        print(f"Lisätty {len(lohkot)} ottelu(a) tiedostoon {TIEDOSTO.name}.")
    else:
        print("\n".join(lohkot))
        print("\n(Lisää tiedostoon ajamalla --kirjoita)")
    for h in huomiot:
        print(f"HUOM: {h}", file=sys.stderr)


if __name__ == "__main__":
    main()
