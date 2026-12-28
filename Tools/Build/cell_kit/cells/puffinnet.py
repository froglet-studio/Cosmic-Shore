"""A child with both arms up round the core, letting a puffin go off the edge of a cliff.

It had got as far as the bank.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "puffinnet"
SEED = 1627
NAME = "You Have to Throw It Quite Hard"
DESCRIPTION = "They come out at night, the young ones, they're off to sea, and they go by the moon. And there's a town. So they come down in the town. They're under the cars, they're in the harbour office, there was one in the swimming pool. And all the children are allowed to stay up. It's August, it's two weeks, they've all got a torch and a cardboard box. They go round and round till three in the morning. And they get weighed, there's a lady with a book, and they sleep in the box in the porch. And then in the morning you take it up on the cliff. You hold it with two hands, underneath, and it looks at you. It's got very cold feet. And you have to throw it. Quite hard, up, you can't be nice about it. And it drops, and you think, oh no. And then it goes. It goes straight out and it doesn't come back for three years. Her mum did it. Her gran did it. And she watched it for as long as it was a dot, and then she watched for a bit longer."
SUBJECT = "A living puffin chick, a puffling, released from a cliff by a child in Iceland."
PARTS = {"nucleus": "Winchman", "membrane": "Veins", "cytoplasm": ("Nurseryfloor", "streams"), "sky": "Rightthroughthemiddle"}
ORIGIN = {
    "maker": "a living puffin, and a whole town of children",
    "today": "a girl with a torch",
    "needs": "the cliffs at Heimaey, in August",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CLIFF, CHILD, PUFFIN = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def puffin(w):
    c = at(0, 690, 160); k = 330; f = W.unit(at(0, 0.10, 1)); u = Y; s = X
    for i, d in enumerate(W.fibonacci(330)):
        p = c + X * (d @ X) * 190 + Y * (d @ Y) * 165 + Z * (d @ Z) * 190; o = W.unit(X * (d @ X) / 190 + Y * (d @ Y) / 165 + Z * (d @ Z) / 190); w.part = "body"
        if 488 < np.linalg.norm(p) < 1115:
            w.plate(p, o, Y if abs(o @ Y) < 0.9 else X, (40, 22, 40), W.BLUE if d @ Z > 0.25 and d @ Y < 0.35 else PUFFIN)
    h = at(0, 850, 330); f = W.unit(at(0.45, -0.12, 0.88)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (122, 116, 122), 190, (32, 24, 32), lambda i, d: W.BLUE if abs(d[0]) > 0.35 and d[1] < 0.45 and d[2] > -0.5 else PUFFIN)
    for i in range(6):                                                     # they've only got a little one yet
        hgt = 118 - 17 * i; w.part = "bill"; w.plate(h + f * (134 + 25 * i) - u * (12 + 5 * i), f, u, (42 - 3 * i, 24, hgt), CHILD if i % 2 == 0 else PUFFIN)
    for m in (-1, 1):
        eye_(w, h + s * m * 112 + u * 34 + f * 52, W.unit(s * m + f * 0.45), u, 38, CHILD)
        for i in range(11):
            t = (i + 0.5) / 11; b = c + at(m * (190 + 560 * t), 60 + 190 * math.sin(math.pi * 0.8 * t) - 160 * t * t, 20 - 90 * t); L = 6 - int(3.2 * t)
            for j in range(L):
                p = b - Y * 58 * j + X * m * 8 * j; w.part = "wing"
                if 486 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Z + Y * 0.12), Y, (47, 26, 55), W.BLUE if j == L - 1 or i % 5 == 4 else PUFFIN)
        w.part = "foot"; rd(w, [at(m * 80, 520 - 8 * i, 200 + 40 * i) for i in range(2)], 40, 24, 38, CHILD)
        for q in (-1, 0, 1):
            rd(w, [at(m * 80 + q * 13 * i, 506 - 14 * i, 268 + 20 * i) for i in range(4)], 18, 16, 21, CHILD)


def child(w):
    b = at(0, -800, 420); w.part = "coat"
    for j in range(9):                                                     # from behind, with both arms up
        t = j / 8; r = 236 - 96 * t; n = max(12, int(math.tau * r / 50))
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a) * 0.7; p = b + Y * 32 * j + o * r
            if 496 < np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o), Y, (44, 24, 30), W.BLUE if j in (2, 3) or i % 9 == 0 else CHILD)
    h = b + at(0, 372, 20); w.part = "hat"; ball(w, h, (X, Y, Z), (124, 118, 116), 170, (36, 14, 36), lambda i, d: W.BLUE if int((d[1] + 1) * 6) % 3 == 0 else CHILD); w.part = "bobble"; ball(w, hold(h + at(0, 40, 146), 500, 1110), (X, Y, Z), (48, 48, 44), 34, (28, 22, 28), lambda i, d: PUFFIN)
    for m in (-1, 1):
        A = curve([at(130 * m, -560, 420), at(430 * m, -420, 420), at(600 * m, -100, 380), at(560 * m, 230, 330), at(400 * m, 430, 300)], 580, 860, 23); w.part = "sleeve"; w.rod(list(A), 104, 56, 23, lambda i, *_: W.BLUE if i % 7 == 6 or i > len(A) - 4 else CHILD, taper=lambda t: 1.2 - 0.45 * t); d = W.unit(A[-1] - A[-4]); g = W.unit(np.cross(d, Z)); w.part = "mitten"; ball(w, A[-1] + d * 56, (g, Z, d), (56, 46, 62), 46, (32, 16, 32), lambda i, d1: CLIFF); w.rod([A[-1] + d * (20 + 16 * i) + Z * (44 + 6 * i) for i in range(4)], 30, 26, 18, CLIFF)


def cliff(w):
    for i in range(-14, 15):
        for j in range(9):
            x = 72 * i; p = at(x, -760 - 26 * abs(math.sin(1.7 * i)) - 74 * j if j else -760, -230 + 20 * math.sin(2.1 * i)); 
            if j == 0:
                for k in range(8):
                    q = at(x, -780 + 8 * math.sin(i + k), 60 + 62 * k - 200); w.part = "turf"
                    if np.linalg.norm(q) < 1106:
                        w.plate(q, Y, X, (66, 32, 58), W.BLUE if (3 * i + 5 * k) % 7 == 0 else CLIFF)
    for q in range(26):                                                    # and it's the sea
        a = q / 26 * math.tau; r = 760 + 130 * (q % 2); p = at(r * math.cos(a) * 0.9, r * math.sin(a) * 0.5 - 330, -640); w.part = "wave"
        V = [p + at(46 * (i - 2), 14 * math.sin(1.5 * i), 0) for i in range(5)]; rd(w, V, 30, 24, 45, lambda i, *_: W.BLUE if i == 2 else CLIFF)


def build(w):
    puffin(w)
    child(w)
    cliff(w)
    B.first(w, "eye", "bill", "head", "foot", "body", "bobble", "hat", "mitten", "sleeve", "coat", "wing", "turf", "wave")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "puffin": {"pos": at(180, 820, 1200).tolist(), "target": at(0, 720, 220).tolist(), "fov": 84},
    "child": {"pos": at(-420, -300, 1140).tolist(), "target": at(0, -520, 400).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Minnow", "Time"), ("Butterfly", "Charge"), ("Tern", "Space"))]
HIVES = []
