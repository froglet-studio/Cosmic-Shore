"""A bear that's living under somebody's house, with its arms round the core and its chin on the top, and a lady come out to see.

It's got its own front door.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crawlbear"
SEED = 1737
NAME = "It Has Been There Since the Clocks Went Back"
DESCRIPTION = "There's a lady, and she's got a house on a hill, and there's a noise. It's under the kitchen. And it's sort of snoring. And there's a little door at the side, for the pipes, it's about that big, and it's been pushed in. And she's got the torch and she's had a look. And there's a bear. It's got its feet up. And they've sent a man, and he's played it a barking dog on a tape, and it's gone back to sleep. And they've put a trap out with a chicken in it, and they've caught a different bear. And it goes out at night, does the bins, and it's back for six. It has to breathe in to get through the door. She's heard it thinking about it. And her grandson's been and he's said, is it in the bedroom. And she's said, no. It's in the basement, it's got its own place."
SUBJECT = "A black bear hibernating in the crawl space under a house in California, squeezing through the vent door"
PARTS = {"nucleus": "Hesstillinit", "membrane": "Oneofeach", "cytoplasm": ("Leaf", "even"), "sky": "Halfwayisfar"}
ORIGIN = {
    "maker": "a living bear who isn't in anybody's way",
    "today": "a lady with a torch",
    "needs": "a house in California, all through December",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
GARDEN, HOUSE, BEAR = W.TEAMS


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

def bear(w):
    c = at(0, 640, 230); f = W.unit(at(0, -0.10, 1)); s, u = hd(w, c, f, (216, 176, 150), 370, (34, 26, 34), lambda i, d: BEAR); w.part = "snout"; w.rod([c + f * (126 + 21 * k) - u * 46 for k in range(5)], 124, 96, 21, lambda k, *_: W.BLUE if k == 0 else BEAR, taper=lambda t: 1.1 - 0.35 * t); w.part = "nose"
    for m in (-1, 1):
        w.plate(c + f * 226 + s * m * 21 - u * 22, f, u, (38, 30, 44), GARDEN); eye_(w, c + s * m * 92 + u * 34 + f * 126, W.unit(f + s * m * 0.4), u, 46, GARDEN); b = c + s * m * 172 + u * 142
        for r, n, k, C in ((70, 14, 42, BEAR), (28, 6, 38, HOUSE)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(b + o * r, f, o, (math.tau * r / n * 0.86, 40, k), C)
        A = curve([at(240 * m, 520, 60), at(540 * m, 420, 130), at(580 * m, 40, 250), at(400 * m, -250, 450), at(160 * m, -300, 540)], 540, 900, 22); tube_(w, A, [(0, 130), (0.6, 108), (1, 84)], "arm", 38, 26, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)
        for g in range(4):
            w.part = "claw"; rd(w, [at((110 - 19 * k) * m, -215 - 46 * g, 590 + 8 * k - 3 * k * k) for k in range(4)], 28, 30, 20, GARDEN, taper=lambda t: 1.2 - 0.5 * t)


def house(w):
    H = lambda x, y: not (abs(x) < 640 and -470 < y < 560)
    for j in range(17):                                                    # boards
        y = -450 + 78 * j; n = 21
        for i in range(n):
            x = 88 * (i - 10) + 44 * (j % 2); p = at(x, y, -30); window = 700 < abs(x) < 900 and 250 < y < 560
            if H(x, y) and not window and np.linalg.norm(p) < 1104:
                w.part = "board"; w.plate(p, W.unit(Z - Y * 0.16), X, (72, 20, 82), W.BLUE if (3 * i + 5 * j) % 23 == 0 else HOUSE)
    for m in (-1, 1):
        w.part = "frame"; rd(w, [at(650 * m, -450 + 50 * k, 30) for k in range(20)], 60, 60, 46, lambda k, *_: W.BLUE if k % 5 == 4 else HOUSE)
        for a, b in ((at(700 * m, 240, 0), at(890 * m, 240, 0)), (at(700 * m, 400, 0), at(890 * m, 400, 0)), (at(795 * m, 240, 0), at(795 * m, 540, 0))):
            w.part = "window"; rd(w, [a + (b - a) * k / 5 for k in range(6)], 26, 30, 44, W.BLUE)
    w.part = "frame"; rd(w, [at(-624 + 52 * k, 566, 30) for k in range(25)], 60, 60, 48, lambda k, *_: W.BLUE if k % 5 == 4 else HOUSE)
    slab(w, "door", at(-800, -470, 330), Y * 330, W.unit(X + Z * 0.5) * 250, 6, 5, ANY, lambda i, j: W.BLUE if i in (0, 5) else HOUSE, 28)


def garden(w):
    for i in range(620):
        a = i * W.GOLDEN; r = 880 * math.sqrt((i + 0.5) / 620); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -690 + 24 * math.sin(x / 110) + 18 * math.sin(z / 90), z); w.part = "grass"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + X * 0.2 * math.cos(x / 110)), X, (58, 12, 58), W.BLUE if i % 11 == 0 else GARDEN)
    h, s = man_(w, at(690, -640, 430), 440, W.unit(at(-0.5, 0.25, 0.8)), GARDEN, HOUSE, "man"); w.part = "torch"; rd(w, [at(560 - 26 * k, -330 + 12 * k, 540) for k in range(4)], 46, 44, 25, HOUSE)
    w.part = "beam"; rd(w, [at(450 - 32 * k, -278 + 15 * k, 548 + 6 * k) for k in range(7)], 40, 38, 29, W.BLUE, taper=lambda t: 0.8 + 0.8 * t)
    for j in range(5):                                                     # does the bins
        for i in range(12):
            a = i / 12 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "bin"; w.plate(at(-420, -640, 640) + at(-1, 0.25, 0.1) * 46 * j + (Y * math.cos(a) + Z * math.sin(a)) * 84, Y * math.cos(a) + Z * math.sin(a), X, (40, 34, 42), W.BLUE if j == 0 else GARDEN)


def build(w):
    bear(w)
    house(w)
    garden(w)
    B.first(w, "eye", "nose", "snout", "ear", "head", "claw", "arm", "torch", "beam", "manface", "man", "bin", "window", "frame", "door", "board", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 700, 1220).tolist(), "target": at(0, 600, 220).tolist(), "fov": 78},
    "lady": {"pos": at(620, -240, 1140).tolist(), "target": at(360, -280, 440).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Poppy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Fuchsia", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Hedgehog", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
