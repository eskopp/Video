# Meine botanische Reise (etwa 3 Minuten)

Zahlen und Daten berechnet der Film aus dem Export; hier stehen keine.

| Kapitel | Inhalt |
|---|---|
| 1 Einstieg | Fotowand, Frage nach der Artenzahl |
| 2 Reise | chronologisch je Station: Flug, Funde fallen, Zeitstrahl mit Datum und Zählern; große Reisen mit drei Fotos, Zwischenstopps mit höchstens zwei |
| 3 Erkenntnis | Artenkurve mit Sprüngen auf Reisen, Arten mit nur einem Fund |
| 4 Jahresrückblick | ein Punkt je Art: Monatsuhr, Deutschland, geschützt, Rote Liste, Herkunft; Höhenprofil |
| 5 Zahlen | Fotowand, Gesamtzahlen, Quellen |
| 6 Flora Incognita | Logo, Datenquelle, drei Sätze zur App |

## Lokale Stationen

`local/stations.txt` wird nicht versioniert. Eine Zeile je Station:

    Name|Länder oder Bundesländer|von|bis|0 bis 3 Fotos|Fotos für die Wand

Zeitlich geordnet; drei Fotos machen eine Station zur großen Reise.

Fotos werden über ihren Zeitstempel angegeben, getrennt durch `;`.

Hochformat (unter 60 s): `make short`; die gezeigten Stationen stehen in
`local/short.txt`, ein Name je Zeile.

`make thumbnail` braucht `local/thumbnail.txt`: vier Aufnahmezeiten, eine je Zeile.
