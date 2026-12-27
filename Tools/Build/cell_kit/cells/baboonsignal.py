"""A baboon in a signal box with one hand on a lever, and the core is the wheel that the wires go round.

This happened. He was paid, and he never got one wrong.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "baboonsignal"
SEED = 1505
NAME = "He Never Once Got One Wrong"
DESCRIPTION = "The signalman had lost his legs, and he'd bought a baboon at the market, because he saw it leading an oxcart. That's how it began. It pushed him to work. It learnt to do the pump, and it did the garden, and then one day a train whistled four times and it got up and pulled the lever. It was the right lever. It'd been listening. So it did that for nine years. A lady on a train looked out and saw who it was and she wrote to the railway, and they sent a man down to put a stop to it, and he tried it out, he whistled this and he whistled that, quicker and quicker, and it looked at him, and it looked down the line to see, and it got all of them. They gave it a number. It got twenty cents a day and half a bottle of beer on Saturdays. His name was Jack."
SUBJECT = "Jack the baboon, who worked railway signals for a disabled signalman at Uitenhage."
PARTS = {"nucleus": "Seesaw", "membrane": "Terminus", "cytoplasm": ("Spark", "even"), "sky": "Nighttrain"}
ORIGIN = {
    "maker": "living baboons, and a line with trains on it",
    "today": "somebody who was listening",
    "needs": "a railway junction in a dry country, in 1881",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BRASS, RAIL, BABOON = W.TEAMS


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


def jack(w):
    P = curve([at(660, -560, -110), at(780, -330, -80), at(830, -40, -20), at(760, 250, 40), at(660, 450, 70)], 700, 900, 21); tube_(w, P, [(0, 176), (0.3, 176), (0.75, 196), (1, 120)], "jack", 34, 15, lambda t, f, i, q: W.BLUE if i % 7 == 6 else BABOON, Z)
    c = at(590, 610, 120); f = W.unit(at(-0.66, -0.12, 0.74)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (138, 132, 138), 260, (30, 15, 30), lambda i, d: W.BLUE if i % 14 == 0 else BABOON)
    tube_(w, [c + f * (104 + 21 * i) - u * (30 + 3 * i) for i in range(10)], [(0, 88), (0.6, 68), (1, 62)], "muzzle", 26, 14, lambda t, f1, i, q: W.BLUE if i == 8 else BRASS, u)
    for m in (-1, 1):
        w.part = "nostril"; w.plate(hold(c + f * 304 + s * m * 26 - u * 40, 484, 1150), f, u, (26, 22, 24), W.BLUE); e = c + W.unit(s * m * 0.42 + u * 0.24 + f * 0.88) * 144; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 32), BRASS); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (17, 17, 19), W.BLUE); w.part = "brow"; w.rod([hold(e + u * 38 + s * 15 * i + f * 14, 484, 1150) for i in (-1, 0, 1)], 28, 26, 15, BABOON, normal=f)
        for i in range(9):                                                 # all his ruff
            for j in range(4):
                a = 0.3 + 0.27 * i; v = c + (s * m * math.sin(a) + u * math.cos(a)) * (150 + 27 * j) - f * (46 + 16 * j); w.part = "ruff"
                if np.linalg.norm(v) < 1140:
                    w.plate(v, W.unit(f + (s * m * math.sin(a) + u * math.cos(a)) * 0.6), s * m * math.sin(a) + u * math.cos(a), (38, 14, 25), W.BLUE if j == 3 and i % 2 else BABOON)
    for K in ([(720, 280, 170), (620, 60, 330), (440, -90, 420), (200, -150, 455)], [(700, 260, -120), (600, 20, 60), (560, -200, 250), (520, -330, 330)]):   # it was the right lever
        A = curve([at(*p) for p in K], 500, 900, 20); tube_(w, A, [(0, 96), (0.6, 56), (1, 52)], "arm", 25, 14, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BABOON, Z); w.part = "hand"; ball(w, A[-1], (X, Y, Z), (52, 48, 48), 40, (25, 16, 25), lambda i, d: BRASS)
    L = curve([at(700, -520, 90), at(460, -480, 330), at(300, -640, 380), at(280, -800, 390)], 560, 1000, 20); tube_(w, L, [(0, 124), (0.5, 72), (1, 58)], "leg", 27, 14, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else BABOON, X)
    T = curve([at(780, -500, -240), at(920, -240, -340), at(900, 80, -420), at(760, 240, -480)], 800, 1080, 21); w.part = "tail"; w.rod(list(T), 44, 44, 21, lambda i, *_: W.BLUE if i % 5 == 4 else BABOON)


def box(w):
    for q in range(6):                                                     # a row of them
        x = 200 - 150 * q; lean = 0.42 if q == 0 else -0.10; w.part = "lever"; V = [hold(at(x + 0 * i, -800 + 33 * i, 400 + lean * 4.0 * i), 484, 1130) for i in range(20)]; w.rod(V, 32, 30, 32, lambda i, *_: W.BLUE if i in (14, 15) else BRASS)
        w.part = "quadrant"; w.rod([hold(at(x + 38, -800 + 40 * math.cos(b), 400 + 170 * math.sin(b)), 484, 1130) for b in np.linspace(-0.9, 0.9, 8)], 22, 44, 40, W.BLUE)
    for i in range(-11, 12):
        for j in range(-8, 9):
            p = at(82 * i + 41 * (j % 2), -870, 80 * j); w.part = "floor"
            if np.linalg.norm(p) < 1102:
                w.plate(p, Y, X, (76, 16, 74), W.BLUE if j % 4 == 0 else RAIL)


def line(w):
    b = at(-700, -100, -200)                                               # four times
    M = [at(-690, -780 + 40 * i, -140) for i in range(38)]; w.part = "post"; w.rod([v for v in M if np.linalg.norm(v) < 1100], 52, 52, 40, lambda i, *_: W.BLUE if i % 5 == 4 else RAIL)
    for y, d in ((620, 0.62), (400, 0.0)):                                 # and it's gone up
        for i in range(12):
            v = at(-660 + 0 * i, y, -80) + W.unit(at(1, d, 0)) * 27 * i; w.part = "arm2"
            if 484 < np.linalg.norm(v) < 1130:
                w.plate(v, Z, W.unit(at(1, d, 0)), (62, 20, 25), W.BLUE if i in (8, 9) else BRASS)
    for q in range(3):                                                     # the train
        for i in range(10):
            a = i / 10 * math.tau; w.part = "smoke"; r = 60 + 22 * q; p = at(-430 - 120 * q, 760 + 80 * q, 300 - 60 * q) + ring(a, r)
            if 520 < np.linalg.norm(p) < 1110:
                w.plate(p, Z, ring(a, 1), (34, 24, 34), W.BLUE)
    for i in range(46):                                                    # and the rails, round behind
        a = math.radians(196 + 148 * i / 45); p = at(860 * math.cos(a), -560, 860 * math.sin(a)); w.part = "sleeper"; o = at(math.cos(a), 0, math.sin(a))
        if np.linalg.norm(p) < 1100:
            w.plate(p, Y, o, (30, 20, 220), W.BLUE if i % 6 == 0 else RAIL)
            for d in (-70, 70):
                w.part = "rail"; w.plate(p + o * d + Y * 30, Y, W.unit(np.cross(Y, o)), (24, 28, 56), RAIL)
    for q in range(5):                                                     # carriages
        for i in range(5):
            a = math.radians(214 + 23 * q + 3.9 * i); o = at(math.cos(a), 0, math.sin(a)); g = W.unit(np.cross(Y, o))
            for j in range(4):
                for d in (-66, 66):
                    p = o * (860 + d) + Y * (-480 + 48 * j); w.part = "carriage"
                    if 484 < np.linalg.norm(p) < 1125:
                        w.plate(p, o, g, (54, 20, 43), W.BLUE if j == 2 and i % 2 else BRASS)


def build(w):
    jack(w)
    box(w)
    line(w)
    B.first(w, "eye", "nostril", "brow", "muzzle", "head", "hand", "lever", "ruff", "arm", "jack", "leg", "tail", "arm2", "post", "smoke", "carriage", "rail", "sleeper", "quadrant", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(120, 700, 1120).tolist(), "target": at(480, 580, 160).tolist(), "fov": 74},
    "levers": {"pos": at(-260, -420, 1130).tolist(), "target": at(-100, -520, 420).tolist(), "fov": 82},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Protea", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Gecko", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
