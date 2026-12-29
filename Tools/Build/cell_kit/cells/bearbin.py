"""A bear lying over the top of a dustbin with both arms round it and the core inside, and a man with a clipboard.

It has an hour. It's had the lid off the last three.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearbin"
SEED = 1873
NAME = "The Bear Is Allowed an Hour"
DESCRIPTION = "There's a place in Montana and they test the bins. You've made a bin and you think a bear can't get in it. So you send it to them. And they've got a bear. They put a load of fish in, and some peanut butter, and they do the lid up. And they let the bear out. And it's got sixty minutes. And it's had a look at it. It's sat on it. It's got it by the handles and it's bounced on it. And there's a feller with a clipboard behind a fence, and he's putting it all down. And the man who's made the bin's there. He's come all the way from Ohio. And he's saying it's a very good hinge. And the bear's rolled it over. And it's stopped. And it's thinking. And it's put one claw in. And it's gone click. Eleven minutes, that was. And they've sent him home with it, and they've wrote on the form, try and think more like a bear."
SUBJECT = "grizzly bear testing a bear proof bin, bear resistant dustbin testing, man with a clipboard"
PARTS = {"nucleus": "Justtheone", "membrane": "Heisnothim", "cytoplasm": ("Fishbone", "even"), "sky": "Everyothersunday"}
ORIGIN = {
    "maker": "a living bear who has never failed one yet",
    "today": "a man from Ohio who is proud of the hinge",
    "needs": "a yard in Montana, with a stop watch",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BIN, MAN, BEAR = W.TEAMS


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

def bear(w):
    P = curve([at(0, 520, -560), at(0, 690, -380), at(0, 740, -140), at(0, 720, 60)], 600, 1000, 18); tube_(w, P, [(0, 250), (0.4, 262), (1, 190)], "body", 44, 10, lambda t, a, i, q: W.BLUE if (3 * i + 5 * q) % 23 == 0 else BEAR, Y)
    c = at(30, 670, 300); f = W.unit(at(0.18, -0.44, 0.88)); s, u = hd(w, c, f, (188, 168, 170), 320, (34, 25, 34), lambda i, d: BEAR)
    snout_(w, c, s, u, f, 86, 7, 5, 160, 29, 40, lambda g, i: W.BLUE)
    lump(w, c + f * 302 - u * 34, s, u, f, (46, 34, 30), 14, 27, lambda i, d: BIN, "nose", 32)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 30 + f * 156, W.unit(f + s * m * 0.4), u, 48, BIN)
        o = c + s * m * 146 + u * 126 - f * 10
        for i in range(13):
            a = i / 13 * math.tau; w.part = "ear"; w.plate(o + s * 54 * math.cos(a) + u * 54 * math.sin(a), f, s * math.cos(a) + u * math.sin(a), (25, 42, 38), BEAR)
        w.part = "ear"; w.plate(o + f * 4, f, u, (54, 34, 54), W.BLUE)
        A = curve([at(250 * m, 700, 40), at(570 * m, 560, 160), at(730 * m, 220, 260), at(690 * m, -120, 360)], 600, 1000, 19); tube_(w, A, [(0, 140), (0.5, 116), (1, 104)], "arm", 36, 11, lambda t, a, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)
        for g in range(5):                                                 # and it's put one claw in
            v = W.unit(at(-0.45 * m, -0.70 + 0.10 * abs(g - 2), 0.30 + 0.14 * (g - 2))); w.part = "claw"; rd(w, [A[-1] + W.unit(at(-0.4 * m, 0, 1)) * 36 * (g - 2) + v * (86 + 28 * k) for k in range(4)], 26, 44, 27, W.BLUE, taper=lambda t: 1.2 - 0.6 * t)
        L = curve([at(300 * m, 560, -520), at(560 * m, 330, -500), at(680 * m, 20, -430)], 600, 1000, 22); tube_(w, L, [(0, 150), (1, 104)], "leg", 38, 11, lambda t, a, i, q: W.BLUE if i % 7 == 6 else BEAR, Z)


def bin_(w):
    n = 30
    for i in range(n):
        a = i / n * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.part = "slat"
        if o @ Z < 0.45 or i % 3 == 0:
            rd(w, [o * (520 + 5 * k) + Y * (-600 + 78 * k) for k in range(13)], 62, 10, 74, lambda k, *_, i=i: W.BLUE if i % 5 == 0 else BIN, normal=o)
    for y in (-620, -180, 250, 390):
        R = 545 + 0.06 * (y + 620); w.part = "hoop"
        for i in range(44):
            a = i / 44 * math.tau; o = X * math.cos(a) + Z * math.sin(a); w.plate(o * (R + 34) + Y * y, o, Y, (math.tau * R / 44 * 0.92, 26, 50), W.BLUE if y == 390 else BIN)
    c = at(0, 300, 640)                                                     # it's a very good hinge
    for i in range(3):
        for j in range(3):
            w.part = "lock"; w.plate(c + X * 40 * (i - 1) + Y * 40 * (j - 1), Z, Y, (38, 44, 38), W.BLUE if i == j == 1 else MAN)
    for q in range(2):
        b = at(-250 + 500 * q, -680, 640); v = W.unit(at(1, 0.1, 0.4 - q)); w.part = "fish"; rd(w, [b + v * 34 * k for k in range(6)], 60, 70, 33, lambda k, *_: W.BLUE if k in (1, 5) else MAN, taper=lambda t: 0.5 + 0.8 * math.sin(math.pi * min(1, t + 0.15)))


def yard(w):
    for x, z, h in ((-820, 330, 460), (830, 250, 430)):
        man_(w, at(x, -650, z), h, W.unit(at(-0.6 * np.sign(x), 0.55, 0.5)), MAN, MAN, "man")
    b = at(-640, -290, 560); d = W.unit(at(0.55, 0.4, 0.75))
    for i in range(4):
        for j in range(5):
            w.part = "clipboard"; w.plate(b + X * 40 * (i - 1.5) + Y * 40 * (j - 2), d, Y, (38, 60, 38), W.BLUE if j == 4 else MAN)
    c = at(620, 420, -560)                                                  # it's got sixty minutes
    for g, (R, n) in enumerate(((170, 24), (124, 18), (78, 12), (32, 5))):
        for i in range(n):
            a = i / n * math.tau; o = X * math.cos(a) + Y * math.sin(a); w.part = "clock"; w.plate(c + o * R, Z, o, (math.tau * R / n * 0.9, 70, 44), MAN if g != 1 else W.BLUE)
    w.part = "hand"; rd(w, [c + Z * 46 + W.unit(at(-0.5, 0.85, 0)) * 28 * k for k in range(5)], 28, 36, 27, W.BLUE); rd(w, [c + Z * 46 + W.unit(at(-0.9, -0.3, 0)) * 28 * k for k in range(1, 4)], 28, 36, 27, W.BLUE)
    floor_(w, -700, BIN)


def build(w):
    bear(w)
    bin_(w)
    yard(w)
    B.first(w, "nose", "eye", "muzzle", "ear", "head", "claw", "lock", "arm", "leg", "body", "hoop", "slat", "fish", "clipboard", "hand", "clock", "manface", "man", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(260, 760, 1340).tolist(), "target": at(30, 560, 200).tolist(), "fov": 74},
    "clipboard": {"pos": at(-640, -60, 1260).tolist(), "target": at(-440, -280, 280).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Raccoon", "Mass"), ("Bee", "Time"), ("Mouse", "Charge"), ("Fox", "Space"))]
HIVES = []
