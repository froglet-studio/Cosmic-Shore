"""A lorry with four trailers going along a red road that has no corners in it, from one petrol pump to the next one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "halfanhourlate"
SEED = 3935
NAME = "The Next Bend Is on Thursday"
DESCRIPTION = "That is not a train. It is one lorry. It has got four trailers and a hundred and ten wheels and it takes a mile to stop, so he does not. The road is red, and it goes that way. It does not do anything else. There was a bend yesterday, and he enjoyed it. He waves at every car with one finger, off the wheel, and there have been three. That cloud is somebody coming, and they will be here in twenty minutes. There is a pub with nothing on either side of it, and a dog that has seen everything, and a sign that says next petrol, a very big number. Kangaroos have no idea about lorries. At night all of his little lights are on, down both sides, and from up here it looks as if a street has got up and gone somewhere."
ORIGIN = {
    "maker": "a ruler",
    "today": "a street that has got up and gone somewhere",
    "needs": "a bend",
}
G0 = 456.0
H = W.frame([0.14, 0.97, -0.20], [0.97, -0.11, 0.21])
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


HEAD = 0.95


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


def spot(q, up=0.0, z=0.0):
    e, s = frame(q)
    return e * (ROAD + up) + Y * z


ROAD = 492.0


def lorry(w):
    """One lorry. A hundred and ten wheels."""
    for k in range(5):
        L = 118 if k == 0 else 168
        mid = HEAD - (0 if k == 0 else 0.33 + 0.385 * (k - 1))
        e, f = frame(mid)
        s = np.cross(e, f)
        sag = ROAD - ROAD * math.cos(L / 2 / ROAD)
        c = e * (ROAD - sag + 16)
        P = lambda x, y, z: c + f * x + e * y + s * z
        hue = (A, B, A, B, A)[k]
        axles = (-44, 0, 44) if k == 0 else (-70, -38, 38, 70)
        for x in axles:
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(P(x, 9, z * 48), s, f, (25, 15, 25), W.BLUE)
                w.plate(P(x, 9, z * 59), s, W.unit(f + e), (13, 5, 13), C)
        if k == 0:
            w.part = "cab"
            for h in range(3):
                for z in (-1, 1):
                    w.plate(P(-18, 48 + 34 * h, z * 44), s, f, (32, 9, 76 - 8 * h), hue if h != 1 else W.BLUE)
                w.plate(P(22 - 3 * h, 48 + 34 * h, 0), W.unit(f + e * 0.1), s, (32, 9, 78), hue if h != 1 else C)
                w.plate(P(-58, 48 + 34 * h, 0), f, s, (32, 9, 78), hue)
            w.plate(P(-20, 134, 0), e, f, (90, 8, 84), hue)
            for z in (-1, 1):
                w.plate(P(48, 55, z * 30), s, f, (42, 9, 44), hue)
                w.part = "pipe"
                for h in range(4):
                    w.plate(P(-52, 70 + 30 * h, z * 58), f, e, (11, 11, 28), C if h % 2 else W.BLUE)
                w.part = "light"
                w.plate(P(80, 48, z * 30), f, s, (15, 8, 15), C)
            w.part = "cab"
            w.plate(P(48, 80, 0), e, f, (62, 9, 44), hue)
            w.part = "bar"                                        # kangaroos have no idea
            for h in range(4):
                w.plate(P(88, 26 + 20 * h, 0), f, s, (9, 9, 104), C)
        else:
            w.part = "bar"
            w.plate(P(L / 2 + 15, 26, 0), e, f, (13, 9, 26), C)
            w.part = "trailer"
            for i in range(4):
                x = (i - 1.5) * L / 4
                for z in (-1, 1):
                    for h in range(2):
                        w.plate(P(x, 48 + 45 * h, z * 47), s, f, (43, 9, L / 4 - 3), hue if (h + i) % 2 else W.BLUE)
                    w.part = "light"
                    w.plate(P(x, 26, z * 56), s, f, (9, 6, 17), C)
                    w.part = "trailer"
                w.plate(P(x, 119, 0), e, f, (96, 8, L / 4 - 3), hue)
                w.plate(P(x, 24, 0), e, f, (60, 7, L / 4 - 3), W.BLUE)
            for x in (-1, 1):
                w.plate(P(x * (L / 2 - 2), 70, 0), f, s, (84, 8, 84), hue)


def dust(w):
    """That cloud is somebody coming."""
    for q0, n, way, big in ((HEAD - 1.84, 9, -1, 1.0), (HEAD + 1.95, 7, 1, 0.75)):
        for k in range(n):
            q = q0 + way * 0.135 * k
            R = (30 + 11 * k) * big
            c = spot(q, R * 0.8 + 6, 14 * math.sin(2.1 * k))
            e, f = frame(q)
            for lat in (-0.1, 0.75):
                m = 7 + k // 2
                for i in range(m):
                    a = math.tau * (i + 0.5 * (lat > 0)) / m
                    v = f * math.cos(a) + Y * math.sin(a)
                    w.part = "dust"
                    w.plate(c + v * R * math.cos(lat) + e * R * math.sin(lat), W.unit(v * math.cos(lat) + e * math.sin(lat)), np.cross(e, v), (R * 0.62, 7, math.tau * R * math.cos(lat) / m * 0.82), C if (k + i) % 3 else W.BLUE)
    e, f = frame(HEAD + 1.72)                                     # and here they are
    s = np.cross(e, f)
    c = e * (ROAD + 8)
    w.part = "car"
    for z in (-1, 1):
        w.plate(c + s * z * 27 + e * 22, s, f, (27, 8, 104), B)
        w.plate(c + s * z * 22 + e * 48, W.unit(s * z + e * 0.3), f, (24, 6, 52), W.BLUE)
        w.plate(c + f * z * 54 + e * 22, f, s, (27, 8, 50), B)
        for x in (-32, 32):
            w.plate(c + f * x + s * z * 34 + e * 9, s, f, (19, 7, 19), W.BLUE)
    w.plate(c + e * 63, e, f, (46, 6, 50), B)
    w.plate(c + e * 38 + f * 40, e, f, (50, 6, 26), B)


def mesa(w):
    """Very old, and flat, as if somebody had been going to put something on it."""
    for z, R0 in ((1, 196), (-1, 168)):
        for h in range(9):
            r = R0 * (1.32 - 0.05 * h if h < 4 else 0.98 - 0.012 * h)
            n = round(math.tau * r / 54)
            for i in range(n):
                a = math.tau * (i + 0.5 * (h % 2)) / n
                e, s = frame(a)
                o = r * (1 + 0.10 * math.sin(3 * a + z) + 0.05 * math.sin(7 * a))
                w.part = "mesa"
                w.plate(e * o + Y * z * (404 + 25 * h), W.unit(e + Y * z * (0.55 if h < 4 else 0.06)), s, (32 if h < 4 else 24, 14, math.tau * o / n * 0.97), (B, W.BLUE, B, C, B, W.BLUE, C, B, C)[h])
        for k in range(4):
            r = R0 * 0.82 - 42 * k
            if r < 16:
                break
            n = max(5, round(math.tau * r / 56))
            for i in range(n):
                e, s = frame(math.tau * (i + 0.5 * (k % 2)) / n)
                w.part = "top"
                w.plate(e * r + Y * z * 612, Y * z, s, (40, 11, math.tau * r / n * 0.93), A if k % 2 else B)
                if (i + k) % 5 == 0:
                    w.sow(e * r + Y * z * 620, Y * z, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def pub(w):
    """With nothing on either side of it."""
    d = dirn(HEAD + 0.62, 0.36)
    f = W.unit(frame(HEAD + 0.62)[1])
    g = -np.cross(d, f)
    g = g if g @ Y < 0 else -g                                    # the front looks at the road
    c = d * (rise(d) + 6)
    P = lambda x, y, z: c + f * x + d * y + g * z
    w.part = "pub"
    for i in range(5):
        x = -80 + 40 * i
        for h in range(2):
            w.plate(P(x, 24 + 38 * h, -44), g, f, (36, 8, 38), B)
            if not (i == 2 and h == 0):
                w.plate(P(x, 24 + 38 * h, 30), g, f, (36, 8, 38), B if (i + h) % 2 == 0 else W.BLUE)
        w.plate(P(x, 88, 44), W.unit(d + g * 0.25), f, (74, 7, 38), C)
        w.plate(P(x, 104, -30), W.unit(d - g * 0.35), f, (62, 7, 38), C)
        w.plate(P(x + 18, 40, 82), f, d, (8, 8, 78), W.BLUE)
    for x in (-1, 1):
        w.plate(P(x * 100, 42, -8), f, g, (74, 8, 70), W.BLUE)
    w.plate(P(0, 3, 58), d, f, (56, 6, 200), W.BLUE)
    w.part = "dog"                                                # who has seen everything
    w.plate(P(58, 16, 60), d, f, (17, 15, 40), A)
    w.plate(P(84, 20, 60), f, g, (15, 15, 15), A)
    w.part = "people"
    for x, t in ((-60, A), (-22, C)):
        person(w, P(x, 6, 58), d, g, t, W.BLUE, (1.2, 0.5) if x < -40 else (2.6, 0.4), 0.85)
    for q, z in ((HEAD + 0.36, 0.17), (HEAD + 3.6, -0.17)):       # petrol, and how far to the next
        d = dirn(q, z)
        f = frame(q)[1]
        c = d * (rise(d) + 5)
        w.part = "pump"
        for h in range(3):
            w.plate(c + d * (17 + 31 * h), f, d, (34 - 5 * h, 26, 29), (A, W.BLUE, C)[h])
        c = dirn(q + 0.22, z * 1.15) * (rise(dirn(q + 0.22, z * 1.15)) + 5)
        w.part = "sign"
        for x in (-44, 44):
            w.plate(c + Y * x + d * 38, f, d, (9, 9, 76), W.BLUE)
        w.plate(c + d * 100, f, Y, (52, 8, 122), B)
        for x in (-36, -12, 12, 36):
            w.plate(c + d * 100 - f * 9 + Y * x, f, d, (13, 7, 36), C)


def wind_pump(w):
    for q, z in ((HEAD - 0.7, -0.44), (HEAD + 2.8, 0.42), (HEAD + 4.3, -0.40)):
        d = dirn(q, z)
        x, y = W.tangent_pair(d)
        c = d * (rise(d) + 4)
        for i in range(4):
            a = math.pi / 4 + math.pi / 2 * i
            o = x * math.cos(a) + y * math.sin(a)
            p, t = c + o * 34, c + d * 180 + o * 9
            w.part = "pylon"
            w.plate((p + t) / 2, o, W.unit(t - p), (8, 8, 178), W.BLUE)
        hub = c + d * 196 + x * 16
        for i in range(12):
            a = math.tau * i / 12
            o = y * math.cos(a) + d * math.sin(a)
            w.part = "vane"
            w.plate(hub + o * 38, W.unit(x + np.cross(x, o) * 0.6), o, (15, 5, 48), A)
        w.plate(hub - x * 58, y, x, (40, 5, 46), C)
        w.plate(hub - x * 20, y, x, (8, 8, 44), W.BLUE)
        w.part = "tank"
        for i in range(8):
            a = math.tau * i / 8
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + y * 92 + o * 34 + d * 15, o, np.cross(d, o), (30, 7, 25), B)
        w.plate(c + y * 92 + d * 20, d, x, (44, 7, 44), A)


def kangaroos(w):
    for i in range(15):
        q = 2.39996 * i
        z = (0.24 + 0.05 * (i % 4)) * (1 if i % 2 else -1)
        d = dirn(q, z)
        if d @ dirn(HEAD + 0.62, 0.36) > 0.95:
            continue
        x, y = W.tangent_pair(d)
        f = x * math.cos(1.7 * i) + y * math.sin(1.7 * i)
        s = np.cross(d, f)
        c = d * (rise(d) + 7 + 26 * (i % 3 == 0))
        w.part = "kangaroo"
        w.plate(c + d * 34 - f * 4, W.unit(f - d * 0.5), W.unit(d + f * 0.45), (23, 21, 44), A)
        w.plate(c + d * 66 + f * 14, f, d, (12, 12, 20), A)
        w.plate(c + d * 81 + f * 21, d, f, (12, 11, 23), A)
        for t in (-1, 1):
            w.plate(c + d * 96 + f * 13 + s * t * 6, s, d, (7, 4, 17), A)
            w.plate(c + d * 14 - f * 10 + s * t * 13, s, W.unit(d + f * 0.6), (15, 8, 27), A)
            w.plate(c + d * 2 + f * 3 + s * t * 13, d, f, (8, 5, 34), A)
        w.plate(c + d * 11 - f * 38, s, W.unit(-f - d * 0.35), (10, 9, 48), A)


def rise(d):
    a = abs(d @ Y)
    return 480 + 7 * smooth(0.12, 0.2, a) * math.sin(6 * (d @ X) + 2) * math.sin(5 * (d @ Z)) + 3 * math.sin(11 * (d @ Y))


def desert(w):
    n = 78
    for i in range(n):
        e, s = frame(math.tau * (i + 0.5) / n)
        for z in (-1, 1):
            w.part = "road"
            w.plate(e * ROAD + Y * z * 38, e, s, (71, 11, math.tau * ROAD / n * 0.97), W.BLUE)
            w.plate(e * (ROAD - 1) + Y * z * 82, e, s, (13, 10, math.tau * ROAD / n * 0.97), A)

    def paint(d, i, h):
        a = abs(d @ Y)
        if a < 0.17 or a > 0.93:
            return None
        return ("sand", (W.BLUE, C, B, C)[(i // 4 + h // 2) % 4], a < 0.72 and (i + 2 * h) % 8 == 0, 0)
    ground(w, rise, 30, paint)
    for i in range(26):
        q, z = 2.39996 * i + 1, (0.42 + 0.06 * (i % 5)) * (1 if i % 2 else -1)
        d = dirn(q, z)
        if any(d @ dirn(a, b) > 0.955 for a, b in ((HEAD + 0.62, 0.36), (HEAD - 0.7, -0.44), (HEAD + 2.8, 0.42), (HEAD + 4.3, -0.40))):
            continue
        round_tree(w, d * (rise(d) + 5), d, 0.7 + 0.3 * ((i * 0.618) % 1), (A, B)[i % 2])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lorry(w)
    pub(w)
    wind_pump(w)
    kangaroos(w)
    dust(w)
    mesa(w)
    desert(w)
    core(w)
    air.fill(w, "car", "road", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "light", "bar", "pipe", "wheel", "cab", "trailer", "car", "dog", "pub", "pump", "sign", "vane", "tank", "pylon", "kangaroo", "house", "roof", "trunk", "leaf", "dust", "top", "mesa", "road", "sand", "core")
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
    "whole": look(eye(HEAD - 0.6, 980, 330), Y * 0, 106, Y),
    "front": look(frame(HEAD + 0.62)[0] * 640 + Y * 90, frame(HEAD - 0.1)[0] * 560, 104, frame(HEAD + 0.3)[0]),
    "side": look(frame(HEAD - 0.75)[0] * 700 - Y * 420, frame(HEAD - 0.6)[0] * 540, 106, frame(HEAD - 0.6)[0]),
    "pub": look(dirn(HEAD + 0.62, 0.02) * 690, dirn(HEAD + 0.62, 0.36) * 540, 100, dirn(HEAD + 0.62, 0.36)),
    "dust": look(frame(HEAD + 1.35)[0] * 620 + Y * 150, frame(HEAD + 2.0)[0] * 540, 106, frame(HEAD + 1.6)[0]),
    "far": look(eye(HEAD + 2.6, 960, -400), Y * 0, 106, Y),
}
PARTS = {"nucleus": "Railway", "membrane": "Wagontrain", "cytoplasm": ("Drought", "streams"), "sky": "Pumpjacks"}
FLORA = [
    {"species": "Clematis", "element": "Time", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Hydrangea", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Cyclamen", "element": "Charge", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Ginkgo", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("SpanishDancer", "Charge", 4), ("Murex", "Space", 4), ("SandDollar", "Mass", 4), ("Cowfish", "Time", 4), ("Microraptor", "Charge", 4))]
HIVES = []
