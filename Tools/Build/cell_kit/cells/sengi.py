"""A sengi on the road that it keeps clear, standing over the core with its nose down to a leaf that has blown across.

It is about the size of a tangerine and it has a road system.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sengi"
SEED = 1277
NAME = "Somebody Has to Keep the Road Clear"
DESCRIPTION = "It has long legs and a nose like a very small elephant's, and it runs everywhere, because everything wants to eat it. So it has made roads. They go from the bush to the other bush and round by the ants. Every morning before breakfast it does all of them, and flicks off each leaf and twig with one foot, since if you trip over at that speed you are somebody's lunch. There is a leaf on it now. It was clear a minute ago."
PARTS = {"nucleus": "Dandelionclock", "membrane": "Veins", "cytoplasm": ("Leaf", "streams"), "sky": "Burrow"}
ORIGIN = {
    "maker": "a living sengi, out sweeping",
    "today": "a creature that builds a road and looks after it",
    "needs": "litter on the ground that something minds about",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LITTER, ROAD, FUR = W.TEAMS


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


def sengi(w):
    P = curve([at(520, 420, -40), at(400, 640, -20), at(130, 770, 10), at(-170, 740, 50), at(-400, 590, 110)], 640, 1000, 28); n = len(P)
    b = B.Body(B.path(P), [(0, 110), (0.25, 186), (0.6, 170), (0.85, 132), (1, 112)], [(0, 110), (0.25, 176), (0.6, 160), (0.85, 130), (1, 112)], back=Y)
    skin(w, b, n, 40, 19, lambda s, f, i, q: ("body", W.BLUE if abs(f) > 2.3 or (i % 5 == 0 and abs(f) < 0.9) else FUR))
    c = at(-540, 470, 230); f = W.unit(at(-0.52, -0.52, 0.68)); u = W.unit(Y - f * (Y @ f)); s = np.cross(u, f); w.part = "head"
    ball(w, c, (s, u, f), (132, 126, 168), 230, (37, 24, 37), lambda q, d: W.BLUE if d[1] < -0.55 else FUR)
    N = curve([c + f * 130 - u * 20, at(-690, 250, 380), at(-700, 20, 420), at(-600, -230, 420), at(-470, -400, 400)], 520, 1130, 26); k = len(N)      # the nose
    skin(w, B.Body(B.path(N), [(0, 66), (0.3, 42), (1, 24)], [(0, 66), (0.3, 42), (1, 24)], back=X), k, 24, 19, lambda s_, f_, i, q: ("nose", W.BLUE if i % 4 == 3 else FUR))
    w.part = "tip"
    ball(w, N[-1], (X, Y, Z), (36, 32, 36), 18, (25, 20, 25), LITTER)
    for m in (-1, 1):
        n_ = W.unit(s * m * 0.80 + f * 0.40 + u * 0.36); a_ = W.unit(np.cross(n_, u)); b_ = np.cross(a_, n_); w.part = "eye"
        ball(w, hold(c + n_ * 130, 474, 1140), (a_, b_, n_), (46, 46, 28), 24, (27, 20, 27), LITTER)
        for q in range(11):
            t = q / 11 * math.tau; w.part = "ring"
            w.plate(hold(c + n_ * 132 + (a_ * math.cos(t) + b_ * math.sin(t)) * 68, 474, 1140), n_, W.unit(a_ * math.cos(t) + b_ * math.sin(t)), (30, 22, 20), W.BLUE)
        e = c - f * 60 + s * m * 120 + u * 150; g_ = W.unit(u + s * m * 0.45 - f * 0.2); fn = W.unit(f + s * m * 0.35); b__ = W.unit(np.cross(fn, g_))
        for i in range(-3, 4):
            for j in range(-2, 3):
                r = (i / 3.5) ** 2 + (j / 2.6) ** 2
                if r > 1:
                    continue
                w.part = "ear"
                w.plate(hold(e + g_ * 32 * i + b__ * 32 * j - fn * 24 * (1 - r), 480, 1140), fn, g_, (29, 24, 29), W.BLUE if r < 0.3 else FUR)
        H = curve([at(420, 520, m * 120), at(600, 240, m * 170), at(470, -40, m * 180 + 40), at(640, -330, m * 190 + 20), at(560 - 40 * m, -590, m * 190 + 60)], 520, 1060, 28); k = len(H)      # back legs like a deer's
        skin(w, B.Body(B.path(H), [(0, 120), (0.3, 84), (0.5, 40), (1, 26)], [(0, 104), (0.3, 72), (0.5, 38), (1, 26)], back=Z), k, 30, 19, lambda s_, f_, i, q: ("leg", W.BLUE if i % 7 == 6 else FUR))
        A = curve([at(-300, 600, m * 110 + 60), at(-460, 280, m * 170 + 60), at(-520, -60, m * 190 + 40), at(-440 + 90 * m, -400, m * 150 + 100), at(-330 + 130 * m, -590 + 60 * (m > 0), m * 130 + 130)], 520, 1060, 28); k = len(A)
        skin(w, B.Body(B.path(A), [(0, 78), (0.35, 40), (1, 24)], [(0, 74), (0.35, 38), (1, 24)], back=Z), k, 26, 19, lambda s_, f_, i, q: ("arm", W.BLUE if i % 7 == 6 else FUR))
        for F in (H[-1], A[-1]):
            for d in (-0.4, 0, 0.4):
                w.part = "toe"
                w.rod([hold(F + at(-math.cos(d), -0.05, math.sin(d)) * (16 + 25 * j), 520, 1130) for j in range(4)], 22, 24, 24, lambda j, *_: W.BLUE if j == 3 else FUR)
    T = curve([P[0], at(720, 250, -170), at(880, -40, -240), at(900, -330, -250), at(760, -560, -300)], 600, 1090, 28); w.part = "tail"
    w.rod([hold(p, 560, 1130) for p in T], 46, 46, 28, lambda i, *_: W.BLUE if i % 5 == 4 else FUR, taper=lambda t: 1.1 - 0.6 * t)


def road(w):
    """A road, swept, with the leaves in two banks along it. It goes off and round the back."""
    H = lambda x, z: 175 * math.sin(0.0042 * x + 0.4)
    for i in range(-22, 23):
        for j in range(-22, 23):
            x, z = 50 * (i + 0.5 * (j % 2)), 50 * j; p = at(x, -690 - 30 * math.sin(0.006 * x + 1), z); r = np.linalg.norm(p); e = abs(z - H(x, z) - 40)
            if not 640 < r < 1130:
                continue
            if e < 270:
                w.part = "road"
                w.plate(p, Y, X, (46, 18, 46), W.BLUE if 232 < e or (i + 2 * j) % 11 == 0 else ROAD)
            else:                                                          # leaves, any way up
                h = 60 * math.exp(-((e - 345) / 95) ** 2); k = i * 7 + j * 13; w.part = "litter"
                n_ = W.unit(at(0.55 * math.sin(k * 1.3), 1, 0.55 * math.cos(k * 2.1))); g = W.unit(np.cross(n_, at(math.cos(k), 0, math.sin(k))))
                w.plate(hold(p + Y * h, 600, 1135), n_, g, (34, 18, 66), W.BLUE if k % 9 == 0 else LITTER)
    for q, d in enumerate(W.fibonacci(2500)):
        if d @ Y > -0.72:
            continue
        w.part = "under"
        w.plate(d * 1148, -d, W.unit(np.cross(d, Z)), (54, 16, 54), W.BLUE if q % 8 == 0 else ROAD)


def leaf(w):
    """The one that it has found, and the ones that it has just seen to."""
    def one(o, n_, g, L):
        n_ = W.unit(n_); g = W.unit(g - n_ * (g @ n_)); e = np.cross(n_, g)
        for i in range(-L, L + 1):
            h = math.cos(i / (L + 0.7) * math.pi / 2) ** 0.75; w.part = "rib"
            w.plate(hold(o + g * 28 * i, 480, 1140), n_, g, (18, 24, 27), W.BLUE); w.part = "leaf"
            for m in (-1, 1):
                w.plate(hold(o + g * 28 * i + e * m * (18 + 38 * h) + n_ * 14 * h, 480, 1140), W.unit(n_ - e * m * 0.35), g, (68 * h, 17, 26), LITTER)
    one(at(-390, -520, 470), at(0.05, 0.55, 0.83), at(1, 0.25, 0), 7)
    for q in range(13):                                                    # in the air
        a = 0.5 + q * 0.47; R = 760 + 70 * (q % 4); p = at(math.cos(a) * R, 60 + 95 * (q % 6) - 260, -abs(math.sin(a)) * R * 0.9 - 40)
        one(p, at(math.sin(q * 2.1), 0.6, math.cos(q * 1.7)), at(math.cos(q), 0.4, math.sin(q)), 2 + q % 3)


def build(w):
    sengi(w)
    road(w)
    leaf(w)
    B.first(w, "eye", "tip", "ring", "ear", "head", "nose", "toe", "arm", "leg", "tail", "body", "rib", "leaf", "road", "litter", "under")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 20, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 420, 860).tolist(), "target": at(-560, 400, 260).tolist(), "fov": 94},
    "road": {"pos": at(-420, -300, 1060).tolist(), "target": at(-200, -600, 200).tolist(), "fov": 104},
    "behind": {"pos": at(460, 300, -1020).tolist(), "target": at(0, -60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Fiddlehead", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.5},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Wisp", "Charge"), ("Tadpole", "Space"))]
HIVES = []
