"""A penguin getting over the wall of an aquarium at night, and the core's the big light looking for it.

There's two of them holding a net. There's one of them holding a fish.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "penguinwall"
SEED = 1709
NAME = "It Was Six Foot Six, That Wall"
DESCRIPTION = "There's an aquarium in Tokyo, and there's a wall, it's two metres. And there's a hundred and thirty five penguins. And they've counted them, and there's a hundred and thirty four. And they've counted them again. And there's a man on a boat, he does the harbour, and he's seen a penguin. He's rung up, he's said, have you lost a penguin. And they've gone, no. And then they've gone, what did it look like. It'd got over the wall, and then it'd got over a fence, and it's one year old, it's only that big. It doesn't know how to get its own dinner. It's always come in a bucket. And they've given it a week. And it was eighty two days. It was up and down the bay. It was under the big bridge. It had its picture took. And they got it in the end, in a river, it was having a lie down. And they weighed it. It'd put weight on. They've put a bit more on the wall. It looks at it."
SUBJECT = "A Humboldt penguin escaping an aquarium over the wall at night in a searchlight, keepers with a net and a fish"
PARTS = {"nucleus": "Lefthandsideup", "membrane": "Foam", "cytoplasm": ("Fishbone", "even"), "sky": "Murk"}
ORIGIN = {
    "maker": "a living Humboldt penguin, one year old, and a wall",
    "today": "a man on a boat who does the harbour",
    "needs": "an aquarium by Tokyo Bay, in March 2012",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WALL, KEEPER, PENGUIN = W.TEAMS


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


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def penguin(w):
    P = curve([at(-560, 470, 30), at(-380, 620, 60), at(-60, 720, 100), at(240, 800, 170)], 600, 960, 21); tube_(w, P, [(0, 74), (0.3, 166), (0.75, 172), (1, 112)], "penguin", 42, 22, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 17 == 0 else PENGUIN, Z)
    c = at(330, 850, 260); f = W.unit(at(0.68, 0.06, 0.72)); s, u = hd(w, c, f, (122, 116, 124), 230, (34, 26, 34), lambda i, d: KEEPER if 0.28 < d @ f < 0.62 else W.BLUE if i % 15 == 0 else PENGUIN); w.part = "beak"; w.rod([hold(c + f * (118 + 21 * k) - u * (6 + 1.6 * k * k), 500, 1118) for k in range(7)], 62, 58, 21, lambda k, *_: W.BLUE if k == 4 else WALL, taper=lambda t: 1.2 - 0.65 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 32 + f * 66, W.unit(s * m + f * 0.8), u, 50, WALL); d = W.unit(at(0.44 * m + 0.10, -0.86, 0.34 if m > 0 else 0.10)); b = at(120 + 190 * m, 700, 260 if m > 0 else 200); w.part = "flipper"; rd(w, [b + d * 28 * k for k in range(12)], 106, 34, 28, lambda k, *_: W.BLUE if k in (4, 11) else PENGUIN, normal=Z, taper=lambda t: 1.1 - 0.55 * t)
        w.part = "foot"; F0 = at(-610, 430 + 64 * m, 120)
        for g in (-1, 0, 1):
            rd(w, [F0 + W.unit(at(-0.8, 0.25 * m + 0.36 * g, 0.2)) * (24 + 25 * k) for k in range(5)], 36, 32, 25, lambda k, *_: W.BLUE if k == 4 else WALL)


def wall(w):                                                               # it's two metres
    for j in range(17):
        for i in range(-12, 13):
            y = 480 - 76 * j; x = 92 * i + 46 * (j % 2); z = -330 - 0.00016 * x * x; p = at(x, y, z)
            if 505 < np.linalg.norm(p) < 1100:
                w.part = "wall"; w.plate(p, Z, X, (68, 14, 84), W.BLUE if j == 0 or (5 * i + 3 * j) % 17 == 0 else WALL)
    for r, n, k, C in ((470, 48, 44, KEEPER), (522, 52, 46, W.BLUE)):      # the big light looking for it
        for i in range(n):
            a = i / n * math.tau; w.part = "light"; w.plate(ring(a, r, 230), W.unit(ring(a, 1) + Z * 0.3), Z, (math.tau * r / n * 0.88, 28, 84), C)
    for m in (-1, 1):
        w.part = "yoke"; rd(w, list(curve([at(560 * m, 40, 60), at(600 * m, -300, 30), at(330 * m, -610, 20), at(30 * m, -690, 20)], 500, 900, 25)), 66, 60, 25, lambda k, *_: W.BLUE if k % 6 == 5 else KEEPER)
    for q, (x, z, h) in enumerate(((-660, 520, 420), (-400, 700, 400), (640, 560, 430))):
        b = at(x, -700, z); hh, s = man_(w, b, h, W.unit(at(-0.2 * x / 600, 0.95, 0.25)), KEEPER, PENGUIN, "keeper")
        if q == 1:
            continue
        w.part = "pole"; o = 1 if x > 0 else -1; T = [at(x + o * 100, -480 + 27 * k, z + 30) for k in range(24)]; rd(w, T, 28, 28, 27, lambda k, *_: W.BLUE if k % 6 == 5 else KEEPER); c = T[-1] + Y * 110
        if q == 0:
            for j in range(5):
                rr = 104 - 15 * j; n = max(6, int(math.tau * rr / 40)); w.part = "net"
                for i in range(n):
                    a = i / n * math.tau; p = c + ring(a, rr) - Z * 34 * j; w.plate(p, ring(a, 1), Z, (24, 24, 32), W.BLUE if j == 0 else KEEPER) if np.linalg.norm(p) < 1106 else None
        else:
            w.part = "fish"; ball(w, T[-1] + Y * 70, (X, Y, Z), (54, 92, 34), 40, (28, 26, 28), lambda i, d: W.BLUE if i % 5 == 0 else WALL)
    for i in range(560):
        a = i * W.GOLDEN; r = 860 * math.sqrt((i + 0.5) / 560); p = at(r * math.cos(a), -820 + 14 * math.sin(3 * i), r * math.sin(a)); w.part = "rock"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + X * 0.3 * math.sin(2 * i) + Z * 0.3 * math.cos(5 * i)), X, (60, 22, 60), W.BLUE if i % 9 == 0 else WALL)
    for q in range(9):                                                     # a hundred and thirty four
        a = math.radians(24 + 16.5 * q); b = at(560 * math.cos(a), -770, 560 * math.sin(a) + 20); w.part = "others"; rd(w, [b + Y * 25 * k for k in range(6)], 62, 56, 25, lambda k, *_: KEEPER if k == 4 else W.BLUE if k == 2 else PENGUIN, taper=lambda t: 1.15 - 0.45 * t)


def build(w):
    penguin(w)
    wall(w)
    B.first(w, "eye", "beak", "head", "penguin", "flipper", "foot", "light", "yoke", "keeperface", "keeper", "pole", "net", "fish", "others", "wall", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 820, 1120).tolist(), "target": at(200, 660, 200).tolist(), "fov": 80},
    "keepers": {"pos": at(-420, -160, 1240).tolist(), "target": at(-260, -240, 360).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Krill", "Time"), ("Gull", "Charge"), ("Squid", "Space"))]
HIVES = []
