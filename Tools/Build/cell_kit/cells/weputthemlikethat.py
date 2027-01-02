"""A sea wall made out of thousands of concrete things with four legs, heaped up anyhow, with waves breaking on one side of it and a small harbour on the other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "weputthemlikethat"
SEED = 3910
NAME = "We Put Them Like That on Purpose"
DESCRIPTION = "It looks as if somebody has dropped them. Every one has four legs, and whichever way it lands three of them are feet. They weigh as much as a train, and there are thousands, and a man with a crane put them down one at a time, and a man with a drawing told him that it was not untidy enough. The sea does not know what to do with it. It comes in as hard as it can, ready for a wall, and there is no wall. There are only gaps, and it goes into the gaps, and it gets lost, and by the time it comes out at the back it has forgotten what it was cross about. The boats in the harbour have not noticed anything. There is a cat that lives in number four hundred and six."
ORIGIN = {
    "maker": "a sea that comes in as hard as it can",
    "today": "a wall that is nearly all holes",
    "needs": "a man with a crane, and a man with a drawing",
}
G0 = 456.0
H = W.frame([0.20, 0.94, 0.28], [0.96, -0.24, 0.13])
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


SEA = 470.0


def leg(w, c, v, L, R, hue):
    """One leg, square, and a bit thinner at the far end."""
    e, g = W.tangent_pair(v)
    for j in range(4):
        q = math.tau * j / 4 + 0.4
        o = e * math.cos(q) + g * math.sin(q)
        w.part = "wall"
        w.plate(c + v * L * 0.60 + o * R * 0.80, W.unit(o + v * 0.16), v, (R * 1.42, 7, L * 0.80), hue)
    w.part = "foot"
    w.plate(c + v * L * 1.01, v, e, (R * 1.3, 8, R * 1.3), W.BLUE)


def fourlegs(w, c, u, turn, K, hue, tip=0.0):
    x, y = W.tangent_pair(u)
    f = x * math.cos(turn) + y * math.sin(turn)
    u = W.unit(u + f * tip)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    legs = [u] + [W.unit(-u * 0.333 + (f * math.cos(a) + s * math.sin(a)) * 0.943) for a in (0, math.tau / 3, 2 * math.tau / 3)]
    for v in legs:
        leg(w, c, v, 74 * K, 24 * K, hue)
    return legs


def heap(w):
    """Three rows deep right round, no two the same way up."""
    for r, (t, h, n) in enumerate(((0.17, 0, 24), (-0.13, 0, 24), (0.02, 118, 21))):
        for i in range(n):
            q = math.tau * (i + 0.5 * (r % 2)) / n + 0.05 * math.sin(7 * i)
            d = dirn(q, t + 0.025 * math.sin(3.1 * i + r))
            K = 1.0 + 0.12 * math.sin(2.3 * i + r)
            fourlegs(w, d * (SEA + 74 + h + 12 * math.sin(1.7 * i)), d, 2.4 * i + r, K, (B, B, A)[r] if i % 6 else W.BLUE, 0.45 * math.sin(1.9 * i))
    for i in range(6):                                            # and these are the big ones
        d = dirn(math.tau * i / 6 + 0.2, 0.05)
        fourlegs(w, d * (SEA + 345 + 28 * (i % 2)), d, 1.3 * i, 1.95, (A, B)[i % 2], 0.3)


def rise(d):
    lat = math.asin(max(-1, min(1, d @ Y)))
    q = math.atan2(d @ Z, d @ X)
    if lat > 0.24:
        x = lat - 0.24
        return SEA + 34 * math.sin(16 * x + 0.6 * math.sin(3 * q)) * smooth(0, 0.12, x)
    if lat < -0.22:
        return SEA + 3 * math.sin(9 * q)
    return SEA - 14


def sea(w):
    def paint(d, i, h):
        lat = math.asin(max(-1, min(1, d @ Y)))
        if lat > 0.24:
            r = rise(d)
            return ("sea", A if r > SEA + 20 else B if r < SEA - 14 and lat < 1.2 else W.BLUE, False, 0)
        if lat < -0.22:
            return ("harbour", C if -0.34 < lat else (W.BLUE, W.BLUE, A)[(i + h) % 3], lat < -0.34 and False, 0)
        return ("bed", W.BLUE, (i * 3 + h) % 7 == 0, 0)
    ground(w, rise, 32, paint, Y)


def waves(w):
    """Two that have not been told, and are coming in anyway, and what became of the last one."""
    for k in range(7):
        q0 = math.tau * k / 7 + 0.1
        for i in range(8):
            q = q0 + 0.072 * (i - 3.5)
            e = 1 - ((i - 3.5) / 5.2) ** 2
            out, al = frame(q)
            for h in range(8):                                    # up the back, over, and down at the front
                a = 0.10 + 2.75 * h / 7.0
                R = 118 * e + 22
                c = dirn(q, 0.62)
                back = W.unit(Y - c * (Y @ c))
                p = c * (SEA + 26 + R * (1 - math.cos(a)) * 0.98) + back * (R * math.cos(a) * 0.0 + 70 * e * math.cos(a * 0.62) - 44 * (h / 7) ** 2 * 1.9)
                t = W.unit(c * math.sin(a) - back * (0.75 * math.sin(a * 0.62) + 0.55 * h / 7))
                w.part = "wave"
                w.plate(p, W.unit(np.cross(al, t)), al, (R * 0.36, 9, 0.072 * SEA * 1.24), W.BLUE if h == 7 else (A, B)[h // 2 % 2])
        for i in range(15):                                       # the one before
            v = dirn(q0 + math.tau / 14 + 0.17 * math.sin(2.2 * i), 0.26 + 0.05 * math.cos(3 * i))
            w.part = "spray"
            w.plate(v * (SEA + 150 + 17 * i), W.unit(v + Y * math.sin(i)), Y, (17, 6, 24), (C, W.BLUE)[i % 2])


def harbour(w):
    for i in range(18):
        q = math.tau * i / 18 + 0.1
        d = dirn(q, -0.53 - 0.17 * (i % 3))
        u = d
        f = W.unit(np.cross(Y, d) + d * 0)
        s = np.cross(u, f)
        c = d * (SEA + 14)
        hue = (C, A, C)[i % 3]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 19 + u * 15, W.unit(s * z - u * 0.35), f, (31, 6, 72), hue)
            w.plate(c + s * z * 10 + f * 52 + u * 17, W.unit(s * z + f * 0.55 - u * 0.2), W.unit(f - s * z * 0.5), (28, 6, 42), hue)
        w.plate(c - f * 38 + u * 16, f, s, (28, 6, 40), hue)
        w.plate(c + u * 9, u, f, (30, 6, 70), W.BLUE)
        w.plate(c - f * 14 + u * 44, f, u, (27, 24, 32), C if hue != C else W.BLUE)
        w.plate(c + f * 12 + u * 66, s, u, (6, 6, 88), W.BLUE)
        if i % 3 == 1:
            w.part = "people"
            person(w, c + f * 26 + u * 14, u, -f, C, A, (1.2, 0.5), 0.62)
    for i in range(9):                                            # they fish off it, though there is a sign
        q = math.tau * (i + 0.3) / 9
        d = dirn(q, -0.245)
        w.part = "people"
        person(w, d * (SEA + 14), d, -Y, (C, A, C)[i % 3], B, (1.5, 1.5), 0.95)
        f = W.unit(-Y - d * (-Y @ d))
        w.part = "rod"
        w.plate(d * (SEA + 118) + f * 62, d, W.unit(f + d * 0.5), (4, 4, 92), C)


def crane(w):
    """The man with the crane has got number four thousand and something on the end of it."""
    q = 2.0
    d = dirn(q, -0.36)
    f = W.unit(Y - d * (Y @ d))
    s = np.cross(d, f)
    c = d * (SEA + 12)
    w.part = "crane"
    for z in (-1, 1):
        w.plate(c + s * z * 40 + d * 22, s, f, (36, 22, 130), C)
    w.plate(c + d * 72, d, f, (92, 54, 96), C)
    a = c + d * 96 + f * 20
    b = d * (SEA + 520) + f * 180
    n = 9
    t = W.unit(b - a)
    L = np.linalg.norm(b - a)
    o = W.unit(np.cross(s, t))
    for z in (-1, 1):
        for y in (-1, 1):
            w.plate((a + b) / 2 + s * z * 17 + o * y * 17, s, t, (8, 8, L), C)
    for i in range(n):
        p = a + t * L * (i + 0.5) / n
        for z in (-1, 1):
            w.plate(p + s * z * 17, s, W.unit(t + o * 0.65 * (1 if i % 2 else -1)), (6, 6, L / n * 1.0), W.BLUE)
    u = W.unit(b)
    w.plate(b - u * 62 + f * 14, s, u, (6, 6, 108), W.BLUE)
    fourlegs(w, b - u * 200 + f * 14, u, 0.4, 1.0, C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    crane(w)
    heap(w)
    waves(w)
    harbour(w)
    sea(w)
    core(w)
    air.fill(w, "gulls", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "rod", "crane", "foot", "wall", "boat", "wave", "spray", "harbour", "sea", "bed", "core")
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
    "whole": look(eye(0.6, 1000, 260), Y * 0, 106, Y),
    "gaps": look(dirn(0.05, 0.10) * 700, dirn(0.55, 0.0) * 660, 104, dirn(0.3, 0.05)),
    "waves": look(dirn(1.0, 0.42) * 770, dirn(1.5, 0.50) * 560, 106, dirn(1.2, 0.4)),
    "harbour": look(dirn(3.6, -0.95) * 660, dirn(3.9, -0.42) * 520, 104, dirn(3.7, -0.7)),
    "crane": look(dirn(1.45, -0.45) * 830, dirn(2.0, 0.05) * 740, 104, dirn(1.8, -0.2)),
    "top": look(eye(2.6, 420, 900), Y * 200, 108, frame(2.6)[1]),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Fishbones", "cytoplasm": ("Seafront", "streams"), "sky": "Straightthrough"}
FLORA = [
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "TableCoral", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Mangrove", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hymenocera", "Time", 4), ("Haliclystus", "Space", 4), ("Enhydra", "Mass", 4), ("CoconutCrab", "Charge", 4), ("Pagurus", "Mass", 4))]
HIVES = []
