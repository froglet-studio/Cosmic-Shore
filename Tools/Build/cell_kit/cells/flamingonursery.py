"""A nursery of flamingo chicks walking round the core with their feet on it, and two grown-ups in charge.

There are thirty thousand of them really.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "flamingonursery"
SEED = 1445
NAME = "Grey, and With Their Knees On"
DESCRIPTION = "They aren't pink. You get pink from what you eat, and all they've had is what comes out of their parents, which is red, and nobody's told them about that either. They're grey, like the inside of a vacuum cleaner, and they've got enormous knees, except that it's the ankle, and they've gone for a walk. It's twenty miles to the water. There are thirty thousand of them, and there's about one grown-up to every three hundred, who hasn't got a whistle. They all look the same. At four o'clock everybody's mother comes back and stands at the edge and shouts, and one of them puts its head up. She'd know him anywhere. He sounds just like he did when he was an egg."
SUBJECT = "A flamingo creche of grey chicks with adults."
PARTS = {"nucleus": "Twostepsback", "membrane": "Iusuallycutitup", "cytoplasm": ("Saltlake", "even"), "sky": "Stillwater"}
ORIGIN = {
    "maker": "living flamingos whose chicks all walk together",
    "today": "a school trip of thirty thousand",
    "needs": "a salt flat with a line of children on it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CHICK, SALT, FLAMINGO = W.TEAMS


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


def P_(a0, k):
    return lambda x, y, z=0.0: hold(ring(a0 - x * k / 640, 520 + y * k, 80 + z), 474, 1138)


def chick(w, a0, k, q):
    P = P_(a0, k); w.part = "chick"; c = P(0, 128); o = ring(a0, 1); t = ring(a0 - math.pi / 2, 1)
    for i, d in enumerate(W.fibonacci(38)):                                # a ball of fluff
        w.plate(hold(c + (t * d[0] * 50 + o * d[1] * 40 + Z * d[2] * 42) * k, 474, 1138), W.unit(t * d[0] / 50 + o * d[1] / 40 + Z * d[2] / 42), o if abs(d[1]) < 0.9 else t, (27 * k, 16, 27 * k), W.BLUE if i % 9 == 0 else CHICK)
    st = 0.5 * math.sin(2.1 * q)
    w.part = "neck"; w.rod([P(44 + 7 * math.sin(0.8 * i) + 3 * i, 142 + 15 * i) for i in range(6)], 26 * k, 26, 16 * k, lambda i, *_: CHICK, normal=Z); h = P(68, 236 + 5 * st)
    for i, d in enumerate(W.fibonacci(16)):
        w.part = "chick head"; w.plate(hold(h + d * 21 * k, 474, 1140), d, W.unit(np.cross(d, at(0.3, 0.5, 0.8))), (20 * k, 13, 20 * k), CHICK)
    w.part = "bill"; w.rod([P(85 + 12 * i, 234 - 1.8 * i * i) for i in range(4)], 19 * k, 18, 13 * k, lambda i, *_: SALT if i > 1 else FLAMINGO, normal=Z)
    for m in (-1, 1):                                                      # knees
        w.part = "chick leg"; w.rod([P(6 * m + m * 26 * math.sin(math.pi * i / 8) * (0.6 + st * m), 92 - 11.5 * i, 14 * m) for i in range(8)], 13 * k, 14, 12 * k, lambda i, *_: W.BLUE if i == 4 else FLAMINGO, normal=Z)


def grownup(w, a0, k, q):
    P = P_(a0, k); c = P(-10, 176); o = ring(a0, 1); t = ring(a0 - math.pi / 2, 1); w.part = "grown-up"
    for i, d in enumerate(W.fibonacci(84)):
        w.plate(hold(c + (t * d[0] * 92 + o * d[1] * 50 + Z * d[2] * 52) * k, 474, 1138), W.unit(t * d[0] / 92 + o * d[1] / 50 + Z * d[2] / 52), t if abs(d[0]) < 0.9 else o, (32 * k, 14, 32 * k), W.BLUE if i % 10 == 0 else FLAMINGO)
    N = [P(76, 190), P(118, 214), P(126, 262), P(92, 300), P(92, 340), P(128, 356)]; V = []
    for a, b in zip(N, N[1:]):
        n = max(1, round(np.linalg.norm(b - a) / (15 * k))); V += [a + (b - a) * j / n for j in range(n)]
    w.part = "grown-up neck"; w.rod([hold(v, 474, 1138) for v in V], 26 * k, 26, 16 * k, lambda i, *_: W.BLUE if i % 6 == 5 else FLAMINGO, normal=Z)
    w.part = "bill"; w.rod([P(138 + 13 * i, 354 - 3.4 * i * i) for i in range(6)], 26 * k, 26, 15 * k, lambda i, *_: SALT if i > 3 else CHICK if i > 1 else FLAMINGO, normal=Z)
    for m in (-1, 1):
        w.part = "grown-up leg"; w.rod([P(-12 + 9 * m + m * 22 * math.sin(math.pi * i / 12), 130 - 11 * i, 16 * m) for i in range(12)], 14 * k, 15, 12 * k, lambda i, *_: W.BLUE if i == 6 else FLAMINGO, normal=Z)


def flat(w):
    for i in range(124):
        a = i / 124 * math.tau
        for j in range(-2, 3):
            w.part = "salt"; w.plate(ring(a + 0.025 * (j % 2), 490 - 5 * abs(j), 80 + 58 * j), ring(a, 1), Z, (24, 10, 54), W.BLUE if (2 * i + 3 * j) % 7 == 0 else SALT)
    for i in range(210):                                                   # and all the rest of the salt, with cracks in it
        a = i * W.GOLDEN; r = 1000 * math.sqrt((i + 0.5) / 210); c = ring(a, r, -480 - 0.0003 * r * r); w.part = "far salt"
        if 520 < np.linalg.norm(c) < 1105:
            w.plate(c, Z, ring(1.7 * i, 1), (88, 5, 80), W.BLUE if i % 6 == 0 else SALT)


def build(w):
    for q in range(10):
        if q not in (2, 7):
            chick(w, 0.12 + q / 10 * math.tau, 2.08 + 0.08 * math.sin(3 * q), q)
        else:
            grownup(w, 0.12 + q / 10 * math.tau, 1.68, q)
    flat(w)
    B.first(w, "bill", "chick head", "neck", "chick", "chick leg", "grown-up neck", "grown-up", "grown-up leg", "salt", "far salt")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "grownup": {"pos": at(120, 900, 820).tolist(), "target": at(60, 800, 80).tolist(), "fov": 82},
    "chicks": {"pos": at(820, 120, 760).tolist(), "target": at(720, 60, 80).tolist(), "fov": 74},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Reed", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phoenicopterus", "Mass"), ("Krill", "Time"), ("Gull", "Charge"), ("Minnow", "Space"))]
HIVES = []
