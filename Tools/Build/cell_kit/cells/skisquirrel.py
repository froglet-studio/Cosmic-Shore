"""A squirrel on water skis holding on to a rope, with its tail out over the core, and a very small boat in front.

It's a paddling pool. It's got a life jacket on.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "skisquirrel"
SEED = 1592
NAME = "There Have Been Nine Twiggys"
DESCRIPTION = "They found it after a storm. It'd come down out of a tree, it was a baby, and this couple in Florida had it in the kitchen. And he'd bought their little girl a remote control boat. So he's got a boat, and he's got a squirrel, and he's a man who runs a roller rink. Well, you can see how it happened. He made it two skis out of foam. He put it in the pool, and he went very slowly, and it held on. It leaned back. It looked like it'd been waiting for somebody to ask. And it went on the television, and then it went round the boat shows, and that's forty-five years. There's been nine of them. They're all called Twiggy. She does it now, he drowned, he went in after somebody. So they've all got a little life jacket on and she tells the children, you see, she's wearing hers. It goes round twice and it lets go of the rope, and it swims to her and gets up on her shoulder, and it has a pecan."
SUBJECT = "Twiggy the water-skiing squirrel, grey squirrel on tiny water skis behind a remote control boat in a pool."
PARTS = {"nucleus": "Bendyourknees", "membrane": "Fishingvillage", "cytoplasm": ("Freshpowder", "streams"), "sky": "Nutgatherers"}
ORIGIN = {
    "maker": "a living squirrel, and a remote control boat",
    "today": "somebody who was waiting to be asked",
    "needs": "a paddling pool at a boat show in Florida",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
POOL, JACKET, SQUIRREL = W.TEAMS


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


def squirrel(w):
    P = curve([at(640, -330, 60), at(690, -160, 110), at(660, 60, 170), at(600, 210, 210)], 620, 790, 20); tube_(w, P, [(0, 128), (0.35, 158), (0.75, 132), (1, 94)], "squirrel", 32, 12, lambda t, f, i, q: (W.BLUE if i % 3 == 1 else JACKET) if 0.36 < t < 0.88 else W.BLUE if i % 6 == 5 else SQUIRREL, X)
    c = at(530, 370, 300); f = W.unit(at(-0.42, -0.04, 0.90)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (136, 126, 150), 250, (31, 14, 31), lambda i, d: W.BLUE if i % 14 == 0 or d[1] < -0.6 else SQUIRREL); w.part = "nose"; w.rod([c + f * (138 + 18 * i) - u * (18 + 3 * i) for i in range(4)], 80, 66, 18, lambda i, *_: JACKET if i == 3 else SQUIRREL, taper=lambda t: 1.15 - 0.5 * t)
    for m in (-1, 1):
        o = W.unit(s * m * 0.74 + u * 0.28 + f * 0.60); eye_(w, c + o * 144, o, u, 52, JACKET); w.part = "ear"; rd(w, [c + s * m * (70 + 5 * i) + u * (116 + 24 * i) - f * 20 for i in range(5)], 58, 18, 24, lambda i, *_: W.BLUE if i == 4 else SQUIRREL, normal=f, taper=lambda t: 1.25 - 0.9 * t)
        A = curve([at(610, 120, 220 + 90 * m), at(430, 20, 380 + 80 * m), at(290, 60, 500 + 40 * m)], 560, 900, 20); w.part = "arm"; w.rod(list(A), 58, 50, 20, lambda i, *_: W.BLUE if i > len(A) - 3 else SQUIRREL)
        L = curve([at(650, -350, 90 + 100 * m), at(500, -430, 150 + 130 * m), at(520, -570, 160 + 150 * m)], 560, 900, 20); w.part = "leg"; w.rod(list(L), 78, 70, 20, lambda i, *_: W.BLUE if i > len(L) - 3 else SQUIRREL)
        w.part = "ski"; rd(w, [at(830 - 66 * i, -620 + (0 if i < 9 else 9 * (i - 8) ** 2), 170 + 160 * m) for i in range(13)], 92, 30, 62, lambda i, *_: W.BLUE if i % 4 == 0 else JACKET, normal=Y)
    T = curve([at(660, -330, -60), at(860, -60, -120), at(830, 380, -100), at(560, 700, -40), at(160, 790, 20), at(-160, 730, 60)], 620, 960, 24); L = len(T); w.part = "tailbone"; w.rod(list(T), 60, 56, 24, lambda i, *_: W.BLUE if i % 6 == 5 else SQUIRREL)
    for i in range(3, L - 1):                                              # its tail out behind
        t = i / (L - 1); d = W.unit(T[i + 1] - T[i - 1]); g = W.unit(np.cross(d, Z)); n = 1 + int(4.6 * math.sin(math.pi * min(1, 0.12 + 0.84 * t)) ** 0.8)
        for m in (-1, 1):
            for k in range(1, n + 1):
                p = T[i] + g * m * (22 + 32 * k) + d * 12 * k; w.part = "brush"
                if 492 < np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(Z + g * m * 0.2), W.unit(g * m + d * 0.4), (21, 13, 33), W.BLUE if k == n else SQUIRREL)


def boat(w):
    c = at(-640, -500, 420); f = -X; s = Z
    for i in range(-5, 7):
        t = max(0, i) / 6.5; hw = 120 * (1 - t ** 2.2) + 8
        for j in range(4):
            for m in (-1, 1):
                p = c + f * 46 * i + s * m * hw * (0.62 + 0.13 * j) + Y * (-90 + 36 * j + 26 * t * t); w.part = "hull"
                if np.linalg.norm(p) < 1120:
                    w.plate(p, W.unit(s * m - Y * 0.4), f, (34, 18, 43), W.BLUE if j == 2 else JACKET)
        if i < 5:
            w.part = "deck"; w.plate(c + f * 46 * i + Y * 34, Y, f, (hw * 1.4, 16, 42), JACKET)
    w.part = "screen"; rd(w, [c + f * 60 + s * (-70 + 28 * i) + Y * 80 for i in range(6)], 70, 16, 26, W.BLUE, normal=f); w.part = "aerial"; rd(w, [c - f * 150 + Y * (60 + 34 * i) for i in range(8)], 13, 13, 32, lambda i, *_: W.BLUE if i == 7 else JACKET)
    a, b = at(270, 60, 500), c - f * 230 + Y * 40; w.part = "rope"; rd(w, [a + (b - a) * i / 16 - Y * 30 * math.sin(math.pi * i / 16) for i in range(17)], 15, 15, 42, W.BLUE); w.part = "bar"; rd(w, [at(280, 60, 500 + 26 * i) for i in range(-3, 4)], 24, 24, 25, JACKET)
    for q, (x, z, sg) in enumerate(((-300, 330, 1), (-300, 560, -1), (900, 60, 1), (900, 330, -1))):
        for i in range(12):
            d = W.unit(at(0.7 + 0.03 * i, 0.55 - 0.03 * i, -sg * 0.5)); w.part = "spray"; w.plate(hold(at(x, -590, z) + d * (20 + 17 * i) + Y * 9 * math.sin(i * 2.0), 484, 1090), Z, d, (15, 15, 24), W.BLUE)


def pool(w):
    for k in range(11):
        r = 60 + 84 * k; n = max(6, int(math.tau * r / 90))
        for i in range(n):
            a = (i + 0.4 * k) / n * math.tau; p = at(r * math.cos(a), -720 + 10 * math.sin(4 * a + k), r * math.sin(a)); w.part = "pool"
            if np.linalg.norm(p) < 1100:
                w.plate(p, W.unit(Y + X * 0.18 * math.sin(3 * a + k)), at(-math.sin(a), 0, math.cos(a)), (72, 14, math.tau * r / n * 0.88), W.BLUE if (i + 2 * k) % 9 == 0 else POOL)


def build(w):
    squirrel(w)
    boat(w)
    pool(w)
    B.first(w, "eye", "nose", "ear", "head", "arm", "leg", "ski", "squirrel", "tailbone", "brush", "bar", "rope", "screen", "aerial", "deck", "hull", "spray", "pool")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(280, 420, 1160).tolist(), "target": at(520, 280, 300).tolist(), "fov": 84},
    "boat": {"pos": at(-560, -120, 1100).tolist(), "target": at(-600, -480, 420).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Reed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Swallow", "Charge"), ("Gull", "Space"))]
HIVES = []
