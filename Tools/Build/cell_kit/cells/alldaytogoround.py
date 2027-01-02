"""Round fields in a desert, each one drawn by a long arm of water going round and round a pipe.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "alldaytogoround"
SEED = 3905
NAME = "It Takes All Day to Go Round"
DESCRIPTION = "From up here somebody has dropped a lot of plates. From down there it is a field, and it takes twenty minutes to walk across. There is a pipe in the middle that goes down to some rain from the last ice age, and a long arm on wheels, and the arm goes round the pipe and lets the rain out. It takes a day and a night. Just behind it everything is dark and dripping, and just in front of it everything is hoping. Where the arm stops there is a line. On this side of the line is wheat, up to your chest, and one step further there is a lizard. A boy called Idris is paid to walk with it. He has been round nine hundred times and is no nearer to anything."
ORIGIN = {
    "maker": "old rain, and a very long pipe",
    "today": "a clock with one hand that grows wheat",
    "needs": "somebody to walk with it",
}
G0 = 456.0
H = W.frame([0.10, 0.97, -0.22], [0.95, -0.03, 0.31])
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


PLATES = []                                                       # the middle of each round field, how big, where its arm is
for i_, v_ in enumerate(W.fibonacci(15)):
    PLATES.append((W.unit(X * v_[0] + Y * v_[1] + Z * v_[2]), 0.37 - 0.05 * (i_ % 3), 2.4 * i_))


def nearest(d):
    k = max(range(len(PLATES)), key=lambda j: PLATES[j][1] - math.acos(min(1, d @ PLATES[j][0])))
    return k, math.acos(min(1, d @ PLATES[k][0]))


def rise(d):
    k, a = nearest(d)
    out = smooth(0.0, 0.10, a - PLATES[k][1])
    return 480 + out * (24 + 17 * math.sin(16 * (d @ Y) + 5 * math.sin(4 * math.atan2(d @ Z, d @ X))))


def desert(w):
    def paint(d, i, h):
        k, a = nearest(d)
        if a < PLATES[k][1] + 0.012:
            return None
        crest = math.sin(16 * (d @ Y) + 5 * math.sin(4 * math.atan2(d @ Z, d @ X)))
        return ("sand", C if crest > 0.66 else W.BLUE, i % 7 == 0, 0)
    ground(w, rise, 52, paint)


def fields(w):
    for k, (u, R, arm) in enumerate(PLATES):
        x, y = W.tangent_pair(u)
        hue = (A, B, A, B, B)[k % 5]
        rows = 9
        for h in range(rows):
            a = R * (h + 0.55) / rows
            n = max(6, round(math.tau * math.sin(a) * 484 / 40))
            for i in range(n):
                q = math.tau * (i + 0.5 * (h % 2)) / n
                behind = ((arm - q) % math.tau) / math.tau        # 0 just after the water, 1 just before it
                e = x * math.cos(q) + y * math.sin(q)
                d = u * math.cos(a) + e * math.sin(a)
                s = y * math.cos(q) - x * math.sin(q)
                tall = 9 + 15 * (1 - behind)
                w.part = "wheat"
                w.plate(d * (478 + tall / 2), W.unit(d + s * 0.10), s, (R / rows * 484 * 0.93, tall, math.tau * math.sin(a) * 484 / n * 0.93), hue if behind < 0.40 and (h % 3 < 2) else W.BLUE)
                if (i + h) % 7 == 0:
                    w.sow(d * (486 + tall), d, (W.BED, W.CLIMB, W.LEDGE)[(i + h) // 7 % 3])


def arms(w):
    for k, (u, R, arm) in enumerate(PLATES):
        x, y = W.tangent_pair(u)
        e = x * math.cos(arm) + y * math.sin(arm)
        s = y * math.cos(arm) - x * math.sin(arm)
        hue = (B, C, B, B, C)[k % 5]
        P = lambda a, up: (u * math.cos(a) + e * math.sin(a)) * (490 + up)
        w.part = "pipe"
        for h in range(3):
            w.plate(u * (497 + 25 * h), e, u, (19, 19, 23), A if h == 1 else hue)
        spans = 4 if R > 0.3 else 3
        for j in range(spans):
            a0, a1 = R * j / spans, R * (j + 1) / spans
            m = 6
            for i in range(m):
                b0, b1 = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m
                bow = lambda b: 60 + 13 * math.sin(math.pi * (b - a0) / (a1 - a0))
                p, q = P(b0, bow(b0)), P(b1, bow(b1))
                t = W.unit(q - p)
                w.part = "arm"
                w.plate((p + q) / 2, W.unit(np.cross(t, s)), t, (9, 9, np.linalg.norm(q - p) * 0.97), hue)
                for z in (-1, 1):                                 # the rods underneath
                    g = lambda b: P(b, bow(b) - 27 * math.sin(math.pi * (b - a0) / (a1 - a0))) + s * z * 13 * math.sin(math.pi * (b - a0) / (a1 - a0))
                    p2, q2 = g(b0), g(b1)
                    t2 = W.unit(q2 - p2)
                    w.plate((p2 + q2) / 2, s, t2, (4, 4, np.linalg.norm(q2 - p2) * 0.92), W.BLUE)
                d = W.unit((p + q) / 2)                           # and the rain comes out here
                w.part = "rain"
                for z in (-1, 0, 1):
                    v = W.unit(-d + s * z * 0.62)
                    for r in (0, 1):
                        w.plate((p + q) / 2 + v * (20 + 24 * r), s if z == 0 else np.cross(v, e), v, (4 + 2 * r, 3, 16), A)
            d = W.unit(P(a1 - 0.006, 0))                          # a leg like an A, with a wheel on each foot
            f = W.unit(e - d * (e @ d))
            for z in (-1, 1):
                v = W.unit(d - s * z * 0.62)
                w.part = "arm"
                w.plate(d * 522 + s * z * 17, f, v, (8, 8, 68), hue)
                c = d * 497 + s * z * 38
                w.part = "wheel"
                for i in range(8):
                    g = math.tau * i / 8
                    o = s * math.cos(g) + d * math.sin(g)
                    w.plate(c + o * 13, o, d * math.cos(g) - s * math.sin(g), (10, 5, 10), W.BLUE if i % 2 else hue)


def others(w):
    u, R, arm = PLATES[4]                                         # Idris, and the lizard
    x, y = W.tangent_pair(u)
    q = arm + 0.22
    d = W.unit(u * math.cos(R + 0.03) + (x * math.cos(q) + y * math.sin(q)) * math.sin(R + 0.03))
    c, u2, f, s = set_up(d, rise(d) + 8, y * math.cos(q) - x * math.sin(q))
    w.part = "people"
    person(w, c, u2, f, B, C, (0.6, -0.5), 0.95)
    for k in range(0, 15, 2):
        u, R, arm = PLATES[k]
        x, y = W.tangent_pair(u)
        q = arm + 2.0 + k
        d = W.unit(u * math.cos(R + 0.07) + (x * math.cos(q) + y * math.sin(q)) * math.sin(R + 0.07))
        c, u2, f, s = set_up(d, rise(d) + 11, u - d)
        w.part = "lizard"
        hue = B if k % 4 else A
        for j in range(5):
            w.plate(c + f * (34 - 23 * j) + s * 9 * math.sin(1.4 * j) + u2 * 5, u2, W.unit(f + s * 0.4 * math.cos(1.4 * j)), ((17, 21, 19, 11, 6)[j], 10, 24), hue)
        for z in (-1, 1):
            for y_ in (18, -14):
                w.plate(c + f * y_ + s * z * 17 + u2 * 3, u2, W.unit(s * z + f * 0.6), (6, 5, 20), hue)
    for k in (1, 6, 11):                                          # a hawk over the line, because that is where lunch is
        u, R, arm = PLATES[k]
        c = u * 800
        x, y = W.tangent_pair(u)
        w.part = "hawk"
        w.plate(c, u, x, (15, 13, 62), C)
        w.plate(c - x * 42, u, x, (30, 5, 28), B)
        for z in (-1, 1):
            for j in range(3):
                w.plate(c + y * z * (22 + 31 * j) + x * (9 - 8 * j) + u * 7 * j, W.unit(u - y * z * 0.2), W.unit(y * z - x * 0.15), (34 - 7 * j, 5, 30), C if j % 2 == 0 else W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    others(w)
    arms(w)
    fields(w)
    desert(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="pot")
    land.first(w, "people", "lizard", "hawk", "pipe", "arm", "wheel", "rain", "wheat", "sand", "core")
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
    "whole": look(eye(0.9, 860, 460), Y * 10, 108, Y),
    "arm": look(PLATES[4][0] * 700 + W.tangent_pair(PLATES[4][0])[0] * 190, PLATES[4][0] * 520, 98, PLATES[4][0]),
    "under": look(W.unit(PLATES[7][0] + (W.tangent_pair(PLATES[7][0])[0] * math.cos(PLATES[7][2]) + W.tangent_pair(PLATES[7][0])[1] * math.sin(PLATES[7][2])) * 0.42) * 545, PLATES[7][0] * 535, 104, PLATES[7][0]),
    "down": look(PLATES[1][0] * 890 + W.tangent_pair(PLATES[1][0])[1] * 130, PLATES[1][0] * 480, 98, W.tangent_pair(PLATES[1][0])[0]),
    "sand": look(W.unit(PLATES[8][0] + PLATES[10][0]) * 590, PLATES[8][0] * 510, 106, PLATES[8][0]),
    "two": look(eye(4.0, 760, -330), eye(4.0, 440, 20), 106, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Mudflat", "cytoplasm": ("Mirage", "streams"), "sky": "Onemorefurrow"}
FLORA = [
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Carrot", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Aeonium", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Artichoke", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Micromys", "Charge", 4), ("Helix", "Space", 4), ("BarnOwl", "Time", 4), ("Weevil", "Charge", 5), ("Saiga", "Mass", 4))]
HIVES = []
