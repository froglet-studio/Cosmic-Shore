"""A skimmer flying along with its mouth open and its lower bill in the sea, and the core coming up through the water beside the cut.

The bottom half of its bill is longer than the top half. No other bird has that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "skimmer"
SEED = 1186
NAME = "It Is Only Opening a Letter"
DESCRIPTION = "It goes out in the evening when the water is flat. It puts the bottom half of its bill in, right up to the hilt, and flies along with its mouth open and slits the sea from one end to the other like an envelope. If there is anything in it, the bill shuts. Then it turns round and goes back along the same cut, in case there was a second page. Come down the wing, along the bill to the point, and follow the cut past the core."
PARTS = {"nucleus": "Pelicanpost", "membrane": "Alwaysabigger", "cytoplasm": ("Quayside", "streams"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "a living skimmer over a lagoon in the evening",
    "today": "a bird looks for a fish and then goes and gets it",
    "needs": "a creature that finds its dinner by running a finger along the water",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WATER, BIRD, BILL = W.TEAMS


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


G = W.unit(at(0.52, 0.0, 0.85)); R_ = W.unit(np.cross(Y, G))               # the way it is going, and its left
LEVEL = -170
C = at(70, 640, -90)


def bird(w):
    P = curve([C - G * 420 + Y * 20, C - G * 200 + Y * 30, C + Y * 10, C + G * 230 - Y * 40, C + G * 420 - Y * 170, C + G * 545 - Y * 285], 560, 1000, 38)
    n = len(P)
    k = [(0, 70), (0.25, 140), (0.5, 158), (0.75, 112), (0.86, 112), (1, 84)]
    skin(w, B.Body(B.path(P), k, k, back=Y), n, 50, 24, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 1.7 or i % 6 == 5 else BIRD))
    H = P[-1]; g = W.unit(at(0, 0, 0) + G * 0.62 - Y * 0.70); up = W.unit(Y - g * (Y @ g)); s_ = np.cross(up, g)
    for m in (-1, 1):
        o = W.unit(s_ * m + up * 0.5)
        w.part = "eye"
        w.plate(hold(H - G * 40 + Y * 34 + o * 116, 480, 1130), o, g, (44, 26, 44), BILL)
        w.plate(hold(H - G * 40 + Y * 34 + o * 138, 480, 1130), o, g, (20, 22, 20), W.BLUE)
    TOP = H + g * 60 + up * 40; LOW = H + g * 60 - up * 20
    for i in range(10):                                                    # the short half
        t = i / 9
        for m in (-1, 1):
            w.part = "bill"
            w.plate(hold(TOP + W.unit(g + up * 0.42) * (18 + 36 * i) + s_ * m * 21, 480, 1130), s_ * m, g, (80 - 48 * t, 40, 34), W.BLUE if i > 6 else BILL)
    d = W.unit(at(0, LEVEL - 60, 0) + (LOW - Y * (LOW @ Y)) + G * 420 - LOW)
    L = int(np.linalg.norm(at(0, LEVEL - 60, 0) + (LOW - Y * (LOW @ Y)) + G * 420 - LOW) / 34)
    for i in range(L):                                                     # and the long half, thin as a knife
        t = i / (L - 1)
        for m in (-1, 1):
            w.part = "bill"
            w.plate(hold(LOW + d * (16 + 34 * i) + s_ * m * 21, 480, 1130), s_ * m, d, (92 - 44 * t, 40, 32), W.BLUE if i % 6 == 5 else BILL)
    for m in (-1, 1):                                                      # the wings, at the bottom of the beat
        S = C + G * 130 + R_ * m * 110 + Y * 50
        E = curve([S, S + R_ * m * 190 + Y * 190 + G * 40, S + R_ * m * 420 + Y * 200 + G * 60, S + R_ * m * 640 + Y * 90 + G * 20, S + R_ * m * 800 - Y * 70 - G * 90], 540, 1060, 40)
        q = len(E)
        for i in range(q):
            t = i / (q - 1); a = W.unit(E[min(q - 1, i + 1)] - E[max(0, i - 1)])
            back = W.unit(-G + a * (0.1 + 0.7 * t)); n_ = W.unit(np.cross(a, back)); n_ = n_ if n_ @ Y > 0 else -n_
            long = 300 * (1 - 0.30 * t) * (1 if t < 0.92 else 0.7)
            rows = max(2, int(long / 48))
            for r in range(rows):
                p = E[i] + back * (r + 0.5) * long / rows - n_ * 9 * r
                if np.linalg.norm(p) < 1125:
                    w.part = "wing"
                    w.plate(hold(p, 480, 1125), W.unit(n_ + back * 0.12), back, (37, 30 if r == 0 else 20, long / rows * 0.94), W.BLUE if r == rows - 1 else BIRD)
    for q in range(-3, 4):                                                 # tail
        e = W.unit(-G + R_ * q * 0.13)
        w.part = "tail"
        w.rod([hold(P[0] + e * (24 + 38 * j), 480, 1125) for j in range(6 + abs(q) // 2)], 30, 12, 36, lambda j, *_, q=q: W.BLUE if j > 4 else BIRD, normal=Y)


def lagoon(w):
    TIP = C + G * 1010; TIP = TIP - Y * (TIP @ Y - LEVEL)
    cell = 62
    for i in range(-18, 19):
        for j in range(-18, 19):
            p = G * i * cell + R_ * j * cell + Y * (LEVEL + 12 * math.sin(i * 0.9 + 0.5 * math.sin(j * 0.7)))
            r = np.linalg.norm(p)
            if not 470 + 14 * math.sin(i + j) < r < 1125:
                continue
            u = (p - TIP) @ G; v = (p - TIP) @ R_
            if u < 30 and abs(v) < 34:
                continue
            crest = u < 0 and abs(abs(v) - 0.30 * -u) < 34
            w.part = "wake" if crest else "water"
            if crest:
                w.plate(p + Y * 16, W.unit(Y + R_ * math.copysign(0.7, v)), G, (56, 26, 56), W.BLUE)
            elif (i * 2 + j * 3) % 7 < 5:
                w.plate(p, Y, G, (54, 9, 54), W.BLUE if math.sin(i * 0.9) > 0.86 else WATER)
    for k in range(26):                                                    # the cut itself, both sides of it standing up
        for m in (-1, 1):
            p = TIP - G * (30 + 46 * k) + R_ * m * (30 + 0.6 * k) + Y * (26 - 0.8 * k)
            if 470 < np.linalg.norm(p) < 1125:
                w.part = "cut"
                w.plate(p, R_ * m, G, (62 - 1.2 * k, 14, 42), W.BLUE if k % 2 else WATER)
    for q in range(22):                                                    # the post
        a = q * W.GOLDEN; r = 0.35 + 0.5 * ((q * 0.7549) % 1)
        c = at(math.cos(a) * r * 1000, -430 - 420 * ((q * 0.5698) % 1), math.sin(a) * r * 1000)
        if not 560 < np.linalg.norm(c) < 1060:
            continue
        f = W.unit(G * math.cos(0.5 * math.sin(q)) + R_ * math.sin(0.5 * math.sin(q)))
        for r_ in range(7):
            wd = (30, 58, 72, 66, 48, 26, 54)[r_]
            w.part = "fish"
            for m in (-1, 1):
                w.plate(c - f * 34 * (r_ - 3) + np.cross(Y, f) * m * 18, np.cross(Y, f) * m, f, (wd, 34, 31), W.BLUE if r_ in (1, 6) else BILL)


def bed(w):
    for q, d in enumerate(W.fibonacci(1500)):
        if d @ Y > -0.82:
            continue
        w.part = "bed"
        w.plate(d * (1125 + 8 * math.sin(11 * (d @ X))), -d, W.unit(np.cross(d, X)), (74, 18, 74), W.BLUE if q % 4 == 0 else WATER)


def build(w):
    bird(w)
    lagoon(w)
    bed(w)
    B.first(w, "eye", "bill", "body", "wing", "tail", "cut", "wake", "fish", "water", "bed")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bill": {"pos": at(-160, 60, 1060).tolist(), "target": at(420, 140, 440).tolist(), "fov": 104},
    "above": {"pos": at(-500, 860, 560).tolist(), "target": at(260, 200, 160).tolist(), "fov": 112},
    "under": {"pos": at(300, -620, 840).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Mangrove", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Bladderwrack", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Minnow", "Charge"), ("Crab", "Time"), ("Stingray", "Space"))]
HIVES = []
