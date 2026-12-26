"""The guide said left. Everybody heard something different.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "forwardforward"
SEED = 2903
NAME = "Forward, Forward, Too Late"
DESCRIPTION = "The river winds down right round the core, four times, from the top to the bottom, getting narrower and steeper and whiter as it goes. There are boulders as big as sheds, and the water piles up on one side of them and digs a hole on the other. Three rafts are on it. The first is doing very well. The second has gone in backwards, with everybody paddling. The third is quite empty and is having the best run of all, and its crew are coming along behind it with only their heads out. It all runs on the outside with its banks turned in, so from the core you can see the whole way down. Get between the banks and run it from the top."
ORIGIN = {
    "maker": "a lot of water with somewhere to be",
    "today": "the river here is wide and slow and lets you think",
    "needs": "a steep bed, boulders that will not move, and paddles",
}
G0 = 456.0
R0 = -880.0                                                        # the bed is outside and up is inward, so the whole run is in sight
H = W.frame([0.62, -0.20, 0.76], [0.10, 0.97, 0.18])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
TURNS = 4.0


def bed(t):
    """The middle of the river, 0 at the top and 1 at the bottom: (place on the ball, which way it runs, to its right)."""
    def at(u):
        lat = 1.22 - 2.44 * u + 0.055 * math.sin(math.tau * 9 * u)
        a = math.tau * TURNS * u
        return (X * math.cos(a) + Z * math.sin(a)) * math.cos(lat) + Y * math.sin(lat)
    d = -at(t)
    v = at(t + 0.0008) - at(t - 0.0008)
    v = W.unit(v - d * (v @ d))
    return d, v, np.cross(d, v)


def wide(t):
    return 158 - 44 * t + 20 * math.sin(math.tau * 6.5 * t)


def even(n):
    """n places along it the same way apart."""
    u = np.linspace(0, 1, 1500)
    p = np.array([bed(x)[0] for x in u])
    far = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return np.interp((np.arange(n) + 0.5) / n * far[-1], far, u), far[-1] * -R0


ROCKS = [(0.05 + 0.0375 * k, (0.0, 0.46, -0.44, 0.2, -0.3)[k % 5], 40 + 20 * abs(math.sin(2.2 * k)), k) for k in range(25)]
RAFTS = ((0.30, 0.0), (0.475, math.pi), (0.66, 0.5))


def river(w):
    ts, long = even(330)
    step = long / 300
    for i, t in enumerate(ts):
        d, v, s = bed(t)
        r = wide(t)
        w.part = "bank"
        for z in (-1, 1):                                          # two courses of rock, leaning out
            for y in range(2):
                w.plate(d * (R0 + 18 + 50 * y) + s * z * (r + 15 + 15 * y + 5 * math.sin(1.9 * i + y)), W.unit(-s * z + d * 0.4), v, (46, 14, step * 0.94), (B, C)[(i // 6 + y) % 2] if y else W.BLUE)
        w.part = "water"
        lanes = 5
        for j in range(lanes):
            q = (j - 2) / 2.4
            if (3 * i + 5 * j) % 7 > 4:
                continue
            swell = 9 * math.sin(i * 0.9 + 2.0 * abs(q)) * (0.5 + t)
            w.plate(d * (R0 + 9 + swell) + s * q * r - v * abs(q) * 17, W.unit(d - v * 0.35 * math.cos(i * 0.9 + 2.0 * abs(q)) * (0.5 + t)), W.unit(v + s * q * 0.35), (r * 0.30, 7, step * 0.90), A if (i + j) % 3 else W.BLUE)


def boulders(w):
    for t, q, r, k in ROCKS:
        d, v, s = bed(t)
        c = d * (R0 + 12) + s * q * wide(t)
        w.part = "boulder"
        for i in range(4):
            y = math.pi * 0.5 * (i + 0.4) / 4
            x = r * math.cos(y)
            m = max(3, round(math.tau * x / 27))
            for j in range(m):
                a = math.tau * (j + 0.5 * (i % 2)) / m
                e = s * math.cos(a) + v * math.sin(a)
                n = W.unit(e * math.cos(y) + d * math.sin(y))
                w.plate(c + e * x + d * r * 1.5 * math.sin(y), n, W.unit(d * math.cos(y) - e * math.sin(y)), (math.tau * x / m * 0.88, 10, r * 0.55), (B, C)[k % 2])
        w.part = "white"                                           # piled up in front, a hole and a tail behind
        for j in range(7):
            a = -1.3 + 2.6 * j / 6
            e = -v * math.cos(a) + s * math.sin(a)
            n = W.unit(e * 0.5 + d)
            w.plate(c + e * (r + 24) + d * (28 + 28 * math.cos(a)), W.unit(e * 0.8 + d * 0.6), np.cross(n, e), (31, 8, 34), W.BLUE if j % 2 else A)
        for j in range(8):
            z = 1 if j % 2 else -1
            y = j // 2
            w.plate(c + v * (r + 18 + 36 * y) + s * z * (r * 0.7 + 8 * y) + d * (8 + 11 * (y % 2)), W.unit(d + s * z * 0.5), W.unit(v + s * z * 0.4), (14, 8, 34), W.BLUE)


def raft(w, t, turn, crew):
    d, v, s = bed(t)
    f = W.unit(v * math.cos(turn) + s * math.sin(turn) + d * (0.22 if crew == 1 else -0.10))
    up = W.unit(d - f * (f @ d))
    r = np.cross(up, f)
    c = d * (R0 + 56)
    w.part = "raft"
    for i in range(18):                                            # a fat tube, pointed up at both ends
        a = math.tau * i / 18
        e = r * math.cos(a) * 64 + f * math.sin(a) * 108
        lift = 25 * abs(math.sin(a)) ** 3
        tan = W.unit(-r * math.sin(a) * 64 + f * math.cos(a) * 108)
        out = np.cross(tan, up)
        for b in range(4):
            g = math.tau * (b + 0.5) / 4
            n = out * math.cos(g) + up * math.sin(g)
            w.plate(c + e + up * lift + n * 15, n, tan, (25, 7, 35 if abs(math.sin(a)) < 0.6 else 25), C if (i // 3) % 2 else A)
    for i in range(3):
        w.plate(c + f * (i - 1) * 62 - up * 8, up, r, (44, 9, 90), B)
    w.part = "people"
    if crew:
        for i in range(4):
            z = 1 if i % 2 else -1
            p = c + f * (46 - 80 * (i // 2)) + r * z * 38 - up * 4
            person(w, p, up, W.unit(f + r * z * 0.4), (B, C)[(i + crew) % 2], (C, W.BLUE, A, B)[i], (1.9, 1.2) if z > 0 else (1.2, 1.9), 0.95)
            w.part = "paddle"
            g = W.unit(r * z * 0.75 - up * 0.65 + f * (0.4 if crew == 1 else -0.5 + 0.5 * i))
            w.plate(p + up * 66 + f * 30 + g * 50, np.cross(g, f), g, (7, 7, 98), W.BLUE)
            w.plate(p + up * 66 + f * 30 + g * 118, W.unit(f - g * (f @ g)), g, (28, 7, 40), C)
            w.part = "people"
    else:
        for i in range(4):                                         # still coming
            d2, v2, s2 = bed(t - 0.022 - 0.010 * i)
            person(w, d2 * (R0 - 42) + s2 * 36 * (-1) ** i, d2, v2, (B, C, A, B)[i], (C, A, C, W.BLUE)[i], ((2.8, 2.8), (2.8, 0.6), (2.5, 2.5), (0.6, 2.8))[i], 1.1)
    w.part = "splash"
    for j in range(9):
        a = -1.2 + 2.4 * j / 8
        e = f * math.cos(a) + r * math.sin(a)
        for i in range(2):
            g = W.unit(e * (1 - 0.4 * i) + up * (0.8 + 0.7 * i))
            w.plate(c + e * (92 + 38 * abs(math.cos(a))) + g * (18 + 42 * i), np.cross(g, np.cross(up, e)), g, (14 - 4 * i, 7, 36), W.BLUE if (i + j) % 2 else A)


def rafts(w):
    for k, (t, turn) in enumerate(RAFTS):
        raft(w, t, turn, (1, 2, 0)[k])


def pines(w):
    """On the core, where you can see it all from."""
    w.part = "pine"
    for k, o in enumerate(W.fibonacci(120)):
        e = X * o[0] + Y * o[1] + Z * o[2]
        a1, a2 = W.tangent_pair(e)
        tall = 88 + 34 * abs(math.sin(1.7 * k))
        for i in range(3):
            x = (27, 19, 10)[i]
            for j in range(4):
                a = math.tau * (j + 0.5 * i) / 4
                q = a1 * math.cos(a) + a2 * math.sin(a)
                w.plate(e * (G0 + tall * (0.24 + 0.29 * i)) + q * x * 0.8, W.unit(q + e * 0.4), W.unit(e - q * 0.4), (x * 1.0, 6, tall * 0.29), B if k % 3 else W.BLUE)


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
    ball(w, 34, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    rafts(w)
    boulders(w)
    river(w)
    pines(w)
    core(w)
    land.first(w, "people", "paddle", "raft", "boulder", "splash", "white", "bank", "water", "pine", "core")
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


def run(t, h, ahead, side=0.0, fov=96):
    d, v, s = bed(t)
    return look(d * (R0 + h) + s * side, bed(t + ahead)[0] * (R0 + h * 0.25), fov, d)


SHOTS = {
    "whole": look(-Y * 60 + X * 1120, X * 0, 98, Y),
    "first": run(0.270, 230, 0.034, 60),
    "backwards": run(0.510, 230, -0.036, -50),
    "empty": run(0.625, 250, 0.040, 40),
    "low": run(0.40, 100, 0.06, 0, 104),
    "inside": look(Z * 560 + Y * 120, X * 700 - Y * 160, 104, Y),
}
PARTS = {"nucleus": "Masks", "membrane": "Roots", "cytoplasm": ("Boat", "streams"), "sky": "Currents"}
FLORA = [
    {"species": "Cattail", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.3},
    {"species": "Ivy", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.3},
    {"species": "Lupin", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.3},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Dragonfly", "Charge", 5), ("Ram", "Mass", 3), ("Crane", "Time", 3))]
HIVES = []
