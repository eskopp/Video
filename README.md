# Video

Wissenschaftliche Erklärvideos mit Manim Community Edition (0.22).

- `projects/<datum>-<thema>/`: Szenen, Planung, Sprechertext, Quellen
- `shared/manim/style.py`: gemeinsame Farben und Schriftgrößen
- `videos/`: fertige Videos (nicht versioniert)

Datenvideos (`2026-12-26-flora`): `make data`, `make preview`, `make final`.
`FLORA_DIR` zeigt auf den entpackten Export, Standard: `~/Downloads`.

`make preview` rendert eine Probe, `make final` 1080p60, `make clean` räumt
`build/` auf.

Die Claude-Skills werden nicht mitversioniert. Neu installieren:
`npx skills add adithya-s-k/manim_skill`
