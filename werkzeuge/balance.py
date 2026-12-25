#!/usr/bin/env python3
"""Prüft Waffen, Rüstung, Abwehr und Kämpfe von Anfängern.

Einzelne Angriffe und Duelle sind exakt berechnet, Gruppenkämpfe gewürfelt.
Nicht enthalten: Schild, Deckung, Manöver, Ideen, Flucht.
"""
import os
import random
from bisect import bisect
from functools import lru_cache
from itertools import accumulate
from math import comb
from multiprocessing import Pool

# Wurf = (Würfel, Schwelle). Ungelernt mit Attribut 4: 1 Würfel, Schwelle 2
UNGELERNT = 1, 2
WAFFEN = {"Faust": 1, "Messer": 3, "Schlagstock": 3, "Pistole": 4, "Gewehr": 5, "Zweihänder": 5}


@lru_cache(None)
def verteilung(n, s):
    n = max(1, n)
    return [comb(n, i) * (s / 10) ** i * (1 - s / 10) ** (n - i) for i in range(n + 1)]


@lru_cache(None)
def treffer(angriff, abwehr, grund, noetig=1):
    """Verteilung des Schadens eines Angriffs, Schlüssel 0 = kein Treffer."""
    v = {}
    for e, p in enumerate(verteilung(*angriff)):
        for a, q in enumerate(verteilung(*abwehr)):
            n = max(noetig, a + 1)
            d = grund + e - n if e >= n else 0
            v[d] = v.get(d, 0) + p * q
    return v


def schnitt(v):
    return sum(d * p for d, p in v.items())


def duell(lp_a, lp_b, a, b):
    """Siegchance von A und Runden, A und B beginnen gleich oft. a und b sind Verteilungen aus treffer()."""
    @lru_cache(None)
    def f(x, y):  # (Sieg, Züge) wenn A dran ist, (Sieg, Züge) wenn B dran ist
        ka, kb = [0.0, 1.0], [0.0, 1.0]
        for d, p in a.items():
            if d:
                w = (1, 0) if y <= d else f(x, y - d)[1]
                ka = [ka[0] + p * w[0], ka[1] + p * w[1]]
        for d, p in b.items():
            if d:
                w = (0, 0) if x <= d else f(x - d, y)[0]
                kb = [kb[0] + p * w[0], kb[1] + p * w[1]]
        pa, pb = a.get(0, 0), b.get(0, 0)
        va = [(ka[i] + pa * kb[i]) / (1 - pa * pb) for i in (0, 1)]
        return va, [kb[i] + pb * va[i] for i in (0, 1)]
    va, vb = f(lp_a, lp_b)
    return (va[0] + vb[0]) / 2, (va[1] + vb[1]) / 4


# Figur: Angriff, Grundschaden, Nahkampf?, Abwehr nah, Abwehr fern, Lebenspunkte, Initiative, Ströme, Zauberwurf
def nsc(att, fert, waffe):
    w = fert, att
    return dict(an=w, s=WAFFEN[waffe], nah=waffe not in ("Pistole", "Gewehr"), an_nah=w, an_fern=w, lp=att + 6, ini=att, st=0, z=None)


def held(an, waffe, nah, fern, lp=10, st=0, z=None):
    return dict(nsc(4, 3, waffe), an=an, an_nah=nah, an_fern=fern, lp=lp, st=st, z=z)


LAIE = held(UNGELERNT, "Schlagstock", UNGELERNT, UNGELERNT)
SCHLAEGER = held((4, 5), "Schlagstock", (4, 5), (2, 4))  # pariert, Akrobatik 2
SCHUETZE = held((4, 5), "Pistole", (2, 4), (2, 4))
KURS = held(UNGELERNT, "Faust", UNGELERNT, UNGELERNT, st=4, z=(3, 4))
MAGIER = held(UNGELERNT, "Faust", (3, 4), (3, 4), lp=9, st=4, z=(5, 5))
GRUPPEN = {
    "4 Laien": [LAIE] * 4,
    "2 Laien, 2 Kampferfahrene": [LAIE, LAIE, SCHLAEGER, SCHUETZE],
    "4 nach 1. Kurs (Magie 3)": [KURS] * 4,
    "Kurs + 2 Kampferfahrene": [KURS, KURS, SCHLAEGER, SCHUETZE],
    "4 Magier (Magie 5)": [MAGIER] * 4,
}
S, P = lambda w: nsc(4, 3, w), lambda w: nsc(4, 5, w)
GRUPPEN |= {g + ", Athletik 3": [dict(f, an_nah=max(f["an_nah"], (3, 4)), an_fern=max(f["an_fern"], (3, 4))) for f in GRUPPEN[g]]
            for g in ("4 Laien", "2 Laien, 2 Kampferfahrene", "4 nach 1. Kurs (Magie 3)")}
PUFFER = 0, 2, 4, 6  # ohne, Jacke, Weste, schwer
GEGNER = {
    "1 Schläger Messer": [S("Messer")],
    "2 Schläger Messer": [S("Messer")] * 2,
    "4 Schläger Messer": [S("Messer")] * 4,
    "2 Messer + Profi Pistole": [S("Messer"), S("Messer"), P("Pistole")],
    "2 Profis Pistole": [P("Pistole")] * 2,
}

BUDGET = {  # Punkte für 4 Figuren: alle Zusammenstellungen aus Schlägern (1) und Profis (2)
    p: [[S(w)] * (p - 2 * k) + [P(v)] * k for k in range(p // 2 + 1) for w in ("Messer", "Schlagstock") for v in ("Schlagstock", "Pistole")]
    for p in (1, 2, 3, 4, 6)
}
GEGNER |= {(p, i): g for p, liste in BUDGET.items() for i, g in enumerate(liste)}


@lru_cache(None)
def summe(n, s):
    return list(accumulate(verteilung(n, s)))


def wuerfeln(rng, w):
    n, s = max(1, w[0]), w[1]
    return min(n, bisect(summe(n, s), rng.random()))


@lru_cache(None)
def bester(z, abwehr, stroeme, lp):
    def wert(g):
        return sum(min(d, lp) * p for d, p in treffer(z, abwehr, 2 * g, g).items())
    return max(range(1, min(3, stroeme) + 1), key=wert)


def kampf(helden, gegner, rh, rg, rng):
    F = [dict(f, h=h, lp=f["lp"] + r, frei=f["st"]) for liste, h, r in ((helden, 1, rh), (gegner, 0, rg)) for f in liste]
    F.sort(key=lambda f: -(f["ini"] + rng.randint(1, 10) + rng.random()))
    for runde in range(1, 101):
        for f in F:
            f["ab"] = 0
        for f in F:
            if f["lp"] <= 0:
                continue
            ziele = [z for z in F if z["h"] != f["h"] and z["lp"] > 0]
            z = min(ziele, key=lambda z: z["lp"]) if f["h"] else rng.choice(ziele)
            f["frei"] = f["st"]
            nah = f["nah"] and not f["z"]
            w = z["an_nah"] if nah else z["an_fern"]
            if z["frei"] >= 2 and z["z"][0] * z["z"][1] > w[0] * w[1]:
                w = z["z"]
                z["frei"] -= 2
            w = max(1, w[0] - z["ab"]), w[1]
            z["ab"] += 1
            wurf, grund, g = f["an"], f["s"], 1
            if f["z"]:
                g = bester(f["z"], w, f["st"], z["lp"])
                wurf, grund = f["z"], 2 * g
                f["frei"] -= g
            elif not nah and any(x["nah"] and not x["z"] for x in ziele):
                wurf = wurf[0] - 1, wurf[1]  # bedrängt
            e, noetig = wuerfeln(rng, wurf), max(g, wuerfeln(rng, w) + 1)
            if e >= noetig:
                z["lp"] -= grund + e - noetig
                if z["lp"] <= 0 and len(ziele) == 1:
                    return f["h"], runde, sum(x["lp"] <= 0 for x in F if x["h"])
    return 0, 100, 0


def serie(a):
    g, x, rh, rg, n = a
    rng = random.Random(repr(a))
    v = [kampf(GRUPPEN[g], GEGNER[x], rh, rg, rng) for _ in range(n)]
    return [sum(k[i] for k in v) / n for i in range(3)]


def tabelle(titel, kopf, zeilen):
    print(f"\n{titel}\n{'':28}" + "".join(f"{k:>13}" for k in kopf))
    for name, werte in zeilen:
        print(f"{name:28}" + "".join(f"{w:>13}" for w in werte))


if __name__ == "__main__":
    profi = 5, 4
    tabelle("Schaden je Angriff, Profi 4-5 gegen Abwehr 4-3", ("Schaden",), [(w, [f"{schnitt(treffer(profi, (3, 4), s)):.2f}"]) for w, s in WAFFEN.items()]
            + [(f"Zauber {g} Erfolg(e)", [f"{schnitt(treffer(profi, (3, 4), 2 * g, g)):.2f}"]) for g in (1, 2, 3)])
    tabelle("Profi gegen Profi, nur A hat Puffer: Sieg A % / Runden", PUFFER,
            [(w, ["{:.0f} / {:.1f}".format(100 * (d := duell(10 + p, 10, *[treffer(profi, profi, s)] * 2))[0], d[1]) for p in PUFFER]) for w, s in WAFFEN.items()])
    tabelle("Beide haben Puffer: Runden", PUFFER,
            [(w, [f"{duell(10 + p, 10 + p, *[treffer(profi, profi, s)] * 2)[1]:.1f}" for p in PUFFER]) for w, s in WAFFEN.items()])
    abwehr = {"wehrlos": (1, 0), "ungelernt": UNGELERNT, "Ausweichen 2": (2, 4), "Ausweichen 3": (3, 4), "Ausweichen 5": (5, 4)}
    tabelle("Abwehr gegen Profi 4-5 mit Pistole: Treffer %, Schaden je Angriff, Angriffe bis 10 LP weg", ("Treffer %", "Schaden", "Angriffe"),
            [(n, (f"{100 * (1 - (v := treffer(profi, a, 4))[0]):.0f}", f"{schnitt(v):.2f}", f"{10 / schnitt(v):.1f}")) for n, a in abwehr.items()])
    faelle = [(0, 0), (4, 0), (0, 4), (4, 4)]
    auftraege = [(g, x, rh, rg, 4000) for rh, rg in faelle for g in GRUPPEN for x in GEGNER if isinstance(x, str) or rh == rg == 0]
    with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool:
        e = dict(zip(auftraege, pool.map(serie, auftraege, 4)))
    for rh, rg in faelle:
        tabelle(f"Gruppe: Sieg % / Runden / Ausfälle, Puffer Gruppe {rh}, Gegner {rg}", ("1 Messer", "2 Messer", "4 Messer", "2 M. + 1 P.", "2 Pistolen"),
                [(g[:27], ["{:.0f}/{:.1f}/{:.1f}".format(100 * (v := e[g, x, rh, rg, 4000])[0], v[1], v[2]) for x in GEGNER if isinstance(x, str)]) for g in GRUPPEN])
    def mittel(g, p):
        v = [e[g, (p, i), 0, 0, 4000] for i in range(len(BUDGET[p]))]
        return "{:.0f} ({:.0f})/{:.1f}/{:.1f}".format(100 * sum(x[0] for x in v) / len(v), 100 * min(x[0] for x in v), *(sum(x[i] for x in v) / len(v) for i in (1, 2)))
    print("\nGegnerpunkte für 4 Figuren: Sieg % im Schnitt (schlechtester Fall) / Runden / Ausfälle")
    print(f"{'':28}" + "".join(f"{p:>19}" for p in BUDGET))
    for g in GRUPPEN:
        print(f"{g[:27]:28}" + "".join(f"{mittel(g, p):>19}" for p in BUDGET))
