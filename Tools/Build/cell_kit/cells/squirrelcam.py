"""A squirrel sat up behind the core with both arms round it, and the core's the front of a camera.

It's filming. It doesn't know it's filming.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirrelcam"
SEED = 1735
NAME = "The Good Bit Is Where It Tries to Eat It"
DESCRIPTION = "There's a man and he's put a little camera down with a bit of bread on it. And he's gone behind a tree. And there's a squirrel. It's had the bread. And then it's thought, what's this, and it's had the camera as well. It's gone up the tree with it. And it's still going. So you've got the whole thing. You've got the ground going away, and you've got the branches, and it's running along the top of them, and it's jumped, and you've gone, oh, and it's landed. It's better than anything on the telly. And then it's sat down and it's had a proper look. It's just a nose. It's a nose, and then it's teeth. And it's gone off it. It's dropped it. And he's stood underneath and he's caught it. Forty million people have seen up that squirrel's nose."
SUBJECT = "A squirrel that ran off up a tree with a small action camera baited with bread and filmed itself"
PARTS = {"nucleus": "Lastoneleft", "membrane": "Fronds", "cytoplasm": ("Acorn", "even"), "sky": "Gauze"}
ORIGIN = {
    "maker": "a living squirrel who thought it was a nut",
    "today": "a man behind a tree",
    "needs": "a park in Montreal, one dinner time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BOUGH, CAMERA, SQUIRREL = W.TEAMS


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


def squirrel(w):
    c = at(0, 740, 150); f = W.unit(at(0, -0.16, 1)); s, u = hd(w, c, f, (152, 132, 142), 240, (31, 26, 31), lambda i, d: SQUIRREL); w.part = "snout"; w.rod([c + f * (116 + 20 * k) - u * 34 for k in range(5)], 96, 76, 20, lambda k, *_: CAMERA if k == 4 else W.BLUE if k == 1 else SQUIRREL, taper=lambda t: 1.15 - 0.5 * t); w.part = "tooth"
    for m in (-1, 1):
        w.plate(c + f * 188 - u * 78 + s * m * 13, f, u, (23, 22, 44), W.BLUE); eye_(w, c + s * m * 84 + u * 30 + f * 106, W.unit(f + s * m * 0.6), u, 52, BOUGH); w.part = "ear"
        for j in range(3):
            rd(w, [c + s * m * (62 + 34 * j + 3 * k) + u * (112 - 12 * j + 22 * k) for k in range(5 - abs(j - 1))], 30, 28, 21, lambda k, *_: W.BLUE if j == 1 and k == 1 else SQUIRREL, normal=f)
        A = curve([at(150 * m, 600, 20), at(500 * m, 440, 80), at(600 * m, 120, 170), at(510 * m, -10, 330)], 520, 900, 21); tube_(w, A, [(0, 98), (0.6, 74), (1, 56)], "arm", 34, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else SQUIRREL, Z)
        for g in range(4):
            w.part = "finger"; rd(w, [at((520 - 25 * k) * m, 70 - 42 * g, 340 + 13 * k) for k in range(5)], 26, 28, 24, CAMERA)
        L = curve([at(330 * m, -430, -130), at(600 * m, -430, 60), at(560 * m, -600, 290)], 520, 900, 21); tube_(w, L, [(0, 120), (0.5, 128), (1, 60)], "leg", 36, 24, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else SQUIRREL, Z)
        for g in (-1, 0, 1):
            w.part = "toe"; rd(w, [at((560 + 34 * g) * m, -655, 310 + 23 * k) for k in range(6)], 30, 34, 23, SQUIRREL)
    T = curve([at(-540, -420, -80), at(-800, -330, 40), at(-880, 60, 130), at(-770, 380, 170), at(-800, 620, 150), at(-640, 760, 130), at(-500, 690, 130)], 560, 1000, 24); w.part = "tail"
    for i, p in enumerate(T):                                              # all of it brush
        d = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); g = W.unit(np.cross(d, Z)); r = 70 + 84 * math.sin(math.pi * min(1, (i + 2) / len(T)) ** 0.8)
        for m in (-1, 1):
            for k in range(int(r / 27)):
                q = p + g * m * (16 + 29 * k) - d * 9 * k; w.plate(q, Z, W.unit(g * m - d * 0.5), (22, 34, 27), W.BLUE if k == int(r / 27) - 1 else SQUIRREL) if np.linalg.norm(q) < 1104 else None


def camera(w):
    for r, z, n, k, C in ((470, 210, 56, 44, CAMERA), (506, 260, 58, 44, W.BLUE), (520, 310, 60, 50, CAMERA)):
        for i in range(n):
            a = i / n * math.tau; w.part = "lens"; w.plate(ring(a, r, z), W.unit(ring(a, 1)), Z, (math.tau * r / n * 0.9, 40, k), C)
    H = lambda a: (abs(math.cos(a)) ** 8 / 530 ** 8 + abs(math.sin(a)) ** 8 / 500 ** 8) ** (-1 / 8)
    for j, z in enumerate((-60, 0, 60, 120)):
        for i in range(66):
            a = i / 66 * math.tau; p = ring(a, H(a), z); w.part = "box"; w.plate(p, W.unit(ring(a, 1)), Z, (H(a) * math.tau / 66 * 0.92, 30, 55), W.BLUE if i % 22 == 0 else CAMERA) if np.linalg.norm(p) > 500 else None
    w.part = "light"; w.plate(at(440, 400, 160), Z, Y, (52, 40, 52), BOUGH); w.plate(at(440, 400, 190), Z, Y, (26, 22, 26), W.BLUE)


def tree(w):                                                               # the ground going away
    B1 = curve([at(1010, -560, -120), at(560, -740, 180), at(0, -790, 300), at(-540, -740, 200), at(-1000, -500, -160)], 560, 1085, 24); tube_(w, B1, [(0, 118), (0.5, 84), (1, 60)], "bough", 44, 30, lambda t, f, i, q: W.BLUE if (q * 5 + i // 5) % 11 == 0 else BOUGH, Y)
    for q, (P, r) in enumerate((([at(640, -700, 140), at(820, -500, 330), at(860, -260, 520)], 34), ([at(-560, -720, 190), at(-720, -620, 420), at(-700, -420, 640)], 30), ([at(80, -790, 300), at(180, -880, 470), at(140, -800, 660)], 28), ([at(960, -540, -110), at(1000, -200, -200), at(930, 160, -330)], 40))):
        K = curve(P, 540, 1080, 24); w.part = "twig"; rd(w, list(K), r * 2, r * 1.8, 23, lambda k, *_: W.BLUE if k % 7 == 6 else BOUGH, taper=lambda t: 1.1 - 0.6 * t)
        for k in range(2, len(K), 2):
            for m in (-1, 1):
                d = W.unit(at(0.6 * m, 0.7, 0.4 * math.sin(k + q))); w.part = "leaf"; p = K[k] + d * 62; w.plate(p, W.unit(Z + X * 0.3 * m), d, (40, 13, 70), W.BLUE if (k + q) % 5 == 0 else BOUGH) if np.linalg.norm(p) < 1095 else None


def build(w):
    squirrel(w)
    camera(w)
    tree(w)
    B.first(w, "eye", "tooth", "snout", "ear", "head", "finger", "arm", "toe", "leg", "lens", "light", "box", "tail", "bough", "twig", "leaf")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-240, 820, 1160).tolist(), "target": at(0, 720, 150).tolist(), "fov": 76},
    "tail": {"pos": at(-660, 160, 1140).tolist(), "target": at(-420, 120, -60).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Swallow", "Time"), ("Beetle", "Charge"), ("Mouse", "Space"))]
HIVES = []
