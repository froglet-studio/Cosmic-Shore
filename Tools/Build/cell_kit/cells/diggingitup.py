"""Everything that is under a street, with the street taken away.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "diggingitup"
SEED = 3430
NAME = "They Are Digging It Up Again"
DESCRIPTION = "This is what is under the road. The big one is the train, and there is somebody on it reading. The one made of bricks is the drain, and it is older than the town, and it is still the best thing here. That one is water, and that one is gas, and it is best not to mix them up. The flat one is all of the telephones. There were people who knew where each of them was, and they have retired. So when a tap stops working somewhere, three people come and dig a hole, and look in it, and one of them puts a small flag on the wrong pipe. Get into any of them and it will take you right round the core. They cross over and under each other and not one of them ever meets."
ORIGIN = {
    "maker": "a hundred years of putting things out of sight",
    "today": "five ways round, and nobody left who has the map",
    "needs": "a cone, a flag, and somebody to look down the hole",
}
G0 = 456.0
H = W.frame([0.24, 0.91, 0.34], [0.94, -0.16, -0.29])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


# how far out it runs, how wide it is, which way it is tipped, and what it is
PIPES = (("water", 548, 40, 0.15, 0.4, A), ("gas", 640, 30, 1.05, 2.0, C), ("wires", 716, 30, -0.75, 3.4, W.BLUE),
         ("drain", 826, 70, 0.72, 5.0, B), ("train", 1000, 88, -0.28, 1.2, A))


def lying(lean, turn):
    o, t = frame(turn)
    n = Y * math.cos(lean) + t * math.sin(lean)
    return o, np.cross(n, o), n


def on(k, q):
    """A place on the middle of a pipe, with out, along and across."""
    _, r, _, lean, turn, _ = PIPES[k]
    a, b, n = lying(lean, turn)
    o = a * math.cos(q) + b * math.sin(q)
    return o * r, o, b * math.cos(q) - a * math.sin(q), n


def tube(w, k, name, r, rad, hue):
    many = round(math.tau * r / 52)
    sides = max(7, round(math.tau * rad / 44))
    w.part = name
    for i in range(many):
        q = math.tau * (i + 0.5) / many
        c, o, t, n = on(k, q)
        flange = name in ("water", "gas") and i % 9 == 0
        hole = name in ("drain", "train") and i % 26 in (0, 1, 2, 3)
        for j in range(sides):
            s = math.tau * (j + 0.5 * (i % 2 if name == "drain" else 0)) / sides
            m = o * math.cos(s) + n * math.sin(s)
            if hole and math.cos(s) > 0.15:
                continue                                          # open on the top, here and there
            if name == "train" and i % 2 and j % 3 == 0:
                continue
            w.plate(c + m * (rad + (6 if flange else 0)), m, t, (math.tau * rad / sides * (1.05 if flange else 0.94), 15 if flange else 9, math.tau * (r + rad * math.cos(s)) / many * (0.6 if flange else 0.95)),
                    C if name == "drain" and i % 13 == 6 else hue if (i + j) % 6 or name in ("water", "gas") else W.BLUE)


def wires(w):
    """A flat tray with a lot of cables in it, and a few that somebody has added."""
    k, r = 2, PIPES[2][1]
    many = round(math.tau * r / 50)
    w.part = "wires"
    for i in range(many):
        q = math.tau * (i + 0.5) / many
        c, o, t, n = on(k, q)
        L = math.tau * r / many
        for j in range(7):
            w.plate(c + n * (j - 3) * 15 + o * 5 * math.sin(0.35 * i + 1.3 * j), o, t, (10, 9, L * 0.99), (A, C, B, W.BLUE, C, A, B)[j])
        if i % 4 == 0:
            w.plate(c - o * 15, o, n, (12, 6, 116), W.BLUE)


def train(w):
    """Three carriages, with the windows lit."""
    w.part = "train cars"
    for g in range(9):
        if g % 3 == 0 and g:
            pass
        q = 0.55 + 0.062 * g + 0.018 * (g // 3)
        c, o, t, n = on(4, q)
        for z in (-1, 1):
            w.plate(c + n * z * 40 - o * 16, n, t, (40, 7, 57), C)
            w.plate(c + n * z * 40 + o * 20, n, t, (26, 6, 34), B)
        w.plate(c + o * 40, o, t, (76, 7, 58), C)
        w.plate(c - o * 40, o, t, (76, 7, 58), W.BLUE)


def shafts(w):
    """Holes up to the top, with a lid."""
    for k, q in ((3, 0.6), (3, 2.7), (3, 4.8), (1, 1.1), (0, 3.9)):
        c, o, t, n = on(k, q)
        r0 = PIPES[k][1] + PIPES[k][2] + 12
        others = [on(j, s)[0] for j in range(5) if j != k for s in np.linspace(0, math.tau, 200)]
        rad = [PIPES[j][2] for j in range(5) if j != k for s in range(200)]
        w.part = "shaft"
        for g in range(12):
            p = o * (r0 + 14 + 30 * g)
            if np.linalg.norm(p) > 1070 or min(np.linalg.norm(p - x) - y for x, y in zip(others, rad)) < 46:
                break
            for j in range(6):
                s = math.tau * j / 6
                m = t * math.cos(s) + n * math.sin(s)
                w.plate(p + m * 28, m, o, (27, 6, 27), W.BLUE if g % 3 else B)


def hole(w):
    """The hole, and the three of them, on the core, over the water."""
    c0, o, t, n = on(0, 2.2)
    b = W.unit(n)
    w.part = "people"
    spots = ((-120, 30, (0.3, 0.3)), (10, 96, (1.5, 0.3)), (120, 40, (0.4, 2.2)))
    for k, (x, y, arms) in enumerate(spots):
        d = W.unit(o * G0 + t * x + b * (y + 60))
        person(w, d * (G0 + 2), d, -b, (C, A, C)[k], (A, C, B)[k], arms, 1.1)
    w.part = "cone"
    for k in range(6):
        d = W.unit(o * G0 + t * (-190 + 76 * k) + b * (-150 if k % 2 else -175))
        x, y = W.tangent_pair(d)
        for g in range(3):
            w.plate(d * (G0 + 9 + 17 * g), d, x, (32 - 10 * g, 15, 32 - 10 * g), C if g != 1 else W.BLUE)
    f0, fo, ft, fn = on(1, 5.2)                                   # and the flag, on the gas
    w.part = "flag"
    w.plate(f0 + fo * 74, ft, fo, (6, 6, 76), W.BLUE)
    w.plate(f0 + fo * 98 + ft * 25, fn, ft, (30, 5, 44), A)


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
    ball(w, 32, 12, lambda lat, q: (C, 0) if (int((q + 3 * lat) * 7) + int(lat * 9)) % 9 == 0 else (B, 0) if math.sin(4 * lat + 2 * math.sin(2 * q)) > 0.7 else (W.BLUE, 0))


def build(w):
    hole(w)
    train(w)
    for k, (name, r, rad, lean, turn, hue) in enumerate(PIPES):
        if name != "wires":
            tube(w, k, name, r, rad, hue)
    wires(w)
    shafts(w)
    core(w)
    land.first(w, "people", "cone", "flag", "train cars", "water", "gas", "wires", "drain", "train", "shaft", "core")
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
    "whole": look(eye(0.5, 1040, 560), Y * 0, 108, Y),
    "train": look(on(4, 0.10)[0] * 0.99, on(4, 0.62)[0], 104, on(4, 0.3)[1]),
    "drain": look(on(3, 3.4)[0], on(3, 3.75)[0], 108, on(3, 3.5)[1]),
    "cross": look(eye(2.4, 700, 420), eye(3.2, 760, 40), 108, Y),
    "hole": look(on(0, 2.2)[0] * 1.0 + on(0, 2.2)[3] * 330 + on(0, 2.2)[1] * 150, on(0, 2.2)[0] * 0.92, 100, on(0, 2.2)[1]),
    "under": look(eye(4.4, 760, -760), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Auger", "membrane": "Itwasbyatree", "cytoplasm": ("Threeatonce", "layers"), "sky": "Upstairsatthefront"}
FLORA = [
    {"species": "Hydrangea", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "SpiderPlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Harvestman", "Space", 4), ("Tapirus", "Time", 2), ("Greyhound", "Charge", 4), ("Poodle", "Mass", 4), ("Dachshund", "Mass", 4))]
HIVES = []
