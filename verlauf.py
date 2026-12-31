"""Führt den Preisverlauf neben den Preislisten.

Aufruf nach abruf.py: python verlauf.py <Zielordner>

Stapelbares: stündliche Handelsdaten von Grinding Gear Games, ohne Anmeldung,
https://www.pathofexile.com/developer/docs/reference (Currency Exchange).
Uniques und Tablets: die Angebotspreise aus den Listen von poe.ninja.
Geschrieben wird erst ganz am Ende, ein Abbruch lässt den alten Verlauf also heil.
"""
import json
import os
import sys
import time
import urllib.error
from pathlib import Path

from abruf import BOERSE, PAUSE, TRUHE, dateiname, hole

KURSE = os.environ.get("KURSE_BASIS", "https://web.poecdn.com/api/currency-exchange/poe2")
NAMEN = os.environ.get("NAMEN_URL", "https://repoe-fork.github.io/poe2/base_items.min.json")
STUNDE, TAG = 3600, 86400
STUNDEN_BEHALTEN = 72
ABRUFE = 12        # Kursstunden je Lauf, neue zuerst, der Rest füllt die Vergangenheit auf
FASSUNG = 2        # erhöhen, wenn sich die Berechnung ändert, dann beginnt der Verlauf neu
LEER_ENDE = 6      # so viele leere Stunden am Stück heißt: vor dem Ligastart
DIV, EX, CHAOS = ("Metadata/Items/Currency/" + n for n in
                  ("CurrencyModValues", "CurrencyAddModToRare", "CurrencyRerollRare"))


def lies(datei, sonst):
    try:
        return json.loads(datei.read_text("utf-8"))
    except (OSError, ValueError):
        return sonst


def rund(x):
    return float("%.5g" % x)


def werte(maerkte):
    """Durchschnittspreis in Divine (umsatzstärkster Markt) und gehandelte Menge je Item-ID für eine Stunde."""
    menge = {tuple(m["market_pair"]): m["volume_traded"] for m in maerkte}
    kurs = {DIV: 1.0}
    for b in (EX, CHAOS):
        for paar, v in menge.items():
            if set(paar) == {DIV, b} and v.get(b) and v.get(DIV):
                kurs[b] = v[DIV] / v[b]
    summe = {}
    for paar, v in menge.items():
        if len(paar) != 2:
            continue
        for item, gegen in (paar, paar[::-1]):
            # Die drei Leitwährungen nur gegen Divine rechnen.
            if gegen not in kurs or item == DIV or (item in (EX, CHAOS) and gegen != DIV):
                continue
            if v.get(item) and v.get(gegen):
                summe.setdefault(item, []).append((v[item], v[gegen] * kurs[gegen]))
    # Preis aus dem Markt mit den meisten Stück: billige Items gehen gegen Divine oder Chaos
    # oft zu überhöhten 1:1-Kursen weg und würden den Durchschnitt verzerren.
    return {i: (max(l)[1] / max(l)[0], sum(n for n, _ in l)) for i, l in summe.items()}


def dazu(reihe, zeit, preis, anzahl):
    """Fügt einen Wert ein, gleiche Zeiten werden nach Menge gemittelt."""
    for p in reihe:
        if p[0] == zeit:
            n = p[2] + anzahl
            p[1], p[2] = rund((p[1] * p[2] + preis * anzahl) / n), n
            return
    reihe.append([zeit, rund(preis), anzahl])


def handel(liga, stand, items, jetzt):
    """Holt neue und ältere Kursstunden, items ist nach Item-ID geordnet."""
    letzte = jetzt // STUNDE * STUNDE - STUNDE   # die laufende Stunde gibt es noch nicht
    if "neu" not in stand:
        stand.update(neu=letzte - STUNDE, alt=letzte, leer=0)
    for _ in range(ABRUFE):
        vor = stand["neu"] + STUNDE <= letzte
        if not vor and stand["leer"] >= LEER_ENDE:
            break
        zeit = stand["neu"] + STUNDE if vor else stand["alt"] - STUNDE
        time.sleep(PAUSE)
        try:
            antwort = json.loads(hole("%s/%d" % (KURSE, zeit))[0])
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            if vor:          # noch nicht veröffentlicht
                letzte = stand["neu"]
                continue
            stand["leer"] = LEER_ENDE
            break
        maerkte = [m for m in antwort["markets"] if m["league"] == liga]
        if vor:
            if antwort["next_change_id"] <= zeit:
                letzte = stand["neu"]
                continue
            stand["neu"] = zeit
        else:
            stand["alt"] = zeit
            stand["leer"] = 0 if maerkte else stand["leer"] + 1
        for item, (preis, n) in werte(maerkte).items():
            r = items.setdefault(item, {"stunden": [], "tage": []})
            if zeit > jetzt - STUNDEN_BEHALTEN * STUNDE:
                dazu(r["stunden"], zeit, preis, n)
            dazu(r["tage"], zeit // TAG * TAG, preis, n)
        print("Kurse", zeit, len(maerkte), "Märkte")


def angebote(liste, items, jetzt):
    """Hängt die aktuellen Angebotspreise an, der Tageswert ist der letzte des Tages."""
    zeit, tag = jetzt // STUNDE * STUNDE, jetzt // TAG * TAG
    billig = {}
    for z in liste["lines"]:
        if z.get("name") and z.get("primaryValue") is not None:
            k = z["name"] + "|" + (z.get("baseType") or "")
            if k not in billig or z["primaryValue"] < billig[k]["primaryValue"]:
                billig[k] = z
    for k, z in billig.items():
        preis, n = z["primaryValue"], z.get("listingCount") or 0
        if k not in items:
            # poe.ninja nennt die letzten 7 Tage in Prozent, daraus die Vortage zurückrechnen.
            trend = (z.get("sparkLine") or {}).get("data") or []
            tage = []
            if trend and trend[-1] is not None and trend[-1] > -100:
                for i, d in enumerate(trend[:-1]):
                    if d is not None:
                        tage.append([tag - (len(trend) - 1 - i) * TAG,
                                     rund(preis * (100 + d) / (100 + trend[-1])), None])
            items[k] = {"stunden": [], "tage": tage}
        for reihe, t in ((items[k]["stunden"], zeit), (items[k]["tage"], tag)):
            reihe[:] = [p for p in reihe if p[0] != t] + [[t, rund(preis), n]]


def main(ziel):
    jetzt = int(time.time())
    liga = json.loads((ziel / "stand.json").read_text("utf-8"))["liga"]
    datei = {t: "verlauf-" + dateiname(liga, t)[len("preis-"):] for t in BOERSE + TRUHE + ["Weitere"]}
    stand = lies(ziel / "verlauf-stand.json", {})
    if stand.get("liga") != liga or stand.get("fassung") != FASSUNG:
        stand = {"liga": liga, "fassung": FASSUNG, "namen": {}, "ohne_namen": [], "namen_zeit": 0}
    neu = "neu" not in stand

    alt = {t: {} if neu else lies(ziel / f, {}).get("items", {}) for t, f in datei.items()}
    preise = {t: lies(ziel / dateiname(liga, t), {"lines": [], "items": []}) for t in BOERSE + TRUHE}

    # Stapelbares: erst nach Item-ID sammeln, dann über den Namen auf die Typen verteilen.
    namen, fehler = stand["namen"], None
    frisch = {}
    try:
        handel(liga, stand, frisch, jetzt)
    except (OSError, ValueError, KeyError) as e:
        # Bereits gelesene Stunden bleiben gültig, der nächste Lauf macht dort weiter.
        fehler = e
        print("FEHLER Kurse:", e)
    if jetzt - stand["namen_zeit"] > TAG:
        stand["ohne_namen"] = []     # einmal am Tag auch die Unbekannten neu nachsehen
    if any(i not in namen and i not in stand["ohne_namen"] for i in frisch):
        try:
            basen = json.loads(hole(NAMEN)[0])
        except (OSError, ValueError) as e:
            print("FEHLER Namen:", e)
            return 1     # nichts speichern, sonst gingen die Stunden dieser Items verloren
        namen.update({i: basen[i]["name"] for i in frisch if basen.get(i, {}).get("name")})
        stand["ohne_namen"] = [i for i in frisch if i not in namen]
        stand["namen_zeit"] = jetzt
    typ_von = {i["name"]: t for t in BOERSE for i in preise[t].get("items", [])}
    for i, r in frisch.items():
        name = namen.get(i)
        if not name:
            continue
        typ = typ_von.get(name) or next((t for t in alt if name in alt[t]), "Weitere")
        if typ != "Weitere" and name in alt["Weitere"]:
            alt[typ].setdefault(name, alt["Weitere"].pop(name))
        ziel_r = alt[typ].setdefault(name, {"stunden": [], "tage": []})
        for art in ("stunden", "tage"):
            for p in r[art]:
                dazu(ziel_r[art], *p)

    for t in TRUHE:
        angebote(preise[t], alt[t], jetzt)

    grenze = jetzt - STUNDEN_BEHALTEN * STUNDE
    for t, f in datei.items():
        for r in alt[t].values():
            r["stunden"] = sorted(p for p in r["stunden"] if p[0] > grenze)
            r["tage"].sort(key=lambda p: p[0])
        aus = {"cc_zeit": jetzt, "einheit": "divine", "art": "angebot" if t in TRUHE else "handel",
               "items": alt[t]}
        (ziel / f).write_text(json.dumps(aus, ensure_ascii=False, separators=(",", ":")), "utf-8")
    for f in ziel.glob("verlauf-*.json"):
        if f.name not in datei.values() and f.name != "verlauf-stand.json":
            f.unlink()
    (ziel / "verlauf-stand.json").write_text(json.dumps(stand, ensure_ascii=False), "utf-8")
    print("Kurse von", stand.get("alt"), "bis", stand.get("neu"))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
