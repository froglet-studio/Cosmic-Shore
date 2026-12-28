"""A stag standing up at the front of a church, over the core, looking down the aisle.

They'd left the door open for the painters. It's come for the quiet.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "churchstag"
SEED = 1642
NAME = "It Has Come In for the Quiet"
DESCRIPTION = "It's a Thursday. There isn't anybody. There's one lady, she's doing the flowers, she's got the big vase and she's got some greenery. And there's a noise like somebody in heels. And she says, I won't be a minute. And she looks up and it's coming up the middle. It's got a head on it like a tree. It's going very carefully, it's never been on tiles, it puts one down and it has a think. It's had a look at the hymn books. And it's got to the front, and it's turned round, and it's stood there, with the window behind it. They do say about it. There's a saint, he was out hunting on a Friday, and he shouldn't have been, and there was one looked at him, and he never got over it. Well. She'd got a mouthful of pins. It stood there for about as long as a hymn. Then it had her lilies. It had all of them, one at a time, and it went back down the aisle and out, and it shut its eyes a bit at the light. She did it with ferns."
SUBJECT = "A living red deer stag walking up the aisle of an empty church."
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Thisoneisoverdue", "cytoplasm": ("Moosecall", "even"), "sky": "Pulledrightback"}
ORIGIN = {
    "maker": "a living red deer, and an open door",
    "today": "a lady doing the flowers",
    "needs": "the chancel step at Saint Hubert's, on a Thursday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PEW, WINDOW, STAG = W.TEAMS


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


def stag(w):
    for m in (-1, 1):
        L = curve([at(m * 330, 470, 120), at(m * 560, 260, 150), at(m * 610, -60, 170), at(m * 570, -380, 190), at(m * 590, -720, 210)], 560, 1000, 23); tube_(w, L, [(0, 150), (0.25, 128), (0.5, 72), (0.6, 78), (0.9, 54), (1, 66)], "leg", 36, 10, lambda t, f, i, q: WINDOW if t > 0.94 else W.BLUE if i % 7 == 6 else STAG, Z)
        w.part = "hoof"; w.plate(L[-1] + at(20, -34, 40), Z, Y, (34, 50, 52), WINDOW); w.plate(L[-1] + at(-20, -34, 40), Z, Y, (34, 50, 52), WINDOW)
    H = curve([at(-330, 500, 110), at(-180, 610, 170), at(180, 610, 170), at(330, 500, 110)], 560, 760, 22); tube_(w, H, [(0, 150), (0.5, 176), (1, 150)], "chest", 40, 10, lambda t, f, i, q: W.BLUE if i % 7 == 3 else STAG, Z)
    N = curve([at(0, 610, 220), at(0, 700, 300), at(0, 770, 360)], 620, 900, 21); tube_(w, N, [(0, 156), (0.6, 124), (1, 104)], "neck", 36, 12, lambda t, f, i, q: W.BLUE if i % 4 == 3 else STAG, Z)
    c = at(0, 800, 400); f = W.unit(at(0.70, -0.30, 0.64)); s, u = hd(w, c, f, (100, 100, 110), 180, (32, 14, 32), lambda i, d: W.BLUE if i % 11 == 0 else STAG); w.part = "muzzle"; w.rod([hold(c + f * (100 + 22 * i) - u * (14 + 5 * i), 500, 1135) for i in range(7)], 88, 74, 22, lambda i, *_: WINDOW if i == 6 else W.BLUE if i == 5 else STAG, normal=u, taper=lambda t: 1.15 - 0.4 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 26 + f * 64, W.unit(s * m + f * 0.7), u, 44, WINDOW); w.part = "ear"; rd(w, [c + s * m * (96 + 28 * i) + u * (40 + 4 * i) - f * 20 for i in range(6)], 66, 20, 27, lambda i, *_: W.BLUE if i in (2, 3) else STAG, normal=f, taper=lambda t: 0.6 + 0.9 * math.sin(math.pi * (0.15 + 0.8 * t)))
        M = curve([at(m * 60, 900, 340), at(m * 200, 960, 260), at(m * 400, 960, 220), at(m * 600, 830, 200), at(m * 700, 650, 210)], 880, 1090, 24); w.part = "antler"; w.rod(list(M), 76, 70, 24, lambda i, *_: W.BLUE if i % 4 == 0 else STAG, taper=lambda t: 1.3 - 0.7 * t)
        for k, (a, L1) in enumerate(((0.10, 190), (0.24, 170), (0.55, 230), (0.74, 200), (0.90, 170))):
            b = M[int(a * (len(M) - 1))]; d = W.unit(at(m * (0.10 if k < 2 else 0.75), -0.1 if k < 2 else 0.35 - 0.2 * (k - 2), 0.95 if k < 2 else 0.35)); w.part = "tine"; rd(w, [hold(b + d * (28 + 25 * i) + Y * 1.4 * i * i, 500, 1118) for i in range(int(L1 / 25))], 50, 46, 25, STAG, taper=lambda t: 1.2 - 0.85 * t)


def church(w):
    for x0, R in ((0, 300), (-560, 210), (560, 210)):                      # with the window behind it
        for m in (-1, 1):
            for i in range(22):
                t = i / 21; x, y = (R, -420 + 700 * t * 1.6) if t < 0.5 else (R - R * (1 - math.cos((t - 0.5) * math.pi * 0.98)) * 1.0, 140 + R * 1.7 * math.sin((t - 0.5) * math.pi * 0.98)); p = at(x0 + m * x, y + (100 if x0 == 0 else 0), -640)
                if 660 < np.linalg.norm(p) < 1108:
                    w.part = "arch"; w.plate(p, Z, W.unit(at(m, 0.4, 0)), (62, 24, 60), W.BLUE if i % 2 else PEW)
        for i in range(-4, 5):
            for j in range(-6, 11):
                x, y = 64 * i, 60 * j; p = at(x0 + x, y + (100 if x0 == 0 else 0), -660)
                if abs(x) < R - 50 and y < 140 + 1.5 * (R - abs(x)) and 670 < np.linalg.norm(p) < 1106:
                    w.part = "glass"; w.plate(p, Z, W.unit(X + Y), (40, 14, 40), WINDOW if (i * i + 2 * j) % 4 else W.BLUE)
    for m in (-1, 1):                                                      # and the hymn books
        for q in range(5):
            z = 760 - 190 * q; b = at(m * 700, -560, z)
            for i in range(-3, 4):
                for g, (dy, dz, n) in enumerate(((60, 0, Z), (120, 0, Z), (10, 50, Y))):
                    p = b + at(66 * i, dy, dz); w.part = "pew"
                    if 488 < np.linalg.norm(p) < 1106:
                        w.plate(p, n, X, (58, 34, 62), W.BLUE if g == 1 else WINDOW)
            for i in (-2, 0, 2):
                p = b + at(66 * i, 168, 10); w.part = "book"
                if 488 < np.linalg.norm(p) < 1106:
                    w.plate(p, W.unit(Z + Y * 0.6), X, (44, 16, 52), WINDOW)
    for i in range(-6, 7):                                                 # it's never been on tiles
        for j in range(-6, 11):
            p = at(76 * i, -790, 76 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "tile"; w.plate(p, Y, X, (71, 20, 71), PEW if (i + j) % 2 else W.BLUE)
    b = at(-330, -760, 640); h, s = man_(w, b, 170, W.unit(at(0.5, 0.7, -0.5)), WINDOW, STAG, "lady"); v = at(330, -740, 600); w.part = "vase"; rd(w, [v + Y * 30 * i for i in range(5)], 84, 84, 30, W.BLUE, taper=lambda t: 1.1 - 0.5 * math.sin(math.pi * t))
    for q in range(9):
        a = q / 9 * math.tau; d = at(0.55 * math.cos(a), 1, 0.55 * math.sin(a)); w.part = "lily"; rd(w, [v + Y * 140 + d * 32 * i for i in range(5)], 26, 26, 34, lambda i, *_: W.BLUE if i < 3 else WINDOW, taper=lambda t: 0.5 + 1.5 * t * t)


def build(w):
    stag(w)
    church(w)
    B.first(w, "eye", "muzzle", "tine", "antler", "ear", "head", "neck", "hoof", "chest", "leg", "lily", "vase", "ladyface", "lady", "book", "pew", "arch", "glass", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 900, 1180).tolist(), "target": at(0, 800, 240).tolist(), "fov": 84},
    "lady": {"pos": at(-260, -420, 1180).tolist(), "target": at(-60, -640, 560).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Flittermouse", "Time"), ("Mouse", "Charge"), ("Butterfly", "Space"))]
HIVES = []
