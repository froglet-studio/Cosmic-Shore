"""Giant round gas tanks inside iron cages, that go up when nobody is cooking and down again at supper time.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "upanddown"
SEED = 3922
NAME = "It Goes Down When You Put the Kettle On"
DESCRIPTION = "It is a tin with no bottom, upside down in a pond. It is as big as a football ground. When they put gas in, up it goes, and when somebody takes some out, down it comes, and it has got an iron cage round it with wheels so that it does not tip. That is all it is. You can see it from everywhere. On a Sunday morning it is right up at the top of the cage, with the sun on it. Then the whole town puts a chicken in, and by one o'clock you can see straight through. A boy on the top floor over there can tell you what time everybody is having their tea. They do not need them now, because it is all in pipes. They took the tins away, and left the cages, and nobody can think of anything to put in them that is anything like big enough."
ORIGIN = {
    "maker": "everybody's supper",
    "today": "a town that breathes in and out once a day",
    "needs": "a kettle",
}
G0 = 456.0
H = W.frame([0.16, 0.95, -0.27], [0.96, -0.09, 0.27])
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


TINS = []
for i, (v, full) in enumerate((((0.1, 0.95, 0.3), 0.96), ((0.93, -0.05, 0.35), 0.62), ((-0.55, 0.05, 0.83), 0.30), ((-0.62, 0.12, -0.78), 0.80), ((0.45, -0.72, -0.53), 0.0), ((-0.35, -0.86, 0.37), 0.46))):
    TINS.append((W.unit(X * v[0] + Y * v[1] + Z * v[2]), full, (168.0, 150.0, 160.0)[i % 3]))
FOOT, TALL = 470.0, 400.0


def cage(w, k):
    u, full, R = TINS[k]
    x, y = W.tangent_pair(u)
    n, m = 16, 5
    P = lambda a, r, h: u * (FOOT + h) + (x * math.cos(a) + y * math.sin(a)) * r
    hue = (C, B, A)[k % 3]
    for i in range(n):
        a = math.tau * i / n
        b = math.tau * (i + 1) / n
        e = W.unit(P(a, 1, 0) - u * FOOT)
        for h in range(m):
            y0, y1 = TALL * h / m, TALL * (h + 1) / m
            w.part = "column"
            w.plate((P(a, R, y0) + P(a, R, y1)) / 2, e, u, (17 if h < 3 else 14, 17 if h < 3 else 14, TALL / m * 0.97), hue)
            p, q = P(a, R, y1), P(b, R, y1)
            w.part = "girder"
            w.plate((p + q) / 2, W.unit((p + q) / 2 - u * ((p + q) @ u) / 2), W.unit(q - p), (22, 7, np.linalg.norm(q - p) * 0.80), W.BLUE if h < m - 1 else hue)
            if (i + h) % 2 == 0:
                w.part = "brace"
                for c0, c1 in ((P(a, R, y0), P(b, R, y1)), (P(b, R + 7, y0), P(a, R + 7, y1))):
                    w.plate((c0 + c1) / 2, W.unit((p + q) / 2 - u * ((p + q) @ u) / 2), W.unit(c1 - c0), (5, 5, np.linalg.norm(c1 - c0) * 0.80), W.BLUE)
        w.part = "finial"                                         # somebody thought it ought to look nice
        w.plate(P(a, R, TALL + 22), e, u, (11, 11, 26), W.BLUE)


def tin(w, k):
    u, full, R = TINS[k]
    x, y = W.tangent_pair(u)
    r0 = R - 24
    if not full:                                                  # they took this one, and left the cage
        n = 14
        for i in range(n):
            a = math.tau * i / n
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "pond"
            w.plate(u * (FOOT + 4) + e * r0 * 0.72, u, np.cross(u, e), (r0 * 0.5, 8, math.tau * r0 * 0.72 / n * 0.95), A)
            if i % 3 == 0:
                w.sow(u * (FOOT + 12) + e * r0 * 0.4, u, (W.BED, W.CLIMB, W.LEDGE)[i // 3 % 3])
        return
    H = TALL * full
    rows = max(2, round(H / 46))
    n = 22
    hue = (A, C, B)[k % 3]
    for h in range(rows):
        lift = (h * 3) // rows                                    # it slides out of itself, in three
        r = r0 - 9 * lift
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "tin"
            w.plate(u * (FOOT + H * (h + 0.5) / rows) + e * r, e, np.cross(u, e), (H / rows * 0.95, 9, math.tau * r / n * 0.97), W.BLUE if (h * 3) % rows < 3 and h else hue)
    for r, m, drop in ((r0 - 46, 15, 6), (r0 - 88, 9, 22), (r0 - 124, 4, 31)):
        if r < 12:
            continue
        for i in range(m):
            a = math.tau * i / m
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "lid"
            w.plate(u * (FOOT + H + drop) + e * r, W.unit(u + e * 0.25), np.cross(u, e), (40, 8, math.tau * r / m * 0.95), W.BLUE if r == r0 - 88 else hue)
    for i in range(8):                                            # and the little wheels it goes up on
        a = math.tau * i / 8
        e = x * math.cos(a) + y * math.sin(a)
        w.part = "wheel"
        w.plate(u * (FOOT + H - 2) + e * (R - 12), np.cross(u, e), u, (17, 8, 17), C if hue != C else A)
    w.part = "people"
    if k % 2 == 0:
        person(w, u * (FOOT + H + 12) + x * (r0 - 34), u, -x, (B, C)[k % 4 == 0], A, (0.4, 2.2), 0.95)


def tins(w):
    for k in range(6):
        cage(w, k)
        tin(w, k)


def rise(d):
    return 466.0


def streets(w):
    """Row after row, all with the oven on."""
    def paint(d, i, h):
        return ("street", W.BLUE if h % 3 else B, (i + h) % 9 == 0, 0)
    ground(w, rise, 27, paint, Y)
    n = 0
    for h in range(9):
        t = math.pi * ((h + 0.5) / 9 - 0.5)
        m = max(3, round(math.tau * math.cos(t) * 470 / 74))
        for i in range(m):
            q = math.tau * (i + 0.5 * (h % 2)) / m
            d = dirn(q, t)
            if any(d @ u > math.cos((R + 40) / 480) for u, f, R in TINS):
                continue
            f = frame(q)[1]
            s = np.cross(d, f)
            c = d * 474
            n += 1
            w.part = "house"
            hue = (C, W.BLUE, C, A)[n % 4]
            for z in (-1, 1):
                w.plate(c + s * z * 22 + d * 23, s, f, (44, 7, 68), hue)
                w.plate(c + f * z * 31 + d * 23, f, s, (44, 7, 36), hue)
            w.part = "roof"
            for z in (-1, 1):
                w.plate(c + s * z * 14 + d * 58, W.unit(s * z + d), f, (39, 6, 73), B)
            w.part = "smoke"
            w.plate(c + f * 24 + d * 100, f, d, (12, 12, 26), C)
            for g in range(4):
                if n % 2:
                    break
                w.plate(c + f * (24 + 7 * g * g * 0.8) + d * (130 + 25 * g) + s * 6 * math.sin(2 * g + n), W.unit(d + f * 0.4), s, (15 + 5 * g, 8, 17 + 5 * g), W.BLUE)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    tins(w)
    streets(w)
    core(w)
    air.fill(w, "lamp", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="bucket")
    land.first(w, "people", "wheel", "finial", "lid", "column", "girder", "brace", "tin", "pond", "smoke", "roof", "house", "street", "core")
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
    "whole": look(eye(0.5, 1060, 300), Y * 0, 102, Y),
    "cage": look(TINS[1][0] * 760 + W.tangent_pair(TINS[1][0])[0] * 430, TINS[1][0] * 660, 98, TINS[1][0]),
    "inside": look(TINS[4][0] * 520 + W.tangent_pair(TINS[4][0])[0] * 60, TINS[4][0] * 860, 112, W.tangent_pair(TINS[4][0])[0]),
    "between": look(TINS[3][0] * 1090 + W.tangent_pair(TINS[3][0])[1] * 210, TINS[3][0] * 780 + W.tangent_pair(TINS[3][0])[0] * 60, 100, TINS[3][0]),
    "street": look(W.unit(TINS[2][0] + TINS[1][0] * 0.95) * 700, TINS[2][0] * 610, 104, TINS[2][0] + TINS[1][0]),
    "far": look(eye(3.3, 1060, -350), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Waterwheel", "membrane": "Birdcages", "cytoplasm": ("Lookup", "layers"), "sky": "Barometer"}
FLORA = [
    {"species": "GarlicScape", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Pomegranate", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.58},
    {"species": "Cocoa", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Banana", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Raphus", "Time", 4), ("Bactrianus", "Space", 2), ("Goose", "Mass", 3), ("Geococcyx", "Charge", 4), ("Myrmeleon", "Time", 4))]
HIVES = []
