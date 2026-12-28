"""Looking straight down on the pond at a golf club, with sharks in it, going round the core.

It's the fourteenth. You get a drop.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sharkgolf"
SEED = 1701
NAME = "You Can Go In and Get It If You Like"
DESCRIPTION = "There's a golf club, and it floods. And one year it's flooded properly, the river's come right up over the seventh, and then it's gone down again. And there's a man on the fourteenth, and he's hit it in the water, and he's gone to have a look. You can get them back, sometimes, with a stick. And there's a fin. And he's thought, no. And there's another one. There's six of them. They've come in with the river, they're bull sharks, they can do fresh water, and the river's gone home without them. So they've got sharks. And they've had a meeting. And somebody said, could we get rid of them. And somebody else said, why. And they've had a badge made. They do a Shark Lakes Challenge now, once a month. They were there for seventeen years. And nobody ever went in for a ball. There were men who'd argue over a tee. They'd look at the pond and they'd say, no, no. You have it, Brian."
SUBJECT = "Bull sharks living in the lake of a golf course after a flood, six sharks circling in a ring round the hole, golfers and a flag"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Whosturnisit", "cytoplasm": ("Bubbles", "even"), "sky": "Onlyuptoyourknees"}
ORIGIN = {
    "maker": "six living bull sharks, and a river that came up and went home without them",
    "today": "Brian",
    "needs": "the fourteenth at a golf club in Brisbane",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GREEN, BALL, SHARK = W.TEAMS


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


def shark(w, a, q):
    """one of them from above, going round to the left"""
    k = 1.0 + 0.16 * (q % 2); R = 690 + 24 * (q % 2); S = lambda b, r=0, z=0: ring(a + b, R + r, 170 + 60 * (q % 2) + z)
    P = [S(0.42 - 0.030 * i, 22 * math.sin(0.33 * i + q) * (i / 27)) for i in range(28)]; tube_(w, P, [(0, 26), (0.12, 58 * k), (0.4, 84 * k), (0.8, 34), (1, 18)], "shark", 26, 22, lambda t, f, i, v: W.BLUE if i % 9 == 4 else SHARK, Z)
    for m in (-1, 1):
        o = ring(a + 0.24, 1); d = W.unit(o * m - ring(a + 0.24 + math.pi / 2, 0.75)); w.part = "fin"; rd(w, [S(0.24) + o * m * 62 * k + d * 23 * j + Z * (10 - 3 * j) for j in range(7)], 84 * k, 28, 23, lambda j, *_: W.BLUE if j == 6 else SHARK, normal=Z, taper=lambda t: 1.15 - 0.8 * t); d2 = W.unit(ring(a - 0.42, 1) * m - ring(a - 0.42 + math.pi / 2, 1.1)); w.part = "tail"; rd(w, [S(-0.42) + d2 * 23 * (j + 1) for j in range(6 if m > 0 else 4)], 50, 28, 23, lambda j, *_: W.BLUE if j > 3 else SHARK, normal=Z, taper=lambda t: 1.2 - 0.8 * t)
        eye_(w, S(0.385, 48 * m, 30), W.unit(ring(a, m) + Z * 0.8), ring(a + math.pi / 2, 1), 26, GREEN)
    w.part = "dorsal"; rd(w, [S(0.17) + Z * (86 * k + 22 * j) - ring(a + math.pi / 2, 13 * j) for j in range(5)], 78, 26, 22, lambda j, *_: W.BLUE if j == 4 else SHARK, normal=ring(a, 1), taper=lambda t: 1.15 - 0.85 * t)


def pond(w):
    for q in range(6):                                                     # there's six of them
        shark(w, math.radians(12 + 60 * q), q)
    for i in range(900):
        a = i * W.GOLDEN; r = 1040 * math.sqrt((i + 0.5) / 900); e = 800 + 46 * math.sin(3 * a + 1) + 30 * math.sin(5 * a); z = -120 - 0.00012 * r * r if r < e else 60 - 0.10 * (r - e); p = ring(a, r, z); w.part = "green" if r >= e else "water"
        if 505 < np.linalg.norm(p) < 1104 and not e - 20 < r < e + 14:
            w.plate(p, Z, ring(2.1 * i, 1), (54, 14, 54), GREEN if r >= e and i % 11 else BALL if r < e and math.sin(r / 38) < 0.5 else W.BLUE)
    for q in range(46):
        a = q / 46 * math.tau; e = 800 + 46 * math.sin(3 * a + 1) + 30 * math.sin(5 * a); w.part = "bank"; w.plate(ring(a, e, 10), W.unit(ring(a, -1) + Z * 0.8), ring(a + 1.57, 1), (56, 40, 84), W.BLUE if q % 4 == 0 else GREEN)
    for q in range(15):                                                    # nobody ever went in for a ball
        a = 1.9 * q; r = 560 + 200 * ((q * 0.7549) % 1); w.part = "ball"; ball(w, ring(a, r, -40), (X, Y, Z), (30, 30, 30), 12, (24, 24, 24), lambda i, d: BALL)
    c = ring(math.radians(62), 950, 30); w.part = "flag"; rd(w, [c + Z * 28 * k for k in range(15)], 30, 30, 28, lambda k, *_: W.BLUE if k % 3 == 0 else BALL)
    for i in range(5):
        for j in range(4 - i // 2):
            w.part = "flag"; w.plate(c + at(-30 - 34 * i, 0, 400 - 30 * j - 12 * i) * 0.98, Y, X, (31, 26, 28), W.BLUE if i == 4 else BALL)
    for q, g in enumerate((118, 128, 300)):
        b = ring(math.radians(g), 900, 50); f = W.unit(ring(math.radians(g), -0.6) + Z * 0.7); man_(w, b, 170, f, BALL if q % 2 else GREEN, SHARK, "man")


def build(w):
    pond(w)
    B.first(w, "eye", "dorsal", "shark", "fin", "tail", "ball", "flag", "manface", "man", "bank", "water", "green")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "shark": {"pos": at(560, 480, 980).tolist(), "target": at(420, 360, 120).tolist(), "fov": 80},
    "low": {"pos": at(-840, -460, 760).tolist(), "target": at(-420, -200, 100).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Egret", "Time"), ("Dragonfly", "Charge"), ("Crayfish", "Space"))]
HIVES = []
