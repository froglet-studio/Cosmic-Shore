"""A sturgeon going round the core at the bottom of a big river, feeling for it with its whiskers.

The armour is real. The teeth are missing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sturgeon"
SEED = 1323
NAME = "It Was Here Before There Was a River"
DESCRIPTION = "It has five rows of armour down it, and a tail off a shark, and a mouth underneath that comes out like a drawer. It has been swimming up here in the spring since before there were birds. It saw the dinosaurs come and it saw them off. This one is about ninety, and it weighs as much as a piano, and it hasn't got a single tooth. It goes along the bottom with its four whiskers down, very gently, to see if there's a snail. Every so often it jumps right out of the water, all of it. They've been asked why. They have been doing it for so long that it may only be a habit."
SUBJECT = "A sturgeon, Acipenser, an armoured fish with scutes and barbels, feeding on the bottom of a river."
PARTS = {"nucleus": "Snakecharmer", "membrane": "Riverbank", "cytoplasm": ("Bubbles", "even"), "sky": "Trench"}
ORIGIN = {
    "maker": "living sturgeon and a river with a floor to it",
    "today": "a creature that outlives everything else that lives in the round",
    "needs": "a floor that things can be found in by feel",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SCUTE, BED, FISH = W.TEAMS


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
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 120)


def fish(w):
    P = curve([polar(14 - 21.5 * i, [770, 790, 800, 790, 775, 765, 760, 760, 765, 775, 790][i]) for i in range(11)], 600, 1110, 29); n = len(P)     # from its tail, under, and round to its nose
    W_ = [(0, 34), (0.14, 62), (0.40, 118), (0.66, 146), (0.80, 150), (0.88, 124), (0.94, 72), (1, 30)]
    b = B.Body(B.path(P), W_, [(s, 1.05 * v) for s, v in W_], back=Z)
    skin(w, b, n, 36, 12, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 0 or (s > 0.83 and q % 3 == 0) else FISH))
    # `f` runs round the body: work out which way is its back, which points at the core
    def side(s):
        c = P[int(s * (n - 1))]; o = W.unit(-(c - Z * (c @ Z))); g = W.unit(P[min(n - 1, int(s * n) + 2)] - P[max(0, int(s * n) - 2)]); return c, W.unit(o - g * (o @ g)), g
    for row, (a0, k, big) in enumerate(((0.0, 13, 1.25), (1.35, 22, 1.0), (-1.35, 22, 0.8), (2.45, 11, 0.95), (-2.45, 11, 0.8))):       # five rows of it
        for j in range(k):
            s = 0.10 + 0.70 * j / (k - 1); c, up, g = side(s); z = Z - g * (Z @ g); z = W.unit(z - up * (z @ up)); e = up * math.cos(a0) + z * math.sin(a0); r = float(np.interp(s, *zip(*W_))); h = big * (0.55 + 0.75 * math.sin(math.pi * min(1, s * 1.15)))
            t = np.cross(e, g); p0 = c + e * (r + 24); w.part = "scute"
            for m in (-1, 1):
                w.plate(hold(p0 + t * m * 20 * h, 446, 1135), W.unit(e + t * m * 0.8), g, (40 * h, 22, 46 * h), SCUTE)
            w.rod([hold(p0 + e * (22 + 19 * i) * h - g * 9 * i, 446, 1135) for i in range(3)], 24 * h, 26 * h, 22 * h, lambda i, *_: W.BLUE if i == 2 else SCUTE, taper=lambda t_: 1.1 - 0.5 * t_)
    c, up, g = side(0.955); t = np.cross(up, g)
    for j in range(4):                                                     # whiskers, down
        w.part = "whisker"; m = (j - 1.5) / 1.5
        c2, _, _ = side(0.90 + 0.02 * (j % 2))
        w.rod([hold(c2 - up * (70 + 27 * i) + Z * m * 52 + g * (5 * i + 1.3 * i * i), 474, 1140) for i in range(7)], 19, 19, 27, lambda i, *_: W.BLUE if i % 3 == 2 else SCUTE)
    c3, up3, g3 = side(0.86)
    for i in range(4):                                                     # and the drawer
        for q in range(9):
            t_ = q / 9 * math.tau; w.part = "mouth"; r = 34 + 6 * i
            w.plate(hold(c3 - up3 * (126 + 24 * i) + (g3 * math.cos(t_) + Z * math.sin(t_)) * r, 474, 1140), W.unit(g3 * math.cos(t_) + Z * math.sin(t_)), up3, (24, 21, 23), W.BLUE if i % 2 else SCUTE)
    for m in (-1, 1):
        ce, ue, ge = side(0.875); nn = W.unit(Z * m + ue * 0.55); p = ce + nn * 118; a = ge; bb = np.cross(nn, a); w.part = "eye"
        w.plate(hold(p, 474, 1140), nn, a, (28, 24, 28), W.BLUE)
        for q in range(9):
            t_ = q / 9 * math.tau
            w.plate(hold(p + (a * math.cos(t_) + bb * math.sin(t_)) * 36, 474, 1140), nn, -a * math.sin(t_) + bb * math.cos(t_), (17, 22, 23), SCUTE)
        for j in range(8):                                                 # wide flat fins at the front, like a plane
            cf, uf, gf = side(0.74 - 0.012 * j); e = W.unit(Z * m * 0.72 - uf * 0.52 - gf * (0.45 + 0.10 * j)); w.part = "fin"
            w.rod([hold(cf - uf * 80 + Z * m * 90 + e * (20 + 30 * i), 474, 1140) for i in range(10 - j)], 25, 15, 30, lambda i, *_, j=j: W.BLUE if i % 3 == 2 else FISH, normal=W.unit(uf + Z * m * 0.4))
        for j in range(5):
            cf, uf, gf = side(0.34 - 0.012 * j); e = W.unit(Z * m * 0.6 - uf * 0.6 - gf * (0.5 + 0.12 * j)); w.part = "fin"
            w.rod([hold(cf - uf * 60 + Z * m * 60 + e * (20 + 30 * i), 474, 1140) for i in range(6 - j)], 25, 15, 30, lambda i, *_: W.BLUE if i % 3 == 2 else FISH, normal=W.unit(uf + Z * m * 0.4))
    c0, u0, g0 = side(0.01)
    for j in range(9):                                                     # a tail off a shark, the top half much too long
        up_ = j < 6; s = 0.012 + 0.017 * j if up_ else 0.02 + 0.02 * (j - 6); cc, uu, gg = side(s); e = W.unit(-gg * (1.0 if up_ else 0.5) + uu * (0.75 if up_ else -0.9) * 0.9); L = [16, 15, 13, 11, 9, 7, 9, 8, 6][j]; w.part = "tail"
        w.rod([hold(cc + (uu if up_ else -uu) * 44 + e * (12 + 30 * i), 474, 1140) for i in range(L)], 30, 20, 30, lambda i, *_, L=L: W.BLUE if i == L - 1 or i % 4 == 3 else FISH, normal=Z)
    for j in range(6):
        cc, uu, gg = side(0.20 + 0.013 * j); e = W.unit(uu - gg * (0.6 + 0.1 * j)); w.part = "fin"
        w.rod([hold(cc + uu * 70 + e * 30 * i, 446, 1140) for i in range(3 + j)], 25, 17, 30, lambda i, *_: W.BLUE if i % 3 == 2 else FISH, normal=Z)


def river(w):
    for q in range(300):                                                   # round stones at the bottom, all sizes
        a = q * W.GOLDEN; r = 90 + 640 * math.sqrt((q * 0.7549) % 1); k = 0.6 + 0.8 * ((q * 0.5698) % 1); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -1010 + 0.00022 * r * r, z)
        if np.linalg.norm(p) < 1110:
            w.part = "stone"
            w.plate(p, W.unit(at(-0.3 * x / 700 + 0.15 * math.sin(q), 1, -0.3 * z / 700)), at(math.cos(q), 0, math.sin(q)), (66 * k, 30, 58 * k), W.BLUE if q % 6 == 0 else SCUTE if q % 9 == 1 else BED)
    for q in range(34):                                                    # weed, leaning the way the water goes
        a = q * W.GOLDEN; r = 420 + 420 * ((q * 0.7549) % 1); L = 5 + q % 5; x, z = r * math.cos(a), r * math.sin(a) - 200; Q = [at(x - 6 * i - 3.2 * i * i, -930 + 0.00022 * r * r + 29 * i, z + 10 * math.sin(i * 0.9 + q)) for i in range(L)]; Q = [v for v in Q if 560 < np.linalg.norm(v) < 1110]
        if len(Q) > 2:
            w.part = "weed"
            w.rod(Q, 34, 17, 31, lambda i, *_: W.BLUE if i % 4 == 3 else BED)
    for q in range(12):                                                    # snails, hoping
        a = 0.6 + q * W.GOLDEN; r = 200 + 420 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -930, r * math.sin(a)); w.part = "snail"
        for i in range(11):
            t = 0.55 * i; rr = 34 - 2.6 * i
            v = c + at(rr * math.cos(t), 14 + 0.5 * i + rr * math.sin(t), 2.5 * i)
            if np.linalg.norm(v) < 1130:
                w.plate(v, W.unit(at(math.cos(t), math.sin(t), 0.2)), at(-math.sin(t), math.cos(t), 0), (24, 15, 17), W.BLUE if i % 4 == 3 else SCUTE)


def build(w):
    fish(w)
    river(w)
    B.first(w, "eye", "mouth", "whisker", "scute", "fin", "tail", "body", "snail", "stone", "weed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-1010, 160, 560).tolist(), "target": at(-740, 40, 120).tolist(), "fov": 92},
    "line": {"pos": at(520, -380, 1000).tolist(), "target": at(220, -740, 160).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Salamander", "Mass"), ("Minnow", "Time"), ("Caddis", "Charge"), ("Dragonfly", "Space"))]
HIVES = []
