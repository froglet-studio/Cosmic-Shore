"""A marmot standing up on a rock over the core with its hands on its stomach, shouting, and the rest of them lying about.

It's seen a coat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "marmotshout"
SEED = 1509
NAME = "Everybody In, There Is a Man in a Hat"
DESCRIPTION = "There's nine of them on the rocks and they're so fat that they've gone flat. They've got till September to get fatter, and then they go to bed until April. And one's standing up. It's got its hands folded on its front like somebody's grandmother at a gate, and it's looking down the valley. It's looking at you. You're a mile off. You're in a red coat and you've stopped to do your boot up. And it goes WHEEP. It's as loud as a referee. All the others go straight down their holes, you see nine bottoms, and there's nothing there but rocks. You weren't doing anything. You wait, and after about ten minutes there's a nose. And then there's another nose. And by the time you've got your sandwiches out they're all back on the rocks, flat, and there's one of them standing behind you, looking in your bag."
SUBJECT = "A marmot standing guard and whistling an alarm on a mountain."
PARTS = {"nucleus": "Mountaintop", "membrane": "Deeptime", "cytoplasm": ("Onduty", "even"), "sky": "Onlybit"}
ORIGIN = {
    "maker": "living marmots, and somebody coming up the path",
    "today": "somebody whose turn it is to look",
    "needs": "the top of a mountain with everybody's rock on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
COAT, ROCK, MARMOT = W.TEAMS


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


def marmot(w, c, f, u, k, tag="flat"):
    s = np.cross(u, f); ok = lambda v: 484 < np.linalg.norm(v) < 1132
    if not (ok(c + f * k) and ok(c - f * k)):
        return
    w.part = tag; ball(w, c, (s, u, f), (k * 0.62, k * 0.34, k * 0.92), 90, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 12 == 0 else MARMOT); h = c + f * k * 1.05 + u * k * 0.10; w.part = tag + "head"; ball(w, h, (s, u, f), (k * 0.30, k * 0.27, k * 0.34), 36, (k * 0.19, 14, k * 0.19), lambda i, d: COAT if d[2] > 0.55 else MARMOT)
    for m in (-1, 1):
        w.part = tag + "head"; w.plate(h + s * m * k * 0.24 + u * k * 0.20, f, u, (k * 0.13, 15, k * 0.15), W.BLUE)
        for x in (0.62, -0.62):
            w.part = tag + "leg"; w.rod([c + f * k * x + s * m * k * (0.58 + 0.13 * i) - u * k * 0.14 for i in range(4)], k * 0.24, k * 0.16, k * 0.14, lambda i, *_: W.BLUE if i == 3 else MARMOT, normal=u)


def lookout(w):
    P = curve([at(560, -420, 20), at(700, -200, 20), at(740, 80, 20), at(690, 380, 30), at(590, 560, 50)], 640, 860, 21); tube_(w, P, [(0, 190), (0.25, 224), (0.6, 196), (1, 122)], "lookout", 35, 15, lambda t, f, i, q: W.BLUE if i % 7 == 6 else COAT if (f_front(P, i, f) and 0.1 < t < 0.9) else MARMOT, Z)
    c = at(520, 700, 90); f = W.unit(at(-0.52, 0.22, 0.82)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (142, 128, 148), 270, (31, 15, 31), lambda i, d: W.BLUE if i % 14 == 0 else MARMOT); w.part = "cheek"
    for m in (-1, 1):
        ball(w, c + f * 118 + s * m * 48 - u * 14, (s, u, f), (58, 50, 52), 50, (25, 15, 25), lambda i, d: COAT); w.part = "eye"; e = c + W.unit(s * m * 0.74 + u * 0.46 + f * 0.56) * 150; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 26, 38), W.BLUE); w.part = "ear"
        for i in range(9):
            b = i / 9 * math.tau; w.plate(hold(c + s * m * 118 + u * 96 + (s * math.cos(b) + u * math.sin(b)) * 26 - f * 20, 484, 1150), f, s * math.cos(b) + u * math.sin(b), (22, 18, 26), W.BLUE if i % 3 == 0 else MARMOT)
        w.part = "cheek"
        A = curve([at(690, 330, 130 if m > 0 else -110), at(560, 190, 330 if m > 0 else 180), at(450, 80, 400 if m > 0 else 300)], 500, 850, 19); w.part = "arm"; w.rod(list(A), 72, 66, 19, lambda i, *_: W.BLUE if i == len(A) - 2 else MARMOT)
    w.part = "nose"; w.plate(hold(c + f * 182 + u * 18, 484, 1150), f, u, (50, 26, 32), W.BLUE)
    for i in range(12):                                                    # WHEEP
        a = i / 12 * math.tau; w.part = "mouth"; w.plate(hold(c + f * 166 - u * 86 + (s * math.cos(a) * 38 + u * math.sin(a) * 44), 484, 1150), f, s * math.cos(a) + u * math.sin(a), (22, 34, 20), W.BLUE if i % 2 else COAT)
    for m in (-1, 1):
        w.part = "tooth"; w.rod([hold(c + f * 184 + s * m * 13 - u * (44 + 15 * i), 484, 1150) for i in range(3)], 22, 20, 15, W.BLUE, normal=f)
    for z, x in ((190, 520), (-150, 480)):
        w.part = "foot"; w.rod([hold(at(x - 26 * i, -590, z), 500, 1100) for i in range(6)], 74, 44, 26, lambda i, *_: W.BLUE if i == 5 else MARMOT)
    T = curve([at(720, -430, -60), at(880, -430, -160), at(960, -270, -220)], 760, 1060, 20); w.part = "tail"; w.rod(list(T), 78, 70, 20, lambda i, *_: W.BLUE if i % 4 == 3 else MARMOT)


def f_front(P, i, f):
    g = W.unit(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]); s = W.unit(np.cross(g, Z)); return abs(math.sin(f)) < 2 and math.cos(f) > 0.45


def rocks(w):
    for i in range(420):
        a = i * W.GOLDEN; r = 52 * math.sqrt(i); x, z = r * math.cos(a), r * math.sin(a); p = at(x, -680 - 0.00016 * r * r + 46 * math.sin(0.011 * x + 1) * math.cos(0.012 * z), z); w.part = "ground"
        if np.linalg.norm(p) < 1098:
            w.plate(p, W.unit(Y + at(math.sin(3 * i), 0, math.cos(2 * i)) * 0.25), at(math.cos(3 * i), 0, math.sin(3 * i)), (74, 14, 60), W.BLUE if i % 9 == 0 else ROCK)
    for x, y, z, k, h in ((-480, -480, 420, 150, 0.3), (-760, -380, 60, 160, 2.6), (60, -560, 600, 140, 1.7), (-640, 330, -420, 130, 0.8), (-300, 640, -520, 120, 2.0)):   # so fat they've gone flat
        c = at(x, y, z); marmot(w, c, W.unit(at(math.cos(h), 0.02, math.sin(h))), Y, k)
        for q in range(46):
            a = q * W.GOLDEN; r = k * 1.35 * math.sqrt((q + 0.5) / 46); p = c + at(r * math.cos(a), -k * 0.36 - 22 - 0.0011 * r * r, r * math.sin(a) * 0.95); w.part = "slab"
            if 490 < np.linalg.norm(p) < 1115:
                w.plate(p, Y, at(math.cos(a), 0, math.sin(a)), (50, 20, 48), W.BLUE if q % 8 == 0 else ROCK)
    for x, z, m in ((330, 700, 1), (-240, 780, -1)):                       # nine bottoms
        for i in range(14):
            a = i / 14 * math.tau; w.part = "hole"; v = at(x + 74 * math.cos(a), -700, z + 74 * math.sin(a))
            if np.linalg.norm(v) < 1110:
                w.plate(v, at(math.cos(a), 0, math.sin(a)), Y, (32, 18, 48), W.BLUE)


def build(w):
    lookout(w)
    rocks(w)
    B.first(w, "eye", "nose", "tooth", "mouth", "cheek", "ear", "head", "arm", "foot", "lookout", "tail", "flathead", "flat", "flatleg", "slab", "hole", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(160, 860, 1060).tolist(), "target": at(470, 680, 130).tolist(), "fov": 74},
    "flat": {"pos": at(-420, -200, 1120).tolist(), "target": at(-440, -440, 400).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Kestrel", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Hare", "Space"))]
HIVES = []
