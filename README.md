# Schleierbruch

Schleierbruch ist ein Pen-&-Paper-Rollenspiel in Entwicklung. Hier findest du die Struktur für das Regelwerk und die Spielwelt sowie Vorlagen für die ersten Texte. Beschlossene Regeln und die Weltbeschreibung stehen noch aus. Den spielbaren Stand zeigen die [Kernregeln](entwicklung/entwuerfe/kernregeln.md) und die [Spielschleife](entwicklung/entwuerfe/spielschleife.md).

## Für die ganze Runde

- [Regelwerk](regeln/regelwerk.md) für Mechaniken, Fähigkeiten und Gegenstände
- [Spielwelt](welt/spielwelt.md) für bekannte Orte, Fraktionen und Personen
- [Spielmaterial](spielmaterial/spielmaterial.md) für Charakterbögen, Karten und Handouts

## Nur für die Spielleitung

Die [Spielleitung](spielleitung/spielleitung.md) sammelt Geheimnisse und Abenteuer. Eine Ortsbeschreibung für die ganze Runde gehört in die Spielwelt. Was dort heimlich geschieht, steht beim Abenteuer.

## An Schleierbruch mitarbeiten

Beginne mit einer [Vorlage](entwicklung/entwicklung.md). Lege für jede Regel, jeden Ort und jede Fraktion eine eigene Markdown-Datei an. Verwende einen eindeutigen Titel und einen kurzen, stabilen Dateinamen wie `verfolgungsjagd.md`.

Verlinke die betroffene Datei direkt im Satz. Ein Beispiel für eine Fähigkeit wäre `Bei der Flucht gilt die [Verfolgungsjagd](../mechaniken/verfolgungsjagd.md).` So lässt sich später nachschlagen, welche Fähigkeiten eine Regel verwenden.

## Beziehungen mit Graphify prüfen

Führe im Projektordner die folgenden Befehle aus. Der erste aktualisiert den Graphen, der zweite zeigt die Verbindungen der Spielwelt.

```sh
GRAPHIFY_BACKEND=none graphify update .
graphify explain welt/spielwelt.md
```

Öffne anschließend `graphify-out/graph.html` im Browser. Der lokale Graph zeigt Überschriften und direkte Dateiverweise. Er enthält auch Entwürfe und Spoiler. Prüfe bei Regeländerungen die verlinkten Texte selbst. Graphify erkennt in diesem Modus keine inhaltlichen Widersprüche.

Für einen neuen Klon installierst du bei Bedarf Graphify mit `uv tool install graphifyy==0.9.106`. Aktiviere im Repository mit `graphify hook install` die automatische Aktualisierung nach Git-Commits, Branchwechseln, Merges und Umschreibungen der Historie. Führe für den ersten Aufbau und für noch nicht eingecheckte Änderungen den Befehl oben aus.
