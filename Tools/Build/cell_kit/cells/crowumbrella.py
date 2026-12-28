"""A crow hanging upside down off an umbrella in the wind, and the core's where the ribs all meet.

It isn't stuck. It's doing it again.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowumbrella"
SEED = 2134
NAME = "It Has Let Go Twice and Come Straight Back for Another Go"
DESCRIPTION = "A crow hanging upside down off somebody's umbrella, in the wind, and the core's where all the ribs meet. It blew off a lady at the bus stop. It went over the bank and the library, and it's caught on the lights. And the crow's come down to see if it's a dead one. And it's gone round. And it's got hold of the edge with both feet, and it's let itself fall over backwards. And it's swung. It's not for anything. You can't eat it, there's nobody to show. It's gone round four times and it's shouted. And it's got off, and it's gone up on the bank, and it's looked at it with its head on one side. And it's looked to see who was looking. And there's eleven people at that bus stop, and the bus came and went. And it's fetched its brother."
SUBJECT = "a crow playing in the wind hanging upside down from a blown away umbrella"
PARTS = {"nucleus": "Parasols", "membrane": "Veins", "cytoplasm": ("Feather", "even"), "sky": "Rooftops"}
ORIGIN = {
    "maker": "a living crow that's fetched its brother",
    "today": "a lady who's gone without her umbrella",
    "needs": "a street with a wind down it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STREET, UMBRELLA, CROW = W.TEAMS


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

def ear_(w, c, s, u, f, x, y, L, wide, lean, C, tag="ear", n=5, inside=None):
    """two ears that stand up: x and y where on the head, L how long, lean how far out"""
    for m in (-1, 1):
        d = W.unit(u + s * m * lean); w.part = tag; rd(w, [c + s * m * x + u * y + d * L * k / (n - 1) for k in range(n)], wide, 26, L / n * 1.1, lambda k, *_: W.BLUE if k in (1, 2) else C, taper=lambda t: 1.15 - 0.75 * t, normal=f)



A0 = W.unit(at(0.10, 0.34, -0.93))                                         # the way that the umbrella points


def frame():
    g = W.unit(np.cross(Y, A0)); return g, np.cross(A0, g)


def umbrella(w):
    """it blew off a lady at the bus stop"""
    g, h = frame()
    for r in range(8):
        R = 430 + 74 * r
        for q in range(8):                                                 # eight ribs and eight bits of cloth
            for k in range(4 + r // 2):
                n = 4 + r // 2; a = (q + (k + 0.5) / n) / 8 * math.tau; dip = math.sin(math.pi * (k + 0.5) / n); v = g * math.cos(a) + h * math.sin(a); p = v * (R - 34 * dip * r / 7) + A0 * (330 - 0.00052 * R * R - 30 * dip); w.part = "cloth"
                if not 484 < np.linalg.norm(p) < 1112:
                    continue
                w.plate(p, W.unit(A0 + v * 0.0010 * R), v, (math.tau * R / 8 / n * 0.88, 15, 70), W.BLUE if q % 2 else UMBRELLA)
    for q in range(8):
        a = q / 8 * math.tau; v = g * math.cos(a) + h * math.sin(a); w.part = "rib"; rd(w, [v * R + A0 * (330 - 0.00052 * R * R - 46) for R in range(440, 1080, 62)], 22, 26, 54, W.BLUE); w.part = "tip"; p = v * 1040 + A0 * (330 - 0.00052 * 1040 ** 2)
        if np.linalg.norm(p) < 1105:
            lump(w, p, g, h, A0, (26, 26, 26), 6, 24, lambda i, d: W.BLUE, "tip", 24)
    P = [-A0 * (440 + 58 * k) for k in range(8)]; w.part = "stick"; rd(w, P, 44, 44, 52, STREET); e = P[-1]
    for k in range(9):                                                     # with a crook on the end
        t = k / 8 * math.pi; p = e - A0 * 70 * math.sin(t) - Y * (80 - 80 * math.cos(t)); w.part = "stick"
        if np.linalg.norm(p) < 1110:
            w.plate(p, X, W.unit(-A0 * math.cos(t) - Y * math.sin(t)), (44, 44, 34), W.BLUE if k > 5 else STREET)


def crow_(w, c, k, up, side, look, lead):
    """a crow the wrong way up, letting itself fall"""
    f = look; s = W.unit(np.cross(up, f)); u = np.cross(f, s); m1 = lambda i, d: W.BLUE if i % 11 == 0 else CROW
    lump(w, c, s, u, f, (92 * k, 170 * k, 96 * k), int(110 * k), 40 * k, m1, "body", 30); h = c + u * 225 * k + f * 34 * k; lump(w, h, s, u, f, (74 * k, 72 * k, 82 * k), int(66 * k), 32 * k, lambda i, d: CROW, "head", 28)
    b = W.unit(s * side + f * 0.5); w.part = "beak"; rd(w, [h + b * (84 + 32 * j) * k for j in range(4)], 54 * k, 50 * k, 32 * k, STREET, taper=lambda t: 1.1 - 0.8 * t); eye_(w, h + f * 82 * k + b * 24 * k + u * 18 * k, W.unit(f + b * 0.3), u, 34 * k, W.BLUE)
    for m in (-1, 1):                                                      # and it's swung
        for q in range(9):
            t = q / 8; r0 = c + u * (70 - 20 * t) * k + s * m * (90 + 260 * t) * k - f * 26; d = W.unit(s * m * (0.25 + 0.9 * t) - u * (1.05 - 0.9 * t) * (1 if lead else -0.6)); L = int(3 + 2 * math.sin(math.pi * (0.25 + 0.6 * t)))
            for j in range(L):
                p = r0 + d * (30 + 62 * j) * k; w.part = "wing"
                if 484 < np.linalg.norm(p) < 1118:
                    w.plate(p, f, d, (46 * k, 26, 58 * k), W.BLUE if j == L - 1 else CROW)
        w.part = "foot"; rd(w, [c - u * (165 + 34 * j) * k + s * m * 42 * k for j in range(4)], 28, 28, 33, STREET)
    for q in range(-2, 3):
        for j in range(4):
            d = W.unit(-u + s * 0.22 * q); p = c + d * (190 + 60 * j) * k - f * 60; w.part = "tail"
            if np.linalg.norm(p) < 1118:
                w.plate(p, f, d, (48 * k, 24, 56 * k), W.BLUE if j == 3 else CROW)


def street(w):
    for q in range(11):                                                    # over the bank and the library
        x = -900 + 180 * q; z = -120 + 0.0005 * x * x - 60 * (q % 3); y0 = -560 - 0.20 * (900 - abs(x)); hgt = 3 + (q * 7) % 4
        for j in range(hgt):
            for i in (-1, 0, 1):
                p = at(x + 56 * i, y0 - 78 * (hgt - j) + 230, z); w.part = "house"
                if 484 < np.linalg.norm(p) < 1105:
                    w.plate(p, Z, Y, (52, 60, 72), W.BLUE if i == 0 and j % 2 else STREET)
        for m in (-1, 1):
            for i in range(3):
                p = at(x + m * (22 + 40 * i), y0 + 230 - 26 + 74 - 38 * i, z); w.part = "roof"
                if 484 < np.linalg.norm(p) < 1105:
                    w.plate(p, W.unit(Y + X * m), W.unit(X * m - Y), (90, 24, 52), STREET)


def build(w):
    crow_(w, at(-560, 150, 470), 1.30, -Y, 1, Z, True)
    crow_(w, at(600, 640, 350), 0.84, Y, -1, W.unit(Z * 0.94 - Y * 0.3), False)
    umbrella(w)
    street(w)
    B.first(w, "eye", "beak", "head", "foot", "body", "wing", "tail", "tip", "stick", "rib", "cloth", "roof", "house")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-200, 120, 1470).tolist(), "target": at(-40, 60, 0).tolist(), "fov": 84},
    "side": {"pos": at(-1080, 220, 900).tolist(), "target": at(0, 60, 0).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
