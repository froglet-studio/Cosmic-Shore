"""A slice of pizza bigger than the rat that's got it, going down some steps, with the core for the best bit of the topping.

The rat's gone first. The pizza's helping.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ratpizza"
SEED = 1556
NAME = "That Is Dinner and It Is Going Home"
DESCRIPTION = "It's half past midnight and there's nobody on the stairs. And there's a slice of pizza coming down them. It's got it by the thin end. It comes down one step, and it turns round and gets its feet against the edge and pulls, and the whole lot arrives on top of it, and it comes out from underneath and has another look, and does the next one. It weighs more than it does. It's got cheese on. There's a man on the landing with his phone out and he's not breathing. It gets eleven steps down like that. And then it leaves it. It's only gone to see how far it is, or it's gone to get somebody, there's a wife, and she's never going to believe this. Eleven million people watched. They all wanted to know if it got home. It did. It wasn't that slice, but it got home."
SUBJECT = "brown rat dragging a slice of pizza down subway station steps, New York, pizza rat video"
PARTS = {"nucleus": "Heathasgonein", "membrane": "Notsomuchmustard", "cytoplasm": ("Takeaway", "even"), "sky": "Theywillallwantone"}
ORIGIN = {
    "maker": "living rats, and somebody's dinner",
    "today": "somebody with a long way to go",
    "needs": "the steps down to a station in New York",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STEP, CHEESE, RAT = W.TEAMS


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


G_ = W.unit(at(0.62, -0.72, 0.30)); N_ = W.unit(at(0.20, 0.30, 0.93)); N_ = W.unit(N_ - G_ * (N_ @ G_)); S_ = np.cross(N_, G_)


def slice_(w):
    L = 1500; o = G_ * 1060 + N_ * 0                                        # the thin end
    for i in range(29):
        d = 62 * i; wd = 30 + 0.60 * d; n = max(1, int(2 * wd / 66))
        for j in range(n):
            x = ((j + 0.5) / n * 2 - 1) * wd; p = o - G_ * d + S_ * x + N_ * (22 * math.sin(0.011 * d + 0.012 * x) - 30); crust = i > 26; w.part = "crust" if crust else "cheese"
            if 474 < np.linalg.norm(p) < 1105:
                w.plate(p, N_, G_, (2 * wd / n * 0.88, 30 if crust else 14, 54), W.BLUE if crust and j % 3 == 0 or (i * 5 + j * 3) % 17 == 0 else CHEESE)
                if not crust and (abs(x) > wd - 60) and i % 3 == 1:        # it's got cheese on
                    e = S_ * math.copysign(1, x); w.part = "drip"; V = [p + e * (40 + 5 * k) - Y * 24 * k for k in range(3 + (i + j) % 4)]; w.rod([v for v in V if 480 < np.linalg.norm(v) < 1105], 26, 20, 24, lambda k, *_: W.BLUE if k == len(V) - 1 else CHEESE, taper=lambda t: 1.2 - 0.5 * t) if all(480 < np.linalg.norm(v) < 1105 for v in V) else None
    for d, x in ((450, 40), (1060, 590), (1100, -590), (1610, 60), (1480, 520), (1520, -480)):
        p = o - G_ * d + S_ * x + N_ * 34; w.part = "salami"
        for r, n in ((22, 5), (62, 12)):
            for i in range(n):
                a = i / n * math.tau; v = p + (G_ * math.cos(a) + S_ * math.sin(a)) * r
                if 490 < np.linalg.norm(v) < 1100:
                    w.plate(v, N_, G_ * -math.sin(a) + S_ * math.cos(a), (36, 20, math.tau * r / n * 0.86), W.BLUE if i % 4 == 0 and r > 40 else RAT)


def rat(w):
    q0 = G_ * 830; P = curve([at(960, -330, 230), at(850, -330, 380), at(690, -390, 500), at(560, -500, 560)], 760, 1040, 20); tube_(w, P, [(0, 70), (0.35, 128), (0.75, 112), (1, 84)], "rat", 29, 13, lambda t, f, i, q: W.BLUE if i % 6 == 5 else RAT, Y)
    c = at(500, -560, 610); f = W.unit(at(-0.30, -0.25, 0.92)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (92, 86, 108), 170, (27, 15, 27), lambda i, d: W.BLUE if i % 14 == 0 else RAT)
    w.part = "muzzle"; w.rod([c + f * (98 + 19 * i) - u * 5 * i for i in range(5)], 64, 58, 19, lambda i, *_: W.BLUE if i == 4 else RAT, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.70 + u * 0.44 + f * 0.56); w.part = "eye"; w.plate(c + o * 106, o, u, (36, 22, 36), W.BLUE)
        for k in range(9):
            a = k / 9 * math.tau; w.part = "ear"; w.plate(c + s * m * 96 + u * 92 - f * 20 + (s * math.cos(a) + u * math.sin(a)) * 40, f, s * -math.sin(a) + u * math.cos(a), (34, 18, 26), W.BLUE if k % 4 == 0 else CHEESE)
        for j in (-1, 0, 1):
            w.part = "whisker"; w.rod([c + f * 160 + s * m * (32 + 22 * i) + u * (10 * j + 4 * i * j) for i in range(6)], 10, 10, 22, W.BLUE)
        w.part = "paw"; w.rod([at(600 + 90 * m, -560 - 21 * i, 560 + 13 * i) for i in range(5)], 40, 36, 24, lambda i, *_: W.BLUE if i == 4 else CHEESE)
    T = curve([at(970, -320, 200), at(1010, -120, 160), at(930, 80, 240), at(960, 260, 200), at(880, 420, 120)], 800, 1070, 23); w.part = "tail"; w.rod(list(T), 36, 34, 23, lambda i, *_: W.BLUE if i % 4 == 3 else CHEESE, taper=lambda t: 1.3 - 0.9 * t)


def steps(w):
    for k in range(9):                                                     # eleven steps
        x0 = -900 + 205 * k; y0 = 420 - 170 * k
        for j in range(-8, 9):
            z = 92 * j - 120
            for i in range(3):
                p = at(x0 + 68 * i, y0 - 330, z); w.part = "tread"
                if 560 < np.linalg.norm(p) < 1098 and (p @ N_) < -150:
                    w.plate(p, Y, X, (84, 15, 61), W.BLUE if i == 2 else STEP)
            for i in range(2):
                p = at(x0 + 175, y0 - 372 - 72 * i, z); w.part = "riser"
                if 560 < np.linalg.norm(p) < 1098 and (p @ N_) < -150:
                    w.plate(p, X, Y, (84, 13, 64), STEP)


def build(w):
    rat(w)
    slice_(w)
    steps(w)
    B.first(w, "eye", "whisker", "ear", "muzzle", "head", "paw", "tail", "rat", "salami", "crust", "drip", "cheese", "tread", "riser")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "rat": {"pos": at(420, -260, 1110).tolist(), "target": at(620, -460, 480).tolist(), "fov": 78},
    "top": {"pos": at(-620, 760, 760).tolist(), "target": at(-300, 300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
