"""A beach where the sea sorts the stones by size, with sheds on it and a winch.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "shingle"
SEED = 3958
NAME = "The Small Ones Are at That End"
DESCRIPTION = "A long bank of shingle thrown up in steps by storms, with fishing boats winched up it and black sheds."
ORIGIN = {
    "maker": "a storm, and then another storm",
    "today": "the longest pavement anybody has ever sorted",
    "needs": "a bigger bucket",
}
G0 = 456.0
H = W.frame([0.14, 0.97, -0.18], [0.96, -0.12, -0.24])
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

TIDE = -0.16


def rise(d):
    """Four steps, and every one was a different bad night."""
    a = math.asin(max(-1, min(1, float(d @ Y))))
    q = math.atan2(d @ Z, d @ X)
    t = a - TIDE - 0.03 * math.sin(3 * q)
    if t < 0:
        return 468 + 3 * math.sin(20 * a + 3 * q)
    h = 0.0
    for k in range(4):
        h += (26 + 5 * k) * smooth(0.10 * k, 0.10 * k + 0.055, t)
    return 468 + h - 40 * smooth(0.52, 0.85, t)


def size(q):
    """Peas at this end. It goes up gradually. Potatoes at that end."""
    return 0.40 + 1.25 * ((q % math.tau) / math.tau)


def stones(w):
    pts = 0
    for r in range(11):
        a0 = TIDE + 0.03 + 0.044 * r
        q = 0.10 + 0.05 * (r % 3)
        while q < math.tau - 0.12:
            K = size(q)
            a = a0 + 0.03 * math.sin(3 * q)
            d = dirn(q + 0.01 * math.sin(7 * r + 3 * q), a)
            R = 25 * K
            jog = math.sin(12.9 * q + 7 * r)
            f = W.unit(frame(q)[1] + Y * 0.5 * jog)
            f = W.unit(f - d * (f @ d))
            if (r + int(q * 40)) % 3 == 0 or K > 0.8:
                w.part = "stone"
                w.plate(d * (rise(d) + 13 + 8 * K), W.unit(d + frame(q)[1] * 0.18 * jog), f, (R * 1.25, 15 * K, R * 1.65), (C, B, W.BLUE, A, C, W.BLUE)[int(abs(jog) * 17 + r) % 6])
            q += (1.95 * R + 5) / (rise(d) * math.cos(a))


def boats(w):
    """There is no harbour, so they have to be pulled up, every single time."""
    for k in range(8):
        q = 0.55 + 0.745 * k
        a = TIDE + 0.24 + 0.03 * math.sin(3 * q)
        d = dirn(q, a)
        v = W.unit(-Y - d * (-Y @ d))
        v = W.unit(v + d * 0.10)
        u = W.unit(d - v * (d @ v))
        s = np.cross(u, v)
        c = d * (rise(d) + 38)
        hue = (C, A, B)[k % 3]
        for i in range(8):
            wide = (18, 27, 33, 35, 34, 30, 22, 9)[i]
            w.part = "boat"
            for z in (-1, 1):
                for h in range(2):
                    w.plate(c + v * (-91 + 26 * i) + s * z * (wide * (0.68 + 0.32 * h)) + u * (-10 + 22 * h), W.unit(s * z - u * (1.0 - 0.75 * h)), v, (24, 7, 25), hue if h else W.BLUE)
        w.part = "cabin"
        for z in (-1, 1):
            w.plate(c - v * 34 + s * z * 17 + u * 40, s, v, (40, 7, 42), W.BLUE)
        w.plate(c - v * 34 + u * 63, u, v, (44, 7, 52), hue)
        w.plate(c + v * 24 + u * 62, s, u, (7, 7, 84), W.BLUE)
        w.part = "flag"
        w.plate(c + v * 24 + u * 112 + s * 17, v, s, (17, 5, 30), C if hue != C else A)
        e = dirn(q, TIDE + 0.47)                                  # the winch, and the one who is winding it
        g = W.unit(e * (rise(e) + 26) - c)
        for i in range(4):
            w.part = "rope"
            L = np.linalg.norm(e * (rise(e) + 26) - c) - 118
            w.plate(c + g * (106 + L * (i + 0.5) / 4) + u * 8, s, g, (5, 5, L / 4 * 0.9), C if hue != C else A)
        x = np.cross(e, frame(q)[1])
        for i in range(6):
            o = W.unit(e * math.cos(math.tau * i / 6) + W.unit(np.cross(frame(q)[1], e)) * math.sin(math.tau * i / 6))
            w.part = "winch"
            w.plate(e * (rise(e) + 30) + o * 18, o, frame(q)[1], (17, 6, 48), B if i % 2 else W.BLUE)
        p = W.unit(e + frame(q)[1] * 0.11)
        w.part = "people"
        person(w, p * (rise(p) + 4), p, W.unit(-frame(q)[1] - p * (-frame(q)[1] @ p)), (B, C, A)[k % 3], W.BLUE, (1.3, 1.5), 0.9)


def sheds(w):
    """They are black, and tall, and there is only net in them."""
    for i in range(17):
        q = 0.32 + math.tau * i / 17
        for row in range(2):
            if row and i % 2:
                continue
            d = dirn(q + 0.05 * row, TIDE + 0.70 + 0.20 * row)
            f = W.unit(-Y - d * (-Y @ d))
            s = np.cross(d, f)
            H = 100 + 28 * ((i * 5 + row) % 3)
            c = d * (rise(d) + 2)
            hue = (B, W.BLUE, B, C)[(i + row) % 4]
            for z in (-1, 1):
                for h in range(2):
                    w.part = "shed"
                    w.plate(c + s * z * 25 + d * H * (h + 0.5) / 2, s, f, (H / 2 * 0.95, 8, 50), hue)
                    if z > 0 and h == 0:
                        continue
                    w.plate(c + f * z * 27 + d * H * (h + 0.5) / 2, f, s, (H / 2 * 0.95, 8, 42), hue)
                w.part = "roof"
                w.plate(c + s * z * 15 + d * (H + 14), W.unit(d * 0.62 + s * z * 0.8), f, (44, 7, 66), C if hue != C else A)
    for i in range(30):
        d = dirn(2.39996 * i, 0.92 + 0.6 * ((i * 0.618) % 1))
        if i % 2:
            round_tree(w, d * (rise(d) + 2), d, 0.95, (A, B)[i // 2 % 2])
        else:
            w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


def surf(w):
    """And here it comes again, to move them all along one."""
    for k, (a0, H) in enumerate(((TIDE - 0.10, 62), (TIDE - 0.42, 44), (TIDE - 0.78, 30))):
        n = round(math.tau * 480 * math.cos(a0) / 46)
        for i in range(n):
            q = math.tau * i / n
            h = H * (0.62 + 0.38 * math.sin(4 * q + 2 * k))
            if h < 0.36 * H:
                continue
            d = dirn(q, a0 + 0.03 * math.sin(3 * q))
            f = frame(q)[1]
            up = W.unit(Y - d * (Y @ d))
            for g, (y, z, nn) in enumerate(((-32, 0.32, d - up * 0.7), (-7, 0.86, d - up * 0.35), (15, 0.98, d + up * 0.7), (28, 0.62, up - d * 0.2))):
                if g == 3 and k:
                    continue
                w.part = "wave"
                w.plate(d * (468 + h * z) + up * y, W.unit(nn), f, (29 * (0.5 + 0.5 * h / 62), 8, 43 * math.cos(a0) / math.cos(a0)), W.BLUE if g == 3 else A)


def coast(w):
    def paint(d, i, h):
        a = math.asin(max(-1, min(1, float(d @ Y))))
        if a < TIDE - 0.02:
            return ("sea", B if (i + 2 * h) % 4 == 0 else W.BLUE, a < -1.05 and (i + h) % 3 == 0, 0)
        if a < TIDE + 0.55:
            return ("bank", W.BLUE, False, 0)
        return ("grass", (B, W.BLUE, C)[(i // 3 + h) % 3], False, 0)
    ground(w, rise, 34, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boats(w)
    sheds(w)
    stones(w)
    surf(w)
    coast(w)
    core(w)
    air.fill(w, "gulls", "fence", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "flag", "winch", "rope", "cabin", "boat", "shed", "roof", "trunk", "leaf", "stone", "wave", "sea", "bank", "grass", "core")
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
    "whole": look(dirn(1.0, 0.10) * 1060, dirn(1.0, 0.05) * 300, 106, Y),
    "boat": look(dirn(0.90, -0.12) * 660, dirn(0.55, 0.12) * 540, 104, dirn(0.7, 0.1)),
    "big": look(dirn(5.55, 0.0) * 610, dirn(6.1, 0.08) * 520, 108, dirn(5.8, 0)),
    "small": look(dirn(0.02, 0.05) * 570, dirn(0.55, 0.05) * 520, 108, dirn(0.2, 0)),
    "wave": look(dirn(2.4, -0.42) * 560, dirn(3.0, -0.10) * 540, 110, dirn(2.7, -0.2)),
    "far": look(dirn(3.8, -0.35) * 1070, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Bakes", "membrane": "Captainsbeard", "cytoplasm": ("Splashing", "layers"), "sky": "Apointtomake"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
    {"species": "Bladderwrack", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("BoxJelly", "Space", 4), ("BlanketOctopus", "Charge", 4), ("Hapalochlaena", "Mass", 4), ("SandDollar", "Time", 4), ("Puffin", "Charge", 4))]
HIVES = []
