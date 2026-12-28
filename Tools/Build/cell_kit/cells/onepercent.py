"""The inside of a phone's battery at one per cent: shelves on one side, a street of blocks on the other, and the last few going home through the sieve between.

Nothing is used up in a battery. The same small crowd is walked across to one side every night, and walks back during the day.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "onepercent"
SEED = 1549
NAME = "One Per Cent"
DESCRIPTION = "Last night they were all over there, squeezed between the shelves, and they did not like it. They have been walking home since seven this morning, and every time one gets there you are allowed to look at your phone for a bit. Now nearly everybody is in. The shelves are empty. There are about forty left to cross, and you are at the bus stop, and you have not got the address. Go in between the empty shelves, find the ones who are dawdling, and come through the sieve with them to the side where all the lights are on."
ORIGIN = {
    "maker": "a plug by the bed, and a very long day",
    "today": "the last few are half way across, and nobody is making them hurry",
    "needs": "a world with a tide in it that somebody has to pump back",
}
SHELF, HOME, ION = W.TEAMS
UP = W.unit([0.06, 1.0, 0.10])
Z = np.array([0.0, 0.0, 1.0])
Z = W.unit(Z - UP * float(Z @ UP))
X = np.cross(UP, Z)


def at(x, y, z):
    return X * x + UP * y + Z * z


def shelves(w):
    """The side they are leaving: long thin shelves, one above another, sagging a little now there is nobody between them."""
    for k in range(-6, 7):
        y0 = 150 * k + 20
        for i in range(12):
            for j in range(-13, 14):
                x, z = -330 - 66 * i, j * 72 + 36 * (i % 2)
                y = y0 + 30 * math.sin(x / 190 + k * 1.3) * math.sin(z / 260 + k)
                p = at(x, y, z)
                r = np.linalg.norm(p)
                if not 462 < r < 1120 - 50 * ((k * 3 + j) % 3 == 0):
                    continue
                front = i == 0 or np.linalg.norm(p + X * 66) < 462
                w.part = "shelf"
                w.plate(p, W.unit(UP - X * 0.10 * math.cos(x / 190 + k * 1.3)), Z, (60, 7, 66), W.BLUE if front or i % 4 == 3 else SHELF)


def home(w):
    """The side they live on: blocks of eight faces, corner to corner, with a light in every room that has somebody in."""
    rng = np.random.default_rng(SEED)
    s = 190
    for i in range(6):
        for j in range(-6, 7):
            for k in range(-6, 7):
                if (i + j + k) % 2:
                    continue
                c = at(410 + 0.80 * s * i, 0.80 * s * j, 0.80 * s * k)
                r = np.linalg.norm(c)
                if not 540 < r < 1050:
                    continue
                if k < -2 and j % 3 == 0:
                    continue
                for a in (-1, 1):                                            # eight leaning faces, the front ones left open
                    for b in (-1, 1):
                        for d in (-1, 1):
                            n = W.unit(at(a, b, d))
                            if a < 0 and d > 0 and r < 700:
                                continue
                            g = W.unit(UP * b - n * float(UP @ n) * b)
                            w.part = "block"
                            w.plate(c + n * s * 0.30, n, g, (s * 0.36, 19, s * 0.36), W.BLUE if b < 0 and d < 0 else HOME)
                if rng.random() < 0.8:                                       # somebody is in
                    for q in (UP, X, Z):
                        w.part = "ion"
                        w.plate(c, q, W.tangent_pair(q)[0], (54, 34, 34), ION)


def sieve(w):
    """A sheet of holes between, with the core set in it."""
    for layer in range(1):
        for i in range(-8, 9):
            for j in range(-8, 9):
                y, z = i * 128, j * 140 + 70 * (i % 2)
                r = math.hypot(y, z)
                x = 0 * layer + 34 * math.sin(y / 230 + layer) + 30 * math.cos(z / 270)
                if not 480 < math.hypot(r, x) < 1110 or (z > 520 and abs(y) < 420):
                    continue
                w.part = "sieve"
                w.ring(at(x, y, z), W.unit(X + UP * 0.2 * math.cos(y / 230)), 58, 8, 11, 12, W.BLUE)


def stragglers(w):
    """The ones still walking: each with the small cloud of company it keeps, and a trail behind."""
    rng = np.random.default_rng(SEED + 1)
    done = []
    for _ in range(3000):
        if len(done) >= 26:
            break
        x, y, z = rng.uniform(-960, 300), rng.uniform(-900, 900), rng.uniform(-900, 900)
        y = 150 * round((y - 95) / 150) + 95
        p = at(x, y, z)
        if not 520 < np.linalg.norm(p) < 1030 or abs(x) < 90 or any(np.linalg.norm(p - q) < 170 for q in done):
            continue
        done.append(p)
    for k, p in enumerate(done):
        for q in (UP, X, Z):
            w.part = "ion"
            w.plate(p + q * 24, q, W.tangent_pair(q)[0], (48, 34, 48), ION)
            w.plate(p - q * 24, q, W.tangent_pair(q)[0], (48, 34, 48), ION)
        for q in range(1, 5):
            w.part = "trail"
            w.plate(p - X * (30 + 46 * q), UP, X, (40 - 6 * q, 24, 38), ION)
        for q in range(4):
            a = math.tau * q / 4 + k
            o = UP * math.cos(a) + Z * math.sin(a)
            w.part = "company"
            w.plate(p + o * 62, o, X, (22, 11, 40), W.BLUE)


def build(w):
    stragglers(w)
    home(w)
    sieve(w)
    shelves(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "ion", "trail", "block", "shelf", "sieve", "company")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, 100, 1130), at(0, 0, 0), 116),
    "shelves": eye(at(-1090, 95, 260), at(0, 60, -60), 100),
    "home": eye(at(180, 260, 960), at(760, -40, -200), 100),
    "back": eye(at(-60, 700, -860), at(160, -60, 0), 108),
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Columns", "cytoplasm": ("Solution", "streams"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "Lithops", "element": "Charge", "count": 4, "cap": 5, "sites": W.LEDGE, "scale": 0.4},
    {"species": "LatticeCage", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Firefly", "Charge", 6), ("Camel", "Time", 2), ("Penguin", "Mass", 3), ("Tern", "Space", 3))]
HIVES = []
