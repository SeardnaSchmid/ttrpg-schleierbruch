# Schleierbruch

Schreibe auf Deutsch. Trenne Regeln (`regeln/`), Welt (`welt/`) sowie Geheimnisse und Abenteuer (`spielleitung/`). Regeltexte enthalten keine Lore, Welttexte keine Regeln. Verlinke aus öffentlichen Texten keine geheimen Details.

Das Repository enthält nur, was gilt. Lege keine Ordner für Entwürfe, Planung oder Archiv an und markiere nichts als Vorschlag. Arbeite nur auf `main` und lege keine Branches an, auch nicht für Experimente. Überholtes wird gelöscht.

Nutze für jedes Thema eine eigene Markdown-Datei mit eindeutigem Titel. Verlinke Abhängigkeiten über relative Pfade zur konkreten Datei und ergänze die Bereichsübersicht.

Prüfe vor Regeländerungen mit `graphify explain <dateipfad>` die betroffenen Texte. Lies die Quellen, denn der lokale Graph erfasst nur explizite Verweise und die Dokumentstruktur. Aktualisiere den Graphen nach Textänderungen mit `GRAPHIFY_BACKEND=none graphify update .`.
