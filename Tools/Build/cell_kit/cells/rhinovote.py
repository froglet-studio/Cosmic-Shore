"""A rhino standing over a ballot box, which is the core, with people posting bits of paper in the side.

She didn't make any promises. It was refreshing.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "rhinovote"
SEED = 1681
NAME = "She Got a Hundred Thousand Votes"
DESCRIPTION = "It's Brazil, it's 1959, and it's the council elections. And there's five hundred and forty people standing, and nobody can stand any of them. The drains are open. There's no meat. And there's a rhino at the zoo. She's only on loan, she's from the other zoo. And there's some students and they've got a printing press and somebody's said, better a rhinoceros than a donkey. So they've done two hundred thousand bits of paper with her name on. Cacareco. And it's the day. And they're opening the boxes, and it's her, and it's her, and it's her again. And there's a man writing it down and he's stopped writing. She's got a hundred thousand. She's got more than the whole of the next party put together. Well, they said it didn't count. They'd sent her back two days before, to be on the safe side, in a lorry. And one of the ones that lost, he said he'd never been so insulted. And she was having a bit of a lie down."
SUBJECT = "Cacareco the rhinoceros elected to Sao Paulo city council in 1959 as a protest vote, a hundred thousand ballot papers, a ballot box, election rosette."
PARTS = {"nucleus": "Tumblers", "membrane": "Mindthecarpet", "cytoplasm": ("Petal", "even"), "sky": "Alwaysasurprise"}
ORIGIN = {
    "maker": "a living rhinoceros, and a printing press",
    "today": "a man who's stopped writing",
    "needs": "Sao Paulo, in October 1959",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SQUARE, PAPER, RHINO = W.TEAMS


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


def rhino(w):
    P = curve([at(620, 500, 80), at(420, 680, 90), at(80, 740, 110), at(-240, 700, 150)], 660, 880, 22); tube_(w, P, [(0, 170), (0.3, 212), (0.75, 206), (1, 186)], "rhino", 46, 12, lambda t, f, i, q: W.BLUE if i in (int(0.32 * len(P)), int(0.74 * len(P))) or (5 * i + 3 * q) % 31 == 0 else RHINO, Z)
    c = at(-480, 600, 300); f = W.unit(at(-0.70, -0.42, 0.58)); s, u = hd(w, c, f, (156, 150, 176), 300, (38, 19, 38), lambda i, d: W.BLUE if i % 17 == 0 else RHINO); w.part = "muzzle"; ball(w, c + f * 214 - u * 26, (s, u, f), (112, 92, 124), 130, (32, 17, 32), lambda i, d: W.BLUE if d @ f > 0.6 else RHINO)
    for x, L, r in ((250, 11, 84), (128, 6, 66)):                          # she didn't make any promises
        w.part = "horn"; w.rod([hold(c + f * (x + 2.2 * i) + u * (72 + 23 * i) - f * 0.9 * i * i * 0.6, 500, 1118) for i in range(L)], r, r * 0.86, 23, lambda i, *_: W.BLUE if i % 4 == 3 else PAPER, taper=lambda t: 1.25 - 0.95 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 134 + u * 30 + f * 80, W.unit(s * m + f * 0.45), u, 50, SQUARE); w.part = "ear"; rd(w, [c + u * (134 + 25 * i) + s * m * (92 + 12 * i) - f * 50 for i in range(5)], 62, 30, 25, lambda i, *_: W.BLUE if i == 2 else RHINO, normal=f, taper=lambda t: 0.9 + 0.4 * math.sin(3 * t))
        for x0, x1, z0 in ((-270, -500, 150), (560, 680, 100)):
            L = curve([at(x0, 520, z0 + 90 * m), at((x0 + 2 * x1) / 3, 250, z0 + 118 * m), at(x1, 0, z0 + 124 * m), at(x1, -380, z0 + 124 * m)], 540, 900, 23); w.part = "leg"; tube_(w, L, [(0, 118), (0.5, 92), (1, 104)], "leg", 40, 11, lambda t, f1, i, q: W.BLUE if i % 7 == 6 else RHINO, Z)
            for g in (-1, 0, 1):
                w.part = "toe"; w.plate(at(x1 - 30 + 42 * g, -400, z0 + 124 * m + 118), Z, Y, (38, 28, 46), PAPER)
    B2 = P[int(0.55 * len(P))]; w.part = "rosette"; q0 = B2 + at(0, -30, 232)
    for r, n, k, C in ((92, 16, 48, PAPER), (52, 10, 34, W.BLUE), (18, 4, 30, PAPER)):
        for i in range(n):
            a = i / n * math.tau; w.plate(q0 + ring(a, r) + Z * (92 - r) * 0.3, Z, ring(a, 1), (math.tau * r / n * 0.86, 24, k), C)
    for m in (-1, 1):
        rd(w, [q0 + at(m * (26 + 9 * k), -110 - 27 * k, 0) for k in range(5)], 44, 24, 27, lambda k, *_: W.BLUE if k == 4 else PAPER, normal=Z)


def vote(w):
    for q in range(46):                                                    # and it's her, and it's her, and it's her again
        a = q * 0.36; t = q / 45; r = 1040 - 500 * t; p = at(r * math.cos(a) * 0.96, -330 + 420 * t * math.sin(0.5 * a + 1), abs(r * math.sin(a)) * 0.6 + 330 * (1 - t) + 60); w.part = "slip"
        if 530 < np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(at(0.4 * math.sin(3 * q), 0.6, 1)), W.unit(at(1, 0.6 * math.cos(2 * q), 0)), (76, 26, 54), PAPER); w.plate(p + at(0, 0, 30), W.unit(at(0.4 * math.sin(3 * q), 0.6, 1)), W.unit(at(1, 0.6 * math.cos(2 * q), 0)), (30, 18, 24), W.BLUE)
    for q, (x, z) in enumerate(((-860, 300), (-620, 700), (-250, 840), (280, 850), (640, 690), (870, 330))):
        man_(w, at(x, -640, z) * 0.97, 230 + 20 * (q % 3), W.unit(at(-x, 260, -z + 120)), SQUARE if q % 2 else PAPER, RHINO, "man"); w.part = "raised"; rd(w, [at(x, -420, z) * 0.97 - W.unit(at(x, 0, z)) * (50 + 12 * k) + Y * 25 * k for k in range(6)], 28, 28, 26, RHINO)
    for i in range(-13, 14):
        for j in range(-13, 14):
            p = at(80 * i, -680 + 0 * j, 80 * j)
            if np.linalg.norm(p) < 1102:
                v = math.sin(0.9 * i + 1.6 * math.sin(0.55 * j)); w.part = "square"; w.plate(p, Y, X, (75, 14, 75), W.BLUE if v > 0.72 else SQUARE)   # the pavement they have there
    for m in (-1, 1):
        for j in range(4):
            for i in range(6):
                p = at(m * (560 + 66 * i), 330 - 10 * j * m + 60 * j + 16 * math.sin(i), -560 + 20 * i); w.part = "banner"; w.plate(p, W.unit(Z + X * 0.2 * m), X, (62, 34, 56), W.BLUE if (i, j) in ((1, 1), (1, 2), (3, 1), (3, 2)) else PAPER) if 700 < np.linalg.norm(p) < 1106 else None


def build(w):
    rhino(w)
    vote(w)
    B.first(w, "eye", "horn", "rosette", "ear", "muzzle", "head", "toe", "leg", "rhino", "raised", "manface", "slip", "man", "banner", "square")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-760, 640, 1240).tolist(), "target": at(-400, 560, 280).tolist(), "fov": 80},
    "box": {"pos": at(420, -200, 1240).tolist(), "target": at(0, -60, 200).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Butterfly", "Mass"), ("Macaw", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
