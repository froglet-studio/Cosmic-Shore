"""Looking straight down on a goosander swimming round and round the core with seventy-six ducklings behind her in a line.

They aren't all hers.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "goosander"
SEED = 1429
NAME = "Seventy-Six, I Counted Twice"
DESCRIPTION = "She had about nine. Then there were some on the other side of the reeds with nobody in front of them, so they got behind hers. Then somebody else's mother had gone off to change her feathers, and hers looked as if they knew where they were going. Then it got to be the thing to do. There was a man in a boat in Minnesota, taking photographs, and he thought it was a wave. She doesn't look round. She's never once looked round. If she stops they all run into each other, from the front to the back, and it takes about a minute, like a goods train. She can't possibly know their names. In the evening she gets out on a rock and they all get out on the rock, and it isn't a big rock."
SUBJECT = "A goosander (common merganser) with seventy-six ducklings following in a line."
PARTS = {"nucleus": "Sixtyfoursixtyfive", "membrane": "Lilypads", "cytoplasm": ("Bathtime", "even"), "sky": "Parting"}
ORIGIN = {
    "maker": "living ducks, and a great many ducklings who'll follow anybody",
    "today": "a line that gets longer because it's a line",
    "needs": "a lake with one long wave on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WAKE, LAKE, DUCK = W.TEAMS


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


def way(t):
    """Where the line goes, looking straight down: two turns and a bit, and in."""
    a = 2.2 - t * 2.15 * math.tau; r = 1010 - 480 * t; return at(r * math.cos(a), r * math.sin(a), 150 - 60 * t)


def frame(t):
    p = way(t); f = W.unit(way(t - 0.002) - way(t + 0.002)); return p, f, np.cross(Z, f)


def duckling(w, t, k, q):
    """One from above: an egg with a stripe, a round head and a bill."""
    p, f, s = frame(t); f = W.unit(f + s * 0.16 * math.sin(2.7 * q)); s = np.cross(Z, f); p = p + s * 13 * math.sin(1.9 * q) + Z * 30; w.part = "duckling"
    for i, h in enumerate((20, 33, 38, 34)):
        x = (i - 1.9) * 19 * k
        for j in (-1, 0, 1):
            w.plate(hold(p + f * x + s * j * h * 0.68 * k - Z * 9 * abs(j), 474, 1135), W.unit(Z + s * j * 0.3), f, (h * 0.62 * k, 30, 17 * k), W.BLUE if j == 0 and i < 3 else DUCK)
    h = p + f * 47 * k + Z * 14; g = W.unit(f + s * 0.45 * math.sin(3.1 * q)); g2 = np.cross(Z, g); w.part = "duckling head"
    for j in (-1, 1):
        w.plate(hold(h + g2 * j * 12 * k, 474, 1135), Z, g, (21 * k, 32, 30 * k), DUCK)
    w.part = "bill"; w.rod([hold(h + g * (24 + 12 * i) * k, 474, 1138) for i in range(2)], 17 * k, 14, 12 * k, WAKE, normal=Z)


def mother(w):
    p, f, s = frame(0.0); p = p + Z * 70; w.part = "mother"
    for i, h in enumerate((22, 44, 62, 74, 80, 80, 72, 56, 36)):
        x = (i - 4.6) * 29; c0 = max(2, round(2 * h / 27))
        for j in range(c0):
            v = -1 + 2 * (j + 0.5) / c0; w.plate(hold(p + f * x + s * v * h - Z * 40 * v * v, 474, 1140), W.unit(Z + s * v * 0.6), f, (2 * h / c0 * 0.88, 30, 26), W.BLUE if i == 1 else WAKE if abs(v) > 0.6 and 2 < i < 7 else LAKE if abs(v) < 0.2 and i % 2 else DUCK)
    N = [p + f * (118 + 20 * i) + Z * (6 + 5 * i) for i in range(4)]; w.part = "mother neck"; w.rod([hold(v, 474, 1140) for v in N], 46, 34, 20, DUCK, normal=Z); h = N[-1] + f * 46; w.part = "mother head"
    for i, r in enumerate((26, 36, 34, 22)):
        for j in (-1, 1):
            w.plate(hold(h + f * (i - 1.5) * 24 + s * j * r * 0.5, 474, 1145), Z, f, (r * 0.92, 36, 21), DUCK)
    w.part = "bill"; w.rod([hold(h + f * (62 + 20 * i), 474, 1150) for i in range(5)], 24, 20, 20, lambda i, *_: W.BLUE if i == 4 else WAKE, taper=lambda t: 1.2 - 0.6 * t, normal=Z)
    for j in range(-2, 3):                                                 # hair like somebody who's been counting
        w.part = "crest"; d = W.unit(-f + s * 0.36 * j); w.rod([hold(h + d * (54 + 21 * i) + Z * 26, 474, 1140) for i in range(5)], 15, 14, 20, lambda i, *_: W.BLUE if i == 4 else DUCK, normal=Z)
    for m in (-1, 1):
        w.part = "eye"; w.plate(hold(h + s * m * 32 + f * 16 + Z * 22, 474, 1150), Z, f, (17, 20, 17), WAKE); w.part = "tail"; w.rod([hold(p - f * (150 + 21 * i) + s * m * (9 + 8 * i), 474, 1135) for i in range(4)], 25, 14, 21, LAKE, normal=Z)


def wake(w):
    n = 210
    for i in range(n):                                                     # the water folding away on each side of the line
        t = i / (n - 1); p, f, s = frame(t); w.part = "wake"
        for m in (-1, 1):
            q = i % 7; v = p + s * m * (56 + 9 * q) - f * 6 * q - Z * (66 + 3 * q)
            if 470 < np.linalg.norm(v) < 1125 and q < 5:
                w.plate(v, Z, W.unit(f - s * m * 0.75), (20, 15, 38), W.BLUE if q == 0 else WAKE)
    for i in range(330):                                                   # the lake, a long way under
        a = i * W.GOLDEN; r = 1010 * math.sqrt((i + 0.5) / 330); z = -330 - 0.00012 * r * r + 26 * math.sin(0.03 * r); p = at(r * math.cos(a), r * math.sin(a), z); w.part = "lake"
        if 480 < np.linalg.norm(p) < 1105:
            w.plate(p, Z, at(math.cos(a), math.sin(a), 0), (92, 12, 40), W.BLUE if i % 9 == 0 else LAKE)


def build(w):
    mother(w)
    for q in range(76):                                                    # all of them
        duckling(w, 0.075 + 0.925 * q / 75, 1.12, q)
    wake(w)
    B.first(w, "eye", "bill", "mother head", "mother neck", "crest", "mother", "tail", "duckling head", "duckling", "wake", "lake")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "mother": {"pos": at(520, 820, 840).tolist(), "target": at(480, 640, 420).tolist(), "fov": 78},
    "line": {"pos": at(60, -160, 1140).tolist(), "target": at(0, -200, 600).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Minnow", "Mass"), ("Dragonfly", "Time"), ("Crayfish", "Charge"), ("TreeFrog", "Space"))]
HIVES = []
