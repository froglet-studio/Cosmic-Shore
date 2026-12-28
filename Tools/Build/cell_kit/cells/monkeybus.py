"""The front of a bus with a monkey at the wheel, and the core's in the middle of the wheel.

Everybody's sat very still. He's a better driver than Raymond.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "monkeybus"
SEED = 1705
NAME = "He Has Gone Straight Past My Stop"
DESCRIPTION = "It's a bus in India, and it's having its break. And the driver's had a lie down on the back seat, and he's left the key in. And there's a monkey. It's always round the bus station, that one, it does windows. And it's got in, and it's sat down, and it's had a look at everything. And it's turned the key. It'd been watching, you see. It'd been watching for years. And it's got it in second. And it's off. It's gone out of the bus station and it's had two parked cars. And the driver's woken up. He's woken up because it's moving, and he's thought, well, if I'm on the back seat. And he's gone running down the inside. And there's a lady sat there with her shopping, she hadn't got off. And she's got her ticket out. She's holding it up. And it jumped out of the window in the end. They never got it. It had the inspector's hat on."
SUBJECT = "A macaque monkey that stole a bus and drove it, hands on the steering wheel, passengers in their seats"
PARTS = {"nucleus": "Parksanywhere", "membrane": "Walkingthedog", "cytoplasm": ("Leaf", "streams"), "sky": "Notrealatall"}
ORIGIN = {
    "maker": "a living macaque, and a bus with the key left in",
    "today": "a lady with her ticket out",
    "needs": "a bus station in Uttar Pradesh, at about dinner time",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
BUS, SEATS, MONKEY = W.TEAMS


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


def eye_(w, c, o, u, k, dark, tag="eye"):
    w.part = tag; w.plate(c, o, u, (k, 22, k), dark); w.plate(c + o * 22, o, u, (k * 0.5, 17, k * 0.5), W.BLUE)


def disc_(w, c, n, r, col, tag, m=10, th=14):
    """a flat round of two rows"""
    g = W.unit(np.cross(n, Y + X * 0.013)); h = np.cross(g, n); w.part = tag
    for rr, k in ((0.72, m), (0.28, max(4, m // 3))):
        for i in range(k):
            e = i / k * math.tau; o = g * math.cos(e) + h * math.sin(e); p = c + o * r * rr
            if 484 < np.linalg.norm(p) < 1135:
                w.plate(p, n, o, (math.tau * r * rr / k * 0.88, th, r * 0.42), col)


def man_(w, b, k, f, coat, skin, tag):
    """somebody standing: b the hem of the coat, k how tall the coat is, f where they look"""
    s = W.unit(np.cross(Y, f)); n = max(3, int(k / 34))
    for j in range(n):
        t = j / (n - 1); r = k * (0.33 - 0.13 * t)
        m = max(8, int(math.tau * r / 38))
        for i in range(m):
            a = i / m * math.tau; o = s * math.cos(a) + f * math.sin(a); p = b + Y * k * t + o * r; w.part = tag
            if 484 < np.linalg.norm(p) < 1130:
                w.plate(p, o, Y, (math.tau * r / m * 0.86, 20, k / (n - 1) * 0.84), W.BLUE if j == n - 2 and i % 3 == 0 else coat)
    h = b + Y * k * 1.26; w.part = tag + "face"; ball(w, h, (s, Y, f), (k * 0.15, k * 0.18, k * 0.16), 46, (k * 0.09, 17, k * 0.09), lambda i, d: coat if d[1] > 0.35 or d[2] < -0.3 else skin); return h, s


def hd(w, c, f, R, n, k, look, part="head"):
    """a round head that looks along f; gives back its side and its up"""
    s = W.unit(np.cross(Y, f)); u = np.cross(f, s); w.part = part; ball(w, c, (s, u, f), R, n, k, look); return s, u


def monkey(w):
    c = at(0, 700, 60); f = W.unit(at(0.14, -0.16, 0.98)); s, u = hd(w, c, f, (168, 160, 140), 300, (38, 28, 38), lambda i, d: W.BLUE if i % 17 == 0 else MONKEY); w.part = "muzzle"; ball(w, c + f * 142 - u * 58, (s, u, f), (92, 72, 62), 70, (32, 28, 32), lambda i, d: W.BLUE if abs(d @ u + 0.2) < 0.12 else SEATS)
    P = curve([at(0, 560, -80), at(0, 400, -330), at(0, 40, -520)], 520, 800, 22); tube_(w, P, [(0, 170), (1, 250)], "monkey", 44, 20, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else MONKEY, X); w.part = "brow"; rd(w, [c + s * (-96 + 27 * k) + u * (62 + 10 * math.cos(1.0 * k)) + f * (130 - 2.0 * (k - 3.5) ** 2) for k in range(8)], 38, 34, 26, MONKEY)
    for m in (-1, 1):
        eye_(w, c + s * m * 60 + u * 18 + f * 126, W.unit(f + s * m * 0.2), u, 50, BUS); w.part = "ear"
        for r, n, k, C in ((70, 13, 42, MONKEY), (30, 6, 34, SEATS)):
            for i in range(n):
                a = i / n * math.tau; o = s * math.cos(a) + u * math.sin(a); w.plate(c + s * m * 208 + o * r, W.unit(f + s * m * 0.3), o, (math.tau * r / n * 0.86, 40, k), C)
        A = curve([at(170 * m, 530, -60), at(400 * m, 480, 60), at(610 * m, 330, 170), at(585 * m, 170, 260)], 560, 900, 21); w.part = "arm"; tube_(w, A, [(0, 82), (1, 60)], "arm", 34, 22, lambda t, f1, i, q: W.BLUE if i % 6 == 5 else MONKEY, Z)
        for g in range(4):
            w.part = "finger"; rd(w, [ring(math.radians(90 - m * (74 + 5 * g)), 604 - 24 * k, 290) for k in range(5)], 32, 34, 24, lambda k, *_: W.BLUE if k == 4 else SEATS)


def bus(w):                                                                # it's had a look at everything
    for r, n, k, C in ((520, 60, 52, BUS), (574, 64, 48, W.BLUE)):
        for i in range(n):
            a = i / n * math.tau; w.part = "wheel"; w.plate(ring(a, r, 220), W.unit(Z + ring(a, 0.4 if r > 550 else -0.4)), ring(a, 1), (math.tau * r / n * 0.88, 44, k), C)
    H = lambda a: (abs(math.cos(a)) ** 5 / 840 ** 5 + abs(math.sin(a)) ** 5 / 900 ** 5) ** (-0.2)
    for j, z in enumerate((330, 255, 180, -120, -195)):
        for i in range(84):
            a = i / 84 * math.tau; p = ring(a, H(a), z); w.part = "bus"
            if np.linalg.norm(p) < 1106:
                w.plate(p, W.unit(ring(a, 1)), Z, (H(a) * math.tau / 84 * 0.95, 34, 70), W.BLUE if j == 0 or i % 21 == 0 else BUS)
    for i in range(-10, 11):
        for j in range(5):
            p = at(76 * i, -620 - 58 * j, 370); w.part = "front"
            if np.linalg.norm(p) < 1104 and abs(76 * i) < 830:
                w.plate(p, Z, Y, (71, 26, 54), W.BLUE if j == 0 or (j == 3 and abs(i) < 4) else BUS)
    for m in (-1, 1):
        for r, n, k, C in ((96, 18, 40, W.BLUE), (54, 11, 38, SEATS), (16, 4, 30, W.BLUE)):
            for i in range(n):
                a = i / n * math.tau; w.part = "lamp"; w.plate(at(560 * m, -740, 420) + ring(a, r), Z, ring(a, 1), (math.tau * r / n * 0.86, 36, k), C)
        w.part = "mirror"; rd(w, [at((860 + 20 * k) * m, 520 - 34 * k, 390) for k in range(7)], 74, 30, 33, lambda k, *_: W.BLUE if k % 3 == 1 else SEATS, normal=Z)
    for q, (x, z) in enumerate(((-620, -350), (-380, -560), (400, -560), (630, -350))):   # everybody's sat very still
        man_(w, at(x, -330, z), 480, W.unit(at(-0.1 * x / 600, 0.1, 1)), SEATS, MONKEY, "man")
        w.part = "seat"
        for i in range(-2, 3):
            for j in range(4):
                p = at(x + 50 * i, -560 - 54 * j, z + 130); w.plate(p, Z, Y, (46, 30, 50), W.BLUE if j == 0 else SEATS) if 500 < np.linalg.norm(p) < 1100 else None
    w.part = "ticket"; rd(w, [at(-560, 250 + 30 * k, -300) for k in range(6)], 66, 26, 28, lambda k, *_: W.BLUE if k in (1, 4) else BUS, normal=Z)


def build(w):
    monkey(w)
    bus(w)
    B.first(w, "eye", "brow", "muzzle", "head", "ear", "finger", "arm", "wheel", "lamp", "mirror", "bus", "front", "monkey", "ticket", "manface", "man", "seat")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(240, 680, 1220).tolist(), "target": at(20, 560, 120).tolist(), "fov": 80},
    "seats": {"pos": at(-560, -120, 1120).tolist(), "target": at(-160, -60, -60).tolist(), "fov": 92},
    "behind": {"pos": at(-420, 420, -1000).tolist(), "target": at(0, 0, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hibiscus", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Lotus", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Honesty", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Macaw", "Mass"), ("Butterfly", "Time"), ("Moth", "Charge"), ("Beetle", "Space"))]
HIVES = []
