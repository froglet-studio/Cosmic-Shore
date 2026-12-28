"""A chambered nautilus going up at night, with the core in the middle of its shell where it began.

It will go down again before it's light.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "nautilusnight"
SEED = 1397
NAME = "It Moves Into a Bigger Room Every Month"
DESCRIPTION = "When it hatched it had seven rooms and lived in the last one. When it's too big for a room it moves forward, and builds a wall behind it, and lets the water out through a very small pipe, and that's another one empty. It's got thirty now, and it hasn't been back to any of them. They keep it up. All day it hangs about at the bottom, in the dark, and at night it rises eight hundred feet to see what there is, backwards, bumping into things. It's got ninety arms and it isn't good with any of them, and an eye that's a hole with nothing in it. It's seen off the trilobites. It saw the first fish and wasn't impressed. It's done this every night for five hundred million years, and it's got no plans to do anything else."
SUBJECT = "A chambered nautilus rising at night on its vertical migration."
PARTS = {"nucleus": "Hesstillinit", "membrane": "Slowtown", "cytoplasm": ("Swarm", "streams"), "sky": "Bringingalamp"}
ORIGIN = {
    "maker": "living nautiluses, and a long way for them to go up",
    "today": "a creature that shuts the door on every room it has lived in",
    "needs": "a deep place that everybody leaves at night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLAME, HOOD, SHELL = W.TEAMS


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


def shell(w):
    n = 74; A0, A1 = 3.55, 3.55 + 5.35; P, R = [], []
    for i in range(n):
        t = i / (n - 1); a = A0 + (A1 - A0) * t; R.append(54 + 226 * t ** 1.5); P.append(at((474 + R[-1] * 1.12) * math.cos(a), (474 + R[-1] * 1.12) * math.sin(a), 0))
    P = np.array(P); d = np.r_[0, np.cumsum(np.linalg.norm(P[1:] - P[:-1], axis=1))]; R = np.array(R); N = int(d[-1] / 33); u = np.linspace(0, d[-1], N); P = np.stack([np.interp(u, d, P[:, k]) for k in range(3)], 1); R = np.interp(u, d, R)
    for i in range(N - 1):
        g = W.unit(P[min(N - 1, i + 1)] - P[max(0, i - 1)]); o = W.unit(P[i]); o = W.unit(o - g * (o @ g)); k = max(7, int(math.tau * R[i] / 46)); t = i / N
        for q in range(k):
            a = q / k * math.tau; e = o * math.cos(a) + Z * math.sin(a) * 0.86; out = math.cos(a); w.part = "shell"; flame = out > -0.35 and math.sin(0.62 * i + 1.5 * abs(math.sin(a))) > 0.35 and t < 0.80
            if math.cos(a) < -0.80 and i % 2:
                continue
            w.plate(hold(P[i] + e * R[i], 474, 1125), W.unit(o * math.cos(a) + Z * math.sin(a)), g, (math.tau * R[i] / k * 0.86, 13, 31), W.BLUE if i % 9 == 8 else FLAME if flame else SHELL)
    return P, R, N


def animal(w, P, R, N):
    c = P[-1]; g = W.unit(P[-1] - P[-4]); o = W.unit(c - g * (c @ g)); r = R[-1]; h = lambda a, b, d: c + o * a * r + Z * b * r + g * d
    for j in range(9):                                                     # a leather hood, that shuts
        b = -0.72 + 0.18 * j; w.part = "hood"; L = 7 - abs(j - 4) // 2; w.rod([hold(h(0.86 - 0.35 * b * b, b, 6 + 26 * i) - o * 2.2 * i * i, 474, 1140) for i in range(L)], 44, 20, 25, lambda i, *_, j=j: W.BLUE if i == 2 and j % 2 else HOOD if (i + j) % 4 else FLAME, normal=o)
    for m in (-1, 1):                                                      # an eye with nothing in it
        e = h(0.18, 0.80 * m, 66); w.part = "eye"
        for r_, C, z in ((0, W.BLUE, 28), (27, HOOD, 18), (54, FLAME, 6)):
            k = max(1, int(math.tau * r_ / 28))
            for q in range(k):
                a = q / k * math.tau; w.plate(hold(e + (o * math.cos(a) + g * math.sin(a)) * r_ + Z * m * z, 474, 1140), Z * m, o, (26, 18, 26), C)
    for q in range(46):                                                    # arms, more or less
        a = q * W.GOLDEN; rr = math.sqrt((q + 0.5) / 46); x, z = 0.62 * rr * math.cos(a) - 0.10, 0.62 * rr * math.sin(a); d = W.unit(g + o * (0.75 * x + 0.10) + Z * 0.9 * z); L = 6 + (q * 5) % 6; w.part = "arm"
        w.rod([hold(h(x, z, 40) + d * 24 * i + o * 9 * math.sin(0.8 * i + q) + Z * 9 * math.cos(0.7 * i + 2 * q), 480, 1125) for i in range(L)], 24, 24, 23, lambda i, *_, L=L: W.BLUE if i == L - 1 else HOOD if i % 3 else FLAME, taper=lambda t: 1.25 - 0.75 * t)
    w.part = "funnel"; q0 = h(-0.50, 0, 40); d = W.unit(g * 0.8 - o * 0.4)
    for i in range(4):
        for q in range(8):
            a = q / 8 * math.tau; e = np.cross(d, Z) * math.cos(a) + Z * math.sin(a); w.plate(hold(q0 + d * 25 * i + e * (52 - 6 * i), 474, 1125), W.unit(e), d, (34 - 4 * i, 15, 23), W.BLUE if i == 3 else HOOD)


def deep(w):
    for q in range(5):                                                     # the others, on their way up too
        a = (0.95, 1.55, 3.95, 4.6, 5.35)[q]; c = at(860 * math.cos(a), 860 * math.sin(a), -430 - 60 * (q % 2)); c = hold(c, 600, 1030); k = 0.8 + 0.12 * (q % 3)
        for i in range(13):
            t = i / 12; b = 0.6 + q + 5.4 * t; R = (14 + 34 * t) * k; r = (26 + 50 * t) * k; p = c + at(r * math.cos(b), r * math.sin(b), 0); w.part = "far shell"
            w.plate(p, at(math.cos(b), math.sin(b), 0), at(-math.sin(b), math.cos(b), 0), (R * 1.7, 22, r * 0.40), FLAME if i % 3 == 0 and i < 10 else SHELL)
        b = 0.6 + q + 5.4; g = at(-math.sin(b), math.cos(b), 0); w.part = "far arm"
        for j in range(5):
            w.rod([hold(c + at(math.cos(b), math.sin(b), 0) * (76 + 13 * (j - 2)) * k + W.unit(g + at(math.cos(b), math.sin(b), 0) * 0.2 * (j - 2)) * (22 + 21 * i), 500, 1115) for i in range(4)], 13, 13, 20, HOOD)
    for i in range(170):                                                   # a slope, a long way down
        a = i * W.GOLDEN; r = 60 + 740 * math.sqrt((i + 0.5) / 170); p = at(r * math.cos(a), -860 + 0.10 * r * math.cos(a), r * math.sin(a) - 60); w.part = "slope"
        if np.linalg.norm(p) < 1105:
            w.plate(p, W.unit(at(-0.1 + 0.2 * math.sin(3 * i), 1, 0.2 * math.cos(2 * i))), X, (66, 24, 54), W.BLUE if i % 8 == 0 else HOOD if i % 3 else FLAME)


def build(w):
    P, R, N = shell(w)
    animal(w, P, R, N)
    deep(w)
    B.first(w, "eye", "funnel", "arm", "hood", "shell", "far arm", "far shell", "slope")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-100, -200, 1080).tolist(), "target": at(-560, -560, 120).tolist(), "fov": 84},
    "side": {"pos": at(760, 560, 820).tolist(), "target": at(420, 420, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Anemone", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Squid", "Mass"), ("Krill", "Time"), ("Isopod", "Charge"), ("Minnow", "Space"))]
HIVES = []
