"""A motmot on a branch with its long tail let down round the core, and a racket on the end of each feather.

It is swinging it, so that whatever is in the bush knows it has been seen.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "motmot"
SEED = 1275
NAME = "It Has Seen You, You May as Well Go Home"
DESCRIPTION = "It sits very still on a branch and swings its tail from side to side, like the clock in somebody's hall. You'd think that was a silly thing to do with a cat in the bushes. But it is for the cat. It says that I have seen you, and you have seen me seeing you, and I can fly and you can't. So the cat gets up and pretends that it was going anyway."
PARTS = {"nucleus": "Heathasgonein", "membrane": "Skyislands", "cytoplasm": ("Showingoff", "even"), "sky": "Twilight"}
ORIGIN = {
    "maker": "a living motmot, and a cat who is just leaving",
    "today": "a creature that tells a hunter that it has been seen",
    "needs": "a hunter that gives up when it has been noticed",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, CAT, BIRD = W.TEAMS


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


def bird(w):
    P = curve([at(330, 560, 40), at(200, 660, 60), at(0, 770, 80), at(-150, 850, 110), at(-200, 860, 150)], 610, 1040, 27); n = len(P)
    b = B.Body(B.path(P), [(0, 80), (0.35, 176), (0.7, 184), (1, 130)], [(0, 76), (0.35, 164), (0.7, 172), (1, 126)], back=Y)
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (i + 2 * q) % 9 == 0 else BIRD))
    c = at(-290, 740, 330); f = W.unit(at(-0.62, -0.40, 0.68)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (166, 158, 170), 280, (38, 24, 38), lambda q, d: CAT if abs(d[1] - 0.12) < 0.20 and d[2] > -0.35 else W.BLUE if d[1] > 0.72 else BIRD)      # a black mask, and a pale crown
    for i in range(8):                                                     # a strong bill, a little down at the end
        o = c + f * (160 + 25 * i) - u * (16 + 1.5 * i * i); r = 1 - 0.09 * i; w.part = "bill"
        w.plate(hold(o + u * 15 * r, 474, 1145), u, f, (52 * r, 26 * r, 25), W.BLUE if i % 3 == 2 else CAT)
        w.plate(hold(o - u * 17 * r, 474, 1145), -u, f, (46 * r, 24 * r, 25), CAT)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.82 + f * 0.52 + u * 0.18); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 158, 474, 1140), (a_, b_, n_), (48, 48, 28), 26, (27, 20, 27), W.BLUE)
        for q in range(10):
            t = q / 10 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 160 + (a_ * math.cos(t) + b_ * math.sin(t)) * 70, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), BIRD)
        for row in range(4):                                               # wings shut
            for j in range(11 - row):
                s_ = 0.84 - 0.075 * j - 0.02 * row; f_ = m * (0.55 + 0.38 * row); p = b.at(max(0.02, s_), f_, 28 + 6 * (4 - row)); o = b.out(max(0.02, s_), f_); g = W.unit(b.path(max(0, s_ - 0.04)) - b.path(max(0.04, s_))); w.part = "wing"
                w.plate(hold(p, 560, 1130), o, g, (54, 17, 58), W.BLUE if row == 3 else BIRD)
        for a in (-0.4, 0.0, 0.4):                                         # holding on
            w.part = "toe"
            w.rod([hold(at(-30 + m * 70 + 60 * a, 622, 60) + at(0, -10 * j * j, 24 * j), 500, 1130) for j in range(4)], 24, 24, 25, CAT)
    T = [at(330, 560, 40), at(520, 330, 60), at(610, 40, 90), at(520, -300, 120), at(300, -560, 150)]     # the tail, half way through a swing
    for m in (-1, 1):
        C = W.resample(np.array([p + W.unit(p * np.array([1, 1, 0.0])) * (28 + 11 * i) * m + W.unit(np.array([p[1], -p[0], 0])) * 0 for i, p in enumerate(curve(T, 480, 1100, 28)[::4])]), 28); k = len(C); w.part = "tail"
        w.rod([hold(p, 474, 1130) for p in C], 40, 24, 28, lambda i, *_, k=k: W.BLUE if i % 7 == 6 else BIRD, normal=Z, taper=lambda t: 1.3 - 0.95 * min(1, t * 1.3))
        g = W.unit(C[-1] - C[-4]); e = np.cross(g, Z); o = C[-1] + g * 104 + e * 0
        for i in range(-3, 4):                                             # and the rackets
            for j in range(-2, 3):
                if (i / 3.6) ** 2 + (j / 2.7) ** 2 > 1:
                    continue
                w.part = "racket"
                w.plate(hold(o + g * 34 * i + e * (34 * j + m * 16) + Z * 8 * m, 474, 1130), Z, g, (31, 24, 31), W.BLUE if j == 0 else BIRD)


def bough(w):
    A = curve([at(-1000, 420, -160), at(-560, 560, -40), at(0, 580, 40), at(520, 640, -60), at(900, 600, -240)], 566, 1130, 30); n = len(A)
    skin(w, B.Body(B.path(A), [(0, 80), (0.5, 50), (1, 24)], [(0, 80), (0.5, 50), (1, 24)], back=Y), n, 34, 19, lambda s, f, i, q: ("bough", W.BLUE if (2 * i + 5 * q) % 13 == 0 else CAT))


def leaves(w):
    """Big leaves all the way round, with a gap where the cat is."""
    rng = np.random.default_rng(7)
    for q, d in enumerate(W.fibonacci(96)):
        if d @ W.unit(Z + Y * 0.1) > 0.60 or d @ W.unit(at(-0.55, -0.72, 0.2)) > 0.86:
            continue
        o = d * (940 + 150 * ((q * 0.7549) % 1)); g = W.unit(np.cross(d, W.unit(rng.normal(size=3)))); g = W.unit(g - Y * 0.5); e = W.unit(np.cross(d, g)); L = 5 + q % 4; w.part = "leaf"
        for i in range(-L, L + 1):
            h = math.cos(i / (L + 0.6) * math.pi / 2) ** 0.8
            w.plate(hold(o + g * 33 * i, 640, 1140), -d, g, (24, 24, 32), W.BLUE)
            for m in (-1, 1):
                w.plate(hold(o + g * 33 * i + e * m * (22 + 46 * h) - d * 16 * h, 640, 1140), -W.unit(d + e * m * 0.35), g, (84 * h, 14, 30), LEAF)


def cat(w):
    """Going away, not hurrying, with one look back."""
    P = curve([at(-180, -700, -240), at(-360, -690, -160), at(-560, -660, -80), at(-660, -610, 60)], 600, 1040, 27); n = len(P)
    skin(w, B.Body(B.path(P), [(0, 96), (0.4, 122), (0.75, 128), (1, 100)], [(0, 90), (0.4, 104), (0.75, 112), (1, 96)], back=Y), n, 34, 19, lambda s, f, i, q: ("cat", W.BLUE if (i * 2 + q * 3) % 11 < 2 else CAT))
    c = at(-650, -500, 190); f = W.unit(at(0, 40, 1168) - c); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "cathead"
    ball(w, c, (s, u, f), (120, 104, 106), 150, (36, 24, 36), lambda q, d: W.BLUE if d[1] > 0.35 and abs(d[0] * 5 % 1 - 0.5) < 0.22 else CAT)
    for m in (-1, 1):
        w.part = "catear"
        for i in range(4):
            w.plate(hold(c + s * m * (72 + 8 * i) + u * (92 + 24 * i), 480, 1135), f, u, (74 - 18 * i, 24, 26), CAT if i else W.BLUE)
        n_ = W.unit(f * 0.86 + s * m * 0.42 + u * 0.14); w.part = "cateye"
        ball(w, hold(c + n_ * 112, 480, 1135), (s, u, n_), (30, 26, 20), 14, (24, 18, 22), LEAF)
        for z in (0, 1):
            q = P[int((0.12 + 0.76 * z) * (n - 1))]; w.part = "catleg"
            w.rod([hold(q + at(m * 40, -80 - 28 * j, m * 60 + (m * (1 if z else -1)) * 12 * j), 560, 1135) for j in range(8)], 46, 46, 28, lambda j, *_: W.BLUE if j % 4 == 3 else CAT, taper=lambda t: 1 - 0.3 * t)
    T = curve([P[0], at(-40, -760, -330), at(130, -800, -330), at(230, -700, -300)], 600, 1100, 28); w.part = "cattail"
    w.rod([hold(p, 560, 1130) for p in T], 50, 50, 28, lambda i, *_: W.BLUE if i % 4 == 3 else CAT)


def build(w):
    bird(w)
    bough(w)
    cat(w)
    leaves(w)
    B.first(w, "eye", "bill", "ring", "head", "racket", "toe", "tail", "wing", "body", "cateye", "catear", "cathead", "cat", "catleg", "cattail", "bough", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-620, 560, 1000).tolist(), "target": at(-240, 740, 240).tolist(), "fov": 94},
    "rackets": {"pos": at(560, -420, 1000).tolist(), "target": at(330, -460, 140).tolist(), "fov": 96},
    "cat": {"pos": at(-760, -240, 900).tolist(), "target": at(-520, -600, 0).tolist(), "fov": 96},
}
FLORA = [
    {"species": "Bromeliad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Time"), ("Beetle", "Mass"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
