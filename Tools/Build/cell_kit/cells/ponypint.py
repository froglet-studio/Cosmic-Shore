"""A pony having a pint, and the core's in the glass.

It only came in for its tea. It's got its own stool, it doesn't use it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "ponypint"
SEED = 1645
NAME = "It Will Have the Same Again"
DESCRIPTION = "She'd been tied up outside. She'd only got to stand there. And he's in there with his friends, and it's warm, you can hear them. So she's come in. She's pushed the door with her nose. And there's a pint on the bar and there's nobody looking at it. That was the start of it. She has one on a Friday now. She comes in with her head down like anybody else and people shove along, and she's had the top off it before he's got his money out. She gets it on her nose. She'll have a crisp. There was a new carpet and there was a bit of a discussion. So she stands on the lino. There was a man came in who'd never been before, and he had a half, and he looked along the bar, and he put it down. She's got a very good look when it's empty. She doesn't do anything. She just puts her nose in it and breathes out, and it goes hoo. She had to stop, in the end. It was the doctor. She has a tea."
SUBJECT = "A living pony drinking a pint of beer at the bar of a pub."
PARTS = {"nucleus": "Suds", "membrane": "Foam", "cytoplasm": ("Bubbles", "streams"), "sky": "Hearth" if False else "Lanterns"}
ORIGIN = {
    "maker": "a living pony, and somebody's round",
    "today": "a man looking for his money",
    "needs": "the Alexandra, in Jarrow, on a Friday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BAR, GLASS, PONY = W.TEAMS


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


def pony(w):
    P = curve([at(980, -330, -60), at(940, -20, 0), at(850, 280, 60), at(690, 520, 130), at(470, 700, 200)], 620, 1050, 22); tube_(w, P, [(0, 170), (0.3, 190), (0.6, 150), (1, 104)], "pony", 42, 14, lambda t, f, i, q: W.BLUE if i % 7 == 6 else PONY, Z)
    c = at(330, 800, 270); f = W.unit(at(-0.80, -0.42, 0.42)); s, u = hd(w, c, f, (112, 124, 140), 230, (36, 16, 36), lambda i, d: W.BLUE if abs(d[0]) < 0.20 and d[2] > -0.2 else PONY)
    w.part = "muzzle"; w.rod([hold(c + f * (124 + 24 * i) - u * (18 + 5 * i), 500, 1130) for i in range(9)], 150, 128, 24, lambda i, *_: W.BLUE if i > 6 else GLASS if i == 6 else PONY, normal=u, taper=lambda t: 1.15 - 0.42 * t + 0.10 * max(0, t - 0.75) * 4); w.part = "nostril"
    e = c + f * 318 - u * 40
    for m in (-1, 1):
        w.plate(e + s * m * 58 + u * 46, W.unit(u + s * m + f), s, (30, 24, 30), GLASS); eye_(w, c + s * m * 100 + u * 34 + f * 62, W.unit(s * m + f * 0.4 + u * 0.2), u, 56, GLASS); w.part = "ear"; rd(w, [hold(c + s * m * (56 + 7 * i) + u * (104 + 25 * i) - f * 30, 500, 1125) for i in range(5)], 62, 26, 25, lambda i, *_: W.BLUE if i in (1, 2) else PONY, normal=f, taper=lambda t: 1.15 - 0.8 * t)
    for i in range(3, len(P) - 1):                                         # its hair's done
        d = W.unit(P[min(i + 1, len(P) - 1)] - P[i - 1]); g = W.unit(np.cross(d, Z)); g = g if g @ P[i] > 0 else -g; t = i / len(P); w.part = "mane"
        if t > 0.42:
            for j in range(3):
                q = P[i] + g * (150 - 50 * t + 30 * j) + d * 10 * j + Z * 30 * (j - 1)
                if np.linalg.norm(q) < 1115:
                    w.plate(q, Z, W.unit(g + d * 0.4), (19, 26, 42), GLASS if i % 3 else W.BLUE)
    for q in range(6):
        w.part = "fringe"; rd(w, [hold(c + u * (124 - 6 * k * k * 0.4) + f * (10 + 26 * k) + s * (14 * q - 35), 500, 1125) for k in range(5)], 13, 20, 26, GLASS)
    for m in (-1, 1):
        L = curve([at(900, -120, 40 + 110 * m), at(760, -330, 90 + 130 * m), at(780, -560, 100 + 130 * m), at(760, -740, 110 + 130 * m)], 600, 1080, 24); w.part = "leg"; w.rod(list(L), 104, 92, 24, lambda i, *_: GLASS if i > len(L) - 4 else W.BLUE if i > len(L) - 9 else PONY, taper=lambda t: 1.3 - 0.5 * t)


def pint(w):
    for j in range(17):                                                    # it's a straight one, it's got a handle
        y = -520 + 58 * j; r = 512 + 3 * j; n = 40
        for i in range(n):
            a = (i + 0.5) / n * math.tau
            if math.sin(a) > 0.10 and 1 < j < 14:                          # so you can see in
                continue
            o = at(math.cos(a), 0, math.sin(a)); w.part = "glass"; p = o * r + Y * y
            w.plate(p, W.unit(o), Y, (math.tau * r / n * 0.88, 12, 51), W.BLUE if i % 5 == 0 or j in (0, 16) else GLASS)
    for i in range(150):                                                   # and that's the top off it
        a = i * W.GOLDEN; r = 560 * math.sqrt((i + 0.5) / 150); p = at(r * math.cos(a), 480 + 46 * math.sin(5 * i) + 20 * math.cos(r / 60), r * math.sin(a)); w.part = "foam"
        if np.linalg.norm(p - at(20, 560, 330)) > 130 and np.linalg.norm(p) > 488:
            w.plate(p, W.unit(Y + at(math.cos(a), 0, math.sin(a)) * 0.6 * r / 560), X, (72, 40, 72), W.BLUE if i % 3 else BAR)
    w.part = "handle"; w.rod(list(curve([at(-520, 300, 160), at(-760, 330, 180), at(-850, 60, 190), at(-760, -240, 180), at(-520, -260, 160)], 540, 960, 26)), 88, 60, 26, lambda i, *_: W.BLUE if i % 4 == 3 else GLASS, normal=Z)
    for i in range(-13, 14):                                               # they've wiped it
        for j in range(8):
            p = at(78 * i, -600 - 0.00006 * (78 * i) ** 2, -240 + 78 * j + 60)
            if np.linalg.norm(p) < 1106:
                w.part = "bar"; w.plate(p, Y, X, (73, 24, 73), W.BLUE if j == 7 or i % 6 == 0 else BAR)
        for j in range(5):
            p = at(78 * i, -650 - 62 * j, 366); w.part = "front"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Z, Y, (72, 20, 57), W.BLUE if i % 3 == 0 else BAR)
    for q in range(3):                                                     # and there's one for each of his friends
        c = at(-860 + 90 * q, 560 + 130 * q, -260); w.part = "bottle"; rd(w, [c + Y * 28 * i for i in range(8)], 74, 74, 28, lambda i, *_: W.BLUE if i in (3, 4) else BAR, taper=lambda t: 1.0 if t < 0.55 else 0.42)
    c = at(-560, -590, 520); w.part = "crisp"
    for i in range(9):
        w.plate(c + at(46 * math.cos(2.4 * i) * math.sqrt(i / 3), 30 + 10 * i % 37, 46 * math.sin(2.4 * i) * math.sqrt(i / 3)), W.unit(Y + ring(1.7 * i, 0.7)), X, (44, 14, 36), PONY)


def build(w):
    pony(w)
    pint(w)
    B.first(w, "eye", "nostril", "ear", "muzzle", "fringe", "head", "mane", "leg", "pony", "crisp", "foam", "handle", "bottle", "glass", "bar", "front")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(60, 760, 1200).tolist(), "target": at(180, 700, 260).tolist(), "fov": 84},
    "bar": {"pos": at(-700, -160, 1060).tolist(), "target": at(-560, -420, 300).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
