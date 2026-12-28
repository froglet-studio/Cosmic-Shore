"""A sloth bear walking over the core with two cubs on her back, going down a road in the evening.

The one behind's fallen off twice. She waits.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "slothbears"
SEED = 1903
NAME = "They Will Get Off When It Is Uphill"
DESCRIPTION = "There's a bear in India and it's all hair, it's like somebody's thrown a rug over a bear. And it's got two little ones and they're on its back. They get up there and they hold on to the hair, it's what it's for. And she's walking along, and there's a termites' nest, it's as hard as a brick. And she's stopped. And she's put her lips out, and she's got no front teeth, she's got a gap, and she's blown. And then she's sucked. You can hear it from the road. And the little ones have looked over to see what there is. And there's a man on a bicycle and he's got off. He's not going past that. He's having his sandwich."
SUBJECT = "sloth bear carrying her two cubs on her back and sucking up termites"
PARTS = {"nucleus": "Visitinghours", "membrane": "Halfofhimishome", "cytoplasm": ("Ash", "even"), "sky": "Nobodyelsesturn"}
ORIGIN = {
    "maker": "a living bear with a gap in her teeth",
    "today": "a man who has got off his bicycle",
    "needs": "a road in India in the evening",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TREE, EARTH, BEAR = W.TEAMS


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

def bear(w):
    P = curve([at(640, 470, -60), at(480, 610, -40), at(160, 660, -20), at(-180, 640, 20), at(-430, 560, 80)], 600, 1000, 18); tube_(w, P, [(0, 170), (0.25, 214), (0.7, 200), (1, 150)], "body", 46, 13, fur(BEAR), Z)
    for q, (x, z, m) in enumerate(((620, 90, 1), (520, -190, 1), (-500, 130, -1), (-430, -190, -1))):
        L = curve([at(x, 420, z), at(x + 30 * m, 60, z), at(x + 20 * m, -330, z), at(x - 30, -600, z + 40)], 560, 1030, 18); tube_(w, L, [(0, 150), (0.5, 104), (1, 92)], "leg", 40, 13, fur(BEAR, 11), Z)
        for j in range(5):                                                 # claws like a rake
            w.part = "claw"; rd(w, [L[-1] + at(-60 - 34 * k, -14 - 7 * k * k, 34 * (j - 2)) for k in range(4)], 22, 40, 34, W.BLUE)
    c = at(-690, 420, 190); f = W.unit(at(-0.34, -0.42, 0.84)); s, u = hd(w, c, f, (170, 156, 164), 300, (33, 27, 33), lambda i, d: BEAR)
    snout_(w, c, s, u, f, 82, 6, 6, 132, 29, 26, lambda g, i: W.BLUE, "muzzle", 11); lump(w, c + f * 318 - u * 34, s, u, f, (52, 36, 28), 16, 29, lambda i, d: TREE, "nose", 34)
    for k in range(3):                                                     # she's put her lips out
        w.part = "lip"; w.plate(c + f * (300 + 27 * k) - u * (88 + 9 * k), u, f, (80 - 12 * k, 34, 25), TREE)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 46 + f * 134, W.unit(f + s * m * 0.5), u, 38, TREE); e = c + s * m * 172 + u * 104 - f * 20
        for j in range(9):                                                 # it's like a rug
            a = math.radians(100 - 25 * j); v = s * m * math.cos(a) + u * math.sin(a); w.part = "ear"; rd(w, [e + v * (22 + 30 * k) - Y * 5 * k * k for k in range(4)], 25, 30, 29, lambda k, *_: W.BLUE if k == 0 else BEAR, normal=f)
    for j in range(9):
        x = -560 + 26 * j; w.part = "bib"; rd(w, [at(x, 330 - abs(j - 4) * -30 - 30 * k, 250) for k in range(3)], 25, 30, 29, W.BLUE, normal=Z)
    for q in range(52):                                                    # all hair
        t = q / 51; b = P[int(t * (len(P) - 1))]; n = 4 + (q * 5) % 4; z = 206 - 30 * abs(t - 0.4); w.part = "hair"
        rd(w, [b + at(0, 60 - 44 * k, z + 20 * math.sin(min(k, 3) * 0.6)) for k in range(n + 2)], 17, 30, 42, lambda k, *_, q=q, n=n: W.BLUE if k == n or q % 6 == 0 else BEAR, normal=Z)
    for q in range(17):
        x = 620 - 74 * q; w.part = "hair"; b = at(x, 660 if abs(x - 160) < 560 else 560, -190); rd(w, [b + at(8 * k, 90 - 42 * k, -10 * k) for k in range(7)], 40, 28, 40, BEAR, normal=Z)


def cubs(w):
    for q, (x, y, z, k, lk) in enumerate(((330, 890, 20, 1.0, (0.36, -0.10, 0.93)), (-40, 910, 40, 0.94, (-0.50, -0.22, 0.84)))):
        b = at(x, y, z); lump(w, b, X, Y, Z, (112 * k, 80 * k, 96 * k), 120, 31, lambda i, d: W.BLUE if i % 9 == 0 else TREE, "cub", 30)
        c = b + at(-64 * k, 96 * k, 60); f = W.unit(at(*lk)); s, u = hd(w, c, f, (82 * k, 76 * k, 80 * k), 90, (29, 28, 29), lambda i, d: TREE, "cubhead")
        snout_(w, c, s, u, f, 40, 5, 3, 74, 24, 14, lambda g, i: W.BLUE, "cubnose", 8); w.part = "cubeye"; w.plate(c + f * 142 - u * 14, f, u, (26, 30, 20), BEAR)
        for m in (-1, 1):
            w.part = "cubeye"; w.plate(c + s * m * 34 + u * 22 + f * 82, f, u, (20, 34, 20), BEAR); lump(w, c + s * m * 80 + u * 52, s, u, f, (32, 32, 22), 9, 28, lambda i, d: TREE, "cubear", 30)
            w.part = "cubarm"; rd(w, [b + at((-60 + 50 * m) * k, -30 - 32 * j, 104 + 24 * min(j, 2)) for j in range(5)], 44, 42, 32, lambda j, *_: W.BLUE if j == 4 else TREE)


def road(w):
    for g in range(13):                                                    # it's as hard as a brick
        t = g / 12; r = 210 * (1 - t) ** 0.7 + 26; b = at(-860 + 30 * math.sin(g), -780 + 62 * g, 330)
        for i in range(max(6, int(math.tau * r / 62))):
            n = max(6, int(math.tau * r / 62)); a = (i + 0.5 * (g % 2)) / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); p = b + o * r * (1 + 0.16 * math.sin(3 * a + g * 0.4)); w.part = "nest"
            if np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(o + Y * 0.3), Y, (math.tau * r / n * 0.86, 44, 58), W.BLUE if (i + g) % 7 == 0 else EARTH)
    for i in range(-9, 10):
        for j in range(-9, 10):
            p = at(110 * i, -760 - 30 * math.cos(i * 0.6), 110 * j); w.part = "road"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (104, 26, 104), W.BLUE if j == 2 and i % 2 else EARTH)
    for q, (x, z) in enumerate(((860, -330), (700, -640), (-600, -760), (-880, -330))):
        w.part = "trunk"; T = [at(x + 30 * math.sin(k * 0.4 + q), -720 + 60 * k, z) for k in range(19)]; T = [p for p in T if np.linalg.norm(p) < 1040]; rd(w, T, 66, 60, 58, lambda k, *_: W.BLUE if k % 5 == 0 else TREE)
        for j in range(26):
            a = j * W.GOLDEN; h = (j * 0.618) % 1; p = T[-1] + at(170 * h ** 0.5 * math.cos(a), 60 - 150 * ((j * 0.7549) % 1), 170 * h ** 0.5 * math.sin(a)); w.part = "leaf"
            if 640 < np.linalg.norm(p) < 1085:
                w.plate(p, W.unit(Y + ring_(a, 0.5)), W.unit(X * math.cos(a) + Z * math.sin(a)), (54, 26, 78), W.BLUE if j % 6 == 0 else TREE)
    c = at(640, -560, 560)                                                 # he's got off his bicycle
    for m in (-1, 1):
        hoop_(w, c + X * 118 * m - Y * 60, X, Y, 86, "bicycle", 36, 34, lambda i: W.BLUE if i % 4 == 0 else TREE, 600)
    w.part = "bicycle"; rd(w, [c + at(-110 + 44 * k, 40 + 6 * k, 10) for k in range(6)], 30, 36, 40, TREE)
    man_(w, at(860, -560, 330), 330, W.unit(at(-0.8, 0.3, 0.5)), TREE, BEAR, "man")


def build(w):
    bear(w)
    cubs(w)
    road(w)
    B.first(w, "nose", "eye", "lip", "muzzle", "ear", "head", "cubeye", "cubnose", "cubear", "cubhead", "cubarm", "cub", "claw", "bib", "hair", "leg", "body", "nest", "manface", "man", "bicycle", "trunk", "leaf", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-660, 560, 1260).tolist(), "target": at(-420, 320, 140).tolist(), "fov": 74},
    "cubs": {"pos": at(160, 980, 1240).tolist(), "target": at(140, 760, 0).tolist(), "fov": 68},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
