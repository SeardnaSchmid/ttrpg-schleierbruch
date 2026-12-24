#!/usr/bin/env python3
"""Chancen des Schwellwurfs ausrechnen: so viele W10 wie die Fertigkeit, jeder bis zum Attribut ist ein Erfolg.
Bei Fertigkeit 0 ist es ein Würfel, und es zählt nur das halbe Attribut, kaufmännisch gerundet.

  python3 werkzeuge/chancen.py            alle Tabellen
  python3 werkzeuge/chancen.py --csv      Situationen als CSV für Excel oder LibreOffice
  python3 werkzeuge/chancen.py --pruefen  Formel gegen alle möglichen Würfe bis 5 W10 prüfen

FIGUREN, TEAMS und SITUATIONEN unten sind zum Ändern da.
"""
import sys
from itertools import product
from math import comb

# Name: (Attribut, Fertigkeit)
FIGUREN = {"Laie": (4, 0), "Hobby": (4, 3), "Profi": (4, 5), "Experte": (6, 7), "Olympia": (8, 9)}

# Name: (wer anführt, wer unterstützt)
TEAMS = {
    "Profi + Profi": ("Profi", ["Profi"]),
    "Profi + Experte": ("Profi", ["Experte"]),
    "Experte + Profi": ("Experte", ["Profi"]),
    "Experte + 2 Profi": ("Experte", ["Profi", "Profi"]),
}

# (Situation, nötige Erfolge, Würfel durch Umstände)
SITUATIONEN = [
    ("Billiges Schloss", 1, 0),
    ("Billiges Schloss im Dunkeln", 1, -1),
    ("Gutes Schloss", 2, 0),
    ("Gutes Schloss, Profiwerkzeug", 2, +1),
    ("Gutes Schloss, Wache kommt", 2, -1),
    ("Wunde nähen in der Klinik", 2, +2),
    ("Wunde nähen im fahrenden Auto", 2, -1),
    ("Misstrauische Wache überreden", 3, 0),
    ("Dieselbe Wache, guter Ausweis", 3, +2),
    ("Stürzendes Klavier bremsen", 4, 0),
    ("Kleinwagen frei anheben", 5, 0),
    ("Kleinwagen mit langem Hebel", 3, 0),
]


def chance(attribut, wuerfel, erfolge):
    """Wahrscheinlichkeit für mindestens so viele Erfolge (Binomialverteilung)."""
    p = attribut / 10
    return sum(comb(wuerfel, k) * p**k * (1 - p) ** (wuerfel - k) for k in range(erfolge, wuerfel + 1))


def schwelle(attribut, fertigkeit):
    return attribut if fertigkeit else (attribut + 1) // 2


def pool(fertigkeit):
    return max(1, fertigkeit)  # ungelernt: ein Würfel


def chance_team(anfuehrer, helfer, erfolge):
    """Jeder Erfolg der Helfer gibt der anführenden Figur einen Würfel."""
    extra = [1.0]  # extra[k]: Wahrscheinlichkeit für genau k zusätzliche Würfel
    for a, f in helfer:
        genau = [chance(schwelle(a, f), pool(f), k) - chance(schwelle(a, f), pool(f), k + 1) for k in range(pool(f) + 1)]
        extra = [sum(extra[i] * genau[k - i] for i in range(len(extra)) if 0 <= k - i < len(genau))
                 for k in range(len(extra) + len(genau) - 1)]
    a, f = anfuehrer
    return sum(p * chance(schwelle(a, f), pool(f) + k, erfolge) for k, p in enumerate(extra))


def prozent(attribut, fertigkeit, erfolge, umstaende=0):
    wuerfel = max(1, pool(fertigkeit) + umstaende)  # ein Würfel bleibt immer
    return "–" if wuerfel < erfolge else f"{100 * chance(schwelle(attribut, fertigkeit), wuerfel, erfolge):.0f}"


def tabelle(titel, kopf, zeilen):
    breite = max(len(str(z[0])) for z in [kopf, *zeilen])
    print(f"\n{titel}\n")
    for z in [kopf, *zeilen]:
        print(f"{z[0]:<{breite}}" + "".join(f"{str(x):>10}" for x in z[1:]))


def pruefen():
    for n in range(1, 6):
        wuerfe = list(product(range(1, 11), repeat=n))
        for a in range(1, 11):
            for t in range(1, n + 1):
                echt = sum(sum(w <= a for w in wurf) >= t for wurf in wuerfe) / len(wuerfe)
                assert abs(echt - chance(a, n, t)) < 1e-9, (a, n, t)
    print("Stimmt: Formel und Auszählen aller Würfe sind für 1 bis 5 W10 gleich.")


def situationen():
    return [(s, t, f"{u:+d}" if u else "0", *(prozent(a, f, t, u) for a, f in FIGUREN.values())) for s, t, u in SITUATIONEN]


if __name__ == "__main__":
    kopf = ("Situation", "Erfolge", "Umstände", *FIGUREN)
    if "--pruefen" in sys.argv:
        pruefen()
    elif "--csv" in sys.argv:
        print("\ufeff", end="")  # damit Excel die Umlaute erkennt
        for z in [kopf, *situationen()]:
            print(";".join(str(x) for x in z))
    else:
        tabelle("Situationen, Chance in %", kopf, situationen())
        tabelle("Umstände: Profi (4 / 5), Chance in %", ("Erfolge", *(f"{u:+d}" if u else "0" for u in range(-2, 3))),
                [(t, *(prozent(4, 5, t, u) for u in range(-2, 3))) for t in range(1, 6)])
        tabelle("Unterstützen, wer zuerst steht, führt an, Chance in %", ("Team", *(f"{t} Erf." for t in (3, 4, 5, 6, 8))),
                [(n, *(f"{100 * chance_team(FIGUREN[a], [FIGUREN[h] for h in hs], t):.0f}" for t in (3, 4, 5, 6, 8))) for n, (a, hs) in TEAMS.items()])
        tabelle("Ab welcher Fertigkeit klappt es in mindestens der Hälfte der Fälle?", ("Attribut", *(f"{t} Erf." for t in range(1, 6))),
                [(a, *(next((f for f in range(11) if chance(schwelle(a, f), pool(f), t) >= 0.5), ">10") for t in range(1, 6))) for a in range(2, 9)])
