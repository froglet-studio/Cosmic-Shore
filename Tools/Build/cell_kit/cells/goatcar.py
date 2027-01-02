"""A small car with the core inside it and a goat standing on the roof.

They'd left it on its own for four minutes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatcar"
SEED = 1522
NAME = "They Had Only Gone In for Milk"
DESCRIPTION = "They've come out of the shop and there's a goat on the car. It's not next to the car. It's on it, on the top, with all four feet together, and it's looking out over the harbour as if it'd paid. It's got a lovely view. It got up by the bonnet, you can see how it got up, there's a lot of little dents that go up like stairs. She says shoo. It looks at her. It's got yellow eyes and the pupils go sideways. He says he'll start the engine, that'll shift it, and he does, and it shifts its weight a bit, and it's eating the aerial. So he drives off very slowly. He thinks it'll get down. And they've gone all along the front like that, at four miles an hour, past the hotel, and people are waving, and the goat's got its beard blowing back, and there's another two running along behind."
SUBJECT = "A goat standing on the roof of a parked car."
PARTS = {"nucleus": "Ithadoneowner", "membrane": "Heiscomingdown", "cytoplasm": ("Barb", "even"), "sky": "Onlybit"}
ORIGIN = {
    "maker": "living goats, and somewhere higher to stand",
    "today": "somebody who likes to see where they're going",
    "needs": "a harbour front, outside the shop",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HORN, CAR, GOAT = W.TEAMS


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


def goat(w):
    ok = lambda v: 484 < np.linalg.norm(v) < 1150
    P = curve([at(250, 800, 0), at(90, 850, 0), at(-90, 840, 0), at(-250, 810, 0)], 760, 900, 20); tube_(w, P, [(0, 92), (0.4, 116), (0.8, 122), (1, 80)], "goat", 28, 18, lambda t, f, i, q: W.BLUE if i % 6 == 5 else HORN if (0.35 < t < 0.7) else GOAT, Y)
    N = [at(290 + 21 * i, 850 + 20 * i, 10 + 6 * i) for i in range(6)]; w.part = "neck"; w.rod(N, 110, 104, 30, lambda i, *_: W.BLUE if i == 3 else GOAT, taper=lambda t: 1.15 - 0.35 * t)
    c = at(420, 950, 60); f = W.unit(at(0.86, -0.14, 0.48)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (64, 66, 82), 110, (24, 16, 24), lambda i, d: W.BLUE if i % 13 == 0 else GOAT); w.part = "muzzle"; w.rod([v for v in [c + f * (84 + 19 * i) - u * (8 + 3 * i) for i in range(5)] if ok(v)], 70, 62, 19, lambda i, *_: W.BLUE if i == 4 else GOAT, taper=lambda t: 1.15 - 0.4 * t)
    w.part = "beard"; w.rod([c + f * (120 - 4 * i) - u * (62 + 17 * i) for i in range(6)], 36, 26, 17, lambda i, *_: W.BLUE if i == 5 else HORN, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        w.part = "horn"; H = [c + u * (58 + 24 * i - 2.4 * i * i) + s * m * (26 + 6 * i) - f * (16 + 20 * i) for i in range(9)]; w.rod([v for v in H if ok(v)], 30, 30, 25, lambda i, *_: W.BLUE if i % 3 == 2 else HORN, taper=lambda t: 1.3 - 0.8 * t)
        o = W.unit(s * m * 0.85 + u * 0.3 + f * 0.4); w.part = "eye"; w.plate(c + o * 76, o, f, (30, 20, 34), HORN); w.plate(c + o * 94, o, f, (10, 16, 26), W.BLUE); w.part = "ear"; w.rod([v for v in [c + s * m * (70 + 17 * i) - u * 6 * i - f * 22 for i in range(5)] if ok(v)], 34, 15, 17, GOAT, normal=f, taper=lambda t: 1.2 - 0.7 * t)
        for x, sw in ((210, -9), (-200, 9)):                               # all four feet together
            w.part = "leg"; w.rod([at(x + sw * i, 740 - 23 * i, 56 * m) for i in range(8)], 44, 42, 23, lambda i, *_: W.BLUE if i == 7 else HORN if i > 4 else GOAT)
    w.part = "tail"; w.rod([at(-300 - 14 * i, 880 + 19 * i, 0) for i in range(4)], 38, 26, 21, lambda i, *_: W.BLUE if i == 3 else GOAT)


def top(x):
    return 500 if -470 < x < 330 else 500 - 1.35 * (x - 330) if 330 <= x < 560 else 190 - 0.10 * (x - 560) if x >= 560 else 500 - 0.95 * (-470 - x)


def car(w):
    for m in (-1, 1):
        for i in range(-15, 16):
            x = 62 * i
            for j in range(18):
                y = -430 + 56 * j; z = m * (500 - 0.00011 * x * x * 1.4 - 50 * max(0, (y - 120) / 400)); p = at(x, y, z)
                if y > top(x) + 20 or np.linalg.norm(p) > 1096 or min(math.hypot(x - 560, y + 400), math.hypot(x + 560, y + 400)) < 205:
                    continue
                glass = 130 < y < min(top(x) - 40, 430) and -640 < x < 440 or -330 < x < 330 and -270 < y < 430; pillar = False; w.part = "side"
                if glass and not pillar:
                    continue
                w.plate(p, W.unit(at(0, 0.12, m)), X, (50, 4, 56), W.BLUE if j == 6 or (abs(x + 70) < 34 and j == 8) else CAR)
        for cx in (560, -560):
            for k, C in ((92, HORN), (150, W.BLUE), (190, CAR)):
                n = int(math.tau * k / 48)
                for i in range(n):
                    a = i / n * math.tau; d = at(math.cos(a), math.sin(a), 0); w.part = "wheel"; w.plate(at(cx, -430, m * 500) + d * k, W.unit(d * 0.4 + Z * m) if k < 190 else d, at(-math.sin(a), math.cos(a), 0), (44 if k < 190 else 120, 9, math.tau * k / n * 0.86), C)
    for i in range(-15, 16):                                               # bonnet, roof and the little dents
        x = 62 * i
        for j in range(-5, 6):
            z = 82 * j; y = top(x) - 0.00010 * z * z; p = at(x, y, z); w.part = "top"
            if np.linalg.norm(p) < 1096 and np.linalg.norm(p) > 500 and not (330 < x < 560 or -690 < x < -470):
                w.plate(p, Y, X, (75, 4, 56), W.BLUE if (x > 560 and (i + 2 * j) % 4 == 0) or abs(j) == 5 else CAR)
    for m in (-1, 1):
        for i in range(12):
            a = i / 12 * math.tau; w.part = "lamp"; w.plate(at(925, 20 + 66 * math.sin(a), 330 * m + 66 * math.cos(a)), X, at(0, math.sin(a), math.cos(a)), (30, 30, 34), W.BLUE if i % 3 == 0 else HORN)
    for j in range(-6, 7):
        w.part = "bumper"; w.plate(at(960 - 0.00016 * (70 * j) ** 2, -250, 70 * j), X, Z, (50, 30, 64), W.BLUE if j % 3 == 0 else HORN)


def front(w):
    for i in range(-13, 14):
        for j in range(-11, 12):
            p = at(80 * i + 40 * (j % 2), -690, 80 * j); w.part = "road"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (72, 3, 72), W.BLUE if j == 9 or (i + 3 * j) % 13 == 0 else CAR)
    for x, z, k in ((-690, 520, 150), (-380, 690, 150)):                   # and there's another two
        c = at(x, -570, z); f = W.unit(at(1, 0.15, -0.1)); u = W.unit(Y - f * (Y @ f)); beast(w, c, f, u, k, GOAT, "kid", HORN); s = np.cross(u, f)
        for t in (1, -1):
            for m in (-1, 1):
                V = [c + f * t * k * (0.42 + 0.10 * i) + s * m * k * 0.22 - u * k * (0.34 + 0.10 * i) for i in range(4)]; w.part = "kidleg"
                if all(np.linalg.norm(v) < 1110 for v in V):
                    w.rod(V, 22, 22, k * 0.15, GOAT)


def build(w):
    goat(w)
    car(w)
    front(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "beard", "head", "neck", "leg", "goat", "tail", "lamp", "bumper", "wheel", "kideye", "kidhead", "kid", "kidleg", "side", "top", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "goat": {"pos": at(560, 980, 960).tolist(), "target": at(160, 860, 0).tolist(), "fov": 66},
    "three": {"pos": at(980, 240, 760).tolist(), "target": at(100, 0, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Gecko", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
