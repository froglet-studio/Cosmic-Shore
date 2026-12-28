"""A white goat with gold horns on parade, going over the core, and four soldiers underneath keeping up.

He's been a lance corporal. He isn't at the moment.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goatparade"
SEED = 1669
NAME = "He Has Been Reduced to the Ranks"
DESCRIPTION = "He's on the strength. He's got a number, he's got a rank, he's got a man to do his hooves. He gets two cigarettes a day, he eats them. And it's the Queen's birthday, it's Cyprus, it's ninety in the shade. There's all the ambassadors sat there. And he's out in front. He's got the green coat on with the badge, he's got gold on his horns, he's been told. And the band's struck up, and off they go, left, right, left, right, and he's looked round. And he's gone right. He's gone in and out of the drummers. He's got his head down, there's a drummer, he's got a leopard skin on, and he can see him coming. Well. There was an inquiry. Lack of decorum, they put, and disobeying a direct order, and he was a fusilier for three months. The other fusiliers didn't have to stand up for him any more. And then it was the next one, and he never put a foot wrong, and he got it back. He had his picture took. He ate it."
SUBJECT = "William Windsor, Royal Welsh regimental goat, demoted from lance corporal, Queen's birthday parade"
PARTS = {"nucleus": "Notanotherstep", "membrane": "Hehasgotthebottom", "cytoplasm": ("Star", "even"), "sky": "Nothingbutcoppers"}
ORIGIN = {
    "maker": "a living white goat, and the regulations",
    "today": "a man who does his hooves",
    "needs": "a parade ground in Cyprus, on the Queen's birthday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARADE, UNIFORM, GOAT = W.TEAMS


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


def goat(w):
    P = curve([at(560, 520, 110), at(330, 690, 130), at(20, 740, 150), at(-280, 680, 180)], 680, 860, 21); tube_(w, P, [(0, 150), (0.3, 190), (0.75, 180), (1, 140)], "goat", 42, 17, lambda t, f, i, q: (UNIFORM if i % 2 or 0.3 < t < 0.6 else W.BLUE) if 0.22 < t < 0.72 else W.BLUE if i % 6 == 5 else GOAT, Z)
    N = curve([at(-300, 690, 200), at(-440, 750, 260), at(-540, 800, 320)], 700, 1000, 21); tube_(w, N, [(0, 122), (1, 90)], "neck", 34, 17, lambda t, f, i, q: W.BLUE if i % 4 == 3 else GOAT, Z)
    c = at(-515, 690, 420); f = W.unit(at(-0.80, -0.36, 0.48)); s, u = hd(w, c, f, (124, 128, 142), 230, (35, 18, 35), lambda i, d: W.BLUE if i % 11 == 0 else GOAT); w.part = "muzzle"; w.rod([hold(c + f * (132 + 22 * i) - u * (22 + 4 * i), 500, 1120) for i in range(6)], 96, 84, 22, lambda i, *_: UNIFORM if i == 5 else W.BLUE if i == 2 else GOAT, normal=u, taper=lambda t: 1.1 - 0.35 * t); w.part = "beard"
    for q in (-1, 0, 1):
        rd(w, [c + f * (176 - 6 * k) - u * (92 + 25 * k) + s * 17 * q for k in range(5)], 18, 20, 26, W.BLUE if q else GOAT, taper=lambda t: 1.2 - 0.7 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 108 + u * 34 + f * 66, W.unit(s * m + f * 0.4), u, 54, UNIFORM); w.part = "ear"; rd(w, [c + s * m * (120 + 25 * i) + u * (44 - 9 * i) - f * 24 for i in range(5)], 46, 20, 25, lambda i, *_: W.BLUE if i == 2 else GOAT, normal=f, taper=lambda t: 1.1 - 0.4 * t)
        H = curve([c + u * 120 + s * m * 50, c + u * 220 + s * m * 80 + X * 30, c + u * 262 + s * m * 130 + X * 160, c + u * 180 + s * m * 200 + X * 280], 640, 1100, 20); w.part = "horn"; w.rod(list(H), 52, 46, 20, lambda i, *_: W.BLUE if i % 3 == 2 else UNIFORM, taper=lambda t: 1.3 - 0.8 * t)
        for x0, x1, x2, z0, up in ((-300, -520, -600, 200, 210 if m > 0 else 0), (540, 700, 690, 130, 0)):
            L = curve([at(x0, 600, z0 + 80 * m), at((x0 + x1) / 2 - (40 if x0 < 0 else -60), 360, z0 + 96 * m), at(x1 - (150 if up else 0), 60 + up, z0 + 100 * m), at(x2, -330 + up, z0 + 104 * m)], 580, 960, 23); w.part = "leg"; w.rod(list(L), 84, 78, 23, lambda i, *_: UNIFORM if i > len(L) - 4 else W.BLUE if i % 6 == 5 else GOAT, taper=lambda t: 1.4 - 0.75 * t)
    w.part = "plate"; w.plate(c + f * 104 + u * 112, W.unit(f + u * 0.7), s, (72, 20, 72), W.BLUE); w.part = "tail"; rd(w, [at(650 + 22 * i, 640 + 22 * i, 100) for i in range(5)], 56, 44, 30, lambda i, *_: W.BLUE if i == 2 else GOAT, taper=lambda t: 1.2 - 0.6 * t)
    for i in range(16):                                                    # he's got the green coat on
        t = 0.24 + 0.46 * i / 15; k = int(t * (len(P) - 1)); q = P[k] + Z * 150 - Y * 120; w.part = "fringe"; w.plate(q - Y * 30, Z, Y, (20, 22, 56), W.BLUE if i % 2 else UNIFORM)


def parade(w):
    for q in range(4):                                                     # left, right, left, right
        b = at(-420 + 280 * q, -640, 520 - 60 * abs(q - 1.5)); h, s = man_(w, b, 200, W.unit(at(-0.55, 0.42, 0.8)), UNIFORM, GOAT, "man"); w.part = "bearskin"; ball(w, h + Y * 68, (X, Y, Z), (52, 70, 52), 54, (28, 20, 28), lambda i, d: W.BLUE if i % 4 == 0 else PARADE); w.part = "boot"
        for m in (-1, 1):
            L = [b + at(m * 26 - (m if q % 2 else -m) * 13 * k, -24 - 27 * k, 0) for k in range(5)]; rd(w, L, 40, 40, 27, lambda k, *_: W.BLUE if k == 4 else PARADE)
        w.part = "belt"; rd(w, [b + Y * (178 - 26 * k) + s * (-36 + 15 * k) + W.unit(at(-0.55, 0, 0.8)) * 62 for k in range(6)], 17, 14, 28, W.BLUE); w.part = "rifle"; rd(w, [b + at(66, 30 + 30 * k, 40) for k in range(9)], 17, 22, 30, PARADE)
    for i in range(-13, 14):
        for j in range(-12, 13):
            p = at(82 * i, -810 + 0.0 * j, 82 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "ground"; w.plate(p, Y, X, (77, 15, 77), W.BLUE if (i - j) % 6 == 0 else PARADE)
    for m in (-1, 1):                                                      # and flags out
        for q in range(3):
            b = at(m * (930 - 30 * q), -520, 330 - 330 * q); w.part = "pole"; rd(w, [b + Y * 60 * k for k in range(12)], 22, 22, 58, W.BLUE); w.part = "flag"
            for i in range(4):
                for j in range(3):
                    p = b + at(-m * (40 + 50 * i), 500 - 52 * j + 12 * math.sin(1.4 * i + q), 24 * math.sin(1.4 * i)); w.plate(p, W.unit(Z + X * 0.4 * math.cos(1.4 * i)), X, (46, 16, 46), W.BLUE if j == 1 else UNIFORM if (q + j) % 2 else PARADE) if 520 < np.linalg.norm(p) < 1106 else None


def build(w):
    goat(w)
    parade(w)
    B.first(w, "eye", "plate", "beard", "horn", "ear", "muzzle", "head", "neck", "leg", "fringe", "goat", "tail", "manface", "bearskin", "belt", "rifle", "man", "boot", "flag", "pole", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 800, 1200).tolist(), "target": at(-460, 740, 300).tolist(), "fov": 80},
    "men": {"pos": at(-200, -280, 1200).tolist(), "target": at(0, -540, 480).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
