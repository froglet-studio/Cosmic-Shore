"""A condor seen from under him, with his wings bent right round the core and every finger of them spread.

He is not doing anything. He does not have to.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "condor"
SEED = 1013
NAME = "He Has Not Flapped All Day"
DESCRIPTION = "A condor can stay up all day without moving anything but the feathers at the ends of its wings. The core is warm, the warm air goes up, and the condor is standing on it. Fly along the whole length of a wing from one set of fingers to the other, slip between the fingers, and come down round the core to the mountains."
PARTS = {"nucleus": "Dirigible", "membrane": "Seacliff", "cytoplasm": ("Nohurry", "layers"), "sky": "Onlyresting"}
ORIGIN = {
    "maker": "a living condor and the air over a warm hill",
    "today": "everything that flies pays for staying up",
    "needs": "a lift: air that rises over the core, so a creature with wings wide enough can stay up for nothing as long as it stays in it",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FLIGHT, SKIN, ROCK = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b


PLANE = 170.0


def spot(a, r, dz=0.0):
    """A place on the wings: `a` round from the top, `r` out from the core."""
    return at(r * math.sin(a), r * math.cos(a), PLANE + dz)


def wing(w, m):
    n = 34
    for i in range(n):
        t = (i + 0.5) / n
        a = m * (0.20 + 1.62 * t)
        d = W.unit(spot(a, 1.0) - Z * PLANE)
        d = W.unit(at(math.sin(a), math.cos(a), 0))
        g = at(math.cos(a), -math.sin(a), 0) * m
        r0 = 560 + 40 * math.sin(math.pi * t)
        lean = W.unit(d - g * 0.12)
        # the arm, thick along the front
        w.part = "arm"
        for k_, z in ((0, 26), (1, -26)):
            w.plate(spot(a, r0 + 14 * k_, z), W.unit(Z * (1 if k_ == 0 else -1) - d * 0.6), g, (62, 24, (r0 * 1.62 / n) * 0.90), FLIGHT if i % 6 else W.BLUE)
        for j in range(3):                                                 # small feathers, the white patch
            w.part = "covert"
            w.plate(spot(a, r0 + 72 + 54 * j, 12 - 9 * j), W.unit(Z + d * 0.12), lean, ((r0 + 60 * j) * 1.62 / n * 0.90, 15, 50), W.BLUE if j < 2 and t > 0.18 else FLIGHT)
        L = 205 - 60 * abs(t - 0.45)
        for j in range(4):                                                 # long ones
            r = r0 + 236 + L * (j + 0.0) / 4
            if math.hypot(r, PLANE) < 1120:
                w.part = "flight"
                w.plate(spot(a, r, -16 - 7 * j + 9 * (i % 2)), W.unit(Z + g * 0.2 * (-1) ** i), lean, (r * 1.62 / n * 0.80, 14, L / 4 * 0.90), FLIGHT if j < 3 else ROCK)
    # seven fingers
    root = spot(m * 1.80, 650, 0)
    for i in range(8):
        b = 0.05 + 0.215 * i
        a = m * 1.80
        d_out = at(math.sin(a), math.cos(a), 0)
        g = at(math.cos(a), -math.sin(a), 0) * m
        v = W.unit(d_out * math.sin(b * 0.95 + 0.0) + g * math.cos(b * 0.95) + Z * (0.30 - 0.05 * i))
        P = [root + d_out * (24 * i) + v * L + Z * 0.0005 * L * L for L in np.linspace(60, 480 - 14 * abs(i - 3), 11)]
        w.part = "finger"
        for j in range(10):
            p, q = P[j], P[j + 1]
            if 500 < np.linalg.norm(q) < 1130:
                g_ = W.unit(q - p)
                nn = W.unit(Z - g_ * (Z @ g_))
                w.plate((p + q) / 2, nn, g_, (52 - 2.2 * j, 17, np.linalg.norm(q - p) * 0.92), W.BLUE if j == 1 else ROCK if j > 6 else FLIGHT)


def body(w):
    P = (at(0, 1040, 130), at(0, 920, 170), at(0, 760, 200), at(0, 650, 230))
    tube(w, P, [(0, 60), (0.35, 128), (0.75, 122), (1, 74)], [(0, 46), (0.35, 104), (0.75, 104), (1, 66)], 9, 42, lambda s, f, i, q: ("body", FLIGHT if (i + 3 * q) % 9 else W.BLUE), back=Z, lo=520, hi=1130, thick=16)
    w.part = "collar"
    for i in range(24):                                                    # the white ruff
        f = math.tau * i / 24
        d = X * math.cos(f) + Z * math.sin(f)
        for j in (0, 1):
            w.plate(at(0, 622 + 26 * j, 238) + d * (74 + 20 * j), W.unit(Y * (-1 + 0.2 * j) + d * 0.5), d, (21, 20, 42), W.BLUE)
    N = (at(0, 610, 250), at(10, 560, 330), at(60, 520, 400))
    tube(w, N, [(0, 42), (1, 38)], [(0, 42), (1, 38)], 5, 26, lambda s, f, i, q: ("neck", SKIN), back=Z, lo=500, hi=1130, thick=26)
    h = at(96, 492, 432)
    g = W.unit(at(0.72, -0.55, 0.35))
    o = W.unit(at(0.5, 0.8, 0.2) - g * (at(0.5, 0.8, 0.2) @ g))
    s_ = np.cross(o, g)
    w.part = "head"
    ball(w, h, (s_, o, g), (58, 58, 78), 60, (30, 26, 30), SKIN)
    for m in (-1, 1):
        w.part = "eye"
        w.plate(h + s_ * m * 62 + g * 22 + o * 10, s_ * m, g, (26, 20, 26), W.BLUE)
    w.part = "comb"
    w.rod([h + g * L + o * 74 for L in (-20, 14, 48, 80)], 24, 40, 31, SKIN, normal=s_)
    w.part = "bill"
    w.rod([h + g * L - o * (0.0022 * max(0, L - 90) ** 2) for L in (86, 116, 146, 172, 194)], 34, 34, 27, ROCK, normal=o, taper=lambda t: 1.2 - 0.6 * t)
    for i in range(11):                                                    # the tail, over the top
        v = W.unit(at((i - 5) * 0.16, 1, -0.6))
        w.part = "tail"
        w.rod([hold(at((i - 5) * 22, 960, 60) + v * L, 520, 1128) for L in (30, 76, 122, 166)], 33, 14, 42, FLIGHT if i % 2 else W.BLUE, normal=Z)


def hills(w):
    """Sharp ones, and a long way down."""
    for i, (x, z, h) in enumerate(((-420, 160, 330), (0, 60, 420), (420, 180, 300), (-150, -420, 330), (300, -420, 280))):
        base = -1010 + 0.00035 * (x * x + z * z)
        top = at(x, base + h, z)
        for k in range(7):
            f = math.tau * k / 7 + i
            for j in range(5):
                t = (j + 0.6) / 5
                r = 34 + 200 * t
                p = top + at(r * math.cos(f), -h * t, r * math.sin(f))
                if not 540 < np.linalg.norm(p) < 1130:
                    continue
                d = at(math.cos(f), 0, math.sin(f))
                w.part = "snow" if j == 0 else "rock"
                dn = W.unit(d * 210 - Y * h)
                w.plate(p, W.unit(d * h + Y * 210), dn, (math.tau * r / 7 * 0.74, 16, h / 5 * 0.92), W.BLUE if j == 0 else SKIN if j < 3 else ROCK)


def build(w):
    for m in (-1, 1):
        wing(w, m)
    body(w)
    hills(w)
    B.first(w, "eye", "bill", "comb", "head", "neck", "collar", "body", "finger", "arm", "covert", "flight", "tail", "snow", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 60, 1168).tolist(), "target": at(0, 60, 0).tolist(), "fov": 120},
    "face": {"pos": at(420, 560, 940).tolist(), "target": at(20, 640, 260).tolist(), "fov": 92},
    "fingers": {"pos": at(520, -420, 900).tolist(), "target": at(560, 60, 160).tolist(), "fov": 104},
    "above": {"pos": at(-620, 760, -560).tolist(), "target": at(0, 160, 120).tolist(), "fov": 108},
}
FLORA = [
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cholla", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
    {"species": "Edelweiss", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "RockJasmine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Osprey", "Space"), ("Tern", "Time"), ("Monitor", "Mass"), ("Hummingbird", "Charge"))]
HIVES = []
