"""The underneath of a sociable weavers' nest, a haystack up a tree with the core below it and birds at the front doors.

It has been there for a hundred years.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "weaverflats"
SEED = 1439
NAME = "Ninety Flats and No Stairs"
DESCRIPTION = "It's one roof. They all built it, and their grandmothers built it, and it weighs as much as a car. Each pair's got a front door in the ceiling, with a short passage, and a round room, and it's twenty-three degrees in there whether it's snowing or on fire. There's always a falcon living in one of them. He doesn't pay. He eats the neighbours, a bit, but he also sits outside looking like a falcon, and it keeps the snakes down. If somebody hasn't been bringing straw then there's a meeting. Every few years a branch breaks and the whole street comes down on the sand, and they all stand and look at it, and then somebody goes and gets a straw."
SUBJECT = "A sociable weaver communal nest colony in an acacia."
PARTS = {"nucleus": "Birdhouses", "membrane": "Seacliff", "cytoplasm": ("Threshing", "even"), "sky": "Savanna"}
ORIGIN = {
    "maker": "living weavers who share one roof, and a living acacia strong enough",
    "today": "a street that hangs upside down",
    "needs": "a haystack with ninety front doors",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIRD, ACACIA, STRAW = W.TEAMS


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


def roof(u, v):
    """The haystack: u round it, v from the top (0) to the eaves (1)."""
    r = math.sin(v * 1.35) ** 0.8; return at(890 * r * math.cos(u), 1010 - 560 * (1 - math.cos(v * 1.35)) * 0.95, 560 * r * math.sin(u) - 40)


def nest(w):
    for k in range(9):                                                     # thatch, in courses, each over the next
        v0 = 0.10 + 0.105 * k; n = 14 + 9 * k
        for i in range(n):
            u = (i + 0.5 * (k % 2)) / n * math.tau; p = roof(u, v0); q = roof(u + 0.02 * math.sin(7 * i), v0 + 0.03); d = W.unit(q - p); o = W.unit(at(p @ X / 890, (p @ Y - 400) / 900, p @ Z / 560)); L = 5 + (i * 7 + k) % 3; V = [x for x in [p + d * 27 * j + o * (12 + 5 * j) for j in range(L)] if 474 < np.linalg.norm(x) < 1125]; w.part = "thatch"
            if len(V) > 1:
                w.rod(V, 40, 7, 27, lambda j, *_, N=len(V): W.BLUE if j == N - 1 and i % 3 == 0 else STRAW, normal=o, taper=lambda t: 1.15 - 0.35 * t)
    for i in range(420):                                                   # the ceiling, which is where the doors are
        a = i * W.GOLDEN; r = math.sqrt((i + 0.5) / 420); x, z = 845 * r * math.cos(a), 520 * r * math.sin(a) - 40; y = max(455, 0) + 26 * math.sin(0.02 * x) + 24 * math.cos(0.025 * z); p = at(x, y, z)
        if any(math.hypot(x - dx, z - dz) < 62 for dx, dz in DOORS) or np.linalg.norm(p) < 480:
            continue
        w.part = "ceiling"; w.plate(p, W.unit(-Y + ring(3 * i, 0.25)), ring(2.3 * i, 1) * np.array([1, 1, 1.0]), (46, 8, 40), W.BLUE if i % 12 == 0 else STRAW)
    for x, z in DOORS:
        for i in range(12):
            a = i / 12 * math.tau; w.part = "door"; p = at(x + 48 * math.cos(a), 440, z + 48 * math.sin(a))
            for j in range(2):
                w.plate(hold(p - Y * 24 * j, 474, 1125), at(math.cos(a), 0, math.sin(a)), Y, (24, 13, 23), ACACIA if j == 0 else W.BLUE if i % 4 == 0 else STRAW)


DOORS = [(x, z) for x, z in ((-640, 120), (-470, 260), (-330, 60), (-600, -90), (-190, 330), (0, 420), (200, 330), (330, 60), (470, 260), (640, 120), (600, -90), (-400, -230), (400, -230), (-20, 210))]


def bird(w, c, f, k, q, fly):
    f = W.unit(f); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "bird"
    for i, d in enumerate(W.fibonacci(30)):
        w.plate(hold(c + (s * d[0] * 34 + u * d[1] * 34 + f * d[2] * 54) * k, 474, 1140), W.unit(s * d[0] + u * d[1] + f * d[2] * 0.6), f if abs(d[2]) < 0.9 else u, (24 * k, 13, 24 * k), W.BLUE if i % 9 == 0 else BIRD)
    h = c + (f * 58 + u * 26) * k
    for i, d in enumerate(W.fibonacci(14)):
        w.part = "bird head"; w.plate(hold(h + d * 25 * k, 474, 1140), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (21 * k, 13, 21 * k), ACACIA if d @ f > 0.45 else BIRD)
    w.part = "beak"; w.rod([hold(h + f * (34 + 11 * i) * k, 474, 1145) for i in range(2)], 14, 14, 11, STRAW); w.part = "bird tail"; w.rod([hold(c - f * (62 + 17 * i) * k, 474, 1140) for i in range(3)], 24 * k, 11, 17 * k, BIRD, normal=u)
    for m in (-1, 1):
        if fly:
            for j in range(4):
                g = W.unit(s * m + u * (0.45 * math.sin(2 * q)) - f * 0.28 * j); w.part = "wing"; w.rod([hold(c + g * (36 + 21 * i) * k - f * 5 * j, 474, 1140) for i in range(7 - j)], 22 * k, 11, 21 * k, lambda i, *_, j=j: W.BLUE if i == 6 - j else BIRD, normal=u)
    if fly and q % 2 == 0:                                                 # fetching
        w.part = "a straw"; w.rod([hold(h + f * 52 * k + s * 24 * i, 474, 1145) for i in range(-4, 5)], 9, 9, 24, STRAW)


def acacia(w):
    T = curve([at(-160, 520, -620), at(-120, 200, -640), at(-60, -200, -640), at(0, -640, -560)], 640, 1080, 24); tube_(w, T, [(0, 92), (0.6, 100), (1, 150)], "trunk", 34, 11, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 9 == 0 else ACACIA, Z)
    for K in ([at(-160, 520, -620), at(-520, 600, -520), at(-840, 520, -380), at(-1000, 330, -260)], [at(-120, 430, -640), at(330, 560, -600), at(760, 560, -440), at(1000, 380, -240)]):
        P = curve(K, 640, 1090, 24); tube_(w, P, [(0, 64), (1, 26)], "bough", 30, 11, lambda t, f, i, q: W.BLUE if i % 7 == 6 else ACACIA, Z)
    for i in range(180):                                                   # sand, for when it comes down
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 180); p = at(r * math.cos(a), -640 - 0.00022 * r * r + 18 * math.sin(0.02 * r), r * math.sin(a)); w.part = "sand"
        if np.linalg.norm(p) < 1108:
            w.plate(p, Y, ring(0, 1), (100, 9, 60), W.BLUE if i % 8 == 0 else ACACIA)


def build(w):
    for q, (x, z) in enumerate(DOORS):                                     # looking out
        if q % 2 == 0:
            bird(w, at(x, 378, z), at(0.4 * math.sin(q), -1, 0.5), 0.95, q, False)
    for q, (x, y, z) in enumerate(((-760, 60, 420), (-560, -230, 560), (700, 120, 460), (520, -260, 620), (820, -180, 250), (-880, -120, 60), (120, -520, 640))):
        bird(w, at(x, y, z), at(-x * 0.6 + 200 * math.sin(3 * q), 500, 120), 1.45, q, True)
    nest(w)
    acacia(w)
    B.first(w, "beak", "bird head", "bird", "bird tail", "wing", "a straw", "door", "thatch", "ceiling", "trunk", "bough", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "doors": {"pos": at(60, -60, 900).tolist(), "target": at(-20, 470, 180).tolist(), "fov": 92},
    "one": {"pos": at(-560, -120, 980).tolist(), "target": at(-660, 0, 480).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("WeaverBird", "Mass"), ("Swallow", "Time"), ("Kestrel", "Charge"), ("Beetle", "Space"))]
HIVES = []
