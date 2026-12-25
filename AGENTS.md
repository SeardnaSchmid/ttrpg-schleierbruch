# Schleierbruch

Schreibe auf Deutsch. Trenne Regeln (`regeln/`), Welt (`welt/`) sowie Geheimnisse und Abenteuer (`spielleitung/`). Regeltexte enthalten keine Lore, Welttexte keine Regeln. Verlinke aus öffentlichen Texten keine geheimen Details.

Das Repository enthält nur, was gilt. Lege keine Ordner für Entwürfe, Planung oder Archiv an und markiere nichts als Vorschlag. Arbeite nur auf `main` und lege keine Branches an, auch nicht für Experimente. Überholtes wird gelöscht.

Nutze für jedes Thema eine eigene Markdown-Datei mit eindeutigem Titel. Verlinke Abhängigkeiten über relative Pfade zur konkreten Datei und ergänze die Bereichsübersicht.

Prüfe vor Regeländerungen mit `graphify explain <dateipfad>` die betroffenen Texte. Lies die Quellen, denn der lokale Graph erfasst nur explizite Verweise und die Dokumentstruktur. Aktualisiere den Graphen nach Textänderungen mit `GRAPHIFY_BACKEND=none graphify update .`.

Ist `graphify` in deiner Umgebung nicht installiert, etwa in einer Cloud-Sitzung, suche die betroffenen Texte per Textsuche und lass das Aktualisieren weg. Informiere den nächsten Agenten: Schreib in die Commit-Nachricht die Zeile `Graphify-Update ausstehend`. Hast du `graphify`, sieh vor der Arbeit in `git log` nach. Steht die Zeile in einem Commit seit dem letzten Update deines Graphen, aktualisiere ihn zuerst.
