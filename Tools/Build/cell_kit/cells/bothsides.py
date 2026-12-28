"""A toothbrush going over a tooth: tufts of bristle as thick as trees, foam, and the small town that has been building on the tooth since breakfast.

What lives there sticks itself down with sugar glue in the first few hours. After a day it is too hard for a brush.
"""
import math

import numpy as np

import land
import room
import setting
import world as W
from limbs import ball

KEY = "bothsides"
SEED = 1601
NAME = "Two Minutes, Both Sides"
DESCRIPTION = "They had only just got the roof on. It has been a good place, warm, with sugar arriving three times a day, and somebody was talking about a school. Then the light went on and the sky came down. It is going from left to right. It smells of mint. Whoever is holding it is thinking about something else and will be finished in about forty seconds, which is not two minutes, whatever they say downstairs. Fly between the bristles ahead of the foam, and see how much of the town is left on the far side of the core."
ORIGIN = {
    "maker": "a town with no planning permission, and bedtime",
    "today": "the brush has done one half and is stopped in the middle",
    "needs": "a sweep that clears a wall, and something that starts again behind it",
}
MINT, TOWN, BRISTLE = W.TEAMS
UP = W.unit([0.10, 1.0, 0.16])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def at(x, y, z):
    return X * x + UP * y + Z * z


def tooth(x, z):
    """The top of the tooth: four hills and the valleys between them."""
    r2 = (x * x + z * z) / 1000 ** 2
    return -640 + 120 * math.cos(x / 170) * math.cos(z / 170) * (1 - 0.4 * r2) - 260 * r2 ** 2


def slope(x, z):
    e = 8.0
    return W.unit(UP - X * (tooth(x + e, z) - tooth(x - e, z)) / (2 * e) - Z * (tooth(x, z + e) - tooth(x, z - e)) / (2 * e))


def enamel(w):
    s = 74
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = (i + 0.5 * (j % 2)) * s, j * s * 0.88
            if math.hypot(x, z) > 940:
                continue
            p, n = at(x, tooth(x, z), z), slope(x, z)
            if 452 < np.linalg.norm(p) < 1120:
                w.part = "enamel"
                w.plate(p, n, W.unit(Z - n * float(Z @ n)), (s * 0.90, 11, s * 0.82), W.BLUE)


def brush(w):
    """The back of the head above, and tufts in rows, bent over the way it is being pushed."""
    for i in range(-7, 8):
        for j in range(-4, 5):
            x, z = i * 96, j * 92
            if abs(z) > 400 - 0.00030 * x * x or math.hypot(x, z) > 700:
                continue
            for k, (y, t) in enumerate(((880, 16), (930, 12))):
                p = at(x, y - 0.00012 * x * x, z)
                if np.linalg.norm(p) < 1130 and (k or (i + j) % 2):
                    w.part = "head"
                    w.plate(p, UP, X, (88, t, 90), W.BLUE if k == 0 or j == 0 else MINT)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x0, z0 = 235 * i + (117 if j % 2 else 0), 215 * j
            if math.hypot(x0, z0) > 800 or math.hypot(x0 - 100, z0) < 500 or z0 > 60:         # the near rows are left off, so that the town can be seen
                continue
            for q in range(7):
                a = math.tau * q / 6
                o = (0, 0) if q == 6 else (52 * math.cos(a), 52 * math.sin(a))
                P = []
                foot = tooth(x0 - 150, z0) + 40
                for t in np.linspace(0, 1, 16):
                    y = 850 + (foot - 850) * t
                    lag = -230 * t ** 2.2
                    fan = 1 + 0.55 * t ** 2
                    p = at(x0 + lag + o[0] * fan, y, z0 + o[1] * fan)
                    if 470 < np.linalg.norm(p) < 1115:
                        P.append(p)
                    elif len(P) > 3:
                        break
                    else:
                        P = []
                if len(P) > 3:
                    w.part = "bristle"
                    w.rod(P, 25, 25, 70, BRISTLE if q % 3 else W.BLUE, normal=Z)


def town(w):
    """Ahead of the brush: round houses in streets and heaps, with chimneys. Behind it: two, and some loose bricks."""
    rng = np.random.default_rng(SEED)
    put = []
    for _ in range(4000):
        x, z = rng.uniform(-900, 900, 2)
        r = math.hypot(x, z)
        if r > 880 or len(put) > 50:
            continue
        ahead = x < 20
        if not ahead and rng.random() < 0.985:
            continue
        R = rng.uniform(52, 96)
        if any(math.hypot(x - a, z - b) < 0.95 * (R + q) for a, b, q in put):
            continue
        put.append((x, z, R))
    for k, (x, z, R) in enumerate(put):
        n = slope(x, z)
        u, v = W.tangent_pair(n)
        floors = 1 + (k % 3 if x < -200 else 0)
        c = at(x, tooth(x, z), z)
        for f in range(floors):
            rr = R * (1 - 0.2 * f)
            c = c + n * (rr * 1.05 if f == 0 else rr * 1.75)
            if np.linalg.norm(c) < 470 + rr:
                break
            ball(w, c, ((n, 1.0), (u, 1.0), (v, 1.0)), rr, 20, "town", TOWN, lambda q: q[0] > 0.8, 12, cut=lambda q: q[0] < -0.75)
        w.part = "chimney"
        w.rod([c + n * R * 0.7, c + n * (R * 1.0 + 90)], 24, 24, 40, W.BLUE)


def foam(w):
    """Mint, in bubbles, heaped up behind the brush and flung out in front of it."""
    rng = np.random.default_rng(SEED + 1)
    put = []
    for _ in range(6000):
        if len(put) >= 64:
            break
        x, z = rng.uniform(-300, 900), rng.uniform(-850, 850)
        R = rng.uniform(30, 105)
        y = tooth(x, z) + R + rng.random() ** 2 * 420 * max(0.1, min(1.0, (x + 300) / 700))
        p = at(x, y, z)
        if not 455 + R < np.linalg.norm(p) < 1090 - R or any(np.linalg.norm(p - q) < 0.9 * (R + r) for q, r in put):
            continue
        put.append((p, R))
    for k, (p, R) in enumerate(put):
        ball(w, p, ((UP, 1.0), (X, 1.0), (Z, 1.0)), R, max(12, int((R / 15) ** 2)), "foam", MINT, lambda q: q[0] > 0.72, 9)


def build(w):
    brush(w)
    town(w)
    foam(w)
    enamel(w)
    e = setting.Empty(w, W.unit(Z + UP * 0.2), 300)
    for k, p in enumerate(e.places(34, 30, 100, low=480)):
        w.part = "spray"
        w.plate(p, W.unit(p), W.tangent_pair(W.unit(p))[0], (20, 20, 20), MINT if k % 2 else W.BLUE)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "town", "bristle", "head", "foam", "chimney", "enamel")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(-260, 200, 1100), at(0, -140, 0), 112),
    "town": eye(at(-900, -40, 640), at(-260, -460, -160), 100),
    "foam": eye(at(900, 60, 600), at(120, -260, 0), 104),
    "back": eye(at(120, 360, -1040), at(0, -80, 0), 108),
}
PARTS = {"nucleus": "Thismaytakesometime", "membrane": "Pendulums", "cytoplasm": ("Gull", "even"), "sky": "Donotlookround"}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "PixieCup", "element": "Charge", "count": 4, "cap": 5, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Crocodile", "Mass", 1), ("Hedgehog", "Charge", 3), ("Tardigrade", "Time", 4), ("Vorticella", "Space", 4))]
HIVES = []
