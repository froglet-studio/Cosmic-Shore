"""An owl sat on the front of a fire engine with its feet on the bumper, and the core for the bell.

It's been to four. It doesn't get off.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlengine"
SEED = 1896
NAME = "It Has Been Put on the Rota"
DESCRIPTION = "There's a fire station and it's next to a wood. And they've had a shout, it's three in the morning, and they've got their trousers on and they've gone down the pole. And they've come out with the light going round. And they've got to the fire, it's a shed, and there's an owl on the front. It's stood on the bumper. It's got its eyes shut. It must have had seventy mile an hour in its face, its feathers were all flat back. And they've put the shed out. And it's watched. And they've gone home and it's come with them. And the next night the bell's gone, and they've run out, and it's there already. It's on. And it won't get off for the ladder. And there's a mouse, sometimes, at a fire. They all come out. That's what it's worked out. And they've got it a little coat peg."
SUBJECT = "owl riding on the front of a fire engine to a fire, firemen and mice"
PARTS = {"nucleus": "Inthirtyminutes", "membrane": "Shewentupherself", "cytoplasm": ("Spark", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "a living owl who has worked out about the mice",
    "today": "six men who came down a pole",
    "needs": "a fire station next to a wood, at three in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINDOW, ENGINE, OWL = W.TEAMS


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

def owl(w):
    P = curve([at(0, 470, -420), at(0, 580, -240), at(0, 640, -60), at(0, 700, 60)], 540, 1000, 18); tube_(w, P, [(0, 150), (0.4, 230), (1, 200)], "body", 42, 13, lambda t, a, i, q: W.BLUE if (2 * i + 3 * q) % 7 == 0 else OWL, Z)
    c = at(0, 760, 160); f = W.unit(at(0.10, -0.40, 0.91)); s, u = hd(w, c, f, (222, 190, 160), 380, (34, 27, 34), lambda i, d: OWL)
    for m in (-1, 1):                                                      # all eyes
        o = c + s * m * 96 + u * 22 + f * 150
        for r, n, k, C in ((92, 20, 32, OWL), (58, 13, 32, W.BLUE), (22, 5, 40, WINDOW)):
            for i in range(n):
                a = i / n * math.tau; v = s * math.cos(a) + u * math.sin(a); w.part = "eye"; w.plate(o + v * r + f * (2 + (92 - r) * 0.30), W.unit(f + s * m * 0.2), v, (math.tau * r / n * 0.88, 38, k), C)
        w.part = "tuft"; rd(w, [c + s * m * (120 + 30 * k) + u * (160 + 32 * k) + f * 20 for k in range(5)], 62, 40, 42, lambda k, *_: W.BLUE if k == 1 else OWL, normal=f, taper=lambda t: 1.2 - 0.8 * t)
        for g in range(8):                                                 # its feathers were all flat back
            v = W.unit(at(0.72 * m, 0.34 - 0.16 * g, -0.55)); b = at((190 + 14 * g) * m, 700 - 34 * g, 60 - 16 * g); w.part = "wing"; rd(w, [p for p in (b + v * 58 * k for k in range(1, 10)) if 500 < np.linalg.norm(p) < 1080], 56, 34, 55, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 2 else OWL, normal=W.unit(Z + X * m * 0.6))
        for j in range(4):
            w.part = "claw"; rd(w, [at((120 + 38 * (j - 1.5)) * m, 520 - 20 * k - 4 * k * k, 170 + 44 * k) for k in range(4)], 30, 40, 40, lambda k, *_: WINDOW if k > 1 else W.BLUE)
    for k in range(4):
        w.part = "bill"; w.plate(c + f * (196 + 5 * k) - u * (8 + 32 * k), W.unit(f + u * 0.2), u, (44 - 8 * k, 44, 30), WINDOW)


def engine(w):
    for R, wd, C in ((460, 74, ENGINE), (540, 60, W.BLUE)):                # and the core for the bell
        hoop_(w, Z * 60, X, Y, R, "bell", wd, 30, lambda i, C=C: C, 440)
    for i in range(-9, 10):
        for j in range(9):
            p = at(102 * i, -560 + 102 * j, -300 - 10 * abs(i)); r = math.hypot(p @ X, p @ Y); w.part = "front"
            if r > 560 and np.linalg.norm(p) < 1085 and (p @ Y) < 330:
                w.plate(p, Z, Y, (96, 18, 96), W.BLUE if j in (2, 6) else ENGINE)
    for m in (-1, 1):
        for i in range(4):                                                 # two men looking out
            for j in range(3):
                p = at((330 + 104 * i) * m, 440 + 100 * j, -330); w.part = "screen"
                if np.linalg.norm(p) < 1085:
                    w.plate(p, Z, Y, (98, 28, 94), WINDOW if j == 1 and 0 < i < 3 else W.BLUE if i == 3 else WINDOW)
        c = at(740 * m, -330, 120)
        for r, n in ((120, 22), (74, 14), (28, 5)):
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "lamp"; w.plate(c + o * r + Z * (120 - r) * 0.4, W.unit(Z + o * 0.3), o, (math.tau * r / n * 0.88, 36, 42), W.BLUE if r < 100 else WINDOW)
        for q in range(2):                                                 # with the light going round
            hoop_(w, at(620 * m, 760 + 52 * q, -190), X, Z, 70 - 14 * q, "beacon", 48, 34, lambda i, q=q: W.BLUE if i % 3 == 0 else WINDOW, 520, 1100)
        w.part = "ladder"; rd(w, [p for p in (at(110 * m, 930 - 10 * k, -330 - 56 * k) for k in range(8)) if np.linalg.norm(p) < 1085], 44, 40, 54, WINDOW)
    for y, z in ((-600, 420), (-690, 440)):                                 # its feet on the bumper
        w.part = "bumper"; rd(w, [p for p in (at(60 * k, y, z - 0.0003 * (60 * k) ** 2) for k in range(-15, 16)) if np.linalg.norm(p) < 1085], 84, 44, 57, lambda k, *_: W.BLUE if k % 6 == 0 else WINDOW, normal=Z)
    for i in range(-5, 6):
        w.part = "grille"; rd(w, [p for p in (at(84 * i, -500 - 40 * k, 330) for k in range(6)) if 560 < np.linalg.norm(p) < 1085], 34, 34, 38, ENGINE if i % 2 else W.BLUE)


def road(w):
    floor_(w, -810, ENGINE, "road", th=16)
    for q in range(5):                                                     # they all come out
        a = math.radians(38 + 26 * q); c = X * 700 * math.cos(a) + Z * 740 * math.sin(a) - Y * 740; v = W.unit(at(math.cos(a * 3), 0, math.sin(a * 3))); lump(w, c, v, Y, np.cross(v, Y), (62, 38, 40), 18, 32, lambda i, d: W.BLUE if d[0] > 0.7 else OWL, "mouse", 32); w.part = "mousetail"; rd(w, [c - v * (74 + 26 * k) for k in range(4)], 16, 30, 24, W.BLUE)


def build(w):
    owl(w)
    engine(w)
    road(w)
    B.first(w, "eye", "bill", "tuft", "claw", "head", "body", "wing", "mouse", "mousetail", "beacon", "lamp", "bell", "ladder", "bumper", "grille", "screen", "front", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(180, 820, 1340).tolist(), "target": at(0, 640, 160).tolist(), "fov": 74},
    "lamp": {"pos": at(-820, -60, 1160).tolist(), "target": at(-520, -240, 120).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Honesty", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Fox", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
