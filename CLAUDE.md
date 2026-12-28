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

## Videos über Weltraummissionen

Ausnahme zum Fotoverbot: Clips und Bilder der NASA mit Quellenangabe in
`sources.md` (vorher Nutzungsbedingungen prüfen). Sie werden mit ffmpeg unter
oder neben die Manim-Zeichnung gelegt.
Eigene Blender-Szenen sind als eigene Abschnitte erlaubt, nicht mit Manim
vermischt.
Eriks selbst eingesprochene Aufnahmen dürfen ins Video. Sie bleiben in
`local/`, versioniert wird nur der Text (`sprechtext*.md`).

## Bildergalerien

Offizielle Aufnahmen bildschirmfüllend mit ruhiger Kamerafahrt, ohne
Sprechertext und ohne Parallaxe. Farben und Inhalte bleiben unverändert. Manim
setzt nur die Texte (höchstens zwei Zeilen). Musik unter CC0.

## Datenvideos über eigene Beobachtungen

Ausnahme zum Fotoverbot: eigene Originalfotos (`ImageMobject`) und Kartendaten
von Natural Earth sind erlaubt, ebenso das offizielle Flora-Incognita-Logo
als Quellenangabe (nicht versioniert).

- Das Repo ist öffentlich: Export, Fotos, Koordinaten, Aufnahmezeiten und
  daraus erzeugte Dateien bleiben in `build/`, `local/` oder außerhalb.
- Im Bild Koordinaten nur auf etwa 1 km gerundet, kein Kartenausschnitt enger
  als eine Region. Die Wohnorte bleiben ausgeschlossen.
- Fotos vor der Verwendung ansehen: keine Personen, Finger oder Kennzeichen.
- Veröffentlichung nur nach Eriks Freigabe.
- Ausnahme zum Tonverbot: dezente Musik unter CC0, Quelle in `sources.md`.
- Etwa 3 Minuten. Mehr Länge nur durch neue Inhalte, nicht durch Warten;
  Ergebnisse zusammenfassen statt jeden Datenpunkt einzeln zu erzählen.

## Ablauf

1. Bei neuer Bildsprache erst eine Probe von 15 bis 20 Sekunden zeigen und die
   Zustimmung abwarten.
2. Szenen in der Vorschau auf Überlappungen und Richtigkeit prüfen, dann final
   rendern.
3. Zahlen mit Quelle in `sources.md` des Projekts belegen.
