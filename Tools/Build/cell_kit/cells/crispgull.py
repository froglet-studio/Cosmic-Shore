"""A seagull walking out of a shop over the core with a bag of crisps, and the door's held itself open for him.

He'll only have the one sort.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crispgull"
SEED = 1803
NAME = "He Always Has the Same Ones"
DESCRIPTION = "There was a seagull in Aberdeen and he used to go in the shop. He'd stand outside the newsagent's, and he'd wait while the feller was serving somebody. And he'd walk in. He didn't fly, he walked in, like you would. And he'd get a bag of crisps off the bottom shelf, it was always the cheese ones. And he'd walk out. And if you got in his road he'd have a bit of a run. And he'd open them on the pavement, and all his mates came down. They'd got a name for him, they called him Sam. And people thought it was that good they started paying for them. They'd go in and say, I'll get Sam's. So he'd not really been stealing for ages. He'd an account. And the feller moved the cheese ones up a shelf once, just to see. And he stood there. He just looked at him."
SUBJECT = "Sam, a herring gull in Aberdeen that walks into a shop and steals a bag of crisps"
PARTS = {"nucleus": "Everythingisfreshtoday", "membrane": "Doorstomanual", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
ORIGIN = {
    "maker": "a living seagull who walks in like you would",
    "today": "a feller behind a counter",
    "needs": "a newsagent's in Aberdeen",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SHOP, CRISPS, GULL = W.TEAMS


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


def gull(w):
    P = curve([at(-900, 470, 40), at(-620, 560, 60), at(-240, 640, 80), at(140, 660, 100), at(420, 660, 140)], 600, 1080, 20); tube_(w, P, [(0, 30), (0.2, 96), (0.6, 186), (0.85, 170), (1, 118)], "body", 40, 20, lambda t, f, i, q: GULL, Z)
    for g in range(5):                                                     # his wings are folded, he walked
        w.part = "wing"; rd(w, [at(260 - 62 * k, 740 - 46 * g - 9 * k + 4 * g, 262 - 12 * abs(g - 2) - 9 * k) for k in range(14 + g % 2)], 44, 30, 60, lambda k, *_, g=g: W.BLUE if (k + g) % 3 == 0 or k > 11 else GULL, normal=Z)
    N = curve([at(420, 650, 170), at(530, 680, 230), at(565, 690, 280)], 640, 1040, 20); tube_(w, N, [(0, 126), (1, 106)], "neck", 34, 22, lambda t, f, i, q: GULL, Z)
    c = at(590, 690, 320); f = W.unit(at(0.62, -0.24, 0.75)); s, u = hd(w, c, f, (116, 112, 124), 190, (30, 26, 30), lambda i, d: GULL)
    for m in (-1, 1):
        eye_(w, c + s * m * 84 + u * 34 + f * 54, W.unit(s * m + f * 0.7), u, 50, SHOP)
    for g in range(8):
        R = 52 - 4 * g; w.part = "bill"; n = max(5, int(math.tau * R / 28))
        for i in range(n):
            a = i / n * math.tau; o = s * math.cos(a) * 0.75 + u * math.sin(a); w.plate(c + f * (120 + 25 * g) - u * (10 + 0.9 * g * g) + o * R, W.unit(o), f, (math.tau * R / n * 0.86, 28, 24), W.BLUE if g < 6 else SHOP)
    for x, K in ((1, (at(110, 520, 130), at(330, 300, 300), at(560, 40, 330), at(520, -330, 330), at(610, -640, 330))), (-1, (at(-120, 520, 60), at(-440, 380, 160), at(-640, 60, 170), at(-560, -300, 170), at(-540, -640, 180)))):
        L = curve(list(K), 540, 960, 20); tube_(w, L, [(0, 84), (0.3, 46), (1, 36)], "leg", 28, 26, lambda t, f1, i, q: W.BLUE if i % 6 == 0 else GULL, Z)
        for t in (-0.55, 0, 0.55):
            d = W.unit(X * math.cos(t) * 0.9 + Z * math.sin(t) + X * 0.2); w.part = "foot"; rd(w, [L[-1] - Y * 30 + d * (28 * k) for k in range(8)], 40, 34, 27, lambda k, *_: W.BLUE if k == 7 else GULL)


def crisps(w):                                                             # it was always the cheese ones
    b = at(800, 370, 490); a = W.unit(at(0.95, -0.25, -0.2)); d = W.unit(at(-0.25, -0.95, 0.1)); n = W.unit(np.cross(a, d)); n = n if n @ Z > 0 else -n
    for j in range(8):
        for i in range(6):
            for z in (-1, 1):
                q = b + a * 42 * (i - 2.5) + d * 44 * (j - 1.5) + n * z * (10 + 34 * math.sin(math.pi * (j + 0.5) / 8)); w.part = "bag"
                if np.linalg.norm(q) < 1130:
                    w.plate(q, n, d, (39, 50, 41), W.BLUE if j in (0, 7) or (j in (3, 4) and i in (2, 3)) else CRISPS)
    for q in range(16):
        w.part = "crisp"; p = at(760 - 66 * (q % 8) + 20 * math.sin(q * 2.3), -640 + 34 * (q % 3), 520 - 50 * (q // 8)); w.plate(p, W.unit(Y + X * 0.6 * math.sin(q) + Z * 0.5), W.unit(at(math.cos(q), 0, math.sin(q))), (52, 34, 46), CRISPS)
    for j in range(5):                                                     # off the bottom shelf
        for i in range(9):
            if abs(-560 + 140 * i) > 0 or j > 0:
                for h in range(2):
                    w.part = "stock"; w.plate(at(-560 + 140 * i, -470 + 225 * j + 62 * h, -590), Z, Y, (92, 30, 56), W.BLUE if h else CRISPS if (i + j) % 3 else SHOP)


def shop(w):
    for j in range(6):
        w.part = "shelf"; rd(w, [at(-660 + 66 * k, -520 + 225 * j, -600) for k in range(21)], 28, 60, 62, SHOP)
    for m in (-1, 1):                                                      # it held itself open
        slab(w, "door", at(890 * m, 20, -150), Z * 420 + X * 60 * m, Y * 1000, 4, 12, ANY, lambda i, j: SHOP if i in (0, 3) or j in (0, 11) else W.BLUE, 20)
    slab(w, "floor", at(0, -800, 40), X * 1500, Z * 980, 20, 13, ANY, lambda i, j: W.BLUE if (i + j) % 2 else SHOP, 13)
    h, s = man_(w, at(-900, -480, 380), 330, W.unit(at(0.85, 0.3, 0.4)), SHOP, SHOP, "man")


def build(w):
    gull(w)
    crisps(w)
    shop(w)
    B.first(w, "eye", "bill", "bag", "head", "foot", "leg", "wing", "neck", "body", "crisp", "manface", "man", "stock", "shelf", "door", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(780, 660, 1240).tolist(), "target": at(520, 480, 300).tolist(), "fov": 80},
    "shelf": {"pos": at(-640, 120, 1080).tolist(), "target": at(-160, 0, -300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Mouse", "Time"), ("Crab", "Charge"), ("Beetle", "Space"))]
HIVES = []
