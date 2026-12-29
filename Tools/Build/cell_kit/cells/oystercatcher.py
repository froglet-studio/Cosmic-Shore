"""An oystercatcher standing over the core with its bill in a mussel, hitting it.

He has a good idea where the weak bit is.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "oystercatcher"
SEED = 1442
NAME = "His Father Was a Hammerer"
DESCRIPTION = "There are two sorts. There are hammerers and there are stabbers. A stabber waits till the mussel's open a crack and goes in with the point, very quick, and cuts the string. A hammerer turns it over on a hard bit of sand and hits it. It depends who brought you up. If you went about with your father for the first six weeks, and he hammered, then you hammer, and your bill gets a blunt end, and there's no going over to the other lot. They don't marry each other much. He's got orange eyes and an orange nose and pink legs and he looks as if somebody's dressed him up for a party with only the one set of felt tips. He can live to be forty. That's a great many mussels, and he's never once had an oyster."
SUBJECT = "An oystercatcher hammering open a mussel."
PARTS = {"nucleus": "Pearldive", "membrane": "Mangrove", "cytoplasm": ("Tideline", "even"), "sky": "Seaside"}
ORIGIN = {
    "maker": "living oystercatchers, and mussels with a weak bit",
    "today": "a trade that's handed down",
    "needs": "a beach with somebody knocking on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BLACK, SHORE, BILL = W.TEAMS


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


def oystercatcher(w):
    P = curve([at(-800, 420, 0), at(-560, 560, 0), at(-200, 660, 10), at(160, 670, 20), at(430, 620, 40)], 620, 950, 23); tube_(w, P, [(0, 40), (0.18, 110), (0.5, 178), (0.8, 160), (1, 104)], "body", 36, 15, lambda t, f, i, q: BLACK if i % 5 != 4 else W.BLUE, Z)
    N = curve([P[-1], at(590, 570, 90), at(700, 420, 150), at(740, 260, 200)], 620, 960, 22); tube_(w, N, [(0, 102), (0.5, 78), (1, 70)], "neck", 29, 15, lambda t, f, i, q: W.BLUE if i % 5 == 4 else BLACK, Z)
    c = N[-1] + at(6, -52, 26); f = W.unit(at(-0.10, -0.93, 0.28)); s = W.unit(np.cross(f, X)); u = np.cross(s, f); u = u if u @ X > 0 else -u; w.part = "head"; ball(w, c, (s, u, f), (92, 92, 104), 110, (28, 16, 28), lambda i, d: W.BLUE if i % 12 == 0 else BLACK)
    B0 = [hold(c + f * (102 + 22 * i), 474, 1140) for i in range(18)]; w.part = "bill"; w.rod(B0, 62, 54, 22, lambda i, *_: W.BLUE if i % 6 == 5 else BILL, taper=lambda t: 1.2 - 0.55 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.9 + f * 0.30 + u * 0.15) * 100; d = W.unit(e - c); w.part = "eye"
        for i in range(8):
            a = i / 8 * math.tau; t1 = W.unit(np.cross(d, f)); t2 = np.cross(d, t1); w.plate(hold(e + (t1 * math.cos(a) + t2 * math.sin(a)) * 30, 474, 1145), d, t1 * math.cos(a) + t2 * math.sin(a), (23, 20, 20), BILL)
        w.plate(hold(e + d * 12, 474, 1145), d, f, (27, 22, 27), W.BLUE)
        for j in range(7):                                                 # a folded wing, with a white bar
            w.part = "wing"; V = [at(330 - 27 * i, 640 - 26 * j + 0.012 * (i - 12) ** 2 * 6 - 4 * i, m * (178 + 10 * math.sin(0.2 * i) - 5 * j)) for i in range(34 - 3 * j)]; w.rod([hold(v, 474, 1125) for v in V], 25, 13, 27, lambda i, *_, j=j: W.BLUE if j == 3 else BLACK, normal=Z)
        x = 60 * m; K = [at(-40 + 330 * m, 500, 40 * m), at(-10 + 430 * m, 190, 60 * m), at(20 + 440 * m, -140, 70 * m), at(0 + 430 * m, -430, 90 * m)]; Q = curve(K, 480, 900, 23); tube_(w, Q, [(0, 60), (0.3, 34), (0.55, 40), (0.65, 30), (1, 32)], "leg", 24, 14, lambda t, f1, i, q: W.BLUE if i % 9 == 8 else BILL, Z)
        for g in (-0.55, 0, 0.55):
            d = W.unit(at(math.cos(g), -0.10, math.sin(g) + 0.25)); w.part = "toe"; w.rod([hold(Q[-1] + d * (24 + 21 * i), 474, 1120) for i in range(6)], 32, 24, 21, lambda i, *_: W.BLUE if i == 5 else BILL)


def mussel(w):
    c = at(610, -350, 420)
    for m in (-1, 1):                                                      # two halves, and a gap that wasn't there before
        for i in range(8):
            t = i / 7; hw = 104 * math.sin(math.pi * min(1, 0.16 + 0.72 * t)) ** 0.8; c0 = max(2, round(2 * hw / 30))
            for j in range(c0):
                v = -1 + 2 * (j + 0.5) / c0; h = 58 * math.sqrt(max(0, 1 - v * v)) * math.sin(math.pi * min(1, 0.2 + 0.7 * t)); p = c + X * (150 - 40 * i) * 1.0 + W.unit(Y * 0.35 + Z) * v * hw + W.unit(Y - Z * 0.35) * m * (h + 14 + 9 * t); w.part = "mussel"; w.plate(hold(p, 474, 1140), W.unit(Y - Z * 0.35) * m + W.unit(Y * 0.35 + Z) * v * 0.8, X, (2 * hw / c0 * 0.9, 16, 36), W.BLUE if i in (2, 5) else SHORE)


def shore(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 76 * j; p = at(x, -530 + 16 * math.sin(0.021 * x + 0.03 * z) - 0.0002 * (x * x + z * z), z); w.part = "sand"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + X * 0.2 * math.cos(0.021 * x + 0.03 * z)), X, (68, 9, 68), W.BLUE if int((0.021 * x + 0.03 * z) / math.tau * 3 + 90) % 4 == 0 else SHORE)
    for q in range(26):                                                    # the ones he's done
        a = q * W.GOLDEN; r = 420 + 460 * ((q * 0.7549) % 1); c = at(r * math.cos(a), -490 - 0.0002 * r * r, r * math.sin(a)); d = W.unit(at(math.cos(3 * q), 0.1, math.sin(3 * q))); w.part = "shell"
        if math.hypot(c @ X - 610, c @ Z - 420) < 240 or np.linalg.norm(c) < 520:
            continue
        for m in (-1, 1):
            w.rod([hold(c + d * 23 * i + np.cross(Y, d) * 34 * m + Y * 6 * abs(i - 2), 474, 1105) for i in range(5)], 58, 14, 23, lambda i, *_: W.BLUE if i == 2 else BLACK, normal=W.unit(Y + np.cross(Y, d) * 0.5 * m), taper=lambda t: 0.5 + 0.7 * math.sin(math.pi * t))


def build(w):
    oystercatcher(w)
    mussel(w)
    shore(w)
    B.first(w, "eye", "bill", "mussel", "head", "neck", "wing", "toe", "leg", "body", "shell", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(900, 140, 980).tolist(), "target": at(720, 120, 240).tolist(), "fov": 76},
    "mussel": {"pos": at(560, -120, 1040).tolist(), "target": at(610, -330, 420).tolist(), "fov": 70},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Coral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Tern", "Time"), ("Crab", "Charge"), ("Scallop", "Space"))]
HIVES = []
