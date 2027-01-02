"""Vultures all round the core with their wings out and their heads in, and a jackal in the only gap.

There's a queue. The jackal hasn't seen it.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jackalvulture"
SEED = 1527
NAME = "There Is a Queue, You Know"
DESCRIPTION = "There were two, and then you looked up and there was a staircase of them coming down out of the sky. There's thirty now. They all want the same bit. They've got their wings half open like people with their elbows out at a jumble sale, and there's a lot of hissing, and one of them's standing on another one. And a jackal comes. He weighs about as much as a cat. He's got no chance at all, there's one there with a wingspan like a garage door. So he has a look at it, and he runs straight at them, he goes in with his feet off the ground, snapping, left, right, and they all go up like umbrellas, and for one second there's a hole. He's in. He's got something. He's out again, and he's sitting under a bush with it, forty yards off, and they've all closed up, and they're each saying it was another one who moved."
SUBJECT = "A jackal jumping into a ring of vultures."
PARTS = {"nucleus": "Vultures", "membrane": "Plains", "cytoplasm": ("Bone", "even"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "living vultures and jackals, and a zebra that isn't",
    "today": "somebody small with no manners",
    "needs": "the plain, at about eleven",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
RUFF, PLAIN, WING = W.TEAMS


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


def vulture(w, a, r, z, k, lift):
    e = ring(a, 1); f = W.unit(-e - Z * 0.18); u = W.unit(Z - f * (Z @ f)); s = np.cross(u, f); c = e * r + Z * z; ok = lambda v: 488 < np.linalg.norm(v) < 1130
    w.part = "vulture"; ball(w, c, (s, u, f), (k * 0.50, k * 0.42, k * 0.80), 110, (k * 0.21, 15, k * 0.22), lambda i, d: W.BLUE if i % 11 == 0 else WING)
    for i in range(11):                                                    # a ruff, and then hardly anything
        b = i / 11 * math.tau; d = s * math.cos(b) + u * math.sin(b); w.part = "ruff"; w.plate(c + f * k * 0.84 + d * k * 0.27, W.unit(f + d * 0.5), d, (k * 0.13, 16, k * 0.20), RUFF)
    N = [c + f * k * (0.95 + 0.12 * i) + u * k * (0.16 * math.sin(0.7 * i)) for i in range(5)]; w.part = "neck"; w.rod([v for v in N if ok(v)], k * 0.18, k * 0.18, k * 0.13, lambda i, *_: W.BLUE if i == 2 else RUFF); h = c + f * k * 1.52 + u * k * 0.12
    if ok(h):
        w.part = "head"; ball(w, h, (s, u, f), (k * 0.17, k * 0.17, k * 0.21), 30, (k * 0.11, 14, k * 0.11), lambda i, d: RUFF); w.part = "bill"; V = [h + f * k * (0.24 + 0.08 * i) - u * k * 0.03 * i * i for i in range(3)]; w.rod([v for v in V if np.linalg.norm(v) > 470] or [V[0], V[0]], k * 0.13, k * 0.14, k * 0.09, WING, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):                                                      # with their elbows out
        for i in range(7):
            x = 0.52 + 0.21 * i; ln = 4 if i < 5 else 5
            for j in range(ln):
                v = c + s * m * k * x + f * k * (0.42 - 0.05 * i * (i > 3) * 2 - 0.27 * j) + u * k * (lift * math.sin(math.pi * min(1, i / 7) * 0.9) - 0.04 * j); w.part = "wing"
                if ok(v):
                    w.plate(v, W.unit(u - s * m * 0.3 * lift * math.cos(math.pi * i / 7)), f, (k * 0.19, 14, k * 0.25), W.BLUE if j == ln - 1 else RUFF if j == 0 and i % 2 else WING)
    for j in (-1, 0, 1):
        w.part = "tail"; V = [c - f * k * (0.84 + 0.18 * i) + s * k * 0.17 * j for i in range(3)]; w.rod([v for v in V if ok(v)] or [V[0], V[0]], k * 0.16, 14, k * 0.17, lambda i, *_: W.BLUE if i == 2 else WING, normal=u)


def crowd(w):
    for q, dg in enumerate((92, 144, 196, 248, 300, 40)):
        vulture(w, math.radians(dg), 790 + 16 * math.sin(3 * q), 80 * math.sin(2.2 * q), 215, 0.36 + 0.14 * math.sin(2 * q))
    for q, dg in enumerate((68, 170, 222, 326)):                           # a staircase of them
        vulture(w, math.radians(dg), 700, -520 + 60 * (q % 2), 150, 0.5)


def jackal(w):
    a = math.radians(-14); e = ring(a, 1); f = W.unit(-e * 0.86 + ring(a + 1.57, 0.36) + Z * 0.25); u = W.unit(Z - f * (Z @ f)); s = np.cross(u, f); c = e * 850 + Z * 230; k = 150   # with his feet off the ground
    P = [c + f * k * (-0.95 + 0.21 * i) + u * k * 0.13 * math.sin(math.pi * i / 9) for i in range(10)]; tube_(w, P, [(0, 40), (0.3, 52), (0.8, 62), (1, 46)], "jackal", 25, 15, lambda t, g, i, q: W.BLUE if i % 4 == 3 else RUFF, u); h = P[-1] + f * 78 + u * 34; w.part = "jhead"; ball(w, h, (s, u, f), (50, 48, 58), 60, (22, 14, 22), lambda i, d: RUFF)
    for q in (-1, 1):
        w.part = "jaw"; w.rod([h + f * (60 + 15 * i) + u * q * (8 + 7 * i) for i in range(5)], 32, 18, 15, lambda i, *_: W.BLUE if i == 4 else RUFF, normal=u, taper=lambda t: 1.2 - 0.6 * t); w.part = "jear"; w.rod([h + s * q * (30 + 5 * i) + u * (36 + 18 * i) - f * 12 for i in range(5)], 40, 15, 18, lambda i, *_: W.BLUE if i == 4 else RUFF, normal=f, taper=lambda t: 1.25 - 0.8 * t); w.part = "jeye"; w.plate(h + W.unit(s * q * 0.8 + u * 0.4 + f * 0.4) * 60, W.unit(s * q + u * 0.4), f, (18, 17, 18), W.BLUE)
        for r, sw in ((1, 1.0), (-1, -1.0)):
            V = [P[2 if r < 0 else 8] + s * q * 44 - u * (30 + 10 * i) + f * sw * 24 * i for i in range(7)]; w.part = "jleg"; w.rod([v for v in V if 488 < np.linalg.norm(v) < 1130], 28, 26, 26, lambda i, *_: W.BLUE if i == 6 else RUFF)
    T = [P[0] - f * (40 + 22 * i) + u * 5 * i for i in range(7)]; w.part = "jtail"; w.rod([v for v in T if np.linalg.norm(v) < 1130], 44, 40, 22, lambda i, *_: W.BLUE if i == 6 else RUFF)


def plain(w):
    for i in range(430):
        a = i * W.GOLDEN; r = 480 + 560 * math.sqrt((i + 0.5) / 430); p = ring(a, r, -330 - 0.12 * (r - 480)); w.part = "plain"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(a, 0.15 * math.sin(3 * i))), ring(a + 0.4 * math.sin(i), 1), (62, 10, 70), W.BLUE if i % 10 == 0 else PLAIN)


def build(w):
    crowd(w)
    jackal(w)
    plain(w)
    B.first(w, "jeye", "jaw", "jear", "jhead", "jleg", "jackal", "jtail", "bill", "head", "neck", "ruff", "vulture", "wing", "tail", "plain")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "jackal": {"pos": at(900, -520, 860).tolist(), "target": at(760, -160, 200).tolist(), "fov": 74},
    "one": {"pos": at(-900, 500, 760).tolist(), "target": at(-640, 460, 60).tolist(), "fov": 80},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "FanAloe", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Vulture", "Mass"), ("Jerboa", "Time"), ("Beetle", "Charge"), ("Gecko", "Space"))]
HIVES = []
