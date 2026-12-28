"""The engine of an aeroplane from in front, with the core in the middle, and a python going round the outside of it.

It had got on at Cairns.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "snakewing"
SEED = 1635
NAME = "There Is Somebody on the Wing"
DESCRIPTION = "There's a man in a window seat, he's got his knees up, he's looking out. It's an hour and three quarters. There's the wing, and there's the engine, and there's a bit of a something. He thinks it's a strap. He thinks somebody ought to have done that strap up. And it looks at him. Well. He's told the lady. She's had a look and she's gone very quiet and she's fetched the other one. It's three yards long. It had gone up in there in the night, where it's warm, and now it's doing two hundred and fifty miles an hour. It's holding on. It's trying to get back in, it's pulling itself along a bit, and then the wind has it. Everybody's come over to that side. They've all stopped being frightened of it, they're all saying, come on, come on. The captain came on, and he said, ladies and gentlemen. And he couldn't think what came next. It held on all the way to Port Moresby. It had its eyes shut, he said. He'd do it too."
SUBJECT = "A living scrub python wrapped round an aeroplane engine and wing in flight."
PARTS = {"nucleus": "Turbine", "membrane": "Doublewindsor", "cytoplasm": ("Assemblyline", "streams"), "sky": "Slowlyatfirst"}
ORIGIN = {
    "maker": "a living python, and nobody checking",
    "today": "a man in a window seat",
    "needs": "eleven thousand feet up, on the way to Port Moresby",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ENGINE, WINDOW, PYTHON = W.TEAMS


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


def python(w):
    look = lambda t, f, i, q: W.BLUE if (i % 9 in (3, 4) and q % 3 != 1) else PYTHON
    P = curve([ring(math.radians(250 - 560 * t), 720 + 120 * t, 40 + 420 * t - 230 * math.sin(math.pi * t) * 0) for t in np.linspace(0, 1, 30)], 640, 1010, 22); tube_(w, P, [(0, 26), (0.12, 66), (0.5, 88), (0.85, 76), (1, 54)], "python", 28, 8, look, Z)
    e = P[-1]; d = W.unit(P[-1] - P[-4]); c = hold(e + d * 70, 500, 1040); f = W.unit(d * 0.7 + Z * 0.5 - W.unit(e) * 0.35); s = W.unit(np.cross(Z, f)); u = np.cross(f, s); w.part = "head"; w.rod([hold(c + f * (-40 + 25 * i), 500, 1115) for i in range(8)], 186, 110, 25, lambda i, *_: W.BLUE if i == 0 else PYTHON, normal=u, taper=lambda t: 0.72 + 0.62 * math.sin(math.pi * (0.12 + 0.70 * t)))
    for m in (-1, 1):
        eye_(w, c + f * 60 + s * m * 74 + u * 64, W.unit(s * m * 0.5 + u), f, 46, WINDOW)
        w.part = "tongue"; rd(w, [hold(c + f * (150 + 20 * i) + s * m * 5 * max(0, i - 2) * 2.2, 500, 1130) for i in range(5)], 18, 16, 20, WINDOW)


def engine(w):
    for r, z, tilt in ((560, 250, 0.9), (610, 210, 0.45), (640, 140, 0.15), (650, 50, 0), (648, -40, 0), (640, -130, -0.05), (622, -220, -0.1), (596, -310, -0.14), (562, -400, -0.18), (520, -490, -0.2)):
        n = 44
        for i in range(n):
            a = (i + 0.5 * (z < 0)) / n * math.tau; o = ring(a, 1); w.part = "lip" if z > 180 else "engine"; w.plate(ring(a, r, z), W.unit(o + Z * tilt), W.unit(Z - o * tilt), (math.tau * r / n * 0.88, 7, 64 if z > 180 else 84), W.BLUE if z > 220 or (z == 50) or i % 11 == 0 else WINDOW if z in (-40, -220, -400) else ENGINE)
    for m in (-1, 1):                                                      # and there's the wing
        for i in range(13):
            for j in range(4):
                p = at(m * (90 + 72 * i), 720 + 9 * i + 0.0, -330 - 78 * j - 10 * i); w.part = "wing"
                if 660 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(Y + Z * 0.12), X, (68, 22, 74), W.BLUE if j == 0 or i % 6 == 5 else ENGINE)
    for q in range(5):                                                     # everybody's come over to that side
        c = at(-520 + 260 * q, -880 + 70 * abs(q - 2) * 0 + 30 * (2 - abs(q - 2)) * 0, 380 - 70 * abs(q - 2)); w.part = "pane"
        for i in range(18):
            a = i / 18 * math.tau; o = at(math.cos(a), math.sin(a) * 1.25, 0); p = c + o * 86
            if np.linalg.norm(p) < 1115:
                w.plate(p, Z, o, (32, 60, 34), W.BLUE if i % 2 else WINDOW)
        w.part = "passenger"; ball(w, hold(c + at(0, -10, 0), 500, 1080), (X, Y, Z), (46, 54, 44), 40, (28, 40, 28), lambda i, d: PYTHON if d[2] > 0.1 and d[1] < 0.5 else WINDOW)


def build(w):
    python(w)
    engine(w)
    B.first(w, "eye", "tongue", "head", "python", "pane", "passenger", "lip", "wing", "engine")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "window": {"pos": at(60, -700, 1120).tolist(), "target": at(0, -860, 340).tolist(), "fov": 88},
    "side": {"pos": at(900, 520, 620).tolist(), "target": at(200, 200, 0).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Gull", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Swallow", "Space"))]
HIVES = []
