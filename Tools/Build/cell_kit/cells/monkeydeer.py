"""A monkey riding a deer over the core, holding on with both hands and looking where they're going.

The deer's not been told.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "monkeydeer"
SEED = 1753
NAME = "They Are Not Going Anywhere, It Is Just Nice Up There"
DESCRIPTION = "There's an island, in Japan, and it rains, they say it rains thirty-five days a month. And there's monkeys and there's deer, and they get on. The monkeys are up the tree and they drop a lot, they're very messy, and the deer stand underneath with their mouths open. So that's nice. And there's a monkey one morning looks at a deer. And he's thought, that's going my way. So he's got on. He's got a leg each side and he's got hold of its fur, and he's combing it a bit, to be civil. And the deer's had a look round. And it's carried on eating. And off they've gone down the road, the pair of them, in the wet. There's a bus had to wait. And he's looked at them all on the bus, sat in rows, going the same way. And he's got the better seat."
SUBJECT = "a Yakushima macaque riding on the back of a sika deer"
PARTS = {"nucleus": "Whoturnsthemoff", "membrane": "Nobodysaidanything", "cytoplasm": ("Leaf", "even"), "sky": "Veil"}
ORIGIN = {
    "maker": "a living monkey on a living deer",
    "today": "a bus that had to wait",
    "needs": "an island in the south of Japan, in the wet",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FOREST, MONKEY, DEER = W.TEAMS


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

def deer(w):
    P = curve([at(-520, 470, 60), at(-300, 560, 80), at(60, 590, 90), at(380, 540, 90)], 560, 700, 20)
    tube_(w, P, [(0, 100), (0.2, 145), (0.7, 138), (1, 120)], "body", 38, 25, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 13 == 0 else DEER, Z)
    N = curve([at(400, 540, 90), at(590, 560, 110), at(700, 510, 150)], 560, 1050, 18); tube_(w, N, [(0, 116), (0.5, 84), (1, 74)], "neck", 34, 25, lambda t, f, i, q: DEER, Z)
    c = at(765, 490, 200); f = W.unit(at(0.72, -0.42, 0.55)); s, u = hd(w, c, f, (82, 84, 104), 92, (33, 24, 33), lambda i, d: DEER)
    w.part = "muzzle"; rd(w, [c + f * (90 + 24 * k) - u * 14 for k in range(6)], 84, 78, 23, lambda k, *_: W.BLUE if k == 5 else DEER, taper=lambda t: 1.2 - 0.4 * t)
    for m in (-1, 1):
        e = c + s * m * 78 + u * 24 + f * 40; eye_(w, e + s * m * 10, W.unit(s * m + f * 0.3), u, 40, FOREST)
        w.part = "ear"; rd(w, [c + s * m * (70 + 24 * k) + u * (70 + 10 * k) - f * 20 for k in range(6)], 58, 20, 25, lambda k, *_: DEER, normal=f, taper=lambda t: 0.5 + 0.9 * math.sin(math.pi * (0.2 + 0.75 * t)))
        w.part = "antler"; Q = [c + s * m * (34 + 12 * k) + u * (92 + 19 * k) - f * 7 * k for k in range(9)]; rd(w, Q, 26, 26, 25, W.BLUE); rd(w, [Q[3] + f * 22 * k + u * 12 * k for k in range(1, 4)], 24, 24, 25, W.BLUE)
    for q, (x, y, z, sw) in enumerate(((410, 440, 180, 60), (330, 440, -70, 150), (-440, 420, 170, -110), (-520, 420, -60, 30))):
        far = q % 2; K = curve([at(x, y, z), at(x + (70 if x > 0 else -150) + sw * 0.3, 60, z), at(x + (120 if x > 0 else -60) + sw, -340, z), at(x + (110 if x > 0 else -90) + sw, -800, z)], 545, 1090, 20)
        tube_(w, K, [(0, 92 if x < 0 else 74), (0.3, 58), (0.5, 38), (1, 34)], "leg", 30, 24, lambda t, f1, i, q1: FOREST if t > 0.95 else W.BLUE if i % 9 == 8 else DEER, Z)
    w.part = "rump"; ball(w, at(-590, 500, 60), (X, Y, Z), (60, 90, 90), 30, (38, 24, 38), lambda i, d: W.BLUE)


def monkey(w):                                                             # he's got the better seat
    P = curve([at(-80, 700, 100), at(-90, 790, 110), at(-60, 870, 120)], 600, 1000, 18); tube_(w, P, [(0, 118), (0.5, 112), (1, 84)], "back", 34, 24, lambda t, f, i, q: W.BLUE if (i + 2 * q) % 11 == 0 else MONKEY, Z)
    c = at(10, 955, 170); f = W.unit(at(0.55, -0.12, 0.82)); s, u = hd(w, c, f, (104, 98, 96), 120, (32, 24, 32), lambda i, d: MONKEY)
    for r, n in ((62, 13), (26, 6)):
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a) * 1.05; w.part = "mface"; w.plate(c + f * (118 - r * 0.2) + o * r, W.unit(f + W.unit(o) * 0.2), W.unit(o), (math.tau * r / n * 0.88, 24, 34), DEER)
    for m in (-1, 1):
        w.part = "meye"; w.plate(c + f * 140 + s * m * 34 + u * 20, f, u, (24, 22, 24), FOREST)
        A = curve([at(20, 850, 110 + 90 * m), at(160, 780, 110 + 130 * m), at(270, 700, 110 + 110 * m)], 600, 1000, 18); tube_(w, A, [(0, 46), (1, 34)], "marm", 26, 22, lambda t, f1, i, q: W.BLUE if t > 0.88 else MONKEY, Z)
        L = curve([at(-60, 740, 110 + 110 * m), at(110, 690, 110 + 190 * m), at(70, 520, 110 + 190 * m)], 560, 1000, 18); tube_(w, L, [(0, 60), (0.5, 50), (1, 36)], "mleg", 28, 22, lambda t, f1, i, q: W.BLUE if t > 0.88 else MONKEY, Z)


def road(w):
    slab(w, "road", at(0, -880, 90), X * 1300, Z * 620, 17, 8, ANY, lambda i, j: MONKEY if j in (0, 7) else W.BLUE if j == 4 and i % 3 else FOREST, 22)
    for q in range(12):                                                    # old trees, with moss on
        a = math.radians((-28 + 11 * (q % 6)) if q < 6 else (208 - 11 * (q - 6))); x, y = 930 * math.cos(a), 930 * math.sin(a); z = -330 - 40 * (q % 3); w.part = "tree"
        rd(w, [at(x * (1 - 0.018 * k), -780 + 62 * k, z) for k in range(24)], 84, 70, 58, lambda k, *_: MONKEY if k % 5 == 4 else W.BLUE if k % 7 == 6 else FOREST, taper=lambda t: 1.4 - 0.8 * t)
    for q in range(26):                                                    # thirty-five days a month
        a = q * W.GOLDEN; x = 1000 * math.cos(a) * math.sqrt((q + 0.5) / 26); y0 = 900 * math.sin(a) * 0.9; w.part = "rain"; rd(w, [at(x - 9 * k, y0 - 32 * k, -420) for k in range(4)], 13, 13, 30, W.BLUE)


def build(w):
    monkey(w)
    deer(w)
    road(w)
    B.first(w, "meye", "mface", "head", "marm", "mleg", "back", "eye", "muzzle", "ear", "antler", "neck", "rump", "leg", "body", "road", "tree", "rain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "ride": {"pos": at(260, 900, 1150).tolist(), "target": at(80, 800, 120).tolist(), "fov": 76},
    "head": {"pos": at(900, 560, 1120).tolist(), "target": at(700, 660, 120).tolist(), "fov": 76},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Orchid", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "AirPlant", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Stag", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Swallow", "Space"))]
HIVES = []
