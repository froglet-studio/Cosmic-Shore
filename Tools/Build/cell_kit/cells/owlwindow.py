"""Three owl chicks on a window sill, looking in, and the core is the television.

They like the one with the detective.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "owlwindow"
SEED = 1607
NAME = "They Think It Was the Butler"
DESCRIPTION = "There was a flower pot. That's all it takes. She'd got a balcony on the third floor and she'd got a pot with nothing in it, and an owl's come and sat down in it and that's that, there's three of them now. They're the size of a turkey. They've got eyes like a pair of car lamps. And they've found the window. They come up at about eight o'clock when it gets dark, and they shuffle along, and they look in, and it's the telly. She turned it round for them. She didn't like to think of them only seeing the back. So she's on the settee with her tea on her knee, and there's three great big faces at the glass, and they don't blink, they've got their heads on one side. When there's a car chase they all go left. They don't care for the news. And one of them's put its foot on the glass at the exciting bit. It's done it before, there's a mark."
SUBJECT = "Eagle owl chicks on a windowsill in Geel, Belgium, watching television through the window."
PARTS = {"nucleus": "Betterorworse", "membrane": "Youmissedthecorner", "cytoplasm": ("Firstouting", "even"), "sky": "Twittwoisfour"}
ORIGIN = {
    "maker": "living eagle owls, and a flower pot with nothing in it",
    "today": "a lady who turned the telly round",
    "needs": "a third floor flat in Geel, at eight o'clock",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WINDOW, TELLY, OWL = W.TEAMS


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


def chick(w, c, k, f, u0, q):
    """c its middle, k how big, f where it looks, u0 which way its head goes"""
    s = W.unit(np.cross(u0, f)); u = np.cross(f, s); w.part = "body"; ball(w, c, (s, u, f), (k * 0.98, k * 1.12, k * 0.80), 330, (k * 0.19, 15, k * 0.19), lambda i, d: W.BLUE if i % 9 == 0 or (d[2] > 0.3 and int((d[1] + 2) * 9) % 3 == 0) else OWL)
    h = c + u * k * 1.42 + f * k * 0.18; t = 0.34 * (-1, 1, -1)[q]; s1 = s * math.cos(t) + u * math.sin(t); u1 = np.cross(f, s1); w.part = "head"; ball(w, h, (s1, u1, f), (k * 0.86, k * 0.72, k * 0.66), 260, (k * 0.17, 15, k * 0.17), lambda i, d: W.BLUE if i % 11 == 0 else OWL)
    for m in (-1, 1):
        o = W.unit(f * 0.90 + s1 * m * 0.42); e = h + s1 * m * k * 0.36 + f * k * 0.62 + u1 * k * 0.04; disc_(w, e, o, k * 0.36, W.BLUE, "dish", 11, 17); disc_(w, e + o * 24, o, k * 0.24, TELLY, "eye", 9, 20); w.part = "pupil"; w.plate(e + o * 48, o, u1, (k * 0.17, 18, k * 0.17), W.BLUE); w.part = "tuft"; rd(w, [h + s1 * m * k * (0.44 + 0.09 * i) + u1 * k * (0.58 + 0.13 * i) for i in range(4)], k * 0.24, 20, k * 0.15, lambda i, *_: W.BLUE if i == 3 else OWL, normal=f, taper=lambda t: 1.1 - 0.7 * t); w.part = "wing"; rd(w, [c + s * m * k * (1.02 - 0.02 * i) + u * k * (0.56 - 0.21 * i) for i in range(7)], k * 0.62, 20, k * 0.21, lambda i, *_: W.BLUE if i % 3 == 2 else OWL, normal=s * m, taper=lambda t: 1.1 - 0.6 * t)
        for j in (-1, 0, 1):
            w.part = "foot"; rd(w, [c - u * k * 1.10 + s * (m * k * 0.36 + 21 * j) + f * (k * 0.40 + 19 * i) for i in range(4)], 18, 18, 19, TELLY)
    w.part = "bill"; w.rod([h + f * k * (0.70 + 0.02 * i) - u1 * k * (0.04 + 0.10 * i) for i in range(4)], k * 0.20, k * 0.17, k * 0.11, TELLY, taper=lambda t: 1.2 - 0.8 * t)


def telly(w):
    for i in range(64):                                                    # the box it comes in
        a = (i + 0.5) / 64 * math.tau; x, y = math.cos(a), math.sin(a); k = 1 / max(abs(x), abs(y)) ** 0.72; p = at(x * k * 448, y * k * 440)
        for z in (-90, 0, 90):
            w.part = "box"; q = p + Z * z
            if np.linalg.norm(q) > 474:
                w.plate(q, X * math.copysign(1, x) if abs(x) > abs(y) else Y * math.copysign(1, y), Z, (46, 34, 82), W.BLUE if z == 90 else TELLY)
    for m in (-1, 1):
        w.part = "aerial"; w.rod([at(m * (30 + 21 * i), 500 + 40 * i, 0) for i in range(5)], 20, 20, 44, TELLY); w.part = "leg"; w.rod([at(m * (300 + 9 * i), -500 - 34 * i, 0) for i in range(4)], 40, 40, 34, TELLY)


def window(w):
    for x in (-930, 930):
        w.part = "frame"; rd(w, [at(x, -500 + 62 * i, -60) for i in range(17)], 60, 74, 58, lambda i, *_: W.BLUE if i % 6 == 0 else WINDOW)
    rd(w, [at(-900 + 64 * i, 560 + 330 * math.sqrt(max(0, 1 - ((-900 + 64 * i) / 1000) ** 2)), -90) for i in range(29)], 60, 74, 60, lambda i, *_: W.BLUE if i % 6 == 0 else WINDOW)
    for i in range(-14, 15):                                               # the sill
        for j in range(5):
            p = at(68 * i, -640, -40 + 84 * j); w.part = "sill"
            if np.linalg.norm(p) < 1110:
                w.plate(p, Y, X, (64, 14, 80), W.BLUE if j == 4 or i % 7 == 0 else WINDOW)
        for j in range(3):
            p = at(68 * i, -690 - 58 * j, 330); w.part = "sill"
            if np.linalg.norm(p) < 1106:
                w.plate(p, Z, Y, (62, 18, 54), W.BLUE if (i + j) % 5 == 0 else WINDOW)
    for m in (-1, 1):                                                      # curtains
        for i in range(7):
            for j in range(14):
                y = 520 - 74 * j; x = 1010 - 44 * i - 60 * math.sin(math.pi * j / 13); p = at(m * x, y, -230 + 36 * math.cos(1.9 * i)); w.part = "curtain"
                if 520 < np.linalg.norm(p) < 1100:
                    w.plate(p, W.unit(Z + X * 0.5 * math.sin(1.9 * i)), Y, (40, 24, 70), W.BLUE if i % 3 == 0 else TELLY)


def build(w):
    chick(w, at(-660, -330, 190), 200, W.unit(at(0.36, 0.05, 0.93)), Y, 0)
    chick(w, at(660, -340, 190), 190, W.unit(at(-0.36, 0.05, 0.93)), Y, 1)
    chick(w, at(270, 700, 100), 150, W.unit(at(-0.12, -0.32, 0.94)), Y, 2)
    telly(w)
    window(w)
    B.first(w, "pupil", "eye", "bill", "dish", "tuft", "foot", "wing", "head", "body", "aerial", "box", "leg", "frame", "sill", "curtain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "chick": {"pos": at(-520, 120, 1160).tolist(), "target": at(-620, -120, 200).tolist(), "fov": 76},
    "top": {"pos": at(200, 760, 1140).tolist(), "target": at(260, 760, 100).tolist(), "fov": 78},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Bee", "Space"))]
HIVES = []
