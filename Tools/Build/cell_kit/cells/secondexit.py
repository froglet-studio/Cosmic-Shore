"""Twelve roundabouts and nothing else, each one with five roads coming out of it, and every road goes to another roundabout.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "secondexit"
SEED = 3911
NAME = "Take the Second Exit"
DESCRIPTION = "At the roundabout, take the second exit. At the next roundabout, take the second exit. There are twelve of them. Each one has five roads, and every road goes to a roundabout, and that has five roads. It was drawn by a very tidy man, who has since moved. There is a bus that came here in the spring. It has been past the same tree so often that the driver waves at it. The thing in the middle of number seven is a statue of a duck, and nobody will say why. You must give way to anybody who is on it already, and there is always somebody on it already. The town is just in there. You can see it from all of them. There is not a road to it."
ORIGIN = {
    "maker": "a very tidy man, who has moved",
    "today": "a ball of roads that does not let go",
    "needs": "indicating",
}
G0 = 456.0
H = W.frame([0.05, 0.99, 0.10], [0.99, -0.06, 0.12])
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


ROAD = 700.0
F = (1 + math.sqrt(5)) / 2
SPOTS = [W.unit(X * a + Y * b + Z * c) for i in (-1, 1) for j in (-F, F) for a, b, c in ((0, i, j), (i, j, 0), (j, 0, i))]
JOIN = [(a, b) for a in range(12) for b in range(a) if SPOTS[a] @ SPOTS[b] > 0.4]
RING = 150.0


def car(w, c, u, f, hue, K=1.0, bus=False):
    s = np.cross(u, f)
    L = 78 if bus else 46
    w.part = "bus" if bus else "car"
    w.plate(c + u * (21 if bus else 11) * K, u, f, (25 * K, (34 if bus else 15) * K, L * K), hue)
    w.plate(c + u * (45 if bus else 25) * K - f * 3 * K, u, f, (22 * K, (12 if bus else 12) * K, L * (0.95 if bus else 0.52) * K), W.BLUE)


def strip(w, k, r0, r1, n, hue, up, deep, part):
    b = SPOTS[k]
    x, y = W.tangent_pair(b)
    for i in range(n):
        a = math.tau * (i + 0.5) / n
        e = x * math.cos(a) + y * math.sin(a)
        s = np.cross(b, e)
        R = (r0 + r1) / 2
        w.part = part
        w.plate(b * (ROAD + up) + e * R, b, s, (r1 - r0, deep, math.tau * R / n * 0.96), hue if not isinstance(hue, tuple) else hue[i % len(hue)])


def circles(w):
    for k, b in enumerate(SPOTS):
        x, y = W.tangent_pair(b)
        g = (C, A, B)[k % 3]
        strip(w, k, RING - 32, RING + 36, 26, W.BLUE, 0, 12, "road")
        strip(w, k, RING - 45, RING - 33, 26, (A, W.BLUE), 9, 22, "kerb")
        strip(w, k, 66, RING - 46, 14, g, 10, 14, "grass")
        strip(w, k, 24, 64, 8, g, 24, 14, "grass")
        w.sow(b * (ROAD + 32) + x * 45, b, (W.BED, W.CLIMB, W.LEDGE)[k % 3])
        w.sow(b * (ROAD + 20) - x * 84, b, (W.BED, W.CLIMB, W.LEDGE)[(k + 1) % 3])
        for z in (1, -1):                                         # there is a tree in the middle, on both sides
            c = b * (ROAD + (34 if z > 0 else -8))
            if k == 6:
                continue
            w.part = "tree"
            w.plate(c + b * z * 34, x, b, (13, 13, 66), C if g != C else B)
            for h, r in ((62, 40), (88, 47), (114, 31)):
                n = 7
                for j in range(n):
                    a = math.tau * (j + 0.5 * (h == 88)) / n
                    e = x * math.cos(a) + y * math.sin(a)
                    w.plate(c + b * z * h + e * r, W.unit(e + b * z * (0.6 if h == 114 else -0.4 if h == 62 else 0)), np.cross(b, e), (29, 7, math.tau * r / n * 0.92), (B, A, C)[k % 3] if h == 88 else W.BLUE if z < 0 else (B, A, C)[k % 3])
        for j in range(8):                                        # there is always somebody on it already
            a = math.tau * j / 8 + 0.31 * k
            e = x * math.cos(a) + y * math.sin(a)
            if (j * 3 + k) % 8 == 0:
                continue
            for z in (1, -1):
                if z < 0 and j % 2:
                    continue
                car(w, b * (ROAD + z * 7) + e * RING, b * z, -np.cross(b, e) if z > 0 else np.cross(b, e), (A, C, B, C)[(j + k) % 4], 1.0, bus=(j == 5 and k % 4 == 1))


def roads(w):
    for n, (a, b) in enumerate(JOIN):
        p, q = SPOTS[a], SPOTS[b]
        W0 = math.acos(p @ q)
        t0 = (RING + 40) / ROAD
        s = W.unit(np.cross(p, q))
        m = 7
        for i in range(m):
            t = t0 + (W0 - 2 * t0) * (i + 0.5) / m
            d = (p * math.sin(W0 - t) + q * math.sin(t)) / math.sin(W0)
            f = np.cross(s, d)
            L = (W0 - 2 * t0) * ROAD / m
            for z in (-1, 1):
                w.part = "road"
                w.plate(d * ROAD + s * z * 24, d, f, (43, 12, L * 0.96), W.BLUE)
                w.part = "kerb"
                w.plate(d * (ROAD + 5) + s * z * 50, d, f, (8, 26, L * 0.96), (C, B, A)[n % 3])
            w.part = "line"
            w.plate(d * (ROAD + 9), d, f, (6, 8, L * 0.5), C)
        for i in range(4):                                        # and there is a queue
            t = t0 + 0.05 + (W0 - 2 * t0 - 0.1) * (i + 0.5) / 4
            d = (p * math.sin(W0 - t) + q * math.sin(t)) / math.sin(W0)
            f = np.cross(s, d)
            for z in (-1, 1):
                if (i + n + z) % 3 == 0:
                    continue
                car(w, d * (ROAD + 7) + s * z * 25, d, f * -z, (C, A, B)[(i + 2 * n + z) % 3], 0.95, bus=(n % 7 == 3 and i == 2 and z == 1))


def signs(w):
    """The sign has a picture of what is coming, and what is coming is a roundabout."""
    for n, (a, b) in enumerate(JOIN):
        if n % 2:
            continue
        p, q = SPOTS[a], SPOTS[b]
        W0 = math.acos(p @ q)
        s = W.unit(np.cross(p, q))
        t = W0 * 0.43
        d = (p * math.sin(W0 - t) + q * math.sin(t)) / math.sin(W0)
        f = np.cross(s, d)
        c = d * (ROAD + 118)
        w.part = "sign"
        for z in (-1, 1):
            w.plate(d * (ROAD + 62) + s * z * 62, s, d, (8, 8, 112), W.BLUE)
        w.plate(c + d * 34, f, s, (92, 7, 138), B)
        w.part = "ring"
        for j in range(8):
            g = math.tau * j / 8
            e = s * math.cos(g) + d * math.sin(g)
            for z in (-1, 1):
                w.plate(c + d * 34 + f * z * 8 + e * 22, f, -s * math.sin(g) + d * math.cos(g), (8, 6, 16), A)
        for j in range(5):
            g = math.tau * j / 5 + math.pi / 2
            e = s * math.cos(g) + d * math.sin(g)
            for z in (-1, 1):
                w.plate(c + d * 34 + f * z * 8 + e * 36, f, e, (7, 6, 14), A)


def duck(w):
    b = SPOTS[6]
    x, y = W.tangent_pair(b)
    c = b * (ROAD + 36)
    w.part = "duck"
    for h, r, o in ((14, 28, 0), (40, 44, 0), (66, 36, -6), (100, 19, 27), (124, 25, 30), (146, 16, 30)):
        n = 8
        for j in range(n):
            a = math.tau * j / n
            e = x * math.cos(a) * (1.35 if h < 80 else 1) + y * math.sin(a)
            v = W.unit(e)
            w.plate(c + b * h + x * o + e * r, W.unit(v + b * (0.5 if h in (66, 146) else -0.4 if h == 14 else 0)), np.cross(b, v), (25, 8, math.tau * r / n * 1.02), A if h < 80 or h > 110 else W.BLUE)
    w.plate(c + b * 122 + x * 70, b, x, (24, 10, 34), C)
    w.plate(c + b * 88 - x * 56, W.unit(b * 0.6 - x), y, (34, 8, 34), A)


def town(w):
    """You can see it from here."""
    for i, v in enumerate(W.fibonacci(46)):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        x, y = W.tangent_pair(d)
        f = W.unit(x * math.cos(i) + y * math.sin(i))
        h = 24 + 9 * (i % 4)
        w.part = "house"
        block(w, d * (G0 - 8), d, f, (44, h, 52), (B, W.BLUE, A)[i % 3])
        w.part = "roof"
        s = np.cross(d, f)
        for z in (-1, 1):
            w.plate(d * (G0 + h + 20) + s * z * 14, W.unit(d + s * z * 0.9), f, (36, 7, 60), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    signs(w)
    duck(w)
    circles(w)
    roads(w)
    town(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="cone")
    land.first(w, "line", "ring", "sign", "bus", "car", "duck", "tree", "kerb", "grass", "roof", "house", "road", "core")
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
    "whole": look(eye(0.5, 1120, 250), Y * 0, 100, Y),
    "round": look(SPOTS[4] * 1010 + W.tangent_pair(SPOTS[4])[0] * 240, SPOTS[4] * 690, 98, Y),
    "drive": look(W.unit(SPOTS[JOIN[8][0]] * 0.62 + SPOTS[JOIN[8][1]] * 0.38) * (ROAD + 62), SPOTS[JOIN[8][1]] * (ROAD + 10), 104, SPOTS[JOIN[8][0]] + SPOTS[JOIN[8][1]]),
    "duck": look(SPOTS[6] * 850 + W.tangent_pair(SPOTS[6])[0] * 300 + W.tangent_pair(SPOTS[6])[1] * 120, SPOTS[6] * 790, 98, SPOTS[6]),
    "under": look(W.unit(SPOTS[0] + SPOTS[JOIN[2][0]] * 0.4) * 575, SPOTS[2] * 690, 108, Y),
    "far": look(eye(3.6, 1000, -500), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Swings", "membrane": "Trafficjam", "cytoplasm": ("Roadworks", "even"), "sky": "Highwheelers"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Earwig", "Mass", 4), ("Harvestman", "Time", 4), ("Dryocopus", "Space", 4), ("Badger", "Charge", 4), ("WeaverBird", "Charge", 4))]
HIVES = []
