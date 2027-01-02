"""A swan with its neck right over the core, pulling a rope, and a bell in a castle wall.

It wants its lunch. It rings and somebody comes.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "swanbell"
SEED = 1605
NAME = "It Has Got Them Trained"
DESCRIPTION = "There's a palace with a bishop in it, and there's a moat, and there's a window with a bell. And there was a lady lived there a hundred and fifty years ago, she was the bishop's daughter, and she'd got time on her hands. So she hung a rope out. And when they pulled it she threw them some bread. It took her a summer. Well, she's long gone. There's been eleven bishops. And the swans have shown the other swans. It'll come round the corner about ten past twelve, it's got five little ones behind it, they're all grey, they're all watching. It gets hold of the rope and it gives it a really good pull. It looks up at the window. It gives it another one. And you can hear somebody running, there's a lady coming down the stairs with a bucket and she's still got her glasses on her head. It's got a face on it like you've kept it waiting. It doesn't think it does a trick. It thinks that she does."
SUBJECT = "Swans at the Bishop's Palace in Wells ringing a bell by pulling a rope for food, moat, cygnets."
PARTS = {"nucleus": "Halfanhourround", "membrane": "Weddingday", "cytoplasm": ("Overthebar", "even"), "sky": "Toedancers"}
ORIGIN = {
    "maker": "living swans, and a bishop's daughter with a rope",
    "today": "a lady with a bucket",
    "needs": "the Bishop's Palace at Wells, at ten past twelve",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
MOAT, BELL, SWAN = W.TEAMS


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


def swan(w):
    b = at(-660, -400, 40)
    for i, d in enumerate(W.fibonacci(430)):
        q = d * np.array([330, 190, 210]); p = b + at(*q) + Y * (70 * (d[0] < -0.5) * -d[0]); w.part = "body"
        if 490 < np.linalg.norm(p) < 1115:
            o = W.unit(at(*(d / np.array([330, 190, 210])))); w.plate(p, W.unit(o - X * 0.25), W.unit(X * -1 + Y * 0.2), (56, 9, 48), W.BLUE if i % 9 == 0 else SWAN)
    for m in (-1, 1):                                                      # its wings up, it means it
        for i in range(8):
            t = i / 7; w.part = "wing"; rd(w, [b + at(150 - 70 * i, 130 + 100 * math.sin(math.pi * t * 0.8), 120 * m) + at(-0.75, 0.55, 0.25 * m) * 40 * j for j in range(6 - i // 3)], 74, 17, 42, lambda j, *_: W.BLUE if j == 0 else SWAN, normal=Z * m)
    N = curve([at(-450, -330, 80), at(-430, -150, 260), at(-520, 100, 220), at(-560, 380, 140), at(-380, 640, 100), at(-60, 760, 110), at(230, 720, 170), at(380, 600, 250)], 520, 840, 21); tube_(w, N, [(0, 122), (0.2, 84), (0.5, 66), (1, 56)], "neck", 32, 9, lambda t, f, i, q: W.BLUE if i % 6 == 5 else SWAN, Z)
    c = at(420, 545, 290); f = W.unit(at(0.72, -0.42, 0.36)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (82, 86, 116), 160, (28, 15, 28), lambda i, d: W.BLUE if i % 11 == 0 else SWAN); w.part = "bill"; w.rod([c + f * (108 + 23 * i) - u * (12 + 2 * i) for i in range(6)], 62, 36, 23, BELL, taper=lambda t: 1.15 - 0.4 * t); w.part = "knob"; w.plate(c + f * 110 + u * 32, u, f, (34, 28, 40), BELL)
    for m in (-1, 1):
        eye_(w, c + s * m * 80 + u * 20 + f * 44, s * m, f, 34, BELL)
    for q in range(4):                                                     # little ones, all watching
        k = at(-180 + 210 * q, -500 + 14 * (q % 2), 420 - 46 * abs(q - 1.5)); h = k + at(48, 118, 26); w.part = "cygnet"; ball(w, k, (X, Y, Z), (88, 56, 60), 90, (30, 10, 30), lambda i, d: W.BLUE if i % 5 == 0 else SWAN); w.rod([k + at(40 + 3 * i, 34 + 21 * i, 12) for i in range(4)], 40, 38, 21, SWAN); ball(w, h, (X, Y, Z), (38, 34, 34), 26, (24, 14, 24), lambda i, d: SWAN); w.part = "cygbill"; w.rod([h + at(44 + 15 * i, 6, 8) for i in range(2)], 22, 16, 15, BELL); w.part = "eye"; w.plate(h + at(14, 14, 40), Z, Y, (14, 12, 14), BELL)


def bell(w):
    e = at(420, 545, 290) + W.unit(at(0.72, -0.42, 0.36)) * 236 - Y * 24; top = at(800, 640, 150)
    R = [e + (top - e) * (i / 9) for i in range(-2, 10)]; w.part = "rope"; rd(w, [r - Y * (60 * max(0, -i + 2) * 0.5) for i, r in enumerate(R)], 30, 28, 32, lambda i, *_: W.BLUE if i % 2 else BELL)
    c = at(660, 660, -40); a = W.unit(at(0.34, 0.92, 0.0)); g = W.unit(np.cross(a, Z)); h = np.cross(g, a); w.part = "bell"
    for j, r in enumerate((60, 98, 112, 122, 138, 170)):                   # it gives it a really good pull
        n = max(9, int(math.tau * r / 40))
        for i in range(n):
            t = i / n * math.tau; o = g * math.cos(t) + h * math.sin(t); p = c + a * (130 - 46 * j) + o * r
            if np.linalg.norm(p) < 1122:
                w.plate(p, W.unit(o + a * (0.5 if j in (0, 5) else 0.1)), a, (math.tau * r / n * 0.88, 40, 42), W.BLUE if j == 4 else BELL)
    w.part = "clapper"; ball(w, c - a * 140, (g, a, h), (44, 44, 44), 24, (30, 16, 30), lambda i, d: BELL)


def moat(w):
    for i in range(9):                                                     # a palace with a bishop in it
        for j in range(22):
            if (j + i) % 2:
                continue
        for j in range(19):
            x = 560 + 66 * i; y = -620 + 62 * j; p = at(x, y, -300 + 30 * math.sin(i)); w.part = "wall"
            if 520 < np.linalg.norm(p) < 1108 and not (280 < y < 520 and 640 < x < 860):
                w.plate(p, Z, X, (60, 24, 56), W.BLUE if (3 * i + 5 * j) % 11 == 0 else BELL if (i + 2 * j) % 5 < 2 else MOAT)
    for i in range(420):
        a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 420); x, z = r * math.cos(a), r * math.sin(a); d = math.hypot(x + 660, z - 40); p = at(x, -610 + 12 * math.sin(0.05 * d), z); w.part = "water"
        if np.linalg.norm(p) < 1100:
            w.plate(p, W.unit(Y + at(x + 660, 0, z - 40) / max(d, 1) * 0.2 * math.cos(0.05 * d)), X, (66, 7, 46), W.BLUE if math.sin(0.05 * d) > 0.7 else MOAT)


def build(w):
    swan(w)
    bell(w)
    moat(w)
    B.first(w, "knob", "eye", "cygbill", "bill", "head", "rope", "clapper", "bell", "neck", "wing", "cygnet", "body", "wall", "water")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(560, 620, 1100).tolist(), "target": at(560, 560, 160).tolist(), "fov": 80},
    "young": {"pos": at(160, -240, 1140).tolist(), "target": at(100, -460, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swan", "Mass"), ("Dragonfly", "Time"), ("Minnow", "Charge"), ("Swallow", "Space"))]
HIVES = []
