"""A squirrel on top of the electricity, with the core for the coil, and it's put its foot on the other bit.

That's everybody's lights.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "squirrelpower"
SEED = 1653
NAME = "It Was Fine Until It Touched the Other One"
DESCRIPTION = "There's a big room, it's in New York, it's the money. There's four hundred people shouting. There's screens all the way up the wall. And it goes off. All of it, it just goes hmmmm and it stops. And it's very quiet, and there's a man stood there with a phone in each hand. They thought it was the Russians. They got the generals up. Somebody'd got a map out. And forty miles off there's a field with a fence round it, it's got a sign with a man falling over, and there's a chap from the electricity in a van. And he's looked up. And there's a tail. It'd got an acorn. It'd sat on the one side of it, and that's all right, you can sit there all day, and it had thought it might just pop across. It was an hour and twenty two minutes. They lost twenty million shares. And they did it again, seven years on, it was a different squirrel. There's a man keeps a list. He says it's the Russians none, squirrels eight hundred and seventy nine."
SUBJECT = "A living grey squirrel short circuiting an electricity substation transformer and stopping the stock exchange."
PARTS = {"nucleus": "Winchman", "membrane": "Hydrodam", "cytoplasm": ("Wheredidiputit", "even"), "sky": "Edge"}
ORIGIN = {
    "maker": "a living grey squirrel, and a fence",
    "today": "a man from the electricity",
    "needs": "a substation in Trumbull, Connecticut, at two minutes to eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POWER, SPARK, SQUIRREL = W.TEAMS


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
    P = curve([at(430, 560, 130), at(300, 720, 150), at(60, 800, 170), at(-170, 780, 200)], 690, 880, 21); tube_(w, P, [(0, 150), (0.3, 172), (0.75, 126), (1, 96)], "squirrel", 38, 17, lambda t, f, i, q: W.BLUE if i % 7 == 6 else SQUIRREL, Z)
    c = at(-350, 780, 300); f = W.unit(at(-0.78, -0.24, 0.58)); s, u = hd(w, c, f, (116, 108, 134), 210, (33, 17, 33), lambda i, d: W.BLUE if d[1] < -0.45 else SQUIRREL); w.part = "snout"; w.rod([c + f * (124 + 19 * i) - u * (18 + 3 * i) for i in range(4)], 84, 70, 19, lambda i, *_: SPARK if i == 3 else W.BLUE if i == 0 else SQUIRREL, taper=lambda t: 1.15 - 0.6 * t)
    for m in (-1, 1):
        eye_(w, c + s * m * 92 + u * 30 + f * 50, W.unit(s * m + f * 0.4), u, 52, SPARK); w.part = "ear"; rd(w, [hold(c + s * m * (56 + 8 * i) + u * (92 + 23 * i) - f * 30, 500, 1122) for i in range(5)], 58, 20, 23, lambda i, *_: W.BLUE if i == 1 else SQUIRREL, normal=f, taper=lambda t: 1.15 - 0.8 * t); w.part = "whisker"
        for q in range(2):
            rd(w, [hold(c + f * (150 - 6 * i) + s * m * (44 + 22 * i) + u * (-20 + (2 * q - 1) * 7 * i), 500, 1125) for i in range(5)], 8, 8, 22, W.BLUE)
        A = curve([at(-150, 700, 220 + 50 * m), at(-360, 560, 260 + 60 * m), at(-560, 480 - 60 * m, 280 + 60 * m), at(-690 - 20 * m, 420 - 70 * m, 260 + 60 * m)], 600, 900, 21); w.part = "arm"; w.rod(list(A), 62, 56, 21, lambda i, *_: W.BLUE if i > len(A) - 4 else SQUIRREL, taper=lambda t: 1.35 - 0.5 * t)
        H = curve([at(400, 560, 180 + 80 * m), at(540, 420, 230 + 90 * m), at(500, 330, 300 + 80 * m), at(620, 260, 300 + 80 * m)], 560, 860, 21); w.part = "leg"; w.rod(list(H), 100, 84, 21, lambda i, *_: W.BLUE if i > len(H) - 4 else SQUIRREL, taper=lambda t: 1.35 - 0.65 * t)
    T = curve([at(520, 600, 90), at(720, 640, 60), at(860, 480, 40), at(860, 200, 40), at(960, -40, 40), at(1000, -200, 30)], 700, 1060, 22)
    for i, p in enumerate(T):                                              # and there's a tail
        t = i / (len(T) - 1); d = W.unit(T[min(i + 1, len(T) - 1)] - T[max(i - 1, 0)]); g = np.cross(Z, d); K = 60 + 110 * math.sin(math.pi * min(1, 0.12 + 0.80 * t))
        for m in (-1, 1):
            for j in range(3):
                q = p + g * m * K * (0.16 + 0.31 * j) + d * 22 * j; w.part = "tail"
                if 490 < np.linalg.norm(q) < 1115:
                    w.plate(q, W.unit(Z + g * m * 0.3 * j), W.unit(g * m + d), (21, 20, K * 0.36), W.BLUE if j == 2 and i % 2 else SQUIRREL)


def power(w):
    for x, y0, n in ((-720, 330, 10), (690, 180, 9), (-280, -540, 5), (280, -540, 5)):   # you can sit there all day
        for k in range(n):
            y = y0 - 78 * k
            for r, m, th, C in ((96, 13, 14, POWER), (50, 7, 34, W.BLUE)):
                for i in range(m):
                    a = i / m * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = at(x, y - (16 if r > 60 else -16), 260 if abs(x) > 400 else 420) + o * r; w.part = "insulator"
                    if 490 < np.linalg.norm(p) < 1108:
                        w.plate(p, W.unit(Y + o * 0.5) if r > 60 else o, o if r > 60 else Y, (math.tau * r / m * 0.84, th, 52 if r > 60 else 34), C)
    for r, z in ((560, -330), (600, -250), (560, 60 - 230)):               # the coil of it
        n = 44
        for i in range(n):
            a = i / n * math.tau; w.part = "coil"; w.plate(ring(a, r, z), ring(a, 1), Z, (math.tau * r / n * 0.86, 30, 62), W.BLUE if i % 4 == 0 else SPARK)
    for q, (a0, a1, z) in enumerate(((160, 262, 330), (278, 385, 330), (190, 350, 470), (150, 30, 440))):   # and it had thought it might just pop across
        n = 17; Q = []
        for i in range(n):
            t = i / (n - 1); a = math.radians(a0 + (a1 - a0) * t); Q.append(ring(a, (650 if q < 2 else 560 if q == 2 else 570) + (62 if i % 2 else -36) * (1 if i % 4 < 2 else 0.6), z + 24 * math.sin(3 * i)))
        w.part = "bolt"
        for i in range(n - 1):
            d = Q[i + 1] - Q[i]; m1 = (Q[i] + Q[i + 1]) / 2
            if q < 3 and 488 < np.linalg.norm(m1) < 1108:
                w.plate(m1, Z, W.unit(d), (62, 60, np.linalg.norm(d) * 0.94), SPARK if i % 3 else W.BLUE)
    for m in (-1, 1):
        for q in range(9):                                                 # crack
            a = math.radians(200 + 0 * q) if False else q / 9 * math.tau; c = at(-745 if m < 0 else 660, 400 if m < 0 else 260, 330); w.part = "flash"; rd(w, [hold(c + ring(a, 66 + 25 * k), 500, 1118) for k in range(3 + q % 2 * 2)], 36, 34, 24, SPARK, taper=lambda t: 1.3 - t)
        for j in range(3):
            W1 = curve([at(m * 1020, 330 + 90 * j, -330 + 60 * j), at(m * 780, 230 + 80 * j, -380), at(m * 420, 260 + 90 * j, -500), at(0, 300 + 90 * j, -600)], 560, 1090, 44); w.part = "wire"; w.rod(list(W1), 17, 17, 44, W.BLUE)
    for i in range(-11, 12):
        for j in range(-5, 11):
            p = at(80 * i, -830, 80 * j)
            if np.linalg.norm(p) < 1104:
                w.part = "gravel"; w.plate(p + Y * 12 * math.sin(3 * i + 5 * j), W.unit(Y + ring(i * 2.0 + j, 0.3)), X, (70, 9, 70), W.BLUE if (i * j) % 4 == 0 else POWER)
    h, s = man_(w, at(-560, -800, 480), 210, W.unit(at(0.4, 0.7, -0.3)), SPARK, SQUIRREL, "man")


def build(w):
    squirrel(w)
    power(w)
    B.first(w, "eye", "whisker", "snout", "ear", "head", "arm", "leg", "squirrel", "tail", "bolt", "flash", "insulator", "manface", "man", "coil", "wire", "gravel")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-560, 800, 1200).tolist(), "target": at(-260, 720, 240).tolist(), "fov": 80},
    "tail": {"pos": at(900, 360, 1060).tolist(), "target": at(700, 280, 120).tolist(), "fov": 88},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Thistle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Moth", "Mass"), ("Beetle", "Time"), ("Hedgehog", "Charge"), ("Swallow", "Space"))]
HIVES = []
