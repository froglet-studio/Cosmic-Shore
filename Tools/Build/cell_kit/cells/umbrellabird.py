"""An umbrellabird with its umbrella up and its necktie down, and the core between the tie and its chest.

It lives in the rain. The umbrella is not for that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "umbrellabird"
SEED = 1167
NAME = "It Does Not Keep the Rain Off"
DESCRIPTION = "There is an umbrella on its head and a feather boa hanging off its neck, as long as the rest of it, and it is standing in a forest where it rains every single day. You would think. It is all for the other umbrellabirds. He puts the umbrella up, lets the tie down, blows into it, and makes a noise like a cow a long way off. Then he is wet. Fly under the umbrella, down the tie, round the core, and up his back."
PARTS = {"nucleus": "Plumes", "membrane": "Headinthesand", "cytoplasm": ("Downpour", "streams"), "sky": "Comingdown"}
ORIGIN = {
    "maker": "a living umbrellabird in a wet forest",
    "today": "what a creature wears is for the weather",
    "needs": "a bird with an umbrella and a necktie, neither of which is for the rain",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, BIRD, SHOW = W.TEAMS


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


F = W.unit(at(0.93, -0.12, 0.34))                                          # the way it is looking
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)
H = at(60, 690, 120)


def head(w):
    w.part = "head"
    ball(w, H, (S_, V, F), (98, 94, 122), 86, (40, 22, 40), BIRD)
    for k in range(5):
        for e in (-1, 1):
            w.part = "bill"
            w.plate(hold(H + F * (128 + 34 * k) - V * (22 + 5 * k) + V * e * (26 - 4 * k), 480, 1138), V * e, F, (84 - 14 * k, 30 - 4 * k, 33), W.BLUE if k == 4 else LEAF)
    for m in (-1, 1):
        o = W.unit(S_ * m + F * 0.45 - V * 0.05)
        w.part = "eye"
        w.plate(H + o * 116, o, V, (56, 24, 56), LEAF)
        w.plate(H + o * 138, o, V, (24, 20, 24), W.BLUE)
    c = H + V * 96                                                         # every rib of the umbrella starts here
    for i in range(34):
        a = i / 34 * math.tau
        d = F * math.cos(a) + S_ * math.sin(a)
        L = 11 if math.cos(a) > 0.1 else 9
        Q = []
        for k in range(L):
            t = k / 10
            Q.append(c + V * (30 + 150 * math.sin(min(1, t * 1.25) * math.pi * 0.62) - 60 * t * t) + d * (44 + 330 * t) + F * 70 * t)
        Q = W.resample(np.array([hold(p, 480, 1134) for p in Q]), 36)
        w.part = "umbrella"
        w.rod(Q, 40, 16, 35, lambda k, *_, n=len(Q), i=i: W.BLUE if k == n - 1 or (i % 4 == 0 and k % 3 == 1) else SHOW, normal=V, taper=lambda t: 0.62 + 0.7 * t)


def tie(w):
    """The wattle: a rope of small feathers laid over one another like the scales of a cone."""
    P = curve([H - V * 96 + F * 30, at(330, 500, 190), at(520, 220, 230), at(590, -120, 240), at(560, -460, 230), at(500, -760, 220)], 520, 1040, 42)
    b = B.Body(B.path(P), [(0, 44), (0.2, 62), (0.75, 98), (0.92, 90), (1, 40)], back=Z)
    n = len(P)
    for i in range(n):
        s = (i + 0.5) / n
        m = max(6, int(math.tau * b.wide(s) / 46))
        g = W.unit(b.path(min(1, s + 0.01)) - b.path(max(0, s - 0.01)))
        for q in range(m):
            f = (q + 0.5 * (i % 2)) / m * math.tau
            o = b.out(s, f)
            w.part = "tie"
            w.plate(hold(b.at(s, f, 8), 480, 1134), W.unit(o * 0.9 - g * 0.42), W.unit(g + o * 0.45), (math.tau * b.wide(s) / m * 0.86, 18, 50), W.BLUE if (i + q) % 7 == 0 else SHOW)


def bird(w):
    P = curve([H - F * 60 - V * 40, at(-230, 610, -60), at(-520, 430, -140), at(-690, 130, -150), at(-690, -190, -130), at(-600, -440, -110)], 620, 960, 46)
    k = [(0, 100), (0.2, 150), (0.45, 225), (0.7, 215), (1, 92)]
    b = B.Body(B.path(P), k, [(s, r * 0.95) for s, r in k])
    skin(w, b, len(P), 56, 20, lambda s, f, i, q: ("body", W.BLUE if (i * 2 + q) % 6 == 0 else BIRD))
    for m in (-1, 1):                                                      # folded wings, long feathers one over the next
        for r in range(6):
            s0 = 0.36 + 0.05 * r; f = m * (1.75 - 0.25 * r)
            Q = [b.at(min(0.97, s0 + 0.055 * j), f * (1 - 0.045 * j), 36 + 6 * (r % 3)) for j in range(10)]
            Q = W.resample(np.array(Q), 42)
            w.part = "wing"
            w.rod([p for p in Q if 480 < np.linalg.norm(p) < 1134], 50, 16, 39, lambda j, *_, n=len(Q): W.BLUE if j >= n - 2 else BIRD, normal=b.out(0.6, f))
    e = P[-1]; g = W.unit(P[-1] - P[-4])
    for q in range(-3, 4):
        w.part = "tail"
        d = W.unit(g + Z * 0.13 * q)
        w.rod([hold(e + d * 42 * j, 480, 1118) for j in range(12)], 48, 16, 41, lambda j, *_: W.BLUE if j > 7 else BIRD, normal=W.unit(X * 1.0 + Y * 0.2))
    for m in (-1, 1):
        a = at(-520, -330, -110 + 120 * m); c = at(-360, -560, -80 + 120 * m)
        w.part = "leg"
        w.rod([a + (c - a) * j / 6 for j in range(7)], 62, 46, 44, lambda j, *_: W.BLUE if j == 6 else LEAF, normal=Z)
        for q in range(4):
            d = W.unit(at(0.9, 0.05, 0) + Z * 0.4 * (q - 1.5)) if q < 3 else W.unit(at(-0.9, -0.05, 0))
            w.part = "foot"
            w.rod([hold(c - Y * 24 + d * (30 + 34 * j) - Y * 5 * j * j, 480, 1100) for j in range(4)], 34, 24, 33, lambda j, *_: W.BLUE if j == 3 else LEAF, normal=Y)


def branch(w):
    P = curve([at(-1030, -330, -120), at(-640, -600, -90), at(-180, -720, -40), at(300, -860, -60), at(760, -760, -180), at(960, -450, -260)], 660, 1050, 48)
    k = [(0, 105), (0.5, 82), (1, 40)]
    skin(w, B.Body(B.path(P), k, k, back=Y), len(P), 46, 20, lambda s, f, i, q: ("branch", W.BLUE if (2 * i + q) % 7 == 0 else LEAF))
    for c, g in ((at(820, 640, -260), at(-0.45, 0.5, 0.75)), (at(-820, 560, 330), at(0.5, 0.45, 0.6)), (at(880, -300, -300), at(-0.1, 0.9, 0.55)), (at(-900, -480, 200), at(0.5, -0.2, 0.75)), (at(300, 400, -920), at(0.5, 0.6, -0.1)), (at(-160, -880, 420), at(0.95, 0.05, 0.1))):
        g = W.unit(g); n_ = -W.unit(c); n_ = W.unit(n_ - g * (n_ @ g)); s_ = np.cross(g, n_)
        for r in range(11):                                                # big wet leaves with a drip tip
            wd = 190 * math.sin(math.pi * min(1, (r + 0.8) / 9.5)) ** 0.8 if r < 9 else 20
            q = c + g * 44 * (r - 4) + n_ * -1.6 * (r - 4) ** 2
            w.part = "rib"
            w.plate(hold(q + n_ * 8, 480, 1130), n_, g, (18, 18, 40), W.BLUE)
            for e in (-1, 1):
                for k in range(max(0, int(wd / 60)) + (1 if r < 9 else 0)):
                    w.part = "leaf"
                    w.plate(hold(q + s_ * e * (42 + 60 * k) - g * 14 * k - n_ * 5 * k, 480, 1132), W.unit(n_ + s_ * e * 0.2), W.unit(g - s_ * e * 0.0), (54, 16, 38), LEAF)


def build(w):
    head(w)
    tie(w)
    bird(w)
    branch(w)
    B.first(w, "eye", "bill", "umbrella", "head", "tie", "foot", "leg", "wing", "body", "tail", "rib", "leaf", "branch")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(760, 560, 700).tolist(), "target": at(120, 700, 110).tolist(), "fov": 100},
    "under": {"pos": at(300, -560, 860).tolist(), "target": at(120, 260, 60).tolist(), "fov": 112},
    "back": {"pos": at(-960, 420, -460).tolist(), "target": at(-60, 120, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TreeFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "NestFern", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Mass"), ("Hummingbird", "Charge"), ("TreeFrog", "Time"), ("Quetzal", "Space"))]
HIVES = []
