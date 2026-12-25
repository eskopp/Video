# Video

Wissenschaftliche Erklärvideos. Bedienung über `make help`. `videos/` und
`build/` werden nie versioniert.

## Gestaltung von Manim-Videos

- Nur Manim Community Edition erzeugt Bildinhalte. Keine Blender-Renderings,
  Fotos, Texturen oder vorgerenderten Szenen, kein `ImageMobject`.
- Sonne, Erde und Mond sind stilisierte, geometrisch richtige Formen.
- Farben, Linienstärken, Schriftgrößen und Grundformen kommen aus
  `shared/manim/style.py`. Jede Farbe behält ihre Bedeutung im ganzen Video.
- Schrift und Formeln durchgehend in LaTeX (`Tex`, `MathTex`).
- Ein zusammenhängender Film: Objekte bleiben stehen und verwandeln sich in die
  nächste Szene, statt ausgeblendet und neu aufgebaut zu werden.
- Mathematik entsteht aus der Geometrie: erst die Figur, dann die Größen, dann
  wandern sie in die Formel. Keine fertig eingeblendeten Formeln.
- Keine Folien-Optik: keine Überschriften je Szene, keine Aufzählungen, keine
  Dekoration ohne Aussage. Wenig gleichzeitig im Bild.
- 3D-Objekte nur, wenn sie etwas erklären, und in derselben Farbsprache.
- Nicht maßstäbliche Darstellungen werden im Bild als solche benannt.
- Kein Ton, keine Musik, keine künstliche Stimme. Sprechertext als eigene Datei.

## Ablauf

1. Bei neuer Bildsprache erst eine Probe von 15 bis 20 Sekunden zeigen und die
   Zustimmung abwarten.
2. Szenen in der Vorschau auf Überlappungen und Richtigkeit prüfen, dann final
   rendern.
3. Zahlen mit Quelle in `sources.md` des Projekts belegen.
