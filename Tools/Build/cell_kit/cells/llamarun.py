"""Two llamas running round and round the core, one at the top and one at the bottom, and everybody after them with ropes.

There's a black one and a white one. The white one started it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamarun"
SEED = 1719
NAME = "The White One Is Going Down Elm Street"
DESCRIPTION = "It's Arizona, and there's two llamas, they've come to visit some old people. It's to cheer them up. And one of them's thought, no. And it's gone. And the other one's gone with it. They're off down the road, a black one and a white one, and there's a policeman. And then there's five, and there's men on golf carts, and there's a man with a rope. He's a bit pleased, he's never got to use it. And there's a helicopter. It's on the television. It's on in offices. There's a woman in Norway's stopped her meeting. They've gone round a roundabout, they've gone in and out of the traffic, they've split up, they've got back together. It was an hour. And nobody in the whole world did anything else. And they got the black one on the grass, and they got the white one off the back of a truck. And the old people had watched all of it. They were very cheered up."
SUBJECT = "Two escaped llamas, a black one and a white one, running through a town chased by men with lassos"
PARTS = {"nucleus": "Androundthechest", "membrane": "Roots", "cytoplasm": ("Star", "streams"), "sky": "Afteryounow"}
ORIGIN = {
    "maker": "two living llamas, who came to cheer somebody up",
    "today": "a man with a rope who has never got to use it",
    "needs": "Sun City, Arizona, on a Thursday in February 2015",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TOWN, BLACKONE, WHITEONE = W.TEAMS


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


def llama(w, a0, C, D, tag):
    """one of them, flat out, with its feet to the core"""
    o, t = ring(a0, 1), ring(a0 + math.pi / 2, 1); G = lambda x, y, z=0.0: ring(a0 + x / 760, 505 + y, z)
    P = curve([G(-270, 230), G(-100, 250), G(100, 240), G(240, 240)], 560, 900, 21); tube_(w, P, [(0, 96), (0.3, 126), (0.75, 126), (1, 92)], tag, 38, 40, lambda x, f, i, q: W.BLUE if (3 * i + 5 * q) % 13 == 0 else C, Z)
    N = curve([G(250, 270, 20), G(320, 350, 40), G(350, 470, 50)], 600, 1040, 20); tube_(w, N, [(0, 82), (1, 60)], tag, 34, 38, lambda x, f, i, q: W.BLUE if i % 5 == 4 else C, Z); c = G(372, 508, 60); f = W.unit(ring(a0 + 372 / 760 + math.pi / 2, 0.86) + Z * 0.5); s = W.unit(np.cross(ring(a0 + 372 / 760, 1), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (74, 72, 88), 90, (29, 30, 29), lambda i, d: C); w.part = "snout"; rd(w, [c + f * (78 + 20 * k) - u * 10 for k in range(5)], 62, 54, 20, lambda k, *_: TOWN if k == 4 else C, taper=lambda x: 1.1 - 0.35 * x)
    for m in (-1, 1):
        eye_(w, c + s * m * 58 + u * 20 + f * 34, W.unit(s * m + f * 0.4), u, 34, D); w.part = "ear"; rd(w, [c + s * m * (30 + 4 * k) + u * (62 + 20 * k) - f * 10 for k in range(4)], 36, 32, 20, C)
    for x0, x1, x2, z in ((-220, -340, -470, 60), (-200, -200, -60, -60), (190, 330, 460, 60), (170, 130, 0, -60)):      # flat out
        L = curve([G(x0, 150, z), G(x1, 70, z), G(x2, 14, z)], 508, 800, 21); w.part = "leg"; w.rod(list(L), 58, 58, 21, lambda k, *_: D if k == len(L) - 1 else W.BLUE if k % 6 == 5 else C, taper=lambda x: 1.3 - 0.5 * x)
    w.part = "tail"; rd(w, [G(-330 - 22 * k, 280 + 14 * k - 3 * k * k) for k in range(5)], 60, 50, 23, C)


def town(w):                                                               # it was an hour
    for q in range(6):
        a = math.radians((-28, 0, 28, 152, 180, 208)[q]); b = ring(a, 760, 40) - Y * 130; f = W.unit(at(-math.cos(a) * 0.6, 0, 0.8)); C = TOWN; man_(w, b, 270, f, C, WHITEONE if q % 2 else BLACKONE, "man")
        m = 1 if q in (0, 2, 4) else -1; h = b + Y * 250; c = h + ring(a + 1.2 * m, 170) + Z * 150; w.part = "rope"
        rd(w, list(curve([b + Y * 190 + Z * 80, h + Z * 130 + (c - h) * 0.3, c - Y * 60], 500, 1100, 23)), 22, 24, 23, lambda k, *_: W.BLUE if k % 4 == 3 else TOWN)
        for i in range(18):
            g = i / 18 * math.tau; p = c + X * 96 * math.cos(g) + Y * 60 * math.sin(g); w.part = "loop"; w.plate(p, Z, X * -96 * math.sin(g) + Y * 60 * math.cos(g), (22, 24, 26), W.BLUE if i % 4 == 0 else TOWN) if 490 < np.linalg.norm(p) < 1106 else None
    for r, k in ((480, 0), (1010, 1), (1066, 1)):
        for j in range(-2, 3) if k == 0 else (0,):
            n = int(math.tau * r / 58)
            for i in range(n):
                a = i / n * math.tau; p = ring(a, r, 62 * j - (260 if k else 0)); w.part = "road"
                if np.linalg.norm(p) < 1106:
                    w.plate(p, ring(a, 1) if k == 0 else Z, Z if k == 0 else ring(a, 1), (math.tau * r / n * 0.9, 9, 57 if k == 0 else 50), W.BLUE if (j == 0 and i % 3 == 0) or (k and i % 5 == 0) else TOWN)
    for q in range(9):
        a = math.radians(20 + 40 * q); b = ring(a, 860, -300); w.part = "house"
        for x in range(-1, 2):
            for y in range(3):
                p = b + X * 50 * x + Y * 50 * (y - 1); w.plate(p, Z, Y, (46, 24, 46), W.BLUE if y == 2 or (x == 0 and y == 1) else TOWN) if np.linalg.norm(p) < 1100 else None


def build(w):
    llama(w, math.radians(90), WHITEONE, TOWN, "white")
    llama(w, math.radians(270), BLACKONE, WHITEONE, "black")
    town(w)
    B.first(w, "eye", "snout", "head", "ear", "leg", "white", "black", "tail", "loop", "rope", "manface", "man", "road", "house")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "white": {"pos": at(-300, 760, 1080).tolist(), "target": at(-60, 640, 60).tolist(), "fov": 80},
    "black": {"pos": at(320, -760, 1080).tolist(), "target": at(60, -640, 60).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "BarrelCactus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Swallow", "Time"), ("Gecko", "Charge"), ("Butterfly", "Space"))]
HIVES = []
