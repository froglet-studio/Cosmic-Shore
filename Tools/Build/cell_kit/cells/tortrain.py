"""An express with the core for its round front, stopped, and a tortoise crossing the line underneath it.

It's about half way.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortrain"
SEED = 1754
NAME = "We Apologise for the Delay, It Is Doing Its Best"
DESCRIPTION = "There's an express, it's gone through six stations with its nose in the air, and it's stopped. It's in a field. And they're all looking up from their papers. And there's a tortoise on the line. It's got over the one rail, it's took it twenty minutes, it had to have a think about it, and there's another one now, just the same. And the driver's got down. He's got his hat in his hand. And you can't push it, it pulls its legs in, and then you've not got a tortoise, you've got a stone. So he's gone round the front where it can see him, and he's walking backwards with a bit of lettuce. And there's a man put his head out at coach C, and he says, how long. And the driver's had a look at it. And he's said, well, he says, how long have you got. And it's looked up."
SUBJECT = "a tortoise on a railway line holding up an express steam train"
PARTS = {"nucleus": "Turbine", "membrane": "Firstclasspost", "cytoplasm": ("Ash", "even"), "sky": "Horizon"}
ORIGIN = {
    "maker": "a living tortoise with a train to stop",
    "today": "a driver with a bit of lettuce",
    "needs": "a main line across a field, some time after lunch",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
LINE, EXPRESS, TORTOISE = W.TEAMS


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

def engine(w):                                                             # its nose in the air
    for j in range(8):
        z = 150 - 105 * j; R = 545 if j else 560; n = 36
        for i in range(n):
            a = (i + 0.5) / n * math.tau; o = at(math.cos(a), math.sin(a)); w.part = "boiler"; w.plate(o * R + Z * z, o, Z, (math.tau * R / n * 0.9, 13, 92), W.BLUE if j in (2, 6) else EXPRESS) if np.linalg.norm(o * R + Z * z) < 1108 else None
    for r, z, n, C in ((600, 190, 44, W.BLUE), (520, 215, 36, EXPRESS)):
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), math.sin(a)); w.part = "rim"; w.plate(o * r + Z * z, Z, o, (math.tau * r / n * 0.9, 18, 58), C)
    for j in range(7):                                                     # the chimney, still going
        R = 120 + (34 if j == 6 else 0) - 4 * j; n = 18
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(0, 610 + 46 * j, 30) + o * R; w.part = "chimney"; w.plate(p, o, Y, (math.tau * R / n * 0.9, 26, 42), W.BLUE if j == 5 else EXPRESS)
    for q in range(7):
        w.part = "smoke"; r = 60 + 12 * q; ball(w, at(-70 - 105 * q, 985 - 9 * q * q, -20 - 60 * q), (X, Y, Z), (r, r * 0.72, r), 26 + 3 * q, (r * 0.5, 20, r * 0.5), lambda i, d: W.BLUE if i % 3 else LINE)
    for m in (-1, 1):
        for r, n, C in ((104, 16, EXPRESS), (58, 9, W.BLUE), (20, 3, EXPRESS)):
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), math.sin(a)); w.part = "buffer"; w.plate(at(560 * m, -440, 330) + o * r, Z, o, (math.tau * r / n * 0.88, 30, 38), C)
        w.part = "stem"; rd(w, [at(560 * m, -440, 300 - 30 * k) for k in range(7)], 62, 62, 28, W.BLUE)
        disc_(w, at(330 * m, 610, 220), Z, 74, TORTOISE, "lamp", 13, 26)
        for q in range(3):                                                 # and its wheels
            for i in range(20):
                a = i / 20 * math.tau; p = at(640 * m, -560 + 150 * math.sin(a), 40 - 320 * q + 150 * math.cos(a)); w.part = "wheel"; w.plate(p, X, W.unit(Y * math.sin(a) + Z * math.cos(a)), (42, 40, 40), EXPRESS) if np.linalg.norm(p) < 1105 else None
    w.part = "beam"; rd(w, [at(-660 + 60 * k, -440, 250) for k in range(23)], 120, 40, 56, lambda k, *_: W.BLUE if k % 6 == 5 else EXPRESS, normal=Z)


def tortoise(w):                                                           # it had to have a think about it
    c = at(-30, -770, 480)
    for j, (e, n) in enumerate(((8, 24), (26, 20), (44, 15), (62, 9), (80, 4))):
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; E = math.radians(e); o = W.unit(X * math.cos(a) * math.cos(E) + Z * math.sin(a) * math.cos(E) + Y * math.sin(E)); p = c + X * (o @ X) * 250 + Y * (o @ Y) * 205 + Z * (o @ Z) * 190; w.part = "shell"; w.plate(p, o, W.unit(Y - o * (Y @ o)), (math.tau * 215 * math.cos(E) / n * 0.84, 52, 62), W.BLUE if (i + j) % 4 == 0 else TORTOISE) if np.linalg.norm(p) < 1120 else None
    N = curve([c + X * 230 + Y * 40, c + X * 330 + Y * 100 + Z * 10, c + X * 390 + Y * 190 + Z * 20], 560, 1120, 18); tube_(w, N, [(0, 58), (1, 50)], "neck", 27, 36, lambda t, f, i, q: TORTOISE if i % 3 else W.BLUE, Z)
    h = c + X * 425 + Y * 225 + Z * 25; f = W.unit(at(0.85, 0.35, 0.4)); s, u = hd(w, h, f, (64, 62, 86), 62, (28, 34, 28), lambda i, d: TORTOISE)
    for m in (-1, 1):
        eye_(w, h + s * m * 62 + u * 22 + f * 34, W.unit(s * m + f * 0.4), u, 32, EXPRESS)
    for x in (-170, 170):
        for m in (-1, 1):
            w.part = "foot"; rd(w, [c + X * (x + (12 if x > 0 else -12) * k) + Z * m * 130 - Y * (10 + 21 * k) for k in range(5)], 96, 96, 21, lambda k, *_: W.BLUE if k == 4 else TORTOISE)


def line(w):
    for m in (-1, 1):
        w.part = "rail"; rd(w, [at(430 * m, -730 - 0.0 * k, 560 - 46 * k) for k in range(26)], 46, 62, 44, lambda k, *_: W.BLUE if k % 7 == 6 else LINE)
    for q in range(9):
        w.part = "sleeper"; rd(w, [at(-680 + 62 * k, -800, 300 - 105 * q) for k in range(23)], 62, 18, 58, lambda k, *_: LINE)
    man_(w, at(740, -700, 330), 330, W.unit(at(-0.7, -0.1, 0.7)), LINE, TORTOISE, "driver")
    w.part = "arm"; rd(w, [at(660 - 24 * k, -480 - 12 * k, 390 + 12 * k) for k in range(8)], 44, 44, 25, LINE)
    for k in range(5):
        w.part = "lettuce"; p = at(478 - 6 * k, -575 + 30 * (k % 3), 480 + 6 * k); w.plate(p, W.unit(Z + X * 0.3 * (k - 2)), Y, (48, 20, 58), W.BLUE if k == 2 else LINE)
    for q in range(6):                                                     # how long
        m = -1 if q % 2 else 1; p = at((760 + 22 * (q // 2)) * m, 230 - 40 * (q // 2), -60 - 190 * (q // 2)); w.part = "passenger"; ball(w, p, (X, Y, Z), (62, 74, 62), 34, (30, 22, 30), lambda i, d: LINE if d[1] > 0.3 else TORTOISE) if np.linalg.norm(p) < 1040 else None
    slab(w, "coach", at(-800, 60, -300), Z * 760, Y * 560, 9, 8, ANY, lambda i, j: W.BLUE if j in (4, 5) and i % 3 else LINE, 26)
    slab(w, "coach", at(800, 60, -300), Z * 760, Y * 560, 9, 8, ANY, lambda i, j: W.BLUE if j in (4, 5) and i % 3 else LINE, 26)


def build(w):
    tortoise(w)
    engine(w)
    line(w)
    B.first(w, "eye", "head", "neck", "foot", "shell", "lettuce", "arm", "driverface", "driver", "lamp", "rim", "buffer", "stem", "chimney", "beam", "passenger", "rail", "wheel", "boiler", "smoke", "sleeper", "coach")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "tortoise": {"pos": at(180, -560, 1240).tolist(), "target": at(80, -720, 460).tolist(), "fov": 74},
    "engine": {"pos": at(520, 330, 1160).tolist(), "target": at(100, 160, 60).tolist(), "fov": 104},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
