"""A yard where cars go to be made flat, with a magnet on a crane, picking out the ones it likes.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "scrapmagnet"
SEED = 3989
NAME = "It Only Wants the Tins"
DESCRIPTION = "Somebody has let go of the lever and the magnet has got nine cars on it. They were all somebody's favourite. They go in at one end as cars and come out at the other as a cube."
ORIGIN = {
    "maker": "a crane, a coil of wire and a switch",
    "today": "a cube with a car in it",
    "needs": "somebody to turn it off",
}
G0 = 456.0
H = W.frame([0.95, 0.24, -0.18], [-0.23, 0.97, 0.08])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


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


def dirn(q, t):
    """q round and t up, both as angles."""
    return W.unit(at(q, 1.0, t))


def ground(w, rise, rows, paint, turn=None):
    """Lay the whole ground in courses round `turn`, tilted to its own slope. paint(d, i, h) gives (part, team, sow, sink)."""
    up = Y if turn is None else W.unit(turn)
    e = W.tangent_pair(up)[0]
    g = np.cross(up, e)
    for h in range(rows):
        t = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(t) * 560 / 66))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            d = W.unit((e * math.cos(a) + g * math.sin(a)) * math.cos(t) + up * math.sin(t))
            got = paint(d, i, h)
            if got is None:
                continue
            part, team, sow, sink = got
            r = rise(d) - sink
            s = g * math.cos(a) - e * math.sin(a)
            v = np.cross(d, s)
            m = 0.02
            gs = (rise(W.unit(d + s * m)) - rise(W.unit(d - s * m))) / (2 * m * r)
            gv = (rise(W.unit(d + v * m)) - rise(W.unit(d - v * m))) / (2 * m * r)
            u = W.unit(d - s * gs - v * gv)
            along = W.unit(s - u * (s @ u))
            w.part = part
            w.plate(d * r, u, along, (math.pi * r / rows * 0.96 * min(1.5, math.sqrt(1 + gv * gv)), 14, math.tau * math.cos(t) * r / n * 0.95 * min(1.5, math.sqrt(1 + gs * gs))), team)
            if sow:
                w.sow(d * (r + 9), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def smooth(a, b, x):
    k = min(1.0, max(0.0, (x - a) / (b - a)))
    return k * k * (3 - 2 * k)


def set_up(d, r, toward):
    """Where to stand: the spot, up, forward, and right as you look forward."""
    u = W.unit(d)
    f = W.unit(toward - u * (toward @ u))
    return u * r, u, f, np.cross(u, f)


def block(w, c, u, f, size, team):
    """A box of four walls and a lid: size is across, high, deep, and c is the middle of its foot."""
    s = np.cross(u, f)
    a, h, b = size
    for z in (-1, 1):
        w.plate(c + s * z * (a / 2 - 5) + u * h / 2, s, f, (h * 0.96, 9, b - 22), team)
        w.plate(c + f * z * (b / 2 - 5) + u * h / 2, f, s, (h * 0.96, 9, a), team)
    w.plate(c + u * (h + 5), u, f, (a, 8, b), team)


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


def round_tree(w, c, u, K, hue):
    x, y = W.tangent_pair(u)
    w.part = "trunk"
    w.plate(c + u * 20 * K, x, u, (10 * K, 10 * K, 40 * K), W.BLUE)
    for h, r, t in ((48, 27, -0.5), (74, 32, 0.1), (100, 20, 0.9)):
        for j in range(6):
            a = math.tau * (j + 0.5 * (h == 74)) / 6
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "leaf"
            w.plate(c + u * h * K + e * r * K, W.unit(e + u * t), np.cross(u, e), (27 * K, 7 * K, math.tau * r / 6 * K * 0.9), hue)


def cottage(w, c, u, f, K, hue, roof):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + s * z * 24 * K + u * 22 * K, s, f, (42 * K, 7, 76 * K), hue)
        w.plate(c + f * z * 36 * K + u * 22 * K, f, s, (42 * K, 7, 38 * K), W.BLUE)
    w.part = "roof"
    for z in (-1, 1):
        w.plate(c + s * z * 17 * K + u * 61 * K, W.unit(s * z + u), f, (50 * K, 8, 90 * K), roof)

def rise(d):
    return 467 + 4 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Y))


MAIN = W.unit(Z * 0.97 - X * 0.22 + Y * 0.10)
REACH = turned(MAIN, X + Y * 0.35)
UNDER = W.unit(MAIN * 1.0 + REACH * 0.46)
CLAW = W.unit(-Z * 0.62 + X * 0.55 - Y * 0.56)
PRESS = W.unit(-X * 0.80 - Y * 0.52 - Z * 0.10)
GATE = W.unit(Y * 0.92 - Z * 0.30 - X * 0.25)


def car(w, c, u, f, K, hue, flat=False):
    """It did a hundred and ten thousand miles, and it only ever broke down the once."""
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    if flat:
        w.plate(c + u * 9 * K, u, f, (58 * K, 15 * K, 126 * K), hue)
        w.plate(c + u * 20 * K - f * 6 * K, u, f, (46 * K, 5 * K, 56 * K), W.BLUE)
        return
    w.plate(c + u * 22 * K, u, f, (56 * K, 21 * K, 128 * K), hue)
    for z in (-1, 1):
        w.plate(c + u * 43 * K - f * 8 * K + s * z * 21 * K, W.unit(s * z + u * 0.35), f, (21 * K, 5 * K, 58 * K), W.BLUE)
        w.plate(c + u * 43 * K - f * 8 * K + f * z * 33 * K, W.unit(f * z + u * 0.7), s, (24 * K, 5 * K, 38 * K), W.BLUE)
        for y in (-1, 1):
            w.plate(c + u * 9 * K + s * z * 31 * K + f * y * 40 * K, s, f, (25 * K, 8 * K, 25 * K), W.BLUE)
    w.plate(c + u * 55 * K - f * 8 * K, u, f, (42 * K, 6 * K, 54 * K), hue)


def crane(w, d, f, hgt, arm, hues):
    g = np.cross(d, f)
    c = d * (rise(d) + 3)
    n = round(hgt / 52)
    for h in range(n):
        for i in range(4):
            q = f * (1 if i in (0, 3) else -1) * 31 + g * (1 if i < 2 else -1) * 31
            w.part = "crane"
            w.plate(c + q + d * (26 + 52 * h), f, d, (12, 12, 50), hues[0] if h % 2 else hues[1])
        for z in (-1, 1):
            w.part = "strut"
            w.plate(c + d * (26 + 52 * h) + g * 33 * z, g, W.unit(f * z * (-1) ** h + d * 0.8), (8, 8, 62), W.BLUE)
    t = c + d * (52 * n + 14)
    w.part = "cab"
    w.plate(t, d, f, (92, 17, 104), hues[1])
    for z in (-1, 1):
        w.plate(t + d * 37 + g * z * 27 + f * 10, g, f, (50, 9, 60), hues[0])
    w.plate(t + d * 66 + f * 10, d, f, (68, 9, 72), hues[1])
    w.part = "people"
    person(w, t + d * 9 + f * 16, d, f, W.BLUE, hues[1], (1.5, 1.5), 0.52)
    v = W.unit(f + d * 0.42)
    k = round(arm / 50)
    for i in range(k):
        for z in (-1, 1):
            w.part = "jib"
            w.plate(t + d * 16 + g * z * (40 - 24 * i / k) + v * (56 + 50 * i), g, v, (17, 10, 47), hues[0] if i % 2 else hues[1])
    for i in range(3):
        w.part = "weight"
        w.plate(t - f * (62 + 21 * i) + d * 22, f, g, (52, 17, 78), W.BLUE if i % 2 else hues[1])
    tip = t + d * 16 + v * (56 + 50 * k)
    w.part = "rope"
    bar(w, t + d * 78 - f * 24, tip, 5, 6, W.BLUE)
    return tip


def magnet(w):
    """It is nothing personal. It would have picked you up as well, with those shoes."""
    tip = crane(w, MAIN, REACH, 208, 400, (B, W.BLUE))
    d = W.unit(tip)
    m = tip - d * 150
    x, y = W.tangent_pair(d)
    w.part = "rope"
    for z in (-1, 0, 1):
        bar(w, tip, m + x * z * 44 + d * 20, 3, 6, W.BLUE)
    for i in range(12):
        a = math.tau * i / 12
        o = x * math.cos(a) + y * math.sin(a)
        w.part = "magnet"
        w.plate(m + o * 66, d, o, (32, 27, 50), C)
        w.plate(m + o * 97, o, d, (47, 13, 52), C)
    w.plate(m, d, x, (54, 34, 54), W.BLUE)
    w.part = "caught"
    for i in range(9):
        a = 2.4 * i
        r = (22, 78, 84)[i % 3]
        o = x * math.cos(a) + y * math.sin(a)
        u = W.unit(-d + o * (0.25 + 0.2 * (i % 3)))
        car(w, m - d * (64 + 34 * (i % 3) + 5 * i) + o * r, u, W.unit(np.cross(u, x) + o * math.sin(3 * i)), 1.0, (A, B, A)[i % 3])


def claw(w):
    """And that one does the ones the other one does not like."""
    f = turned(CLAW, Z * 0.4 - X)
    tip = crane(w, CLAW, f, 156, 200, (A, C))
    d = W.unit(tip)
    m = tip - d * 96
    x, y = W.tangent_pair(d)
    w.part = "rope"
    bar(w, tip, m + d * 22, 2, 9, W.BLUE)
    w.part = "claw"
    w.plate(m + d * 8, d, x, (42, 26, 42), A)
    for i in range(6):
        a = math.tau * i / 6
        o = x * math.cos(a) + y * math.sin(a)
        for j, (r, z, k) in enumerate(((40, 2, 0.5), (62, -30, 2.2), (54, -68, -4.0))):
            v = W.unit(o * (1, 0.45, -0.5)[j] - d * (0.55, 1, 1)[j])
            w.plate(m + o * r + d * z, np.cross(v, np.cross(d, o)), v, (26 - 5 * j, 9, 39), A if j % 2 else C)
    w.part = "caught"
    car(w, m - d * 66, W.unit(x + d * 0.4), W.unit(y - d * 0.4), 0.62, B)


def press(w):
    """In at that end. Out at this one. It does not take as long as you would think."""
    d = PRESS
    f = turned(d, Z)
    g = np.cross(d, f)
    c = d * (rise(d) + 4)
    for z in (-1, 1):
        for i in range(3):
            w.part = "press"
            w.plate(c + g * z * 66 + f * (-66 + 66 * i) + d * 82, g, d, (62, 17, 160), C if i % 2 else A)
        w.part = "ram"
        w.plate(c + g * z * 24 + d * 214, g, d, (52, 26, 96), W.BLUE)
    w.part = "press"
    w.plate(c + d * 172, d, f, (152, 19, 206), A)
    w.part = "ram"
    w.plate(c + d * 122, d, f, (102, 26, 168), C)
    w.part = "caught"
    car(w, c + d * 48, d, f, 0.95, B, True)
    w.part = "belt"
    for i in range(16):
        p = W.unit(c + f * (-360 + 48 * i))
        w.plate(p * (rise(p) + 22), p, f, (84, 11, 45), W.BLUE if i % 2 else B)
    for i in range(4):
        p = W.unit(c + f * (150 + 74 * i))
        w.part = "cube"
        for a, b in ((f, g), (g, f), (-f, g), (-g, f)):
            w.plate(p * (rise(p) + 55) + a * 21, a, p, (48 if a is f or b is g else 31, 9, 44), (A, C, B, C)[i])
        w.plate(p * (rise(p) + 80), p, f, (46, 8, 46), W.BLUE)
    for i in range(3):
        p = W.unit(c - f * (176 + 122 * i))
        w.part = "caught"
        car(w, p * (rise(p) + 31), p, f, 0.80, (C, A, B)[i])


def stacks(w):
    """Every one of these had a name."""
    k = 0
    for i, d in enumerate(W.fibonacci(200)):
        q = abs(d @ W.unit(np.cross(PRESS, turned(PRESS, Z))))
        if d @ MAIN > 0.95 or d @ CLAW > 0.95 or d @ GATE > 0.90 or d @ UNDER > 0.93 or (d @ PRESS > 0.45 and q < 0.21):
            continue
        k += 1
        if k % 4 == 0:
            if k % 8 == 0:
                w.sow(d * (rise(d) + 8), d, (W.BED, W.CLIMB, W.LEDGE)[k // 8 % 3])
            continue
        f = turned(d, np.cross(MAIN, d) + MAIN * 0.12 * math.sin(k))
        hue = (A, B, C)[k // 4 % 3]
        n = 2 + (k * 5) % 5
        for h in range(n):
            w.part = "stack"
            car(w, d * (rise(d) + 5 + 25 * h) + np.cross(d, f) * 6 * math.sin(3 * h + k), d, W.unit(f + np.cross(d, f) * 0.13 * math.sin(5 * h + k)), 0.86, hue if h % 3 else W.BLUE, True)
        if k % 7 == 1:
            car(w, d * (rise(d) + 18 + 25 * n), W.unit(d + f * 0.2), f, 0.82, hue)


def heap(w):
    x, y = W.tangent_pair(UNDER)
    for h in range(3):
        n = (7, 4, 1)[h]
        for i in range(n):
            a = math.tau * (i + 0.4 * h) / n
            o = x * math.cos(a) + y * math.sin(a)
            p = W.unit(UNDER * 470 + o * (106, 58, 0)[h])
            w.part = "stack"
            car(w, p * (rise(p) + 6 + 45 * h), W.unit(p + o * 0.42), W.unit(np.cross(p, o) + o * 0.4 * math.sin(i)), 0.88, (B, C, A)[(i + h) % 3])


def office(w):
    """The dog is called Duchess. She is not on a chain, that is somebody else's chain."""
    d = GATE
    f = turned(d, Z)
    g = np.cross(d, f)
    c = d * (rise(d) + 3)
    cottage(w, c + g * 62, d, f, 1.25, A, C)
    for z in (-1, 1):
        for h in range(6):
            w.part = "gate"
            w.plate(c - f * 150 + g * z * 104 + d * (12 + 24 * h), d, f, (43, 21, 43), (C, W.BLUE)[h % 2])
    for i in range(6):
        w.plate(c - f * 150 + g * (-104 + 41.6 * i) + d * 166, f, g, (43, 9, 39), (B, C)[i % 2])
    m = c - g * 62 - f * 20
    w.part = "dog"
    w.plate(m + d * 34, d, f, (23, 24, 58), B)
    w.plate(m + d * 54 + f * 39, W.unit(d + f * 0.2), f, (21, 20, 29), B)
    for z in (-1, 1):
        w.plate(m + d * 67 + f * 34 + g * z * 11, g, d, (13, 5, 19), C)
        for y in (-1, 1):
            w.plate(m + d * 11 + g * z * 8 + f * y * 23, g, d, (8, 8, 21), W.BLUE)
    w.plate(m + d * 53 - f * 34, g, W.unit(d - f * 0.5), (7, 7, 30), B)
    w.part = "people"
    person(w, c - g * 4 + f * 78, d, W.unit(f - g), W.BLUE, C, (1.4, 1.4), 1.0)


def yard(w):
    def paint(d, i, h):
        return ("yard", B if (i * 2 + h) % 7 == 0 else (A if (i + h) % 7 == 3 else W.BLUE), False, 0)
    ground(w, rise, 28, paint, MAIN)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    magnet(w)
    claw(w)
    press(w)
    heap(w)
    office(w)
    stacks(w)
    yard(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "caught", "dog", "magnet", "claw", "rope", "cube", "ram", "belt", "press", "jib", "strut", "crane", "cab", "weight", "gate", "roof", "house", "stack", "yard", "core")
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
    "whole": look(MAIN * 830 + REACH * 640 + np.cross(MAIN, REACH) * 420, MAIN * 640 + REACH * 180, 104, MAIN),
    "magnet": look(UNDER * 690 + np.cross(MAIN, REACH) * 380, UNDER * 700, 98, MAIN),
    "under": look(UNDER * 545 + REACH * 150, UNDER * 760, 108, MAIN),
    "press": look(PRESS * 720 + Y * 60 + np.cross(PRESS, Z) * 300, PRESS * 560, 104, PRESS),
    "claw": look(CLAW * 800 - X * 330, CLAW * 680, 104, CLAW),
    "far": look(-MAIN * 330 + Y * 950, MAIN * 80, 106, MAIN),
}
PARTS = {"nucleus": "Anchors", "membrane": "Crewoftwelve", "cytoplasm": ("Repairs", "clumps"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Magnolia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ichneumon", "Charge", 4), ("Panorpa", "Mass", 4), ("SwordBill", "Space", 4), ("LeafInsect", "Time", 4), ("Spirobranchus", "Mass", 4))]
HIVES = []
