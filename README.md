# poe2-preise

Preislisten für Path of Exile 2, höchstens einmal pro Stunde automatisch von
[poe.ninja](https://poe.ninja/poe2/economy) geholt. Sie sind für ein kleines
privates Hilfsprogramm gedacht, damit nicht jeder PC einzeln bei poe.ninja anfragt.

- `abruf.py` holt die Listen der aktuellen Liga über die
  [dokumentierte Schnittstelle](https://poe.ninja/docs/api).
- `.github/workflows/preise.yml` startet das Skript stündlich.
- Die Listen liegen im Zweig [`preise`](../../tree/preise) als
  `preis-<Liga ohne Leerzeichen>-<Typ>.json`. `stand.json` nennt Liga und Zeitpunkt.
  Der Inhalt ist der von poe.ninja, ergänzt um `cc_zeit` (letzter Abruf in Unix-Sekunden).

Adresse der Listen:

    https://raw.githubusercontent.com/Knoblon/poe2-preise/preise

Alle Preise stammen von poe.ninja. Dieses Projekt gehört weder zu poe.ninja noch zu
Grinding Gear Games. Fragen oder Beschwerden bitte unter
[Issues](https://github.com/Knoblon/poe2-preise/issues).
