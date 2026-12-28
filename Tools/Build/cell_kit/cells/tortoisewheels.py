"""A tortoise who's ninety, with wheels on the front where its legs were, going over the core at some speed.

They came off a model aeroplane.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "tortoisewheels"
SEED = 1479
NAME = "It Is Twice as Fast Now"
DESCRIPTION = "A rat had its front legs in the winter, while it was asleep. It was ninety. The vet didn't know what to say. It was going to be a hundred pounds, or it was going to be thousands, and there was a son who did model aeroplanes, and he had a look in his box. So it's got wheels now, two of them, with tyres, stuck on underneath with something very strong. It thought about it for a day. Then it pushed off with the back, and it went right across the kitchen. It's never been so quick. It goes twice as fast as the other tortoises. You've got to mind it on the slope. If they wear out then there's another pair, and the vet says there's nothing the matter with it and it might go on for another fifty years."
SUBJECT = "A tortoise with model aeroplane wheels instead of front legs."
PARTS = {"nucleus": "Worldturtle", "membrane": "Walkingtown", "cytoplasm": ("Repairs", "streams"), "sky": "Ithoughtitwasfifty"}
ORIGIN = {
    "maker": "living tortoises, and somebody who's good with glue",
    "today": "the slowest thing there is, with an engine at the back",
    "needs": "a garden with a racing driver in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
WHEEL, PATH, TORTOISE = W.TEAMS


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


def shell(w):
    for k in range(19):                                                    # thirteen big ones and a rim
        th = 0.10 + 1.14 * k / 18; n = max(5, int(1 + 80 * math.sin(th)))
        for i in range(n):
            a = (i + 0.5 * (k % 2)) / n * math.tau; hexa = math.cos(6 * a) * math.sin(9 * th); r = 640 + 44 * max(0, math.cos(4.5 * (th - 0.10) * 2)) * (0.6 + 0.4 * math.cos(6 * a + (k // 6) * math.pi)); d = at(math.sin(th) * math.cos(a) * 1.18, math.cos(th) * 1.04, math.sin(th) * math.sin(a)); p = d * r; seam = abs(math.cos(3 * a + (k // 6) * math.pi / 2)) < 0.14 or k % 6 == 5; w.part = "shell"
            if np.linalg.norm(p) < 1110:
                w.plate(p, W.unit(d), W.unit(at(-math.sin(a), 0, math.cos(a))), (math.tau * r * max(0.15, math.sin(th)) / n * 0.88, 14, 46) if False else (47, 14, math.tau * r * 1.09 * math.sin(th) / n * 0.86), W.BLUE if seam else TORTOISE)
    for i in range(70):
        a = i / 70 * math.tau; w.part = "rim"; w.plate(at(790 * math.cos(a), 176 + 16 * math.cos(2 * a), 680 * math.sin(a)), W.unit(at(math.cos(a), 0.35, math.sin(a))), Y, (66, 26, 62), W.BLUE if i % 5 == 0 else TORTOISE)


def rest(w):
    N = curve([at(690, 120, 40), at(830, 130, 70), at(915, 230, 100)], 700, 1000, 21); w.part = "neck"; tube_(w, N, [(0, 100), (1, 76)], "neck", 25, 14, lambda t, f, i, q: W.BLUE if i % 3 == 2 else TORTOISE, Z)
    c = at(930, 325, 140); f = W.unit(at(0.72, -0.08, 0.68)); s = W.unit(np.cross(at(0, 1, 0), f)); u = np.cross(f, s); w.part = "head"; ball(w, c, (s, u, f), (110, 94, 128), 200, (28, 15, 28), lambda i, d: W.BLUE if i % 12 == 0 else TORTOISE)
    for m in (-1, 1):
        e = c + W.unit(s * m * 0.80 + u * 0.34 + f * 0.48) * 116; w.part = "eye"; w.plate(hold(e, 490, 1140), W.unit(e - c), u, (34, 22, 34), PATH); w.plate(hold(e + W.unit(e - c) * 18, 490, 1140), W.unit(e - c), u, (16, 16, 16), W.BLUE)
    w.part = "mouth"; w.rod([hold(c + f * 128 - u * (26 + 2.2 * i * i) + s * 17 * i, 490, 1140) for i in range(-3, 4)], 15, 20, 18, W.BLUE, normal=f)
    for m in (-1, 1):                                                      # off a Spitfire
        h = at(480, -330, 400 * m)
        for k in range(3):
            r = (172, 140, 60)[k]; n = int(math.tau * r / 38)
            for i in range(n):
                a = i / n * math.tau; o = at(math.cos(a), math.sin(a), 0)
                for z in ((-1, 0, 1) if k == 0 else (0,)):
                    p = h + o * r + Z * 40 * z; w.part = "wheel"
                    if np.linalg.norm(p) > 476:
                        w.plate(p, o if k == 0 else Z, Z if k == 0 else o, (math.tau * r / n * 0.88, 24, 36) if k == 0 else (math.tau * r / n * 0.86, 34, 28), W.BLUE if k == 1 or (k == 0 and i % 4 == 0) else WHEEL)
        for q in range(5):
            a = q / 5 * math.tau; o = at(math.cos(a), math.sin(a), 0); w.part = "spoke"; w.rod([h + o * (78 + 20 * i) for i in range(3)], 26, 30, 20, WHEEL)
        w.part = "axle"; w.rod([hold(h + at(-3 * i, 24 * i, -14 * m * i), 484, 1100) for i in range(3, 20)], 40, 36, 27, lambda i, *_: W.BLUE if i % 4 == 0 else WHEEL)
        L = curve([at(-560, 130, 360 * m), at(-740, -40, 420 * m), at(-660, -300, 440 * m), at(-760, -490, 440 * m)], 620, 1060, 21); tube_(w, L, [(0, 112), (0.6, 96), (1, 104)], "leg", 27, 14, lambda t, f1, i, q: W.BLUE if i % 4 == 3 else TORTOISE, Z)   # pushing
        for j in range(4):
            w.part = "claw"; w.rod([hold(L[-1] + at(-60 - 16 * i, -50 - 10 * i, (j - 1.5) * 34), 490, 1110) for i in range(3)], 20, 20, 18, lambda i, *_: W.BLUE if i == 2 else PATH)


def path(w):
    for i in range(-14, 15):
        for j in range(-10, 11):
            x, z = 78 * i + 39 * (j % 2), 82 * j; p = at(x, -590 - 0.10 * x + 12 * math.sin(3 * i + 5 * j), z); w.part = "path"
            if 486 < np.linalg.norm(p) < 1104:
                track = abs(abs(z) - 410) < 45 and x < 500; w.plate(p, W.unit(Y + X * 0.1), X, (70, 13, 74), W.BLUE if track else PATH)
    for q in range(17):                                                    # and that's how fast
        y = 60 + 700 * ((q * 0.7549) % 1); z = 700 * (((q * 0.5698) % 1) - 0.5); x0 = -math.sqrt(max(0, 860 ** 2 - y * y * 0.8 - z * z)) - 30; w.part = "speed"; V = [v for v in [at(x0 - 28 * i, y, z) for i in range(3 + q % 6)] if np.linalg.norm(v) < 1125]
        if len(V) > 1:
            w.rod(V, 20, 16, 28, lambda i, *_: W.BLUE if i == 0 else WHEEL)
    for q in range(5):                                                     # some that aren't
        c = at(-300 + 190 * q, -520 - 20 * q * 0, -640 + 40 * (q % 2)); w.part = "slow"; ball(w, hold(c, 560, 1040), (X, Y, Z), (70, 48, 60), 50, (28, 15, 28), lambda i, d: W.BLUE if i % 5 == 0 else TORTOISE)


def build(w):
    shell(w)
    rest(w)
    path(w)
    B.first(w, "eye", "mouth", "spoke", "wheel", "axle", "claw", "head", "neck", "leg", "rim", "shell", "slow", "speed", "path")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(960, 60, 1080).tolist(), "target": at(780, -60, 280).tolist(), "fov": 78},
    "under": {"pos": at(200, -420, 1120).tolist(), "target": at(200, -240, 300).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Tulip", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Apalone", "Mass"), ("Bee", "Time"), ("Butterfly", "Charge"), ("Beetle", "Space"))]
HIVES = []
