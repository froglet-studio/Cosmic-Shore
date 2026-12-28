"""A bear with both arms round a jar of honey, and the core's in the jar, and somebody writing down what it thinks.

It's had the first three. It didn't finish the second.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bearhoney"
SEED = 1650
NAME = "It Did Not Finish the Second One"
DESCRIPTION = "He'd got two hundred hives and he'd got a bear. Every night. He'd put up a fence, he'd put up a light, he'd put the honey in a hut and it took the side off the hut. So he thought, all right. He put a table out in the garden with a cloth on it, and he put four bowls on it, and he put up a camera. And it came. It came over the wall and it looked at the table. It had a sniff of all of them, all along, and it went back to the one off the high meadows, the one that's two hundred pounds a jar, and it had the lot. It had a bit of the chestnut. It never touched the cherry blossom, it put its nose in and it looked away. So he did it again and he moved them round, and it went straight to the high meadow one. He's never lost a hive since. He puts it on the label. He'd had a man come from the city with a little spoon, and he'd charged him, and he'd got them the wrong way round."
SUBJECT = "A living brown bear as honey taster choosing between jars of honey for a beekeeper in Trabzon."
PARTS = {"nucleus": "Agate", "membrane": "Chocolateworks", "cytoplasm": ("Bee", "even"), "sky": "Bambootime"}
ORIGIN = {
    "maker": "a living brown bear, and somebody at the end of his tether",
    "today": "a man with a pencil",
    "needs": "a garden near Trabzon, at ten to three in the morning",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TABLE, HONEY, BEAR = W.TEAMS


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


def bear(w):
    c = at(0, 760, 130); f = W.unit(at(0.10, -0.24, 0.96)); s, u = hd(w, c, f, (230, 200, 180), 400, (42, 20, 42), lambda i, d: W.BLUE if i % 15 == 0 else BEAR); w.part = "muzzle"; w.rod([c + f * (170 + 25 * i) - u * (56 + 3 * i) for i in range(5)], 136, 104, 25, lambda i, *_: W.BLUE if i < 4 else BEAR, normal=u, taper=lambda t: 1.1 - 0.22 * t); w.part = "nose"; w.plate(c + f * 300 - u * 40, f, s, (92, 26, 52), HONEY); w.part = "tongue"; rd(w, [c + f * (276 - 3 * i) - u * (130 + 26 * i) for i in range(4)], 62, 20, 25, HONEY, normal=f)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 36 + f * 160, W.unit(f + s * m * 0.35), u, 48, HONEY)
        for i in range(8):
            a = math.radians(-20 + 27 * i); o = s * m * math.cos(a) + u * math.sin(a); w.part = "ear"; w.plate(hold(c + s * m * 178 + u * 160 + o * 58, 500, 1120), f, o, (30, 34, 56), W.BLUE if i % 3 == 1 else BEAR)
        A = curve([at(m * 260, 620, 40), at(m * 640, 420, 60), at(m * 760, 60, 140), at(m * 680, -250, 330), at(m * 420, -360, 520)], 640, 900, 23); tube_(w, A, [(0, 150), (0.3, 170), (0.7, 128), (1, 104)], "arm", 42, 18, lambda t, f1, i, q: W.BLUE if i % 8 == 7 else BEAR, Z); d = W.unit(A[-1] - A[-3])
        for g in range(-2, 3):
            w.part = "claw"; rd(w, [A[-1] + d * (90 + 22 * k) + Y * 38 * g - Z * 6 * k * k for k in range(4)], 26, 24, 23, W.BLUE, taper=lambda t: 1.3 - 0.8 * t)


def honey(w):
    for j in range(13):                                                    # that's the one off the high meadows
        y = -480 + 74 * j; r = 520 - (90 * max(0, (j - 10) / 2) ** 1.0 if j > 10 else 0); n = 38
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            if math.sin(a) > 0.05 and 1 < j < 12 or np.linalg.norm(at(r * math.cos(a), y, r * math.sin(a))) < 490:
                continue
            o = at(math.cos(a), 0, math.sin(a)); w.part = "jar"; w.plate(o * r + Y * y, W.unit(o), Y, (math.tau * r / n * 0.88, 14, 66), W.BLUE if i % 6 == 0 or j == 0 else HONEY)
    for q in range(7):                                                     # and it's run down the side
        a = math.radians(200 + 23 * q); x = 540 * math.cos(a) * 1.0; L = [at(540 * math.cos(math.radians(24 + 22 * q)), -300 - 36 * k, 540 * math.sin(math.radians(24 + 22 * q))) for k in range(2 + q * 2 % 5)]; w.part = "drip"; rd(w, L, 44, 28, 35, HONEY, taper=lambda t: 0.8 + 0.5 * t)
    for i in range(-13, 14):                                               # with a cloth on it
        for j in range(-4, 9):
            p = at(76 * i, -590, 76 * j); w.part = "cloth"
            if np.linalg.norm(p) < 1104:
                w.plate(p, Y, X, (71, 14, 71), W.BLUE if (i // 2 + j // 2) % 2 else TABLE)
        for j in range(4):
            p = at(76 * i, -640 - 66 * j - 20 * (i % 2) * (j == 3), 690 - 6 * j); w.part = "hem"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Z, Y, (70, 14, 61), W.BLUE if (i // 2 + j // 2) % 2 else TABLE)
    for q, x in enumerate((-880, -700, 700, 880)):                         # there's three more
        c = at(x, -550, 330 if abs(x) > 800 else 520); w.part = "pot"
        for j in range(5):
            r = 84 if j < 4 else 92
            for i in range(12):
                a = i / 12 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = c + o * r + Y * 40 * j
                if np.linalg.norm(p) < 1108:
                    w.plate(p, o, Y, (math.tau * r / 12 * 0.84, 24, 36), W.BLUE if j == 4 or (j == 2 and i % 2) else HONEY if q % 2 else TABLE)
    b = at(-840, 40, 380); h, s = man_(w, b, 240, W.unit(at(0.8, 0, 0.5)), TABLE, BEAR, "man"); w.part = "board"; w.plate(b + at(100, 130, 90), W.unit(at(-0.6, 0.7, 0)), Z, (90, 22, 120), W.BLUE)


def build(w):
    bear(w)
    honey(w)
    B.first(w, "nose", "tongue", "eye", "claw", "muzzle", "ear", "head", "arm", "drip", "jar", "board", "manface", "man", "pot", "cloth", "hem")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 780, 1240).tolist(), "target": at(0, 680, 200).tolist(), "fov": 80},
    "man": {"pos": at(-820, 320, 1140).tolist(), "target": at(-780, 160, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Moth", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
