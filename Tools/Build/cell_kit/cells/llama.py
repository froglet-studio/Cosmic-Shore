"""A llama that has been given the core to carry, and has sat down.

It will take twenty-five kilos. It knows exactly what twenty-five kilos feels like.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llama"
SEED = 1212
NAME = "It Is Not Carrying That"
DESCRIPTION = "You may put a certain amount on a llama and it will walk over a mountain with it all day. You may not put any more on it than that. It does not make a fuss. It sits down in the road with its feet folded under it and its ears back, and it looks at you until you have thought about what you did. Come in under the chin, go up over the nose if you dare, round the core between the ropes, along the blanket to the tail, and back along the road past the things it has already taken off."
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Signforhim", "cytoplasm": ("Highpasture", "even"), "sky": "Notafish"}
ORIGIN = {
    "maker": "a living llama on a mountain road",
    "today": "a creature carries what it is given",
    "needs": "a creature that knows what it can carry and will not be talked round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, WOOL, CLOTH = W.TEAMS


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


def body(w):
    """Sitting along the X axis with the core on its back."""
    P = curve([at(-860, -520, -40), at(-560, -660, 0), at(-100, -740, 20), at(360, -690, 60), at(640, -520, 100)], 620, 960, 40)
    r = [(0, 120), (0.3, 236), (0.7, 236), (1, 170)]

    def coat(s, f, i, q):
        x = abs(f)
        if 0.24 < s < 0.76 and x < 1.75:                                   # the blanket, in stripes
            k = int((s - 0.24) / 0.52 * 9)
            return "blanket", W.BLUE if x > 1.55 else CLOTH if k % 2 == 0 else ROAD
        return "body", W.BLUE if i % 6 == 5 else WOOL
    skin(w, B.Body(B.path(P), r, r, back=Y), len(P), 46, 20, coat)
    for i in range(16):                                                    # a fringe
        s = 0.26 + 0.48 * i / 15
        for m in (-1, 1):
            p = B.Body(B.path(P), r, r, back=Y).at(s, m * 1.80, 26); w.part = "fringe"
            w.rod([hold(p - Y * 30 * j + Z * m * 6 * j, 500, 1125) for j in range(4)], 20, 20, 27, CLOTH if i % 2 else W.BLUE)
    for x, m in ((420, 1), (300, -1), (-420, 1), (-520, -1)):              # knees folded under
        c = at(x, -850, 210 * m); g = X if x > 0 else -X; w.part = "leg"
        rad = (72, 66, 170)
        ball(w, c, (Z, Y, X), rad, 60, (42, 22, 42), lambda q, d: W.BLUE if q % 8 == 0 else WOOL, keep=lambda d, c=c: 520 < np.linalg.norm(c + Z * d[0] * 72 + Y * d[1] * 66 + X * d[2] * 170) < 1125)
    for j in range(6):
        w.part = "tail"
        w.plate(hold(at(-900 - 14 * j, -470 - 40 * j, -40), 520, 1130), -X, Y, (90 - 8 * j, 40, 38), W.BLUE if j == 5 else WOOL)


def head(w):
    P = curve([at(640, -470, 90), at(740, -260, 100), at(760, 20, 100), at(720, 280, 110), at(660, 440, 130)], 640, 1000, 36)
    r = [(0, 200), (0.4, 158), (0.8, 134), (1, 124)]
    skin(w, B.Body(B.path(P), r, r, back=W.unit(at(-1, 0.2, -0.4))), len(P), 42, 22, lambda s, f, i, q: ("neck", W.BLUE if i % 5 == 4 else WOOL))
    c = at(650, 550, 160); F = W.unit(at(-0.34, 0.02, 0.94)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
    ok = lambda o, rad: lambda d: 470 < np.linalg.norm(o + S * d[0] * rad[0] + V * d[1] * rad[1] + F * d[2] * rad[2]) < 1130
    w.part = "head"
    ball(w, c, (S, V, F), (168, 172, 170), 230, (44, 24, 44), lambda q, d: W.BLUE if q % 9 == 0 else WOOL, keep=ok(c, (168, 172, 170)))
    m_ = c + F * 176 - V * 84; w.part = "muzzle"
    ball(w, m_, (S, V, F), (98, 82, 110), 86, (40, 24, 40), ROAD, keep=lambda d: d[2] > -0.45 and ok(m_, (98, 82, 110))(d))
    for m in (-1, 1):
        w.part = "nostril"
        w.plate(hold(m_ + F * 118 + S * m * 38 + V * 28, 486, 1134), W.unit(F + S * m * 0.4), W.unit(V + S * m * 0.5), (16, 30, 34), CLOTH)
        w.part = "lip"                                                     # looking down its nose at you
        for k in range(2):
            w.plate(hold(m_ + F * (122 - 14 * k) + S * m * (20 + 36 * k) - V * (30 + 9 * k), 486, 1134), F, W.unit(S * m - V * 0.25), (14, 30, 33), CLOTH)
        n_ = W.unit(S * m * 0.62 + F * 0.76 + V * 0.1); e = c + S * m * 104 + F * 136 + V * 74; u = W.unit(np.cross(n_, V))
        w.part = "eye"
        w.plate(hold(e + n_ * 40, 486, 1134), n_, u, (56, 34, 84), ROAD)
        for j in range(-1, 2):                                             # heavy eyelids
            w.part = "lid"
            w.plate(hold(e + n_ * 44 + V * (56 - 8 * j * j) + u * j * 40 - n_ * 10, 486, 1134), W.unit(n_ + V * 0.5), u, (36, 22, 37), CLOTH)
        for j in range(6):                                                 # ears, like two bananas
            g = W.unit(V * 0.95 + S * m * 0.30 - F * 0.25)
            w.part = "ear"
            w.plate(hold(c + V * 164 + S * m * (92 + 26 * math.sin(j * 0.55)) + g * (20 + 40 * j), 486, 1130), W.unit(F + S * m * 0.4), g, ((70, 92, 96, 84, 62, 34)[j], 30, 37), W.BLUE if j == 5 else CLOTH if 0 < j < 4 else WOOL)
    for i in range(5):                                                     # a mop between them
        g = W.unit(S * (i - 2) * 0.34 + F * 0.75 + V * 0.55); w.part = "forelock"
        w.rod([hold(c + V * 130 + F * 40 + g * (50 + 34 * j) - V * 9 * j * j, 486, 1132) for j in range(4)], 36, 32, 33, WOOL)


def ropes(w):
    """Two ropes over the core and a knot. It is well tied. That is not the problem."""
    for x in (-190, 190):
        n = 32
        for q in range(n + 1):
            a = -2.35 + 4.7 * q / n; rr = math.sqrt(500 ** 2 - x * x)
            o = at(0, math.cos(a), math.sin(a)); w.part = "rope"
            w.plate(at(x, 0, 0) + o * rr, W.unit(at(x, 0, 0) + o * rr), at(0, -math.sin(a), math.cos(a)), (44, 26, 4.7 * rr / n * 0.88), W.BLUE if q % 4 == 0 else CLOTH)


def road(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.80 + 0.03 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "road"
        w.plate(d * (1108 + 8 * math.sin(7 * (d @ Z))), -d, W.unit(np.cross(d, X)), (62, 30, 62), W.BLUE if q % 7 == 0 else ROAD)
    for q in range(4):                                                     # what it has already taken off: sacks
        c = at(-560 + 90 * q, -700 - 70 * (q % 2), 420 + 50 * math.sin(q * 2)); c = hold(c, 700, 1010); w.part = "sack"
        u = W.unit(at(math.sin(q), 0.15, math.cos(q))); s_ = W.unit(np.cross(Y, u)); v = np.cross(u, s_)
        ball(w, c, (s_, v, u), (62, 74, 62), 44, (32, 24, 32), lambda i, d: W.BLUE if 0.55 < d[1] < 0.8 else CLOTH, keep=lambda d, c=c, s_=s_, v=v, u=u: np.linalg.norm(c + s_ * d[0] * 62 + v * d[1] * 74 + u * d[2] * 62) < 1125)


def build(w):
    head(w)
    ropes(w)
    body(w)
    road(w)
    B.first(w, "nostril", "lip", "lid", "eye", "muzzle", "forelock", "ear", "head", "neck", "rope", "fringe", "tail", "body", "blanket", "leg", "sack", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 480, 1060).tolist(), "target": at(600, 500, 260).tolist(), "fov": 84},
    "side": {"pos": at(-700, 140, 900).tolist(), "target": at(100, -160, 0).tolist(), "fov": 110},
    "behind": {"pos": at(-300, 560, -960).tolist(), "target": at(120, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Ladybird", "Charge"), ("Vulture", "Time"), ("Camel", "Space"))]
HIVES = []
