"""A water chevrotain walking along the bottom of a river, holding its breath, with the core between its feet.

There's an eagle upstairs.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "mousedeer"
SEED = 1388
NAME = "It Is Only Until the Eagle Goes"
DESCRIPTION = "It's a deer the size of a rabbit, near enough, and it has got teeth like a very small vampire. It isn't a deer really, or a mouse, or a pig, though it's been called all three to its face. An eagle came over. It walked straight into the river and it kept on walking, and now it's strolling along the bottom, treading on the stones, letting out one bubble at a time. It can do that for four minutes. Upstairs there's a round shiny ceiling with an eagle in it going round and round. Whales began like this. Somebody about this big went in to get away from somebody, and it was quiet, and nobody was there, and they thought they'd just stay for a bit."
SUBJECT = "A water chevrotain, a mouse deer, walking along the river bed underwater to hide from an eagle."
PARTS = {"nucleus": "Andpointthetoe", "membrane": "Riverbank", "cytoplasm": ("Pond", "streams"), "sky": "Gullet"}
ORIGIN = {
    "maker": "living chevrotains, and a river deep enough to walk under",
    "today": "a small animal hiding where it can't breathe",
    "needs": "a river bed with somebody's footprints on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPOT, EAGLE, DEER = W.TEAMS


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


def deer(w):
    P = curve([at(-560, 470, -60), at(-330, 640, -30), at(20, 690, 0), at(360, 650, 40), at(560, 560, 90)], 610, 950, 27); n = len(P); V = [(0, 118), (0.2, 172), (0.5, 164), (0.8, 146), (1, 104)]
    b = tube_(w, P, V, "deer", 40, 13, lambda t, f, i, q: W.BLUE if i % 8 == 7 else SPOT if (1.15 < abs(f) < 1.5) or (abs(f) < 1.1 and i % 3 == 1 and q % 3 == 0) else DEER)
    N = curve([P[-1], at(690, 560, 210), at(740, 520, 330)], 640, 1010, 25); tube_(w, N, [(0, 104), (1, 78)], "neck", 32, 15, lambda t, f, i, q: SPOT if abs(f) > 2.3 else W.BLUE if i % 5 == 4 else DEER)
    c = N[-1] + at(20, 16, 60); f = W.unit(at(-0.35, -0.26, 0.90)); s, u = face_(w, c, f, 1.12, "deer", DEER, SPOT, 6, 0.86)
    for m in (-1, 1):
        w.part = "tooth"; w.rod([hold(c + f * 172 + s * m * 48 - u * (62 + 22 * i), 474, 1140) for i in range(3)], 15, 18, 21, SPOT, taper=lambda t: 1.2 - 0.6 * t)
        for h in range(4):
            w.part = "ear"; w.plate(hold(c + s * m * (92 + 19 * h) + u * (78 + 20 * h) - f * 20, 474, 1145), W.unit(f + s * m * 0.3), u, (58 - 11 * h, 16, 25), W.BLUE if h == 1 else DEER)
    for K in ([P[-3] + Z * 60, at(560, 330, 190), at(600, 40, 210), at(530, -260, 230), at(560, -560, 250)], [P[-4] - Z * 60, at(640, 300, -60), at(780, 80, -30), at(720, -150, 0), at(660, -330, 10)],
              [P[2] + Z * 70, at(-620, 280, 170), at(-700, 20, 160), at(-560, -270, 180), at(-610, -560, 190)], [P[2] - Z * 70, at(-600, 260, -110), at(-560, -30, -140), at(-650, -300, -160), at(-560, -560, -170)]):
        leg_(w, K, [(0, 88), (0.3, 48), (0.55, 32), (0.9, 27), (1, 34)], "leg", DEER, SPOT, 26, 17)
    w.part = "tail"; w.rod([hold(P[0] + at(-60 - 20 * i, 60 - 22 * i, -20), 500, 1110) for i in range(5)], 46, 26, 24, lambda i, *_: SPOT if i % 2 else DEER, taper=lambda t: 1.1 - 0.4 * t)
    for i in range(7):                                                     # one bubble at a time
        q0 = c + f * 270 + Y * (60 + 56 * i) + at(18 * math.sin(2 * i), 0, 14 * math.cos(2 * i)); r = 14 + 3 * i
        for d in W.fibonacci(10):
            p = q0 + d * r; w.part = "bubble"
            if 480 < np.linalg.norm(p) < 1118:
                w.plate(p, d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (14 + i, 12, 14 + i), W.BLUE if i % 2 else SPOT)


def ceiling(w):
    """The top of the water, from underneath, and who's on the other side of it."""
    for k in range(7):
        r = 60 + 88 * k; n = max(6, int(math.tau * r / 62))
        for q in range(n):
            t = q / n * math.tau; p = at(-180 + r * math.cos(t), 962 - 0.00030 * r * r + 9 * math.sin(3 * t + k), -160 + r * math.sin(t)); w.part = "water"
            if 500 < np.linalg.norm(p) < 1112 and k % 2:
                w.plate(p, Y, at(-math.sin(t), 0, math.cos(t)), (16, 14, 52), W.BLUE if (q + k) % 4 == 0 else EAGLE)
    c = at(-180, 905, -160)
    for m in (-1, 1):
        for j in range(12):
            q0 = c + at(m * (30 + 27 * j), 14 * math.sin(0.25 * j), -30 + 5 * j - 0.7 * j * j); L = 5 if j < 9 else 6; w.part = "eagle"; g = W.unit(at(m * (0.05 + 0.045 * j), 0, 1)); w.rod([hold(q0 + g * 24 * i, 500, 1112) for i in range(L)], 23, 13, 23, lambda i, *_, L=L: W.BLUE if i == L - 1 else EAGLE, normal=Y)
    w.part = "eagle"; w.rod([c + at(0, -4, -90 + 24 * i) for i in range(12)], 54, 34, 23, lambda i, *_: SPOT if i < 2 or i > 9 else EAGLE)


def bed(w):
    for i in range(230):
        a = i * W.GOLDEN; r = 40 + 880 * math.sqrt((i + 0.5) / 230); y = -650 - 60 * math.sin(0.006 * r) * math.sin(2 * a); c = at(r * math.cos(a), y - 0.00012 * r * r, r * math.sin(a)); w.part = "stone"; k = 0.7 + 0.7 * ((i * 0.7549) % 1)
        if 560 < np.linalg.norm(c) < 1080:
            w.plate(c, W.unit(at(0.25 * math.sin(3.1 * i), 1, 0.25 * math.cos(2.3 * i))), W.unit(at(math.cos(i), 0, math.sin(i))), (62 * k, 26, 50 * k), W.BLUE if i % 7 == 0 else EAGLE if i % 5 else SPOT)
    for q in range(16):                                                    # weed, all leaning the same way
        a = q * W.GOLDEN; r = 660 + 250 * ((q * 0.7549) % 1); w.part = "weed"; K = [at(r * math.cos(a) - 0.7 * i * i, -660 + 25 * i, r * math.sin(a)) for i in range(15)]; w.rod([v for v in K if 520 < np.linalg.norm(v) < 1110], 24, 13, 23, lambda i, *_: W.BLUE if i % 5 == 4 else SPOT)


def build(w):
    deer(w)
    ceiling(w)
    bed(w)
    B.first(w, "deer eye", "deer nose", "tooth", "ear", "deer head", "neck", "leg", "deer", "tail", "bubble", "eagle", "water", "stone", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(500, 560, 1110).tolist(), "target": at(720, 520, 380).tolist(), "fov": 78},
    "eagle": {"pos": at(-160, 480, 620).tolist(), "target": at(-180, 900, -160).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Kestrel", "Time"), ("Crayfish", "Charge"), ("Triops", "Space"))]
HIVES = []
