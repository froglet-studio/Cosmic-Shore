"""Looking up at the bottom of a carthorse's foot, with the core in the middle of the shoe.

She's leaning on somebody.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "carthorseshoe"
SEED = 1452
NAME = "She Leans on Him on Purpose"
DESCRIPTION = "It's a foot. She's given it to him to hold, she's done that every six weeks since she was four, and once he's got it properly in his lap she lets go of the rest of herself as well, a bit at a time, until he's holding up the back end of a horse. She's a ton. He tells her. She breathes out. The shoe's still hot and it goes on with a great deal of yellow smoke, and it doesn't hurt, it's all fingernail, she's got one finger on each foot and she's standing on the nail. Seven holes, four one side and three the other. The soft bit in the middle's called the frog, nobody knows why. He puts it down and goes round the other side. She's already got that one up."
SUBJECT = "A carthorse (shire horse) hoof being shod by a farrier."
PARTS = {"nucleus": "Straightdownhesaid", "membrane": "Hehasgotoff", "cytoplasm": ("Farriery", "even"), "sky": "Andhowdidthatmakeyoufeel"}
ORIGIN = {
    "maker": "living horses who trust somebody with their feet",
    "today": "one enormous fingernail",
    "needs": "a forge with a foot in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
IRON, HOOF, FEATHER = W.TEAMS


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


def shoe(w):
    n = 78
    for i in range(n):                                                     # open at the bottom, seven holes
        t = i / (n - 1); a = -math.pi / 2 + 0.50 + t * (math.tau - 1.0); squash = 1 + 0.05 * math.sin(a); o = ring(a, 1)
        for j in range(4):
            r = (560 + 46 * j) * squash; side = 1 if t < 0.5 else -1; hole = j in (1, 2) and any(abs(t - h) < 0.0075 for h in (0.16, 0.24, 0.32, 0.40, 0.66, 0.75, 0.84)); w.part = "nail" if hole else "shoe"
            if j in (1, 2) and not hole and 0.12 < t < 0.88 and abs(t - 0.5) > 0.06:
                w.plate(ring(a, r, 196), Z, o, (math.tau * r / n * 0.80, 20, 40), W.BLUE); continue
            w.plate(ring(a, r, 232 if hole else 214), Z, o, (math.tau * r / n * (0.6 if hole else 0.80), 34, 40), HOOF if hole else IRON)
    for i in range(3):                                                     # the clip at the front
        w.part = "shoe"; w.rod([ring(math.pi / 2 + 0.05 * (i - 1), 780 + 6 * j, 200 - 24 * j) for j in range(5)], 34, 18, 24, IRON, normal=Y)


def hoof(w):
    for k in range(11):                                                    # the wall of it, going up and away from you
        r = 738 - 17 * k; z = 150 - 46 * k; n = 72
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; w.part = "hoof"
            if math.sin(a) < -0.90 and k < 6:
                continue
            w.plate(ring(a, r * (1 + 0.05 * math.sin(a)), z), W.unit(ring(a, 1) + Z * 0.35), Z, (math.tau * r / n * 0.86, 14, 40), W.BLUE if k % 4 == 3 else HOOF)
    for i in range(300):                                                   # the sole, and the frog
        a = i * W.GOLDEN; r = 458 + 232 * ((i * 0.7549) % 1); p = ring(a, r, 40); w.part = "sole"
        if abs(math.atan2(p @ X, -(p @ Y))) < 0.33:
            continue
        w.plate(p, Z, ring(1.9 * i, 1), (46, 14, 42), W.BLUE if i % 9 == 0 else HOOF)
    for m in (-1, 1):
        for j in range(3):
            w.part = "frog"; w.rod([ring(-math.pi / 2 + m * (0.10 + 0.085 * j + 0.0035 * i), 480 + 23 * i, 150 - 14 * j) for i in range(12)], 40, 26, 23, lambda i, *_, j=j: W.BLUE if j == 1 and i % 4 == 0 else FEATHER, normal=Z)


def feather(w):
    for q in range(210):                                                   # hair, like bell-bottoms
        a = q * W.GOLDEN; r0 = 600 + 60 * ((q * 0.7549) % 1); z0 = -330 - 190 * ((q * 0.5698) % 1); o = ring(a, 1); g = W.unit(o * 0.86 + Z * (0.30 + 0.25 * math.sin(3 * q)) + ring(a + math.pi / 2, 0.24 * math.sin(2 * q))); L = 9 + q % 6; V = [v for v in [ring(a, r0, z0) + g * 25 * j + Z * 0.9 * j * j for j in range(L)] if np.linalg.norm(v) < 1115]; w.part = "feather"
        if len(V) > 2:
            w.rod(V, 34, 13, 25, lambda j, *_, N=len(V): W.BLUE if j == N - 1 and q % 3 == 0 else FEATHER, normal=W.unit(o * 0.4 + Z), taper=lambda t: 1.25 - 0.75 * t)
    for k in range(7):                                                     # and the leg, and the rest of her
        r = 520 - 12 * k; z = -470 - 62 * k; n = 44
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; p = ring(a, r, z); w.part = "leg"
            if np.linalg.norm(p) < 1108:
                w.plate(p, ring(a, 1), Z, (math.tau * r / n * 0.86, 14, 54), W.BLUE if k % 3 == 2 else FEATHER)


def hammer(w):
    c = at(-860, -360, 330); d = W.unit(at(0.35, 1, 0)); w.part = "hammer"; w.rod([hold(c + d * 24 * i, 474, 1130) for i in range(-9, 13)], 30, 30, 24, lambda i, *_: W.BLUE if i % 7 == 6 else HOOF); e = c + d * 320; g = W.unit(np.cross(Z, d)); w.rod([hold(e + g * 22 * i, 474, 1130) for i in range(-4, 5)], 74, 66, 22, lambda i, *_: W.BLUE if i in (-4, 4) else IRON)
    for q in range(3):                                                     # nails, put where he can find them
        w.part = "hammer"; w.rod([hold(at(840 + 40 * q, -430 - 26 * q, 330) + at(0.3 * q, 1, 0) * 22 * i, 474, 1130) for i in range(8)], 15, 15, 22, lambda i, *_: W.BLUE if i == 7 else IRON)


def build(w):
    shoe(w)
    hoof(w)
    feather(w)
    hammer(w)
    B.first(w, "nail", "shoe", "frog", "hammer", "hoof", "sole", "feather", "leg")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "nails": {"pos": at(560, 420, 860).tolist(), "target": at(560, 260, 200).tolist(), "fov": 74},
    "hair": {"pos": at(-980, 360, 420).tolist(), "target": at(-760, 120, -240).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Equus", "Mass"), ("Swallow", "Time"), ("Mouse", "Charge"), ("Beetle", "Space"))]
HIVES = []
