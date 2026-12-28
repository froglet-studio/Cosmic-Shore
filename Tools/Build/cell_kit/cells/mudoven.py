"""An ovenbird's house, made of mud, on a post, with the front half taken off so that you can see the core in the bedroom.

There are two older ones underneath.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mudoven"
SEED = 1443
NAME = "They Had It Finished by the Weekend"
DESCRIPTION = "It takes two thousand bits of mud. They each bring one and pat it on, and there's some straw in it and a certain amount of cow. It's got a front door and then a wall straight in front of you, and you have to go round the wall to get to the bedroom, so a cat can get its arm in as far as the elbow and all it finds is hall. It sets like a brick. They use it the once. Next year they'll build another, they like building, and often as not it goes on top of this one. There are swallows who've been waiting for this one since they started. They mate for life, and they sing together, and he keeps time for her by beating his wings. The farmer had wanted to use that post."
SUBJECT = "A rufous hornero (ovenbird) mud oven nest."
PARTS = {"nucleus": "Itisanutroast", "membrane": "Masonry", "cytoplasm": ("Hatchery", "even"), "sky": "Notinthemood"}
ORIGIN = {
    "maker": "living ovenbirds, and somebody to move in afterwards",
    "today": "a house with a wall in the way on purpose",
    "needs": "a post with three houses on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, POST, OVEN = W.TEAMS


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


def oven(w):
    for k in range(29):                                                    # courses of mud, with the front open
        v = -0.86 + 1.86 * k / 26; r = 700 * math.sqrt(max(0.0, 1 - v * v * 0.80)) ; y = 40 + 640 * v; n = max(8, round(math.tau * r / 62))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(r * math.cos(a) * 1.08, y, r * math.sin(a) * 0.92); d = W.unit(at(math.cos(a), v * 0.9, math.sin(a)))
            if (p @ Z > 170 and (p @ X / 560) ** 2 + ((y + 20) / 610) ** 2 < 1) or not 474 < np.linalg.norm(p) < 1120:
                continue
            lip = p @ Z > 170 and (p @ X / 640) ** 2 + ((y + 20) / 690) ** 2 < 1; w.part = "lip" if lip else "oven"; w.plate(p + d * 7 * math.sin(3 * i + k), d, Y, (54, 34 if lip else 18, 42), W.BLUE if (3 * i + k) % 11 == 0 else BIRD if lip else OVEN)
    for i in range(30):                                                    # the wall that's in the way
        a = -0.15 + 2.1 * i / 29
        for j in range(13):
            y = -390 + 60 * j; p = at((520 + 4 * i) * math.cos(a) * 1.0, y, (520 + 4 * i) * math.sin(a)); w.part = "hall"
            if 474 < np.linalg.norm(p) and i < 13 - max(0, j - 8) * 2:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (34, 18, 52), W.BLUE if (i + 2 * j) % 9 == 0 else OVEN)


def bird(w, c, f, k, q, sing):
    f = W.unit(f); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "bird"
    for i, d in enumerate(W.fibonacci(96)):
        w.plate(hold(c + (s * d[0] * 60 + u * d[1] * 66 + f * d[2] * 98) * k, 474, 1140), W.unit(s * d[0] / 60 + u * d[1] / 66 + f * d[2] / 98), f if abs(d[2]) < 0.9 else u, (28 * k, 15, 28 * k), W.BLUE if i % 9 == 0 else BIRD)
    h = c + (f * 92 + u * 70) * k; w.part = "bird head"; ball(w, h, (s, u, f), (44 * k, 44 * k, 50 * k), 44, (24 * k, 14, 24 * k), lambda i, d: W.BLUE if d[1] > 0.3 and i % 4 == 0 else BIRD)
    w.part = "beak"
    for m in ((-1, 1) if sing else (0,)):
        w.rod([hold(h + (f * (56 + 15 * i) + u * m * (7 + 6 * i)) * k, 474, 1145) for i in range(4)], 19 * k, 15, 15 * k, OVEN)
    if not sing:
        w.part = "mud"; w.rod([hold(h + f * (118 + 15 * i) * k, 474, 1145) for i in range(2)], 44, 44, 20, OVEN)
    for m in (-1, 1):
        w.part = "bird eye"; w.plate(hold(h + (s * m * 47 + f * 18 + u * 10) * k, 474, 1145), s * m, u, (16 * k, 18, 16 * k), POST); w.part = "bird leg"; w.rod([hold(c + (s * m * 24 - u * (70 + 18 * i)) * k, 474, 1140) for i in range(5)], 12, 12, 18 * k, OVEN)
        w.part = "bird wing"; w.rod([hold(c + (s * m * 70 + f * (50 - 24 * i) + u * (8 + (15 * i if sing else 0))) * k, 474, 1140) for i in range(8)], 62 * k, 14, 24 * k, lambda i, *_: W.BLUE if i % 3 == 2 else BIRD, normal=s * m)
    for j in (-1, 0, 1):
        w.part = "bird tail"; w.rod([hold(c + (-f * (104 + 21 * i) + u * (6 + 8 * i) + s * j * (15 + 3 * i)) * k, 474, 1140) for i in range(6)], 20 * k, 12, 21 * k, BIRD, normal=u)


def post(w):
    for k in range(9):                                                     # last year's, and the one before
        for y0, R1 in ((-690, 430),):
            v = -0.9 + 1.7 * k / 8; r = R1 * math.sqrt(max(0.05, 1 - v * v * 0.8)); n = max(8, round(math.tau * r / 60))
            for i in range(n):
                a = (i + 0.5 * (k % 2)) / n * math.tau; p = at(r * math.cos(a), y0 + 190 * v, r * math.sin(a)); w.part = "old house"
                if 500 < np.linalg.norm(p) < 1110 and not (abs(p @ X) < 130 and p @ Z > 0 and abs(v) < 0.5):
                    w.plate(p, W.unit(at(math.cos(a), v, math.sin(a))), Y, (52, 16, 40), W.BLUE if (i + k) % 10 == 0 else POST)
    for i in range(26):
        a = i / 26 * math.tau
        for j in range(4):
            p = at(170 * math.cos(a), -900 - 48 * j, 170 * math.sin(a)); w.part = "post"
            if np.linalg.norm(p) < 1110:
                w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (36, 22, 44), W.BLUE if i % 6 == 0 else POST)
    for i in range(210):
        a = i * W.GOLDEN; r = 330 + 640 * math.sqrt((i + 0.5) / 210); p = at(r * math.cos(a), -640 - 0.0004 * r * r, r * math.sin(a)); w.part = "grass"; d = W.unit(at(0.25 * math.sin(3 * i), 1, 0.25 * math.cos(2 * i))); V = [v for v in [p + d * 24 * j for j in range(4 + i % 5)] if 480 < np.linalg.norm(v) < 1108]
        if len(V) > 2:
            w.rod(V, 15, 12, 24, lambda j, *_: W.BLUE if j > 5 else POST, taper=lambda t: 1.3 - 0.7 * t)


def build(w):
    bird(w, at(-90, 880, 150), at(0.75, 0.1, 0.65), 1.30, 0, True)
    bird(w, at(760, 330, 420), at(-0.85, -0.05, 0.25), 1.30, 1, False)
    oven(w)
    post(w)
    B.first(w, "bird eye", "beak", "mud", "bird head", "bird", "bird wing", "bird tail", "bird leg", "lip", "hall", "oven", "old house", "post", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(760, 560, 1000).tolist(), "target": at(700, 360, 400).tolist(), "fov": 72},
    "top": {"pos": at(60, 980, 820).tolist(), "target": at(-60, 880, 150).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Beetle", "Time"), ("Hobby", "Charge"), ("Mouse", "Space"))]
HIVES = []
