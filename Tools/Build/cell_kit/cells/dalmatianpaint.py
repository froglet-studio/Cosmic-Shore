"""A dalmatian stood over the core that's spots one end and stripes the other.

He's been sat against a bench.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dalmatianpaint"
SEED = 1820
NAME = "He Was All Spots When He Went Out"
DESCRIPTION = "The council had been round and painted the bench. It was green. And there was a sign on it, but it'd blown off, it was in the flower bed. And there's a lady come along with her dalmatian and she's stopped to talk to somebody. And he's had enough, he's leaned on it. He's leaned on it the whole length of him, and he's had a good rub. And she's got him home and her husband's looked up from his paper. And he said, what have you done with ours? Because it's a spotty dog as far as the middle, and then it's a zebra. And they've had him in the bath. It was gloss. He'd to grow out of it. He had it about eleven weeks and he got quite a lot of attention, and he was a bit flat when it went. And if you go and look at the bench, there's a patch in the middle, and it's covered in hair, and it's got spots."
SUBJECT = "a dalmatian that leaned on a freshly painted bench and got stripes"
PARTS = {"nucleus": "Mindyourback", "membrane": "Mindthewetink", "cytoplasm": ("Drop", "even"), "sky": "Theyallwenthome"}
ORIGIN = {
    "maker": "a living dalmatian who only leaned on it",
    "today": "the council, with a tin of green gloss",
    "needs": "a bench in a park, near a flower bed",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PARK, PAINT, DALMATIAN = W.TEAMS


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

def dalmatian(w):
    P = curve([at(-700, 250, 20), at(-520, 560, 20), at(-180, 680, 20), at(200, 690, 30), at(520, 610, 40), at(640, 600, 60)], 560, 1000, 18)
    def coat(t, a, i, q):
        if t < 0.52:
            return PAINT if q % 6 in (1, 2) else DALMATIAN                 # and then it's a zebra
        return PARK if ((i % 7 - 2) ** 2 + ((q + 4 * (i // 7 % 2)) % 8 - 3) ** 2 < 3.6) else DALMATIAN
    tube_(w, P, [(0, 100), (0.2, 178), (0.6, 158), (0.85, 172), (1, 130)], "body", 35, 20, coat, Z)
    N = curve([at(600, 640, 70), at(650, 700, 110), at(660, 740, 140)], 700, 1090, 18); tube_(w, N, [(0, 122), (1, 94)], "neck", 31, 24, lambda t, a, i, q: PARK if (i // 2 + 2 * (q // 2)) % 5 == 0 else DALMATIAN, Z)
    c = at(520, 770, 240); f = W.unit(at(0.68, -0.20, 0.70)); s, u = dog_(w, c, f, 1.42, DALMATIAN, PARK, long=3, ear=1)
    for x, z, a0, C in ((600, 180, 0.0, 1), (680, -90, 0.12, 1), (-640, 170, 0.0, 0), (-740, -90, -0.12, 0)):
        V = [at(x, 590 if C else 300, z), at(x + (40 if C else -90), 120, z), at(x + (10 if C else 10), -260, z), at(x + 20, -640, z)]; L = curve(V, 520, 1080, 20)
        tube_(w, L, [(0, 110 if C else 128), (0.35, 62), (1, 44)], "leg", 31, 24, lambda t, a, i, q, C=C: (PARK if ((i % 6 - 2) ** 2 + ((q + 4 * (i // 6 % 2)) % 7 - 3) ** 2 < 2.5) else DALMATIAN) if C else (PAINT if i % 7 in (1, 2) else DALMATIAN), Z)
        lump(w, at(x + 50, -672, z + 10), X, Y, Z, (84, 36, 56), 28, 30, lambda i, d: W.BLUE if d[0] > 0.75 else DALMATIAN, "paw", 26)
    T = curve([at(-740, 330, 10), at(-880, 420, 10), at(-950, 560, 10), at(-900, 700, 10)], 700, 1100, 26); w.part = "tail"; rd(w, T, 56, 44, 24, lambda k, *_: PAINT if k % 5 in (1, 2) else DALMATIAN, taper=lambda t: 1.2 - 0.7 * t)


def bench(w):                                                              # it was gloss
    for j in range(5):
        y = -430 + 96 * j; w.part = "slat"; rd(w, [at(-760 + 58 * k, y, -500 - 14 * j) for k in range(27)], 66, 26, 54, lambda k, *_, j=j: W.BLUE if 9 < k < 17 and (k * 3 + j * 5) % 4 == 0 else PAINT, normal=Z)
    for j in range(3):
        w.part = "slat"; rd(w, [at(-760 + 58 * k, -520, -440 + 82 * j) for k in range(27)], 70, 26, 54, PAINT, normal=Y)
    for x in (-700, 700):
        w.part = "iron"; rd(w, [at(x, -760 + 44 * k, -540) for k in range(18)], 50, 44, 42, PARK); rd(w, [at(x, -560 - 40 * k, -200) for k in range(6)], 50, 44, 38, PARK)


def park(w):
    for j in range(6):
        r = 470 + 92 * j; n = int(math.tau * r / 90)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * (-760 + 12 * math.sin(3 * a + j)); w.part = "grass"
            if np.linalg.norm(p) < 1120:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, 15, 82), W.BLUE if (2 * i + 3 * j) % 11 == 0 else PARK)
    e = W.unit(X * 0.95 + Y * 0.1); b = at(360, -640, 640)                 # it had blown off, it was in the flower bed
    for i in range(6):
        for j in range(4):
            w.part = "sign"; w.plate(b + e * 42 * (i - 2.5) + Y * 40 * (j - 1.5), Z, Y, (39, 24, 37), W.BLUE if j in (1, 2) and 0 < i < 5 else PAINT)
    c = at(-420, -650, 620)                                                # the tin
    for j in range(5):
        for i in range(16):
            a = i / 16 * math.tau; v = X * math.cos(a) + Z * math.sin(a); w.part = "tin"; w.plate(c + v * 96 + Y * 40 * (j - 1.5), v, Y, (33, 24, 37), W.BLUE if j == 2 else PAINT)


def build(w):
    dalmatian(w)
    bench(w)
    park(w)
    B.first(w, "eye", "nose", "muzzle", "ear", "head", "neck", "paw", "leg", "body", "tail", "sign", "tin", "iron", "slat", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(720, 680, 1220).tolist(), "target": at(420, 560, 120).tolist(), "fov": 80},
    "stripes": {"pos": at(-620, 420, 1140).tolist(), "target": at(-420, 380, 40).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
