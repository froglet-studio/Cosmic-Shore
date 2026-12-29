"""A parking meter with its front off: a coin on its way down the chute, a clockwork of wheels, a red flag about to come up, and the core for the last coin.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "tuppence"
SEED = 2113
NAME = "I Have Only Been Two Minutes"
DESCRIPTION = "Two minutes, that is all it was. There was a queue. The core is the last coin, and it bought twenty minutes, and it has been going round since ten past and is very nearly round. Fly in at the slot. It is thinner than you think. There is a chute with three corners in it, and at every corner there is a finger that wants to know how big you are, and what you are made of, and whether you are a washer. Then the wheels take over. They go tick, very slowly, down to one that is as big as a house, with a flag on it, and the flag is lying down. For now. There is somebody at the end of the road in a hat, with a book. They are not hurrying. They never hurry. They are doing one car at a time. Run."
ORIGIN = {
    "maker": "the council",
    "today": "she only wanted a stamp",
    "needs": "a chute with corners, a slow set of wheels, and one thing that must not go up",
}
CASE, WHEEL, COIN = W.TEAMS
Z = W.unit([-0.22, 0.10, 0.97])
Y = W.unit(np.array([0.12, 0.99, 0.0]) - Z * float(np.array([0.12, 0.99, 0.0]) @ Z))
X = np.cross(Y, Z)
UP = np.array([0.0, 1.0, 0.0])


def at(x, y, z):
    return X * x + Y * y + Z * z


def ok(p, lo=446, hi=1145):
    return lo < np.linalg.norm(p) < hi


def gear(w, x, y, z, r, teeth, spokes, turn=0.0):
    c = at(x, y, z)
    for j in range(teeth):
        f = math.tau * j / teeth + turn
        d = X * math.cos(f) + Y * math.sin(f)
        for rr, u, v, colour in ((r - 30, math.tau * (r - 30) / teeth * 0.93, 54, W.BLUE if j % 5 == 0 else WHEEL), (r + 14, math.tau * r / teeth * 0.5, 30, WHEEL)):
            p = c + d * rr
            if ok(p):
                w.part = "gear"
                w.plate(p, Z, d, (u, 44, v), colour)
    for k in range(spokes):
        f = math.tau * k / spokes + turn
        d = X * math.cos(f) + Y * math.sin(f)
        m = max(1, int((r - 90) / 62))
        for i in range(m):
            t = 34 + (r - 92) * (i + 0.5) / m
            p = c + d * t
            if ok(p):
                w.part = "spoke"
                w.plate(p, Z, d, (46, 30, (r - 92) / m * 0.92), WHEEL)


def coin(w, x, y, z, r, tip):
    """A coin: two faces with a rim and a crown of marks round the edge."""
    n = W.unit(Z + X * tip)
    u = W.unit(np.cross(Y, n))
    v = np.cross(n, u)
    c = at(x, y, z)
    for j in range(22):
        f = math.tau * j / 22
        d = u * math.cos(f) + v * math.sin(f)
        p = c + d * r
        if ok(p):
            w.part = "coin"
            w.plate(p, d, np.cross(n, d), (46, 20, math.tau * r / 22 * 0.92), COIN)
    for i in range(-3, 4):
        for j in range(-3, 4):
            a, b = i * r * 0.27, j * r * 0.27
            if math.hypot(a, b) < r * 0.84:
                p = c + u * a + v * b
                if ok(p):
                    mark = (i, j) in ((-1, 1), (0, 1), (1, 1), (1, 0), (0, 0), (-1, -1), (0, -1), (1, -1))
                    w.part = "coin"
                    w.plate(p, n, u, (r * 0.25, 30 if mark else 14, r * 0.25), W.BLUE if mark else COIN)


def chute(w):
    """The chute, from the slot at the top down three corners to the box."""
    pts = [(520, 980), (330, 760), (610, 520), (690, 250), (560, 0), (760, -260), (640, -560), (470, -800)]
    for k in range(len(pts) - 1):
        a, b = np.array(pts[k], float), np.array(pts[k + 1], float)
        d = b - a
        L = np.linalg.norm(d)
        g = d / L
        s = np.array([-g[1], g[0]])
        m = max(2, int(L / 58))
        for i in range(m):
            q = a + d * (i + 0.5) / m
            for e in (-1, 1):
                x, y = q + s * e * 112
                for z in (150, 215):
                    p = at(x, y, z + 40)
                    if ok(p):
                        w.part = "rail"
                        w.plate(p, X * s[0] + Y * s[1], X * g[0] + Y * g[1], (58, 10, L / m * 0.93), W.BLUE if i == 0 else CASE)
        x, y = b + np.array([95 if k % 2 else -95, 20])                      # a finger at the corner, to feel the coin's edge
        for i in range(3):
            p = at(x + (55 * i if k % 2 else -55 * i), y + 16 * i, 220)
            if ok(p):
                w.part = "finger"
                w.plate(p, Y, X, (34, 24, 51), WHEEL)


def case(w):
    """The case with the front off: a tall round-topped back, a rim, and the window with its scale of minutes."""
    for i in range(-10, 11):
        for j in range(-12, 13):
            x, y = i * 84.0, j * 84.0
            if abs(x) > 820 or y > 200 and math.hypot(x, y - 200) > 820 or y < -900:
                continue
            p = at(x, y, -330)
            if ok(p) and (abs(i) > 7 or j in (-9, 10) or i == 5):
                w.part = "back"
                w.plate(p, Z, Y, (79, 8, 79), W.BLUE if j % 6 == 0 else CASE)
    path = [(840.0, -900 + 70 * k) for k in range(16)]
    path += [(840 * math.cos(f), 200 + 840 * math.sin(f)) for f in np.linspace(0.05, math.pi - 0.05, 37)]
    path += [(-840.0, 150 - 70 * k) for k in range(16)]
    for k in range(len(path) - 1):
        a, b = np.array(path[k]), np.array(path[k + 1])
        q, d = (a + b) / 2, b - a
        n = X * d[1] - Y * d[0]
        for z in range(5):
            p = at(q[0], q[1], -290 + 84 * z)
            if ok(p):
                w.part = "rim"
                w.plate(p, n, Z, (np.linalg.norm(d) * 0.93, 8, 79), W.BLUE if z == 4 else CASE)
    for k in range(21):                                                      # the scale of minutes, and the pointer near the end of it
        f = math.pi * (0.10 + 0.80 * k / 20)
        d = X * math.cos(f) + Y * math.sin(f)
        p = at(0, 60, 210) + d * 720
        if ok(p):
            w.part = "scale"
            w.plate(p, Z, d, (24, 20, 110 if k % 5 == 0 else 58), COIN if k % 5 == 0 else W.BLUE)
    f = math.pi * 0.86
    d = X * math.cos(f) + Y * math.sin(f)
    for i in range(6):
        p = at(0, 60, 260) + d * (440 + 62 * i)
        if ok(p):
            w.part = "pointer"
            w.plate(p, Z, d, (58 - 8 * i, 22, 59), COIN)
    for i in range(5):                                                       # the flag, lying down for now
        for j in range(4):
            p = at(-790 + 66 * i, -330 - 62 * j - 20 * i, 250)
            if ok(p):
                w.part = "flag"
                w.plate(p, Z, X, (59, 24, 63), COIN)


def build(w):
    coin(w, 470, 640, 200, 100, 0.45)
    coin(w, 660, -90, 205, 100, -0.35)
    coin(w, 560, -640, 205, 100, 0.25)
    coin(w, -120, 830, 330, 105, 0.7)
    gear(w, -80, -120, -190, 560, 44, 7)
    gear(w, -560, 440, -70, 200, 18, 4, 0.1)
    gear(w, -650, 40, 30, 170, 16, 3, 0.2)
    gear(w, -330, -660, -60, 235, 20, 5, 0.05)
    gear(w, 130, -740, 60, 170, 16, 3, 0.1)
    chute(w)
    case(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "coin", "flag", "pointer", "scale", "gear", "spoke", "finger", "rail", "rim", "back")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(at(60, 200, 1030), at(0, -30, 0), 110),
    "chute": eye(at(330, 820, 700), at(640, -60, 60), 100),
    "wheels": eye(at(-520, -330, 760), at(-240, -160, -200), 106),
    "back": eye(at(-560, 500, -880), at(60, 0, 0), 108),
}
PARTS = {"nucleus": "Yourmove", "membrane": "Ranuptheclock", "cytoplasm": ("Wreck", "layers"), "sky": "Wasburied"}
FLORA = [
    {"species": "Mistletoe", "element": "Charge", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "PricklyPear", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Hare", "Time", 3), ("Starling", "Space", 4), ("Raccoon", "Charge", 2), ("Beetle", "Mass", 4))]
HIVES = []
