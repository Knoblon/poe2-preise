"""Holt die PoE2-Preislisten von poe.ninja und legt sie als JSON-Dateien ab.

Aufruf: python abruf.py <Zielordner>
Regeln der Schnittstelle: https://poe.ninja/docs/api
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASIS = os.environ.get("NINJA_BASIS", "https://poe.ninja/poe2/api/economy")
PAUSE = float(os.environ.get("NINJA_PAUSE", "2"))
AGENT = "poe2-preise/1.0 (+https://github.com/Knoblon/poe2-preise)"

BOERSE = ["Currency", "Fragments", "Abyss", "UncutGems", "LineageSupportGems", "Essences",
          "SoulCores", "Idols", "Runes", "Ritual", "Expedition", "Delirium", "Breach",
          "Verisium", "Forgemarks"]
TRUHE = ["UniqueWeapons", "UniqueArmours", "UniqueAccessories", "UniqueFlasks", "UniqueCharms",
         "UniqueJewels", "UniqueSanctumRelics", "UniqueTablets", "PrecursorTablets"]


def hole(url, etag=None):
    """Gibt (Text, ETag) zurück, Text ist None, wenn sich nichts geändert hat."""
    kopf = {"User-Agent": AGENT, "Accept": "application/json"}
    if etag:
        kopf["If-None-Match"] = etag
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=kopf), timeout=30) as a:
            return a.read().decode("utf-8"), a.headers.get("ETag")
    except urllib.error.HTTPError as e:
        if e.code == 304:
            return None, etag
        raise


def dateiname(liga, typ):
    # Muss zur App passen: Liga ohne Sonderzeichen und Leerzeichen.
    return "preis-" + re.sub(r"\W", "", liga) + "-" + typ + ".json"


def main(ziel):
    ziel.mkdir(parents=True, exist_ok=True)
    stand_datei = ziel / "stand.json"
    try:
        alt = json.loads(stand_datei.read_text("utf-8"))["listen"]
    except (OSError, ValueError, KeyError):
        alt = {}

    # Der erste Eintrag ist laut Doku die aktuelle Liga.
    liga = json.loads(hole(BASIS + "/leagues")[0])[0]["id"]
    print("Liga:", liga)

    listen, fehler = {}, []
    for typ in BOERSE + TRUHE:
        time.sleep(PAUSE)
        name = dateiname(liga, typ)
        weg = "exchange/current/overview" if typ in BOERSE else "stash/current/item/overview"
        url = BASIS + "/" + weg + "?" + urllib.parse.urlencode({"league": liga, "type": typ})
        vorher = alt.get(name, {}) if (ziel / name).exists() else {}
        try:
            text, etag = hole(url, vorher.get("etag"))
            daten = json.loads((ziel / name).read_text("utf-8") if text is None else text)
            if not isinstance(daten.get("lines"), list):
                raise ValueError("Antwort ohne Preise")
            jetzt = datetime.now(timezone.utc)
            # Die App liest cc_zeit und warnt, wenn die Liste zu alt ist.
            daten = {"cc_zeit": int(jetzt.timestamp()), **{k: v for k, v in daten.items() if k != "cc_zeit"}}
            (ziel / name).write_text(json.dumps(daten, ensure_ascii=False, separators=(",", ":")), "utf-8")
            listen[name] = {"geprueft": jetzt.isoformat(timespec="seconds"), "etag": etag}
            print("ok    ", name, "(unverändert)" if text is None else "")
        except (OSError, ValueError, AttributeError) as e:
            # Die letzte gute Liste bleibt liegen.
            fehler.append(typ)
            if vorher:
                listen[name] = vorher
            print("FEHLER", name, e)
            if isinstance(e, urllib.error.HTTPError) and e.code in (403, 429):
                print("poe.ninja bremst, dieser Lauf hört hier auf.")
                for rest in (dateiname(liga, t) for t in BOERSE + TRUHE):
                    if rest in alt and (ziel / rest).exists():
                        listen.setdefault(rest, alt[rest])
                break

    behalten = {dateiname(liga, t) for t in BOERSE + TRUHE}
    for f in ziel.glob("preis-*.json"):
        if f.name not in behalten:
            f.unlink()

    stand_datei.write_text(json.dumps({"liga": liga, "quelle": "https://poe.ninja", "fehler": fehler,
                                       "listen": listen}, indent=1, ensure_ascii=False), "utf-8")
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
