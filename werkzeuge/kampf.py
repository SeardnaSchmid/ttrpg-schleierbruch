#!/usr/bin/env python3
"""Rechnet Kämpfe nach den Core Rules durch: nur Angriff und Abwehr, keine Ideen, keine Flucht."""
import random
from functools import lru_cache
from math import comb
from multiprocessing import Pool

# Helden: Würfel, Schwelle, Stärke, Initiativebonus, Schaden, Fäden (0 = ohne Magie)
M, S = "mittel", "schwer"
KAEMPFER, GEUEBT, SCHWACH = (5, 5, 5, 5, M, 0), (4, 4, 4, 4, M, 0), (3, 3, 2, 3, M, 0)
MAGIER, MAGIER2, MAGIER3 = (5, 5, 3, 4, M, 4), (4, 4, 4, 4, M, 4), (4, 4, 2, 3, M, 5)  # ab 3 Erfolgen schwer
AUSWEICHEN = (3, 3)  # Abwehr der Magier, wenn die Fäden nicht reichen
# Gegner: nötige Erfolge, Stärke, Initiativebonus, Schaden
def schlaeger(d=M): return (1, 4, 4, d)
def profi(d=M): return (2, 5, 5, d)
def meister(d=S): return (3, 6, 6, d)

NORMAL = [KAEMPFER, GEUEBT, SCHWACH, KAEMPFER, GEUEBT]
MAGISCH = [MAGIER, MAGIER2, MAGIER3, MAGIER, MAGIER2]
SCHUETZEN = [h[:4] + (S, 0) for h in NORMAL]
ARTEN = {"S": schlaeger, "P": profi, "M": meister}
# S = Schläger (1 Punkt), P = Profi (2), M = Meister (5)
GRUPPEN = {
    "normal": [(3, "SSP"), (3, "SSSS"), (4, "SSPP"), (4, "SSSSP"), (4, "SSSSSS"), (5, "SSSPP")],
    "groß": [(3, "SSPP"), (3, "PPP"), (4, "SSSSPP"), (4, "SSSM"), (5, "SSSSSSPP"), (5, "SSSPM")],
}
SZENEN = {
    (art, n, g, held, d): (team[:n], [ARTEN[c](d) for c in g])
    for art, liste in GRUPPEN.items() for n, g in liste
    for held, team in (("ohne Magie", NORMAL), ("Magie", MAGISCH), ("Schusswaffen", SCHUETZEN)) for d in (M, S)
}
REGEL = (1, 3, 2, 1)  # geltende Regel, Bedeutung siehe kampf()


@lru_cache(None)
def chance(n, s, k):
    return sum(comb(n, i) * (s / 10) ** i * (1 - s / 10) ** (n - i) for i in range(k, n + 1))


def kampf(helden, gegner, regel, rng, fokus):
    """abzug None: 1 Reaktion pro Runde. Sonst jede weitere Abwehr mit so vielen Würfeln weniger."""
    abzug, schwer, puffer, extra = regel  # extra: so viele überzählige Erfolge geben 1 Schaden mehr, 0 = nie
    schaden = {M: 2, S: schwer}
    F = [dict(h=True, w=h, hp=h[2] + puffer + 1, i=h[3], d=schaden[h[4]], frei=h[5]) for h in helden]
    F += [dict(h=False, w=g, hp=g[1] + puffer + 1, i=g[2], d=schaden[g[3]]) for g in gegner]
    F.sort(key=lambda f: (f["i"] + rng.randint(1, 10), rng.random()), reverse=True)
    runde1 = False
    for runde in range(1, 100):
        for f in F:
            f["ab"] = 0
        for f in F:
            if f["hp"] <= 0:
                continue
            ziele = [z for z in F if z["h"] != f["h"] and z["hp"] > 0]
            if f["h"]:
                f["frei"] = f["w"][5]
                z = min(ziele, key=lambda z: (z["w"][0], z["hp"]))
                k = z["w"][0]
                if f["w"][5]:
                    f["frei"] -= max(k, 2)
                erfolge = sum(rng.randint(1, 10) <= f["w"][1] for _ in range(f["w"][0]))
                treffer, mehr = erfolge >= k, (erfolge - k) // extra if extra else 0
            else:
                z = min(ziele, key=lambda z: z["hp"]) if fokus else rng.choice(ziele)
                k, (n, s) = f["w"][0], z["w"][:2]
                if z["w"][5]:
                    if z["frei"] >= max(k, 2):
                        z["frei"] -= max(k, 2)
                    else:
                        n, s = AUSWEICHEN
                if abzug is None:
                    p = 0 if z["ab"] else chance(n, s, k)
                else:
                    p = chance(max(1, n - abzug * z["ab"]), s, k)
                z["ab"] += 1
                treffer, mehr = rng.random() >= p, 0
            if treffer:
                z["hp"] -= (schwer if f["h"] and f["w"][5] and k >= 3 else f["d"]) + mehr
                if z["hp"] <= 0 and z["h"] and runde == 1:
                    runde1 = True
                if not any(x["hp"] > 0 for x in F if x["h"] != f["h"]):
                    return f["h"], runde, runde1, sum(x["hp"] <= 0 for x in F if x["h"])


def werte(auftrag):
    name, regel, fokus, n = auftrag
    rng = random.Random(f"{name}{regel}{fokus}")
    e = [kampf(*SZENEN[name], regel, rng, fokus) for _ in range(n)]
    return tuple(sum(x[i] for x in e) / n for i in range(4))


def tabelle(regel=REGEL, n=3000):
    auftraege = [(s, regel, fokus, n) for s in SZENEN for fokus in (False, True)]
    with Pool() as pool:
        e = dict(zip([(a[0], a[2]) for a in auftraege], pool.map(werte, auftraege, 4)))
    return e


if __name__ == "__main__":
    e = tabelle()
    print("Runden / Sieg der Helden % / jemand fällt in Runde 1 %; Gegner verteilt | alle auf den Schwächsten")
    for s in SZENEN:
        print(f"{s[0]:7}{s[1]} gegen {s[2]:9}{s[3]:13}Gegner {s[4]:7}", " | ".join(
            f"{r:4.1f} {100 * sieg:4.0f} {100 * r1:4.0f}" for sieg, r, r1, _ in (e[s, False], e[s, True])))
