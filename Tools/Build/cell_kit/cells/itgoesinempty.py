"""Nets as big as houses, hung from bent poles along a harbour, let down into the water by five men and a lot of stones.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itgoesinempty"
SEED = 3895
NAME = "It Goes In Empty"
DESCRIPTION = "Nobody throws it and nobody chases anything. There are four bent poles with a net between them the size of a house, and it hangs over the sea on the end of a plank. On the other end there are stones, on ropes. One man walks out along the beam, because he is the last stone, and the whole thing bows down and puts its net in the water. Then they wait for as long as it takes to say what your brother-in-law did. Then five of them pull, and the stones come down, and it goes up again with the sea running out of it. There are usually about six fish. There is always a cat. It has not gone in empty and come out empty since a week last Tuesday, and that was the brother-in-law."
ORIGIN = {
    "maker": "some poles, some rope, and somebody lazy and clever",
    "today": "a row of great spiders that bow to the sea",
    "needs": "five men and a brother-in-law",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [-0.95, 0.27, -0.12])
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


NETS = 8


def coast(q):
    return -0.16 + 0.07 * math.sin(3 * q + 1) + 0.03 * math.sin(7 * q)


def rise(d):
    q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
    k = t - coast(q)
    if k > 0:
        return 474 + 5 * math.sin(16 * t + 2 * math.sin(4 * q))
    return 474 + 44 * smooth(0, -0.16, k) + 11 * math.sin(6 * q + 5 * t) * smooth(-0.2, -0.6, k)


def shore(w):
    def paint(d, i, h):
        q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
        k = t - coast(q)
        if k > 0:
            return ("sea", A if (h // 2) % 3 == 0 else W.BLUE, 0, 0)
        if k > -0.13:
            return ("sand", C, 0, 0)
        return ("land", B if h % 3 == 0 else W.BLUE, i % 3 == 0, 0)
    ground(w, rise, 40, paint)


def rope(w, a, b, n, hue, fat=6, drop=0.0):
    pts = [a + (b - a) * i / n - W.unit(a) * drop * math.sin(math.pi * i / n) for i in range(n + 1)]
    for x, y in zip(pts, pts[1:]):
        t = W.unit(y - x)
        w.plate((x + y) / 2, W.tangent_pair(t)[0], t, (fat, fat, np.linalg.norm(y - x) * 0.96), hue)


def nets(w):
    for k in range(NETS):
        q = math.tau * k / NETS + 0.12
        t = coast(q)
        d = dirn(q, t - 0.05)
        c, u, f, s = set_up(d, rise(d) + 6, Y)
        dip = (0.10, 0.34, 0.62, 0.90, 0.62, 0.34, 0.10, 0.78)[k]  # each has got a bit further down than the one before
        hue = (C, A, B)[k % 3]
        a = 1.02 - 0.86 * dip                                     # how far up the beam points
        beam = W.unit(f * math.cos(a) + u * math.sin(a))
        o = np.cross(s, beam)
        o = o if o @ u > 0 else -o
        foot = c + f * 26 + u * 30
        tip = foot + beam * 285
        w.part = "deck"
        for i in range(6):
            w.plate(c + f * (i * 25 - 88) + u * 22, u, s, (22, 8, 128), W.BLUE if i % 2 else C)
        for z in (-1, 1):
            for y in (-80, 25):
                w.plate(c + s * z * 52 + f * y + u * 0, s, u, (11, 11, 36), W.BLUE)
        w.part = "beam"
        for z in (-1, 1):                                         # two legs that meet at the end
            rope(w, foot + s * z * 52, tip + s * z * 5, 7, hue, 15)
        rope(w, foot - s * 38, foot + s * 38, 2, hue, 14)
        for i in (1, 2, 3):
            p = foot + beam * 285 * i / 4
            y = 52 * (1 - i / 4)
            rope(w, p - s * y * 0.8, p + s * y * 0.8, 1, W.BLUE, 9)
        mast = foot + W.unit(u * 1.0 - beam * 0.5) * 165          # and one that leans back, with the stones on it
        for z in (-1, 1):
            rope(w, foot + s * z * 46, mast + s * z * 4, 5, hue, 13)
        w.part = "rope"
        rope(w, mast, tip, 10, W.BLUE, 5)
        rope(w, mast, mast - f * 200 - u * 6, 4, hue, 9)
        w.part = "stone"
        for j in range(5):
            top = mast - f * (22 + 40 * j) - u * 6
            low = 40 + 26 * (j % 2)
            w.plate(top - u * low / 2, s, u, (4, 4, low * 0.9), W.BLUE)
            w.plate(top - u * (low + 13), W.unit(u + s * 0.3), f, (22, 24, 24), B if hue is not B else A)
        hub = tip - u * 6
        N = 118
        mid = hub - u * 128                                       # four bent poles, and the net hung from their ends
        P = {}
        for x in (-1, 1):
            for y in (-1, 1):
                end = mid + s * x * N + f * y * N
                P[x, y] = end
                w.part = "pole"
                last = hub
                for i in range(1, 7):
                    m = i / 6
                    p = hub + (end - hub) * m + (u * 40 + s * x * 14 + f * y * 14) * math.sin(math.pi * m)
                    v = W.unit(p - last)
                    w.plate((p + last) / 2, W.unit(np.cross(v, u)), v, (9, 9, np.linalg.norm(p - last) * 1.0), hue)
                    last = p
        m = 8
        for i in range(m + 1):
            for j in range(m):
                for turn in (0, 1):
                    def g(a, b):
                        a, b = (a, b) if turn else (b, a)
                        return mid + s * a * N + f * b * N - u * 62 * (1 - a * a) ** 0.7 * (1 - b * b) ** 0.7
                    a, b0, b1 = -1 + 2 * i / m, -1 + 2 * j / m, -1 + 2 * (j + 1) / m
                    p, r = g(a, b0), g(a, b1)
                    if np.linalg.norm((p + r) / 2) < 480:         # that much of it is under the water
                        continue
                    v = W.unit(r - p)
                    w.part = "net"
                    w.plate((p + r) / 2, W.unit(np.cross(v, np.cross(u, v))), v, (5, 4, np.linalg.norm(r - p) * 0.92), hue if i in (0, m) else W.BLUE)
        if dip < 0.4:
            for j in range(6):                                    # about six
                p = mid - u * 44 + s * (j - 2.5) * 13 + f * 15 * math.sin(2 * j)
                v = W.unit(s * math.sin(j) + f * math.cos(2 * j) + u * 0.4)
                w.part = "fish"
                w.plate(p, W.unit(np.cross(v, f + s * 0.1)), v, (13, 6, 28), B if hue is not B else C)
        w.part = "people"
        for j in range(4):                                        # four on the ropes, and the one who walks out
            p = c - f * (30 + 24 * j) + u * 28 + s * (16 if j % 2 else -16)
            person(w, p, u, f, (A, B, C)[(j + k) % 3], (C, A, B)[(j + k) % 3], (1.9, 1.5), 0.72)
        p = foot + beam * (30 + 150 * dip) + o * 10
        person(w, p, u, f, C if hue is not C else B, A, (1.5, 1.5), 0.72)


def boats(w):
    for i in range(9):
        q, t = 2.4 * i, 0.42 + 0.75 * ((i * 0.618) % 1)
        d = dirn(q, t)
        c, u, f, s = set_up(d, rise(d) + 13, frame(q + 0.6 * i)[1] + Y * 0.5 * math.sin(i))
        hue = (C, B, A)[i % 3]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(c + s * z * 17 + u * 9, W.unit(s * z - u * 0.5), f, (26, 6, 78), hue)
            w.plate(c + s * z * 8 + f * 50 + u * 14, W.unit(s * z + f * 0.5), W.unit(f - s * z * 0.4 + u * 0.3), (24, 6, 38), hue)
        w.plate(c - f * 40 + u * 9, f, s, (22, 6, 26), hue)
        w.part = "people"
        person(w, c + u * 4 - f * 14, u, f, (A, C, B)[i % 3], B, (1.0, 1.0), 0.75)


def village(w):
    for i in range(16):
        q = math.tau * (i + 0.5) / 16 + 0.05
        t = coast(q) - 0.33 - 0.20 * (i % 2)
        d = dirn(q, t)
        c, u, f, s = set_up(d, rise(d), Y)
        hue = (B, C, A)[i % 3]
        w.part = "hut"
        for z in (-1, 1):
            w.plate(c + s * z * 38 + u * 26, s, f, (50, 8, 60), W.BLUE)
            w.plate(c + f * z * 32 + u * 26, f, s, (50, 8, 68), W.BLUE)
            for h in range(2):
                w.plate(c + f * z * (36 - 21 * h) + u * (56 + 19 * h), W.unit(u + f * z * 0.9), s, (28, 7, 96), hue)
    q = 1.2
    d = dirn(q, coast(q) - 0.05)
    c, u, f, s = set_up(d, rise(d) + 5, Y)
    w.part = "cat"
    w.plate(c + u * 14, s, f, (18, 14, 32), C)
    w.plate(c + u * 29 + f * 18, f, u, (15, 13, 15), C)
    for z in (-1, 1):
        w.plate(c + u * 40 + f * 18 + s * z * 5, f, u, (5, 5, 9), C)
    w.plate(c + u * 30 - f * 22, s, W.unit(u - f * 0.3), (5, 5, 32), C)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    nets(w)
    village(w)
    boats(w)
    shore(w)
    core(w)
    air.fill(w, "fish", "washing", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="crab")
    land.first(w, "people", "cat", "fish", "pole", "beam", "rope", "stone", "net", "deck", "boat", "hut", "sea", "sand", "land", "core")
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
    "whole": look(eye(1.0, 820, 640), Y * 40, 106, Y),
    "row": look(dirn(0.55, 0.28) * 780, dirn(1.35, 0.02) * 610, 104, dirn(0.9, 0.1)),
    "under": look(dirn(0.12, 0.42) * 530, dirn(0.12, 0.05) * 680, 106, dirn(0.12, 0.2)),
    "beach": look(dirn(3.85, -0.62) * 680, dirn(4.1, 0.05) * 640, 104, dirn(4.0, -0.2)),
    "side": look(dirn(1.98, 0.08) * 640, dirn(1.62, 0.06) * 650, 102, dirn(1.7, 0.05)),
    "sea": look(dirn(5.0, 1.0) * 700, dirn(5.3, 0.0) * 600, 106, dirn(5.2, 0.7)),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Guestsfordinner", "cytoplasm": ("Puddle", "layers"), "sky": "Dockside"}
FLORA = [
    {"species": "Gentian", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.5},
    {"species": "VenusBasket", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SeaLily", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "TubeSponge", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Balistoides", "Time", 4), ("Tridacna", "Space", 4), ("SpanishDancer", "Mass", 4), ("Zalophus", "Charge", 2), ("Octopus", "Time", 4))]
HIVES = []
