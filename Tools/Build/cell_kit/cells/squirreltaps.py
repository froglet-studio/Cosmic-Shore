"""A squirrel along the top of a bar with one arm round a beer pump, and the core for the puddle, or the glass, it's not sure.

Everything's running.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirreltaps"
SEED = 1781
NAME = "He Has Had a Look at All of Them"
DESCRIPTION = "There's a club by a railway in Worcestershire and they've come in on a Sunday and there's beer all over the floor. It's up to your laces. All of the glasses are off, there's straws everywhere, there's nuts. And they've thought, well, we've been done. And there's a noise. And there's a squirrel come out from behind a box of crisps, and he's not walking very well. He's sort of leaning. He'd got in and he'd run along the pumps, and he'd held on to one, and it had gone down. So he'd held on to the next one. He'd had the lot of them on. It was three hundred pounds. They chased him about for an hour, and he kept falling over, and they got him with a waste paper bin and put him out of the window. He went about like that all day. He's been back and looked in."
SUBJECT = "a squirrel in a club bar in Honeybourne that turned on the beer taps"
PARTS = {"nucleus": "Mindthetusks", "membrane": "Nobodysaidanything", "cytoplasm": ("Bubbles", "even"), "sky": "Lanterns"}
ORIGIN = {
    "maker": "a living squirrel who held on to one and it went down",
    "today": "a man with a waste paper bin",
    "needs": "a railway club in Worcestershire, on a Sunday morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAR, BEER, SQUIRREL = W.TEAMS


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


def squirrel(w):
    P = curve([at(-540, 300, 120), at(-470, 520, 130), at(-220, 650, 160), at(120, 660, 200)], 570, 900, 20); tube_(w, P, [(0, 130), (0.3, 168), (0.8, 138), (1, 112)], "body", 38, 26, lambda t, f, i, q: W.BLUE if (3 * i + 5 * q) % 27 == 0 else SQUIRREL, Z)
    c = at(310, 650, 310); f = W.unit(at(0.34, -0.34, 0.88)); s, u = hd(w, c, f, (128, 126, 134), 210, (31, 26, 31), lambda i, d: W.BLUE if i % 29 == 0 else SQUIRREL)
    lump(w, c - u * 42 + f * 104, s, u, f, (72, 54, 58), 40, 28, lambda i, d: W.BLUE, "muzzle", 28); lump(w, c - u * 18 + f * 164, s, u, f, (24, 18, 18), 9, 22, lambda i, d: BAR, "nose")
    for m in (-1, 1):
        eye_(w, c + s * m * 78 + u * 30 + f * 92, W.unit(f * 0.7 + s * m), u, 58, BAR)
        for g in range(5):                                                 # with the tufts on
            w.part = "ear"; rd(w, [c + s * (m * 78 + 18 * (h - 1)) + u * (122 + 26 * g) for h in range(3) if g < 3 or h == 1], 26, 34, 18, W.BLUE if g > 2 else SQUIRREL, normal=f)
        for g in range(3):
            d = W.unit(s * m + u * (0.2 - 0.25 * g)); w.part = "whisker"; rd(w, [c + s * m * 76 - u * 40 + f * 130 + d * (14 + 24 * k) for k in range(5)], 13, 13, 24, W.BLUE)
    for K in ((at(160, 560, 280), at(420, 420, 400), at(610, 360, 380)), (at(60, 560, 330), at(200, 420, 470), at(330, 330, 500))):
        A = curve(list(K), 560, 900, 19); tube_(w, A, [(0, 72), (1, 40)], "arm", 30, 25, lambda t, f1, i, q: SQUIRREL, Z)
        for g in range(4):
            e = K[-1]; d = W.unit(K[-1] - K[-2]); o = W.unit(np.cross(d, Z)); w.part = "hand"; rd(w, [e + d * (24 + 22 * k) + o * 22 * (g - 1.5) for k in range(3)], 19, 26, 21, W.BLUE)
    L = curve([at(-500, 220, 260), at(-650, 20, 330), at(-560, -160, 380)], 560, 900, 20); tube_(w, L, [(0, 120), (0.5, 84), (1, 46)], "leg", 33, 25, lambda t, f1, i, q: SQUIRREL, Z)
    T = curve([at(-600, 230, 20), at(-850, 340, 20), at(-930, 600, 30), at(-760, 800, 60), at(-520, 830, 90), at(-450, 760, 110)], 640, 1040, 20); tube_(w, T, [(0, 70), (0.3, 128), (0.8, 120), (1, 40)], "tail", 38, 26, lambda t, f1, i, q: W.BLUE if q % 5 == 0 else SQUIRREL, Z)


def pumps(w):                                                              # he's had the lot of them on
    for x, on, z in ((720, 1, 250), (470, 1, 470), (-430, 1, 470), (-760, 1, 260)):
        for j in range(5):
            w.part = "pump"; rd(w, [at(x, -560 + 44 * k, z) for k in range(8)], 70, 70, 42, lambda k, *_: W.BLUE if k in (0, 7) else BAR) if j == 0 else None
        w.part = "handle"; rd(w, [at(x + (12 + 9 * k) * (1 if x > 0 else -1), -190 + 38 * k, z + 6 * k) for k in range(12 if abs(x) > 600 else 7)], 58, 48, 36, lambda k, *_: W.BLUE if k % 4 == 3 else BAR, taper=lambda t: 0.8 + 0.6 * t)
        w.part = "spout"; rd(w, [at(x, -330, z + 50 + 30 * k) for k in range(4)], 38, 38, 28, W.BLUE)
        w.part = "beer"; rd(w, [at(x, -372 - 32 * k, z + 150 + 5 * k) for k in range(11)], 40, 34, 30, lambda k, *_: W.BLUE if k % 5 == 4 else BEER)
    slab(w, "bar", at(0, -620, 220), X * 1560, Z * 420, 24, 6, ANY, lambda i, j: W.BLUE if j == 5 and i % 2 else BAR, 40)
    for q in range(9):                                                     # and over the front, and it's up to your laces
        w.part = "beer"; rd(w, [at(-640 + 160 * q, -665 - 36 * k, 440 + 6 * math.sin(k)) for k in range(5 + q % 3)], 66, 36, 34, lambda k, *_: W.BLUE if k % 4 == 0 else BEER)
    for j in range(5):
        r = 90 + 110 * j; n = max(6, int(math.tau * r / 62))
        for i in range(n):
            a = i / n * math.tau; w.part = "pool"; w.plate(at(1.35 * r * math.cos(a), -940, 80 + r * math.sin(a)), Y, X * math.cos(a) + Z * math.sin(a), (54 * 1.2, 30, 60), W.BLUE if (i + j) % 4 == 0 else BEER)


def shelf(w):
    slab(w, "rail", at(260, 905, -230), X * 1000, Z * 120, 15, 2, ANY, lambda i, j: BAR, 34)
    for q in range(8):
        c = at(-170 + 122 * q, 855, -200); w.part = "glass"
        for j in range(3):
            for i in range(8):
                a = i / 8 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "glass"; w.plate(c - Y * 40 * j + o * (40 - 4 * j), o, Y, (27, 18, 36), W.BLUE if j == 1 else BEER)


def build(w):
    squirrel(w)
    pumps(w)
    shelf(w)
    B.first(w, "eye", "nose", "muzzle", "whisker", "ear", "head", "hand", "arm", "leg", "body", "tail", "handle", "spout", "pump", "beer", "bar", "glass", "rail", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 600, 1260).tolist(), "target": at(180, 540, 260).tolist(), "fov": 78},
    "taps": {"pos": at(760, -160, 1160).tolist(), "target": at(420, -240, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Bee", "Space"))]
HIVES = []
