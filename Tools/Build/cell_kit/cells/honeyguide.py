"""A honeyguide on a branch looking back over its shoulder, and the core in the wild comb that it has brought somebody to see.

Nobody trained it. Nobody has ever kept one.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "honeyguide"
SEED = 1308
NAME = "This Way, Do Keep Up"
DESCRIPTION = "It knows where the bees are, but it can't get in. You can get in, but you don't know where the bees are. So you go out and call it, a sort of purr and then a hum, the way that your father did, and it comes. It goes on to the next tree and looks back to see if you're coming. It does that for about a mile. When you've smoked them out and had the honey you leave it the wax, on a clean leaf. You have to leave it something. Everybody knows somebody who didn't."
SUBJECT = "A greater honeyguide, a wild bird that leads honey hunters to bees' nests, Hadza and Yao people, honeycomb and beeswax."
PARTS = {"nucleus": "Hesstillinit", "membrane": "Beehivecut", "cytoplasm": ("Bee", "even"), "sky": "Skeps"}
ORIGIN = {
    "maker": "living bees with a comb in the open air",
    "today": "a creature that shows you the way to a thing it can't open",
    "needs": "a call that a creature will come to",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COMB, BRANCH, BIRD = W.TEAMS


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


def bough(w):
    A = curve([at(1060, 330, -120), at(820, 560, -90), at(480, 720, -40), at(120, 800, -20), at(-260, 780, 0), at(-640, 700, 40), at(-930, 480, 100)], 660, 1100, 29); n = len(A)
    b = B.Body(B.path(A), [(0, 120), (0.5, 92), (1, 40)], [(0, 116), (0.5, 90), (1, 40)], back=Y)
    skin(w, b, n, 40, 18, lambda s, f, i, q: ("bark", W.BLUE if (3 * i + 5 * q) % 14 == 0 else BRANCH))
    for j, (s, d, L) in enumerate(((0.05, (0.5, 1, 0.5), 7), (0.22, (0.1, 1, -0.6), 8), (0.40, (0.3, 0.9, 0.7), 7), (0.92, (-0.7, 0.4, 0.5), 7), (0.97, (-0.8, -0.5, 0), 8))):
        g = W.unit(at(*d)); p = A[int(s * (n - 1))]; Q = [hold(p + g * (110 + 31 * i), 500, 1120) for i in range(L)]; w.part = "twig"
        w.rod(Q, 26, 26, 31, lambda i, *_: BRANCH, taper=lambda t: 1.1 - 0.5 * t)
        for k in range(9):
            q = Q[min(L - 1, 1 + k * L // 9)]; t = k * 2.4; e = W.unit(g * 0.4 + np.cross(g, Z) * math.cos(t) + Z * math.sin(t)); w.part = "leaf"
            for i in range(4):
                w.plate(hold(q + e * (34 + 27 * i), 480, 1150), W.unit(np.cross(e, X) + Y * 0.3), e, ([26, 46, 42, 20][i], 18, 26), W.BLUE if i == 3 else BRANCH)


def combs(w):
    R = 62
    for k, (z, big) in enumerate(((30, 1.0), (-300, 0.86))):               # two wild combs hung from the bough, and the core pushed through the front one
        for i in range(-9, 10):
            for j in range(-10, 8):
                x, y = R * 1.80 * (i + 0.5 * (j % 2)), R * 1.56 * j; r = math.hypot(x, y); a = math.atan2(y, x)
                lim = big * (800 + 50 * math.sin(3 * a + k) - 60 * math.sin(a)); c = at(x, y, z)
                if r < 480 or r > lim or y > 690 - 0.25 * abs(x) or np.linalg.norm(c) > 1080:
                    continue
                full = r > 640 and (i * 5 + j * 3) % 7 < 5
                for q in range(6):                                         # six walls, each of them shared with somebody
                    t = q / 6 * math.tau; e = at(math.cos(t), math.sin(t), 0)
                    x2, y2 = x + R * 1.80 * math.cos(t), y + R * 1.80 * math.sin(t); r2 = math.hypot(x2, y2)
                    if q > 2 and 480 <= r2 <= big * (800 + 50 * math.sin(3 * math.atan2(y2, x2) + k) - 60 * math.sin(math.atan2(y2, x2))) and y2 <= 690 - 0.25 * abs(x2):
                        continue
                    w.part = "cell"
                    w.plate(c + e * R * 0.90, e, at(-math.sin(t), math.cos(t), 0), (66, 15, R * 0.86), W.BLUE if q == 0 and j % 3 == 0 else COMB)
                if full:
                    w.part = "honey"
                    w.plate(c - Z * 4, Z, X, (62, 24, 62), W.BLUE if (i + j) % 5 == 0 else BIRD)


def drips(w):
    for q in range(13):                                                    # it is running out of the bottom
        x = -480 + 80 * q; y0 = -math.sqrt(max(0, 850 ** 2 - x * x)); L = 2 + (q * 5) % 7; w.part = "drip"
        Q = [at(x, y0 - 40 - 29 * i, 30) for i in range(L)]; Q = [p for p in Q if 480 < np.linalg.norm(p) < 1120]
        if len(Q) > 1:
            w.rod(Q, 20, 20, 29, lambda i, *_: BIRD)
            w.part = "drop"
            ball(w, hold(Q[-1] - Y * 44, 480, 1130), (X, Y, Z), (30, 36, 30), 14, (22, 20, 22), lambda i, d: W.BLUE if i % 5 == 0 else BIRD)


def bee(w, p, g, k=1.0):
    g = W.unit(g); s = W.unit(np.cross(Y, g)); u = np.cross(g, s)
    for i in range(6):
        for m in range(6):
            t = m / 6 * math.tau; e = s * math.cos(t) + u * math.sin(t); r = [18, 30, 34, 32, 26, 14][i] * k; w.part = "bee"
            w.plate(hold(p + g * (24 * (2.5 - i)) * k + e * r, 470, 1150), e, g, (r * 0.95, 17, 21), COMB if i % 2 else W.BLUE)
    for m in (-1, 1):
        w.part = "beewing"
        for i in range(3):
            w.plate(hold(p + u * 40 * k + W.unit(s * m + u * 0.7 - g * 0.3) * (24 + 29 * i) * k, 470, 1160), W.unit(u - s * m * 0.7), s * m, (28 + 6 * (i == 1), 14, 27), W.BLUE)


def bird(w):
    A = curve([at(-1060, 20, 60), at(-900, 40, 270), at(-660, 10, 470), at(-400, -40, 640)], 660, 1090, 28)
    skin(w, B.Body(B.path(A), [(0, 60), (1, 34)], [(0, 60), (1, 34)], back=Y), len(A), 30, 17, lambda s, f, i, q: ("perch", W.BLUE if (3 * i + 5 * q) % 14 == 0 else BRANCH))
    P = curve([at(-800, 60, 330), at(-770, 190, 400), at(-720, 330, 450), at(-660, 450, 470)], 600, 1080, 24); n = len(P)
    b = B.Body(B.path(P), [(0, 60), (0.30, 142), (0.70, 150), (1, 112)], [(0, 58), (0.30, 132), (0.70, 140), (1, 106)], back=W.unit(at(-1, 0.4, -0.1)))
    skin(w, b, n, 32, 17, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 0.62 and (i + q) % 3 else BIRD))
    c = at(-620, 565, 480); f = W.unit(at(0.80, 0.04, 0.60)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"      # looking back
    ball(w, c, (s, u, f), (126, 120, 132), 230, (31, 21, 31), lambda q, d: W.BLUE if d[1] < -0.55 else BIRD)
    for i in range(5):
        h = 1 - i / 6; w.part = "bill"
        for m in (-1, 1):
            w.plate(hold(c + f * (130 + 24 * i) + u * m * (18 * h + 5 + 1.5 * i), 474, 1150), u * m, f, (52 * h, 22, 23), COMB)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.55 + u * 0.20); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 123, 474, 1150), (a_, b_, n_), (32, 32, 20), 15, (21, 20, 21), COMB)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 127 + (a_ * math.cos(t) + b_ * math.sin(t)) * 50, 474, 1152), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (15, 18, 28), W.BLUE)
        for row in range(2):
            for j in range(7 - row):
                q0 = b.at(0.80 - 0.07 * j, m * (0.95 + 0.3 * row), 26); g = W.unit(at(-0.22, -0.95, 0.10 * m)); L = [10, 5][row]; w.part = "wing"
                w.rod([hold(q0 + g * (8 + 27 * i), 500, 1145) for i in range(L)], 28, 15, 27, lambda i, *_, L=L: W.BLUE if i == L - 1 else BIRD, normal=W.unit(at(-0.5, 0.1, 0.8 * m)))
        w.part = "leg"
        w.rod([hold(at(-700 + 46 * m, 190 - 27 * i, 520), 480, 1130) for i in range(6)], 20, 22, 26, COMB)
    for j in range(5):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(-0.25, -0.95, 0) + (at(0.75, 0, 0.6) * 0.16 * (j - 2))) * (16 + 28 * i) + W.unit(at(0.75, 0, 0.6)) * 24 * (j - 2), 500, 1140) for i in range(10)], 28, 15, 28, lambda i, *_, j=j: W.BLUE if j in (0, 4) or i == 9 else BIRD, normal=W.unit(at(-0.6, 0, 0.8)))


def build(w):
    bird(w)
    bough(w)
    combs(w)
    drips(w)
    for q in range(15):
        a = q * W.GOLDEN + 0.4; r = 820 + 190 * ((q * 0.7549) % 1); z = -300 + 860 * ((q * 0.5698) % 1); p = at(r * math.cos(a), r * 0.85 * math.sin(a), z)
        if 640 < np.linalg.norm(p) < 1100 and not (p[0] < -350 and p[2] > 0):
            bee(w, p, at(-math.sin(a), math.cos(a), 0.3), 1.15)
    B.first(w, "eye", "ring", "bill", "head", "leg", "tail", "wing", "body", "perch", "bark", "twig", "leaf", "bee", "beewing", "honey", "drop", "drip", "cell")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(140, 620, 1060).tolist(), "target": at(-600, 420, 440).tolist(), "fov": 84},
    "comb": {"pos": at(760, -560, 760).tolist(), "target": at(200, -300, 0).tolist(), "fov": 96},
    "behind": {"pos": at(420, 300, -1040).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Charge"), ("Butterfly", "Time"), ("Beetle", "Mass"), ("Weaver", "Space"))]
HIVES = []
