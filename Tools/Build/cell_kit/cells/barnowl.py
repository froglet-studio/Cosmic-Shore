"""An owl coming down on the core without a sound, its feet already closing.

Seen from in front it is a pale face like a dish, two wings thrown up and round, and eight toes on the light. Underneath the barley
bows away from it all round, which is the only sign the wings give.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "barnowl"
SEED = 167
NAME = "Without a Sound"
DESCRIPTION = "An owl drops on the core with its feet closing round it. Thread the long feathers of its wings, meet the pale dish of its face, and dive into the barley bent flat below."
PARTS = {"nucleus": "Betterorworse", "membrane": "Lasttoleave", "cytoplasm": ("Hatchery", "even"), "sky": "Storyontopofstory"}
ORIGIN = {
    "maker": "a living owl over a field of living barley, stopped at the moment it takes hold",
    "today": "flyers hunt in flocks and in plain sight",
    "needs": "a hunter that makes no trail and no sound, and plants that lean away from whatever passes over them",
}
Y = W.unit(np.array([0.10, 0.99, 0.08]))
Z = W.unit(np.array([0.28, 0.0, 0.96]) - Y * (np.array([0.28, 0.0, 0.96]) @ Y))      # the way it faces
X = np.cross(Y, Z)
BACK, PALE, CORN = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def at(x, y, z):
    return X * x + Y * y + Z * z


BODY = B.Body(B.path([at(0, 560, -760), at(0, 740, -480), at(0, 860, -160), at(0, 830, 150)]),
              [(0, 70), (0.25, 170), (0.55, 224), (0.82, 210), (1, 150)], [(0, 60), (0.25, 140), (0.55, 188), (0.82, 180), (1, 140)], back=Y)
HC = at(0, 800, 330)
LOOK = W.unit(Z * 0.90 - Y * 0.36)
CROWN = W.unit(Y - LOOK * (Y @ LOOK))
SIDE = np.cross(CROWN, LOOK)
HEAD = B.Body(lambda s: HC + LOOK * (-190 + 260 * s), [(0, 110), (0.35, 218), (0.75, 250), (1, 226)], [(0, 104), (0.35, 200), (0.75, 226), (1, 200)], back=CROWN)


def hold(p, lo=470.0, hi=1120.0):
    """Keeps a point in the room between the core and the wall."""
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def feather(w, root, g, L, wide, droop, n, dom, name):
    """One long feather, barred across, its two halves folded a little along the shaft."""
    w.part = name
    P = np.array([hold(root + g * L * t + droop * L * t * t) for t in np.linspace(0, 1, 14)])
    s = lambda t: 0.62 + 0.62 * math.sin(math.pi * min(1, max(0, 0.12 + 0.80 * t))) - 0.25 * t
    w.rod(P, wide, 9, 60, dom, normal=n, taper=s)
    return P


def owl(w):
    w.part = "breast"
    B.tufts(w, BODY, 28, 54, lambda s, f, i, k: PALE if abs(f) > 1.5 else BACK, seed=1)
    w.part = "head"
    B.tufts(w, HEAD, 11, 46, lambda s, f, i, k: BACK, out=0.05, thick=9, seed=2)
    face = HC + LOOK * 78
    w.part = "face"                                      # two shallow dishes that meet over the beak, in one heart-shaped rim
    for m in (-1, 1):
        c = face + SIDE * m * 92 + CROWN * 8
        for r, n in ((62, 13), (98, 20), (134, 26)):
            for k in range(n):
                a = (k + 0.5) * math.tau / n
                o = SIDE * math.cos(a) + CROWN * math.sin(a)
                if (o @ SIDE) * m * r < -86:
                    continue
                p = c + o * r * (1 + 0.10 * max(0, math.sin(a))) + LOOK * (r * r / 500)
                w.plate(p, W.unit(LOOK - o * r / 260), o, (math.tau * r / n * 0.88, 9, 34), PALE)
        n = 30
        for k in range(n):
            a = (k + 0.5) * math.tau / n
            o = SIDE * math.cos(a) + CROWN * math.sin(a)
            if (o @ SIDE) * m < (-0.50 if o @ CROWN > 0 else -0.10):
                continue
            w.plate(c + o * 168 * (1 + 0.10 * max(0, math.sin(a))) + LOOK * 44, W.unit(LOOK + o * 0.5), o, (36, 14, 30), CORN)
        w.part = "eye"
        e = c + LOOK * 16 - CROWN * 4 + SIDE * m * 8
        w.plate(e + LOOK * 26, LOOK, CROWN, (30, 16, 30), PALE)
        w.ring(e, LOOK, 22, 44, 22, 7, W.BLUE, face="axis")
        w.ring(e - LOOK * 3, LOOK, 55, 24, 18, 13, W.BLUE, face="axis")
        w.part = "face"
    w.part = "beak"
    w.rod([face + CROWN * (6 - 120 * t) + LOOK * (38 + 60 * math.sin(math.pi * t * 0.72)) for t in np.linspace(0, 1, 8)], 38, 30, 22, CORN, normal=LOOK, taper=lambda t: 0.7 + 0.5 * math.sin(math.pi * min(1, t + 0.1)) - 0.4 * t)
    for k in range(9):                                   # the tail, spread to brake
        q = (k - 4) / 4
        g = W.unit(-Z * 0.60 - Y * 0.72 + X * 0.72 * q)
        feather(w, BODY.path(0.10) + X * q * 150 + g * 60 + (Y - Z) * (15 if k % 2 else -4), g, 400 - 60 * q * q, 70, at(0, -0.10, 0.12), Y - Z, lambda i, n: W.BLUE if i % 4 == 3 else BACK, "tail")
    for m in (-1, 1):
        wing(w, m)
        leg(w, m)


def wing(w, m):
    E = B.path([at(m * 130, 880, 60), at(m * 420, 1130, 190), at(m * 800, 900, 260), at(m * 1000, 560, 210), at(m * 1130, 130, 120)], 80)
    edge = lambda t: hold(E(t), hi=1080)
    w.part = "arm"
    B.Body(edge, [(0, 92), (0.4, 62), (0.8, 40), (1, 22)], [(0, 74), (0.4, 50), (0.8, 34), (1, 20)]).lay(w, 22, 42, lambda s, f, i, k: BACK, thick=11, stagger=0.5)
    N = 25
    for i in range(N):
        t = 0.04 + 0.96 * i / (N - 1)
        p = edge(t)
        o = W.unit(p)
        a = W.unit(edge(min(1, t + 0.02)) - edge(max(0, t - 0.02)))
        hand = max(0, (t - 0.52) / 0.48)
        g = W.unit(-Z * (1 - 0.45 * hand) - o * 0.24 + a * (0.12 + 1.15 * hand ** 1.3))
        L = 400 + 60 * math.sin(math.pi * t) + 120 * hand - 120 * max(0, hand - 0.8) * 5 * 0.4
        n = np.cross(g, a) if hand < 0.7 else o
        feather(w, p - o * 6, g, L, 74 - 12 * hand, -o * 0.10, o, lambda j, n: W.BLUE if j % 4 == 3 else BACK, "quill")
        if t < 0.94:
            feather(w, p + o * 22, W.unit(g + o * 0.10), L * 0.50, 70, -o * 0.10, o, CORN, "covert")
            feather(w, p - o * 34, W.unit(g - o * 0.10), L * 0.42, 70, -o * 0.05, o, PALE, "lining")


def leg(w, m):
    hip = at(m * 120, 700, 60)
    foot = W.unit(at(m * 0.40, 0.86, 0.46)) * 520
    w.part = "leg"
    B.tufts(w, B.Body(B.path([hip, at(m * 190, 640, 200), foot * 1.06], 30), [(0, 96), (0.5, 78), (1, 46)]), 8, 40, PALE, along=1, out=0.16, seed=6)
    up = W.unit(foot)
    w.part = "toe"
    for k, a in enumerate((-0.75, -0.20, 0.36, 2.75)):
        z = W.unit(Z - up * (Z @ up)) if m else Z
        side = np.cross(up, z)
        g = z * math.cos(a) + side * math.sin(a)
        L = 0.62 if k < 3 else 0.42
        w.rod([B.over(up, g, t, 474 + 44 * math.sin(math.pi * min(1, 1.2 * t / L))) for t in np.linspace(0.02, L, 11)], 48, 36, 38, CORN, normal=W.unit, taper=lambda t: 1.1 - 0.35 * t)
        w.rod([B.over(up, g, L + t, 470 - 22 * t / 0.2 + 26 * math.sin(math.pi * t / 0.2)) for t in np.linspace(0.02, 0.2, 5)], 27, 27, 25, W.BLUE, normal=W.unit, taper=lambda t: 1.1 - 0.7 * t)


def barley(w):
    """Stalks rooted at the wall below, every one bowed out from under the owl, with its long beard."""
    rm = D.Room(w)
    n = 0
    for i, d in enumerate(W.fibonacci(620)):
        h = d @ Y
        if h > -0.12 or (d @ Z > 0.45 and h > -0.62) or not rm.free(d * 960, 40, 8):
            continue
        out = W.unit(d - Y * h + Z * 1e-3)               # away from the point under it
        out = W.unit(out - d * (out @ d))
        k = 0.5 + 0.5 * math.sin(9 * math.acos(-h))      # gusts run outwards in rings
        L = 300 + 90 * ((i * 0.618) % 1)
        lean = 0.35 + 0.75 * k
        P = [hold(d * (1130 - L * t * (1 - 0.30 * lean * t)) + out * L * lean * t * t, hi=1140) for t in np.linspace(0, 1, 9)]
        w.part = "stalk"
        w.rod(P, 17, 15, 60, CORN, normal=out)
        g = W.unit(P[-1] - P[-2])
        w.part = "ear"
        s = W.unit(np.cross(g, d))
        for j in range(4):
            for m in (-1, 1):
                q = W.unit(g + s * m * 0.42)
                w.plate(P[-1] + g * 27 * j + s * m * 13, np.cross(q, s), q, (17, 17, 36), PALE)
        if n % 14 == 0:
            w.sow(P[-1] + g * 120, g, W.LEDGE)
        n += 1


def small(w):
    """The feathers it has shed in stopping, and the voles that have noticed too late."""
    rng = np.random.default_rng(SEED)
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 220, 0.18):
        c = d * rng.uniform(600, 1010)
        if n >= 44 or not rm.free(c, 74, 10):
            continue
        u, v = W.tangent_pair(W.unit(rng.normal(size=3)))
        a, L = np.cross(u, v), rng.uniform(120, 190)
        P = [c + u * L * (t - 0.5) + a * 26 * math.sin(math.pi * t) for t in np.linspace(0, 1, 7)]
        w.part = "loose feather"
        for m in (-1, 1):
            w.rod([p + v * m * 13 * math.sin(math.pi * min(1, 0.15 + 0.8 * i / 6)) for i, p in enumerate(P)], 25, 7, 26, (BACK, PALE, CORN)[n % 3], normal=a + v * m * 0.3, taper=lambda t: 0.4 + 0.8 * math.sin(math.pi * min(1, max(0, 0.1 + 0.8 * t))))
        n += 1
    w.part = "vole"
    n = 0
    for d in W.fibonacci(260):
        c = d * 1090
        if n >= 26 or d @ Y > 0.05 or not rm.free(c, 40, 0):
            continue
        up = -d
        g = W.unit(np.cross(d, Y) + d * 1e-3 + W.unit(d - Y * (d @ Y)) * 0.8)
        g = W.unit(g - d * (g @ d))
        b = np.cross(up, g)
        B.Body(lambda s: c + g * (90 * s - 40) + up * 10 * math.sin(math.pi * s), [(0, 11), (0.35, 27), (0.7, 21), (1, 7)], back=up).lay(w, 4, 24, BACK, thick=7, stagger=0.5)
        for m in (-1, 1):
            w.plate(c + g * 22 + b * m * 17 + up * 30, g, up, (17, 6, 17), PALE)
        w.rod([c - g * 40, c - g * 72 + b * 10, c - g * 104 - b * 8], 7, 7, 30, PALE, normal=up)
        n += 1


def build(w):
    owl(w)
    barley(w)
    small(w)
    B.first(w, "eye", "beak", "tail", "quill", "covert")
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, air=(430, 480))
    B.plots(w, W.LEDGE, 5, air=(640, 1050))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    B.plots(w, W.WATER, 9, air=(560, 1000))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (Z * 1180 + Y * 60 + X * 260).tolist(), "target": (Y * 330).tolist(), "fov": 106},
    "face": {"pos": (Z * 960 + Y * 440 - X * 200).tolist(), "target": (HC * 0.95).tolist(), "fov": 84},
    "wing": {"pos": (X * 760 - Y * 180 + Z * 640).tolist(), "target": at(-120, 720, -100).tolist(), "fov": 92},
    "behind": {"pos": (-Z * 1060 + Y * 420 + X * 300).tolist(), "target": (Y * 180).tolist(), "fov": 98},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Horsetail", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Time"), ("Rootvole", "Mass"), ("BarnOwl", "Time"), ("BarnOwl", "Space"), ("Cicada", "Charge"), ("Grasshopper", "Space"))]
HIVES = []
