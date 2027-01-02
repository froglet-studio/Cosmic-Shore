"""A great big nest made of sticks all the way round the core on top of a pylon, with green parrots looking out of all the doors.

It's flats, really.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "parrotflats"
SEED = 1809
NAME = "There Is Always Somebody Doing an Extension"
DESCRIPTION = "There's parrots living on a pylon in Brooklyn. They're off a crate that came open at the airport, that's what people say, they were going to a pet shop. And they've built it themselves. It's sticks. And it's not one nest, it's flats. They've each got their own front door, and a porch, and you go in and there's a hall, and there's a bedroom at the back. And they've just kept adding on. It weighs more than a car. And they do each other's repairs, and they pinch each other's sticks. And the electric's come round and took it down, and by the weekend it's up again. They like it because it's warm. And it goes down to minus ten there, and there's snow on it, and they're all sat out on their steps, bright green, shouting. It's never quiet. Somebody's always got a view about somebody's stick."
SUBJECT = "monk parakeets sharing a huge stick nest on a pylon in Brooklyn"
PARTS = {"nucleus": "Notthroughthedoor", "membrane": "Geese", "cytoplasm": ("Snowflake", "even"), "sky": "Itisntmine"}
ORIGIN = {
    "maker": "forty living parrots who came off a crate",
    "today": "a man from the electric",
    "needs": "a pylon in Brooklyn, in the snow",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PYLON, STICK, PARROT = W.TEAMS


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


DOORS = [math.radians(18 + 40 * q) for q in range(9)]


def nest(w):                                                               # it's sticks
    for q in range(330):
        a = q * W.GOLDEN; b = math.tau * ((q * 0.7549) % 1); near = min(abs((a - d + math.pi) % math.tau - math.pi) for d in DOORS); o = X * math.cos(a) + Y * math.sin(a); t = Y * math.cos(a) - X * math.sin(a)
        R = 205 + 26 * ((q * 0.5698) % 1); p = o * (770 + R * math.cos(b) * 0.95) + Z * (20 + R * math.sin(b))
        if near < 0.19 and math.sin(b) > 0.35:
            continue
        n = o * math.cos(b) + Z * math.sin(b); d = W.unit(t + (np.cross(n, t)) * (1.5 * ((q * 0.381) % 1) - 0.75)); w.part = "stick"; rd(w, [p + d * 42 * (k - 2) - n * 5 * (k - 2) ** 2 for k in range(5)], 26, 15, 42, lambda k, *_, q=q: W.BLUE if q % 7 == 0 else STICK)
    for a in DOORS:                                                        # they've each got their own front door
        c = X * math.cos(a) * 770 + Y * math.sin(a) * 770 + Z * 215
        for i in range(14):
            g = i / 14 * math.tau; o = X * math.cos(g) + Y * math.sin(g); w.part = "door"; w.plate(c + o * 122, W.unit(Z + o * 0.3), o, (47, 46, 34), W.BLUE if i % 2 else STICK)


def parrot(w, a, q):
    c = X * math.cos(a) * 760 + Y * math.sin(a) * 760 + Z * 300; g = 0.55 * math.sin(q * 2.4); f = W.unit(Z * 0.8 + X * g + Y * (-0.15 + 0.2 * math.sin(q * 1.3))); s, u = hd(w, c, f, (108, 112, 106), 170, (30, 26, 30), lambda i, d: W.BLUE if d[2] > 0.35 and d[1] > -0.1 and abs(d[0]) < 0.45 else PARROT)
    for m in (-1, 1):
        w.part = "eye"; w.plate(c + s * m * 82 + u * 30 + f * 74, W.unit(s * m + f * 0.8), u, (42, 36, 42), PYLON)
    for k in range(4):
        w.part = "bill"; w.plate(c + f * (116 + 16 * k - 5 * k * k) - u * (4 + 25 * k), W.unit(f - u * 0.35 * k), u, (64 - 12 * k, 36, 27), W.BLUE)
    b = X * math.cos(a) * 760 + Y * math.sin(a) * 760 + Z * 130; tube_(w, W.resample(np.array([b, b * 0.5 + c * 0.5 - u * 20, c - f * 30 - u * 30]), 21), [(0, 88), (1, 104)], "breast", 34, 26, lambda t, f1, i, q1: PARROT, Y)


def flock(w):
    for q, a in enumerate(DOORS):
        parrot(w, a, q)
    for q, (x, y, z, dx) in enumerate(((560, 40, 560, -0.7), (-540, 190, 600, 0.6), (120, -560, 660, 0.9), (-900, -470, 330, 0.7))):   # somebody's always got a stick
        d = W.unit(X * dx + Y * 0.35 + Z * 0.2); b = at(x, y, z)
        for k in range(8):
            r = (20, 38, 48, 50, 46, 40, 44, 26)[k]
            for i in range(7):
                g1 = W.unit(np.cross(d, Z)); g2 = np.cross(g1, d); t = i / 7 * math.tau; o = g1 * math.cos(t) + g2 * math.sin(t); w.part = "flier"; w.plate(b + d * 27 * (k - 4) + o * r, o, d, (math.tau * r / 7 * 0.86, 36, 25), W.BLUE if k == 6 and i % 2 else PARROT)
        for m in (-1, 1):
            for h in range(4):
                v = W.unit(np.cross(d, Z) * m + Z * 0.25 - d * 0.16 * h); w.part = "wing"; rd(w, [b - d * 26 * h + v * (58 + 28 * k) for k in range(6 - h)], 26, 22, 27, lambda k, *_, h=h: W.BLUE if k == 5 - h else PARROT, normal=Z)
        for h in range(3):
            w.part = "wing"; rd(w, [b - d * (124 + 27 * k) + np.cross(d, Z) * (h - 1) * (12 + 4 * k) for k in range(5)], 15, 22, 26, PARROT, normal=Z)
        w.part = "carried"; rd(w, [b + d * 112 + np.cross(d, Z) * 30 * (k - 3) for k in range(7)], 17, 20, 29, STICK)


def pylon(w):
    A = {}
    for i, (x, z) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
        L = [at(x * (430 - 0.0 * k), -560 - 40 * k, z * 300 - 120) for k in range(12)]; T = [at(x * (330 + 26 * k), -470 - 44 * k, -140 + z * (170 + 14 * k)) for k in range(14)]; w.part = "leg"; rd(w, T, 40, 40, 43, lambda k, *_: W.BLUE if k % 5 == 4 else PYLON); A[i] = T
    for i in range(4):
        for k in (2, 6, 10):
            p, q = A[i][k], A[(i + 1) % 4][min(13, k + 3)]; n = max(4, int(np.linalg.norm(q - p) / 44)); w.part = "brace"; rd(w, [p + (q - p) * h / (n - 1) for h in range(n)], 26, 30, 40, PYLON)
    for y, x1 in ((-330, 1040), (330, 1000)):                              # the electric
        for m in (-1, 1):
            w.part = "arm"; rd(w, [at(m * (560 + 46 * k), y - 6 * k, -330) for k in range(int((x1 - 560) / 46))], 42, 46, 45, lambda k, *_: W.BLUE if k % 4 == 3 else PYLON)
            for k in range(4):
                w.part = "disc"; w.plate(at(m * 930, y - 90 - 30 * k, -330), Y, X, (76, 18, 76), W.BLUE)
    for y in (-460, 200):
        for m in (-1, 1):
            w.part = "wire"; rd(w, [at(m * 930, y - 0.00018 * (z - 200) ** 2, z) for z in range(-560, 560, 44)], 20, 24, 43, PYLON)


def build(w):
    flock(w)
    nest(w)
    pylon(w)
    B.first(w, "eye", "bill", "head", "breast", "flier", "wing", "carried", "door", "leg", "arm", "disc", "wire", "brace", "stick")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "front": {"pos": at(160, 700, 1220).tolist(), "target": at(120, 560, 240).tolist(), "fov": 80},
    "row": {"pos": at(-700, -140, 1140).tolist(), "target": at(-560, -60, 240).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Mouse", "Space"))]
HIVES = []
