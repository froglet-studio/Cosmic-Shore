"""A sausage dog on a hairdresser's table right over the core, with a dryer on it.

It takes a while. You think you've got to the end of him.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "sausagedryer"
SEED = 1837
NAME = "Just a Bit Off the Middle"
DESCRIPTION = "There's a sausage dog has his hair done. He's a long haired one. He goes in on a Thursday at the same time as her, there's a lady does the dogs next door. And they put him on the table and there isn't enough table. So they've had to get another table. And she starts at his ears, and she's washing him, and she's talking to him. And by the time she's got to the far end the front's dry. And then she's got the dryer out and it all goes backwards. And his ears are stood out like an aeroplane. And he likes it. He's got his eyes shut. And she said, are you going anywhere nice? And he's thought about it. And he comes out and he's twice the size, he's like a draught excluder. And he meets her outside, and she's had hers done. And they've neither of them said anything. They're waiting for the other one."
SUBJECT = "long-haired dachshund, a sausage dog on a groomer's table being blow dried with a hair dryer"
PARTS = {"nucleus": "Itsaysitonthemenu", "membrane": "Cilia", "cytoplasm": ("Feather", "even"), "sky": "Gauze"}
ORIGIN = {
    "maker": "a living sausage dog with his eyes shut",
    "today": "a lady who asked if he was going anywhere nice",
    "needs": "a dog hairdresser's, on a Thursday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SALON, DRYER, DOG = W.TEAMS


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


def dog_(w, c, f, k, DOG, DARK, long=5, ear=1):
    """a dog's head: c its middle, f where it looks, k how big, ear 1 hangs down and -1 stands up"""
    s, u = hd(w, c, f, (140 * k, 134 * k, 134 * k), int(230 * k), (31 * max(k, 0.8), 26, 31 * max(k, 0.8)), lambda i, d: W.BLUE if abs(d[0]) < 0.2 and d[1] > 0 else DOG)
    for m in (-1, 1):
        eye_(w, c + s * m * 66 * k + u * 32 * k + f * 114 * k, W.unit(f + s * m * 0.4), u, 52 * k, DARK); w.part = "ear"
        rd(w, [c + s * m * (128 + 14 * j) * k + u * (70 - 30 * j) * k for j in range(7)] if ear > 0 else [c + s * m * (76 + 5 * j) * k + u * (138 + 27 * j) * k for j in range(5)], 72 * k, 32, 29 * k, lambda j, *_: W.BLUE if j % 3 == 2 else DOG, taper=(lambda t: 0.8 + 0.4 * t) if ear > 0 else (lambda t: 1.2 - 0.9 * t), normal=f)
    for g in range(long):
        R = (68 - 4 * g) * k
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (122 + 27 * g) * k - u * 34 * k + o * R, o, f, (math.tau * R / 10 * 0.88, 26, 26 * k), W.BLUE)
    lump(w, c + f * (112 + 27 * long) * k - u * 14 * k, s, u, f, (40 * k, 30 * k, 26 * k), 13, 25, lambda i, d: DARK, "nose"); return s, u

def dog(w):
    P = curve([at(-760, 300, 0), at(-700, 480, 0), at(-440, 600, 0), at(0, 640, 0), at(420, 600, 10), at(600, 560, 40)], 560, 900, 18); tube_(w, P, [(0, 90), (0.15, 136), (0.5, 122), (0.85, 144), (1, 120)], "body", 36, 10, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 19 == 0 else DOG, Z)
    c = at(630, 600, 200); f = W.unit(at(0.72, 0.06, 0.70)); s, u = hd(w, c, f, (124, 124, 128), 200, (31, 26, 31), lambda i, d: DOG)
    for m in (-1, 1):
        w.part = "eye"; rd(w, [c + s * m * (50 + 20 * j) + u * (44 - 7 * (j - 1) ** 2) + f * (112 - 14 * j) for j in range(3)], 20, 40, 22, SALON, normal=W.unit(f + s * m * 0.5))      # he's got his eyes shut
        for r in range(3):                                                 # his ears are stood out
            w.part = "ear"; rd(w, [c + s * m * (110 + 14 * k) - f * (30 + 28 * k) + u * (70 - 38 * r + 9 * k) for k in range(8)], 36, 30, 27, lambda k, *_, r=r: W.BLUE if (k + r) % 4 == 3 else DOG, normal=W.unit(s * m + u * 0.2))
    for g in range(5):
        R = 62 - 5.4 * g
        for i in range(10):
            a = i / 10 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (118 + 25 * g) - u * 28 + o * R, o, f, (math.tau * R / 10 * 0.88, 24, 24), W.BLUE if g in (1, 2) else DOG)
    lump(w, c + f * 250 - u * 16, s, u, f, (32, 26, 22), 10, 24, lambda i, d: SALON, "nose", 30)
    for k in range(46):                                                    # and it all goes backwards
        t = k / 45; p = P[int(2 + t * (len(P) - 5))]; d = W.unit(P[int(2 + t * (len(P) - 5)) - 1] - p) if k else X * -1
        for z in (-1, 0, 1):
            b = p + (Y * (122 - 28 * abs(z)) + Z * 96 * z); L = 3; w.part = "hair"; rd(w, [b + (Y * 0.72 + d * 0.8 + Z * 0.35 * z) * 26 * j for j in range(1, L + 1)], 30, 26, 27, lambda j, *_: W.BLUE if j == 2 else DOG, normal=Z)
    for x, z in ((520, 150), (460, -110), (-600, 150), (-660, -110)):
        L = curve([at(x, 460, z), at(x + 10, 340, z), at(x + 10, 236, z + 10)], 480, 960, 20); tube_(w, L, [(0, 78), (1, 56)], "leg", 30, 24, lambda t, a, i, q: DOG, Z); lump(w, at(x + 34, 208, z + 10), X, Y, Z, (74, 34, 52), 22, 29, lambda i, d: W.BLUE if d[0] > 0.6 else DOG, "paw", 26)
    T = [at(-790 - 30 * k, 330 + 34 * k - 1.0 * k * k, 0) for k in range(9)]; w.part = "tail"; rd(w, T, 56, 44, 40, lambda k, *_: W.BLUE if k > 6 else DOG, taper=lambda t: 1.2 - 0.6 * t)


def tables(w):                                                             # so they've had to get another table
    for m in (-1, 1):
        for i in range(5):
            for j in range(5):
                w.part = "table"; w.plate(at(m * (500 + 100 * i), 130, -200 + 100 * j), Y, X, (94, 28, 94), W.BLUE if i in (0, 4) or j in (0, 4) else SALON)
        w.part = "stand"; rd(w, [at(m * 690, 80 - 46 * k, 0) for k in range(17)], 74, 60, 43, lambda k, *_: W.BLUE if k % 4 == 0 else SALON); 
        for i in range(16):
            a = i / 16 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "stand"; w.plate(at(m * 690, -700, 0) + o * 130, W.unit(Y + o * 0.4), o, (45, 30, 90), SALON)
    for j in range(5):
        r = 510 + 104 * j; n = int(math.tau * r / 98)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r - Y * 760; w.part = "tile"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 13, 92), W.BLUE if (i + j) % 2 else SALON)


def dryer(w):
    e = at(330, 1010, 240); aim = at(520, 740, 170); d = W.unit(aim - e); s = W.unit(np.cross(d, Z)); g = np.cross(s, d)
    for k in range(8):
        R = (74, 84, 84, 78, 58, 50, 50, 56)[k]; n = int(math.tau * R / 34)
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + g * math.sin(a); w.part = "dryer"; w.plate(e + d * (-90 + 30 * k) + o * R, o, d, (math.tau * R / n * 0.88, 36, 28), W.BLUE if k in (0, 7) else DRYER)
    h = W.unit(at(-0.75, -0.35, 0.5)); 
    H = [e - d * 20 + h * (90 + 31 * k) for k in range(6)]; w.part = "handle"; rd(w, H, 58, 56, 29, DRYER)
    for q in range(7):                                                     # are you going anywhere nice
        o = s * 26 * (q - 3); w.part = "blow"; rd(w, [aim + o * (1 + 0.15 * k) + (d * 0.1 + at(-0.95, 0.42, 0)) * 44 * k + at(0, 26, 30) * (q % 3) for k in range(1, 9 - abs(q - 3))], 15, 36, 40, lambda k, *_: W.BLUE if k % 3 == 0 else DRYER)
    h1, s1 = man_(w, at(-300, -760, 640), 380, W.unit(at(0.5, 0.45, -0.4)), DRYER, SALON, "lady")
    for q in range(5):
        x = 160 + 130 * q; c = at(x, -640, 560 - 60 * q); w.part = "bottle"
        for j in range(4):
            for i in range(8):
                a = i / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); r = 40 if j < 3 else 22
                if np.linalg.norm(c + Y * 40 * j) > 540:
                    w.plate(c + Y * 40 * j + o * r, o, Y, (math.tau * r / 8 * 0.88, 40, 37), W.BLUE if j == 1 else DRYER)


def build(w):
    dog(w)
    tables(w)
    dryer(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "dryer", "handle", "blow", "paw", "leg", "body", "tail", "hair", "ladyface", "lady", "bottle", "table", "stand", "tile")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(640, 680, 1240).tolist(), "target": at(480, 520, 140).tolist(), "fov": 78},
    "back": {"pos": at(-620, 460, 1140).tolist(), "target": at(-420, 360, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Bee", "Space"))]
HIVES = []
