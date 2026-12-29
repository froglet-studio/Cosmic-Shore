"""A squirrel running along the top of a tennis net over the core, and they've all had to stop.

The core's the ball. It was match point. It's gone back for something.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirreltennis"
SEED = 1850
NAME = "New Balls, and One Acorn"
DESCRIPTION = "It was the semi final and it was match point. And he's thrown it up. And there's a squirrel. It's come out from under the umpire and it's gone across the middle, and it's gone straight at him. It's gone right past his feet, and he's six foot three and he's jumped. And everybody's had a laugh. And it's gone up into the crowd, and there's a lady with a hat on, and she's stood on her seat. And it's come back. It's along the net, it's on the tape, it's got its tail out. And there's six ball girls after it with a towel. And the umpire's leant over and he's said, time, please. And it's stopped. It's sat up, right in the middle, and it's had a look down one end and a look down the other. And he lost it after that, he'd gone cold. He said it hadn't put him off. It had been in the big bag. It'd had his banana."
SUBJECT = "squirrel that ran along the net and stopped a tennis match at match point"
PARTS = {"nucleus": "Thatsafoul", "membrane": "Shewentupherself", "cytoplasm": ("Acorn", "even"), "sky": "Shallows"}
ORIGIN = {
    "maker": "a living squirrel who has had his banana",
    "today": "two players, and an umpire up a ladder",
    "needs": "a tennis court, at match point",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COURT, TENNIS, SQUIRREL = W.TEAMS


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
    P = curve([at(-330, 640, 20), at(-200, 720, 20), at(60, 750, 30), at(300, 700, 50)], 560, 900, 17); tube_(w, P, [(0, 112), (0.3, 142), (0.7, 116), (1, 92)], "body", 36, 11, lambda t, a, i, q: W.BLUE if 9 < q < 14 and i % 2 else SQUIRREL, Z)
    c = at(420, 740, 170); f = W.unit(at(0.62, -0.20, 0.76)); s, u = hd(w, c, f, (122, 116, 122), 200, (31, 23, 31), lambda i, d: SQUIRREL)
    for g in range(3):
        R = 62 - 11 * g
        for i in range(9):
            a = i / 9 * math.tau; o = s * math.cos(a) + u * math.sin(a); w.part = "muzzle"; w.plate(c + f * (112 + 25 * g) - u * 22 + o * R, o, f, (math.tau * R / 9 * 0.88, 24, 24), W.BLUE if g > 0 else SQUIRREL)
    lump(w, c + f * 194 - u * 16, s, u, f, (22, 20, 18), 7, 20, lambda i, d: COURT, "nose", 28)
    for m in (-1, 1):
        eye_(w, c + s * m * 90 + u * 26 + f * 60, W.unit(s * m + f * 0.8), u, 52, COURT); w.part = "ear"
        for r in range(4):
            for j in range(3 - r // 2):
                w.plate(c + s * m * 76 + s * (j - (2 - r // 2) / 2) * 27 + u * (124 + 27 * r), f, u, (25, 32, 25), W.BLUE if r == 3 else SQUIRREL)
    T = curve([at(-350, 640, 0), at(-520, 640, -10), at(-640, 740, -20), at(-560, 900, -20), at(-390, 920, -10), at(-330, 850, 0)], 600, 1000, 18); tube_(w, T, [(0, 66), (0.3, 128), (0.7, 112), (1, 44)], "tail", 36, 12, lambda t, a, i, q: W.BLUE if q % 5 == 0 else SQUIRREL, Z)
    for L in ([at(300, 640, 90), at(440, 560, 120), at(560, 500, 110)], [at(260, 640, -50), at(380, 560, -60), at(470, 500, -40)], [at(-260, 620, 120), at(-160, 560, 150), at(-300, 500, 120)], [at(-300, 600, -60), at(-400, 540, -60), at(-500, 500, -40)]):
        w.part = "leg"; rd(w, W.resample(np.array(L), 26), 64, 58, 24, lambda k, *_: W.BLUE if k > 5 else SQUIRREL)
    b = c + f * 170 - u * 130; w.part = "banana"                           # it'd had his banana
    rd(w, [b + s * 34 * (k - 3) + u * 3 * (k - 3) ** 2 for k in range(7)], 44, 46, 32, lambda k, *_: W.BLUE if k in (0, 6) else TENNIS, taper=lambda t: 0.6 + 0.6 * math.sin(math.pi * t))


def net(w):
    top = lambda x: 460 + 0.00006 * x * x
    w.part = "band"; rd(w, [p for p in (at(x, top(x), 0) for x in range(-960, 961, 64)) if 455 < np.linalg.norm(p) < 1100], 60, 50, 60, W.BLUE, normal=Z)
    for i in range(33):
        x = -960 + 60 * i; w.part = "net"
        if abs(x) > 470:
            rd(w, [p for p in (at(x, top(x) - 56 - 56 * k, 0) for k in range(19)) if 470 < np.linalg.norm(p) < 1100], 14, 34, 52, TENNIS)
    for j in range(17):
        for m in (-1, 1):
            w.part = "net"; rd(w, [p for p in (at(m * x, top(x) - 84 - 58 * j, 34) for x in range(500, 960, 56)) if np.linalg.norm(p) < 1100], 14, 26, 52, TENNIS)
    for x in (-990, 990):
        w.part = "post"; rd(w, [p for p in (at(x, 440 - 58 * k, 0) for k in range(18)) if np.linalg.norm(p) < 1112], 60, 60, 55, COURT)


def players(w):
    for m, z in ((1, 640), (-1, 640)):
        h, s = man_(w, at(620 * m, -640, z), 400, W.unit(at(-0.4 * m, 0.65, -0.5)), TENNIS, COURT, "player"); d = W.unit(at(0.75 * m, 0.55, 0.2)); b = h - Y * 170 + X * 70 * m
        w.part = "racket"; rd(w, [b + d * 34 * k for k in range(5)], 30, 44, 32, TENNIS); c = b + d * 250; e = W.unit(np.cross(d, Z))
        for i in range(18):
            a = i / 18 * math.tau; v = d * math.cos(a) * 1.2 + e * math.sin(a); w.part = "racket"
            if np.linalg.norm(c + v * 84) < 1110:
                w.plate(c + v * 84, W.unit(v), Z, (30, 34, 40), W.BLUE if i % 3 == 0 else TENNIS)
        for q in (-1, 0, 1):
            w.part = "string"; rd(w, [c + e * 34 * q + d * 34 * k for k in (-2, -1, 0, 1, 2)], 13, 34, 31, W.BLUE, normal=Z)


def court(w):
    for j in range(9):
        z = -720 + 180 * j
        for i in range(17):
            p = at(-960 + 120 * i, -690, z); w.part = "court"
            if 540 < np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (172, 12, 113), W.BLUE if i in (3, 13) or j == 6 else COURT)


def build(w):
    squirrel(w)
    net(w)
    players(w)
    court(w)
    B.first(w, "nose", "eye", "banana", "muzzle", "ear", "head", "leg", "tail", "body", "band", "string", "racket", "playerface", "player", "post", "net", "court")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(520, 860, 1200).tolist(), "target": at(280, 660, 130).tolist(), "fov": 76},
    "players": {"pos": at(-460, -200, 1240).tolist(), "target": at(-320, -260, 260).tolist(), "fov": 86},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
