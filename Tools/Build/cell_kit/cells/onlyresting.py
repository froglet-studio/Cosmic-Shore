"""A desert where old aeroplanes are parked in rows when nobody wants them, with their windows covered up and some of their bits gone.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onlyresting"
SEED = 3912
NAME = "They Are Only Resting"
DESCRIPTION = "It never rains here, so they do not go rusty, and the ground is so hard that you can park a jumbo on it. So this is where they come. A pilot flies it in, and pats it, and goes home on the bus. They put silver paper over the windows and tape over the engines, so that nothing makes a nest. And then it waits. There are four hundred, all pointing the same way, in the sun, and it is so quiet that you can hear the tape. Some of them will go back. Somebody will ring up, and off comes the silver paper. And some of them have had their nose taken off, and an engine, and all of the seats, and we do not say anything about that in front of the others."
ORIGIN = {
    "maker": "pilots, one at a time, with the bus fare home",
    "today": "a car park for the sky",
    "needs": "silver paper",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.20], [0.96, -0.26, 0.05])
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


def rise(d):
    return 470 + 9 * math.sin(3 * (d @ X) + 2 * (d @ Z)) + 5 * math.sin(7 * (d @ Y))


def desert(w):
    def paint(d, i, h):
        lane = abs(math.sin(3.0 * math.asin(max(-1, min(1, d @ Y)))))
        if lane < 0.24:
            return ("track", C, False, 0)
        return ("sand", W.BLUE if (i + h) % 3 else B, (i * 2 + h) % 9 == 0, 0)
    ground(w, rise, 30, paint, Y)


def body(w, c, u, f, K, hue, n, nose=True, tail=True, open_=()):
    """The tube, in hoops. A hoop that is missing is a hoop that somebody needed."""
    s = np.cross(u, f)
    R = 27 * K
    for i in range(n):
        if i in open_:
            continue
        x = (i - (n - 1) / 2) * 40 * K
        r = R * (0.62 if tail and i == 0 else 0.86 if tail and i == 1 else 1)
        lift = (R - r) * 0.8
        for j in range(8):
            a = math.tau * (j + 0.5) / 8
            e = s * math.cos(a) + u * math.sin(a)
            w.part = "body"
            w.plate(c + f * x + u * lift + e * r, e, f, (math.tau * r / 8 * 0.98, 6 * K, 38 * K), W.BLUE if j in (5, 6) else hue)
        if i % 2 == 0 and nose:
            for z in (-1, 1):                                     # silver paper over the windows
                w.part = "paper"
                w.plate(c + f * x + u * lift + s * z * (r + 4), s, f, (9 * K, 5, 28 * K), A if hue != A else C)
    if nose:
        x = (n / 2) * 40 * K
        for k, (r, g) in enumerate(((22, 12), (11, 30))):
            for j in range(6):
                a = math.tau * (j + 0.5) / 6
                e = s * math.cos(a) + u * math.sin(a)
                w.part = "body"
                w.plate(c + f * (x + g * K) + e * r * K - u * 3 * K, W.unit(e + f * (0.5 + 0.7 * k)), np.cross(f, e), (22 * K, 6 * K, math.tau * r * K / 6 * 1.05), hue)


def plane(w, c, u, f, K, hue, k):
    s = np.cross(u, f)
    n = 9
    gone = k % 6
    c = c + u * 56 * K
    body(w, c, u, f, K, hue, n, nose=gone != 3, open_=(6,) if gone == 4 else ())
    for z in (-1, 1):
        if gone == 5 and z > 0:                                   # it is only on loan
            continue
        for i in range(4):
            v = W.unit(s * z - f * 0.42 + u * 0.09)
            deep = (74 - 14 * i) * K
            p = c - u * 12 * K + s * z * 26 * K + v * (22 + 40 * i) * K + f * 6 * K
            w.part = "wing"
            w.plate(p, u, v, (deep, 7 * K, 40 * K), W.BLUE if i % 2 else hue)
        for i in range(2):
            if (k + i + z) % 5 == 0:
                continue
            e = c - u * 32 * K + s * z * (72 + 52 * i) * K + f * (12 - 24 * i) * K
            for j in range(6):
                a = math.tau * j / 6
                o = s * math.cos(a) + u * math.sin(a)
                w.part = "engine"
                w.plate(e + o * 13 * K, o, f, (15 * K, 5 * K, 38 * K), hue)
            w.part = "tape"
            w.plate(e + f * 22 * K, f, u, (24 * K, 4, 24 * K), C if hue != C else A)
        x = -(n - 1) / 2 * 40 * K
        w.part = "tail"
        w.plate(c + f * (x - 8 * K) + u * 12 * K + s * z * 42 * K, u, W.unit(s * z - f * 0.5), (34 * K, 6 * K, 62 * K), hue)
        w.part = "wheel"
        w.plate(c - u * 42 * K + s * z * 20 * K - f * 20 * K, s, f, (20 * K, 10 * K, 26 * K), W.BLUE)
    x = -(n - 1) / 2 * 40 * K
    w.part = "tail"
    for h in range(3):
        w.plate(c + f * (x - (4 + 15 * h) * K) + u * (40 + 29 * h) * K, s, W.unit(u - f * 0.5), ((62 - 13 * h) * K, 7 * K, 31 * K), hue if h != 1 else A if hue == B else B if hue == C else C)
    w.part = "wheel"
    w.plate(c + f * 130 * K - u * 41 * K, s, f, (19 * K, 9 * K, 24 * K), W.BLUE)


PARKED = []
for r, (lat, n) in enumerate(((0.0, 6), (0.86, 4), (-0.86, 4))):
    for i in range(n):
        PARKED.append((math.tau * (i + 0.5 * (r % 2)) / n, lat))


def rows(w):
    for k, (q, t) in enumerate(PARKED):
        d = dirn(q, t)
        f = W.unit(np.cross(Y, d) + W.unit(Y - d * (Y @ d)) * 0.55)
        f = W.unit(f - d * (f @ d))
        plane(w, d * (rise(d) + 26), d, f, 1.62 if t == 0 else 1.45, (A, C, B)[k % 3], k)


def arriving(w):
    """One more, with its wheels down, and two that will not be needing the rest of themselves."""
    for q, t, r, K in ((1.55, 0.42, 900, 1.3), (4.2, -0.35, 920, 1.3)):
        d = dirn(q, t)
        f = W.unit(np.cross(Y, d) - d * 0.22)
        u = W.unit(d - f * (d @ f))
        plane(w, d * r, u, f, K, A if q < 1 else C, 1)
    for z in (-1, 1):                                             # the pole ends of the yard are for bits
        for i in range(8):
            a = math.tau * i / 8
            e, s = frame(a)
            d = W.unit(Y * z + e * 0.36)
            p = d * (rise(d) + 66)
            o = W.unit(e - d * (e @ d))
            w.part = "tail"
            for h in range(3):
                w.plate(p + d * 38 * h - o * 8 * h, np.cross(d, o), d, (70 - 13 * h, 8, 36), (A, B, C)[(i + h) % 3])


def busstop(w):
    d = W.unit(Y)
    e, s = frame(0.7)
    p = Y * rise(Y)
    w.part = "bus"
    for z in (-1, 1):
        w.plate(p + s * z * 30 + Y * 44, s, e, (52, 7, 150), A)
        w.plate(p + e * z * 76 + Y * 44, e, s, (52, 7, 54), A)
        for i in range(5):
            w.plate(p + s * z * 36 + e * (28 * i - 56) + Y * 55, s, e, (18, 5, 20), W.BLUE)
    w.plate(p + Y * 74, Y, e, (62, 7, 152), C)
    w.part = "people"
    for i in range(3):
        person(w, p + s * 62 + e * (34 * i - 30) + Y * 12, Y, e, C, B, (0.4, 0.4 + i * 0.7), 0.7)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    busstop(w)
    arriving(w)
    rows(w)
    desert(w)
    core(w)
    air.fill(w, "plane", "fence", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="cloud")
    land.first(w, "people", "bus", "tape", "paper", "engine", "wheel", "tail", "wing", "body", "track", "sand", "core")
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
    "whole": look(eye(0.4, 940, 380), Y * 0, 108, Y),
    "row": look(dirn(PARKED[1][0] - 0.52, 0.30) * 780, dirn(PARKED[1][0] + 0.2, 0.0) * 560, 102, dirn(PARKED[1][0], 0.0)),
    "landing": look(dirn(2.15, 0.55) * 960, dirn(1.55, 0.40) * 870, 96, dirn(1.8, 0.5)),
    "under": look(dirn(PARKED[4][0] + 0.32, -0.10) * 520, dirn(PARKED[4][0], 0.0) * 540, 106, dirn(PARKED[4][0], 0.0)),
    "bits": look(eye(0.2, 420, 760), Y * 500, 104, Y),
    "far": look(eye(3.7, 960, -480), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Balloons", "membrane": "Cactushotel", "cytoplasm": ("Airshow", "streams"), "sky": "Onlyresting"}
FLORA = [
    {"species": "Boojum", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Stapelia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Ceratotherium", "Charge", 2), ("Ostrich", "Time", 2), ("Cordylus", "Space", 4), ("Litocranius", "Mass", 4), ("Solifuge", "Space", 4))]
HIVES = []
