"""A hen in glasses, sitting on the core, and everything's pink.

Nobody's had a cross word since Wednesday.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "henglasses"
SEED = 1678
NAME = "Everything Is a Lovely Colour Now"
DESCRIPTION = "The trouble with hens is they're horrible. You get two thousand of them in a shed, and there's one's got a bit of red on her, she's caught it on a nail. And they've all seen it. And they'll have a go at that till there's nothing left of her. So there's a man in Tennessee, and he thinks, well, what if it was all red. So he's made some glasses. They've got little pink lenses, they sit on the beak, there's a pin. They're a quarter each. He sold millions. And so she's stood there and she's got them on, and there's the shed, and there's the corn, and it's all this lovely colour, and there's Doreen with a bit of red on her and you'd never know. They're all getting on. They've started having a sit down together. They look like they're waiting for the results of something. And there was a law about it in Kansas, about what you had to do when one got lost. And she's looking at you over the top of them. She thinks you look very well."
SUBJECT = "chicken eyeglasses, rose-coloured spectacles for hens to stop feather pecking"
PARTS = {"nucleus": "Foramortgage", "membrane": "Thebottomline", "cytoplasm": ("Eggshell", "heart"), "sky": "Shehasbeenreadysincesix"}
ORIGIN = {
    "maker": "a living hen, and a man with a lot of pink glass",
    "today": "somebody in Tennessee",
    "needs": "a shed with two thousand in it, and it's gone quiet",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRAW, GLASSES, HEN = W.TEAMS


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


def hen(w):
    for m in (-1, 1):
        for i, d in enumerate(W.fibonacci(620)):                           # she's sitting on it
            g = np.array([d @ X, d @ Y, d @ Z])
            if g[0] * m < 0 or g[2] < -0.5:
                continue
            p = at(0, -60, -40) + at(g[0] * 800, g[1] * 640, g[2] * 460); n = W.unit(at(g[0] / 800, g[1] / 640, g[2] / 460)); w.part = "breast"
            if 505 < np.linalg.norm(p) < 1106 and math.hypot(g[0] * 800, g[1] * 640) > 500 and g[1] > -0.75:
                w.plate(p + n * (12 if i % 2 else 0), n, W.unit(-Y + X * m * 0.4), (68, 14, 82), W.BLUE if i % 9 == 0 else HEN)
        for j in range(5):
            for i in range(7):
                w.part = "wing"; p = at(m * (640 + 26 * j + 14 * i), 190 - 84 * i, 260 - 70 * j); w.plate(p, W.unit(at(m, 0.1, 0.5)), W.unit(at(m * 0.15, -1, -0.2)), (64, 16, 78), W.BLUE if i % 3 == 2 else HEN) if np.linalg.norm(p) < 1100 else None
        for g in (-1, 0, 1):
            w.part = "foot"; rd(w, [at(m * 250 + 34 * g * k * 0.7, -600 - 8 * k, 330 + 36 * k) for k in range(8)], 60, 56, 36, lambda k, *_: W.BLUE if k % 3 == 0 else GLASSES)
    N = curve([at(0, 510, 60), at(0, 640, 130), at(0, 720, 180)], 510, 900, 20); tube_(w, N, [(0, 240), (1, 176)], "neck", 40, 18, lambda t, f, i, q: W.BLUE if (i + q) % 5 == 0 else HEN, X)
    c = at(0, 780, 250); f = W.unit(at(0.10, -0.16, 0.98)); s, u = hd(w, c, f, (208, 198, 170), 420, (39, 18, 39), lambda i, d: W.BLUE if i % 17 == 0 else HEN); w.part = "beak"; w.rod([c + f * (150 + 22 * i) - u * (46 + 9 * i) for i in range(6)], 96, 80, 22, lambda i, *_: W.BLUE if i == 0 else STRAW, normal=u, taper=lambda t: 1.2 - 0.8 * t)
    for m in (-1, 1):
        o = W.unit(f + s * m * 0.30); e = c + s * m * 104 + u * 20 + f * 186; g1 = W.unit(np.cross(u, o)); g2 = np.cross(o, g1); w.part = "lens"    # they've got little pink lenses
        for r, n, k, C in ((88, 19, 24, W.BLUE), (62, 14, 26, GLASSES), (36, 8, 24, GLASSES)):
            for i in range(n):
                a = i / n * math.tau; q = g1 * math.cos(a) + g2 * math.sin(a); w.plate(e + q * r, o, q, (math.tau * r / n * 0.88, 60, k), C)
        w.part = "pupil"; w.plate(e, o, u, (52, 34, 52), W.BLUE); w.part = "arm"; rd(w, [e + s * m * 112 - f * 26 * k + s * m * 3 * k for k in range(1, 8)], 24, 24, 27, GLASSES)
        w.part = "wattle"; rd(w, [c + f * 176 + s * m * 44 - u * (130 + 26 * k) for k in range(5)], 62, 30, 26, lambda k, *_: W.BLUE if k == 1 else GLASSES, normal=f, taper=lambda t: 0.8 + 0.5 * math.sin(3 * t))
    w.part = "bridge"; rd(w, [c + s * 13 * k + f * 236 + u * 34 for k in (-1, 0, 1)], 34, 34, 25, W.BLUE); w.part = "comb"
    for i in range(5):
        rd(w, [hold(c + u * (190 + 24 * j) + f * (110 - 50 * i), 500, 1122) for j in range(2 + (i in (1, 2, 3)))], 46, 40, 25, lambda j, *_: W.BLUE if j == 0 else GLASSES)


def shed(w):
    for i in range(520):                                                   # and there's the corn
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 520); p = at(r * math.cos(a), -680 + 40 * math.sin(1.7 * i) * (r < 700), r * math.sin(a)); w.part = "straw"
        if np.linalg.norm(p) < 1104:
            w.plate(p, W.unit(Y + ring(1.9 * i, 0.4)), W.unit(X * math.cos(1.1 * i) + Z * math.sin(1.1 * i)), (30, 24, 110), W.BLUE if i % 8 == 0 else STRAW)
    for q, (x, y, z) in enumerate(((-850, -520, 330), (850, -500, 300), (-700, -560, 640), (690, -560, 640), (-930, -160, -200), (930, -150, -230))):    # they're all getting on
        o = W.unit(at(-0.5 * np.sign(x), 0.1, 0.9)); w.part = "friend"; b = at(x, y, z); ball(w, b, (X, Y, Z), (112, 92, 100), 90, (36, 12, 36), lambda i, d: W.BLUE if i % 8 == 0 else HEN if q % 2 else STRAW); h = b + Y * 128 + o * 44; w.part = "friend head"; ball(w, h, (X, Y, Z), (54, 60, 54), 40, (28, 17, 28), lambda i, d: W.BLUE if i % 9 == 0 else HEN if q % 2 else STRAW); t = W.unit(np.cross(Y, o)); w.part = "specs"
        for g in (-1, 1):
            w.plate(h + o * 68 + t * g * 34 + Y * 8, o, Y, (48, 46, 48), GLASSES)
        w.plate(h + o * 78 - Y * 34, o, Y, (26, 40, 26), W.BLUE)
    for m in (-1, 1):
        for y in (-300, 40):
            w.part = "perch"; rd(w, [at(m * 960, y - 30, -500 + 56 * k) for k in range(15)], 40, 40, 54, lambda k, *_: W.BLUE if k % 5 == 0 else STRAW)


def build(w):
    hen(w)
    shed(w)
    B.first(w, "lens", "pupil", "bridge", "beak", "arm", "comb", "wattle", "head", "neck", "wing", "breast", "foot", "specs", "friend head", "friend", "perch", "straw")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(80, 860, 1240).tolist(), "target": at(0, 760, 250).tolist(), "fov": 76},
    "friends": {"pos": at(-620, -160, 1260).tolist(), "target": at(-560, -440, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Butterfly", "Space"))]
HIVES = []
