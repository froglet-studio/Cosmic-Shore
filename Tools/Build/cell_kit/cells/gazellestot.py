"""A gazelle at the top of a bounce over the core, with all four legs straight down and nothing chasing it very well.

It isn't getting away. It's showing off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gazellestot"
SEED = 1511
NAME = "It Could Do This All Day"
DESCRIPTION = "There's a cheetah and it's got its chin on the grass, it's been twenty minutes getting here. And they've seen it. They all go, and there's one that doesn't go. It goes up. It goes straight up in the air with its legs like four sticks and its back humped and its white behind all fluffed out, and it comes down, and it goes up again in the same place, more or less. It's six feet off the ground. It's not running away at all, it's got its head down, it's having a look at the cheetah in between. What it's saying is, look, I've got all this left over. You could try me. Or there's that one, over there, who only did two. And the cheetah has a think. And it sits up, and looks at something else, as if it had only come out for the view."
SUBJECT = "A Thomson's gazelle stotting in front of a cheetah."
PARTS = {"nucleus": "Notthatone", "membrane": "Plains", "cytoplasm": ("Overthethird", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "living gazelles, and somebody to show off to",
    "today": "somebody with some left over",
    "needs": "a plain in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HORN, GRASS, GAZELLE = W.TEAMS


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


def beast(w, c, f, u, k, col, tag, legs, ears=True, wool=False):
    """a small four-legged one: c its middle, f its front, u its up, k its size"""
    s = np.cross(u, f)
    ok = lambda v: 484 < np.linalg.norm(v) < 1132
    w.part = tag; ball(w, c, (s, u, f), (k * 0.36, k * 0.38, k * 0.62), int(70 + k * 0.4), (k * 0.17, 14, k * 0.17), lambda i, d: W.BLUE if i % 11 == 0 else col)
    h = c + f * k * 0.86 + u * k * 0.42; w.part = tag + "head"; ball(w, h, (s, u, f), (k * 0.22, k * 0.22, k * 0.28), 44, (k * 0.13, 13, k * 0.13), lambda i, d: legs)
    w.part = tag + "head"; V = [h + f * k * (0.32 + 0.10 * i) - u * k * 0.05 for i in range(3)]
    if ok(V[-1]):
        w.rod(V, k * 0.24, k * 0.20, k * 0.10, legs)
    for m in (-1, 1):
        V = [h + s * m * k * (0.22 + 0.10 * i) + u * k * (0.12 - 0.03 * i) for i in range(3)]; w.part = tag + "ear"
        if ears and ok(V[-1]):
            w.rod(V, k * 0.16, 13, k * 0.11, legs, normal=f)
        e = h + s * m * k * 0.21 + u * k * 0.09 + f * k * 0.14; w.part = tag + "eye"; w.plate(e, s * m, u, (k * 0.10, 15, k * 0.10), W.BLUE)


def gazelle(w):
    P = curve([at(500, 560, 0), at(330, 730, 0), at(20, 800, 0), at(-300, 720, 0), at(-480, 570, 0)], 640, 900, 20); tube_(w, P, [(0, 132), (0.25, 164), (0.6, 172), (0.85, 162), (1, 110)], "gazelle", 32, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 or t > 0.92 else HORN if math.cos(f) < -0.55 else GRASS if -0.55 <= math.cos(f) < -0.18 else GAZELLE, Y)
    N = curve([at(440, 610, 20), at(590, 580, 110), at(680, 560, 200)], 700, 1090, 20); tube_(w, N, [(0, 112), (0.6, 72), (1, 64)], "neck", 28, 10, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GAZELLE, Z)
    c = at(700, 540, 260); f = W.unit(at(0.62, -0.62, 0.55)); s, u = face_(w, c, f, 0.86, "g", GAZELLE, HORN, long=4)
    for m in (-1, 1):
        H = [c + u * (70 + 20 * i) + s * m * (34 + 5 * i) - f * (10 + 1.6 * i * i) for i in range(12)]; w.part = "horn"; w.rod([v for v in H if np.linalg.norm(v) < 1150], 34, 34, 23, lambda i, *_: W.BLUE if i % 3 == 2 else HORN, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "ear"; w.rod([v for v in [c + s * m * (80 + 21 * i) + u * (42 + 8 * i) for i in range(5)] if np.linalg.norm(v) < 1140], 44, 16, 21, lambda i, *_: W.BLUE if i == 4 else GAZELLE, normal=f, taper=lambda t: 1.2 - 0.6 * t)
        for x, z in ((470, 84), (-470, 84)):                               # like four sticks
            K = [at(x * (1 + 0.012 * i), 560 - 25 * i, z * m + 2 * m * i) for i in range(37)]; w.part = "leg"; w.rod([hold(v, 486, 1100) for v in K], 60, 24, 25, lambda i, *_: W.BLUE if i in (14, 35) else HORN if i > 32 else GAZELLE, taper=lambda t: 1.35 - 0.75 * t)
        for i in range(5):                                                 # and its white behind
            for j in range(4):
                w.part = "rump"; w.plate(at(-590 - 8 * j, 690 - 46 * i, m * (22 + 40 * j)), W.unit(at(-1, 0.1, 0.25 * m)), Y, (38, 15, 43), W.BLUE)
    w.part = "tail"; w.rod([at(-620 - 14 * i, 700 + 12 * i, 0) for i in range(6)], 36, 30, 22, HORN)


def plain(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; p = at(x, -760 + 22 * math.sin(0.009 * x + 0.01 * z), z); w.part = "plain"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (70, 5, 71), W.BLUE if (i + 2 * j) % 9 == 0 else GRASS)
    for q in range(150):
        a = q * W.GOLDEN; r = 760 * math.sqrt((q + 0.5) / 150) + 40; b = at(r * math.cos(a), -745, r * math.sin(a)); d = W.unit(at(0.35 * math.sin(3 * q), 1, 0.3 * math.cos(2 * q))); V = [b + d * (20 + 24 * i) for i in range(4 + q % 3)]; w.part = "blade"
        if all(500 < np.linalg.norm(v) < 1096 for v in V):
            w.rod(V, 19, 12, 24, lambda i, *_: W.BLUE if i == 3 and q % 3 == 0 else GRASS, taper=lambda t: 1.3 - 0.8 * t)
    c = at(-560, -610, 480); f = W.unit(at(0.86, 0.10, -0.2)); u = W.unit(Y - f * (Y @ f)); beast(w, c, f, u, 210, HORN, "cat", HORN); s = np.cross(u, f)   # as if it had only come out for the view
    for m in (-1, 1):
        w.part = "catleg"; w.rod([c + f * (60 + 30 * i) + s * m * 62 - u * 78 for i in range(6)], 38, 30, 30, lambda i, *_: W.BLUE if i == 5 else HORN)
    w.part = "catleg"; T = [c - f * (130 + 24 * i) - u * 40 + s * 30 * math.sin(0.6 * i) for i in range(10)]; w.rod([v for v in T if np.linalg.norm(v) < 1110], 30, 28, 24, lambda i, *_: W.BLUE if i % 3 == 2 else HORN)
    for x, z, k, h in ((620, 420, 130, 0.3), (380, 700, 120, 0.1), (760, -200, 130, 0.5), (300, -700, 120, 0.2)):   # they all go
        f = W.unit(at(math.cos(h), 0.25, math.sin(h))); u = W.unit(Y - f * (Y @ f)); c = at(x, -590, z); beast(w, c, f, u, k, GAZELLE, "herd", GAZELLE); s = np.cross(u, f)
        for m in (-1, 1):
            for t in (1, -1):
                V = [c + f * t * k * (0.45 + 0.13 * i) + s * m * k * 0.2 - u * k * (0.3 + 0.09 * i) for i in range(6)]; w.part = "herdleg"
                if all(490 < np.linalg.norm(v) < 1115 for v in V):
                    w.rod(V, 18, 18, k * 0.16, GAZELLE)


def build(w):
    gazelle(w)
    plain(w)
    B.first(w, "g eye", "g nose", "g head", "horn", "ear", "rump", "leg", "neck", "gazelle", "tail", "cathead", "cat", "catleg", "herdeye", "herdear", "herdhead", "herd", "herdleg", "blade", "plain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(980, 900, 820).tolist(), "target": at(690, 760, 60).tolist(), "fov": 74},
    "cat": {"pos": at(-200, -420, 1130).tolist(), "target": at(-460, -600, 420).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Jerboa", "Time"), ("Swallow", "Charge"), ("Leopard", "Space"))]
HIVES = []
