#!/usr/bin/env python3
"""Lässt gleich erfahrene Figuren gegeneinander antreten: Spiegelkämpfe, Duelle und Gruppen.

Alle Attribute 4, Hauptfertigkeit 5, Ausweichen und Selbstbeherrschung 3, 10 Lebenspunkte, 4 Magieströme.
Enthalten: Schild, Konzentration, Rüstung, Abwehr mit Magie, andere schützen, Heilung im Kampf.
Nicht enthalten: Nebeneffekte, Manöver, Eingriffe, Deckung, Ideen, Flucht.
Entfernung: Bei „fern“ verliert der Nahkampf den ersten Zug mit Rennen (bei Beweglichkeit 4 über 24 Meter).
Dass man nach einem Sturmangriff nicht parieren kann, ist nicht gerechnet.
"""
import os
import random
import sys
from bisect import bisect
from functools import lru_cache
from itertools import accumulate
from math import comb
from multiprocessing import Pool

INNEN = {"Telepathie", "Vitalurgie"}
# Geltende Regeln. Zum Ausprobieren: kampfmatrix.py 600 zauber=1 weste=3
REGELN = dict(
    waffen=0,  # Zuschlag auf den Schaden aller Waffen
    schuss=0,  # Zuschlag nur für Schusswaffen
    messer=0, zweihand=0, gewehr=0,  # Zuschlag nur für diese Waffe
    zauber=0,  # Zuschlag auf den Schaden jedes Zaubers
    schildpuffer=8,  # allgemeiner Schild auf Stufe 2
    ausgerichtetpuffer=16,
    schildstroeme=2,
    weste=4,
    gedraengt=1,  # Würfel weniger für Schützen, solange ein Nahkämpfer an ihnen dran ist
    magieabwehr=2,  # Ströme für die Abwehr mit Magie gegen Waffen
    schwelle=4,
    wuerfel=0,  # Zuschlag auf alle Fertigkeiten
)
R = dict(REGELN)


def figur(art, wuerfel=5, schaden=0, parade=0, disziplin=None, magie=0, schild=0, puffer=0, heilt=False):
    """art: nah, schuss oder zauber; magie: Würfel der Disziplin; schild: Würfel in Bannkunst."""
    return dict(art=art, w=wuerfel, s=schaden, parade=parade, dis=disziplin, magie=magie, bann=schild, puf=puffer, heilt=heilt)


FIGUREN = {
    "Messer": figur("nah", schaden=3, parade=5),
    "Schwert": figur("nah", schaden=4, parade=5),
    "Zweihänder": figur("nah", schaden=5, parade=5),
    "Pistole": figur("schuss", schaden=4),
    "Gewehr": figur("schuss", schaden=5),
    "Schwert+Weste": figur("nah", schaden=4, parade=5, puffer=4),
    "Pistole+Weste": figur("schuss", schaden=4, puffer=4),
    "Telekinese": figur("zauber", disziplin="Telekinese", magie=5),
    "Telekinese+Schild": figur("zauber", disziplin="Telekinese", magie=5, schild=4),
    "Thermik": figur("zauber", disziplin="Thermik", magie=5),
    "Thermik+Schild": figur("zauber", disziplin="Thermik", magie=5, schild=4),
    "Telepathie": figur("zauber", disziplin="Telepathie", magie=5),
    "Telepathie+Schild": figur("zauber", disziplin="Telepathie", magie=5, schild=4),
    "Heiler": figur("zauber", disziplin="Vitalurgie", magie=5, heilt=True),
    "Pistole+TK-Schild": figur("schuss", schaden=4, disziplin="Telekinese", magie=2, schild=4),
    "Schwert+Telekinese": figur("nah", schaden=4, parade=5, disziplin="Telekinese", magie=4),
}
TEAMS = {
    "4 Schwert": ["Schwert"] * 4,
    "4 Pistole": ["Pistole"] * 4,
    "2 Schwert 2 Pistole": ["Schwert"] * 2 + ["Pistole"] * 2,
    "dasselbe mit Westen": ["Schwert+Weste"] * 2 + ["Pistole+Weste"] * 2,
    "4 Telekinese": ["Telekinese"] * 4,
    "4 Thermik": ["Thermik"] * 4,
    "4 Telepathie": ["Telepathie"] * 4,
    "4 Magier gemischt": ["Telekinese", "Thermik", "Telepathie", "Heiler"],
    "dasselbe mit Schild": ["Telekinese+Schild", "Thermik+Schild", "Telepathie+Schild", "Heiler"],
    "4 Pistole+TK-Schild": ["Pistole+TK-Schild"] * 4,
    "2 Schwert 2 Telekin.": ["Schwert"] * 2 + ["Telekinese"] * 2,
    "2 Schwert 2 Schildm.": ["Schwert"] * 2 + ["Telekinese+Schild", "Thermik+Schild"],
    "2 Pistole 2 Telekin.": ["Pistole"] * 2 + ["Telekinese"] * 2,
    "Schwert Pist. TK Heil": ["Schwert", "Pistole", "Telekinese", "Heiler"],
}


@lru_cache(None)
def summe(n, s):
    return list(accumulate(comb(n, i) * s ** i * (1 - s) ** (n - i) for i in range(n + 1)))


def wurf(rng, n):
    n = max(1, n + R["wuerfel"])
    return min(n, bisect(summe(n, R["schwelle"] / 10), rng.random()))


@lru_cache(None)
def bester(n, ab, stroeme, plus, s):
    """Nötige Erfolge des Zaubers mit dem höchsten erwarteten Schaden."""
    def p(k, i):
        return comb(k, i) * s ** i * (1 - s) ** (k - i)

    def wert(g):
        return sum(p(n, e) * p(ab, a) * (2 * g + plus + e - max(g, a + 1))
                   for e in range(n + 1) for a in range(ab + 1) if e >= max(g, a + 1))
    return max(range(1, min(3, stroeme) + 1), key=wert)


def passt_schild(z, typ):
    return z["schild"] == typ or z["schild"] == "Telekinese" and typ == "schuss"


def abwehr(z, typ, kosten):
    """Beste Abwehr: (Würfel, mit Magie?)"""
    n = 5 if typ == "nah" and z["parade"] else 3  # Parade oder Ausweichen, von innen Selbstbeherrschung
    passt = z["dis"] == typ or z["dis"] == "Telekinese" and typ in ("nah", "schuss")
    if passt and z["magie"] > n and z["frei"] >= kosten:
        return z["magie"] - z["ab"], True
    return n - z["ab"], False


def schild_wahl(f, feinde):
    """Ausrichtung, die den meisten Feinden etwas nimmt; None, wenn kein Schild lohnt."""
    typen = [x["dis"] if x["art"] == "zauber" else x["art"] for x in feinde]
    if all(t == "nah" for t in typen):
        return None
    eigene = sum(t == f["dis"] or f["dis"] == "Telekinese" and t == "schuss" for t in typen)
    return f["dis"] if 2 * eigene >= sum(t != "nah" for t in typen) else "allgemein"


def kampf(a, b, fern, rng):
    EINZELN = {"Messer": "messer", "Zweihänder": "zweihand", "Gewehr": "gewehr"}
    F = [dict(FIGUREN[n], s=FIGUREN[n]["s"] + R.get(EINZELN.get(n), 0), puf=R["weste"] * bool(FIGUREN[n]["puf"]), seite=s, lp=10, frei=4, schild=None, geheilt=False, ab=0, weg=fern and FIGUREN[n]["art"] == "nah",
              ini=rng.randint(1, 10) + rng.random()) for s, liste in enumerate((a, b)) for n in liste]
    F.sort(key=lambda f: -f["ini"])
    erster, tot1 = F[0]["seite"], 0
    for runde in range(1, 61):
        for f in F:
            f["ab"] = 0
        for f in F:
            if f["lp"] <= 0:
                continue
            feinde = [x for x in F if x["seite"] != f["seite"] and x["lp"] > 0]
            wahl = schild_wahl(f, feinde) if f["bann"] else None
            if f["schild"] and not wahl:
                f["schild"] = None
            f["frei"] = 4 - R["schildstroeme"] * bool(f["schild"])
            if wahl and not f["schild"]:  # eine Aktion, 2 Erfolge, 2 Ströme
                if wurf(rng, f["bann"]) >= 2:
                    f["schild"] = wahl
                    f["sp"] = R["schildpuffer"] if wahl == "allgemein" else R["ausgerichtetpuffer"]
                f["frei"] = 4 - R["schildstroeme"]
                continue
            if f["heilt"]:
                kranke = [x for x in F if x["seite"] == f["seite"] and not x["geheilt"] and -5 < x["lp"] <= 3]
                if kranke:
                    x = min(kranke, key=lambda x: x["lp"])
                    e = wurf(rng, f["magie"])
                    f["frei"] -= 1
                    if e:
                        x["lp"], x["geheilt"] = max(0, x["lp"]) + 2 * e, True
                    continue
            if f["weg"]:
                f["weg"] = False
                continue
            typ = f["dis"] if f["art"] == "zauber" else f["art"]
            z = min(rng.choice(feinde), rng.choice(feinde), key=lambda x: x["lp"])
            g, n = 1, f["w"]
            if typ == "schuss" and any(x["art"] == "nah" and not x["weg"] for x in feinde):
                n -= R["gedraengt"]
            if f["art"] == "zauber":
                reserve = 2 if f["dis"] == "Telekinese" and f["frei"] > 2 else 0
                g = bester(n + R["wuerfel"], max(1, abwehr(z, typ, 1)[0] + R["wuerfel"]), max(1, f["frei"] - reserve), R["zauber"], R["schwelle"] / 10)
                f["frei"] -= g
            kosten = g if f["art"] == "zauber" else R["magieabwehr"]
            w, wehrt = abwehr(z, typ, kosten), z
            for x in feinde:  # schnellere Verbündete schützen mit Magie
                if x is not z and x["ini"] > f["ini"]:
                    v = abwehr(x, typ, kosten)
                    if v[1] and v[0] > w[0]:
                        w, wehrt = v, x
            wehrt["ab"] += 1
            wehrt["frei"] -= kosten * w[1]
            noetig, e = max(g, wurf(rng, w[0]) + 1), wurf(rng, n)
            if e < noetig:
                continue
            d = (2 * g + R["zauber"] if f["art"] == "zauber" else f["s"] + R["waffen"] + R["schuss"] * (typ == "schuss")) + e - noetig
            if typ != "nah" and (z["schild"] == "allgemein" or passt_schild(z, typ)):
                weg = min(d, z["sp"])
                z["sp"] -= weg
                d -= weg
                if not z["sp"]:
                    z["schild"] = None
            if typ not in INNEN:
                weg = min(d, z["puf"])
                z["puf"] -= weg
                d -= weg
            if not d:
                continue
            z["lp"] -= d
            if z["lp"] <= 0:
                z["schild"] = None
                tot1 += runde == 1
                if len(feinde) == 1:
                    return f["seite"], runde, erster, tot1 > 0
            elif z["schild"] and not wurf(rng, 3):  # Konzentration
                z["schild"] = None
    return None, 60, erster, tot1 > 0


def serie(auftrag):
    a, b, fern, n, regeln = auftrag
    R.update(REGELN, **dict(regeln))
    rng = random.Random(repr(auftrag))
    v = [kampf(a, b, fern, rng) for _ in range(n)]
    siege = [x for x in v if x[0] is not None]
    return (sum(1 - x[0] if x[0] is not None else .5 for x in v) / n, sum(x[1] for x in v) / n,
            sum(x[0] == x[2] for x in siege) / max(1, len(siege)), sum(x[3] for x in v) / n, 1 - len(siege) / n)


def matrix(titel, seiten, e, fern):
    namen = list(seiten)
    print(f"\n{titel}: Sieg der Zeile gegen die Spalte in %, {'fern' if fern else 'nah'}\n{'':22}" + "".join(f"{i:>5}" for i in range(1, len(namen) + 1)) + "  Schnitt")
    for i, a in enumerate(namen, 1):
        werte = [50 if a == b else 100 * e[a, b, fern][0] if (a, b, fern) in e else 100 - 100 * e[b, a, fern][0] for b in namen]
        print(f"{i:2} {a:19.19}" + "".join(f"{w:5.0f}" for w in werte) + f"{sum(w for w, b in zip(werte, namen) if b != a) / (len(namen) - 1):9.0f}")


if __name__ == "__main__":
    zahlen = [a for a in sys.argv[1:] if "=" not in a]
    regeln = tuple((k, int(v)) for k, v in (a.split("=") for a in sys.argv[1:] if "=" in a))
    anzahl = int(zahlen[0]) if zahlen else 600
    arten = {"Duelle": {k: [k] for k in FIGUREN}, "Gruppen": TEAMS}
    schluessel = [(art, a, b, fern) for art, s in arten.items() for i, a in enumerate(s) for b in list(s)[i:] for fern in (False, True)]
    with Pool(max(1, (os.cpu_count() or 2) // 2)) as pool:
        werte = pool.map(serie, [(arten[art][a], arten[art][b], fern, anzahl * (4 if a == b else 1), regeln) for art, a, b, fern in schluessel], 4)
    for art, seiten in arten.items():
        e = {k[1:]: w for k, w in zip(schluessel, werte) if k[0] == art}
        print(f"\nSpiegel {art}, nah: Runden, Sieg der Seite mit dem ersten Zug %, Ausfall in Runde 1 %, ohne Ergebnis nach 60 Runden %")
        for a in seiten:
            _, r, erster, tot1, offen = e[a, a, False]
            print(f"   {a:22}{r:6.1f}{100 * erster:6.0f}{100 * tot1:6.0f}{100 * offen:6.0f}")
        for fern in (False, True):
            matrix(art, seiten, e, fern)
