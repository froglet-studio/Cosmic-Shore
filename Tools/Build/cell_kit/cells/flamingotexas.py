"""A flamingo with its neck over the top of the core, in the sea off Texas, next to an oil pump.

It used to live in Kansas.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flamingotexas"
SEED = 1759
NAME = "He Was Only Meant to Be in Kansas for the Afternoon"
DESCRIPTION = "There's a zoo in Kansas, and it's 2005, and there's some new flamingos come from Africa. And you're meant to clip the feathers, only nobody's got round to it. And there's a windy day. And there's two of them looked at each other. And they've gone over the wall. And one of them, he's number four nine two, he's got it on his leg. They've looked everywhere. And somebody's rung up from Texas, eight months on, there's a pink bird stood in the sea by the oil pumps. And it's him. And he's got a friend, she's from Mexico, she'd got blown there in a storm. So there's two flamingos in the whole of Texas, and they've found each other. And every few years somebody sees his leg. And the zoo gets the letter. And they've put it up on the board, and they've stopped looking for the van keys."
SUBJECT = "flamingo number 492, escaped from the Sedgwick County Zoo in Kansas and living on the Texas coast"
PARTS = {"nucleus": "Twostepsback", "membrane": "Iusuallycutitup", "cytoplasm": ("Drop", "even"), "sky": "Itwilltakethetuba"}
ORIGIN = {
    "maker": "a living flamingo, number 492",
    "today": "somebody with a telescope",
    "needs": "the bays of Texas, since the summer of 2005",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SEA, PUMP, FLAMINGO = W.TEAMS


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


def flamingo(w):
    P = curve([at(-930, 60, 80), at(-800, 150, 90), at(-660, 210, 110), at(-540, 250, 130)], 600, 1000, 19); tube_(w, P, [(0, 60), (0.35, 158), (0.75, 158), (1, 100)], "body", 38, 25, lambda t, f, i, q: W.BLUE if (3 * i + 4 * q) % 19 == 0 else FLAMINGO, Z)
    N = curve([at(-540, 250, 140), at(-600, 460, 150), at(-440, 700, 160), at(-120, 830, 170), at(240, 780, 180), at(500, 620, 200), at(600, 420, 220)], 580, 930, 20); tube_(w, N, [(0, 92), (0.12, 58), (0.9, 46), (1, 52)], "neck", 30, 25, lambda t, f, i, q: W.BLUE if i % 9 == 8 else FLAMINGO, Z)
    c = at(610, 330, 240); f = W.unit(at(-0.30, -0.90, 0.28)); s, u = hd(w, c, f, (84, 84, 100), 100, (31, 24, 31), lambda i, d: FLAMINGO)
    for m in (-1, 1):
        eye_(w, c + s * m * 82 + u * 20 + f * 22, W.unit(s * m + f * 0.2), u, 42, W.BLUE)
        eye_(w, c + W.unit(Z) * 92 * (1 if m > 0 else -1), Z * m, Y, 44, PUMP)
    V = [c + f * 105, c + f * 160 + X * 6, c + f * 212 - X * 20, c + f * 250 - X * 74, c + f * 262 - X * 130]; Q = curve(V, 500, 1000, 21); w.part = "bill"; rd(w, list(Q), 82, 70, 23, lambda k, *_: PUMP if k > len(Q) * 0.55 else W.BLUE, taper=lambda t: 1.1 - 0.55 * t)
    for r in range(7):
        w.part = "wing"; rd(w, [at(-590 - 42 * k - 8 * r, 260 - 7 * k - 34 * r, 285 - 5 * abs(r - 3)) for k in range(10 - abs(r - 3) // 2)], 38, 24, 40, lambda k, *_, r=r: PUMP if k > 7 else W.BLUE if (k + r) % 5 == 0 else FLAMINGO, normal=Z)
    w.part = "leg"; rd(w, [at(-690 + 4 * k, 40 - 30 * k, 110) for k in range(27)], 40, 40, 29, lambda k, *_: W.BLUE if k in (12, 13) else FLAMINGO)
    for j in range(3):                                                     # four nine two
        for i in range(8):
            a = i / 8 * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "band"; w.plate(at(-618, -470 - 28 * j, 110) + o * 46, o, Y, (33, 26, 25), PUMP if j == 1 else W.BLUE)
    w.part = "leg"; rd(w, [at(-750 + 14 * k, 40 - 26 * k, 210) for k in range(10)], 36, 36, 28, FLAMINGO); rd(w, [at(-620 - 22 * k, -222 + 12 * k, 214) for k in range(10)], 34, 34, 24, lambda k, *_: W.BLUE if k > 7 else FLAMINGO)


def pump(w):                                                               # nodding, all day and all night
    V = [at(960 - 40 * k, -180 + 13 * k, 60) for k in range(15)]; w.part = "beam"; rd(w, V, 76, 76, 39, lambda k, *_: W.BLUE if k % 5 == 4 else PUMP)
    for q in range(13):
        a = math.radians(-70 + 140 * q / 12); w.part = "horse"; p = at(960 - 90 + 150 * math.cos(a), -180 + 150 * math.sin(a), 60); w.plate(p, W.unit(at(math.cos(a), math.sin(a))), Z, (36, 44, 110), PUMP) if np.linalg.norm(p) < 1106 else None
    for m in (-1, 1):
        for z in (-1, 1):
            w.part = "stand"; rd(w, [at(640 + 13 * k * m, -160 - 38 * k, 60 + 62 * z + 5 * z * k) for k in range(15)], 48, 48, 36, lambda k, *_: W.BLUE if k % 6 == 5 else PUMP)
    for i in range(18):
        a = i / 18 * math.tau; w.part = "crank"; p = at(440, -420) + at(math.cos(a), math.sin(a)) * 118 + Z * 60; w.plate(p, at(math.cos(a), math.sin(a)), Z, (38, 40, 96), W.BLUE if i % 5 == 0 else PUMP) if np.linalg.norm(p) > 520 else None
    w.part = "rod"; rd(w, [at(1000 - 92, -350 - 34 * k, 60) for k in range(8)], 26, 26, 33, W.BLUE)


def sea(w):
    for q in range(11):
        z = -640 + 125 * q; n = 34; w.part = "sea"
        rd(w, [at(-1020 + 62 * k, -770 + 20 * math.sin(k * 0.9 + 1.3 * q), z) for k in range(n)], 74, 22, 58, lambda k, *_, q=q: W.BLUE if (k + 3 * q) % 5 == 0 else SEA, normal=Y)
    for q in range(4):                                                     # by where he's put his foot
        r = 90 + 62 * q; n = int(math.tau * r / 40); w.part = "ripple"
        for i in range(n):
            a = i / n * math.tau; p = at(-585 + r * math.cos(a), -725, 110 + r * 0.8 * math.sin(a)); w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (36, 24, 25), W.BLUE if q % 2 else SEA) if np.linalg.norm(p) < 1108 else None


def friend(w):                                                             # she'd got blown there in a storm
    flier(w, at(330, 990, -60), W.unit(at(-1, 0.05, 0)), Z, 190, FLAMINGO, W.BLUE, "friend", 0.15)


def build(w):
    flamingo(w)
    pump(w)
    friend(w)
    sea(w)
    B.first(w, "eye", "bill", "head", "band", "leg", "wing", "neck", "body", "crank", "horse", "beam", "rod", "stand", "ripple", "sea")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "head": {"pos": at(420, 420, 1240).tolist(), "target": at(420, 300, 220).tolist(), "fov": 78},
    "leg": {"pos": at(-380, -300, 1200).tolist(), "target": at(-620, -260, 140).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Anemone", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Sargassum", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Mass"), ("Egret", "Time"), ("Minnow", "Charge"), ("Krill", "Space"))]
HIVES = []
