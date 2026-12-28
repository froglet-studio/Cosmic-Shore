"""A magpie on a nest that it's made out of the spikes for keeping birds off, and the core's in the nest.

It had to undo some of them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spikenest"
SEED = 1672
NAME = "It Was Put There to Keep Her Off"
DESCRIPTION = "There's a hospital, and they've had birds on it, and there's been letters. So a man's come. And he's got these strips of spikes, you glue them on the ledge and nobody can sit there. He's done the whole side. It took him two days. And he's driven off, and there's a magpie watching him. And she's gone down and she's had hold of one. And she's had it off. It's held on with that glue they do boats with. She's had fifty metres of it. And she's got a tree in the car park and she's put them all round the outside with the points out, so nothing can get in, so no crows. It's fifteen hundred spikes. And she's sat in the middle of it on a bit of wool. And somebody had to go up and get it down in the end for a museum, and he'd got gloves on, he'd got a hat on, it had him in four places. And the man from the spikes rang up. And he said, well, it works, then."
SUBJECT = "magpie nest built out of anti-bird spikes, Antwerp hospital, Biomimicry in corvid nests"
PARTS = {"nucleus": "Itcanwait", "membrane": "Fronds", "cytoplasm": ("Barb", "spikes"), "sky": "Itisntmine"}
ORIGIN = {
    "maker": "a living magpie, and a man with some glue",
    "today": "somebody from a museum, in gloves",
    "needs": "the car park of a hospital in Antwerp",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, SPIKES, MAGPIE = W.TEAMS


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


def magpie(w):
    P = curve([at(420, 560, -40), at(240, 650, 20), at(0, 730, 90), at(-190, 800, 150)], 620, 900, 21); tube_(w, P, [(0, 90), (0.35, 150), (0.8, 146), (1, 108)], "magpie", 38, 17, lambda t, f, i, q: W.BLUE if 0.35 < t < 0.7 and q % 3 else MAGPIE, Z)
    c = at(-300, 860, 220); f = W.unit(at(-0.85, -0.25, 0.5)); s, u = hd(w, c, f, (112, 108, 124), 190, (33, 18, 33), lambda i, d: W.BLUE if i % 17 == 0 else MAGPIE); w.part = "beak"; w.rod([hold(c + f * (118 + 21 * i) - u * 6 * i, 500, 1122) for i in range(8)], 60, 50, 21, lambda i, *_: W.BLUE if i == 0 else MAGPIE, taper=lambda t: 1.25 - 0.8 * t)
    e = c + f * 240 - u * 34; w.part = "held"                              # and she's had it off
    rd(w, [e + s * 27 * k for k in range(-5, 6)], 34, 22, 27, SPIKES)
    for k in range(-5, 6, 2):
        for g in (-1, 1):
            rd(w, [e + s * 27 * k + u * (14 + 26 * j) + f * g * (6 + 16 * j) for j in range(5)], 13, 13, 26, W.BLUE)
    for m in (-1, 1):
        eye_(w, c + s * m * 94 + u * 26 + f * 50, W.unit(s * m + f * 0.5), u, 46, SPIKES)
        for j in range(4):
            for i in range(9 - j):
                w.part = "wing"; p = at(-60 + 62 * i + 24 * j, 740 - 22 * i - 44 * j, 110 + m * (150 + 14 * j) - 12 * i); w.plate(p, W.unit(Z * m + Y * 0.3), W.unit(X - Y * 0.35), (42, 24, 58), W.BLUE if j == 1 or i == 0 else MAGPIE) if 500 < np.linalg.norm(p) < 1110 else None
        w.part = "leg"; rd(w, [at(-40 + 60 * m, 590 - 0 * k, 200) + at(-6 * k, -26 * k * 0.4, 26 * k) for k in range(5)], 28, 28, 28, W.BLUE)
    for q in range(-2, 3):                                                 # and that's her tail
        w.part = "tail"; rd(w, [at(470 + 40 * k, 540 + 26 * k - 0.8 * k * k, -70 - 16 * k + q * (14 + 5 * k)) for k in range(14)], 34, 24, 44, lambda k, *_: W.BLUE if (k + q) % 5 == 0 else MAGPIE, normal=Y)


def nest(w):
    for q in range(330):                                                   # it's fifteen hundred spikes
        a = q * W.GOLDEN; v = -0.95 + 1.20 * ((q * 0.7549) % 1); o = W.unit(at(math.cos(a) * math.sqrt(max(0, 1 - v * v)), v, math.sin(a) * math.sqrt(max(0, 1 - v * v))))
        if o @ Z > 0.45 and v > -0.45:
            continue
        L = 5 + int(6 * ((q * 0.5698) % 1)); d = W.unit(o + 0.35 * at(math.sin(5 * q), math.cos(3 * q), math.sin(7 * q))); w.part = "spike"
        rd(w, [o * 560 + d * 32 * k for k in range(L)], 15, 15, 32, lambda k, *_: W.BLUE if q % 6 == 0 else SPIKES, taper=lambda t: 1.35 - 0.7 * t)
    for r, y, n in ((530, 60, 44), (560, -40, 46), (556, -150, 46), (520, -260, 42)):   # and that's what they were stuck to
        for i in range(n):
            a = i / n * math.tau + y; o = at(math.cos(a), 0, math.sin(a)); w.part = "strip"
            if o @ Z < 0.45 or y < -100:
                w.plate(o * r + Y * (y + 26 * math.sin(3 * a + y)), W.unit(o), W.unit(np.cross(Y, o) + Y * 0.3 * math.cos(3 * a)), (32, 24, math.tau * r / n * 0.86), W.BLUE if i % 9 == 0 else SPIKES)


def tree(w):
    for q, (x, z) in enumerate(((-760, 180), (800, 120), (330, -700), (-420, -640), (90, 420))):
        T = curve([at(0, -1040, 0) + at(x, 0, z) * 0.10, at(x * 0.45, -800, z * 0.45), at(x * 0.85, -520, z * 0.85), at(x * 1.05, -200 + 40 * q * (q < 4), z * 1.0)], 620, 1100, 26); w.part = "bough"; w.rod(list(T), 84, 62, 26, lambda i, *_: W.BLUE if i % 7 == 0 else TREE, taper=lambda t: 1.35 - 0.8 * t)
        for k in range(26):
            a = k * W.GOLDEN; p = T[-1 - (k * 3) % max(1, len(T) // 2)] + at(math.cos(a), 0.3 * math.sin(2 * k), math.sin(a)) * (70 + 6 * k); w.part = "leaf"
            if 700 < np.linalg.norm(p) < 1104:
                w.plate(p, W.unit(at(math.cos(a), 1, math.sin(a))), W.unit(at(math.cos(a), -0.4, math.sin(a))), (50, 14, 84), W.BLUE if k % 5 == 0 else TREE)
    for i in range(-9, 10):                                                # you glue them on the ledge
        for j in range(3):
            p = at(76 * i, -930 - 0 * j, -330 + 76 * j) ; w.part = "ledge"; w.plate(p, Y, X, (72, 18, 72), W.BLUE if j == 2 else TREE) if np.linalg.norm(p) < 1104 else None


def build(w):
    magpie(w)
    nest(w)
    tree(w)
    B.first(w, "eye", "beak", "held", "head", "leg", "wing", "magpie", "tail", "strip", "spike", "bough", "leaf", "ledge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-640, 880, 1140).tolist(), "target": at(-240, 780, 160).tolist(), "fov": 80},
    "nest": {"pos": at(660, -360, 1080).tolist(), "target": at(120, -180, 0).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
