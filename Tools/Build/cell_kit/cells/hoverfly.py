"""A hoverfly standing perfectly still in the air over a daisy, with the core for the middle of the daisy.

It has never stung anybody. It would like you to go on wondering.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "hoverfly"
SEED = 1225
NAME = "It Is Not a Wasp"
DESCRIPTION = "It has the stripes and the waist and the bad reputation, and it has no sting at all. What it does have is the best flying anybody has ever done. It can stand still in the air, and go backwards, and be somewhere else without having been in between, and it does all that with two wings where a wasp needs four, and two small knobs on sticks that tell it which way is up. Come up over the petals, round the core, between the feet, and through a wing, which is going too fast to be in the way."
PARTS = {"nucleus": "Holdmyscarf", "membrane": "Dandelions", "cytoplasm": ("Daisychain", "even"), "sky": "Theywillallwantone"}
ORIGIN = {
    "maker": "a living hoverfly in a meadow",
    "today": "a creature is as dangerous as it looks",
    "needs": "a harmless creature that wears the coat of a dangerous one",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PETAL, DARK, GOLD = W.TEAMS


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


F = W.unit(at(0.62, -0.10, 0.78)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
O = at(30, 665, 400)


def on(s, v, f):
    """A place on the fly, by its own right, up and forward."""
    return O + S * s + V * v + F * f


N = W.unit(Y * 0.62 + Z * 0.78)                                         # the way the flower faces
M = W.unit(np.cross(X, N))


def daisy(w):
    for row, (n, lift, L0, L1, off) in enumerate(((17, 0.02, 500, 1105, 0.0), (17, -0.30, 520, 1085, 0.5))):
        for q in range(n):
            a = (q + off) / n * math.tau; o = X * math.cos(a) + M * math.sin(a); s = np.cross(N, o)
            Q = curve([o * r + N * (-120 + lift * (r - 400) - 0.00050 * (r - 480) ** 2 + 70 * math.sin(math.pi * (r - 480) / 640)) for r in np.linspace(L0, L1, 6)], 470, 1118, 42)
            for j, (b, c) in enumerate(zip(Q, Q[1:])):
                t = j / max(1, len(Q) - 2); wide = 190 * math.sin(math.pi * (0.16 + 0.70 * t)) ** 0.7; g = W.unit(c - b)
                for e in (-1, 0, 1):
                    w.part = "petal"
                    w.plate((b + c) / 2 + s * e * wide / 3 + N * -7 * abs(e), W.unit(np.cross(s, g) + s * e * 0.18), g, (wide / 3 * 0.88, 9, 37), W.BLUE if e == 0 and j % 3 == 1 else PETAL)
    for k in range(3):                                                     # the green cup and the stalk
        for q in range(18):
            a = (q + 0.5 * k) / 18 * math.tau; o = X * math.cos(a) + M * math.sin(a); d = W.unit(-N * (0.55 + 0.17 * k) + o * (0.84 - 0.20 * k)); w.part = "cup"
            w.plate(d * 486, d, W.unit(np.cross(np.cross(d, N), d)), (math.tau * 486 * abs(math.hypot(d @ X, d @ M)) / 18 * 0.84, 24, 84), W.BLUE if q % 6 == 0 else DARK)
    P = curve([-N * 500, -N * 700 - Y * 90, -N * 680 - Y * 500, -N * 560 - Y * 760], 480, 1100, 40)
    skin(w, B.Body(B.path(P), [(0, 84), (1, 66)], [(0, 84), (1, 66)], back=X), len(P), 38, 26, lambda s, f, i, q: ("stalk", W.BLUE if i % 4 == 3 else DARK))


def fly(w):
    rad = (150, 140, 165); w.part = "chest"
    ball(w, O, (S, V, F), rad, 210, (40, 26, 40), lambda q, d: W.BLUE if q % 8 == 0 else GOLD if d[1] > 0.62 and d[2] < -0.3 else DARK, keep=lambda d: np.linalg.norm(on(d[0] * 150, d[1] * 140, d[2] * 165)) < 1126)
    P = curve([on(0, 10, -150), on(0, 30, -300), on(0, 0, -470), on(0, -90, -640), on(0, -170, -720)], 500, 1090, 34)
    skin(w, B.Body(B.path(P), [(0, 74), (0.15, 150), (0.5, 192), (0.8, 140), (1, 34)], [(0, 62), (0.15, 92), (0.5, 112), (0.8, 92), (1, 28)], back=V), len(P), 40, 26, lambda s, f, i, q: ("tail", DARK if i % 6 in (0, 1, 2) else GOLD))
    c = on(0, 0, 238)
    for m in (-1, 1):                                                      # eyes that meet at the top and leave no room for anything else
        e = c + S * m * 84 + V * 22; w.part = "eye"
        ball(w, e, (S, V, F), (104, 122, 92), 130, (30, 24, 30), lambda q, d: W.BLUE if abs(d[1] - 0.1) < 0.08 else GOLD, keep=lambda d: d[0] * m > -0.55 and np.linalg.norm(e + S * d[0] * 104 + V * d[1] * 122 + F * d[2] * 92) < 1130)
        for j in range(3):
            w.part = "feeler"
            w.plate(hold(c + S * m * (16 + 10 * j) - V * (36 + 3 * j) + F * (104 + 30 * j), 480, 1132), S, F, (30, 24, 28), DARK)
        for k, (f, r) in enumerate(((90, 0.5), (0, 0.0), (-90, -0.6))):     # six feet, hanging
            Q = curve([on(m * 80, -110, f), on(m * 190, -170, f + 60 * r), on(m * 230, -270, f + 110 * r), on(m * 180, -340, f + 170 * r)], 474, 1100, 30); w.part = "leg"
            w.rod(Q, 28, 26, 27, lambda j, *_: W.BLUE if j % 4 == 3 else GOLD if j % 4 == 1 else DARK)
        w.part = "knob"                                                    # the two small knobs
        w.rod([on(m * (140 + 26 * j), 20, -120 - 8 * j) for j in range(4)], 18, 18, 24, W.BLUE)
        w.plate(hold(on(m * 258, 20, -156), 480, 1130), S, V, (46, 46, 46), GOLD)
        for k in range(7):                                                 # a wing in seven places at once
            a = 0.62 - 0.21 * k; g = W.unit(S * m * math.cos(a) + V * math.sin(a) - F * 0.20); n = W.unit(np.cross(g, F)); b = on(m * 128, 90, 10); fr = np.cross(n, g)
            for j in range(15):
                r = 40 + 38 * j; wd = 150 * math.sin(math.pi * (j + 1.6) / 17) ** 0.6
                for e in ((-1, 1) if k in (0, 3, 6) else (-1,)):            # its two edges, and only the front one in between
                    p = b + g * r + fr * e * wd / 2
                    if 480 < np.linalg.norm(p) < 1128:
                        w.part = "wing"
                        w.plate(p, n, g, (20 if e < 0 else 17, 17, 32), W.BLUE if (j + k) % 3 else PETAL)


def meadow(w):
    for q in range(120):
        a = q * W.GOLDEN; r = 0.80 * math.sqrt((q * 0.7549) % 1) + 0.10; d = at(math.cos(a) * r, -math.sqrt(max(0, 1 - r * r)), math.sin(a) * r); h = 4 + int(6 * ((q * 0.5698) % 1))
        w.part = "grass"
        w.rod([hold(d * 1095 + W.unit(at(0.22 * math.sin(q), 1, 0.22 * math.cos(1.7 * q))) * 40 * j, 700, 1125) for j in range(h)], 30, 13, 38, lambda j, *_: W.BLUE if j == h - 2 else DARK)


def build(w):
    fly(w)
    daisy(w)
    meadow(w)
    B.first(w, "eye", "feeler", "knob", "leg", "chest", "tail", "wing", "petal", "cup", "stalk", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "fly": {"pos": at(760, 560, 900).tolist(), "target": at(20, 640, 330).tolist(), "fov": 92},
    "under": {"pos": at(-620, -60, 920).tolist(), "target": at(40, 520, 120).tolist(), "fov": 108},
    "above": {"pos": at(-420, 960, 420).tolist(), "target": at(20, 300, 60).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Haircap", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Ladybird", "Mass"), ("Moth", "Charge"), ("Wasp", "Time"), ("Dragonfly", "Space"))]
HIVES = []
