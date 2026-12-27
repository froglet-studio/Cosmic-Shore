"""Three ice runs down the same small mountain of air, crossing over and under each other.

A run is a gutter that leans. On the straights it lies open to the sky, and in the bends it climbs up its own outside wall until a sled is lying on
its side, held there by nothing but going fast.
"""
import math

import numpy as np

import land
import world as W

KEY = "bobsleigh"
SEED = 1109
NAME = "Lean Into It"
DESCRIPTION = "Three runs of ice fall round the whole world, with their walls rising up in every bend. Drop in at a start tower, keep low in the gutter with the sleds, lean when the ice leans, and come out over the snow at the bottom."
ORIGIN = {
    "maker": "melt that ran the same way until it had cut itself a road",
    "today": "water here is laid once and does not cut (Riverrun)",
    "needs": "a road that leans by as much as its traveller needs",
}
H = W.frame([0.52, 0.31, 0.80], [0.8, 0.5, -0.2])
G0 = 456.0
AXES = [(0.10, 0.25, 1.0), (1.0, 0.15, -0.35), (-0.30, 1.0, 0.25)]
TOP, FOOT = 1030.0, 560.0


def run(j):
    """The middle of the gutter from the tower to the last straight, and which way is down in it."""
    ax = W.unit(H @ np.array(AXES[j]))
    a, b = W.tangent_pair(ax)
    n = 420
    P = []
    for t in np.linspace(0, 1, n):
        e = 2.2 * j + math.tau * 1.62 * t
        la = 0.52 * math.sin(4.7 * e / 1.62 + j) * math.sin(math.pi * min(1, t * 6) / 2) + 0.20 * math.sin(1.3 * e)
        d = (a * math.cos(e) + b * math.sin(e)) * math.cos(la) + ax * math.sin(la)
        P.append(d * (TOP + (FOOT - TOP) * t ** 0.92 + (0 if j == 0 else 26 * math.sin(9 * t + 2 * j))))
    P = W.resample(np.array(P), 37)
    G = np.array([W.unit(v) for v in np.gradient(P, axis=0)])
    K = np.gradient(G, axis=0) / 37
    for _ in range(6):
        K[1:-1] = (K[:-2] + K[1:-1] * 2 + K[2:]) / 4
    U = []
    for p, g, k in zip(P, G, K):
        v = W.unit(p) * 0.0021 + k * 1.0
        U.append(W.unit(v - g * (v @ g)))
    return P, G, np.array(U)


RUNS = [run(j) for j in range(3)]
HALF = 47.0


def chute(w, j):
    P, G, U = RUNS[j]
    team, other = W.TEAMS[j], W.TEAMS[(j + 1) % 3]
    n = len(P)
    for i in range(n):
        p, g, u = P[i], G[i], U[i]
        s = np.cross(g, u)
        lean = 1 - max(0.0, min(1.0, (u @ W.unit(p))))           # nought on a straight, near one in a hard bend
        w.part = "ice"
        for v in range(5):
            q = math.radians(-72 + 36 * v)
            o = s * math.sin(q) - u * math.cos(q)
            w.plate(p + o * HALF, -o, g, (math.radians(36) * HALF * 0.86, 6, 33.5), team if v != 2 and i % 15 < 4 else W.BLUE)
        w.part = "lip"
        for z in (1, -1):
            o = s * z * math.sin(math.radians(98)) - u * math.cos(math.radians(98))
            w.plate(p + o * (HALF + 3), o, g, (9, 11, 34), team)
        if lean > 0.10 and 3 < i < n - 3:                           # the roof over the outside of a bend
            w.part = "ice"
            out = -W.unit(U[i] - W.unit(p) * (U[i] @ W.unit(p)))
            z = 1 if out @ s > 0 else -1
            q = math.radians(118)
            o = s * z * math.sin(q) - u * math.cos(q)
            w.plate(p + o * HALF, -o, g, (24, 5, 32), other if i % 3 == 0 else W.BLUE)
        if i % 7 == 3:                                           # what holds it up: a leg and two arms
            d = W.unit(p - u * (HALF + 14))
            low = np.linalg.norm(p - u * (HALF + 14))
            w.part = "leg"
            for z in (1, -1):
                w.rod([p + s * z * 34 - u * 46, p - u * (HALF + 14)], 7, 7, 26, W.BLUE, normal=g, fill=0.9)
            clear = True
            for m in range(3):
                Q = RUNS[m][0]
                for h in np.arange(low - 70, G0 + 30, -40):
                    clear &= np.linalg.norm(Q - d * h, axis=1).min() > 66
            if clear and i % 14 == 3:
                w.rod([d * (low - 4), d * (G0 - 6)], 8, 8, 34, lambda q, m: other if q % 5 == 2 else W.BLUE, normal=g, fill=0.92)
        if i % 19 == 9:                                         # an arch of lamps over the straight
            w.part = "arch"
            for m in range(9):
                q = math.radians(110 + 140 * m / 8)
                o = s * math.sin(q) - u * math.cos(q)
                t = s * math.cos(q) + u * math.sin(q)
                w.plate(p + o * 66, o, t, (10, 8, 19), other if m % 2 else W.BLUE)


def sled(w, j, i, team):
    """A bullet with two runners and four people tucked down in it."""
    P, G, U = RUNS[j]
    p, g, u = P[i], G[i], U[i]
    s = np.cross(g, u)
    c = p - u * 23
    w.part = "sled"
    for q in range(5):
        x = (q - 2) * 15
        wide = (13, 21, 24, 23, 21)[4 - q]
        w.plate(c + g * x, u, g, (wide, 9, 13.5), team)
        for z in (1, -1):
            w.plate(c + g * x + s * z * (wide / 2 + 2) + u * 8, W.unit(s * z + 0.25 * u), g, (15, 4, 13.5), team if q % 2 else W.BLUE)
    w.plate(c + g * 44 + u * 3, W.unit(u + 0.7 * g), g, (9, 9, 15), team)
    for z in (1, -1):
        w.plate(c + s * z * 12 - u * 11, u, g, (3, 5, 78), W.BLUE)
    w.part = "helmet"
    for q in range(4):
        w.plate(c + g * (18 - 15 * q) + u * 16, u, g, (10, 10, 10), W.TEAMS[(j + 1 + q) % 3] if q % 2 else W.BLUE)
    w.part = "spray"
    for z in (1, -1):
        for m in range(6):
            w.plate(c - g * (48 + 14 * m) + s * z * (10 + 4 * m) - u * (6 - 4 * m), s * z, W.unit(-g + 0.3 * u), (5, 4, 11), W.BLUE)


def tower(w, j):
    """Where they start: a house on stilts with a flag on it and a slope going down into the ice."""
    P, G, U = RUNS[j]
    p, g = P[0], G[0]
    d = W.unit(p)
    f = W.unit(g - d * (g @ d))
    s = np.cross(f, d)
    c = p - f * 92 - d * 34
    team, other = W.TEAMS[j], W.TEAMS[(j + 1) % 3]
    w.part = "tower"
    for a in range(-1, 2):
        for b in range(-1, 2):
            w.plate(c + s * a * 34 + f * b * 34, d, f, (31, 7, 31), W.BLUE)
    for x in (-1, 1):
        for y in (-1, 1):
            w.rod([c + s * x * 46 + f * y * 46 + d * 6, c + s * x * 46 + f * y * 46 + d * 78], 9, 9, 24, W.BLUE, normal=f, fill=0.94)
            w.rod([c + s * x * 42 + f * y * 42 - d * 8, c * 0.80 + s * x * 60 + f * y * 60], 9, 9, 33, W.BLUE, normal=f, fill=0.94)
    for x in (-1, 1):
        for m in range(3):
            for q in range(4):
                w.plate(c + s * x * (11 + 21 * m) + d * (112 - 13 * m) + f * (q - 1.5) * 28, W.unit(d + 0.62 * x * s), f, (22, 5, 26), team if (q + m) % 2 else other)
    w.rod([c + d * 120, c + d * 172], 5, 5, 25, W.BLUE, normal=f, fill=0.94)
    for q in range(4):
        w.plate(c + d * (158 - 2 * q) - f * (13 + 17 * q) + s * 5 * math.sin(1.7 * q), s, f, (26, 4, 16), other)


def snow(w):
    """Soft ground, with firs standing in it and the marks of skis."""
    N, R = land.noise(SEED, 2.4), land.noise(SEED + 5, 6.0)
    for i, d in enumerate(W.fibonacci(900) @ H.T):
        a, b = W.tangent_pair(d)
        e = 3.0 * N(d)
        w.part = "snow"
        w.plate(d * (G0 - 12 + 13 * N(d)), W.unit(d + 0.13 * (a * R(d) + b * N(d))), a * math.cos(e) + b * math.sin(e), (39, 7, 42), W.BLUE)
    near = lambda q: min(np.linalg.norm(P - q, axis=1).min() for P, _, _ in RUNS)
    n = 0
    for i, d in enumerate(W.fibonacci(150) @ H.T):
        h = 96 + 62 * ((i * 0.618) % 1.0)
        if near(d * (G0 + h)) < 88 or N(d) < -0.15:
            continue
        a, b = W.tangent_pair(d)
        team = W.TEAMS[int(np.argmax([d @ (H @ np.array(v)) for v in AXES]))]
        w.part = "fir"
        w.plate(d * (G0 + h * 0.10), a, d, (7, 7, h * 0.22), W.BLUE)
        for j in range(4):
            r = h * 0.32 * (1 - j / 4.8)
            m = (6, 6, 5, 4)[j]
            for q in range(m):
                e = math.tau * (q + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (G0 + h * (0.27 + 0.20 * j)) + o * r * 0.72, W.unit(d + 0.8 * o), W.unit(o - 0.8 * d), (r * 0.60, 5, r * 0.80), W.BLUE if q % 3 == 2 else team)
        w.plate(d * (G0 + h * 1.03), a, d, (6, 6, h * 0.16), W.BLUE)
        n += 1
        if n % 4 == 0:
            w.sow(d * (G0 + 2) + a * h * 0.45, d, (W.BED, W.CLIMB)[(n // 4) % 2])


def build(w):
    for j in range(3):
        chute(w, j)
        tower(w, j)
        n = len(RUNS[j][0])
        for m, f in enumerate((0.09, 0.27, 0.46, 0.63, 0.82)):
            sled(w, j, int(n * f + 3 * j), W.TEAMS[(j + 1 + m) % 3])
    snow(w)
    land.first(w, "sled", "helmet", "tower", "lip", "ice", "arch", "spray", "fir", "leg", "snow")


def ride(j, f, back=9, up=16, fov=96):
    P, G, U = RUNS[j]
    i = int(len(P) * f)
    return {"pos": (P[i - back] + U[i - back] * up).tolist(), "target": P[i + 3].tolist(), "fov": fov, "up": U[i].tolist()}


def aside(j, f, out, up, fov=84):
    P, G, U = RUNS[j]
    i = int(len(P) * f)
    d = W.unit(P[i])
    s = np.cross(G[i], d)
    return {"pos": (P[i] + s * out + d * up).tolist(), "target": P[i].tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 96, "elevation": 34, "radius": 960, "distance": 1.0, "centreOrigin": True, "fov": 60},
    "tower": aside(0, 0.02, 260, 90),
    "ride": ride(0, 0.27),
    "bend": aside(1, 0.40, -270, 70),
    "low": ride(2, 0.63, 8, 14),
    "firs": aside(2, 0.92, 230, 10, 96),
}
PARTS = {"nucleus": "Orrery", "membrane": "Penguinslide", "cytoplasm": ("Snowday", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 6), ("Swallow", "Space", 6), ("Firefly", "Charge", 5), ("Beetle", "Mass", 4))]
HIVES = []
