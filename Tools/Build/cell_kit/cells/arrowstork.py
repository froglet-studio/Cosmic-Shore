"""A stork home on its chimney with a spear through its neck, and the core under its wing.

The spear was from somewhere a very long way off, which was the whole answer.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "arrowstork"
SEED = 1307
NAME = "So That Is Where They Go"
DESCRIPTION = "Every autumn the storks went, and nobody knew where. Some said to the bottom of the pond. Somebody had written a book which said the moon. Then in the spring of 1822 one came home to its chimney with a spear through its neck, as long as it was, and it did not seem to mind. It was not a spear from round here. They had to ask all over before they found somebody who knew the wood, and it was from the middle of Africa. So that is where they go."
SUBJECT = "The Pfeilstorch, arrow stork, a white stork shot with an African spear that proved bird migration, Klutz, Germany, 1822."
PARTS = {"nucleus": "Dotheycomeinones", "membrane": "Hehasnotsaid", "cytoplasm": ("Volley", "streams"), "sky": "Fromtheroof"}
ORIGIN = {
    "maker": "living storks that come back to a chimney",
    "today": "a creature that goes away for half a round and comes back with something from there",
    "needs": "a far place that only one creature knows",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SPEAR, NEST, STORK = W.TEAMS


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


def polar(d, r, z=0):
    """Round the core by degrees, a little nearer to whoever is looking."""
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 170)


def stork(w):
    P = curve([polar(14, 900, -40), polar(32, 800, -20), polar(54, 745, 0), polar(78, 745, 0), polar(98, 780, 20)], 640, 1000, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 54), (0.22, 150), (0.55, 205), (0.85, 165), (1, 92)], [(0, 50), (0.22, 140), (0.55, 185), (0.85, 150), (1, 90)], back=W.unit(at(0.7, 1, 0)))
    skin(w, b, n, 38, 19, lambda s, f, i, q: ("body", W.BLUE if (2 * i + 3 * q) % 5 < 2 else STORK))
    N = curve([polar(96, 770, 20), polar(108, 880, 30), polar(122, 905, 50), polar(136, 830, 70), polar(148, 800, 90)], 640, 1080, 25); k = len(N); w.part = "neck"
    nb = B.Body(B.path(N), [(0, 92), (0.35, 66), (1, 60)], [(0, 90), (0.35, 64), (1, 58)], back=W.unit(at(-0.5, 1, 0)))
    skin(w, nb, k, 30, 17, lambda s, f, i, q: ("neck", W.BLUE if i % 4 == 0 else STORK))
    c = polar(155, 815, 110); f = W.unit(at(-0.10, -0.94, 0.30)); u = W.unit(at(-1, 0.1, 0.1)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (92, 92, 112), 130, (31, 22, 31), lambda q, d: W.BLUE if q % 7 == 0 else STORK)
    for i in range(17):                                                    # a bill as long as the neck
        h = 1 - i / 19; w.part = "bill"
        for m in (-1, 1):
            w.plate(hold(c + f * (112 + 27 * i) + u * m * (22 * h + 3), 474, 1140), u * m, f, (44 * h + 9, 22, 26), W.BLUE if i % 5 == 4 else SPEAR)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.95 + f * 0.25); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 92 + f * 16, 474, 1140), (a_, b_, n_), (27, 27, 18), 12, (21, 20, 21), NEST)
        for q in range(9):
            t = q / 9 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 98 + f * 16 + (a_ * math.cos(t) + b_ * math.sin(t)) * 43, 474, 1142), n_, W.unit(-a_ * math.sin(t) + b_ * math.cos(t)), (15, 18, 27), W.BLUE)
        for row in range(2):                                               # the wing, folded, with black ends to it
            for j in range(9 - row):
                q0 = b.at(0.84 - 0.072 * j - 0.03 * row, m * (0.78 + 0.40 * row), 34); a = math.radians(-14 - 1.5 * j); L = [13, 6][row]; g = W.unit(at(math.cos(a), math.sin(a) - 0.25, 0.10 * m)); w.part = "wing"
                w.rod([hold(q0 + g * (10 + 32 * i), 500, 1138) for i in range(L)], 34, 15, 32, lambda i, *_, L=L, row=row: SPEAR if row == 0 and i > 7 else W.BLUE if i == L - 1 else STORK, normal=W.unit(at(0.3, 0.4, 0.8 * m)))
        K = [polar(50, 640, 74 * m), at(560, 190, 90 * m), at(575, -40, 96 * m), at(560, -260, 100 * m), at(535, -470, 104 * m)]; w.part = "leg"
        w.rod([hold(p, 500, 1130) for p in W.resample(np.array(K), 28)], 30, 32, 28, lambda i, *_: W.BLUE if i % 6 == 5 else SPEAR)
        w.part = "knee"
        ball(w, at(575, -40, 96 * m), (X, Y, Z), (44, 46, 44), 26, (25, 22, 25), lambda q, d: SPEAR)
        for d in (-0.55, 0, 0.55, math.pi):
            w.part = "toe"
            w.rod([hold(at(535, -496, 104 * m) + at(-math.cos(d), -0.05, math.sin(d)) * (24 + 27 * j), 478, 1130) for j in range(4)], 22, 24, 27, SPEAR)
    for j in range(5):
        w.part = "tail"
        w.rod([hold(P[0] + W.unit(at(0.35, -0.95, 0.14 * (j - 2))) * (10 + 31 * i) + Z * 26 * (j - 2), 560, 1140) for i in range(6)], 34, 16, 31, lambda i, *_: W.BLUE if i == 5 else STORK, normal=W.unit(at(1, 0.4, 0)))


def spear(w):
    p0 = polar(137, 830, 66); g = W.unit(at(-0.80, 0.60, 0.05)); e = W.unit(np.cross(g, Z)); Q = [p0 + g * t for t in np.arange(-900, 600, 30)]
    Q = [q for q in Q if 520 < np.linalg.norm(q) < 1140 and (q - p0) @ g > -330]; w.part = "shaft"
    w.rod(Q, 34, 34, 30, lambda i, *_: W.BLUE if i % 9 == 4 else SPEAR)
    tip = Q[-1]
    for i in range(6):                                                     # an iron leaf on the end of it
        h = [46, 74, 78, 62, 40, 18][i]; w.part = "blade"
        for m in (-1, 1):
            w.plate(hold(Q[0] - g * (20 + 27 * i) + e * m * h * 0.5, 440, 1165), np.cross(g, e), g, (h, 22, 26), W.BLUE if m > 0 else SPEAR)
    for i in range(6):
        w.part = "bind"
        for m in (-1, 1):
            w.plate(hold(Q[2 + i] + e * m * 28, 440, 1160), e * m, g, (34, 20, 15), NEST)


def nest(w):
    c = at(250, -640, 0)
    for i in range(300):                                                   # sticks, any way they came
        a = i * W.GOLDEN; r = 200 + 330 * ((i * 0.7549) % 1) ** 0.6; y = -110 + 190 * ((i * 0.5698) % 1); p = c + at(r * 1.15 * math.cos(a), y - 0.25 * (r - 300), r * 0.95 * math.sin(a)); t = a + 1.57 + 0.5 * math.sin(i * 2.1); g = W.unit(at(math.cos(t), 0.30 * math.sin(i * 1.3), math.sin(t)))
        Q = [p + g * 31 * (h - 2) for h in range(3 + i % 3)]; w.part = "stick"
        if all(450 < np.linalg.norm(q) < 1110 for q in Q):
            w.rod(Q, 20, 21, 31, lambda h, *_, i=i: W.BLUE if i % 6 == 0 else NEST)
    for h in range(9):                                                     # and the chimney
        for q in range(-4, 5):
            for m in (-1, 1):
                off = 0.5 * (h % 2); y = -800 - 40 * h; w.part = "brick"
                for p, o in ((at(250 + 62 * (q + off - 0.25), y, 280 * m), Z * m), (at(250 + 282 * m, y, 62 * (q + off - 0.25)), X * m)):
                    if np.linalg.norm(p) < 1140 and abs(p[0] - 250) < 300:
                        w.plate(p, o, Y, (55, 24, 34), W.BLUE if (h * 3 + q) % 7 == 0 else SPEAR)


def roofs(w):
    for cx, cz, W_, a in ((-560, -120, 300, 0.2), (-330, 420, 250, -0.1), (-250, -560, 280, 0.4), (560, -600, 230, 0.1)):
        for m in (-1, 1):
            for i in range(7):
                for j in range(-3, 4):
                    p = at(cx + m * (20 + 33 * i), -650 - 38 * i, cz + 52 * j); w.part = "roof"
                    if 480 < np.linalg.norm(p) < 1120 and abs(p[0] - 250) + abs(p[2]) > 420:
                        w.plate(p, W.unit(at(m * 0.75, 0.66, 0)), Z, (45, 22, 47), W.BLUE if i in (0, 6) else SPEAR)


def build(w):
    stork(w)
    spear(w)
    nest(w)
    roofs(w)
    B.first(w, "eye", "ring", "blade", "shaft", "bind", "bill", "head", "neck", "knee", "toe", "leg", "tail", "wing", "body", "stick", "brick", "roof")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-1000, 620, 560).tolist(), "target": at(-560, 600, 80).tolist(), "fov": 92},
    "nest": {"pos": at(900, -250, 820).tolist(), "target": at(300, -420, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Time"), ("Goose", "Mass"), ("TreeFrog", "Space"), ("Dragonfly", "Charge"))]
HIVES = []
