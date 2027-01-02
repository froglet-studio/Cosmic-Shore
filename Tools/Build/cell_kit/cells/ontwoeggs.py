"""The great falls, and a man half way across them on a rope, cooking.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ontwoeggs"
SEED = 3163
NAME = "Two Eggs, and Try Not to Shout"
DESCRIPTION = "He has been across once already with a pole, and once in a sack, and once with his manager on his back, who has not spoken since. Today he has carried a stove out to the middle, and lit it, and sat down. He is making an omelette. Under him the whole river goes over the edge, all round in a horseshoe, and it makes such a noise that you can lean on it. Fly in behind the water, where there is room between it and the rock and the light comes through. Then up over the lip and along the rope. The boat down there is where he will be sending the omelette, on a string."
ORIGIN = {
    "maker": "a river that did not see the edge until it was too late",
    "today": "water in long sheets, and nothing holding any of it",
    "needs": "one very tight rope and a calm person",
}
G0 = 456.0
H = W.frame([0.24, 0.42, 0.88], [-0.20, 0.90, -0.39])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

ARC = 2.15                        # half the horseshoe
LIP = 330.0
BACK = -Z                         # the middle of the falls


def rim(q, r, y):
    """q round the horseshoe, 0 in the middle of it."""
    return (BACK * math.cos(q) + X * math.sin(q)) * r + Y * y


def edge(q):
    """The lip is eaten back in the middle and has two or three teeth."""
    return 830 + 34 * math.cos(q) + 13 * math.sin(7 * q)


def falls(w):
    n = 66
    for i in range(n):
        q = ARC * (2 * (i + 0.5) / n - 1)
        r = edge(q)
        o = rim(q, 1, 0)
        t = W.unit(rim(q + 0.01, edge(q + 0.01), 0) - rim(q, r, 0))
        n0 = np.cross(t, Y)
        n0 = n0 if n0 @ o > 0 else -n0
        wide = 2 * ARC * r / n * 0.90
        w.part = "river"                                          # up on top, coming
        for g in range(3):
            p = rim(q, r + 30 + 62 * g, LIP + 16 + 5 * math.sin(3 * i + g))
            if np.linalg.norm(p) < 1096:
                w.plate(p, Y + o * 0.1 * math.sin(i + g), o, (wide, 10, 56), A if (i + g) % 3 else W.BLUE)
        w.part = "fall"
        deep = 640 - 60 * math.cos(3 * q)
        y, x, v = LIP + 8, 0.0, 0.0
        strand = (i * 5) % 7
        while y > LIP - deep:
            h = 44 + 11 * v
            lean = max(0.05, 0.9 - 0.42 * v)
            c = rim(q, r - x - 22 * min(1, v), y - h / 2)
            hue = W.BLUE if strand in (1, 4) else A
            if not (strand == 3 and v > 1.5 and int(v * 2) % 2):
                w.plate(c, n0 + Y * lean, -Y + -n0 * -0.0 - o * lean * 0.55, (wide * (1 - 0.05 * v), 9, h * 0.97), hue)
            y -= h
            x += 13 * lean
            v += 0.55
    w.part = "rock"
    m = 30
    for i in range(m):                                            # the cliff, behind the water, with a way between
        q = ARC * 1.02 * (2 * (i + 0.5) / m - 1)
        for g in range(6):
            y = LIP - 60 - 98 * g
            r = min(edge(q) + 128 + 15 * math.sin(2.7 * i + 1.9 * g), math.sqrt(max(1, 1104 ** 2 - y * y)) - 12)
            o = rim(q, 1, 0)
            w.plate(rim(q, r, y), o + Y * 0.15 * math.sin(i + 2 * g), Y, (2 * ARC * r / m * 0.95, 20, 92), C if (i * 3 + g * 2) % 5 < 2 else B if g % 3 == 0 else W.BLUE)
    w.part = "spray"                                              # where it lands
    for i in range(46):
        q = ARC * (2 * (i + 0.5) / 46 - 1)
        for g in range(4):
            a = 0.35 + 0.38 * g
            r = edge(q) - 60 - (78 + 26 * math.sin(2.1 * i)) * math.cos(a) - 20
            y = LIP - 700 + (70 + 26 * math.sin(2.1 * i)) * math.sin(a) * 1.6
            w.plate(rim(q, r, y), rim(q, -1, 0) * math.cos(a) + Y * math.sin(a), rim(q + 1.57, 1, 0), (30, 9, 44), W.BLUE if (i + g) % 3 else A)


END = 905.0


def rope(x):
    return Y * (598 - 62 * (1 - (x / END) ** 2) + 22) + X * x + Z * 110


def wire(w):
    w.part = "wire"
    n = 58
    for i in range(n):
        a, b = rope(END * (2 * i / n - 1)), rope(END * (2 * (i + 1) / n - 1))
        for j in range(3):
            q = math.tau * j / 3 + 0.9 * i
            o = Y * math.cos(q) + Z * math.sin(q)
            w.plate((a + b) / 2 + o * 6, o, b - a + np.cross(X, o) * 11, (12, 8, np.linalg.norm(b - a)), C)
    for i in range(1, 9):                                         # guys, down to the rocks
        for z in (-1, 1):
            a = rope(z * END * i / 9.5)
            if i % 2:
                continue
            e = rim(z * (0.5 + 1.2 * i / 9), edge(0.5) + 20, LIP + 30)
            for g in range(9):
                p, p2 = a + (e - a) * g / 9, a + (e - a) * (g + 0.55) / 9
                w.plate((p + p2) / 2, np.cross(p2 - p, Z), p2 - p, (5, 5, np.linalg.norm(p2 - p)), W.BLUE)
    w.part = "post"
    for z in (-1, 1):
        c = rope(z * END)
        for g in range(5):
            w.plate(c - Y * (4 + 44 * g), Z, Y, (34, 34, 42), C if g % 2 == 0 else B)
        for k in range(3):
            w.plate(c - Y * (30 + 50 * k) - X * z * (24 + 30 * k), Z, X * z + Y, (12, 12, 78), C)


def cook(w):
    c = rope(0.0) + Y * 8
    u, f, s = Y, Z, X
    K = 1.9
    w.part = "cook"
    o = c - X * 62
    P = lambda x, y, h: o + (X * x + Z * y + Y * h) * K           # sitting, facing along the rope to the stove
    for y in (-1, 1):
        w.plate(P(20, 9 * y, 6), Y, X, (13 * K, 13 * K, 40 * K), B)
        w.plate(P(42, 11 * y, -11), X, Y, (12 * K, 12 * K, 36 * K), B)
        w.plate(P(47, 11 * y, -31), Y, X, (12 * K, 8 * K, 22 * K), C)
    w.plate(P(0, 0, 32), X, Y, (28 * K, 18 * K, 40 * K), W.BLUE)
    for g in range(3):
        w.plate(P(0, 0, 20 + 12 * g), X, Z, (5 * K, 20 * K, 30 * K), C)
    w.plate(P(0, 0, 64), X, Y, (20 * K, 20 * K, 22 * K), W.BLUE)
    w.plate(P(11, 0, 61), X, Z, (5 * K, 4 * K, 22 * K), C)
    for g in range(3):
        w.plate(P(0, 0, 80 + 11 * g), Y, X, ((24 + 5 * g) * K, 11 * K, (24 + 5 * g) * K), A if g == 2 else W.BLUE)
    w.plate(P(20, 15, 44), Z, X + Y * 0.1, (9 * K, 9 * K, 38 * K), W.BLUE)
    w.plate(P(14, -16, 50), Z, X + Y * 0.9, (9 * K, 9 * K, 34 * K), W.BLUE)
    w.plate(P(26, -18, 74), Y, X + Y * 0.5, (12 * K, 4 * K, 22 * K), C)                    # the fish slice
    w.plate(P(0, 0, -2), X, Z, (8 * K, 8 * K, 230 * K), C)          # his pole, across his knees
    o = c + X * 66
    for x in (-1, 1):
        for y in (-1, 1):
            w.plate(P(17 * x, 14 * y, 6), X, Y, (6 * K, 6 * K, 20 * K), C)
    for j in range(4):
        q = math.tau * j / 4
        e = X * math.cos(q) + Z * math.sin(q)
        w.plate(P(0, 0, 32) + e * 19 * K, e, Y, (38 * K, 6 * K, 32 * K), B if j else C)
    w.plate(P(0, 0, 50), Y, X, (46 * K, 5 * K, 44 * K), W.BLUE)
    for g in range(4):
        w.plate(P(17, 0, 62 + 17 * g), X, Y, (10 * K, 10 * K, 16 * K), C)
    for g in range(6):
        w.plate(P(18 + 5 * g, 5 * math.sin(g), 136 + 13 * g), Y, X + Z * math.cos(g), ((13 + 4 * g) * K, 8 * K, 15 * K), W.BLUE)
    for j in range(8):                                            # the pan
        q = math.tau * j / 8
        e = X * math.cos(q) + Z * math.sin(q)
        w.plate(P(-6, 0, 57) + e * 14 * K, e, Y - e * 0.0, (11 * K, 3 * K, 8 * K), A)
    w.plate(P(-6, 0, 57), Y, X, (22 * K, 5 * K, 22 * K), C)
    w.plate(P(-31, 6, 60), Y, X, (6 * K, 4 * K, 26 * K), A)
    w.part = "tray"                                               # the string, and what is on the end of it
    c = rope(0) + X * 8 + Z * 24
    boat_top = 0
    for g in range(3):
        w.plate(c - Y * (14 + 24 * g), Z, Y, (5, 5, 20), C)


def boat(w):
    """The pleasure steamer, on the core, with everybody looking up."""
    d = W.unit(Y * 0.62 + Z * 0.78)
    f = X
    s = np.cross(d, f)
    K = 1.5
    P = lambda x, y, h: d * (G0 + 6) + (s * x + f * y + d * h) * K
    w.part = "boat"
    for y in range(9):
        r = 34 * math.sin(math.pi * (y + 1.3) / 11) ** 0.55
        for x in (-1, 1):
            w.plate(P(x * r, (y - 4) * 24, 17), s * x - d * 0.25, f, (30 * K, 9, 24 * K), B if y % 2 else C)
        w.plate(P(0, (y - 4) * 24, 26), d, f, (1.8 * r * K, 8, 23 * K), W.BLUE)
    for y in range(5):
        for x in (-1, 1):
            w.plate(P(17 * x, (y - 2) * 26, 44), s, d, (24 * K, 7, 32 * K), W.BLUE if y % 2 else C)
        w.plate(P(0, (y - 2) * 26, 62), d, f, (44 * K, 7, 25 * K), B)
    for g in range(3):
        for j in range(6):
            q = math.tau * j / 6
            o = s * math.cos(q) + f * math.sin(q)
            w.plate(P(0, 14, 78 + 21 * g) + o * 9 * K, o, d, (10 * K, 6, 20 * K), C if g != 1 else A)
    w.part = "people"
    for k in range(6):
        person(w, P((-20, 18, -18, 20, 0, 0)[k], (-86, -74, 84, 72, -52, 50)[k], (28, 28, 28, 28, 65, 65)[k]), d, (f, -f)[k % 2], (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.8, 2.8), (0.4, 2.8))[k % 2], 0.85)


def crowd(w):
    w.part = "people"
    for k in range(18):
        z = 1 if k % 2 else -1
        q = z * (ARC + 0.10 + 0.085 * (k // 2 % 5))
        r = 846 + 74 * (k // 10)
        w.part = "bank"
        o = rim(q, 1, 0)
        w.plate(rim(q, r, LIP + 24), Y, o, (82, 24, 72), C if k % 4 < 2 else B)
        w.part = "people"
        person(w, rim(q, r, LIP + 37), Y, -o, (A, B, C)[k % 3], (C, A, B)[k % 3], ((2.8, 2.8), (2.2, 0.3), (0.3, 0.3))[k % 3], 1.05)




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
    """The pool, in rings going out from where the water lands."""
    ball(w, 36, 12, lambda lat, q: ((A, 5) if int((lat + 2) / 0.22) % 3 == 0 and int(q / (math.tau / 30)) % 3 else (W.BLUE, 0)))


def build(w):
    cook(w)
    boat(w)
    crowd(w)
    wire(w)
    falls(w)
    core(w)
    land.first(w, "cook", "tray", "people", "boat", "wire", "post", "bank", "fall", "spray", "river", "rock", "core")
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
    "whole": look(Z * 1090 + Y * 230, Y * 90 - Z * 200, 112, Y),
    "cook": look(rope(0) + Z * 330 + X * 90 + Y * 90, rope(0) + Y * 50, 78, Y),
    "behind": look(rim(-0.9, edge(-0.9) + 62, 60), rim(0.1, edge(0.1) + 40, -60), 106, Y),
    "along": look(rope(-600) + Y * 95 + Z * 50, rope(0) + Y * 20, 96, Y),
    "up": look(Z * 640 + Y * 130 - X * 190, rope(0) - Z * 260, 106, Y),
    "lip": look(rim(1.2, 960, LIP + 170), rim(0.1, 700, LIP - 200), 104, Y),
}
PARTS = {"nucleus": "Splash", "membrane": "Potholers", "cytoplasm": ("Boat", "clumps"), "sky": "Dawn"}
FLORA = [
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lemon", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Pineapple", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Mass", 4), ("Gerris", "Time", 4), ("Sturgeon", "Space", 4), ("Tiger", "Charge", 2), ("Polliwog", "Charge", 4))]
HIVES = []
