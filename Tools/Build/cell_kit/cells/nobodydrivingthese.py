"""One railway line going over a little hill and coming down as sixteen, with wagons rolling into the right one by themselves.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodydrivingthese"
SEED = 3840
NAME = "Nobody Is Driving Any of These"
DESCRIPTION = "There is an engine, but it is at the back, and it only pushes. It pushes them up a little hill, one behind another, and when a wagon gets to the top somebody pulls out the pin, and after that it is on its own. It rolls. There is one line at the top of the hill and there are sixteen at the bottom, and all the way down there are points going clack, clack, clack in front of it. This one is full of oranges and it is going to the seaside. That one is full of gravel. Nobody is driving. Each of them trundles away in the dark and finds the others that are going to the same place, and bumps into them, quite gently, and stops. In the morning there are sixteen trains. There were none last night."
ORIGIN = {
    "maker": "four hundred wagons, in the wrong order",
    "today": "one hill, and gravity, and points",
    "needs": "a pin, and somebody to pull it out",
}
G0 = 456.0
H = W.frame([0.10, 0.96, 0.26], [0.98, -0.05, -0.19])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


DRUM, LINES, SPACE = 965.0, 16, 57.0
TOPQ = 0.42                                                       # where the hill is


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def across(q, k):
    """Where line k is. They split in two, and in two again, and again, and at the far end they all come back."""
    x = 0.0
    for b in range(4):                                            # four sets of points, for sixteen lines
        bit = 1 if (k >> (3 - b)) & 1 else -1
        x += bit * SPACE * 2 ** (2 - b) * 1.0 * (smooth((q - 0.62 - 0.24 * b) / 0.42) - smooth((q - 4.55 - 0.24 * (3 - b)) / 0.42))
    return x


def lift(q):
    """The hill."""
    return 118 * math.exp(-((q - TOPQ) / (0.24 if q > TOPQ else 0.42)) ** 2)


def on(q, x, up=0.0):
    hill = lift(q) * math.exp(-(x / 150) ** 2)
    r = DRUM - 0.00012 * x * x - hill
    return frame(q)[0] * (r - up) + Y * x


def ways(q, k):
    x = across(q, k)
    p = on(q, x, 9)
    f = W.unit(on(q + 0.004, across(q + 0.004, k), 9) - on(q - 0.004, across(q - 0.004, k), 9))
    u = -frame(q)[0]
    u = W.unit(u - f * (u @ f))
    return p, f, u, np.cross(u, f)


def tracks(w):
    n = 118
    done = []
    for k in range(LINES):
        for i in range(n):
            q = 0.02 + (math.tau - 0.04) * (i + 0.5) / n
            p, f, u, s = ways(q, k)
            if any(np.linalg.norm(p - o) < 27 for o in done[-(LINES * n):] if abs(o @ p - p @ p) < 9e4):
                continue
            done.append(p)
            L = math.tau * DRUM / n
            w.part = "rail"
            for z in (-1, 1):
                w.plate(p + s * z * 11, u, f, (6, 8, L * 0.97), (C, W.BLUE, B, W.BLUE)[k % 4])


def ground(w):
    half = 520
    m = 14
    for h in range(m):
        x = -half + 2 * half * (h + 0.5) / m
        n = 82
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            p = on(q, x, -9)
            a = on(q + 0.01, x, -9) - on(q - 0.01, x, -9)
            b = on(q, x + 4, -9) - on(q, x - 4, -9)
            u = W.unit(np.cross(a, b))
            u = u if u @ -frame(q)[0] > 0 else -u
            hill = lift(q) * math.exp(-(x / 150) ** 2) > 22
            w.part = "ground"
            w.plate(p, u, W.unit(a), (2 * half / m * 0.95, 9, np.linalg.norm(on(q + math.pi / n, x) - on(q - math.pi / n, x)) * 0.95), A if hill else W.BLUE)
            if h in (0, m - 1) and i % 5 == 2:
                w.sow(p + u * 7, u, (W.BED, W.CLIMB, W.LEDGE)[i // 5 % 3])


def wagon(w, q, k, kind, hue, loose=False):
    p, f, u, s = ways(q, k)
    w.part = "loose" if loose else "wagon"
    c = p + u * 6
    for z in (-1, 1):
        for j in (-1, 1):
            w.plate(c + f * j * 24 + s * z * 13 + u * 5, s, f, (12, 5, 13), W.BLUE)
    w.plate(c + u * 15, u, f, (34, 7, 74), W.BLUE)
    if kind == 0:                                                 # a van
        for z in (-1, 1):
            w.plate(c + s * z * 17 + u * 37, s, f, (36, 6, 72), hue)
            w.plate(c + f * z * 34 + u * 37, f, s, (36, 6, 28), hue)
        w.plate(c + u * 58, u, f, (40, 7, 76), W.BLUE)
    elif kind == 1:                                               # an open one, with something in it
        for z in (-1, 1):
            w.plate(c + s * z * 17 + u * 29, s, f, (21, 6, 72), hue)
            w.plate(c + f * z * 34 + u * 29, f, s, (21, 6, 28), hue)
        for j in range(3):
            w.plate(c + f * (22 * j - 22) + u * (40 + 4 * (j % 2)), W.unit(u + f * 0.4 * (j - 1)), s, (22, 10, 24), C if hue != C else A)
    else:                                                         # a tank
        for j in range(6):
            a = math.tau * j / 6
            e = s * math.cos(a) + u * math.sin(a)
            w.plate(c + u * 38 + e * 14, e, f, (15, 6, 68), hue)
        w.plate(c + u * 56, u, f, (14, 9, 14), W.BLUE)


def trains(w):
    for k in range(LINES):
        hue = (A, C, B)[k % 3]
        lo = 2.15 + 0.10 * math.sin(2.1 * k)
        n = 5 + (5 * k + 3) % 9
        for i in range(n):
            wagon(w, lo + 0.092 * i + (0.05 if i == 0 and k % 3 == 1 else 0) * -1, k, (k + (1 if i % 5 == 3 else 0)) % 3, hue)
    for q, k, kind, hue in ((0.66, 5, 1, C), (0.93, 12, 0, A), (1.22, 2, 2, B), (1.52, 9, 1, A), (1.76, 14, 0, C)):
        wagon(w, q, k, kind, hue, True)                           # and these are on their way, by themselves
    for i in range(6):                                            # the ones that have still to go up
        wagon(w, 0.335 - 0.088 * i, 0, (i * 2) % 3, (C, A, B)[(i * 2) % 3])
    p, f, u, s = ways(-0.245, 0)                                   # the engine, at the back, pushing
    w.part = "engine"
    c = p + u * 6
    for z in (-1, 1):
        w.plate(c + s * z * 19 + u * 33, s, f, (42, 7, 96), C)
        w.plate(c + f * z * 47 + u * 33, f, s, (42, 7, 34), C)
        for j in (-1, 0, 1):
            w.plate(c + s * z * 17 + f * j * 28 + u * 7, s, f, (18, 6, 18), W.BLUE)
    w.plate(c + u * 57, u, f, (44, 8, 98), B)
    w.plate(c + u * 77 - f * 14, u, f, (38, 32, 34), W.BLUE)
    w.plate(c + u * 97 - f * 14, u, f, (46, 7, 42), C)


def box(w):
    """Where they watch it from, and pull all the levers."""
    q, x = 0.80, 330.0
    c = on(q, x)
    u, f = -frame(q)[0], frame(q)[1]
    s = np.cross(u, f)
    w.part = "tower"
    for h in range(4):
        for e, g in ((f, s), (-f, s), (s, f), (-s, f)):
            w.plate(c + e * 25 + u * (22 + 44 * h), e, g, (42, 7, 48), B if h % 2 == 0 else W.BLUE)
    for e, g in ((f, s), (-f, s), (s, f), (-s, f)):
        w.plate(c + W.unit(e + u * 0.3) * 50 + u * 196, W.unit(e - u * 0.25), g, (46, 7, 92), A)
    w.plate(c + u * 240, u, f, (122, 11, 122), C)
    w.part = "people"
    for i, (q, x, z, arms, r) in enumerate(((TOPQ + 0.01, 60, -1, (1.5, 0.3), 9), (0.30, -58, 1, (0.4, 2.7), 9), (1.06, 250, -1, (0.3, 1.4), 9), (2.0, 495, -1, (0.3, 0.3), 9), (3.6, -495, 1, (2.6, 0.3), 9), (5.6, 120, -1, (1.4, 1.4), 9))):
        u = -frame(q)[0]
        person(w, on(q, x, 8), u, Y * z, (A, B, C)[i % 3], (C, A, B)[i % 3], arms, 0.72)
    w.part = "lamp"                                               # tall lamps, because it is all done at night
    for i in range(12):
        q, x = math.tau * (i + 0.5) / 12 + 0.1, 500 * (1 if i % 2 else -1)
        u, f = -frame(q)[0], frame(q)[1]
        c = on(q, x)
        for h in range(4):
            w.plate(c + u * (29 + 58 * h), f, u, (13, 13, 56), W.BLUE)
        w.plate(c + u * 240, u, f, (24, 11, 92), C)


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
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(9 * lat) < 0.5 else (B, 0))


def build(w):
    trains(w)
    box(w)
    tracks(w)
    ground(w)
    core(w)
    land.first(w, "people", "loose", "engine", "wagon", "tower", "lamp", "rail", "ground", "core")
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
    "whole": look(eye(3.4, 640, 930), eye(0.9, 640, -60), 108, Y),
    "hill": look(on(0.02, 90, 250), on(0.75, 0, 40), 104, -frame(0.4)[0]),
    "fan": look(on(0.50, 0, 260), on(1.35, 0, 0), 108, -frame(0.9)[0]),
    "rolling": look(on(1.02, -120, 150), on(1.5, 60, 20), 100, -frame(1.3)[0]),
    "trains": look(on(3.95, 60, 230), on(3.0, -40, 0), 106, -frame(3.5)[0]),
    "back": look(on(4.35, 0, 190), on(5.3, 0, 0), 106, -frame(4.8)[0]),
}
PARTS = {"nucleus": "Signposts", "membrane": "Terminus", "cytoplasm": ("Trainset", "layers"), "sky": "Longviaduct"}
FLORA = [
    {"species": "Cypress", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Clubmoss", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Llama", "Charge", 2), ("Rupicola", "Mass", 4), ("Diplodocus", "Time", 2), ("Ankylosaur", "Space", 2), ("Zeus", "Time", 4))]
HIVES = []
