"""A little boat full of people in blue raincoats, going up to a waterfall the shape of a horseshoe.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "youwillgetwet"
SEED = 4205
NAME = "On Your Left You Will See Nothing"
DESCRIPTION = "A little boat full of people in blue raincoats, going up to a waterfall the shape of a horseshoe. The water comes down on three sides of them. The man with the microphone has turned the engine up as high as it goes and the boat is standing still. Nobody can hear what he is saying."
ORIGIN = {
    "maker": "a river that has come to a corner",
    "today": "a little boat, and a loud man",
    "needs": "your coat done up",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.24], [0.93, 0.02, 0.36])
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


def bar(w, a, b, n, th, team, other=None):
    """A straight thing from here to there."""
    v = W.unit(b - a)
    L = np.linalg.norm(b - a)
    s = W.tangent_pair(v)[0]
    for i in range(n):
        w.plate(a + v * L * (i + 0.5) / n, s, v, (th, th, L / n * 0.93), team if other is None or i % 2 else other)


def turned(d, hint):
    """A way to look, lying flat on the ground at d."""
    return W.unit(hint - d * (hint @ d))


UP = Y
F, S = X, Z
R = 464.0
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


HI = 214.0
RIM = 0.60


def gorge(d):
    # how far outside the water you are
    x, z = d @ F, d @ S
    if d @ UP < 0 and x < 0:
        return 9.0
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    if x > 0:
        return abs(math.asin(max(-1.0, min(1.0, z)))) - RIM * (0.86 if d @ UP > 0 else 0.86)
    return r - RIM * (1 - 0.14 * abs(z) / max(1e-6, math.hypot(x, z)))


def rise(d):
    g = gorge(d)
    r = math.acos(max(-1.0, min(1.0, d @ UP)))
    if g < 0:
        return R - 12
    top = HI * (1.0 if r < 1.25 else max(0.0, 1 - (r - 1.25) / 0.7))
    return R - 4 + top + 8 * math.sin(6 * d @ S)


def lip(t):
    # round the horseshoe, t from -1 to 1
    q = 2.05
    if abs(t) * q <= math.pi / 2:
        a = math.pi - t * q
        r = RIM * (1 - 0.14 * abs(math.sin(a)))
        return spot(a, r)
    m = 1 if t > 0 else -1
    x = (abs(t) * q - math.pi / 2) * 0.62
    z = math.sin(RIM * 0.86) * m
    return W.unit(S * z + math.sqrt(1 - z * z) * (UP * math.cos(x) + F * math.sin(x)))


def falls(w):
    n = 62
    for i in range(n):
        t = -1 + 2 * (i + 0.5) / n
        d = lip(t)
        s = W.unit(lip(min(1, t + 0.02)) - lip(max(-1, t - 0.02)))
        o = np.cross(s, d)                                        # out, over the edge
        if o @ (UP * 1.0 + F * 0.35 - d * (d @ (UP + F * 0.35))) < 0:
            o = -o
        wide = np.linalg.norm(lip(t + 1.0 / n) - lip(t - 1.0 / n)) * (R + 130) * 0.95
        z = 7 * math.sin(2.3 * i) + 5 * math.sin(0.9 * i)
        w.part = "fall"
        w.plate(d * (R + HI + 4) - o * 28, W.unit(d + o * 0.15), s, (56, 11, wide), (A, W.BLUE, A)[i % 3])
        for h in range(5):
            y = HI - 14 - 43 * h
            w.plate(d * (R + y) + o * (16 + z + 15 * math.sqrt(h)), W.unit(o + d * (0.42 - 0.09 * h)), s, (43, 11, wide * (1 - 0.02 * h)), (A, W.BLUE, A, W.BLUE)[(i + (h == 2)) % 4])
        if i % 2 == 0:                                            # and then it all comes up again
            w.part = "spray"
            for h in range(3):
                w.plate(d * (R + 14 + 34 * h) + o * (72 + 26 * h + 12 * math.sin(3 * i + h)), W.unit(o + d * math.sin(i + h)), W.unit(s + d * 0.5 * math.cos(i)), (25 - 4 * h, 8, 31 - 5 * h), W.BLUE)


def boat(w):
    c = UP * (R + 6) - F * 20
    f, s = -F, np.cross(UP, -F)
    u = W.unit(UP + F * 0.10)

    def at(x, z, y):
        return c + f * x + s * z + u * y
    w.part = "hull"
    for m in (-1, 1):
        for i in range(8):
            x = -110 + 31 * i
            q = 52 if i < 4 else 52 - 2.9 * (i - 3) ** 2
            g = 0 if i < 4 else -5.8 * (i - 3.5) / 31
            for h in range(2):
                w.plate(at(x, m * (q - 7 + 7 * h), 14 + 24 * h), W.unit(s * m - f * g * 1.0 - u * 0.2), W.unit(f + s * m * g), (23, 9, 30), (C, C)[h])
    w.plate(at(-126, 0, 26), -f, s, (46, 9, 96), C)
    w.part = "deck"
    for i in range(7):
        x = -104 + 33 * i
        w.plate(at(x, 0, 34), u, s, (31, 8, 84 if i < 4 else 84 - 5 * (i - 3) ** 2), W.BLUE)
    for i in range(4):
        w.plate(at(-96 + 34 * i, 0, 100), u, s, (32, 8, 88), B)
    for i in range(5):
        for m in (-1, 1):
            stick(w, at(-108 + 33 * i, m * 40, 38), at(-108 + 33 * i, m * 40, 96), 7, 7, B)
            stick(w, at(-108 + 33 * i, m * 42, 104), at(-108 + 33 * i, m * 42, 134), 5, 5, C)
    for m in (-1, 1):
        for i in range(4):
            stick(w, at(-108 + 33 * i, m * 42, 134), at(-75 + 33 * i, m * 42, 134), 6, 6, C)
    w.part = "house"
    for m in (-1, 1):
        w.plate(at(-80, m * 20, 128), s, f, (42, 7, 42), C)
    w.plate(at(-57, 0, 122), f, s, (30, 7, 34), C)
    w.plate(at(-80, 0, 154), u, f, (54, 8, 56), A)
    stick(w, at(-104, 0, 106), at(-112, 0, 186), 20, 20, B)
    w.part = "coat"
    k = 0
    for y, xs, zs in ((40, (-84, -52, -20, 14, 48, 80), (-26, 0, 26)), (106, (-28, 4), (-28, -4, 22))):
        for x in xs:
            for z in zs:
                if x > 60 and z:
                    continue
                k += 1
                raincoat(w, at(x, z, y), u, W.unit(f + s * 0.4 * math.sin(k)), 0.72 + 0.1 * math.sin(2.2 * k), k)


def raincoat(w, c, u, f, k, n):
    # you cannot tell who anybody is
    s = np.cross(u, f)
    w.part = "coat"
    for i in range(3):
        w.plate(c + u * (9 + 17 * i) * k, f, u, ((34 - 6 * i) * k, (22 - 3 * i) * k, 16 * k), A)
    hoop(w, c + u * 66 * k, u, f, 9 * k, 5, 20 * k, 6 * k, (A, A, A, A, W.BLUE), 0.0, 0.5)
    w.plate(c + u * 80 * k, u, f, (15 * k, 7 * k, 15 * k), A)
    if n % 3 == 0:
        for m in (-1, 1):
            stick(w, c + (u * 44 + s * m * 16) * k, c + (u * 78 + s * m * 28 + f * 8) * k, 8 * k, 8 * k, A)


def wake(w):
    w.part = "wake"
    for i in range(16):
        for m in (-1, 1):
            d = W.unit(UP * R + F * (115 + 32 * i) + S * m * (45 + 15 * i))
            w.plate(d * (R + 7 + 5 * math.sin(i)), d, turned(d, F + S * m * 0.45), (17 + i, 9, 27), W.BLUE if i % 2 else A)
    for i in range(9):
        d = W.unit(UP * R + F * (125 + 34 * i))
        w.plate(d * (R + 6), d, turned(d, F), (34 + 4 * i, 8, 26), W.BLUE)


def bow(w):
    # and there is always one of these
    c = UP * (R + 40) + F * 205
    for h in range(3):
        r = 330 + 27 * h
        for i in range(34):
            a = math.pi * (i + 0.5) / 34
            o = S * math.cos(a) + UP * math.sin(a)
            p = c + o * r
            if np.linalg.norm(p) < rise(W.unit(p)) + 14:
                continue
            w.part = "bow"
            w.plate(p, F, W.unit(-S * math.sin(a) + UP * math.cos(a)), (25, 9, math.pi * r / 34 * 0.95), (B, A, C)[h])


def onlookers(w):
    # the dry ones
    for i in range(20):
        m = 1 if i % 2 else -1
        x = -0.30 + 0.125 * (i // 2)
        z = math.sin(RIM * 0.86 + 0.10) * m
        d = W.unit(S * z + math.sqrt(1 - z * z) * (UP * math.cos(x) + F * math.sin(x)))
        if gorge(d) < 0.03:
            continue
        c = d * (rise(d) + 2)
        f = turned(d, -S * m)
        t = turned(d, F)
        if i % 4 < 2:
            person(w, c - f * 12, d, f, (C, B, A)[i % 3], (B, A)[i % 2], ((0.3, 2.6), (0.4, 0.4))[i % 2], 0.6)
        else:
            w.part = "umbrella"
            person(w, c - f * 12, d, f, (B, C)[i % 2], (A, C)[i % 2], (0.4, 1.9), 0.6)
            w.part = "umbrella"
            hoop(w, c - f * 12 + d * 88, d, f, 25, 7, 32, 6, (B, C), 1.6)
        w.part = "rail"
        for y in (16, 34):
            w.plate(c + f * 20 + d * y, f, t, (6, 6, 66), B)
        w.plate(c + f * 20 + d * 20, f, d, (7, 7, 40), B)


def wood(w):
    for n in range(60):
        z = 1 - 2 * ((n * 0.7549) % 1.0)
        a = math.tau * ((n * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if gorge(d) < 0.2 or d @ UP > 0.2 and d @ F < -0.3 and abs(d @ S) < 0.3:
            continue
        k = 0.8 + 0.5 * ((n * 0.618) % 1.0)
        c = d * (rise(d) - 3)
        w.part = "fir"
        w.plate(c + d * 14 * k, F, d, (12, 12, 32 * k), C)
        for h in range(3):
            hoop(w, c + d * (42 + 32 * h) * k, d, F if abs(d @ F) < 0.9 else S, (33 - 10 * h) * k, 7 - h, 34 * k, 7, (B, B, W.BLUE), 0.6, 0.5 * (h % 2))


def country(w):
    def paint(d, i, h):
        g = gorge(d)
        if g < 0:
            return ("water", W.BLUE if (i + 2 * h) % 4 else A, (i + 2 * h) % 5 == 0, 0)
        if 0 < g < 0.075:
            return None
        if d @ F < 0 and abs(d @ S) < 0.34 and d @ UP > -0.4:     # the river, not suspecting anything
            return ("river", A if (i + h) % 3 else W.BLUE, False, 0)
        return ("grass", (W.BLUE, B, W.BLUE, C)[int(2 + 2 * math.sin(4 * d @ F + 2) * math.cos(5 * d @ S + 1) + 1.2 * math.sin(3 * d @ UP)) % 4], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    boat(w)
    falls(w)
    wake(w)
    bow(w)
    onlookers(w)
    wood(w)
    country(w)
    core(w)
    air.fill(w, "drop", "river", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="gulls")
    land.first(w, "coat", "man", "umbrella", "rail", "house", "hull", "deck", "bow", "fall", "wake", "fir", "spray", "river", "water", "grass", "core")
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
    "whole": look(F * 900 + S * 220 + UP * 800, UP * 560, 104, UP),
    "boat": look(UP * 640 + F * 330 + S * 70, UP * 590 - F * 150, 104, UP),
    "aboard": look(UP * 690 + F * 150 - S * 22, UP * 610 - F * 300, 104, UP),
    "edge": look(-F * 420 + S * 120 + UP * 680, UP * 470 + F * 100, 104, UP),
    "low": look(spot(0.0, 1.05) * 500, UP * 600, 104, UP),
    "far": look(-F * 760 - S * 620 + UP * 560, UP * 380, 104, UP),
}
PARTS = {"nucleus": "Parasols", "membrane": "Onlyashower", "cytoplasm": ("Downpour", "clumps"), "sky": "Thunderhead"}
FLORA = [
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.28},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Macrochelys", "Mass", 4), ("Sturgeon", "Space", 4), ("Jacana", "Charge", 4), ("TreeFrog", "Time", 4), ("Anhinga", "Time", 4))]
HIVES = []
