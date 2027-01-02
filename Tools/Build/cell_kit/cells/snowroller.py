"""Snow which the wind has rolled up like carpets.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "snowroller"
SEED = 3955
NAME = "Nobody Was Playing"
DESCRIPTION = "Snow rollers, hollow cylinders of snow rolled along a field by the wind, each with its track behind it."
ORIGIN = {
    "maker": "wind, and exactly the right sort of snow",
    "today": "a carpet that a field has rolled up by itself",
    "needs": "somebody to blame",
}
G0 = 456.0
H = W.frame([0.12, 0.97, -0.21], [0.96, -0.14, 0.23])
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
    q, a = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, float(d @ Y))))
    return 476 + 11 * math.sin(2 * q + 3 * a) + 7 * math.sin(5 * a)


ROLLS = [(0.60, 0.05, 128, 230, 0.75), (2.05, 0.42, 104, 190, 0.6), (3.35, -0.12, 134, 240, 0.8), (4.75, 0.33, 96, 200, 0.6), (5.70, -0.40, 112, 210, 0.62), (1.50, -0.55, 84, 160, 0.5),
         (4.10, -0.66, 78, 160, 0.5), (0.20, 0.72, 66, 130, 0.45), (3.00, 0.80, 70, 140, 0.45), (2.62, -0.92, 54, 110, 0.4), (5.20, 0.86, 48, 110, 0.35), (1.32, 0.86, 42, 90, 0.3), (0.95, -0.98, 46, 96, 0.3), (5.10, -1.02, 40, 90, 0.3)]


def spot(q, a):
    """A place in the field, downwind, and across the wind."""
    d = dirn(q, a)
    f = frame(q)[1]
    return d, f, np.cross(d, f)


def roller(w, k):
    """There is a hole all the way down the middle, because that is where it started."""
    q, a, R, L, back = ROLLS[k]
    d, f, s = spot(q, a)
    c = d * (rise(d) + R + 2)
    hue = (C, B, A)[k % 3]
    turns = 2.4 if R > 60 else 1.7
    gap = R * 0.27
    length = turns * math.tau * (R - turns * gap / 2)
    n = round(length / (30 if R > 90 else 24))
    m = max(2, round(L / 62))
    t = 0.0
    for i in range(n):
        th = t * math.tau
        r = R - gap * t
        e = -d * math.cos(th) + f * math.sin(th)
        v = d * math.sin(th) + f * math.cos(th)
        step = length / n
        for j in range(m):
            x = -L / 2 + L * (j + 0.5) / m
            edge_ = 0.93 - 0.12 * abs(math.sin(2.3 * i + 5 * j)) * (j in (0, m - 1))
            w.part = "roll"
            w.plate(c + e * r + s * x, e, s, (step * 0.90, 10, L / m * edge_), hue if j in (0, m - 1) or (i // 3) % 3 == 0 else W.BLUE)
        t += step / (math.tau * r)
    N = round(back * 480 / 44)                                    # and this is where it has been
    for i in range(N):
        g, _, z = spot(q - (R * 0.25 + 44 * (i + 0.7)) / 480 / max(0.3, math.cos(a)), a)
        wide = L * (0.95 - 0.55 * i / N)
        o = spot(math.atan2(g @ Z, g @ X), a)[1]
        w.part = "track"
        for x in (-1, 1):
            w.plate(g * (rise(g) + 8) + z * x * wide * 0.25, g, z, (39, 7, wide * 0.47), hue if i % 2 == 0 else W.BLUE)


def rolls(w):
    for k in range(len(ROLLS)):
        roller(w, k)


def sphere(w, c, R, n, hue):
    for v in W.fibonacci(n):
        w.plate(c + v * R, v, W.tangent_pair(v)[0], (R * 3.2 / math.sqrt(n), 7, R * 3.2 / math.sqrt(n)), hue)


def witness(w):
    """He was here the whole time and he did not see anybody."""
    d, f, s = spot(1.12, 0.16)
    f = -f
    s = np.cross(d, f)
    c = d * (rise(d) - 2)
    w.part = "snowman"
    sphere(w, c + d * 46, 48, 34, W.BLUE)
    sphere(w, c + d * 118, 34, 24, A)
    sphere(w, c + d * 170, 25, 20, W.BLUE)
    w.part = "face"
    w.plate(c + d * 170 + f * 42, d, f, (8, 8, 30), C)
    for z in (-1, 1):
        w.plate(c + d * 178 + f * 27 + s * z * 10, f, d, (6, 6, 8), B)
        for g in range(3):
            w.plate(c + d * (124 + 13 * g) + s * z * (46 + 25 * g), f, W.unit(s * z + d * 0.5), (6, 6, 27), B)
    for h, (r, y) in enumerate(((33, 194), (20, 212))):
        w.plate(c + d * y, d, f, (r * 1.5, 7 if h == 0 else 28, r * 1.5), B)
    w.part = "people"
    for i, (q, a, arms) in enumerate(((1.30, 0.30, (2.6, 0.5)), (1.36, 0.17, (0.5, 0.5)), (3.9, 0.06, (2.4, 2.4)), (5.3, -0.05, (0.6, 2.2)))):
        d, f, s = spot(q, a)
        person(w, d * (rise(d) + 6), d, -f, (C, A, B, C)[i], B if i != 2 else C, arms, 0.95 if i % 2 == 0 else 0.7)


def farm(w):
    for i in range(9):
        d, f, s = spot(0.35 + 0.70 * i, (1.22, -1.24, 1.05)[i % 3])
        cottage(w, d * (rise(d) + 2), d, f, 1.15, (C, B, A)[i % 3], (B, C, C)[i % 3])
    for i in range(22):
        d, f, s = spot(2.39996 * i, 1.18 * (1 if i % 2 else -1) + 0.1 * math.sin(i))
        round_tree(w, d * (rise(d) + 2), d, 0.9, (B, A)[i % 2])
    for i in range(70):                                           # the fence goes right across, and one of them went through it
        q = math.tau * i / 70
        d, f, s = spot(q, -0.30 + 0.05 * math.sin(3 * q))
        if any(abs(math.remainder(q - r[0], math.tau)) < 0.45 and abs(-0.30 - r[1]) < 0.36 for r in ROLLS[:6]):
            continue
        w.part = "fence"
        w.plate(d * (rise(d) + 24), s, d, (8, 7, 46), C)
        w.plate(d * (rise(d) + 34) + f * 21, s, f, (8, 5, 34), W.BLUE)
    for i in range(48):
        d = dirn(2.39996 * i + 0.8, math.asin(1 - 2 * (i + 0.5) / 48))
        if i % 2:
            w.sow(d * (rise(d) + 4), d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def field(w):
    def paint(d, i, h):
        return ("snow", W.BLUE if (i + 3 * h) % 9 else A, False, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    witness(w)
    rolls(w)
    farm(w)
    field(w)
    core(w)
    air.fill(w, "snowman", "trail", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="flake")
    land.first(w, "people", "face", "snowman", "roll", "track", "house", "roof", "trunk", "leaf", "fence", "snow", "core")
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
    "whole": look(dirn(0.95, 0.30) * 1060, dirn(0.9, 0.1) * 300, 106, Y),
    "through": look(spot(0.60, 0.05)[0] * 605 - spot(0.60, 0.05)[2] * 300, spot(0.60, 0.05)[0] * 605, 100, spot(0.60, 0.05)[0]),
    "witness": look(dirn(1.52, 0.24) * 690, dirn(0.95, 0.12) * 600, 104, dirn(1.1, 0.1)),
    "track": look(dirn(2.55, -0.14) * 640, dirn(3.35, -0.10) * 590, 106, dirn(3.0, -0.1)),
    "top": look(dirn(4.75, 0.95) * 860, dirn(4.75, 0.30) * 560, 104, dirn(4.75, 0.5)),
    "far": look(dirn(3.9, -0.25) * 1070, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Snowpeople", "membrane": "Snowdome", "cytoplasm": ("Snowday", "streams"), "sky": "Itwasntverysteep"}
FLORA = [
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
    {"species": "CottonGrass", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.65},
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Megaloceros", "Time", 2), ("Elasmotherium", "Charge", 2), ("YetiCrab", "Mass", 4), ("Smilodon", "Space", 2), ("Hornet", "Time", 4))]
HIVES = []
