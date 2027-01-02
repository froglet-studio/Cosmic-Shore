"""A lugworm at home in the bottom of its burrow, cut open to see, with the core in the bend of it.

The squiggle on the top is its work.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "lugworm"
SEED = 1318
NAME = "You Have Only Ever Seen the Other End"
DESCRIPTION = "You know the squiggles on the beach. Everybody has stepped over one. There is somebody at the bottom of it. It lives in a tunnel the shape of a U, and it eats the sand at one end, all of it, keeps what is any good, and comes backwards up the other end every forty minutes to put the rest outside in a neat heap. Then the tide takes that away, so it does it again. The whole beach has been through a worm, several times. It is very clean sand. You're welcome."
SUBJECT = "A lugworm, Arenicola marina, in its U-shaped burrow under a sandy beach, with its worm cast on top."
PARTS = {"nucleus": "Notanotherstep", "membrane": "Antnest", "cytoplasm": ("Lobsterpot", "even"), "sky": "Burrow"}
ORIGIN = {
    "maker": "living lugworms and a floor that can be eaten",
    "today": "a creature that takes the floor in at one end and puts it out at the other",
    "needs": "a floor that gets moved about by whoever lives in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GILL, SAND, WORM = W.TEAMS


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


def worm(w):
    P = curve([polar(d, 700) for d in (6, -14, -38, -64, -90, -116, -142, -166, -184)], 560, 1050, 29); n = len(P)
    W_ = [(0, 44), (0.18, 66), (0.30, 84), (0.55, 112), (0.80, 134), (0.94, 118), (1, 70)]
    b = B.Body(B.path(P), W_, W_, back=Z)
    skin(w, b, n, 34, 12, lambda s, f, i, q: ("body", W.BLUE if i % 4 == 0 else WORM))
    for k in range(13):                                                    # gills, down the middle of it, like small red trees
        s = 0.30 + 0.034 * k
        for m in (-1, 1):
            q0 = b.at(s, m * 1.15, 10); o = W.unit(q0 - P[int(s * (n - 1))]); g = W.unit(P[min(n - 1, int(s * n) + 2)] - P[int(s * n) - 2])
            for j in (-1, 0, 1):
                e = W.unit(o + g * 0.45 * j + Z * 0.25); w.part = "gill"
                w.rod([hold(q0 + e * (12 + 27 * i), 474, 1130) for i in range(4 - abs(j))], 19, 18, 27, lambda i, *_, j=j: W.BLUE if i == 3 - abs(j) else GILL)
    f = W.unit(P[-1] - P[-3]); u = Z; s_ = np.cross(u, f)                    # the front end, which turns itself inside out
    for r, d in ((74, 30), (62, 58), (42, 80)):
        k = int(math.tau * r / 30)
        for q in range(k):
            t = q / k * math.tau; o = u * math.cos(t) + s_ * math.sin(t); w.part = "mouth"
            w.plate(hold(P[-1] + f * d + o * r, 474, 1130), W.unit(o + f * (0.3 + 0.02 * d)), f, (math.tau * r / k * 0.9, 22, 27), W.BLUE if r == 42 else GILL)


def burrow(w):
    """The sides of the tunnel, and the sand that it is in, in layers."""
    R = 700
    for i in range(62):
        d = 14 - 208 * i / 61; o = polar(d, 1) - polar(d, 0); o = W.unit(o); g = np.cross(Z, o)
        for t in np.linspace(math.pi * 0.62, math.pi * 1.38, 6):
            c = polar(d, R) + (o * math.sin(t) * 176 + Z * math.cos(t) * 176); w.part = "lining"
            w.plate(hold(c, 446, 1130), W.unit(o * math.sin(t) + Z * math.cos(t)), g, (72, 18, 39), W.BLUE if i % 6 == 0 else SAND)
    for lay in range(9):
        y = 60 - 118 * lay
        for i in range(-19, 20):
            x = 57 * i; r = math.hypot(x, y)
            if 548 < r < 868 or r < 520 or r > 1040:
                continue
            for z in (40, -60):
                p = at(x, y + 9 * math.sin(i * 0.7 + lay), z); w.part = "sand"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, Z, X, (62, 30, 52), W.BLUE if (i * 5 + lay * 3) % 11 == 0 else GILL if lay in (2, 5, 8) else SAND)
    for i in range(-17, 18):                                               # the top of the beach, in ripples
        for j in range(-6, 7):
            x, z = 62 * i, 64 * j; p = at(x, 150 + 16 * math.sin(j * 1.6 + 0.5 * math.sin(i * 0.6)), z); a = min(abs(abs(x) - 690), 999)
            if np.linalg.norm(p) < 1120 and math.hypot(x, z) > 470 and math.hypot(a, z - 120) > 150:
                w.part = "beach"
                w.plate(p, W.unit(at(0, 1, -0.35 * math.cos(j * 1.6))), X, (57, 22, 57), W.BLUE if j % 3 == 0 else GILL if j % 3 == 1 else SAND)


def heap(w):
    t = 0.0; c = at(690, 190, 120)
    for i in range(118):                                                   # its work
        r = 172 - 1.15 * i + 20 * math.sin(i * 0.9); r = max(24, r); t += 31 / max(40, r); y = 14 + 2.35 * i
        p = c + at(math.cos(t) * r, y, math.sin(t) * r); w.part = "cast"
        g = at(-math.sin(t), 0.1, math.cos(t)); o = at(math.cos(t), 0, math.sin(t))
        if np.linalg.norm(p) < 1140:
            w.plate(hold(p, 474, 1140), o, W.unit(g), (44, 42, 30), W.BLUE if i % 7 == 0 else WORM)
    for k in range(5):                                                     # and the dip where the sand goes in
        r = 60 + 34 * k; m = int(math.tau * r / 40)
        for q in range(m):
            t = q / m * math.tau; o = at(math.cos(t), 0, math.sin(t)); w.part = "dip"
            w.plate(hold(at(-690, 34 + 27 * k, 120) + o * r, 474, 1130), W.unit(Y - o * 0.8), at(-math.sin(t), 0, math.cos(t)), (36, 20, 36), W.BLUE if k == 4 else GILL)


def build(w):
    worm(w)
    heap(w)
    burrow(w)
    B.first(w, "mouth", "gill", "body", "cast", "dip", "lining", "sand", "beach")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-420, -60, 1080).tolist(), "target": at(-640, -120, 160).tolist(), "fov": 84},
    "heap": {"pos": at(480, 640, 900).tolist(), "target": at(660, 240, 120).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 560, -900).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crab", "Mass"), ("Tern", "Time"), ("Krill", "Charge"), ("Gull", "Space"))]
HIVES = []
