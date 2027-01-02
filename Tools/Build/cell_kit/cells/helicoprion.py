"""A helicoprion in profile, with its one row of teeth wound up in its lower jaw and the core at the middle of the winding.

It never lost a tooth. It rolled the old ones up and kept them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "helicoprion"
SEED = 1183
NAME = "Nobody Knew Where It Went"
DESCRIPTION = "All anybody ever found was the teeth, and they were in a spiral, like a circular saw. For a hundred years people tried to work out where on the shark it went. They put it on the end of its nose, curled up. They put it on its tail. They put it on its back. It goes in the bottom jaw, in the middle, and nobody would have believed you. Start at the core with the smallest teeth, which are the oldest, and follow them round and out until they are bigger than you are."
PARTS = {"nucleus": "Dinohall", "membrane": "Ithasbeenfed", "cytoplasm": ("Ordovician", "even"), "sky": "Notyetthought"}
ORIGIN = {
    "maker": "a living helicoprion in a warm sea",
    "today": "a creature loses its old teeth",
    "needs": "a creature that keeps every tooth it ever had, in order",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, SHARK, TOOTH = W.TEAMS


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


A = W.unit(at(0.10, 0.06, 0.99))                                           # we see it from the side
S_ = W.unit(X - A * (X @ A)); U = np.cross(A, S_)


def flat(a, r, z=0.0):
    """On the wheel: a turns from the snout, over the top."""
    return (S_ * math.cos(a) + U * math.sin(a)) * r + A * z


TURNS = 2.35


def whorl(w):
    th = 0.0
    top = TURNS * math.tau
    i = 0
    while th < top:
        s = th / top
        r = 474 + 225 * s ** 1.15 * 1.0
        big = 0.40 + 1.30 * s
        step = 62 * big / r * 0.92
        a = -0.35 - top + th                                               # it ends at the front of the jaw, pointing up
        o = flat(a, 1.0); g = flat(a + math.pi / 2, 1.0)
        z = 0.0
        w.part = "root"
        for m in (-1, 1):
            w.plate(flat(a, r, m * 20), W.unit(o + A * m * 0.3), g, (38, 24, r * step * 0.92), W.BLUE if i % 4 == 0 else SEA)
        L = 104 * big
        w.part = "tooth"
        n = max(2, int(L / 34))
        for k in range(n):                                                 # a blade, leaning back
            t = (k + 0.5) / n
            p = flat(a, r + 24 + L * t) - g * 16 * t * big
            if np.linalg.norm(p) < 1120:
                w.plate(p, A, W.unit(o - g * 0.18), (max(12, 54 * big * (1 - t) ** 0.8), 48 - 22 * t, L / n * 0.9), W.BLUE if k == n - 1 else TOOTH)
        th += step; i += 1


def shark(w):
    P = curve([at(520, 760, -330), at(150, 940, -330), at(-330, 880, -330), at(-720, 580, -330), at(-900, 120, -360), at(-820, -330, -480), at(-520, -560, -720), at(-120, -560, -880)], 700, 1000, 42)
    P = [hold(at(1010, 330, -160), 480, 1078)] + list(P)
    P = curve(P, 700, 1078, 42)
    n = len(P)
    k = [(0, 34), (0.07, 92), (0.24, 178), (0.5, 185), (0.8, 110), (1, 40)]
    b = B.Body(B.path(P), k, [(s, r * 0.95) for s, r in k], back=-A)
    skin(w, b, n, 56, 9, lambda s, f, i, q: ("hide", W.BLUE if i % 5 == 4 or (0.40 < s < 0.52 and i % 2 and abs(f) > 1.2) else SHARK))
    path = B.path(P)
    e = b.at(0.17, 2.75, 12); o = b.out(0.17, 2.75)
    w.part = "eye"
    u = W.unit(np.cross(o, Y)); v = np.cross(o, u)
    for q in range(10):
        a = q / 10 * math.tau
        w.plate(hold(e + (u * math.cos(a) + v * math.sin(a)) * 58 + o * 10, 480, 1130), o, u * -math.sin(a) + v * math.cos(a), (32, 34, 32), TOOTH)
    w.plate(hold(e + o * 16, 480, 1130), o, u, (56, 32, 56), W.BLUE)
    J = curve([at(-760, -250, 170), at(-560, -640, 190), at(-180, -880, 200), at(280, -900, 200), at(660, -720, 190), at(950, -430, 170)], 700, 1062, 40)
    for m in (-1, 1):                                                      # the lower jaw, a long boat with the wheel standing in it
        Q = [p - A * (190 if m > 0 else 0) + A * (150 if m > 0 else -150) for p in J]
        Q = [hold(p, 480, 1085) for p in Q]
        k = [(0, 88), (0.3, 80), (0.8, 58), (1, 30)]
        skin(w, B.Body(B.path(Q), k, k, back=A), len(Q), 46, 10, lambda s, f, i, q: ("jaw", W.BLUE if i % 5 == 4 else SHARK))
    for c, d, L in ((at(-880, 330, -200), at(-0.35, 0.60, 0.72), 7), (at(-900, -40, -200), at(-0.25, -0.60, 0.75), 8)):
        d = W.unit(d); s_ = W.unit(np.cross(d, W.unit(c))); n_ = np.cross(d, s_)
        for r in range(L):                                                 # fins
            wd = 220 * (1 - r / L) ** 0.7
            m = max(1, int(wd / 48))
            for q in range(m):
                p = c + d * (30 + 40 * r) + s_ * ((q + 0.5) / m - 0.5) * wd - s_ * 9 * r
                if np.linalg.norm(p) < 1128:
                    w.part = "fin"
                    w.plate(p, n_, d, (wd / m * 0.88, 18, 36), W.BLUE if r == L - 1 else SHARK)


def sea(w):
    for q, d in enumerate(W.fibonacci(1700)):
        if d @ Y > -0.80:
            continue
        w.part = "floor"
        w.plate(d * (1118 + 12 * math.sin(q * 1.7)), -d, W.unit(np.cross(d, X)), (70, 22, 70), W.BLUE if q % 6 == 0 else SEA)
    for q in range(9):                                                     # ammonites, which is what the saw was for
        a = q * W.GOLDEN + 0.6
        c = W.unit(at(math.cos(a), -0.55 + 1.3 * ((q * 0.7549) % 1), 0.45 + 0.4 * math.sin(a))) * 1000
        n_ = W.unit(-W.unit(c) + X * 0.4 * math.sin(q)); u = W.unit(np.cross(n_, Y)); v = np.cross(n_, u)
        if c @ Z < 100 or np.linalg.norm(c - at(0, 40, 1168)) < 420:
            continue
        for i in range(26):
            t = i / 25 * 2.1 * math.tau
            R = 18 + 62 * (i / 25) ** 1.2
            o = u * math.cos(t) + v * math.sin(t)
            w.part = "ammonite"
            w.plate(hold(c + o * R, 480, 1130), n_, o, (10 + 22 * i / 25, 30, 12 + 22 * i / 25), W.BLUE if i % 4 == 3 else SEA)


def build(w):
    whorl(w)
    shark(w)
    sea(w)
    B.first(w, "eye", "tooth", "root", "ammonite", "jaw", "fin", "hide", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "wheel": {"pos": at(560, -240, 860).tolist(), "target": at(80, 60, 60).tolist(), "fov": 108},
    "edge": {"pos": at(980, 60, 520).tolist(), "target": at(0, 0, 0).tolist(), "fov": 110},
    "behind": {"pos": at(-300, 420, -1040).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaLily", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaFan", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Elkhorn", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ammon", "Mass"), ("Minnow", "Charge"), ("Trilobite", "Time"), ("Orthocone", "Space"))]
HIVES = []
