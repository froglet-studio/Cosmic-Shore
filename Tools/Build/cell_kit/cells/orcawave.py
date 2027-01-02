"""Five killer whales going round and round the core, which has got a piece of ice on top of it with a seal on.

They're about to do it all together.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "orcawave"
SEED = 1425
NAME = "On Three"
DESCRIPTION = "The seal's perfectly safe. It's on the ice. They've had a look, two of them put their heads up and had a proper look at what sort of seal it was, and it's the right sort. Now they've gone off a little way and they're talking. They'll come in side by side, very fast, just under the top, and dive at the last moment, and all the water that was on top of them will keep going. It'll go straight over the ice like somebody clearing a table. It works about three times out of four. They might put this one back on afterwards. They do that, it's for the young one, she's still learning and she went on two. The oldest is somebody's grandmother and it's her plan. It was her mother's. The seal has noticed that there's nobody there."
SUBJECT = "Killer whales (orcas) wave washing a seal off an ice floe."
PARTS = {"nucleus": "Thereistheboat", "membrane": "Penguinslide", "cytoplasm": ("Thaw", "even"), "sky": "Fjord"}
ORIGIN = {
    "maker": "living orcas, a family of them, and ice in pieces",
    "today": "a wave that somebody makes on purpose",
    "needs": "a cold sea with one small dry place in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PATCH, SEA, ORCA = W.TEAMS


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


def orca(w, a, y, k, roll):
    r0 = 790; K = [at((r0 + 10 * math.cos(3 * t)) * math.cos(a + t), y + 40 * math.sin(2.2 * t + roll), (r0) * math.sin(a + t)) for t in np.linspace(-0.30 * k, 0.28 * k, 5)]; P = curve(K, 620, 1000, 26); n = len(P); R = [(0, 26), (0.25, 62), (0.55, 104), (0.8, 98), (1, 52)]; g = lambda i: W.unit(P[min(n - 1, i + 1)] - P[max(0, i - 1)])
    R = [(t, r * k) for t, r in R]; tube_(w, P, R, "orca", 33, 14, lambda t, f, i, q: PATCH if abs(f) > 2.15 or (0.80 < t < 0.92 and 0.75 < abs(f) < 1.35) or (0.25 < t < 0.42 and abs(f) > 1.5) else W.BLUE if i % 6 == 5 else ORCA)
    i0 = int(0.52 * n); w.part = "fin"
    for j in range(5):
        w.rod([hold(P[i0] - g(i0) * (26 * j - 46 + 9 * i) + Y * (104 * k + 12 + 24 * i), 474, 1125) for i in range((9 if roll > 1 else 6) - abs(j - 2) - (j > 2))], 27, 17, 24, lambda i, *_: W.BLUE if i > 6 else ORCA, normal=W.unit(P[i0]))
    o = W.unit(at(P[0] @ X, 0, P[0] @ Z))
    for m in (-1, 1):
        w.part = "fluke"
        for j in range(3):
            w.rod([hold(P[0] - g(0) * (16 + 22 * j + 6 * i) + (o * 0.75 + Y * 0.66) * m * (18 + 23 * i), 474, 1125) for i in range(6 - j)], 26, 16, 23, lambda i, *_: W.BLUE if i > 4 else ORCA)
        i1 = int(0.74 * n); d = W.unit(o * m * 0.8 - Y * 0.6 - g(i1) * 0.3)
        for j in range(3):
            w.part = "flipper"; w.rod([hold(P[i1] + g(i1) * (22 - 24 * j) + d * (92 * k + 22 * i), 474, 1120) for i in range(5 - abs(j - 1))], 26, 17, 23, ORCA)
        w.part = "eye"; i2 = int(0.93 * n); w.plate(hold(P[i2] + o * m * 74 * k + Y * 6, 474, 1125), o * m, Y, (17, 20, 17), W.BLUE)


def floe(w):
    for k in range(3):
        for i in range(-7, 8):
            for j in range(-6, 7):
                x, z = 66 * i, 66 * j; e = (x / (430 - 40 * k)) ** 2 + (z / (370 - 40 * k)) ** 2 + 0.12 * math.sin(5 * math.atan2(z, x))
                if e < 1:
                    w.part = "ice"; w.plate(hold(at(x, 500 + 52 - 44 * k, z), 474, 1110), Y, X, (60, 23, 60), W.BLUE if (i + 2 * j + k) % 7 == 0 else PATCH)
    P = curve([at(-190, 640, 60), at(-60, 668, 80), at(90, 676, 100), at(200, 720, 130)], 600, 800, 22); tube_(w, P, [(0, 26), (0.45, 76), (0.8, 66), (1, 50)], "seal", 28, 15, lambda t, f, i, q: SEA if (i + q) % 6 == 0 else ORCA)
    c = P[-1] + at(44, 34, 22); w.part = "seal head"; f = W.unit(at(0.55, -0.12, 0.82)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); ball(w, c, (s, u, f), (58, 56, 62), 44, (27, 16, 27), lambda i, d: ORCA); w.rod([hold(c + f * (66 + 16 * i) - u * 8, 474, 1125) for i in range(2)], 38, 30, 16, SEA)
    for m in (-1, 1):
        w.part = "seal eye"; w.plate(hold(c + W.unit(s * m * 0.7 + u * 0.35 + f * 0.65) * 68, 474, 1130), W.unit(s * m * 0.7 + f * 0.65), u, (22, 20, 22), W.BLUE); w.part = "seal flipper"; w.rod([hold(P[0] + at(-22 - 20 * i, 8 + 9 * i, m * (10 + 11 * i)), 474, 1115) for i in range(4)], 28, 14, 20, ORCA)


def sea(w):
    for k in range(9):                                                     # rising all round
        r = 90 + 100 * k; n = int(math.tau * r / 82)
        for q in range(n):
            a = q / n * math.tau; h = 46 * math.sin(5 * a - 0.75 * k); p = at(r * math.cos(a), -610 + h - 0.00016 * r ** 2, r * math.sin(a)); w.part = "sea"
            if 480 < np.linalg.norm(p) < 1108 and (q + k) % 5:
                g = at(-math.sin(a), 0.5 * math.cos(5 * a - 0.75 * k), math.cos(a)); w.plate(p, W.unit(np.cross(W.unit(g), at(math.cos(a), 0, math.sin(a)))), W.unit(g), (40 if k % 2 else 60, 16, 74), W.BLUE if (q + 2 * k) % 6 == 0 else PATCH if h > 38 else SEA)
    for q in range(17):                                                    # more ice
        a = 0.2 + q * 2.4; r = 640 + 190 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -640 - 40 * (q % 3), r * math.sin(a)); w.part = "bits"
        for i in range(-1, 2):
            for j in range(-1, 2):
                if (i, j) != (1, 1) and np.linalg.norm(c + at(58 * i, 0, 58 * j)) < 1100:
                    w.plate(c + at(58 * i, 0, 58 * j), Y, X, (52, 24, 52), W.BLUE if i == j else PATCH)


def build(w):
    for q, (a, y, k, ro) in enumerate(((1.02, -400, 1.05, 2.0), (2.12, -330, 1.0, 2.4), (3.45, 40, 0.95, 0.4), (4.75, 130, 0.9, 1.0), (-0.30, 60, 0.80, 0.2))):
        orca(w, a, y, k * 1.12, ro)
    floe(w)
    sea(w)
    B.first(w, "eye", "seal eye", "seal head", "seal", "seal flipper", "fin", "fluke", "flipper", "orca", "ice", "bits", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "seal": {"pos": at(220, 820, 760).tolist(), "target": at(20, 640, 60).tolist(), "fov": 84},
    "one": {"pos": at(820, 160, 1000).tolist(), "target": at(420, 30, 700).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Squid", "Time"), ("Skua", "Charge"), ("Krill", "Space"))]
HIVES = []
