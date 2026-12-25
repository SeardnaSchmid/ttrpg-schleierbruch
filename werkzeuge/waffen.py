#!/usr/bin/env python3
"""Rechnet Duelle nach den Waffenregeln durch: ein Magier gegen einen Profi 4-5 mit Waffe.

Vereinfacht: Der Kampf beginnt in Reichweite beider, es gibt keine Deckung, Rüstung, Flucht oder Ideen.
"""
import random

LEBEN_MAGIER, LEBEN_PROFI = 9, 10  # Stärke 3 und 4, dazu 6
ZAUBERN = 5, 5  # Würfel, Schwelle; auch für Abwehr mit Magie
AUSWEICHEN = 3, 3
BANNKUNST = 4, 5
SCHIESSEN = 3, 4  # der Magier mit eigener Pistole
PROFI = 5, 4
STROEME = 4
KONZENTRATION = {"geübt": (3, 4), "ungelernt": (1, 2)}  # Willenskraft 4 + Selbstbeherrschung 3 oder 0
WAFFEN = {"Pistole": (4, False), "Messer": (2, True), "Schwert": (4, True)}  # Schaden, Nahkampf
PLAENE = "kein Schild", "allgemein + Zauber", "ausgerichtet + Zauber", "ausgerichtet + Pistole"


def wurf(rng, n, s):
    return sum(rng.randint(1, 10) <= s for _ in range(max(1, n)))


def duell(plan, waffe, konzentration, rng):
    schaden, nahkampf = WAFFEN[waffe]
    magier, profi, schild = LEBEN_MAGIER, LEBEN_PROFI, False
    versucht = plan == "kein Schild"
    magier_dran = rng.randint(1, 10) + 4 + rng.random() > rng.randint(1, 10) + 4 + rng.random()
    frei = STROEME
    for zug in range(400):
        if magier_dran:
            frei = STROEME - 2 * schild
            if not versucht:  # Stufe 2 oder ausgerichtet: beides 2 Erfolge und 2 Ströme
                if wurf(rng, *BANNKUNST) >= 2:
                    schild = versucht = True
                frei = STROEME - 2
            else:
                pistole = plan.endswith("Pistole")
                noetig = max(1 if pistole else 2, wurf(rng, *PROFI) + 1)
                e = wurf(rng, *(SCHIESSEN if pistole else ZAUBERN))
                frei -= 0 if pistole else 2
                if e >= noetig:
                    profi -= 4 + e - noetig
                    if profi <= 0:
                        return True, zug // 2 + 1
        elif not (schild and not nahkampf and plan.startswith("ausgerichtet")):
            magisch = frei >= 2
            frei -= 2 * magisch
            noetig = wurf(rng, *(ZAUBERN if magisch else AUSWEICHEN)) + 1
            e = wurf(rng, *PROFI)
            if e >= noetig:
                verlust = schaden + e - noetig
                if schild and not nahkampf:
                    verlust = max(0, verlust - 4)
                magier -= verlust
                if magier <= 0:
                    return False, zug // 2 + 1
                if verlust and schild and not wurf(rng, *KONZENTRATION[konzentration]):
                    schild = False
        magier_dran = not magier_dran
    return False, 200


if __name__ == "__main__":
    print("Sieg des Magiers % / Runden")
    for k in KONZENTRATION:
        print(f"\nKonzentration {k}\n{'':24}" + "".join(f"{w:>14}" for w in WAFFEN))
        for plan in PLAENE:
            zeile = ""
            for w in WAFFEN:
                rng = random.Random(f"{plan}{w}{k}")
                v = [duell(plan, w, k, rng) for _ in range(20000)]
                zeile += f"{100 * sum(s for s, _ in v) / len(v):8.0f} /{sum(r for _, r in v) / len(v):4.1f}"
            print(f"{plan:24}{zeile}")
