"""A small green heron leaning over the core, which is a piece of bread that it's put on the water, and the fish coming to see.

It isn't going to eat the bread.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "breadheron"
SEED = 1411
NAME = "He Put It Back Twice"
DESCRIPTION = "Somebody threw a crust to the ducks and this one got it. It didn't eat it. It walked along to a quiet bit and it put it down on the water, and it stood there with its neck folded up like a deckchair. The bread began to drift off, so it fetched it back and put it down again, a bit to the left. A duck came over and it saw the duck off. Now there's a small fish nibbling, and another, and a bigger one's heard about it. It could have the small one. It's thinking. Nobody showed it how, or perhaps somebody did, there's one in Japan that uses a feather, and one in Florida that uses a fly. You'd expect somebody that clever to look clever. It looks like a wet hat."
SUBJECT = "A green heron (striated heron) bait fishing with bread."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Iusuallycutitup", "cytoplasm": ("Pond", "streams"), "sky": "Fortymorepages"}
ORIGIN = {
    "maker": "living herons, and living fish that like bread",
    "today": "a hunter that gives something away first",
    "needs": "a pond with somebody patient at the edge",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FISH, WATER, HERON = W.TEAMS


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


def heron(w):
    P = curve([at(-720, 330, -160), at(-560, 560, -110), at(-280, 730, -50), at(40, 790, 0), at(300, 740, 50)], 660, 930, 26); tube_(w, P, [(0, 46), (0.25, 116), (0.6, 162), (0.85, 146), (1, 104)], "heron", 36, 14, lambda t, f, i, q: FISH if abs(f) > 2.2 else W.BLUE if i % 5 == 4 else HERON)
    N = curve([P[-1], at(480, 790, 110), at(640, 760, 170), at(700, 640, 200), at(660, 530, 210)], 680, 1010, 24); tube_(w, N, [(0, 104), (0.4, 78), (1, 64)], "neck", 28, 15, lambda t, f, i, q: FISH if abs(f) < 0.35 and i % 2 else W.BLUE if i % 4 == 3 else HERON, X)
    c = at(640, 470, 240); f = W.unit(at(-0.56, -0.78, 0.28)); s = Z; s = W.unit(s - f * (s @ f)); u = np.cross(f, s); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (70, 78, 100), 66, (30, 17, 30), lambda i, d: W.BLUE if i % 9 == 0 else WATER if d[1] > 0.3 else HERON)
    for g in (-0.05, 0.05):
        w.part = "bill"; w.rod([hold(c + W.unit(f + u * g) * (102 + 23 * i), 474, 1130) for i in range(10)], 34, 24, 22, lambda i, *_: W.BLUE if i == 9 else FISH, taper=lambda t: 1.3 - 0.95 * t)
    for m in (-1, 1):
        e = c + s * m * 68 + f * 48 + u * 12; w.part = "eye"; w.plate(hold(e, 474, 1130), W.unit(s * m + f * 0.2), f, (44, 22, 44), FISH); w.plate(hold(e + s * m * 21, 474, 1130), s * m, f, (20, 17, 20), W.BLUE)
        for j in range(6):                                                 # wings, shut
            q0 = P[int((0.78 - 0.09 * j) * (len(P) - 1))] + Z * m * (138 - 12 * j) + Y * (20 - 6 * j); w.part = "wing"; w.rod([hold(q0 + W.unit(at(-0.92, -0.26, -0.05 * m)) * 25 * i, 474, 1112) for i in range(11)], 38, 15, 24, lambda i, *_, j=j: W.BLUE if (i + j) % 6 == 5 else WATER if j % 2 else HERON, normal=Z * m)
        for K in ([at(120 * 1.0 - 40, 640, 90 * m), at(-420, 520, 200 * m), at(-560, 250, 200 * m), at(-520, -40, 170 * m), at(-560, -260, 160 * m)],):
            L = curve(K, 500, 1000, 24); w.part = "leg"; w.rod(L, 38, 38, 23, lambda i, *_: W.BLUE if i % 6 == 5 else FISH, taper=lambda t: 1.5 - 0.7 * t)
            for a in (-0.6, 0, 0.6, math.pi):
                w.part = "toe"; w.rod([hold(L[-1] + at(math.cos(a) * (12 + 21 * i), -8 - 3 * i, math.sin(a) * (12 + 21 * i)), 480, 1100) for i in range(4)], 17, 17, 20, FISH)
    for j in range(4):                                                     # a crest, that goes up when it's pleased
        w.part = "crest"; w.rod([hold(c - f * (70 + 20 * i) + u * (50 + (8 + 6 * j) * i), 474, 1130) for i in range(6)], 20, 14, 21, lambda i, *_: W.BLUE if i == 5 else WATER)


def stone(w):
    c = at(-640, -420, 0)
    for i, d in enumerate(W.fibonacci(130)):
        d = at(*d); p = c + d * (170 + 18 * math.sin(2.1 * i)) * (1.0 if abs(d @ Y) < 0.5 else 0.88); w.part = "stone"; w.plate(hold(p, 480, 1112), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (52, 20, 48), W.BLUE if i % 9 == 0 else WATER)


def fish(w, c, f, k, bend):
    u = W.unit(np.cross(np.cross(f, Y), f)); s = np.cross(u, f); n = 8; w.part = "fish"
    for i in range(n):
        x = (i - 3.5) * 24 * k; r = [20, 32, 44, 50, 48, 38, 24, 12][n - 1 - i] * k; p = c + f * x + s * bend * math.sin(0.55 * i)
        for q in range(7):
            t = q / 7 * math.tau; o = u * math.cos(t) + s * math.sin(t) * 0.6; w.plate(hold(p + o * r, 480, 1115), W.unit(o), f, (r * 0.84, 13, 21 * k), W.BLUE if i == 4 and q % 2 else HERON if math.cos(t) > 0.6 else FISH)
    for m in (-1, 1):
        w.part = "fish tail"; w.rod([hold(c - f * (96 + 20 * i) * k + u * m * (8 + 13 * i) * k, 480, 1115) for i in range(4)], 24 * k, 12, 20 * k, FISH, normal=s); w.part = "fish eye"; w.plate(hold(c + f * 58 * k + s * m * 26 * k + u * 9, 480, 1118), s * m, f, (17, 16, 17), W.BLUE)


def pond(w):
    for q in range(11):                                                    # all of them have heard about it
        a = -2.75 + 0.285 * q * 0.97 + 0.02; r = 600 + 75 * (q % 3); c = at(r * math.cos(a), r * math.sin(a) - 20, 90 * math.sin(2.4 * q) + (120 if q % 2 else -60)); f = W.unit(-c + at(130 * math.sin(3 * q), 0, 60)); fish(w, hold(c, 560, 940), f, 0.85 + 0.35 * (q % 4 == 1) + 0.1 * (q % 3), 9 * math.sin(q))
    for k in range(8):                                                     # rings, where it put it down
        r = 480 + 74 * k; n = int(math.tau * r / 72); w.part = "water"
        for q in range(n):
            a = q / n * math.tau; p = at(r * math.cos(a), 40 - 0.00012 * r * r, r * math.sin(a))
            if np.linalg.norm(p) < 1112 and k % 2 == 0 and not (p @ Z > 300 and abs(p @ X) < 360) and not (p @ X < -430 and abs(p @ Z) < 260):
                w.plate(p, Y, at(-math.sin(a), 0, math.cos(a)), (24, 13, 60), W.BLUE if q % 4 == 0 else WATER)
    for i in range(150):
        a = i * W.GOLDEN; r = 40 + 640 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), -930 + 20 * math.sin(3 * a), r * math.sin(a)); w.part = "mud"
        if np.linalg.norm(p) < 1108:
            w.plate(p, W.unit(at(0.15 * math.sin(3 * i), 1, 0.15 * math.cos(2 * i))), X, (60, 20, 54), W.BLUE if i % 8 == 0 else WATER if i % 3 else FISH)


def build(w):
    heron(w)
    stone(w)
    pond(w)
    B.first(w, "eye", "bill", "head", "neck", "crest", "leg", "toe", "heron", "wing", "fish eye", "fish", "fish tail", "stone", "water", "mud")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 480, 1100).tolist(), "target": at(560, 400, 240).tolist(), "fov": 76},
    "fish": {"pos": at(60, -420, 1080).tolist(), "target": at(0, -560, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Crayfish", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
