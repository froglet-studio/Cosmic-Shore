"""Moving stairs going up, down and across in the open air, with people on all of them and hardly any floors.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "escalators"
SEED = 3993
NAME = "Has This Got a Second Floor"
DESCRIPTION = "Forty moving stairs in the air, some going up and some coming down, and everybody on them holding on to the rail. Some of them get to a floor. One of them does not, and there is a man at the top of it, looking."
ORIGIN = {
    "maker": "a chain with stairs on it",
    "today": "forty ways up, and no up",
    "needs": "a floor, at some point",
}
G0 = 456.0
H = W.frame([0.96, 0.22, -0.16], [-0.21, 0.97, 0.07])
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


def rise(d):
    return 467


SPOTS = [W.unit(v) for v in W.fibonacci(22)]
HIGH = [620, 900, 760, 1010, 640, 880, 740, 980]
FLOORS = [SPOTS[i] * HIGH[(i * 3) % 8] for i in range(22)]


def links():
    """Which ones go to which. It is on the map, by the lift, which is out of order."""
    out = []
    use = [0] * 22
    near = sorted((np.linalg.norm(FLOORS[i] - FLOORS[j]), i, j) for i in range(22) for j in range(i))
    for L, i, j in near:
        a, b = FLOORS[i], FLOORS[j]
        if L < 240 or L > 900 or use[i] > 4 or use[j] > 4:
            continue
        v = b - a
        t = max(0.0, min(1.0, -(a @ v) / (v @ v)))
        if np.linalg.norm(a + v * t) < 560:
            continue
        ok = True
        for p, q in out:                                          # do not go through another one
            for s in range(1, 8):
                x = a + v * s / 8
                for r in range(1, 8):
                    if np.linalg.norm(x - (FLOORS[p] + (FLOORS[q] - FLOORS[p]) * r / 8)) < 78 and not (i in (p, q) or j in (p, q)):
                        ok = False
        if ok:
            out.append((i, j))
            use[i] += 1
            use[j] += 1
    return out


LINKS = links()


def stair(w, a, b, k, hue, more=0.0):
    if np.linalg.norm(a) > np.linalg.norm(b):
        a, b = b, a
    v = W.unit(b - a)
    a = a + v * 74
    b = b - v * (74 - more)
    L = np.linalg.norm(b - a)
    d = W.unit(a + b)
    s = W.unit(np.cross(d, v))
    u = np.cross(v, s)
    u = u if u @ d > 0 else -u
    n = round(L / 23)
    for i in range(n):
        c = a + v * L * (i + 0.5) / n
        w.part = "step"
        w.plate(c, W.unit(u + v * 0.0 + d * 0.5), s, (21, 7, 56), hue if i % 2 else W.BLUE)
        if (i + k) % 4 == 1 and 1 < i < n - 1:
            z = 1 if (i // 4 + k) % 2 else -1
            w.part = "people"
            person(w, c + u * 5 + s * z * 13, d if d @ u > 0.6 else W.unit(d + u), v if k % 2 else -v, (A, B, C)[(i // 4 + k) % 3], (C, W.BLUE, A)[(i + k) % 3], ((0.5, 1.4), (1.4, 0.5), (0.4, 0.4))[(i // 4) % 3], 0.62)
    m = round(L / 62)
    for z in (-1, 1):
        for i in range(m):
            c = a + v * L * (i + 0.5) / m + s * z * 36
            w.part = "side"
            w.plate(c + u * 6, s, v, (29, 5, L / m * 0.96), W.BLUE)
            w.part = "rail"
            w.plate(c + u * 34, u, v, (11, 9, L / m * 0.97), hue)
            w.part = "truss"
            w.plate(c - u * 28, s, W.unit(v + u * (0.7 if i % 2 else -0.7)), (8, 7, 62), hue)
    return b, v, u, s, d


def moving(w):
    for k, (i, j) in enumerate(LINKS):
        stair(w, FLOORS[i], FLOORS[j], k, (B, A, B, C)[k % 4])


def floors(w):
    """This is Haberdashery. It is also Lamps."""
    for k, c in enumerate(FLOORS):
        d = W.unit(c)
        x, y = W.tangent_pair(d)
        for r, (R, n) in enumerate(((27, 4), (62, 9))):
            for i in range(n):
                a = math.tau * i / n
                o = x * math.cos(a) + y * math.sin(a)
                w.part = "floor"
                w.plate(c + o * R, d, o, (math.tau * R / n * 0.93, 11, 32), (W.BLUE, (B, A, B, C)[k % 4])[r])
        for i in range(3):
            a = math.tau * i / 3 + k
            o = x * math.cos(a) + y * math.sin(a)
            w.part = "people"
            person(w, c + o * 40 + d * 7, d, o if i else -o, (B, C, A)[(i + k) % 3], W.BLUE, ((2.6, 0.5), (0.5, 0.5), (1.5, 1.5))[i], 0.62)
        w.part = "sign"
        w.plate(c + d * 47, x, d, (8, 8, 82), W.BLUE)
        w.plate(c + d * 97, x, y, (24, 7, 62), (C, A, B)[k % 3])


def nowhere(w):
    """And that one. He says it was here on Tuesday."""
    q = W.unit(X * 0.35 + Y * 0.86 + Z * 0.36)
    a = q * 500
    x = W.tangent_pair(q)[0]
    b, v, u, s, d = stair(w, a, a + (q * 0.80 + x * 0.62) * 480, 2, C, 60)
    w.part = "people"
    person(w, b - v * 6 + u * 8, d, v, W.BLUE, B, (2.5, 0.4), 1.1)


def shops(w):
    for i, d in enumerate(W.fibonacci(74)):
        if d @ W.unit(X * 0.35 + Y * 0.86 + Z * 0.36) > 0.95:
            continue
        f = turned(d, X * math.sin(1.3 * i) + Y * math.cos(1.3 * i) + Z * 0.3)
        g = np.cross(d, f)
        c = d * 471
        if i % 3 == 0:
            w.sow(d * 476, d, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
            person(w, d * 472 + f * 40, d, f, (A, B, C)[i // 3 % 3], W.BLUE, (0.5, 0.5), 0.8)
            continue
        hue = (A, B, C)[i % 7 % 3]
        w.part = "shop"
        for z in (-1, 1):
            w.plate(c + g * z * 47 + d * 38, g, d, (56, 9, 74), hue)
        w.plate(c - f * 27 + d * 38, f, d, (84, 8, 74), W.BLUE)
        w.part = "goods"
        for j in range(3):
            w.plate(c + g * (j - 1) * 27 + d * (17 + 8 * (j % 2)) + f * 2, f, d, (18, 18, 27 + 14 * (j % 2)), (B, C, A)[(i + j) % 3])
        w.part = "awning"
        for j in range(4):
            w.plate(c + g * (j - 1.5) * 26 + d * 82 + f * 36, W.unit(d + f * 0.55), f, (24, 7, 52), hue if j % 2 else W.BLUE)


def ground_floor(w):
    def paint(d, i, h):
        return ("hall", (B if (i + h) % 2 else W.BLUE) if (i // 2 + h // 2) % 2 else W.BLUE, False, 0)
    ground(w, rise, 26, paint, Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    nowhere(w)
    moving(w)
    floors(w)
    shops(w)
    ground_floor(w)
    core(w)
    land.first(w, "people", "sign", "goods", "rail", "step", "truss", "side", "floor", "awning", "shop", "hall", "core")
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
    "whole": look(X * 900 + Y * 560 + Z * 420, Y * 0, 108, Y),
    "up": look(FLOORS[LINKS[0][0]] * 1.02 + W.unit(FLOORS[LINKS[0][0]]) * 90 + (FLOORS[LINKS[0][0]] - FLOORS[LINKS[0][1]]) * 0.25, FLOORS[LINKS[0][1]], 104, FLOORS[LINKS[0][0]]),
    "under": look(FLOORS[LINKS[3][0]] * 0.45 + FLOORS[LINKS[3][1]] * 0.45 - W.unit(FLOORS[LINKS[3][0]] + FLOORS[LINKS[3][1]]) * 40, FLOORS[LINKS[3][1]] * 1.05, 112, FLOORS[LINKS[3][0]]),
    "nowhere": look(W.unit(X * 0.35 + Y * 0.86 + Z * 0.36) * 860 - W.tangent_pair(W.unit(X * 0.35 + Y * 0.86 + Z * 0.36))[1] * 380, W.unit(X * 0.35 + Y * 0.86 + Z * 0.36) * 740, 102, Y),
    "down": look(Z * 1060 + X * 120, Z * 400, 104, X),
    "far": look(-X * 700 - Y * 560 - Z * 640, Y * 0, 110, Y),
}
PARTS = {"nucleus": "Railway", "membrane": "Mindthecarpet", "cytoplasm": ("Ring", "even"), "sky": "Topfloor"}
FLORA = [
    {"species": "Coneflower", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Chestnut", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Daffodil", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.48},
    {"species": "Nigella", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("OrchidMantis", "Charge", 4), ("Alucita", "Time", 4), ("Equus", "Mass", 2), ("Dynastes", "Space", 4), ("Weevil", "Charge", 5))]
HIVES = []
