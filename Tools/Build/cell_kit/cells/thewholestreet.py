"""A parade of balloons as big as houses going down a street, with fifty people holding on to each one.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "thewholestreet"
SEED = 3939
NAME = "Whatever You Do, Do Not Let Go"
DESCRIPTION = "That dog is as long as six buses. He is coming round the corner by the bank, and he has just looked in at somebody on the fifth floor, who was in the bath. There are fifty people under him, one on each string, all in the same hat, and they are not really holding him up. They are holding him down. There is a lady in front walking backwards, and when she waves both arms they all run. Behind him there is a teapot, and a fish, and a very big potato that was somebody famous. One year the duck filled up with rain in his hat, and he bent over and tipped it all on the band. Then at the end they undo the zips, and everybody lies down on top to squash them flat. It is the best bit. He goes very slowly, from the tail, and looks surprised."
ORIGIN = {
    "maker": "some very big rubber, and a day off",
    "today": "a dog as long as six buses",
    "needs": "fifty people in the same hat",
}
G0 = 456.0
H = W.frame([0.09, 0.98, -0.17], [0.97, -0.06, 0.24])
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


FLOOR = 484.0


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


def blob(w, c, f, u, sec, hue, second=None, n=8, thick=7):
    """Something round and full of air. sec is how far along, how thick, how high the middle is."""
    s = np.cross(u, f)
    for q, ((x0, r0, y0), (x1, r1, y1)) in enumerate(zip(sec, sec[1:])):
        for j in range(n):
            a = math.tau * (j + 0.5 * (q % 2)) / n
            o = s * math.cos(a) + u * math.sin(a)
            p0, p1 = c + f * x0 + u * y0 + o * r0, c + f * x1 + u * y1 + o * r1
            v = W.unit(p1 - p0)
            t = -s * math.sin(a) + u * math.cos(a)
            m = np.cross(v, t)
            m = m if m @ o > 0 else -m
            w.plate((p0 + p1) / 2, m, v, (math.tau * max(6, min(r0, r1) + 0.3 * abs(r1 - r0)) / n * 0.96, thick, np.linalg.norm(p1 - p0) * 0.94), second if second is not None and q % 2 else hue)


def held(w, q, ups, hue):
    """Not holding it up. Holding it down."""
    e, f = frame(q)
    for k, (x, y, r) in enumerate(ups):
        for z in (-1, 1):
            u, g = frame(q + x / 500)
            a = u * (FLOOR + 8) + Y * z * (44 + 34 * (k % 2))
            w.part = "people"
            person(w, a, u, g, hue, C if hue != C else A, (2.75, 2.5), 0.72)
            h = a + u * 62
            t = e * y + f * x * 0.86 + Y * z * r * 0.55
            for i in range(3):
                w.part = "string"
                w.plate(h + (t - h) * (i + 0.5) / 3, g, W.unit(t - h), (4, 4, np.linalg.norm(t - h) / 3 * 0.95), W.BLUE)


def dog(w):
    q = 0.55
    e, f = frame(q)
    s = np.cross(e, f)
    c = e * 742
    w.part = "balloon"
    blob(w, c, f, e, [(-228, 14, -16), (-190, 44, -6), (-120, 56, 6), (-40, 58, 14), (40, 58, 14), (112, 60, 8), (158, 44, 6)], B, None, 9)
    blob(w, c + f * 176 + e * 58, f, e, [(-46, 24, 0), (-22, 48, 0), (22, 48, 0), (58, 30, -8), (104, 24, -14), (116, 9, -14)], B, None, 8)
    for z in (-1, 1):
        for h in range(3):                                        # ears
            w.plate(c + f * (172 - 5 * h) + e * (78 - 27 * h) + s * z * (54 + 5 * h), W.unit(s * z + e * 0.2), e, (42, 9, 26), C)
        w.part = "eye"
        w.plate(c + f * 214 + e * 88 + s * z * 33, W.unit(s * z + f * 0.6), e, (16, 9, 18), C)
        w.part = "balloon"
        for x in (-150, 120):
            blob(w, c + f * x + s * z * 34 - e * 44, -e, f, [(0, 21, 0), (32, 19, 0), (52, 24, 6)], B, None, 6)
    w.plate(c + f * 300 + e * 48, f, s, (22, 16, 24), C)
    for h in range(4):
        w.plate(c - f * (236 + 12 * h) + e * (4 + 24 * h), f, W.unit(e - f * 0.5), (15, 15, 25), B)
    for j in range(9):                                            # a collar
        a = math.tau * j / 9
        o = s * math.cos(a) + e * math.sin(a)
        w.plate(c + f * 134 + e * 6 + o * 62, o, np.cross(f, o), (20, 8, 41), A)
    held(w, q, [(-190, 712, 40), (-120, 704, 50), (-50, 704, 50), (20, 704, 50), (90, 704, 50), (160, 716, 40)], A)


def teapot(w):
    q = 1.85
    e, f = frame(q)
    s = np.cross(e, f)
    c = e * 730
    w.part = "balloon"
    blob(w, c, e, f, [(-86, 40, 0), (-62, 80, 0), (-12, 104, 0), (36, 92, 0), (68, 50, 0), (80, 20, 0)], C, W.BLUE, 11)
    blob(w, c + e * 88, e, f, [(0, 13, 0), (14, 19, 0), (30, 8, 0)], A, None, 6)
    for i in range(4):                                            # spout
        blob(w, c + f * (98 + 23 * i) + e * (-22 + 24 * i), W.unit(f + e * 0.95), W.unit(e - f * 0.95), [(-13, 25 - 4 * i, 0), (17, 22 - 4 * i, 0)], C, None, 6)
    for i in range(7):                                            # and a handle
        a = 1.05 + 4.15 * i / 6
        v = -f * math.sin(a - math.pi / 2 + 0.0) if False else f * math.cos(a) + e * math.sin(a)
        w.plate(c - f * 116 + v * 50 + e * 6, v, np.cross(s, v), (17, 17, 38), A)
    held(w, q, [(-80, 660, 60), (-25, 650, 70), (30, 650, 70), (85, 660, 60)], B)


def fish(w):
    q = 3.0
    e, f = frame(q)
    s = np.cross(e, f)
    c = e * 745
    w.part = "balloon"
    blob(w, c, f, e, [(-120, 16, 0), (-84, 40, 0), (-34, 66, 0), (20, 72, 0), (66, 56, 0), (100, 26, 0)], A, W.BLUE, 9)
    for z in (-1, 1):
        for h in range(2):
            w.plate(c - f * (142 + 34 * h) + e * z * (24 + 28 * h), s, W.unit(-f + e * z * 0.9), (40, 12, 42), C)
        w.plate(c + f * 6 + s * z * 88 - e * 12, W.unit(e + s * z * 0.3), W.unit(s * z - f * 0.6), (38, 9, 50), C)
        w.part = "eye"
        w.plate(c + f * 70 + s * z * 50 + e * 18, W.unit(s * z + f * 0.5), e, (22, 10, 22), C)
        w.part = "balloon"
    for h in range(3):
        w.plate(c + f * (30 - 36 * h) + e * (88 - 8 * h), s, W.unit(e - f * 0.6), (32, 10, 40), C)
    held(w, q, [(-90, 706, 40), (-30, 690, 60), (30, 688, 60), (90, 706, 40)], C)


def potato(w):
    """It was somebody famous."""
    q = 4.1
    e, f = frame(q)
    s = np.cross(e, f)
    c = e * 760
    w.part = "balloon"
    blob(w, c, e, f, [(-104, 34, 6), (-76, 68, 6), (-20, 86, 0), (34, 72, -4), (82, 56, 0), (108, 26, 4)], B, None, 9)
    for z in (-1, 1):
        w.part = "eye"
        w.plate(c + f * 76 + s * z * 27 + e * 40, W.unit(f + s * z * 0.3), e, (22, 11, 28), A)
        w.part = "balloon"
        blob(w, c + s * z * 84 - e * 6, W.unit(s * z - e * 0.4), f, [(0, 17, 0), (34, 15, 0), (54, 21, 0)], B, None, 6)
        blob(w, c + s * z * 34 - e * 104, -e, f, [(0, 17, 0), (28, 16, 0), (42, 27, 12)], C, None, 6)
        w.part = "eye"
        w.plate(c + f * 92 + s * z * 17 - e * 16, f, W.unit(s * z + e * 0.5), (11, 9, 32), C)
    w.part = "balloon"
    w.plate(c + f * 94 + e * 14, f, e, (20, 24, 24), C)
    for j in range(8):                                            # a hat
        a = math.tau * j / 8
        o = f * math.cos(a) + s * math.sin(a)
        w.plate(c + e * 104 + o * 62, W.unit(e + o * 0.2), np.cross(e, o), (36, 8, 45), A)
        w.plate(c + e * 134 + o * 37, o, e, (28, 8, 50), A)
    held(w, q, [(-55, 660, 50), (0, 650, 70), (55, 660, 50)], A)


def duck(w):
    """He is going to tip it on the band."""
    q = 5.3
    e, f = frame(q)
    s = np.cross(e, f)
    c = e * 726
    w.part = "balloon"
    blob(w, c, f, e, [(-126, 14, 40), (-88, 44, 18), (-30, 74, 0), (32, 74, 0), (78, 46, 6), (94, 20, 10)], A, None, 9)
    h = c + f * 84 + e * 104
    blob(w, h, e, f, [(-54, 31, -6), (-30, 47, 0), (14, 47, 0), (44, 24, 0)], A, None, 8)
    for z in (-1, 1):
        w.plate(h + f * 66 + e * z * 8 - e * 6, W.unit(e * z + f * 0.2), s, (46, 9, 44), C)
        w.part = "eye"
        w.plate(h + f * 36 + s * z * 34 + e * 14, W.unit(s * z + f * 0.8), e, (15, 9, 17), C)
        w.part = "balloon"
        for i in range(3):
            w.plate(c + s * z * 80 - f * (12 + 28 * i) + e * (6 + 7 * i), W.unit(s * z + e * 0.2), W.unit(-f + e * 0.3), (48 - 9 * i, 9, 30), W.BLUE if i % 2 else A)
    for j in range(8):
        a = math.tau * j / 8
        g = W.unit(e + f * 0.55)
        x = W.unit(f - g * (f @ g))
        o = x * math.cos(a) + s * math.sin(a)
        w.plate(h + g * 62 + o * 48, W.unit(g + o * 0.7), np.cross(g, o), (27, 7, 35), B)
        w.plate(h + g * 84 + o * 31, o, g, (22, 7, 38), B)
    for i in range(7):
        w.part = "rain"
        w.plate(h + f * (92 + 7 * i) + e * (66 - 27 * i) + s * 9 * (i % 3 - 1), f, e, (9, 9, 21), A)
    held(w, q, [(-90, 670, 40), (-30, 652, 60), (30, 652, 60), (90, 680, 40)], B)


def band(w):
    for r in range(3):
        for i in range(3):
            u, g = frame(5.3 + 0.36 + 0.105 * r)
            a = u * (FLOOR + 8) + Y * (i - 1) * 62
            w.part = "people"
            person(w, a, u, g, C, B, (1.9, 1.7), 0.85)
            w.part = "drum"
            if i == 1:
                w.plate(a + u * 48 + g * 34, W.unit(u + g * 0.4), Y, (36, 24, 36), A)
            else:
                for h in range(3):
                    w.plate(a + u * (64 + 5 * h) + g * (26 + 19 * h), u, g, (9 + 8 * h, 9 + 8 * h, 17), A)
    u, g = frame(0.55 + 0.78)                                     # when she waves both arms they all run
    w.part = "people"
    person(w, u * (FLOOR + 8), u, -g, C, C, (2.8, 2.8), 1.0)


def street(w):
    """The fifth floor is the best place."""
    n = 26
    for i in range(n):
        q = math.tau * (i + 0.5) / n
        for z in (-1, 1):
            e, f = frame(q)
            floors = 3 + (i * 5 + (z > 0) * 3) % 3
            hue = (C, W.BLUE, B, A, W.BLUE)[(i * 2 + (z > 0)) % 5]
            b = math.tau * 484 / n
            for h in range(floors):
                r = 510 + 46 * h
                m = 3
                for j in range(m):
                    x = b * ((j + 0.5) / m - 0.5) * r / 500
                    w.part = "house"
                    if j == 1 and h > 0:                          # a window, and somebody in the bath
                        w.part = "window"
                        w.plate(e * (r - 15) + f * x + Y * z * 172, Y, f, (15, 11, b / m * 0.9), W.BLUE)
                        if (i + h) % 4 == 0:
                            w.part = "people"
                            person(w, e * (r - 6) + f * x + Y * z * 178, e, -Y * z, (A, C, B)[(i + h) % 3], W.BLUE, (2.7, 2.4), 0.36)
                    else:
                        w.plate(e * r + f * x + Y * z * 172, Y, f, (43, 12, b / m * r / 500 * 0.93), hue)
            top = 510 + 46 * floors - 20
            w.part = "roof"
            w.plate(e * top + Y * z * 206, W.unit(e + Y * z * 0.22), f, (84, 9, b * top / 500 * 0.92), B if hue != B else C)
            w.plate(e * (top + 7) + Y * z * 160, e, f, (20, 15, b * top / 500 * 0.95), hue)
            if (i + (z > 0)) % 3 == 0:                            # a water tank, on legs
                for j in range(6):
                    o = f * math.cos(math.tau * j / 6) + Y * math.sin(math.tau * j / 6)
                    w.part = "tank"
                    w.plate(e * (top + 60) + Y * z * 208 + o * 21, o, e, (21, 7, 42), W.BLUE)
                    w.plate(e * (top + 94) + Y * z * 208 + o * 12, W.unit(o + e * 0.9), np.cross(e, o), (27, 6, 13), C)
            for j in range(2):                                    # everybody has come
                u, g = frame(q + 0.055 * (2 * j - 1))
                w.part = "people"
                person(w, u * (FLOOR + 14) + Y * z * 140, u, -Y * z, (A, B, C)[(i + j) % 3], W.BLUE, (2.7, 0.5) if (i + j) % 2 else (0.5, 2.7), 0.62)


def rise(d):
    return 480 + 5 * math.sin(6 * (d @ X)) * math.sin(6 * (d @ Z))


def town(w):
    n = 60
    for i in range(n):
        e, s = frame(math.tau * (i + 0.5) / n)
        w.part = "road"
        for z in (-1, 0, 1):
            w.plate(e * FLOOR + Y * z * 78, e, s, (74 if z else 74, 11, math.tau * 480 / n * 0.95), W.BLUE if z else (C if i % 2 else W.BLUE))
        for z in (-1, 1):
            w.plate(e * (FLOOR + 6) + Y * z * 142, e, s, (48, 11, math.tau * 480 / n * 0.95), A)

    def paint(d, i, h):
        a = abs(d @ Y)
        if a < 0.50:
            return None
        path = abs(math.sin(3 * math.atan2(d @ Z, d @ X))) < 0.17
        return ("path", W.BLUE, False, 0) if path else ("park", B if h % 2 else A, (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 28, paint)
    for i in range(18):
        z = 1 if i % 2 else -1
        d = dirn(2.39996 * i, z * (0.80 + 0.09 * (i // 2 % 8)))
        round_tree(w, d * (rise(d) + 6), d, 1.0 + 0.4 * ((i * 0.618) % 1), (A, C, B)[i % 3])


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    dog(w)
    teapot(w)
    fish(w)
    potato(w)
    duck(w)
    band(w)
    street(w)
    town(w)
    core(w)
    air.fill(w, "balloon", "flags", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="drum")
    land.first(w, "people", "eye", "rain", "balloon", "string", "drum", "tank", "window", "house", "roof", "trunk", "leaf", "road", "path", "park", "core")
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
    "whole": look(frame(0.9)[0] * 860 + Y * 720, frame(0.7)[0] * 420, 106, frame(0.7)[0]),
    "dog": look(frame(1.35)[0] * 700 + Y * 40, frame(0.75)[0] * 720, 106, frame(1.0)[0]),
    "under": look(frame(0.1)[0] * 560 + Y * 20, frame(0.8)[0] * 690, 108, frame(0.4)[0]),
    "teapot": look(frame(2.55)[0] * 760 + Y * 120, frame(1.95)[0] * 720, 104, frame(2.2)[0]),
    "duck": look(frame(5.3 + 0.78)[0] * 660 - Y * 60, frame(5.3)[0] * 750, 106, frame(5.6)[0]),
    "far": look(frame(3.6)[0] * 860 + Y * 720, frame(3.5)[0] * 420, 106, frame(3.5)[0]),
}
PARTS = {"nucleus": "Balloons", "membrane": "Slowtown", "cytoplasm": ("Fanfare", "streams"), "sky": "Settingthepace"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "Bromeliad", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Spoonbill", "Space", 5), ("Paradisaea", "Mass", 4), ("ViolinBeetle", "Time", 4), ("Macaw", "Time", 3), ("Penguin", "Mass", 4))]
HIVES = []
