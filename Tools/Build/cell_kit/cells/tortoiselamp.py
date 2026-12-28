"""A tortoise under a lamp, and the core's the bulb.

He's had one leg out since about ten o'clock.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoiselamp"
SEED = 1662
NAME = "He Has Been Under There Since February"
DESCRIPTION = "He was their granddad's. He's in the will. He was somebody else's before that, he's got a hole drilled in the edge of him where there used to be a string. And he had a box with straw in, in the airing cupboard, and they'd write his name on it, and he's come out of that in February and he's not been right, so he's got a lamp. He's got a thing with sand in on top of the freezer. And he's just had a leg out. And then a bit later on you look and there's the other one. He's got his neck out. It goes on for ages. He's got his eyes shut, he's put his chin on a brick. There's a lettuce and he's had one bite out of it, a perfect bite, like a biscuit. He's a hundred and four. He saw two wars from under the same bush. He got out in 1976, they had the police out. He'd got as far as next door. They've done his birthday, they put a candle on a tomato. And she turns it off at night, and she says goodnight, and he goes, click."
SUBJECT = "pet tortoise basking under a heat lamp, tortoise hibernation in a straw box"
PARTS = {"nucleus": "Onlyaminute", "membrane": "Itwasallverynice", "cytoplasm": ("Leaf", "even"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "a living tortoise, and a sixty watt bulb",
    "today": "whoever has to put him in the will",
    "needs": "on top of a freezer, in the afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
SAND, LAMP, TORTOISE = W.TEAMS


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
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.12, 13, k * 0.12), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.12, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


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
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.12, 17, k * 0.12), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def tortoise(w):
    c = at(60, -800, 330); A = np.array([470, 330, 330])
    for i, d in enumerate(W.fibonacci(560)):                               # he was somebody else's before that
        g = np.array([d @ X, d @ Y, d @ Z])
        if g[1] < 0.02:
            continue
        p = c + at(*(g * A)); n = W.unit(at(*(g / A))); h = math.atan2(g[2], g[0]); k = math.acos(min(1, g[1])); e = min(abs(math.sin(3 * h + (0.5 if k > 0.8 else 0))) * k, abs(k - 0.42), abs(k - 0.98)); w.part = "shell"
        if 500 < np.linalg.norm(p) < 1108:
            w.plate(p + n * (12 if e < 0.12 else 0), n, W.unit(np.cross(n, Z) + X * 0.01), (46, 20, 46), W.BLUE if e < 0.12 else TORTOISE)
    for i in range(40):
        a = i / 40 * math.tau; p = c + at(498 * math.cos(a), -6, 356 * math.sin(a)); w.part = "rim"
        if np.linalg.norm(p) < 1112:
            w.plate(p, W.unit(at(math.cos(a), 0.5, math.sin(a))), Y, (62, 26, 54), W.BLUE if i % 4 == 0 else LAMP)
    N = curve([at(-380, -760, 420), at(-560, -650, 450), at(-690, -540, 450)], 800, 1100, 20); tube_(w, N, [(0, 92), (1, 66)], "neck", 30, 16, lambda t, f, i, q: W.BLUE if i % 3 == 2 else TORTOISE, Z)   # it goes on for ages
    c2 = at(-740, -470, 470); f = W.unit(at(-0.78, 0.18, 0.6)); s, u = hd(w, c2, f, (90, 82, 122), 150, (31, 17, 31), lambda i, d: W.BLUE if i % 12 == 0 else TORTOISE)
    for m in (-1, 1):
        eye_(w, c2 + s * m * 78 + u * 24 + f * 40, W.unit(s * m + f * 0.4), u, 40, LAMP); w.part = "mouth"; rd(w, [c2 + f * (122 - 22 * k) + s * m * (18 + 21 * k) - u * 30 for k in range(4)], 14, 16, 25, LAMP)
    for x0, x1, z1 in ((-250, -480, 700), (330, 560, 640), (470, 760, 200)):    # and he's just had a leg out
        L = curve([at(x0, -830, 560 if z1 > 300 else 250), at((x0 + x1) / 2, -830, (560 + z1) / 2 + 20), at(x1, -850, z1)], 800, 1100, 20); tube_(w, L, [(0, 92), (1, 76)], "leg", 32, 16, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else TORTOISE, Y); w.part = "claw"; d = W.unit(L[-1] - L[-3])
        for g in (-1, 0, 1):
            rd(w, [L[-1] + d * (40 + 20 * k) + np.cross(d, Y) * 38 * g - Y * 8 * k for k in range(3)], 26, 24, 24, W.BLUE)


def lamp(w):
    for j in range(9):                                                     # so he's got a lamp
        t = j / 8; r = 170 + 480 * t ** 0.62; y = 950 - 560 * t; n = int(14 + 26 * t)
        for i in range(n):
            a = (i + 0.5 * (j % 2)) / n * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.part = "shade"
            p = o * r + Y * y
            if np.linalg.norm(p) < 1112:
                w.plate(p, W.unit(o * 0.75 + Y * 0.6), W.unit(o * 0.6 - Y * 0.75), (math.tau * r / n * 0.88, 20, 72), W.BLUE if j == 8 or i % 7 == 0 else LAMP)
    F = curve([at(0, 1010, 0), at(260, 1020, -90), at(560, 880, -170), at(820, 600, -190), at(930, 200, -160), at(880, -200, -200), at(820, -560, -260)], 900, 1095, 28); w.part = "flex"; w.rod(list(F), 40, 40, 28, lambda i, *_: W.BLUE if i % 3 == 0 else LAMP); w.part = "cap"; rd(w, [at(0, 960 + 26 * k, 0) for k in range(4)], 170, 170, 26, lambda i, *_: W.BLUE if i == 2 else LAMP)


def sand(w):
    for i in range(520):
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 520); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -900 + 16 * math.sin(x / 70 + z / 110) - 0.00001 * r * r, z); w.part = "sand"
        if np.linalg.norm(p) < 1106:
            w.plate(p, W.unit(Y + X * 0.2 * math.cos(x / 70 + z / 110)), X, (62, 26, 62), W.BLUE if i % 9 == 0 else SAND)
    for q in range(3):                                                     # he's put his chin on a brick
        w.part = "brick"; rd(w, [at(-860 + 66 * k, -640 - 74 * q, 440) for k in range(4)], 66, 110, 60, lambda k, *_: W.BLUE if (k + q) % 3 == 0 else SAND)
    for i in range(110):                                                   # there's a lettuce
        a = i * W.GOLDEN; r = 190 * math.sqrt((i + 0.5) / 110); g = at(r * math.cos(a), 0, r * math.sin(a)); p = at(-560, -690, 0) + g + Y * (0.0042 * r * r + 18 * math.sin(7 * a)) ; w.part = "lettuce"
        if 520 < np.linalg.norm(p) < 1104 and not np.linalg.norm(g - at(-150, 0, 100)) < 74:
            w.plate(p, W.unit(Y - g / 260), X, (38, 26, 38), W.BLUE if abs(g @ X) < 20 else SAND)
    for m, x in ((-1, -960), (1, 960)):
        for j in range(12):
            for k in range(8):
                p = at(x + 0.0, -480 + 84 * j, -430 + 84 * k); w.part = "glass"
                if np.linalg.norm(p) < 1100 and (j in (0, 11) or k in (0, 7) or (j * 3 + k) % 5 == 0):
                    w.plate(p, X, Y, (78, 26, 78), W.BLUE if j in (0, 11) else SAND)


def build(w):
    tortoise(w)
    lamp(w)
    sand(w)
    B.first(w, "eye", "mouth", "claw", "head", "neck", "rim", "leg", "shell", "cap", "flex", "shade", "lettuce", "brick", "glass", "sand")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(-820, -330, 1040).tolist(), "target": at(-420, -660, 400).tolist(), "fov": 82},
    "lamp": {"pos": at(420, 560, 1080).tolist(), "target": at(0, 560, 0).tolist(), "fov": 90},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "FanAloe", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Moth", "Time"), ("Bee", "Charge"), ("Butterfly", "Space"))]
HIVES = []
