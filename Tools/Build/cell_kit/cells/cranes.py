"""One great crane folded from a single sheet, open-winged over the core, three of its own size when young, and everything it has taught to fold: long strings of small
cranes winding out from the ground, growing as they go.

All of it is paper. No surface bends; it only turns at a crease, and every crease is drawn in blue. The ground is the sheet they
were folded from, still marked with its pattern.
"""
import math

import numpy as np

import bodies as B
import detail as D
import room
import world as W

KEY = "cranes"
SEED = 103
NAME = "A Thousand Cranes"
DESCRIPTION = "A great folded crane spreads its wings over the core, and strings of smaller ones wind out from the ground. Follow a string from the first tiny crane to the last, and through the great one's folds."
PARTS = {"nucleus": "Basalt", "membrane": "Veins", "cytoplasm": ("Ash", "even"), "sky": "Starfield"}
ORIGIN = {
    "maker": "a vessel's own trail, folded instead of left: somebody sat by this core for a very long time",
    "today": "a trail is laid in a line and stays as it was laid",
    "needs": "a trail that folds: fly a crease and what you laid turns over along it and stands up",
}
TOP = W.unit(np.array([0.15, 0.93, 0.33]))
F = W.unit(np.cross(W.unit(np.array([0.95, 0.05, -0.3])), TOP))
S = np.cross(TOP, F)


def sheet(w, a, b, c, team, bar=44, thick=8, edge=True):
    """A flat triangle, laid in strips across from corner a to the side bc, each strip cut into panes. Its rim is the crease."""
    a, b, c = (np.asarray(q, float) for q in (a, b, c))
    mid = (b + c) / 2
    H = np.linalg.norm(mid - a)
    n = np.cross(b - a, c - a)
    if np.linalg.norm(n) < 1e-6:
        return
    rows = max(2, int(round(H / bar)))
    for i in range(rows):
        t = (i + 0.5) / rows
        p, q = a + (b - a) * t, a + (c - a) * t
        L = np.linalg.norm(q - p)
        k = max(1, int(round(L / (bar * 1.25))))
        for j in range(k):
            e = (j + 0.5) / k
            rim = edge and (i == rows - 1 or j in (0, k - 1)) and k > 2
            w.plate(p + (q - p) * e, n, q - p, (H / rows * 0.86, thick, L / k * 0.88), W.BLUE if rim else team)


def crane(w, c, z, o, G, team, beat, second=None):
    """The small folded crane: body a pinched kite, neck and tail two spikes, wings two folded triangles."""
    b = np.cross(z, o)
    second = team if second is None else second
    p = lambda f, s, h: c + (z * f + b * s + o * h) * G
    for m in (-1, 1):
        w.plate(p(0, 5 * m, -4), b * m + o * 0.45, z, (17 * G, 4, 34 * G), team)
        w.plate(p(4, 23 * m, 10 + 12 * beat), o - b * m * (0.3 + beat * 0.5), b * m + o * (0.3 + 0.5 * beat), (30 * G, 3.5, 24 * G), second)
        w.plate(p(1, 47 * m, 17 + 26 * beat), o - b * m * beat, b * m + o * beat, (19 * G, 3.5, 23 * G), second)
        w.add(p(-2, 66 * m, 20 + 45 * beat), W.frame(b * m + o * beat * 1.2, o), (9 * G, 3.5, 16 * G), W.BLUE)
    w.add(p(24, 0, 12), W.frame(z + o * 1.1, b), (7 * G, 7 * G, 30 * G), team)
    w.add(p(41, 0, 24), W.frame(z - o * 0.5, b), (6 * G, 6 * G, 13 * G), W.BLUE)
    w.add(p(-25, 0, 12), W.frame(-z + o * 1.0, b), (7 * G, 7 * G, 32 * G), team)


def great(w, TOP=TOP, F=F, team=0, G=1.0):
    """The great one, open-winged over the core: a kite of a body, two long wings creased down their middle, neck and tail."""
    S = np.cross(TOP, F)
    P = lambda f, s, h: (F * f + S * s) * G + TOP * (505 + (h - 505) * G + (1 - G) * 90)
    T, lining, bill = (W.TEAMS[(team + q) % 3] for q in (0, 2, 1))
    w.part = "body"
    for m in (-1, 1):                                        # the body: four faces down to a keel, four up to the back
        sheet(w, P(0, 0, 505), P(235, 0, 690), P(0, 150 * m, 700), T, bar=36)
        sheet(w, P(0, 0, 505), P(-235, 0, 690), P(0, 150 * m, 700), T, bar=36)
        sheet(w, P(0, 0, 850), P(235, 0, 705), P(0, 140 * m, 720), T, bar=36)
        sheet(w, P(0, 0, 850), P(-235, 0, 705), P(0, 140 * m, 720), T, bar=36)
        w.part = "wing"
        tip = P(-120, 1010 * m, 520)
        sheet(w, tip, P(290, 165 * m, 690), P(0, 165 * m, 775), T, bar=48)
        sheet(w, tip, P(-330, 165 * m, 680), P(-20, 165 * m, 775), T, bar=48)
        sheet(w, P(-90, 760 * m, 575), P(215, 200 * m, 648), P(-240, 200 * m, 640), lining, bar=48)
        w.part = "neck"
        sheet(w, P(735, 9 * m, 850), P(250, 9 * m, 760), P(215, 62 * m, 660), T, bar=36, edge=False)
        w.part = "tail"
        sheet(w, P(-800, 9 * m, 815), P(-250, 9 * m, 760), P(-215, 70 * m, 650), T, bar=36, edge=False)
        w.part = "head"
        sheet(w, P(905, 0, 640), P(735, 5 * m, 868), P(700, 40 * m, 800), bill, bar=26, edge=False)
        w.sow(P(0, 430 * m, 745), TOP, W.LEDGE)
        w.sow(P(0, 430 * m, 575), -TOP, W.BASKET)
    w.part = "crease"
    for a, b in ((P(735, 0, 868), P(240, 0, 775)), (P(-800, 0, 832), P(-240, 0, 775))):
        w.rod([a, b], 15, 12, 38, W.BLUE, normal=TOP)
    for m in (-1, 1):
        w.rod([P(-120, 1000 * m, 534), P(-10, 180 * m, 792)], 17, 12, 42, W.BLUE, normal=TOP)


def strings(w):
    """The strings: each starts at the ground with a crane no bigger than a hand and winds outward, and the cranes grow."""
    rm = D.Room(w)
    seeds = W.fibonacci(15)
    n = 0
    for k, d in enumerate(seeds):
        ax = W.unit(d * 0.5 + TOP * 0.9 + S * 0.3 * math.sin(k))
        t = W.TEAMS[1 + k % 2]
        r, q = 480.0, d
        prev = None
        for i in range(30):
            side = np.cross(ax, q)
            z = W.unit(side + q * 0.42)
            G = 0.95 + 0.075 * i
            p = q * r
            if r > 1175 - 82 * G:
                break
            if rm.free(p, 58 * G, 20):
                w.part = "crane"
                o = W.unit(q - z * (q @ z))
                crane(w, p, z, o, G, t, 0.65 * math.sin(0.9 * i + k), None)
                n += 1
                if prev is not None and np.linalg.norm(prev - p) < 260:
                    w.part = "string"
                    w.rod([prev + W.unit(p - prev) * 48 * G, p - W.unit(p - prev) * 48 * G], 3.5, 3.5, 26, W.BLUE, normal=q)
                prev = p
            else:
                prev = None
            step = 118 * G
            q = W.unit(q * r + z * step)
            r += step * 0.36
        rm.see()
    return n


def paper(w):
    """The sheet: the core paved in folded rhombs, up at one crease and down at the next."""
    w.part = "fold"
    pts = W.fibonacci(420)
    for k, d in enumerate(pts):
        near = np.argsort(-(pts @ d))[1:4]
        g = W.unit(np.cross(d, TOP) + 1e-6)
        s = np.cross(d, g)
        up = 0.34 * (1 if (k % 2) else -1)
        a = 0.6 * math.sin(3 * (d @ F)) + 0.5 * math.sin(4 * (d @ S))
        z = g * math.cos(a) + s * math.sin(a)
        b = np.cross(d, z)
        t = W.TEAMS[int(3 + 2.3 * math.sin(3 * (d @ S) + 2 * (d @ F))) % 3]
        for m in (-1, 1):
            w.plate(d * 449 + b * m * 12, d + b * m * up, z, (20, 6, 45), t if m > 0 or k % 3 else W.BLUE)
        if k % 9 == 0:
            q = W.unit(d + pts[near[0]])
            w.sow(q * 424, q, (W.BED, W.CLIMB)[k // 9 % 2])


def build(w):
    great(w)
    for k, (d, g) in enumerate(((-TOP * 0.45 + S, F - S * 0.3), (-TOP * 0.55 - S * 0.75 + F * 0.55, TOP + S * 0.4), (-TOP * 0.7 - F, S + TOP * 0.2))):
        d = W.unit(d)
        great(w, d, W.unit(g - d * (g @ d)), (1, 2, 1)[k], 0.52)
    paper(w)
    strings(w)
    B.plots(w, W.LEDGE, 9, parts=("wing", "body"))
    B.plots(w, W.BASKET, 9, air=(560, 760))
    B.plots(w, W.WATER, 9, air=(760, 1090))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": (W.unit(F * 0.95 + TOP * 0.42 + S * 0.55) * 1240).tolist(), "target": (TOP * 330).tolist(), "fov": 88},
    "side": {"pos": (W.unit(F - TOP * 0.25 - S * 0.12) * 1240).tolist(), "target": (TOP * 260).tolist(), "fov": 88},
    "under": {"pos": (F * 720 + TOP * 330 + S * 420).tolist(), "target": (TOP * 640).tolist(), "fov": 94},
    "string": {"pos": (W.unit(-TOP + F * 0.5) * 860).tolist(), "target": (W.unit(-TOP + S * 0.8) * 760).tolist(), "fov": 86},
}
FLORA = [
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.6},
    {"species": "Haircap", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.6},
    {"species": "AirPlant", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.7},
    {"species": "VeilLantern", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.6},
    {"species": "Thistledown", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Mass"), ("Dragonfly", "Space"), ("Silkmoth", "Time"), ("Hummingbird", "Charge"), ("Wisp", "Time"))]
HIVES = []
