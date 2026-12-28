"""A dog flying an aeroplane, coming straight at you, with the core for the middle of the propeller.

It had its head out of the window anyway.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "dogpilot"
SEED = 1948
NAME = "He Always Had His Head Out of the Window Anyway"
DESCRIPTION = "There's a man with an aeroplane, it's a little one, and he's got a dog. And he's got in and he's got out again to move the block from in front of the wheel. And the dog's got in the front. And it's put its feet up on the thing. And it's gone. It's gone down the field, and he's run after it, and he's got as far as the hedge. And it's gone over the hedge. And it's gone over the church. And you can see its ears. And it's gone right round and it's come back over, quite low, and it's looked at him. And it's brought it down on the field, bump, bump, bump, and it's stopped by the shed. And it's got out. And it's sat by the back door of the car. Because that's where it sits."
SUBJECT = "dog flying a light aircraft alone, dog in goggles and scarf in a cockpit"
PARTS = {"nucleus": "Windcups", "membrane": "Halfofhimishome", "cytoplasm": ("Feather", "even"), "sky": "Heknowstheway"}
ORIGIN = {
    "maker": "a living dog with its head out of the window",
    "today": "a man who has got as far as the hedge",
    "needs": "a field with a hedge round it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PLANE, SCARF, DOG = W.TEAMS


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

def dog(w):
    c = at(0, 760, 80); f = W.unit(at(0.08, -0.28, 0.95)); s, u = hd(w, c, f, (140, 128, 130), 230, (31, 28, 31), lambda i, d: W.BLUE if abs(d[0]) < 0.18 and d[1] > 0 else DOG)
    snout_(w, c, s, u, f, 74, 4, 5, 116, 28, 32, lambda g, i: W.BLUE if g > 3 else DOG, k=11); lump(w, c + f * 256 - u * 24, s, u, f, (40, 30, 26), 16, 28, lambda i, d: SCARF, "nose", 29)
    for m in (-1, 1):                                                      # and you can see its ears
        ro_(w, "goggles", c + s * m * 64 + u * 40 + f * 122, W.unit(f + s * m * 0.35), u, 52, 13, 22, 28, PLANE); eye_(w, c + s * m * 64 + u * 40 + f * 128, W.unit(f + s * m * 0.35), u, 48, SCARF)
        E = [c + s * m * (136 + 34 * k) + u * (60 + 30 * math.sin(0.75 * k)) - f * (14 + 14 * k) for k in range(9)]; w.part = "ear"; rd(w, [p for p in E if np.linalg.norm(p) < 1085], 92, 60, 35, lambda k, *_: W.BLUE if k % 4 == 2 else DOG, normal=W.unit(f + u * 0.2), taper=lambda t: 0.8 + 0.4 * math.sin(math.pi * t))
        w.part = "paw"; rd(w, [at(210 * m, 640 - 14 * k, 70 + 30 * k) for k in range(5)], 78, 80, 29, lambda k, *_: W.BLUE if k == 4 else DOG)
    w.part = "tongue"; rd(w, [c + f * (230 - 6 * k) - u * (76 + 25 * k) - s * (10 + 20 * k) for k in range(5)], 48, 30, 30, SCARF)
    for q in range(2):                                                     # a scarf
        w.part = "scarf"; rd(w, [p for p in (at(-190 - 46 * k, 640 + 60 * q + 40 * math.sin(0.7 * k + q), -120 - 34 * k) for k in range(18)) if np.linalg.norm(p) < 1085], 88, 40, 55, lambda k, *_: W.BLUE if k % 3 == 0 else SCARF, normal=W.unit(Y + Z * 0.8))


def plane(w):
    for g, (r, z) in enumerate(((490, 190), (540, 90), (560, -30), (550, -160), (520, -290), (470, -420), (400, -560), (310, -700), (210, -840))):
        ro_(w, "cowl", at(0, 0 + 12 * g, z), Z, Y, r, int(r / 13), 122, 8, lambda i, g=g: W.BLUE if (g == 0 and i % 2) or i % 12 == 0 else PLANE)
    for k, a in enumerate((32, 152, 272)):                                 # there it goes
        v = ring_(math.radians(a), 1); w.part = "propeller"; rd(w, [v * (500 + 52 * j) + Z * 280 for j in range(11)], 128, 44, 50, lambda j, *_: SCARF if j > 8 else W.BLUE, normal=W.unit(Z + np.cross(Z, v) * 0.45), taper=lambda t: 0.6 + 0.8 * math.sin(math.pi * min(1, 0.25 + 0.7 * t)))
    for m in (-1, 1):
        for i in range(5):
            for j in range(5):
                p = at((620 + 98 * i) * m, -40 + 24 * i - 58 * (j - 2) * 0.8, 40 - 84 * (j - 2) - 20 * i); w.part = "wing"
                if np.linalg.norm(p) < 1085:
                    w.plate(p, W.unit(at(-0.2 * m, 0.72, 0.62)), X, (102, 12, 92), W.BLUE if i == 3 or j == 0 else PLANE)
        w.part = "strut"; rd(w, [at((330 + 24 * k) * m, -500 - 40 * k, 60) for k in range(7)], 44, 48, 45, PLANE)
        for g, r in enumerate((124, 62)):
            ro_(w, "wheel", at(520 * m, -800, 60), W.unit(X + Z * 0.7 * m), Y, r, (16, 9)[g], 48, 66, W.BLUE if g else SCARF)
    for i in range(11):                                                    # and the glass
        a = math.radians(20 + 140 * i / 10); w.part = "glass"; w.plate(at(330 * math.cos(a), 545 + 60 * math.sin(a), 290), Z, W.unit(at(math.cos(a), math.sin(a), 0)), (60, 26, 44), W.BLUE)
    w.part = "fin"; rd(w, [at(0, 380 + 60 * k, -880 + 10 * k) for k in range(5)], 110, 40, 58, lambda k, *_: W.BLUE if k % 2 else PLANE, normal=X)


def field(w):
    for i in range(-8, 9):
        for j in range(-8, 9):
            p = at(114 * i, -950, 114 * j); w.part = "field"
            if np.linalg.norm(p) < 1085:
                w.plate(p, Y, X, (108, 9, 108), W.BLUE if j % 3 == 0 else SCARF)
    for i in range(24):                                                    # he's got as far as the hedge
        a = math.radians(190 + 160 * i / 23); p = X * 800 * math.cos(a) + Z * 800 * math.sin(a) - Y * 690; lump(w, p, X, Y, Z, (60, 58, 60), 16, 40, lambda i, d: SCARF if i % 4 else W.BLUE, "hedge", 32)
    man_(w, at(-690, -820, 220), 330, W.unit(at(0.3, 0.9, 0.2)), SCARF, DOG, "man")


def build(w):
    dog(w)
    big_(w, at(0, 720, 60), 1.2, "head", "muzzle", "nose", "eye", "goggles", "ear", "tongue")
    plane(w)
    field(w)
    B.first(w, "nose", "tongue", "eye", "goggles", "muzzle", "ear", "head", "paw", "glass", "scarf", "propeller", "wheel", "strut", "fin", "wing", "cowl", "manface", "man", "hedge", "field")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(200, 900, 1240).tolist(), "target": at(0, 740, 60).tolist(), "fov": 64},
    "wing": {"pos": at(-860, 260, 1020).tolist(), "target": at(-300, 60, 0).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Kestrel", "Time"), ("Hare", "Charge"), ("Bee", "Space"))]
HIVES = []
