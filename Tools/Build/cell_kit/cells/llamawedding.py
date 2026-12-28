"""A llama in a top hat and a bow tie, and the core is the knot in the tie.

He's been asked to a wedding. He's been told not to spit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "llamawedding"
SEED = 1604
NAME = "He Is With the Bride"
DESCRIPTION = "She said when she was six that if they ever made her have a wedding then she'd have a llama at it. And everybody laughed. Well, he's been brushed. He's had his feet done. He's got a hat, it stays on with elastic, and he's got a tie that's bigger than he's used to, and he's standing in the second row next to an auntie. He's very good. He looks like he's been to a lot of them. He's got the face for it, he looks at everybody as if they've come in the wrong shoes. There's a man goes up to do the reading and he looks at him the whole way through. And you're meant to stand up and he's already up. And he only hummed the once, in the quiet bit, they do hum, it's when they're not sure about something. Nobody else had said anything. They had the photographs and he's in all of them, he's the only one with his eyes open. And he ate the flowers off the end of the pew, but he waited until they'd gone past."
SUBJECT = "Llama in a top hat and bow tie as a guest at a wedding, confetti, carnation."
PARTS = {"nucleus": "Onehumportwo", "membrane": "Departmentstore", "cytoplasm": ("Highpasture", "heart"), "sky": "Dawn"}
ORIGIN = {
    "maker": "a living llama, and a bride who meant it",
    "today": "an auntie in the second row",
    "needs": "a hotel garden, on a Saturday in May",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
TIE, HAT, LLAMA = W.TEAMS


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


def llama(w):
    for j in range(5):                                                     # a woolly neck, and he's behind the tie
        pass
    P = curve([at(0, 500, -120), at(0, 570, -40), at(0, 650, 20)], 510, 700, 20); tube_(w, P, [(0, 178), (1, 150)], "neck", 34, 8, lambda t, f, i, q: W.BLUE if i % 5 == 4 else LLAMA, Z)
    c = at(0, 660, 150); f = W.unit(at(0.66, -0.08, 0.75)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (172, 176, 160), 420, (32, 8, 32), lambda i, d: W.BLUE if i % 13 == 0 else LLAMA)
    w.part = "muzzle"; w.rod([c + f * (146 + 25 * i) - u * (44 + 3 * i) for i in range(8)], 112, 104, 23, lambda i, *_: W.BLUE if i == 7 else LLAMA, taper=lambda t: 1.15 - 0.25 * t); e = c + f * 336 - u * 60
    for m in (-1, 1):
        w.part = "nostril"; w.plate(e + s * m * 27 + u * 26, W.unit(f + s * m * 0.4), u, (18, 16, 32), HAT); o = W.unit(s * m * 0.80 + f * 0.62 + u * 0.10); eye_(w, c + o * 182, o, u, 78, HAT); w.part = "lash"; rd(w, [c + o * 200 + u * (44 + 2 * i) + f * (24 - 22 * i) for i in range(3)], 14, 40, 22, LLAMA); w.part = "ear"; rd(w, [c + s * m * (166 + 26 * i - 2.4 * i * i) + u * (86 + 34 * i) for i in range(9)], 76, 24, 29, lambda i, *_: W.BLUE if i in (2, 3, 4) else LLAMA, normal=f, taper=lambda t: 0.75 + 0.6 * math.sin(math.pi * t) - 0.25 * t)
    w.part = "mouth"; w.rod([e + s * 17 * i + f * 8 - u * (22 - 1.2 * i * i) for i in range(-2, 3)], 12, 18, 17, HAT)
    for i, d in enumerate(W.fibonacci(760)):                               # and he's been brushed
        p = at(0, -640, -90) + at(*(d * np.array([680, 400, 400]))); w.part = "wool"
        if 520 < np.linalg.norm(p) < 1100 and d[1] > -0.5:
            o = W.unit(at(*(d / np.array([680, 400, 400])))); w.plate(p + o * 10 * (i % 3), o, Y if abs(o @ Y) < 0.9 else X, (56, 8, 56), W.BLUE if i % 8 == 0 else LLAMA)


def tie(w):
    for m in (-1, 1):                                                      # it's bigger than he's used to
        for i in range(9):
            x = 450 + 58 * i; H = 100 + 32 * i - (30 if i == 8 else 0); D = 40 + 120 * math.sin(math.pi * min(1, (i + 1) / 9.5))
            n = max(4, int(2 * H / 58))
            for z in (-1, 1):
                for j in range(n):
                    y = -H + 2 * H * (j + 0.5) / n; b = D * math.sqrt(max(0.0, 1 - (y / (H * 1.05)) ** 2)); p = at(x * m, y - 14, 60 + z * b); w.part = "bow"
                    if 480 < np.linalg.norm(p) < 1118:
                        w.plate(p, W.unit(Z * z + X * m * -0.15), Y, (54, 15, 2 * H / n * 0.88), W.BLUE if (j + (i > 4)) % 3 == 0 else TIE)
        for q in range(3):                                                 # the creases, where it goes into the knot
            w.part = "crease"; rd(w, [at((436 + 34 * i) * m, (q - 1) * (40 + 15 * i) - 14, 190 + 6 * i) for i in range(7)], 16, 18, 33, W.BLUE)
    for i in range(26):                                                    # and round the knot
        a = i / 26 * math.tau
        for z in (-60, 60):
            if abs(math.cos(a)) < 0.92:
                w.part = "knot"; w.plate(ring(a, 480, z), ring(a, 1), Z, (100, 18, 100), W.BLUE if i % 5 == 0 else TIE)


def hat(w):
    c = at(0, 840, 110); w.part = "hat"
    for r, y, k, h in ((206, 0, 24, 0), (162, 2, 18, 0)):
        for i in range(k):
            a = i / k * math.tau; o = at(math.cos(a), 0, math.sin(a)); w.plate(c + o * r + Y * (y + 0.0006 * (o @ X * r) ** 2), W.unit(Y - X * (o @ X) * 0.25), o, (math.tau * r / k * 0.88, 34, 46), W.BLUE if r > 170 and i % 2 else HAT)
    for j in range(5):
        r = 128 + 5 * j
        for i in range(19):
            a = i / 19 * math.tau; o = at(math.cos(a), 0, math.sin(a)); p = c + o * r + Y * (34 + 44 * j)
            if np.linalg.norm(p) < 1122:
                w.plate(p, o, Y, (math.tau * r / 19 * 0.88, 40, 40), W.BLUE if j == 0 else HAT)
    p = at(300, -520, 300); w.part = "carnation"                           # a flower, he ate the rest
    for i in range(18):
        a = i * W.GOLDEN; r = 17 * math.sqrt(i); w.plate(p + X * r * math.cos(a) + Y * r * math.sin(a) + Z * (40 - r * 0.4), W.unit(Z + X * math.cos(a) * 0.6 + Y * math.sin(a) * 0.6), Y, (32, 14, 32), W.BLUE if i % 4 == 0 else HAT)
    for i in range(70):                                                    # confetti
        a = i * W.GOLDEN; r = 560 + 420 * ((i * 0.7549) % 1); p = ring(a, r, -330 + 560 * ((i * 0.5698) % 1)); w.part = "confetti"
        if 520 < np.linalg.norm(p) < 1100 and abs(p @ Y) > 330:
            w.plate(p, W.unit(at(math.sin(i), math.cos(i), 0.7)), Y, (30, 14, 30), (W.BLUE, TIE, HAT)[i % 3])


def build(w):
    llama(w)
    hat(w)
    tie(w)
    B.first(w, "nostril", "mouth", "eye", "lash", "muzzle", "ear", "head", "hat", "neck", "carnation", "crease", "knot", "bow", "wool", "confetti")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(140, 720, 1160).tolist(), "target": at(0, 720, 160).tolist(), "fov": 78},
    "tie": {"pos": at(760, -120, 900).tolist(), "target": at(420, 0, 60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Tulip", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Snowdrop", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Bee", "Mass"), ("Butterfly", "Time"), ("Swallow", "Charge"), ("Mouse", "Space"))]
HIVES = []
