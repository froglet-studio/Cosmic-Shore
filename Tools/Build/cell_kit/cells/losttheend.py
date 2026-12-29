"""A roll of sticky tape round the core, with the end lifted a little way and then torn off along the side, as it always does.

Pull tape off a roll and the glue stretches into hundreds of small ropes before it lets go. That is the noise.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "losttheend"
SEED = 1801
NAME = "I Had It a Second Ago"
DESCRIPTION = "It is late, and there is a present to wrap, and the shop is shut. You go round it with a fingernail. You go round it the other way. You hold it up to the light. There, that is it, that is the end, get under it, gently, gently, and it comes away in a strip as thin as a noodle and goes right round and off the side, and now there is no end at all. The core is in the hole in the roll. Fly in under the bit that is lifting, where the glue is letting go in ropes, and follow it round. It has to stop somewhere."
ORIGIN = {
    "maker": "somebody who did not fold the end over last time",
    "today": "it is Christmas Eve, and it is ten to twelve",
    "needs": "a road with no end that you could swear was there a second ago",
}
TAPE, GLUE, CARD = W.TEAMS
AX = W.unit([0.52, 0.30, 0.80])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
HALF = 300.0


def at(a, r, h=0.0):
    a = a - 1.9                                                              # the lifting part to the side, the strip over the top
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=452, hi=1128):
    return lo < np.linalg.norm(p) < hi


def roll(w):
    """The card ring, the layers seen from the side as fine hoops, and the shiny outside of the roll with the last tear in it."""
    for i in range(6):
        h = -HALF + 50 + 100 * i
        m = 44
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            p = at(a, 545, h)
            w.part = "card"
            w.plate(p, at(a, 1.0), np.cross(AX, at(a, 1.0)), (94, 16, math.tau * 545 / m * 0.93), W.BLUE if i in (0, 5) else CARD)
    for s in (-1, 1):
        for q, r in enumerate((585, 622, 659, 696, 733, 770)):
            m = int(math.tau * r / 76)
            for j in range(m):
                a = math.tau * (j + 0.5 * (q % 2)) / m
                p = at(a, r, s * HALF)
                if ok(p):
                    w.part = "edge"
                    w.plate(p, AX, np.cross(AX, at(a, 1.0)), (26, 14, math.tau * r / m * 0.95), W.BLUE if q % 2 else TAPE)
    for i in range(7):
        h = -HALF + 43 + 86 * i
        m = 62
        for j in range(m):
            a = math.tau * (j + 0.5 * (i % 2)) / m
            if tear(a, h):
                continue
            w.part = "top"
            w.plate(at(a, 800, h), at(a, 1.0), np.cross(AX, at(a, 1.0)), (80, 9, math.tau * 800 / m * 0.94), W.BLUE if (j + 3 * i) % 17 == 0 else TAPE)


def tear(a, h):
    """Where the last piece came off: full width at the start, then running away to one side until there is nothing left."""
    a = a % math.tau
    if a > 4.4:
        return False
    return h < HALF - (2 * HALF) * (a / 4.4) ** 0.75


def strip(w):
    """The piece that came off: a ribbon that leaves the roll, gets thinner, and has stuck to itself."""
    P, N, B = [], [], []
    for t in np.linspace(0, 1, 130):
        a = 4.35 - 2.3 * t
        r = 806 + 250 * math.sin(math.pi * min(1, t * 0.8)) ** 1.5 + 30 * math.sin(9 * t)
        tw = 2.9 * max(0.0, t - 0.34)
        h = -HALF + 60 + 430 * t + 60 * math.sin(7 * t)
        P.append(at(a, r, h))
        o = at(a, 1.0)
        N.append(W.unit(o * math.cos(tw) + AX * math.sin(tw)))
    P = np.array(P)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = int(s[-1] / 58)
    for i in range(n):
        q = (i + 0.5) / n
        j = max(0, min(128, int(np.searchsorted(s, q * s[-1])) - 1))
        g = W.unit(P[j + 1] - P[j])
        nn = W.unit(N[j] - g * float(N[j] @ g))
        b = np.cross(g, nn)
        c = P[j] + (P[j + 1] - P[j]) * (q * s[-1] - s[j]) / max(1e-6, s[j + 1] - s[j])
        wide = 1 + int(4.4 * q)
        for e in range(wide):
            p = c + b * (e - (wide - 1) / 2) * 60
            if ok(p):
                w.part = "strip"
                w.plate(p, nn, g, (56, 10, 55), W.BLUE if e == 0 else TAPE)


def ropes(w):
    """The glue letting go: ropes from the roll to the lifting strip, fat at both ends and thin in the middle, some already broken."""
    rng = np.random.default_rng(SEED)
    for k in range(150):
        a = 4.42 + 0.95 * (k % 50) / 50 + rng.normal() * 0.01
        h = -HALF + 40 + (2 * HALF - 80) * ((k * 0.381966) % 1.0)
        lift = 26 + 250 * (max(0.0, a - 4.42) / 0.95) ** 1.5
        p0, p1 = at(a, 808, h), at(a - 0.03, 808 + lift, h)
        broken = lift > 175 and rng.random() < 0.6
        n = max(1, int(lift / 36))
        for i in range(n):
            t = (i + 0.5) / n
            if broken and 0.32 < t < 0.68:
                continue
            thick = 13 + 24 * abs(2 * t - 1) ** 1.6
            p = p0 + (p1 - p0) * t
            if ok(p):
                w.part = "glue"
                w.plate(p, np.cross(AX, at(a, 1.0)), at(a, 1.0), (thick, thick, lift / n * 0.92), GLUE if k % 6 else W.BLUE)
    for i in range(7):                                                       # the sheet that it is holding up
        for j in range(15):
            a = 4.42 + 0.95 * (j + 0.5) / 15
            f = 250 * ((a - 4.42) / 0.95) ** 1.5
            p = at(a, 846 + f, -HALF + 43 + 86 * i)
            if ok(p):
                sl = 250 * 1.5 * ((a - 4.42) / 0.95) ** 0.5 / 0.95 / (846 + f)
                g = W.unit(np.cross(AX, at(a, 1.0)) + at(a, 1.0) * sl)
                w.part = "sheet"
                w.plate(p, np.cross(AX, g), g, (80, 9, 0.95 * (846 + f) / 15 * 0.96), TAPE if i % 6 else W.BLUE)


def paper(w):
    """What it was for: a corner of wrapping paper with stars, folded, and springing open again."""
    c = np.array([0.0, -760.0, 260.0])
    for i in range(-9, 10):
        for j in range(-5, 6):
            x, z = i * 78.0, j * 78.0
            y = 0.00042 * x * x + 60 * math.sin(z / 150 + x / 260)
            p = c + np.array([x, y, z])
            if not ok(p, 500):
                continue
            n = W.unit([-0.00084 * x, 1.0, -0.4 * math.cos(z / 150 + x / 260)])
            star = (i * 2 + j * 3) % 7 == 0
            w.part = "paper"
            w.plate(p, n, [0.0, 0.0, 1.0], (73, 10, 73), W.BLUE if star else CARD)


def build(w):
    ropes(w)
    roll(w)
    strip(w)
    paper(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "glue", "sheet", "strip", "top", "card", "edge", "paper")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 900 - S * 700 + UP * 150, UP * -10, 112),
    "lift": eye(at(5.95, 1040, 420), at(4.8, 860, 0), 104),
    "strip": eye(at(2.9, 1110, 420), at(3.1, 620, 40), 108),
    "back": eye(-AX * 1040 + S * 380 + UP * 120, UP * 0, 110),
}
PARTS = {"nucleus": "Knittingball", "membrane": "Guestsfordinner", "cytoplasm": ("Rolledup", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "Mistletoe", "element": "Time", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Hibiscus", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 3), ("Kitten", "Mass", 2), ("Starling", "Space", 5), ("Hare", "Charge", 2))]
HIVES = []
