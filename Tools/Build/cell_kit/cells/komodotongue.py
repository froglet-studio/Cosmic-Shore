"""A Komodo dragon going round the core like a belt, with its tongue out, asking the air about lunch.

Lunch was six miles away on Tuesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "komodotongue"
SEED = 1414
NAME = "Something Died on Tuesday"
DESCRIPTION = "It isn't in a hurry. It puts its tongue out, and the tongue's got two ends, and one end says it's a bit more to the left. So it goes a bit more to the left. That's how it does everything. The deer was bitten on Tuesday and thought it had got away, and so it had, it got four miles away and lay down. There are only a few islands with these on, and when somebody first told the museum about them the museum was very polite. It's as long as a car. It walks like something that's got its knees on sideways, with its tail writing a wavy line behind it. It can eat most of itself in one sitting. After that it won't need to talk to anybody until about March."
SUBJECT = "A Komodo dragon (monitor lizard) tasting the air with its forked tongue."
PARTS = {"nucleus": "Anyminutenow", "membrane": "Canyon", "cytoplasm": ("Antsforsupper", "even"), "sky": "Volcanoes"}
ORIGIN = {
    "maker": "living dragons, the sort with no fire, and something that died on Tuesday",
    "today": "a nose that's a tongue, and has a left and a right",
    "needs": "a hot island that a museum didn't believe in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SKIN, DUST, DRAGON = W.TEAMS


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
    a = math.radians(a); return at(r * math.cos(a), r * math.sin(a), z)


def dragon(w):
    P = curve([ring(272, 860, 40), ring(246, 820, 0), ring(218, 800, -30), ring(188, 780, -10), ring(158, 765, 20), ring(128, 770, 20), ring(98, 780, 0), ring(68, 775, 0), ring(44, 775, 30)], 640, 960, 27); n = len(P)
    b = tube_(w, P, [(0, 14), (0.25, 48), (0.45, 92), (0.62, 146), (0.80, 146), (0.92, 112), (1, 96)], "dragon", 34, 12, lambda t, f, i, q: SKIN if abs(f) > 2.35 else W.BLUE if i % 7 == 6 else DRAGON)
    for i in range(4, n - 2, 1):                                           # a wrinkled one, with a ridge
        t = i / (n - 1); r = float(np.interp(t, [0, 0.25, 0.45, 0.62, 0.8, 0.92, 1], [14, 48, 92, 146, 146, 112, 96])); w.part = "ridge"
        if i % 2 == 0:
            w.plate(hold(P[i] + W.unit(P[i]) * (r + 24), 474, 1120), Z, W.unit(P[i]), (30, 17, 26), W.BLUE if i % 8 == 0 else SKIN)
    c = ring(24, 800, 90); f = W.unit(ring(24 - 80, 1.0) + Z * 0.30); o = W.unit(P[-1]); s = W.unit(np.cross(o, f)); u = np.cross(f, s); w.part = "neck"
    N = curve([P[-1], ring(35, 785, 60), c], 640, 960, 24); tube_(w, N, [(0, 96), (0.6, 100), (1, 92)], "neck", 32, 15, lambda t, f, i, q: SKIN if abs(f) > 2.2 else W.BLUE if i % 4 == 3 else DRAGON)
    for i in range(13):                                                    # a long flat head
        x = -60 + 25 * i; r = [88, 98, 104, 104, 100, 96, 90, 84, 78, 71, 63, 52, 36][i]; m0 = 11 if i < 10 else 8
        for q in range(m0):
            a = q / m0 * math.tau; d = u * math.cos(a) * 0.72 + s * math.sin(a); low = math.cos(a) < -0.55; w.part = "head"; w.plate(hold(c + f * x + d * r - (u * 14 if low else 0), 474, 1135), W.unit(d), f, (math.tau * r / m0 * 0.8, 17, 24), W.BLUE if i in (2, 7) and q % 2 else SKIN if low else DRAGON)
    for m in (-1, 1):
        e = c + f * 90 + s * m * 82 + u * 50; o1 = W.unit(s * m + u * 0.5); w.part = "eye"; w.plate(hold(e, 474, 1140), o1, f, (34, 24, 32), SKIN); w.plate(hold(e + o1 * 22, 474, 1140), o1, f, (16, 17, 16), W.BLUE); w.part = "nostril"; w.plate(hold(c + f * 246 + s * m * 26 + u * 44, 474, 1140), W.unit(u + s * m * 0.5), f, (17, 17, 17), W.BLUE)
        T0 = c + f * 262; K = [T0 + f * 24 * i + u * 0.5 * i * i for i in range(5)]; F = K[-1]; w.part = "tongue"
        if m > 0:
            w.rod([hold(v, 474, 1135) for v in K], 34, 18, 24, SKIN, normal=u)
        w.rod([hold(F + f * 23 * i + s * m * (6 + 13 * i) + u * (2 + 1.6 * i * i) * (1 if m > 0 else -1), 474, 1140) for i in range(1, 8)], 21, 16, 23, lambda i, *_: W.BLUE if i == 6 else SKIN, normal=u, taper=lambda t: 1.2 - 0.6 * t)
    for i0, lean in ((int(0.86 * n), 0.35), (int(0.60 * n), -0.25)):        # knees on sideways
        g = W.unit(P[min(n - 1, i0 + 1)] - P[i0 - 1]); o = W.unit(P[i0])
        for m in (-1, 1):
            sw = lean * m; K = [P[i0] + Z * m * 110, P[i0] + Z * m * 235 + o * 20 + g * 90 * sw, P[i0] + Z * m * 300 - o * 90 + g * 190 * sw, P[i0] + Z * m * 290 - o * 185 + g * 250 * sw]; Q = curve(K, 500, 1000, 24); tube_(w, Q, [(0, 82), (0.4, 62), (1, 46)], "leg", 27, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else DRAGON, g)
            for j in range(-2, 3):
                d = W.unit(g + Z * m * (0.30 * j + 0.3) - o * 0.15); w.part = "claw"; w.rod([hold(Q[-1] + d * (46 + 19 * i) - o * 6 * i, 474, 1100) for i in range(4)], 18, 18, 19, lambda i, *_: SKIN if i > 1 else DRAGON)


def island(w):
    for i, (x, z) in enumerate([(70 * a + 35 * (b % 2), 66 * b) for a in range(-13, 14) for b in range(-13, 14)]):
        y = -930 + 26 * math.sin(0.009 * x + 1) * math.cos(0.008 * z) - 0.00003 * (x * x + z * z); p = at(x, y, z)
        if np.linalg.norm(p) < 1112:
            w.part = "dust"; w.plate(p, W.unit(at(0.14 * math.sin(3 * i), 1, 0.14 * math.cos(2 * i))), X, (62, 24, 58), W.BLUE if i % 9 == 0 else DUST)
    for q in range(3):                                                     # what's left of last time
        c = at(-330 + 300 * q, -850, 420 - 90 * q); w.part = "bone"
        for j in range(5):
            w.rod([hold(c + at(34 * j - 60 + 5 * i, 20 * i, (44 - 7 * abs(i - 2)) * (1 if j % 2 else -1) * 0.8), 500, 1105) for i in range(5)], 14, 16, 21, SKIN)
    for q in range(5):                                                     # palms, a long way off
        a = [0.35, 1.0, 2.2, 2.8, 4.71][q]; b0 = at(620 * math.cos(a), -900, -560 + 90 * math.sin(3 * q)); T = [b0 + at(16 * math.sin(0.3 * i + q), 27 * i, 0) for i in range(13)]; w.part = "palm"; w.rod([v for v in T if 500 < np.linalg.norm(v) < 1100], 28, 28, 25, lambda i, *_: W.BLUE if i % 4 == 3 else DUST)
        for k in range(8):
            t = k / 8 * math.tau; K = [T[-1] + at(math.cos(t) * 25 * i, 20 + 16 * i - 3.6 * i * i, math.sin(t) * 25 * i) for i in range(1, 8)]; w.rod([v for v in K if 500 < np.linalg.norm(v) < 1105] or [T[-1], T[-1] + Y * 20], 34, 15, 25, lambda i, *_: W.BLUE if i == 5 else DUST)


def build(w):
    dragon(w)
    island(w)
    B.first(w, "eye", "nostril", "tongue", "head", "neck", "claw", "leg", "dragon", "ridge", "bone", "palm", "dust")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, -60, 1080).tolist(), "target": at(780, 180, 160).tolist(), "fov": 76},
    "back": {"pos": at(-520, 620, 860).tolist(), "target": at(-520, 440, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gecko", "Mass"), ("Beetle", "Time"), ("Vinegaroon", "Charge"), ("Mouse", "Space"))]
HIVES = []
