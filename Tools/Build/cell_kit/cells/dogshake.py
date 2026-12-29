"""A dog shaking itself, with the core in the middle of it and the water going off in all directions.

It came over to you first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogshake"
SEED = 1465
NAME = "It Came Over to Do It Next to You"
DESCRIPTION = "There was a whole beach. There's a mile and a half of it, and nobody on it. It's been in the sea, and it's come out, and it's walked past all of that to where you are, and you've got a sandwich. It starts with the nose. It goes along the dog from there, one end's going left while the other's still going right, and the skin goes right round, a good deal further than the dog does. It does it four times a second. A mouse has to do it thirty times. A bear's in no hurry. Somebody measured all of them, he had a hose. It gets half of the water off in the time that it takes you to say its name. Then it's you that's got it. It's looking very pleased. It's found a stick."
SUBJECT = "A wet dog shaking itself dry."
PARTS = {"nucleus": "Sheepdog", "membrane": "Longdog", "cytoplasm": ("Splashing", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "living dogs, wet ones",
    "today": "the inside of a very short storm",
    "needs": "a dog and all the water that it had",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, SKIN, DOG = W.TEAMS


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


def box(a, r, z=0.0, k=0.34):
    """Round a corner that's nearly square."""
    c, s = math.cos(a), math.sin(a); q = (abs(c) ** (2 / k) + abs(s) ** (2 / k)) ** (-k / 2)
    return at(r * q * c, r * q * s, z)


def dog(w):
    for k in range(17):                                                    # looking along it, and every ring's got to a different place
        t = k / 16; z = 260 - 46 * k; r = 520 + 90 * math.sin(math.pi * min(1, 0.15 + 0.7 * t)); n = int(math.tau * r / 46); tw = 0.55 * math.sin(1.25 * k)
        for i in range(n):
            a = i / n * math.tau + tw; loose = 1 + 0.055 * math.sin(5 * a + 1.4 * k); w.part = "skin" if i % 9 in (0, 1, 2) else "dog"; w.plate(ring(a, r * loose, z), W.unit(ring(a, 1) + ring(a + math.pi / 2, 0.35 * math.cos(1.25 * k))), Z, (math.tau * r / n * 0.86, 15, 41), W.BLUE if i % 9 == 1 and k % 2 else SKIN if i % 9 < 3 else DOG)
    c = at(60, 620, 370); w.part = "head"; s, u, f = (np.array(v, float) for v in ((0.88, -0.47, 0), (0.47, 0.88, 0), (0, 0, 1))); ball(w, c, (s, u, f), (178, 160, 150), 320, (31, 16, 31), lambda i, d: SKIN if abs(d[0]) < 0.24 and d[1] > -0.2 else W.BLUE if i % 14 == 0 else DOG)
    w.part = "muzzle"; w.rod([hold(c + f * (146 + 19 * i) - u * 40, 474, 1140) for i in range(5)], 130, 104, 19, lambda i, *_: SKIN if i < 4 else W.BLUE, normal=u, taper=lambda t: 1.1 - 0.35 * t)
    for m in (-1, 1):
        w.part = "eye"; w.rod([hold(c + s * (m * 86 + 14 * i) + u * (42 - 4 * i * i) + f * 142, 474, 1140) for i in range(-2, 3)], 20, 26, 15, W.BLUE, normal=f)
        g = [c + s * m * (150 + 27 * i) + u * (110 + (34 if m > 0 else -20) * i - 2.4 * i * i * (1 if m > 0 else -0.8)) + f * (10 - 4 * i) for i in range(10)]; w.part = "ear"   # one up, one also up
        for i, p in enumerate(g):
            d = W.unit(g[min(i + 1, 9)] - g[max(i - 1, 0)]); q = np.cross(d, f); wd = 130 * math.sin(math.pi * min(1, 0.25 + 0.075 * i))
            for j in (-1, 0, 1):
                if np.linalg.norm(p + q * j * wd / 3) < 1130:
                    w.plate(p + q * j * wd / 3, f, d, (wd / 3 * 0.88, 18, 27), W.BLUE if j == 0 and i % 3 == 2 else DOG)
    for a, z in ((-1.02, 170), (-2.12, 170), (-0.98, -400), (-2.16, -400)):    # braced
        o = ring(a, 1); L = curve([ring(a, 560, z), ring(a - 0.08 * math.copysign(1, o @ X), 760, z + 20), ring(a, 940, z + 10)], 540, 1060, 22); tube_(w, L, [(0, 96), (0.5, 62), (1, 58)], "leg", 28, 14, lambda t, f1, i, q: SKIN if t > 0.82 else W.BLUE if i % 6 == 5 else DOG, Z)
    w.part = "tail"; T = [ring(1.3 + 0.10 * i, 560 + 5 * i, -520 - 21 * i) for i in range(14)]; w.rod([v for v in T if np.linalg.norm(v) < 1115], 56, 50, 40, lambda i, *_: W.BLUE if i % 4 == 3 else SKIN, normal=Z)


def water(w):
    for q in range(26):                                                    # off, in a pinwheel
        a0 = q / 26 * math.tau; z0 = 150 - 480 * ((q * 0.7549) % 1); L = 11 + q % 5
        if -2.35 < (a0 + math.pi) % math.tau - math.pi < -0.8 and q % 2:
            continue
        for i in range(L):
            r = 690 + 33 * i; a = a0 + 0.075 * i + 0.0035 * i * i; p = ring(a, r, z0 + 7 * i); d = W.unit(ring(a + 0.09, r + 33) - ring(a, r)); k = 1.35 - 0.06 * i
            if np.linalg.norm(p) < 1118:
                w.part = "water"; w.plate(p, Z, d, (42 * k, 28, 27 if i < 5 else 20), W.BLUE if i % 4 == 3 else WATER)
                if i > 4:                                                  # and then it's drops
                    w.part = "drop"; o = p + np.cross(d, Z) * (30 + 5 * i) * (1 if i % 2 else -1) + Z * 34 * math.sin(3 * i + q)
                    if np.linalg.norm(o) < 1118:
                        w.plate(o, W.unit(o), d, (26, 26, 30), WATER)


def build(w):
    dog(w)
    water(w)
    B.first(w, "eye", "muzzle", "ear", "head", "leg", "skin", "dog", "tail", "water", "drop")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 680, 1130).tolist(), "target": at(60, 620, 370).tolist(), "fov": 76},
    "water": {"pos": at(900, 300, 760).tolist(), "target": at(500, 300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Crab", "Time"), ("Tern", "Charge"), ("Minnow", "Space"))]
HIVES = []
