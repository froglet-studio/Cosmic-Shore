"""A lumpsucker stuck to the top of the core with the sucker on its front, in a high sea, refusing to go anywhere.

His are the eggs. He has not eaten since February.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lumpsucker"
SEED = 1221
NAME = "He Is Staying Exactly Where He Is"
DESCRIPTION = "He is the worst swimmer in the sea and he is shaped like a football with a grudge. But his front fins have grown into a sucker, and when he has put it down on something, you can pick up the something. She laid the eggs and left. He has stuck himself on beside them, and he will stay there and blow on them for two months, through anything, and there has been quite a lot. Come in through the weed, go over his forehead between the rows of knobs, round the core under his chin, and past the eggs, but not too close."
PARTS = {"nucleus": "Satonawall", "membrane": "Reefwall", "cytoplasm": ("Bubbles", "streams"), "sky": "Tentacles"}
ORIGIN = {
    "maker": "a living lumpsucker on a sea rock",
    "today": "a creature goes with the current",
    "needs": "a father that will not let go",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, EGG, FISH = W.TEAMS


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


C = at(0, 712, 110)
F = W.unit(at(0.10, -0.24, 0.97)); S = W.unit(np.cross(Y, F)); V = np.cross(F, S)
RAD = (430, 345, 370)


def skin_at(d):
    """A point of his hide and the way it faces, for a direction in his own frame."""
    return C + S * d[0] * RAD[0] + V * d[1] * RAD[1] + F * d[2] * RAD[2], W.unit(S * d[0] / RAD[0] + V * d[1] / RAD[1] + F * d[2] / RAD[2])


def own(x, y, z):
    """A direction in his own frame."""
    return np.array([x, y, z], float)


def fish(w):
    def coat(q, d):
        return W.BLUE if q % 8 == 0 else EGG if d[1] < -0.55 else FISH
    w.part = "fish"
    ball(w, C, (S, V, F), RAD, 1000, (46, 18, 46), coat, keep=lambda d: 486 < np.linalg.norm(skin_at(d)[0]) < 1124)
    for lat, n in ((0.0, 9), (0.55, 8), (-0.55, 8), (1.05, 6), (-1.05, 6)):  # rows of knobs from nose to tail
        for q in range(n):
            b0 = 0.62 if lat == 0 else 0.95 if abs(lat) < 0.8 else 1.35; a = b0 + (2.8 - b0) * q / (n - 1); d = own(math.sin(lat) * math.sin(a), math.cos(lat) * math.sin(a), math.cos(a)); p, o = skin_at(d)
            for j in range(3):
                w.part = "knob"
                w.plate(hold(p + o * (22 + 25 * j), 486, 1134), o, W.unit(np.cross(o, S) + V * 1e-3), (58 - 17 * j, 26, 58 - 17 * j), W.BLUE if j == 0 else EGG)
    for m in (-1, 1):                                                      # eyes, wide apart and cross
        p, o = skin_at(W.unit(own(m * 0.60, 0.26, 0.76))); u = W.unit(np.cross(V, o)); v = np.cross(o, u); w.part = "eye"
        w.plate(hold(p + o * 48, 486, 1130), o, v, (92, 36, 92), W.BLUE)
        for q in range(16):
            a = q / 16 * math.tau; g = u * math.cos(a) + v * math.sin(a)
            w.plate(hold(p + o * 36 + g * 96, 486, 1130), o, g, (34, 56, 48), EGG)
        for j in range(5):                                                 # eyebrows
            w.part = "brow"
            w.plate(hold(p + o * 76 + v * (150 - 17 * j) + u * m * (92 - 46 * j), 486, 1134), o, W.unit(u * m + v * 0.37), (46, 40, 42), WEED)
    for k in range(2):                                                     # a big mouth, turned down
        for q in range(-7, 8):
            x = q / 7; p, o = skin_at(W.unit(own(x * 0.52, -0.16 - 0.17 * k * (1 - 0.6 * x * x) - 0.20 * x * x, 0.86))); w.part = "lip"
            w.plate(hold(p + o * 34, 486, 1134), o, W.unit(S - V * 0.75 * x), (44, 54, 32), W.BLUE if q % 5 == 0 else WEED)
    for m in (-1, 1):                                                      # small fins, going round and round
        p, o = skin_at(W.unit(own(m * 0.95, -0.25, 0.10)))
        for q in range(6):
            g = W.unit(S * m * 0.8 + V * (0.7 - 0.32 * q) - F * 0.25)
            for j in range(4):
                w.part = "fin"
                w.plate(hold(p + g * (34 + 38 * j), 486, 1130), W.unit(np.cross(g, V) + F * 0.4), g, (24 + 9 * j, 24, 35), W.BLUE if j == 3 else FISH)
    p, o = skin_at(own(0, 0.10, -0.99))
    for q in range(7):                                                     # a very small tail
        g = W.unit(-F + V * (0.5 - 0.17 * q))
        for j in range(4):
            w.part = "tail"
            w.plate(hold(p + g * (24 + 38 * j) + V * (50 - 17 * q), 486, 1128), S, g, (22 + 6 * j, 24, 35), W.BLUE if j == 3 else FISH)


def sucker(w):
    """A frilled cup, flat on the core."""
    for k in range(3):
        r = 0.44 + 0.10 * k; n = 20 + 5 * k
        for q in range(n):
            a = q / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = (Y * math.cos(r) + o * math.sin(r)) * (482 + 12 * k); w.part = "sucker"
            w.plate(p, W.unit(p), W.unit(o * math.cos(r) - Y * math.sin(r)), (math.tau * 480 * math.sin(r) / n * (0.62 if k == 2 else 0.88), 22, 42), W.BLUE if (q + k) % 4 == 0 else EGG)


def rock(w):
    """The rock the core has settled in, his eggs in the crack, and a great deal of weed going sideways."""
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.58 + 0.07 * math.sin(3 * math.atan2(d @ X, d @ Z) + 1):
            continue
        k = math.sin(6 * (d @ X) + 1.5) * math.cos(7 * (d @ Z))
        w.part = "rock"
        w.plate(d * (1080 + 30 * k), -d, W.unit(np.cross(d, X)), (62, 13, 62), W.BLUE if abs(k) < 0.07 else WEED if k > 0 else FISH if q % 11 == 0 else WEED)
    for q in range(62):                                                    # eggs in a heap
        a = q * W.GOLDEN; r = 190 * math.sqrt((q + 0.5) / 62); p = at(-400 + r * math.cos(a), -560 + 0.0016 * (190 ** 2 - r * r) + 14 * (q % 3), 330 + r * math.sin(a) * 0.9); w.part = "egg"
        ball(w, hold(p, 520, 1100), (X, Y, Z), (30, 30, 30), 9, (25, 21, 25), lambda i, d: W.BLUE if i == 0 else EGG)
    for q in range(30):
        a = q * W.GOLDEN; r = 0.80 * math.sqrt((q * 0.7549) % 1) + 0.12; d = at(math.cos(a) * r, -math.sqrt(max(0, 1 - r * r)), math.sin(a) * r)
        if d @ Z > 0.45:
            continue
        p = d * 1040
        for j in range(10 + q % 6):
            g = W.unit(at(-0.55 - 0.07 * j, 1 - 0.05 * j, 0.25 * math.sin(0.8 * j + q))); w.part = "weed"
            if 560 < np.linalg.norm(p) < 1122:
                w.plate(p, W.unit(np.cross(g, Z)), g, (42 + 14 * math.sin(j * 1.1), 14, 40), W.BLUE if j % 5 == 0 else WEED)
            p = p + g * 45


def build(w):
    fish(w)
    sucker(w)
    rock(w)
    B.first(w, "eye", "brow", "lip", "knob", "sucker", "fin", "tail", "fish", "egg", "weed", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-220, 420, 1080).tolist(), "target": at(0, 620, 300).tolist(), "fov": 92},
    "eggs": {"pos": at(-160, -260, 1060).tolist(), "target": at(-380, -500, 320).tolist(), "fov": 100},
    "behind": {"pos": at(640, 360, -860).tolist(), "target": at(0, 260, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "GiantKelp", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Puffer", "Mass"), ("Krill", "Charge"), ("Seahorse", "Time"), ("Seal", "Space"))]
HIVES = []
