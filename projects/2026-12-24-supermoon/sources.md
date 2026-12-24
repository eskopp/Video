# Quellen und Zahlen

Abruf am 24. Dezember 2026. Entfernungen gelten von Erdmitte zu Mondmitte.

## JPL Horizons (DE441)

<https://ssd.jpl.nasa.gov/horizons/>, Ziel 301 (Mond) und 10 (Sonne),
Beobachter `500@399` (Erdmitte). `python3 scripts/moon_facts.py` berechnet die
Vollmonde neu.

| Angabe | Wert |
|---|---|
| Vollmond (ekliptikale Länge 180° zur Sonne) | 24.12.2026, 01:28 UT (02:28 MEZ) |
| Entfernung beim Vollmond | 356 742 km |
| Perigäum (stündliche und feinere Werte) | ca. 08:30 UT (09:30 MEZ), 356 648 km |
| Fernster Vollmond 2026 | 31.05.2026, 406 134 km |
| Letzter nähere Vollmond | 02.01.2018, 356 605 km |
| Nächster nähere Vollmond | 10.02.2028, 356 721 km (nur 21 km näher) |
| Ekliptikale Breite beim Vollmond | rund 3,9° Nord |
| Apogäum der Bahnellipse (gerundet) | rund 406 400 km |

## Abgeleitet

- Durchmesser: 406 134 / 356 742 = 1,138, also 14 % größer.
- Licht: 1,138² = 1,30, also rund 30 % mehr (nur Abstandseffekt).
- Abstand zur Schattenachse: 356 742 km × sin 3,9° ≈ 24 000 km. Der
  Kernschatten hat dort rund 4 700 km Radius, der Mond 1 737 km.

## Weitere Quellen

- Meeus/Espenak, Perigäum und Apogäum: <http://astropixels.com/ephemeris/moon/moonperap2001.html>
- Begriff „Supermoon“ (Richard Nolle, 1979): <https://en.wikipedia.org/wiki/Supermoon>
- Mondbahn, Neigung und Mondtäuschung: <https://science.nasa.gov/moon/>

## Zusätzlich in der Manim-Version

| Angabe | Wert | Herleitung |
|---|---|---|
| Große Halbachse, Exzentrizität | 381 524 km, 0,065 | aus 356 648 und 406 400 km |
| Winkeldurchmesser | 33,5' und 29,4' | 2·arcsin(1737,4 km / d), von der Erdmitte |
| Kernschatten, Halbschatten in Mondentfernung | rund 4 700 und 8 100 km Radius | Strahlensatz, Sonnenradius 695 700 km, Sonnenabstand 147,2 Mio. km |
| Abstand hoch / am Horizont | 350 400 / 356 700 km | d − R und √(d² − R²), R = 6 371 km |

Die Vergrößerung des Schattens durch die Erdatmosphäre (rund 2 %) fehlt. Die
Ellipse mit e = 0,6, das Schema des Schattenkegels, der Mondradius im Sehwinkel
und der Winkel β im Dreieck sind überzeichnet und im Bild so benannt. Der
Querschnitt durch den Schatten ist maßstäblich.

## Vereinfachungen im Bild

- Die Bahn ist als feste Ellipse gezeichnet. Die Sonne verformt sie laufend.
- In der Bahnansicht sind Erde und Mond dreifach vergrößert.
- Die Mondgröße im Schlussbild ist gestalterisch, ebenso die Lage der Sterne.
