"""A very big dog asleep on its back on a small sofa, with its legs in the air round the core and its head hanging off the end.

There's room for you on the arm.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogsofa"
SEED = 1497
NAME = "He Does Not Know How Big He Is"
DESCRIPTION = "He was allowed on it when he was a puppy. He fitted under one arm. Nobody's told him since, and he's eleven stone. It's a two-seater. He gets up on it one half at a time, and he goes round, he goes round again, and then he lets go of everything and it all comes down at once and the end lifts off the floor. And then he turns over. He's got one leg against the wall and one over the back and his head's hanging down off the end with his ears on the carpet and all his lips have gone the wrong way, so that you can see his teeth, as if somebody'd told him something. He's running. He's after something, his feet are going. You could ask him to move. People do ask him, and he opens one eye, and he sighs, it goes on for about a minute. So there's three of you sat on the floor."
SUBJECT = "A Great Dane asleep on its back on a small sofa."
PARTS = {"nucleus": "Itfoldsout", "membrane": "Slices", "cytoplasm": ("Bedtime", "even"), "sky": "Notgettingup"}
ORIGIN = {
    "maker": "living dogs, and people who'll sit on the floor",
    "today": "somebody enormous who thinks he's small",
    "needs": "the only good seat in the house",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CUSHION, SOFA, DOG = W.TEAMS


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


def dog(w):
    P = curve([at(640, -330, 0), at(480, -530, 0), at(160, -660, 0), at(-220, -660, 0), at(-520, -500, 0), at(-720, -320, 10)], 650, 820, 22); tube_(w, P, [(0, 132), (0.2, 176), (0.5, 160), (0.8, 198), (1, 116)], "dog", 34, 11, lambda t, f, i, q: W.BLUE if i % 7 == 6 else CUSHION if math.cos(f) > 0.70 else DOG, Y)
    N = curve([at(-720, -320, 10), at(-880, -330, 40), at(-930, -430, 90)], 760, 1040, 19); tube_(w, N, [(0, 112), (1, 96)], "neck", 28, 14, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DOG, Z)
    c = at(-850, -520, 190); f = W.unit(at(0.22, -0.72, 0.62)); s = W.unit(np.cross(at(0.6, 0, 0.8), f)); u = np.cross(f, s); u, s = (-u, -s) if u @ Z > 0 else (u, s); c = c * 0.94; w.part = "head"; ball(w, c, (s, u, f), (104, 98, 110), 200, (28, 15, 28), lambda i, d: DOG)
    tube_(w, [hold(c + f * (76 + 19 * i), 484, 1110) for i in range(7)], [(0, 78), (0.6, 74), (1, 60)], "muzzle", 24, 13, lambda t, f1, i, q: W.BLUE if i == 5 else CUSHION if math.cos(f1) > 0.5 else DOG, -u); w.part = "nose"; w.plate(hold(c + f * 214, 484, 1130), f, u, (48, 24, 34), W.BLUE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.8 + u * 0.1 + f * 0.5) * 106; w.part = "eye"; w.rod([hold(e + f * 14 * i, 484, 1140) for i in (-1, 0, 1)], 22, 26, 14, W.BLUE, normal=W.unit(e - c))
        for i in range(8):
            for j in (-1, 0, 1):
                v = c + s * m * (96 + 5 * i) - f * (20 + 26 * j) - Y * (10 + 23 * i); w.part = "ear"
                if np.linalg.norm(v) < 1135:
                    w.plate(v, W.unit(s * m), Y, (24, 18, 21), W.BLUE if i == 6 else DOG)
    for K, z in (([(-480, -420), (-560, -120), (-600, 160), (-470, 330), (-380, 420)], 130), ([(-420, -420), (-640, -140), (-800, 120), (-800, 380), (-690, 520)], -130), ([(520, -380), (620, -80), (560, 210), (640, 430), (560, 560)], 130), ([(560, -340), (800, -140), (860, 160), (960, 330), (880, 480)], -130)):
        L = curve([at(a, b, z * (1 + 0.15 * i)) for i, (a, b) in enumerate(K)], 500, 1070, 21); tube_(w, L, [(0, 112), (0.4, 72), (0.75, 50), (1, 54)], "leg", 27, 13, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else CUSHION if t > 0.84 else DOG, Z)   # running
        g = W.unit(L[-1] - L[-3]); w.part = "paw"; ball(w, hold(L[-1] + g * 40, 500, 1110), (X, Y, Z), (66, 58, 58), 50, (28, 24, 28), lambda i, d: CUSHION)
    T = curve([at(700, -360, 40), at(860, -440, 130), at(880, -620, 230), at(760, -740, 300)], 700, 1090, 20); w.part = "tail"; w.rod(list(T), 54, 54, 20, lambda i, *_: W.BLUE if i % 5 == 4 else DOG, taper=lambda t: 1.3 - 0.7 * t)


def sofa(w):
    for i in range(-10, 11):                                               # it's a two-seater
        for j in range(-5, 6):
            p = at(62 * i, -880 - 0.0 * i, 68 * j); w.part = "seat"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (57, 12, 62), W.BLUE if i in (0, -10, 10) else SOFA)
        for j in range(12):
            y = -850 + 62 * j; p = at(62 * i, y, -420 - 7 * j); r = math.hypot(62 * i, y); w.part = "back"
            if 500 < np.linalg.norm(p) < 1096 and y < 0 - 0.0004 * (62 * i) ** 2 * 0.6:
                w.plate(p, Z, X, (57, 13, 57), W.BLUE if (i % 5 == 0 and j % 3 == 1) else SOFA)
    for m in (-1, 1):
        for a in range(18):                                                # arm, rolled
            b = a / 18 * math.tau
            for k in range(-4, 5):
                v = at(m * 690 + 70 * math.cos(b), -690 + 70 * math.sin(b), 66 * k); w.part = "sofaarm"
                if np.linalg.norm(v) < 1110:
                    w.plate(v, W.unit(at(math.cos(b), math.sin(b), 0)), Z, (22, 9, 60), W.BLUE if a % 6 == 0 else SOFA)
    for i in range(-10, 11):
        for j in range(-3, 9):
            p = at(84 * i + 42 * (j % 2), -1010, 80 * j); w.part = "carpet"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, X, (78, 7, 74), W.BLUE if (i + j) % 5 == 0 else SOFA)


def you(w):
    for q, x in enumerate((80, 260, 420)):                                # sat on the floor
        b = at(x, -900, 480 - 70 * q); k = (1.0, 0.86, 0.62)[q]; w.part = "you"; w.rod([v for v in [b + Y * 22 * k * i for i in range(7)] if np.linalg.norm(v) < 1110], 66 * k, 48 * k, 22 * k, lambda i, *_: W.BLUE if i == 3 else CUSHION); ball(w, b + Y * 186 * k, (X, Y, Z), (38 * k, 42 * k, 38 * k), 32, (22, 15, 22), lambda i, d: DOG)


def build(w):
    dog(w)
    sofa(w)
    you(w)
    B.first(w, "eye", "nose", "ear", "muzzle", "head", "paw", "neck", "dog", "leg", "tail", "you", "sofaarm", "seat", "back", "carpet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-780, -340, 1040).tolist(), "target": at(-790, -500, 200).tolist(), "fov": 70},
    "feet": {"pos": at(0, 460, 1160).tolist(), "target": at(0, 120, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Hare", "Charge"), ("Butterfly", "Space"))]
HIVES = []
