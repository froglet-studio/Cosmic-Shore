"""A small bird on the shoulder of a milk bottle, with its head through the foil and the core for the cream.

It isn't sorry. Next door's have been done as well.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "milkbottle"
SEED = 1301
NAME = "They Have Been at the Cream Again"
DESCRIPTION = "The milk came before it was light and it was left on the step, and the cream was at the top. One of them found out in 1921. It went through the lid and had a drink, and the one next to it was watching. By the war they were doing it all over the country, and nobody had taught them, except each other. Some of them used to follow the cart. People put a stone on top, and a yoghurt pot, and they learned those too. Then the milk stopped coming to the door. They've probably forgotten by now."
PARTS = {"nucleus": "Itsaysdrycleanonly", "membrane": "Vineyard", "cytoplasm": ("Castaway", "even"), "sky": "Cupcakes"}
ORIGIN = {
    "maker": "a living blue tit on a doorstep on a cold morning",
    "today": "a creature that learns something by watching next door",
    "needs": "something good left out where anybody can get it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, STEP, BIRD = W.TEAMS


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


AX = np.array([0.0, 1.0, 0.0])


def bottle(w):
    """The bottle stands round the core, which is where the cream is, and it is cut away in front."""
    prof = [(-900, 455), (-860, 500), (-560, 505), (-250, 505), (0, 505), (210, 505), (360, 470), (480, 350), (580, 240), (680, 205), (760, 205)]
    ys = [p[0] for p in prof]; rs = [p[1] for p in prof]; y = -900
    while y < 770:
        r = float(np.interp(y, ys, rs)); k = max(12, int(math.tau * r / 64)); milk = y < 330
        for q in range(k):
            a = (q + 0.5 * (int(y / 50) % 2)) / k * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = o * r + Y * y
            if not 474 < np.linalg.norm(p) < 1130 or (o @ Z > 0.45 and -390 < y < 520 and abs(o @ X) < 0.80):
                continue
            w.part = "glass"; edge = y > 700 or y < -850 or q % 9 == 0
            w.plate(p, o, Y, (30, 18, 44 if milk else 40), W.BLUE if edge else GLASS)
        y += 50
    for q in range(26):                                                    # foil: crimped, and torn open on top
        a = q / 26 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "foil"
        for h in range(2):
            w.plate(o * (244 + 12 * (q % 2)) + Y * (704 + 44 * h), o, Y, (27, 18, 42), W.BLUE if q % 2 else STEP)
        if q % 13 not in (2, 3, 4):
            w.plate(o * 200 + Y * (790 + 12 * math.sin(q * 2.0)), Y, o, (24, 16, 60), STEP if q % 2 else W.BLUE)
        else:
            w.plate(o * 238 + Y * (830), W.unit(o + Y * 0.3), Y, (24, 16, 50), STEP)


def bird(w):
    P = curve([at(700, 560, -90), at(610, 740, -50), at(450, 870, 10), at(250, 920, 70)], 640, 985, 26); n = len(P)
    b = B.Body(B.path(P), [(0, 84), (0.40, 170), (0.75, 166), (1, 122)], [(0, 78), (0.40, 164), (0.75, 160), (1, 120)], back=W.unit(at(0.5, 1, 0)))
    skin(w, b, n, 36, 30, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.9 else GLASS if abs(f) > 1.5 and (i + q) % 5 == 0 else W.BLUE if (2 * i + 3 * q) % 13 == 0 else BIRD))
    c = at(90, 930, 130); f = W.unit(at(-0.62, -0.72, 0.30)); u = W.unit(at(-0.70, 0.70, 0.12)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (152, 148, 152), 300, (36, 28, 36), lambda q, d: GLASS if d[1] > 0.62 else W.BLUE if d[1] > 0.38 or abs(d[1] - 0.02) < 0.13 else BIRD)      # its cap, and the line through its eye
    for i in range(4):
        w.part = "bill"
        w.plate(hold(c + f * (156 + 24 * i), 474, 1140), u, f, (56 - 11 * i, 50 - 9 * i, 24), STEP)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.86 + f * 0.50 + u * 0.05); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 146, 474, 1140), (a_, b_, n_), (38, 38, 26), 18, (23, 20, 23), STEP)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 148 + (a_ * math.cos(t) + b_ * math.sin(t)) * 58, 474, 1140), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (18, 18, 36), W.BLUE)
        for j in range(9):                                                 # wings half open, to stay on
            q0 = b.at(0.78 - 0.05 * j, m * 1.05, 34); g = W.unit(at(0.72 - 0.03 * j, 0.42 - 0.16 * j, 0.45 * m)); L = 11 - abs(j - 3); w.part = "wing"
            w.rod([hold(q0 + g * (14 + 28 * i), 480, 1138) for i in range(L)], 30, 22, 28, lambda i, *_, L=L: W.BLUE if i in (2, L - 1) else BIRD, normal=W.unit(at(0.3, 0.9, 0.1 * m)))
        K = [b.at(0.55, m * 2.3, 0), at(400, 660, 80 * m + 10), at(350, 560, 70 * m + 10)]; w.part = "leg"
        w.rod([hold(p, 500, 1130) for p in W.resample(np.array(K), 25)], 21, 22, 25, lambda i, *_: W.BLUE if i % 4 == 3 else STEP)
    for j in range(5):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.75, -0.62, 0.12 * (j - 2))) * (24 + 29 * i) + Z * 18 * (j - 2), 560, 1140) for i in range(8)], 26, 15, 29, lambda i, *_: W.BLUE if i == 7 else GLASS, normal=W.unit(at(0.6, 0.8, 0)))


def step(w):
    for i in range(-16, 17):                                               # the doorstep, scrubbed
        for j in range(-16, 17):
            x, z = 64 * i, 64 * j; p = at(x, -932, z); r = math.hypot(x, z)
            if np.linalg.norm(p) > 1135:
                continue
            w.part = "step"
            w.plate(p, Y, X, (59, 30, 59), W.BLUE if (i * 3 + j * 5) % 13 == 0 else STEP)
    for q, (x, z, h) in enumerate(((-830, -120, 1), (-700, -480, 0), (800, -330, 2))):        # next door's
        for k_ in range(13):
            y = -560 + 46 * k_; r = 118 if k_ < 7 else max(48, 118 - 24 * (k_ - 6)); m = max(6, int(math.tau * r / 50))
            for t in range(m):
                a = (t + 0.5 * (k_ % 2)) / m * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, y, z) + o * r; w.part = "nextdoor"
                if 640 < np.linalg.norm(p) < 1135:
                    w.plate(p, o, Y, (23, 17, 41), STEP if k_ == 12 else W.BLUE if t == 0 else GLASS)
        for i in range(-3, 4):
            for j in range(-3, 4):
                p = at(x + 46 * i, -612, z + 46 * j); w.part = "nextstep"
                if 640 < np.linalg.norm(p) < 1135:
                    w.plate(p, Y, X, (42, 26, 42), STEP)


def build(w):
    bird(w)
    bottle(w)
    step(w)
    B.first(w, "eye", "ring", "bill", "head", "leg", "tail", "wing", "body", "foil", "glass", "nextdoor", "nextstep", "step")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 960, 860).tolist(), "target": at(240, 860, 80).tolist(), "fov": 88},
    "inside": {"pos": at(0, 0, 1080).tolist(), "target": at(0, -120, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 100, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Rose", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
