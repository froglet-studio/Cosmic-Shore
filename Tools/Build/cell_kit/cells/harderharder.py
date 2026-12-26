"""It is not an argument, it is only curling.
"""
import math

import numpy as np

import land
import world as W

KEY = "harderharder"
SEED = 2467
NAME = "Harder, Harder"
DESCRIPTION = "A sheet of ice goes out from the core like a brim, with four great painted targets on it, and the core is a curling stone that nobody has the arm for. Smaller ones are sliding in from all round. Two people run in front of every one of them scrubbing the ice as hard as they can, and the person who threw it is still down on one knee, shouting. Turn over and somebody is playing on the underneath as well. Fly down the ice behind a stone and into the middle of the rings."
ORIGIN = {
    "maker": "a village with a pond and a long winter",
    "today": "the ice here has never been swept by anybody",
    "needs": "brooms, and somebody with a loud voice",
}
G0 = 456.0
H = W.frame([0.26, 0.86, 0.44], [0.90, -0.34, 0.14])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
MID, HOUSE = 822.0, 236.0                                        # where a target sits, and how big it is


def at(e, r, h=0.0):
    g = X * math.cos(e) + Z * math.sin(e)
    return g * r + Y * h, g, Z * math.cos(e) - X * math.sin(e)


TEES = [math.tau * k / 4 for k in range(4)]


def ice(w):
    w.part = "ice"
    rows = 11
    for j in range(rows):
        r = 500 + (1086 - 500) * (j + 0.5) / rows
        n = round(math.tau * r / 76)
        for i in range(n):
            p, g, f = at(math.tau * (i + 0.5 * (j % 2)) / n, r)
            if min(np.linalg.norm(p - at(e, MID)[0]) for e in TEES) < HOUSE + 30:
                continue
            w.plate(p, Y, f, (586 / rows * 0.95, 11, math.tau * r / n * 0.96), W.BLUE)
            if j in (0, 10) and i % 6 == 2:
                w.sow(p + Y * 7, Y, W.BED)
                w.sow(p - Y * 7, -Y, W.LEDGE)
    w.part = "house"
    for t, e in enumerate(TEES):
        c, g, f = at(e, MID)
        hue = ((C, B), (A, C), (B, A), (C, B))[t]
        for j in range(8):
            r = HOUSE * (j + 0.5) / 8
            n = max(4, round(math.tau * r / 46))
            for i in range(n):
                q = math.tau * (i + 0.5) / n
                d = g * math.cos(q) + f * math.sin(q)
                w.plate(c + d * r, Y, f * math.cos(q) - g * math.sin(q), (HOUSE / 8 * 0.93, 12, math.tau * r / n * 0.93),
                        (hue[0], W.BLUE, W.BLUE, hue[1], hue[1], W.BLUE, hue[0], hue[0])[j])
    w.part = "edge"
    for i in range(90):
        p, g, f = at(math.tau * (i + 0.5) / 90, 1094)
        w.plate(p, g, f, (52, 9, math.tau * 1094 / 90 * 0.95), (A, B, C)[i // 5 % 3])


def stone(w, c, u, f, hue, K=1.0):
    w.part = "stone"
    s = np.cross(u, f)
    for j, (r, h) in enumerate(((30, 8), (39, 24), (30, 40))):
        for i in range(10):
            q = math.tau * i / 10
            d = s * math.cos(q) + f * math.sin(q)
            w.plate(c + (d * r + u * h) * K, W.unit(d + u * (-0.7, 0, 0.7)[j]), f * math.cos(q) - s * math.sin(q), (15 * K, 8 * K, math.tau * r / 10 * 0.9 * K), hue if j == 1 else W.BLUE)
    w.plate(c + u * 47 * K, u, f, (44 * K, 6 * K, 44 * K), hue)
    w.plate(c + (u * 62 - f * 14) * K, f, u, (10 * K, 10 * K, 22 * K), hue)
    w.plate(c + (u * 76 + f * 4) * K, u, f, (11 * K, 10 * K, 48 * K), hue)


def sweeper(w, c, u, f, to, hue, hat, K):
    """Running along f and leaning on a broom that is at `to`."""
    s = np.cross(u, f)
    v = W.unit(to - c - u * ((to - c) @ u))
    lean = W.unit(u + v * 0.75)
    t = np.cross(u, v)
    P = lambda a, b, h: c + (t * a + v * b + u * h) * K
    for z in (-1, 1):
        w.plate(P(z * 9, -4 + 9 * z, 20), t, W.unit(u - v * 0.4 * z), (12 * K, 12 * K, 42 * K), W.BLUE)
    w.plate(c + (u * 42 + lean * 21 + v * 4) * K, np.cross(t, lean), lean, (30 * K, 17 * K, 34 * K), hue)
    head = c + (u * 42 + lean * 51 + v * 8) * K
    w.plate(head, np.cross(t, lean), lean, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(head + lean * 15 * K, lean, v, (25 * K, 9 * K, 28 * K), hat)
    top = c + (u * 66 + v * 32) * K
    foot = to + u * 14
    d = foot - top
    w.plate((top + foot) / 2, t, d, (8 * K, 8 * K, np.linalg.norm(d)), C if hue != C else A)
    w.plate(to + u * 9, u, t, (24 * K, 13 * K, 50 * K), C if hue != C else A)
    for z in (-1, 1):
        a = c + (u * 42 + lean * 30 + t * z * 21) * K
        b = top + d * (0.05 + 0.18 * (z > 0))
        w.plate((a + b) / 2, t, b - a, (8 * K, 8 * K, np.linalg.norm(b - a) * 0.82), hue)


def thrower(w, c, u, f, hue, hat, K):
    """One knee down, one leg out behind, one arm out in front."""
    s = np.cross(u, f)
    P = lambda a, b, h: c + (s * a + f * b + u * h) * K
    w.plate(P(-9, 12, 14), s, u, (12 * K, 12 * K, 28 * K), W.BLUE)
    w.plate(P(-9, 0, 31), s, W.unit(f + u * 0.15), (12 * K, 12 * K, 28 * K), W.BLUE)
    w.plate(P(9, -46, 14), s, W.unit(f + u * 0.35), (12 * K, 12 * K, 66 * K), W.BLUE)
    w.plate(P(0, 2, 50), W.unit(f - u * 0.7), W.unit(u + f * 0.7), (30 * K, 17 * K, 36 * K), hue)
    w.plate(P(0, 24, 72), f, u, (18 * K, 18 * K, 18 * K), W.BLUE)
    w.plate(P(0, 22, 86), u, f, (25 * K, 9 * K, 28 * K), hat)
    w.plate(P(17, 40, 52), s, W.unit(f - u * 0.3), (9 * K, 9 * K, 44 * K), hue)
    w.plate(P(-18, 8, 78), s, W.unit(u + f * 0.4), (9 * K, 9 * K, 38 * K), hue)


def matches(w):
    K = 1.85
    for up in (1, -1):
        u = Y * up
        lift = 7 * up
        for t, e in enumerate(TEES):
            c, g, f = at(e, MID, lift)
            one, two = ((A, B), (B, C), (C, A), (A, B))[t]
            turn = 1 if up > 0 else -1
            for i, (a, b) in enumerate(((10, 18), (-96, 60), (84, -118), (-40, -170), (150, 90), (-190, -30))[:6 - t % 2]):
                stone(w, c + g * a + f * b * turn, u, f * turn, one if i % 2 else two, 1.1)
            for k, away in enumerate((0.52, )):                  # the one on its way
                e2 = e - turn * away
                p, g2, f2 = at(e2, MID, lift)
                f2 = f2 * turn
                stone(w, p, u, f2, one, 1.35)
                w.part = "people"
                for z in (-1, 1):
                    to = at(e2 + turn * (0.105 + 0.062 * (z > 0)), MID + 14 * z, lift)[0]
                    sweeper(w, at(e2 + turn * 0.10, MID + 122 * z, lift)[0], u, f2, to, one, two, K)
                thrower(w, at(e2 - turn * 0.235, MID, lift)[0], u, f2, one, two, K)
            w.part = "people"
            p, g2, f2 = at(e + turn * 0.33, MID, lift)           # and the one at the far end who points
            person(w, p, u, -f2 * turn, two, one, (2.2, 1.5), K)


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
    """Granite, a painted band round the middle, and a handle on the top."""
    ball(w, 30, 6, lambda lat, q: (C, 6) if abs(lat) < 0.16 else ((W.BLUE, 0) if abs(lat) < 0.86 else (A, 0)))
    w.part = "handle"
    for up in (1, -1):
        u = Y * up
        for k in range(4):
            w.plate(u * (G0 + 12 + 34 * k) - X * 110, X, u, (60, 60, 31), A)
        for k in range(8):
            w.plate(u * (G0 + 160 + 16 * math.sin(k / 7 * math.pi)) + X * (-128 + 48 * k), u, X, (66, 46, 45), A if k < 7 else B)


def flags(w):
    """Bunting, high over both sides."""
    for up in (1, -1):
        m = 60
        w.part = "string"
        top = lambda e: at(e, 760, up * (400 + 46 * abs(math.cos(2 * e))))[0]
        for i in range(m):
            p0, p1 = top(math.tau * i / m), top(math.tau * (i + 1) / m)
            w.part = "string"
            w.plate((p0 + p1) / 2, Y, p1 - p0, (8, 7, np.linalg.norm(p1 - p0) * 0.95), W.BLUE)
            w.part = "flag"
            c = (p0 + p1) / 2
            g = W.unit(c - Y * (c @ Y))
            for j in range(3):
                w.plate(c - Y * up * (17 + 17 * j), g, p1 - p0, (16, 5, 52 - 18 * j), W.TEAMS[i % 3])


def build(w):
    matches(w)
    core(w)
    flags(w)
    ice(w)
    land.first(w, "people", "stone", "handle", "flag", "core", "string", "house", "edge", "ice")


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
    "whole": look(Y * 780 + at(0.8, 720)[0], at(0.8, 120)[0], 96, Y),
    "thrown": look(at(-0.52 - 0.50, MID + 60, 300)[0], at(-0.28, MID - 40, 0)[0], 88, Y),
    "sweeping": look(at(math.pi / 2 - 0.02, MID + 130, 240)[0], at(math.pi / 2 - 0.50, MID, 50)[0], 90, Y),
    "house": look(at(0.0, 1060, 330)[0], at(0.0, 800, 0)[0], 92, Y),
    "under": look(at(2.2, 1050, -330)[0], at(2.9, 800, -20)[0], 94, -Y),
    "handle": look(at(3.9, 800, 560)[0], Y * 520, 90, Y),
}
PARTS = {"nucleus": "Armillary", "membrane": "Veins", "cytoplasm": ("Snowflake", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Lupin", "element": "Time", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 5), ("Hare", "Time", 4), ("Firefly", "Charge", 5), ("Beetle", "Mass", 3))]
HIVES = []
