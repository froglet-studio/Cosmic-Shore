"""A dog on a surfboard, coming along inside a wave, with the core in the barrel.

Nobody taught it to lean. It leans.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogsurf"
SEED = 1500
NAME = "All Four Feet, and Then You Lean"
DESCRIPTION = "She put him on it for a joke. It was flat calm, he was a rescue dog, he was frightened of the bin, and he stood there on the board on the sand looking at her. So she gave it a push. He didn't get off. He got all four feet in a square, and he looked where he was going, and when it tipped he leant, and he went all the way in, forty yards, and he stepped off at the end on to the beach as if it was a bus. Then he looked at the sea, and he looked at her. So they've been every day since. This one's got a roof on it. It's gone green and quiet and there's a round hole at the end with the sky in it, and he's crouched down a bit, and his ears are straight out behind. He's got a sponsor. It's biscuits."
SUBJECT = "A dog riding a surfboard on a breaking wave."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Waterpark", "cytoplasm": ("Coastguard", "even"), "sky": "Weleftonmonday"}
ORIGIN = {
    "maker": "living dogs, and a wave that'll have them",
    "today": "somebody who was frightened of the bin",
    "needs": "the inside of a wave, and a way out of it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOARD, WAVE, DOG = W.TEAMS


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


def wave(w):
    for k in range(-9, 7):                                                 # it's got a roof on it
        z = 84 * k - 60
        for i in range(62):
            t = i / 61; a = math.radians(-118 - 288 * t); r = 760 + 26 * math.sin(0.5 * k + 5 * t) + 210 * max(0, 0.10 - t) * 6 * 0.6 - 90 * max(0, t - 0.86) * 5; p = ring(a, r, z + 60 * math.sin(math.pi * t)); w.part = "wave"
            if 500 < np.linalg.norm(p) < 1090 and t < 0.99 - 0.012 * (k + 9) * 0.5:
                w.plate(p, ring(a, 1), Z, (66, 4, 72), W.BLUE if (i + 2 * k) % 9 == 0 or k == 6 else WAVE)
    for q in range(120):                                                   # and the bit that's coming down
        a = q * W.GOLDEN; k = (q * 0.7549) % 1; t = math.radians(-118 - 288 + 34 * ((q * 0.5698) % 1) - 20); r = 700 - 110 * ((q * 0.5698) % 1); p = ring(t, r, -780 + 1200 * k) + at(26 * math.cos(a), 40 * math.sin(a), 20 * math.sin(2 * a)); w.part = "foam"
        if 520 < np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(at(math.sin(q), math.cos(2 * q), math.sin(3 * q))), W.unit(at(math.cos(q), 0.2, math.sin(q))), (40, 12, 40), W.BLUE if q % 3 else WAVE)


def dog(w):
    c = at(130, -500, 330); f = W.unit(at(0.93, 0.06, 0.34)); u = W.unit(at(0.10, 1, 0.12)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    for i in range(-11, 12):                                               # on the board
        wd = 122 * math.sqrt(max(0.05, 1 - (i / 11.8) ** 2))
        for j in range(-2, 3):
            v = c - u * (196 - 0.7 * max(0, i - 4) ** 2 * 1.4) + f * 32 * i + s * wd * j / 2.6; w.part = "board"
            if 500 < np.linalg.norm(v) < 1130:
                w.plate(v, u, f, (wd / 2.6 * 0.92, 32, 29), W.BLUE if j == 0 or i in (-8, 8) else BOARD)
    P = [c + f * 22 * i + u * (6 + 3 * abs(i)) * 0.6 for i in range(-6, 7)]; tube_(w, P, [(0, 62), (0.5, 72), (1, 76)], "dog", 24, 24, lambda t, a, i, q: W.BLUE if i % 5 == 4 else DOG, u)
    for x in (-105, 118):
        for m in (-1, 1):                                                  # four feet in a square
            w.part = "leg"; w.rod([c + f * (x + (9 if x > 0 else -9) * i) + s * m * (50 + 7 * i) - u * (50 + 24 * i) for i in range(6)], 42, 38, 25, lambda i, *_: W.BLUE if i == 4 else DOG)
    h = c + f * 218 + u * 92; w.part = "head"; ball(w, h, (s, u, f), (68, 66, 76), 110, (25, 28, 25), lambda i, d: DOG); w.part = "snout"; w.rod([h + f * (70 + 18 * i) - u * 14 for i in range(5)], 60, 52, 18, lambda i, *_: W.BLUE if i == 4 else DOG)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + W.unit(s * m * 0.7 + u * 0.5 + f * 0.6) * 78, W.unit(s * m + u * 0.5 + f * 0.5), u, (24, 20, 26), W.BLUE); w.part = "ear"; w.rod([h + s * m * (62 + 4 * i) + u * (34 + 4 * i) - f * (10 + 21 * i) for i in range(6)], 42, 18, 21, lambda i, *_: W.BLUE if i == 4 else BOARD, normal=s)
    w.part = "tail"; w.rod([c - f * (150 + 18 * i) + u * (20 + 14 * i) for i in range(8)], 28, 28, 20, lambda i, *_: W.BLUE if i == 6 else DOG, taper=lambda t: 1.2 - 0.6 * t)
    for q in range(26):                                                    # behind him
        t = q / 26; w.part = "wake"; p = c - u * 190 - f * (400 + 300 * t) + s * (60 + 190 * t) * (-1) ** q + u * 60 * math.sin(math.pi * t)
        if 500 < np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(u + s * 0.4 * (-1) ** q), f, (34, 22, 44), BOARD if q % 3 else W.BLUE)


def build(w):
    dog(w)
    wave(w)
    B.first(w, "eye", "ear", "snout", "head", "dog", "leg", "tail", "board", "wake", "foam", "wave")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "dog": {"pos": at(360, -420, 1100).tolist(), "target": at(180, -520, 320).tolist(), "fov": 62},
    "out": {"pos": at(-160, -160, -1120).tolist(), "target": at(0, 0, 0).tolist(), "fov": 108},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Sargassum", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Minnow", "Time"), ("Gull", "Charge"), ("Seahorse", "Space"))]
HIVES = []
