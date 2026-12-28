"""Three fox cubs going round over the core on somebody's trampoline, one of them the wrong way up, and their mother sitting on the edge.

It's ten past three in the morning. Nobody's using it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "foxtrampoline"
SEED = 1585
NAME = "The Ground Has Gone Soft"
DESCRIPTION = "They were only going to the bins. And there was this round thing on the lawn, and one of them walked across it, and it moved. It stopped. It looked at it. It put a foot down hard, and the ground came up and hit it, and it went right up in the air with its legs all over the place, and it came down and it did it again. Well. So now there's three of them. You've got one on its back in the middle and it can't get up, because the other two keep landing. They bite it. They've never known a thing like it. The ground's always been the same up to now. And their mother's sat on the edge with a chicken bone, looking at the house. There's a light on upstairs. There's a lady at the window in her nightie, she's been there half an hour, she's got cold feet. She hasn't told anybody. It'd be on at breakfast, wouldn't it. She's left them the net open."
SUBJECT = "Fox cubs bouncing on a children's trampoline in a garden at night, vixen watching."
PARTS = {"nucleus": "Twolefttofind", "membrane": "Pagodatower", "cytoplasm": ("Upsidedownday", "even"), "sky": "Hebroughtflowers"}
ORIGIN = {
    "maker": "living foxes, and somebody's children's trampoline",
    "today": "somebody who was only going to the bins",
    "needs": "a back garden in Croydon, at ten past three",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
NIGHT, FRAME, FOX = W.TEAMS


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


def fox(w, c, f, u, k, bend=0.0, legs=1.0, tag="fox"):
    """c its middle, f forward, u its own up"""
    s = np.cross(u, f); P = curve([c - f * k * 0.46 - u * k * bend, c - f * k * 0.1 + u * k * bend * 0.6, c + f * k * 0.2 + u * k * bend * 0.6, c + f * k * 0.46 + u * k * (0.10 - bend * 0.3)], 500, 1090, k * 0.075); tube_(w, P, [(0, k * 0.10), (0.3, k * 0.145), (0.7, k * 0.16), (1, k * 0.10)], tag, k * 0.085, 10, lambda t, g, i, q: W.BLUE if i % 5 == 4 or math.cos(g) < -0.7 else FOX, u)
    h = c + f * k * 0.60 + u * k * (0.24 - bend * 0.3); w.part = tag + "head"; ball(w, h, (s, u, f), (k * 0.155, k * 0.14, k * 0.15), 44, (k * 0.09, 14, k * 0.09), lambda i, d: W.BLUE if d[1] < -0.5 else FOX); w.part = tag + "nose"; w.rod([h + f * k * (0.16 + 0.055 * i) - u * k * 0.04 for i in range(4)], k * 0.11, k * 0.09, k * 0.055, lambda i, *_: FRAME if i == 3 else FOX, taper=lambda t: 1.25 - 0.6 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.66 + u * 0.30 + f * 0.68); w.part = tag + "eye"; w.plate(h + o * k * 0.165, o, u, (k * 0.06, 18, k * 0.06), W.BLUE); w.part = tag + "ear"; w.rod([h + s * m * k * (0.085 + 0.012 * i) + u * k * (0.13 + 0.05 * i) for i in range(4)], k * 0.12, 16, k * 0.05, lambda i, *_: FRAME if i == 3 else FOX, normal=f, taper=lambda t: 1.25 - 0.95 * t)
        for x, out in ((0.34, 0.22), (-0.36, -0.22)):
            w.part = tag + "leg"; rd(w, [c + f * k * (x + out * legs * i / 5) + s * m * k * (0.10 + 0.03 * i * legs) - u * k * (0.11 + 0.075 * i) for i in range(6)], k * 0.085, k * 0.08, k * 0.075, lambda i, *_: FRAME if i > 3 else FOX)
    V = [c - f * k * (0.52 + 0.085 * i) + u * k * (0.02 * i + 0.012 * i * i * (1 if bend >= 0 else -1)) for i in range(10)]; w.part = tag + "brush"
    for j in (-1, 1):
        rd(w, [v + s * j * k * 0.045 for v in V], k * 0.10, k * 0.13, k * 0.08, lambda i, *_: W.BLUE if i > 7 else FOX, taper=lambda t: 0.6 + 1.0 * math.sin(math.pi * min(1, 0.15 + 0.85 * t)))


def trampoline(w):
    y = -560
    for k in range(9):                                                     # the ground has gone soft
        r = 45 + 82 * k; n = max(5, int(math.tau * r / 84))
        for i in range(n):
            a = i / n * math.tau; p = at(r * math.cos(a), y - 120 * math.exp(-(r / 300.0) ** 2), r * math.sin(a)); w.part = "mat"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (math.tau * r / n * 0.90, 12, 76), W.BLUE if (i + k) % 7 == 0 else NIGHT)
    for i in range(48):
        a = i / 48 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "rim"; w.plate(o * 830 + Y * (y + 12), Y, o, (98, 34, 70), W.BLUE if i % 6 == 0 else FRAME)
        if i % 2 == 0:
            w.part = "spring"; w.plate(o * 768 + Y * (y - 8), Y, o, (15, 15, 38), W.BLUE)
        if i % 8 == 4:
            w.part = "leg"; rd(w, [o * 850 + Y * (y - 40 - 44 * j) for j in range(5)], 36, 36, 42, FRAME); w.part = "pole"; rd(w, [o * 846 + Y * (y + 60 + 50 * j) for j in range(9)], 26, 26, 48, lambda i, *_: W.BLUE if i % 4 == 3 else FRAME)


def build(w):
    fox(w, at(690, 120, 120), W.unit(at(-0.10, 0.96, 0.25)), W.unit(at(-0.97, -0.10, 0.2) - W.unit(at(-0.10, 0.96, 0.25)) * (at(-0.97, -0.10, 0.2) @ W.unit(at(-0.10, 0.96, 0.25)))), 560, 0.10, 1.0, "cuba")
    f = W.unit(at(-0.98, -0.06, 0.12)); fox(w, at(20, 720, 110), f, W.unit(-Y - f * (-Y @ f)), 600, 0.10, -0.6, "cubb")      # the wrong way up
    f = W.unit(at(0.12, -0.95, 0.30)); u = W.unit(at(0.96, 0.12, 0.2)); u = W.unit(u - f * (u @ f)); fox(w, at(-690, 160, 120), f, -u if u @ at(1, 0, 0) < 0 else u, 560, 0.08, 1.0, "cubc")
    f = W.unit(at(-0.92, 0.10, 0.36)); fox(w, at(150, -430, 700), f, W.unit(Y - f * (Y @ f)), 420, 0.0, 0.3, "mother")
    trampoline(w)
    B.first(w, *[p + q for p in ("cuba", "cubb", "cubc", "mother") for q in ("eye", "nose", "ear", "head", "leg", "brush", "")], "rim", "spring", "pole", "leg", "mat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "cub": {"pos": at(-380, 860, 760).tolist(), "target": at(0, 700, 120).tolist(), "fov": 86},
    "mother": {"pos": at(300, -260, 1120).tolist(), "target": at(100, -420, 680).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Flittermouse", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
