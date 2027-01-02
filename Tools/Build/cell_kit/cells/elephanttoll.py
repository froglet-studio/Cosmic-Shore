"""An elephant with its trunk over the core and into the back of a lorry, and the lorry's full of sugar cane.

It's a toll. It's always been a toll.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "elephanttoll"
SEED = 1629
NAME = "It Is the Same for Everybody"
DESCRIPTION = "There's a road goes through a forest and all the sugar goes down it, on lorries, about four hundred a day, and there's an elephant. He's stood in the road. He's not cross, he's not doing anything, he's just stood where the road is. So you stop. And he comes round the side, he takes his time, and he has a feel along the top with his trunk, and he has some. He has about as much as you'd have in your arms. And then he stands back. And he lets you go. He does it with his ears, there you are, off you go. And the next one pulls up. They've got a man who stands on top now and hands it down. They all know him. There was a new driver, he thought he wouldn't stop, and they said, how did that go. And he said, he'd only looked at him. They put it down in the book at the factory, there's a line for it. It says elephant. It's about one per cent. And it's cheaper than the council."
SUBJECT = "A living Asian elephant taking sugar cane from a lorry on a road in Thailand."
PARTS = {"nucleus": "Twicealongthetop", "membrane": "Hecametostay", "cytoplasm": ("Cleanandjerk", "even"), "sky": "Notseenyou"}
ORIGIN = {
    "maker": "a living elephant, and four hundred lorries a day",
    "today": "a driver on the sugar run",
    "needs": "Highway 3259, in the forest at Ta Takiab",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOREST, LORRY, ELEPHANT = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def elephant(w):
    P = curve([at(980, 210, -280), at(880, 330, -150), at(760, 370, 0), at(660, 350, 110)], 760, 1040, 24); tube_(w, P, [(0, 170), (0.5, 230), (1, 180)], "elephant", 46, 12, lambda t, f, i, q: W.BLUE if i % 6 == 5 else ELEPHANT, Y)
    c = at(560, 390, 240); f = W.unit(at(-0.62, -0.10, 0.78)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (212, 232, 200), 430, (42, 14, 42), lambda i, d: W.BLUE if i % 14 == 0 else ELEPHANT)
    K = curve([c + f * 176 - u * 40, at(400, 620, 440), at(210, 760, 420), at(-60, 800, 370), at(-330, 720, 330), at(-520, 560, 320), at(-600, 400, 330)], 590, 900, 22); w.part = "trunk"; tube_(w, K, [(0, 92), (0.4, 64), (1, 40)], "trunk", 32, 14, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else ELEPHANT, Z); w.part = "taken"
    for q in range(5):                                                     # as much as you'd have in your arms
        V = [K[-1] + at(-150 + 48 * i, -30 + 20 * (q % 3) + 6 * math.sin(i + q), 10 + 18 * (q - 2)) for i in range(7)]; rd(w, V, 17, 17, 45, lambda i, *_: W.BLUE if i % 3 == 0 else LORRY)
    for m in (-1, 1):
        eye_(w, c + s * m * 176 + u * 46 + f * 128, W.unit(s * m + f * 0.8), u, 62, LORRY); w.part = "ear"
        for i in range(6):
            for j in range(6):
                a = math.radians(74 - 32 * j); R = 60 + 60 * i; p = c + s * m * (168 + R * math.cos(a)) + u * (20 + R * math.sin(a) * 1.05) - f * (30 + 12 * i)
                if 488 < np.linalg.norm(p) < 1112 and math.hypot(i, 0) > 0:
                    w.plate(p, W.unit(f + s * m * -0.2), s * m * math.cos(a) + u * math.sin(a), (R * 0.50, 13, 48), W.BLUE if i == 5 else ELEPHANT)
        w.part = "tusk"; T = [c + s * m * 100 + f * (158 + 24 * i) - u * (84 + 26 * i - 3.4 * i * i) for i in range(7)]; rd(w, T, 32, 32, 27, W.BLUE, taper=lambda t: 1.2 - 0.6 * t)
        for x, z in ((640, 150), (880, -190)):
            L = curve([at(x, 230, z + 96 * m), at(x + 6, -80, z + 98 * m), at(x + 2, -390, z + 100 * m), at(x + 2, -640, z + 104 * m)], 600, 1100, 25); tube_(w, L, [(0, 106), (0.6, 78), (1, 92)], "leg", 38, 7, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else ELEPHANT, Z)
            w.part = "nail"
            for g in (-1, 0, 1):
                w.plate(L[-1] + at(-50 if g else -64, 0, 80 + 10 * g) + Z * 10 * abs(g), Z, Y, (30, 22, 32), W.BLUE)


def lorry(w):
    for i in range(7):                                                     # the back of it
        for j in range(5):
            p = at(-620 - 62 * i, -520 + 66 * j, 230 - 6 * i); w.part = "side"; 
            if 484 < np.linalg.norm(p) < 1112:
                w.plate(p, Z, X, (58, 26, 61), W.BLUE if i % 3 == 0 else LORRY)
    for q in range(34):
        z = 200 - 74 * (q % 6); y = -170 + 48 * (q // 6) + 16 * math.sin(2 * q); V = [at(-520 - 56 * i, y + 10 * math.sin(i + q), z) for i in range(9)]; w.part = "cane"; rd(w, V, 34, 32, 53, lambda i, *_: W.BLUE if (i + q) % 4 == 0 else LORRY)
    for x in (-690, -900):
        c = at(x, -600, 250); w.part = "tyre"
        for i in range(16):
            a = i / 16 * math.tau; o = X * math.cos(a) + Y * math.sin(a); p = c + o * 82
            if np.linalg.norm(p) < 1115:
                w.plate(p, o, X * -math.sin(a) + Y * math.cos(a), (70, 28, 30), W.BLUE if i % 2 else LORRY)
    h, s = man_(w, at(-790, 60, 160), 190, W.unit(at(0.7, 0.2, 0.6)), FOREST, ELEPHANT, "man")
    for i in range(-14, 15):
        for j in range(10):
            p = at(72 * i, -730, -380 + 78 * j); w.part = "road"
            if np.linalg.norm(p) < 1106:
                w.plate(p, Y, X, (68, 8, 74), W.BLUE if j == 5 and i % 3 else FOREST)
    for q in range(9):                                                     # there's a forest
        x = -640 + 160 * q; V = [at(x + 12 * math.sin(i + q), -660 + 74 * i, -640 + 0.0004 * x * x) for i in range(20)]; w.part = "tree"; rd(w, V, 58, 22, 72, lambda i, *_: W.BLUE if i % 5 == q % 5 else FOREST)


def build(w):
    elephant(w)
    lorry(w)
    B.first(w, "eye", "tusk", "trunk", "taken", "nail", "ear", "head", "leg", "elephant", "manface", "man", "cane", "tyre", "side", "tree", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(300, 560, 1180).tolist(), "target": at(480, 380, 240).tolist(), "fov": 84},
    "lorry": {"pos": at(-820, 240, 1000).tolist(), "target": at(-700, -60, 200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Macaw", "Space"))]
HIVES = []
