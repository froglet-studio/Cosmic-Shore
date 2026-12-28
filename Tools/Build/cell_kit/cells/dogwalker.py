"""Looking down on nine dogs going nine ways, and the core's where all the leads have got to.

There's somebody in there. He's doing his best.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogwalker"
SEED = 1683
NAME = "He Said He Could Manage Nine"
DESCRIPTION = "He's put a card in the window. It's eight pounds an hour, and he's thought, well, if you had nine of them. So he's got nine. He's got them all on leads, he's got the leads in the one hand and he's got the bags in the other. And it's going very well. He's got as far as the gate. And there's a squirrel. So that's three of them off that way. And there's one sat down. There's always one sits down. And there's a little one gone round the back of him and through his legs and round again, and that's Trevor, he does it on purpose. And the big one's seen somebody he knows. And they've all gone tight, all at once, all the way round, like a tent. And he's in the middle of it. He's got a lead round his neck and there's one round the bin. There's a lady on the bench, she's put her sandwich down. And the squirrel's come back. It's sat on the bin. It just wanted to see."
SUBJECT = "A professional dog walker with nine dogs on leads, all pulling different ways and tangled round him in a park, seen from above."
PARTS = {"nucleus": "Onceroundtheblock", "membrane": "Justtheonebiscuit", "cytoplasm": ("Paw", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "nine living dogs, and a card in a window",
    "today": "a lady with a sandwich",
    "needs": "a park, at about ten past nine",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, LEADS, DOG = W.TEAMS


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


def dog(w, a, r, k, q):
    """one of them from on top, going straight out, with its nose at the far end"""
    d = W.unit(ring(a + 0.25 * math.sin(2.7 * q), 1)); p = ring(a, r, 130 + 50 * (q % 2)); s = W.unit(np.cross(Z, d)); u = Z
    P = curve([p - d * 104 * k, p - d * 20 * k + s * 8, p + d * 84 * k], 505, 1090, 21); tube_(w, P, [(0, 56 * k), (0.4, 62 * k), (1, 56 * k)], "dog", 30, 17, lambda t, f, i, v: W.BLUE if (i + q) % (3 + q % 3) == 0 else DOG, Z)
    c = p + d * 158 * k + u * 26; w.part = "head"; ball(w, c, (s, u, d), (58 * k, 50 * k, 62 * k), 66, (28, 17, 28), lambda i, e: W.BLUE if (i + q) % 9 == 0 else DOG); w.part = "snout"; w.rod([hold(c + d * (62 * k + 20 * i), 500, 1122) for i in range(3)], 42 * k, 40, 20, lambda i, *_: LEADS if i == 2 else W.BLUE if q % 2 else DOG)
    w.part = "ear"
    for m in (-1, 1):
        rd(w, [c + s * m * (48 * k + 23 * i) - d * (10 + 8 * i) + u * (22 - 8 * i) for i in range(2 + q % 3)], 40 * k, 24, 23, LEADS if q % 3 == 0 else DOG, normal=u); w.part = "leg"
        for g in (-1, 1):
            rd(w, [p + d * (66 * g * k + 11 * i * m * g) + s * m * (62 * k + 25 * i) - u * 26 for i in range(4)], 34, 32, 25, lambda i, *_: W.BLUE if i == 3 else DOG)
        w.part = "ear"
    w.part = "tail"; rd(w, [p - d * (118 * k + 24 * i) + s * 26 * math.sin(0.8 * i + q) + u * 10 * i for i in range(5)], 26, 24, 26, lambda i, *_: W.BLUE if i == 4 else DOG); w.part = "collar"
    n = p + d * 104 * k
    for i in range(10):
        b = i / 10 * math.tau; o = s * math.cos(b) + u * math.sin(b); w.plate(n + o * 66 * k, o, d, (36 * k, 24, 24), LEADS)
    return n + u * 70


def walk(w):
    for q in range(9):                                                     # so he's got nine
        a = math.radians(8 + 40 * q); k = (1.15, 0.8, 1.3, 0.9, 1.2, 0.75, 1.3, 1.0, 0.85)[q]; e = dog(w, a, 770 + 20 * (q % 3), k, q); w.part = "lead"
        b = a + (0.9 if q % 2 else -0.7); L = curve([e, ring(a, 640, 260), ring(a + (b - a) * 0.4, 530, 250), ring(b, 516, 190), ring(b + (b - a) * 0.7, 512, 130 - 30 * (q % 3))], 500, 1000, 24); w.rod(list(L), 26, 24, 24, lambda i, *_: W.BLUE if i % 6 == 0 else LEADS)
    for i in range(720):
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 720); p = ring(a, r, -150 - 40 * math.sin(r / 140)); w.part = "path" if 470 < r < 640 else "grass"
        if 500 < np.linalg.norm(p) < 1104:
            w.plate(p, Z, ring(1.7 * i, 1), (56, 26, 56), W.BLUE if i % 9 == 0 else LEADS if 470 < r < 640 else PARK)
    for q in range(8):
        a = math.radians(28 + 45 * q); c = ring(a, 960, -40); w.part = "bush"
        ball(w, c, (X, Y, Z), (74, 74, 66), 46, (34, 20, 34), lambda i, d: W.BLUE if i % 7 == 0 else PARK)
    b = at(560, -760, -60); w.part = "bench"                               # there's a lady on the bench
    for j in range(4):
        rd(w, [b + at(-120 + 48 * k, 38 * j, 26 + 14 * (j > 2)) for k in range(6)], 30, 28, 46, lambda k, *_: W.BLUE if k in (0, 5) else LEADS)


def build(w):
    walk(w)
    B.first(w, "snout", "head", "collar", "ear", "dog", "leg", "tail", "lead", "bench", "bush", "path", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "dogs": {"pos": at(560, 560, 1040).tolist(), "target": at(420, 420, 80).tolist(), "fov": 84},
    "low": {"pos": at(-860, -420, 700).tolist(), "target": at(-420, -200, 80).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
