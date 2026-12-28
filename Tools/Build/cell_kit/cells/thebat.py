"""A great bat asleep head down, with its wings wrapped round the core to keep the light in.

The wings are the room. Each hangs from its wrist like half an umbrella: four long fingers spread down and round, skin stretched between
them, and a scalloped hem from tip to tip. They nearly meet in front, and the gap is the way in. The colony hangs all round, wrapped too.
"""
import math

import numpy as np

import bodies as B
import detail as D
import land
import room
import world as W

KEY = "thebat"
SEED = 157
NAME = "Lights Out"
DESCRIPTION = "A great bat hangs asleep with its wings wrapped round the core. Slip in where the wings nearly meet, circle the light behind the thin skin, and leave under the scalloped hem."
PARTS = {"nucleus": "Gargoyle", "membrane": "Bats", "cytoplasm": ("Roost", "even"), "sky": "Elder"}
ORIGIN = {
    "maker": "a living bat that came home at dawn and shut the light away so that the colony could sleep",
    "today": "creatures keep no hours: the cell is the same all day",
    "needs": "night and day in a cell, with creatures that hang still in one and pour out in the other",
}
Y = W.unit(np.array([0.22, 0.95, -0.20]))                # up, towards the bough it hangs from
F = W.unit(np.array([0.72, 0.0, 0.69]) - Y * (np.array([0.72, 0.0, 0.69]) @ Y))      # the side where the wings nearly meet
X = np.cross(Y, F)
SKIN, BONE, FUR = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]
TIPS = (0.24, 0.92, 1.62, 2.34, 2.95)                    # where the hem touches a finger, from the front gap round to the body
WRIST = (0.95, 0.92)


def sph(lon, lat, r):
    return ((F * math.cos(lon) + X * math.sin(lon)) * math.cos(lat) + Y * math.sin(lat)) * r


def hem(a):
    """How low the wing hangs at longitude a: lowest at the finger tips and drawn up between them."""
    for p, q in zip(TIPS[:-1], TIPS[1:]):
        if a <= q:
            return -0.92 + 0.30 * math.sin(math.pi * min(1, max(0, (a - p) / (q - p)))) ** 0.8
    return -0.92


def top(a):
    return 0.80 + 0.20 * math.exp(-((a - WRIST[0]) / 0.5) ** 2) - 0.10 * math.sin(a)


def out(a, t):
    """How far off the core: drawn in at the top, belled at the hem, taut between the fingers."""
    near = min(abs(a - q) for q in TIPS)
    return 660 + 105 * t ** 1.5 - 34 * min(1, near / 0.34)


def skin(a, t):
    return top(a) + (hem(a) - top(a)) * t


def wings(w):
    for m in (-1, 1):
        w.part = "skin"
        rows = 19
        for i in range(rows):
            t = (i + 0.5) / rows
            mid = skin(1.6, t)
            n = max(8, int((TIPS[-1] - TIPS[0]) * 690 * math.cos(mid) / 56))
            for k in range(n):
                a = TIPS[0] + (TIPS[-1] - TIPS[0]) * (k + 0.5) / n
                if min(abs(a - q) for q in TIPS) < 0.035:
                    continue
                da, dt = (TIPS[-1] - TIPS[0]) / n / 2, 0.5 / rows
                p = lambda x, y: sph(m * x, skin(x, y), out(x, y))
                x, y = p(a + da, t) - p(a - da, t), p(a, t + dt) - p(a, t - dt)
                w.plate(p(a, t), np.cross(x, y), y, (np.linalg.norm(x) * 0.90, 7, np.linalg.norm(y) * 0.88), W.BLUE if i == rows - 1 else SKIN)
        w.part = "finger"
        for j, q in enumerate(TIPS[:-1]):                # from the wrist, over the top edge, down to the hem and a little past it
            P = []
            for t in np.linspace(0, 1.05, 30):
                a = WRIST[0] + (q - WRIST[0]) * min(1, 1.5 * t) ** 0.7
                lat = WRIST[1] + 0.10 + (-0.95 - WRIST[1] - 0.10) * t
                P.append(sph(m * a, lat, 694 + 105 * min(1, t) ** 1.5))
            w.rod(P, 39, 31, 47, lambda i, n: W.BLUE if i % 7 == 6 else BONE, normal=lambda p: p, taper=lambda t: 1.15 - 0.55 * t)
            w.sow(P[-1], W.unit(P[-1]), W.LEDGE)
        w.part = "arm"
        wr = sph(m * WRIST[0], WRIST[1] + 0.08, 715)
        P = [sph(m * 2.75, 0.55, 850), sph(m * 2.0, 0.85, 900), wr * 1.05]
        B.Body(B.path(P, 40), [(0, 78), (0.5, 60), (1, 50)]).lay(w, 13, 42, lambda s, f, i, k: W.BLUE if i % 5 == 4 else BONE, thick=9, stagger=0.5)
        w.part = "thumb"
        w.rod([wr * 1.03, wr * 1.13 + Y * 40, wr * 1.19 + Y * 10 + F * 60], 34, 27, 34, W.BLUE, normal=X, taper=lambda t: 1.1 - 0.7 * t)


TORSO = B.Body(B.path([sph(math.pi, 1.02, 900), sph(math.pi, 0.62, 960), sph(math.pi, -0.05, 990), sph(math.pi, -0.55, 900)], 60),
               [(0, 70), (0.25, 150), (0.6, 196), (0.88, 160), (1, 116)], [(0, 60), (0.25, 116), (0.6, 142), (0.88, 128), (1, 100)])
LOOK = W.unit(F * 0.72 - Y * 0.62)                       # the face, under the back hem, looking in and down
HC = sph(math.pi, -0.80, 860)
CROWN = W.unit(-Y - LOOK * (-Y @ LOOK))
HEAD = B.Body(lambda s: HC + LOOK * (-120 + 300 * s), [(0, 80), (0.25, 142), (0.5, 146), (0.72, 92), (1, 50)], [(0, 76), (0.25, 130), (0.5, 126), (0.72, 76), (1, 42)], back=CROWN)


def bat(w):
    w.part = "fur"
    B.tufts(w, TORSO, 24, 52, lambda s, f, i, k: W.BLUE if i % 8 == 6 and k % 2 else FUR, along=1, thick=12, seed=1)
    w.part = "head"
    B.tufts(w, HEAD, 13, 40, lambda s, f, i, k: W.BLUE if s > 0.93 else FUR, out=0.05, thick=12, seed=2)
    b = np.cross(CROWN, LOOK)
    for m in (-1, 1):
        w.part = "ear"                                   # huge, ribbed, and pointing straight down
        root = HEAD.at(0.34, m * 0.62, -4)
        g = W.unit(CROWN * 0.86 + b * m * 0.42 + LOOK * 0.10)
        s = W.unit(np.cross(g, LOOK))
        face = np.cross(s, g)
        face = face if face @ LOOK > 0 else -face
        for i in range(8):
            t = (i + 0.5) / 8
            half = 108 * math.sin(math.pi * (0.20 + 0.78 * t)) ** 0.8
            n = 4 if half > 80 else 3 if half > 50 else 2
            for k in range(n):
                q = ((k + 0.5) / n - 0.5) * 2
                w.plate(root + g * 236 * t + s * half * q + face * 46 * q * q, face - s * q * 0.7, g, (2 * half / n * 0.88, 9, 26), W.BLUE if i == 7 else (BONE if 0 < k < n - 1 else FUR))
        w.part = "eye"
        w.ring(HEAD.at(0.62, m * 0.80, 6), HEAD.out(0.62, m * 0.80), 13, 13, 11, 6, W.BLUE, face="axis")
        w.part = "leg"
        foot = Y * 1075 - F * 330 + X * m * 90
        w.rod([TORSO.at(0.06, m * 1.2), foot * 0.96 - Y * 40, foot], 46, 39, 40, FUR, normal=X, taper=lambda t: 1.1 - 0.4 * t)
        for k in range(4):
            u = X * (k - 1.5) * 24
            w.rod([foot + u, foot + u + Y * 34 + F * 34, foot + u + Y * 8 + F * 78], 15, 15, 26, W.BLUE, normal=X)


def bough(w, P, r, name="bough", leaves=True):
    """Bark in long twisted plates, with leaves in pairs."""
    w.part = name
    body = B.Body(B.path(P, 80), [(0, r * 0.5), (0.3, r), (0.7, r * 0.9), (1, r * 0.3)])
    L = body.length()
    rows = max(8, int(L / 74))
    body.lay(w, rows, 40, lambda s, f, i, k: W.BLUE if (i + k) % 9 == 0 else BONE, thick=9, stagger=0.5)
    if not leaves:
        return body
    w.part = "leaf"
    for i in range(1, int(L / 88)):
        s = i * 88 / L
        c, z, o, b = body.frame(s)
        m = 1 if i % 2 else -1
        g = W.unit(b * m + z * 0.55 - W.unit(c) * 0.45)      # leaves hang, clear of the wall
        for t, half in ((0, 17), (1, 29), (2, 25), (3, 12)):
            w.plate(c + g * (r + 22 + 36 * t) - W.unit(c) * 5 * t * t, o, g, (2 * half, 7, 33), W.BLUE if t == 3 else SKIN)
    return body


def cocoon(w, p, G, team, look):
    """One of the colony, hanging wrapped up: ribs of folded wing, two ears below."""
    up = W.unit(p)
    x = W.unit(look - up * (look @ up))
    y = np.cross(up, x)
    t = W.TEAMS[team]
    w.part = "small bat"
    at = lambda a, h: p - up * h * G + (x * math.cos(a) + y * math.sin(a)) * 52 * G * math.sin(math.pi * min(1, 0.10 + 0.80 * h / 170)) ** 0.7
    for k in range(8):
        a = (k + 0.5) * math.tau / 8
        w.rod([at(a + 0.25 * math.sin(h / 60), h) for h in np.linspace(18, 168, 8)], 31 * G, 7, 37 * G, lambda i, n, k=k: W.BLUE if i == n - 1 else (t if k % 4 else BONE), normal=lambda q: q - p + up * ((p - q) @ up), taper=lambda q: 0.6 + 0.6 * math.sin(math.pi * min(1, max(0, q))))
    hc = p - up * 186 * G + x * 10 * G
    for g in W.fibonacci(9):
        w.plate(hc + g * 23 * G, g, W.tangent_pair(g)[0], (23 * G, 12, 23 * G), FUR)
    for m in (-1, 1):
        w.plate(hc - up * 40 * G + y * m * 21 * G, x, -up + y * m * 0.35, (22 * G, 6, 46 * G), FUR)
        w.rod([p + y * m * 12 * G - up * 20 * G, p + y * m * 12 * G], 11 * G, 11 * G, 20 * G, FUR, normal=x)
    w.sow(p - up * 90 * G - x * 60 * G, -x, W.BASKET)


def colony(w):
    rng = np.random.default_rng(SEED)
    bough(w, [W.unit(p) * 1118 for p in (Y * 1080 - F * 330 - X * 520, Y * 1125 - F * 330, Y * 1070 - F * 300 + X * 560)], 46)     # bent along the wall
    rm = D.Room(w)
    n = 0
    for d in D.scatter(rng, 80, 0.30):
        lat = d @ Y
        if lat > 0.86 or d @ F > 0.80 or not rm.free(d * 1000, 130, 20):
            continue
        u = W.unit(np.cross(d, Y))                       # each on a twig of its own that runs level
        G = rng.uniform(0.95, 1.25)
        bough(w, [B.over(d, u, -0.20, 1118), d * 1150, B.over(d, u, 0.22, 1112)], 24, "twig", leaves=False)
        for m in (-1, 1) if n % 3 else (0,):
            cocoon(w, B.over(d, u, 0.075 * m, 1096), G, (0, 2, 2)[(n + m) % 3], -Y + rng.normal(size=3) * 0.3)
        rm.see()
        n += 1
        if n >= 22:
            break


def build(w):
    wings(w)
    bat(w)
    colony(w)
    B.plots(w, W.BED, 9, air=(430, 470))
    B.plots(w, W.CLIMB, 9, parts=("bough", "twig"))
    B.plots(w, W.LEDGE, 5, parts=("finger",))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    room.open_starts(w)
    land.first(w, "eye")


SHOTS = {
    "whole": {"pos": (F * 1130 - Y * 180 + X * 330).tolist(), "target": (-Y * 40).tolist(), "fov": 92},
    "gap": {"pos": (F * 1000 - Y * 250).tolist(), "target": (Y * 60).tolist(), "fov": 84},
    "face": {"pos": sph(math.pi - 0.75, -0.72, 1230).tolist(), "target": sph(math.pi, -0.55, 720).tolist(), "fov": 82},
    "inside": {"pos": sph(0.25, 0.0, 555).tolist(), "target": sph(1.5, 0.0, 640).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.5},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "BeardLichen", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Time"), ("Flittermouse", "Space"), ("Silkmoth", "Time"), ("Silkmoth", "Charge"), ("Beetle", "Mass"), ("Wisp", "Time"))]
HIVES = []
