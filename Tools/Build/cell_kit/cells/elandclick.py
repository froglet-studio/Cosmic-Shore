"""An eland bull walking over the core, very big, with his dewlap swinging and a ring going out from every knee.

Click, he goes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elandclick"
SEED = 1547
NAME = "You Can Hear Him Coming, That Is the Idea"
DESCRIPTION = "He weighs as much as a small car and he's walking home. And there's a noise. It's like somebody cracking their knuckles in the next room, and it does it every step, and it's his knees. You can hear it a quarter of a mile off. You'd think that was a mistake. There's lions. But it isn't for the lions, it's for the other bulls, and the bigger he is the lower it goes, so a young one comes round the bush all full of himself with his hair up, and he hears that, and he thinks, oh, and he remembers he's left something on. So nobody's had to fight. He's grey now, and there's a mop on his forehead, and a lot of him swings. He goes past. Click. He's got a bird on. He's never found out where the noise is coming from, and he does wish that they'd stop."
SUBJECT = "An eland antelope bull whose knees click as it walks."
PARTS = {"nucleus": "Bullfighter", "membrane": "Plains", "cytoplasm": ("Rightofway", "even"), "sky": "Dawn"}
ORIGIN = {
    "maker": "living eland, and a long way to walk",
    "today": "somebody with a bad knee",
    "needs": "dry grass in the Kalahari, going home",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, HORN, ELAND = W.TEAMS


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


def eland(w):
    P = curve([at(-620, 520, 0), at(-420, 680, 0), at(-60, 720, 0), at(320, 740, 0), at(560, 640, 0)], 640, 860, 21); tube_(w, P, [(0, 150), (0.2, 222), (0.55, 228), (0.85, 236), (1, 170)], "eland", 40, 4, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ELAND, Y)
    N = curve([at(560, 660, 20), at(680, 670, 90), at(730, 630, 190)], 780, 1100, 21); tube_(w, N, [(0, 168), (1, 124)], "neck", 34, 4, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ELAND, Y)
    c = at(740, 590, 310); f = W.unit(at(0.42, -0.66, 0.62)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); ok = lambda v: 484 < np.linalg.norm(v) < 1165; w.part = "head"; ball(w, c, (s, u, f), (108, 104, 132), 180, (30, 7, 30), lambda i, d: HORN if d[1] > 0.55 and d[2] > 0 else W.BLUE if i % 14 == 0 else ELAND)   # a mop on his forehead
    w.part = "muzzle"; w.rod([v for v in [c + f * (118 + 21 * i) for i in range(6)] if ok(v)], 108, 96, 21, lambda i, *_: HORN if i > 3 else W.BLUE if i == 1 else ELAND, taper=lambda t: 1.15 - 0.35 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.82 + u * 0.3 + f * 0.42); w.part = "eye"; w.plate(c + o * 126, o, f, (40, 22, 44), HORN); w.plate(c + o * 148, o, f, (18, 17, 22), W.BLUE); H = [c + u * 88 + s * m * (44 + 7 * i) - f * 40 + at(-0.50, 0.80, -0.10) * 20 * i + (u * math.cos(1.5 * i) + s * math.sin(1.5 * i)) * 7 for i in range(15)]; w.part = "horn"; w.rod([v for v in H if ok(v)], 60, 58, 27, lambda i, *_: W.BLUE if i % 3 == 2 else HORN, taper=lambda t: 1.3 - 0.9 * t)
        w.part = "ear"; w.rod([v for v in [c + s * m * (104 + 22 * i) + u * (16 - 6 * i) - f * 34 for i in range(6)] if ok(v)], 62, 18, 23, lambda i, *_: W.BLUE if i == 5 else ELAND, normal=u, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * t))
        for K in ([(560, 520, 90 * m), (620 + 60 * m, 200, 120 * m), (650 + 130 * m, -120, 130 * m), (600 + 150 * m, -470, 140 * m), (610 + 150 * m, -650, 140 * m)], [(-560, 440, 100 * m), (-700 - 40 * m, 170, 120 * m), (-650 - 110 * m, -120, 130 * m), (-700 - 130 * m, -460, 140 * m), (-690 - 130 * m, -640, 140 * m)]):
            K = [k if np.linalg.norm(k) < 1060 else tuple(np.array(k) * 1050 / np.linalg.norm(k)) for k in K]; A = curve([at(*k) for k in K], 520, 1070, 21); tube_(w, A, [(0, 142), (0.3, 88), (0.5, 72), (0.62, 58), (0.9, 50), (1, 62)], "leg", 30, 3, lambda t, f1, i, q: HORN if t > 0.93 else W.BLUE if i % 7 == 6 else ELAND, Y)
            j0 = A[int(0.54 * len(A))]
            for k, r in enumerate((116, 158, 200)):                        # click, he goes
                n = int(math.tau * r / 40)
                for i in range(n):
                    b = i / n * math.tau; p = j0 + (X * math.cos(b) + Z * math.sin(b)) * r + Y * 8 * k; w.part = "click"
                    if 470 < np.linalg.norm(p) < 1105 and i % 4:
                        w.plate(p, Y, X * -math.sin(b) + Z * math.cos(b), (24, 24, math.tau * r / n * 0.8), W.BLUE if k == 1 else GRASS)
    for i in range(17):                                                    # and a lot of him swings
        for j in range(4):
            t = i / 16; p = at(480 + 330 * t, 480 + 40 * t - 44 * j * math.sin(math.pi * (0.15 + 0.75 * t)), 60 + 110 * t + 13 * math.sin(0.8 * i)); w.part = "dewlap"
            if np.linalg.norm(p) > 505:
                w.plate(p, Z, X, (40, 52, 22), W.BLUE if j == 3 else HORN)
    w.part = "tail"; T = [at(-770 - 9 * i, 520 - 40 * i, 10 * math.sin(0.5 * i)) for i in range(15)]; w.rod(T, 34, 32, 40, lambda i, *_: HORN if i > 11 else W.BLUE if i % 5 == 4 else ELAND, taper=lambda t: 1 if t < 0.75 else 1.9)
    b0 = at(-120, 985, 40); w.part = "bird"; ball(w, b0, (X, Y, Z), (52, 38, 34), 40, (20, 14, 20), lambda i, d: W.BLUE if i % 5 == 0 else GRASS); w.rod([b0 + at(56 + 17 * i, 24 + 3 * i, 0) for i in range(3)], 20, 18, 17, HORN)   # he's got a bird on


def veld(w):
    for q in range(190):
        a = q * W.GOLDEN; r = 860 * math.sqrt((q + 0.5) / 190); L = 3 + q % 5; b = at(r * math.cos(a), -780 + 0.02 * r, r * math.sin(a)); d = at(0.30 * math.sin(3 * a) + 0.15, 1, 0.3 * math.cos(2 * a)); V = [b + d * 34 * i for i in range(L)]; V = [v for v in V if 500 < np.linalg.norm(v) < 1108]; w.part = "grass"
        if len(V) > 1:
            w.rod(V, 26, 17, 34, lambda i, *_: W.BLUE if i == len(V) - 1 else GRASS, taper=lambda t: 1.3 - 0.8 * t)


def build(w):
    eland(w)
    veld(w)
    B.first(w, "eye", "horn", "ear", "muzzle", "head", "bird", "dewlap", "neck", "leg", "tail", "eland", "click", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(860, 560, 1000).tolist(), "target": at(700, 580, 150).tolist(), "fov": 80},
    "knee": {"pos": at(-880, -240, 700).tolist(), "target": at(-660, -160, 60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Egret", "Mass"), ("Beetle", "Time"), ("Hare", "Charge"), ("Kestrel", "Space"))]
HIVES = []
