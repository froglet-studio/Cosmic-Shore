"""A pika on top of its haystack with one more mouthful, and the core in the middle of the hay.

It weighs as much as an apple. The haystack weighs as much as a goat.
"""
import math

import numpy as np

import bodies as B
import detail as D
from hides import ball, skin
import room
import world as W

KEY = "pika"
SEED = 1115
NAME = "It Has Put Some By"
DESCRIPTION = "It lives among the rocks at the top of a mountain, and it does not sleep through the winter, so all summer long it makes hay. It goes out and comes back with its mouth full of flowers, thirteen thousand times. It lays them out in the sun first. It puts the poisonous ones at the bottom, because those keep, and by the time it gets down to them they are all right. The core is what the hay is round. Fly in at the front of the stack and out by the way the pika goes."
PARTS = {"nucleus": "Mountaintop", "membrane": "Onetopofanother", "cytoplasm": ("Threshing", "streams"), "sky": "Cowherd"}
ORIGIN = {
    "maker": "a living pika at the end of the summer",
    "today": "a creature eats a thing where it finds it",
    "needs": "a creature that carries living things home and dries them, and lives on them when there is nothing left alive",
}
Y = W.unit(np.array([0.0, 0.98, 0.16]))
Z = W.unit(np.array([0.20, 0.0, -0.97]) - Y * (np.array([0.20, 0.0, -0.97]) @ Y))
X = np.cross(Y, Z)
PIKA, FLOWER, HAY = W.TEAMS


def at(x, y, z=0.0):
    return X * x + Y * y + Z * z


def hold(p, lo=474.0, hi=1120.0):
    r = np.linalg.norm(p)
    return p * (min(hi, max(lo, r)) / r)


def tube(w, P, wide, tall, n, pane, look, back=None, lo=480.0, hi=1115.0, thick=18):
    b = B.Body(B.path([hold(p, lo, hi) for p in B.bezier(P, 40)], 30), wide, tall, back=Y if back is None else back)
    skin(w, b, n, pane, thick, look)
    return b



def stack(w):
    """Hay, laid on every way there is, heaped round the core and open at the front."""
    n = 330
    for k, d in enumerate(W.fibonacci(n)):
        x, y, z = d @ X, d @ Y, d @ Z
        if (z > 0.55 and y > -0.50 and abs(x) < 0.7) or (y > 0.86 and x < 0.1):
            continue
        for q in range(2):
            r = 540 + 95 * q + 26 * math.sin(k * 2.7) + 150 * max(0, -y) * q
            a = k * 1.9 + q * 1.4
            u = W.unit(np.cross(d, Y + X * 0.01)); v = np.cross(d, u)
            g = W.unit(u * math.cos(a) + v * math.sin(a) * 0.5)
            L = [hold(d * r + g * s - d * 0.00055 * s * s, 480, 1130) for s in np.arange(-126, 127, 42)]
            w.part = "straw"
            w.rod(L, 24, 13, 41, W.BLUE if (k + q) % 9 == 0 else HAY, normal=d)


def flower(w, root, tip, size, k):
    P = [root, root * 0.6 + tip * 0.4 + Y * 30, tip]
    R = W.resample(np.array([hold(p, 480, 1105) for p in B.bezier(P, 24)]), 38)
    w.part = "stalk"
    w.rod(R, 15, 14, 36, HAY, normal=Z)
    f = W.unit(R[-1] - R[-2]); u = W.unit(np.cross(f, Y + X * 0.2)); v = np.cross(f, u)
    n = (5, 6, 8)[k % 3]
    for q in range(n):
        a = q / n * math.tau
        e = u * math.cos(a) + v * math.sin(a)
        w.part = "petal"
        w.plate(hold(R[-1] + e * size * 0.62 + f * 12, 474, 1138), W.unit(f - e * 0.4), W.unit(e + f * 0.4), (size * 0.52, 18, size * 0.78), W.BLUE if q == 0 and k % 2 else FLOWER)
    w.part = "eye of it"
    w.plate(R[-1] + f * 26, f, u, (size * 0.42, 22, size * 0.42), HAY)


def meadow(w):
    for k in range(34):                                                    # the ones that are still drying
        a = k * 2.39996
        y = -0.72 + 1.35 * ((k * 0.7549) % 1)
        d = W.unit(at(math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)))
        if (d @ Z > 0.45 and abs(d @ X) < 0.6) or d @ Y > 0.62:
            continue
        flower(w, d * 640, d * 900 + Y * 50 * math.sin(k), 78 + 22 * ((k * 0.5698) % 1), k)


def pika(w):
    c = at(-60, 770, 40)
    F = W.unit(at(0.22, -0.10, 0.97)); U = W.unit(Y - F * (Y @ F)); S_ = np.cross(U, F)
    fur = lambda q, d: W.BLUE if q % 12 == 0 else PIKA
    w.part = "back"
    ball(w, c - F * 90, (S_, U, F), (200, 176, 220), 250, (46, 17, 46), fur)
    h = c + F * 200 + U * 10
    w.part = "face"
    ball(w, h, (S_, U, F), (196, 172, 160), 290, (38, 20, 38), fur)
    for m in (-1, 1):
        w.part = "ear"                                                     # round ones
        e = h + S_ * m * 150 + U * 176 - F * 20
        ball(w, e, (S_, U, F), (96, 96, 30), 80, (30, 16, 30), lambda q, d: HAY if d[2] > 0.25 else PIKA)
        w.part = "eye"
        ball(w, h + S_ * m * 112 + U * 50 + F * 124, (S_, U, F), (42, 42, 42), 32, (24, 18, 24), lambda q, d: W.BLUE if d[2] > 0.5 else HAY)
        for j in range(1):
            w.part = "whisker"
            d = W.unit(S_ * m + F * 0.4 + U * (0.45 - 0.2 * j))
            w.rod([hold(h + F * 120 + S_ * m * 40 + d * s, 480, 1138) for s in np.arange(20, 190, 40)], 11, 11, 38, W.BLUE, normal=F)
        w.part = "paw"
        ball(w, c + F * 130 + S_ * m * 90 - U * 160, (S_, U, F), (46, 36, 66), 26, (30, 16, 30), PIKA)
        for j in range(3):                                                 # it can see over it, just
            tip = h + F * (150 - 10 * j) + S_ * m * (250 + 52 * (j % 2)) + U * (56 * j - 190)
            flower(w, h + F * 170 - U * 84 + S_ * m * 24, tip, 82, j + (m > 0))
    w.part = "nose"
    ball(w, h + F * 166 - U * 4, (S_, U, F), (26, 20, 18), 10, (20, 15, 20), FLOWER)


def rocks(w):
    for k in range(17):
        a = k * 2.39996
        r = 330 + 520 * ((k * 0.7549) % 1)
        c = hold(at(r * math.cos(a), -880, r * math.sin(a)), 900, 985)
        R = 118 + 34 * math.sin(k * 2.1)
        n = W.unit(at(0.3 * math.sin(k), 1, 0.3 * math.cos(k)))
        for q, d in enumerate(W.fibonacci(34)):
            e = np.sign(d) * np.abs(d) ** 0.7
            p = c + (X * e[0] * 1.15 + Y * e[1] * 0.62 + Z * e[2]) * R
            w.part = "rock"
            w.plate(hold(p, 480, 1138), W.unit(X * d[0] + Y * d[1] * 1.5 + Z * d[2]), W.unit(X + n * 0.1), (54, 17, 54), W.BLUE if q % 7 == 0 else PIKA if k % 4 == 0 else FLOWER)


def build(w):
    pika(w)
    stack(w)
    meadow(w)
    rocks(w)
    B.first(w, "nose", "eye of it", "eye", "ear", "whisker", "petal", "stalk", "face", "paw", "back", "straw", "rock")
    B.plots(w, W.BED, 9, air=(430, 460))
    B.plots(w, W.LEDGE, 4, air=(700, 1080))
    B.plots(w, W.CLIMB, 5, air=(430, 470))
    B.plots(w, W.BASKET, 6, air=(640, 1050))
    room.open_starts(w)


SHOTS = {
    "whole": {"pos": at(0, 40, 1168).tolist(), "target": at(0, 0, 0).tolist(), "fov": 120},
    "pika": {"pos": at(120, 640, 990).tolist(), "target": at(-20, 760, 200).tolist(), "fov": 92},
    "stack": {"pos": at(900, 120, 700).tolist(), "target": at(60, 80, 0).tolist(), "fov": 110},
    "behind": {"pos": at(-460, 420, -1000).tolist(), "target": at(0, 60, 0).tolist(), "fov": 112},
}
FLORA = [
    {"species": "Edelweiss", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Gentian", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Saxifrage", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Rootvole", "Mass"), ("Bee", "Time"), ("Hobby", "Space"), ("Butterfly", "Charge"))]
HIVES = []
