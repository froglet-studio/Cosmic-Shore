"""A coot running across the top of a lake, over the core, with its big feet and a row of splashes behind it.

It can fly. It'd rather not.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "cootrun"
SEED = 1493
NAME = "It Does Not Really Want to Fly"
DESCRIPTION = "It's black, it's round, it's got a white thing on its front like a stamp. And it's cross. There's another one over there, by the reeds, and it's looking at it. So it puts its head down and it goes. It doesn't fly, flying's a lot of trouble, it's got to run to do it anyway. It runs. It runs on the water, flat out, slap slap slap slap, with its wings going and its neck stuck out, and its feet are enormous, they're green, they've got flaps down each toe like leaves, somebody drew them who was thinking about something else. The other one's seen it and it's running as well. Then they get there and they sit back on their tails and kick each other. Then they've forgotten. There's a nest somewhere with a crisp packet in it, and seven babies with red heads as if they'd been cooking."
SUBJECT = "A coot running along the water of a lake."
PARTS = {"nucleus": "Rollerskate", "membrane": "Bulrushes", "cytoplasm": ("Reedbed", "even"), "sky": "Couldifitried"}
ORIGIN = {
    "maker": "living coots, and another one over there",
    "today": "somebody small and cross with big feet",
    "needs": "a lake with somebody's footprints on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOOT, LAKE, COOT = W.TEAMS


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


def tube_(w, P, V, part, pane, thick, look, back=Y):
    b = B.Body(B.path(P), V, V, back=back); skin(w, b, len(P), pane, thick, lambda t, f, i, q: (part, look(t, f, i, q))); return b


def leg_(w, K, V, part, C, foot=None, pane=30, thick=15):
    Q = curve(K, 500, 1090, 25); tube_(w, Q, V, part, pane, thick, lambda t, f, i, q: foot if foot is not None and t > 0.86 else W.BLUE if i % 6 == 5 else C, Z); return Q


def face_(w, c, f, k, part, C, NOSE, long=5, wide=1.0):
    """A head: a ball, a muzzle, two eyes that can be found. Gives back its own three directions."""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part + " head"; ball(w, c, (s, u, f), (100 * k * wide, 98 * k, 112 * k), int(100 * k ** 1.3), (32 * k ** 0.4, 18, 32 * k ** 0.4), lambda i, d: W.BLUE if i % 9 == 0 else C)
    w.part = part + " nose"; w.rod([hold(c + f * (112 * k + 6 + 23 * i) - u * (10 + 4 * i) * k, 474, 1140) for i in range(long)], 66 * k * wide + 6, 56 * k + 6, 22, lambda i, *_: NOSE if i == long - 1 else W.BLUE if i % 3 == 2 else C, taper=lambda t: 1.15 - 0.45 * t)
    for m in (-1, 1):
        e = c + (W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * [106 * wide, 106, 116] if False else W.unit(s * m * 0.78 + u * 0.35 + f * 0.55) * 110) * k; o = W.unit(e - c); w.part = part + " eye"; w.plate(hold(e, 474, 1145), o, u, (38 * k + 6, 22, 38 * k + 6), NOSE); w.plate(hold(e + o * 22, 474, 1145), o, u, (17, 17, 17), W.BLUE)
    return s, u


def ring(a, r, z=0.0):
    return at(r * math.cos(a), r * math.sin(a), z)


def coot(w):
    P = curve([at(-430, 560, 0), at(-230, 640, 0), at(60, 700, 0), at(300, 690, 30), at(480, 700, 90)], 600, 880, 20); tube_(w, P, [(0, 70), (0.25, 178), (0.6, 190), (0.85, 100), (1, 74)], "coot", 32, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else COOT, Z)
    N = curve([at(440, 690, 70), at(620, 660, 140), at(760, 600, 210)], 640, 1010, 19); tube_(w, N, [(0, 84), (1, 62)], "neck", 25, 13, lambda t, f, i, q: W.BLUE if i % 5 == 4 else COOT, Z)
    c = at(800, 580, 240); f = W.unit(at(0.72, -0.42, 0.50)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (92, 88, 100), 150, (27, 15, 27), lambda i, d: COOT)
    for i in range(5):                                                     # like a stamp
        w.part = "stamp"; w.rod([hold(c + f * (100 - 12 * abs(i - 1)) + u * (92 - 24 * i) + s * 20 * j, 484, 1160) for j in (-1, 0, 1)], 24, 24, 20, W.BLUE, normal=f)
    w.part = "bill"; w.rod([hold(c + f * (112 + 20 * i) - u * (20 + 3 * i), 484, 1160) for i in range(4)], 44, 36, 20, FOOT, normal=u, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.35 + f * 0.35) * 96; w.part = "eye"; w.plate(hold(e, 484, 1160), W.unit(e - c), u, (32, 24, 32), FOOT)
        A = curve([at(190, 830, 130), at(60, 960, 240), at(-220, 960, 380), at(-540, 800, 480)], 700, 1080, 21) if m > 0 else curve([at(160, 850, -90), at(0, 960, -210), at(-240, 1000, -290), at(-520, 880, -330)], 700, 1080, 21); n = len(A)
        for i, p in enumerate(A):
            t = i / (n - 1); L = int(9 - 4 * t); dn = W.unit(-Y * 0.75 - X * 0.6) if m > 0 else W.unit(-X * 0.9 - Y * 0.25); nn = Z if m < 0 else W.unit(Z + Y * 0.5)
            for j in range(L):
                v = p + dn * 25 * j; w.part = "wing"
                if 492 < np.linalg.norm(v) < 1120:
                    w.plate(v, nn, dn, (19, 15, 23), W.BLUE if j == L - 2 else COOT)
    for j in range(-3, 4):
        d = W.unit(at(-1, 0.12, 0.12 * j)); w.part = "tail"; w.rod([hold(P[0] + d * (60 + 22 * i) + Z * 30 * j, 484, 1120) for i in range(5)], 27, 16, 22, lambda i, *_: W.BLUE if i == 3 else COOT, normal=Y)


def foot(w, K, o, up, z):
    L = curve(K, 484, 1080, 21); w.part = "shank"; w.rod(list(L), 52, 52, 21, lambda i, *_: W.BLUE if i % 5 == 4 else FOOT, taper=lambda t: 1.35 - 0.4 * t); e = L[-1]
    for a in (-0.62, 0.0, 0.62, math.pi):                                  # flaps down each toe
        d = W.unit(o * math.cos(a) + Z * math.sin(a)); s = np.cross(up, d); n = 11 if a < 3 else 5
        for i in range(n):
            wd = 30 + 34 * abs(math.sin(i * 1.05)) * (1 - 0.3 * i / n)
            for q in (-1, 0, 1):
                w.part = "toe"; v = e + d * (22 + 24 * i) + s * q * wd * 0.66
                if 484 < np.linalg.norm(v) < 1130:
                    w.plate(v, up, d, (wd * 0.60, 18, 22), W.BLUE if q == 0 and i % 3 == 2 else FOOT)


def lake(w):
    foot(w, [at(230, 540, 150), at(520, 300, 230), at(610, -60, 240), at(560, -430, 230)], W.unit(at(1, 0.15, 0.1)), Y, 1)
    foot(w, [at(-60, 540, -130), at(-420, 380, -40), at(-600, 180, 60), at(-690, 60, 130)], W.unit(at(-0.45, -0.85, 0.2)), W.unit(at(-0.85, 0.45, 0)), -1)
    for i in range(-13, 14):
        for j in range(-11, 12):
            x, z = 78 * i + 39 * (j % 2), 78 * j; d = min(math.hypot(x - a, z - b) for a, b in ((600, 230), (130, 120), (-330, 230), (-780, 120))); p = at(x, -520 - 0.00018 * (x * x + z * z) + 26 * math.exp(-(d / 130 - 1.3) ** 2 * 3), z); w.part = "lake"
            if 520 < np.linalg.norm(p) < 1100 and d > 70:
                w.plate(p, Y, X, (71, 13, 71), W.BLUE if 130 < d < 210 else LAKE)
    for a, b, y0 in ((600, 230, -500), (130, 120, -525), (-330, 230, -540), (-780, 120, -600)):   # slap slap slap slap
        for q in range(26):
            g = q * W.GOLDEN; r = 74 + 3.4 * q; d = W.unit(at(0.55 * math.cos(g), 1, 0.55 * math.sin(g))); V = [v for v in [at(a + r * math.cos(g), y0, b + r * math.sin(g)) + d * (18 + 21 * i) for i in range(3 + (3 * q) % 6)] if 500 < np.linalg.norm(v) < 1110]; w.part = "splash"
            if len(V) > 1:
                w.rod(V, 22, 18, 21, lambda i, *_: W.BLUE if i % 3 == 2 else LAKE, taper=lambda t: 1.2 - 0.6 * t)


def build(w):
    coot(w)
    lake(w)
    B.first(w, "eye", "stamp", "bill", "head", "toe", "shank", "neck", "coot", "wing", "tail", "splash", "lake")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(1000, 620, 740).tolist(), "target": at(800, 570, 230).tolist(), "fov": 74},
    "feet": {"pos": at(620, -240, 1120).tolist(), "target": at(560, -280, 240).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Swallow", "Charge"), ("Egret", "Space"))]
HIVES = []
