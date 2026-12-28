"""Two white tropicbirds going round each other backwards, with their tails making the ring and the core in it.

The tail is longer than the bird.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tropicbirds"
SEED = 1358
NAME = "They Do This Bit Backwards"
DESCRIPTION = "They can hardly walk. On land they shove themselves along on their fronts, like somebody looking for a contact lens. But they've come up here, over the edge of the island, where the wind hits the cliff and has to go up, and one of them has stopped in the air. Then it goes backwards. It goes backwards in a circle, over the top of the other one, and lets its tail hang down and swing across, two long white feathers, longer than all the rest of it, and just touches. And the other one drops underneath and does the same. They might keep it up for half an hour. Nobody else can do it. They are making a good deal of noise about it, to be fair."
SUBJECT = "White-tailed tropicbirds, two of them in courtship display flight, flying backwards round each other with long tail streamers."
PARTS = {"nucleus": "Donotdisturb", "membrane": "Firebird", "cytoplasm": ("Parade", "even"), "sky": "Nextcounty"}
ORIGIN = {
    "maker": "living tropicbirds, and wind coming up a cliff",
    "today": "a bird that flies backwards to be admired",
    "needs": "an updraught that two creatures can stand in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, PLUME, BIRD = W.TEAMS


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


def bird(w, a0):
    """On the ring at a0, wings spread flat to you, with its tail going half way round."""
    def ring(a, r, z): return at(r * math.cos(a), r * math.sin(a), z)
    P = curve([ring(a0 + s, 715 + d, 190 + e) for s, d, e in ((0.50, 50, 40), (0.34, 20, 20), (0.14, 0, 0), (-0.08, 0, 0), (-0.24, 6, 0))], 560, 1040, 24); n = len(P); W_ = [(0, 58), (0.18, 84), (0.34, 74), (0.60, 104), (1, 52)]
    b = B.Body(B.path(P), W_, W_, back=Z); skin(w, b, n, 29, 18, lambda t, f, i, q: ("bird", W.BLUE if i % 6 == 5 else BIRD))
    f = W.unit(P[0] - P[3]); s = W.unit(np.cross(Z, f)); w.part = "bill"
    w.rod([hold(P[0] + f * (16 + 24 * i) - Z * 1.6 * i * i, 474, 1130) for i in range(6)], 44, 38, 23, lambda i, *_: W.BLUE if i == 5 else SEA, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        for i in range(5):                                                 # a black stripe through the eye, like a bandit
            q0 = b.at(0.05 + 0.045 * i, m * 1.15, 18); w.part = "eye"; w.plate(hold(q0, 474, 1135), W.unit(q0 - P[int((0.05 + 0.045 * i) * n)]), f, (30 - 3 * i, 20, 22), W.BLUE if i == 1 else SEA)
        q0 = b.at(0.55, m * 1.57, 6); out = s * m
        for j in range(15):                                                # primaries at the end, shorter ones behind
            t = j / 14; root = q0 + out * (250 * min(1, t * 1.25)) * 0.9 + f * (40 * math.sin(math.pi * min(1, t * 1.1))); ang = 1.35 * (1 - t) ** 0.8 - 0.12; d = W.unit(out * math.cos(ang) - f * math.sin(ang) + Z * 0.10); L = int(5 + 7 * t ** 1.5)
            w.part = "wing"; w.rod([hold(root + d * (8 + 26 * i), 474, 1130) for i in range(L)], 25, 13, 25, lambda i, *_, L=L, j=j: SEA if j > 10 and i > 2 and j % 2 else W.BLUE if i == L - 2 else BIRD, normal=Z)
        A = [q0 + out * 24 * i * 0.95 + f * 40 * math.sin(math.pi * i / 10) + f * 22 + Z * 14 for i in range(11)]; w.part = "arm"
        w.rod([hold(v, 474, 1130) for v in A], 44, 30, 23, lambda i, *_: W.BLUE if i % 4 == 3 else BIRD, normal=Z)
    for j in (-1, 1):                                                      # the two feathers
        Q = [ring(a0 - 0.26 - 0.030 * i, 720 + j * (12 + 1.7 * i) + 60 * math.sin(0.030 * i * 1.1), 190 + 10 * j - 3.2 * i) for i in range(76)]; Q = [v for v in Q if 500 < np.linalg.norm(v) < 1130]; w.part = "plume"
        w.rod(Q, 40, 15, 24, lambda i, *_: W.BLUE if i % 9 == 8 else PLUME, normal=Z, taper=lambda t: 1.1 - 0.5 * t)


def cliff(w):
    for i in range(-12, 13):                                               # the sea, a long way down
        for j in range(-10, 11):
            x, z = 84 * i, 84 * j; p = at(x, -985 + 24 * math.sin(0.014 * x + 0.5 * j), z); w.part = "sea"
            if np.linalg.norm(p) < 1120:
                w.plate(p, W.unit(at(-0.3 * math.cos(0.014 * x + 0.5 * j), 1, 0)), X, (78, 14, 60), W.BLUE if j % 3 == 0 else SEA)
    for q in range(26):                                                    # and the wind, coming up
        a = q / 26 * math.tau; o = at(math.cos(a), 0, math.sin(a)); L = 9 + (q * 5) % 7; w.part = "wind"
        Q = [o * (640 + 300 * ((q * 0.7549) % 1) + 4 * i) + Y * (-840 + 27 * i) + np.cross(Y, o) * 30 * math.sin(0.35 * i + q) for i in range(L)]; Q = [v for v in Q if 940 < np.linalg.norm(v) < 1125]
        if len(Q) > 3:
            w.rod(Q, 26, 13, 26, lambda i, *_: W.BLUE if i % 3 == 2 else PLUME)


def build(w):
    for a0 in (0.70, 0.70 + math.pi):
        bird(w, a0)
    cliff(w)
    B.first(w, "eye", "bill", "bird", "arm", "wing", "plume", "wind", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "bird": {"pos": at(840, 860, 860).tolist(), "target": at(520, 480, 190).tolist(), "fov": 88},
    "tail": {"pos": at(-700, 500, 960).tolist(), "target": at(-400, 520, 150).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Coral", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Skua", "Charge"), ("Swallow", "Space"))]
HIVES = []
