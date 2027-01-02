"""Tall round towers with the road on the outside, winding up to the top, and a donkey going up.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "goupitonadonkey"
SEED = 3810
NAME = "You Go Up It on a Donkey"
DESCRIPTION = "They forgot to put the stairs inside. Or perhaps they thought about it for a long time, and this is what they thought. The road goes up the outside, round and round, and it starts off as wide as a street and gets narrower the higher you go, and there is no rail. There was a king who used to ride up it on a white donkey, in the evening, to see how his city was getting on. He did not go up it on a horse because a horse would have looked over the edge. The donkey never did. At the top there is a little round room with eight windows and nothing in it at all. Then you have to turn a donkey round. Go up the outside. It does not matter how fast you go, it is always the same way round."
ORIGIN = {
    "maker": "a king, and somewhere to look from",
    "today": "a road that goes up the outside",
    "needs": "a donkey who does not look down",
}
G0 = 456.0
H = W.frame([0.24, 0.93, 0.28], [0.95, -0.17, -0.28])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


GROUND = -430.0
#         round, how far out, how fat, how tall, how many times round, whose
TOWERS = ((0.35, 800.0, 215.0, 960.0, 5.0, C), (2.45, 810.0, 205.0, 760.0, 4.0, B), (4.50, 800.0, 210.0, 880.0, 4.6, A), (1.45, 890.0, 120.0, 430.0, 3.0, A), (3.50, 890.0, 120.0, 520.0, 3.2, C), (5.45, 900.0, 115.0, 390.0, 2.8, B))


def place(T):
    o, t = frame(T[0])
    return o * T[1] + Y * GROUND, o, t


def climb(T, g):
    """Where the outside edge of the road is at g of the way up, and which way is out."""
    q, R, fat, tall, turns, hue = T
    c, o, t = place(T)
    # it goes up the same slope all the way, so the higher rounds are quicker
    k = 1 - (1 - g) ** 1.35
    r = fat * (1 - 0.80 * k)
    a = math.tau * turns * g + 0.8
    e = o * math.cos(a) + t * math.sin(a)
    return c + e * r + Y * (tall * 0.90 * k + 14), e, r


def tower(w, T, k0):
    q, R, fat, tall, turns, hue = T
    c, o, t = place(T)
    N = 4000
    G = np.linspace(0, 1, N)
    P = np.stack([climb(T, g)[0] for g in G])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    n = round(d[-1] / 47)
    S = np.interp(np.linspace(0, d[-1], n + 1), d, G)
    for i in range(n):
        g = (S[i] + S[i + 1]) / 2
        a, b = climb(T, S[i])[0], climb(T, S[i + 1])[0]
        p, e, r = climb(T, g)
        f = W.unit(b - a)
        L = np.linalg.norm(b - a)
        wide = max(17, 0.29 * r)
        w.part = "road"
        w.plate(p - e * wide / 2, W.unit(Y - f * (Y @ f)), f, (wide, 10, L * 0.96), hue)
        w.part = "wall"                                           # the wall underneath it, down as far as the road below
        g0 = g - 1.0 / turns
        low = climb(T, g0)[0] @ Y if g0 > 0 else GROUND
        H = p @ Y - 7 - low
        m = max(1, round(H / 62))
        for h in range(m):
            y = low + H * (h + 0.5) / m
            w.plate(c + e * (r - 5) + Y * (y - GROUND), W.unit(e + Y * 0.12), Y, (L * 0.95, 13, H / m * 0.95), hue if h == m - 1 and m > 1 else W.BLUE)
        if i % 9 == 4 and T[3] > 600:
            w.sow(p - e * wide * 0.8 + Y * 7, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 9 % 3])
    top = c + Y * tall * 0.90 + Y * 20                            # the little room
    r = max(24, fat * 0.17)
    w.part = "room"
    for j in range(8):
        a = math.tau * j / 8
        e = o * math.cos(a) + t * math.sin(a)
        w.plate(top + e * r + Y * 26, e, Y, (r * 0.40, 8, 52), hue)
        w.plate(top + e * r + Y * 58, e, np.cross(Y, e), (13, 10, r * 0.78), W.BLUE)
        w.plate(top + e * r * 0.55 + Y * 80, W.unit(e + Y * 0.8), np.cross(Y, e), (r * 1.1, 8, r * 0.42), C if hue != C else B)


def donkey(w, c, u, f, hue, rider=None, size=1.0):
    s = np.cross(u, f)
    k = size
    w.part = "donkey"
    for i in (-1, 1):
        for j in (-1, 1):
            w.plate(c + k * (f * i * 17 + s * j * 7 + u * 15), s, u, (7 * k, 7 * k, 30 * k), hue)
    w.plate(c + k * u * 41, u, f, (21 * k, 23 * k, 48 * k), hue)
    d = W.unit(f + u)
    w.plate(c + k * (f * 31 + u * 58), W.unit(u - f), d, (11 * k, 11 * k, 28 * k), hue)
    w.plate(c + k * (f * 47 + u * 67), W.unit(u + f * 0.4), W.unit(f - u * 0.4), (12 * k, 12 * k, 26 * k), hue)
    for j in (-1, 1):
        w.plate(c + k * (f * 33 + u * 84 + s * j * 6), s, W.unit(u + s * j * 0.3), (6 * k, 5 * k, 24 * k), W.BLUE)
    w.plate(c + k * (u * 55), u, s, (22 * k, 6 * k, 30 * k), C if hue != C else B)
    if rider:
        w.part = "people"
        person(w, c + k * u * 34, u, f, rider, C, (1.2, 1.2), 0.7 * k)


def going_up(w):
    for T, g, hue, rider, size in ((TOWERS[0], 0.115, W.BLUE, A, 1.0), (TOWERS[0], 0.33, W.BLUE, B, 0.85), (TOWERS[1], 0.18, A, C, 0.9), (TOWERS[2], 0.10, B, C, 0.95), (TOWERS[2], 0.30, W.BLUE, None, 0.8)):
        p, e, r = climb(T, g)
        f = W.unit(climb(T, g + 0.004)[0] - climb(T, g - 0.004)[0])
        u = W.unit(Y - f * (Y @ f))
        donkey(w, p - e * max(17, 0.29 * r) * 0.5 + u * 6, u, f, hue, rider, size)


def city(w):
    """Flat roofs, and yards, and a wall all round it."""
    k = 0
    for g in range(6):
        r = 500 + 104 * g
        n = round(math.tau * r / 118)
        for i in range(n):
            q = math.tau * (i + 0.5 * (g % 2)) / n
            o, t = frame(q)
            c = o * r + Y * GROUND
            if np.linalg.norm(c) > 1105:
                continue
            w.part = "ground"
            w.plate(c - Y * 8, Y, t, (98, 9, math.tau * r / n * 0.95), W.BLUE if g % 2 else A)
            if any(np.linalg.norm(c - place(T)[0]) < T[2] + 76 for T in TOWERS):
                continue
            k += 1
            if k % 4 == 0:
                w.sow(c, Y, (W.BED, W.CLIMB, W.LEDGE)[k // 4 % 3])
                continue
            H = 44 + 34 * math.sin(2.7 * k) ** 2
            w.part = "house"
            for z in (-1, 1):
                w.plate(c + t * z * 34 + Y * H / 2, t, o, (H, 8, 62), W.BLUE)
                w.plate(c + o * z * 31 + Y * H / 2, o, t, (H, 8, 60), (B, C, W.BLUE)[k % 3])
            w.plate(c + Y * (H - 7), Y, t, (54, 7, 58), (B, C, A)[k % 3])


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int(((lat + 1.6) * 5 + q / math.tau * 4) % 4) else (B, 0))


def build(w):
    going_up(w)
    for k, T in enumerate(TOWERS):
        tower(w, T, k)
    city(w)
    core(w)
    air.fill(w, "bell", "steps", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="parcel")
    land.first(w, "people", "donkey", "room", "road", "wall", "house", "ground", "core")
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




def by(k, g, up, out):
    p, e, r = climb(TOWERS[k], g)
    return p + Y * up + e * out


SHOTS = {
    "whole": look(eye(1.4, 900, 640), Y * -40, 110, Y),
    "donkey": look(by(0, 0.06, 130, 150), by(0, 0.115, 40, 0), 96, Y),
    "up": look(place(TOWERS[0])[0] - frame(0.35)[1] * 390 + Y * 90, place(TOWERS[0])[0] + Y * 560, 108, Y),
    "top": look(by(0, 0.93, 210, 210), by(0, 0.45, 0, 0), 104, Y),
    "streets": look(eye(1.15, 760, -330), eye(2.2, 800, -140), 106, Y),
    "two": look(eye(3.45, 830, 330), eye(4.45, 790, 60), 104, Y),
}
PARTS = {"nucleus": "Bells", "membrane": "Castlecut", "cytoplasm": ("Farriery", "layers"), "sky": "Errantry"}
FLORA = [
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dachshund", "Charge", 4), ("Tapirus", "Space", 2), ("Tarsier", "Time", 4), ("Earwig", "Mass", 4), ("Dryocopus", "Mass", 4))]
HIVES = []
