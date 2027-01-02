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
- `vergleich.py` legt Vergleichspreise aus einer zweiten Quelle daneben: für Stapelbares die
  Handelsdaten von GGG, für Uniques [POE2 Scout](https://poe2scout.com).
- `.github/workflows/preise.yml` startet die Skripte und prüft danach mit `pruefen.py`, ob die
  veröffentlichten Listen frisch sind. Sind sie älter als 6 Stunden, entsteht eine Meldung unter Issues.
  Geholt wird nur, wenn die letzten Listen mindestens 55 Minuten alt sind.
- `.github/workflows/takt.yml` startet den nächsten Abruf nach 60 Minuten. Die Wartezeit steht in
  der Umgebung `takt` (Settings, Environments).
- Die Listen liegen im Zweig [`preise`](../../tree/preise) als
  `preis-<Liga ohne Leerzeichen>-<Typ>.json`. `stand.json` nennt Liga und Zeitpunkt.
  Der Inhalt ist der von poe.ninja, ergänzt um `cc_zeit` (letzter Abruf in Unix-Sekunden).
- Der Verlauf liegt daneben als `verlauf-<Liga>-<Typ>.json`. Jeder Wert ist
  `[Unix-Zeit, Preis in Divine, Anzahl]`, stündlich für 3 Tage und täglich für die ganze Liga.
- Die Vergleichspreise stehen in `vergleich-<Liga>.json` als `[Preis in Divine, Quelle]`.
- `app-version.txt` nennt die neueste Version des Hilfsprogramms, damit es auf neue
  Versionen hinweisen kann. In der ersten Zeile steht nur die Versionsnummer.

Adresse der Listen:

    https://raw.githubusercontent.com/Knoblon/poe2-preise/preise

Die Preise stammen von poe.ninja, die Handelsdaten von Grinding Gear Games, die Vergleichspreise
für Uniques von POE2 Scout.
This product isn't affiliated with or endorsed by Grinding Gear Games in any way.
Auch zu poe.ninja und POE2 Scout gehört es nicht. Fragen oder Beschwerden bitte unter
[Issues](https://github.com/Knoblon/poe2-preise/issues).
