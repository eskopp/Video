# Atomorbitale: Warum Elektronen keine Umlaufbahnen haben

- Zielgruppe: Grundlagen der Chemie, erstes Semester.
- Frage: Wo ist das Elektron, wenn es keine Bahn hat?
- Kernidee: |psi|^2 dV ist die Wahrscheinlichkeit eines Messergebnisses.
- Ein Modul je Kapitel in `chapters/`; jedes übergibt seine Objekte an das
  nächste (`scene.stage`).

| Start | Kapitel | Bild | Übergabe |
|-------|---------|------|----------|
| 0:00 | Klassisches Modell | Orbitalkörper als Einstieg, Bahn, Spirale, Energie | Kern |
| 1:07 | Schrödingergleichung | Ansatz exp(-r/a), Kurve wird bei a = a0 flach | Diagramm |
| 2:02 | Born | psi wird zu psi^2, Normierung | Diagramm |
| 2:40 | 1s-Orbital | Messpunkte, Wolke, Fläche wächst bis 90 % | Körper |
| 3:36 | Radiale Verteilung | Schnitt mit Kugelschale, Maximum bei a0 | Körper |
| 4:27 | s, p, d, f | große Körper mit Achsen, Farbe = Vorzeichen | Körper |
| 5:29 | Knoten | glatte Schnitte, Kugelschalen, Ebenen, Kegel | Körper |
| 6:14 | Zusammenfassung | Körper geordnet nach n und l | Ende |

Orbitalkörper: `isosurface.py` (Geometrie), `body.py` (Darstellung).

Farben: Kern orange, Elektron und psi > 0 cyan, psi < 0 violett, Dichte gelb,
Klassisches grau, Widerlegtes rot.

Einzelnes Kapitel rendern: `make preview CHAPTER=5`
