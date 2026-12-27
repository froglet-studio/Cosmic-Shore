"""Two halves of a ball with nothing in it, and the horses who cannot get them apart.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "notstuck"
SEED = 3125
NAME = "It Is Not Even Stuck On"
DESCRIPTION = "In 1654 a man took two big copper bowls, put them together to make a ball, and pumped out all the air. There was no glue. Then he hitched eight horses to each side, though there is only room here for six, and they pulled as hard as they could, and it did not come open, because the whole sky was leaning on it from outside. This is that ball, with the core shut in it. The teams stand out on either side with their ropes tight. Everybody of any importance has come to watch. The man has his hand on a little tap. If he turns it there will be a noise like a kiss, and it will fall apart by itself."
ORIGIN = {
    "maker": "a mayor with a pump and a point to make",
    "today": "nothing here weighs on anything from outside",
    "needs": "an emptiness, and everything else pushing to get in",
}
G0 = 456.0
H = W.frame([0.16, 0.34, 0.93], [0.04, 0.94, -0.34])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

R = 560.0


def bowl(w, s):
    """Half a ball in courses round the pull, with a flange, big rivets and a ring to pull on."""
    hue = (C, A)[s > 0]
    w.part = "bowl"
    rows = 11
    for j in range(rows):
        lat = math.pi / 2 * (j + 0.5) / rows
        r, x = R * math.cos(lat), R * math.sin(lat)
        m = 8 * max(1, round(math.tau * r / 66 / 8))
        for i in range(m):
            q = math.tau * (i + 0.5 * (j % 2)) / m
            if j in (3, 4, 6, 7) and (i * 8 // m) % 2 == (0 if j < 5 else 1) and (i * 8 / m) % 1 > 0.12:
                continue                                          # cut away, so that you can fly in and see how much is in it
            o = Y * math.cos(q) + Z * math.sin(q)
            d = o * math.cos(lat) + X * s * math.sin(lat)
            w.plate(d * R + X * s * 16, d, np.cross(X, o), (math.pi / 2 * R / rows * 0.94, 11, math.tau * r / m * 0.94), hue if (j + 1) % 4 else W.BLUE)
    w.part = "flange"
    m = 56
    for i in range(m):
        q = math.tau * i / m
        o = Y * math.cos(q) + Z * math.sin(q)
        w.plate(X * s * 13 + o * (R + 26), X, np.cross(X, o), (66, 19, math.tau * (R + 26) / m * 0.95), B)
        if i % 4 == 0:
            w.plate(X * s * 30 + o * (R + 30), X, o, (24, 16, 24), hue)
    w.part = "ring"
    for i in range(14):
        q = math.tau * i / 14
        o = Y * math.cos(q) + X * math.sin(q)
        w.plate(X * s * (R + 60) + o * 40, o, np.cross(o, Z), (15, 15, 19), B)


def limb(w, a, b, t, hue, side):
    v = b - a
    n = W.unit(side - v * (side @ v) / (v @ v))
    w.plate((a + b) / 2, n, v, (t, t, np.linalg.norm(v) * 0.96), hue)


def horse(w, c, u, f, hue, trim, k, K=1.25):
    """Leaning into it with the back legs dug in."""
    s = np.cross(u, f)
    lean = W.unit(f + u * -0.10)
    P = lambda x, y, z: c + (s * x + f * y + u * z) * K
    w.part = "horse"
    for i in range(5):                                            # barrel
        r = (22, 21, 20, 22, 21)[i]
        for j in range(6):
            q = math.tau * (j + 0.5) / 6
            o = s * math.cos(q) + u * math.sin(q)
            w.plate(P(0, 0, 74 - 1.2 * (i - 2)) + (lean * (i - 2) * 21 + o * r) * K, o, lean, (r * 1.03 * K, 8 * K, 20 * K), hue if i != 3 else trim)
    for g in range(4):                                            # neck, down and forward
        w.plate(P(0, 48 + 13 * g, 84 + 7 * g), s, f + u * 0.55, (27 - 4 * g, (17 - 2 * g) * K, 17 * K), hue)
        w.plate(P(0, 40 + 13 * g, 97 + 9 * g), s, f + u * 0.55, (10 * K, 6 * K, 17 * K), trim)
    w.plate(P(0, 101, 102), s, f - u * 0.7, (17 * K, 15 * K, 30 * K), hue)
    w.plate(P(0, 115, 88), s, f - u * 0.7, (13 * K, 12 * K, 14 * K), W.BLUE)
    for z in (-1, 1):
        w.plate(P(5 * z, 90, 119), f, u, (5 * K, 5 * K, 12 * K), hue)
        w.plate(P(9 * z, 101, 105), s, f, (6 * K, 4 * K, 6 * K), trim)
        limb(w, P(12 * z, -40, 66), P(12 * z, -52 - 8 * ((k + z) % 2), 38), 13 * K, hue, s)      # back legs braced
        limb(w, P(12 * z, -52 - 8 * ((k + z) % 2), 38), P(12 * z, -80 - 8 * ((k + z) % 2), 3), 9 * K, W.BLUE, s)
        fold = (k + z) % 4 == 0
        limb(w, P(12 * z, 40, 62), P(12 * z, 46 if not fold else 64, 34 if not fold else 46), 12 * K, hue, s)
        limb(w, P(12 * z, 46 if not fold else 64, 34 if not fold else 46), P(12 * z, 28 if not fold else 56, 3 if not fold else 17), 8 * K, W.BLUE, s)
    for g in range(3):
        w.plate(P(0, -56 - 7 * g, 78 - 17 * g), f, u - f * 0.3, ((9, 12, 8)[g] * K, 7 * K, 19 * K), trim)


def team(w, s):
    """Three pairs one behind another on a causeway, with the ropes tight."""
    hue, trim = ((B, C), (B, A))[s > 0]
    u, f = Y, X * s
    side = np.cross(u, f)
    y0 = -96
    for k in range(3):
        for z in (-1, 1):
            horse(w, f * (R + 160 + 160 * k) + side * z * 62 + u * y0, u, f, trim, B, 2 * k + (z > 0) + (s > 0))
            w.part = "rope"
            a, b = f * (R + 94 + 160 * k) + side * z * (14 if k == 0 else 36), f * (R + 94 + 160 * (k + 1)) + side * z * 36
            for g in range(4):
                t = (g + 0.5) / 4
                w.plate(a + (b - a) * t + u * (4 - 6 * k), u, b - a, (9, 9, np.linalg.norm(b - a) / 4 * 0.9), trim)
        w.part = "people"
        person(w, f * (R + 210 + 160 * k) + side * 132 + u * y0, u, f, (A, C, B)[k], (C, B, A)[k], ((2.6, 1.2), (1.5, 2.8), (0.5, 2.4))[k], 1.15)
    w.part = "road"
    for i in range(9):
        for j in range(5):
            p = f * (R + 88 + 56 * i) + side * (j - 2) * 66 + u * (y0 - 7)
            if np.linalg.norm(p) < 1112 and np.linalg.norm(p) > R + 30:
                w.plate(p, u, f, (60, 11, 52), W.BLUE if 0 < j < 4 else B)
        if i % 3 == 1:
            for j in (-1, 1):
                for g in range(3):
                    p = f * (R + 88 + 56 * i) + side * j * 120 + u * (y0 - 45 - 58 * g)
                    if np.linalg.norm(p) < 1110:
                        w.plate(p, f, u, (30, 30, 54), W.BLUE if g % 2 else hue)


def cast(w):
    """The best seats are on the flange."""
    for i in range(26):
        q = math.tau * (i + 0.5) / 26
        o = Y * math.cos(q) + Z * math.sin(q)
        f = X * (1 if i % 2 else -1)
        w.part = "people"
        person(w, o * (R + 62), o, f, (A, C, W.BLUE)[i % 3], (C, B, A)[i % 3], ((0.3, 0.3), (2.7, 0.4), (1.4, 1.4))[i % 3], 1.15)
        if i % 5 == 0:                                            # people of importance get a hat for it
            for g in range(2):
                w.plate(o * (R + 62 + 119 + 15 * g), o, f, (20, 13, 20), (C, B, A)[i % 3])
    o = W.unit(Z + Y * 0.12)                                      # the man, the tap
    t = np.cross(X, o)
    w.part = "tap"
    c = o * (R + 60) + t * 0
    for g in range(4):
        w.plate(c + o * (10 + 22 * g), X, o, (22 - 3 * g, 22 - 3 * g, 21), C)
    w.plate(c + o * 98, o, t, (15, 13, 92), C)
    for z in (-1, 1):
        w.plate(c + o * 98 + t * z * 48, t, o, (21, 11, 21), B)
    w.part = "people"
    person(w, c + t * 84, o, -t, C, A, (1.7, 0.4), 1.6)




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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0))


def build(w):
    cast(w)
    for s in (-1, 1):
        team(w, s)
        bowl(w, s)
    core(w)
    land.first(w, "tap", "people", "horse", "rope", "ring", "flange", "bowl", "road", "core")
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




SHOTS = {
    "whole": look(Z * 1120 + Y * 260, Y * -20, 112, Y),
    "team": look(X * 760 + Z * 420 + Y * 90, X * 860 - Y * 40, 98, Y),
    "tap": look(Z * 900 + X * 210 + Y * 60, Z * 680 + Y * 60, 92, Z),
    "inside": look(X * 330 + Z * 390 + Y * 60, X * 420 - Z * 300 + Y * 120, 112, Y),
    "ahead": look(-X * 1105 + Y * 130, -X * 700 - Y * 20, 104, Y),
    "seam": look(Y * 830 + Z * 240 + X * 120, Y * 560 - Z * 280, 104, Y),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Horseshoes", "cytoplasm": ("Confetti", "streams"), "sky": "Neighbour"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.24},
    {"species": "Tendril", "element": "Time", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.24},
    {"species": "AirPlant", "element": "Space", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.24},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 4), ("Hare", "Time", 3), ("Beetle", "Mass", 3), ("Firefly", "Charge", 4))]
HIVES = []
