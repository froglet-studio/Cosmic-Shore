"""A railway laid across a bog on wool and brushwood, sinking a little under the train, and the bog going on for ever on both sides.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "theybuiltitonwool"
SEED = 3892
NAME = "They Built It on Wool"
DESCRIPTION = "They put in stones, and the bog ate them. They put in more stones, and a cart, and it ate the cart. They did this for a year. Then somebody's grandmother asked if they had tried wool. So they laid down branches, and heather on the branches, and ten thousand fleeces on top of that, and then the railway, and it floated. It is still floating. When a train goes over, the whole country goes down a little and comes up again behind it, and the water in the pools goes round in rings. You can feel it a mile off with your hand flat on the ground. The sheep have been told. They look at it differently now."
ORIGIN = {
    "maker": "a bog with no bottom",
    "today": "a railway on a raft",
    "needs": "nobody to stop the train",
}
G0 = 456.0
H = W.frame([0.12, 0.97, 0.20], [0.95, -0.06, -0.31])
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


TRAIN = 1.35                                                      # where the train has got to


def line(q):
    """The railway wanders, to keep to the best of the bog."""
    return 0.15 * math.sin(2 * q + 0.4) + 0.05 * math.sin(5 * q)


def sag(q):
    """It goes down under the train, and there is a wave in front and one behind."""
    a = math.atan2(math.sin(q - TRAIN), math.cos(q - TRAIN))
    return -34 * math.exp(-(a / 0.30) ** 2) + 17 * math.exp(-((abs(a) - 0.62) / 0.17) ** 2)


def rise(d):
    q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
    near = math.exp(-((t - line(q)) / 0.34) ** 2)
    hag = 13 * math.sin(6 * q + 4 * math.sin(3 * t)) * math.sin(9 * t + 1.5 * math.sin(4 * q))
    hill = 74 * smooth(0.95, 1.25, abs(t - 0.06 * math.sin(3 * q)))
    return 514 + near * sag(q) + (1 - near) * hag + hill


def pool(d):
    q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
    if abs(t - line(q)) < 0.20 or abs(t) > 0.98:
        return False
    return math.sin(6 * q + 4 * math.sin(3 * t)) * math.sin(9 * t + 1.5 * math.sin(4 * q)) < -0.46


def bog(w):
    def paint(d, i, h):
        q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
        off = abs(t - line(q))
        if off < 0.088:
            return None
        if pool(d):
            return ("pool", A, 0, 12)
        if abs(t) > 1.05:
            return ("hill", B, i % 3 == 0, 0)
        return ("bog", B if h % 6 == 0 else W.BLUE, i % 4 == 0, 0)
    ground(w, rise, 42, paint)


def raft(w):
    """Branches, then wool, then sleepers, then rails, and you can see all of it at the edge."""
    n = 132
    for i in range(n):
        q = math.tau * i / n
        d = dirn(q, line(q))
        r = 520 + sag(q)
        a = W.unit(dirn(q + 0.02, line(q + 0.02)) * (520 + sag(q + 0.02)) - dirn(q - 0.02, line(q - 0.02)) * (520 + sag(q - 0.02)))
        s = W.unit(np.cross(d, a))
        u = np.cross(a, s)
        L = math.tau * r / n
        w.part = "branch"
        for j in range(3):
            w.plate(d * (r - 15) + a * L * (j - 1) / 3, u, W.unit(s + a * 0.16 * math.sin(3 * i + 2 * j)), (6, 6, 128 + 16 * math.sin(2 * i + j)), B)
        w.part = "wool"                                           # it comes out at the sides
        for z in (-1, 0, 1):
            w.plate(d * r + s * z * 33, W.unit(u + s * z * 0.2), a, (31, 15 + 3 * math.sin(i * 2.1 + z), L * 0.93), C if z else W.BLUE)
        w.part = "sleeper"
        w.plate(d * (r + 14), u, s, (15, 7, 74), W.BLUE if i % 2 else B)
        w.part = "rail"
        for z in (-1, 1):
            w.plate(d * (r + 23) + s * z * 23, u, a, (6, 8, L * 0.98), A)


def on(q, up):
    d = dirn(q, line(q))
    r = 520 + sag(q) + up
    a = W.unit(dirn(q + 0.02, line(q + 0.02)) * (520 + sag(q + 0.02)) - dirn(q - 0.02, line(q - 0.02)) * (520 + sag(q - 0.02)))
    s = W.unit(np.cross(d, a))
    return d * r, np.cross(a, s), a, s


def train(w):
    c, u, f, s = on(TRAIN + 0.20, 28)                             # the engine
    w.part = "engine"
    for k in range(5):
        for j in range(8):
            e = s * math.cos(math.tau * j / 8) + u * math.sin(math.tau * j / 8)
            w.plate(c + u * 50 + f * (k * 21 - 18) + e * 26, e, f, (20, 6, 20), C if k % 4 else W.BLUE)
    w.plate(c + u * 50 + f * 78, f, u, (40, 7, 40), W.BLUE)
    w.plate(c + u * 94 + f * 54, f, u, (17, 17, 36), C)
    w.plate(c + u * 90 + f * 10, f, u, (20, 20, 24), A)
    for z in (-1, 1):
        w.plate(c + u * 58 - f * 52 + s * z * 30, s, f, (62, 6, 46), C)
        for j in range(3):
            w.plate(c + u * 16 + f * (j * 36 - 40) + s * z * 27, s, W.unit(f + u), (25, 6, 25), W.BLUE)
    w.plate(c + u * 96 - f * 52, u, f, (76, 6, 60), W.BLUE)
    for k in range(4):                                            # four coaches
        c, u, f, s = on(TRAIN + 0.045 - 0.165 * k, 28)
        w.part = "coach"
        hue = (B, C)[k % 2]
        for z in (-1, 1):
            w.plate(c + u * 29 + s * z * 30, s, f, (30, 6, 78), hue)
            w.plate(c + u * 79 + s * z * 30, s, f, (14, 6, 78), hue)
            for j in range(3):
                w.plate(c + u * 58 + s * z * 30 + f * (j - 1) * 27, s, f, (24, 5, 18), A)
        w.plate(c + u * 91, u, f, (66, 7, 82), W.BLUE)
        for y in (-1, 1):
            w.plate(c + u * 52 + f * y * 41, f, s, (68, 6, 50), hue)
    c, u, f, s = on(TRAIN + 0.24, 170)
    for k in range(11):                                           # and the steam, which goes off sideways
        p = c - f * (34 * k) + u * (30 * math.sqrt(k) * 1.6) + s * (4 * k)
        R = 17 + 3.6 * k
        w.part = "steam"
        for j in range(5):
            e = s * math.cos(math.tau * j / 5 + k) + u * math.sin(math.tau * j / 5 + k)
            w.plate(p + e * R, W.unit(e + f * 0.3), f, (R * 1.25, 7, R * 1.15), W.BLUE if j % 2 else A)


def sheep(w):
    """They have all stopped to look."""
    done = 0
    for i in range(200):
        q, t = 2.39996 * i, line(2.39996 * i) + (0.27 + 0.45 * ((i * 0.618) % 1)) * (1 if i % 2 else -1)
        d = dirn(q, t)
        if pool(d) or done >= 30:
            continue
        done += 1
        c, u, f, s = set_up(d, rise(d) + 5, dirn(TRAIN, line(TRAIN)) - d)
        w.part = "sheep"
        w.plate(c + u * 46, u, f, (48, 40, 70), C if done % 4 else W.BLUE)
        w.plate(c + u * 64 + f * 48, f, u, (24, 22, 30), B)
        for z in (-1, 1):
            w.plate(c + s * z * 15 + u * 12, s, u, (10, 38, 23), B)


def rings(w):
    """Rings in the pools, and pieces that they cut and stood up to dry."""
    for i in range(400):
        q, t = 2.39996 * i, 0.9 * math.sin(2.3 * i)
        d = dirn(q, t)
        if not pool(d) or min([9] + [np.linalg.norm(d - x) for x in w.__dict__.setdefault("ringed", [])]) < 0.30:
            continue
        w.ringed.append(d)
        x, y = W.tangent_pair(d)
        w.part = "ring"
        for R, n in ((17, 6), (36, 10)):
            for j in range(n):
                a = math.tau * j / n
                w.plate(d * (rise(d) + 4) + (x * math.cos(a) + y * math.sin(a)) * R, d, y * math.cos(a) - x * math.sin(a), (6, 5, math.tau * R / n * 0.8), W.BLUE)
    for k, (q, side) in enumerate(((0.1, 1), (2.5, -1), (3.3, 1), (4.1, -1), (5.2, 1))):
        t = line(q) + side * 0.30
        for j in range(12):
            d = dirn(q + 0.075 * (j % 4), t + side * 0.075 * (j // 4))
            c, u, f, s = set_up(d, rise(d) + 5, frame(q)[1])
            w.part = "peat"
            for z in (-1, 1):
                w.plate(c + s * z * 9 + u * 20, W.unit(s * z + u * 0.35), W.unit(u - s * z * 0.35), (20, 7, 42), B)
        d = dirn(q - 0.10, t)
        c, u, f, s = set_up(d, rise(d) + 6, dirn(TRAIN, line(TRAIN)) - d)
        w.part = "people"
        person(w, c, u, f, (C, A)[k % 2], B, (0.2, 2.6), 0.9)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    train(w)
    raft(w)
    sheep(w)
    rings(w)
    bog(w)
    core(w)
    air.fill(w, "sheep", "train", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="lamp")
    land.first(w, "people", "engine", "coach", "rail", "sleeper", "sheep", "peat", "steam", "wool", "branch", "ring", "pool", "bog", "hill", "core")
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
    "whole": look(eye(TRAIN + 0.45, 930, 420), Y * 40, 106, Y),
    "train": look(dirn(TRAIN + 0.62, 0.42) * 700, dirn(TRAIN + 0.05, line(TRAIN)) * 560, 100, dirn(TRAIN + 0.3, 0.2)),
    "line": look(dirn(TRAIN + 0.85, line(TRAIN + 0.85)) * 640, dirn(TRAIN + 0.15, line(TRAIN + 0.1)) * 550, 104, dirn(TRAIN + 0.5, 0)),
    "edge": look(dirn(3.05, line(3.0) + 0.34) * 640, dirn(2.70, line(2.70)) * 520, 98, dirn(2.9, 0.1)),
    "bog": look(dirn(4.6, 0.95) * 760, dirn(4.2, 0.1) * 520, 106, dirn(4.4, 0.6)),
    "sheep": look(dirn(0.55, line(0.55) - 0.75) * 690, dirn(1.05, line(1.05) - 0.12) * 545, 100, dirn(0.8, -0.3)),
}
PARTS = {"nucleus": "Railway", "membrane": "Cloudrepairs", "cytoplasm": ("Trainset", "layers"), "sky": "Nighttrain"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Dahlia", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Maidenhair", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Buceros", "Charge", 4), ("Casuarius", "Time", 2), ("Basilisk", "Mass", 4), ("Gazelle", "Space", 4), ("Lycosa", "Mass", 4))]
HIVES = []
