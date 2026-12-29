"""An aardwolf standing over a termite hill at night, licking, with its mane up.

The hill's the core, and it only ever has a bit.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "aardwolflick"
SEED = 1457
NAME = "It Is a Hyena, but Do Not Say So"
DESCRIPTION = "It's a hyena. It's got the coat, and the back that slopes, and the relations. But it hasn't got the teeth, it's got a few pegs, and what it does all night is lick. It eats a quarter of a million termites and it does it one lick at a time off the ground, with its ears turned round to listen to them walking about. They squirt it. They've got a sort of turpentine, and nobody else can stand it, and it can. It never eats a whole lot, it has some, and it goes to the next, and in a week it'll be back, and they'll have made some more. It's farming, nearly. Now and then there's a sheep dead, and a farmer who's seen something stripy. It wasn't there. It had two hundred and fifty thousand other things to do."
SUBJECT = "An aardwolf licking up termites from a mound."
PARTS = {"nucleus": "Allthebettertohear", "membrane": "Antnest", "cytoplasm": ("Lamplight", "even"), "sky": "Notbythehair"}
ORIGIN = {
    "maker": "living aardwolves, and living termites who can spare some",
    "today": "a hyena who went another way",
    "needs": "a termite hill with a tongue on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STRIPE, HILL, WOLF = W.TEAMS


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


def wolf(w):
    P = curve([at(-650, 230, 0), at(-540, 470, 0), at(-250, 670, 0), at(110, 740, 10), at(430, 640, 30), at(620, 420, 70)], 660, 880, 21); n = len(P); tube_(w, P, [(0, 108), (0.25, 138), (0.6, 152), (0.85, 106), (1, 92)], "wolf", 29, 14, lambda t, f, i, q: STRIPE if i % 6 in (0, 1) else WOLF, Z)
    for i in range(1, n - 1):                                              # up. it's trying to look like somebody else
        t = i / n; o = W.unit(P[i]); r = np.interp(t, [0, 0.25, 0.6, 0.85, 1], [108, 138, 152, 106, 92]); L = int(4 + 7 * math.sin(math.pi * min(1, t * 0.9 + 0.12)))
        for m in (-1, 0, 1):
            w.part = "mane"; w.rod([hold(P[i] + W.unit(o + Z * m * 0.25) * (r + 16 + 23 * j) - W.unit(P[i + 1] - P[i - 1]) * 0.9 * j * j, 474, 1128) for j in range(L)], 17, 15, 23, lambda j, *_, L=L: W.BLUE if j == L - 1 else STRIPE)
    c = at(700, 180, 200); f = W.unit(at(-0.02, -0.80, 0.60)); s = W.unit(np.cross(at(-0.5, 0.7, 0.5), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (118, 112, 140), 220, (29, 15, 29), lambda i, d: W.BLUE if i % 13 == 0 else WOLF)
    w.part = "muzzle"; w.rod([hold(c + f * (128 + 20 * i) - u * 18, 474, 1150) for i in range(7)], 98, 88, 20, lambda i, *_: STRIPE if i > 2 else WOLF, normal=u, taper=lambda t: 1.15 - 0.42 * t)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.62 + u * 0.55 + f * 0.56) * 130; w.part = "eye"; w.plate(hold(e, 474, 1148), W.unit(e - c), u, (46, 24, 34), HILL); w.plate(hold(e + W.unit(e - c) * 19, 474, 1148), W.unit(e - c), u, (18, 18, 20), W.BLUE); g = W.unit(u * 0.85 + s * m * 0.60 - f * 0.25)
        for i in range(11):                                                # it can hear them walking
            wd = 104 * math.sin(math.pi * min(1, 0.26 + 0.70 * i / 10)); w.part = "ear"
            for j in (-1, 0, 1):
                w.plate(hold(c + g * (104 + 23 * i) + W.unit(np.cross(g, f)) * j * wd / 3, 474, 1145), W.unit(f + u * 0.3), g, (wd / 3 * 0.88, 16, 20), W.BLUE if j == 0 and i % 2 else STRIPE)
        leg_(w, [at(470, 560, 100 * m), at(530, 300, 120 * m), at(560, 0, 130 * m), at(520, -260, 130 * m), at(500, -420, 150 * m)], [(0, 92), (0.4, 50), (0.85, 34), (1, 46)], "leg", WOLF, STRIPE, 26, 13)
        leg_(w, [at(-590, 320, 110 * m), at(-540, 100, 130 * m), at(-660, -120, 130 * m), at(-560, -330, 140 * m), at(-520, -430, 150 * m)], [(0, 104), (0.35, 62), (0.8, 34), (1, 46)], "leg", WOLF, STRIPE, 26, 13)
    tip = c + f * 270 - u * 30; K = curve([hold(tip, 500, 1120), at(560, -260, 440), at(380, -330, 480), at(150, -330, 500), at(-80, -270, 500)], 500, 860, 21); w.part = "tongue"; w.rod(list(K), 44, 24, 21, lambda i, *_: W.BLUE if i % 6 == 5 else HILL, normal=None if False else Z)
    T = curve([P[0], at(-790, 80, 0), at(-850, -130, 0), at(-830, -330, 0)], 680, 960, 21)
    for i, p in enumerate(T):
        o = W.unit(p); w.part = "tail"
        for j in range(3):
            w.plate(hold(p + o * (j - 1) * 36, 474, 1120), Z, W.unit(T[min(i + 1, len(T) - 1)] - T[max(0, i - 1)]), (33, 44, 19), W.BLUE if i % 6 == 5 else STRIPE if i > 9 else WOLF)


def hill(w):
    for k in range(13):                                                    # with doors in it
        y = -470 - 38 * k; r = 330 + 38 * k; n = int(math.tau * r / 62)
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; q = r * (1 + 0.08 * math.sin(5 * a + 0.5 * k)); p = at(q * math.cos(a), y, q * math.sin(a)); w.part = "hill"
            if (3 * i + 5 * k) % 17 == 0 or not 490 < np.linalg.norm(p) < 1108:
                continue
            w.plate(p, W.unit(at(math.cos(a), 0.9, math.sin(a))), Y, (math.tau * q / n * 0.86, 17, 48), W.BLUE if (i + 2 * k) % 9 == 0 else HILL)
    for i in range(170):                                                   # somebody small, and all his family
        a = i * W.GOLDEN; th = 1.15 + 0.95 * ((i * 0.7549) % 1); p = at(math.sin(th) * math.cos(a), math.cos(th) - 0.0, math.sin(th) * math.sin(a)) * 474; g = W.unit(np.cross(p, Y)); w.part = "termite"; w.rod([p + g * 22 * j for j in range(3)], 22, 20, 20, lambda j, *_: W.BLUE if j == 0 else HILL, normal=W.unit(p))


def build(w):
    wolf(w)
    hill(w)
    B.first(w, "eye", "ear", "muzzle", "tongue", "head", "leg", "mane", "wolf", "tail", "termite", "hill")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(880, 60, 1040).tolist(), "target": at(660, 120, 240).tolist(), "fov": 78},
    "lick": {"pos": at(160, -420, 1080).tolist(), "target": at(200, -300, 440).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Fox", "Mass"), ("Moth", "Time"), ("Beetle", "Charge"), ("Jerboa", "Space"))]
HIVES = []
