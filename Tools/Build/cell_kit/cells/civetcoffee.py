"""A palm civet curled right round the core in a coffee bush, with a cherry in its mouth and a great many more to come.

It only eats the red ones.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "civetcoffee"
SEED = 1534
NAME = "You Will Not Believe What They Charge for It"
DESCRIPTION = "It comes along the branch at night when they've all gone home, and it goes through the coffee like somebody going through a box of chocolates. It smells every one. It has that one. It doesn't have that one. It only wants the very best cherries on the hill, and it finds them, and it eats them, and it goes away along the wall. And in the morning there's a man with a small bag. He's following it. He's got a pair of tweezers. He washes them, and he washes them again, and then he roasts them, and it goes on an aeroplane, and there's a lady in a hotel with her eyes closed, saying she's getting chocolate. Nobody's told her. It says on the menu. It's in quite small letters."
SUBJECT = "A palm civet eating coffee cherries, kopi luwak."
PARTS = {"nucleus": "Nearlyon", "membrane": "Isthisoneanybodys", "cytoplasm": ("Desertisland", "even"), "sky": "Aurora"}
ORIGIN = {
    "maker": "living palm civets, and ripe coffee",
    "today": "somebody with very good taste",
    "needs": "a coffee garden on a hill in Sumatra, after dark",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHERRY, LEAF, CIVET = W.TEAMS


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


def civet(w):
    P = curve([ring(math.radians(150 - 222 * t), 690 - 20 * math.sin(math.pi * t), 60) for t in np.linspace(0, 1, 18)], 590, 800, 21)
    tube_(w, P, [(0, 108), (0.12, 136), (0.45, 158), (0.8, 156), (1, 96)], "civet", 32, 14, lambda t, f, i, q: LEAF if (int(f / math.tau * 10) % 2 == 0 and i % 7 in (1, 2)) else W.BLUE if i % 10 == 9 else CIVET, Z)
    c = ring(math.radians(171), 700, 160); f = W.unit(ring(math.radians(171 + 74), 1) + Z * 0.62); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (156, 136, 168), 300, (31, 15, 31), lambda i, d: W.BLUE if i % 14 == 0 else LEAF if (d[2] > 0.25 and abs(d[0]) > 0.24) else CIVET)   # a mask
    w.part = "muzzle"; w.rod([c + f * (150 + 23 * i) - u * (18 + 5 * i) for i in range(6)], 104, 86, 23, lambda i, *_: W.BLUE if i == 2 else LEAF if i > 3 else CIVET, taper=lambda t: 1.15 - 0.5 * t)
    e0 = c + f * 320 - u * 44; w.part = "nose"; w.plate(c + f * 282 - u * 14, f, s, (36, 26, 44), W.BLUE)
    w.part = "cherry"; ball(w, e0 - u * 44 + f * 14, (s, u, f), (54, 54, 54), 44, (26, 16, 26), lambda i, d: W.BLUE if d[1] > 0.85 else CHERRY)
    for m in (-1, 1):
        o = W.unit(s * m * 0.62 + u * 0.48 + f * 0.62); w.part = "eye"; w.plate(c + o * 164, o, f, (46, 22, 46), W.BLUE); w.plate(c + o * 186, o, f, (20, 17, 34), LEAF)
        for k in range(9):
            a = math.pi * k / 8
            for rr in (30, 58):
                w.part = "ear"; w.plate(c + s * m * 124 + u * 122 - f * 26 + (s * math.cos(a) + u * math.sin(a)) * rr, W.unit(f + u * 0.2), s * -math.sin(a) + u * math.cos(a), (26, 18, rr * 0.34), W.BLUE if k == 4 and rr > 40 else LEAF if rr < 40 else CIVET)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 234 + s * m * (62 + 26 * i) - u * (30 - 15 * j - 4 * i * j) for i in range(7)], 11, 11, 26, W.BLUE)
    T = curve([ring(math.radians(-72 - 9.5 * i), 720 + 13 * i, 60 + 17 * i) for i in range(9)] + [ring(math.radians(-170), 880, 230), ring(math.radians(170), 960, 200)], 600, 1060, 24); w.part = "tail"; w.rod(list(T), 88, 82, 24, lambda i, *_: W.BLUE if i % 8 == 7 else LEAF if i > len(T) - 12 else CIVET, taper=lambda t: 1.15 - 0.55 * t)
    for d0, sw in ((122, 20), (102, -14), (-44, 16), (-62, -18)):          # along the branch
        a = math.radians(d0); w.part = "leg"; V = [ring(a + math.radians(sw) * (i / 9) ** 1.3, 800 + 24 * i, 30 - 13 * i) for i in range(10)]; w.rod(V, 78, 70, 25, lambda i, *_: W.BLUE if i == 9 else LEAF if i > 5 else CIVET, taper=lambda t: 1.25 - 0.4 * t)


def bush(w):
    for q in range(9):                                                     # like a box of chocolates
        a = q / 9 * math.tau + 0.12; bend = 0.45; V = [ring(a + bend * (i / 13) ** 1.5, 470 + 45 * i, -230 + 5 * i) for i in range(14)]; V = [v for v in V if np.linalg.norm(v) < 1105]; w.part = "twig"; w.rod(V, 40, 38, 46, lambda i, *_: W.BLUE if i % 6 == 5 else LEAF, taper=lambda t: 1.2 - 0.6 * t)
        for i in range(1, len(V), 2):
            d = W.unit(V[min(i + 1, len(V) - 1)] - V[i - 1]); g = np.cross(Z, d)
            for m in (-1, 1):
                for k in range(6):                                         # and leaves in twos
                    v = V[i] + (g * m + d * 0.45) * (44 + 34 * k) - Z * (12 + 5 * k * k * 0.5); w.part = "leaf"
                    if 470 < np.linalg.norm(v) < 1105:
                        w.plate(v, W.unit(Z + g * m * 0.2), W.unit(g * m + d * 0.45), (62 * math.sin(math.pi * (k + 0.8) / 6.6) + 8, 11, 35), W.BLUE if k == 5 else LEAF)
                for k in range(3):
                    b = k * 2.1 + i; v = V[i] + Z * (58 + 14 * (k % 2)) + (g * math.cos(b) + d * math.sin(b)) * 42 + g * m * 34; w.part = "berry"
                    if np.linalg.norm(v) < 1095:
                        ball(w, v, (g, d, Z), (31, 31, 31), 14, (26, 15, 26), lambda j, dd: W.BLUE if dd[2] > 0.88 else CHERRY)
    for q in range(120):                                                   # in the morning there's a man with a small bag
        a = q * W.GOLDEN; r = 520 + 520 * math.sqrt((q + 0.5) / 120); p = ring(a, r, -470 - 0.15 * (r - 520)); w.part = "bean"
        if np.linalg.norm(p) < 1090:
            for m in (-1, 1):
                w.plate(p + ring(a + 1, 15 * m), W.unit(Z + ring(a + 1, 0.5 * m)), ring(a + 1 + math.pi / 2, 1), (26, 18, 62), W.BLUE if q % 6 == 0 else CHERRY)


def build(w):
    civet(w)
    bush(w)
    B.first(w, "cherry", "nose", "eye", "whisker", "ear", "muzzle", "head", "tail", "leg", "civet", "berry", "twig", "leaf", "bean")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-640, -420, 980).tolist(), "target": at(-640, 60, 160).tolist(), "fov": 78},
    "bush": {"pos": at(640, 520, 820).tolist(), "target": at(560, 400, -60).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Gecko", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
