"""A hen sitting on the core with her wings down over it, and five ducklings that she hatched.

She's been told about the feet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ducklinghen"
SEED = 1395
NAME = "They Have Got Very Flat Feet"
DESCRIPTION = "Somebody put six eggs under her in April, and she sat on them, and one didn't come to anything, and five did. They're lovely. They're very yellow, and they've got a sort of a spoon. She showed them scratching and they were hopeless. She showed them a worm and they looked at it as if it was the wrong end of something. Yesterday they saw the pond. They all went in, one two three four five, and she ran up and down the edge screaming until teatime, and they thought that was her way of joining in. They came back when they were ready. Now it's nearly dark and they've all got in underneath, wet, and she's decided not to say anything. There's a foot sticking out. She's looking at it."
SUBJECT = "A hen that hatched ducklings, sitting with them under her wings."
PARTS = {"nucleus": "Foramortgage", "membrane": "Nobodysawathing", "cytoplasm": ("Hatchery", "even"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "living hens, and living ducklings that nobody warned about",
    "today": "a mother with somebody else's children who doesn't mind",
    "needs": "a yard with a pond that's a bit too near",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
DUCKLING, POND, HEN = W.TEAMS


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


def hen(w):
    c = at(0, 690, -30); w.part = "hen"; ball(w, c, (X, Y, Z), (300, 200, 250), 330, (48, 18, 40), lambda i, d: W.BLUE if i % 11 == 0 else POND if d[1] < -0.2 and d[2] > 0.3 and i % 3 == 0 else HEN)
    for m in (-1, 1):                                                      # a wing down each side, like a tent
        for j in range(9):
            z = 230 - 58 * j; L = 14 - abs(j - 4) // 2; K = [hold(at(m * (250 + 330 * math.sin(math.pi * 0.5 * min(1, i / 9)) + (0 if i < 10 else 14 * (i - 9))), 700 - 6 * i - 5.2 * i * i * (1 if i < 14 else 1), z * (1 + 0.012 * i)), 520, 1090) for i in range(L)]; w.part = "wing"
            w.rod(W.resample(np.array(K), 25), 52, 16, 24, lambda i, *_, j=j: W.BLUE if i % 7 == 6 else POND if (i // 7 + j) % 3 == 0 else HEN, normal=at(m * 0.9, 0.45, 0))
    N = curve([at(170, 800, 90), at(260, 890, 170), at(300, 930, 230)], 700, 1050, 24); tube_(w, N, [(0, 128), (0.5, 88), (1, 66)], "neck", 30, 15, lambda t, f, i, q: W.BLUE if i % 4 == 3 else POND if q % 3 == 0 else HEN, X)
    h = at(330, 920, 300); f = W.unit(at(0.25, -0.62, 0.74)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (68, 70, 76), 54, (28, 17, 28), lambda i, d: W.BLUE if i % 9 == 0 else HEN)
    w.part = "beak"; w.rod([hold(h + f * (80 + 22 * i) - u * 5 * i, 474, 1150) for i in range(3)], 40, 34, 21, DUCKLING, taper=lambda t: 1.3 - 0.8 * t)
    for i in range(5):
        w.part = "comb"; w.rod([hold(h + u * (76 + 21 * j) + f * (48 - 25 * i), 474, 1150) for j in range((2, 3, 3, 3, 2)[i])], 22, 20, 20, POND)
    for m in (-1, 1):
        w.part = "wattle"; w.rod([hold(h + f * 66 - u * (48 + 20 * j) + s * m * 17, 474, 1140) for j in range(3)], 20, 24, 19, POND); e = h + W.unit(s * m * 0.85 + u * 0.3 + f * 0.45) * 72; o = W.unit(e - h); w.part = "eye"; w.plate(hold(e, 474, 1150), o, u, (34, 20, 34), DUCKLING); w.plate(hold(e + o * 20, 474, 1150), o, u, (15, 16, 15), W.BLUE)
    for j in range(9):
        d = W.unit(at(-0.62 - 0.02 * j, 0.80 - 0.07 * j, -0.28 + 0.03 * (j % 2))); L = 7 + (j % 3); w.part = "tail"; w.rod([hold(at(-230, 740, -60) + d * (24 * i) + Z * (22 * (j - 4)), 500, 1112) for i in range(L)], 38, 15, 23, lambda i, *_, L=L: W.BLUE if i == L - 1 else HEN if j % 2 else POND, normal=Z)


def duckling(w, c, f, k, wet=False):
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "duckling"; ball(w, c, (s, u, f), (66 * k, 62 * k, 84 * k), 62, (28, 16, 28), lambda i, d: W.BLUE if i % 9 == 0 else DUCKLING); h = c + f * 62 * k + u * 84 * k; w.part = "duck head"; ball(w, h, (s, u, f), (47 * k, 46 * k, 50 * k), 34, (25, 15, 25), lambda i, d: W.BLUE if i % 11 == 5 else DUCKLING)
    w.part = "bill"; w.rod([hold(h + f * (52 + 20 * i) * k - u * (10 + 3 * i), 474, 1140) for i in range(3)], 46, 16, 19 * k, lambda i, *_: HEN, normal=u, taper=lambda t: 0.85 + 0.4 * t)
    for m in (-1, 1):
        w.part = "duck eye"; o = W.unit(s * m * 0.85 + u * 0.25 + f * 0.45); w.plate(hold(h + o * 52 * k, 474, 1145), o, u, (17, 17, 17), W.BLUE)
        if not wet:
            g = c - u * 74 * k + s * m * 34 * k; w.part = "foot"; w.rod([g + u * 6 - u * 20 * i for i in range(2)], 14, 14, 19, HEN)
            for a in (-0.5, 0, 0.5):
                w.rod([hold(g - u * 38 + W.unit(f * math.cos(a) + s * math.sin(a)) * (12 + 20 * i), 474, 1130) for i in range(3)], 20, 13, 19, HEN, normal=u)
    w.part = "duckling"; w.rod([hold(c - f * (84 * k + 18 * i) + u * 12 * i, 474, 1130) for i in range(2)], 34, 15, 20, DUCKLING, normal=u)


def brood(w):
    duckling(w, at(430, -470, 330), W.unit(at(-0.45, 0.12, 0.88)), 1.15); duckling(w, at(-470, -480, 300), W.unit(at(0.35, 0.05, 0.93)), 1.1); duckling(w, at(20, -520, 420), W.unit(at(-0.75, 0.10, 0.64)), 1.2)
    duckling(w, at(700, -430, 60), W.unit(at(0.80, 0.05, 0.60)), 1.0); duckling(w, at(-700, -520, 560), W.unit(at(0.72, 0.06, 0.68)), 1.0, True)


def yard(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 74 * j; pond = (x + 760) ** 2 + (z - 560) ** 2 < 330 ** 2; p = at(x, -640 - 0.00012 * (x * x + z * z), z); w.part = "yard"
            if 560 < np.linalg.norm(p) < 1112 and not pond:
                w.plate(p, Y, X, (62, 8, 62), W.BLUE if (i * 2 + j) % 9 == 0 else HEN if (i * i + 3 * j) % 7 == 0 else POND)
    for k in range(6):
        r = 40 + 56 * k; n = max(5, int(math.tau * r / 56))
        for q in range(n):
            t = q / n * math.tau; p = at(-760 + r * math.cos(t), -668, 560 + r * math.sin(t)); w.part = "pond"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, at(-math.sin(t), 0, math.cos(t)), (24, 14, 48), W.BLUE if k % 2 else DUCKLING)
    for q in range(60):                                                    # straw, that was all quite tidy
        a = q * W.GOLDEN; r = 80 + 430 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -560 + 40 * ((q * 0.5698) % 1), r * math.sin(a)); d = W.unit(at(math.cos(2.7 * q), 0.12, math.sin(2.7 * q))); w.part = "straw"; w.rod([hold(c + d * 24 * i, 500, 1100) for i in range(-2, 3)], 12, 12, 23, DUCKLING)


def build(w):
    hen(w)
    brood(w)
    yard(w)
    B.first(w, "eye", "beak", "comb", "wattle", "head", "neck", "duck eye", "bill", "duck head", "duckling", "foot", "wing", "tail", "hen", "pond", "yard", "straw")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "hen": {"pos": at(560, 860, 980).tolist(), "target": at(200, 800, 120).tolist(), "fov": 82},
    "brood": {"pos": at(100, -300, 1080).tolist(), "target": at(0, -460, 350).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Mayfly", "Time"), ("Ladybird", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
