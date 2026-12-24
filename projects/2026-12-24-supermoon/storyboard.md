# Storyboard

| Zeit | Einstellung | Bild | Aussage |
|---|---|---|---|
| 0:00–0:12 | `intro` | Mond vor Sternhimmel, Titel | Thema |
| 0:12–0:30 | `surface` | Beleuchtung wandert bis zum Vollmond | Zeitpunkt und Entfernung |
| 0:30–0:54 | `orbit` | Bahnellipse von oben, Mond läuft bis zum Perigäum | Warum die Entfernung schwankt |
| 0:54–1:14 | `size` | Fernster und nächster Vollmond 2026 nebeneinander | Wie groß der Unterschied ist |
| 1:14–1:34 | `shadow` | Seitenansicht mit Erdschatten | Warum keine Finsternis entsteht |
| 1:34–1:50 | `horizon` | Mondaufgang über Hügeln, Credits | Mondtäuschung, Ausklang |

Jede Blender-Einstellung blendet 0,8 Sekunden ein und aus.

## Manim-Version

Gleiche Zeiten und Aussagen, andere Bilder (`scenes/film_manim.py`):

| Einstellung | Bild |
|---|---|
| `intro` | Mond wächst heran, Titel wird geschrieben |
| `full_moon` | Winkel Sonne-Erde-Mond läuft bis 180°, Phase folgt mit |
| `orbit` | Kreis wird zur Ellipse, Bahngleichung, laufender Abstand |
| `size` | Winkeldurchmesser, Umriss wandert vom fernen zum nahen Mond |
| `shadow` | Tangentenkonstruktion, dann Querschnitt in Mondentfernung |
| `illusion` | Entfernung hoch und tief, zwei gleich große Kreise |
