"""An owl on a mantelpiece, black all over, with the core for the fire it came down on top of.

It was quicker than the door.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlchimney"
SEED = 1937
NAME = "It Is a White One, Underneath, It Says"
DESCRIPTION = "There's a man and it's Sunday night and he's got his feet up. And there's a noise in the chimney. And he's thought, that's the wind. And it's gone, scrabble, scrabble, whump. And there's a great big cloud of soot come out across the carpet. And when it's gone there's an owl on the mantelpiece. It's sat next to the clock. It's stood up very straight, it's hoping he'll think it's an ornament. And he's looked at it. And it's looked at him. And it's blinked, and there's two white bits. And his wife's shouted through, what was that. And he's said, nothing, love. And there's foot marks all along the shelf, right past their wedding photo. It's had a look at the wedding photo."
SUBJECT = "sooty owl that fell down a chimney sitting on a mantelpiece above a fireplace"
PARTS = {"nucleus": "Heathasgonein", "membrane": "Fiveminutesmore", "cytoplasm": ("Ash", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living owl who came the quick way",
    "today": "a man with his feet up",
    "needs": "a front room on a Sunday night",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
HEARTH, ROOM, OWL = W.TEAMS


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


def ring_(a, r, z=0):
    return X * r * math.cos(a) + Y * r * math.sin(a) + Z * z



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

def hoop_(w, c, a, b, R, tag, wide, th, look, lo=484, hi=1090, face=None):
    """a hoop round c, in the plane of a and b"""
    n = max(8, int(math.tau * R / 62)); x = np.cross(a, b)
    for i in range(n):
        t = i / n * math.tau; o = a * math.cos(t) + b * math.sin(t); p = c + o * R; w.part = tag
        if lo < np.linalg.norm(p) < hi:
            w.plate(p, o if face is None else face, x if face is None else o, (math.tau * R / n * 0.9, th, wide), look(i))


def beast_(w, y, x0, x1, V, C, tag="body", z=0, every=17, pane=46, th=13):
    """a body standing over the core, along X"""
    P = [at(x, y + 26 * math.cos(x * 0.006), z) for x in range(x0, x1 + 1, 20)]; tube_(w, W.resample(np.array(P), 18), V, tag, pane, th, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % every == 0 else C, Z)


def post_(w, x, z, y0, y1, r0, r1, C, foot, tag="leg"):
    n = int((y0 - y1) / 30); tube_(w, W.resample(np.array([at(x, y0 - 30 * k, z) for k in range(n)]), 18), [(0, r0), (0.4, r1), (1, r1 * 1.1)], tag, 32, 15, lambda t, a, i, q: foot if t > 0.88 else W.BLUE if i % 9 == 8 else C, Z)

def patch_(w, c, a, b, n, na, nb, ph, tag, look, th=24, lo=500, hi=1088):
    """a flat of plates: c its middle, a and b along it, n out of it"""
    for i in range(na):
        for j in range(nb):
            p = c + a * (i - (na - 1) / 2) * ph + b * (j - (nb - 1) / 2) * ph; w.part = tag
            if lo < np.linalg.norm(p) < hi:
                w.plate(p, n, b, (ph * 0.92, th, ph * 0.92), look(i, j))


def fur(k, m=13):
    return lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % m == 0 else k


def big_(w, c, k, *tags):
    """these parts, drawn k times as big about c"""
    P = [(w.c[i], w.R[i], w.s[i], w.dom[i], w.kind[i], w.tag[i]) for i in range(len(w.c))]; back = w.part
    for col in (w.c, w.R, w.s, w.dom, w.kind, w.tag):
        del col[:]
    for p, R, s, d, kd, t in P:
        w.part = t; g = k if t in tags else 1; w.add(c + (p - c) * g, R, s * g, d, kd)
    w.part = back


def ro_(w, tag, c, o, u, r, n, wide, th, C):
    """a flat ring of n plates that looks along o"""
    g = W.unit(np.cross(u, o)); h = np.cross(o, g); w.part = tag
    for i in range(n):
        a = i / n * math.tau; v = g * math.cos(a) + h * math.sin(a); w.plate(c + v * r, o, v, (math.tau * r / n * 0.9, th, wide), C(i) if callable(C) else C)


def sea_(w, y, C, tag, th=26, amp=30):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, y + amp * math.sin(i * 0.8 + j * 0.7), 110 * j); w.part = tag
            if 560 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + X * 0.008 * amp * math.cos(i * 0.8 + j * 0.7)), X, (106, th, 106), W.BLUE if (2 * i + j) % 7 == 0 else C)

def owl(w):
    c = at(0, 740, 80); lump(w, c, X, Y, Z, (190, 170, 140), 330, 38, lambda i, d: W.BLUE if d[2] > 0.3 and i % 3 == 0 else OWL, "body", 46)
    h = at(20, 940, 130); f = W.unit(at(0.10, -0.42, 0.90)); s, u = hd(w, h, f, (150, 118, 124), 200, (31, 27, 31), lambda i, d: OWL)
    for m in (-1, 1):
        for g, r in enumerate((94, 58)):
            ro_(w, "disc", h + s * m * 74 + f * (112 + 8 * g) + u * 4, W.unit(f + s * m * 0.22), u, r, (13, 9)[g], 38, 28, OWL if g == 0 else W.BLUE)
        w.part = "eye"; w.plate(h + s * m * 74 + f * 128 + u * 4, W.unit(f + s * m * 0.22), u, (60, 40, 60), ROOM); w.plate(h + s * m * 74 + f * 152 + u * 4, W.unit(f + s * m * 0.22), u, (22, 20, 22), W.BLUE)
        for g in range(3):                                                 # its wings are out a bit, for balance
            for k in range(9 - g):
                t = k / 8; b = at((170 + 62 * k) * m, 800 - 14 * k + 90 * math.sin(math.pi * t) - 70 * g, 40 - 20 * g); w.part = "wing"
                if np.linalg.norm(b) < 1070:
                    w.plate(b, W.unit(Z + X * m * 0.2), W.unit(at(0.25 * m, -1, 0)), (58, 48, 74), W.BLUE if g == 1 and k % 2 else OWL)
        for k in range(5):
            w.part = "feather"; rd(w, [p for p in (at((520 + 40 * k) * m, 660 - 40 * j + 20 * (k % 2), 10) for j in range(4)) if np.linalg.norm(p) < 1080], 36, 26, 39, lambda j, *_: W.BLUE if j == 2 else OWL, normal=Z)
        for j in range(3):
            w.part = "claw"; rd(w, [at(70 * m + 32 * (j - 1), 622 - 12 * k, 230 + 20 * k) for k in range(3)], 24, 34, 23, ROOM)
    w.part = "beak"; rd(w, [h + f * (140 + 9 * k) - u * (12 + 23 * k) for k in range(4)], 40, 40, 23, ROOM, taper=lambda t: 1.2 - 0.8 * t)


def fireplace(w):
    for y, z1, wd in ((556, 330, 70), (500, 260, 50)):
        for g in range(4):
            w.part = "shelf"; rd(w, [p for p in (at(74 * k, y, z1 - 92 * g) for k in range(-12, 13)) if 500 < np.linalg.norm(p) < 1085], 88, wd * 0.45, 70, lambda k, *_, g=g: W.BLUE if (k + g) % 6 == 0 else HEARTH, normal=Y)
    for m in (-1, 1):
        for g in range(3):
            for j in range(11):
                p = at((620 + 92 * g) * m, 430 - 104 * j, 140 - 30 * g + 10 * (j % 2)); w.part = "tile"
                if np.linalg.norm(p) < 1075:
                    w.plate(p, Z, Y, (86, 26, 98), W.BLUE if (j + g) % 4 == 0 else HEARTH)
        K = at(690 * m, 620, 170); w.part = "stick"; rd(w, [K + Y * 32 * k for k in range(8)], 38, 38, 31, lambda k, *_: W.BLUE if k > 5 else ROOM)
        ro_(w, "stick", K - Y * 8, Y, X, 48, 9, 34, 28, ROOM)
    for i in range(12):                                                    # the arch
        a = math.radians(14 + 152 * i / 11); w.part = "arch"; w.plate(ring_(a, 540, 60), Z, ring_(a, 1), (128, 60, 84), W.BLUE if i % 4 == 0 else HEARTH)
    for k in range(-5, 6):                                                 # the grate
        w.part = "grate"; rd(w, [p for p in (at(92 * k, -430 - 34 * abs(k) * 0 - 40 * j, 330) for j in range(7)) if np.linalg.norm(p) > 500], 36, 44, 39, lambda j, *_: W.BLUE if j == 0 else ROOM)
    w.part = "grate"; rd(w, [at(70 * k, -520, 370) for k in range(-7, 8)], 44, 44, 67, ROOM)
    for q in range(5):
        a = at(-330 + 165 * q, -640 + 24 * (q % 2), 130); L = [a + W.unit(at(0.5 * (-1) ** q, 0.2, 0.85)) * 20 * (k - 7) for k in range(15)]; tube_(w, np.array(L), [(0, 66), (1, 58)], "log", 38, 28, lambda t, a, i, q: W.BLUE if i in (0, 14) or i % 5 == 0 else HEARTH, Y)


def room_(w):
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, -800, 110 * j); w.part = "carpet"
            if np.linalg.norm(p) < 1080:
                w.plate(p, Y, X, (103, 20, 103), W.BLUE if i % 4 == 0 or j % 4 == 0 else ROOM)
    for i in range(13):                                                    # it's come out across the carpet
        a = 0.35 + 2.4 * ((i * 0.7549) % 1); r = 430 + 400 * ((i * 0.5698) % 1); p = X * r * math.cos(a) + Z * r * math.sin(a) + Y * (-700 + 70 * math.sin(i)); w.part = "soot"
        if 560 < np.linalg.norm(p) < 1060:
            lump(w, p, X, Y, Z, (40, 32, 40), 9, 30, lambda i, d: OWL, "soot", 28)
    man_(w, at(-830, -720, 330), 330, W.unit(at(0.6, 0.6, 0.3)), ROOM, OWL, "man"); w.part = "slipper"
    for m in (0, 1):
        rd(w, [at(-660 + 50 * k, -690 + 12 * k, 400 + 90 * m) for k in range(4)], 58, 58, 49, lambda k, *_: W.BLUE if k == 3 else ROOM)


def build(w):
    owl(w)
    big_(w, at(10, 850, 110), 1.18, "head", "disc", "eye", "beak")
    fireplace(w)
    room_(w)
    B.first(w, "eye", "beak", "disc", "claw", "head", "wing", "feather", "body", "shelf", "stick", "arch", "tile", "grate", "log", "slipper", "manface", "man", "soot", "carpet")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(130, 960, 1200).tolist(), "target": at(0, 780, 80).tolist(), "fov": 66},
    "grate": {"pos": at(280, -460, 1330).tolist(), "target": at(0, -380, 150).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Mouse", "Time"), ("Flittermouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
