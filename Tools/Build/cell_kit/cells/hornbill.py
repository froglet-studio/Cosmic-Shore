"""A hornbill at the hole in a tree where its mate has walled herself in, with a fig.

She did it herself, with mud, from the inside, and left a gap as wide as a bill. She will come out when the egg has turned into somebody.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "hornbill"
SEED = 557
NAME = "Room Service"
DESCRIPTION = "A hornbill has walled herself up in a hollow tree to sit on the core, and all that shows of her is the end of her bill. He has brought a fig. He has done this eleven times today. Fly round the mud, between the two bills, and up his back."
PARTS = {"nucleus": "Nobodyaskedforanother", "membrane": "Monkeyvines", "cytoplasm": ("Hatchery", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "two living hornbills and a hollow tree",
    "today": "a nest is somewhere a creature can leave",
    "needs": "a pair that divides the work: one shuts itself in and cannot feed, the other does nothing else but feed it, and if he stops coming she has to break the wall down",
}
Y = W.unit(np.array([-0.08, 0.99, 0.06]))
Z = W.unit(np.array([0.72, 0.0, 0.69]) - Y * (np.array([0.72, 0.0, 0.69]) @ Y))
X = np.cross(Y, Z)
BILL, BARK, COAT = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
HOLE = 505.0


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def trunk(w):
    """Bark in long strips, parted round the hole like water round a stone."""
    n = 66
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        P = []
        for y in np.linspace(-960, 960, 100):
            r = 640 + 130 * (y / 960) ** 4 + 22 * math.cos(5 * a + y / 400)
            b = a + 0.05 * math.sin(y / 230 + 3 * a)
            p = at(r * math.sin(b), y, r * math.cos(b) - 150)
            f = math.hypot(p @ X, p @ Y)
            if p @ Z > 0 and f < 900:                                      # the grain bends round the hole
                push = 150 * math.exp(-((f - 300) / 330) ** 2) if f > 300 else 150
                s = 1 if p @ X > 0 else -1
                p = p + X * s * push * math.exp(-(y / 420) ** 2)
            ok = 470 < np.linalg.norm(p) < 1140 and not (p @ Z > 0 and math.hypot(p @ X, p @ Y) < HOLE + 40)
            P.append(p if ok else None)
        run = []
        for p in P + [None]:
            if p is not None:
                run.append(p)
                continue
            if len(run) > 4:
                w.part = "bark"
                w.rod(W.resample(np.array(run), 58), 46 if i % 2 else 40, 11 if i % 2 else 8, 58, W.BLUE if i % 4 == 0 else BARK, normal=lambda p: W.unit(p - Y * (p @ Y) + Z * 150))
            run = []


def mud(w):
    """The wall: pats of mud, laid ring on ring from the edge inwards, with the prints of her bill in them."""
    for k, (r, z, h) in enumerate(((HOLE - 8, 372, 40), (HOLE - 54, 408, 34), (HOLE - 100, 420, 28), (HOLE - 146, 424, 22))):
        m = int(2 * math.pi * r / 52)
        for q in range(m):
            f = 2 * math.pi * (q + 0.5 * (k % 2)) / m
            if k > 1 and abs((f - 2.45 + math.pi) % (2 * math.pi) - math.pi) < (0.85, 1.6)[k - 2]:
                continue                                                   # the gap, on his side
            if k == 3 and math.sin(f) > -0.45:
                continue                                                   # not finished at the top
            d = X * math.cos(f) + Y * math.sin(f)
            p = d * r + Z * z
            if np.linalg.norm(p) < 446:
                p = W.unit(p) * 446
            w.part = "mud"
            w.plate(p, W.unit(Z + d * 0.35), d, (47, h, 41), BARK if (q * 3 + k) % 5 == 0 else W.BLUE)


def bill(w, P, r0, tall, part, dom, casque=False):
    """A long bill, two halves, curving down."""
    P = W.resample(np.array(P), 27)
    n = len(P)
    for i in range(1, n - 1):
        t = i / (n - 1)
        g = W.unit(P[i + 1] - P[i - 1])
        s_ = W.unit(np.cross(Y, g))
        u = np.cross(g, s_)
        k = r0 * (1 - 0.80 * t ** 1.4)
        w.part = part
        for m in (-1, 1):
            w.plate(P[i] + u * 0.52 * tall * k + s_ * m * 0.62 * k, W.unit(s_ * m + u * 0.55), g, (1.05 * tall * k, 15, 24), W.BLUE if i % 7 == 3 else dom)
            w.plate(P[i] - u * 0.66 * tall * k + s_ * m * 0.50 * k, W.unit(s_ * m - u * 0.8), g, (0.72 * tall * k, 14, 24), dom)
        if casque and t < 0.60:                                            # the horn on top, turned up at the front
            q = t / 0.60
            h = 46 + 74 * q ** 3
            w.part = "casque"
            c = P[i] + u * (tall * k * 1.15 + h * 0.55 + 10) + g * 20 * q
            for m in (-1, 1):
                w.plate(c + s_ * m * 34, W.unit(s_ * m + u * 0.25), g, (h, 15, 24), W.BLUE if i % 5 == 0 else dom)
            w.plate(c + u * (h * 0.5 + 9), u, g, (60, 14, 24), COAT if q > 0.5 else dom)


def him(w):
    y0 = at(-700, -210, 430)
    body = B.Body(B.path(B.bezier([at(-660, -330, 400), at(-760, -130, 470), at(-810, 120, 510), at(-790, 330, 500), at(-740, 470, 440)], 50), 40), [(0, 70), (0.3, 150), (0.6, 156), (0.85, 112), (1, 100)], [(0, 66), (0.3, 138), (0.6, 146), (0.85, 108), (1, 98)], back=-X)
    c = at(-690, 560, 430)
    tip = at(-270, 300, 570)
    look = W.unit(at(330, -40, 120))
    bill(w, B.bezier([c + look * 96, at(-500, 650, 540), at(-330, 590, 580), tip], 60), 78, 1.0, "bill", BILL, casque=True)
    w.part = "fig"
    for d in W.fibonacci(16):
        w.plate(tip + at(16, -46, 10) + d * 36, d, W.unit(np.cross(d, Y) + X * 1e-3), (22, 13, 22), COAT)
    up = W.unit(Y - look * (Y @ look))
    s_ = np.cross(up, look)
    for m in (-1, 1):
        o = W.unit(s_ * m + look * 0.35 + up * 0.18)
        w.part = "eye"
        w.plate(c + o * 168, o, up, (36, 15, 36), W.BLUE)
        for i, r in enumerate((50,)):
            w.ring(c + o * (156 - 14 * i), o, r, 28, 17, (11, 16)[i], BILL, face="axis")
        w.part = "lash"                                                    # they do have eyelashes
        for j in range(5):
            f = (j - 2) * 0.33
            e = W.unit(up * math.cos(f) + np.cross(o, up) * math.sin(f))
            w.rod([c + o * 156 + e * 84, c + o * 164 + e * 126], 12, 12, 52, W.BLUE, normal=o)
    skull = B.Body(B.path([c - look * 118, c, c + look * 104], 20), [(0, 96), (0.5, 140), (1, 88)], [(0, 96), (0.5, 134), (1, 88)], back=up)
    w.part = "skull"
    B.tufts(w, skull, 9, 34, lambda s, f, i, q: W.BLUE if (i * 3 + q) % 13 == 0 else COAT, along=-1, out=0.12, long=1.4, thick=14, seed=5)
    w.part = "crest"
    for j in range(7):
        f = (j - 3) * 0.27
        d = W.unit(-look * 0.9 + up * 0.25 + s_ * math.sin(f) * 0.9)
        w.rod([c - look * 60 + up * 112 + s_ * 80 * math.sin(f) + d * e for e in (8, 38, 66)], 24, 13, 30, COAT, normal=up, taper=lambda u: 1.2 - 0.7 * u)
    w.part = "plumage"
    B.tufts(w, body, 18, 36, lambda s, f, i, q: W.BLUE if (i * 5 + q * 3) % 19 == 0 else COAT, along=-1, out=0.10, long=1.5, thick=15, seed=8)
    for m in (-1, 1):                                                      # wings shut, white along the edge
        for row in range(4):
            for j in range(9 - row):
                s = 0.80 - 0.072 * j - 0.04 * row
                f = m * (0.80 + 0.34 * row)
                q, o = body.at(s, f, 20 + 8 * (3 - row)), body.out(s, f)
                g = W.unit(body.path(max(0, s - 0.02)) - body.path(s))
                w.part = "wing"
                w.rod([hold(q + g * L, 480) for L in (14, 62, 110)], 36, 12, 44, BILL if row >= 2 else W.BLUE if (j + row) % 4 == 0 else COAT, normal=o)
    w.part = "tail"
    for j in range(7):                                                     # long, with one pale band
        q = (j - 3) / 3
        P = [hold(at(-640 + 62 * q, -330 - e, 390 - 20 * abs(q)) + X * q * e * 0.16, 480, 1135) for e in np.linspace(10, 600 - 50 * abs(q), 16)]
        for a in range(len(P) - 1):
            w.plate((P[a] + P[a + 1]) / 2, W.unit(Z - X * 0.5), P[a + 1] - P[a], (43, 13, np.linalg.norm(P[a + 1] - P[a]) * 0.92), BILL if 9 <= a <= 11 else W.BLUE if j % 3 == 0 else COAT)
    w.part = "foot"
    for h in (-1, 1):
        a = y0 + Y * h * 60 + X * 60
        for j in range(4):
            g = W.unit(X * 0.9 + Y * (j - 1.5) * 0.6 - Z * 0.25)
            w.rod([a + g * e for e in (20, 58, 96, 126)], 22, 20, 36, BILL, normal=Z)


def her(w):
    bill(w, B.bezier([at(-150, 60, 474), at(-215, 130, 520), at(-262, 170, 580), at(-340, 180, 640)], 40), 56, 0.9, "her bill", BILL)


def bough(w):
    """The fig tree's own bough, on the other side, with what is left of the figs."""
    P = W.resample(np.array([hold(p, 480, 1120) for p in B.bezier([at(560, 330, 200), at(760, 480, 320), at(850, 300, 560), at(760, -60, 700), at(640, -420, 640)], 80)]), 46)
    for i in range(1, len(P) - 1):
        r = 62 * (1 - 0.72 * i / len(P))
        w.part = "bough"
        w.ring(P[i], W.unit(P[i + 1] - P[i - 1]), r, 41, 16, max(6, int(2 * math.pi * r / 42)), W.BLUE if i % 5 == 0 else BARK)
    for i in range(3, len(P) - 1, 2):
        g = W.unit(P[i + 1] - P[i - 1])
        a = i * 2.4
        x, y = W.tangent_pair(g)
        o = x * math.cos(a) + y * math.sin(a)
        r = 62 * (1 - 0.72 * i / len(P))
        for m in (0, 1, 2):
            d = W.unit(np.cross(o, g) - g * 0.4) if m == 2 else W.unit(o * (1 if m else -1) + g * 0.5)
            base = P[i] + d * (r + 16)
            nn = W.unit(np.cross(d, g))
            w.part = "leaf"
            for j in range(4):
                wd = (46, 92, 82, 38)[j]
                for h in (-1, 1):
                    p = base + d * (24 + 42 * j) + W.unit(np.cross(nn, d)) * h * wd * 0.27
                    if 470 < np.linalg.norm(p) < 1145:
                        w.plate(p, W.unit(nn + W.unit(np.cross(nn, d)) * h * 0.3), d, (wd * 0.62, 24, 39), W.BLUE if j == 1 else BILL)
        if i % 4 == 3:
            c = P[i] - Y * (r + 70)
            w.part = "fig"
            w.rod([P[i] - Y * (r + 6), P[i] - Y * (r + 34)], 10, 10, 26, BARK, normal=Z)
            for d in W.fibonacci(18):
                if 460 < np.linalg.norm(c) < 1080:
                    w.plate(c + d * 40, d, W.unit(np.cross(d, Y) + X * 1e-3), (24, 13, 24), BILL if i % 8 == 3 else COAT)
    w.part = "stone"                                                       # the stones of eleven others, under the hole
    for j in range(26):
        a = j * W.GOLDEN
        w.plate(at(150 * math.cos(a) * math.sqrt(j / 26) * 2.0 - 60, -900 + 14 * (j % 3), 420 + 220 * math.sin(a) * math.sqrt(j / 26)), Y, X, (26, 24, 26), BILL)


def build(w):
    trunk(w)
    mud(w)
    him(w)
    her(w)
    bough(w)
    B.first(w, "eye", "lash", "crest", "skull", "bill", "her bill", "casque", "fig", "foot", "wing", "tail", "plumage", "mud", "bough", "leaf", "bark")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(60, 40, 1150).tolist(), "target": at(-40, 20, 0).tolist(), "fov": 112},
    "bills": {"pos": at(-250, 420, 1050).tolist(), "target": at(-430, 420, 440).tolist(), "fov": 96},
    "back": {"pos": at(-1040, -260, 480).tolist(), "target": at(-560, 330, 420).tolist(), "fov": 104},
    "figs": {"pos": at(300, -420, 1050).tolist(), "target": at(560, 120, 300).tolist(), "fov": 100},
}
FLORA = [
    {"species": "StranglerFig", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BirdOfParadise", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Staghorn", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Charge"), ("Draco", "Time"), ("Cicada", "Space"), ("Longhorn", "Mass"))]
HIVES = []
