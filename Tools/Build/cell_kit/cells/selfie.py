"""A black macaque holding somebody's camera the right way round for once, with the core for the lens.

The photographer had only put it down for a minute.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "selfie"
SEED = 1292
NAME = "Who Does the Picture Belong To"
DESCRIPTION = "A man went to the jungle to photograph some monkeys and they wouldn't look at him. So he put the camera on its legs and stood back, and somebody else came and had a go. It liked the noise. It liked the face in the glass even better, and it gave it a big smile, and pressed, and pressed. Most of them were of the ground. One of them was the best photograph that anybody has ever taken of a monkey. Then the lawyers came, and they were at it for years."
PARTS = {"nucleus": "Safarijeep", "membrane": "Monkeys", "cytoplasm": ("Tropics", "even"), "sky": "Holdstill"}
ORIGIN = {
    "maker": "a living macaque with something that isn't its own",
    "today": "a creature that is interested in itself",
    "needs": "a thing left lying about that somebody picks up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
JUNGLE, CAMERA, FUR = W.TEAMS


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


def camera(w):
    """A camera as big as a house, front on. The lens is the core."""
    for i in range(-15, 16):
        for j in range(-10, 10):
            x, y = 46 * i, 46 * j + 12; r = math.hypot(x, y)
            if r < 505 or (abs(x) > 640 and (y > 390 or y < -410)):
                continue
            edge = abs(i) == 15 or j in (-10, 9); grip = x > 505; w.part = "front"
            w.plate(at(x, y, 40 + (34 if grip else 0)), Z, X, (42, 22, 42), W.BLUE if edge or (grip and (i + j) % 2) else CAMERA)
    for j in range(-10, 10):                                               # its two ends, and its top and bottom
        for k_ in range(4):
            for m in (-1, 1):
                w.part = "side"
                w.plate(at(m * 716, 46 * j + 12, -8 - 46 * k_), X * m, Y, (42, 22, 42), W.BLUE if k_ == 3 else CAMERA)
    for i in range(-15, 16):
        for k_ in range(4):
            for y, m in ((452, 1), (-474, -1)):
                w.part = "side"
                w.plate(at(46 * i, y, -8 - 46 * k_), Y * m, X, (42, 22, 42), W.BLUE if k_ == 3 else CAMERA)
    for r in range(6):                                                     # the lens barrel, with its numbers
        R = 494 - 3 * r; k = 62
        for q in range(k):
            a = (q + 0.5 * (r % 2)) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "barrel"
            w.plate(o * (R + (12 if r in (2, 3) and q % 2 else 0)) + Z * (74 + 38 * r), o, Z, (34, 22 if r not in (2, 3) else 30, 40), W.BLUE if r in (0, 5) or (r == 4 and q % 5 == 0) else CAMERA)
    for q in range(12):                                                    # the button
        a = q / 12 * math.tau; w.part = "button"
        for h in range(2):
            w.plate(at(590 + 38 * math.cos(a), 482 + 26 * h, -60 + 38 * math.sin(a)), at(math.cos(a), 0, math.sin(a)), Y, (22, 22, 24), W.BLUE if h else CAMERA)
    for m in (-1, 1):                                                      # the strap
        S = curve([at(m * 740, 330, -60), at(m * 850, 60, -20), at(m * 800, -420, 60), at(m * 430, -800, 150), at(m * 60, -860, 190)], 640, 1080, 32); w.part = "strap"
        w.rod(list(S), 52, 16, 32, lambda i, *_: W.BLUE if i % 5 == 4 else CAMERA, normal=lambda p: W.unit(p))


def macaque(w):
    c = at(-90, 690, 330); f = W.unit(at(0.10, -0.40, 0.91)); u = W.unit(at(0.20, 1, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c - f * 26, (s, u, f), (186, 176, 158), 320, (40, 24, 40), lambda q, d: W.BLUE if q % 11 == 0 else FUR)
    for q in range(17):                                                    # a crest, straight up
        t = (q - 8) / 8; w.part = "crest"
        w.rod([hold(c - f * 10 + s * 84 * t + u * (168 - 40 * t * t + 29 * j) - f * 7 * j * j, 474, 1140) for j in range(4 - (abs(t) > 0.6))], 14, 16, 29, lambda j, *_: W.BLUE if j == 2 else FUR)
    for i in range(-3, 4):                                                 # a long flat muzzle
        for j in range(5):
            w.part = "muzzle"
            w.plate(hold(c + f * (158 + 22 * j * 0.6) + s * 34 * i * (1 - 0.05 * j) + u * (26 - 34 * j) - f * 5 * i * i, 474, 1145), W.unit(f + s * i * 0.14 + u * 0.25), s, (31, 24, 31), W.BLUE if j == 2 and abs(i) == 1 else FUR)
    for i in range(-4, 5):                                                 # and the smile
        for row in (0, 1):
            w.part = "tooth"
            w.plate(hold(c + f * (196 - 5 * i * i) + s * 31 * i + u * (-134 - 44 * row + 4.0 * i * i), 474, 1150), W.unit(f + s * i * 0.18), s, (25, 26, 36), W.BLUE)
        w.part = "lip"
        w.plate(hold(c + f * (184 - 5 * i * i) + s * 34 * i + u * (-222 + 5.5 * i * i), 474, 1148), W.unit(f + s * i * 0.18), s, (33, 28, 26), FUR)
    for m in (-1, 1):
        n_ = W.unit(f * 0.90 + s * m * 0.40 + u * 0.16); a_ = W.unit(np.cross(u, n_)); b_ = np.cross(n_, a_); w.part = "eye"
        ball(w, hold(c + n_ * 164 + u * 30, 474, 1140), (a_, b_, n_), (44, 40, 28), 22, (26, 20, 26), JUNGLE)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "lid"
            w.plate(hold(c + n_ * 166 + u * 30 + (a_ * math.cos(t) + b_ * math.sin(t)) * 63, 474, 1142), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (32, 24, 20), W.BLUE)
        for q in range(8):
            t = q / 8 * math.tau; w.part = "ear"
            w.plate(hold(c + s * m * (206 + 10 * math.cos(t)) + u * (10 + 50 * math.sin(t)) - f * 20 + s * m * 34 * math.cos(t), 474, 1140), W.unit(f + s * m * 0.3), W.unit(u * math.cos(t) - s * m * math.sin(t)), (24, 24, 38), FUR)
    for m, C in ((1, [at(60, 760, 110), at(420, 860, -20), at(700, 760, -120), at(640, 610, -90)]), (-1, [at(-220, 740, 110), at(-600, 790, 20), at(-890, 480, 20), at(-900, 110, 60), at(-790, -60, 120)])):
        A = curve(C, 600, 1080, 28); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 104), (0.5, 72), (1, 50)], [(0, 100), (0.5, 70), (1, 48)], back=Z), k, 33, 19, lambda s_, f_, i, q: ("arm", W.BLUE if (i + 2 * q) % 8 == 0 else FUR))
        for d in range(5):                                                 # one hand on the button, and one round the side
            g = W.unit(at(0.10 * (d - 2) - 0.1, -0.9, 0.16 * (d - 2))) if m > 0 else W.unit(at(0.86, 0.14 * (2 - d) - 0.1, 0.10)); o = A[-1] + (X * 22 * (d - 2) if m > 0 else Y * 34 * (2 - d)); w.part = "finger"
            w.rod([hold(o + g * (24 + 25 * j) + (Z * (30 - 3 * j) if m < 0 else Y * 0), 474, 1140) for j in range((3 if d != 2 else 4) if m > 0 else 6)], 28, 28, 24, lambda j, *_, m=m: W.BLUE if j == (5 if m < 0 else 3) else FUR)


def jungle(w):
    for q, d in enumerate(W.fibonacci(64)):
        if d @ Z > 0.30 or (d @ Z > -0.2 and d[1] > 0.3 and abs(d[0]) < 0.8):
            continue
        o = d * (970 + 110 * ((q * 0.7549) % 1)); g = W.unit(np.cross(d, at(math.sin(q * 2.1), math.cos(q * 1.3), 0.3)) + Y * 0.3); g = W.unit(g - d * (g @ d)); e = np.cross(d, g); L = 6 + q % 4; w.part = "leaf"
        for i in range(-L, L + 1):
            h = math.cos(i / (L + 0.6) * math.pi / 2) ** 0.8
            w.plate(hold(o + g * 32 * i, 640, 1140), -d, g, (22, 22, 31), W.BLUE)
            for m in (-1, 1):
                w.plate(hold(o + g * 32 * i + e * m * (18 + 42 * h) - d * 16 * h, 640, 1140), -W.unit(d + e * m * 0.35), g, (78 * h, 17, 30), JUNGLE)


def build(w):
    macaque(w)
    camera(w)
    jungle(w)
    B.first(w, "eye", "tooth", "lid", "lip", "muzzle", "ear", "finger", "crest", "head", "arm", "barrel", "button", "front", "side", "strap", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-160, 720, 1090).tolist(), "target": at(-90, 640, 330).tolist(), "fov": 80},
    "hand": {"pos": at(820, 900, 620).tolist(), "target": at(620, 560, -60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "NestFern", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Heliconia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
