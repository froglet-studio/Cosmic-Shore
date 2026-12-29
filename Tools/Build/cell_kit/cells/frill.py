"""A frilled lizard with its mouth as wide as it goes, the core in its throat, and every rib of its frill up.

It weighs about as much as a bag of sugar. When this does not work it runs away on its back legs.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "frill"
SEED = 433
NAME = "All Bluff"
DESCRIPTION = "A frilled lizard has opened its mouth round the core and put up its frill, and hopes you will not look behind it. Fly at the mouth, out across the ribs of the frill, and round the back to see how small it really is."
PARTS = {"nucleus": "Castanets", "membrane": "Dragonhoard", "cytoplasm": ("Suntrap", "arches"), "sky": "Overhang"}
ORIGIN = {
    "maker": "a living lizard that has been surprised, and is not going to say so",
    "today": "a creature that is attacked fights, runs or is eaten",
    "needs": "a bluffer: a small creature that can look three times its size for a few seconds, which sends a hunter off if the hunter has not seen it done before",
}
Y = W.unit(np.array([-0.04, 0.99, 0.06]))
Z = W.unit(np.array([-0.88, 0.0, 0.47]) - Y * (np.array([-0.88, 0.0, 0.47]) @ Y))      # out of the mouth
X = np.cross(Y, Z)
FRILL, HIDE, EARTH = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def sheet(a, t):
    """A point on the frill: `a` round from the top, `t` from throat (0) to edge (1)."""
    r = 440 + (520 + 26 * math.cos(9 * a)) * t
    return at(math.sin(a) * r * 1.03, math.cos(a) * r * 0.97, -270 + 190 * t ** 2 + 26 * math.cos(17 * a) * t)


def frill(w):
    ribs = 34
    gap = 0.11                                                              # it does not quite meet at the nape
    rows = 13
    for k in range(ribs):
        a0, a1 = (gap + (2 * math.pi - 2 * gap) * q / ribs for q in (k, k + 1))
        w.part = "rib"
        w.rod([sheet(a0, t) + Z * 13 for t in np.linspace(0.02, 1.03, 12)], 17, 17, 48, W.BLUE, normal=Z, taper=lambda u: 1.3 - 0.7 * u)
        w.part = "frill"
        for i in range(rows):
            t = (i + 0.5) / rows
            r = 440 + 520 * t
            m = 2 if r * (a1 - a0) < 118 else 3
            for q in range(m):
                a = a0 + (a1 - a0) * (0.10 + 0.80 * (q + 0.5) / m)
                p = sheet(a, t)
                g = W.unit(sheet(a, t + 0.03) - sheet(a, t - 0.03))
                s = W.unit(sheet(a + 0.02, t) - sheet(a - 0.02, t))
                spot = i in (4, 5, 9) and (k + (i > 6)) % 2 == 0
                w.plate(p, np.cross(g, s), g, (r * (a1 - a0) * 0.78 / m, 13, 520 / rows * 0.88), HIDE if spot else FRILL)
        w.part = "fringe"                                                   # a saw edge
        a = (a0 + a1) / 2
        p, g = sheet(a, 1.045), W.unit(sheet(a, 1.03) - sheet(a, 0.98))
        s = W.unit(sheet(a + 0.02, 1) - sheet(a - 0.02, 1))
        for h in (-1, 0, 1):
            w.plate(p + s * h * 44 + g * (8 if h else 20), np.cross(g, s), g, (34, 15, 42 if h else 62), HIDE)


def jaw(w, m):
    """`m` is 1 for the upper jaw and -1 for the lower. A broad U, padded inside, with teeth round the rim."""
    P = (((0, 360, -330), (0, 640, -60), (0, 760, 270), (0, 700, 600)) if m > 0 else ((0, -350, -330), (0, -590, -60), (0, -690, 260), (0, -650, 560)))
    mid = B.path(np.array([hold(at(*p), 500) for p in P]), 60)
    rows = 19
    for i in range(rows):
        s = (i + 0.5) / rows
        c = mid(s)
        g = W.unit(mid(min(1, s + 0.02)) - mid(max(0, s - 0.02)))
        o = W.unit(c - g * (c @ g))
        x = np.cross(o, g)
        half = 385 * (1 - 0.18 * s) * (1 if s < 0.62 else math.sqrt(max(0.03, 1 - ((s - 0.62) / 0.40) ** 2)))
        n = max(3, int(round(2 * half / 46)))
        for q in range(n):
            e = (q + 0.5) / n * 2 - 1
            drop = 0.00050 * (e * half) ** 2 * 1.7                          # the sides come down toward the core
            p = c + x * e * half - o * drop
            nn = W.unit(o + x * e * 0.55)
            t = W.unit(x - nn * (x @ nn))
            w.part = "palate" if m > 0 else "floor"
            if np.linalg.norm(p) > 486:
                w.plate(p, nn, t, (640 / rows * 1.15, 15, 2 * half / n * 0.90), W.BLUE if abs(e) < 0.16 and i % 2 else FRILL)
            w.part = "scalp" if m > 0 else "chin"
            pp = p + nn * (62 + 44 * (1 - e * e))
            if 480 < np.linalg.norm(pp) < 1135:
                w.plate(pp, W.unit(nn - g * 0.10), t, (640 / rows * 1.20, 20, 2 * half / n * 0.94), W.BLUE if (3 * i + q) % 11 == 0 else HIDE)
        w.part = "lip"
        for h in (-1, 1):
            p = c + x * h * (half + 12) - o * (0.00085 * half * half) + o * 24
            if np.linalg.norm(p) > 490:
                w.plate(p, W.unit(x * h), g, (58, 26, 700 / rows * 0.98), HIDE)
            if i > 3:
                q = p - o * 52
                if np.linalg.norm(q) > 486:
                    w.part = "tooth"
                    w.rod([q + o * 8, q - o * 26], 23, 20, 30, W.BLUE, normal=x * h, taper=lambda u: 1.2 - 0.6 * u)
                    w.part = "lip"
    return mid


def head(w):
    up = jaw(w, 1)
    jaw(w, -1)
    for m in (-1, 1):                                                       # eyes out on the sides under a heavy brow
        c = at(m * 372, 640, 60)
        o = W.unit(at(m * 0.80, 0.12, 0.62))
        w.part = "eye"
        w.plate(c + o * 40, o, Y, (22, 14, 92), W.BLUE)
        for i, r in enumerate((44, 68, 92)):
            w.ring(c + o * (30 - 16 * i), o, r, 23, 17, 12 + 4 * i, (EARTH, EARTH, HIDE)[i], face="axis")
        w.part = "brow"
        g = W.unit(np.cross(o, Y))
        w.rod([c + Y * (104 - 0.004 * L * L) + o * 44 + g * L for L in np.linspace(-110, 110, 7)], 60, 26, 35, HIDE, normal=Y)
        w.part = "nostril"
        q = at(m * 92, 800, 625)
        w.ring(hold(q, 480, 1100), W.unit(at(m * 0.5, 0.5, 0.7)), 25, 20, 16, 8, W.BLUE, face="axis")
    w.part = "tongue"
    for i, z in enumerate(np.linspace(-20, 470, 13)):
        half = 122 * math.sqrt(max(0.05, 1 - (z / 520) ** 4))
        c = hold(at(0, -560 - 0.12 * z + 0.0001 * z * z, z), 520)
        for q in range(5):
            e = (q - 2) / 2
            w.plate(c + X * e * half * 0.8 + Y * 20 * (1 - e * e), W.unit(Y + X * e * 0.4), Z, (half * 0.36, 24, 35), HIDE if q == 2 else FRILL)


def body(w):
    """What there is behind all that."""
    mark = lambda s, f, i, q: W.BLUE if (2 * i + q) % 9 == 0 else HIDE
    fur = lambda part, b, rows, pane, sd: (setattr(w, "part", part), B.tufts(w, b, rows, pane, mark, along=1, out=0.05, long=1.05, thick=14, seed=30 + sd))
    trunk = B.Body(B.path(np.array([at(0, -60, -560), at(0, -230, -760), at(0, -470, -830), at(0, -690, -700)])), [(0, 110), (0.35, 138), (0.7, 124), (1, 88)])
    fur("trunk", trunk, 21, 37, 0)
    for m in (-1, 1):
        arm = B.Body(B.path(np.array([hold(at(*p), 500, 1090) for p in ((m * 110, -170, -640), (m * 330, -330, -560), (m * 420, -520, -390))])), [(0, 60), (0.5, 46), (1, 32)])
        fur("arm", arm, 14, 29, 2 + m)
        w.part = "toe"
        e = arm.path(1.0)
        for j in range(5):
            b = (j - 2) * 0.42
            d = W.unit(at(m * math.sin(b + 0.5), -math.cos(b) * 0.8, 0.5))
            w.rod([hold(e + d * L, 480, 1125) for L in (14, 46, 78, 104)], 18, 18, 31, HIDE if j % 2 else W.BLUE, normal=Z, taper=lambda u: 1.2 - 0.6 * u)
        leg = B.Body(B.path(np.array([hold(at(*p), 500, 1092) for p in ((m * 70, -660, -700), (m * 330, -620, -640), (m * 400, -800, -620), (m * 330, -930, -430))])), [(0, 92), (0.35, 84), (0.7, 48), (1, 34)])
        fur("leg", leg, 20, 31, 5 + m)
        w.part = "toe"
        e = leg.path(1.0)
        for j in range(5):
            b = (j - 2) * 0.33 + m * 0.2
            d = W.unit(at(math.sin(b), -0.12, math.cos(b)))
            w.rod([hold(e + d * L, 480, 1122) for L in np.linspace(16, 200 - 24 * abs(j - 2), 6)], 22, 20, 36, HIDE if j % 2 else W.BLUE, normal=Y, taper=lambda u: 1.2 - 0.6 * u)
    tail = B.Body(B.path(np.array([hold(at(*p), 500, 1085) for p in ((0, -690, -690), (-160, -800, -720), (-520, -840, -430), (-820, -700, 60), (-760, -640, 480), (-480, -760, 640))])), [(0, 84), (0.2, 62), (1, 16)])
    w.part = "tail"
    B.tufts(w, tail, 46, 31, lambda s, f, i, q: W.BLUE if i % 5 == 0 else HIDE, along=1, out=0.05, long=1.1, thick=14, seed=50)
    w.sow(trunk.at(0.5, 0, 14), trunk.out(0.5, 0), W.CLIMB)


def earth(w):
    """Dry ground, cracked into plates: each cell of a scatter of points is one plate, tiled, with the cracks left open."""
    rm = D.Room(w)
    seeds = [d for d in W.fibonacci(120) if d @ Y < -0.30]
    S = np.array([W.unit(d + 0.05 * np.array([math.sin(7 * i), math.cos(5 * i), math.sin(3 * i + 1)])) for i, d in enumerate(seeds)])
    w.part = "earth"
    n = 0
    for d in W.fibonacci(5200):
        if d @ Y > -0.36:
            continue
        c = np.sort(S @ d)[::-1]
        if c[0] - c[1] < 0.0048:
            continue
        j = int(np.argmax(S @ d))
        lift = 12 * math.sin(j * 2.4) + 420 * (1 - c[0])                   # the edges curl up
        p = d * (1132 - lift)
        if not rm.free(p, 21, 3):
            continue
        g = W.unit(S[j] - d * (S[j] @ d) + X * 1e-6)
        w.plate(p, W.unit(-d + g * 2.2 * math.acos(min(1, c[0]))), g, (46, 17, 46), W.BLUE if j % 7 == 0 else EARTH)
        if n % 90 == 0:
            w.sow(p - d * 22, -d, W.CLIMB)
        n += 1


def build(w):
    frill(w)
    head(w)
    body(w)
    earth(w)
    B.first(w, "eye", "tooth", "nostril", "brow", "lip", "tongue", "rib", "toe", "scalp", "palate", "floor", "chin")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1105).tolist(), "target": at(0, 70, 0).tolist(), "fov": 108},
    "mouth": {"pos": at(420, 40, 960).tolist(), "target": at(-40, 260, 0).tolist(), "fov": 100},
    "side": {"pos": at(1010, 160, 330).tolist(), "target": at(0, -40, -200).tolist(), "fov": 108},
    "behind": {"pos": at(560, 330, -900).tolist(), "target": at(-60, -330, -330).tolist(), "fov": 108},
}
FLORA = [
    {"species": "Banksia", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Acacia", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Boojum", "element": "Time", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("FrilledLizard", "Charge"), ("Moloch", "Space"), ("Monitor", "Mass"), ("Grasshopper", "Time"))]
HIVES = []
