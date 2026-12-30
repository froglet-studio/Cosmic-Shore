"""A cock pheasant running along a lane in front of a car, round and round the core.

There's a hedge on both sides. It's got wings.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pheasantroad"
SEED = 1516
NAME = "There Is a Whole Field Either Side of It"
DESCRIPTION = "You come round the corner and there's a pheasant in the road. So you slow down. And it runs. It doesn't go to the side, it runs straight down the middle in front of you with its neck stuck out and its tail out behind and its feet going like a wind-up toy, and it looks back over its shoulder, and it's horrified, you're still there. You go a bit slower. It goes a bit slower. There's a gate, it runs past the gate. You're doing six miles an hour, there's a tractor behind you now, and a van behind that. It could fly. It's got the whole of England on both sides of it. You turn your lights off, in case it's that. And after half a mile it stops dead, and you stop, and it stands there, thinking. Then it goes straight up in the air with a noise like a dropped tray. And there's another one."
SUBJECT = "A pheasant running along a lane in front of a car."
PARTS = {"nucleus": "Segments", "membrane": "Motorworks", "cytoplasm": ("Raceday", "even"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "living pheasants, and a lane that nobody's straightened",
    "today": "somebody in front and four people behind",
    "needs": "a lane with high hedges, on a Sunday",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
CAR, LANE, PHEASANT = W.TEAMS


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


def pheasant(w, a, r, k, back=False):
    u = ring(a, 1); f = ring(a + math.pi / 2, 1); s = np.cross(u, f); c = u * r; part = "pheasant"; ok = lambda v: 484 < np.linalg.norm(v) < 1140
    f, u = W.unit(f + u * 0.16), W.unit(u - f * 0.16)
    w.part = part; ball(w, c, (s, u, f), (k * 0.56, k * 0.56, k * 0.98), 210, (k * 0.17, 15, k * 0.19), lambda i, d: W.BLUE if i % 9 == 0 else PHEASANT)
    N = [c + f * k * (0.80 + 0.15 * i) + u * k * (0.24 + 0.14 * i) for i in range(6)]; w.part = "neck"; w.rod([v for v in N if ok(v)], k * 0.44, k * 0.42, k * 0.17, lambda i, *_: W.BLUE if i == 3 else CAR if i > 3 else PHEASANT, taper=lambda t: 1.3 - 0.45 * t); h = N[-1] + f * k * 0.18
    w.part = "head"; ball(w, h, (s, u, f), (k * 0.24, k * 0.24, k * 0.28), 44, (k * 0.13, 14, k * 0.13), lambda i, d: CAR); w.part = "bill"; w.rod([h + f * k * (0.32 + 0.09 * i) - u * k * 0.02 * i for i in range(3)], k * 0.15, k * 0.13, k * 0.09, PHEASANT, taper=lambda t: 1.2 - 0.6 * t)
    for m in (-1, 1):
        w.part = "eye"; w.plate(h + s * m * k * 0.25 + f * k * 0.05, s * m, u, (k * 0.15, 16, k * 0.15), W.BLUE); sw = m * 0.95; d = W.unit(-u + f * sw); L = [c + s * m * k * 0.24 - u * k * 0.42 + d * k * 0.13 * i for i in range(7)]; w.part = "leg"; w.rod([v for v in L if ok(v)], 26, 24, k * 0.13, lambda i, *_: W.BLUE if i == 6 else CAR)
        for i in range(6):
            for j in range(3):
                w.part = "wing"; w.plate(c + s * m * k * 0.62 + f * k * (0.45 - 0.22 * i) + u * k * (0.24 - 0.19 * j), W.unit(s * m + u * 0.2), f, (k * 0.17, 14, k * 0.20), W.BLUE if i % 3 == 2 else PHEASANT)
    for j in (-1, 0, 1):                                                   # and its tail out behind
        T = [c - f * k * (0.9 + 0.17 * i) + u * k * (0.10 + 0.05 * i + 0.05 * j) + s * k * 0.13 * j for i in range(12 if j == 0 else 7)]; w.part = "tail"; w.rod([v for v in T if ok(v)], k * 0.16, 15, k * 0.16, lambda i, *_: W.BLUE if i % 3 == 2 else PHEASANT, normal=u, taper=lambda t: 1.25 - 0.8 * t)


def car(w, a, r, k, C, tall=1.0):
    ok = lambda v: 484 < np.linalg.norm(v) < 1140
    u = ring(a, 1); f = ring(a + math.pi / 2, 1); s = np.cross(u, f); c = u * r
    for i in range(-5, 6):
        x = i / 5; top = 0.40 if x > 0.42 else (0.86 * tall if x > -0.85 else 0.62 * tall)
        for j in range(7):
            y = j / 6
            if y * 0.9 > top + 0.12:
                continue
            for m in (-1, 1):
                p = c + f * k * x * 1.05 + u * k * (y * 0.9 - 0.25) + s * m * k * 0.50; w.part = "car"
                if ok(p):
                    w.plate(p, s * m, f, (k * 0.135, 14, k * 0.185), W.BLUE if (0.52 < y < 0.92 and -0.7 < x < 0.32) else C)
        for m in range(-2, 3):
            p = c + f * k * x * 1.05 + u * k * (top - 0.13) + s * k * 0.2 * m; w.part = "roof"
            if ok(p):
                w.plate(p, u, f, (k * 0.17, 14, k * 0.185), C)
    for m in range(-2, 3):
        for y in (0, 1, 2):
            w.part = "front"; p = c + f * k * 1.18 + s * k * 0.2 * m + u * k * (-0.2 + 0.18 * y); w.plate(p, f, u, (k * 0.17, 16, k * 0.15), W.BLUE if abs(m) == 2 and y == 1 else C) if ok(p) else None
    for t in (-0.66, 0.68):
        for m in (-1, 1):
            for i in range(10):
                b = i / 10 * math.tau; o = f * math.cos(b) + u * math.sin(b); w.part = "wheel"; p = c + f * k * t + s * m * k * 0.60 - u * k * 0.33 + o * k * 0.2; w.plate(p, o, s, (k * 0.12, k * 0.10, k * 0.18), W.BLUE if i % 5 == 0 else LANE) if ok(p) else None


def lane(w):
    pheasant(w, math.radians(134), 765, 218)
    car(w, math.radians(48), 760, 250, CAR)                                # you're doing six miles an hour
    car(w, math.radians(-14), 760, 225, CAR, tall=1.2)
    car(w, math.radians(-72), 755, 215, CAR)
    pheasant(w, math.radians(208), 780, 160)                               # and there's another one
    for i in range(66):
        a = i / 66 * math.tau
        for j in range(-3, 4):
            p = ring(a, 545 - 4 * abs(j), 62 * j); w.part = "lane"; w.plate(p, ring(a, 1), ring(a + math.pi / 2, 1), (57, 7, 47), W.BLUE if j == 0 and i % 3 == 0 else LANE)
        for m in (-1, 1):                                                  # a hedge on both sides
            if m > 0:
                continue
            g = math.radians(212) < a < math.radians(236)
            for k in range(6):
                p = ring(a + 0.02 * math.sin(5 * i + k), 566 + 62 * k + 12 * math.sin(3 * i + k), (290 + 24 * math.sin(2 * i + 3 * k)) * m); w.part = "hedge"
                if not g or k % 2:
                    w.plate(p, W.unit(Z * m + ring(a + math.sin(i + k), 0.5)), ring(a + 0.7 * math.sin(4 * i + k), 1), (48, 10, 62), W.BLUE if (3 * i + 5 * k) % 11 == 0 else LANE)


def build(w):
    lane(w)
    B.first(w, "eye", "bill", "head", "neck", "leg", "wing", "pheasant", "tail", "front", "roof", "wheel", "car", "lane", "hedge")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "bird": {"pos": at(-560, 700, 1000).tolist(), "target": at(-500, 480, 0).tolist(), "fov": 66},
    "car": {"pos": at(300, 1010, 700).tolist(), "target": at(350, 640, 0).tolist(), "fov": 72},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Barley", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Poppy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Hedgehog", "Mass"), ("Swallow", "Time"), ("Bee", "Charge"), ("Hare", "Space"))]
HIVES = []
