"""A dog running right over the core with the ball in its mouth, and eleven people after it.

It's not giving it back.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogpitch"
SEED = 1770
NAME = "He Would Like to Know What You Are Going to Do About It"
DESCRIPTION = "There's a cricket match on, it's Ireland, it's a cup game. And she's hit it, it's gone down to the boundary, and they're running. And a girl's gone to pick it up. And there's a dog on the pitch. It's a little one, it's got its lead on, it's got away from somebody. And it's got there first. And it's picked it up and it's looked round at them all. Well, there's thirteen of them now, there's two umpires. And it's gone straight down the middle, it's gone round the wicket, it's been all over. They've put their arms out. And it's gone up to the one who hit it, and it's let her have a look, and it's gone off again. And they've given it player of the month. He's called Dazzle. He's the best fielder they've ever had. He only won't throw."
SUBJECT = "Dazzle, a small dog who stole the ball during a women's cricket match in Ireland"
PARTS = {"nucleus": "Hemeanttodothat", "membrane": "Thiswonthurt", "cytoplasm": ("Ladybird", "even"), "sky": "Heisverygoodreally"}
ORIGIN = {
    "maker": "a living dog called Dazzle",
    "today": "a girl who nearly had it",
    "needs": "a cricket ground in Ireland, one evening in September",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GRASS, PLAYER, DOG = W.TEAMS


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


def slab(w, tag, c, a, b, na, nb, ph, look, th=22):
    """a flat piece, na by nb plates, a and b its two edges"""
    A, C = W.unit(a), W.unit(b); la, lb = np.linalg.norm(a) / na, np.linalg.norm(b) / nb; n = np.cross(A, C)
    for i in range(na):
        for j in range(nb):
            p = c + A * la * (i + 0.5 - na / 2) + C * lb * (j + 0.5 - nb / 2); w.part = tag
            if ph(p) and 500 < np.linalg.norm(p) < 1104:
                w.plate(p, n, C, (la * 0.92, th, lb * 0.92), look(i, j))


ANY = lambda p: True

def lump(w, c, s, u, f, R, n, k, look, tag, th=24):
    w.part = tag; ball(w, c, (s, u, f), R, n, (k, th, k), look)


def dog(w):
    P = curve([at(-500, 520, 200), at(-280, 640, 200), at(20, 660, 210), at(330, 610, 220)], 610, 850, 20); tube_(w, P, [(0, 100), (0.3, 108), (0.8, 146), (1, 112)], "body", 38, 26, lambda t, f, i, q: W.BLUE if 0.35 < t < 0.55 and math.cos(f) > -0.2 else DOG, Z)
    N = curve([at(330, 630, 230), at(450, 700, 240), at(500, 735, 245)], 600, 1000, 18); tube_(w, N, [(0, 112), (1, 90)], "neck", 33, 25, lambda t, f, i, q: PLAYER if i == len(N) // 2 else DOG, Z)
    c = at(565, 765, 270); f = W.unit(at(0.74, -0.30, 0.60)); s, u = hd(w, c, f, (116, 112, 116), 160, (33, 26, 33), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m, d in ((1, 0), (-1, -1)):                                        # it's got hold of it underneath as well
        w.part = "muzzle"; rd(w, [c + f * (108 + 23 * k) - u * (14 - 62 * d + 5 * k * -d) for k in range(6 + d)], 96 + 12 * d, 48, 22, lambda k, *_, d=d: GRASS if k == 5 else W.BLUE if k == 0 else DOG, normal=u)
    b = c + f * 262 - u * 52; lump(w, b, s, u, f, (62, 62, 62), 44, 31, lambda i, d: PLAYER if abs(d[0]) > 0.16 else W.BLUE, "ball", 34)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 44 + f * 66, W.unit(s * m + f * 0.8), u, 46, GRASS)
        for r in range(2):                                                 # going along behind
            w.part = "ear"; rd(w, [c + s * m * (104 + 10 * k) + u * (74 + 10 * k - 0.9 * k * k - 32 * r) - f * (10 + 26 * k) for k in range(8 - r)], 36, 26, 26, lambda k, *_: W.BLUE if k > 5 else DOG, normal=s * m + u * 0.3)
    for q, V in enumerate(([(330, 520, 290), (560, 400, 310), (790, 330, 320), (900, 240, 330)], [(300, 520, 130), (520, 340, 110), (740, 200, 100), (850, 100, 100)], [(-480, 450, 290), (-650, 260, 310), (-860, 200, 310), (-960, 70, 310)], [(-470, 450, 120), (-580, 220, 110), (-760, 90, 90), (-830, -60, 80)])):
        K = curve([at(*v) for v in V], 540, 1085, 19); tube_(w, K, [(0, 88), (0.4, 54), (1, 40)], "leg", 32, 24, lambda t, f1, i, q1: W.BLUE if t > 0.88 else DOG, Z)
    T = curve([at(-560, 560, 200), at(-700, 700, 200), at(-690, 850, 200)], 600, 1080, 19); tube_(w, T, [(0, 40), (1, 22)], "tail", 26, 24, lambda t, f, i, q: W.BLUE if t > 0.75 else DOG, Z)
    w.part = "lead"; rd(w, list(curve([at(440, 760, 330), at(240, 850, 340), at(20, 800, 350), at(-220, 860, 340), at(-420, 800, 330)], 700, 1000, 27)), 20, 26, 26, lambda k, *_: W.BLUE if k % 4 == 3 else PLAYER)


def match(w):
    for r in range(4):
        R = 700 + 92 * r; n = int(math.tau * R / 96)
        for i in range(n):
            a = (i + 0.5 * (r % 2)) / n * math.tau; p = ring(a, R, -330 - 30 * r); w.part = "grass"; w.plate(p, Z, ring(a, 1), (87, 16, 84), W.BLUE if (i + r) % 7 == 0 else GRASS) if np.linalg.norm(p) < 1108 else None
    for q in range(11):                                                    # there's two umpires
        a = math.radians(196 + 14.8 * q); o = ring(a, 1); t = ring(a + math.pi / 2, 1); b = o * 870 + Z * (10 + 90 * (q % 2)); u = -o; k = 1.0
        w.part = "player"; rd(w, [b + u * 30 * j for j in range(4)], 74, 44, 29, lambda j, *_: W.BLUE if j == 0 else PLAYER, normal=Z)
        lump(w, b + u * 142, t, u, Z, (34, 38, 34), 16, 28, lambda i, d: DOG if d[1] < 0.3 else PLAYER, "playerhead", 32)
        for m in (-1, 1):
            w.part = "arm"; rd(w, [b + u * (92 + 17 * j) + t * m * (44 + 22 * j) for j in range(5)], 26, 32, 27, lambda j, *_: DOG if j == 4 else PLAYER); w.part = "running"; rd(w, [b - u * (22 + 24 * j) + t * m * (20 + 17 * j) - t * 7 * j * (m > 0) for j in range(6)], 32, 34, 28, lambda j, *_: W.BLUE if j == 5 else PLAYER)
    for m in (-1, 0, 1):
        w.part = "stump"; rd(w, [at(-930 + 46 * m, 120 + 32 * k, -80) for k in range(9)], 24, 34, 31, PLAYER)
        w.part = "stump"; rd(w, [at(930 + 46 * m, 120 + 32 * k, -80) for k in range(9)], 24, 34, 31, PLAYER)


def build(w):
    dog(w)
    match(w)
    B.first(w, "eye", "ball", "muzzle", "ear", "head", "lead", "neck", "leg", "tail", "body", "playerhead", "arm", "running", "player", "stump", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 640, 1240).tolist(), "target": at(420, 640, 240).tolist(), "fov": 86},
    "players": {"pos": at(160, -720, 1160).tolist(), "target": at(20, -760, 60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hare", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Kestrel", "Space"))]
HIVES = []
