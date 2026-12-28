"""A robin on the lid of an old kettle with the core in it, and five beaks coming out of the spout.

They can't have a cup of tea till June.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "robinkettle"
SEED = 1860
NAME = "They Are Having to Use a Saucepan"
DESCRIPTION = "There was a feller had a shed, and there was a kettle in it, on a nail. And he'd gone off for his fortnight. And he's come back and he's reached up for the kettle, and it's looked at him. There's a robin in it. She's got it all done out with moss, and she's got a bit of his string. And there's five eggs. And he's put his hand down very slow. And he's told his wife there's no tea. And she said, there's a kettle in the kitchen. He said, it's not the same. And he's been going in the shed on tiptoe. He's took his drill next door. And the other one comes in with a worm and he gives him a look. And they've hatched, and there's five mouths, and they're all going, and it sounds like it's boiling. And he was stood there with a tea bag. And they went on a Thursday, one after another, out of the spout. And he's never had it down since. It's on the nail. She's had four lots in it."
SUBJECT = "robin nesting in an old kettle hung in a shed, chicks looking out of the spout"
PARTS = {"nucleus": "Nest", "membrane": "Fiveminutesmore", "cytoplasm": ("Leaf", "even"), "sky": "Saysitagain"}
ORIGIN = {
    "maker": "a living robin who has got it all done out",
    "today": "a feller stood there with a tea bag",
    "needs": "a shed, from the end of April",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHED, KETTLE, ROBIN = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)



def robin(w):
    P = curve([at(-250, 600, 60), at(-130, 690, 70), at(60, 740, 90), at(200, 790, 120)], 560, 950, 17); tube_(w, P, [(0, 70), (0.4, 146), (0.75, 142), (1, 112)], "body", 35, 44, lambda t, a, i, q: W.BLUE if t < 0.35 and i % 3 == 0 else ROBIN, Z)
    c = at(230, 830, 180); f = W.unit(at(0.60, -0.26, 0.76)); s, u = hd(w, c, f, (134, 124, 130), 220, (32, 44, 32), lambda i, d: SHED if d[1] > 0.45 else ROBIN)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 24 + f * 72, W.unit(s * m + f), u, 54, SHED)
        for g in range(5):
            w.part = "wing"; rd(w, [at(80 - 48 * k, 720 - 26 * g - 16 * k, 70 + (150 - 8 * g) * m) for k in range(8 - g // 2)], 36, 30, 46, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 else SHED, normal=Z * m)
        w.part = "leg"; rd(w, [at(30 + 60 * m, 610 - 30 * k, 110) for k in range(4)], 22, 34, 29, W.BLUE)
    for t in (-1, 1):
        for k in range(4):
            w.part = "bill"; w.plate(c + f * (136 + 23 * k) + u * (t * (13 + (1.5 if t > 0 else 4) * k) - 8), W.unit(u * t), f, (36 - 7 * k, 28, 22), W.BLUE)
    w.part = "worm"; o = c + f * 190 - u * 14; rd(w, [o + s * 26 * (k - 4) - u * (4 * (k - 4) ** 2 + 8 * math.sin(k * 2)) for k in range(9)], 24, 40, 24, KETTLE)
    for q in range(4):
        w.part = "tail"; d = W.unit(at(-0.90, 0.24 - 0.14 * q, 0)); rd(w, [at(-260, 610, 60) + d * 38 * k + Z * 12 * (q - 1.5) for k in range(1, 7)], 40, 30, 36, lambda k, *_: W.BLUE if k == 4 else SHED, normal=Z)


def kettle(w):
    prof = ((-560, 470), (-470, 580), (-330, 630), (-150, 640), (30, 610), (200, 540), (340, 440), (440, 330), (500, 260))
    for g, (y, R) in enumerate(prof):
        n = int(math.tau * R / 88)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a)
            if o @ Z > 0.62 and -400 < y < 400:                             # there's a robin in it
                continue
            p = o * R + Y * y; w.part = "side"
            if np.linalg.norm(p) > 490:
                w.plate(p, W.unit(o + Y * (y + 100) * 0.0011), W.unit(Y - o * (y + 100) * 0.0011), (math.tau * R / n * 0.9, 9, 104 if g not in (0, 8) else 60), W.BLUE if g in (1, 6) else KETTLE)
    for g in range(4):
        r = 110 + 104 * g; n = int(math.tau * r / 96)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "base"; w.plate(o * r - Y * 600, Y, o, (math.tau * r / n * 0.88, 30, 98), KETTLE)
    S = curve([at(600, -220, 40), at(790, -120, 90), at(850, 110, 130), at(930, 260, 170)], 560, 1040, 20); tube_(w, S, [(0, 130), (0.5, 86), (0.9, 80), (1, 104)], "spout", 34, 9, lambda t, a, i, q: W.BLUE if i % 6 == 0 or t > 0.95 else KETTLE, Z)
    H = [at(-560 * math.cos(t) * 1.02 - 40, 300 + 660 * math.sin(t) * 0.94, -120) for t in np.linspace(0.0, math.pi * 0.98, 60)]; H = [p for p in W.resample(np.array(H), 34) if 500 < np.linalg.norm(p) < 1100]; w.part = "handle"; rd(w, H, 62, 40, 32, lambda k, *_: W.BLUE if 10 < k < len(H) - 10 and k % 2 else KETTLE)
    d = W.unit(at(0.5, 0.75, 0.3)); c = at(935, 270, 170)                   # five mouths, and they're all going
    for q in range(5):
        a = q / 5 * math.tau + 0.4; o = c + X * 58 * math.cos(a) * 0.9 + Z * 58 * math.sin(a) - X * 30; v = W.unit(d + X * 0.35 * math.cos(a) + Z * 0.35 * math.sin(a)); e = W.unit(np.cross(v, Z))
        if np.linalg.norm(o + v * 110) < 1130:
            lump(w, o + v * 40, e, np.cross(v, e), v, (40, 40, 40), 16, 27, lambda i, g: ROBIN, "chick", 40)
            for t in (-1, 1):
                w.part = "gape"; rd(w, [o + v * (80 + 22 * k) + e * t * (12 + 13 * k) for k in range(2)], 40, 34, 22, ROBIN)


def shed(w):
    for q in range(120):                                                   # she's got it all done out with moss
        a = q * W.GOLDEN; r = 470 + 110 * ((q * 0.7549) % 1); y = -420 + 130 * ((q * 0.5698) % 1); p = at(r * math.cos(a), y, r * math.sin(a)); w.part = "moss"
        if 500 < np.linalg.norm(p) and p @ Z > 80:
            w.plate(p, W.unit(at(math.cos(a), 0.6, math.sin(a))), W.unit(at(-math.sin(a), 0.3 * math.sin(q), math.cos(a))), (22, 26, 84), W.BLUE if q % 4 == 0 else SHED)
    for j in range(6):
        for i in range(17):
            p = at(-960 + 120 * i, -700, -500 + 210 * j); w.part = "shelf"
            if np.linalg.norm(p) < 1105:
                w.plate(p, Y, X, (202, 12, 112), W.BLUE if j == 5 or (i * 5 + j) % 13 == 0 else SHED)
    h, s = man_(w, at(-830, -640, 420), 420, W.unit(at(0.55, 0.6, 0.5)), KETTLE, SHED, "man"); b = at(-640, -150, 580); w.part = "teabag"
    for i in range(3):
        for j in range(3):
            w.plate(b + X * 32 * (i - 1) - Y * 32 * j, Z, Y, (30, 40, 30), W.BLUE if i == j == 1 else ROBIN)
    rd(w, [b + at(-6 * k, 34 + 30 * k, 0) for k in range(4)], 12, 34, 28, W.BLUE)


def build(w):
    robin(w)
    kettle(w)
    shed(w)
    B.first(w, "worm", "bill", "eye", "head", "wing", "leg", "body", "tail", "gape", "chick", "teabag", "manface", "man", "handle", "spout", "side", "base", "moss", "shelf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(380, 860, 1220).tolist(), "target": at(200, 660, 140).tolist(), "fov": 76},
    "spout": {"pos": at(720, 300, 1200).tolist(), "target": at(520, 140, 160).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Swallow", "Space"))]
HIVES = []
