"""A horse with its head and neck in through a cafe window, over the core, having its cup of tea.

It's not allowed in. It's not in. Its feet are outside.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "horsecafe"
SEED = 1596
NAME = "He Has It With Two Sugars"
DESCRIPTION = "They live next door to the stables. And one morning she's got the door open and she's having her breakfast, and there's a horse, and it's walked up the path, and it's put its head in her cup. It's drunk it. It's licked the inside. So she got it one of its own. It's a big one, it's got a handle, it's a pint. And that's every day now, he'd not go to work until he's had it. He's a police horse, he's got a job to go to. He gets off his mark and he stops at her window, and he waits, and you can put a saddle on him and you can shout at him and he'll look at the window. It's got to have milk in. She tried him on the other sort, the posh one, and he blew it all over the curtain. He's got a moustache of it. There's a queue behind him of people who only want a bacon roll, and nobody says anything, because he was first. He's a regular."
SUBJECT = "Jake the police horse in Liverpool who has a pint of tea every morning, head through a cafe window, mug."
PARTS = {"nucleus": "Anyprizefromthetop", "membrane": "Dollshouse", "cytoplasm": ("Eightseconds", "even"), "sky": "Downabitleftabit"}
ORIGIN = {
    "maker": "a living horse, and a pint of tea",
    "today": "somebody who had her door open",
    "needs": "a side street in Liverpool, at ten to seven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAFE, CUP, HORSE = W.TEAMS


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


def horse(w):
    P = curve([at(-800, 30, -160), at(-740, 330, -60), at(-520, 600, 40), at(-160, 740, 120), at(180, 700, 190)], 680, 850, 22); tube_(w, P, [(0, 250), (0.35, 190), (0.7, 150), (1, 126)], "neck", 36, 9, lambda t, f, i, q: W.BLUE if i % 7 == 6 else HORSE, Z)
    c = at(320, 610, 260); f = W.unit(at(0.52, -0.80, 0.30)); s = W.unit(at(-0.35, 0.10, 0.93) - f * (at(-0.35, 0.10, 0.93) @ f)); u = np.cross(f, s); u = u if u @ Y > 0 else -u; s = np.cross(u, f); w.part = "head"; L = 19
    for i in range(L):                                                     # a long face, going down into a cup
        t = i / (L - 1); R = 138 - 58 * min(1, t * 1.35) + 24 * max(0, t - 0.76) * 4; p0 = c + f * (27 * i - 110) + u * 4 * i
        for j in range(15):
            b = j / 15 * math.tau; o = u * math.cos(b) + s * math.sin(b) * 0.84; p = p0 + o * R
            if 480 < np.linalg.norm(p) < 1140:
                w.plate(p, o, f, (math.tau * R / 15 * 0.84, 13, 24), W.BLUE if j in (0, 1, 14) and i < 13 or i == 15 else HORSE)
    for m in (-1, 1):
        o = W.unit(s * m * 0.94 + u * 0.36); eye_(w, hold(c + f * 30 + o * 134, 500, 1100), o, f, 56, CUP); w.part = "nostril"; w.plate(hold(c + f * 372 + s * m * 66 + u * 92, 490, 1100), W.unit(s * m + u * 0.4), f, (34, 24, 44), CUP); w.part = "ear"; rd(w, [c - f * (110 + 24 * i) + s * m * (58 + 6 * i) + u * (54 + 9 * i) for i in range(7)], 62, 20, 25, lambda i, *_: W.BLUE if i > 4 else HORSE, normal=u, taper=lambda t: 0.8 + 0.6 * math.sin(math.pi * t))
    for i in range(3, len(P) - 1):
        d = W.unit(P[i + 1] - P[i - 1]); o = W.unit(np.cross(Z, d)); o = o if o @ P[i] > 0 else -o; r = np.interp(i / (len(P) - 1), [0, 0.35, 0.7, 1], [250, 190, 150, 126]); w.part = "mane"; rd(w, [P[i] + o * (r + 18) + Z * (26 + 34 * j) - o * 12 * j * j for j in range(4)], 19, 20, 34, W.BLUE if i % 3 == 0 else CUP, normal=o)
    w.part = "bridle"; rd(w, [c + f * (170) + u * 96 * math.cos(e) + s * 90 * math.sin(e) for e in np.linspace(0, math.tau, 17)[:-1]], 22, 18, 30, CUP)


def cup(w):
    b = at(600, -190, 390)                                                 # it's a pint
    for j in range(8):
        r = 118 + 7 * j; n = 20
        for i in range(n):
            a = i / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "cup"; w.plate(b + Y * (-150 + 34 * j) + o * r, o, Y, (math.tau * r / n * 0.88, 22, 31), W.BLUE if j in (2, 5) or j == 7 else CUP)
    disc_(w, b + Y * 70, Y, 150, CUP, "tea", 18, 16); disc_(w, b - Y * 172, Y, 210, W.BLUE, "saucer", 22, 18); w.part = "handle"; rd(w, [b + at(166 + 84 * math.sin(math.pi * i / 10), 60 - 17 * i, 20) for i in range(11)], 34, 34, 22, CUP)
    for q in range(3):
        w.part = "steam"; rd(w, [b + at(-60 + 60 * q + 22 * math.sin(0.9 * i + q), 116 + 34 * i, 40) for i in range(3)], 15, 15, 30, W.BLUE)
    for q in range(2):                                                     # two sugars
        w.part = "sugar"; w.plate(b + at(-210 - 60 * q, -150, 60), Y, X, (42, 42, 42), W.BLUE)


def cafe(w):
    for x in (-1, 1):                                                      # a window, and a sill
        w.part = "frame"; V = [at(640 * x - 0, -300 + 62 * i, -330) for i in range(18)]; rd(w, V, 60, 60, 58, lambda i, *_: W.BLUE if i % 6 == 0 else CAFE)
    w.part = "frame"; rd(w, [at(-600 + 63 * i, 800, -330) for i in range(20)], 60, 60, 58, lambda i, *_: W.BLUE if i % 6 == 0 else CAFE)
    for i in range(-13, 14):
        for j in range(6):
            p = at(72 * i, -430 - 13 * (j == 5), -120 + 118 * j); w.part = "counter"
            if 505 < np.linalg.norm(p) < 1110:
                w.plate(p, Y, X, (66, 24, 110), W.BLUE if (i + 2 * j) % 9 == 0 else CAFE)
    for i in range(-12, 13):
        for j in range(8):
            p = at(76 * i, -480 - 58 * j, 520 - 14 * j); w.part = "panel"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Z, Y, (70, 15, 52), W.BLUE if j == 0 or i % 4 == 0 else CAFE)
    for i in range(-10, 11):                                               # the curtain, he blew it all over the curtain
        for j in range(4):
            p = at(78 * i, 930 - 50 * j, -230 + 24 * math.sin(1.7 * i)); w.part = "curtain"
            if 500 < np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(Z + X * 0.4 * math.cos(1.7 * i)), Y, (66, 14, 46), W.BLUE if i % 2 else CUP)


def build(w):
    horse(w)
    cup(w)
    cafe(w)
    B.first(w, "eye", "nostril", "ear", "bridle", "head", "mane", "neck", "tea", "cup", "handle", "saucer", "steam", "sugar", "frame", "counter", "panel", "curtain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(620, 380, 1140).tolist(), "target": at(440, 340, 300).tolist(), "fov": 84},
    "mane": {"pos": at(-820, 620, 640).tolist(), "target": at(-460, 480, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Swallow", "Charge"), ("Bee", "Space"))]
HIVES = []
