"""A wave made of people, going round a stadium with the core for its pitch.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "hereitcomesagain"
SEED = 3127
NAME = "Get Ready, Here It Comes Again"
DESCRIPTION = "Nobody has scored for an hour. So somebody stood up and put their arms in the air and sat down again, and the people next to them did it, and the people next to them, and now it is going all the way round. Nobody in it goes anywhere. They only stand up and sit down, and yet something is running round the ground faster than any of the players. There are three of them now, one behind another. Fly along with one at the height of their hands. There is a person with a pie who is not getting up for anybody."
ORIGIN = {
    "maker": "nine hundred people with nothing to look at",
    "today": "what goes round here has to be a thing",
    "needs": "a crowd in which everybody copies the next one along",
}
G0 = 456.0
H = W.frame([0.24, 0.52, 0.82], [-0.30, 0.82, -0.48])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

ROWS, SEATS = 7, 84


def seat(q, row, side):
    """Two stands face each other over the pitch, and their back rows are the highest."""
    o = X * math.cos(q) + Z * math.sin(q)
    return o * (640 + 44 * row) + Y * side * (150 + 62 * row), W.unit(o * -0.42 + Y * side * 0.91), o


def crest(q):
    """0 for sitting, 1 for as high as they can reach."""
    x = (3 * q / math.tau) % 1
    return max(0.0, 1 - abs(x - 0.5) / 0.20), x < 0.5


def crowd(w):
    for side in (-1, 1):
        for row in range(ROWS):
            for i in range(SEATS):
                q = math.tau * (i + 0.5 * (row % 2)) / SEATS
                if (i + 3) % 14 == 0:
                    continue                                      # the steps between the blocks
                p, u, o = seat(q, row, side)
                h, going = crest(q + 0.05 * row)
                f = W.unit(-o * 0.78 + Y * side * -0.62 + u * 0)
                f = W.unit(-o - u * (-o @ u))
                s = np.cross(u, f)
                pie = side > 0 and row == 2 and i == 34
                if pie:
                    h = 0.0
                hue = W.BLUE if h == 0 else (A if going else B) if h < 0.62 else C
                w.part = "crowd"
                y = 22 + 38 * h
                w.plate(p + u * y, f, u, (30, 15, 27 + 24 * h), hue)
                w.plate(p + u * (y + 26 + 12 * h), f, u, (17, 17, 17), W.BLUE if h > 0 else (A, B, C)[(i * 7 + row * 3) % 3])
                if h > 0.3:
                    for z in (-1, 1):
                        w.plate(p + u * (y + 34 + 24 * h) + s * z * (21 - 5 * h), s, u + s * z * 0.25, (8, 8, 26 + 22 * h), hue)
                if pie:
                    w.part = "pie"
                    w.plate(p + u * 46 + f * 26, u, f, (30, 12, 30), C)
                    w.plate(p + u * 56 + f * 26, u, f, (22, 7, 22), A)
    w.part = "step"
    for side in (-1, 1):
        for row in range(ROWS):
            m = 60
            for i in range(m):
                q = math.tau * i / m
                p, u, o = seat(q, row, side)
                w.plate(p - u * 6, u, np.cross(u, o), (62, 9, math.tau * np.linalg.norm(p - Y * (p @ Y)) / m * 0.95), W.BLUE if row % 3 else (A if side > 0 else B))


def lights(w):
    for k in range(6):
        q = math.tau * k / 6 + 0.26
        for side in (-1, 1):
            p, u, o = seat(q, ROWS - 1, side)
            w.part = "light"
            for g in range(4):
                w.plate(p + o * 34 + Y * side * (20 + 48 * g), o, Y, (13, 13, 46), W.BLUE)
            c = p + o * 20 + Y * side * 232
            c = c * min(1, 1075 / np.linalg.norm(c))
            n = W.unit(-c)
            s = W.unit(np.cross(n, Y))
            g = np.cross(s, n)
            for a in range(4):
                for b in range(2):
                    w.plate(c + s * (a - 1.5) * 31 + g * (b - 0.5) * 34, n, g, (27, 10, 30), C if (a + b) % 2 else A)


def game(w):
    """Twenty-two of them and somebody in the middle with a whistle, all looking at the crowd."""
    w.part = "people"
    for i in range(23):
        q = 2.39996 * i
        lat = (0.92 + 0.34 * math.sin(1.9 * i)) * (1 if i % 2 else -1)
        d = Y * math.sin(lat) + (X * math.cos(q) + Z * math.sin(q)) * math.cos(lat)
        t = np.cross(Y, d)
        person(w, d * (G0 + 2), d, t * math.cos(i) + np.cross(d, t) * math.sin(i), (A, B)[i % 2] if i < 22 else C, (B, A)[i % 2] if i < 22 else W.BLUE, ((0.3, 0.9), (0.2, 0.2), (2.6, 0.3))[i % 3], 0.95)
    d = W.unit(X * 0.6 + Y * 0.8)
    w.part = "football"
    for e in W.fibonacci(20):
        e = np.asarray(e, float)
        w.plate(d * (G0 + 26) + Z * 60 + e * 19, e, np.cross(e, X + Y * 0.2), (13, 6, 13), C)
    w.part = "goal"
    for k in range(2):
        q = math.pi * k + 0.9
        d = (X * math.cos(q) + Z * math.sin(q)) * 0.74 + Y * (0.67 if k else -0.67)
        t = W.unit(np.cross(Y, d))
        v = np.cross(d, t)
        for z in (-1, 1):
            for g in range(2):
                w.plate(d * (G0 + 28 + 48 * g) + v * z * 92, t, d, (11, 11, 46), C)
        for g in range(4):
            w.plate(d * (G0 + 104) + v * (g - 1.5) * 48, d, v, (11, 11, 46), C)
        for a in range(5):
            for b in range(3):
                w.plate(d * (G0 + 20 + 32 * b) + v * (a - 2) * 42 + t * (38 + 5 * b), t, d, (5, 5, 28), W.BLUE)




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


def beds(w, r):
    """Room for plants, all over the core."""
    for i, d in enumerate(W.fibonacci(90)):
        d = np.asarray(d, float)
        w.sow(d * r, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def core(w):
    """Mown in stripes, with the lines painted."""
    def hue(lat, q):
        if abs(abs(lat) - 0.42) < 0.05 or abs(abs(lat) - 1.22) < 0.05:
            return C, 3
        if abs(lat) > 0.42:
            return (A if int(q / (math.tau / 16)) % 2 else W.BLUE), 0
        return W.BLUE, 0
    ball(w, 36, 16, hue)


def build(w):
    game(w)
    crowd(w)
    lights(w)
    core(w)
    land.first(w, "people", "football", "goal", "pie", "crowd", "light", "step", "core")
    beds(w, G0 - 4)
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




def among(i, row, side, up, j, row2, side2, up2, fov):
    a, u, _ = seat(math.tau * i / SEATS, row, side)
    b, v, _ = seat(math.tau * j / SEATS, row2, side2)
    return look(a + u * up, b + v * up2, fov, u)


SHOTS = {
    "whole": look(Y * 960 + X * 420 + Z * 200, Y * 100, 112, X),
    "wave": among(4, 2, 1, 210, 16, 3, 1, 50, 104),
    "hands": among(10, 4, 1, 105, 17, 4, 1, 60, 104),
    "across": among(56, 6, -1, 120, 14, 3, 1, 30, 108),
    "pie": among(36.5, 0, 1, 190, 34, 2, 1, 40, 92),
    "pitch": look(X * 200 + Y * 560, -X * 640 + Y * 260 + Z * 200, 108, Y),
}
PARTS = {"nucleus": "Flock", "membrane": "Lampions", "cytoplasm": ("Confetti", "layers"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.26},
    {"species": "Barley", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.26},
    {"species": "Lupin", "element": "Charge", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.26},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []
