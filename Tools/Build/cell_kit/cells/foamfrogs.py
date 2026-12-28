"""Six grey tree frogs beating up foam round the core over a pond, in the dark, with all their back legs going.

Nobody has ever seen it finished.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foamfrogs"
SEED = 1391
NAME = "Keep Going, It Is Nearly Stiff"
DESCRIPTION = "It hasn't rained since April. It rained today. They've all come to one branch, over what's going to be a pond, and she's got a cup of something out of herself and she is kicking it. She's got her back legs going like a whisk. The others have come to help, she didn't ask them, they just climbed on and started. It takes all night. If you stop it goes flat. By the morning it's as big as a football and it's gone hard outside, like a meringue, and there are a thousand eggs in the soft part. Four days later the bottom gives way and everybody falls out, into the pond, if there is one. You've got to get it over the pond. That's the thing to remember. One of them last year did it over a road."
SUBJECT = "Grey foam nest tree frogs beating a foam nest over a pond."
PARTS = {"nucleus": "Behindtheears", "membrane": "Kingofthepond", "cytoplasm": ("Croaking", "even"), "sky": "Attheplugend"}
ORIGIN = {
    "maker": "living tree frogs, and a branch that hangs over water",
    "today": "a soft thing that takes all night and a lot of feet",
    "needs": "a pond that has only just happened",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOAM, BRANCH, FROG = W.TEAMS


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


SEATS = (0.52, 1.50, 2.62, 3.66, 4.71, 5.76)


def frog(w, a, k, z):
    """Its head to the core, its elbows out, and its knees higher than its back."""
    o = at(math.cos(a), math.sin(a), 0); s = at(-math.sin(a), math.cos(a), 0); u = W.unit(Z + o * 0.12); C = lambda r, x=0.0, h=0.0: at(0, 0, z) + o * r + s * x * k + Z * h * k
    P = curve([C(585, 0, 90), C(690, 0, 112), C(800, 0, 96), C(900, 0, 60)], 560, 1040, 26); b = B.Body(B.path(P), [(0, 78 * k), (0.25, 116 * k), (0.6, 112 * k), (1, 52 * k)], [(0, 54 * k), (0.4, 78 * k), (1, 36 * k)], back=Z); skin(w, b, len(P), 32, 14, lambda t, f, i, q: ("frog", W.BLUE if i % 5 == 4 else BRANCH if abs(f) < 1.0 and (i * 5 + q * 3) % 11 == 0 else FROG))
    for m in (-1, 1):
        e = C(610, 74 * m, 158); w.part = "eye"
        for d in W.fibonacci(18):
            if d[2] > -0.3 or True:
                w.plate(hold(e + d * 37 * k, 474, 1140), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (22 * k, 14, 22 * k), FOAM)
        w.plate(hold(e + W.unit(Z * 0.8 + s * m * 0.5 - o * 0.3) * 56 * k, 474, 1145), W.unit(Z * 0.8 + s * m * 0.5 - o * 0.3), o, (16, 18, 34 * k), W.BLUE)
        for K, V, part in (([C(860, 40 * m, 40), C(810, 150 * m, 110), C(740, 236 * m, 120)], [(0, 48 * k), (0.5, 50 * k), (1, 34 * k)], "thigh"), ([C(740, 236 * m, 120), C(830, 262 * m, 60), C(930, 246 * m, 20)], [(0, 34 * k), (0.4, 36 * k), (1, 22 * k)], "shin"), ([C(660, 92 * m, 70), C(640, 176 * m, 80), C(560, 176 * m, 50)], [(0, 36 * k), (1, 24 * k)], "arm")):
            Q = curve(K, 500, 1060, 23); tube_(w, Q, V, part, 25, 14, lambda t, f, i, q: W.BLUE if i % 4 == 3 else FROG, Z)
        for q0, d0, n_, part in ((C(930, 246 * m, 20), W.unit(o * 0.45 - s * m * 0.9), 4, "toe"), (C(560, 176 * m, 50), W.unit(-o + s * m * 0.1), 3, "finger")):
            for j in range(-1, 3 if part == "toe" else 2):
                d = W.unit(d0 + np.cross(Z, d0) * 0.42 * j); L = 5 if part == "toe" else 3; w.part = part; w.rod([hold(q0 + d * (16 + 22 * i), 474, 1120) for i in range(L)], 13, 13, 21, FROG); w.plate(hold(q0 + d * (16 + 22 * L), 474, 1120), Z, d, (25, 14, 25), FOAM)


def foam(w):
    for i, d in enumerate(W.fibonacci(96)):                                # foam, in lumps, not where anybody's sitting
        d = np.array(d); r = 28 + 34 * ((i * 0.7549) % 1); c = d * (505 + 34 * ((i * 0.5698) % 1)); w.part = "foam"
        if d @ Z > 0.62:
            continue
        for q, e in enumerate(W.fibonacci(max(7, int(r / 3.2)))):
            if e @ d > -0.25:
                w.plate(hold(c + e * r, 474, 1100), e, W.unit(np.cross(e, at(0.3, 0.5, 0.8))), (r * 0.62, 12, r * 0.62), W.BLUE if q == 2 else FOAM)
    for q in range(9):                                                     # some of it's dripping already
        a = q * W.GOLDEN; r = 90 + 200 * ((q * 0.7549) % 1); L = 4 + q % 5; w.part = "drip"; w.rod([at(r * math.cos(a), -590 - 26 * i, r * math.sin(a)) for i in range(L)], 20, 20, 25, lambda i, *_, L=L: W.BLUE if i == L - 1 else FOAM, taper=lambda t: 1.3 - 0.7 * t)


def pond(w):
    for k in range(10):
        r = 40 + 74 * k; n = max(4, int(math.tau * r / 62))
        for q in range(n):
            t = q / n * math.tau; p = at(r * math.cos(t), -880 + 14 * math.cos(1.5 * k), r * math.sin(t)); w.part = "pond"
            if np.linalg.norm(p) < 1112 and k % 3 != 2:
                w.plate(p, Y, at(-math.sin(t), 0, math.cos(t)), (30, 15, 54), W.BLUE if (q + k) % 5 == 0 else BRANCH)
    K = curve([at(-1000, 380, -430), at(-560, 640, -430), at(0, 760, -420), at(560, 700, -440), at(960, 420, -470)], 800, 1090, 27); tube_(w, K, [(0, 62), (0.5, 52), (1, 32)], "branch", 32, 16, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BRANCH)
    for q in range(16):
        i = 2 + q * (len(K) - 4) // 16; d = W.unit(at(0.6 * math.cos(2.4 * q), 0.5 * math.sin(2.4 * q) - 0.2, 0.5)); s = W.unit(np.cross(d, Z)); w.part = "leaf"
        w.rod([hold(K[i] + d * (56 + 24 * j), 500, 1112) for j in range(6)], 52, 14, 23, lambda j, *_: W.BLUE if j == 2 else BRANCH, taper=lambda t: 0.4 + 1.1 * math.sin(math.pi * min(1, t + 0.1)))


def build(w):
    for q, a in enumerate(SEATS):
        frog(w, a, (1.0, 1.12, 0.96, 1.05, 1.0, 1.1)[q], (150, 110, 160, 120, 150, 120)[q])
    foam(w)
    pond(w)
    B.first(w, "eye", "finger", "toe", "frog", "thigh", "shin", "arm", "foam", "drip", "leaf", "branch", "pond")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "frog": {"pos": at(330, 860, 860).tolist(), "target": at(520, 340, 220).tolist(), "fov": 84},
    "under": {"pos": at(0, -700, 760).tolist(), "target": at(0, -460, 0).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Moth", "Time"), ("Dragonfly", "Charge"), ("Mayfly", "Space"))]
HIVES = []
