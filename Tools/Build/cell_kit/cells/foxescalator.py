"""A fox going up an escalator on its own, over the core, standing on the right.

It's gone midnight. It's got off at Walthamstow.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxescalator"
SEED = 1639
NAME = "It Stood on the Right"
DESCRIPTION = "It's the last one up. There's a man with a brush at the bottom, he's got his headphones in, and something goes past his feet. It doesn't run. It comes along the passage by the wall with its head down, like you do, it looks at the map. Well, it goes past the map. And it gets to the escalator and it stops, and it watches the steps come out, one, two, three, and it steps on. It's done it before. And it sits down. It goes up past all the adverts, there's a musical, there's one about your teeth. It's looking straight ahead. There's a girl coming down the other side with her shoes in her hand, and they see each other, and there's that thing where you don't say anything. And at the top it gets up in plenty of time, and it steps off, and it goes under the barrier. He told them in the mess room. He said, it stood on the right. And the lady from the ticket office said, well, that's more than you can say for some."
SUBJECT = "A living red fox riding up an escalator in a London Underground station."
PARTS = {"nucleus": "Movealongplease", "membrane": "Onetallgentleman", "cytoplasm": ("Hallowseve", "even"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "a living fox, and the last train",
    "today": "a man with a brush",
    "needs": "Walthamstow Central, at eleven minutes to one",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STAIR, POSTER, FOX = W.TEAMS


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
    P = curve([at(-430, 280, 160), at(-240, 480, 180), at(60, 620, 190), at(300, 700, 200), at(410, 750, 250)], 520, 800, 21); tube_(w, P, [(0, 118), (0.3, 142), (0.75, 138), (1, 104)], "fox", 36, 11, lambda t, f, i, q: W.BLUE if i % 8 == 7 else FOX, Y)
    c = at(490, 750, 320); f = W.unit(at(0.66, -0.16, 0.73)); s, u = hd(w, c, f, (140, 116, 138), 230, (34, 14, 34), lambda i, d: W.BLUE if d[1] < -0.2 and abs(d[0]) > 0.3 and d[2] > 0 else FOX); w.part = "snout"; w.rod([hold(c + f * (118 + 20 * i) - u * (22 + 3 * i), 500, 1130) for i in range(5)], 80, 60, 20, lambda i, *_: W.BLUE if i in (0, 1) else FOX, normal=u, taper=lambda t: 1.15 - 0.6 * t); w.part = "nose"; w.plate(hold(c + f * 222 - u * 28, 500, 1140), f, s, (36, 22, 30), POSTER)
    for m in (-1, 1):
        eye_(w, c + s * m * 74 + u * 34 + f * 92, W.unit(f + s * m * 0.6 + u * 0.2), u, 38, POSTER); w.part = "ear"; rd(w, [hold(c + s * m * (76 + 9 * i) + u * (82 + 23 * i) - f * 10, 500, 1128) for i in range(6)], 84, 22, 24, lambda i, *_: POSTER if i > 3 else W.BLUE if i == 1 else FOX, normal=f, taper=lambda t: 1.15 - 0.95 * t)
        A = curve([at(300, 600, 200 + 80 * m), at(500, 420, 210 + 86 * m), at(620, 200, 210 + 86 * m), at(640 + 40 * m, 60 + 16 * m, 220 + 86 * m)], 600, 900, 22); B1 = curve([at(-430, 260, 170 + 90 * m), at(-560, 60, 160 + 90 * m), at(-500, -160, 170 + 90 * m), at(-610, -430, 190 + 90 * m)], 520, 860, 22)
        for L in (A, B1):
            w.part = "leg"; w.rod(list(L), 72, 66, 22, lambda i, *_: POSTER if i > len(L) - 7 else W.BLUE if i % 8 == 7 else FOX, taper=lambda t: 1.4 - 0.75 * t); w.part = "paw"; rd(w, [L[-1] + at(18 + 22 * i, -10, 6) for i in range(3)], 54, 34, 22, POSTER)
    T = curve([at(-460, 300, 130), at(-700, 380, 90), at(-880, 240, 60), at(-920, -20, 60), at(-820, -200, 80)], 560, 1000, 22)
    for i, p in enumerate(T):
        t = i / (len(T) - 1); d = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); g = np.cross(Z, d); K = 40 + 112 * math.sin(math.pi * min(1, 0.10 + 0.86 * t)) ** 0.8
        for m in (-1, 1):
            for j in range(3):
                q = p + g * m * K * (0.17 + 0.32 * j) + d * 26 * j; w.part = "tail"
                if 486 < np.linalg.norm(q) < 1118:
                    w.plate(q, W.unit(Z + g * m * 0.3 * j), W.unit(g * m + d * 0.9), (22, 14, K * 0.36), W.BLUE if t > 0.80 else FOX)


def stair(w):
    up = W.unit(at(0.79, 0.61, 0))
    for i in range(-13, 14):                                               # one, two, three
        b = at(150, -470, 0) + up * 88 * i
        for k in range(5):
            z = 40 + 84 * k
            for p, n, d, sz in ((b + Z * z, Y, X, (80, 11, 66)), (b + at(-38, -30, z), X, Y, (80, 16, 48))):
                if 488 < np.linalg.norm(p) < 1106:
                    w.part = "step"; w.plate(p, n, d, sz, W.BLUE if n is Y and k in (0, 4) else STAIR)
        for z in (-30, 455):
            for h in range(4):
                p = b + at(0, 30 + 56 * h, z); w.part = "rail" if h == 3 else "side"
                if 488 < np.linalg.norm(p) < 1112 and (z < 0 or h < 1):
                    w.plate(p, Z, up, (52, 24, 82), W.BLUE if h == 3 or z > 0 else STAIR)
    for q in range(5):                                                     # there's one about your teeth
        c = at(-560, 0, -330) * 0 + at(-420 + 210 * q, -120 + 200 * q - 330, -560 + 24 * abs(q - 2))
        if q in (1, 2) and False:
            continue
        for i in range(-2, 3):
            for j in range(-2, 3):
                p = c + at(38 * i, 48 * j, 0)
                if 488 < np.linalg.norm(p) < 1110:
                    w.part = "poster"; w.plate(p, Z, Y, (35, 60, 45), W.BLUE if abs(i) == 2 or abs(j) == 2 else POSTER)
    for i in range(-9, 10):                                                # and the roof goes up too
        for k in range(6):
            a = math.radians(40 + 20 * k); p = at(-330, 560, -200) + up * 92 * i + W.unit(at(-0.61, 0.79, 0)) * 330 * math.sin(a) + Z * 420 * math.cos(a)
            if 760 < np.linalg.norm(p) < 1108 and p @ Z < 60:
                w.part = "roof"; w.plate(p, W.unit(at(-0.61, 0.79, 0) * math.sin(a) + Z * math.cos(a)), up, (110, 16, 82), POSTER if i % 3 == 0 else STAIR)
    h, s = man_(w, at(-420, -900, 420), 190, W.unit(at(0.5, 0.5, 0.7)), POSTER, FOX, "man"); w.part = "brush"; rd(w, [h + at(90, -170 + 34 * i, 40) for i in range(8)], 14, 14, 34, W.BLUE)


def build(w):
    fox(w)
    stair(w)
    B.first(w, "nose", "eye", "ear", "snout", "paw", "leg", "head", "fox", "tail", "manface", "brush", "man", "poster", "rail", "step", "side", "roof")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 720, 1120).tolist(), "target": at(400, 660, 260).tolist(), "fov": 80},
    "man": {"pos": at(-420, -560, 1060).tolist(), "target": at(-380, -700, 360).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
