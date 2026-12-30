"""The empty shell of a glyptodon on its side in long grass, with the core burning in it like somebody's fire.

The first person who lived in it was a glyptodon.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "glyptodon"
SEED = 1173
NAME = "It Has Been Lived in Twice"
DESCRIPTION = "It was an armadillo about as big as a small car, and it never once came out of its shell. The shell is a thousand little tiles, and every tile is a flower. When it had finished with it there it was, waterproof, facing out of the wind, and just the right size. Somebody moved in, and scratched about on the floor, and lit the fire. Come in over the tail, go round the fire, and see how the roof is made."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Skydragon", "cytoplasm": ("Ash", "streams"), "sky": "Stillgoing"}
ORIGIN = {
    "maker": "the shell of a giant armadillo that died on the plain, and whoever found it",
    "today": "what a creature leaves behind is a skeleton",
    "needs": "a creature that leaves behind a house",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, BONE, TILE = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def curve(P, lo=500, hi=1090, step=40):
    """A smooth line through all of these, kept off the core and inside the wall."""
    C = []
    Q = [P[0]] + P + [P[-1]]
    for a, b, c, d in zip(Q, Q[1:], Q[2:], Q[3:]):
        for t in np.linspace(0, 1, 16, endpoint=False):
            C.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return W.resample(np.array([hold(p, lo, hi) for p in C]), step)


AX = at(770, 650, 650)
MID = at(0, 10, -130)


def dome(d, up=0.0):
    p = MID + X * d[0] * 770 + Y * d[1] * 650 + Z * d[2] * 650
    n = W.unit(X * d[0] / 770 + Y * d[1] / 650 + Z * d[2] / 650)
    return p + n * up, n


def shell(w):
    N = 290
    for q, d in enumerate(W.fibonacci(N)):
        lip = 0.36 + 0.10 * d[1]
        if d[2] > lip:
            continue
        p, n = dome(d)
        u = W.unit(np.cross(Y + X * 0.01, n)); v = np.cross(n, u)
        w.part = "tile"                                                    # one flower: a raised middle, and seven round it
        w.plate(p + n * 10, n, v, (58, 40, 58), TILE)
        for k in range(7):
            a = k / 7 * math.tau + q
            o = u * math.cos(a) + v * math.sin(a)
            e, m = dome(W.unit(np.array([(p + o * 60 - MID) @ X / 770, (p + o * 60 - MID) @ Y / 650, (p + o * 60 - MID) @ Z / 650])))
            w.part = "petal"
            w.plate(e, m, o, (38, 22, 34), W.BLUE if k % 2 else BONE)
    for i in range(46):                                                    # and a row of knobs all round the edge
        a = i / 46 * math.tau
        z = 0.40 + 0.10 * math.sin(a); r = math.sqrt(1 - z * z)
        p, n = dome(np.array([r * math.cos(a), r * math.sin(a), z]))
        w.part = "edge"
        for k in range(3):
            w.plate(p + W.unit(n + Z * 0.6) * (8 + 30 * k), W.unit(n + Z * 0.6), at(-math.sin(a), math.cos(a), 0), (66 - 18 * k, 28, 66 - 18 * k), W.BLUE if k == 1 and i % 2 else TILE)


def tail(w):
    """It wore armour on its tail too, in rings that fit inside one another."""
    P = curve([at(-840, -420, 260), at(-640, -700, 440), at(-200, -880, 520), at(280, -850, 540), at(660, -620, 560), at(840, -300, 540)], 700, 1050, 38)
    n = len(P)
    k = [(0, 128), (0.75, 78), (1, 98)]
    b = B.Body(B.path(P), k, k)
    for i in range(n):
        s = (i + 0.5) / n; g = W.unit(b.path(min(1, s + 0.01)) - b.path(max(0, s - 0.01)))
        big = i % 3 == 0
        m = max(7, int(math.tau * b.wide(s) / (64 if big else 48)))
        for q in range(m):
            f = q / m * math.tau
            o = b.out(s, f)
            w.part = "tail"
            w.plate(hold(b.at(s, f, 14 if big else 0), 480, 1130), W.unit(o - g * (0.35 if big else 0)), g, (math.tau * b.wide(s) / m * 0.86, 30 if big else 18, 34), TILE if big else W.BLUE if (i + q) % 4 == 0 else BONE)
    for q, d in enumerate(W.fibonacci(16)):
        w.part = "club"
        c = P[-1] + d * 104
        for k in range(2):
            w.plate(hold(c + d * 28 * k, 480, 1136), d, W.unit(np.cross(d, X)), (54 - 22 * k, 32, 54 - 22 * k), TILE if k == 0 else W.BLUE)


def plain(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.70:
            continue
        p = d * (1090 + 18 * math.sin(q * 1.9))
        w.part = "ground"
        if q % 2:
            w.plate(p, -d, W.unit(np.cross(d, X)), (76, 20, 76), W.BLUE if q % 3 == 0 else GRASS)
    for q in range(34):                                                    # pampas, taller than the roof in places
        a = q * W.GOLDEN; r = 0.62 + 0.30 * ((q * 0.7549) % 1)
        c = at(math.cos(a) * 1090 * r, 0, math.sin(a) * 1090 * r)
        c = c - Y * math.sqrt(max(0, 1085 ** 2 - c @ c))
        if abs(c @ X) < 420 and c @ Z > 0:
            continue
        for k in range(4):
            b_ = k * 1.57 + q
            lean = at(math.cos(b_), 0, math.sin(b_)) * 0.16 - at(c @ X, 0, c @ Z) / 1090 * 0.45
            L = 7 + (q * 5 + k * 3) % 6
            G = [c + Y * 42 * j + lean * (42 * j + 1.6 * j * j) for j in range(L)]
            G = [g for g in G if 500 < np.linalg.norm(g) < 1125 and np.linalg.norm(((g - MID) @ X / 830, (g - MID) @ Y / 710, (g - MID) @ Z / 710)) > 1]
            if len(G) > 2:
                w.part = "grass"
                w.rod(G, 24, 18, 39, lambda j, *_, n=len(G): W.BLUE if j == n - 1 else GRASS, normal=W.unit(np.cross(Y, lean)))
                if k == 0 and len(G) == L:
                    for j in range(4):
                        w.part = "plume"
                        w.plate(hold(G[-1] + Y * (44 + 36 * j) + lean * 60, 480, 1132), Z, Y, (56 - 12 * j, 20, 34), GRASS)


def build(w):
    shell(w)
    tail(w)
    plain(w)
    B.first(w, "edge", "tile", "petal", "club", "tail", "plume", "grass", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "roof": {"pos": at(-300, -420, 520).tolist(), "target": at(140, 360, -460).tolist(), "fov": 112},
    "tail": {"pos": at(-420, -420, 960).tolist(), "target": at(260, -640, 440).tolist(), "fov": 100},
    "outside": {"pos": at(700, 760, -560).tolist(), "target": at(0, 40, -60).tolist(), "fov": 108},
}
FLORA = [
    {"species": "PampasGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PricklyPear", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Groundsel", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Armadillo", "Mass"), ("Firefly", "Charge"), ("Jerboa", "Time"), ("Vulture", "Space"))]
HIVES = []
