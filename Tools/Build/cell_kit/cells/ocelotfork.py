"""An ocelot asleep in the fork of a tree with its arms and legs hanging down either side of the core.

No two of its spots are the same, and it's got two hundred.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ocelotfork"
SEED = 1449
NAME = "Not Before It Gets Dark"
DESCRIPTION = "It's draped. It's been put over that branch like a wet towel, and it hasn't got a bone in it until about seven o'clock. There was a painter who had one, and he took it to a restaurant on a lead, and a lady complained, and he told her that it was an ordinary cat that he'd painted. It walks seven miles a night and comes back to more or less this. It pulls all the feathers off a bird before it starts, every one, it's very particular, and it'll go in the water after a crab. One ear's awake. It turns round by itself, like something on a roof, and has a listen to you, and tells the rest that it's nobody."
SUBJECT = "An ocelot asleep in the fork of a tree."
PARTS = {"nucleus": "Liontamer", "membrane": "Ivy", "cytoplasm": ("Glowflies", "even"), "sky": "Overgrown"}
ORIGIN = {
    "maker": "living ocelots, and a tree with a comfortable place in it",
    "today": "an animal that's been put down like a coat",
    "needs": "a forked tree with a cat in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROSETTE, TREE, OCELOT = W.TEAMS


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


def spotted(t, f, i, q):
    return ROSETTE if (i % 5 in (1, 2)) and ((q + 2 * (i // 5)) % 5 in (0, 1)) else OCELOT


def ocelot(w):
    P = curve([at(-560, 560, 40), at(-330, 680, 40), at(0, 640, 50), at(330, 670, 60), at(560, 570, 90)], 610, 860, 21); tube_(w, P, [(0, 128), (0.2, 150), (0.5, 128), (0.8, 146), (1, 104)], "ocelot", 27, 14, spotted, Z)
    c = at(690, 440, 300); f = W.unit(at(-0.10, -0.26, 0.96)); s = W.unit(np.cross(at(0.25, 1, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (172, 150, 140), 300, (30, 16, 30), lambda i, d: ROSETTE if d[1] > 0.30 and abs(abs(d[0]) - 0.30) < 0.10 else W.BLUE if d[1] < -0.35 and i % 3 == 0 else OCELOT)
    w.part = "muzzle"; w.rod([hold(c + f * (134 + 17 * i) - u * 44, 474, 1150) for i in range(3)], 118, 76, 17, lambda i, *_: W.BLUE if i == 2 else ROSETTE, normal=u, taper=lambda t: 1.1 - 0.35 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.46 + u * 0.12 + f * 0.88) * 166; w.part = "eye"; w.rod([hold(e + s * 18 * i - u * 4.5 * i * i, 474, 1150) for i in range(-2, 3)], 20, 24, 18, W.BLUE); w.part = "ear"; g = W.unit(u * 0.72 + s * m * 0.68); w.rod([hold(c + g * (150 + 22 * i), 474, 1145) for i in range(5)], 116, 20, 22, lambda i, *_: W.BLUE if i == 3 else ROSETTE if i == 1 else OCELOT, normal=f, taper=lambda t: 1.15 - 0.6 * t)
        for j in range(3):
            w.part = "whisker"; w.rod([hold(c + f * 158 - u * (50 + 13 * j) + s * m * (80 + 21 * i) - u * 1.4 * i * i, 474, 1150) for i in range(7)], 10, 10, 21, ROSETTE)
    for K in ([at(440, 600, 190), at(500, 370, 260), at(500, 90, 280), at(520, -170, 270)], [at(500, 600, -30), at(590, 330, -60), at(560, 60, -80), at(600, -150, -70)], [at(-430, 610, 170), at(-540, 390, 220), at(-520, 110, 230), at(-560, -140, 220)], [at(-470, 580, -80), at(-600, 340, -110), at(-580, 80, -120), at(-630, -90, -110)]):
        Q = curve(K, 500, 900, 21); tube_(w, Q, [(0, 86), (0.4, 54), (0.85, 42), (1, 52)], "leg", 25, 13, lambda t, f1, i, q: OCELOT if t > 0.86 else ROSETTE if i % 4 == 1 and q % 3 != 0 else OCELOT, Z)
    T = curve([P[0], at(-720, 440, 60), at(-800, 180, 80), at(-790, -120, 90), at(-740, -360, 100)], 640, 960, 21); tube_(w, T, [(0, 66), (1, 38)], "tail", 25, 13, lambda t, f1, i, q: ROSETTE if i % 4 in (0, 1) else OCELOT, Z)


def tree(w):
    for K, R in (([at(0, -1080, -60), at(0, -820, -50), at(0, -640, -40)], (190, 220)), ([at(-60, -640, -40), at(-360, -470, -40), at(-720, -180, -60), at(-860, 180, -80), at(-800, 520, -80), at(-560, 800, -80), at(-330, 1010, -90)], (150, 62)), ([at(60, -640, -40), at(370, -470, -40), at(720, -190, -60), at(850, 170, -80), at(800, 500, -80), at(620, 820, -90), at(420, 960, -90)], (146, 60))):
        P = curve(K, 620, 1085, 24); tube_(w, P, [(0, R[0]), (1, R[1])], "tree", 36, 9.6, lambda t, f, i, q: W.BLUE if (i + 3 * q) % 11 == 0 else TREE, Z)
        if R[0] < 180:
            for q in range(10):
                i = 9 + q * (len(P) - 11) // 10; g = W.unit(P[min(i + 1, len(P) - 1)] - P[i - 1]); d = W.unit(W.unit(P[i]) + g * 0.8 * (-1) ** q - Z * 0.5 + Z * 0.8 * (q % 3 == 0)); w.part = "leaf"; V = [v for v in [P[i] + d * (80 + 25 * j) for j in range(9)] if np.linalg.norm(v) < 1122]
                if len(V) > 2:
                    w.rod(V, 76, 13, 25, lambda j, *_: W.BLUE if j == 3 else TREE, normal=W.unit(np.cross(d, g) + Z * 0.4), taper=lambda t: 0.4 + 0.85 * math.sin(math.pi * min(1, 0.1 + 0.85 * t)))


def build(w):
    ocelot(w)
    tree(w)
    B.first(w, "eye", "muzzle", "whisker", "ear", "head", "leg", "tail", "ocelot", "tree", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(700, 420, 1080).tolist(), "target": at(650, 470, 240).tolist(), "fov": 72},
    "back": {"pos": at(-120, 980, 760).tolist(), "target": at(0, 680, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Gecko", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
