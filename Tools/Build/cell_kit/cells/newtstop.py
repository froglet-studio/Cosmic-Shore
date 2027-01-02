"""Looking straight down on a newt going round the core, which is its pond, and three bulldozers that have had to stop.

It weighs the same as a pound coin.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "newtstop"
SEED = 1966
NAME = "It Weighs the Same as a Pound and It Stopped a Motorway"
DESCRIPTION = "There's going to be a road. It's took them eleven years and there's a man come with a hat on and he's cut a ribbon. And there's forty lorries. And there's a fellow with a net, he's down by a puddle, and he's gone, hang on. And it's a newt. It's about that long. It's got a frill on. And they've all had to turn their engines off. And the man with the hat's come over and he's had a look at it, and he's said, can't you move it. And the fellow's said, no. You can't touch it. You've got to have a licence to touch it. So there's forty lorries. And they've put a little fence round and they've dug it another pond, a nice one, with steps. And they've waited till March. And it's gone over the road to the first one."
SUBJECT = "A great crested newt, a protected species, stopping the building of a road and its bulldozers."
PARTS = {"nucleus": "Onlylooking", "membrane": "Cilia", "cytoplasm": ("Tadpole", "even"), "sky": "Murk"}
ORIGIN = {
    "maker": "a living newt with a frill on",
    "today": "a man with a hat on",
    "needs": "where the road's going to go",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, DIGGER, NEWT = W.TEAMS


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

HEAD = []


def newt(w):
    A = np.linspace(math.radians(-62), math.radians(236), 150); P = np.array([ring_(a, 640 + 26 * math.sin(3.2 * a), 60 + 30 * math.cos(2 * a)) for a in A])[::-1]; S = W.resample(P, 17)
    tube_(w, S, [(0, 74), (0.1, 118), (0.32, 126), (0.5, 104), (0.7, 60), (1, 14)], "body", 36, 22, lambda t, a, i, q: W.BLUE if (7 * i + 5 * q) % 19 == 0 else NEWT, Z)
    for i in range(6, len(S) - 2, 2):                                      # it's got a frill on
        t = i / len(S); r = (126 if t < 0.4 else 126 - 185 * (t - 0.4)); r = max(r, 30); hgt = 3 if t < 0.8 else 2; w.part = "crest"; d = W.unit(S[i + 1] - S[i - 1])
        for k in range(hgt - (i // 2) % 2):
            w.plate(S[i] + Z * (r + 14 + 30 * k), np.cross(Z, d), d, (34 - 5 * k, 30, 30), W.BLUE if k == hgt - 1 else NEWT)
    d0 = W.unit(S[0] - S[4]); h = S[0] + d0 * 70 + Z * 10; s = np.cross(d0, Z)
    lump(w, h, s, Z, d0, (112, 74, 128), 150, 32, lambda i, d: W.BLUE if i % 12 == 0 else NEWT, "head", 26); HEAD[:] = [h]
    for m in (-1, 1):
        lump(w, h + s * m * 78 + Z * 62 + d0 * 30, s, Z, d0, (34, 34, 34), 16, 27, lambda i, d: W.BLUE if d[1] > 0.4 else ROAD, "eye", 28)
        for t, sw in ((0.13, 1), (0.42, -1)):                              # you can't touch it
            i = int(t * len(S)); d = W.unit(S[i - 1] - S[i + 1]); g = np.cross(d, Z) * m; o = 1 if g @ S[i] > 0 else 0.62; L = [S[i] + g * 100, S[i] + g * (180 if o == 1 else 130) + d * 50 * sw + Z * 60, S[i] + g * (260 if o == 1 else 134) + d * 130 * sw + Z * 20]; L = curve(L, 530, 1040, 16); tube_(w, L, [(0, 40), (1, 27)], "leg", 25, 26, lambda t_, a, i_, q: W.BLUE if i_ % 4 == 0 else NEWT, Z)
            for j in range(4):
                v = W.unit(W.unit(L[-1] - L[-3]) + np.cross(Z, W.unit(L[-1] - L[-3])) * 0.55 * (j - 1.5)); w.part = "toe"; rd(w, [p for p in (L[-1] + v * (30 + 25 * k) for k in range(3)) if 490 < np.linalg.norm(p) < 1085], 23, 30, 25, NEWT)


def pond(w):
    for i in range(46):
        a = i / 46 * math.tau; w.part = "bank"; w.plate(ring_(a, 505, -40), ring_(a, -1), Z, (62, 34, 96), W.BLUE if i % 3 == 0 else ROAD)
    for i in range(-9, 10):                                                # there's going to be a road
        for j in range(-9, 10):
            p = at(112 * i, 112 * j, -230); r = math.hypot(p @ X, p @ Y); w.part = "tarmac"
            if 560 < r and np.linalg.norm(p) < 1080:
                w.plate(p, Z, Y, (106, 14, 106), W.BLUE if abs(i) == 1 and j % 2 or abs(i) in (7,) else ROAD)


def digger(w, a, r):
    """they've all had to turn their engines off"""
    c = ring_(a, r, -60); f = ring_(a, -1); s = np.cross(Z, f)
    for i in range(-2, 3):
        for k in range(2):
            w.part = "blade"; w.plate(c + f * 100 + s * 62 * i + Z * (62 * k - 60) - f * 12 * abs(i), f, Z, (58, 34, 58), W.BLUE if k else DIGGER)
    for m in (-1, 1):
        w.part = "track"
        for k in range(-3, 3):
            for z in (-100, -10):
                w.plate(c + s * m * 112 + f * (44 * k - 20) + Z * z, s, f, (56, 56, 40), W.BLUE if (k + (z > -50)) % 3 == 0 else DIGGER)
    for i in (-1, 0, 1):
        for k in range(-3, 3):
            w.part = "digger"; w.plate(c + s * 48 * i + f * (44 * k - 20) + Z * (30 if k < 0 else 0), Z, f, (45, 60, 41), W.BLUE if k == 0 else DIGGER)
    for m in (-1, 1):
        w.part = "digger"; rd(w, [c - f * 70 + s * m * 40 + Z * (80 + 30 * k) for k in range(3)], 30, 32, 29, DIGGER)
    w.part = "digger"; w.plate(c - f * 70 + Z * 178, Z, f, (120, 30, 110), W.BLUE)


def men(w):
    for i, (a, C) in enumerate(((20, 0), (68, 1), (196, 2), (244, 3), (338, 1), (290, 0))):      # and the man with the hat's come over
        c = ring_(math.radians(a), 900, -40); f = ring_(math.radians(a), -1); s = np.cross(Z, f); lump(w, c, s, f, Z, (78, 48, 56), 34, 32, lambda j, d: W.BLUE if j % 5 == 0 else ROAD, "coat", 27)
        for g, r in enumerate((52, 26)):
            ro_(w, "hat", c + Z * (74 + 28 * g), Z, X, r, (10, 5)[g], 33, 30, DIGGER if g else W.BLUE)
    for i in range(40):                                                    # and they've put a little fence round
        a = i / 40 * math.tau; w.part = "fence"; p = ring_(a, 1010, 40); w.plate(p, ring_(a, 1), Z, (120, 27, 40), W.BLUE if i % 2 else DIGGER)


def build(w):
    newt(w)
    pond(w)
    for a in (118, 0 - 32, 268 - 0):
        digger(w, math.radians(a), 850) if a != 268 else None
    digger(w, math.radians(160), 850)
    men(w)
    big_(w, sum(HEAD) / 1, 1.3, "head", "eye")
    B.first(w, "eye", "toe", "leg", "crest", "head", "body", "hat", "coat", "blade", "track", "digger", "fence", "bank", "tarmac")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-260, -420, 1200).tolist(), "target": at(-120, -260, 0).tolist(), "fov": 84},
    "over": {"pos": at(520, 520, 1160).tolist(), "target": at(100, 80, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Krill", "Charge"), ("Beetle", "Space"))]
HIVES = []
