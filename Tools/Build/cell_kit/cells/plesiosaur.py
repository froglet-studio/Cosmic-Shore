"""A plesiosaur with its neck most of the way round the core, and four long paddles going.

The neck has more bones in it than a giraffe's, a swan's and a python's idea of a neck put together.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "plesiosaur"
SEED = 1052
NAME = "Nobody Got a Clear Picture"
DESCRIPTION = "Half of this animal is neck. It rows itself along with four paddles, low down in the green water, and the head comes round the top of the core some time later to see what the rest of it is doing. Follow the neck from the shoulders up and over to the small face at the end, then come back between the paddles."
PARTS = {"nucleus": "Itsabottletop", "membrane": "Dinoswamp", "cytoplasm": ("Eelgrass", "streams"), "sky": "Kelpbeds"}
ORIGIN = {
    "maker": "a living plesiosaur, and the ammonites that it cracks open",
    "today": "a creature's head and its body are always in the same place",
    "needs": "a creature that is in two places at once: a body that rows and a head on a long line, so that whoever is watching one is met by the other",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HIDE, PADDLE, MARK = W.TEAMS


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


LINE = polar([(-146, 960, -40), (-128, 880, -10), (-108, 810, 30), (-86, 790, 50), (-62, 790, 60), (-38, 800, 60), (-8, 810, 50), (26, 830, 40), (60, 850, 60), (92, 850, 110), (120, 830, 190), (142, 790, 290)])


def paddle(w, root, mid, tip, broad):
    """A long blade, widest a third of the way out, with a pale edge in front."""
    P = W.resample(np.array([hold(p, 500, 1125) for p in B.bezier([root, mid, tip], 40)]), 52)
    n = len(P)
    for i in range(n):
        t = i / (n - 1)
        g = W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
        o = W.unit(P[i])
        o = W.unit(o - Z * 1.5 * (1 if P[i] @ Z > 0 else 1))
        o = W.unit(o - g * (o @ g))
        s = np.cross(g, o)
        half = broad * (0.45 + 1.5 * t - 1.75 * t * t) * 1.3
        m = 5
        for q in range(m):
            u = -1 + 2 * (q + 0.5) / m
            p = P[i] + s * u * half - o * 16 * u * u
            if not 480 < np.linalg.norm(p) < 1135:
                continue
            edge = q in (0, m - 1)
            w.part = "rim" if edge else "paddle"
            w.plate(p, W.unit(o + s * u * 0.2), g, (2 * half / m * 0.88, 30, 47), W.BLUE if edge and i % 2 else PADDLE)


def beast(w):
    W_ = [(0, 18), (0.10, 60), (0.20, 128), (0.30, 180), (0.40, 138), (0.48, 84), (0.60, 58), (0.95, 42), (1, 40)]
    T_ = [(0, 18), (0.10, 56), (0.20, 104), (0.30, 150), (0.40, 112), (0.48, 78), (0.60, 58), (0.95, 42), (1, 40)]

    def look(s, f, i, q):
        if s > 0.46 and i % 5 == 0:
            return "band", MARK
        if s <= 0.46 and abs(f) < 0.9 and (i * 2 + q) % 5 == 0:
            return "fleck", MARK
        return "hide", W.BLUE if (3 * i + q) % 13 == 0 else HIDE
    b = body(w, LINE, W_, T_, 78, 40, look, thick=9)
    for s, reach in ((0.385, 1), (0.215, -1)):
        c, z, o, s_ = b.frame(s)
        for m in (-1, 1):
            r = c + Z * m * 120
            mid = c * 0.99 + X * reach * 150 + Z * m * 430
            tip = at((640 if reach > 0 else -560), -420 if m > 0 else -500, 690 * m)
            paddle(w, r, mid, tip, 124 if reach > 0 else 104)
    # the small face
    c = LINE(1.0)
    g = W.unit(LINE(1.0) - LINE(0.965) + Z * 0.25 * 30)
    o = W.unit(c - g * (c @ g))
    s_ = np.cross(o, g)
    h = c + g * 96
    w.part = "head"
    ball(w, h, (s_, o, g), (100, 80, 140), 90, (42, 20, 42), lambda q, d: W.BLUE if q % 11 == 0 else HIDE)
    for m, dn in ((1, 10), (-1, -30)):                                     # two narrow jaws, a little open
        for x in (-1, 0, 1):
            w.part = "jaw"
            w.rod([hold(h + g * L + o * (dn - m * 0 - (0.16 * (L - 100) if m < 0 else -0.04 * (L - 100))) + s_ * x * (40 - 0.10 * (L - 100)), 480, 1130) for L in (150, 200, 250, 300)], 38, 24, 46, HIDE, normal=o)
        for x in (-1, 1):
            for L in (166, 214, 262):
                w.part = "tooth"
                w.plate(h + g * L + o * (dn - (0.16 * (L - 100) if m < 0 else -0.04 * (L - 100)) - m * 26) + s_ * x * (54 - 0.10 * (L - 100)), s_, o, (13, 13, 40), MARK)
    for m in (-1, 1):
        w.part = "eye"
        e = h + s_ * m * 96 + o * 34 + g * 24
        n_ = W.unit(s_ * m + o * 0.3)
        w.ring(e, n_, 36, 20, 28, 11, MARK, face="axis")
        w.plate(e + n_ * 6, n_, g, (32, 30, 32), W.BLUE)


def ammonites(w):
    """What it is about to eat: five coiled shells, keeping very still."""
    for i, (a, r, z, k) in enumerate(((168, 900, -260, 1.0), (196, 960, 200, 0.8), (208, 800, -420, 0.9), (180, 760, 560, 0.75), (222, 1000, -90, 0.7))):
        c = at(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), z)
        c = hold(c, 620, 1010)
        n = W.unit(Z + X * 0.4 * (-1) ** i)
        u = W.unit(X - n * (X @ n))
        v = np.cross(n, u)
        for j in range(24):
            th = j * 0.46
            rr = 98 * k * math.exp(-0.105 * th)
            p = c + (u * math.cos(th) + v * math.sin(th)) * rr
            w.part = "shell"
            w.plate(p, W.unit(p - c), np.cross(n, W.unit(p - c)), (62 * k * math.exp(-0.105 * th) + 8, 40 * k, 40 * k * math.exp(-0.10 * th) + 5), MARK if j % 3 else W.BLUE)


def build(w):
    beast(w)
    ammonites(w)
    B.first(w, "eye", "tooth", "jaw", "head", "band", "hide", "fleck", "rim", "paddle", "shell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-860, 120, 900).tolist(), "target": at(-520, 420, 260).tolist(), "fov": 96},
    "paddles": {"pos": at(60, -330, 1060).tolist(), "target": at(40, -620, 0).tolist(), "fov": 112},
    "neck": {"pos": at(980, 260, 520).tolist(), "target": at(200, 300, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.0},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plesiosaur", "Time"), ("Ammon", "Charge"), ("Squid", "Mass"), ("Minnow", "Space"))]
HIVES = []
