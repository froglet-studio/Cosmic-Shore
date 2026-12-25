"""A moray eel with its mouth wide open and a shrimp inside it, doing its teeth.

Neither of them has moved for some time. It is the most trusting thing on the reef.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "moray"
SEED = 613
NAME = "You Missed a Bit"
DESCRIPTION = "A moray eel has come out of the reef, gone over the top of the core and opened its mouth, and a shrimp has climbed in to do its teeth. Fly in over the lower jaw, go round behind the shrimp, and come out again before anybody shuts anything. Two more shrimps are waiting."
PARTS = {"nucleus": "Meander", "membrane": "Kelp", "cytoplasm": ("Drop", "even"), "sky": "Lattice"}
ORIGIN = {
    "maker": "a living moray, and three living shrimps that know what they are doing",
    "today": "what eats and what is eaten are never still in the same place",
    "needs": "a truce: a small creature that feeds on what sticks to a big one, and a big one that holds still and opens up for it",
}
Y = W.unit(np.array([0.05, 0.99, 0.10]))
Z = W.unit(np.array([0.20, 0.0, 0.98]) - Y * (np.array([0.20, 0.0, 0.98]) @ Y))
X = np.cross(Y, Z)
REEF, EEL, SHRIMP = W.TEAMS
HINGE = (170.0, 745.0, 330.0)


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def skin(w, body, n, pane, thick, look):
    """One plate deep, laid as hoops. `look(s, f, i, q)` gives a plate's part and colour, or None to leave it out."""
    for i in range(n):
        s = (i + 0.5) / n
        m = max(5, int(math.tau * math.sqrt((body.wide(s) ** 2 + body.tall(s) ** 2) / 2) / pane))
        L = np.linalg.norm(body.path(min(1, s + 0.5 / n)) - body.path(max(0, s - 0.5 / n)))
        g = W.unit(body.path(min(1, s + 0.01)) - body.path(max(0, s - 0.01)))
        for q in range(m):
            f = ((q + 0.5) / m * math.tau + math.pi) % math.tau - math.pi
            got = look(s, f, i, q)
            p = body.at(s, f, 0)
            if got is None or not 470 < np.linalg.norm(p) < 1140:
                continue
            w.part = got[0]
            w.plate(p, body.out(s, f), g, (np.linalg.norm(body.at(s, f + math.pi / m) - body.at(s, f - math.pi / m)) * 0.90, thick, L * 0.90), got[1])


def eel(w):
    H = at(*HINGE)
    body = B.Body(B.path(B.bezier([at(240, -800, 260), at(860, -560, 330), at(880, 60, 200), at(660, 640, 230), H], 90), 70),
                  [(0, 70), (0.3, 104), (0.7, 118), (0.9, 126), (1, 104)], [(0, 84), (0.3, 134), (0.7, 150), (0.9, 176), (1, 140)], back=W.unit(X + Y))
    def look(s, f, i, q):
        spot = math.sin(i * 1.9 + 2.2 * math.sin(q * 1.3)) * math.cos(q * 1.7 + i * 0.31) > 0.52
        return ("hide", W.BLUE if spot else EEL)
    skin(w, body, 48, 46, 17, look)
    w.part = "fin"                                                         # one long ribbon, all down the back
    for j in range(60):
        s = 0.06 + 0.80 * j / 59
        c, z, up, _b = body.frame(s)
        out = W.unit(c - z * (c @ z))                                      # the outside of the curve
        r = 78 + 14 * math.sin(j * 0.9)
        for k in range(2):
            p = c + out * (body.tall(s) + 32 + r * k * 0.62)
            if np.linalg.norm(p) < 1130:
                w.plate(p, np.cross(z, out), W.unit(out - z * 0.35), (24, 12, r * 0.55), REEF if k else W.BLUE)


def head(w):
    H = at(*HINGE)
    g, up = -X, Y
    side = np.cross(up, g)
    L = 430.0
    for jaw, tilt in ((1, 0.34), (-1, -0.42)):
        a = W.unit(g * math.cos(tilt) + up * math.sin(tilt))
        o = W.unit(up * jaw - a * (up * jaw @ a))
        n = 13
        for i in range(n):
            t = (i + 0.5) / n
            wd = 112 * (1 - 0.62 * t ** 1.6)
            ht = (150 if jaw > 0 else 88) * (1 - 0.66 * t ** 1.3)
            c = H + a * (L * t - 20)
            m = max(5, int(3.0 * (wd + ht) / 2 / 42))
            for q in range(m):
                f = -1.52 + 3.04 * (q + 0.5) / m
                d = o * math.cos(f) * ht + side * math.sin(f) * wd
                nn = W.unit(o * math.cos(f) / ht + side * math.sin(f) / wd)
                w.part = "jaw"
                w.plate(c + d, nn, a, (3.04 * (wd + ht) / 2 / m * 0.88, 17, L / n * 0.90), W.BLUE if (i * 3 + q * 2) % 7 == 0 else EEL)
            if i % 1 == 0 and t > 0.12:                                    # the lining, which has never been so clean
                k = max(2, int(2 * wd / 52))
                for q in range(k):
                    u = (q + 0.5) / k * 2 - 1
                    w.part = "lining"
                    w.plate(c + side * u * wd * 0.72 + o * 14, o, a, (2 * wd * 0.72 / k * 0.88, 12, L / n * 0.86), REEF)
        w.part = "tooth"
        for m in (-1, 1):
            for j in range(9):
                t = 0.20 + 0.76 * j / 8
                wd = 112 * (1 - 0.62 * t ** 1.6)
                r = H + a * (L * t - 20) + side * m * (wd - 4) - o * 18
                h = 58 - 18 * (j % 2)
                w.plate(r - o * h * 0.5, side * m, o + a * 0.15, (17, 13, h), W.BLUE)
    for m in (-1, 1):
        a = W.unit(g * math.cos(0.34) + up * math.sin(0.34))
        o = W.unit(up - a * (up @ a))
        c = H + a * 205
        d = W.unit(o * 0.30 + side * m * 0.95)
        p = c + o * 62 + side * m * 92
        w.part = "eye"
        w.plate(p + d * 40, d, a, (42, 16, 42), W.BLUE)
        w.ring(p + d * 28, d, 54, 28, 18, 11, SHRIMP, face="axis")
        w.part = "nostril"
        w.rod([H + a * 396 + o * 62 + side * m * 26 + (o + a * 0.6) * e for e in (0, 30, 56)], 18, 18, 30, REEF, normal=side)


def shrimp(w, c, fwd, up, k):
    """White whiskers three times as long as itself, so that anybody can see who it is."""
    z, y = W.unit(fwd), W.unit(up - W.unit(fwd) * (up @ W.unit(fwd)))
    x = np.cross(y, z)
    w.part = "shrimp"
    P = [c + z * 70 * k + y * 6 * k, c + z * 10 * k + y * 26 * k, c - z * 60 * k + y * 14 * k, c - z * 112 * k - y * 40 * k]
    body = B.Body(B.path(B.bezier(P, 20), 16), [(0, 17 * k), (0.35, 32 * k), (0.8, 22 * k), (1, 12 * k)], [(0, 17 * k), (0.35, 38 * k), (0.8, 24 * k), (1, 12 * k)], back=y)
    skin(w, body, 9, 24 * k, 12, lambda s, f, i, q: ("shrimp", W.BLUE if abs(f) < 0.5 else SHRIMP))
    for j in range(5):
        d = W.unit(-y * 0.7 - z * 0.7 + x * (j - 2) * 0.35)
        w.part = "shrimp tail"
        w.rod([P[-1] + d * e * k for e in (30, 60)], 16 * k, 10, 28 * k, W.BLUE if j == 2 else SHRIMP, normal=y)
    for m in (-1, 1):
        for j in range(4):
            a = c + z * (40 - 30 * j) * k + x * m * 26 * k - y * 14 * k
            w.part = "leg"
            w.rod([a, a + (x * m * 40 + y * 10) * k, a + (x * m * 66 - y * 46) * k], 10, 10, 40 * k, SHRIMP, normal=z)
        a = c + z * 74 * k + x * m * 14 * k
        w.part = "claw"
        w.rod([a, a + (z * 50 + x * m * 30 + y * 6) * k, a + (z * 104 + x * m * 8 - y * 14) * k], 13 * k, 12, 44 * k, SHRIMP, normal=y)
        for j in range(3):
            tip = a + (z * (120 - 60 * j) + x * m * (110 + 60 * j) + y * (150 + 40 * j)) * k
            w.part = "whisker"
            Q = [hold(p, 480, 1130) for p in B.bezier([a, a + (z * 60 + y * 90 + x * m * 30) * k, tip], 14)]
            w.rod(W.resample(np.array(Q), 34), 9, 9, 33, W.BLUE, normal=z)


def shrimps(w):
    H = at(*HINGE)
    a = W.unit(-X * math.cos(0.42) - Y * math.sin(0.42))
    shrimp(w, H + a * 255 + Y * 66 + Z * 6, W.unit(X * 0.9 + Y * 0.55), Y, 1.25)
    shrimp(w, at(-560, 470, 420), W.unit(X * 0.8 + Y * 0.6 - Z * 0.1), W.unit(Y - X * 0.3), 1.6)
    shrimp(w, at(-760, 60, 430), W.unit(X * 0.5 + Y * 0.8), W.unit(Y * 0.4 - X), 1.6)


def reef(w):
    """A tower of coral with a hole in it, and the queue standing on ledges up the far side."""
    rng = np.random.default_rng(4)
    rm = D.Room(w)
    for tier, (x0, y0, z0, R) in enumerate(((-760, -60, 330, 190), (-560, 330, 330, 170), (-800, -420, 200, 210), (120, -860, 120, 300), (-380, -760, 330, 230), (560, -800, 60, 200))):
        for ring in range(4):
            n = 5 + 5 * ring
            for j in range(n):
                f = 2 * math.pi * j / n + ring
                r = R * (ring + 0.55) / 4
                p = at(x0 + r * math.cos(f), y0 + 0.12 * r + 9 * math.sin(f * 5), z0 + r * math.sin(f) * 0.8)
                if 480 < np.linalg.norm(p) < 1130 and rm.free(p, 24, 2):
                    w.part = "table"
                    w.plate(p, W.unit(Y + at(math.cos(f), 0, math.sin(f)) * -0.12), at(math.cos(f), 0, math.sin(f)), (2 * math.pi * r / n * 0.86, 20, R / 4 * 0.88), W.BLUE if ring == 3 else REEF)
        foot = at(x0 * 0.98, y0 - 40, z0 * 0.8)
        d = W.unit(foot * at(1, 0, 1) + Y * -300)
        w.part = "stem"
        w.rod([hold(foot + d * e, 480, 1130) for e in (0, 60, 120, 180)], 74, 70, 56, REEF, normal=Z, taper=lambda u: 0.8 + 0.5 * u)
    rm.see()
    n = 0
    for i in range(900):                                                   # sponges, tubes standing in bunches
        a, y = i * W.GOLDEN, -0.98 + 0.75 * ((i * 0.6180) % 1)
        d = at(math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y))
        p = d * rng.uniform(800, 960)
        if (d @ Z > 0.35 and d @ Y > -0.72) or not rm.free(p, 70, 5):
            continue
        h = rng.uniform(90, 170)
        g = W.unit(Y * 1.1 + d * 0.2)
        r = rng.uniform(26, 40)
        for k in range(int(h / 42)):
            q = p + g * 42 * k
            if 490 < np.linalg.norm(q) < 1110:
                w.part = "sponge"
                w.ring(q, g, r * (1 + 0.12 * k), 38, 13, 7, SHRIMP if n % 2 else REEF)
        rm.see()
        n += 1
        if n >= 34:
            break


def build(w):
    head(w)
    shrimps(w)
    eel(w)
    reef(w)
    B.first(w, "eye", "tooth", "nostril", "shrimp", "claw", "whisker", "shrimp tail", "leg", "jaw", "lining", "hide", "fin", "table", "stem", "sponge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 80, 1150).tolist(), "target": at(0, 60, 0).tolist(), "fov": 110},
    "mouth": {"pos": at(-330, 800, 1010).tolist(), "target": at(-40, 760, 320).tolist(), "fov": 84},
    "inside": {"pos": at(-560, 700, 560).tolist(), "target": at(200, 740, 320).tolist(), "fov": 96},
    "queue": {"pos": at(-420, 60, 1060).tolist(), "target": at(-660, 180, 380).tolist(), "fov": 88},
}
FLORA = [
    {"species": "BrainCoral", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "TubeWorm", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FeatherStar", "Mass"), ("MantisShrimp", "Charge"), ("Angelfish", "Time"), ("Brittlestar", "Space"))]
HIVES = []
