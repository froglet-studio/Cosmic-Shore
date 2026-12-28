"""Three flamingos stood in the ladies' with the core in the middle, and the wind going outside.

There's one at the mirror. She's been there since it started.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flamingotoilet"
SEED = 1855
NAME = "There Is a Queue, There Is Always a Queue"
DESCRIPTION = "There was a hurricane coming and there was a zoo in Florida. And they'd got everybody in. They'd got the monkeys in and they'd got the lizards in the office. And there's fifty flamingos. And there's nowhere with a door. And somebody's said, there's the toilets. So they've got them all in the ladies'. They've walked them in, two and two. And they've put some straw down. And it's come over, it's took the roof off the cafe. And in the ladies' they're all stood on one leg looking in the mirror. And they've thought there's a hundred. They've never seen so many of them, they were ever so pleased. And they've all started dancing, that's what they do. And it went over. And they've opened the door in the morning and there's fifty faces looked round. And there's an egg in the sink. And they'd not come out. They had to turn the lights off."
SUBJECT = "flamingos sheltering from a hurricane in the public toilets at Miami zoo, washbasins and mirrors"
PARTS = {"nucleus": "Eyesopenplease", "membrane": "Agoodlikeness", "cytoplasm": ("Petal", "even"), "sky": "Alongwaydown"}
ORIGIN = {
    "maker": "three living flamingos who think there are six",
    "today": "somebody who said, there's the toilets",
    "needs": "the ladies' at a zoo in Florida, in a hurricane",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TILES, BASINS, FLAMINGOS = W.TEAMS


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



def flamingo(w, b, k, m, f, tuck):
    """one of them: b the middle of it, k how big, m which way it's stood, f where it's looking, tuck the leg it isn't using"""
    B0 = [b + at(m * x, y, 0) * k for x, y in ((-230, -30), (-120, 40), (40, 40), (150, 40))]; tube_(w, W.resample(np.array(B0), 17), [(0, 40 * k), (0.4, 112 * k), (0.8, 96 * k), (1, 62 * k)], "body", 32, 12, lambda t, a, i, q: W.BLUE if t < 0.14 or (i % 5 == 2 and q % 3 == 0) else FLAMINGOS, Z)
    for g in range(4):
        w.part = "wing"; rd(w, [b + at(m * (90 - 46 * j) * k, (40 - 34 * g - 6 * j) * k, (118 - 6 * g) * k) for j in range(6 - g // 2)], 30 * k + 4, 30, 42 * k, lambda j, *_, g=g: W.BLUE if (j + g) % 3 == 0 else FLAMINGOS, normal=Z)
    N = curve([b + at(150 * m, 50, 20) * k, b + at(310 * m, 60, 40) * k, b + at(300 * m, 230, 60) * k, b + at(170 * m, 330, 70) * k, b + at(190 * m, 480, 90) * k, b + at(290 * m, 500, 110) * k], 470, 1090, 20); tube_(w, N, [(0, 62 * k), (0.3, 40 * k), (1, 36 * k)], "neck", 26, 17, lambda t, a, i, q: W.BLUE if i % 6 == 0 else FLAMINGOS, Z)
    c = N[-1] + W.unit(f) * 34 * k; s, u = hd(w, c, f, (76 * k, 70 * k, 84 * k), int(90 * k * k) + 8, (26, 24, 26), lambda i, d: FLAMINGOS)
    for e in (-1, 1):
        eye_(w, c + s * e * 62 * k + u * 16 * k + f * 28 * k, W.unit(s * e + f * 0.6), u, 36, TILES)
    for j in range(5):
        w.part = "bill"; o = c + f * (90 + 24 * j - 2.4 * j * j) * k - u * (10 + 4 * j + 5.5 * j * j) * k; w.plate(o, W.unit(f * 0.5 + u), W.unit(f - u * 0.5 * j), (64 * k - 6 * j, 52, 27 * k), BASINS if j > 2 else W.BLUE)
    for q, x in enumerate((-30, 40)):
        if q == tuck:                                                      # all stood on one leg
            w.part = "leg"; rd(w, [b + at(x, -120, 0) * k + at(-m * 26 * j, 26 * abs(1.6 - j) - 40, 30) * k for j in range(5)], 24, 40, 25, FLAMINGOS)
        else:
            y1 = -660; Q = [at(b[0] + x * k, y, b[2] + 20) for y in np.arange(b[1] - 130 * k, y1, -44)]; w.part = "leg"; rd(w, [p for p in Q if np.linalg.norm(p) > 470], 26, 40, 42, lambda j, *_, n=len(Q): W.BLUE if j == n // 2 else FLAMINGOS)
            for t in (-0.6, 0, 0.6):
                w.part = "foot"; rd(w, [at(b[0] + x * k, y1, b[2] + 20) + at(math.sin(t), 0, math.cos(t)) * 28 * j for j in range(1, 4)], 26, 34, 27, FLAMINGOS, normal=Y)


def flock(w):
    for x, y, z, k, m, tuck in ((-60, 560, 40, 1.05, 1, 9), (-800, -40, 200, 1.0, 1, 0), (790, -60, 200, 1.0, 1, 1)):
        if tuck == 9:
            first_(w, at(x, y, z))
        else:
            flamingo(w, at(x, y, z), k, m, W.unit(at(0.6 * m, -0.1, 0.8)), tuck)


def first_(w, b):
    """the one at the front, with a leg down each side of the core"""
    B0 = curve([b + at(-330, -30, 0), b + at(-160, 50, 0), b + at(60, 50, 0), b + at(220, 40, 20)], 500, 900, 17); tube_(w, B0, [(0, 46), (0.4, 122), (0.8, 106), (1, 74)], "body", 34, 10, lambda t, a, i, q: W.BLUE if t < 0.12 or (i % 5 == 2 and q % 3 == 0) else FLAMINGOS, Z)
    for g in range(4):
        w.part = "wing"; rd(w, [b + at(150 - 52 * j, 44 - 34 * g - 6 * j, 136 - 6 * g) for j in range(8 - g)], 32, 32, 48, lambda j, *_, g=g: W.BLUE if (j + g) % 3 == 0 else FLAMINGOS, normal=Z)
    N = curve([b + at(200, 40, 20), at(360, 610, 90), at(520, 650, 120), at(560, 760, 130), at(470, 850, 140), at(520, 930, 170)], 520, 1090, 20); tube_(w, N, [(0, 72), (0.3, 46), (1, 40)], "neck", 28, 17, lambda t, a, i, q: W.BLUE if i % 6 == 0 else FLAMINGOS, Z)
    f = W.unit(at(0.66, -0.34, 0.68)); c = at(580, 880, 210); s, u = hd(w, c, f, (92, 84, 98), 130, (29, 24, 29), lambda i, d: FLAMINGOS)
    for e in (-1, 1):
        eye_(w, c + s * e * 74 + u * 20 + f * 34, W.unit(s * e + f * 0.6), u, 42, TILES)
    for j in range(6):
        w.part = "bill"; o = c + f * (104 + 26 * j - 2.4 * j * j) - u * (10 + 5 * j + 5.5 * j * j); w.plate(o, W.unit(f * 0.5 + u), W.unit(f - u * 0.5 * j), (78 - 6 * j, 56, 30), BASINS if j > 2 else W.BLUE)
    for m in (-1, 1):
        L = curve([at(150 * m - 60, 480, 40), at(430 * m, 330, 60), at(500 * m, 40, 80), at(480 * m, -300, 90), at(480 * m, -660, 90)], 480, 830, 22); tube_(w, L, [(0, 48), (1, 27)], "leg", 25, 20, lambda t, a, i, q: W.BLUE if 0.44 < t < 0.52 else FLAMINGOS, Z)


def ladies(w):
    for j in range(8):                                                     # there's one at the mirror
        for i in range(19):
            p = at(-990 + 110 * i, -560 + 130 * j, -660); w.part = "wall"
            if 520 < np.linalg.norm(p) < 1108:
                w.plate(p, Z, Y, (104, 26, 124), W.BLUE if (i + j) % 2 else BASINS)
    for q in range(3):
        c = at((-880, 0, 880)[q], (-420, -560, -420)[q], (-120, 780, -120)[q])
        for g in range(4):
            r = 40 + 38 * g; n = int(math.tau * r / 44)
            for i in range(n):
                a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a) * 0.8; p = c + o * r + Y * (11 * g * g - 60); w.part = "basin"
                if np.linalg.norm(p) < 1115:
                    w.plate(p, W.unit(Y - o * 0.32 * g), W.unit(o + Y * 0.3 * g), (math.tau * r / n * 0.88, 64, 40), W.BLUE if g == 3 else BASINS)
        w.part = "tap"; rd(w, [p for p in (c + at(0, 40 + 30 * k, -110 + (24 * (k - 2) if k > 2 else 0)) for k in range(6)) if np.linalg.norm(p) < 1115], 34, 46, 30, W.BLUE); rd(w, [p for p in (c - Y * (110 + 40 * k) for k in range(4)) if np.linalg.norm(p) < 1115], 60, 56, 38, BASINS)
    for j in range(8):
        for i in range(17):
            p = at(-960 + 120 * i, -720, -560 + 180 * j); w.part = "floor"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (172, 9, 112), W.BLUE if (i + j) % 2 else TILES)


def build(w):
    flock(w)
    ladies(w)
    B.first(w, "eye", "bill", "head", "neck", "wing", "leg", "foot", "body", "tap", "basin", "wall", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 980, 1180).tolist(), "target": at(300, 640, 120).tolist(), "fov": 78},
    "queue": {"pos": at(-520, -60, 1240).tolist(), "target": at(-340, -160, 240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Krill", "Mass"), ("Crab", "Time"), ("Butterfly", "Charge"), ("Gecko", "Space"))]
HIVES = []
