"""A turkey going flat out over the core with its neck right out, after somebody in a shawl, and the roses going everywhere.

The van's got its doors open.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "turkeygarden"
SEED = 1790
NAME = "He Goes for the Slow Ones"
DESCRIPTION = "There's a rose garden in California and people get married in it. And there's a turkey. He's called Gerald. He was no trouble, he was there for years, and then he had some chicks to think about, and he went for a lady with a pushchair. He went for a man reading. He'd come out from behind a rose with his neck out and there's nowhere to go, it's all prickles. So they shut the garden. They had the experts in, and they'd a net, and they'd a plan, and he had them all up on a wall. And one of them's thought about it. He goes for the slow ones. So she's put a shawl on, and she's bent over, and she's walked ever so slowly with some blueberries. And here he comes. And she's let him get right up. And she's stood up straight and got him by the neck, very nicely, and put him in the van. He's got some hills now. He's got nobody to go for but he's keeping it up."
SUBJECT = "Gerald the wild turkey who charged visitors in the Oakland rose garden and was caught by somebody dressed as a frail old lady"
PARTS = {"nucleus": "Shutthatdoor", "membrane": "Upperiscope", "cytoplasm": ("Feather", "even"), "sky": "Afterglow"}
ORIGIN = {
    "maker": "a living wild turkey who goes for the slow ones",
    "today": "somebody in a shawl with some blueberries",
    "needs": "a rose garden in California, with nobody else in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
VAN, ROSE, TURKEY = W.TEAMS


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


def turkey(w):
    P = curve([at(-520, 470, 80), at(-360, 640, 90), at(-40, 700, 110), at(260, 620, 140)], 600, 940, 20); tube_(w, P, [(0, 120), (0.35, 208), (0.75, 190), (1, 116)], "body", 42, 27, lambda t, f, i, q: W.BLUE if i % 4 == 3 and q % 2 else TURKEY, Z)
    N = curve([at(330, 600, 180), at(500, 600, 250), at(640, 560, 310), at(720, 500, 350)], 600, 1000, 18); tube_(w, N, [(0, 84), (0.4, 54), (1, 48)], "neck", 28, 25, lambda t, f, i, q: ROSE if i % 2 else W.BLUE, Z)
    c = at(765, 440, 385); f = W.unit(at(0.56, -0.42, 0.72)); s, u = hd(w, c, f, (82, 82, 92), 110, (29, 25, 29), lambda i, d: ROSE)
    for m in (-1, 1):
        eye_(w, c + s * m * 72 + u * 20 + f * 44, W.unit(s * m + f * 0.6), u, 46, VAN)
        w.part = "bill"; rd(w, [c + f * (94 + 25 * k) - u * (8 + 16 * m * (1 - k / 5) + 1.6 * k * k) for k in range(5)], 40, 24, 24, W.BLUE, taper=lambda t: 1.2 - 0.8 * t)
    w.part = "snood"; rd(w, [c + f * (92 + 5 * k) + s * (22 + 9 * k) + u * (42 - 22 * k) for k in range(6)], 26, 26, 22, ROSE)
    for g in range(4):
        lump(w, c - u * (92 + 34 * g) + f * (34 - 14 * g), s, u, f, (30, 32, 28), 14, 24, lambda i, d: ROSE, "wattle")
    for r in range(15):                                                    # and all of that up behind
        a = math.radians(84 + 9.4 * r); d = X * math.cos(a) + Y * math.sin(a); b = at(-440, 470, 320); w.part = "fan"; rd(w, [b + d * (90 + 37 * k) for k in range(11)], 52, 26, 36, lambda k, *_: W.BLUE if k in (5, 9) else ROSE if k == 8 else TURKEY, normal=Z, taper=lambda t: 0.75 + 0.8 * t)
    for r in range(7):
        w.part = "wing"; rd(w, [at(140 - 46 * k - 18 * r, 690 - 20 * k - 34 * r, 330 - 3 * r) for k in range(11 - r)], 33, 28, 46, lambda k, *_, r=r: W.BLUE if (k + r) % 3 == 0 else TURKEY, normal=Z)
    for K in ((at(-420, 370, 220), at(-560, 130, 280), at(-450, -150, 300), at(-620, -420, 290)), (at(330, 480, 60), at(560, 250, 60), at(500, -40, 80), at(700, -270, 120))):
        L = curve(list(K), 540, 950, 22); tube_(w, L, [(0, 104), (0.35, 58), (0.5, 38), (1, 34)], "leg", 29, 25, lambda t, f1, i, q: TURKEY if t < 0.42 else W.BLUE if i % 3 == 0 else ROSE, Z)
        for g in range(4):
            d = W.unit(at((0.9, 0.95, 0.75, -0.8)[g], (-0.5, -0.1, 0.3, -0.3)[g], (0.3, 0, -0.3, 0)[g])); w.part = "toe"; rd(w, [K[-1] + d * (36 + 27 * k) for k in range(4 if g < 3 else 2)], 26, 28, 26, ROSE)


def van(w):
    c = at(640, -540, 40)
    slab(w, "van", c + Z * 170, X * 560, Y * 330, 9, 6, ANY, lambda i, j: W.BLUE if j == 3 or (j > 3 and i in (1, 2, 7)) else VAN, 40)
    slab(w, "van", c + Y * 180, X * 540, Z * 330, 9, 5, ANY, lambda i, j: W.BLUE if i % 4 == 0 else VAN, 36)
    slab(w, "van", c - X * 290, Z * 330, Y * 330, 5, 6, ANY, lambda i, j: VAN, 34)
    for m in (-1, 1):                                                      # he has a look at himself in that
        for r, k, C in ((88, 14, VAN), (54, 9, W.BLUE), (22, 4, W.BLUE)):
            for i in range(k):
                a = i / k * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "wheel"; w.plate(at(600 + 140 * m, -700, 250) + o * r, Z, o, (math.tau * r / k * 0.86, 40, 34), C)


def garden(w):
    h, s = man_(w, at(250, -790, 430), 320, W.unit(at(-0.35, 0.1, 0.9)), ROSE, VAN, "man")
    for m in (-1, 1):
        w.part = "arm"; rd(w, [at(250 + m * (90 + 26 * k), -560 + 24 * k, 440) for k in range(6)], 46, 46, 32, lambda k, *_: W.BLUE if k == 5 else ROSE)
    lump(w, at(150, -650, 540), X, Y, Z, (90, 76, 40), 40, 32, lambda i, d: W.BLUE if d[1] > 0.6 else VAN, "bag")
    for q in range(40):                                                    # he came through the lot of them
        a = q * 2.39996; t = (q * 0.7549) % 1; r = 520 + 520 * ((q * 0.5698) % 1); p = at(r * math.cos(a), r * math.sin(a) * 0.95 - 60, 470 - 900 * t)
        if 560 < np.linalg.norm(p) < 1085:
            n = W.unit(at(math.sin(q * 1.7) * 0.6, math.cos(q * 2.3) * 0.5, 1)); e = W.unit(np.cross(n, at(math.sin(q), math.cos(q)))); g = np.cross(n, e); w.part = "rose"
            for k in range(5):
                a1 = k / 5 * math.tau; v = e * math.cos(a1) + g * math.sin(a1); w.plate(p + v * 40, W.unit(n - v * 0.7), v, (40, 26, 42), W.BLUE if k == q % 5 else ROSE)
            w.plate(p + n * 26, n, e, (24, 22, 24), VAN)
    for q in range(6):
        w.part = "road"; rd(w, [at(-900 + 62 * k, -850 - 2 * q, -330 + 130 * q) for k in range(30)], 104, 22, 58, lambda k, *_, q=q: W.BLUE if q == 3 and k % 4 < 2 else VAN, normal=Y)


def build(w):
    turkey(w)
    van(w)
    garden(w)
    B.first(w, "eye", "bill", "snood", "wattle", "head", "neck", "toe", "leg", "wing", "body", "fan", "bag", "manface", "arm", "man", "wheel", "van", "rose", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 500, 1220).tolist(), "target": at(480, 360, 260).tolist(), "fov": 80},
    "van": {"pos": at(520, -560, 1140).tolist(), "target": at(360, -440, 140).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Mouse", "Time"), ("Beetle", "Charge"), ("Moth", "Space"))]
HIVES = []
