"""Prüft die veröffentlichten Listen: python pruefen.py <stand.json>

Ausgabe ist leer, wenn alles frisch ist, sonst steht dort, was zu alt ist.
"""
import json
import sys
from datetime import datetime, timezone

GRENZE = 6   # Stunden, ab dann warnt auch die App

try:
    listen = json.load(open(sys.argv[1], encoding="utf-8"))["listen"]
    jetzt = datetime.now(timezone.utc)
    alt = {n: (jetzt - datetime.fromisoformat(w["geprueft"])).total_seconds() / 3600 for n, w in listen.items()}
    zeilen = ["- %s: %.0f Stunden alt" % x for x in sorted(alt.items()) if x[1] > GRENZE]
    if not listen:
        zeilen = ["- Es gibt keine Listen."]
except (OSError, ValueError, KeyError) as e:
    zeilen = ["- stand.json ist nicht lesbar: %r" % e]
print("\n".join(zeilen))
