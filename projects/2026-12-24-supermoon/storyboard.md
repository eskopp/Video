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

Ein zusammenhängender Film aus nativen Formen (`scenes/film_manim.py`), Regeln in
[CLAUDE.md](../../CLAUDE.md).

| Zeit | Bild | Übergang |
|---|---|---|
| 0:00–0:12 | Mond umkreist die Erde, Titel | Sonne kommt hinzu |
| 0:12–0:30 | Winkel öffnet sich bis 180°, Phase folgt | Kreisbahn wird zur Ellipse |
| 0:30–0:54 | r₁ + r₂ = 2a, dann echte Exzentrizität, Perigäum | Abstand wird zur Strecke d |
| 0:54–1:14 | Sehwinkel, sin(δ/2) = R/d, Flächenvergleich | Mond rückt hinter die Erde |
| 1:14–1:34 | Schattenkegel, Querschnitt, h = d·sin β | Mond wird zum Beobachtungsobjekt |
| 1:34–1:50 | Abstand hoch und tief, zwei gleich große Scheiben | Ende |
