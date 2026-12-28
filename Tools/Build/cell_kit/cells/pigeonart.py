"""A picture in a gold frame, and the core's the picture, and two pigeons having a look at it.

They can tell it's a Monet. They'd want to see it from further back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pigeonart"
SEED = 1638
NAME = "It Is Not One of His Best"
DESCRIPTION = "There was a man at a university, he'd got eight pigeons, and he'd got some slides. He showed them pictures. If it was a Picasso they could peck it and they'd get some seed, and if it was a Monet they didn't get anything. So that was all right, they got that, it took about three weeks. But then he put up one they'd never seen. And they knew. They looked at it, and they had it, straight off, Picasso. And he put up a Braque, and they said, well, that's a Picasso, more or less. And he put up a Renoir. He turned the Monets upside down and they couldn't do it, and he turned the Picassos upside down and they could. He got a prize for it. And there's people go round a gallery with a thing in their ear, and they don't know. They look at the label. And there's two of them got in on a Tuesday through the skylight, and they were stood in front of the lilies with their heads on one side, and then they both did a bit of a step back."
SUBJECT = "Two living pigeons looking at a framed painting in a gallery, telling Monet from Picasso."
PARTS = {"nucleus": "Neutralexpression", "membrane": "Postroom", "cytoplasm": ("Feather", "even"), "sky": "Hewasageneral"}
ORIGIN = {
    "maker": "living pigeons, and somebody with a projector",
    "today": "a man at a university, and eight of them",
    "needs": "Room Forty-One, on a Tuesday, before anybody's in",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WALL, FRAME, PIGEON = W.TEAMS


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


def pigeon(w, m, dy):
    P = curve([at(880 * m, -520, 60), at(760 * m, -400, 200), at(600 * m, -260 + dy, 330), at(540 * m, -40 + dy, 380), at(560 * m, 110 + dy, 380)], 620, 1050, 20); tube_(w, P, [(0, 70), (0.3, 176), (0.6, 182), (0.85, 104), (1, 80)], "pigeon", 36, 14, lambda t, f, i, q: W.BLUE if (i % 6 == 5 and t < 0.62) or 0.74 < t < 0.84 else PIGEON, Z)
    c = at(560 * m, 220 + dy, 400); f = W.unit(at(-0.80 * m, 0.12, 0.58)); s, u = hd(w, c, f, (106, 108, 122), 180, (33, 14, 33), lambda i, d: W.BLUE if i % 12 == 0 else PIGEON); w.part = "bill"; w.rod([c + f * (124 + 21 * i) - u * (10 + 5 * i) for i in range(4)], 48, 38, 21, FRAME, taper=lambda t: 1.2 - 0.7 * t)
    for g in (-1, 1):
        eye_(w, c + s * g * 104 + u * 14 + f * 32, W.unit(s * g + f * 0.2), u, 62, FRAME); w.part = "foot"; b = at(660 * m, -640, 260 + 90 * g); rd(w, [b + Y * (130 - 32 * i) for i in range(4)], 28, 28, 32, FRAME)
        for q in (-1, 0, 1):
            rd(w, [b + at(-m * 26 * i, 0, 15 * q * i) for i in range(1, 5)], 20, 18, 26, FRAME)
    for j in range(5):                                                     # its wing's folded
        for i in range(8 - j):
            p = at((640 + 34 * i) * m, -250 - 36 * i - 34 * j + dy, 500 - 20 * i - 20 * j); w.part = "wing"
            if 500 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(at(0.35 * m, 0, 1)), W.unit(at(m, -0.8, 0)), (32, 18, 46), W.BLUE if j in (1, 3) else PIGEON)


def picture(w):
    H, V = 640, 520                                                        # a gold one
    for k, (a, z, th) in enumerate(((0, 60, 60), (62, 110, 40), (118, 70, 50))):
        for i in range(-13, 14):
            for m in (-1, 1):
                x = 52 * i
                if abs(x) < H + a:
                    w.part = "frame"; w.plate(at(x, m * (V + a), z + 12 * (i % 2)), Z, X, (48, th * 0.6, 56), W.BLUE if k == 1 and i % 2 else FRAME)
                y = 52 * i
                if abs(y) < V + a:
                    p = at(m * (H + a), y, z + 12 * (i % 2))
                    if np.linalg.norm(p) < 1112:
                        w.plate(p, Z, Y, (48, th * 0.6, 56), W.BLUE if k == 1 and i % 2 else FRAME)
    for mx in (-1, 1):
        for my in (-1, 1):                                                 # with all the twiddles
            c = at(mx * (H + 64), my * (V + 64), 170); w.part = "curl"
            for i in range(17):
                a = 0.62 * i; r = 14 + 6.4 * i; w.plate(c + at(mx * r * math.cos(a), my * r * math.sin(a), 20), Z, at(-math.sin(a) * mx, math.cos(a) * my, 0), (28, 30, 34), W.BLUE if i % 3 == 0 else FRAME)
    for i in range(-14, 15):
        for j in range(-12, 13):
            p = at(76 * i, 76 * j, -330)
            if 540 < np.linalg.norm(p) < 1104 and abs(p @ X) < 1060:
                w.part = "wall"; w.plate(p, Z, Y, (71, 12, 71), W.BLUE if i % 4 == 0 else WALL)
        for j in range(6):
            p = at(76 * i, -700, -190 + 76 * j); w.part = "floor"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (72, 14, 72), W.BLUE if (i + j) % 2 else WALL)
    w.part = "label"; w.plate(at(0, -850, 420), W.unit(Z + Y * 0.3), X, (150, 26, 84), W.BLUE); w.plate(at(0, -850, 446), W.unit(Z + Y * 0.3), X, (100, 14, 16), WALL)
    for m in (-1, 1):
        w.part = "lamp"; rd(w, [at(m * 260 + 0, 800 + 22 * i, 60 + 40 * i) for i in range(5)], 24, 24, 42, W.BLUE); w.rod([at(m * 260 + 40 * i, 880, 260) for i in range(-2, 3)], 70, 54, 39, WALL)


def build(w):
    pigeon(w, 1, 0)
    pigeon(w, -1, 60)
    picture(w)
    B.first(w, "eye", "bill", "head", "foot", "wing", "pigeon", "label", "lamp", "curl", "frame", "floor", "wall")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(760, 320, 1180).tolist(), "target": at(560, 60, 300).tolist(), "fov": 80},
    "label": {"pos": at(0, -640, 1150).tolist(), "target": at(0, -720, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
