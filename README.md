# poe2-preise

Preislisten für Path of Exile 2, höchstens einmal pro Stunde automatisch von
[poe.ninja](https://poe.ninja/poe2/economy) geholt. Sie sind für ein kleines
privates Hilfsprogramm gedacht, damit nicht jeder PC einzeln bei poe.ninja anfragt.

- `abruf.py` holt die Listen der aktuellen Liga über die
  [dokumentierte Schnittstelle](https://poe.ninja/docs/api).
- `verlauf.py` schreibt den Preisverlauf fort: für Stapelbares aus den stündlichen
  [Handelsdaten von GGG](https://www.pathofexile.com/developer/docs/reference), für Uniques und
  Tablets aus den Angebotspreisen von poe.ninja. Item-Namen kommen von
  [RePoE](https://repoe-fork.github.io/poe2/).
- `.github/workflows/preise.yml` startet beide Skripte stündlich.
- Die Listen liegen im Zweig [`preise`](../../tree/preise) als
  `preis-<Liga ohne Leerzeichen>-<Typ>.json`. `stand.json` nennt Liga und Zeitpunkt.
  Der Inhalt ist der von poe.ninja, ergänzt um `cc_zeit` (letzter Abruf in Unix-Sekunden).
- Der Verlauf liegt daneben als `verlauf-<Liga>-<Typ>.json`. Jeder Wert ist
  `[Unix-Zeit, Preis in Divine, Anzahl]`, stündlich für 3 Tage und täglich für die ganze Liga.

Adresse der Listen:

    https://raw.githubusercontent.com/Knoblon/poe2-preise/preise

Die Preise stammen von poe.ninja, die Handelsdaten von Grinding Gear Games.
This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
Auch zu poe.ninja gehört es nicht. Fragen oder Beschwerden bitte unter
[Issues](https://github.com/Knoblon/poe2-preise/issues).
