"""A sperm whale putting its forehead into the side of a ship, with the core in the bend of its back.

It had swum off once already, and turned round, and thought about it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rammingwhale"
SEED = 1310
NAME = "It Has Come Back for Another Go"
DESCRIPTION = "They had never known one do that. They were in the boats, after somebody else, and it came up a little way off and lay there and looked at the ship. Then it swam into it, on purpose, with its head. Everybody fell over. It went a long way off, and they were just saying to each other that it was an accident when they saw it turn round. The first mate looked at the hole and then at the whale and said that he could see its point of view."
SUBJECT = "The whaleship Essex rammed twice and sunk by a sperm whale in the Pacific, 1820, the true story behind Moby Dick."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Whaleinside", "cytoplasm": ("Inkcloud", "even"), "sky": "Flukes"}
ORIGIN = {
    "maker": "living whales, and somebody who has annoyed one of them",
    "today": "a creature that remembers who it was",
    "needs": "a big thing that can be pushed over by a creature",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHALE, SHIP, SEA = W.TEAMS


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
    return at(r * math.cos(math.radians(d)), r * math.sin(math.radians(d)), z + 130)


def whale(w):
    P = curve([polar(22, 960), polar(2, 850), polar(-24, 750), polar(-52, 705), polar(-82, 700), polar(-112, 705), polar(-142, 725), polar(-168, 750), polar(-187, 765)], 560, 1050, 30); n = len(P)
    b = B.Body(B.path(P), [(0, 34), (0.16, 84), (0.38, 168), (0.62, 205), (0.80, 205), (0.96, 190), (1, 150)], [(0, 40), (0.16, 90), (0.38, 172), (0.62, 212), (0.80, 216), (0.96, 204), (1, 160)], back=W.unit(at(0.1, -1, 0)))
    skin(w, b, n, 42, 21, lambda s, f, i, q: ("body", W.BLUE if s < 0.66 and (2 * i + 5 * q) % 12 == 0 else WHALE))
    f = W.unit(P[-1] - P[-3]); u = W.unit(at(-1, 0.15, 0)); u = W.unit(u - f * (u @ f)); s = np.cross(u, f)
    for r in (0, 45, 90, 134):                                             # a forehead like the front of a cupboard
        k = max(1, int(math.tau * r / 44))
        for i in range(k):
            t = i / k * math.tau; w.part = "brow"
            w.plate(hold(P[-1] + f * (34 - 0.0012 * r * r) + (u * math.cos(t) + s * math.sin(t)) * r, 460, 1100), f + (u * math.cos(t) + s * math.sin(t)) * 0.002 * r, -u * math.sin(t) + s * math.cos(t), (41, 24, 41), W.BLUE if r == 90 and i % 3 == 0 else WHALE)
    J = [polar(d, r) for d, r in ((-134, 505), (-146, 497), (-158, 492), (-170, 490), (-181, 492))]   # and a jaw no wider than a plank, open
    J = curve(J, 474, 1050, 27); w.part = "jaw"
    w.rod(J, 62, 38, 27, lambda i, *_: W.BLUE if i % 4 == 3 else WHALE)
    for i, p in enumerate(J[2:-1]):
        for m in (-1, 1):
            w.part = "tooth"
            w.plate(hold(p + W.unit(p) * 44 + Z * 27 * m, 474, 1050), Z * m, W.unit(p), (19, 20, 30), W.BLUE)
    for m in (-1, 1):
        q0 = b.at(0.70, m * 1.25, 8); o = W.unit(q0 - P[int(0.70 * (n - 1))]); g = W.unit(P[int(0.72 * n)] - P[int(0.66 * n)]); a_ = np.cross(o, g); w.part = "eye"
        ball(w, q0 + o * 10, (g, a_, o), (34, 30, 22), 16, (23, 20, 23), SHIP)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "ring"
            w.plate(q0 + o * 14 + (g * math.cos(t) * 58 + a_ * math.sin(t) * 50), o, -g * math.sin(t) + a_ * math.cos(t), (16, 18, 29), W.BLUE)
        q1 = b.at(0.58, m * 1.75, 16); e = W.unit(W.unit(q1 - P[int(0.58 * (n - 1))]) - g * 0.7)
        for j in range(4):
            w.part = "flipper"
            w.rod([hold(q1 + g * (27 * (j - 1.5)) + e * (12 + 31 * i) - g * 9 * i, 474, 1130) for i in range(5 - abs(j - 1))], 30, 24, 31, lambda i, *_: W.BLUE if i == 4 else WHALE, normal=Z)
        for j in range(8):                                                 # flukes, flat to whoever is looking
            a = 0.35 + 0.17 * j; g2 = W.unit(P[0] - P[2]); s2 = W.unit(np.cross(Z, g2)) * m; e2 = g2 * math.cos(a) + s2 * math.sin(a); w.part = "fluke"
            w.rod([hold(P[0] + e2 * (30 + 32 * i), 474, 1150) for i in range(4 + j if j < 5 else 14 - j)], 38, 28, 32, lambda i, *_: W.BLUE if i == 3 + j else WHALE, normal=Z)


def ship(w):
    """Seen from the side, heeled over away from it, with its bottom towards the core."""
    a = 0.28; ex, ey = at(math.cos(a), math.sin(a), 0), at(-math.sin(a), math.cos(a), 0); o = at(-640, 400, 150)
    S = lambda x, y, z: o + ex * x + ey * y + Z * z
    for i in range(-11, 12):
        x = 43 * i; t = i / 11.5; half = 150 * (1 - abs(t) ** 2.6); dip = 54 * t * t
        for j in range(6):
            zz = half * (0.42 + 0.58 * (j / 5) ** 0.6); y = -92 + 38 * j + dip
            for m in (-1, 1):
                if -4 <= i <= 0 and j <= 2 and (i + j) % 5 and m > 0:           # there is a hole in it
                    continue
                w.part = "hull"
                w.plate(hold(S(x, y, zz * m), 446, 1130), W.unit(Z * m - ey * 0.35 * (1 - j / 5)), ex, (34, 24, 40), W.BLUE if j == 4 else SHIP)
        w.part = "keel"
        w.plate(hold(S(x, -122 + dip, 0), 446, 1130), ey, ex, (60, 26, 40), SHIP)
        if abs(i) < 11:
            for j in range(-2, 3):
                if abs(j) * 50 < half:
                    w.part = "deck"
                    w.plate(hold(S(x, 70 + dip, 50 * j), 446, 1130), ey, ex, (46, 20, 39), W.BLUE if j == 0 and i % 3 == 0 else SHIP)
    for x, H in ((-260, 9), (20, 11), (290, 8)):                           # three masts, and everything on them swinging
        Q = [S(x, 104 + 31 * h, 0) for h in range(H)]; Q = [p for p in Q if np.linalg.norm(p) < 1140]; w.part = "mast"
        w.rod(Q, 27, 27, 31, SHIP)
        for lev, wd in ((3, 5), (7, 4)):
            if lev >= len(Q):
                continue
            for j in range(-wd, wd + 1):
                p = Q[lev]; g = W.unit(ex * 0.75 + Z * 0.66); w.part = "yard"
                w.plate(hold(p + g * 29 * j, 446, 1150), ey, g, (22, 22, 27), SHIP)
                for h in range(1, 4):
                    q = p + g * 29 * j - ey * (27 * h) + W.unit(np.cross(g, ey)) * (34 + 26 * math.sin(h / 4 * math.pi)); w.part = "sail"
                    if h < 4 and np.linalg.norm(q) < 1140:
                        w.plate(q, np.cross(g, ey), g, (24, 14, 26), W.BLUE if h == 3 or (j + h) % 5 == 0 else SEA)
    for i in range(14):                                                    # planks going everywhere
        t = i * W.GOLDEN; e = W.unit(at(0.9 * math.cos(t), 0.5 * math.sin(t) - 0.2, 0.9)); p = S(-60, -90, 150) + e * (70 + 150 * ((i * 0.7549) % 1)); g = W.unit(np.cross(e, at(math.sin(3 * i), math.cos(2 * i), 0.3))); w.part = "plank"
        w.rod([hold(p + g * 30 * (k - 1), 446, 1140) for k in range(3)], 26, 17, 30, lambda k, *_: W.BLUE if k == 2 else SHIP)


def sea(w):
    for r0, y0, seed in ((610, 0, 0), (820, 0, 1.3), (1010, 0, 2.6)):         # the top of the water, in rings, behind it all
        k = int(math.tau * r0 / 48)
        for i in range(k):
            t = i / k * math.tau; x, z = r0 * math.cos(t), -r0 * math.sin(t); y = 330 + 46 * math.sin(3 * t + seed) + 24 * math.sin(7 * t)
            for j in range(3):
                p = at(x * (1 + 0.06 * j), y - 26 * j, z * (1 + 0.06 * j)); w.part = "wave"
                if z < -120 and np.linalg.norm(p) < 1130:
                    w.plate(p, W.unit(at(-math.cos(t) * 0.4, 1, math.sin(t) * 0.4)), at(-math.sin(t), 0, -math.cos(t)), (46, 20, 43), W.BLUE if j == 0 else SEA)
    for q in range(5):                                                     # what is left of the others: three small boats
        c = polar(196 + 24 * q, 1000, 60 - 90 * (q % 2)); u = Y; g = W.unit(at(math.cos(q * 1.9), 0.15, math.sin(q * 1.9))); s = np.cross(g, u); w.part = "boat"
        for i in range(-3, 4):
            h = 46 * (1 - (i / 3.8) ** 2)
            for m in (-1, 1):
                w.plate(hold(c + g * 36 * i + s * m * h, 480, 1130), W.unit(s * m - u * 0.5), g, (38, 18, 33), W.BLUE if i in (-3, 3) else SEA)
            w.plate(hold(c + g * 36 * i - u * 30, 480, 1130), u, g, (2 * h * 0.8 + 8, 18, 33), SEA)


def build(w):
    whale(w)
    ship(w)
    sea(w)
    B.first(w, "eye", "ring", "tooth", "jaw", "brow", "fluke", "flipper", "body", "plank", "keel", "mast", "yard", "deck", "hull", "sail", "boat", "wave")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 260, 1120).tolist(), "target": at(-680, 200, 120).tolist(), "fov": 92},
    "ship": {"pos": at(-1020, 700, 640).tolist(), "target": at(-520, 420, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 760, -760).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "GiantKelp", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.45},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Physeter", "Mass"), ("Skua", "Time"), ("Squid", "Charge"), ("Minnow", "Space"))]
HIVES = []
