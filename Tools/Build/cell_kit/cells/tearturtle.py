"""A river turtle out in the sun with the core in the crook of its neck, and butterflies on its face, drinking its tears.

It can't get at its own eyes. It lets them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tearturtle"
SEED = 1284
NAME = "They Only Come for the Salt"
DESCRIPTION = "There is no salt here. The sea is two thousand miles off and the rain has had all the rest of it. But a turtle has some, and it keeps it in its eyes. So when it climbs out on a log to get warm they come down out of the trees, yellow and orange, and sit all over its face, and drink. It can't see a thing. It puts up with it for an hour or so. Then it gets back in, and everybody has to go and find another one."
PARTS = {"nucleus": "Hangingten", "membrane": "Reefwall", "cytoplasm": ("Firstswim", "even"), "sky": "Upwelling"}
ORIGIN = {
    "maker": "a living river turtle on a log, in company",
    "today": "a creature that has something everybody wants, and doesn't mind",
    "needs": "butterflies that go where the salt is",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHELL, LOG, WING = W.TEAMS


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


def turtle(w):
    c0 = at(330, -670, -40); ux = W.unit(at(0.86, -0.34, 0.0)); uy = W.unit(at(0.34, 0.86, 0.30)); uy = W.unit(uy - ux * (uy @ ux)); uz = np.cross(ux, uy)      # the shell, tipped up at the front
    for r in range(11):
        v = (r + 0.5) / 11 * math.pi / 2; k = max(6, int(52 * math.sin(v)))
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; e = at(math.sin(v) * math.cos(a), math.cos(v), math.sin(v) * math.sin(a)); L = lambda d: ux * d[0] * 470 + uy * d[1] * 290 + uz * d[2] * 370
            p = c0 + L(e); n_ = W.unit(ux * e[0] / 470 + uy * e[1] / 290 + uz * e[2] / 370); g = W.unit(np.cross(n_, ux * -math.sin(a) + uz * math.cos(a)))
            if not 440 < np.linalg.norm(p) < 1120:
                continue
            seam = (q * 13 // k) != ((q + 1) * 13 // k) or r in (2, 6); w.part = "shell"
            w.plate(p, n_, g, (48, 26 if not seam else 18, 44), W.BLUE if seam else SHELL)
    for q in range(56):                                                    # its rim, with a yellow line
        a = q / 56 * math.tau; d = ux * math.cos(a) * 500 + uz * math.sin(a) * 400; w.part = "rim"
        w.plate(hold(c0 + d - uy * 12, 474, 1135), W.unit(d * 0.6 + uy * 200), W.unit(np.cross(d, uy)), (48, 26, 40), WING if q % 3 == 0 else SHELL)
    N = curve([c0 - ux * 400 - uy * 10, at(-330, -520, 60), at(-600, -330, 120), at(-660, 0, 170), at(-560, 300, 220), at(-440, 480, 280)], 560, 1040, 28); k = len(N)      # a good deal of neck
    skin(w, B.Body(B.path(N), [(0, 150), (0.4, 112), (1, 92)], [(0, 130), (0.4, 104), (1, 88)], back=-X), k, 34, 19, lambda s, f, i, q: ("neck", W.BLUE if q % 4 == 0 else WING if q % 4 == 2 and i % 3 else SHELL))      # striped the long way
    c = at(-330, 620, 340); f = W.unit(at(0.74, 0.12, 0.66)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (136, 122, 190), 280, (38, 24, 38), lambda q, d: WING if abs(d[1] + 0.05) < 0.13 and d[2] < 0.5 else W.BLUE if q % 10 == 0 else SHELL)
    for i in range(9):                                                     # a mouth that turns up at the ends, though it doesn't mean anything by it
        a = (i - 4) * 0.36; w.part = "mouth"
        w.plate(hold(c + W.unit(s * math.sin(a) + f * math.cos(a) * 1.0) * 1 + s * math.sin(a) * 134 + f * math.cos(a) * 192 - u * (42 - 5 * abs(i - 4)), 474, 1145), W.unit(s * math.sin(a) + f * math.cos(a)), u, (44, 24, 18), W.BLUE)
    eyes = []
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.48 + u * 0.34); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"; e = c + n_ * 140
        ball(w, hold(e, 474, 1140), (a_, b_, n_), (46, 44, 28), 24, (27, 20, 27), LOG)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "lid"
            w.plate(hold(e + (a_ * math.cos(t) + b_ * math.sin(t)) * 66, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (32, 24, 20), W.BLUE)
        eyes.append((e, n_, a_, b_))
        F = curve([c0 - ux * 190 + uz * m * 250, at(-60, -760, 330 * m), at(-240, -790, 400 * m)], 560, 1090, 28); k = len(F)
        skin(w, B.Body(B.path(F), [(0, 100), (1, 62)], [(0, 80), (1, 40)], back=Y), k, 34, 19, lambda s_, f_, i, q: ("leg", W.BLUE if q % 4 == 0 else SHELL))
        for d in range(5):
            w.part = "claw"
            w.rod([hold(F[-1] + W.unit(at(-0.9, -0.12, 0.22 * (d - 2))) * (30 + 24 * j), 560, 1130) for j in range(3)], 22, 22, 23, lambda j, *_: LOG if j == 2 else SHELL)
    return c, (s, u, f), eyes


def flutter(w, o, n_, g, L, lift, tag="wing"):
    """One butterfly: o where its feet are, n_ out from what it is on, g the way it faces."""
    n_ = W.unit(n_); g = W.unit(g - n_ * (g @ n_)); e = np.cross(n_, g)
    w.part = tag + "body"
    w.rod([hold(o + n_ * 24 + g * 22 * (j - 2), 474, 1145) for j in range(5)], 17, 19, 22, LOG)
    for m in (-1, 1):
        w.part = tag + "horn"
        w.rod([hold(o + n_ * (30 + 14 * j) + g * (62 + 18 * j) + e * m * (10 + 8 * j), 474, 1150) for j in range(3)], 9, 10, 22, W.BLUE)
        d = W.unit(e * m * math.cos(lift) + n_ * math.sin(lift)); fn = W.unit(np.cross(d, g)); w.part = tag
        for i in range(6):                                                 # four wings, scalloped, and a dark edge
            for j in range(-3, 4):
                x, y = (i + 0.8) / 6.2, j / 3.2; fore = y > 0.02; lim = (0.98 - 0.35 * (y - 0.7) ** 2) if fore else (0.80 - 0.5 * (y + 0.45) ** 2)
                if x > lim or abs(y) > 0.35 + 0.9 * x or (j == 0 and i > 2):
                    continue
                w.plate(hold(o + n_ * 24 + d * L * x + g * L * 0.62 * y, 474, 1145), fn, g, (L * 0.155, 18, L * 0.18), W.BLUE if x > lim - 0.17 else WING)


def company(w, c, F, eyes):
    s, u, f = F
    for e, n_, a_, b_ in eyes:
        flutter(w, e + b_ * 74 + n_ * 14, n_ * 0.6 + b_ * 0.7, -b_ + n_ * 0.2, 170, 0.75)
        flutter(w, e - a_ * 80 + n_ * 8 - b_ * 10, n_ + a_ * -0.4, a_, 150, 0.95)
    flutter(w, c + u * 126 + f * 30, u, f, 190, 0.55)
    flutter(w, c + f * 196 + u * 14, f + u * 0.3, -u, 150, 0.70)
    for q in range(30):                                                    # and more coming down
        a = q * 0.83; t = q / 29; R = 760 + 220 * ((q * 0.7549) % 1); p = at(math.cos(a) * R * 0.98, 640 - 1050 * t + 150 * math.sin(a * 2.3), math.sin(a) * R * 0.75 - 60)
        if np.linalg.norm(p) < 660 or np.linalg.norm(p - c) < 330 or (p[2] > 300 and abs(p[0]) < 620):
            continue
        p = hold(p, 660, 1000); flutter(w, p, at(math.sin(q), 1.1, math.cos(q * 1.7)), c - p, 120 + 30 * (q % 3), 0.25 + 0.3 * (q % 4), "far")


def log(w):
    A = curve([at(-960, -600, 60), at(-300, -930, 20), at(360, -980, -40), at(930, -640, -160)], 900, 1010, 34); n = len(A)
    b = B.Body(B.path(A), [(0, 90), (0.5, 128), (1, 90)], [(0, 90), (0.5, 128), (1, 90)], back=Y)
    skin(w, b, n, 38, 20, lambda s, f, i, q: ("log", W.BLUE if q % 5 == 0 else LOG))
    for q, d in enumerate(W.fibonacci(2600)):                              # the river
        if d @ Y > -0.62:
            continue
        r = 1140 - 26 * (1 + math.sin(34 * d[0] + 9 * d[2])) ; w.part = "river"
        w.plate(d * r, -d, W.unit(np.cross(d, Z)), (56, 16, 50), W.BLUE if math.sin(34 * d[0] + 9 * d[2]) > 0.72 else LOG)


def build(w):
    c, F, eyes = turtle(w)
    company(w, c, F, eyes)
    log(w)
    B.first(w, "eye", "wingbody", "winghorn", "wing", "lid", "mouth", "head", "farbody", "farhorn", "far", "neck", "claw", "leg", "rim", "shell", "log", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(360, 760, 1000).tolist(), "target": at(-280, 640, 340).tolist(), "fov": 84},
    "shell": {"pos": at(900, -260, 860).tolist(), "target": at(300, -560, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-460, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Alucita", "Time"), ("MoonMoth", "Charge"), ("Tadpole", "Space"))]
HIVES = []
