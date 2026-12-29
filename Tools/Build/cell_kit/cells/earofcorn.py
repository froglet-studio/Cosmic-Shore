"""Nobody has ever found a wild one. It cannot sow itself: the seeds are held too tight, and the coat has no way off.

It has been carried from hand to hand for nine thousand years, and in all that time it has never once been alone.
"""
import math

import numpy as np

import world as W
import wood as T

KEY = "earofcorn"
SEED = 1291
NAME = "The Ear of Corn"
DESCRIPTION = "One ear of maize with its coat pulled back and the core inside the cob. Every thread of silk leads to one seed, and every seed had its own thread. A crow has been at it, so there are gaps in the rows you can fly in by. Round the core, out at the tip, and slide home down a husk."
ORIGIN = {
    "maker": "a grass, and nine thousand years of people choosing the best one",
    "today": "a flora sows itself, whether anybody is there or not",
    "needs": "a flora that cannot let go of its seed, and a fauna that has to come and do it for it",
}
U = W.unit(np.array([0.42, 0.88, 0.22]))
G = W.unit(np.array([-0.30, 0.02, 0.95]) - U * (np.array([-0.30, 0.02, 0.95]) @ U))
S = np.cross(U, G)
LO, HI = -760.0, 985.0
COLS, ROWS = 34, 32


def P(s, v, g):
    return S * s + U * v + G * g


def out(a):
    return G * math.cos(a) + S * math.sin(a)


def cob(v):
    t = (v - LO) / (HI - LO)
    return float(np.interp(t, [0, 0.10, 0.25, 0.44, 0.62, 0.80, 0.92, 1.0], [370, 470, 525, 528, 478, 340, 200, 90]))


def pecked(a, v):
    """Where the crow has been, and where the thumb went that pulled it."""
    for b, c, wide, tall in ((0.35, 190, 0.46, 210), (2.70, -170, 0.40, 170), (-1.75, 420, 0.42, 150), (-2.35, -430, 0.24, 110)):
        d = (a - b + math.pi) % math.tau - math.pi
        if (d / wide) ** 2 + ((v - c) / tall) ** 2 < 1 + 0.25 * math.sin(7 * a + v / 60):
            return True
    return False


def build(w):
    green, red, gold = W.TEAMS
    vs = np.linspace(LO, HI, ROWS + 1)
    w.part = "kernel"
    for j in range(ROWS):
        v = (vs[j] + vs[j + 1]) / 2
        r = cob(v)
        n = COLS if r > 330 else COLS // 2 if r > 150 else COLS // 4
        dr = (cob(v + 20) - cob(v - 20)) / 40
        for i in range(n):
            a = (i + 0.5) * math.tau / n
            if pecked(a, v):
                continue
            o = out(a)
            along = W.unit(U + o * dr)
            nn = W.unit(o - U * dr)
            wide = math.tau * r / n
            h = 23 * min(1, r / 300)
            c = o * r + U * v
            dom = red if (i * COLS // n) % 17 in (3, 4) or (i * 13 + j * 7) % 41 == 0 else gold
            w.plate(c, nn, along, (wide * 0.90, h, 50), dom)                     # the seed
            w.plate(c + nn * (h / 2 + 8), nn, along, (wide * 0.58, 9, 32), dom)  # and its crown
    w.part = "cob"                                              # what is left where the seeds were: sockets
    for j in range(ROWS):
        v = (vs[j] + vs[j + 1]) / 2
        r = cob(v)
        if r < 480:
            continue
        for i in range(COLS):
            a = (i + 0.5) * math.tau / COLS
            if pecked(a, v) and not (pecked(a + 0.19, v) and pecked(a - 0.19, v) and pecked(a, v + 56) and pecked(a, v - 56)):
                o = out(a)
                w.ring(o * (r - 20) + U * v, o, 30, 26, 9, 6, red)
    # the coat, pulled back: seven leaves, ribbed, that go up a little way and then right over
    w.part = "husk"
    for k in range(7):
        a0 = k * math.tau / 7 + 0.22
        o, x = out(a0), np.cross(U, out(a0))
        far = 0.75 + 0.25 * math.sin(k * 2.4)

        def f(u, t, o=o, x=x, far=far, k=k):
            b = 2.75 * t * (0.85 + 0.15 * far)                  # the turn it makes
            R = 330 * far
            m = o * (430 + 250 * t ** 0.7 + R * 0.45 * (1 - math.cos(b))) + U * (LO + 40 + R * 1.55 * math.sin(b) - 90 * t)
            wide = 235 * math.sin(math.pi * min(1, 0.22 + 0.80 * t)) ** 0.7 * (1 - 0.35 * t)
            side = x * u * wide - o * 0.30 * wide * u * u * (1 - 1.5 * t)
            p = m + side + x * 90 * math.sin(k * 1.9) * t * t
            d = np.linalg.norm(p)
            return p * (1125 / d) if d > 1125 else p
        T.sheet(w, f, np.linspace(-1, 1, 8), np.linspace(0, 1, 21), lambda i, j: green, thick=16, skip=lambda i, j: j > 13 and (i * 5 + k) % 7 == 0, fill=0.86)
    for k in range(7):                                          # and what still hugs the foot of it
        a0 = (k + 0.5) * math.tau / 7 + 0.22
        f = lambda u, t: (lambda a, v: out(a) * (cob(v) + 82 + 40 * t) + U * v)(a0 + u * 0.40 * (1 - t) ** 0.6, LO - 40 + 430 * t)
        T.sheet(w, f, np.linspace(-1, 1, 6), np.linspace(0, 0.97, 9), green, thick=15, fill=0.88)
    w.part = "stem"
    T.stem(w, [U * v + G * 40 * math.sin(v / 90) for v in np.linspace(LO - 30, -1090, 7)], lambda t: 150 - 50 * t, 11, 50, green, thick=18)
    # the silk, out at the tip and blown to one side
    w.part = "silk"
    for k in range(64):
        a = k * W.GOLDEN
        r = 28 + 76 * math.sqrt((k + 0.5) / 64)
        L = 560 + 210 * math.sin(k * 1.7)
        blow = W.unit(S * 0.8 + G * 0.6)
        o = out(a)
        f = lambda t: o * r * (1 + 1.6 * t) + U * (HI - 40 + 120 * math.sin(math.pi * 0.60 * t) - 330 * t * t) + blow * L * t ** 1.25 + np.cross(U, blow) * 40 * math.sin(7 * t + k)
        pts = [f(t) for t in np.linspace(0, 1, 26)]
        pts = [p for p in pts if np.linalg.norm(p) < 1160]
        w.rod(W.resample(pts, 46), 12, 12, 46, red)
    # loose seeds, knocked out by the crow
    w.part = "spilt"
    for k in range(30):
        b, c = ((0.35, 190), (2.70, -170), (-1.75, 420))[k % 3]
        q = (k // 3 + 1) / 10
        p = out(b + 0.40 * math.sin(k * 2.3)) * (610 + 420 * q) + U * (c + 170 * math.sin(k * 1.7) - 120 * q)
        if 460 < np.linalg.norm(p) < 1110:
            d = W.unit(np.array([math.sin(k * 3.1), math.cos(k * 1.3), math.sin(k * 0.7 + 1)]))
            x, y = W.tangent_pair(d)
            w.plate(p, x, d, (62, 44, 60), gold)
            w.plate(p + d * 44, x, d, (36, 28, 24), red)
    for i in range(26):
        a, v = i * W.GOLDEN, -640 + 1300 * (i + 0.5) / 26
        if not pecked(a, v):
            w.sow(out(a) * (cob(v) + 46) + U * v, out(a), W.BED)
    for d in T.spread(16, 85, jitter=0.4):
        w.sow(d * (T.FLOOR + 2), d, W.WATER)


SHOTS = {
    "whole": {"pos": (out(0.75) * 1110 + U * 150).tolist(), "target": (U * -10).tolist(), "fov": 108},
    "gap": {"pos": (out(0.10) * 960 + U * 330).tolist(), "target": (out(0.42) * 420 + U * 150).tolist(), "fov": 92},
    "silk": {"pos": (out(1.0) * 760 + U * 800).tolist(), "target": (U * 860).tolist(), "fov": 100},
    "husk": {"pos": (out(2.0) * 960 + U * -560).tolist(), "target": (out(1.5) * 480 + U * -120).tolist(), "fov": 100},
}
PARTS = {"nucleus": "Allotment", "membrane": "Bakehouse", "cytoplasm": ("Harvest", "layers"), "sky": "Rushes"}
FLORA = [
    {"species": "Haircap", "element": "Space", "count": 5, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Haircap", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Beetle", "Charge"), ("Ant", "Time"), ("Ant", "Space"), ("Butterfly", "Charge"), ("Wisp", "Mass"))]
HIVES = []
