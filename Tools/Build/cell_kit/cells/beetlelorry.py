"""A rhinoceros beetle pulling a toy lorry with the core on the back, and a row of people with their chins on the table.

It has no idea there's anything behind it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "beetlelorry"
SEED = 1880
NAME = "It Has Not Noticed There Is a Lorry"
DESCRIPTION = "They have them in Japan, in the summer. They sell them in the shop, beetles, in a box with some jelly. And they have a competition, to see how much it can pull. And there's a lad's brought his, and it's got a big horn on the front and he's called it Kevin. And they've tied it to a toy lorry with a bit of cotton. And there's a cup of rice in the back. And it's gone. It's just walked off. So they've put another cup in. And it's still going. It's not looked round. And they've put a tin of peaches on. And everybody's got their chin on the table. And they've put a mobile phone in it, and his mum's purse. And it's come to the edge of the table, and it's stopped, and it's had a think. And it's got its wings out. And it's took off. And the whole lot's gone up about an inch. And it's sat back down. He's had it a week. It's been going round with a slipper."
SUBJECT = "rhinoceros beetle pulling a toy lorry in a strength contest in Japan, kabutomushi"
PARTS = {"nucleus": "Itwentineasilyenough", "membrane": "Thirdonedown", "cytoplasm": ("Grain", "even"), "sky": "Fillherup"}
ORIGIN = {
    "maker": "a living beetle called Kevin",
    "today": "a lad with his chin on the table",
    "needs": "a kitchen table in Japan, in the summer",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, LORRY, BEETLE = W.TEAMS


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



def snout_(w, c, s, u, f, R0, dR, n, a0, step, drop, look, tag="muzzle", k=12):
    for g in range(n):
        R = R0 - dR * g
        for i in range(k):
            a = i / k * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = tag; w.plate(c + f * (a0 + step * g) - u * (drop + 3 * g) + o * R, o, f, (math.tau * R / k * 0.88, 27, step * 0.92), look(g, i))


def floor_(w, y, C, tag="floor", rmax=1000, th=14, stripe=5):
    r = 330
    while r < rmax:
        n = int(math.tau * r / 116)
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = o * r + Y * y; w.part = tag
            if 520 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, o, (math.tau * r / n * 0.88, th, 110), W.BLUE if (i * 3 + int(r / 118)) % (2 * stripe + 1) == 0 else C)
        r += 118

def beetle(w):
    c = at(530, -360, 330); d = W.unit(at(0.97, 0, 0.12)); s = W.unit(np.cross(Y, d))
    C0 = c - d * 60 + Y * 20
    for q, v in enumerate(W.fibonacci(330)):
        e = X * v[0] + Y * v[1] + Z * v[2]; a, b, g = e @ d, e @ Y, e @ s
        if b < -0.30:
            continue
        p = C0 + d * 300 * a + Y * 210 * b + s * 220 * g; w.part = "shell"; n = W.unit(d * a / 300 + Y * b / 210 + s * g / 220); w.plate(p, n, W.unit(d - n * (d @ n)), (42, 30, 46), W.BLUE if abs(g) < 0.09 and a < 0.55 or q % 13 == 0 else BEETLE)
    h = c + d * 290 + Y * 30; lump(w, h, d, Y, s, (110, 100, 130), 90, 34, lambda i, e: BEETLE, "head", 32)
    H = curve([h + d * 60 + Y * 80, h + d * 170 + Y * 230, h + d * 160 + Y * 420, h + d * 60 + Y * 540], 500, 1100, 22); tube_(w, H, [(0, 62), (0.8, 38), (1, 30)], "horn", 30, 30, lambda t, a, i, q: W.BLUE if i % 6 == 5 else BEETLE, Z)
    for m in (-1, 1):
        w.part = "horn"; rd(w, [H[-1] + (s * m * 0.8 + Y * 0.6 + d * 0.1) * 30 * k for k in range(1, 4)], 38, 40, 29, BEETLE); eye_(w, h + s * m * 118 + d * 50 + Y * 26, W.unit(s * m + d * 0.5), Y, 48, TABLE)
        for g, x in enumerate((190, 0, -190)):
            L = curve([c + d * x + s * m * 190 - Y * 40, c + d * (x * 1.25) + s * m * 330 + Y * 40, c + d * (x * 1.5) + s * m * 400 - Y * 150, c + d * (x * 1.7) + s * m * 470 - Y * 220], 480, 1090, 24); w.part = "leg"; rd(w, L, 40, 42, 23, lambda k, *_, n=len(L): W.BLUE if k > n - 3 else BEETLE)


def lorry(w):
    e = W.unit(at(0.96, 0, 0.27)); s = W.unit(np.cross(Y, e))
    for i in range(12):                                                    # and there's a cup of rice in the back
        for j in range(-3, 4):
            p = e * (-760 + 92 * i) + s * 96 * j - Y * 480; w.part = "bed"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, e, (90, 34, 88), W.BLUE if (i + j) % 5 == 0 else LORRY)
        for m in (-1, 1):
            for k in range(2):
                p = e * (-760 + 92 * i) + s * 350 * m - Y * (420 - 78 * k); w.part = "gate"
                if 520 < np.linalg.norm(p) < 1085:
                    w.plate(p, s * m, e, (74, 34, 88), W.BLUE if k else LORRY)
    for i in range(5):                                                     # the cab is at the back, it's going backwards
        for m in (-1, 1):
            for k in range(6):
                p = e * (-900 + 74 * i) + s * 300 * m - Y * (420 - 78 * k); w.part = "cab"
                if 560 < np.linalg.norm(p) < 1085:
                    w.plate(p, s * m, Y, (72, 34, 74), W.BLUE if k in (3, 4) and i in (1, 2, 3) else LORRY)
        for j in range(-3, 4):
            p = e * (-900 + 74 * i) + s * 92 * j + Y * 52; w.part = "cab"
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, Y, e, (88, 34, 72), LORRY)
    for x in (-640, -60):
        for m in (-1, 1):
            c = e * x + s * 330 * m - Y * 610
            for h in (0, 1):
                for i in range(18):
                    a = i / 18 * math.tau; o = e * math.cos(a) + Y * math.sin(a); w.part = "tyre"; p = c + o * 118 + s * m * 44 * h
                    if np.linalg.norm(p) < 1090:
                        w.plate(p, o, s, (39, 34, 42), W.BLUE if i % 6 == 0 else TABLE)
            w.part = "hub"; w.plate(c + s * m * 60, s * m, Y, (92, 34, 92), W.BLUE)
    w.part = "cotton"; rd(w, [p for p in (e * 300 - Y * (440 - 4 * k) + at(10 * k, 0, 30 * k) for k in range(7)) if np.linalg.norm(p) > 470], 16, 34, 46, W.BLUE)
    for q, (x, z, R) in enumerate(((-190, -430, 96), (170, -470, 84))):    # they've put a tin of peaches on
        for k in range(4):
            for i in range(12):
                a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = at(x, -400 + 56 * k, z) + o * R; w.part = "tin"
                if np.linalg.norm(p) > 480:
                    w.plate(p, o, Y, (math.tau * R / 12 * 0.88, 34, 53), W.BLUE if k in (0, 3) else LORRY)


def table(w):
    floor_(w, -745, TABLE, "table")
    for q in range(5):                                                     # everybody's got their chin on the table
        a = math.radians(212 + 29 * q); c = X * 860 * math.cos(a) + Z * 860 * math.sin(a) - Y * 330; f = W.unit(-X * math.cos(a) - Z * math.sin(a) + Y * 0.05); s, u = W.unit(np.cross(Y, f)), Y; lump(w, c, s, u, f, (128, 150, 128), 170, 36, lambda i, d: TABLE if d[1] > 0.35 or d[2] < -0.2 else (W.BLUE if i % 5 == 0 else LORRY), "face", 24)
        for m in (-1, 1):
            w.part = "look"; w.plate(c + s * m * 48 + u * 10 + f * 142, f, u, (36, 40, 36), BEETLE)


def build(w):
    beetle(w)
    lorry(w)
    table(w)
    B.first(w, "eye", "look", "horn", "head", "leg", "shell", "cotton", "hub", "tyre", "tin", "gate", "cab", "bed", "face", "table")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 60, 1300).tolist(), "target": at(520, -180, 440).tolist(), "fov": 72},
    "lorry": {"pos": at(-620, 120, 1220).tolist(), "target": at(-320, -260, 60).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Dragonfly", "Time"), ("Moth", "Charge"), ("Mouse", "Space"))]
HIVES = []
