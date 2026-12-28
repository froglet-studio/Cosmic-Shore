"""Looking straight down into a plant with a pool in the middle, which is the core, and a small poisonous frog on the edge with a tadpole on her back.

It is a hundred feet up a tree.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dartfrog"
SEED = 1371
NAME = "One Each or There Is Trouble"
DESCRIPTION = "She's as big as the end of your thumb and there's enough in her to finish off ten people. She has climbed a tree with a child on her back. It's a hundred feet and it has taken her all day, and he's stuck on with something, he can't fall. She is looking for a plant that holds water, and it has to be one that nobody's in, because if you put two of them in together there'll be one of them. She backs in. He swims about a bit, and he's off. Then she goes down for the next one. There are five. She has to remember where she's put them. She comes round every few days, and he feels her feet and stands on his head and waggles, and she lays him an egg for his tea."
SUBJECT = "A strawberry poison dart frog mother carrying a tadpole on her back up to a bromeliad pool."
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Kingofthepond", "cytoplasm": ("Pond", "even"), "sky": "Hollowtree"}
ORIGIN = {
    "maker": "living dart frogs, and plants that keep some rain",
    "today": "a mother who has to remember five addresses",
    "needs": "a pond for one, a long way up",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LEAF, SPOT, FROG = W.TEAMS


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


def frog(w):
    """From above, across the rim, going round, with everybody's elbows out."""
    P = curve([at(-640, 250, 330), at(-590, 420, 350), at(-450, 590, 350), at(-250, 710, 330)], 700, 1010, 26); n = len(P); W_ = [(0, 92), (0.25, 142), (0.6, 158), (0.85, 146), (1, 92)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 36, 22, lambda t, f, i, q: ("frog", W.BLUE if (i % 4 == 3) else FROG))
    f = W.unit(P[-1] - P[-3]); s = W.unit(np.cross(Z, f))
    for i in range(5):                                                     # a round front to it
        r = 90 - 17 * i; k = max(5, int(math.tau * r / 32))
        for q in range(k):
            t = q / k * math.tau; o = s * math.cos(t) + Z * math.sin(t); w.part = "nose"; w.plate(hold(P[-1] + f * (16 + 19 * i) + o * r, 474, 1130), W.unit(o + f * 0.35 * i), f, (math.tau * r / k * 0.88, 16, 20), FROG)
    for t0, a, r1 in ((0.70, 0.75, 26), (0.66, -0.75, 26)):       # black spots, keep off
        c = b.at(t0, a, 14); o = W.unit(c - P[int(t0 * n)]); g = W.unit(np.cross(o, X)); h = np.cross(o, g); w.part = "spot"
        for r in (0, r1):
            k = max(1, int(math.tau * r / 30))
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(c + (g * math.cos(t) + h * math.sin(t)) * r, 474, 1140), o, g, (30, 22, 30), SPOT)
    for m in (-1, 1):
        c = b.at(0.86, 0.95 * m, 22); o = W.unit(c - P[int(0.86 * n)]); w.part = "eye"
        for r, z, C in ((0, 36, W.BLUE), (28, 28, SPOT), (50, 8, SPOT)):
            k = max(1, int(math.tau * r / 27)); g = W.unit(np.cross(o, f)); h = np.cross(o, g)
            for q in range(k):
                t = q / k * math.tau; w.plate(hold(c + o * z + (g * math.cos(t) + h * math.sin(t)) * r, 474, 1145), o, g, (25, 24, 25), C)
        for t0, K, r0 in ((0.12, [(0, 96), (90, 250), (-130, 330), (-10, 470)], 66), (0.74, [(0, 90), (70, 210), (170, 190), (250, 290)], 50)):
            p0 = P[int(t0 * n)]; g = W.unit(P[int(t0 * n) + 2] - p0); e = np.cross(Z, g) * m
            Q = curve([p0 + g * x + e * y * (0.72 if e @ p0 < 0 else 1) + Z * (30 - 0.12 * y) for x, y in K], 500, 1090, 24); V = [(0, r0), (0.5, r0 * 0.72), (1, r0 * 0.5)]; a = B.Body(B.path(Q), V, V, back=Z); skin(w, a, len(Q), 25, 15, lambda t, f_, i, q: ("leg", W.BLUE if i % 5 == 4 else SPOT)); d = W.unit(Q[-1] - Q[-3])
            for j in range(-1, 3):                                         # with little pads on the ends
                h = W.unit(d + np.cross(Z, d) * 0.55 * (j - 0.5)); w.part = "toe"; w.rod([hold(Q[-1] + h * (24 + 23 * i), 474, 1120) for i in range(4)], 18, 16, 22, lambda i, *_: W.BLUE if i == 3 else SPOT); w.plate(hold(Q[-1] + h * 122, 474, 1120), Z, h, (36, 18, 30), SPOT)
    T = [b.at(0.30 + 0.022 * i, 0.10 + 0.20 * math.sin(0.45 * i), 62) for i in range(19)]; w.part = "tadpole"      # and him
    w.rod([hold(v, 474, 1145) for v in T[9:]][::-1], 62, 52, 25, lambda i, *_: W.BLUE if i % 4 == 3 else SPOT); w.rod([hold(v, 474, 1145) for v in T[:9]][::-1], 44, 30, 25, lambda i, *_: W.BLUE if i % 3 == 2 else SPOT, taper=lambda t: 1.1 - 0.8 * t)


def plant(w):
    for row, N, L, r0, z0, lift in ((0, 11, 13, 500, 110, 0.26), (1, 13, 14, 560, -40, 0.02), (2, 15, 13, 610, -210, -0.24)):
        for q in range(N):                                                 # strap leaves, with a stripe down each
            a = (q + 0.5 * (row % 2)) / N * math.tau + 0.2 * row; o = at(math.cos(a), math.sin(a), 0); e = at(-math.sin(a), math.cos(a), 0); w.part = "leaf"
            for i in range(L):
                t = i / (L - 1); p = o * (r0 + 44 * i - 1.0 * i * i) + Z * (z0 + 44 * i * lift - 1.7 * i * i); wd = 108 * (1 - 0.72 * t ** 2.2)
                if 480 < np.linalg.norm(p) < 1112:
                    n_ = W.unit(Z + o * (0.10 * i * 0.6 - lift))
                    for m in (-1, 0, 1):
                        w.plate(hold(p + e * m * wd * 0.36 + n_ * 15 * abs(m), 476, 1122), W.unit(n_ - e * m * 0.35), o, (wd * 0.32, 8, 40), (W.BLUE if i % 2 else SPOT) if m == 0 and row == 0 else W.BLUE if m == 0 else LEAF)
    for ring_ in range(5):                                                 # the pool goes a good way down
        z = 60 - 84 * ring_; k = 34
        for q in range(k):
            a = (q + 0.5 * (ring_ % 2)) / k * math.tau; o = at(math.cos(a), math.sin(a), 0); p = o * 486 + Z * z; w.part = "pool"
            if (q + 3 * ring_) % 8:
                w.plate(p, o, Z, (78, 14, 70), W.BLUE if (q + ring_) % 4 == 0 else SPOT)


def build(w):
    frog(w)
    plant(w)
    B.first(w, "eye", "nose", "tadpole", "spot", "toe", "leg", "frog", "leaf", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "frog": {"pos": at(-720, 720, 960).tolist(), "target": at(-460, 480, 330).tolist(), "fov": 80},
    "leaves": {"pos": at(760, -520, 900).tolist(), "target": at(480, -300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("TreeFrog", "Mass"), ("Butterfly", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
