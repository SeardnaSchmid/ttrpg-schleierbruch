#!/usr/bin/env python3
"""Rechnet Kämpfe nach den Core Rules durch: nur Angriff und Abwehr, keine Ideen, keine Flucht.

Spielfiguren und NSC folgen denselben Regeln: beide würfeln, bei Gleichstand ist der Angriff abgewehrt.
"""
import random
from functools import lru_cache
from math import comb, prod
from multiprocessing import Pool

LEBEN = 6  # Lebenspunkte über Stärke
LEBENSGEFAHR = -5  # so tief muss ein Treffer rechnerisch führen
GROSSER_ZAUBER = 6  # Schaden bei 3 nötigen Erfolgen
GEGNERSCHADEN = 3, 4  # angenommener Schaden je Treffer der Gegner
AUSWEICHEN = (3, 3)  # Würfel und Schwelle der Magier, wenn die Ströme für magische Abwehr nicht reichen
SCHILD = 2  # Ströme je magischer Abwehr, vereinfacht; stehende Schilde sind nicht gerechnet
ZAUBERER = "bester Zauber", "nur große Zauber"  # statt festem Schaden: Gegner zaubern nach den Regeln, Ströme = Attribut

# Spielfiguren: Würfel, Schwelle, Stärke, Initiativebonus, Ströme
MAGIER, MAGIER2, MAGIER3 = (5, 5, 3, 4, 4), (4, 4, 4, 4, 4), (4, 4, 2, 3, 5)
GRUPPE = [MAGIER, MAGIER2, MAGIER3, MAGIER, MAGIER2]


def nsc(attribut, fertigkeit):
    """Kurzform wie 6-5: Das Attribut gilt für alles."""
    return fertigkeit, attribut, attribut, attribut, 0


NSC = {"S": nsc(4, 3), "P": nsc(4, 5), "M": nsc(6, 5)}  # Schläger 1 Punkt, Profi 2, Meister 3
KAEMPFE = {
    "normal": [(3, "SP"), (3, "SSS"), (4, "SSP"), (4, "SSSS"), (5, "SSSP"), (5, "SPP"), (4, "SM"), (5, "SSM")],
    "groß": [(3, "SSP"), (3, "SSSS"), (4, "SSPP"), (4, "SSSSP"), (4, "SSSM"), (5, "SSSPP"), (5, "SPPM")],
}


@lru_cache(None)
def verteilung(n, s):
    return [comb(n, i) * (s / 10) ** i * (1 - s / 10) ** (n - i) for i in range(n + 1)]


@lru_cache(None)
def bester_zauber(n, s, abwehr, stroeme, leben):
    """Nötige Erfolge des Zaubers mit dem höchsten erwarteten Schaden, höchstens die Lebenspunkte des Ziels."""
    def erwartet(g):
        return sum(p * q * min(leben, 2 * g + e - max(g, a + 1))
                   for e, p in enumerate(verteilung(n, s)) for a, q in enumerate(verteilung(*abwehr))
                   if e >= max(g, a + 1))
    return max(range(1, min(5, stroeme) + 1), key=erwartet)


def erfolge(rng, n, s):
    return sum(rng.randint(1, 10) <= s for _ in range(n))


def abwehr_von(f):
    n, s = AUSWEICHEN if f["h"] and f["frei"] < SCHILD else (f["n"], f["s"])
    return max(1, n - f["ab"]), s


def kampf(helden, gegner, gegnerschaden, fokus, schutz, rng):
    F = [dict(h=h, n=w[0], s=w[1], hp=w[2] + LEBEN, i=w[3], stroeme=w[4], frei=w[4], d=d)
         for h, liste, d in ((True, helden, 0), (False, gegner, gegnerschaden)) for w in liste]
    for f in F:
        if f["d"] in ZAUBERER:
            f["stroeme"] = f["frei"] = f["s"]
        f["i"] += rng.randint(1, 10)
        f["zufall"] = rng.random()
    F.sort(key=lambda f: (f["i"], f["zufall"]), reverse=True)
    runde1, gefahr = False, 0
    for runde in range(1, 100):
        for f in F:
            f["ab"] = 0
        for f in F:
            if f["hp"] <= 0:
                continue
            ziele = [z for z in F if z["h"] != f["h"] and z["hp"] > 0]
            if f["h"]:
                z = min(ziele, key=lambda z: (z["n"] * z["s"], z["hp"]))
            else:
                z = min(ziele, key=lambda z: z["hp"]) if fokus else rng.choice(ziele)
            f["frei"] = f["stroeme"]
            wehrt = z
            if schutz and z["h"]:  # wer schneller ist und genug Ströme frei hat, schützt, wenn er besser abwehrt
                helfer = [x for x in ziele if x["i"] > f["i"] and x["frei"] >= SCHILD]
                wehrt = max([z, *helfer], key=lambda x: prod(abwehr_von(x)))
            abwehr = abwehr_von(wehrt)
            if wehrt["frei"] >= SCHILD:
                wehrt["frei"] -= SCHILD
            wehrt["ab"] += 1
            zauber, schaden = 0, f["d"]
            if f["stroeme"]:
                zauber = bester_zauber(f["n"], f["s"], abwehr, f["stroeme"], z["hp"])
                if f["d"] == "nur große Zauber":
                    zauber = GROSSER_ZAUBER // 2
                schaden = 2 * zauber
                f["frei"] -= zauber
            noetig = max(zauber, erfolge(rng, *abwehr) + 1)
            wurf = erfolge(rng, f["n"], f["s"])
            if wurf >= noetig:
                z["hp"] -= schaden + wurf - noetig
                runde1 |= z["hp"] <= 0 and z["h"] and runde == 1
                gefahr += z["h"] and z["hp"] <= LEBENSGEFAHR
                if not any(x["hp"] > 0 for x in F if x["h"] != f["h"]):
                    return f["h"], runde, runde1, gefahr / len(helden)
    return False, 100, runde1, gefahr / len(helden)


def werte(auftrag):
    n, gegner, schaden, fokus, anzahl, *schutz = auftrag
    rng = random.Random(str(auftrag))
    e = [kampf(GRUPPE[:n], [NSC[c] for c in gegner], schaden, fokus, bool(schutz), rng) for _ in range(anzahl)]
    return tuple(sum(x[i] for x in e) / anzahl for i in range(4))


if __name__ == "__main__":
    szenen = [(art, n, g, d) for art, liste in KAEMPFE.items() for n, g in liste for d in (*GEGNERSCHADEN, GROSSER_ZAUBER)]
    with Pool() as pool:
        e = pool.map(werte, [(*s[1:], fokus, 2000) for s in szenen for fokus in (False, True)], 4)
        geschuetzt = pool.map(werte, [(*s[1:], fokus, 2000, "schutz") for s in szenen for fokus in (False, True)], 4)
    print("Runden / Sieg der Helden % / jemand fällt in Runde 1 %; Gegner verteilt | alle auf den Schwächsten")
    for s, paar in zip(szenen, zip(e[::2], e[1::2])):
        print(f"{s[0]:7}{s[1]} gegen {s[2]:6}Gegnerschaden {s[3]} ",
              " | ".join(f"{r:4.1f} {100 * sieg:4.0f} {100 * r1:4.0f}" for sieg, r, r1, _ in paar))
    print("\nSpanne Runden, Schnitt, Sieg % (Gegner verteilt); Ausfall in Runde 1 bei Fokus")
    for art in KAEMPFE:
        v = [(a, b) for s, a, b in zip(szenen, e[::2], e[1::2]) if s[0] == art and s[3] in GEGNERSCHADEN]
        r = [a[1] for a, _ in v]
        print(f"{art:7}{min(r):.1f} bis {max(r):.1f}, {sum(r) / len(r):.1f},",
              f"{100 * min(a[0] for a, _ in v):.0f} bis {100 * max(a[0] for a, _ in v):.0f} %,",
              f"{100 * min(b[2] for _, b in v):.0f} bis {100 * max(b[2] for _, b in v):.0f} %")
    print("\nIn Lebensgefahr, % der Figuren je Kampf: Gegner verteilt | alle auf den Schwächsten")
    for art in KAEMPFE:
        for schaden in (GEGNERSCHADEN, (GROSSER_ZAUBER,)):
            v = [(a[3], b[3]) for s, a, b in zip(szenen, e[::2], e[1::2]) if s[0] == art and s[3] in schaden]
            print(f"{art:7}Gegnerschaden {schaden}:", " | ".join(f"{100 * sum(x) / len(x):.1f}" for x in zip(*v)))
    print("\nAlle auf den Schwächsten, Gegnerschaden", GEGNERSCHADEN, "Sieg % / Ausfall in Runde 1 %")
    for art in KAEMPFE:
        for name, liste in ("ohne Schützen", e), ("mit Schützen", geschuetzt):
            v = [b for s, b in zip(szenen, liste[1::2]) if s[0] == art and s[3] in GEGNERSCHADEN]
            print(f"{art:7}{name:14}", " / ".join(f"{100 * sum(b[i] for b in v) / len(v):.0f}" for i in (0, 2)))
    print("\nAlle auf den Schwächsten, mit Schützen, Gegner zaubern: Sieg % / Ausfall in Runde 1 %")
    for art, liste in KAEMPFE.items():
        for zauber in ZAUBERER:
            with Pool() as pool:
                v = pool.map(werte, [(n, g, zauber, True, 2000, "schutz") for n, g in liste], 1)
            print(f"{art:7}{zauber:17}", " / ".join(f"{100 * sum(b[i] for b in v) / len(v):.0f}" for i in (0, 2)))
