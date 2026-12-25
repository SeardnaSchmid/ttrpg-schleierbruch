# Schleierbruch

Schleierbruch ist ein Urban-Fantasy-Rollenspiel für Pen & Paper. Ihr spielt Erwachsene, deren magische Begabung erst jetzt erwacht, und studiert auf einem verborgenen Campus, von dem zu Hause niemand etwas wissen darf.

## Einstieg

| Du willst | Lies |
| --- | --- |
| die Regeln lernen | [Core Rules](regeln/core-rules.md), danach [Zaubern](regeln/zaubern.md) |
| eine Figur bauen | [Figuren](regeln/figuren.md) |
| die Welt kennenlernen | [Spielwelt](welt/spielwelt.md) |
| eine Runde leiten | [Spielleitung](spielleitung/spielleitung.md), **enthält Spoiler** |
| etwas nachschlagen | [Regelwerk](regeln/regelwerk.md) |

## Mitarbeiten

`main` enthält immer den geltenden Stand, und wir arbeiten direkt darauf. Nur größere Experimente, die wir vielleicht verwerfen, bekommen einen eigenen Branch.

## Beziehungen mit Graphify prüfen

Führe im Projektordner die folgenden Befehle aus. Der erste aktualisiert den Graphen, der zweite zeigt die Verbindungen der Spielwelt.

```sh
GRAPHIFY_BACKEND=none graphify update .
graphify explain welt/spielwelt.md
```

Öffne anschließend `graphify-out/graph.html` im Browser. Der lokale Graph zeigt Überschriften und direkte Dateiverweise. Er enthält auch Spoiler. Prüfe bei Regeländerungen die verlinkten Texte selbst. Graphify erkennt in diesem Modus keine inhaltlichen Widersprüche.

Für einen neuen Klon installierst du bei Bedarf Graphify mit `uv tool install graphifyy==0.9.106`. Aktiviere im Repository mit `graphify hook install` die automatische Aktualisierung nach Git-Commits, Branchwechseln, Merges und Umschreibungen der Historie. Führe für den ersten Aufbau und für noch nicht eingecheckte Änderungen den Befehl oben aus.
