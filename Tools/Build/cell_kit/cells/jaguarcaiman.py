"""A jaguar coming down over the core on to a caiman that's going round underneath it.

It lives in the water and this is still happening to it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jaguarcaiman"
SEED = 1450
NAME = "It Did Say Something About Cats"
DESCRIPTION = "The caiman's the one with the teeth. It's got about seventy, and armour, and it's been here since before there were flowers, and it's in the river, where it lives. So it wasn't really looking up. A cat isn't supposed to do this. It's supposed to stand at the edge and put one foot in and shake it. This one swims better than you do, and it bites harder than a lion, and it goes for the back of the head, once, and that's that, it's more of a click. The ones by the river are the size of a sofa because of all this. There's another caiman along the bank who's seen everything. It's shut its eyes and it's being a log. It's never been so good at it."
SUBJECT = "A jaguar killing a caiman in a river."
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Crocodiles", "cytoplasm": ("Feeding", "even"), "sky": "Lastcollection"}
ORIGIN = {
    "maker": "living jaguars who don't mind getting wet, and living caimans",
    "today": "a crocodile who hadn't thought of cats",
    "needs": "a brown river with an argument in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAIMAN, RIVER, JAGUAR = W.TEAMS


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


def spotted(t, f, i, q):
    return RIVER if (i % 6 in (1, 2, 3)) and ((q + 2 * (i // 6)) % 5 in (0, 1)) and not (i % 6 == 2 and (q + 2 * (i // 6)) % 5 == 0) else JAGUAR


def jaguar(w):
    P = curve([at(-700, 260, 0), at(-600, 520, 0), at(-280, 730, 0), at(80, 740, 20), at(380, 640, 40), at(560, 460, 70)], 640, 860, 21); tube_(w, P, [(0, 130), (0.2, 158), (0.5, 146), (0.8, 170), (1, 128)], "jaguar", 29, 14, spotted, Z)
    c = at(690, 250, 290); f = W.unit(at(0.05, -0.62, 0.78)); s = W.unit(np.cross(at(-0.6, 0.6, 0.5), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (176, 154, 160), 300, (30, 16, 30), lambda i, d: RIVER if d[1] > 0.45 and i % 4 == 0 else W.BLUE if i % 17 == 0 else JAGUAR)
    for h, th in ((26, 84), (-92, 54)):                                    # both halves of the bite
        w.part = "jaw"; w.rod([hold(c + f * (152 + 20 * i) + u * (h - (0.06 * abs(h) if h > 0 else 4) * i), 474, 1145) for i in range(4)], 140, th, 20, lambda i, *_: W.BLUE if i == 3 else JAGUAR, normal=u, taper=lambda t: 1.1 - 0.35 * t)
        for m in (-1, 1):
            w.part = "tooth"; w.rod([hold(c + f * 214 + s * m * 50 + u * (h - math.copysign(52 + 18 * i, h)), 474, 1145) for i in range(3)], 28, 28, 18, lambda i, *_: W.BLUE, taper=lambda t: 1.3 - 0.8 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.60 + u * 0.55 + f * 0.62) * 178; w.part = "eye"; w.plate(hold(e, 474, 1148), W.unit(e - c), u, (50, 24, 36), CAIMAN); w.plate(hold(e + W.unit(e - c) * 19, 474, 1148), W.unit(e - c), u, (20, 19, 26), W.BLUE); w.part = "ear"; g = W.unit(u * 0.70 + s * m * 0.62 - f * 0.40); w.rod([hold(c + g * (166 + 20 * i), 474, 1145) for i in range(4)], 98, 20, 20, lambda i, *_: W.BLUE if i == 2 else JAGUAR, normal=W.unit(u + f * 0.6), taper=lambda t: 1.1 - 0.4 * t)
        leg_(w, [at(430, 600, 110 * m), at(540, 380, -60 + 170 * m), at(560, 130, -90 + 190 * m), at(540, -110, -60 + 200 * m), at(470, -330, 10 + 190 * m)], [(0, 98), (0.4, 68), (0.8, 52), (1, 66)], "leg", JAGUAR, JAGUAR, 28, 13)
        leg_(w, [at(-660, 300, 110 * m), at(-820, 90, 140 * m), at(-700, -130, 150 * m), at(-800, -330, 150 * m)], [(0, 120), (0.35, 84), (0.7, 50), (1, 58)], "leg", JAGUAR, JAGUAR, 28, 13)
    w.part = "tail"; T = curve([P[0], at(-840, 330, 0), at(-930, 480, 0), at(-860, 660, 0)], 640, 1100, 21); w.rod(list(T), 48, 48, 21, lambda i, *_: RIVER if i % 5 == 3 or i > len(T) - 4 else JAGUAR)


def caiman(w):
    P = curve([ring(-0.16, 1010, 120), ring(-0.36, 860, 190), ring(-0.75, 700, 220), ring(-1.15, 660, 200), ring(-1.60, 660, 170), ring(-2.05, 680, 130), ring(-2.50, 720, 80), ring(-2.90, 800, 20), ring(-3.15, 900, -40)], 600, 960, 21); n = len(P)
    tube_(w, P, [(0, 58), (0.10, 74), (0.18, 122), (0.25, 88), (0.4, 126), (0.6, 112), (0.8, 58), (1, 18)], "caiman", 30, 16, lambda t, f, i, q: W.BLUE if i % 6 == 5 else CAIMAN, Z)
    for i in range(int(0.2 * n), n - 2, 2):                                # the bits along the top
        o = W.unit(P[i]); t = i / n; r = np.interp(t, [0.2, 0.4, 0.6, 0.8, 1], [84, 126, 112, 58, 18])
        for m in (-1, 1):
            w.part = "scute"; w.rod([hold(P[i] - o * (r * 0.75 + 15 * j) + Z * m * r * 0.55, 474, 1125) for j in range(2)], 30, 15, 16, lambda j, *_: CAIMAN, taper=lambda t: 1.2 - 0.5 * t)
    for i in range(1, int(0.13 * n)):
        for m in (-1, 1):
            w.part = "tooth"; o = W.unit(P[i]); w.rod([hold(P[i] + Z * (52 + 8 * i) * m * 0.9 - o * (6 + 12 * j), 474, 1130) for j in range(2)], 12, 12, 13, W.BLUE)
    for m in (-1, 1):
        i = int(0.16 * n); o = W.unit(P[i]); w.part = "eye"; w.rod([hold(P[i] - o * (98 + 16 * j) + Z * 46 * m, 474, 1130) for j in range(2)], 34, 34, 16, lambda j, *_: W.BLUE if j else CAIMAN)


def river(w):
    for i in range(-14, 15):
        for j in range(-13, 14):
            x, z = 74 * i + 37 * (j % 2), 76 * j; r = math.hypot(x, z); p = at(x, -830 + 26 * math.sin(0.04 * r) - 0.0001 * r * r, z); w.part = "river"
            if np.linalg.norm(p) < 1105:
                w.plate(p, W.unit(Y + at(x, 0, z) / (r + 1) * 0.5 * math.cos(0.04 * r)), X, (66, 11, 66), W.BLUE if int(r / 52) % 3 == 0 else RIVER)
    for q in range(34):                                                    # what the river thought of it
        a = q * 2.399; b = at(560 * math.cos(a), -760, 420 * math.sin(a) + 60); d = W.unit(at(0.5 * math.cos(a), 1, 0.5 * math.sin(a))); w.part = "splash"; V = [v for v in [b + d * 27 * j - Y * 1.7 * j * j for j in range(5 + q % 5)] if 500 < np.linalg.norm(v) < 1105]
        if len(V) > 2:
            w.rod(V, 24, 15, 27, lambda j, *_, N=len(V): W.BLUE if j == N - 1 else RIVER, taper=lambda t: 1.3 - 0.7 * t)


def build(w):
    jaguar(w)
    caiman(w)
    river(w)
    B.first(w, "eye", "tooth", "jaw", "ear", "head", "leg", "scute", "caiman", "tail", "jaguar", "splash", "river")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(820, 80, 1000).tolist(), "target": at(680, 200, 200).tolist(), "fov": 76},
    "caiman": {"pos": at(60, -460, 1040).tolist(), "target": at(60, -640, 190).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hibiscus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Crocodile", "Mass"), ("Dragonfly", "Time"), ("Leopard", "Charge"), ("Minnow", "Space"))]
HIVES = []
