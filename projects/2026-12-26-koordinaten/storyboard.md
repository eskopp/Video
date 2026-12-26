# Koordinatensysteme und Koordinatentransformationen

Ein Zylinder bleibt unverändert, nur seine Beschreibung wechselt.

## Bezeichnungen und Farben

| Größe | Bedeutung | Farbe |
|---|---|---|
| x, y, z | kartesisch | blau, grün, violett |
| ρ, φ | Polar- und Zylinderkoordinaten: Abstand von der z-Achse, Azimut | gelb, orange |
| r, θ, φ | Kugelkoordinaten: Abstand vom Ursprung, Polarwinkel zur +z-Achse, Azimut | weiß, rosa, orange |

ρ statt r in der Ebene, damit r nur den Abstand vom Ursprung im Raum meint.

## Zeitplan, etwa 6 min 20 s

| Zeit | Szene | Bild |
|---|---|---|
| 0:00 | 1. Kartesisch in der Ebene (35 s) | Zylinder dreht sich, Blick von oben, Gitter, Punkt P mit Projektionen |
| 0:35 | 2. Polarkoordinaten (35 s) | Gitterlinien rollen sich zu Kreisen, Strahlen fächern auf, Radiusvektor und Winkel, Sonderfall Ursprung |
| 1:10 | 3. Sinus, Cosinus, Tangens (70 s) | rechtwinkliges Dreieck auf der Grundfläche, Einheitskreis, Kurven wachsen aus der Kreisbewegung, Polstellen des Tangens |
| 2:20 | 4. Umrechnungen in der Ebene (60 s) | x = ρ cos φ, y = ρ sin φ aus dem Dreieck; zurück mit Pythagoras; arctan(y/x) scheitert in Quadrant II und III, atan2; x = 0 und Ursprung |
| 3:20 | 5. Kartesisch im Raum (30 s) | Kamera kippt zurück, z-Achse wächst, Flächen x, y, z = const schneiden sich in P |
| 3:50 | 6. Zylinderkoordinaten (55 s) | Flächen ρ, φ, z = const, Umrechnung in beide Richtungen; der Körper ist ρ ≤ R, \|z\| ≤ h/2 |
| 4:45 | 7. Kugelkoordinaten (70 s) | Kugel, Kegel, Halbebene; r sin θ ist ρ, r cos θ ist z; zurück mit arccos und atan2; Ursprung und z-Achse; der Zylinder in r, θ braucht drei Fälle |
| 5:55 | 8. Vergleich (25 s) | derselbe Zylinder dreimal, mit seiner Beschreibung in jedem System |

## Probe (19 s), `probe.py`

| Zeit | Bild |
|---|---|
| 0 s | Zylinder erscheint und dreht sich leicht |
| 3 s | Kamera kippt, bis die Grundfläche als Kreis erscheint |
| 6 s | Achsen und kartesisches Gitter, Punkt P mit Projektionen, x und y |
| 11 s | Senkrechte Linien rollen sich zu Kreisen, Strahlen fächern sich auf, der Punkt bleibt stehen |
| 13 s | ρ und φ, dann wandert P auf dem Kreis: alle vier Werte laufen mit |

Der Sprechertext entsteht mit dem vollständigen Film in `narration.md`, die Tests
für die räumlichen Transformationen ebenfalls.
