"""Two hands and one loop of string, and the core caught in the figure between them.

The string never ends: it goes round a finger, across, round a finger of the other hand and back, five times over, and where the core is
in its way it lies along the core. Pull any of it and all of it moves.
"""
import math

import numpy as np

import bodies as B
import room
import world as W

KEY = "catscradle"
SEED = 283
NAME = "Cat's Cradle"
DESCRIPTION = "Two hands hold one loop of string, with the core caught in the middle of the figure. Ride a string from finger to finger, slip through a diamond before it closes, and go round a thumb."
PARTS = {"nucleus": "Windings", "membrane": "Roots", "cytoplasm": ("Petal", "layers"), "sky": "Starfield"}
ORIGIN = {
    "maker": "two hands, and nobody can say whose",
    "today": "a line in a cell is a wall, and stays where it was drawn",
    "needs": "a string: one line under tension through the whole cell, which pulls tight everywhere when a vessel leans on it anywhere",
}
Y = W.unit(np.array([-0.16, 0.97, 0.18]))
Z = W.unit(np.array([0.64, 0.0, 0.77]) - Y * (np.array([0.64, 0.0, 0.77]) @ Y))      # the side a player looks from
X = np.cross(Y, Z)
SKIN = {1: W.TEAMS[1], -1: W.TEAMS[0]}
STRING = W.TEAMS[2]


def at(x, y, z):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1125.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


# One hand, palm towards the core: how far out, how high, how far to the front. The other is its mirror.
FINGERS = {
    "index": ([(850, 0, 170), (842, 230, 290), (748, 430, 330), (610, 560, 330)], 42),
    "middle": ([(868, 20, 56), (885, 280, 100), (800, 520, 116), (650, 680, 116)], 44),
    "ring": ([(862, 5, -62), (872, 255, -108), (784, 485, -126), (636, 640, -126)], 41),
    "little": ([(840, -35, -170), (828, 150, -300), (745, 320, -350), (630, 430, -360)], 35),
    "thumb": ([(800, -350, 180), (742, -230, 390), (668, -40, 500), (590, 130, 520)], 48),
}


def spot(m, name, t):
    """A point on the middle line of a finger, t from the knuckle to the tip."""
    P = [at(m * x, y, z) for x, y, z in FINGERS[name][0]]
    return B.path(np.array(smooth(P)))(t), FINGERS[name][1] * (1 - 0.26 * t)


def smooth(P, n=46):
    """Through the joints, with the bends rounded but still bends."""
    P = np.array(P)
    k = np.linspace(0, len(P) - 1, n)
    L = np.array([[np.interp(q, range(len(P)), P[:, a]) for a in range(3)] for q in k])
    for _ in range(14):
        L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
    return L


def hand(w, m):
    dom = SKIN[m]
    out = X * m
    for name, (pts, r) in FINGERS.items():
        P = smooth([at(m * x, y, z) for x, y, z in pts])
        f = B.Body(B.path(P), [(0, r * 1.05), (0.30, r * 0.94), (0.36, r * 1.02), (0.62, r * 0.84), (0.68, r * 0.90), (0.93, r * 0.70), (1, r * 0.40)], back=out)
        w.part = "finger"
        rows = max(9, int(f.length(40) / 37))
        f.lay(w, rows, 38, lambda s, q, i, k: W.BLUE if min(abs(s - 0.34), abs(s - 0.66)) < 0.5 / rows else dom, thick=16, stagger=0.5, fill=0.88)
        w.part = "tip"
        c, z, o, b = f.frame(1.0)
        w.plate(c + z * 9, z, o, (r * 0.62, 12, r * 0.62), dom)
        w.part = "nail"
        for k in (-1, 0, 1):
            w.plate(f.at(0.905, k * 0.50, 15), f.out(0.905, k * 0.50), f.frame(0.905)[1], (r * 0.36, 9, r * 1.05), W.BLUE)
    palm = B.Body(B.path(smooth([at(m * 742, -640, -10), at(m * 806, -500, 0), at(m * 850, -250, -4), at(m * 862, 45, -4)])),
                  [(0, 88), (0.18, 90), (0.45, 158), (0.75, 212), (1, 214)], [(0, 66), (0.18, 62), (0.45, 68), (0.75, 58), (1, 36)], back=out)
    w.part = "palm"
    lines = (lambda s, f: abs(s - 0.60 - 0.09 * (abs(f) - math.pi)) < 0.018, lambda s, f: abs(s - 0.76) < 0.016)
    palm.lay(w, 20, 42, lambda s, f, i, k: W.BLUE if abs(f) > 1.8 and any(q(s, f) for q in lines) else dom, thick=17, stagger=0.5, fill=0.88)
    heel = B.Body(B.path(smooth([at(m * 770, -470, 80), at(m * 768, -390, 170), at(m * 770, -300, 220)])), [(0, 60), (0.5, 92), (1, 68)], back=out)
    heel.lay(w, 6, 40, dom, thick=16, stagger=0.5, fill=0.88)
    arm = B.Body(B.path([at(m * 738, -650, -10), at(m * 640, -770, -20), at(m * 520, -890, -40), at(m * 400, -960, -70)], 40), [(0, 100), (1, 132)], [(0, 78), (1, 118)], back=out)
    w.part = "sleeve"
    arm.lay(w, 9, 52, lambda s, f, i, k: W.BLUE if i in (0, 3, 6) else STRING, thick=20, stagger=0.5, fill=0.88)
    for s in (0.3, 0.6):
        w.sow(palm.at(s, 0, 14), palm.out(s, 0), W.LEDGE)


# where the string goes, in order: finger, how far up it, on the left hand and the right by turns
WAY = [("index", 0.88), ("little", 0.88), ("thumb", 0.86), ("index", 0.56), ("little", 0.60), ("thumb", 0.80),
       ("middle", 0.88), ("ring", 0.62), ("ring", 0.88), ("middle", 0.62)]


def string(w):
    ends = []
    for i, (name, t) in enumerate(WAY):
        m = 1 if i % 2 else -1
        p, r = spot(m, name, t)
        z = W.unit(spot(m, name, min(1, t + 0.02))[0] - spot(m, name, t - 0.02)[0])
        ends.append((p, r, z, m))
    n = len(ends)
    for i in range(n):
        (p, r, z, m), (q, r2, z2, m2) = ends[i], ends[(i + 1) % n]
        w.part = "loop"                                                    # once round the finger
        w.ring(p, z, r + 21, 40, 15, 9, STRING if i % 2 else W.BLUE)
        # leave from the side of the finger that faces the other hand
        d = W.unit(q - p)
        a, b = p + W.unit(d - z * (d @ z)) * (r + 30), q + W.unit(-d + z2 * (d @ z2)) * (r2 + 30)
        lift = 486 + 34 * (i % 3)                                          # each crossing in a layer of its own
        L = [a + (b - a) * t for t in np.linspace(0, 1, 60)]
        L = np.array([hold(x, lift) for x in L])
        for _ in range(8):
            L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4
        L = W.resample(L, 38)
        w.part = "string"
        for k in range(len(L) - 1):                                        # two strands laid up into a cord
            c, g = (L[k] + L[k + 1]) / 2, W.unit(L[k + 1] - L[k])
            u, v = W.tangent_pair(g)
            u = W.unit(W.unit(c) - g * (W.unit(c) @ g))
            v = np.cross(g, u)
            for s in (0, math.pi):
                f = 1.15 * k + s
                o = u * math.cos(f) + v * math.sin(f)
                h = W.unit(g + np.cross(g, o) * 0.42)
                w.plate(c + o * 8.5, o, h, (13, 11, 35), STRING)


def build(w):
    for m in (-1, 1):
        hand(w, m)
    string(w)
    B.first(w, "nail", "loop", "tip")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 5, air=(700, 1080))
    B.plots(w, W.BASKET, 9, air=(640, 1050))
    B.plots(w, W.WATER, 9, air=(560, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(160, 700, 900).tolist(), "target": at(0, 20, 0).tolist(), "fov": 94},
    "side": {"pos": at(-700, 420, 830).tolist(), "target": at(180, 60, 0).tolist(), "fov": 100},
    "over": {"pos": at(90, 1140, 180).tolist(), "target": at(0, 0, 0).tolist(), "fov": 98},
    "string": {"pos": at(330, 600, 620).tolist(), "target": at(-420, 200, 160).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Clover", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.4},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Charge"), ("Butterfly", "Space"), ("Ladybird", "Time"), ("Silkmoth", "Mass"))]
HIVES = []
