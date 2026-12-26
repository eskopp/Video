# Quellen und Regeln

- Beobachtungen und Fotos: eigener Export aus Flora Incognita (nicht im Repo).
- Karten und Ortsnamen: [Natural Earth](https://www.naturalearthdata.com/),
  gemeinfrei, Maßstab 1:10 Mio. und 1:50 Mio.
- Projektion: flächentreue Azimutalprojektion (Lambert), zentriert auf den
  jeweiligen Bildausschnitt, berechnet mit PyProj.
- Musik: „Underwater Theme“ von Cleyton Kauffman, CC0 1.0,
  <https://opengameart.org/content/underwater-theme>, leise unterlegt.
- Rote Liste: Metzing, D.; Garve, E.; Matzke-Hajek, G. (2018): Rote Liste und
  Gesamtartenliste der Farn- und Blütenpflanzen Deutschlands. BfN, NaBiV 70 (7).
  Datentabelle vom [Rote-Liste-Zentrum](https://www.rote-liste-zentrum.de/).
- Schutzstatus: Bundesartenschutzverordnung, Anlage 1
  (<https://www.gesetze-im-internet.de/bartschv_2005/>). Orchideen zählen über
  die Verordnung (EG) 338/97.
- Logo und Angaben zur App (Entwickler, Artenzahl, kostenlos, werbefrei):
  <https://floraincognita.de/>, abgerufen am 2026-12-26.

## Zählweise

- Eine Beobachtung ist eine Zeile mit eigenem Zeitstempel. Die ID des Exports
  ist nicht eindeutig.
- Art: erster Vorschlag der App (`scientific name`), ohne `agg.` und
  `(cultigen)`. Die Bestimmungen sind nicht nachgeprüft.
- Alternativen aus `predictions` werden nicht gezählt.
- Ohne Koordinaten: zählt mit, erscheint nicht auf der Karte.
- Datum und Uhrzeit in UTC.

## Jahresrückblick

- Schutz, Rote Liste und Herkunft nur für Arten, die in Deutschland gesehen
  wurden. Sie beschreiben die Art, nicht ob das fotografierte Exemplar wild war.
- Abgleich über Gattung und Artname, auch über Synonyme der Roten Liste.
- „Nicht bewertet“ umfasst Arten, die dort fehlen, oft Zierpflanzen.
- Gefährdet: Kategorien 0, 1, 2, 3, G und R.
