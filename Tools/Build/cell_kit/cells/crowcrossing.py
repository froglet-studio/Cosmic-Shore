"""A road going right round the core with cars on it and four crows standing at the crossing, waiting for the lights.

They've each brought a walnut.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "crowcrossing"
SEED = 1571
NAME = "Wait for the Green Man"
DESCRIPTION = "You can't open a walnut. Not if you're a crow. You can drop it, and it bounces. So one of them put one down in the road and stood back, and a van came. That's a very good way of opening a walnut. And there it was, all over the tarmac, and there was a bus coming. So it thought about that. And now they do it at the crossing. They sit on the wire and they wait till the lights go red, and they hop down with everybody else, and they put the nut in front of a wheel. And they go back to the kerb. It goes green, the cars go, there's a crunch. And they wait. They let the bus go. It goes red again, and the little man comes on, and they walk out, they don't hurry, and they have their dinner in front of eleven cars. There's a taxi driver in Sendai who always lines his wheel up. One of them nods."
SUBJECT = "Carrion crows in Sendai, Japan, using cars at a pedestrian crossing to crack walnuts, waiting for the traffic lights."
PARTS = {"nucleus": "Everybodyacross", "membrane": "Motorworks", "cytoplasm": ("Eggshell", "even"), "sky": "Noneofyourbusiness"}
ORIGIN = {
    "maker": "living crows, and other people's cars",
    "today": "somebody who's thought about it",
    "needs": "a crossing by the driving school in Sendai, at half past eight",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
ROAD, CAR, CROW = W.TEAMS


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


def rd(w, V, *a, **k):
    """a rod through the points that are inside the world"""
    V = [v for v in V if 484 < np.linalg.norm(v) < 1125]
    if len(V) > 1:
        w.rod(V, *a, **k)


def flier(w, c, f, n, k, col, tip, tag, flap=0.0):
    """a bird on the wing, seen flat: c its middle, f where it goes, n the side that faces you"""
    s = np.cross(n, f); P = curve([c - f * k * 0.50, c - f * k * 0.1, c + f * k * 0.35, c + f * k * 0.62], 500, 1100, max(13, k * 0.13)); tube_(w, P, [(0, k * 0.07), (0.4, k * 0.19), (0.75, k * 0.13), (1, k * 0.07)], tag, k * 0.13, 13, lambda t, g, i, q: W.BLUE if i % 4 == 3 else col, n)
    h = c + f * k * 0.74; w.part = tag + "head"; ball(w, h, (s, n, f), (k * 0.10, k * 0.10, k * 0.13), 22, (k * 0.09, 13, k * 0.09), lambda i, d: tip); w.part = tag + "bill"; rd(w, [h + f * k * (0.15 + 0.08 * i) for i in range(2)], k * 0.07, k * 0.06, k * 0.08, W.BLUE)
    for m in (-1, 1):
        for i in range(1, 8):
            t = i / 7; b = c + s * m * k * (0.12 + 0.95 * t) + f * k * (0.22 + 0.10 * math.sin(math.pi * t) - 0.26 * t * t) + n * flap * k * t; L = 3 if t < 0.8 else 2
            for j in range(L):
                p = b - f * k * 0.17 * j; w.part = tag + "wing"
                if 484 < np.linalg.norm(p) < 1112:
                    w.plate(p, W.unit(n - s * m * flap), f, (k * 0.125, 13, k * 0.15), W.BLUE if j == L - 1 and i % 2 else tip if t > 0.8 else col)
    for j in (-1, 0, 1):
        w.part = tag + "tail"; rd(w, [c - f * k * (0.55 + 0.11 * i) + s * j * k * (0.05 + 0.04 * i) for i in range(3)], k * 0.09, 13, k * 0.10, lambda i, *_: W.BLUE if i == 2 else col, normal=n)


def road(w):
    for k in range(5):
        r = 560 + 92 * k; n = int(math.tau * r / 94)
        for i in range(n):
            a = i / n * math.tau; dg = math.degrees(a) % 90; w.part = "road"
            if 34 < dg < 56:
                continue
            w.plate(ring(a, r, -60), Z, ring(a, 1), (math.tau * r / n * 0.90, 15, 84), W.BLUE if k == 2 and i % 2 == 0 else ROAD)
    for q in range(4):                                                     # they do it at the crossing
        for j in range(5):
            a = math.radians(90 * q + 37 + 4 * j); w.part = "stripe"
            for k in range(5):
                w.plate(ring(a, 560 + 92 * k, -56), Z, ring(a, 1), (34, 17, 84), W.BLUE if j % 2 == 0 else ROAD)
        for e, r in ((-15, 500), (15, 1010)):                              # the little man comes on
            a = math.radians(90 * q + 45 + e); b = ring(a, r, 0); w.part = "light"; w.rod([b + Z * 30 * i for i in range(6)], 20, 20, 30, CAR); c = b + Z * 205
            for m in range(3):
                w.plate(c + Z * 34 * m, W.unit(ring(a + 1.3, 1)), Z, (46, 40, 30), W.BLUE if m == 1 else CAR)


def car(w, a, r, k, way):
    f = ring(a + way * math.pi / 2, 1); s = ring(a, 1); c = ring(a, r, 14)
    for i in range(9):
        x = (i - 4) * 27 * k; top = 62 if 2 < i < 7 else 34
        for j in range(-2, 3):
            w.part = "car"; w.plate(c + f * x + s * j * 23 * k + Z * top * k, W.unit(Z + f * (0.5 if i in (6, 7) else -0.5 if i in (2, 3) else 0)), f, (21 * k, 14, 25 * k), W.BLUE if i in (2, 7) else CAR)
        for m in (-1, 1):
            w.plate(c + f * x + s * m * 60 * k + Z * (top * 0.45) * k, s * m, f, (top * 0.7 * k, 14, 25 * k), W.BLUE if 3 < i < 6 else CAR)
    for x in (-68, 68):
        for m in (-1, 1):
            for i in range(7):
                e = i / 7 * math.tau; w.part = "wheel"; w.plate(c + f * x * k + s * m * 72 * k + (f * math.cos(e) + Z * math.sin(e)) * 20 * k, W.unit(f * math.cos(e) + Z * math.sin(e)), s, (17 * k, 14, 19 * k), ROAD)


def crow(w, c, f, k, nut):
    s = np.cross(Z, f); P = curve([c - f * k * 0.62 + Z * k * 0.34, c - f * k * 0.2 + Z * k * 0.52, c + f * k * 0.22 + Z * k * 0.66, c + f * k * 0.42 + Z * k * 0.86], 484, 1110, 17); tube_(w, P, [(0, k * 0.14), (0.4, k * 0.30), (0.75, k * 0.28), (1, k * 0.18)], "crow", k * 0.15, 14, lambda t, g, i, q: W.BLUE if i % 5 == 4 else CROW, Z)
    h = c + f * k * 0.62 + Z * k * 1.10; w.part = "crowhead"; ball(w, h, (s, Z, f), (k * 0.19, k * 0.18, k * 0.22), 46, (k * 0.13, 14, k * 0.13), lambda i, d: CROW); w.part = "crowbill"; rd(w, [h + f * k * (0.24 + 0.09 * i) - Z * k * 0.02 * i * i for i in range(4)], k * 0.12, k * 0.11, k * 0.09, lambda i, *_: W.BLUE if i == 3 else CROW, taper=lambda t: 1.3 - 0.7 * t)
    for m in (-1, 1):
        o = W.unit(s * m + Z * 0.3 + f * 0.4); w.part = "croweye"; w.plate(h + o * k * 0.22, o, Z, (k * 0.09, 17, k * 0.09), W.BLUE); w.part = "crowleg"; rd(w, [c + s * m * k * 0.13 + Z * k * (0.02 + 0.12 * i) for i in range(4)], 16, 16, k * 0.11, CAR)
        w.part = "crowwing"; rd(w, [c + f * k * (0.24 - 0.17 * i) + s * m * k * 0.31 + Z * k * (0.68 - 0.07 * i) for i in range(6)], k * 0.24, 15, k * 0.17, lambda i, *_: W.BLUE if i in (2, 5) else CROW, normal=s * m)
    for j in (-1, 0, 1):
        w.part = "crowtail"; rd(w, [c - f * k * (0.66 + 0.13 * i) + s * j * k * (0.06 + 0.03 * i) + Z * k * (0.32 - 0.03 * i) for i in range(4)], k * 0.12, 13, k * 0.12, lambda i, *_: W.BLUE if i == 3 else CROW, normal=Z)
    if nut:                                                                # you can't open a walnut
        w.part = "nut"; ball(w, h + f * k * 0.64 - Z * k * 0.12, (s, Z, f), (k * 0.14, k * 0.14, k * 0.14), 26, (k * 0.12, 13, k * 0.12), lambda i, d: W.BLUE if abs(d[0]) < 0.2 else CAR)


def build(w):
    road(w)
    for q in range(4):
        a = math.radians(90 * q + 45); crow(w, ring(a, 750 if q % 2 else 700, -30), W.unit(ring(a, -1 if q % 2 else 1) + ring(a + 1.57, 0.9)), 330, q % 2 == 0)
        for j, (e, r, way) in enumerate(((20, 640, 1), (38, 640, 1), (24, 880, -1), (41, 880, -1))):
            car(w, math.radians(90 * q + 45 + e * (1 if way < 0 else 1) + (0 if way < 0 else 0)), r, 0.98, -way)
        for i in range(7):                                                 # and they have their dinner
            e = a + 0.05 * math.sin(3 * i); w.part = "bits"; w.plate(ring(e, 900 + 13 * i, -36 + 3 * (i % 2)), W.unit(Z + ring(i, 0.4)), ring(2.3 * i, 1), (20, 12, 26), W.BLUE if i % 3 == 0 else CAR)
    B.first(w, "croweye", "nut", "crowbill", "crowhead", "crowwing", "crow", "crowleg", "crowtail", "light", "car", "wheel", "bits", "stripe", "road")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "crow": {"pos": at(300, 900, 640).tolist(), "target": at(500, 500, 120).tolist(), "fov": 84},
    "wait": {"pos": at(-860, -240, 560).tolist(), "target": at(-500, -500, 80).tolist(), "fov": 84},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Ivy", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Crocus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Thistle", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Mouse", "Mass"), ("Moth", "Time"), ("Gull", "Charge"), ("Beetle", "Space"))]
HIVES = []
