#!/usr/bin/env python3
"""Chancen des Bruchwurfs ausrechnen: 1 + Fertigkeit W10, jeder bis zum Attribut ist ein Treffer.

  python3 werkzeuge/chancen.py            alle Tabellen
  python3 werkzeuge/chancen.py --csv      Situationen als CSV für Excel oder LibreOffice
  python3 werkzeuge/chancen.py --pruefen  Formel gegen alle möglichen Würfe bis 5 W10 prüfen

FIGUREN und SITUATIONEN unten sind zum Ändern da.
"""
import sys
from itertools import product
from math import comb

# Name: (Attribut, Fertigkeit)
FIGUREN = {"Laie": (4, 0), "Hobby": (4, 2), "Beruf": (4, 4), "Profi": (6, 6)}

# (Situation, nötige Treffer, Würfel durch Umstände)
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


def chance(attribut, wuerfel, treffer):
    """Wahrscheinlichkeit für mindestens so viele Treffer (Binomialverteilung)."""
    p = attribut / 10
    return sum(comb(wuerfel, k) * p**k * (1 - p) ** (wuerfel - k) for k in range(treffer, wuerfel + 1))


def prozent(attribut, fertigkeit, treffer, umstaende=0):
    wuerfel = max(1, 1 + fertigkeit + umstaende)  # ein Würfel bleibt immer
    return "–" if wuerfel < treffer else f"{100 * chance(attribut, wuerfel, treffer):.0f}"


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
    kopf = ("Situation", "Treffer", "Umstände", *FIGUREN)
    if "--pruefen" in sys.argv:
        pruefen()
    elif "--csv" in sys.argv:
        print("\ufeff", end="")  # damit Excel die Umlaute erkennt
        for z in [kopf, *situationen()]:
            print(";".join(str(x) for x in z))
    else:
        tabelle("Situationen, Chance in %", kopf, situationen())
        tabelle("Umstände: Beruf (4 / 4), Chance in %", ("Treffer", *(f"{u:+d}" if u else "0" for u in range(-2, 3))),
                [(t, *(prozent(4, 4, t, u) for u in range(-2, 3))) for t in range(1, 6)])
        tabelle("Ab welcher Fertigkeit klappt es in mindestens der Hälfte der Fälle?", ("Attribut", *(f"{t} Tr." for t in range(1, 6))),
                [(a, *(next((f for f in range(11) if chance(a, 1 + f, t) >= 0.5), ">10") for t in range(1, 6))) for a in range(2, 9)])
