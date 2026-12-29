"""A hoatzin on a branch over the water, with the core under its breast and one of its chicks climbing back up.

It eats leaves, like a cow. It smells like one too.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hoatzin"
SEED = 1165
NAME = "There Is a Smell of Cow"
DESCRIPTION = "It is a large bird with a face like a surprise, and it lives on leaves, and it keeps them in the front of itself until they have gone off. That takes most of the day. It is not much good at flying because of all the leaves. Its children have claws on their wings. If anything comes they drop straight into the river, and swim, and when it has gone they climb all the way back up, hand over hand. Come in under the wing, past the core, and up through the crest."
PARTS = {"nucleus": "Movealongplease", "membrane": "Geckos", "cytoplasm": ("Luck", "twine"), "sky": "Notcomingdown"}
ORIGIN = {
    "maker": "a living hoatzin beside a slow river",
    "today": "a bird has two wings and no hands",
    "needs": "a bird that eats leaves like a cow, with children that climb",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, WING, BIRD = W.TEAMS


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


F = W.unit(at(0.93, -0.02, 0.36))                                           # the way it is looking
V = W.unit(Y - F * (Y @ F))
S_ = np.cross(V, F)
H = at(170, 790, 170)


def head(w):
    w.part = "head"
    ball(w, H, (S_, V, F), (88, 88, 112), 84, (38, 22, 38), lambda q, d: BIRD if d[2] < 0.15 else WATER)
    for k in range(4):
        w.part = "bill"
        for e in (-1, 1):
            w.plate(hold(H + F * (118 + 32 * k) - V * (12 + 6 * k) + V * e * (22 - 3 * k), 480, 1138), V * e, F, (66 - 13 * k, 30 - 4 * k, 31), W.BLUE if k == 3 else BIRD)
    for m in (-1, 1):
        o = W.unit(S_ * m + V * 0.1 + F * 0.35)
        w.part = "eye"
        w.plate(H + o * 104 + V * 14, o, V, (60, 24, 60), WING)
        w.plate(H + o * 126 + V * 14, o, V, (26, 20, 26), W.BLUE)
    for q in range(15):                                                    # a crest that has had a shock
        a = -0.62 + 2.15 * q / 14
        for m in (-1, 0, 1):
            d = W.unit(V * math.cos(a) - F * math.sin(a) + S_ * m * 0.42)
            w.part = "crest"
            w.rod([p for p in (H + d * (118 + 36 * k) - F * 1.4 * k * k for k in range(7)) if np.linalg.norm(p) < 1136], 30, 16, 35, lambda k, *_: W.BLUE if k == 5 else BIRD, normal=S_, taper=lambda t: 1.15 - 0.75 * t)


def bird(w):
    N = curve([H - F * 70 - V * 60, at(-20, 660, -140), at(-60, 540, -330), at(20, 380, -480)], 540, 960, 38)
    k = [(0, 66), (0.5, 82), (1, 150)]
    skin(w, B.Body(B.path(N), k, k, back=-Z), len(N), 44, 18, lambda s, f, i, q: ("neck", W.BLUE if i % 3 == 2 else BIRD))
    P = curve([at(20, 440, -440), at(20, 200, -640), at(-20, -60, -690), at(-90, -330, -640)], 600, 960, 46)
    b = B.Body(B.path(P), [(0, 150), (0.35, 250), (0.7, 225), (1, 90)], [(0, 120), (0.35, 190), (0.7, 180), (1, 70)], back=-Z)
    skin(w, b, len(P), 56, 20, lambda s, f, i, q: ("body", W.BLUE if (i + q) % 5 == 0 else BIRD))
    for q in range(-4, 5):                                                 # a long tail with a pale end
        d = W.unit(at(-0.22 + 0.17 * q, -1, 0.35))
        w.part = "tail"
        w.rod([hold(at(-90 + 16 * q, -390, -640) + d * 42 * j, 480, 1120) for j in range(11)], 54, 16, 41, lambda j, *_: W.BLUE if j > 8 else WING, normal=Z)
    for m in (-1, 1):                                                      # wings half open, to keep its balance
        A = curve([at(m * 190, 330, -520), at(m * 460, 480, -420), at(m * 740, 520, -190), at(m * 900, 400, 60)], 620, 1060, 42)
        w.part = "arm"
        w.rod(A, 104, 74, 40, lambda i, *_: W.BLUE if i % 4 == 3 else BIRD, normal=Y, taper=lambda t: 1.2 - 0.5 * t)
        n = len(A)
        for i in range(1, n):
            t = i / (n - 1)
            g = W.unit(A[i] - A[i - 1]); d = W.unit(at(m * (0.05 + 0.75 * max(0, t - 0.35)), -1, 0.05 + 0.10 * t)); nn = W.unit(np.cross(g, d))
            Q = [A[i] + d * (64 + 42 * j) for j in range(int(np.interp(t, [0, 0.4, 0.8, 1], [8, 12, 14, 12])))]
            Q = [p for p in Q if 490 < np.linalg.norm(p) < 1126]
            if len(Q) > 1:
                w.part = "feather"
                w.rod(Q, 42, 16, 41, lambda j, *_, L=len(Q): W.BLUE if j == L - 1 or j == 3 else WING, normal=nn)
        for q in range(4):                                                 # toes round the branch
            d = W.unit(at(m * 0.10 + 0.32 * (q - 1.5), -0.35, 0.9))
            w.part = "foot"
            w.rod([hold(at(m * 130, -500, -470) + d * 36 * j - Y * 5 * j * j, 480, 1100) for j in range(5)], 40, 24, 35, lambda j, *_: W.BLUE if j == 4 else BIRD, normal=Y)


def branch(w):
    P = curve([at(-1040, -260, 60), at(-640, -520, -220), at(-100, -600, -400), at(430, -590, -300), at(860, -400, 40), at(960, -120, 420)], 640, 1060, 48)
    k = [(0, 98), (0.5, 72), (1, 34)]
    skin(w, B.Body(B.path(P), k, k, back=Y), len(P), 44, 18, lambda s, f, i, q: ("branch", W.BLUE if (2 * i + q) % 7 == 0 else WATER))
    j = int(len(P) * 0.80)                                                 # and the chick, on its way up again
    for t, c in ((0, P[j] + at(-60, -280, 150)),):
        u = W.unit(P[j] - c); f = Z; s_ = np.cross(u, f)
        w.part = "chick"
        ball(w, c, (s_, u, f), (92, 130, 86), 78, (40, 22, 40), lambda q, d: W.BLUE if q % 6 == 0 else BIRD)
        ball(w, c + u * 184 + f * 24, (s_, u, f), (66, 62, 74), 46, (34, 20, 34), BIRD)
        w.plate(c + u * 176 + f * 122, u, f, (40, 28, 54), W.BLUE)
        for m in (-1, 1):
            w.part = "small eye"
            w.plate(c + u * 200 + f * 62 + s_ * m * 74, s_ * m, u, (38, 22, 38), WING)
            E = [c + s_ * m * 100 + u * 60, c + s_ * m * 200 + u * 90, c + s_ * m * 215 + u * 180, c + s_ * m * 150 + u * 270]
            w.part = "small arm"
            w.rod(W.resample(np.array(E), 30), 40, 26, 28, BIRD, normal=f)
            for e in (-1, 1):
                w.plate(E[-1] + u * 34 + s_ * e * 16, f, W.unit(u - f * 0.3), (14, 20, 44), W.BLUE)
            w.rod([c - u * 90 + s_ * m * (40 + 22 * i) - u * 26 * i for i in range(4)], 28, 22, 32, WING, normal=f)
    for i in range(5, len(P) - 2, 5):                                      # leaves, for later
        for m in (-1, 1):
            g = W.unit(P[i + 1] - P[i - 1]); d = W.unit(g * 0.4 + np.cross(g, Y) * m + Y * 0.1); n_ = W.unit(Y - d * (Y @ d)); s_ = np.cross(d, n_)
            if 18 > i > 11:
                continue
            for r in range(6):
                for e in (-1, 1):
                    w.part = "leaf"
                    wd = 74 * math.sin(math.pi * (r + 1) / 7.5)
                    w.plate(hold(P[i] + d * (100 + 40 * r) + s_ * e * (wd / 2 + 4), 480, 1130), W.unit(n_ + s_ * e * 0.35), d, (wd * 0.9, 16, 36), WATER if r % 5 else W.BLUE)


def river(w):
    for k in range(1, 12):
        r = 66 * k; n = int(math.tau * r / 80)
        for i in range(n):
            a = i / n * math.tau
            p = at(r * math.cos(a) + 260, -905 + 22 * math.cos(k * 1.9), r * math.sin(a) + 120)
            if 840 < np.linalg.norm(p) < 1118 and k % 4:
                w.part = "river"
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.88, 16, 52), W.BLUE if k % 4 == 1 and i % 2 else WATER)


def build(w):
    head(w)
    bird(w)
    branch(w)
    river(w)
    B.first(w, "eye", "small eye", "bill", "crest", "head", "neck", "foot", "arm", "small arm", "chick", "body", "tail", "feather", "leaf", "branch", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "head": {"pos": at(760, 820, 640).tolist(), "target": at(100, 780, 40).tolist(), "fov": 92},
    "chick": {"pos": at(980, -240, 560).tolist(), "target": at(760, -440, 200).tolist(), "fov": 100},
    "back": {"pos": at(-560, 560, -840).tolist(), "target": at(0, 120, -200).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GiantPad", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Dragonfly", "Charge"), ("Eel", "Time"), ("Egret", "Space"))]
HIVES = []
