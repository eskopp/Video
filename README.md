# Video

Wissenschaftliche Kurzvideos mit Blender (und bei Bedarf Manim).

## Installation

Benötigt werden GNU Make, Python 3 und FFmpeg. Für die Blender-Version Blender
5.x und eine GPU mit Vulkan oder OpenGL (EEVEE), für die Manim-Version Manim
Community 0.22 und LaTeX (`latex`, `dvisvgm`).

```sh
sudo pacman -S make python blender ffmpeg texlive-basic texlive-latexextra texlive-binextra
pipx install manim
```

## Bedienung

```sh
make help
make list
make check
make preview PROJECT=2026-12-24-supermoon
make render PROJECT=2026-12-24-supermoon
make clean PROJECT=2026-12-24-supermoon
```

- `preview` rendert 640×360 mit 8 Bildern/s nach `build/<projekt>/preview.mp4`.
- `render` rendert 1920×1080 mit 24 Bildern/s nach `videos/<projekt>.mp4`.
- `ENGINE=manim` wählt Manim (Standard: `blender`). Das Video heißt dann
  `videos/<projekt>-manim.mp4`, die Vorschau `build/<projekt>/preview-manim.mp4` (1280×720, 24 Bilder/s).
- Ein abgebrochener Lauf wird fortgesetzt. Bilder, die neuer als der
  Szenencode sind, werden nicht neu gerendert.
- Beim ersten Lauf werden die externen Ressourcen geladen und per SHA-256
  geprüft (rund 40 MB, Internet nötig).

## Aufbau

| Pfad | Inhalt |
|---|---|
| `projects/<name>/` | ein Ordner je Video: Texte, Quellen, Szenen, Makefile |
| `shared/` | wiederverwendbare Blender- und Manim-Bausteine, Ressourcen |
| `scripts/` | Download, Prüfung, Datenabfrage |
| `videos/` | fertige Videos (nicht versioniert) |
| `build/` | Einzelbilder und Vorschauen (nicht versioniert) |

## Neues Video

1. `projects/JJJJ-MM-TT-thema/` nach dem Vorbild eines vorhandenen Projekts anlegen.
2. In `scenes/film.py` eine Liste `SHOTS` aus `(Funktion, Sekunden)` definieren.
   Jede Funktion baut eine Szene auf und gibt `update(fortschritt)` zurück,
   mit `fortschritt` von 0 bis 1.
3. `make check` und `make preview PROJECT=…` ausführen.

## Lizenz

Code und Texte: [MIT](LICENSE). Externe Ressourcen: siehe
[shared/assets](shared/assets/README.md).
