# Wahrscheinlichkeiten

Zahlen zu den [Core Rules](../regeln/core-rules.md). Zum Spielen brauchst du sie nicht. Werte stehen als Attribut / Fertigkeit.

## Allein

| Erfolge | Laie 4 / 0 | Hobby 4 / 3 | Profi 4 / 5 | Experte 6 / 7 | Olympia 8 / 9 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 20 % | 78 % | 92 % | >99 % | >99 % |
| 2 | – | 35 % | 66 % | 98 % | >99 % |
| 3 | – | 6 % | 32 % | 90 % | >99 % |
| 4 | – | – | 9 % | 71 % | >99 % |
| 5 | – | – | 1 % | 42 % | 98 % |
| 6 | – | – | – | 16 % | 91 % |
| 7 | – | – | – | 3 % | 74 % |
| 8 | – | – | – | – | 44 % |

„–“ heißt: zu wenige Würfel, unmöglich. Der Laie hat die Fertigkeit nie gelernt, deshalb zählt sein Attribut nur halb.

**Faustformel:** Würfel mal Attribut, geteilt durch 10, so viele Erfolge fallen im Schnitt. Ein Profi 4 / 5 kommt auf 5 · 4 / 10 = 2. Deshalb sind 2 Erfolge eine gute Aufgabe für Profis.

## Mit Unterstützung

Die erste Figur führt an.

| Erfolge | Profi allein | Profi + Profi | Experte allein | Experte + Profi | Experte + 2 × Profi |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 32 % | 57 % | 90 % | 97 % | 99 % |
| 4 | 9 % | 29 % | 71 % | 88 % | 96 % |
| 5 | 1 % | 11 % | 42 % | 71 % | 87 % |
| 6 | – | 3 % | 16 % | 47 % | 72 % |
| 8 | – | <1 % | – | 9 % | 31 % |

Es lohnt sich, die fähigste Figur vorzulassen: Unterstützt der Experte den Profi, gelingen 5 Erfolge nur zu 29 %.

## Gegen magischen Widerstand

Das Ziel hat Willenskraft 4, der [magische Widerstand](../regeln/zaubern.md#magischer-widerstand) nimmt also vier Würfel weg. Einer bleibt immer.

| Erfolge | Profi 4 / 5 | Beste Startfigur 6 / 5 | Experte 6 / 7 | Olympia 8 / 9 |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 40 % | 60 % | 94 % | >99 % |
| 2 | – | – | 65 % | 99 % |
| 3 | – | – | 22 % | 94 % |
| 4 | – | – | – | 74 % |
| 5 | – | – | – | 33 % |

## Ein klügerer Weg

Der [rollende Lieferwagen](../regeln/zaubern.md#beispiel-der-rollende-lieferwagen) mit Macht 4, Kontrolle 4 und Telekinese 4, also vier Würfeln:

| Weg | Erfolge | Chance |
| --- | ---: | ---: |
| Lieferwagen aufhalten | 3 | 18 % |
| Jackenschlaufe lösen | 2 | 52 % |
| Handbremse anziehen | 1 | 87 % |

## Was schafft eine Startfigur?

[Startfiguren](../regeln/figuren.md#figur-bauen) haben höchstens Attribut 6 und Fertigkeit 5. Damit gelingen 3 Erfolge zu 68 %, 4 zu 34 % und 5 nur zu 8 %. Mehr ist allein nur mit günstigen Umständen oder Unterstützung möglich.

## Wie lange dauert ein Kampf?

Begabte Startfiguren gegen Gegner nach [Punkten](../regeln/core-rules.md#wie-viele-gegner). Gerechnet sind nur Angriff und Abwehr, ohne Ideen, Flucht oder Aufgabe. Die Gegner verteilen ihre Angriffe und machen je Treffer 3 oder 4 Schaden. Die Spannen reichen über Gruppen von 3 bis 5 Figuren. Alle wählen immer den [Angriff](../regeln/fertigkeiten.md#angriff-und-eingriff), der im Schnitt am meisten Schaden macht.

| | Normaler Kampf | Großer Kampf |
| --- | ---: | ---: |
| Dauer | 3,5 bis 5,4 Runden | 5,7 bis 7,1 Runden |
| Sieg | 95 bis 100 % | 57 bis 98 % |

Große Kämpfe sind ohne gute Ideen riskant.

## Wann wird es lebensgefährlich?

Die Grenze von −5 in [Verletzung und Heilung](../regeln/core-rules.md#verletzung-und-heilung) hängt am Schaden, nicht an den Lebenspunkten:

**Grenze = 1 − Schaden eines großen Zaubers.** Ein großer Zauber braucht 3 Erfolge und macht 6 Schaden, also 1 − 6 = −5.

So oft gerät eine begabte Startfigur je Kampf in Lebensgefahr:

| Gegner machen je Treffer | Normaler Kampf | Großer Kampf | Normal, alle auf eine Figur |
| --- | ---: | ---: | ---: |
| 3 oder 4 Schaden | 0,1 % | 1 % | 0,6 % |
| 6 Schaden, großer Zauber | 6 % | 22 % | 20 % |

**Wenn sich Werte ändern:**

- **Schaden:** Die Grenze nach der Formel neu setzen. Macht ein großer Zauber 9 Schaden, liegt sie bei −8.
- **Lebenspunkte:** Die Grenze bleibt. Mit mehr Lebenspunkten fällt man nur seltener auf 0.
- **Schlaf:** Stärke + 1 pro Nacht passt zu Stärke + 6 Lebenspunkten. Nach einem Ausfall ist man mit Stärke 1 oder 2 in drei Nächten wieder fit, ab Stärke 3 in zwei. Ändern sich die Lebenspunkte, diesen Wert neu prüfen.

Danach [kampf.py](kampf.py) neu laufen lassen. Die Grenze steht dort als `LEBENSGEFAHR`.

## Werkzeuge

Zum Ausprobieren dient der [Würfeltest](wuerfeltest.html). Alle Chancen berechnet das Skript [chancen.py](chancen.py), die Kampfdauer [kampf.py](kampf.py).
