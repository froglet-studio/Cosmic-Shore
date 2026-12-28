"""A skateboard at the top of a trick, turning over in the air round the core, wheels up: the bent deck, both trucks, the scuffed picture underneath, and the seven steps and the rail going by below.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "fortyfirstgo"
SEED = 2251
NAME = "This Is the Forty-First Go"
DESCRIPTION = "Nobody is on it. That is the part to look at. The core has let go with both feet and for about as long as it takes to say so, there is a board in the air by itself, turning over, with its wheels still going round from before. There used to be a picture on the bottom of it. Fly along beside it, down the seven steps, past the rail that everybody has fallen off. The wheels are singing. You can see how the front one is worn on the outside from always going left. Then a foot has to come down in the middle of it, and then the other one, at the same time, and it has not, forty times. A lady with a shopping bag has stopped to watch without meaning to. Knees. Knees. He has got blood on his sock. This is the forty-first go."
ORIGIN = {
    "maker": "some people who had a sea, on a day when it was flat",
    "today": "behind the library, it says not to on the wall",
    "needs": "a bent plank with a wheel at each corner, and one second with nobody on it",
}
DECK, STEP, WHEEL = (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2])
UP = np.array([0.0, 1.0, 0.0])
X = W.unit([0.86, 0.33, 0.39])                                               # along the board, nose up
N = W.unit([0.38, 0.10, -0.92])
N = W.unit(-(N - X * float(N @ X)) * 0.92 + np.cross(X, N) * 0.50)           # the way that the bottom of it is facing
Z = np.cross(X, N)


def at(x, n, z):
    return X * x + N * n + Z * z


def ok(p, lo=446, hi=1155):
    return lo < np.linalg.norm(p) < hi


def deck(w):
    """Two skins: the pale grip above, the picture below, a lightning flash nearly worn away. Nose and tail bend away."""
    rng = np.random.default_rng(SEED)
    for i in range(-13, 14):
        for j in range(-4, 5):
            x, z = i * 74.0, j * 74.0
            e = max(0.0, abs(x) - 560)
            half = 330 if e == 0 else 330 * math.sqrt(max(0, 1 - (e / 440) ** 2))
            if abs(z) > half + 10:
                continue
            tilt = 0.0 if e == 0 else 0.42 * math.copysign(1, x)
            n = -505 - 0.42 * e + 0.0004 * z * z
            along = X - N * tilt
            face = N + X * tilt
            for k in (0, 1):
                p = at(x, n - 34 * k, z)
                if ok(p):
                    flash = abs(z - 74 * round(2.6 * math.sin(i * 0.9))) < 80
                    worn = rng.random() < 0.12 and abs(x) < 420
                    w.part = "deck" if k == 0 else "grip"
                    w.plate(p, face, along, (68, 13, 68), W.BLUE if k == 0 and worn else WHEEL if k == 0 and flash and abs(i) < 9 else DECK if k == 0 else W.BLUE)


def trucks(w):
    """An axle at each end on its hanger, four wheels, still going round."""
    for s in (-1, 1):
        x = s * 590
        for i in range(3):
            for e in (-1, 1):
                p = at(x + e * 40, -440 + 58 * i, e * 30)
                if ok(p):
                    w.part = "truck"
                    w.plate(p, X, N, (70 - 12 * i, 22, 54), W.BLUE if i == 0 else DECK)
        for i in range(-6, 7):
            for e in (-1, 1):
                p = at(x + e * 24, -290 + 1.2 * abs(i), i * 58)
                if ok(p) and abs(i) < 6:
                    w.part = "truck"
                    w.plate(p, X * e + N * 0.4, Z, (52, 20, 54), DECK)
        for e in (-1, 1):
            c = at(x, -285, e * 400)
            for k in range(3):
                for j in range(14):
                    f = math.tau * j / 14
                    d = X * math.cos(f) + N * math.sin(f)
                    r = 146 - (12 if k != 1 else 0)
                    p = c + d * r + Z * (k - 1) * 62
                    if ok(p):
                        w.part = "wheel"
                        w.plate(p, d, Z, (math.tau * r / 14 * 0.92, 24, 57), W.BLUE if k == 1 and j % 7 == 0 else WHEEL)
            for q in (-1, 1):
                for r, m in ((100, 10), (54, 6)):
                    for j in range(m):
                        f = math.tau * j / m
                        d = X * math.cos(f) + N * math.sin(f)
                        p = c + d * r + Z * q * 88
                        if ok(p):
                            w.part = "wheel"
                            w.plate(p, Z, d, (math.tau * r / m * 0.88, 15, 40), W.BLUE if r == 54 else WHEEL)


def street(w):
    """Seven steps going down, and the rail beside them, polished along the top."""
    G = W.unit([0.86, 0, 0.39])
    S = np.cross(UP, G)
    for k in range(7):
        for i in range(-9, 10):
            top = G * (-540 + 190 * k) + S * i * 86 + UP * (-560 - 66 * k)
            for q in (0, 1):
                p = top + G * (45 + 88 * q)
                if ok(p, 560):
                    w.part = "step"
                    w.plate(p, UP, S, (82, 14, 80), W.BLUE if q else STEP)
            p = top + G * 184 - UP * 33 
            if ok(p, 560):
                w.part = "riser"
                w.plate(p, G, S, (50, 12, 80), STEP)
    rail = [G * x + S * 560 + UP * (-250 - 0.35 * (x + 540)) for x in np.linspace(-760, 760, 34)]
    w.part = "rail"
    w.rod([p for p in rail if ok(p, 470, 1130)], 40, 40, 62, W.BLUE)
    for x in (-540, -160, 220, 600):
        for i in range(4):
            p = G * x + S * 560 + UP * (-300 - 0.35 * (x + 540) - 70 * i)
            if ok(p):
                w.part = "rail"
                w.plate(p, S, UP, (34, 26, 64), STEP)


def spin(w):
    """The way that it is turning, drawn in the air in one long curl at the tail."""
    for s in (-1,):
        for i in range(26):
            f = 0.4 + 0.13 * i
            d = N * math.cos(f) + Z * math.sin(f)
            p = X * s * 800 + d * (560 + 4 * i)
            if ok(p):
                w.part = "spin"
                w.plate(p, X, np.cross(X, d), (8 + 1.6 * i, 13, 62), W.BLUE if i % 4 == 0 else DECK)


def build(w):
    trucks(w)
    deck(w)
    street(w)
    spin(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "wheel", "truck", "deck", "grip", "rail", "step", "riser", "spin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(900, 520, 380), at(130, -150, 60), 110),
    "front": eye(N * 1010 + UP * 420 + X * 60, N * -60 - UP * 30, 114),
    "street": eye(N * 860 - UP * 380 - X * 500, X * 100 - UP * 120, 110),
    "over": eye(-N * 960 + UP * 520, [0, 0, 0], 110),
}
PARTS = {"nucleus": "Threeyearsrunning", "membrane": "Thisisyourcard", "cytoplasm": ("Partytrick", "streams"), "sky": "Everybodysball"}
FLORA = [
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Banksia", "element": "Space", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Gecko", "Time", 3), ("Raccoon", "Mass", 3), ("Tern", "Space", 4), ("Beetle", "Charge", 4))]
HIVES = []
