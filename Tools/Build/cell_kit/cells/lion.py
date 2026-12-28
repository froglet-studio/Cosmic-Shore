"""A lion facing into the wind with the core at the end of his nose.

His face is a shell bent round the back of the core, and out of its edge comes the mane: three depths of long locks that blow back,
out and round until they are the walls. Everything in it runs the way the wind runs.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "lion"
SEED = 233
NAME = "Into the Wind"
DESCRIPTION = "A lion looks straight at you round the core. Fly in along the long locks of his mane, out from one eye to the other, under the chin and through his whiskers."
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Windmill", "cytoplasm": ("Blowyday", "streams"), "sky": "Tuskers"}
ORIGIN = {
    "maker": "a living lion on a rise above living grass, facing the weather",
    "today": "nothing in a cell knows which way the wind blows",
    "needs": "a wind: one direction the whole cell agrees on, that hair, grass and motes lean along and a vessel can ride",
}
Y = W.unit(np.array([0.08, 0.99, -0.06]))
Z = W.unit(np.array([0.50, 0.0, -0.86]) - Y * (np.array([0.50, 0.0, -0.86]) @ Y))      # the way he faces
X = np.cross(Y, Z)
MANE, FACE, INNER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=470.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def turn(q, a):
    """q round from straight behind the core, in the direction `a` from up."""
    return -Z * math.cos(q) + (Y * math.cos(a) + X * math.sin(a)) * math.sin(q)


def bump(x, y, sx, sy):
    return math.exp(-(x / sx) ** 2 - (y / sy) ** 2)


def skin(x, y, lift=0.0):
    """x across and y up, as angles from straight behind the core. The ridges stand toward the core."""
    r = 850.0
    r -= 80 * bump(abs(x) - 0.34, y + 1.06, 0.32, 0.22)                    # the two pads of the muzzle
    r -= 50 * bump(x, y + 0.3, 0.26, 0.9)                                  # the long bridge of the nose
    r -= 60 * bump(abs(x) - 0.92, y - 0.62, 0.40, 0.12)                    # the brow
    r += 46 * bump(abs(x) - 1.0, y - 0.32, 0.26, 0.17)                     # the eye's hollow
    return turn(math.hypot(x, y), math.atan2(x, y)) * (r - lift)


EYE = (1.0, 0.32)


def edge(a):
    """How far the face reaches, by direction from up."""
    return 1.42 + 0.05 * math.cos(2 * a)


def face(w):
    n = 41
    for j in range(n):
        y = -1.5 + 3.0 * (j + 0.5) / n
        for i in range(n):
            x = -1.5 + 3.0 * (i + 0.5) / n
            if math.hypot(x, y) > edge(math.atan2(x, y)) or math.hypot((abs(x) - EYE[0]) / 1.4, y - EYE[1] - 0.25 * (abs(x) - EYE[0])) < 0.17:
                continue
            d = skin(x, y)
            u, v = skin(x + 0.02, y) - skin(x - 0.02, y), skin(x, y + 0.02) - skin(x, y - 0.02)
            w.part = "face"
            dom = FACE
            if -1.04 < y < -0.74 and abs(x) < 0.07 + 1.05 * (y + 1.04):
                dom = MANE                                              # the nose
            elif abs(x) < 0.05 and y < -1.0 or -1.27 < y + 0.35 * abs(x) < -1.19 and abs(x) < 0.7:
                dom = MANE                                              # the mouth
            elif y < -0.80 and abs(x) < 0.78 or 0.60 < y < 0.74 and 0.72 < abs(x) < 1.1:
                dom = INNER                                               # pale muzzle, pale over the eyes
            elif abs(abs(x) - 0.52 - 0.9 * (y + 0.45)) < 0.075 and -0.55 < y < 0.12:
                dom = MANE                                              # the dark line down from the eye
            w.plate(d, np.cross(u, v), v, (np.linalg.norm(u) / 0.04 * 3.0 / n * 0.88, 17, np.linalg.norm(v) / 0.04 * 3.0 / n * 0.88), dom)
    for m in (-1, 1):
        w.part = "eye"
        p = skin(m * EYE[0], EYE[1], 6)
        nrm = W.unit(-W.unit(p) + Z * 0.7)
        w.ring(p + nrm * 44, nrm, 36, 72, 22, 9, W.BLUE, face="axis")
        w.ring(p + nrm * 22, nrm, 118, 84, 20, 17, MANE, face="axis")
        w.ring(p + nrm * 2, nrm, 186, 50, 24, 25, INNER, face="axis")
        w.part = "ear"
        c = turn(1.26, m * 0.66) * 800
        nn = W.unit(-W.unit(c) + Z * 0.8)
        up = turn(1.4, m * 0.70) - turn(1.3, m * 0.70)
        up = W.unit(up - nn * (up @ nn))
        side = np.cross(up, nn)
        for i in range(5):
            r0, n1 = 56 + 54 * i, 6 + 3 * i
            for k in range(n1):
                b = -math.pi * 0.62 + math.pi * 1.24 * (k + 0.5) / n1
                o = up * math.cos(b) + side * math.sin(b)
                w.plate(c + o * r0 + nn * (26 + 16 * i), W.unit(nn - o * 0.4), o, (r0 * math.pi * 1.24 / n1 * 0.9, 17, 49), INNER if i < 3 else MANE)
        w.part = "whisker"
        for j in range(3):
            for k in range(4):
                p = skin(m * (0.44 + 0.09 * k), -0.96 - 0.10 * j, 8)
                g = W.unit(X * m * (0.9 + 0.1 * k) + Z * (0.9 - 0.12 * j) + Y * (0.16 - 0.16 * j))
                w.rod([hold(p + g * 480 * t - Y * 80 * t * t) for t in np.linspace(0, 1, 8)], 10, 10, 62, FACE, normal=Y, taper=lambda t: 1.2 - 0.6 * t)
    w.part = "chin"
    for k in range(30):
        x = (k / 29 - 0.5) * 1.0
        p = skin(x, -1.38 + 0.12 * abs(x))
        g = W.unit(-Y * 0.6 + Z + X * x * 0.6)
        w.rod([hold(p + g * 210 * t - Y * 60 * t * t) for t in np.linspace(0, 1, 5)], 36, 15, 50, INNER, normal=Y, taper=lambda t: 1.2 - 0.8 * t)


def mane(w):
    """Locks in three depths. Each leaves the face outward, then bends with the wind."""
    wind = W.unit(Z * 0.35 + X * 0.80 + Y * 0.18)
    for depth, (n, q0, r0, L, dom, wide) in enumerate(((66, 0.0, 850, 380, INNER, 50), (58, 0.02, 930, 700, MANE, 56), (50, 0.06, 1030, 980, MANE, 62))):
        w.part = "mane"
        for k in range(n):
            a = (k + 0.33 * depth) / n * math.tau
            if depth == 0 and abs(abs(a if a < math.pi else a - math.tau) - 0.66) < 0.22:
                continue                                                  # room for the ears
            long = L * (1 + 0.16 * math.sin(5 * a + depth) - 0.20 * max(0, math.cos(a)))
            P = [turn(edge(a) + q0, a) * r0]
            g = W.unit(turn(edge(a) + 0.3, a) - turn(edge(a), a))
            steps = max(6, int(long / 62))
            for i in range(steps):                                        # follow the skin of the shell, turned by the wind
                p = P[-1]
                o = W.unit(p)
                t = (i + 1) / steps
                pull = wind + np.cross(o, wind) * 0.5 * math.sin(4 * a + 5 * t)
                g = W.unit(g + (pull - o * (pull @ o)) * 0.13 * t + (Y * 0.0))
                g = W.unit(g - o * (g @ o))
                r = r0 + (20 + 26 * depth) * math.sin(7 * t + k * 1.7) - 40 * t
                P.append(W.unit(p + g * long / steps) * min(1115, r))
                if P[-1] @ Z > 470:
                    break
            tone = INNER if depth and k % 5 == 4 else dom
            w.rod(P, wide, 19, 62, tone, normal=W.unit, taper=lambda t: 0.75 + 0.55 * math.sin(math.pi * min(1, 0.2 + 0.75 * t)) - 0.55 * t)


def savanna(w):
    """Grass at the wall below, every blade over on the same wind."""
    wind = W.unit(Z * 0.35 + X * 0.80)
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(760)):
        h = d @ Y
        if h > -0.52 or not rm.free(d * 1080, 30, 5):
            continue
        g = W.unit(wind - d * (wind @ d))
        L = 190 + 120 * ((i * 0.618) % 1)
        lean = 0.75 + 0.35 * math.sin(6 * (d @ X) + 4 * (d @ Z))
        w.part = "grass"
        w.rod([hold(d * (1150 - L * t * (1 - 0.3 * lean * t)) + g * L * lean * t * t, hi=1150) for t in np.linspace(0, 1, 6)], 24, 10, 50, FACE, normal=g, taper=lambda t: 1.2 - 0.8 * t)
        if n % 9 == 0:
            w.sow(d * 1060, -d, W.LEDGE)
        n += 1
        if n % 20 == 0:
            rm.see()


def build(w):
    face(w)
    mane(w)
    savanna(w)
    B.first(w, "eye", "ear", "whisker", "chin")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.BASKET, 6, air=(600, 1050))
    B.plots(w, W.LEDGE, 5, air=(600, 1080))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1165 + Y * 60).tolist(), "target": (-Y * 10).tolist(), "fov": 108},
    "side": {"pos": (-X * 760 + Z * 860 + Y * 160).tolist(), "target": (-Z * 160).tolist(), "fov": 104},
    "face": {"pos": (X * 330 + Z * 560 + Y * 330).tolist(), "target": (-X * 330 - Z * 560 - Y * 60).tolist(), "fov": 96},
    "chin": {"pos": (-X * 330 - Y * 760 + Z * 700).tolist(), "target": (-Z * 260 - Y * 60).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Space", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "CottonGrass", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Lion", "Time"), ("Lion", "Mass"), ("Gazelle", "Time"), ("Gazelle", "Space"), ("Egret", "Charge"))]
HIVES = []
