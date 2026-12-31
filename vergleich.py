"""Legt Vergleichspreise aus einer zweiten Quelle neben die Preislisten.

Aufruf nach verlauf.py: python vergleich.py <Zielordner>

Stapelbares: Durchschnitt der letzten Handelsstunden von GGG, aus den Verlaufsdateien.
Uniques: POE2 Scout, eine einzige Abfrage, https://github.com/poe2scout/poe2scout
"""
import json
import os
import re
import sys
import time
import urllib.parse
from pathlib import Path

from abruf import hole
from verlauf import lies, rund

SCOUT = os.environ.get("SCOUT_BASIS", "https://api.poe2scout.com")
STUNDEN = 6


def handel(ziel, jetzt):
    aus = {}
    for f in ziel.glob("verlauf-*.json"):
        d = lies(f, {})
        if d.get("art") != "handel":
            continue
        for name, r in d["items"].items():
            p = [x for x in r["stunden"] if x[0] >= jetzt - (STUNDEN + 1) * 3600]
            if p:
                aus[name] = [rund(sum(x[1] * x[2] for x in p) / sum(x[2] for x in p)), "GGG"]
    return aus


def scout(liga):
    liste = json.loads(hole(SCOUT + "/poe2/Leagues/" + urllib.parse.quote(liga) + "/Items")[0])
    divine = next(x["CurrentPrice"] for x in liste if x["Text"] == "Divine Orb" and not x["Name"])
    if not divine:
        raise ValueError("kein Kurs für Divine")
    aus = {}
    for x in liste:
        if x["Name"] and x["CurrentPrice"]:
            k = x["Name"] + "|" + (x["Type"] or "")
            preis = rund(x["CurrentPrice"] / divine)
            if k not in aus or preis < aus[k][0]:
                aus[k] = [preis, "POE2 Scout"]
    return aus


def main(ziel):
    jetzt = int(time.time())
    liga = json.loads((ziel / "stand.json").read_text("utf-8"))["liga"]
    datei = ziel / ("vergleich-" + re.sub(r"\W", "", liga) + ".json")
    fehler, items = 0, handel(ziel, jetzt)
    try:
        items.update(scout(liga))
    except (OSError, ValueError, KeyError, StopIteration) as e:
        print("FEHLER POE2 Scout:", repr(e))
        fehler = 1
    for f in ziel.glob("vergleich-*.json"):
        f.unlink()
    datei.write_text(json.dumps({"cc_zeit": jetzt, "einheit": "divine", "items": items},
                                ensure_ascii=False, separators=(",", ":")), "utf-8")
    print(len(items), "Vergleichspreise")
    return fehler


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
