"""A stair of pools beside a dam, with a waterfall between each pool and the next and hundreds of big fish jumping up it.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alltheotherway"
SEED = 3923
NAME = "They Are All Going the Other Way"
DESCRIPTION = "Everybody else goes down it. The water goes down, and the leaves, and a hat. They are going up. They were born at the top, in a stream that you could step across, and they went to the sea and got big, and now they want to go home, and it is that way, they can smell it. But somebody has put a dam there. So somebody else had to build them some stairs. Each step is a pool, and out of every pool comes a waterfall, and they have a rest, and go round, and think about it, and then they come up out of the water like a slate and in at the next one. Some of them hit the wall. They do it again. They have not had anything to eat since August. There is a window half way with a lady behind it, who counts them. She is not supposed to cheer."
ORIGIN = {
    "maker": "a dam, and somebody who was sorry about it",
    "today": "a stair for people with no feet",
    "needs": "a smell of home",
}
G0 = 456.0
H = W.frame([-0.20, 0.96, 0.18], [0.96, 0.23, -0.15])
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


TURNS, N = 1.72, 30
START = 0.4


def step(i):
    """Where a pool is: round and round, and up."""
    t = i / (N - 1)
    q = START + math.tau * TURNS * t
    r = 640 + 40 * math.sin(math.pi * t)
    y = -390 + 860 * t
    return q, r, y


def fish(w, c, f, u, K, hue):
    """A big one, with its mouth shut and its mind made up."""
    f = W.unit(f)
    s = W.unit(np.cross(u, f))
    u = np.cross(f, s)
    w.part = "fish"
    for x, r in ((44, 9), (22, 17), (-6, 19), (-34, 13)):
        for j in range(6):
            a = math.tau * (j + 0.5) / 6
            e = s * math.cos(a) * 0.62 + u * math.sin(a)
            n = W.unit(s * math.cos(a) + u * math.sin(a) * 0.62)
            bend = u * (-0.006 * x * x) * K
            w.plate(c + (f * x + e * r) * K + bend, n, f, (r * 0.98 * K, 5 * K, 27 * K), W.BLUE if j in (4, 3) else hue)
    b = u * (-0.006 * 3400) * K
    for z in (-1, 1):
        w.plate(c + (-f * 62 + u * z * 13) * K + b, s, W.unit(-f + u * z * 0.9), (17 * K, 4 * K, 32 * K), hue)
    w.plate(c + (u * 27 - f * 4) * K, s, W.unit(u - f * 0.6), (22 * K, 4 * K, 22 * K), hue)


def stairs(w):
    for i in range(N):
        q, r, y = step(i)
        q2, r2, y2 = step(i + 1) if i < N - 1 else (q + 0.37, r, y)
        e, s = frame(q)
        L = 0.372 * r * 0.92
        c = e * r + Y * y
        w.part = "pool"
        w.plate(c - Y * 34, Y, s, (128, 10, L * 0.97), W.BLUE)      # the floor
        for z in (-1, 1):
            w.plate(c + e * z * 66 - Y * 4, e, s, (62, 10, L * 1.0), C if z > 0 else W.BLUE)
        w.part = "water"
        for j in range(3):
            w.plate(c + s * (j - 1) * L / 3 + Y * (8 + 3 * math.sin(2 * i + 2 * j)), W.unit(Y + s * 0.10 * math.sin(3 * j + i)), s, (112, 7, L / 3 * 0.92), A)
        g, h = frame((q + q2) / 2)
        top = g * (r + r2) / 2 + Y * (y2 + 7)
        w.part = "fall"                                           # and this is what they have to get up
        for j in range(4):
            w.plate(top + g * (j * 27 - 40) - Y * 14 - h * 7, h, Y, (21, 6, 34), A if j % 2 else W.BLUE)
        w.part = "lip"
        for z in (-1, 1):
            w.plate(top + g * z * 60 - Y * 9, h, Y, (13, 13, 66), B)
        if i % 3 == 0:
            w.sow(c + e * 73 + Y * 12, e, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
            w.sow(c - Y * 41, -Y, (W.BED, W.CLIMB, W.LEDGE)[(i // 3 + 1) % 3])
        if i < N - 1:
            v = h * (math.cos(0.75)) + Y * math.sin(0.75)
            fish(w, top + Y * 112 - h * 24 + g * 24 * math.sin(2.4 * i), v, -h * math.sin(0.75) + Y * math.cos(0.75), 2.0, (C, B, C)[i % 3])
            if i % 2:
                fish(w, c + Y * 21 - s * 12 + e * 26 * math.cos(3 * i), s, Y, 0.72, (B, C)[i % 4 == 1])
        if i % 4 == 2:                                            # what it is all standing on
            w.part = "pillar"
            low = math.sqrt(max(0, 480 ** 2 - (r * 0.70) ** 2)) * (1 if y > 0 else -1)
            a, b = c - Y * 44 if y > low else c - Y * 44, e * r * 0.66 + Y * low
            for z in (-1, 1):
                w.plate((a + b) / 2 + s * z * 42, s, W.unit(b - a), (18, 18, np.linalg.norm(b - a) * 0.96), B)


def dam(w):
    """At the top of it all. It was put up in one summer, and the fish were not asked."""
    q, r, y = step(N - 1)
    n = 15
    for i in range(n):
        a = q + 0.35 + 0.085 * (i + 0.5)
        e, s = frame(a)
        for h in range(7):
            w.part = "dam"
            lean = 0.18 * h * 22
            w.plate(e * (610 - lean) + Y * (y - 265 + 47 * h), W.unit(e + Y * 0.25), s, (45, 15, 0.085 * 610 * 0.97), A if i in (4, 5, 9, 10) else W.BLUE if h % 2 else B)
        w.part = "road"
        w.plate(e * 565 + Y * (y + 60), Y, s, (58, 10, 0.085 * 565 * 0.97), C)
        if i in (4, 5, 9, 10):
            for h in range(4):
                w.part = "fall"
                w.plate(e * (640 + 16 * h) + Y * (y - 262 - 38 * h), W.unit(e + Y * 0.6), s, (36, 8, 44), W.BLUE if h % 2 else A)
    for i in range(3):
        a = q + 0.35 + 0.085 * (2 + 5.2 * i)
        e, s = frame(a)
        w.part = "tower"
        block(w, e * 560 + Y * (y + 66), Y, e, (52, 56, 46), B)
    for j in range(5):                                            # the lake
        R = 505 - 88 * j
        m = max(5, round(math.tau * R / 86))
        for i in range(m):
            a = math.tau * (i + 0.5 * (j % 2)) / m
            e, s = frame(a)
            w.part = "lake"
            w.plate(e * R * 0.94 + Y * (y + 24), Y, s, (76, 8, math.tau * R * 0.94 / m * 0.95), A if (i + j) % 3 == 0 else W.BLUE)


def counting(w):
    """She is not supposed to cheer."""
    q, r, y = step(13)
    e, s = frame(q)
    c = e * (r + 104) + Y * (y - 20)
    w.part = "booth"
    w.plate(c - Y * 34, Y, s, (74, 9, 96), B)
    w.plate(c + Y * 92, Y, s, (84, 9, 106), B)
    w.plate(c + e * 36 + Y * 28, e, s, (116, 8, 96), W.BLUE)
    for z in (-1, 1):
        w.plate(c + s * z * 48 + Y * 28, s, e, (116, 8, 70), C)
    w.part = "people"
    person(w, c - Y * 28, Y, -e, C, A, (2.7, 2.7), 0.95)


def rise(d):
    return 470 + 9 * math.sin(7 * (d @ Y) + 2 * math.sin(3 * math.atan2(d @ Z, d @ X)))


def river(w):
    ground(w, rise, 28, lambda d, i, h: ("river", B if rise(d) > 475 else W.BLUE, (i + 2 * h) % 6 == 0, 0), Y)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    stairs(w)
    dam(w)
    counting(w)
    river(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="boat")
    land.first(w, "people", "fish", "booth", "lip", "fall", "pool", "water", "tower", "road", "dam", "lake", "pillar", "river", "core")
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
    "whole": look(eye(START + 1.2, 1060, 260), Y * 40, 104, Y),
    "up": look(frame(step(6)[0] - 0.35)[0] * 830 + Y * (step(6)[2] + 170), frame(step(9)[0])[0] * 655 + Y * (step(9)[2] + 40), 100, Y),
    "jump": look(frame(step(16)[0] - 0.1)[0] * 930 + Y * (step(16)[2] + 120), frame(step(17)[0])[0] * 650 + Y * (step(17)[2] + 30), 98, Y),
    "dam": look(frame(step(N - 1)[0] + 1.0)[0] * 1040 + Y * 420, frame(step(N - 1)[0] + 1.0)[0] * 560 + Y * 380, 102, Y),
    "under": look(frame(step(20)[0])[0] * 720 + Y * (step(12)[2] + 110), frame(step(23)[0])[0] * 650 + Y * (step(22)[2]), 106, Y),
    "far": look(eye(START + 4.4, 1020, -380), Y * 40, 104, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Shoal", "cytoplasm": ("Backflip", "streams"), "sky": "Highboard"}
FLORA = [
    {"species": "Calla", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "WaterNet", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Liverwort", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Gharial", "Space", 2), ("Spoonbill", "Mass", 3), ("Manatee", "Charge", 2), ("Dytiscus", "Time", 4), ("Anhinga", "Charge", 4))]
HIVES = []
