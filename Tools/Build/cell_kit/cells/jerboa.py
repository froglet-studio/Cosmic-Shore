"""A jerboa in the middle of a hop, all legs and ears, with the core for the rest of it.

It weighs about as much as a letter.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "jerboa"
SEED = 1100
NAME = "It Is Mostly Leg"
DESCRIPTION = "It is a ball of fluff with somebody else's legs on. They are four times too long. It has ears as big as its body and a tail as long as two of it, with a black and white flag on the end to steer by. It never walks. It has just heard something, so it is on its way somewhere else. The core is the ball. Fly down the tail to the flag, then up between the ears."
PARTS = {"nucleus": "Ark", "membrane": "Thisisyourcard", "cytoplasm": ("Tracks", "layers"), "sky": "Somewhereelse"}
ORIGIN = {
    "maker": "living jerboas on the sand at night",
    "today": "a creature goes from one place to the next by the way between",
    "needs": "a creature that is on the ground or in the air and nowhere else, and never where it was going to be",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
FUR, SAND, EARS = W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def fur(w):
    """The ball: open in front, thick everywhere else."""
    for i, d in enumerate(W.fibonacci(620)):
        if d @ Z > 0.50 and abs(d @ Y) < 0.80:
            continue
        p = X * (d @ X) * 505 + Y * (d @ Y) * 490 + Z * (d @ Z) * 520
        g = W.unit(-Y * 0.4 - X * 0.9 - d * ((-Y * 0.4 - X * 0.9) @ d))
        w.part = "fur"
        w.plate(p, W.unit(d - g * 0.30), g, (40, 8, 78), SAND if d @ Y < -0.45 else W.BLUE if i % 17 == 0 else FUR)


def head(w):
    c = at(520, 400, 360)
    F = W.unit(at(0.74, -0.08, 0.66)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    w.part = "head"
    ball(w, c, (S_, U, F), (176, 166, 200), 230, (40, 16, 44), lambda q, d: SAND if d[1] < -0.42 else W.BLUE if q % 19 == 0 else FUR)
    w.part = "nose"
    ball(w, c + F * 212 - U * 34, (S_, U, F), (34, 30, 30), 18, (20, 15, 20), EARS)
    for m in (-1, 1):
        w.part = "eye"
        ball(w, c + S_ * m * 138 + F * 96 + U * 40, (X, Y, Z), (66, 72, 66), 52, (30, 18, 30), lambda q, d: W.BLUE if d @ W.unit(at(0.2, 0.3, 1)) > 0.80 else EARS)
        for q in range(5):
            d = W.unit(S_ * m + F * (0.5 - 0.22 * q) + U * (0.35 * (q - 2)))
            w.part = "whisker"
            w.rod([hold(c + F * 170 + S_ * m * 40 - U * 30 + d * L, 480, 1138) for L in (40, 110, 180, 250)], 11, 11, 68, W.BLUE, normal=U)
        root = c + S_ * m * 96 + U * 120 - F * 50                          # and these
        d = W.unit(U * 1.0 + S_ * m * 0.40 - F * 0.34)
        n = W.unit(Z + X * 0.35 + S_ * m * 0.35 - d * ((Z + X * 0.35 + S_ * m * 0.35) @ d))
        g = np.cross(n, d)
        L = 520
        for q in range(10):
            t = (q + 0.5) / 10
            wd = 300 * math.sin(math.pi * min(1, 0.10 + 0.84 * t)) ** 0.7
            k = max(2, round(wd / 46))
            for j in range(k):
                u = (j + 0.5) / k * 2 - 1
                w.part = "ear"
                w.plate(hold(root + d * L * t + g * u * wd / 2 + n * 60 * u * u, 470, 1138), W.unit(n - g * u * 0.7), d, (wd / k * 0.92, 30, 38), FUR if abs(u) > 0.72 or q == 9 else W.BLUE if j == k // 2 and k % 2 else EARS)
    return c


def legs(w):
    def limb(P, r, part, dom, k=5):
        R = W.resample(np.array([hold(p, 500, 1125) for p in B.bezier(P, 40)]), 40)
        b = B.Body(B.path(R), r, None)
        skin(w, b, max(5, len(R)), 34, 16, lambda s, f, i, q: (part, W.BLUE if i % k == 0 else dom))
        return R
    for m, sw in ((-1, 0), (1, 1)):
        hip = at(-120 - 160 * sw, -420, 150 * m + 80)
        w.part = "thigh"
        ball(w, hip * 1.18, (Z, Y, X), (110, 170, 150), 90, (42, 17, 42), FUR)
        knee = at(330 - 330 * sw, -640, 200 * m + 160)
        heel = at(-120 - 560 * sw, -770 + 60 * sw, 200 * m + 160)
        toe = at(400 - 760 * sw, -960 + 20 * sw, 200 * m + 160)
        limb([hip * 1.15, (hip * 1.15 + knee) / 2 + at(60, 0, 0), knee], [(0, 96), (1, 46)], "leg", FUR)
        limb([knee, (knee + heel) / 2, heel], [(0, 46), (1, 28)], "leg", FUR)
        R = limb([heel, (heel + toe) / 2 + at(0, 20, 0), toe], [(0, 34), (1, 34)], "long foot", EARS, 4)
        g = W.unit(R[-1] - R[-2])
        for j in (-1, 0, 1):
            e = W.unit(g + Z * 0.42 * j + X * 0.5)
            w.part = "toe"
            w.rod([hold(R[-1] + e * L, 500, 1138) for L in (26, 64, 102, 136)], 34, 22, 37, EARS, normal=Y, taper=lambda t: 1.2 - 0.6 * t)
        a = at(520, 60, 230 * m + 160)                                     # hands, tucked away
        w.part = "hand"
        w.rod(W.resample(np.array([hold(p, 500, 1100) for p in (a, a + at(120, -90, 20), a + at(170, -30, 40))]), 34), 36, 30, 32, FUR, normal=Z)


def tail(w):
    P = [at(-500, 60, -60), at(-860, 180, -120), at(-1010, 420, 60), at(-820, 700, 160), at(-520, 900, 120)]
    R = W.resample(np.array([hold(p, 520, 1080) for p in B.bezier(P, 80)]), 40)
    b = B.Body(B.path(R), [(0, 46), (0.4, 26), (1, 24)], None)
    skin(w, b, len(R), 30, 15, lambda s, f, i, q: ("tail", W.BLUE if i % 4 == 0 else FUR))
    n = len(R)
    for i in range(int(n * 0.68), n):                                      # the flag, black and then white
        z = W.unit(R[min(n - 1, i + 1)] - R[i - 1])
        t = (i - n * 0.68) / (n * 0.32)
        u = W.unit(np.cross(z, Z))
        for m in (-1, 1):
            for q in range(4):
                d = W.unit(u * m + z * (0.75 - 0.05 * q) + Z * 0.35 * (-1) ** (i + q))
                w.part = "flag"
                w.plate(hold(R[i] + d * (34 + 36 * q * (0.6 + 0.5 * math.sin(math.pi * min(1, t + 0.1)))), 480, 1140), W.unit(np.cross(d, np.cross(z, d) + Z * 0.01)), d, (34, 12, 36), EARS if t < 0.52 else SAND)


def ground(w):
    for i in range(-18, 19):
        for j in range(-18, 19):
            x, z = 60 * i, 60 * j + 30 * (i % 2)
            y = -1035 + 22 * math.sin((x + 0.5 * z) / 88) + 0.00016 * (x * x + z * z)
            p = at(x, y, z)
            r = np.linalg.norm(p)
            if r > 1122 or math.sin((x + 0.5 * z) / 88) < -0.80:
                continue
            w.part = "ground"
            w.plate(p, W.unit(at(-0.25 * math.cos((x + 0.5 * z) / 88), 1, 0)), Z, (52, 10, 54), W.BLUE if math.sin((x + 0.5 * z) / 88) > 0.93 else SAND)


def build(w):
    head(w)
    legs(w)
    tail(w)
    fur(w)
    ground(w)
    B.first(w, "eye", "nose", "whisker", "ear", "head", "toe", "long foot", "leg", "thigh", "hand", "flag", "tail", "fur", "ground")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "face": {"pos": at(860, 420, 780).tolist(), "target": at(300, 440, 100).tolist(), "fov": 105},
    "flag": {"pos": at(-820, 520, 760).tolist(), "target": at(-420, 260, 0).tolist(), "fov": 112},
    "feet": {"pos": at(420, -640, 860).tolist(), "target": at(-120, -420, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Hoodia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Lithops", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Ocotillo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PricklyPear", "element": "Charge", "count": 4, "cap": 7, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Jerboa", "Time"), ("Owl", "Space"), ("Sidewinder", "Charge"), ("Beetle", "Mass"))]
HIVES = []
