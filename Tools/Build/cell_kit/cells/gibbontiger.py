"""A gibbon hanging over the core with one very long arm down, and a tiger cub underneath that's just had its ear pulled.

The tiger didn't see who it was. The other tiger did.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "gibbontiger"
SEED = 1614
NAME = "It Wasn't Me"
DESCRIPTION = "There's two of them, they're nearly a year old, they're getting to be quite a size. They've got all the teeth. And they've come along under the trees looking like tigers, they've got their shoulders going. And there's a thing up there, it's all arm. It comes down behind them very quietly, and it leans out, and it pulls its ear. And it's gone. And the tiger goes round, and there's its brother. So it hits its brother. Then it comes down the other side. It gets a tail that time. They jump at it, they do go up, they go up as high as a door, and it just lifts its feet. It hangs there by one hand with its feet lifted up. And it lets them get nearly there. It could've gone off, it's got the whole wood. It was at it for twenty minutes. And they went and lay down in the end, the two of them, with their backs to it, as if they'd been going to anyway. And it came down and it sat on the grass and looked at them. It wanted them to do it again."
SUBJECT = "A living gibbon hanging from a branch teasing two tiger cubs by pulling their ears."
PARTS = {"nucleus": "Barrelorgan", "membrane": "Roots", "cytoplasm": ("Sunworship", "even"), "sky": "Highplace"}
ORIGIN = {
    "maker": "a living gibbon, and two tigers who were minding their business",
    "today": "somebody with nothing else on",
    "needs": "a wood, at about four in the afternoon",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WOOD, GIBBON, TIGER = W.TEAMS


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


def gibbon(w):
    c = at(60, 660, 160)
    P = curve([c + at(190, -10, -30), c, c + at(-150, 70, 20)], 560, 900, 20); tube_(w, P, [(0, 100), (0.5, 128), (1, 96)], "gibbon", 32, 16, lambda t, f, i, q: W.BLUE if i % 6 == 5 else GIBBON, Z)
    h = c + at(-250, 60, 90); f = W.unit(at(-0.55, -0.45, 0.70)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, h, (s, u, f), (110, 112, 102), 200, (32, 18, 32), lambda i, d: W.BLUE if d[2] > 0.45 and abs(d[0]) < 0.85 else GIBBON)
    w.part = "muzzle"; w.rod([h + f * (98 + 16 * i) - u * 34 for i in range(2)], 70, 48, 16, GIBBON)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + f * 112 + s * m * 38 + u * 20, f, u, (34, 22, 34), WOOD); w.plate(h + f * 132 + s * m * 38 + u * 20, f, u, (15, 15, 15), GIBBON)
    U = curve([c + at(-60, 90, 0), c + at(60, 260, -10), c + at(230, 330, -20)], 700, 1070, 20); D = curve([c + at(-120, 20, 60), at(-420, 560, 260), at(-640, 260, 290), at(-660, 30, 300)], 600, 860, 20)
    G = curve([c + at(170, -30, 20), c + at(330, -120, 90), c + at(400, 60, 120)], 640, 960, 20); H = curve([c + at(190, 10, -40), c + at(400, 20, -20), c + at(480, 190, 0)], 640, 1040, 20)
    for V, k in ((U, 54), (D, 58), (G, 62), (H, 62)):                      # it's all arm
        w.part = "limb"; w.rod(list(V), k, k, 20, lambda i, *_: W.BLUE if i % 9 == 8 else GIBBON); e = V[-1]; d = W.unit(V[-1] - V[-3]); g = W.unit(np.cross(d, Z))
        for j in range(4):
            w.part = "finger"; rd(w, [e + d * (22 + 19 * i) + g * (j - 1.5) * 21 for i in range(3)], 16, 18, 19, W.BLUE)


def tiger(w, c, k, f, u0, q):
    """a cub sitting up: c its chest, k how big, f where it looks"""
    look = lambda t, g, i, j: W.BLUE if (i + (j % 5 == 0)) % 3 == 2 else TIGER
    s = W.unit(np.cross(u0, f)); u = np.cross(f, s); back = c - f * k * 0.9 - u * k * 0.55
    P = curve([back - u * k * 0.25, back + u * k * 0.25 + f * k * 0.25, c, c + u * k * 0.52 + f * k * 0.05], 500, 1080, 20); tube_(w, P, [(0, k * 0.42), (0.35, k * 0.56), (0.75, k * 0.44), (1, k * 0.32)], "tiger", k * 0.15, 15, look, s)
    h = c + u * k * 0.98 + f * k * 0.16; w.part = "tigerhead"; ball(w, h, (s, u, f), (k * 0.50, k * 0.45, k * 0.43), 200, (k * 0.13, 20, k * 0.13), lambda i, d: W.BLUE if int((d[1] + 2) * 8 + abs(d[0]) * 3) % 3 == 0 else TIGER); w.part = "snout"; w.rod([h + f * k * (0.42 + 0.08 * i) - u * k * 0.13 for i in range(3)], k * 0.36, k * 0.27, k * 0.08, W.BLUE); w.part = "tignose"; w.plate(h + f * k * 0.68 - u * k * 0.05, f, s, (k * 0.16, 18, k * 0.10), GIBBON)
    for m in (-1, 1):
        o = W.unit(f * 0.86 + s * m * 0.45 + u * 0.22); eye_(w, h + o * k * 0.49, o, u, k * 0.18, GIBBON); w.part = "ear"; pull = 1.8 if q == 0 and m * (s @ X) < 0 else 1.0; rd(w, [h + s * m * k * (0.36 + 0.04 * i) + u * k * (0.38 + 0.11 * pull * i) for i in range(4)], k * 0.25, 22, k * 0.11 * pull, lambda i, *_: W.BLUE if i == 1 else TIGER, normal=f, taper=lambda t: 1.1 - 0.5 * t)
        L = [c + s * m * k * 0.27 + f * k * 0.18 - u * k * (0.18 + 0.105 * i) for i in range(10)]; w.part = "tigleg"; rd(w, L, k * 0.22, k * 0.21, k * 0.10, lambda i, *_: W.BLUE if i % 3 == 2 else TIGER); w.part = "paw"; rd(w, [L[-1] + f * k * (0.04 + 0.10 * i) for i in range(3)], k * 0.28, k * 0.15, k * 0.10, W.BLUE)
    T = [back - f * k * (0.30 + 0.05 * i) - u * k * 0.22 + s * k * (0.12 * i) + u * k * 0.012 * i * i for i in range(12)]; w.part = "tail"; rd(w, T, k * 0.14, k * 0.13, k * 0.13, lambda i, *_: W.BLUE if i % 3 == 2 else TIGER)


def wood(w):
    B0 = curve([at(1000, 300, -60), at(700, 720, -60), at(300, 1010, -40), at(-120, 1040, -20), at(-430, 960, -60)], 900, 1090, 25); w.part = "bough"; w.rod(list(B0), 84, 34, 25, lambda i, *_: W.BLUE if i % 7 == 6 else WOOD); T = [at(960 - 4 * i, 260 - 52 * i, -60) for i in range(17)]; w.part = "trunk"; rd(w, T, 150, 62, 52, lambda i, *_: W.BLUE if i % 5 == 4 else WOOD)
    for q in range(46):
        t = (q * 0.7549) % 1; b = B0[int(t * (len(B0) - 1))]; a = 2.4 * q; V = [b + at(0.7 * math.cos(a), -0.35 + 0.5 * math.sin(1.7 * q), 0.7 * math.sin(a)) * (54 + 26 * i) for i in range(5)]; w.part = "leaf"; rd(w, V, 44, 12, 27, lambda i, *_: W.BLUE if i == 2 and q % 3 == 0 else WOOD, taper=lambda t1: 0.5 + 0.9 * math.sin(math.pi * t1))
    for i in range(480):
        a = i * W.GOLDEN; r = 830 * math.sqrt((i + 0.5) / 480); b1 = 2.3 * i; p = at(r * math.cos(a), -720 + 10 * math.sin(i), r * math.sin(a)); w.part = "grass"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(at(math.cos(b1), 0.4, math.sin(b1))), W.unit(Y + at(math.cos(b1), 0, math.sin(b1)) * -0.4), (28, 9, 58), W.BLUE if i % 9 == 0 else WOOD)


def build(w):
    gibbon(w)
    tiger(w, at(-640, -400, 250), 260, W.unit(at(0.42, 0.10, 0.90)), Y, 0)
    tiger(w, at(560, -430, 260), 250, W.unit(at(-0.35, 0.40, 0.85)), Y, 1)
    wood(w)
    B.first(w, "tignose", "eye", "muzzle", "head", "finger", "snout", "ear", "limb", "tigerhead", "paw", "tigleg", "gibbon", "tail", "tiger", "bough", "trunk", "leaf", "grass")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "gibbon": {"pos": at(-140, 760, 1120).tolist(), "target": at(-140, 600, 200).tolist(), "fov": 84},
    "cub": {"pos": at(-560, -60, 1120).tolist(), "target": at(-620, -240, 240).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Willow", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Bee", "Charge"), ("Gecko", "Space"))]
HIVES = []
