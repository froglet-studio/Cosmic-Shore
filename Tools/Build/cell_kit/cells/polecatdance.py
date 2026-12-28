"""Polecats hopping sideways round the core with their backs up, all of them at once.

Nobody's told them there isn't a war.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "polecatdance"
SEED = 1526
NAME = "Do Not Make Any Sudden Socks"
DESCRIPTION = "It was asleep. And then a sock came round the door. So it's up, and its back's gone up in the middle like a croquet hoop and its tail's gone like a bottle brush, and it's hopping, it's hopping sideways with all four feet at once and its mouth open, going dook dook dook. It hits the skirting board. It didn't see that. It bounces off and goes the other way as if it had meant to, it goes backwards into a chair, it falls off the step. It's the most frightening thing it knows how to do. There's another one now. There's seven. They're not cross with each other, they've no idea who started it, they're going round and round the furniture like something out of a washing machine. The sock hasn't moved. And then they all stop. One of them sits down and has a scratch. And they're asleep, in a heap, on the sock."
SUBJECT = "Polecats or ferrets doing the weasel war dance."
PARTS = {"nucleus": "Trampoline", "membrane": "Chesswar", "cytoplasm": ("Ring", "even"), "sky": "Joeys"}
ORIGIN = {
    "maker": "living polecats, and something that came round a door",
    "today": "seven of them, and none of them started it",
    "needs": "a kitchen floor with the lights on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MASK, FLOOR, POLECAT = W.TEAMS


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


def polecat(w, a0, tip, r, up, z):
    """one of them, with its back up like a croquet hoop"""
    e = ring(a0, 1); g = ring(a0 + math.pi / 2, 1); base = ring(a0, r, z); q = lambda x, y, d=0.0: base + W.unit(g * math.cos(tip) + e * math.sin(tip)) * x * 1.3 + W.unit(e * math.cos(tip) - g * math.sin(tip)) * y * 1.3 + Z * d * 1.3; ok = lambda v: 490 < np.linalg.norm(v) < 1135
    K = [q(-120, 66), q(-96, 170), q(0, 236 * up), q(96, 176), q(136, 92)]; P = W.resample(np.array(curve(K, 500, 1100, 12)), 17); tube_(w, P, [(0, 62), (0.4, 84), (0.75, 72), (1, 56)], "polecat", 21, 13, lambda t, f, i, k: W.BLUE if i % 7 == 6 else MASK if t < 0.10 else POLECAT, Z)
    c = q(178, 84, 14); f = W.unit(q(1, -0.25, 0.45) - q(0, 0)); s = W.unit(np.cross(q(0, 1) - q(0, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (76, 66, 82), 90, (26, 14, 26), lambda i, d: MASK if d[2] > 0.15 and abs(d[1]) < 0.62 else POLECAT)
    for k in (-1, 1):                                                      # dook, dook
        w.part = "jaw"; w.rod([c + f * (80 + 16 * i) + u * k * (10 + 8 * i) for i in range(4)], 36, 15, 16, lambda i, *_: W.BLUE if i == 3 else POLECAT, normal=u, taper=lambda t: 1.15 - 0.5 * t); w.part = "eye"; w.plate(c + W.unit(s * k * 0.75 + u * 0.35 + f * 0.6) * 82, W.unit(s * k + f * 0.6), u, (24, 17, 24), W.BLUE); w.part = "ear"; w.rod([c + s * k * 56 + u * (54 + 14 * i) - f * 14 for i in range(3)], 28, 15, 12, MASK, normal=f)
    T = [q(-150 - 21 * i, 78 + 13 * i + 7 * math.sin(i), -6 * i) for i in range(9)]; w.part = "tail"; w.rod([v for v in T if ok(v)], 70, 64, 29, lambda i, *_: MASK if i % 3 == 2 else POLECAT, taper=lambda t: 0.8 + 0.5 * math.sin(math.pi * t))   # a bottle brush
    for x, sw in ((-112, -0.5), (118, 0.5)):
        for m in (-1, 1):
            V = [q(x + sw * 9 * i + 10 * m, 74 - 17 * i, m * (24 + 6 * i)) for i in range(5)]; w.part = "leg"; V = [v for v in V if ok(v)]
            if len(V) > 1:
                w.rod(V, 32, 30, 22, lambda i, *_: MASK if i > 1 else POLECAT)


def dance(w):
    for i in range(6):
        polecat(w, i / 6 * math.tau + 0.12 + 0.10 * math.sin(3 * i), 0.30 * math.sin(2.4 * i + 1), 705 + (25 if i in (1, 4) else 0), 1.0 + 0.10 * math.sin(2 * i), 170 * math.sin(2.1 * i))


def floor(w):
    for k in range(-5, 6):                                                 # round and round the furniture
        r = 556 - 2.4 * k * k; n = 52
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, 76 * k); w.part = "floor"
            if np.linalg.norm(p) < 1090:
                w.plate(p, W.unit(ring(a, 1)), Z, (math.tau * r / n * 0.9, 9, 70), W.BLUE if (i // 2 + k) % 6 == 0 else FLOOR)
    for q in range(36):
        a = q * W.GOLDEN; r = 850 + 190 * ((q * 0.7549) % 1); z = (560 - 1120 * ((q * 0.5698) % 1)); V = [ring(a + 0.05 * i, r + 20 * math.sin(0.9 * i), z) for i in range(5)]; w.part = "whirl"
        if abs(z) > 250 and all(np.linalg.norm(v) < 1090 for v in V):
            w.rod(V, 18, 18, 0.05 * r, lambda i, *_: W.BLUE if q % 3 == 0 else FLOOR, taper=lambda t: 1.3 - 0.8 * t)
    K = [at(-60, 0, 0) + ring(math.radians(78 - 5 * i), 655, 330 + 20 * math.sin(i)) for i in range(5)]; w.part = "sock"; w.rod(K, 80, 26, 52, lambda i, *_: W.BLUE if i % 2 else MASK, normal=Z)   # the sock hasn't moved


def build(w):
    dance(w)
    floor(w)
    B.first(w, "eye", "jaw", "ear", "head", "sock", "tail", "polecat", "leg", "whirl", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "one": {"pos": at(760, 760, 880).tolist(), "target": at(520, 620, 0).tolist(), "fov": 70},
    "low": {"pos": at(-960, -200, 560).tolist(), "target": at(-700, -160, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
