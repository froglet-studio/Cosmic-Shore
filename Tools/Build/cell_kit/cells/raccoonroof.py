"""The front of a very tall building with a window out and the core in it, and a raccoon climbing up past.

It had been on the bins. It went up because there was somebody down there.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "raccoonroof"
SEED = 1619
NAME = "It Has Got to the Seventeenth Floor"
DESCRIPTION = "It had been sitting on a ledge for two days, on another building, and nobody could get it, and they put a bit of wood up for it, and it went right past the wood and up this one. It's twenty-three floors. It just keeps going up. It's got hands like a little old man, it's got hold of the concrete, it's rough. And there's people in there having a meeting. There's a man doing a talk with a graph, and there's a face at the window, it's got a mask on. It has a look at the graph. It has a lie down on the ledge. And it's all over the world by then, there's people in Peru stood up in their kitchens. There's a lot of people hadn't agreed about anything for years, and they all wanted it to get to the top. It had a wash. It went up again when it got dark, it went up floor after floor, and at a quarter to three in the morning it went over the edge. They'd left it some cat food. And everybody went to bed."
SUBJECT = "A living raccoon climbing the outside of a skyscraper."
PARTS = {"nucleus": "Heathasgonein", "membrane": "Walkingthedog", "cytoplasm": ("Upstairswindows", "even"), "sky": "Onlybit"}
ORIGIN = {
    "maker": "a living raccoon, and twenty-three floors",
    "today": "everybody, for one night",
    "needs": "an office block in Saint Paul, on 12 June 2018",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOWER, LIGHTS, RACCOON = W.TEAMS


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


def raccoon(w):
    P = curve([at(620, -330, 330), at(670, -60, 330), at(610, 260, 330), at(430, 540, 330)], 660, 880, 22); tube_(w, P, [(0, 150), (0.3, 190), (0.65, 170), (1, 118)], "raccoon", 38, 10, lambda t, f, i, q: W.BLUE if i % 8 == 7 else RACCOON, Z)
    c = at(330, 700, 390); f = W.unit(at(-0.30, 0.02, 0.95)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (180, 150, 146), 300, (38, 15, 38), lambda i, d: W.BLUE if d[1] > 0.30 and abs(d[0]) > 0.25 and d[2] > 0.2 else RACCOON)
    w.part = "muzzle"; w.rod([c + f * (140 + 22 * i) - u * (44 + 2 * i) for i in range(4)], 96, 78, 22, W.BLUE, taper=lambda t: 1.15 - 0.45 * t); w.part = "nose"; w.plate(c + f * 228 - u * 42, f, s, (40, 24, 32), LIGHTS)
    for m in (-1, 1):
        w.part = "mask"                                                    # it's got a mask on
        for i in range(5):
            o = W.unit(f * 0.92 + s * m * (0.18 + 0.19 * i) + u * (0.14 - 0.05 * i)); w.plate(c + np.array(s * (o @ s) * 180 + u * (o @ u) * 150 + f * (o @ f) * 146) + o * 22, o, u, (34, 20, 78 - 5 * i), LIGHTS)
        o = W.unit(f * 0.88 + s * m * 0.40 + u * 0.12); e = c + s * (o @ s) * 180 + u * (o @ u) * 150 + f * (o @ f) * 146 + o * 46; w.part = "eye"; w.plate(e, o, u, (34, 18, 34), W.BLUE); w.part = "ear"; rd(w, [hold(c + s * m * (124 + 10 * i) + u * (126 + 25 * i) - f * 16, 500, 1118) for i in range(4)], 78, 24, 26, lambda i, *_: W.BLUE if i == 1 else RACCOON, normal=f, taper=lambda t: 1.1 - 0.5 * t)
    for K in ([at(480, 460, 380), at(180, 520, 440), at(-90, 640, 440), at(-250, 800, 400)], [at(560, 420, 330), at(790, 560, 340), at(800, 720, 330)], [at(600, -300, 400), at(330, -400, 440), at(170, -560, 440)], [at(660, -330, 360), at(860, -420, 330), at(830, -600, 300)]):
        L = curve(K, 560, 1060, 21); w.part = "leg"; w.rod(list(L), 92, 84, 21, lambda i, *_: LIGHTS if i > len(L) - 5 else W.BLUE if i % 8 == 7 else RACCOON, taper=lambda t: 1.2 - 0.45 * t); d = W.unit(L[-1] - L[-3]); g = W.unit(np.cross(d, Z))
        for j in range(5):                                                 # hands like a little old man
            w.part = "finger"; rd(w, [L[-1] + W.unit(d + g * (j - 2) * 0.42) * (24 + 18 * i) for i in range(4)], 15, 18, 18, LIGHTS)
    T = curve([at(610, -470, 330), at(520, -660, 360), at(330, -800, 380), at(90, -850, 380), at(-120, -800, 380)], 640, 960, 24); tube_(w, T, [(0, 66), (0.4, 88), (0.85, 76), (1, 40)], "tail", 34, 14, lambda t, f, i, q: LIGHTS if i % 4 > 1 else RACCOON, Z)


def tower(w):
    for i in range(-8, 9):
        for j in range(-12, 13):
            x, y = 104 * i, 80 * j; p = at(x, y, 180); r = math.hypot(x, y)
            if r < 470 or np.linalg.norm(p) > 1108:
                continue
            w.part = "window" if j % 3 else "ledge"
            if j % 3 == 0:
                w.plate(p + Z * 20, Z, X, (100, 22, 34), W.BLUE if i % 4 == 0 else TOWER)
            else:
                lit = (5 * i + 3 * (j // 3) + 40) % 7 < 3; w.plate(p, Z, Y, (64, 26 if lit else 12, 72), LIGHTS if lit else TOWER); w.part = "pier"; w.plate(p + X * 52 + Z * 24, Z, Y, (20, 18, 74), W.BLUE if i % 2 else TOWER)
    for i in range(40):                                                    # there's a window out
        a = i / 40 * math.tau
        for z in (180, 90, 0, -90):
            w.part = "hole"; w.plate(ring(a, 484 if abs(z) > 60 else 494, z), ring(a, 1), Z, (66, 8, 78), W.BLUE if z == 180 or i % 8 == 0 else TOWER)
    for q in range(3):                                                     # there's people in there having a meeting
        w.part = "graph"; p = at(-700 + 104 * q, -200, 250)
        rd(w, [p + Y * 34 * i for i in range(2 + 2 * q)], 56, 26, 32, W.BLUE)


def build(w):
    raccoon(w)
    tower(w)
    B.first(w, "eye", "nose", "mask", "muzzle", "ear", "head", "finger", "leg", "tail", "raccoon", "graph", "hole", "ledge", "window", "pier")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 720, 1160).tolist(), "target": at(300, 680, 380).tolist(), "fov": 78},
    "tail": {"pos": at(160, -560, 1080).tolist(), "target": at(200, -620, 340).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
