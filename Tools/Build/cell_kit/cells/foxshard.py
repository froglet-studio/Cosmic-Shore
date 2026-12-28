"""A fox at the very top of the tallest building in London, with its tail hanging down one side and the core in the point.

It had a bacon sandwich every morning. Somebody was leaving them.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxshard"
SEED = 1685
NAME = "Seventy-Two Floors and It Took the Stairs"
DESCRIPTION = "They're building it. It's going to be the tallest one, it's all glass and it goes up to a point, and they've got as far as seventy-two. And there's a man on the crane, and he's had his flask, and he's looked over, and there's a fox. It's sat on the edge. It's looking at Croydon. And he gets on the radio, and he says, there's a fox up here, and they say, you want to come down, Barry. But it's true. It's come in at the bottom one night and it's gone up the middle stairs, and nobody stopped it, and there was no reason to stop so it didn't. It's been up there a fortnight. It's had everybody's crusts. There's no dogs and you can see for forty miles. So they've got a cage and they've got it down, and a lady had a look at it, and she said it was a bit tubby. They let it go on the pavement at midnight. And it had a look at the shard. And it had a look at the street. And it went off towards the bridge."
SUBJECT = "Romeo the red fox found living on the 72nd floor of the Shard in London in 2011 while the skyscraper was being built, eating builders' scraps."
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Onetallgentleman", "cytoplasm": ("Splinter", "stairs"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "a living red fox, and builders who don't finish their sandwiches",
    "today": "a man on a crane",
    "needs": "the top of a tall glass building in London, in February 2011",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GLASS, CRANE, FOX = W.TEAMS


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


def fox(w):
    P = curve([at(-560, 470, 40), at(-430, 640, 60), at(-140, 730, 90), at(200, 710, 130), at(380, 640, 190)], 610, 860, 22); tube_(w, P, [(0, 128), (0.25, 146), (0.7, 128), (1, 108)], "fox", 40, 19, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else FOX, Z)
    c = at(500, 690, 270); f = W.unit(at(0.62, -0.24, 0.74)); s, u = hd(w, c, f, (128, 116, 118), 220, (34, 19, 34), lambda i, d: W.BLUE if i % 19 == 0 else FOX); w.part = "snout"; w.rod([hold(c + f * (106 + 22 * i) - u * (24 + 5 * i), 500, 1122) for i in range(7)], 82, 70, 22, lambda i, *_: CRANE if i == 6 else W.BLUE if i in (2, 3) else FOX, taper=lambda t: 1.15 - 0.7 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 38 + f * 82, W.unit(f + s * m * 0.7), u, 42, GLASS); w.part = "ear"; rd(w, [c + s * m * (78 + 9 * i) + u * (96 + 25 * i) for i in range(6)], 84, 32, 25, lambda i, *_: CRANE if i > 3 else FOX, normal=f, taper=lambda t: 1.1 - 0.85 * t); w.part = "cheek"; rd(w, [c + s * m * (110 + 18 * i) - u * (44 + 16 * i) + f * 40 for i in range(4)], 50, 30, 22, lambda i, *_: W.BLUE if i == 3 else CRANE, normal=f, taper=lambda t: 1.1 - 0.7 * t)
        for x0, x1 in ((300, 470), (-420, -470)):                          # it's sat on the edge
            L = curve([at(x0, 610, 170 + 90 * m), at(x1, 420, 220 + 90 * m), at(x1 + 10, 210, 240 + 90 * m)], 530, 900, 22); w.part = "leg"; w.rod(list(L), 68, 62, 22, lambda i, *_: CRANE if i > len(L) - 6 else W.BLUE if i == len(L) - 6 else FOX, taper=lambda t: 1.2 - 0.4 * t)
    T = curve([at(-600, 480, 60), at(-760, 330, 130), at(-800, 60, 200), at(-720, -200, 270), at(-580, -330, 340)], 640, 1000, 22); tube_(w, T, [(0, 48), (0.35, 98), (0.75, 104), (1, 34)], "tail", 34, 19, lambda t, f1, i, q: CRANE if t > 0.80 else W.BLUE if i % 6 == 0 else FOX, Z)


def shard(w):
    for q, (a0, lean) in enumerate(((52, 0.0), (90, 0.1), (128, 0.0), (0, 0.2), (180, 0.2))):   # it goes up to a point
        a = math.radians(a0 + 180 if q < 3 else a0)
        for j in range(17):
            y = -930 + 78 * j; r = 900 - 0.40 * (y + 930); n = 5
            for i in range(-n, n + 1):
                o = at(math.cos(a), 0, math.sin(a)); v = at(-math.sin(a), 0, math.cos(a)); p = o * r + v * i * 74 * (1 - 0.028 * j) + Y * y
                if 470 < np.linalg.norm(p) < 1106 and p @ Y < 300 - 30 * abs(i):
                    w.part = "pane"; w.plate(p, W.unit(o + Y * 0.4), v, (66, 22, 70), W.BLUE if i in (-n, 0, n) or j % 6 == 5 else GLASS)
    for q in range(56):                                                    # you can see for forty miles
        a = q * W.GOLDEN; r = 880 * math.sqrt((q + 1) / 57); h = 1 + int(3 * ((q * 0.7549) % 1)); x, z = r * math.cos(a), r * math.sin(a)
        for k in range(h):
            p = at(x, -860 + 62 * k + 0.0002 * r * r, z)
            if 520 < np.linalg.norm(p) < 1100:
                w.part = "london"; w.plate(p, Y, X, (84 - 9 * k, 50, 84 - 9 * k), W.BLUE if k == h - 1 and q % 3 == 0 else CRANE)
    b = at(900, -420, 200); w.part = "crane"                               # there's a man on the crane
    for m in (-1, 1):
        rd(w, [b + at(38 * m, 30 * k, 0) for k in range(24)], 30, 30, 30, CRANE)
    for k in range(12):
        rd(w, [b + at(-30 + 20 * g if k % 2 else 30 - 20 * g, 60 * k + 15 * g, 0) for g in range(4)], 24, 24, 24, W.BLUE)
    rd(w, [b + at(60 - 32 * k, 380 + 2 * k, 60) for k in range(9)], 40, 40, 32, lambda k, *_: W.BLUE if k % 3 == 0 else CRANE)


def build(w):
    fox(w)
    shard(w)
    B.first(w, "eye", "snout", "ear", "cheek", "head", "leg", "fox", "tail", "crane", "pane", "london")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 680, 1160).tolist(), "target": at(460, 620, 240).tolist(), "fov": 80},
    "tail": {"pos": at(-900, 120, 1100).tolist(), "target": at(-560, 60, 200).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Swallow", "Time"), ("Kestrel", "Charge"), ("Mouse", "Space"))]
HIVES = []
