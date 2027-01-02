"""A well with steps going down in diamonds on every side, and the core at the bottom for the water.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "mindthelast"
SEED = 3440
NAME = "Three Thousand Five Hundred Steps"
DESCRIPTION = "It does not rain here, except when it does, and then it all comes at once. So they dug down to where the water stays. The water is a long way down in the dry months, and quite near the top in the wet ones, and you have to be able to get to it from wherever you are, so there are steps on every side, all of the way down, in small flights that go left and right and make a pattern like diamonds. There are three thousand five hundred. Somebody has counted them, and then lost count, and then counted them again. It is always cool at the bottom. The children race. Fly down in the middle of it, past eleven landings, and go once round the water before you come up."
ORIGIN = {
    "maker": "a place where it hardly ever rains",
    "today": "steps down on every side, and some water at the bottom",
    "needs": "the wet season",
}
G0 = 456.0
H = W.frame([0.30, 0.91, 0.28], [0.93, -0.22, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


FLOORS = 11
SIDES = 4


def level(k):
    """How far from the middle a wall is on each landing, from the lowest, and how high it is."""
    f = k / FLOORS
    return 512 + 196 * f, -470 + 940 * f


def wall(k):
    """Out and along for a side."""
    o, t = frame(math.tau * k / SIDES)
    return o, t


def steps(w):
    for s in range(SIDES):
        o, t = wall(s)
        for k in range(FLOORS):
            (r0, y0), (r1, y1) = level(k), level(k + 1)
            half = r0
            m = 4 + (k + 1) // 6                                  # so many diamonds to a side
            wide = 2 * half / m
            w.part = "landing"
            n = round(2 * half / 54)
            for i in range(n):
                x = -half + 2 * half * (i + 0.5) / n
                w.plate(o * (r0 + 9) + t * x + Y * (y0 - 5), Y, t, (26, 10, 2 * half / n * 0.96), W.BLUE)
                if i % 5 == 2:
                    w.sow(o * (r0 + 3) + t * x + Y * (y0 + 4), Y, (W.BED, W.CLIMB, W.LEDGE)[(i + k) % 3])
            for g in range(m):
                mid = -half + wide * (g + 0.5)
                w.part = "back"                                   # the wall behind, in the middle of the pair
                for h in range(2):
                    f = (h + 0.5) / 2
                    w.plate(o * (r0 + 28) + t * mid + Y * (y0 + (y1 - y0) * f), o, Y, (wide * (0.80 - 0.55 * f), 9, (y1 - y0) / 2 * 0.9), W.BLUE)
                w.part = "step"
                for z in (-1, 1):                                 # two flights that lean together
                    for h in range(5):
                        f = (h + 0.5) / 5
                        x = mid + z * wide * (0.46 - 0.40 * f)
                        w.plate(o * (r0 + 12) + t * x + Y * (y0 + (y1 - y0) * f), o, Y, (wide * 0.40 / 5 * 1.0, 32, (y1 - y0) / 5 * 0.90), B if z > 0 else C)


def rim(w):
    """The top, with a pavilion on one side."""
    r, y = level(FLOORS)
    w.part = "rim"
    for s in range(SIDES):
        o, t = wall(s)
        n = 26
        for i in range(n):
            x = (r + 45) * (2 * (i + 0.5) / n - 1)
            for d in range(2):
                if d and s == 0 and abs(x) < 210:
                    continue
                w.plate(o * (r + 24 + 47 * d) + t * x + Y * (y + 4), Y, t, (43, 13, 2 * (r + 45) / n * 0.95), A if (i + d + s) % 2 else W.BLUE)
    o, t = wall(0)
    w.part = "pavilion"
    for a in range(-3, 4):
        for d in range(2):
            c = o * (r + 74 + 110 * d) + t * a * 66 + Y * y
            for h in range(3):
                w.plate(c + Y * (22 + 42 * h), o, Y, (16, 16, 39), C if h == 2 else W.BLUE)
    for a in range(-3, 4):
        w.plate(o * (r + 129) + t * a * 66 + Y * (y + 142), Y, t, (150, 13, 62), B)
    for a in (-1, 0, 1):                                          # three small domes
        c = o * (r + 129) + t * a * 132 + Y * (y + 152)
        for g in range(3):
            rr = (44, 34, 16)[g]
            n = max(5, round(math.tau * rr / 34))
            for j in range(n):
                q = math.tau * (j + 0.5 * (g % 2)) / n
                e = o * math.cos(q) + t * math.sin(q)
                w.plate(c + e * rr + Y * (13 + 23 * g), W.unit(e + Y * (0.2 + 0.6 * g)), t * math.cos(q) - o * math.sin(q), (25, 7, math.tau * rr / n * 0.93), A if g % 2 else C)


def folk(w):
    w.part = "people"
    for i, (s, k, x, arms) in enumerate(((0, 0, -150, (0.4, 0.4)), (0, 3, 200, (2.8, 2.8)), (0, 3, 100, (2.4, 1.0)), (1, 5, -260, (1.5, 1.5)), (2, 2, 60, (0.3, 2.7)), (2, 8, -300, (0.3, 0.3)), (3, 6, 180, (2.7, 0.3)), (3, 0, 90, (1.4, 1.4)))):
        o, t = wall(s)
        r, y = level(k)
        person(w, o * (r - 8) + t * x + Y * (y + 1), Y, -o if i % 2 else t, (B, A, C)[i % 3], (C, B, A)[i % 3], arms, 0.72)
        if i in (0, 7):                                           # a pot for the water
            for g in range(3):
                w.plate(o * (r - 30) + t * (x + 40) + Y * (y + 9 + 14 * g), Y, t, ((22, 30, 16)[g], 13, (22, 30, 16)[g]), C)


def ball(w, rows, size, hue, lift=0.0):
    """The core in courses; hue(lat, q) says what colour a place is."""
    w.part = "core"
    for j in range(rows):
        lat = math.pi / 2 - math.pi * (j + 0.5) / rows
        r = G0 * math.cos(lat)
        n = max(6, size * max(1, round(math.tau * r / 60 / size)))
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
            t, up = hue(lat, q)
            w.plate(d * (G0 - 14 + up), d, Z * math.cos(q) - X * math.sin(q), (math.pi * G0 / rows * 0.94, 9, math.tau * r / n * 0.94), t)
            if (3 * i + 5 * j) % 11 == 0 and abs(lat) > 0.3:
                w.sow(d * (G0 - 4), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (A, 0) if int((lat + 1.6) * 10) % 3 == 1 else (W.BLUE, 0))


def build(w):
    folk(w)
    rim(w)
    steps(w)
    core(w)
    land.first(w, "people", "pavilion", "step", "back", "landing", "rim", "core")
    room.open_starts(w)


def person(w, c, u, f, hue, hat, arms=(0.5, 0.5), K=1.0):
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.plate(P(0, 0, 20), f, u, (24 * K, 15 * K, 38 * K), W.BLUE)
    w.plate(P(0, 0, 55), f, u, (30 * K, 17 * K, 29 * K), hue)
    w.plate(P(0, 1, 81), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, -2, 94), u, f, (24 * K, 8 * K, 30 * K), hat)
    for z, a in zip((-1, 1), arms):
        v = W.unit(-u * math.cos(a) + f * math.sin(a) + s * z * 0.3)
        w.plate(P(z * 19, 0, 64) + v * 18 * K, s, v, (9 * K, 9 * K, 34 * K), hue)


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (Y if up is None else np.asarray(up)).tolist()}




SHOTS = {
    "whole": look(eye(0.6, 520, 980), Y * -120, 106, Y),
    "down": look(eye(0.8, 610, 420), eye(0.8 + math.pi, 560, -260), 110, Y),
    "wall": look(eye(0.78, 640, 300), eye(1.7, 640, -40), 108, Y),
    "water": look(eye(2.36, 620, -330), eye(1.7, 600, 60), 110, Y),
    "pavilion": look(eye(0.5, 1010, 700), eye(0.0, 820, 540), 98, Y),
    "under": look(eye(3.9, 760, -760), Y * -100, 104, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Makeawish", "cytoplasm": ("Bailing", "even"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "QuakingGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Teasel", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.55},
    {"species": "Milkweed", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.44},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Platypus", "Mass", 1), ("FlyingFrog", "Time", 3), ("Owlfly", "Space", 4), ("Manatee", "Charge", 2), ("Heron", "Mass", 4))]
HIVES = []
