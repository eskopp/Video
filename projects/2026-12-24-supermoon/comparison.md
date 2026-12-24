# Blender oder Manim?

Der Vergleich gilt für die erste Manim-Version mit Texturen (PR #2). Die reine
Manim-Version hat eine andere Bildsprache.

Gemessen am 24. Dezember 2026 auf demselben Rechner (14 Threads, Intel-Arc-iGPU).
Die Bewertungen zu Bild und Didaktik sind eine Einschätzung aus Einzelbildern.

## Messwerte

| | Blender | Manim |
|---|---|---|
| Vorschau (640×360, 8 Bilder/s) | 360 s | rund 60 s |
| Finales Video (1080p, 24 Bilder/s) | rund 47 min | rund 3 min |
| Dateigröße | 14 MB | 8 MB |
| Szenencode | 250 Zeilen | 408 Zeilen |
| Gemeinsamer Code | 292 Zeilen | 99 Zeilen |
| Zusätzliche Voraussetzungen | GPU für EEVEE | LaTeX |

## Bewertung

| Kriterium | Vorteil | Begründung |
|---|---|---|
| Visuelle Qualität | Blender | Echte Sternkarte, 3D-Licht, Planetariumsstimmung. Manim wirkt flacher. |
| Didaktik | Manim | Winkel, Bahngleichung, Zahlen und Schattenkegel entstehen vor den Augen. |
| Wissenschaftliche Präzision | Manim | Gleiche Daten, aber Formeln und Herleitungen sind sichtbar und prüfbar. |
| Renderzeit | Manim | Etwa 15-mal schneller, Korrekturen sind in Minuten sichtbar. |
| Wartbarkeit | Manim | Insgesamt etwas weniger Code (507 gegen 542 Zeilen), der Szenencode ist aber länger. |

## Entwicklungsaufwand und Token

Aus dem Sitzungsprotokoll, gerundet. Kein fairer Vergleich: Die Blender-Phase
enthielt den Aufbau des Repositorys, die Recherche der Daten und Rückfragen zum
Stand. Manim konnte alles davon übernehmen.

| | Blender | Manim |
|---|---|---|
| Dauer einschließlich Rendern | rund 65 min | rund 20 min |
| Ausgabe-Token | rund 38 000 | rund 30 000 |
| Gelesene Cache-Token | rund 3,5 Mio. | rund 1,7 Mio. |
| Modellaufrufe | 32 | 11 |

## Schwächen der Manim-Version

- Kugeln sind vorab berechnete Bilder, echte 3D-Kamerafahrten gibt es nicht.
- Der Horizont im Schlussbild ist schlicht.

## Empfehlung

Manim als Standard für erklärende Videos. Blender dort, wo das Bild selbst die
Aussage ist, etwa für Planetariumsszenen oder Kamerafahrten.
