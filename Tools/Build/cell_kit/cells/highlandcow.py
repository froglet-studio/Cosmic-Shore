"""The face of a Highland cow, with the core for the middle of it, and a fringe that comes down over the lot.

It can see you. It's been able to see you all along.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "highlandcow"
SEED = 1580
NAME = "It Can See You Perfectly Well"
DESCRIPTION = "People say, how does it see where it's going. It can see where it's going. It's going over there, there's some hay. It's got a fringe because of the snow, and because of the wind, which comes off the sea with nothing in the way since Greenland, and in the summer it's because of the midges. It's got two coats. One's for the wet and it hangs down to its knees, and there's a woolly one under that. It's never been in a shed in its life. It's been offered. It's got horns as wide as a car and it scratches its back with them, and it uses them to get the snow off the grass. There's a man on the other side of the fence with a camera, and he's making a little clicking noise. He wants it to put its head up. It's going to stand here for a bit. It'll let him think it's asleep. It knows what he's got in his pocket."
SUBJECT = "The face of a Highland cow, long fringe over its eyes, wide horns, shaggy coat in the snow on Mull."
PARTS = {"nucleus": "Itisgreener", "membrane": "Veins", "cytoplasm": ("Rutting", "even"), "sky": "Sheissittingstill"}
ORIGIN = {
    "maker": "a living Highland cow, and a lot of weather",
    "today": "somebody who was offered a shed",
    "needs": "a wet hill on Mull, in February",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HORN, SNOW, COW = W.TEAMS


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


def face(w):
    for i, d in enumerate(W.fibonacci(620)):                               # a face you fly into
        x, y, z = d @ X, d @ Y, d @ Z
        if z < 0.30 and not (y < -0.62):
            w.part = "face"; w.plate(d * 640 * (1.0 + 0.10 * abs(y)), d, Y, (62, 11, 62), W.BLUE if i % 9 == 0 else COW)
    c = at(0, -500, 430); w.part = "muzzle"; ball(w, c, (X, Y, Z), (310, 150, 200), 250, (40, 17, 40), lambda i, d: W.BLUE if i % 10 == 0 else HORN)
    for m in (-1, 1):
        disc_(w, c + X * 118 * m + Y * 40 + Z * 196, W.unit(Z + X * 0.45 * m), 52, SNOW, "nostril", 8, 24); eye_(w, at(420 * m, 60, 470), W.unit(at(0.45 * m, 0.1, 0.9)), Y, 110, HORN)
        H = curve([at(330 * m, 600, -20), at(560 * m, 640, 190), at(780 * m, 560, 330), at(800 * m, 690, 340)], 640, 1110, 24); L = len(H); w.part = "horn"
        for i in range(L):
            t = i / (L - 1); r = 132 * (1 - 0.66 * t); d = W.unit(H[min(i + 1, L - 1)] - H[max(i - 1, 0)]); g = W.unit(np.cross(d, Z)); h = np.cross(g, d)
            for j in range(9):
                b = j / 9 * math.tau; o = g * math.cos(b) + h * math.sin(b)
                if np.linalg.norm(H[i] + o * r) < 1140:
                    w.plate(H[i] + o * r, o, d, (math.tau * r / 9 * 0.86, 24, 21), W.BLUE if i > L - 5 or i % 7 == 6 else HORN)
        for j in range(5):                                                 # an ear with a lot of hair on it
            V = [at((560 + 44 * i) * m, 330 - 26 * j - (3 + 2 * j) * i * i * 0.6, 120 + 14 * j) for i in range(8)]; w.part = "ear"; rd(w, V, 40, 18, 42, lambda i, *_: W.BLUE if i == 7 else COW, normal=Z)
    for q in range(25):                                                    # and a fringe that comes down over the lot
        x = (q - 12) * 47; s = abs(q - 12) / 12; end = (330 if abs(q - 12) < 8 else -60) - 210 * s + 60 * math.sin(2.7 * q) + (190 if q in (12,) else 0); V = curve([at(x * 0.35, 730, 40), at(x * 0.62, 690, 250), at(x * 0.9, 470, 470 - 90 * s), at(x + 14 * math.sin(3 * q), end, 560 - 170 * s)], 560, 900, 30); w.part = "fringe"; w.rod(list(V), 38, 20, 29, lambda i, *_: W.BLUE if i % 6 == 5 or i > len(V) - 3 else COW, normal=Z)
    for q in range(26):                                                    # and hair on its chin
        a = math.pi * q / 25; V = [at(430 * math.cos(a), -690 - 26 * i, 250 * math.sin(a) + 120 - 8 * i) for i in range(9)]; w.part = "beard"; rd(w, V, 36, 18, 27, lambda i, *_: W.BLUE if i > 6 else COW, normal=Z)


def snow(w):
    for q in range(22):                                                    # it's never been in a shed in its life
        a = q * W.GOLDEN; r = 860 + 150 * ((q * 0.7549) % 1); p = at(r * math.cos(a), 900 * (((q * 0.5698) % 1) * 2 - 1) * 0.9, r * math.sin(a)); p = hold(p, 860, 1050)
        if p @ Z < 0.45 * 900 or abs(p @ X) > 500:
            g = W.unit(np.cross(p, Y)); h = W.unit(np.cross(g, p)); w.part = "flake"
            for k in range(6):
                e = k / 6 * math.tau; d = g * math.cos(e) + h * math.sin(e); rd(w, [p + d * (22 + 24 * i) for i in range(4)], 24, 20, 23, lambda i, *_: W.BLUE if i == 3 else SNOW)
                for m in (-1, 1):
                    f = W.unit(d + np.cross(W.unit(p), d) * m); w.plate(p + d * 62 + f * 22, W.unit(p), f, (16, 18, 34), SNOW)
    for i in range(230):
        a = i * W.GOLDEN; r = 660 * math.sqrt((i + 0.5) / 230); p = at(r * math.cos(a), -940 + 0.12 * r, r * math.sin(a)); w.part = "drift"
        if np.linalg.norm(p) < 1110:
            w.plate(p, W.unit(Y + at(0.15 * math.cos(2 * a), 0, 0.15 * math.sin(a))), X, (70, 26, 70), W.BLUE if i % 9 == 0 else SNOW)


def build(w):
    face(w)
    snow(w)
    B.first(w, "nostril", "eye", "horn", "fringe", "ear", "muzzle", "beard", "face", "flake", "drift")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "horn": {"pos": at(-800, 760, 700).tolist(), "target": at(-300, 300, 0).tolist(), "fov": 90},
    "chin": {"pos": at(420, -640, 960).tolist(), "target": at(0, -420, 200).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Edelweiss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Kestrel", "Space"))]
HIVES = []
