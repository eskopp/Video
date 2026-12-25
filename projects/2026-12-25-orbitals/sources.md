# Quellen

Lehrbuchwerte; `check_physics.py` prüft bei jedem Rendern Normierung, Knotenradien,
90-%-Radius, r_max, <r> und die lokale Energie des Grundzustands.

- Wellenfunktionen R_nl und Kugelflächenfunktionen des Wasserstoffatoms:
  Griffiths, Introduction to Quantum Mechanics, Abschnitte 4.1 bis 4.3.
- Bornsche Deutung: M. Born, Z. Phys. 37, 863 (1926).
- Bohrscher Radius a0 = 5,29177e-11 m, E_1 = -13,6 eV (CODATA 2022).
- Sturzzeit des klassischen Elektrons, rund 1,6e-11 s: Larmor-Formel,
  t = a0^3 / (4 r_e^2 c) mit r_e = 2,818e-15 m.
- Energieabschätzung mit p ~ hbar/r: Größenordnungsargument. Dass es genau a0
  trifft, liegt an dieser Wahl.
- Lokale Energie von exp(-r/a) in Hartree: -1/(2 a^2) + (1/a - 1)/r.
- 90-%-Radius 2,661 a0; r_max = a0; <r> = 1,5 a0.
- Knoten: 2s bei 2 a0; 3s bei 1,90 und 7,10 a0; 3p bei 6 a0; d_z2 Kegel bei
  54,7 und 125,3 Grad.
- Punktwolken (nur in Kapitel 4): Stichproben aus |psi|^2.
- Orbitalkörper: Flächen mit konstantem |psi|^2, die 90 % der
  Wahrscheinlichkeit umschließen, per Marching Cubes aus den Wellenfunktionen
  (auch 4f). Schnitte: dieselbe Fläche in der x-z-Ebene als feine Konturen.
  Jedes Orbital ist auf die Bildgröße skaliert, die Größen sind nicht
  vergleichbar.
- Die sieben reellen f-Orbitale in der allgemeinen (nicht kubischen) Wahl.
