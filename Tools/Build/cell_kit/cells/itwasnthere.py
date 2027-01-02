"""An island that came up out of the sea on a Thursday, with a black cone still throwing out rocks and the first things arriving on its beach.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itwasnthere"
SEED = 3929
NAME = "It Was Not Here on Wednesday"
DESCRIPTION = "A fishing boat saw smoke, and went to help, and it was not a ship. It was an island. It was as big as a table, and by tea time it was as big as a school. Now it has got a hill, and the hill is throwing hot rocks at everybody. Two countries have sent somebody with a flag, and one of the flags has melted. Nothing has ever lived here. Then a seal came and lay on it. Then one fly, that was blown here by mistake, and is very cross. There is a seed in the mud on that gull's foot. A lady comes once a year with a clean pair of boots and writes everything down. This year she wrote, one tomato. Nobody is saying anything, but it was from somebody's sandwich."
ORIGIN = {
    "maker": "a crack at the bottom of the sea",
    "today": "a hill that was not there on Wednesday",
    "needs": "one tomato",
}
G0 = 456.0
H = W.frame([0.10, 0.97, -0.21], [0.96, -0.05, 0.27])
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


RIM = 806.0


def cone(w):
    """Black, and still hot. Every course is one evening."""
    rows = 13
    for h in range(rows):
        t0, t1 = h / rows, (h + 1) / rows
        P = lambda t: (344 - 262 * t ** 0.80, 320 + (RIM - 320) * t)
        (r0, y0), (r1, y1) = P(t0), P(t1)
        L = math.hypot(r1 - r0, y1 - y0)
        n = max(9, round(math.tau * (r0 + r1) / 2 / 58))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e, s = frame(a)
            v = W.unit(e * (r1 - r0) + Y * (y1 - y0))
            m = np.cross(s, v)
            m = m if m @ e > 0 else -m
            hot = min(abs((a - q - 0.25 * math.sin(3 * t0 + q) + math.pi) % math.tau - math.pi) for q in (0.5, 2.3, 4.4)) * (r0 + r1) / 2 < 27
            gully = 10 * math.sin(5 * a + 1)
            w.part = "lava" if hot else "cinder"
            w.plate(e * ((r0 + r1) / 2 + gully * (1 - t0)) + Y * (y0 + y1) / 2 + m * (6 if hot else 0), m, v, (math.tau * r1 / n * 0.99 if h > 2 else math.tau * r1 / n * 1.02, 17 if hot else 12, L * 0.95), C if hot else (B if h % 3 else W.BLUE))
    for h in range(4):                                            # look in, quickly
        r = 74 - 13 * h
        for i in range(9):
            e, s = frame(math.tau * i / 9)
            w.part = "throat"
            w.plate(e * r + Y * (RIM - 16 - 30 * h), W.unit(-e + Y * 0.45), s, (30, 9, math.tau * r / 9 * 0.9), C if h % 2 else B)


def smoke(w):
    """It leans, because there is a wind."""
    for k in range(6):
        c = Y * (RIM + 42 + 38 * k) + X * (4 * k ** 1.9)
        R = 34 + 17 * k
        for lat in (-0.62, 0.0, 0.62):
            n = 8 + k
            for i in range(n):
                e, s = frame(math.tau * (i + 0.5 * (lat == 0)) / n + k)
                w.part = "smoke"
                w.plate(c + e * R * math.cos(lat) + Y * 26 * math.sin(lat), W.unit(e * math.cos(lat) + Y * math.sin(lat)), s, (25, 7, math.tau * R * math.cos(lat) / n * 0.84), W.BLUE if k % 2 else B)


def rocks(w):
    """At everybody."""
    for k in range(18):
        e, s = frame(2.39996 * k)
        far = 230 + 34 * (k % 6)
        up = 150 + 26 * (k % 4)
        P = lambda q: e * (30 + far * q) + Y * (RIM + 20 + 4 * up * q * (1 - q) - (RIM - 420) * q * q)
        stop = 0.55 + 0.4 * ((k * 0.618) % 1)
        w.part = "trail"
        for g in range(4):
            a, b = P(stop * (g + 0.3) / 4), P(stop * (g + 0.85) / 4)
            w.plate((a + b) / 2, W.unit(np.cross(b - a, s)), W.unit(b - a), (7 + 2 * g, 5, np.linalg.norm(b - a)), W.BLUE)
        w.part = "rock"
        c = P(stop)
        for z in (-1, 1):
            w.plate(c + s * z * 10, W.unit(s * z + e * 0.3), W.unit(Y + e * 0.4), (30, 17, 27), C)


def beach(w):
    """The first things."""
    for i in range(44):
        e, s = frame(math.tau * i / 44)
        r = 372 + 9 * math.sin(4 * math.tau * i / 44)
        d = W.unit(e * r + Y * 292)
        w.part = "sand"
        w.plate(d * 482, W.unit(d + e * 0.2), s, (62, 11, math.tau * r / 44 * 0.94), A)
        if i % 4 == 1:
            w.sow(d * 490, d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
    for k, (q, hue) in enumerate(((1.35, B), (3.4, C))):          # two flags, one of them has melted
        e, s = frame(q)
        d = W.unit(e * 372 + Y * 292)
        f = W.unit(s - d * (s @ d))
        g = np.cross(d, f)
        w.part = "flag"
        w.plate(d * 566, g, d, (8, 8, 150), W.BLUE)
        for j in range(3):
            w.plate(d * (616 - (j * j * 9 if k else 0)) + f * (20 + 27 * j), W.unit(g + f * 0.4 * (-1) ** j), f, (52, 5, 27), hue)
        w.part = "people"
        person(w, d * 490 - f * 40, d, f, hue, W.BLUE, (2.6, 0.4), 0.85)
    for q, K in ((0.95, 1.0), (1.02, 0.6), (5.4, 1.1)):           # it lay on it
        e, s = frame(q)
        d = W.unit(e * 380 + Y * 288)
        f = W.unit(s - d * (s @ d))
        g = np.cross(d, f)
        c = d * 494
        w.part = "seal"
        for x, b, y in ((-42, 13, 6), (-16, 22, 12), (14, 24, 15), (40, 17, 24)):
            for z in (-1, 1):
                w.plate(c + (f * x + d * y + g * z * b * 0.5) * K, W.unit(g * z + d * 0.8), f, (b * 1.1 * K, 7 * K, 27 * K), W.BLUE)
        w.plate(c + (f * 58 + d * 40) * K, d, f, (19 * K, 19 * K, 22 * K), W.BLUE)
        for z in (-1, 1):
            w.plate(c + (f * 18 + g * z * 30 + d * 3) * K, d, W.unit(g * z - f * 0.5), (12 * K, 5 * K, 27 * K), B)
            w.plate(c + (-f * 66 + g * z * 9 + d * 4) * K, d, W.unit(-f + g * z * 0.5), (12 * K, 5 * K, 24 * K), B)
    e, s = frame(5.0)                                             # a clean pair of boots, and one tomato
    d = W.unit(e * 372 + Y * 292)
    f = W.unit(s - d * (s @ d))
    w.part = "people"
    person(w, d * 490, d, f, A, C, (1.5, 1.2), 0.9)
    c = d * 490 + f * 60
    w.part = "tomato"
    w.plate(c + d * 22, f, d, (5, 5, 44), A)
    for z in (-1, 1):
        w.plate(c + d * 30 + f * z * 12, W.unit(d + f * z * 0.4), f, (12, 5, 22), A)
    w.plate(c + d * 50, f, d, (17, 17, 17), C)


def steam(w):
    for q in (0.5, 2.3, 4.4):                                     # where it gets to the sea
        e, s = frame(q)
        for k in range(4):
            c = e * (392 + 22 * k) + Y * (270 + 44 * k)
            for i in range(7):
                a = math.tau * i / 7 + k
                v = e * math.cos(a) + s * math.sin(a)
                w.part = "steam"
                w.plate(c + v * (22 + 9 * k), W.unit(v + Y * 0.3), np.cross(Y, v), (28, 6, (22 + 9 * k) * 0.78), W.BLUE)


def ship(w, d, f, K, hue, kind):
    s = np.cross(d, f)
    c = d * (rise(d) + 6)
    P = lambda x, y, z: c + (f * x + d * y + s * z) * K
    w.part = "hull"
    for z in (-1, 1):
        for i, b in enumerate((21, 25, 24, 12)):
            t = 0.55 if i == 3 else 0
            w.plate(P(-60 + 40 * i, 15, z * b), W.unit(s * z - d * 0.35 + f * t), W.unit(f - s * z * t), (35 * K, 7, 41 * K), hue)
    w.plate(P(-82, 15, 0), f, s, (35 * K, 7, 36 * K), hue)
    w.part = "deck"
    w.plate(P(-6, 28, 0), d, f, (42 * K, 6, 130 * K), W.BLUE)
    if kind:
        for h in range(2):
            for z in (-1, 1):
                w.plate(P(-38, 45 + 27 * h, z * 15), s, f, (25 * K, 6, (52 - 14 * h) * K), hue if h else W.BLUE)
        w.part = "mast"
        w.plate(P(-38, 112, 0), f, d, (13 * K, 13 * K, 34 * K), C if hue != C else B)
        w.plate(P(24, 66, 0), f, d, (6 * K, 6 * K, 72 * K), W.BLUE)
    else:
        w.part = "mast"
        w.plate(P(-10, 92, 0), s, d, (6 * K, 6 * K, 125 * K), W.BLUE)
        w.part = "sail"
        for h in range(4):
            w.plate(P(14 - 4 * h, 52 + 27 * h, 0), W.unit(s + f * 0.2), d, ((52 - 12 * h) * K, 5, 26 * K), A if hue != A else C)


def ships(w):
    """Come to have a look."""
    m = 0
    for i, v in enumerate(W.fibonacci(30)):
        d = W.unit(X * v[0] + Y * v[1] + Z * v[2])
        if d @ Y > 0.36:
            continue
        x, y = W.tangent_pair(d)
        t = W.unit(Y - d * (Y @ d)) if i % 3 else x
        ship(w, d, t, 1.25 + 0.35 * ((i * 0.618) % 1), (A, C, B)[i % 3], i % 2)
        m += 1


def rise(d):
    return 474 + 9 * math.sin(9 * (d @ X) + 3 * math.sin(3 * (d @ Z))) + 4 * math.sin(15 * (d @ Y))


def sea(w):
    def paint(d, i, h):
        if d @ Y > 0.66:
            return None
        return ("sea", W.BLUE if rise(d) < 476 else A, d @ Y < 0.45 and (3 * i + 5 * h) % 17 == 0, 0)
    ground(w, rise, 28, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    beach(w)
    ships(w)
    cone(w)
    rocks(w)
    smoke(w)
    steam(w)
    sea(w)
    core(w)
    air.fill(w, "palm", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="shell")
    land.first(w, "people", "tomato", "flag", "seal", "rock", "trail", "mast", "sail", "deck", "hull", "throat", "lava", "cinder", "sand", "smoke", "steam", "sea", "core")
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
    "whole": look(eye(0.5, 1020, 380), Y * 330, 106, Y),
    "crater": look(Y * 1010 + X * -170 + Z * 60, Y * 740, 98, X),
    "beach": look(frame(1.15)[0] * 660 + Y * 420, frame(1.05)[0] * 330 + Y * 430, 104, Y),
    "rocks": look(frame(2.6)[0] * 560 + Y * 760, Y * 800, 110, Y),
    "sea": look(dirn(0.3, -0.35) * 700, dirn(1.2, -0.05) * 520, 106, dirn(0.6, -0.2)),
    "far": look(eye(3.7, 1040, 260), Y * 300, 106, Y),
}
PARTS = {"nucleus": "Peaks", "membrane": "Hundredstrokes", "cytoplasm": ("Tropical", "clumps"), "sky": "Everythingup"}
FLORA = [
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GooseBarnacle", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MermaidCup", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("CoconutCrab", "Mass", 4), ("Mola", "Time", 2), ("Enhydra", "Charge", 4), ("SpinyLobster", "Space", 4), ("Scallop", "Charge", 4))]
HIVES = []
