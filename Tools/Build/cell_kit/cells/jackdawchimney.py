"""Jackdaws round the top of a chimney, dropping sticks down it past the core.

It'll fill up. It's only a matter of getting one to stick.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jackdawchimney"
SEED = 1517
NAME = "One of Them Has Got to Stay Up"
DESCRIPTION = "You're sitting by the fireplace with a book and a stick comes down. You look at it. Then there's another one. Up on the roof there's a jackdaw with a twig that's longer than it is, and it's walking round the pot, trying it this way and that way, and it gets it over the hole and lets go. It listens. It's got its head on one side. It goes all the way down. So it goes and gets another one. The idea is that one of them will go across and stay there, and then you put one on that. It's done two hundred and there's a wheelbarrow full in your front room. Its wife's come. She's got some sheep. She looks down the hole with one eye, that very pale eye, and she looks at him. And she drops the wool down. And about the ninth of April, somewhere past the bend, there's a click."
SUBJECT = "Jackdaws dropping sticks down a chimney to build a nest."
PARTS = {"nucleus": "Beaverlodge", "membrane": "Itisallhers", "cytoplasm": ("Chimneys", "even"), "sky": "Whichnumber"}
ORIGIN = {
    "maker": "living jackdaws, and a chimney that goes a long way down",
    "today": "a married couple with a plan",
    "needs": "the roof of somebody's house, in the spring",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
STICK, BRICK, JACKDAW = W.TEAMS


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


def jackdaw(w, a, r, z, k, look=-1.0, wings=False, stick=False):
    out = ring(a, 1); f = W.unit(out * look + ring(a + math.pi / 2, 0.25) + Z * -0.28); u = W.unit(Z - f * (Z @ f)); s = np.cross(u, f); c = ring(a, r, z); ok = lambda v: 484 < np.linalg.norm(v) < 1150
    w.part = "jackdaw"; ball(w, c, (s, u, f), (k * 0.48, k * 0.48, k * 0.86), 110, (k * 0.21, 15, k * 0.22), lambda i, d: W.BLUE if i % 10 == 0 else JACKDAW)
    h = c + f * k * 0.92 + u * k * 0.50; w.part = "head"; ball(w, h, (s, u, f), (k * 0.35, k * 0.33, k * 0.36), 60, (k * 0.17, 15, k * 0.17), lambda i, d: STICK if d[2] < -0.1 else JACKDAW); w.part = "bill"; B_ = [h + f * k * (0.42 + 0.12 * i) for i in range(4)]; w.rod(B_, k * 0.18, k * 0.17, k * 0.12, JACKDAW, taper=lambda t: 1.25 - 0.7 * t)
    for m in (-1, 1):                                                      # that very pale eye
        w.part = "eye"; e = h + W.unit(s * m + f * 0.25 + u * 0.2) * k * 0.37; w.plate(e, W.unit(s * m + u * 0.2), u, (k * 0.19, 16, k * 0.19), W.BLUE)
        for i in range(6):
            for j in range(3):
                v = c + s * m * k * 0.56 + f * k * (0.42 - 0.24 * i) + u * k * (0.22 - 0.17 * j) if not wings else c + s * m * k * (0.62 + 0.26 * i) + f * k * (0.34 - 0.30 * j - 0.03 * i * i) + u * k * 0.10 * i; w.part = "wing"
                if ok(v):
                    w.plate(v, W.unit(s * m + u * 0.2) if not wings else u, f, (k * 0.16 if not wings else k * 0.24, 14, k * 0.22 if not wings else k * 0.27), W.BLUE if i == 5 or j == 2 and wings else JACKDAW)
        w.part = "leg"; w.rod([c + s * m * k * 0.2 - u * k * (0.52 + 0.12 * i) for i in range(4)], 20, 20, k * 0.12, STICK)
    for j in (-1, 0, 1):
        w.part = "tail"; T = [c - f * k * (0.84 + 0.17 * i) + s * k * 0.17 * j - u * k * 0.05 * i for i in range(5)]; w.rod([v for v in T if ok(v)], k * 0.17, 14, k * 0.17, lambda i, *_: W.BLUE if i == 4 else JACKDAW, normal=u)
    if stick:
        w.part = "held"; V = [B_[-1] + f * k * 0.12 + s * 34 * i + u * 5 * math.sin(i) for i in range(-6, 7)]; w.rod([v for v in V if ok(v)], 26, 24, 34, lambda i, *_: W.BLUE if i == 6 else STICK)


def chimney(w):
    for k in range(13):                                                    # all the way down
        z = 250 - 78 * k; n = 26
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; r = 555 + 4 * (i % 2); p = ring(a, r, z); w.part = "brick"
            if np.linalg.norm(p) < 1085:
                w.plate(p, ring(a, 1), ring(a + math.pi / 2, 1), (66, 6, math.tau * r / n * 0.90), W.BLUE if (i * 5 + k * 3) % 14 == 0 else BRICK)
    for i in range(40):                                                    # the top of it
        a = i / 40 * math.tau
        for j in range(2):
            w.part = "rim"; w.plate(ring(a, 600 + 62 * j, 318 - 36 * j), W.unit(Z + ring(a, 0.3 * j)), ring(a, 1), (math.tau * 620 / 40 * 0.9, 7, 54), W.BLUE if i % 5 == 0 else BRICK)
    for i in range(300):                                                   # slates
        a = i * W.GOLDEN; r = 660 + 400 * math.sqrt((i + 0.5) / 300); p = ring(a, r, -120 - 0.55 * (r - 660)); w.part = "slate"
        if np.linalg.norm(p) < 1096:
            w.plate(p, W.unit(Z + ring(a, 0.5)), ring(a, 1), (66, 5, 62), W.BLUE if i % 9 == 0 else BRICK)


def sticks(w):
    for q, (dg, k, look, wg, st) in enumerate(((118, 172, -1, False, True), (62, 160, -1, False, False), (8, 166, -1, True, True), (-58, 158, -0.4, False, False), (-122, 168, -1, False, True), (178, 160, -1, True, False))):
        jackdaw(w, math.radians(dg), 830, 400, k * 1.12, look, wg, st)
    for q in range(64):                                                    # it's done two hundred
        a = q * W.GOLDEN; z = 180 - 1000 * ((q + 0.5) / 64); r = 500 if abs(z) < 480 else 200 + 250 * ((q * 0.7549) % 1); c = ring(a, r, z); d = W.unit(at(math.sin(3 * q), math.cos(2.3 * q), 0.8 * math.sin(1.7 * q)))
        if abs(z) < 480:
            d = W.unit(d - ring(a, 1) * (d @ ring(a, 1)))
        n = 3 + q % 3; V = [c + d * 34 * (i - n / 2) for i in range(n + 1)]; w.part = "stick"
        if all(486 < np.linalg.norm(v) < 1085 for v in V):
            w.rod(V, 22, 22, 34, lambda i, *_: W.BLUE if i == n else STICK)


def build(w):
    sticks(w)
    chimney(w)
    B.first(w, "eye", "bill", "head", "held", "leg", "wing", "jackdaw", "tail", "stick", "rim", "brick", "slate")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(120, 1020, 1000).tolist(), "target": at(-300, 640, 380).tolist(), "fov": 72},
    "down": {"pos": at(560, -300, 1000).tolist(), "target": at(200, -100, 0).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Willow", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swallow", "Mass"), ("Mouse", "Time"), ("Moth", "Charge"), ("Flittermouse", "Space"))]
HIVES = []
