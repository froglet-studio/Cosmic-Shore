"""A partridge in a pear tree, with the core in the fork of it and pears all round.

It can't stand it up there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "partridgepear"
SEED = 1519
NAME = "It Has Never Been Up a Tree in Its Life"
DESCRIPTION = "Somebody's true love has sent a partridge, and it's come in the tree. It's a grey partridge. It lives on the ground. All its family have always lived on the ground, they're round, they've got little legs, they run about in the turnips, there isn't one of them who's ever been up anything. And it's standing on the top branch with its feet together. It won't look down. There's a pear next to it and it's keeping its eye on the pear. It'd like to be told that this is a mistake and it's for next door. And there's a van outside, and a man's getting two doves out, and there's some hens. He's got a list. He says there's more tomorrow, he says there's going to be a lot more, he's never seen a thing like it, he hopes they've got a pond. You wouldn't know it was in that song at all, to look at it. It's got its eyes shut."
SUBJECT = "A partridge in a pear tree, from the song."
PARTS = {"nucleus": "Kusudama", "membrane": "Roots", "cytoplasm": ("Snowflake", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living partridge, and a pear tree with pears on",
    "today": "somebody's true love",
    "needs": "a front room, on the first day of twelve",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PEAR, TREE, PARTRIDGE = W.TEAMS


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


def tree(w):
    T = curve([at(0, -1040, 0), at(20, -800, 0), at(0, -560, 0)], 555, 1070, 23); tube_(w, T, [(0, 150), (0.4, 104), (1, 116)], "trunk", 34, 5, lambda t, f, i, q: W.BLUE if i % 6 == 5 else TREE, Z); pears = []
    for q in range(7):                                                     # and the core's in the fork of it
        b = q / 7 * math.tau + 0.22; o = at(math.cos(b), 0, math.sin(b)); R = 600 + 30 * math.sin(2 * q); K = [o * 90 - Y * 560, o * R * 0.75 - Y * 440, o * R * 1.05 - Y * 40, o * R * 0.86 + Y * 400, o * 300 + Y * (690 + 20 * math.sin(3 * q))]; P = curve(K, 560, 930, 23); tube_(w, P, [(0, 62), (0.5, 42), (1, 24)], "bough", 27, 3, lambda t, f, i, q_: W.BLUE if i % 7 == 6 else TREE, o)
        for i in range(7, len(P) - 1, 5):
            for m in (-1, 1):
                g = W.unit(np.cross(P[i] - P[i - 1], W.unit(P[i]))); e = P[i] + g * m * 40; V = [e + (g * m + W.unit(P[i]) * 0.55) * 24 * j for j in range(5)]; w.part = "twig"; w.rod([v for v in V if 500 < np.linalg.norm(v) < 1090], 15, 11, 26, TREE)
                if (i + q + (m > 0)) % 3 == 0:
                    pears.append(V[-1])
                for j in range(4):
                    d = W.unit(g * m * math.cos(1.5 * j) + Y * math.sin(1.5 * j) + W.unit(P[i]) * 0.5); v = V[-1] + d * 62; w.part = "leaf"
                    if 510 < np.linalg.norm(v) < 1100:
                        w.plate(v, W.unit(np.cross(d, g) + W.unit(P[i]) * 0.5), d, (42, 4, 70), W.BLUE if j == 0 else TREE)
    for n, p in enumerate(pears):
        c = p - Y * 82; w.part = "pear"
        if 590 < np.linalg.norm(c) < 1040:
            for y, r in ((-46, 34), (-20, 58), (12, 60), (42, 42), (68, 25)):
                k = max(6, int(math.tau * r / 27))
                for i in range(k):
                    a = i / k * math.tau; d = at(math.cos(a), 0, math.sin(a)); w.plate(c + d * r + Y * y, W.unit(d + Y * (0.35 * math.copysign(1, y))), Y, (math.tau * r / k * 0.85, 7, 25), W.BLUE if i == n % k and y == 12 else PEAR)
            w.rod([c + Y * (92 + 14 * i) for i in range(2)], 14, 14, 14, W.BLUE)


def partridge(w):
    c = at(0, 850, 120); f = W.unit(at(0.72, 0.05, 0.69)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); k = 158; w.part = "partridge"   # they're round
    ball(w, c, (s, u, f), (k * 0.92, k * 0.90, k * 1.08), 330, (k * 0.19, 34, k * 0.20), lambda i, d: W.BLUE if i % 11 == 0 else PEAR if (d[2] > 0.55 and -0.55 < d[1] < -0.05) else PARTRIDGE)
    h = c + f * k * 0.86 + u * k * 0.98; w.part = "head"; ball(w, h, (s, u, f), (k * 0.44, k * 0.42, k * 0.46), 80, (k * 0.17, 16, k * 0.17), lambda i, d: PEAR if d[2] > 0.25 else PARTRIDGE); w.part = "bill"; w.rod([h + f * k * (0.50 + 0.10 * i) - u * k * 0.05 * i for i in range(3)], k * 0.2, k * 0.18, k * 0.10, PARTRIDGE, taper=lambda t: 1.25 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.8 + f * 0.5 + u * 0.2); w.part = "eye"; e = h + o * k * 0.48; g = W.unit(np.cross(u, o)); w.rod([e + g * 14 * i - u * 5 * (1 - i * i) for i in (-1, 0, 1)], 20, 18, 14, W.BLUE, normal=o)   # it's got its eyes shut
        for i in range(6):
            for j in range(4):
                v = c + s * m * k * (0.97 - 0.05 * abs(j - 1.5)) + f * k * (0.5 - 0.25 * i) + u * k * (0.42 - 0.22 * j - 0.03 * i); w.part = "wing"; w.plate(v, W.unit(s * m + u * 0.15), f, (k * 0.19, 26, k * 0.22), W.BLUE if i % 3 == 2 else PARTRIDGE)
        w.part = "leg"; w.rod([c + s * m * 34 - u * (k * 0.92 + 15 * i) for i in range(4)], 28, 26, 15, PEAR)
    for j in range(-2, 3):
        w.part = "tail"; w.rod([c - f * k * (1.04 + 0.12 * i) + s * 24 * j - u * k * 0.06 * i for i in range(4)], 23, 15, 19, lambda i, *_: W.BLUE if i == 3 else PARTRIDGE)


def parlour(w):
    for i in range(360):
        a = i * W.GOLDEN; r = 48 * math.sqrt(i + 4); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -905, z); w.part = "rug"
        if np.linalg.norm(p) < 1098:
            w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (70, 3, 58), W.BLUE if int(r / 70) % 3 == 2 else TREE)
    for x, z, k in ((-430, 420, 78), (420, 380, 64), (-150, 540, 54), (300, -480, 80), (-460, -340, 70)):   # and there's some more tomorrow
        for d, e, g in ((X, Y, Z), (-X, Y, Z), (Y, X, Z), (Z, Y, X), (-Z, Y, X)):
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    p = at(x, -880 + k, z) + d * k + (e * i + g * j) * k * 0.66; w.part = "box"
                    if np.linalg.norm(p) < 1096:
                        w.plate(p, d, e, (k * 0.60, 18, k * 0.60), W.BLUE if i == 0 or j == 0 else PEAR if k > 66 else PARTRIDGE)


def build(w):
    partridge(w)
    tree(w)
    parlour(w)
    B.first(w, "eye", "bill", "head", "leg", "wing", "partridge", "tail", "pear", "trunk", "bough", "twig", "leaf", "box", "rug")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 880, 900).tolist(), "target": at(60, 860, 120).tolist(), "fov": 76},
    "pears": {"pos": at(760, 60, 960).tolist(), "target": at(480, -60, 320).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
