"""A Shetland pony standing over the core in a jumper that somebody's knitted for it.

It's got a pattern on and four sleeves.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ponyjumper"
SEED = 1477
NAME = "There Was Some Wool Left Over"
DESCRIPTION = "It doesn't need one. It lives on a rock in the North Sea and it's got two coats on already, one for the wind and one under that. It's about as high as a table. But somebody was asked, for the visitors, and she did two, she used the wool from the sheep in the same field and it's got the right pattern on, the one that her mother did. It took four sleeves. He stood there. He let her pull it over his head, his forelock came up through the top like somebody getting out of bed, and he's looking at the camera out from under it with an expression. They pulled coal, these did, they never saw the daylight. This one's been on a tea towel. When she'd gone in he ate a cuff."
SUBJECT = "A Shetland pony wearing a knitted Fair Isle jumper."
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Lidwasloose", "cytoplasm": ("Pockets", "even"), "sky": "Nowherefast"}
ORIGIN = {
    "maker": "living ponies, and somebody who can knit",
    "today": "an animal in something that it was given",
    "needs": "a jumper as big as a harbour",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOOL, ROCK, PONY = W.TEAMS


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


def knit(i, q):
    """The one that her mother did."""
    r = i % 12
    if r in (0, 6):
        return W.BLUE
    if r in (2, 4):
        return PONY if q % 4 in (0, 1) else WOOL
    if r == 3:
        return PONY if q % 4 == 0 else WOOL
    if r in (8, 10):
        return ROCK if q % 6 == 0 else WOOL
    if r == 9:
        return ROCK if q % 6 in (5, 0, 1) else WOOL
    return WOOL


def pony(w):
    P = curve([at(-660, 260, 0), at(-560, 470, 0), at(-240, 640, 0), at(140, 660, 0), at(450, 560, 10), at(600, 480, 30)], 660, 760, 19); tube_(w, P, [(0, 150), (0.25, 214), (0.6, 212), (1, 156)], "jumper", 28, 16, lambda t, f, i, q: PONY if t < 0.13 else knit(i, q), Z)
    N = curve([at(590, 480, 40), at(720, 560, 80), at(810, 560, 130)], 700, 990, 18); tube_(w, N, [(0, 156), (1, 112)], "collar", 27, 18, lambda t, f, i, q: W.BLUE if i % 3 == 2 else WOOL, Z)
    c = at(850, 440, 210); f = W.unit(at(0.10, -0.80, 0.58)); s = W.unit(np.cross(at(-0.5, 0.6, 0.6), f)); u = np.cross(f, s); H = [c + f * 27 * i for i in range(-3, 9)]; w.part = "head"; ball(w, c, (s, u, f), (124, 122, 130), 220, (29, 16, 29), lambda i, d: W.BLUE if i % 13 == 0 else PONY)
    w.part = "muzzle"; w.rod([hold(c + f * (120 + 22 * i), 480, 1150) for i in range(7)], 142, 112, 22, lambda i, *_: W.BLUE if i == 6 else PONY, normal=u, taper=lambda t: 1.05 - 0.22 * t)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(c + f * 240 + s * m * 34 + u * 66, 480, 1152), u, f, (24, 18, 30), W.BLUE); e = c + W.unit(s * m * 0.72 + u * 0.60 + f * 0.30) * 138; w.part = "eye"; w.plate(hold(e, 480, 1150), W.unit(e - c), f, (40, 24, 40), ROCK); w.plate(hold(e + W.unit(e - c) * 19, 480, 1150), W.unit(e - c), f, (18, 17, 18), W.BLUE)
        w.part = "ear"; g = W.unit(-f * 0.95 + s * m * 0.45 + u * 0.2); w.rod([hold(c + g * (112 + 22 * i), 480, 1145) for i in range(4)], 54, 20, 22, lambda i, *_: W.BLUE if i == 3 else PONY, normal=u, taper=lambda t: 1.15 - 0.6 * t)
    for q in range(13):                                                    # just got out of bed
        d = W.unit(-f * 0.55 + u * 0.75 + s * 0.13 * (q - 6)); V = [hold(c + d * 122 + (d * 25 * i + f * 2.6 * i * i), 480, 1148) for i in range(9)]; w.part = "fringe"; w.rod(V, 26, 15, 24, lambda i, *_: W.BLUE if i == 7 else ROCK, normal=u)
    for x, z in ((520, 130), (440, -120), (-560, 130), (-470, -120)):
        L = curve([at(x, 440 if x > 0 else 330, z), at(x * 1.06, 150, z * 1.1), at(x * 1.04, -130, z * 1.15), at(x * 1.08, -400, z * 1.2)], 500, 900, 18); tube_(w, L, [(0, 104), (0.3, 84), (0.62, 76), (0.66, 58), (0.85, 62), (1, 78)], "sleeve", 26, 15, lambda t, f1, i, q: W.BLUE if 0.58 < t < 0.64 else knit(i, q) if t < 0.62 else ROCK if t > 0.90 else PONY, Z)
        w.part = "tuft"
        for q in range(9):
            a = q / 9 * math.tau; w.rod([hold(L[-6] + at(math.cos(a) * (66 + 5 * i), -20 * i, math.sin(a) * (66 + 5 * i)), 480, 1110) for i in range(4)], 24, 13, 20, PONY)
    for j in range(-3, 4):
        w.part = "tail"; w.rod([v for v in [at(-770 - 7 * i + 0.4 * i * i, 330 - 27 * i, j * (14 + 1.6 * i)) for i in range(22)] if 500 < np.linalg.norm(v) < 1120], 27, 22, 27, lambda i, *_: W.BLUE if i % 7 == 6 else ROCK)


def rock(w):
    for i in range(-14, 15):
        for j in range(-12, 13):
            x, z = 76 * i + 38 * (j % 2), 78 * j; p = at(x, -520 - 46 * int(math.hypot(x, z) / 210) + 14 * math.sin(3 * i + 5 * j), z); w.part = "rock"
            if 490 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(Y + X * 0.12 * math.sin(2 * i + j) + Z * 0.12 * math.cos(i - 2 * j)), X, (69, 14, 71), W.BLUE if (i + 2 * j) % 9 == 0 else ROCK)
    for q in range(3):                                                     # and what's left
        c = at((-760, -640, -700)[q], (-520, -540, -430)[q], (330, 440, 390)[q]); w.part = "ball"
        for i in range(70):
            t = i * 0.55; d = at(math.cos(t) * math.cos(0.13 * i), math.sin(t), math.cos(t) * math.sin(0.13 * i)); w.plate(c + d * 62, d, W.unit(np.cross(d, at(0.3, 0.4, 0.8))), (17, 15, 36), W.BLUE if i % 9 == 0 else WOOL)


def build(w):
    pony(w)
    rock(w)
    B.first(w, "eye", "nostril", "fringe", "ear", "muzzle", "head", "ball", "tuft", "collar", "sleeve", "jumper", "tail", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, 300, 1000).tolist(), "target": at(840, 380, 220).tolist(), "fov": 74},
    "knit": {"pos": at(-120, 820, 1000).tolist(), "target": at(-100, 600, 60).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Tern", "Time"), ("Gull", "Charge"), ("Hare", "Space"))]
HIVES = []
