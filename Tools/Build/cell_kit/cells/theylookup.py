"""A great wheel of water jars lifting a river up to a stone channel in the sky, groaning all night.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theylookup"
SEED = 3941
NAME = "You Can Hear It Groaning From the Next Town"
DESCRIPTION = "It is as tall as a church and it is made of trees, and it has not got a motor. The river pushes it, and it picks some river up, and it carries it right up to the top and tips it out into a stone ditch on legs, and the ditch goes off over the roofs to somebody's lemons. It spills quite a lot. There are seventeen of them in this town and they all make a noise, like cows that are sad about something, and it never stops, not even at night. People who go away cannot sleep. They have to come back. All the boys climb on, and hold tight to a spoke, and go up and up, and at the very top they jump. Every wheel has got a name. This one is called the big one. The other one is called the other big one, and they do not speak."
ORIGIN = {
    "maker": "a river that would not come upstairs",
    "today": "a very big bucket with a lot of friends",
    "needs": "some lemons",
}
G0 = 456.0
H = W.frame([0.12, 0.97, 0.22], [0.96, -0.17, 0.22])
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


WHEELS = [(0.45, 1, 218), (1.72, -1, 196), (2.95, 1, 226), (4.15, -1, 200), (5.35, 1, 212)]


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


def bend(q):
    """Where the middle of the river is."""
    return 0.13 * math.sin(2 * q + 0.6)


def noria(w, q, side, R, k):
    """All trees, and no motor."""
    u, f = frame(q)
    s = Y * side
    c = dirn(q, bend(q)) * (478 + R)
    hue = (C, A, C, B, C)[k]
    n = 32
    for j in range(n):
        a = math.tau * j / n
        e = u * math.cos(a) + f * math.sin(a)
        t = -u * math.sin(a) + f * math.cos(a)
        for z in (-1, 1):
            w.part = "rim"
            w.plate(c + e * R + s * z * 27, e, t, (13, 11, math.tau * R / n * 0.96), hue)
            if j % 2 == 0:
                w.plate(c + e * (R - 46) + s * z * 27, e, t, (10, 9, math.tau * (R - 46) / n * 1.7), W.BLUE)
        w.part = "jar"
        w.plate(c + e * (R - 19), W.unit(e + t * 0.5), s, (24, 20, 40), A if j % 2 else B)
        w.part = "paddle"
        w.plate(c + e * (R + 21), t, s, (26, 6, 52), W.BLUE)
        if j % 2 == 0:                                            # spokes that miss the middle on purpose
            for z in (-1, 1):
                p = c + t * 24 * z + s * z * 27
                b = c + e * (R - 54) + s * z * 27
                w.part = "spoke"
                w.plate((p + e * 20 + b) / 2, s, W.unit(b - p - e * 20), (9, 9, np.linalg.norm(b - p - e * 20) * 0.95), hue if j % 4 else W.BLUE)
    for j in range(8):
        e = u * math.cos(math.tau * j / 8) + f * math.sin(math.tau * j / 8)
        w.part = "axle"
        w.plate(c + e * 13, e, s, (10, 9, 150), W.BLUE)
    for z in (-1, 1):                                             # a stone triangle for it to sit in
        for x in (-1, 1):
            for h in range(5):
                q0 = (h + 0.5) / 5
                w.part = "stone"
                w.plate(c + s * z * 66 - u * (R - 8) * (1 - q0) + f * x * 128 * (1 - q0), s, W.unit(u * (R - 8) - f * x * 128), (38, 24, math.hypot(R, 128) / 5 * 0.9), B if h % 2 else W.BLUE)
    for i, a in enumerate((0.9, 1.35)):                           # at the very top they jump
        e = u * math.cos(a) + f * math.sin(a)
        w.part = "people"
        person(w, c + e * (R + 36) + s * (20 - 40 * i), W.unit(e + u), f, (C, B)[i], W.BLUE, (2.9, 2.6), 0.62)
    e = W.unit(u + f * 0.95)
    person(w, c + e * (R + 118), W.unit(f - u * 0.2), s, A, W.BLUE, (2.4, 2.4), 0.62)
    for i in range(7):                                            # it spills quite a lot
        a = -0.7 + 0.2 * i
        e = u * math.cos(a) + f * math.sin(a)
        w.part = "drip"
        w.plate(c + e * (R - 42) - u * (26 + 17 * (i % 3)) + s * 7 * (i % 3 - 1), f, u, (7, 7, 30), A)


def ditch(w):
    """On legs, over the roofs, to somebody's lemons."""
    for k, (q0, side, R) in enumerate(WHEELS):
        top = 478 + 2 * R - 34
        way = 1
        span = 0.86
        n = 13
        for i in range(n):
            q = q0 + way * (0.03 + span * i / n)
            lat = lambda v: bend(q0) + side * (0.115 + 0.19 * smooth(0, 1, (v - q0) / span))
            r = top - 60 * i / n
            a, b = dirn(q, lat(q)) * r, dirn(q + way * span / n, lat(q + way * span / n)) * (r - 60 / n)
            d = W.unit(a + b)
            v = W.unit(b - a)
            g = W.unit(np.cross(d, v))
            m = (a + b) / 2
            L = np.linalg.norm(b - a)
            w.part = "channel"
            w.plate(m, d, v, (44, 9, L * 0.96), A)
            for z in (-1, 1):
                w.plate(m + g * z * 27 + d * 10, g, v, (30, 9, L * 0.96), C)
            base = rise(d) + 6
            H = np.linalg.norm(m) - 10 - base
            w.part = "arch"
            for h in range(5):                                    # a leg, and half an arch each way
                w.plate(d * (base + H * 0.82 * (h + 0.5) / 5), v, d, (40, 26, H * 0.82 / 5 * 0.96), W.BLUE if h % 2 else B)
            for z in (-1, 1):
                w.plate(d * (base + H * 0.90) + v * z * L * 0.28, W.unit(-d + v * z * 0.8), g, (H * 0.17, 13, 38), C)
        d = W.unit(b)
        for i in range(4):                                        # and there it is
            w.part = "drip"
            w.plate(d * (np.linalg.norm(b) - 20 - 40 * i) + v * 16, v, d, (26, 9, 37), A)


def town(w):
    for i in range(46):
        q = math.tau * (i // 2 + 0.25 * (i % 2)) / 23
        z = 1 if i % 2 else -1
        for row in range(2):
            lat = bend(q) + z * (0.42 + 0.23 * row + 0.03 * math.sin(3 * i))
            d = dirn(q + 0.06 * row, lat)
            if (i + 3 * row) % 7 == 0:
                round_tree(w, d * (rise(d) + 6), d, 0.72, C if i % 2 else A)      # lemons
                continue
            f = W.unit(frame(q)[1] - d * (frame(q)[1] @ d))
            s = np.cross(d, f)
            H = 38 + 30 * ((i * 5 + row * 3) % 3)
            c = d * (rise(d) + 5)
            hue = (B, W.BLUE, C, A, C)[(i + 2 * row) % 5]
            for x in (-1, 1):
                w.part = "house"
                w.plate(c + s * x * 36 + d * H / 2, s, f, (H, 9, 78), hue)
                w.plate(c + f * x * 35 + d * H / 2, f, s, (H, 9, 60), W.BLUE if hue != W.BLUE else B)
            w.part = "roof"
            w.plate(c + d * (H + 6), d, f, (86, 8, 86), W.BLUE if hue != W.BLUE else B)
            if (i + row) % 4 == 1:                                # she cannot sleep anywhere else
                w.part = "people"
                person(w, c + d * (H + 11), d, f, (A, C)[row], W.BLUE, (0.6, 0.6), 0.72)
            elif (i + row) % 4 == 2:
                u = c + d * (H + 12)
                w.sow(u, d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])
            if row == 0 and i % 3 == 0:
                e = W.unit(d + f * 0.16)
                w.sow(e * (rise(e) + 2), e, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])


def rise(d):
    q = math.atan2(d @ Z, d @ X)
    a = abs(math.asin(max(-1, min(1, float(d @ Y)))) - bend(q))
    return 464 + 18 * smooth(0.21, 0.27, a) + 5 * math.sin(6 * (d @ X) + 1) * math.sin(5 * (d @ Z)) * smooth(0.4, 0.8, a)


def country(w):
    def paint(d, i, h):
        q = math.atan2(d @ Z, d @ X)
        a = abs(math.asin(max(-1, min(1, float(d @ Y)))) - bend(q))
        if a < 0.22:
            return ("river", A if (2 * i + h) % 5 < 2 else W.BLUE, False, 0)
        if a < 0.29:
            return ("bank", C, False, 0)
        return ("grass", B if (i + h) % 3 == 0 else W.BLUE, a > 0.8 and (i + h) % 4 == 0, 0)
    ground(w, rise, 30, paint)


def wheels(w):
    for k, (q, side, R) in enumerate(WHEELS):
        noria(w, q, side, R, k)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    wheels(w)
    ditch(w)
    town(w)
    country(w)
    core(w)
    air.fill(w, "wheel", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "people", "jar", "rim", "axle", "spoke", "paddle", "stone", "channel", "arch", "drip", "house", "roof", "trunk", "leaf", "river", "bank", "grass", "core")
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
    "whole": look(frame(0.75)[0] * 1040 + Y * 420, frame(0.6)[0] * 260, 106, Y),
    "wheel": look(frame(0.45)[0] * 800 + Y * 380 + frame(0.45)[1] * 160, frame(0.45)[0] * 690, 104, frame(0.45)[0]),
    "river": look(frame(0.02)[0] * 540, frame(0.5)[0] * 640, 106, frame(0.2)[0]),
    "ditch": look(frame(0.62)[0] * 930 + Y * 130, frame(1.25)[0] * 760 + Y * 190, 104, frame(0.9)[0]),
    "roofs": look(frame(1.0)[0] * 640 + Y * 330, frame(1.6)[0] * 660, 106, frame(1.3)[0]),
    "far": look(frame(3.6)[0] * 1040 - Y * 380, frame(3.5)[0] * 260, 106, Y),
}
PARTS = {"nucleus": "Beaverlodge", "membrane": "Moons", "cytoplasm": ("Cartload", "streams"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.45},
    {"species": "MonkeyPuzzle", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Mass", 4), ("Chelodina", "Charge", 4), ("Salamander", "Time", 4), ("Anhinga", "Space", 4), ("Symphysodon", "Time", 4))]
HIVES = []
