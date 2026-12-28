"""A trilobite with a fork on the front of it, and the core on the fork.

Nobody has ever thought of a good reason for the fork.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "walliserops"
SEED = 1112
NAME = "There Is Always One Who Brings a Fork"
DESCRIPTION = "This is a trilobite. It lived on the bottom of the sea four hundred million years ago with ten thousand other kinds of trilobite, and nearly all of them managed without. The fork is as long as the rest of it. It cannot reach its mouth with it. It may be for arguing with. The core is what it has got on the end. Fly in between the prongs, and then go down its back, over the spines, to the other end."
PARTS = {"nucleus": "Stingtail", "membrane": "Museum", "cytoplasm": ("Barb", "even"), "sky": "Notseenyou"}
ORIGIN = {
    "maker": "a living trilobite of a kind that did not need to be living any more",
    "today": "a creature has what it needs",
    "needs": "a creature that grows something out in front of it because the others have not got one, and has to carry it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELL, SPINE, FORK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def polar(keys, n=60):
    """A line round the core from (degrees, distance, depth) keys. 0 degrees is +X, 90 is up."""
    k = np.asarray(keys, float)
    t = np.linspace(0, 1, len(k))
    out = []
    for s in np.linspace(0, 1, n):
        a, r, z = (float(np.interp(s, t, k[:, j])) for j in range(3))
        a = math.radians(a)
        out.append(hold(at(r * math.cos(a), r * math.sin(a), z), 480, 1125))
    out = np.array(out)
    for _ in range(3):
        out[1:-1] = (out[:-2] + 2 * out[1:-1] + out[2:]) / 4
    return B.path(out, 40)


def body(w, line, wide, tall, n, pane, look, thick=16):
    b = B.Body(line, wide, tall)
    skin(w, b, n, pane, thick, look)
    return b


LINE = polar([(118, 830, -60), (142, 830, 10), (168, 820, 60), (192, 810, 90), (214, 800, 110), (232, 795, 120)])


def trilobite(w):
    n = 22
    b = B.Body(LINE, [(0, 60), (1, 200)], None)
    for i in range(n):
        s = 0.02 + 0.74 * i / (n - 1)
        c = LINE(s); g = W.unit(LINE(s + 0.01) - LINE(max(0, s - 0.01)))
        o = W.unit(c); o = W.unit(o - g * (o @ g)); z = np.cross(g, o)     # its back is outwards, its feet to the core
        if z @ Z < 0:
            z = -z
        half = 84 + 190 * math.sin(math.pi * 0.5 * min(1, (i + 2) / 14)) 
        cols = 11
        for q in range(cols):                                              # three lobes: that is all the name means
            v = (q + 0.5) / cols * 2 - 1
            mid = abs(v) < 0.34
            lift = 58 * math.sqrt(max(0, 1 - (v / 0.36) ** 2)) + 26 if mid else 40 * (1 - ((abs(v) - 0.67) / 0.36) ** 2)
            w.part = "back"
            w.plate(hold(c + z * v * half + o * lift, 480, 1138), W.unit(o + z * (v * 0.9 if not mid else v * 1.6)), z, (39, 20, 2 * half / cols * 0.90), W.BLUE if i % 4 == 3 else SHELL)
        for m in (-1, 1):
            w.part = "side spine"                                          # and a hook at the end of every row
            R = [c + z * m * (half + 24 + 34 * u) - g * 9 * u * u + o * (20 + 10 * u) for u in range(4)]
            w.rod([hold(p, 480, 1138) for p in R], 24, 18, 32, SPINE, normal=o, taper=lambda t: 1.2 - 0.8 * t)
            if i % 2 == 0:
                w.part = "leg"
                R = [c + z * m * (half * 0.45) - o * (30 + 36 * u) + z * m * 22 * u for u in range(5)]
                w.rod([hold(p, 480, 1138) for p in R], 20, 18, 34, SPINE, normal=g, taper=lambda t: 1.2 - 0.6 * t)
        if i % 3 == 1:                                                     # a row up the middle as well
            w.part = "tall spine"
            R = [c + o * (112 + 34 * u) - g * 7 * u * u for u in range(6)]
            w.rod([p for p in R if np.linalg.norm(p) < 1130], 28, 24, 33, SPINE, normal=z, taper=lambda t: 1.2 - 0.85 * t)


def head(w):
    c = LINE(0.88); g = W.unit(LINE(0.94) - LINE(0.82)); o = W.unit(c); o = W.unit(o - g * (o @ g)); z = np.cross(g, o)
    if z @ Z < 0:
        z = -z
    w.part = "head"
    ball(w, c + o * 10, (z, o, g), (310, 138, 176), 330, (45, 24, 45), lambda q, d: W.BLUE if q % 11 == 0 else SHELL, keep=lambda d: d[1] > -0.45)
    w.part = "bump"
    ball(w, c + o * 110 + g * 34, (z, o, g), (112, 84, 124), 90, (37, 24, 37), SHELL)
    for m in (-1, 1):
        e = c + z * m * 178 + o * 146 - g * 20
        for j in range(5):                                                 # eyes in rows of beads, on a stand
            w.part = "eye"
            w.ring(hold(e + o * 26 * j, 480, 1120), o, 62 - 4 * j, 27, 22, 10, W.BLUE if j == 4 else FORK)
        R = [c + z * m * (286 + 10 * u) - g * (40 + 38 * u) + o * (10 + 0.8 * u * u) for u in range(11)]
        w.part = "cheek spine"
        w.rod([hold(p, 480, 1130) for p in R], 40, 26, 37, SPINE, normal=o, taper=lambda t: 1.2 - 0.85 * t)
    return c + g * 140 + o * 20


def fork(w, start):
    """A handle, and then three prongs that the core sits in."""
    base = at(150, -660, 60)
    H = W.resample(np.array([hold(p, 560, 1100) for p in B.bezier([start, start * 0.8 + base * 0.35 - Y * 60, base], 40)]), 38)
    b = B.Body(B.path(H), [(0, 74), (1, 60)], None)
    skin(w, b, max(4, len(H) - 1), 36, 17, lambda s, f, i, q: ("handle", W.BLUE if i % 4 == 2 else FORK))
    A = W.unit(base)
    e1 = W.unit(X - A * (X @ A)); e2 = np.cross(A, e1); e2 = e2 if e2 @ Z > 0 else -e2
    for a, far in ((0.0, 2.35), (2.02, 1.95), (-2.02, 1.95)):
        d = e1 * math.cos(a) + e2 * math.sin(a)
        L = []
        for t in np.linspace(0, 1, 70):
            th = far * t
            r = 640 - 90 * math.sin(math.pi * min(1, t * 1.25)) + 260 * max(0, t - 0.72) ** 1.0
            L.append((A * math.cos(th) + d * math.sin(th)) * r)
        R = W.resample(np.array(L), 38)
        bb = B.Body(B.path(R), [(0, 62), (0.6, 50), (1, 12)], None)
        skin(w, bb, len(R) - 1, 34, 17, lambda s, f, i, q: ("prong", W.BLUE if i % 5 == 3 else FORK))


def floor(w):
    for i in range(-13, 14):
        for j in range(-12, 13):
            x, z = 64 * i + 32 * (j % 2), 64 * j
            y = -1000 + 20 * math.sin(x / 80 + z / 130)
            p = at(x, y, z)
            if np.linalg.norm(p) > 1130:
                continue
            w.part = "mud"
            w.plate(p, Y, X, (56, 18, 56), W.BLUE if (i * 5 + j * 3) % 13 == 0 else SPINE)


def build(w):
    fork(w, head(w))
    trilobite(w)
    floor(w)
    B.first(w, "eye", "prong", "handle", "bump", "cheek spine", "head", "tall spine", "side spine", "back", "leg", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(-560, -420, 960).tolist(), "target": at(-420, -480, 100).tolist(), "fov": 105},
    "fork": {"pos": at(900, -200, 720).tolist(), "target": at(0, -120, 0).tolist(), "fov": 110},
    "back": {"pos": at(-1040, 420, 420).tolist(), "target": at(-300, 60, 60).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Walliserops", "Mass"), ("Trilobite", "Time"), ("Orthocone", "Space"), ("Eurypterid", "Charge"))]
HIVES = []
