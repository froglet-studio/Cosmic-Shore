"""The core is a shell, and a hermit crab has just moved in. Behind it the others wait in a line, the biggest first and the
smallest last, winding away round the cell: each will take the shell of the one in front.

That is how hermit crabs do move house. Nobody can go until the largest has found somewhere better, and then they all go at once.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import setting
import world as W

KEY = "hermits"
SEED = 139
NAME = "Next in Line"
DESCRIPTION = "A giant hermit crab has taken the core for its shell, and the rest are queueing by size for the one it left. Weave between its legs, then follow the line down to the smallest."
PARTS = {"nucleus": "Hermitcrab", "membrane": "Nestingdolls", "cytoplasm": ("Tideline", "streams"), "sky": "Sideways"}
ORIGIN = {
    "maker": "a line of living hermit crabs, all changing houses on the same day",
    "today": "a creature's body is its own for life, and what the dead leave is only eaten",
    "needs": "a creature that lives in an empty shell and moves to a bigger one, leaving the old one for the next",
}
S = W.unit(np.array([-0.42, 0.80, -0.43]))               # the way the spire of the big shell points
F = W.unit(np.array([0.70, 0.10, 0.70]) - S * (np.array([0.70, 0.10, 0.70]) @ S))    # where the crab looks out
R = np.cross(S, F)
CRAB, SHELL, LEG = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]


def sph(lon, lat, r):
    return ((F * math.cos(lon) + R * math.sin(lon)) * math.cos(lat) + S * math.sin(lat)) * r


def house(w):
    """The whorls: one ribbed band winding up the core from the mouth to the spire, wider the lower it is."""
    turns = 3.1
    T = np.linspace(0, 1, 520)
    lon = 0.75 + T * math.tau * turns
    lat = -0.62 + 2.02 * T ** 0.80
    w.part = "whorl"
    n = 150
    for i in range(n):
        t = (i + 0.5) / n
        a, b = float(np.interp(t, T, lon)), float(np.interp(t, T, lat))
        a2, b2 = float(np.interp(t + 0.002, T, lon)), float(np.interp(t + 0.002, T, lat))
        half = 0.30 * (1 - t) ** 0.62 + 0.035
        o = W.unit(sph(a, b, 1))
        z = W.unit(sph(a2, b2, 1) - sph(a, b, 1))
        s = np.cross(z, o)
        step = np.linalg.norm(sph(float(np.interp(t + 1 / n, T, lon)), float(np.interp(t + 1 / n, T, lat)), 500) - sph(a, b, 500))
        m = 7 if t < 0.35 else 5 if t < 0.72 else 3
        for k in range(m):                               # across the band: a bulge, so that it is a tube and not a stripe
            q = ((k + 0.5) / m - 0.5) * 2
            d = W.unit(o + s * q * half)
            r = 452 + 86 * (1 - t) ** 0.5 * math.sqrt(max(0, 1 - q * q))
            if t < 0.05 and abs(q) < 0.6:
                continue
            w.plate(d * r, W.unit(d + s * q * 0.55), z, (2 * half * r / m * 0.86, 6, step * 0.86), W.BLUE if i % 6 == 5 else SHELL)
        if i % 6 == 2 and t < 0.8:                       # knobs along the shoulder
            c = o * (452 + 86 * (1 - t) ** 0.5 + 16)
            w.ring(c + s * half * 210, W.unit(o + s * 0.5), 14 + 10 * (1 - t), 22, 30 + 26 * (1 - t), 5, SHELL, face="out")
        if i % 9 == 0:
            w.sow(o * 440 - s * half * 470, o, (W.BED, W.CLIMB)[i // 9 % 2])
    w.part = "spire"
    for j in range(5):
        w.ring(S * (470 + 34 * j), S, 58 - 11 * j, 30, 20, max(5, 9 - j), W.BLUE if j == 4 else SHELL, face="out")


def limb(w, P, sizes, rows, team, joint=5, flat=1.0, pane=32):
    C = B.bezier(P, 60) if len(P) < 5 else np.array(P)
    n = len(C) - 1
    body = B.Body(lambda s: C[min(n, int(s * n))] + (C[min(n, int(s * n) + 1)] - C[min(n, int(s * n))]) * ((s * n) % 1), sizes, [(a, b * flat) for a, b in sizes])
    body.lay(w, rows, pane, lambda s, f, i, k: W.BLUE if i % joint == joint - 1 else team, thick=9, stagger=0.5)


def claw(w, c, z, up, G, team, name="claw", gape=0.42):
    """A palm, a fixed finger and one that opens, with teeth between."""
    w.part = name
    b = np.cross(up, z)
    at = lambda f, s, h: c + (z * f + b * s + up * h) * G
    palm = B.Body(lambda s: at(-20 + 190 * s, 0, 0), [(0, 40 * G), (0.35, 78 * G), (0.8, 86 * G), (1, 70 * G)], [(0, 34 * G), (0.35, 52 * G), (0.8, 54 * G), (1, 44 * G)], back=up)
    palm.lay(w, max(5, int(8 * min(1.6, G))), 36 * max(0.8, G ** 0.6), lambda s, f, i, k: W.BLUE if i % 4 == 3 and k % 2 else team, thick=9, stagger=0.5)
    for m, open_ in ((-1, 0.06), (1, gape)):
        P = [at(168 + 200 * t, m * (46 + 260 * open_ * t * (1 - 0.62 * t)) - m * 34 * t * t, 0) for t in np.linspace(0, 1, 12)]
        w.rod(P, 54 * G, 50 * G, 34 * max(0.7, G ** 0.6), lambda i, n: W.BLUE if i == n - 1 else team, normal=up, taper=lambda t: 1.1 - 0.78 * t)
        if G > 0.9:
            for t in (0.25, 0.45, 0.65):
                p = P[int(t * 11)]
                w.plate(p - b * m * 34 * G * (1.1 - 0.7 * t), up, -b * m, (15 * G, 12 * G, 22 * G), W.BLUE)


def giant(w):
    """What shows of the crab: face, stalked eyes, feelers, two claws and four legs that reach round the shell."""
    face = sph(0.0, -0.60, 1)
    front = W.unit(face)
    up = W.unit(S - front * (S @ front))
    side = np.cross(up, front)
    at = lambda f, s, h: front * (560 + f) + side * s + up * h
    w.part = "carapace"
    shield = B.Body(lambda s: at(-70 + 250 * s, 0, 14 - 40 * s), [(0, 150), (0.4, 168), (0.8, 128), (1, 72)], [(0, 104), (0.4, 116), (0.8, 84), (1, 40)], back=up)
    shield.lay(w, 12, 42, lambda s, f, i, k: W.BLUE if i % 5 == 4 and k % 2 else CRAB, thick=10, stagger=0.5)
    for m in (-1, 1):
        w.part = "eye"
        P = [at(120, m * 60, 60), at(230, m * 92, 170), at(300, m * 108, 262)]
        w.rod(P, 30, 30, 34, CRAB, normal=side)
        for g in W.fibonacci(26):
            w.plate(at(312, m * 112, 292) + g * 46, g, W.tangent_pair(g)[0], (25, 8, 25), W.BLUE if g @ front < 0.72 else LEG)
        w.part = "feeler"
        P = [at(150 + 330 * t, m * (40 + 520 * t ** 1.3), -10 + 420 * math.sin(2.3 * t)) for t in np.linspace(0, 1, 30)]
        P = [p if np.linalg.norm(p) < 1100 else W.unit(p) * 1100 for p in P]
        w.rod(P, 17, 14, 38, lambda i, n: W.BLUE if i % 4 == 3 else LEG, normal=up, taper=lambda t: 1.1 - 0.7 * t)
        for j in range(3):                               # small mouth legs
            w.rod([at(150, m * (16 + 22 * j), -40), at(225, m * (20 + 26 * j), -78), at(240, m * (12 + 20 * j), -140)], 17, 14, 32, CRAB, normal=side)
    # the great claw on its right, the lesser on its left
    for m, G, el, wr in ((1, 1.30, at(110, 400, -230), at(290, 390, -70)), (-1, 0.92, at(100, -370, -250), at(280, -340, -130))):
        w.part = "arm"
        limb(w, [at(60, m * 120, -60), at(120, m * 330, -210), el, wr], [(0, 58 * G ** 0.5), (0.5, 66 * G ** 0.5), (1, 46 * G ** 0.5)], 15, CRAB, joint=6, pane=40)
        toward = W.unit(front * 0.10 - side * m * 0.80 + up * 0.42)
        toward = W.unit(toward - W.unit(wr) * (toward @ W.unit(wr)) * 0.75)
        claw(w, wr, toward, W.unit(np.cross(toward, np.cross(W.unit(wr), toward))), G, CRAB)
    w.part = "leg"
    for m in (-1, 1):
        for j in range(2):                               # out, up over a knee, and down to the shell again far round it
            lon1, lon2 = m * (0.85 + 0.42 * j), m * (1.55 + 0.62 * j)
            lat1, lat2 = -0.72 + 0.10 * j, -0.62 + 0.42 * j
            P = B.bezier([at(-10 - 40 * j, m * 140, -70), sph(lon1, lat1 - 0.1, 900), sph((lon1 + lon2) / 2, (lat1 + lat2) / 2, 1130), sph(lon2, lat2, 800), sph(lon2 + m * 0.10, lat2 + 0.08, 600)], 60)
            limb(w, P, [(0, 66), (0.3, 63), (0.55, 50), (0.85, 33), (1, 11)], 34, LEG, joint=8, flat=0.8, pane=38)


def small(w, d, go, G, team, kind):
    """One of the queue, shell and all."""
    up = -d
    z = W.unit(go - d * (go @ d))
    b = np.cross(up, z)
    at = lambda f, s, h: d * 1000 + (z * f + b * s + up * h) * G
    own, home = W.TEAMS[team], W.TEAMS[(2, 0, 1)[team]]
    w.part = "small shell"
    ax = W.unit(-z * 0.80 + up * 0.52 + b * 0.30)        # the spire leans back
    u, v = W.tangent_pair(ax)
    turns, n = (2.4, 2.9, 3.3)[kind % 3], 34
    for i in range(n):
        t = i / (n - 1)
        a = t * math.tau * turns
        big = 66 * (1 - t) ** 0.85 + 5
        o = u * math.cos(a) + v * math.sin(a)
        c = at(4, 0, 52) + (o * big * 0.72 + ax * (150 if kind % 3 == 1 else 112) * t ** 0.8) * G
        g = np.cross(ax, o)
        for q in range(4 if t < 0.6 else 3):
            f = -1.25 + 2.5 * q / (3 if t < 0.6 else 2)
            e = W.unit(o * math.cos(f) + ax * math.sin(f))
            L = math.tau * turns * big * 1.25 / (n - 1)
            w.plate(c + e * big * 0.52 * G, e, g, (big * 0.46 * G, 8, L * 1.0 * G), W.BLUE if i % 5 == 4 else home)
    w.part = "small crab"
    head = B.Body(lambda s: at(30 + 66 * s, 0, 4), [(0, 34 * G), (0.5, 33 * G), (1, 17 * G)], [(0, 22 * G), (0.5, 21 * G), (1, 10 * G)], back=up)
    head.lay(w, 3, 24 * G, own, thick=7)
    for m in (-1, 1):
        w.rod([at(84, 14 * m, 12), at(100, 20 * m, 42)], 9 * G, 9 * G, 17 * G, own, normal=b)
        w.plate(at(103, 21 * m, 52), up, z, (15 * G, 15 * G, 15 * G), W.BLUE)
        w.rod([at(92, 9 * m, 6), at(140, 40 * m, 60), at(150, 96 * m, 84)], 4.5, 4.5, 24 * G, W.BLUE, normal=up)
        for j in range(3):
            w.rod(B.bezier([at(44 - 16 * j, 24 * m, 0), at(58 - 34 * j, 90 * m, 46), at(50 - 46 * j, 116 * m, -34)], 9), 14 * G, 11 * G, 25 * G, own, normal=z, taper=lambda t: 1.1 - 0.55 * t)
        c = (0.42, 0.27)[m < 0]
        w.rod([at(72, 26 * m, -6), at(98, 62 * m, -6), at(118, 52 * m, 0)], 19 * G, 17 * G, 22 * G, own, normal=up)
        for q in (-1, 1):
            w.rod([at(116, 50 * m + q * 60 * c * 0.5, 0), at(116 + 130 * c, 44 * m + q * 60 * c * 0.8, 4), at(116 + 230 * c, 38 * m + q * 10 * c, 6)], 62 * c * G, 46 * c * G, 60 * c * G + 4, own if q < 0 else home, normal=up, taper=lambda t: 1.1 - 0.7 * t)
    w.sow(at(-60, 0, -14), up, W.LEDGE)


def meadow(w):
    """The sea grass they live in, all lying one way with the tide."""
    e = setting.Empty(w, sph(-0.66, 0.30, 1235), 420)
    for k, d in enumerate(W.fibonacci(118)):
        c = d * 1130
        tide = W.unit(np.cross(S, d) + 0.35 * S)
        tall = 330 + 190 * ((k * 0.618) % 1)
        tips = [c - d * tall * t * 0.9 + tide * tall * 0.4 * t * t for t in (0.2, 0.5, 0.8, 1.0)]
        if min(e.clear(np.array(tips))) < 74 or not e.open(np.array(tips)).all():
            continue
        e.more += tips
        w.part = "sea grass"
        setting.seagrass(w, c, -d, tide, tall, SHELL, LEG, k, 5)


def build(w):
    house(w)
    giant(w)
    rm = D.Room(w)
    n = 0
    lon, lat = 2.05, -0.55
    G = 1.72
    for _k in range(150):                                # the line: from beside the giant, round and up to the far pole
        lon += 0.055
        if lon > 5.55:
            break
        la = -0.62 + 0.94 * min(1.35, (lon - 2.05) / math.tau) + 0.16 * math.sin(lon * 3)
        d = W.unit(sph(lon, la, 1))
        e = W.unit(sph(lon - 0.05, la - 0.05 * 0.94 / math.tau, 1))
        if not rm.free(d * 985, 112 * G, 4):
            continue
        small(w, d, e - d, G, (1, 0, 2, 1, 2)[n % 5], n)
        rm.see()
        n += 1
        G = max(0.42, G * 0.90)
        if n >= 20:
            break
    w.part = "pebble"
    rng = np.random.default_rng(SEED)
    for d in D.scatter(rng, 26, 0.45):                   # empty shells nobody wanted, adrift
        p = d * rng.uniform(680, 1080)
        if not rm.free(p, 60, 34):
            continue
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        t = W.TEAMS[int(rng.integers(0, 2))]
        for i in range(18):
            q = i / 17
            a = q * math.tau * 2.4
            big = 34 * (1 - q) ** 0.8 + 4
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(p + o * big + ax * 78 * (q - 0.4), o, np.cross(ax, o), (big * 0.9, 7, big * 0.88 + 5), W.BLUE if i % 5 == 4 else t)
    B.plots(w, W.BASKET, 9, air=(680, 1050))
    B.plots(w, W.WATER, 9, air=(620, 1060))
    B.plots(w, W.BED, 3, air=(430, 470))
    meadow(w)
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (sph(-0.66, 0.30, 1235)).tolist(), "target": (sph(0.1, -0.5, 230)).tolist(), "fov": 94},
    "face": {"pos": (sph(0.16, -0.12, 1235)).tolist(), "target": (sph(0, -0.55, 600)).tolist(), "fov": 82},
    "queue": {"pos": (sph(2.0, 0.05, 1120)).tolist(), "target": (sph(3.1, -0.35, 960)).tolist(), "fov": 88},
    "shell": {"pos": (sph(3.6, 0.95, 1220)).tolist(), "target": [0.0, 0.0, 0.0], "fov": 80},
}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "BrainCoral", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Radiolarian", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "TubeWorm", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Crab", "Charge"), ("Copepod", "Time"), ("Brittlestar", "Time"), ("Isopod", "Space"), ("Ray", "Time"))]
HIVES = []
