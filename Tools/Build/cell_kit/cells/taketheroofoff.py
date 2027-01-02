"""A village of round houses with pointed stone roofs, and half of the roofs are off because the tax man is coming.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "taketheroofoff"
SEED = 3870
NAME = "Quick, Take the Roof Off"
DESCRIPTION = "There is no cement in any of it. The walls are only stones on stones, and the roofs are only stones on stones as well, in rings, each ring a little smaller, and one round one at the top to finish. If you pull that one out you can have the whole roof off before lunch. That is the point. There is a tax on houses, and a house has a roof, everybody agrees about that. So when they see the man on the horse coming up the hill they all go up their ladders, and by the time that he has got his book out there are no houses here at all, only some walls, and some heaps, and forty people having a picnic. He knows. He always stays for the picnic. By the evening he has gone, and it is a village again."
ORIGIN = {
    "maker": "a hill with a great many stones on it",
    "today": "rings of stones, each one a little smaller",
    "needs": "a man on a horse, with a book",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.96, -0.13, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


G = 520.0


def ground(d):
    return G + 20 * math.sin(3 * (d @ X) + 2 * (d @ Y)) + 14 * math.sin(5 * (d @ Z) - 2 * (d @ X))


HOMES = [W.unit(np.asarray(d, float)) for d in W.fibonacci(38)]


def state(i):
    """1 is a house. Anything less is not, if anybody asks."""
    return (1.0, 0.0, 1.0, 0.45, 1.0, 0.0, 0.7)[i % 7]


def home(w, i, u):
    x, y = W.tangent_pair(u)
    a = 2.1 * i
    f = x * math.cos(a) + y * math.sin(a)
    s = np.cross(u, f)
    k = 0.92 + 0.16 * math.sin(2.7 * i)
    c = u * (ground(u) - 4)
    R = 78 * k
    m = 12
    for h in range(3):
        for j in range(m):
            q = math.tau * (j + 0.5 * (h % 2)) / m
            e = f * math.cos(q) + s * math.sin(q)
            if e @ f > 0.90 and h < 2:                            # the door
                continue
            w.part = "house"
            w.plate(c + e * R + u * (15 + 29 * h), e, np.cross(u, e), (27, 13, math.tau * R / m * 0.94), W.BLUE)
    hue = C if i % 2 else B
    rows = 9
    done = state(i)
    for h in range(rows):
        g = h / rows
        r = R * 1.13 * (1 - g) ** 0.88 + 5
        n = max(5, round(math.tau * r / 35))
        if h >= rows * done:
            break
        for j in range(n):
            q = math.tau * (j + 0.5 * (h % 2)) / n
            e = f * math.cos(q) + s * math.sin(q)
            w.part = "roof"
            w.plate(c + e * r + u * (98 * k + 19.5 * h * k), W.unit(e + u * 0.72), np.cross(u, e), (23 * k, 13, math.tau * r / n * 0.94), hue if h != 4 else W.BLUE)
    top = c + u * (98 * k + 19.5 * rows * k)
    if done == 1.0:                                               # and the round one that keeps it all up
        w.part = "last"
        w.plate(top + u * 1, u, f, (15, 22, 15), W.BLUE)
        for e, g in ((f, u), (-f, u), (s, u), (-s, u)):
            w.plate(top + u * 25 + e * 9, e, g, (17, 7, 17), A)
        return
    for j in range(int(26 * (1 - done)) + 7):                     # what was a roof this morning
        q = 0.75 + 2.4 * j
        r = R + 34 + 27 * math.sin(3.1 * j) ** 2
        e = f * math.cos(0.9 + 0.22 * (j % 8)) + s * math.sin(0.9 + 0.22 * (j % 8))
        lift = 9 + 19 * (j // 8)
        w.part = "heap"
        w.plate(c + e * r + u * lift, W.unit(u + e * 0.25 * math.sin(j)), W.unit(np.cross(u, e) + e * 0.4 * math.sin(2 * j)), (22, 13, 27), hue)
    w.part = "ladder"
    e = W.unit(-f * 0.5 - s)
    a_, b_ = c + e * (R + 62), c + e * (R + 6) + u * 124
    d = W.unit(b_ - a_)
    z = np.cross(d, W.unit(np.cross(d, u)))
    t = np.cross(e, u)
    L = np.linalg.norm(b_ - a_)
    for q in (-1, 1):
        for j in range(2):
            w.plate(a_ + d * L * (j + 0.5) / 2 + t * q * 14, t, d, (6, 7, L / 2 * 0.97), A)
    for j in range(5):
        w.plate(a_ + d * L * (j + 0.6) / 5.4, d, t, (6, 6, 21), A)
    if i % 3 == 0:
        w.part = "people"
        person(w, b_ - e * 14 + u * 2, u, -e, A, C, (2.4, 2.4), 0.7)


def hills(w):
    for i, d in enumerate(W.fibonacci(880)):
        d = np.asarray(d, float)
        r = ground(d)
        x, y = W.tangent_pair(d)
        g = [(ground(W.unit(d + e * 0.03)) - ground(W.unit(d - e * 0.03))) / (0.06 * r) for e in (x, y)]
        w.part = "ground"
        w.plate(d * (r - 6), W.unit(d - x * g[0] - y * g[1]), x, (0.102 * r, 11, 0.102 * r), A if math.sin(9 * (d @ X) + 5 * (d @ Z)) > 0.55 else W.BLUE)
        if i % 21 == 4 and all(d @ h < 0.965 for h in HOMES):
            w.sow(d * (r + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 21 % 3])


def walls(w):
    """Little walls in between, made of what was over."""
    w.part = "wall"
    for i, a in enumerate(HOMES):
        near = sorted(range(len(HOMES)), key=lambda j: -(a @ HOMES[j]))[1:3]
        for j in near:
            if j < i:
                continue
            b = HOMES[j]
            m = 9
            for k in range(m):
                g = (k + 0.5) / m
                d = W.unit(a * (1 - g) + b * g)
                if d @ a > math.cos(0.185) or d @ b > math.cos(0.185):
                    continue
                f = W.unit((b - a) - d * ((b - a) @ d))
                w.plate(d * (ground(d) + 13), np.cross(d, f), f, (28, 18, 0.95 * math.acos(a @ b) * G / m), W.BLUE)


def visitor(w):
    """He is quite tall, on the horse."""
    d = W.unit(HOMES[4] + HOMES[7] * 0.9 + HOMES[6] * 0.4)
    f = W.unit(HOMES[4] - d * (HOMES[4] @ d))
    s = np.cross(d, f)
    c = d * (ground(d) + 4)
    k = 1.5
    w.part = "horse"
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + k * (f * i * 26 + s * j * 9 + d * 23), s, d, (9 * k, 9 * k, 46 * k), B)
    w.plate(c + k * d * 59, d, f, (27 * k, 29 * k, 72 * k), B)
    n = W.unit(f + d * 1.2)
    w.plate(c + k * (f * 44 + d * 88), W.unit(d - f), n, (15 * k, 19 * k, 44 * k), B)
    w.plate(c + k * (f * 66 + d * 105), W.unit(d + f * 0.5), W.unit(f - d * 0.5), (14 * k, 16 * k, 36 * k), B)
    w.plate(c - k * (f * 42 - d * 50), f, W.unit(-d - f * 0.3), (9 * k, 8 * k, 44 * k), W.BLUE)
    w.part = "people"
    person(w, c + k * d * 56, d, f, A, C, (1.4, 1.2), 1.1)
    w.plate(c + k * d * 56 + d * 72 + f * 40, W.unit(d - f * 0.6), s, (32, 7, 46), C)
    w.part = "cloth"                                              # and the picnic
    p = W.unit(HOMES[4] * 0.55 + d * 0.5 + s * 0.22)
    x, y = W.tangent_pair(p)
    q = p * (ground(p) + 6)
    for i in range(3):
        for j in range(3):
            w.plate(q + x * 32 * (i - 1) + y * 32 * (j - 1), p, x, (30, 6, 30), C if (i + j) % 2 else W.BLUE)
    w.part = "people"
    for i in range(5):
        a = math.tau * i / 5
        e = x * math.cos(a) + y * math.sin(a)
        person(w, q + e * 78, p, -e, (C, A, B)[i % 3], (B, C, A)[i % 3], (1.3, 0.5), 0.72)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int((lat + 1.6) * 8) % 3 else (A, 0))


def build(w):
    visitor(w)
    for i, u in enumerate(HOMES):
        home(w, i, u)
    walls(w)
    hills(w)
    core(w)
    air.fill(w, "mushroom", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="house")
    land.first(w, "people", "horse", "cloth", "last", "roof", "house", "ladder", "heap", "wall", "ground", "core")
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




def by(i, r, a=0.0, off=0.0):
    u = HOMES[i]
    x, y = W.tangent_pair(u)
    return u * r + (x * math.cos(a) + y * math.sin(a)) * off


SHOTS = {
    "whole": look(eye(0.8, 840, 620), Y * 0, 108, Y),
    "roof": look(by(14, 860, 0.6, 190), by(14, 640), 98, HOMES[14]),
    "off": look(by(12, 830, 2.0, 200), by(12, 590), 98, HOMES[12]),
    "street": look(by(9, 700, 1.2, 330), by(9, 640), 106, HOMES[9]),
    "horse": look(by(6, 860, 0.0, 150), by(4, 640), 100, HOMES[6]),
    "many": look(by(25, 960, 3.0, 420), by(25, 560), 106, HOMES[25]),
}
PARTS = {"nucleus": "Luggage", "membrane": "Sittinggiant", "cytoplasm": ("Scrumping", "layers"), "sky": "Hamlet"}
FLORA = [
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.59},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "ScaleTree", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Wisteria", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Hedgehog", "Time", 2), ("Fox", "Time", 2), ("Rootvole", "Time", 3), ("Squirrel", "Mass", 3))]
HIVES = []
