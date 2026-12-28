"""A blackbird on top of a television aerial with its beak open, over the core, with the roofs underneath.

That's its aerial. That's the whole of the song.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "blackbirdaerial"
SEED = 1508
NAME = "It Says That This Is Its Roof"
DESCRIPTION = "The street lamps have come on and it isn't dark. Everybody's gone in. And there's one blackbird on the aerial at number thirty-one, on the very top, with its beak up. It's not in any hurry. It does a bit, it's like somebody whistling with his hands in his pockets, and then it stops, and there's another one over by the station who does a bit back. It's thought of something. It does that. It's got a car alarm in it, and it's got the first half of an ice cream van, it never does the second half. A man's come out to put the bins out and he's stood there with his hand on the bin. All of it means get off my roof. He knows that, he's read it. You can't get the football while it's up there. It's down to the last light now and there's one more bit, very quiet, that isn't for anyone."
SUBJECT = "A blackbird singing on a television aerial at dusk."
PARTS = {"nucleus": "Heathasgonein", "membrane": "Shelaiditherself", "cytoplasm": ("Spark", "even"), "sky": "Waders"}
ORIGIN = {
    "maker": "living blackbirds, and somewhere high to stand",
    "today": "somebody with a roof of his own",
    "needs": "a street when the lamps have just come on",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BILL, ROOF, BLACKBIRD = W.TEAMS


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


def songbird(w, K, radii, hc, hf, k, col, bill, tag="bird"):
    """a bird in profile: K its back to its neck, hc the head, hf where it looks"""
    P = curve([at(*p) for p in K], 560, 1000, 20); tube_(w, P, radii, tag, 30, 14, lambda t, f, i, q: W.BLUE if i % 6 == 5 else col(t, f, i, q), Z)
    c = at(*hc); f = W.unit(at(*hf)); s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (k, k * 0.96, k * 1.08), 210, (k * 0.25, 15, k * 0.25), lambda i, d: W.BLUE if i % 14 == 0 else col(1, 0, 1, 1))
    for m in (-1, 1):
        e = c + W.unit(s * m + u * 0.30 + f * 0.40) * k * 1.04; w.part = "eye"; w.plate(hold(e, 484, 1150), W.unit(e - c), u, (38, 24, 38), bill); w.plate(hold(e + W.unit(e - c) * 20, 484, 1150), W.unit(e - c), u, (20, 17, 20), W.BLUE)
    return P, c, f, s, u


def blackbird(w):
    col = lambda t, f, i, q: BLACKBIRD
    P, c, f, s, u = songbird(w, [(-260, 560, 0), (-90, 680, 0), (110, 780, 10), (250, 870, 30)], [(0, 70), (0.4, 158), (0.75, 148), (1, 102)], (330, 930, 70), (0.80, 0.42, 0.42), 104, col, BILL)
    for q in (-1, 1):                                                      # get off my roof
        w.part = "bill"; w.rod([v for v in [c + f * (102 + 19 * i) + u * q * (16 + 9 * i) for i in range(7)] if np.linalg.norm(v) < 1150], 34, 26, 19, lambda i, *_: BILL, normal=u, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        for i in range(10):
            for j in range(4):
                v = at(120 - 44 * i, 760 - 24 * i, m * (152 - 5 * i)) + W.unit(at(-0.5, 0.85, 0)) * (j - 1.5) * 42 * (1 - i / 13); w.part = "wing"
                if 484 < np.linalg.norm(v) < 1130:
                    w.plate(v, W.unit(Z * m + Y * 0.2), W.unit(at(0.87, 0.5, 0)), (37 * (1 - i / 15), 18, 45), W.BLUE if i % 4 == 3 else BLACKBIRD)
        w.part = "leg"; w.rod([hold(at(20 + 4 * i, 590 - 20 * i, 52 * m), 484, 1100) for i in range(4)], 30, 30, 20, BILL)
    for j in range(-2, 3):
        d = W.unit(at(-0.92, -0.38, 0.06 * j)); w.part = "tail"; w.rod([v for v in [P[0] + Z * 28 * j + d * (36 + 22 * i) for i in range(15)] if np.linalg.norm(v) < 1110], 26, 16, 22, lambda i, *_: W.BLUE if i in (6, 12) else BLACKBIRD, normal=Y)


def aerial(w):
    w.part = "boom"; w.rod([at(-900 + 40 * i, 500, 0) for i in range(46) if np.linalg.norm(at(-900 + 40 * i, 500, 0)) < 1090], 34, 34, 40, lambda i, *_: W.BLUE if i % 6 == 0 else BILL)
    for q in range(12):
        x = -780 + 140 * q; L = 170 + 26 * abs(q - 11); w.part = "rod"
        if abs(x) < 920:
            w.rod([v for v in [at(x, 500 - 0, -L + 2 * L * i / 14) for i in range(15)] if 505 < np.linalg.norm(v) < 1100], 24, 24, 2 * L / 14, lambda i, *_: BILL)
    for m in (-1, 1):                                                      # down past the core
        C = curve([at(0 + 60 * m, 470, 0), at(330 * m, 400, 0), at(500 * m, 120, 0), at(500 * m, -160, 0), at(300 * m, -420, 0), at(60 * m, -540, 0)], 500, 560, 22); w.part = "mast"; w.rod(list(C), 40, 40, 22, lambda i, *_: W.BLUE if i % 7 == 0 else BILL)


def street(w):
    for q in range(-1, 2):                                                 # roofs, with a chimney each
        for m in (-1, 1):
            for i in range(-4, 5):
                for j in range(9):
                    x = 620 * q * 0.95 + 66 * i; p = at(x, -590 - 44 * j - 0.00016 * x * x, m * (24 + 52 * j)); w.part = "roof"
                    if 505 < np.linalg.norm(p) < 1105:
                        w.plate(p, W.unit(at(0, 0.76, 0.65 * m)), X, (61, 18, 62), W.BLUE if i == 4 or j == 0 else ROOF)
        for i in range(12):
            a = i / 12 * math.tau
            for k in range(4):
                p = at(589 * q + 200 + 44 * math.cos(a), -620 + 44 * k - 0.00016 * (589 * q) ** 2, -170 + 44 * math.sin(a)); w.part = "pot"
                if 505 < np.linalg.norm(p) < 1100:
                    w.plate(p, at(math.cos(a), 0, math.sin(a)), Y, (21, 20, 40), W.BLUE if k == 3 else BLACKBIRD)
    for x in (-420, 90, 560):                                              # the lamps have come on
        V = [at(x, -880 + 34 * i, 540 - 0.02 * abs(x)) for i in range(9)]; w.part = "lamp"; w.rod([v for v in V if np.linalg.norm(v) < 1110] or [V[-1]] * 2, 20, 20, 34, ROOF); ball(w, V[-1] + Y * 40, (X, Y, Z), (36, 40, 36), 26, (24, 16, 24), lambda i, d: BILL)
    for i in range(-9, 10):
        for j in range(4):
            p = at(84 * i, -935, 420 + 78 * j); w.part = "road"
            if np.linalg.norm(p) < 1108:
                w.plate(p, Y, X, (78, 14, 72), W.BLUE if j == 1 and i % 2 else ROOF)


def notes(w):
    for q in range(26):                                                    # like somebody whistling
        t = q / 25; a = math.radians(50 - 230 * t); r = 860 + 60 * math.sin(9 * t); p = ring(a, r, 200 - 120 * t); w.part = "note"
        if 520 < np.linalg.norm(p) < 1085 and p @ Y > -350 and q > 2:
            for i in range(8):
                b = i / 8 * math.tau; w.plate(p + ring(b, 20), Z, ring(b, 1), (15, 20, 16), W.BLUE if q % 4 == 0 else BILL)
            w.rod([p + at(22, 24 + 19 * i, 0) for i in range(3)], 11, 13, 19, BILL)


def build(w):
    blackbird(w)
    aerial(w)
    street(w)
    notes(w)
    B.first(w, "eye", "bill", "head", "leg", "wing", "bird", "tail", "boom", "rod", "mast", "note", "lamp", "pot", "roof", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(560, 1000, 860).tolist(), "target": at(260, 820, 60).tolist(), "fov": 78},
    "street": {"pos": at(-160, -420, 1140).tolist(), "target": at(0, -680, 200).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Moth", "Time"), ("Fox", "Charge"), ("Hedgehog", "Space"))]
HIVES = []
