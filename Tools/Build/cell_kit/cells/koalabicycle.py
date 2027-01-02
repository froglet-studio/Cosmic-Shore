"""A koala standing up against a bicycle with the core for the middle of the wheel, drinking out of somebody's bottle.

It walked out into the road and stopped them. It isn't usually like that.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "koalabicycle"
SEED = 1586
NAME = "It Flagged Down a Bicycle"
DESCRIPTION = "They don't drink. That's what it means, the name, somebody told me, it means no drink. They get it all out of the leaves. But it was forty-four degrees that week, and there wasn't any in the leaves. And there's some people coming down the hill on bicycles, and there's one sat in the middle of the road. So they stopped. They thought it'd go away, that's what they do, they go up a tree. It came towards them. It walked up to the first bicycle and it put its hand on the wheel and it climbed up the front of it, and it looked her in the face. She'd got a bottle. She tipped it up, and it took hold of it. It took hold of her hand as well. It had the lot. It had his too. They're all just stood there in the sun with their helmets on and nobody's saying a word. You could hear it swallowing. And then it got down and it went off into the trees, and nobody's going to believe them."
SUBJECT = "Thirsty koala stopping cyclists in a heatwave near Adelaide and drinking from a water bottle, bicycle wheel."
PARTS = {"nucleus": "Movealongplease", "membrane": "Motorworks", "cytoplasm": ("Zipalong", "even"), "sky": "Hearth"}
ORIGIN = {
    "maker": "a living koala, and a bicycle",
    "today": "somebody who hadn't had a drink since Tuesday",
    "needs": "a hot road near Adelaide, in December",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, BICYCLE, KOALA = W.TEAMS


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


def koala(w):
    P = curve([at(640, -560, 210), at(680, -330, 230), at(650, -60, 260), at(590, 120, 290)], 640, 830, 21); tube_(w, P, [(0, 170), (0.35, 196), (0.8, 150), (1, 116)], "koala", 35, 10, lambda t, f, i, q: W.BLUE if i % 7 == 6 else KOALA, X)
    c = at(560, 330, 380); f = W.unit(at(-0.16, 0.18, 0.96)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (210, 184, 178), 420, (35, 15, 35), lambda i, d: W.BLUE if i % 15 == 0 else KOALA); w.part = "nose"
    for i in range(5):
        w.plate(c + f * (196 - 5 * abs(i - 2)) + u * (30 - 34 * i), f, s, (32, 34, 74 + 5 * i), BICYCLE)
    for m in (-1, 1):
        o = W.unit(s * m * 0.52 + u * 0.24 + f * 0.82); eye_(w, c + o * 190, o, u, 46, BICYCLE); e = c + s * m * 214 + u * 110 - f * 30; disc_(w, hold(e, 500, 1060), W.unit(f + s * m * 0.1), 74, W.BLUE, "earin", 10, 24); w.part = "ear"
        for i in range(17):
            a = i / 17 * math.tau; d = s * math.cos(a) + u * math.sin(a)
            for rr in (92, 124):
                w.plate(hold(e + d * rr, 484, 1140), W.unit(f + d * 0.2), d, (math.tau * rr / 17 * 0.8, 18 if rr > 100 else 34, 34), W.BLUE if rr > 100 and i % 3 == 0 else KOALA)
    for K in ((at(610, 40, 330), at(420, -40, 480), at(330, 60, 560), at(330, 170, 600)), (at(520, 40, 300), at(400, -170, 420), at(260, -320, 470), at(120, -430, 480))):      # it took hold of it
        A = curve(list(K), 540, 900, 21); tube_(w, A, [(0, 84), (0.6, 62), (1, 58)], "arm", 26, 14, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else KOALA, X); d = W.unit(A[-1] - A[-3]); g = W.unit(np.cross(d, Z))
        for j in range(4):
            w.part = "claw"; rd(w, [A[-1] + d * (28 + 17 * i) + g * (j - 1.5) * 28 for i in range(3)], 17, 17, 18, W.BLUE)
    A = curve([at(600, -520, 330), at(470, -600, 440), at(330, -680, 500)], 640, 960, 21); tube_(w, A, [(0, 104), (1, 70)], "leg", 28, 14, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else KOALA, X)


def bicycle(w):
    for k, (r, z) in enumerate(((610, 0), (560, 0))):                      # the wheel, and the core for the middle of it
        n = int(math.tau * r / 54)
        for i in range(n):
            a = i / n * math.tau; o = ring(a, 1); w.part = "tyre" if k == 0 else "rim"
            for j in ((-1, 0, 1) if k == 0 else (0,)):
                w.plate(ring(a, r + 6 - 12 * abs(j), 34 * j), W.unit(o + Z * 0.8 * j), ring(a + math.pi / 2, 1), (32, 20, 48) if k == 0 else (60, 16, 46), W.BLUE if k == 1 and i % 2 or i % 12 == 0 else BICYCLE)
    for i in range(28):
        a = i / 28 * math.tau; w.part = "spoke"; rd(w, [ring(a + 0.05 * (1 if i % 2 else -1) * (1 - j / 3), 490 + 22 * j, 20 * (1 if i % 2 else -1) * (1 - j / 3)) for j in range(3)], 11, 11, 21, W.BLUE)
    F = [at(-40 - 60 * i, 660 + 22 * i, 110) for i in range(11)]; w.part = "frame"; rd(w, F, 48, 48, 58, lambda i, *_: W.BLUE if i % 5 == 4 else BICYCLE); rd(w, [at(-60 + 8 * i, 640 + 46 * i, 110) for i in range(7)], 44, 44, 44, BICYCLE)
    for m in (-1, 1):
        rd(w, [at(-60 + 8 * 6, 916, 110 + m * 28 * i) for i in range(1, 7)], 34, 34, 27, lambda i, *_: W.BLUE if i > 3 else BICYCLE)
        rd(w, [at(-52 + 3 * i, 640 - 42 * i, 96 * m + (110 if m > 0 else 0) * (1 - i / 14)) for i in range(4)], 30, 30, 40, BICYCLE)
    b = at(300, 640, 640); d = W.unit(at(0.28, -0.90, -0.10)); g = W.unit(np.cross(d, Z)); h = np.cross(g, d)      # she tipped it up
    for i in range(9):
        r = 58 if i < 6 else 58 - 14 * (i - 5)
        for j in range(9):
            a = j / 9 * math.tau; o = g * math.cos(a) + h * math.sin(a); w.part = "bottle"; w.plate(b + d * 30 * i + o * r, o, d, (math.tau * r / 9 * 0.86, 24, 27), W.BLUE if i in (2, 6) else BICYCLE)
    V = [b - X * (70 + 44 * i) + Y * (30 + 24 * i) - Z * 14 * i for i in range(7)]; w.part = "hand"; rd(w, V, 56, 50, 42, lambda i, *_: W.BLUE if i == 3 else BICYCLE)
    for i in range(9):
        w.part = "drip"; p = b + d * (300 + 34 * i) + X * 15 * math.sin(2 * i); 
        if np.linalg.norm(p - at(560, 330, 380)) > 230:
            w.plate(p, Z, Y, (15, 15, 24), W.BLUE)
    for i in range(-11, 12):
        for j in range(-11, 12):
            p = at(90 * i, -760, 90 * j); w.part = "road"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (82, 13, 82), W.BLUE if (j == 4 and i % 3) or (7 * i + 3 * j) % 17 == 0 else ROAD)


def build(w):
    koala(w)
    bicycle(w)
    B.first(w, "nose", "eye", "earin", "ear", "claw", "head", "arm", "leg", "koala", "bottle", "hand", "drip", "frame", "spoke", "tyre", "rim", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 420, 1160).tolist(), "target": at(520, 300, 380).tolist(), "fov": 84},
    "bicycle": {"pos": at(-820, 380, 700).tolist(), "target": at(-300, 300, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Macaw", "Charge"), ("Gecko", "Space"))]
HIVES = []
