"""A hundred and twenty budgerigars all turning at once round the core, over the last water for sixty miles.

There are really a hundred thousand.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "budgieflock"
SEED = 1409
NAME = "The Ones in Shops Do Not Know About This"
DESCRIPTION = "You've met one. It had a bell and a mirror. This is what they do the rest of the time. It's Australia and it hasn't rained for two years, and there's one brown pool, and they've come. They're so green. They come over the edge of the sky like a scarf that somebody's shaking, and it turns, and it goes yellow, and it turns and it's gone, and it's back. The noise is like a big wave made of squeaking. Nobody's in front. Each of them is watching the seven nearest. There's a hawk sitting in the dead tree and it can't choose. They'll drink on the wing, two gulps each. Then they'll go up all together and somebody's whole week of rain will have been drunk by birds that weigh as much as a letter."
SUBJECT = "A flock of wild budgerigars (budgies, parakeets) at a water hole in the Australian outback."
PARTS = {"nucleus": "Ballelephant", "membrane": "Sunflowers", "cytoplasm": ("Repeatafterme", "streams"), "sky": "Nearlygotone"}
ORIGIN = {
    "maker": "living budgerigars, and one pool a long way from the next",
    "today": "a very small pet that turns out to be weather",
    "needs": "a dry place with a hundred thousand visitors",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WING, EARTH, GREEN = W.TEAMS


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


def bird(w, c, f, u, k, beat, C, D):
    s = W.unit(np.cross(u, f)); u = np.cross(f, s); w.part = "bird"; w.rod([hold(c + f * (21 * i) * k, 490, 1125) for i in range(-2, 3)], 27 * k, 25 * k, 20 * k, lambda i, *_: D if i == 4 else W.BLUE if i == 1 else C, taper=lambda t: 0.55 + 0.75 * math.sin(math.pi * min(1, 0.18 + 0.8 * t)))
    w.part = "tail"; w.rod([hold(c - f * (62 + 20 * i) * k, 490, 1125) for i in range(3)], 13 * k, 12, 19 * k, W.BLUE if D is EARTH else D)
    for m in (-1, 1):
        w.part = "wing"; w.rod([hold(c + f * (10 - 3.5 * i * i) * k + (s * m * (22 + 19 * i) + u * beat * (6 + 15 * i)) * k, 490, 1130) for i in range(5)], 34 * k, 12, 19 * k, lambda i, *_: W.BLUE if i == 4 else D if i % 2 else C, normal=W.unit(u - s * m * beat * 0.7), taper=lambda t: 1.15 - 0.6 * t)


def flock(w):
    """A scarf that somebody's shaking: one band, wound twice, with a twist in it."""
    n = 40
    for i in range(n):
        t = i / n; a = 0.4 + 2 * math.tau * t; r = 800 + 110 * math.sin(3 * math.pi * t * 2); q0 = at(r * math.cos(a), 640 * math.sin(a) * (0.55 + 0.45 * math.cos(math.pi * t)) + 330 * math.sin(math.tau * t + 0.8), r * 0.78 * math.sin(a) * math.sin(math.pi * t + 0.4) - 60)
        a2 = a + 0.05; g = at(-math.sin(a2), 0.75 * math.cos(a2), 0.5 * math.cos(a) * math.sin(math.pi * t + 0.4)); g = W.unit(g); o = W.unit(q0); tw = 2.6 * math.pi * t; wide = W.unit(np.cross(g, o)) * math.cos(tw) + o * math.sin(tw)
        for j in range(3):
            p = q0 + wide * (142 * (j - 1) + 18 * math.sin(2.1 * i + j)) + g * (38 * ((j * 0.618 + i * 0.37) % 1) - 18); d = np.linalg.norm(p)
            if p @ Z > 560 and abs(p @ X) < 420:
                continue
            p = hold(p, 560, 1035); sun = math.sin(tw) > 0; bird(w, p, W.unit(g + 0.12 * wide * math.sin(i + 2 * j)), W.unit(np.cross(g, wide)), 1.62, math.sin(1.1 * i + 1.7 * j), GREEN, WING if sun else EARTH)


def pool(w):
    for k in range(14):
        r = 30 + 70 * k; n = max(5, int(math.tau * r / 68))
        for q in range(n):
            a = q / n * math.tau + 0.04 * k; e = 330 + 60 * math.sin(3 * a); wet = r < e; p = at(r * math.cos(a), -760 - 0.00016 * r * r - (24 if wet else 0), r * math.sin(a)); w.part = "water" if wet else "earth"
            if np.linalg.norm(p) < 1112:
                w.plate(p, Y, at(-math.sin(a), 0, math.cos(a)), (34 if wet else 58, 24, 58), W.BLUE if (q + k) % (3 if wet else 9) == 0 else WING if wet else EARTH)
    T = curve([at(-560, -770, -330), at(-590, -560, -340), at(-540, -330, -350), at(-600, -120, -350)], 600, 1090, 26); w.part = "tree"; w.rod(T, 48, 48, 24, lambda i, *_: W.BLUE if i % 6 == 5 else EARTH, taper=lambda t: 1.4 - 0.7 * t)
    for i, d in ((8, at(-0.7, 0.7, 0.1)), (12, at(0.7, 0.7, 0.2)), (16, at(-0.8, 0.5, -0.2)), (19, at(0.6, 0.8, 0.0))):
        i = min(i, len(T) - 1); w.part = "tree"; w.rod([hold(T[i] + W.unit(d) * (30 + 23 * j), 500, 1110) for j in range(7)], 24, 24, 22, lambda j, *_: W.BLUE if j == 6 else EARTH, taper=lambda t: 1.3 - 0.7 * t)
    c = T[-1] + at(0, 60, 0); w.part = "hawk"                               # it can't choose
    for h in range(6):
        for q in range(7):
            a = q / 7 * math.tau; r = (24, 40, 46, 42, 32, 28)[h]; w.plate(hold(c + at(r * math.cos(a), 24 * h, r * math.sin(a)), 500, 1112), at(math.cos(a), 0.1, math.sin(a)), Y, (r * 0.8, 14, 22), W.BLUE if h == 5 and q in (1, 2) else WING if q in (1, 2) else EARTH)


def build(w):
    flock(w)
    pool(w)
    B.first(w, "bird", "wing", "tail", "hawk", "tree", "water", "earth")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "near": {"pos": at(520, 420, 900).tolist(), "target": at(720, 260, 100).tolist(), "fov": 84},
    "pool": {"pos": at(-160, -420, 980).tolist(), "target": at(-260, -600, -100).tolist(), "fov": 96},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "BarrelCactus", "element": "Charge", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Hobby", "Charge"), ("Beetle", "Space"))]
HIVES = []
