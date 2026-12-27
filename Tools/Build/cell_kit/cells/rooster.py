"""A cockerel on a rail with the sun coming up behind it, and the sun is the core.

It has thrown its head back and opened its beak. Its tail goes up and over the core in one fountain of long feathers and comes down on the
far side of the world.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "rooster"
SEED = 313
NAME = "First Light"
DESCRIPTION = "A cockerel crows and the core comes up behind it. Follow one long tail feather over the top and down the far side, then come back through the open beak."
PARTS = {"nucleus": "Henhouse", "membrane": "Weathercocks", "cytoplasm": ("Crackofdawn", "streams"), "sky": "Twentytofive"}
ORIGIN = {
    "maker": "a living cockerel, sure that it is the one who does this every morning",
    "today": "it is always the same hour in every cell",
    "needs": "a morning: a cell that is dark until something in it calls, and then lights from the core outwards",
}
Y = W.unit(np.array([0.10, 0.99, 0.10]))
Z = W.unit(np.array([0.72, 0.0, -0.69]) - Y * (np.array([0.72, 0.0, -0.69]) @ Y))      # the way it faces
X = np.cross(Y, Z)
PLUME, HACKLE, BODY = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=462.0, hi=1130.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


TRUNK = B.Body(B.path(B.bezier([at(0, 250, 470), at(0, -10, 560), at(0, -250, 700), at(0, -90, 900), at(0, 190, 830)], 60)),
               [(0, 104), (0.2, 156), (0.5, 196), (0.75, 176), (1, 120)], [(0, 84), (0.2, 112), (0.5, 150), (0.75, 150), (1, 116)], back=None)
NECK = B.Body(B.path(B.bezier([at(0, 130, 850), at(0, 340, 820), at(0, 480, 660), at(0, 610, 640)], 40)), [(0, 146), (0.5, 104), (1, 66)], [(0, 146), (0.5, 104), (1, 66)])


def feather(w, P, wide, face, dom, tip, step=44, part="plume", thick=8):
    """A quill, and a vane either side that leans to the tip."""
    w.part = part
    P = W.resample(np.array(P), step)
    n = len(P) - 1
    for i in range(n):
        c, g = (P[i] + P[i + 1]) / 2, W.unit(P[i + 1] - P[i])
        o = face(c)
        o = W.unit(o - g * (o @ g))
        s = np.cross(g, o)
        t = (i + 0.5) / n
        wd = wide * (0.40 + 0.60 * math.sin(math.pi * min(1, 0.12 + 0.86 * t)) ** 0.6)
        w.plate(c, o, g, (8, thick * 1.8, step * 0.9), W.BLUE)
        for m in (-1, 1):
            z = W.unit(g + s * m * 0.55)
            w.plate(c + s * m * (wd * 0.27 + 7), W.unit(o - s * m * 0.16), z, (step * 0.60, thick, wd * 0.52), tip if t > 0.86 else dom)


def bird(w):
    w.part = "body"
    B.tufts(w, TRUNK, 17, 44, lambda s, f, i, k: W.BLUE if (i + 2 * k) % 9 == 0 else BODY, along=-1, out=0.22, long=1.35, thick=11, seed=2)
    w.part = "hackle"                                                      # the cape of the neck, long and narrow, all hanging down
    B.tufts(w, NECK, 13, 25, lambda s, f, i, k: W.BLUE if k % 6 == 0 else HACKLE, along=-1, out=0.30, long=2.0, thick=9, seed=3)
    # the head, thrown back
    look = W.unit(at(0, 0.52, 0.85))
    up = W.unit(at(0, 0.85, -0.52))
    c = NECK.path(1.0) + look * 20 + Y * 26
    skull = B.Body(B.path([c - look * 62, c, c + look * 76], 20), [(0, 44), (0.45, 62), (1, 38)], [(0, 48), (0.45, 66), (1, 42)], back=up)
    w.part = "head"
    skull.lay(w, 6, 25, PLUME, thick=11, stagger=0.5, fill=0.89)
    beak = c + look * 80
    w.part = "beak"
    for m, dom in ((1, HACKLE), (-1, HACKLE)):                             # open as far as it goes
        g = W.unit(look + up * m * 0.48)
        o = W.unit(up * m - g * (up * m @ g))
        for k in range(4):
            wd = 58 * (1 - 0.23 * k)
            for q in (-1, 1):
                w.plate(beak + g * (18 + 34 * k) + X * q * wd * 0.22 + o * 8, W.unit(o + X * q * 0.7), g, (wd * 0.46, 12, 31), dom)
    w.part = "tongue"
    w.rod([beak + look * L + up * 0.0012 * L * L for L in (0, 30, 60, 88)], 21, 8, 27, W.BLUE, normal=up, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "comb"                                                        # five tall points along the crown
    for k in range(5):
        q = k / 4
        r0 = c + look * (66 - 132 * q) + up * (62 - 26 * abs(q - 0.45))
        g = W.unit(up - look * (0.15 + 0.85 * q))
        h = 96 * (0.72 + 0.42 * math.sin(math.pi * (0.2 + 0.6 * q)))
        for j in range(3):
            p = r0 + g * h * (j + 0.4) / 3
            if np.linalg.norm(p) < 1130:
                w.plate(p, X, g, (36 * (1 - 0.29 * j), 15, h / 3 * 0.9), PLUME)
    for m in (-1, 1):
        w.part = "wattle"
        r0 = c + look * 44 - up * 66 + X * m * 20
        w.rod([r0 - Y * L + X * m * 0.10 * L for L in (0, 32, 64, 96)], 40, 13, 31, PLUME, normal=X, taper=lambda t: 0.7 + 0.6 * math.sin(math.pi * (0.2 + 0.7 * t)))
        w.part = "eye"
        p, o = skull.at(0.55, m * 1.35, 6), skull.out(0.55, m * 1.35)
        w.ring(p + o * 5, o, 11, 14, 12, 6, W.BLUE, face="axis")
        w.ring(p, o, 29, 17, 12, 11, HACKLE, face="axis")
        # a wing held a little open, in three rows
        r0 = TRUNK.at(0.70, m * 1.35, 10)
        for row, (n, L, wd, dom) in enumerate(((7, 120, 48, HACKLE), (8, 200, 44, BODY), (8, 300, 42, PLUME))):
            for k in range(n):
                q = k / (n - 1)
                root = r0 + (TRUNK.at(0.42, m * 1.25, 10) - r0) * q * 0.9 + X * m * (18 - 6 * row)
                g = W.unit(-Z * (0.55 + 0.55 * q) - Y * (0.95 - 0.8 * q) + X * m * (0.42 - 0.13 * row))
                P = [hold(root + g * L * t + W.unit(root) * 26 * t * t, 474) for t in np.linspace(0.06, 1, 6)]
                feather(w, P, wd, lambda p, m=m: X * m + W.unit(p) * 0.6, dom, W.BLUE, step=40, part="wing")
        # legs, scaled, with a spur
        w.part = "leg"
        hip = TRUNK.path(0.50) + X * m * 90 - Y * 110
        knee, foot = at(m * 125, -440, 640), at(m * 110, -650, 690)
        thigh = B.Body(B.path(B.bezier([hip, (hip + knee) / 2 + Z * 30, knee], 20)), [(0, 92), (1, 40)])
        B.tufts(w, thigh, 6, 34, BODY, along=1, out=0.2, long=1.4, thick=10, seed=5 + m)
        shank = B.Body(B.path([knee, (knee + foot) / 2, foot], 20), 25)
        shank.lay(w, 7, 24, lambda s, f, i, k: W.BLUE if i % 2 else HACKLE, thick=12, fill=0.9)
        w.part = "toe"
        w.rod([knee * 0.35 + foot * 0.65 - Z * L + Y * 0.004 * L * L for L in (20, 52, 84)], 19, 19, 31, W.BLUE, normal=X, taper=lambda t: 1.1 - 0.8 * t)
        for a, L in ((0.0, 150), (0.62, 128), (-0.62, 128), (math.pi, 84)):
            g = Z * math.cos(a) + X * math.sin(a)
            w.rod([foot + g * q - Y * (24 + 34 * (q / L) ** 3) for q in np.linspace(22, L, 5)], 25, 23, L / 4.6, HACKLE, normal=Y, taper=lambda t: 1.1 - 0.5 * t)
    for s in (0.34, 0.6):
        w.sow(TRUNK.at(s, 0, 16), TRUNK.out(s, 0), W.CLIMB)


def tail(w):
    """Two dozen sickles in a fountain. The long ones come down behind the world."""
    root = at(0, 260, 520)
    n = 23
    for k in range(n):
        q = (k - (n - 1) / 2) / ((n - 1) / 2)                              # -1 to 1 across
        layer = k % 3
        far = 1.0 - 0.45 * abs(q) ** 1.5 - 0.12 * layer                    # the middle ones reach furthest
        high = 1090 - 78 * layer - 60 * abs(q)
        P = [hold(root + X * q * 66, 500)]
        for t in np.linspace(0.08, 1, 26):
            a = 0.62 - 3.15 * far * t                                      # round over the core in the plane it stands in
            spread = 1.02 * q * math.sin(math.pi * min(1, 0.12 + 0.62 * t)) + 0.10 * math.sin(4 * t + k)
            d = (Y * math.cos(a) + Z * math.sin(a)) * math.cos(spread) + X * math.sin(spread)
            r = 520 + (high - 520) * math.sin(math.pi * min(0.5, 0.95 * t)) ** 0.9
            P.append(W.unit(d) * r)
        P = np.array(P)
        for _ in range(4):
            P[1:-1] = (P[:-2] + 2 * P[1:-1] + P[2:]) / 4
        feather(w, P, 78 - 8 * layer, W.unit, (PLUME, BODY, PLUME)[layer], HACKLE, step=47)


def rail(w):
    """The top bar of a gate, following the wall, with two posts."""
    w.part = "rail"
    P = [W.unit(at(1000 * math.sin(a), -750, 750 * math.cos(a))) * 1055 for a in np.linspace(-1.15, 1.15, 40)]
    bar = B.Body(B.path(np.array(P)), 44, 36, back=Y)
    bar.lay(w, 34, 40, lambda s, f, i, k: W.BLUE if (i * 3 + k) % 8 == 0 else BODY, thick=17, stagger=0.5, fill=0.89)
    rm = D.Room(w)
    w.part = "straw"
    n = 0
    for i, d in enumerate(W.fibonacci(420)):
        if d @ Y > -0.62 or not rm.free(d * 1110, 40, 5):
            continue
        u, v = W.tangent_pair(d)
        for k in range(3):
            a = i * 2.4 + k * 0.9
            g = W.unit(u * math.cos(a) + v * math.sin(a) - d * 0.35)
            w.rod([d * 1146 + g * L for L in (10, 50, 90, 130)], 13, 9, 38, HACKLE if (i + k) % 4 else W.BLUE, normal=d, taper=lambda t: 1.1 - 0.5 * t)
        if n % 8 == 0:
            w.sow(d * 1110, -d, W.LEDGE)
        n += 1


def build(w):
    bird(w)
    tail(w)
    rail(w)
    B.first(w, "eye", "beak", "tongue", "comb", "wattle", "head", "toe")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 3, air=(700, 1080))
    B.plots(w, W.CLIMB, 6, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(1090, 120, 330).tolist(), "target": at(0, 40, 120).tolist(), "fov": 98},
    "head": {"pos": at(560, 620, 960).tolist(), "target": at(0, 680, 700).tolist(), "fov": 84},
    "tail": {"pos": at(-620, 760, -560).tolist(), "target": at(0, 200, 160).tolist(), "fov": 100},
    "front": {"pos": at(260, 60, 1130).tolist(), "target": at(0, 160, 0).tolist(), "fov": 100},
}
FLORA = [
    {"species": "Sunflower", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Maize", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Blowball", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Ladybird", "Time"), ("Mouse", "Space"), ("Bee", "Charge"))]
HIVES = []
