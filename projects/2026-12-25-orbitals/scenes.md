# Atomorbitale: Warum Elektronen keine Umlaufbahnen haben

- Zielgruppe: Grundlagen der Chemie, erstes Semester.
- Frage: Wo ist das Elektron, wenn es keine Bahn hat?
- Kernidee: |psi|^2 dV ist die Wahrscheinlichkeit eines Messergebnisses.
- Ein Modul je Kapitel in `chapters/`; jedes übergibt seine Objekte an das
  nächste (`scene.stage`).

| Start | Kapitel | Bild | Übergabe |
|-------|---------|------|----------|
| 0:00 | Klassisches Modell | Bahn, Strahlung, Spirale, Energieabschätzung | Kern |
| 0:58 | Schrödingergleichung | Ansatz exp(-r/a), Kurve wird bei a = a0 flach | Diagramm |
| 1:53 | Born | psi wird zu psi^2, Normierung | Diagramm |
| 2:31 | 1s-Orbital | Messpunkte im Schnitt, dann Wolke und 90-%-Kugel | Wolke |
| 3:05 | Radiale Verteilung | Kugelschale, r^2 mal Dichte, Maximum bei a0 | Wolke |
| 3:57 | s, p, d | Wolke verwandelt sich, Farbe = Vorzeichen | Wolke |
| 4:45 | Knoten | Schnitte, Kugelschalen, Ebenen, Kegel | Wolke |
| 5:31 | Zusammenfassung | Orbitale geordnet nach n und l | Ende |

Farben: Kern orange, Elektron und psi > 0 cyan, psi < 0 violett, Dichte gelb,
Klassisches grau, Widerlegtes rot.

Einzelnes Kapitel rendern: `make preview CHAPTER=5`
