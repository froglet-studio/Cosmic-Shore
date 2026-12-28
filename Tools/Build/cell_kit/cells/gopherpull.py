"""Under a vegetable garden, with a gopher in its tunnel pulling the core down by the root.

Up on top there's just a row of carrots, one short.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gopherpull"
SEED = 1451
NAME = "That One Was There a Minute Ago"
DESCRIPTION = "You're in the garden and there's a row of carrots, and one of them gives a sort of a nod. Then it goes down. It doesn't fall over, it goes straight down, the way that somebody would in a lift, and the leaves go last and shut behind them. There's a small person underneath. It's got fur-lined pockets on the outside of its cheeks, that go right back to the shoulder, and it can turn them inside out to clean them. It can shut its lips behind its teeth, so it can dig with its teeth and not get any in. It's got a larder and a bedroom and a lavatory. It runs backwards as fast as forwards, it feels the way with its tail. The next one's gone."
SUBJECT = "A pocket gopher pulling a carrot down into its burrow."
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Undersoil", "cytoplasm": ("Kitchengarden", "even"), "sky": "Burrow"}
ORIGIN = {
    "maker": "living gophers, and living carrots for them to take",
    "today": "a garden that's being eaten from downstairs",
    "needs": "a tunnel with a kitchen garden for a roof",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, EARTH, GOPHER = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def gopher(w):
    P = curve([at(-540, -830, 0), at(-250, -900, 10), at(120, -880, 30), at(420, -760, 60), at(610, -560, 100)], 640, 960, 23); tube_(w, P, [(0, 100), (0.25, 158), (0.6, 164), (0.85, 138), (1, 112)], "gopher", 36, 12, lambda t, f, i, q: W.BLUE if i % 7 == 6 else GOPHER, Z)
    c = at(640, -400, 270); f = W.unit(at(-0.45, 0.52, 0.72)); s = W.unit(np.cross(at(0.5, 0.8, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (180, 160, 160), 300, (30, 16, 30), lambda i, d: W.BLUE if i % 13 == 0 else GOPHER)
    for m in (-1, 1):
        w.part = "pocket"; ball(w, c + s * m * 150 - u * 70 + f * 60, (s, u, f), (96, 104, 104), 100, (28, 15, 28), lambda i, d: W.BLUE if i % 7 == 0 else GOPHER)
        for j in range(6):                                                 # orange teeth, or they ought to be
            w.part = "tooth"; w.plate(hold(c + f * 190 + s * m * 27 - u * (36 + 24 * j), 474, 1148), f, u, (46, 26, 22), W.BLUE if j == 5 else LEAF)
        e = c + W.unit(s * m * 0.52 + u * 0.50 + f * 0.70) * 178; w.part = "eye"; w.plate(hold(e, 474, 1148), W.unit(e - c), u, (52, 26, 52), LEAF); w.plate(hold(e + W.unit(e - c) * 18, 474, 1148), W.unit(e - c), u, (24, 19, 24), W.BLUE); w.part = "ear"; w.rod([hold(c + W.unit(s * m * 0.75 + u * 0.66) * (170 + 18 * i), 474, 1145) for i in range(3)], 66, 20, 18, GOPHER, normal=f)
        A = curve([at(470, -640, 90 + 90 * m), at(330, -620, 230 + 70 * m), at(230, -500, 260 + 70 * m)], 480, 1000, 20); w.part = "arm"; w.rod(list(A), 62, 56, 20, lambda i, *_: GOPHER)
        for j in range(4):
            w.part = "claw"; w.rod([hold(A[-1] + at(-16 * i, 20 * i, (j - 1.5) * 19 + 4 * i), 474, 1120) for i in range(1, 5)], 14, 16, 22, lambda i, *_: W.BLUE if i == 3 else LEAF, taper=lambda t: 1.3 - 0.7 * t)
    w.part = "tail"; w.rod([hold(P[0] + at(-60 - 21 * i, 26 + 11 * i, 0), 474, 1120) for i in range(9)], 32, 32, 21, lambda i, *_: W.BLUE if i % 3 == 2 else GOPHER, taper=lambda t: 1.2 - 0.6 * t)


def root(w):
    for q in range(30):                                                    # the root, holding on to the core, and being pulled
        a = q / 30 * math.tau; V = []
        for i in range(34):
            t = i / 33; th = 0.30 + 2.45 * t; r = 482 + 26 * math.sin(5 * t + 2 * q) * math.sin(math.pi * t); aa = a + 0.55 * math.sin(2.5 * t + q); V.append(at(r * math.sin(th) * math.cos(aa), r * math.cos(th), r * math.sin(th) * math.sin(aa)))
        w.part = "root"
        if q % 3 == 0:
            w.rod([hold(v, 480, 1100) for v in V], 20, 14, 30, lambda i, *_: W.BLUE if i % 7 == 6 else GOPHER, normal=None if False else W.unit(V[17]))


def carrot(w, x, z, k, gone):
    """One from the row. The orange bit's underneath."""
    y0 = 640
    for i in range(11):
        r = 62 * k * (1 - i / 11.5); y = y0 - 34 * i * k
        for q in range(8):
            a = q / 8 * math.tau; p = at(x + r * math.cos(a), y, z + r * math.sin(a)); w.part = "carrot"
            if 500 < np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(a), 0.2, math.sin(a)), Y, (math.tau * r / 8 * 0.88 + 3, 12, 30 * k), W.BLUE if i % 4 == 3 else GOPHER)
    for q in range(9):
        a = q * 2.399; d = W.unit(at(0.42 * math.cos(a), 1, 0.42 * math.sin(a))); V = [v for v in [at(x, y0 + 50, z) + d * 24 * j * k - Y * 1.0 * j * j for j in range(12)] if np.linalg.norm(v) < 1125]; w.part = "top"
        if len(V) > 2:
            w.rod(V, 24, 27, 24 * k, lambda j, *_: W.BLUE if j == 10 else LEAF)
            for j in range(3, len(V), 2):
                for m in (-1, 1):
                    p = V[j] + W.unit(np.cross(d, at(0.2, 0.3, 0.9))) * m * 27
                    if np.linalg.norm(p) < 1125:
                        w.plate(p, W.unit(Z + d * 0.4), d, (32, 16, 20), LEAF)


def earth(w):
    for i in range(-14, 15):                                               # the garden, from below, with a hole in it
        for j in range(-12, 7):
            x, z = 74 * i + 37 * (j % 2), 76 * j; p = at(x, 650 + 14 * math.sin(0.8 * i + j), z); w.part = "ground"
            if np.linalg.norm(p) < 1100 and math.hypot(x, z - 120) > 200:
                w.plate(p, Y, X, (64, 9, 66), W.BLUE if (2 * i + j) % 10 == 0 else EARTH)
    for i in range(620):                                                   # the tunnel, cut open to look at
        a = i * W.GOLDEN; t = (i * 0.7549) % 1; x = -1000 + 2000 * t; p = at(x, -560 + 330 * math.sin(a) - 0.00012 * x * x, -60 + 330 * math.cos(a)); w.part = "tunnel"
        if p @ Z > 60 and p @ Y > -760 or not 560 < np.linalg.norm(p) < 1106:
            continue
        w.plate(p, at(0, math.sin(a), math.cos(a)), X, (72, 7, 64), W.BLUE if i % 11 == 0 else EARTH)


def build(w):
    gopher(w)
    root(w)
    for q in range(-3, 4):
        if q:
            carrot(w, 250 * q, 120 - 40 * abs(q), 1.0, False)
    for q in range(9):                                                     # and the leaves of this one, going
        a = q * 2.399; w.part = "top"; w.rod([hold(at(0, 500, 120) + W.unit(at(0.5 * math.cos(a), 1, 0.5 * math.sin(a))) * 25 * j, 480, 1100) for j in range(9)], 28, 13, 25, lambda j, *_: W.BLUE if j == 8 else LEAF)
    earth(w)
    B.first(w, "eye", "tooth", "claw", "pocket", "ear", "head", "arm", "gopher", "tail", "top", "carrot", "root", "ground", "tunnel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, -140, 1080).tolist(), "target": at(560, -400, 220).tolist(), "fov": 74},
    "carrots": {"pos": at(-340, 560, 1000).tolist(), "target": at(-300, 640, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("MoleCricket", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
