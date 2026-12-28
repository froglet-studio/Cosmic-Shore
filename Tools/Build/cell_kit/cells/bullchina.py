"""A bull standing over the core in the middle of a china shop with a teacup on one horn, and shelves of plates all round.

It's not broken a thing. It's holding its breath.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "bullchina"
SEED = 1570
NAME = "It Is Holding Its Breath"
DESCRIPTION = "Everybody says it. And somebody thought, well, has anybody ever tried. So they put up some shelves in a field and they put plates on them, and jugs, and they let the bull in, and they all stood back with their fingers in their ears. And it went in between them. It went down the first row and round the end, and it lifted its feet up. It pulled its tummy in. It had a look at a gravy boat. They got four bulls, and they had them trotting, and there wasn't a cup went over. They're very careful. They've got eyes on the sides, they know just how wide they are, it's people who don't. It's got a teacup on its horn, that's not its fault, that was hanging up. It's got one more shelf to get past. It's come over very hot. There's a little bell on the door, and somebody's just about to come in."
SUBJECT = "A bull in a china shop, the proverb, a bull walking carefully between shelves of plates without breaking anything, teacup on horn."
PARTS = {"nucleus": "Heisgoodatthis", "membrane": "Departmentstore", "cytoplasm": ("Sherd", "even"), "sky": "Shecomesdowneventually"}
ORIGIN = {
    "maker": "a living bull, and a lot of plates",
    "today": "somebody who's heard what people say",
    "needs": "a china shop, about five to nine",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLOOR, CHINA, BULL = W.TEAMS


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


def bull(w):
    P = curve([at(-590, 440, 0), at(-390, 620, 0), at(-40, 690, 0), at(280, 720, 0), at(480, 600, 50)], 620, 800, 21); tube_(w, P, [(0, 120), (0.25, 164), (0.6, 192), (0.82, 214), (1, 132)], "bull", 40, 7, lambda t, f, i, q: W.BLUE if i % 6 == 5 else BULL, Y)
    c = at(610, 470, 290); f = W.unit(at(0.36, -0.46, 0.81)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (142, 128, 158), 270, (32, 15, 32), lambda i, d: W.BLUE if i % 14 == 0 else BULL)
    w.part = "muzzle"; w.rod([c + f * (144 + 22 * i) - u * (12 + 5 * i) for i in range(5)], 132, 104, 22, lambda i, *_: W.BLUE if i == 1 else CHINA if i > 2 else BULL, taper=lambda t: 1.05 - 0.15 * t)
    for a in range(11):                                                    # a ring in its nose
        e = a / 11 * math.tau; w.part = "ring"; w.plate(c + f * 262 - u * 76 + (s * math.cos(e) + u * math.sin(e)) * 40, f, s * -math.sin(e) + u * math.cos(e), (13, 15, 20), W.BLUE)
    for m in (-1, 1):
        o = W.unit(s * m * 0.80 + u * 0.28 + f * 0.52); w.part = "eye"; w.plate(c + o * 154, o, u, (48, 22, 42), CHINA); w.plate(c + o * 176, o, u, (22, 17, 22), W.BLUE); w.part = "horn"; H = [c + s * m * (110 + 30 * i - 1.8 * i * i) + u * (92 + 3.4 * i * i) + f * 5 * i for i in range(8)]; rd(w, H, 46, 44, 31, lambda i, *_: W.BLUE if i > 5 else CHINA, taper=lambda t: 1.3 - 0.9 * t)
        w.part = "ear"; rd(w, [c + s * m * (138 + 24 * i) + u * (22 - 12 * i) - f * 36 for i in range(5)], 72, 18, 24, lambda i, *_: W.BLUE if i == 4 else BULL, normal=f, taper=lambda t: 0.7 + 0.8 * math.sin(math.pi * t))
        for x0, x1, sh in ((340, 520, 0), (-460, -610, 40)):               # it lifted its feet up
            lift = 130 if m > 0 and x0 > 0 else 0; A = curve([at(x0, 500, 120 * m), at(x1, 230, 170 * m), at(x1 + 20 + lift * 0.6, -80 + lift, 180 * m), at(x1, -400 + lift, 190 * m), at(x1, -610 + lift * 1.4, 190 * m)], 520, 900, 21); tube_(w, A, [(0, 128), (0.3, 88), (0.5, 60), (0.9, 48), (1, 66)], "leg", 29, 7, lambda t, f1, i, q: CHINA if t > 0.94 else W.BLUE if i % 6 == 5 else BULL, X)
        if m > 0:
            tip = H[6] + u * 6; cup(w, tip - u * 60 + s * 16, u, 46)
    w.part = "tail"; rd(w, [at(-640 - 9 * i + 1.2 * i * i, 470 - 34 * i, -30) for i in range(12)], 28, 26, 34, lambda i, *_: W.BLUE if i > 9 else BULL)


def cup(w, c, u, k):
    s = W.unit(np.cross(u, Z)); g = np.cross(s, u)
    for j in range(3):
        r = k * (0.62 + 0.24 * j)
        for i in range(10):
            e = i / 10 * math.tau; o = s * math.cos(e) + g * math.sin(e); p = c + o * r + u * k * 0.45 * j; w.part = "cup"
            if 484 < np.linalg.norm(p) < 1125:
                w.plate(p, W.unit(o - u * 0.4), u, (math.tau * r / 10 * 0.84, 12, k * 0.40), W.BLUE if j == 1 and i % 2 else CHINA)


def plate_(w, c, n, r, q):
    g = W.unit(np.cross(n, Y + X * 0.01)); h = np.cross(g, n)
    for rr, m, col in ((0.86, 14, CHINA), (0.52, 9, W.BLUE if q % 3 else CHINA), (0.18, 4, CHINA)):
        for i in range(m):
            e = i / m * math.tau; o = g * math.cos(e) + h * math.sin(e); w.part = "china"; w.plate(c + o * r * rr + n * 10 * rr, W.unit(n - o * 0.25 * rr), o, (math.tau * r * rr / m * 0.86, 13, r * 0.27), W.BLUE if rr > 0.8 and i % 2 == q % 2 else col)


def shop(w):
    q = 0
    for a0 in range(10):                                                   # down the first row and round the end
        a = math.radians(2 + 11.6 * a0 if a0 < 5 else 131.6 + 11.6 * (a0 - 5)); o = at(math.cos(a), 0, math.sin(a))
        for y in (-420, -150, 120, 380):
            R = math.sqrt(max(0, 1010 ** 2 - y * y)); c = o * R + Y * y; q += 1; plate_(w, c - o * 14 + Y * 104, -o, 88, q); w.part = "shelf"; w.rod([c + at(-math.sin(a), 0, math.cos(a)) * 52 * j * R / 1010 for j in (-1.5, -0.5, 0.5, 1.5)], 64, 16, 50 * R / 1010, W.BLUE if a0 % 4 == 0 else FLOOR, normal=Y)
    for i in range(-10, 11):
        for j in range(-10, 11):
            p = at(92 * i, -700, 92 * j); w.part = "floor"
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y, X, (84, 13, 84), W.BLUE if (i + j) % 2 == 0 else FLOOR)
    for i, (x, z) in enumerate(((-60, 640), (210, 560), (-330, 500), (420, 700), (60, 800))):
        cup(w, at(x, -660, z), Y, 66)


def build(w):
    bull(w)
    shop(w)
    B.first(w, "eye", "ring", "horn", "cup", "ear", "muzzle", "head", "leg", "bull", "tail", "china", "shelf", "floor")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(760, 460, 1110).tolist(), "target": at(600, 470, 280).tolist(), "fov": 82},
    "shelves": {"pos": at(-160, 200, 1080).tolist(), "target": at(-900, 0, 380).tolist(), "fov": 100},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
