"""Ten lambs racing round the core as if it was a hill, with one of them going the other way.

They do it at about six o'clock.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lambrace"
SEED = 1502
NAME = "It Happens at About Six O'Clock"
DESCRIPTION = "All day they've been lambs. They've been having a drink and lying down and standing on their mothers. And then it gets to about six, and the sun's low, and there's one of them stops with its head up, as if somebody had said something. Then they're all off. They go along the top of the bank as hard as they can go, ten of them, down to the oak tree and round it, and they stop. Nobody's told them to stop. They all stand and look at each other. Then it's back again, and one of them goes straight up in the air on the way with all four legs stiff, and it comes down facing the wrong way and has to go round and catch everybody up. The mothers are shouting. It goes on for twenty minutes. Then it's as if it was never them, they've gone back to being lambs. They do it tomorrow."
SUBJECT = "Spring lambs racing each other round a field in the evening."
PARTS = {"nucleus": "Parasols", "membrane": "Cupfinal", "cytoplasm": ("Sheepcount", "comets"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "living lambs, and a bank with a tree on the end",
    "today": "ten people who've had the same idea",
    "needs": "a hill you can go all the way round",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEG, GRASS, LAMB = W.TEAMS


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


def lambs(w):
    for q in range(10):
        a = q / 10 * math.tau + 0.10 * math.sin(3 * q); back = q == 6; jump = q in (2, 6); r = 805 if not jump else 890; u = ring(a, 1); f = ring(a - math.pi / 2, 1) * (-1 if back else 1); tip = 0.20 * math.sin(2.1 * q); f, u2 = W.unit(f * math.cos(tip) + u * math.sin(tip)), W.unit(u * math.cos(tip) - f * math.sin(tip)); c = ring(a, r, 40 * math.sin(1.9 * q)); k = 200; beast(w, c, f, u2, k, LAMB, "lamb", LEG); s = np.cross(u2, f)
        for x in (1, -1):
            for m in (-1, 1):
                sw = 0.0 if jump else x * 0.75 * (1 if q % 2 else -0.8) + 0.18 * m; d = W.unit(-u2 + f * sw); V = [c + f * x * k * 0.42 + s * m * k * 0.20 - u2 * k * 0.30 + d * k * 0.15 * i for i in range(6)]; w.part = "leg"
                if all(484 < np.linalg.norm(v) < 1130 for v in V):
                    w.rod(V, 28, 28, k * 0.15, lambda i, *_: W.BLUE if i == 5 else LEG)
        V = [c - f * k * (0.62 + 0.09 * i) + u2 * k * (0.16 + 0.10 * i) for i in range(4)]; w.part = "tail"; w.rod([v for v in V if np.linalg.norm(v) < 1130], 30, 28, 20, LAMB)


def hill(w):
    for k in range(-5, 6):                                                 # the bank, right round
        r = 560 - 5.0 * k * k; n = 64
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, 66 * k); w.part = "bank"
            if np.linalg.norm(p) > 500:
                w.plate(p, W.unit(ring(a, 1) + Z * 0.10 * k), Z, (math.tau * r / n * 0.9, 6, 60), W.BLUE if (i + 3 * k) % 8 == 0 else GRASS)
                if (3 * i + 5 * k) % 7 == 0:
                    w.part = "grass"; w.rod([p + W.unit(ring(a, 1) + ring(a + 1.57, 0.4 * math.sin(i))) * (18 + 19 * j) for j in range(3)], 20, 12, 19, GRASS, taper=lambda t: 1.2 - 0.8 * t)
    b = math.radians(-64)                                                  # the oak tree, on the end of it
    w.part = "trunk"; w.rod([ring(b, 590 + 26 * i, -330) for i in range(9)], 60, 56, 26, lambda i, *_: W.BLUE if i % 4 == 3 else GRASS)
    for q in range(110):
        y = 1 - 2 * (q + 0.5) / 110; g = q * W.GOLDEN; h = math.sqrt(1 - y * y); d = at(h * math.cos(g), y, h * math.sin(g)); p = ring(b, 880, -370) + d * 180; w.part = "crown"
        if np.linalg.norm(p) < 1110:
            w.plate(p, d, W.unit(np.cross(d, at(0.3, 0.2, 0.9))), (42, 8, 42), W.BLUE if q % 7 == 0 else GRASS)


def build(w):
    lambs(w)
    hill(w)
    B.first(w, "lambeye", "lambear", "lambhead", "lamb", "leg", "tail", "trunk", "crown", "bank", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "three": {"pos": at(520, 820, 900).tolist(), "target": at(420, 700, 0).tolist(), "fov": 78},
    "wrong": {"pos": at(-820, -480, 880).tolist(), "target": at(-640, -460, 0).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Hare", "Time"), ("Butterfly", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
