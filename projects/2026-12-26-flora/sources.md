# Quellen und Regeln

- Beobachtungen und Fotos: eigener Export aus Flora Incognita (nicht im Repo).
- Karten und Ortsnamen: [Natural Earth](https://www.naturalearthdata.com/),
  gemeinfrei, Maßstab 1:10 Mio. und 1:50 Mio.
- Projektion: flächentreue Azimutalprojektion (Lambert), zentriert auf den
  jeweiligen Bildausschnitt, berechnet mit PyProj.
- Musik: „Underwater Theme“ von Cleyton Kauffman, CC0 1.0,
  <https://opengameart.org/content/underwater-theme>, leise unterlegt.

## Zählweise

- Eine Beobachtung ist eine Zeile mit eigenem Zeitstempel. Die ID des Exports
  ist nicht eindeutig.
- Art: erster Vorschlag der App (`scientific name`), ohne `agg.` und
  `(cultigen)`. Die Bestimmungen sind nicht nachgeprüft.
- Alternativen aus `predictions` werden nicht gezählt.
- Ohne Koordinaten: zählt mit, erscheint nicht auf der Karte.
- Datum und Uhrzeit in UTC.
