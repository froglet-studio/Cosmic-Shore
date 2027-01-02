"""A meadow of eelgrass standing round the core, and a pipefish in it, being eelgrass.

It sways when the grass sways. It is a little late each time.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pipefish"
SEED = 1222
NAME = "One of These Is Not Grass"
DESCRIPTION = "It is a sea horse that was never folded up. It is as thin as a straw, it is the colour of the grass and the shape of the grass, and it stands on its tail among the grass with its nose in the air, and when a wave goes over it leans the way the grass is leaning. There are five of them here. The biggest is the father, and he has the eggs stuck in rows all down his front. Come in low through the stems, round the core, up beside him with your eye to his eye, over the tops of the grass, and back down where it parts."
PARTS = {"nucleus": "Nobodybreatheout", "membrane": "Bulrushes", "cytoplasm": ("Lobsterpot", "swell"), "sky": "Listening"}
ORIGIN = {
    "maker": "living pipefish in a sea meadow",
    "today": "a creature hides behind something",
    "needs": "a creature that stands with the plants and does what they do",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, EGG, FISH = W.TEAMS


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


def sway(x, y, z, q=0.0):
    """How far the water is leaning everything at this height."""
    k = (y + 900) / 1800
    return at(x + 170 * k * k * math.sin(1.7 * k + 0.25 * q) , y, z + 60 * k * math.sin(2.6 * k + q))


def blade(w, x, z, top, q):
    P = curve([sway(x * (1 - 0.10 * k), -880 + (top + 880) * k, z * (1 - 0.10 * k), 0.3 * q) for k in np.linspace(0, 1, 7)], 455, 1118, 40)
    out = W.unit(at(x, 0, z)); w.part = "blade"
    for j, (a, b) in enumerate(zip(P, P[1:])):
        g = W.unit(b - a); k = j / len(P); wide = 74 * (1 - k ** 3) + 14
        n = W.unit(out + 0.5 * np.cross(g, out) * math.sin(1.4 * k + q)); n = W.unit(n - g * (n @ g))
        if 480 < np.linalg.norm(a) < 1112:
            w.plate((a + b) / 2, n, g, (wide, 18, 36), W.BLUE if j % 7 == 5 else GRASS)


def pipe(w, P, k, out, eggs):
    """The fish: rings of armour, a small fan on its back, a very small tail, and a long nose with a mouth the size of a full stop."""
    n = len(P)
    r = [(0, 14 * k), (0.12, 26 * k), (0.45, 50 * k), (0.75, 66 * k), (0.90, 52 * k), (1, 44 * k)]
    skin(w, B.Body(B.path(P), r, r, back=out), n, max(24, 32 * k), 24, lambda s, f, i, q: ("fish", W.BLUE if i % 4 == 3 else FISH))
    h = P[-1]; U = W.unit(P[-1] - P[-3]); F = W.unit(out * 0.92 + U * 0.42); S = np.cross(U, F); c = h + U * 40 * k + F * 26 * k
    w.part = "head"
    ball(w, c, (S, np.cross(F, S), F), (60 * k, 66 * k, 98 * k), int(64 * k), (31, 24, 34), lambda q, d: W.BLUE if q % 7 == 0 else FISH, keep=lambda d: 460 < np.linalg.norm(c + F * d[2] * 98 * k + U * d[1] * 66 * k) < 1124)
    w.part = "snout"
    w.rod([hold(c + F * (96 + 34 * j) * k, 455, 1130) for j in range(7)], 38 * k, 36, 32 * k, lambda j, *_: W.BLUE if j == 3 else FISH)
    w.plate(hold(c + F * (90 + 34 * 7) * k, 455, 1112), F, U, (66 * k, 26, 62 * k), EGG)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(hold(c + S * m * 76 * k + F * 16 * k + U * 8 * k, 455, 1130), S * m, F, (68 * k, 28, 68 * k), EGG)
        w.plate(hold(c + S * m * (76 * k + 28) + F * 16 * k + U * 8 * k, 455, 1130), S * m, F, (32 * k, 22, 32 * k), W.BLUE)
    for q in range(9):                                                     # the fin down its back, which is all it has to swim with
        b = P[int(n * (0.50 + 0.022 * q))] ; g = W.unit(-out + (P[-1] - P[-5]) * 0.002)
        for j in range(3):
            w.part = "fan"
            w.plate(hold(b + g * (74 * k + 36 * j), 455, 1130), np.cross(g, W.unit(P[-1] - P[0])), g, (20, 18, 34), EGG)
    if eggs:
        for i in range(int(n * 0.40), int(n * 0.76), 1):
            b = P[i]; t = W.unit(P[min(n - 1, i + 1)] - P[i - 1]); s_ = W.unit(np.cross(t, out)); o_ = np.cross(s_, t)
            for m in (-1.5, -0.5, 0.5, 1.5):
                w.part = "egg"
                w.plate(hold(b + o_ * (88 - 5 * abs(m)) * k + s_ * m * 31 * k, 455, 1130), o_, t, (26 * k, 34, 27 * k), EGG)


def bed(w):
    for q, d in enumerate(W.fibonacci(2300)):
        if d @ Y > -0.70 + 0.05 * math.sin(4 * math.atan2(d @ X, d @ Z)):
            continue
        k = math.sin(11 * (d @ X) + 2.2 * math.sin(4 * (d @ Z))); w.part = "sand"
        w.plate(d * (1096 + 16 * k), -d, W.unit(np.cross(d, X)), (60, 16, 60), W.BLUE if q % 8 == 0 else EGG)


def build(w):
    big = curve([at(430, -800, 420), at(560, -520, 440), at(590, -160, 400), at(520, 200, 400), at(420, 520, 400), at(330, 740, 380)], 480, 1100, 32)
    pipe(w, big, 1.45, W.unit(at(-0.80, 0.0, 0.60)), True)
    for x, z, h, k, o in ((-620, 330, 330, 0.80, at(0.7, 0, 0.7)), (-300, -640, 520, 0.85, at(0.8, 0, 0.3)), (640, -420, 420, 0.80, at(-0.7, 0, 0.6)), (-790, -160, 90, 0.75, at(0.6, 0, 0.8))):
        pipe(w, curve([sway(x, -800 + (h + 800) * t, z, 0.5) for t in np.linspace(0, 1, 6)], 480, 1100, 30), k, W.unit(o), False)
    for q in range(46):
        a = q * W.GOLDEN; r = 540 + 420 * ((q * 0.7549) % 1); x, z = r * math.sin(a), r * math.cos(a)
        if (z > 300 and abs(x) < 520) or np.hypot(x - 540, z - 420) < 190 or abs(x) < 90 and z > 0:
            continue
        blade(w, x, z, 380 + 620 * ((q * 0.5698) % 1) - 0.25 * r, q)
    for q in range(16):                                                    # short grass in front, so that the way in stays open
        a = -0.75 + 1.5 * q / 15; r = 700 + 200 * ((q * 0.7549) % 1)
        blade(w, r * math.sin(a), r * math.cos(a), -470 + 130 * ((q * 0.5698) % 1), q)
    bed(w)
    B.first(w, "eye", "snout", "head", "egg", "fan", "fish", "blade", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "father": {"pos": at(-40, 560, 1010).tolist(), "target": at(430, 560, 390).tolist(), "fov": 92},
    "meadow": {"pos": at(-620, -360, 820).tolist(), "target": at(120, 40, 60).tolist(), "fov": 112},
    "above": {"pos": at(260, 980, 520).tolist(), "target": at(0, -100, 0).tolist(), "fov": 114},
}
FLORA = [
    {"species": "Bladderwrack", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPen", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Seahorse", "Mass"), ("Krill", "Charge"), ("SeaDragon", "Time"), ("Crab", "Space"))]
HIVES = []
