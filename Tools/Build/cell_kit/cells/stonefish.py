"""A stonefish pretending to be a stone, with the core on its back, and everybody taken in.

The mouth is on upside down so that it can look at what goes over.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "stonefish"
SEED = 1250
NAME = "That Was Not a Rock"
DESCRIPTION = "It has lain here since spring. Weed has begun to grow on it, and a sponge, and something has laid eggs behind its ear. It can stay out of the water for a whole day if the tide forgets it. When a small fish swims over the top it opens its mouth and shuts it again, and that takes about as long as a camera does, and then it is a rock. There are thirteen needles down its back and each one stands in a bag. The core has come down among them without touching a single one. Go up over the lip, between the eyes, and out through the needles one at a time."
PARTS = {"nucleus": "Trebuchet", "membrane": "Bigtank", "cytoplasm": ("Bubbles", "streams"), "sky": "Hewasageneral"}
ORIGIN = {
    "maker": "a living stonefish on a reef flat",
    "today": "a creature that wants its dinner goes after it",
    "needs": "a creature that has stopped moving altogether, and is let down by nobody",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WEED, NEEDLE, STONE = W.TEAMS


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


def lump(x, z):
    """How high the fish is here. A heap, wide in front and going down to a tail behind."""
    return -470 - 0.00042 * x * x - 60 * max(0, -z / 700) ** 2 + 26 * math.sin(0.019 * x + 1) * math.cos(0.017 * z)


def hide(w):
    for ring in range(17):                                                 # the back, as rows across it
        z = 470 - 74 * ring; half = 760 * math.sqrt(max(0.05, 1 - ((z - 60) / 860) ** 2)) * (1 if z > -100 else 1 - 0.55 * (-100 - z) / 700); k = int(2 * half / 50)
        for q in range(k):
            x = ((q + 0.5) / k * 2 - 1) * half; e = abs(x) / half; y = lump(x, z) - 250 * e ** 4; p = at(x, y, z); r = np.linalg.norm(p)
            if r < 474:
                p = p * 474 / r
            if r > 1126:
                continue
            n_ = W.unit(at(0.0012 * x + 1.4 * e ** 3 * np.sign(x), 1, 0.15 if z > 300 else -0.1)); w.part = "hide"
            w.plate(p, n_, Z, (46, 34 + 16 * ((q * 7 + ring * 3) % 3), 60), W.BLUE if (3 * q + ring) % 8 == 0 else STONE)
            if (q * 5 + ring * 3) % 11 == 0:                               # warts
                w.part = "wart"
                ball(w, hold(p + n_ * 40, 474, 1126), (X, n_, np.cross(X, n_)), (38, 34, 38), 12, (24, 18, 24), WEED if q % 2 else STONE, keep=lambda d: d[1] > -0.2)


def face(w):
    for r, (R, y0, z0, dm, th) in enumerate(((430, -440, 640, NEEDLE, 74), (372, -480, 690, W.BLUE, 34), (500, -410, 590, STONE, 70))):   # the frown, three lips deep
        P = curve([at(-R, y0 - 250, z0 - 170), at(-R * 0.86, y0 - 70, z0 - 60), at(-R * 0.45, y0 + 74, z0), at(0, y0 + 112, z0 + 20), at(R * 0.45, y0 + 74, z0), at(R * 0.86, y0 - 70, z0 - 60), at(R, y0 - 250, z0 - 170)], 600, 1108, 33); w.part = "lip" if r != 1 else "gum"
        w.rod(P, th, th * 0.8, 31, lambda j, *_, dm=dm: W.BLUE if j % 7 == 6 else dm, normal=Z)
    for i in range(8):                                                     # what is under the frown
        y = -470 - 52 * i
        for q in range(11):
            x = (q - 5) * 62
            if abs(x) < 330 - 0 * i and np.linalg.norm(at(x, y, 600 - 26 * i)) < 1120:
                w.part = "chin"
                w.plate(at(x, y, 600 - 26 * i - 0.0004 * x * x), W.unit(Z - Y * 0.4), X, (54, 26, 46), W.BLUE if (q + 2 * i) % 7 == 0 else STONE)
    for m in (-1, 1):
        o = at(m * 400, -190, 500); n_ = W.unit(at(m * 0.25, 0.55, 0.80)); a_ = W.unit(np.cross(n_, Y)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, o, (a_, b_, n_), (92, 88, 80), 58, (32, 26, 32), lambda q, d: W.BLUE if math.hypot(d[0], d[1]) < 0.46 else NEEDLE, keep=lambda d: d[2] > 0.0)
        for q in range(16):
            t = q / 16 * math.tau; g = a_ * math.cos(t) * 1.1 + b_ * math.sin(t); w.part = "lid"
            w.plate(hold(o + g * 118 - n_ * 10, 474, 1126), n_, W.unit(g), (44, 44, 40), STONE)
        # a hand of a fin, spread flat to hold the rock still
        c = at(m * 640, -560, 330)
        for j in range(9):
            a = -0.55 + 0.23 * j; g = W.unit(at(m * math.cos(a), -0.26, math.sin(a) * 1.0)); w.part = "fin"
            w.rod([hold(c + g * (30 + 36 * i), 480, 1130) for i in range(9)], 62, 24, 35, lambda i, *_: W.BLUE if i % 3 == 2 else STONE, normal=Y, taper=lambda t: 0.6 + 0.9 * t)


def needles(w):
    for q in range(13):                                                    # a crown of them, right round behind the core
        a = 0.86 + (math.tau - 1.72) * q / 12; o = at(math.sin(a), 0, math.cos(a)); f = W.unit(o * 0.42 + Y * 0.90 + X * 0.05 * math.sin(3 * q)); L = 15 + 4 * (q % 2); b = o * 500 - Y * 420
        w.part = "needle"
        w.rod([hold(b + f * (30 + 38 * j) + o * 0.9 * j * j, 480, 1130) for j in range(L)], 36, 34, 37, lambda j, *_, L=L: W.BLUE if j > L - 4 or j % 5 == 4 else NEEDLE, taper=lambda t: 1.35 - 1.0 * t)
        for m in (-1, 1):                                                  # the bag it stands in
            for j in range(6):
                s = W.unit(np.cross(f, o)); w.part = "bag"
                w.plate(hold(b + f * (60 + 40 * j) + s * m * (40 + 26 * math.sin(math.pi * j / 5)), 478, 1130), W.unit(s * m + o * 0.4), f, (52, 22, 38), W.BLUE if j == 5 else STONE)


def growth(w):
    for q in range(64):                                                    # weed, on the fish and off it
        a = q * W.GOLDEN; r = 360 + 640 * math.sqrt((q * 0.7549) % 1); x, z = r * math.sin(a), r * math.cos(a) * 0.85
        if abs(x) < 480 and z > 260:
            continue
        on = abs(x) < 640 and -500 < z < 560; b = at(x, lump(x, z) + 26 if on else -math.sqrt(max(0, 1120 ** 2 - r * r)) * 0.98 if r < 1050 else -400, z)
        if not 480 < np.linalg.norm(b) < 1126:
            continue
        for k in range(3):
            g = W.unit(Y + 0.55 * at(math.sin(2.1 * k + q), 0, math.cos(2.1 * k + q))); w.part = "weed"
            w.rod([hold(b + g * (18 + 32 * j) + X * 10 * math.sin(0.8 * j + q), 480, 1130) for j in range(4 + (q + k) % 5)], 34, 13, 31, lambda j, *_: W.BLUE if j % 4 == 3 else WEED, normal=W.unit(np.cross(g, X)))
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.68 + 0.04 * math.sin(5 * math.atan2(d @ X, d @ Z)):
            continue
        w.part = "sand"
        w.plate(d * 1142, -d, W.unit(np.cross(d, X)), (58, 14, 58), W.BLUE if q % 8 == 0 else WEED)


def build(w):
    face(w)
    needles(w)
    hide(w)
    growth(w)
    B.first(w, "eye", "gum", "lip", "lid", "needle", "bag", "fin", "chin", "wart", "hide", "weed", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "frown": {"pos": at(0, -500, 1130).tolist(), "target": at(0, -460, 400).tolist(), "fov": 104},
    "needles": {"pos": at(620, 640, 820).tolist(), "target": at(0, 120, -100).tolist(), "fov": 100},
    "behind": {"pos": at(-300, 360, -1080).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Halimeda", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gurnard", "Mass"), ("Crab", "Charge"), ("Angelfish", "Time"), ("Brittlestar", "Space"))]
HIVES = []
