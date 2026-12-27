"""A zebu cow lying down in the middle of a roundabout with the core in the crook of it, and all the traffic going round, seen from above.

It was there first.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "zebucrossing"
SEED = 1536
NAME = "She Is Not Broken Down"
DESCRIPTION = "She's having a sit. It's warm there and there's a bit of a breeze off the buses. She came along the fast lane at about eleven and she looked round it, and she folded up in the usual order, front, back, sigh, and that's the traffic arrangements until four o'clock. Nobody minds. There's a hundred thousand of them go round her every hour, there's lorries, there's a man with a wardrobe on a bicycle, there's a family of five on the one scooter, and every one of them hoots, and it isn't at her. It's only to say here I am. She's chewing. She's got a hump and a lot of loose skin under her chin, and one ear goes. There's a policeman on a box, and he's got white gloves, and he's holding up his hand, and it's her that they've stopped for."
SUBJECT = "A zebu cow lying in the road with traffic going round it."
PARTS = {"nucleus": "Chopper", "membrane": "Wildwest", "cytoplasm": ("Milking", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "living zebu, and somewhere warm to sit",
    "today": "somebody who's never been late",
    "needs": "a roundabout in Jaipur, at noon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TRAFFIC, ROAD, COW = W.TEAMS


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


def cow(w):
    P = curve([ring(math.radians(138 - 206 * t), 690 - 10 * math.sin(math.pi * t), 60) for t in np.linspace(0, 1, 16)], 600, 780, 21); tube_(w, P, [(0, 138), (0.15, 164), (0.5, 190), (0.85, 168), (1, 96)], "cow", 35, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 else COW, Z)
    h0 = ring(math.radians(116), 700, 230); w.part = "hump"; ball(w, h0, (X, Y, Z), (118, 104, 120), 130, (30, 15, 30), lambda i, d: W.BLUE if i % 9 == 0 else COW)
    c = ring(math.radians(172), 730, 210); f = W.unit(ring(math.radians(172 + 62), 1) + Z * 0.75); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (122, 106, 148), 210, (31, 15, 31), lambda i, d: W.BLUE if (abs(d[0]) < 0.26 and d[1] > 0.3) or i % 14 == 0 else COW)
    w.part = "muzzle"; w.rod([c + f * (130 + 23 * i) - u * (12 + 4 * i) for i in range(6)], 124, 104, 23, lambda i, *_: ROAD if i > 3 else W.BLUE if i == 1 else COW, taper=lambda t: 1.1 - 0.25 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.78 + u * 0.34 + f * 0.42); w.part = "eye"; w.plate(c + o * 136, o, f, (44, 22, 50), ROAD); w.plate(c + o * 158, o, f, (18, 17, 24), W.BLUE); w.part = "nostril"; w.plate(c + f * 262 - u * 34 + s * m * 34, f, u, (18, 20, 26), W.BLUE)
        H = [c + s * m * (70 + 30 * math.sin(0.32 * i)) + u * (84 + 26 * i) - f * (30 + 1.5 * i * i) for i in range(11)]; H = [v for v in H if np.linalg.norm(v) < 1120]; w.part = "horn"; w.rod(H, 44, 42, 27, lambda i, *_: W.BLUE if i % 4 == 3 else ROAD, taper=lambda t: 1.3 - 0.8 * t)
        w.part = "ear"; w.rod([c + s * m * (120 + 25 * i) - u * (6 + 9 * i) - f * (20 + 5 * i) for i in range(7)], 76, 18, 25, lambda i, *_: W.BLUE if i == 6 else COW, normal=u, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
    for d0, sw, L in ((128, 34, 14), (104, -30, 12), (-28, 30, 13), (-50, -26, 11)):   # folded up in the usual order
        a = math.radians(d0); V = [ring(a + math.radians(sw) * math.sin(math.pi * 0.5 * i / (L - 1)), 830 + 175 * math.sin(math.pi * 0.62 * i / (L - 1)), -20 - 4 * i) for i in range(L)]; V = list(W.resample(np.array(V), 24)); w.part = "leg"; w.rod(V, 74, 66, 24, lambda i, *_: ROAD if i > len(V) - 4 else W.BLUE if i % 5 == 4 else COW, taper=lambda t: 1.25 - 0.45 * t)
    T = [ring(math.radians(-72 - 3.2 * i), 742 + 26 * math.sin(0.5 * i), 40 - 3 * i) for i in range(18)]; w.part = "tail"; w.rod(T, 32, 30, 41, lambda i, *_: ROAD if i > 14 else W.BLUE if i % 5 == 4 else COW, taper=lambda t: 1 if t < 0.8 else 1.9)
    for i in range(9):                                                     # a lot of loose skin under her chin
        w.part = "dewlap"; a = math.radians(160 - 4.5 * i); w.plate(ring(a, 868 - 5 * i, 140 - 6 * i), ring(a, 1), Z, (52, 14, 96 - 6 * i), W.BLUE if i % 3 == 2 else COW)


def car(w, a, r, k, col, tag, tall=0.5):
    f = ring(a - math.pi / 2, 1); s = ring(a, 1); c = ring(a, r, -200); w.part = tag
    for i in range(-3, 4):
        for j in (-1, 0, 1):
            hh = k * (tall if abs(i) < 2 else tall * 0.55); p = c + f * k * 0.30 * i + s * k * 0.32 * j + Z * hh
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Z + s * 0.25 * j), f, (k * 0.29, 44, k * 0.27), W.BLUE if i in (2,) else col)
    for m in (-1, 1):
        for i in (-2, 2):
            w.part = tag + "wheel"; p = c + f * k * 0.30 * i + s * k * 0.46 * m
            if np.linalg.norm(p) < 1105:
                w.plate(p, s * m, f, (k * 0.22, 18, k * 0.24), W.BLUE)
        w.part = tag + "lamp"; p = c + f * k * 1.10 + s * k * 0.26 * m + Z * k * 0.22
        if np.linalg.norm(p) < 1105:
            w.plate(p, f, Z, (k * 0.14, 14, k * 0.14), W.BLUE)


def traffic(w):
    for q in range(16):                                                    # every one of them hoots
        car(w, (q + 0.3 * math.sin(3 * q)) / 16 * math.tau, 975 + 18 * math.sin(2.2 * q), (118, 84, 100, 74)[q % 4], TRAFFIC if q % 3 else ROAD, "car", (0.62, 0.7, 0.45, 0.8)[q % 4])
    for q in range(10):
        a = (q + 0.5) / 10 * math.tau; f = ring(a - math.pi / 2, 1); c = ring(a, 858, -330); w.part = "scooter"; w.rod([c + f * 20 * i for i in range(-2, 3)], 40, 44, 20, lambda i, *_: W.BLUE if i == 4 else TRAFFIC); w.rod([c + Z * (26 + 18 * i) for i in range(3)], 40, 40, 18, lambda i, *_: W.BLUE if i == 2 else TRAFFIC)


def road(w):
    for k in range(8):
        r = 500 + 74 * k; n = int(math.tau * r / 80)
        for i in range(n):
            a = (i + 0.4 * k) / n * math.tau; p = ring(a, r, -410 + 0.0 * k); w.part = "road"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Z, ring(a + math.pi / 2, 1), (66, 7, math.tau * r / n * 0.90), W.BLUE if k == 4 and i % 3 == 0 else ROAD)
    for q in range(24):                                                    # here I am
        a = q * W.GOLDEN; r = 860 + 160 * ((q * 0.7549) % 1); z = 60 + 260 * ((q * 0.5698) % 1); w.part = "hoot"; g = ring(a - math.pi / 2, 1)
        for j in range(3):
            v = ring(a, r, z) + g * 34 * j
            if np.linalg.norm(v) < 1100:
                w.plate(v, g, Z, (17, 13, 26 + 26 * j), W.BLUE if j == 2 else TRAFFIC)


def build(w):
    cow(w)
    traffic(w)
    road(w)
    B.first(w, "nostril", "eye", "horn", "ear", "muzzle", "head", "dewlap", "leg", "tail", "hump", "cow", "carlamp", "carwheel", "car", "scooter", "hoot", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, -520, 860).tolist(), "target": at(-700, 20, 220).tolist(), "fov": 78},
    "cars": {"pos": at(560, -760, 700).tolist(), "target": at(420, -640, -100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Mouse", "Time"), ("Butterfly", "Charge"), ("Macaw", "Space"))]
HIVES = []
