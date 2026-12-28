"""A bee's sting, left behind in somebody's arm and still at work, with the core for the bulb of poison.

It is a pump with nobody attached. Two saws slide past each other in a groove, and every barb that catches pulls the rest a little deeper. The bee is
already on her way, a good deal lighter, and her sisters have been told.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball, bend, hide, limb

KEY = "sting"
SEED = 1301
NAME = "She Left Something Behind"
DESCRIPTION = "A bee has stung somebody, and gone, and this is the part that stayed. It has not noticed. It goes on pumping, and sawing itself in, one side and then the other, for about a minute, and it is also shouting for the others in the only way it can, which is a smell of bananas. Down between the straps, into the groove, past the barbs and out under the skin. Then up again, quickly. They have smelt it."
ORIGIN = {
    "maker": "one animal, once",
    "today": "a creature's stinger is a danger prism on its own body, and it dies with it",
    "needs": "a stinger that stays where it struck, goes on working by itself, and calls others of its kind to the place",
}
SAW, SKIN, BEE = W.TEAMS
DOWN = W.unit([0.20, -1.0, 0.10])
UP = -DOWN
FRONT = W.unit(np.array([0.10, 0.0, 1.0]) - UP * (np.array([0.10, 0.0, 1.0]) @ UP))
SIDE = np.cross(UP, FRONT)
FLOOR = -640.0                                                              # how far below the core the skin lies


def way(a):
    return FRONT * math.cos(a) + SIDE * math.sin(a)


def bulb(w):
    """The bulb in its straps of muscle: fourteen from pole to pole, with slots between them wide enough to look in by, and two pale girdles."""
    n = 14
    for j in range(n):
        a = math.tau * j / n
        for i in range(24):
            t = (i + 0.5) / 24
            b = 0.20 + 2.45 * t
            o = UP * math.cos(b) + way(a) * math.sin(b)
            g = -UP * math.sin(b) + way(a) * math.cos(b)
            r = 488 + 16 * math.sin(5 * t * math.pi + (j % 2) * math.pi)                 # half of them are pulling
            wide = math.tau * r * math.sin(b) / n * (0.66 + 0.10 * (j % 2))
            w.part = "strap"
            for m in (-1, 1):
                w.plate(o * r + np.cross(o, g) * m * wide * 0.25, W.unit(o + np.cross(o, g) * m * 0.22), g, (wide * 0.46, 15, 2.45 * r / 24 * 0.91), W.BLUE if i in (7, 16) else BEE)


def groove(w):
    """The sheath: a trough open to the front, wide at the bulb and a point at the end."""
    zs = np.linspace(-500, -1120, 17)
    for i in range(16):
        z, z1 = zs[i], zs[i + 1]
        t = i / 15
        r = 196 * (1 - t) ** 0.75 + 30
        n = max(6, int(4.4 * r / 44))
        for j in range(n):
            a = 0.95 + (math.tau - 1.9) * (j + 0.5) / n
            w.part = "sheath"
            w.plate(UP * (z + z1) / 2 + way(a) * r, way(a), UP, ((math.tau - 1.9) * r / n * 0.90, 12, (z - z1) * 0.91), W.BLUE if i % 4 == 3 or j in (0, n - 1) else BEE)


def saws(w):
    """Two blades side by side in the groove, one further down than the other, every barb pointing back the way it came."""
    for m in (-1, 1):
        drop = -46 if m > 0 else 24
        zs = np.linspace(-440, -1085, 21)
        for i in range(20):
            z = (zs[i] + zs[i + 1]) / 2 + drop
            t = i / 19
            half = 58 * (1 - t) ** 0.8 + 13
            c = UP * z + SIDE * m * (half + 9) + FRONT * (70 + 96 * (1 - t))
            if not 440 < np.linalg.norm(c) < 1150:
                continue
            w.part = "saw"
            for q in (-1, 1):
                w.plate(c + FRONT * q * half * 0.42, FRONT * q, UP, (half * 1.75, 12, 30), SAW if i % 5 else W.BLUE)
            if i > 5 and i % 2 == 0:                                       # a barb
                w.part = "barb"
                b = c + SIDE * m * half * 0.9
                L = [b, b + SIDE * m * (62 + 30 * (1 - t)) + UP * 28 + FRONT * 20, b + SIDE * m * (92 + 50 * (1 - t)) + UP * (92 + 30 * (1 - t)) + FRONT * 34]
                w.rod(bend(L), 34, 20, 27, SAW, normal=FRONT, taper=lambda s: 1.15 - 0.85 * s)


def arm(w):
    """The skin: paving with creases in it, swollen up round the hole, with what lies under it showing at the cut edge, and a few hairs."""
    for q, (z0, lo, hi, step, thick) in enumerate(((FLOOR, 250, 900, 60, 15), (FLOOR - 135, 235, 800, 78, 12), (FLOOR - 265, 215, 690, 92, 11))):
        rows = int((hi - lo) / step)
        for i in range(rows):
            r = lo + (i + 0.5) * step
            n = int(math.tau * r / (step * 1.02))
            for j in range(n):
                a = math.tau * (j + 0.5 * (i % 2)) / n
                c = (a + math.pi) % math.tau - math.pi
                if abs(c) < 0.50 and q == 0:                              # cut away in front so the saws show going in
                    continue
                if abs(c) < 0.42 or (q and math.sin(3 * a + q) + math.sin(r / 60 + 5 * a) > 1.15):
                    continue
                lift = lambda s: 96 * math.exp(-((s - 330) / 150) ** 2) + 12 * math.sin(s / 47 + 3 * a) if q == 0 else 24 * math.sin(s / 90 + 2 * a)
                p = UP * (z0 + lift(r)) + way(a) * r
                if np.linalg.norm(p) > 1140:
                    continue
                g = W.unit(way(a) * step + UP * (lift(r + step / 2) - lift(r - step / 2)))
                w.part = "skin" if q == 0 else "under"
                w.plate(p, W.unit(np.cross(np.cross(way(a), UP), g)) * -1, g, (math.tau * r / n * 0.88, thick, step * 0.88), W.BLUE if (q == 0 and i % 4 == 1) or (q and i % 3 == 0) else SKIN)
    for k in range(9):                                                      # hairs, standing on end
        a, r = 0.9 + 4.6 * k / 8, 620 + 170 * ((k * 0.618) % 1)
        L = [UP * (FLOOR + 10 + 620 * t) + way(a) * (r + 130 * t * t) + np.cross(UP, way(a)) * 120 * t * t * math.sin(2 * k) for t in np.linspace(0, 1, 24)]
        L = [p for p in L if np.linalg.norm(p) < 1140]
        limb(w, L, (30, 26, 20, 13, 7), 6, 36, 9, "hair", SKIN, 5)
        w.part = "hair"
        w.ring(L[0] + UP * 6, UP, 48, 28, 15, 10, W.BLUE, face="axis")


def torn(w):
    """What came away with it: the long poison gland, forked, and a few cords."""
    for m in (-1, 1):
        L = [UP * 500 + SIDE * m * 60, UP * 640 + SIDE * m * 170 - FRONT * 60, UP * 740 + SIDE * m * 440 - FRONT * 160, UP * 560 + SIDE * m * 730 - FRONT * 210, UP * 210 + SIDE * m * 860 - FRONT * 130, UP * -110 + SIDE * m * 960 + FRONT * 60]
        limb(w, bend(L, 12), (62, 48, 40, 36, 32, 24, 13), 8, 34, 11, "gland", SAW, 4)
    for k in range(5):
        a = math.tau * k / 5 + 0.4
        L = [UP * (478 + 520 * t) + way(a) * (150 + 250 * t + 60 * math.sin(5 * t + k)) + np.cross(UP, way(a)) * 90 * math.sin(4 * t + 2 * k) * t for t in np.linspace(0, 1, 26)]
        w.part = "cord"
        w.rod([p for p in L if np.linalg.norm(p) < 1140], 17, 12, 30, W.BLUE if k % 2 else SAW, taper=lambda t: 1.3 - t)


def bee(w, c, a, u, S, k, armed=True):
    """A bee: head, fur, a banded tail, two pairs of wings, six legs folded. Without her sting she ends short."""
    a, u = W.unit(a), W.unit(u - W.unit(a) * (u @ W.unit(a)))
    s = np.cross(a, u)
    ax = lambda x, y, z: ((a, x), (u, y), (s, z))
    at = lambda x, y, z: c + (a * x + u * y + s * z) * S
    ball(w, c, ax(0.80, 0.84, 0.86), S * 0.52, 44, "bee", BEE, lambda q: False, S * 0.15)
    ball(w, at(0.72, -0.06, 0), ax(0.7, 1, 1.05), S * 0.34, 24, "bee", SAW, lambda q: q[0] > 0.7, S * 0.10)
    hide(w, at(-1.12, -0.12, 0), ax(1.32, 0.82, 0.86), S * 0.60, S * 0.24, "bee", BEE, S * 0.11, lambda q, i: i % 2 == 0, lambda q: not armed and q[0] < -0.80)
    if armed:
        w.part = "bee"
        w.rod([at(-1.92, -0.14, 0), at(-2.45, -0.22, 0)], S * 0.09, S * 0.09, S * 0.26, SAW)
    for m in (-1, 1):
        for q, (L, x, back) in enumerate(((1.75, 0.16, -0.55), (1.20, -0.22, -0.75))):
            up = 0.55 + 0.35 * math.sin(2 * k)
            d = W.unit(s * m + a * back + u * up * (1 if q == 0 else 0.8))
            n = W.unit(np.cross(d, a)) * m
            e = np.cross(n, d)
            for i in range(4):
                f = (i + 0.6) / 4
                for z in (-0.5, 0.5):
                    wide = L * 0.42 * math.sin(math.pi * min(0.93, 0.18 + 0.72 * f))
                    w.part = "wing"
                    w.plate(at(x, 0.46, m * 0.34) + (d * L * f + e * z * wide) * S, n, d, (wide * S * 0.92, S * 0.05, L * S / 4 * 0.88), W.BLUE)
        w.part = "bee"
        w.rod(bend([at(0.98, 0.16, m * 0.12), at(1.18, 0.46, m * 0.22), at(1.62, 0.40, m * 0.42)]), S * 0.07, S * 0.07, S * 0.22, SAW)
        for q in range(3):
            w.rod(bend([at(0.25 - 0.28 * q, -0.44, m * 0.28), at(0.20 - 0.45 * q, -0.80, m * 0.60), at(-0.05 - 0.62 * q, -1.12, m * 0.44)]), S * 0.10, S * 0.08, S * 0.24, SAW)


def build(w):
    bulb(w)
    groove(w)
    saws(w)
    arm(w)
    torn(w)
    for k in range(5):                                                      # what it is putting in
        setting.drop(w, UP * (-930 - 34 * k) + way(0.15 + 0.5 * math.sin(2 * k)) * (190 + 70 * k * (k < 3)), DOWN, 26, SAW)
    bee(w, UP * 830 + FRONT * 300 + SIDE * 170, UP * 0.55 + SIDE * 0.7 + FRONT * 0.5, UP - SIDE * 0.4, 118, 0, armed=False)
    e = setting.Empty(w, FRONT, 520)
    k = 0
    for p in e.places(13, 170, 370, low=640, high=950):
        if p @ UP < -330:
            continue
        k += 1                                                              # the sisters, all on their way to the same place
        to = W.unit(UP * -430 + W.unit(p - UP * (p @ UP)) * 320 - p)
        bee(w, p, to, W.unit(p) + 0.3 * UP, 66 + 18 * ((k * 0.618) % 1), k)
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(16, 60, 150)):
        ball(w, p, ((UP, 1.0), (FRONT, 1.0), (SIDE, 1.0)), 24 + 12 * ((k * 0.618) % 1), 20, "smell", SAW, lambda q: q[1] > 0.7, 13)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 930), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "strap", "sheath", "saw", "barb", "skin", "under", "gland", "hair", "bee", "wing", "cord", "smell")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1140 + UP * 90, UP * -90, 114),
    "saws": eye(FRONT * 690 - UP * 600 + SIDE * 40, -UP * 780, 104),
    "bee": eye(UP * 960 + FRONT * 560 - SIDE * 200, UP * 760 + FRONT * 200 + SIDE * 200, 100),
    "arm": eye(-FRONT * 860 - UP * 260 - SIDE * 640, -UP * 380, 104),
}
PARTS = {"nucleus": "Gyroid", "membrane": "Beehivecut", "cytoplasm": ("Touche", "even"), "sky": "Colony"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Saxifrage", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.8},
    {"species": "Radiolarian", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Glasscud", "Space"), ("Wisp", "Mass"), ("Firefly", "Charge"))]
HIVES = []
