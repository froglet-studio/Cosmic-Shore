"""Some of the layers are only newspaper.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "musicstops"
SEED = 2633
NAME = "The Music Always Stops at the Same Person"
DESCRIPTION = "The core is a present, and it has been wrapped four times over so that everybody gets a go. The party has been tearing at it from one side, so you can see down through all the paper at once, stripes inside spots inside squares inside zigzags, with every torn edge curling back. The ribbon is still on round the other side. The people are sitting in a ring around it waiting for the music. Sixteen of them have nothing, and one has a very big pile of sweets and is looking at the ceiling. Fly in through the tear, between two layers of paper, and round to the back."
ORIGIN = {
    "maker": "somebody's aunt, with one roll of paper too many",
    "today": "things here have a skin and a heart, and nothing in between",
    "needs": "paper, ribbon, and a grown-up who can see who is next",
}
G0 = 456.0
H = W.frame([0.56, -0.30, 0.77], [0.20, 0.95, 0.22])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS
N = 17
# how far out, how far back it has been torn, and the paper
COATS = ((525, 0.60, A, "stripe"), (612, 0.84, C, "spot"), (706, 1.08, B, "square"), (806, 1.32, A, "zigzag"))


def edge(k, a):
    """The torn edge of coat k: how far from the middle of the tear, all the way round."""
    return COATS[k][1] + 0.075 * math.sin(3 * a + 2 * k) + 0.05 * math.sin(7 * a + k) + 0.035 * math.sin(16 * a + 3 * k)


def paper(w):
    for k, (r, _, hue, kind) in enumerate(COATS):
        w.part = "paper"
        rows = int(math.pi * r / 62)
        for i in range(rows):
            q = math.pi * (i + 0.5) / rows
            m = max(5, round(math.tau * r * math.sin(q) / 64 / 2) * 2)
            for j in range(m):
                a = math.tau * (j + 0.5) / m
                if q < edge(k, a) + 0.03:
                    continue
                d = Y * math.cos(q) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(q)
                t = Z * math.cos(a) - X * math.sin(a)
                if kind == "stripe":
                    tint = hue if i % 4 < 2 else W.BLUE
                elif kind == "spot":
                    tint = hue if i % 3 == 1 and j % 3 == (i // 3) % 3 or i % 3 != 1 and False else hue if (i + j) % 4 == 0 else W.BLUE
                elif kind == "square":
                    tint = hue if (i // 2 + j // 2) % 2 else W.BLUE
                else:
                    tint = hue if (i + abs(j % 8 - 4)) % 4 < 2 else W.BLUE
                w.plate(d * r, d, t, (math.pi * r / rows * 0.95, 7, math.tau * r * math.sin(q) / m * 0.95), tint)
        w.part = "curl"                                          # the torn edge, coming back on itself
        m = round(math.tau * r * math.sin(COATS[k][1]) / 44)
        for j in range(m):
            a = math.tau * (j + 0.5) / m
            q = edge(k, a)
            for i in range(3):
                b = 0.5 + 0.75 * i
                e = q + (0.0, -0.004, 0.012)[i]
                d = Y * math.cos(e) + (X * math.cos(a) + Z * math.sin(a)) * math.sin(e)
                o = W.unit(-Y * math.sin(e) + (X * math.cos(a) + Z * math.sin(a)) * math.cos(e))
                t = Z * math.cos(a) - X * math.sin(a)
                n = d * math.cos(b) + o * math.sin(b)
                w.plate(d * (r + (6, 27, 46)[i]) - o * (4, 2, -14)[i], n, t, (27, 6, 40), hue)


def ribbon(w):
    """Round the back, both ways, with the bow."""
    w.part = "ribbon"
    r = COATS[-1][0] + 17
    for v in (X, Z):
        for z in (-1, 1):
            n = 22
            for i in range(n):
                q = 1.62 + (math.pi - 1.62 - 0.08) * (i + 0.5) / n
                d = Y * math.cos(q) + v * z * math.sin(q)
                w.plate(d * r, d, -Y * math.sin(q) + v * z * math.cos(q), (74, 8, (math.pi - 1.7) / n * r * 0.95), C)
    w.part = "bow"
    for k in range(6):
        a = math.tau * k / 6 + 0.26
        v = X * math.cos(a) + Z * math.sin(a)
        s = np.cross(Y, v)
        for i in range(11):
            b = math.tau * (i + 0.5) / 11
            p = -Y * (r + 60 + 52 * math.sin(b)) + v * (112 - 96 * math.cos(b))
            t = W.unit(-Y * 52 * math.cos(b) + v * 96 * math.sin(b))
            w.plate(p, np.cross(s, t), t, (66, 8, 41), C if k % 2 else B)


def party(w):
    w.part = "people"
    K = 1.9
    for k in range(N):
        a = math.tau * (k + 0.5) / N
        o = X * math.cos(a) + Z * math.sin(a)
        c = o * 985 + Y * (250 + 26 * math.sin(3 * a))          # sitting round the tear, on cushions
        lucky = k == 5
        u, f = Y, -o
        s = np.cross(u, f)
        hue, two = (A, B, C)[k % 3], (B, C, A)[k % 3]
        P = lambda x, y, h: c + (s * x + f * y + u * h) * K
        w.plate(P(0, 4, -12), u, f, (70 * K, 16 * K, 66 * K), two)
        w.plate(P(0, 0, 18), f, u, (30 * K, 17 * K, 36 * K), hue)
        w.plate(P(0, 0, 48), f, u, (19 * K, 19 * K, 19 * K), W.BLUE)
        w.plate(P(0, 0, 62 + 6), f, W.unit(u + s * 0.15), (15 * K, 15 * K, 24 * K), two)   # a paper hat
        for z in (-1, 1):
            w.plate(P(z * 13, 26, 4), u, W.unit(f - s * z * 0.5), (12 * K, 12 * K, 38 * K), W.BLUE)
            up = 0.2 if lucky else (0.9, -0.4, 0.2)[(k + z) % 3]
            w.plate(P(z * 23, 14, 26 + 8 * up), s, W.unit(f + u * up), (9 * K, 9 * K, 36 * K), hue)
        if lucky:                                                # sweets
            for i in range(46):
                b, q = 2.39996 * i, 15 * math.sqrt(i + 0.5)
                h = 78 * (1 - q / 108) + 6
                w.plate(P(0, 0, -8) + f * 120 * K * 0.8 + (s * math.cos(b) + f * math.sin(b)) * q + u * h, W.unit(u + s * math.sin(5 * i)), W.unit(f + s * math.cos(3 * i)), (15, 13, 22), (A, B, C)[i % 3])


def scraps(w):
    """What has come off so far."""
    w.part = "scrap"
    for i in range(24):
        a = 2.39996 * i
        q = 330 + 420 * ((i + 0.5) / 24) ** 0.6
        d = X * math.cos(a) + Z * math.sin(a)
        p = d * q * 0.88 + Y * (690 + 110 * math.sin(1.7 * i))
        if np.linalg.norm(p) > 1060:
            p *= 1060 / np.linalg.norm(p)
        n = W.unit(Y + d * math.sin(2.3 * i) + X * 0.5 * math.cos(i))
        t = W.unit(np.cross(n, d + X * 0.3))
        for z in (-1, 1):
            w.plate(p + t * z * 21, W.unit(n + t * z * 0.35), t, (50 + 10 * (i % 3), 6, 40), (A, C, B, A)[i % 4])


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
    """What it is, under all that: nobody can tell yet."""
    ball(w, 32, 12, lambda lat, q: ((A, B, C)[int(q / math.tau * 6 + (lat + 2) * 3) % 3], 0) if int((lat + math.pi / 2) / math.pi * 32) % 4 == 1 else (W.BLUE, 0))


def build(w):
    party(w)
    ribbon(w)
    scraps(w)
    paper(w)
    core(w)
    land.first(w, "people", "bow", "ribbon", "curl", "paper", "scrap", "core")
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
    "whole": look(Y * 1040 + X * 260, Y * 200, 96, X),
    "tear": look(Y * 860 + Z * 420, -Z * 300 + Y * 330, 98, Y),
    "between": look((Y * math.cos(1.75) + X * math.sin(1.75)) * 657, (Y * math.cos(1.2) + X * math.sin(1.2) + Z * 0.45) * 657, 98, X),
    "bow": look(-Y * 1080 + X * 380 + Z * 120, -Y * 800, 92, Z),
    "lucky": look((X * math.cos(2.03) + Z * math.sin(2.03)) * 600 + Y * 640, (X * math.cos(2.03) + Z * math.sin(2.03)) * 1010 + Y * 230, 84, Y),
    "ring": look(X * 960 + Y * 520, -X * 300 + Y * 330, 98, Y),
}
PARTS = {"nucleus": "Kusudama", "membrane": "PaperChains", "cytoplasm": ("Confetti", "streams"), "sky": "Grooves"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.35},
    {"species": "Trumpet", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Rose", "element": "Time", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 5), ("Silkmoth", "Space", 4), ("Hare", "Time", 4), ("Beetle", "Mass", 3))]
HIVES = []
