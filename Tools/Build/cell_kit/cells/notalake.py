"""A bog full of cranberries, let under water for a day so that they all come off and float, and herded together with a long yellow rope.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "notalake"
SEED = 3909
NAME = "It Is Not a Lake, It Is Lunch"
DESCRIPTION = "You would think that they grew in water, because of the advertisement. They do not. They grow in a bog, quite low down, and all year long it is dry and nobody comes. Then for one day somebody opens a gate, and lets the river in. A machine goes up and down and tells the bushes that it is over, and the berries let go, and up they come, because there is a bit of air in every one. Millions of them. Then two men put on very long trousers, and walk round the outside with a rope, and pull it in, and it is the reddest thing you ever saw. A pipe is sucking them up at the corner. Bernard has lost a boot. If you drop one it bounces, and that is how they tell a good one."
ORIGIN = {
    "maker": "a bog, and a river with a gate in it",
    "today": "a field that floats up once a year",
    "needs": "long trousers",
}
G0 = 456.0
H = W.frame([0.12, 0.97, -0.20], [0.95, -0.17, -0.26])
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


WATER, DRY = 486.0, 470.0
BOGS = [W.unit(X * v[0] + Y * v[1] + Z * v[2]) for v in W.fibonacci(12)]
PULLED = (0, 2, 4, 5, 7, 9, 10)                                   # where the rope has gone round already


def nearest(d):
    s = sorted(((float(d @ b), k) for k, b in enumerate(BOGS)), reverse=True)
    return s[0][1], s[0][0] - s[1][0], math.acos(min(1.0, s[0][0]))


def heap(d):
    """How far in from the rope: more than nothing is berries. The rope hangs in a bow, tight at the pipe."""
    k, edge, far = nearest(d)
    if k not in PULLED:
        return -1.0
    x, y = W.tangent_pair(BOGS[k])
    a = math.atan2(d @ y, d @ x) - 1.3 * k
    return 0.35 + 0.075 * math.cos(a) - 0.035 * math.cos(3 * a) - far


def rise(d):
    k, edge, far = nearest(d)
    if edge < 0.055:
        return WATER + 24
    return WATER + (13 if heap(d) > 0 else 0)


def bogs(w):
    def paint(d, i, h):
        k, edge, far = nearest(d)
        if edge < 0.055:                                          # the bank, which is where you put your sandwiches
            return ("bank", B, (i + h) % 5 == 0, 0)
        if heap(d) > 0:
            return ("berries", C, False, 0)
        if k in PULLED:
            return ("water", W.BLUE, False, 0)
        return ("water", (C if (3 * i + 5 * h) % 4 == 0 else W.BLUE) if k % 2 else A if (i + h) % 3 == 0 else W.BLUE, False, 0)
    ground(w, rise, 34, paint)


def rope(w):
    """The long yellow rope, which is really a row of floats."""
    for k in PULLED:
        b = BOGS[k]
        x, y = W.tangent_pair(b)
        n = 34
        pts = []
        for i in range(n):
            a = math.tau * i / n
            t = 0.355 + 0.075 * math.cos(a) - 0.035 * math.cos(3 * a)
            a += 1.3 * k
            d = b * math.cos(t) + (x * math.cos(a) + y * math.sin(a)) * math.sin(t)
            pts.append(d * (WATER + 28))
        for i in range(n):
            p, q = pts[i], pts[(i + 1) % n]
            w.part = "rope"
            w.plate((p + q) / 2, W.unit(p), W.unit(q - p), (15, 17, np.linalg.norm(q - p) * 0.92), A)
        for i in (3, 9, 20, 27):                                  # the men in the trousers
            c = pts[i]
            u = W.unit(c)
            w.part = "people"
            person(w, u * (WATER + 14) + W.unit(c - b * (c @ b)) * 34, u, b, (B, A)[i % 2], C, (1.3, 1.1), 1.15)


def bob(w):
    """Berries on top of berries. Big ones, near enough to see that they are round."""
    n = 0
    for k in PULLED:
        b = BOGS[k]
        x, y = W.tangent_pair(b)
        for v in range(26):
            t = 0.31 * math.sqrt((v + 0.5) / 26)
            a = 2.39996 * v + k
            d = W.unit(b * math.cos(t) + (x * math.cos(a) + y * math.sin(a)) * math.sin(t))
            if heap(d) < 0.03:
                continue
            c = d * (WATER + 38 + 6 * (v % 3))
            R = 17 + 5 * (v % 3)
            e, g = W.tangent_pair(d)
            w.part = "berry"
            w.plate(c + d * R * 0.62, d, e, (R * 1.15, 8, R * 1.15), C)
            for j in range(5):
                q = math.tau * j / 5
                o = e * math.cos(q) + g * math.sin(q)
                w.plate(c + o * R * 0.72, o, d, (R * 0.86, 7, R * 1.05), C if (v + j) % 4 else B)


def pipes(w):
    """The pipe sucks them up, over the bank, and drops them in a lorry."""
    for n, k in enumerate(PULLED):
        b = BOGS[k]
        x, y = W.tangent_pair(b)
        a = 1.3 * k
        o = x * math.cos(a) + y * math.sin(a)
        s = np.cross(b, o)
        P = lambda t, r: (b * math.cos(t) + o * math.sin(t)) * r
        path = [P(0.27 + 0.052 * i, WATER + 40 + 265 * math.sin(math.pi * (0.10 + 0.80 * i / 9))) for i in range(10)]
        for i, (p, q) in enumerate(zip(path, path[1:])):
            t = W.unit(q - p)
            f, g = s, np.cross(t, s)
            for j in range(6):
                an = math.tau * j / 6
                e = f * math.cos(an) + g * math.sin(an)
                w.part = "pipe"
                w.plate((p + q) / 2 + e * 25, e, t, (24, 6, np.linalg.norm(q - p) * 0.93), A if i % 3 == 1 else W.BLUE)
        for i in range(9):                                        # they come out of the end like that
            p = path[-1] - W.unit(path[-1]) * (18 + 13 * i) + s * 9 * math.sin(2.1 * i) + o * 4 * i
            w.part = "falling"
            w.plate(p, o, W.unit(o + s * math.sin(i)), (13, 13, 13), C)
        d = W.unit(path[-1])
        f = W.unit(o - d * (o @ d))
        c = d * (WATER + 50) + f * 24
        w.part = "lorry"
        for z in (-1, 1):
            w.plate(c + s * z * 40 + d * 32, s, f, (56, 7, 128), B)
            w.plate(c + f * z * 66 + d * 32, f, s, (56, 7, 74), B)
        w.plate(c + d * 52, d, f, (68, 8, 118), C)
        w.plate(c - f * 108 + d * 32, f, s, (62, 44, 70), A)
        for z in (-1, 1):
            for m in (-108, -40, 46):
                w.plate(c + f * m + s * z * 46 - d * 6, s, f, (30, 9, 30), W.BLUE)


def spray(w):
    """On a cold night they do this, and it goes over the whole bog in hoops."""
    for k in range(12):
        if k in PULLED:
            continue
        b = BOGS[k]
        x, y = W.tangent_pair(b)
        for j in range(5):
            q = math.tau * j / 5 + k
            o = x * math.cos(q) + y * math.sin(q)
            s = np.cross(b, o)
            last = None
            for i in range(9):
                t = i / 8
                p = b * (WATER + 80) + o * 285 * t + b * (4 * 215 * t * (1 - t) - 88 * t)
                if last is not None:
                    v = W.unit(p - last)
                    w.part = "spray"
                    w.plate((p + last) / 2, W.unit(np.cross(v, s)), v, (13 + 22 * t, 5, np.linalg.norm(p - last) * 0.86), (A, W.BLUE)[i % 2])
                last = p
        w.part = "tap"
        w.plate(b * (WATER + 42), x, b, (17, 17, 72), B)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    bogs(w)
    bob(w)
    rope(w)
    pipes(w)
    spray(w)
    core(w)
    air.fill(w, "button", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="tree")
    land.first(w, "people", "pipe", "lorry", "rope", "berry", "falling", "tap", "spray", "bank", "berries", "water", "core")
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
    "whole": look(eye(0.8, 860, 460), Y * 10, 108, Y),
    "heap": look(BOGS[4] * 1010 + W.tangent_pair(BOGS[4])[0] * 170, BOGS[4] * 480, 100, Y),
    "rope": look(W.unit(BOGS[5] + W.tangent_pair(BOGS[5])[0] * 0.75) * 600, BOGS[5] * 500, 100, BOGS[5]),
    "pipe": look(W.unit(BOGS[7] + W.tangent_pair(BOGS[7])[1] * 0.75) * 690, W.unit(BOGS[7] + W.tangent_pair(BOGS[7])[0] * 0.2) * 560, 104, BOGS[7]),
    "spray": look(W.unit(BOGS[6] + W.tangent_pair(BOGS[6])[0] * 0.8) * 600, BOGS[6] * 620, 104, BOGS[6]),
    "far": look(eye(4.0, 880, -400), Y * 0, 108, Y),
}
PARTS = {"nucleus": "Pomegranate", "membrane": "Swans", "cytoplasm": ("Cordial", "streams"), "sky": "Verypatient"}
FLORA = [
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cabbage", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pitaya", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Myrmecobius", "Mass", 4), ("Panda", "Space", 2), ("Paddlefish", "Charge", 4), ("WaterBug", "Charge", 4))]
HIVES = []
