"""It was going very well.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "goingtosneeze"
SEED = 3019
NAME = "Somebody Is Going to Sneeze"
DESCRIPTION = "They have been practising in a hall since September. Five go along the bottom, and four stand on them, and three stand on those, and then two, and then the small one, who is not afraid of anything. There are six of these round the core, and every one is wobbling a bit in a different direction. The one at the back is not a pyramid any more. It was one just now. In the third one along, in the second row, somebody has their head back and their eyes shut, and everybody above has started to look down. Fly in between the arms and legs, and go round the top of each one, where the small one is waving."
ORIGIN = {
    "maker": "ninety people who were asked if they had ever thought about it",
    "today": "what stands on top of a thing here has grown there, and is not holding on",
    "needs": "strong people, light people, and nobody with a cold",
}
G0 = 456.0
H = W.frame([0.40, 0.30, 0.87], [-0.14, 0.94, -0.31])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS

K = 1.24
STEP = 126.0


def yard(k):
    a = math.tau * k / 6 + 0.2
    d = W.unit(X * math.cos(a) + Z * math.sin(a) + Y * (0.16 if k % 2 else -0.16))
    s = W.unit(np.cross(Y, d))
    return d, s, np.cross(d, s)


def pyramid(w, k):
    d, s, f = yard(k)
    lean = 0.10 * math.sin(2.1 * k + 0.4)
    hue = (A, B, C)[k % 3]
    other = (C, A, B)[k % 3]
    w.part = "people"
    for row in range(5):
        n = 5 - row
        up = W.unit(d + s * lean * row * 0.55 + f * 0.05 * math.cos(3 * k) * row)
        for j in range(n):
            x = (j - (n - 1) / 2) * 96
            c = d * (G0 + 6 + STEP * row) + s * (x + lean * 34 * row * row * 0.8) + f * (4 * row * math.cos(3 * k))
            face = W.unit(f - up * (f @ up)) * (1 if k % 2 else -1)
            if row == 0:
                p = W.unit(d * G0 + s * x)
                c = d * (G0 + 6) + s * x
                arms = (2.6, 2.6)
            elif row == 4:
                arms = (2.9, 1.7)
            else:
                arms = (1.75, 1.75) if n > 1 else (2.6, 2.6)
            sneeze = k == 2 and row == 1 and j == 1
            person(w, c, W.unit(up - face * 0.30) if sneeze else up, face, other if sneeze else hue if (row + j) % 2 == 0 else W.BLUE, other if row < 4 else (B, C, A)[k % 3], arms, K if row < 4 else 0.92)
            if sneeze:
                w.part = "sneeze"
                for i in range(12):
                    b = 2.4 * i
                    o = W.unit(face + (s * math.cos(b) + up * math.sin(b)) * 0.10 * math.sqrt(i))
                    w.plate(c + up * 112 + o * (52 + 13 * i), W.tangent_pair(o)[0], o, (9, 7, 24), C if i % 2 else W.BLUE)
                w.part = "people"
    w.part = "mat"
    for i in range(4):
        for j in range(7):
            w.plate(d * (G0 - 2) + s * (j - 3) * 80 + f * (i - 1.5) * 58, d, s, (54, 11, 76), other if (i + j) % 2 else W.BLUE)


def heap(w):
    """It was one just now."""
    d, s, f = yard(5)
    hues = (C, A, W.BLUE, B)
    w.part = "people"
    for i in range(15):
        b = 2.39996 * i
        r = 58 * math.sqrt(i + 0.5)
        h = 210 * max(0.0, 1 - (r / 235) ** 2) + 26
        o = s * math.cos(b) + f * math.sin(b)
        lie = W.unit(o * math.cos(1.3 * i) + np.cross(d, o) * math.sin(1.3 * i) + d * (0.25 * math.sin(2 * i) - (0.95 if i % 5 == 3 else 0.0)))
        look_at = W.unit(d - lie * (d @ lie))
        c = d * (G0 + h + (70 if i % 5 == 3 else 0)) + o * r - lie * 45
        person(w, c, lie, look_at, hues[i % 4], hues[(i + 1) % 4], ((2.7, 1.2), (0.4, 2.2), (1.6, 1.6))[i % 3], K)
    for i in range(9):
        b = math.tau * i / 9
        o = s * math.cos(b) + f * math.sin(b)
        w.part = "stars"
        for z in (-1, 1):
            w.plate(d * (G0 + 370) + o * 118, d, W.unit(o + np.cross(d, o) * z * 0.6), (7, 7, 30), C)


def band(w):
    """A brass band, at the top, which has stopped."""
    w.part = "people"
    for z in (-1, 1):
        for j in range(5):
            a = math.tau * j / 5 + 0.4
            o = X * math.cos(a) + Z * math.sin(a)
            u = W.unit(Y * z + o * 0.30)
            f = W.unit(o - u * (o @ u))
            person(w, u * (G0 - 2), u, f, (B, C, A)[j % 3], (A, B, C)[j % 3], (1.4, 1.4), 1.1)
            w.part = "horn"
            for i in range(4):
                w.plate(u * (G0 + 84 + 7 * i) + f * (36 + 22 * i), u, f, (11 + 9 * i, 11 + 7 * i, 21), C if j % 3 != 1 else A)
            w.part = "people"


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
    for k in range(5):
        pyramid(w, k)
    heap(w)
    band(w)
    core(w)
    land.first(w, "people", "horn", "sneeze", "stars", "mat", "core")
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


def by(k, out, back, side, to=250, fov=94):
    d, s, f = yard(k)
    g = f * (1 if k % 2 else -1)
    return look(d * (G0 + out) + g * back + s * side, d * (G0 + to), fov, d)


SHOTS = {
    "whole": look(Y * 520 + X * 950, X * 0, 98, Y),
    "one": by(0, 330, 480, 90, 280),
    "sneeze": by(2, 270, 300, -160, 190),
    "top": by(1, 590, 260, 130, 480),
    "heap": by(5, 370, 330, 120, 100),
    "under": by(3, 60, 300, -40, 330, 100),
}
PARTS = {"nucleus": "Peel", "membrane": "Roots", "cytoplasm": ("Petal", "streams"), "sky": "Abyss"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.35},
    {"species": "Foxglove", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Lupin", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Time", 4), ("Swallow", "Space", 4), ("Firefly", "Charge", 3), ("Beetle", "Mass", 3))]
HIVES = []
