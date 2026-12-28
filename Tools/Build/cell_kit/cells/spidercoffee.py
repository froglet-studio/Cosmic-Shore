"""A spider's web that's all gone wrong, with the core in the middle, the spider, and a cup of coffee.

She can see it's wrong. She can't see where.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "spidercoffee"
SEED = 1693
NAME = "She Only Had the One Cup"
DESCRIPTION = "It's for science. They've got some spiders, and they want to know what things do to you. So they've given one of them this and one of them that, and they let them get on with a web, and they take a photograph. And there's one had something, and hers was lovely, it was better than normal, it was just a bit much in one corner. And there's one that did half of it, very nicely, and then went and sat down. And there's her. She's had coffee. She's had one cup. And she's gone off to start and she's done that bit, and then she's thought of something else and she's done that bit, and she's gone back to join them up and there isn't a middle. There's a great big hole. There's a bit that's only two strings and one of them's not attached. She's been up since four. And she's going, no, it's fine, it's fine, I've got a system. Her foot won't keep still. She's already asked if there's any more."
SUBJECT = "Spiders on drugs experiment, an orb-weaver garden spider given caffeine builds a broken disordered web, Peter Witt and NASA."
PARTS = {"nucleus": "Itisanutroast", "membrane": "Withastraw", "cytoplasm": ("Spark", "even"), "sky": "Verycarefulnow"}
ORIGIN = {
    "maker": "a living garden spider, and one cup of coffee",
    "today": "somebody with a camera and a clipboard",
    "needs": "a laboratory, at ten past four in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CUP, SILK, SPIDER = W.TEAMS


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


def web(w):
    A = [6, 27, 61, 72, 98, 139, 151, 188, 203, 246, 262, 281, 322, 345]   # she's got a system
    E = [ring(math.radians(a), 900 + 130 * math.sin(2.3 * k), 60 * math.sin(1.7 * k)) for k, a in enumerate(A)]
    for k, e in enumerate(E):
        a = math.radians(A[k] + 9 * math.sin(3 * k)); w.part = "spoke"; rd(w, list(curve([ring(a, 505, 0), ring(a + 0.08 * math.sin(k), 700, 30), e], 500, 1095, 27)), 30, 30, 27, lambda i, *_: W.BLUE if i % 7 == 6 else SILK)
    for j in range(11):
        for k in range(len(A)):
            if (5 * k + 3 * j) % 7 in (0, 1) or k in (4, 9) and j < 7 or k == 12 and j > 4:   # there's a great big hole
                continue
            a0, a1 = math.radians(A[k]), math.radians(A[(k + 1) % len(A)] + (360 if k == len(A) - 1 else 0)); r0 = 530 + 46 * j + 22 * math.sin(2.1 * k + j); r1 = 530 + 46 * j + 22 * math.sin(2.1 * k + 2.1 + 1.6 * j); n = max(2, int((a1 - a0) * r0 / 27)); w.part = "thread"
            rd(w, [ring(a0 + (a1 - a0) * i / n, (r0 + (r1 - r0) * i / n) * (1 - 0.10 * math.sin(math.pi * i / n) * (1 if (j + k) % 4 else 2.2)), 34) for i in range(1, n)], 24, 26, 25, lambda i, *_: W.BLUE if (j + k) % 5 == 0 else SILK)


def spider(w):
    c = at(-90, 700, 230); w.part = "spider"                               # she's been up since four
    ball(w, c + at(-130, 110, -10), (X, Y, Z), (176, 160, 150), 330, (38, 24, 38), lambda i, d: W.BLUE if abs(d @ X) < 0.12 or (abs(d @ X) < 0.45 and abs(d @ Y - 0.2) < 0.10) else SPIDER)
    h = c + at(110, -70, 60); f = W.unit(at(0.55, -0.35, 0.76)); s, u = hd(w, h, f, (106, 88, 110), 170, (32, 26, 32), lambda i, d: W.BLUE if i % 13 == 0 else SPIDER)
    for m in (-1, 1):
        for r, y, k in ((30, 34, 44), (74, 20, 30), (54, 66, 26)):
            eye_(w, h + s * m * r + u * y + f * (104 - 0.5 * r), W.unit(f + s * m * r / 120 + u * y / 160), u, k, CUP)
        w.part = "fang"; rd(w, [h + s * m * (28 - 3 * k) - u * (52 + 22 * k) + f * 88 for k in range(4)], 34, 34, 22, lambda k, *_: SILK if k == 3 else SPIDER, taper=lambda t: 1.1 - 0.5 * t)
    for q, (sx, kx, ky, ex, ey) in enumerate(((70, 330, 900, 640, 560), (90, 420, 760, 690, 250), (90, 330, 560, 590, -120), (110, 230, 520, 480, 330), (-110, -470, 930, -790, 520), (-110, -520, 760, -800, 150), (-80, -470, 540, -660, -170), (-40, -330, 500, -560, 280))):
        w.part = "leg"; rd(w, list(curve([h - f * 40 + at(0.4 * sx, 0, 0), at(kx, ky, 370), at((kx + ex) / 2 * 1.06, (ky + ey) / 2, 330), at(ex, ey, 110 + 20 * (q % 3))], 505, 1110, 24)), 50, 46, 24, lambda k, *_: W.BLUE if k % 6 == 5 else SPIDER, taper=lambda t: 1.25 - 0.6 * t)


def coffee(w):                                                             # she only had the one cup
    c = at(330, -800, 480)
    for j in range(7):
        r = 150 + 9 * j; n = 20
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = c + o * r + Y * 46 * j; w.part = "cup"
            if np.linalg.norm(p) < 1108:
                w.plate(p, o, Y, (math.tau * r / n * 0.88, 28, 43), W.BLUE if j in (4, 6) else CUP)
    for i in range(70):
        a = i * W.GOLDEN; r = 176 * math.sqrt((i + 0.5) / 70); w.part = "coffee"; w.plate(c + at(r * math.cos(a), 236, r * math.sin(a)), Y, X, (36, 26, 36), W.BLUE if i % 9 == 0 else SPIDER)
    w.part = "handle"; rd(w, [c + at(200 + 86 * math.sin(math.pi * k / 9), 40 + 22 * k, 60) for k in range(10)], 40, 40, 26, CUP)
    for m in (-1, 1):
        w.part = "steam"; rd(w, [c + at(50 * m + 34 * math.sin(0.7 * k + m), 290 + 26 * k, 10) for k in range(10 + 2 * m)], 34, 26, 26, lambda k, *_: W.BLUE if k % 3 == 2 else CUP, normal=Z, taper=lambda t: 1.15 - 0.7 * t)
    for i in range(-12, 13):
        for j in range(-6, 13):
            p = at(82 * i, -850, 82 * j); w.part = "bench"
            if np.linalg.norm(p) < 1098:
                w.plate(p, Y, X, (77, 11, 77), W.BLUE if (i + 2 * j) % 9 == 0 else CUP)
    man_(w, at(-560, -820, 520), 420, W.unit(at(0.45, 0.8, 0.2)), CUP, SPIDER, "man")


def build(w):
    spider(w)
    web(w)
    coffee(w)
    B.first(w, "eye", "fang", "head", "leg", "spider", "handle", "coffee", "cup", "steam", "spoke", "thread", "manface", "man", "bench")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "spider": {"pos": at(260, 720, 1220).tolist(), "target": at(0, 640, 200).tolist(), "fov": 80},
    "cup": {"pos": at(520, -300, 1240).tolist(), "target": at(260, -420, 260).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Bee", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
