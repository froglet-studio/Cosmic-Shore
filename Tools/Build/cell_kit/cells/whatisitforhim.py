"""A whole palace wrapped up in silver cloth and tied with rope like a parcel.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "whatisitforhim"
SEED = 4172
NAME = "You Will Never Guess What It Is"
DESCRIPTION = "It has taken twenty four years to get them to say yes. A hundred climbers came down the front of it with the cloth, and then they did it up with orange rope, sixteen kilometres of it. It is the same shape as it was, only you have to look at it now. The wind gets in, and the whole building breathes. It is for two weeks, and then they are going to take it all off and nobody will have a bit of it left. You can touch it. Go along between the cloth and the wall."
ORIGIN = {
    "maker": "a palace, and twenty four years of asking",
    "today": "a hundred climbers, and sixteen kilometres of orange rope",
    "needs": "a fortnight. Then it all comes off",
}
G0 = 456.0
H = W.frame([0.24, 0.94, 0.24], [0.92, 0.04, -0.39])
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
LEV = R + 6.0
AX, AZ = 190.0, 258.0                                             # half of how big it is
TALL = 262.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def pleats(w, p0, p1, h0, h1, out, k0=0, door=None):
    """silver, and it moves about"""
    L = np.linalg.norm(p1 - p0)
    n = round(L / 21)
    v = W.unit(p1 - p0)
    rows = round((h1 - h0) / 46)
    H = (h1 - h0) / rows
    for i in range(n):
        for h in range(rows):
            t = (i + 0.5) / n * L
            if door and abs(t - door) < 54 and h < 2:
                continue
            blow = 9 * math.sin(0.5 * i + 0.8 * h + k0)
            tilt = 0.75 * (-1) ** i
            nrm = W.unit(out + v * tilt)
            w.part = "cloth"
            w.plate(p0 + v * t + UP * (h0 + H * (h + 0.5)) + out * blow, nrm, UP, (24, 5, H * 0.96), W.BLUE if i % 2 else A if (i // 2 + h) % 9 == 0 else W.BLUE)
    for h in range(1, rows):                                      # and that is the rope
        m = round(L / 42)
        for i in range(m):
            if door and abs((i + 0.5) / m * L - door) < 70 and h < 3:
                continue
            w.part = "rope"
            w.plate(p0 + v * (i + 0.5) / m * L + UP * (h0 + H * h) + out * 25, out, v, (8, 7, L / m * 0.96), C)


def wrapping(w):
    c = UP * LEV
    for m in (-1, 1):
        pleats(w, c + F * m * AX - S * (AZ - 62), c + F * m * AX + S * (AZ - 62), 0, TALL, F * m, m, (AZ - 62) if m > 0 else None)
        pleats(w, c + S * m * AZ - F * (AX - 62), c + S * m * AZ + F * (AX - 62), 0, TALL, S * m, 2 * m, (AX - 62))
        for e in (-1, 1):                                         # four towers, one in every corner. You can tell
            q = c + F * m * (AX - 14) + S * e * (AZ - 14)
            for j in range(12):
                g = math.tau * j / 12
                o = F * math.cos(g) + S * math.sin(g)
                t = np.cross(UP, o)
                for h in range(8):
                    if o @ (F * m) < -0.3 and o @ (S * e) < -0.3 and h < 6:
                        continue
                    w.part = "cloth"
                    w.plate(q + o * 52 + UP * (23 + 46 * h), W.unit(o + t * 0.6 * (-1) ** j), UP, (27, 5, 44), W.BLUE)
                    if h % 2 and j % 1 == 0:
                        w.part = "rope"
                        w.plate(q + o * 66 + UP * (46 * h), o, t, (8, 7, 31), C)
                w.part = "cloth"
                if j % 2:
                    w.plate(q + o * 30 + UP * 382, W.unit(UP + o * 0.7), W.unit(o - UP * 0.7), (24, 5, 56), W.BLUE)
            w.part = "rope"
            w.plate(q + UP * 412, UP, F, (17, 14, 17), C)
    for i in range(7):                                            # over the top. That lump is a dome
        for j in range(9):
            x, z = (i - 3) * 47, (j - 4) * 47
            r = math.hypot(x, z)
            lift = 118 * math.exp(-(r / 88) ** 2)
            n = W.unit(UP + (F * x + S * z) * 118 * 2 / 88 ** 2 * math.exp(-(r / 88) ** 2) if r > 1 else UP)
            w.part = "cloth"
            w.plate(P(x, z, TALL + 10 + lift + 5 * math.sin(2 * i + 3 * j)), n, turned(n, F), (45, 5, 45 + 13 * (35 < r < 120)), W.BLUE if (i + j) % 5 else A)
    for j in range(10):
        g = math.tau * j / 10
        o = F * math.cos(g) + S * math.sin(g)
        w.part = "rope"
        w.plate(P(0, 0, TALL + 76) + o * 88, o, np.cross(UP, o), (9, 8, 52), C)


def palace(w):
    """nobody is supposed to say"""
    bx, bz = AX - 84, AZ - 84
    for h in range(5):
        z = 26 + 48 * h
        for m in (-1, 1):
            for i in range(7):
                y = (i - 3) * bz * 2 / 7
                w.part = "wall"
                w.plate(P(m * bx, y, z), F, UP, (bz * 2 / 7 * 0.94, 12, 46), B)
                w.part = "window"
                w.plate(P(m * (bx + 9), y, z + 2), F, UP, (17, 5, 29), A)
                w.part = "sill"
                w.plate(P(m * (bx + 11), y, z - 19), F, S, (6, 9, 34), C)
            for i in range(4):
                x = (i - 1.5) * bx * 2 / 4
                w.part = "wall"
                w.plate(P(x, m * bz, z), S, UP, (bx * 2 / 4 * 0.92, 12, 46), B)
                w.part = "window"
                w.plate(P(x, m * (bz + 9), z + 2), S, UP, (17, 5, 29), A)


def climbers(w):
    for k in range(18):
        m = 1 if k % 2 else -1
        z = -150 + 38 * (k // 2)
        h = 60 + 62 * ((k * 3) % 4)
        x = m * (AX + 40)
        w.part = "climber"
        q = P(x, z, h)
        w.plate(q + UP * 24, F, UP, (20, 15, 30), A if k % 3 else B)
        w.plate(q + UP * 47, F, UP, (14, 14, 14), C)
        for e in (-1, 1):
            w.plate(q + S * e * 9 - F * m * 9, S, W.unit(UP + F * m * 0.7), (8, 8, 28), W.BLUE)
        n = max(1, round((TALL + 14 - h - 52) / 46))
        for i in range(n):
            w.part = "line"
            w.plate(P(x - m * 2, z, h + 58 + (TALL + 6 - h - 58) * (i + 0.5) / n), F, UP, (4, 4, (TALL + 6 - h - 58) / n * 0.95), B)


def crowd(w):
    for i in range(11):
        for j in range(15):
            x, z = (i - 5) * 47, (j - 7) * 47
            if math.hypot(x / 1.0, z / 1.3) > 270:
                continue
            w.part = "floor"
            w.plate(P(x, z, -7), UP, F, (45, 12, 45), W.BLUE if (i + j) % 3 else B)
    for k in range(30):
        a = math.tau * k / 30
        r = 0.76 + 0.10 * (k % 3)
        d = spot(a, r)
        if abs(math.sin(a)) * 0 + 0 > 1:
            continue
        w.part = "people"
        person(w, d * (R + 3), d, turned(d, UP), (A, C, W.BLUE, B)[k % 4], (C, B, A)[k % 3], ((0.6, 2.6), (0.6, 0.6), (1.4, 0.6))[k % 3], 0.70)


def park(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if z > 0.46 or any(d @ q > math.cos(0.225) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 1)
        for h in range(2):
            w.part = "tree"
            w.plate(c + d * (17 + 32 * h), f, d, (14, 14, 31), W.BLUE)
        for h in range(3):
            r = (30, 38, 24)[h]
            for j in range(6):
                g = math.tau * (j + 0.5 * h) / 6
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "leaves"
                w.plate(c + d * (74 + 28 * h) + o * r, W.unit(o + d * 0.5 * (h - 1)), W.unit(np.cross(d, o)), (29, 8, r * 0.96), (B, C, A)[n % 3])

    def paint(d, i, h):
        return ("grass", (B, W.BLUE, C, W.BLUE)[(i // 2 + h) % 4] if d @ UP < 0.55 else W.BLUE if (i + h) % 4 else C, d @ UP < 0.4 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 10, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    climbers(w)
    wrapping(w)
    palace(w)
    crowd(w)
    park(w)
    core(w)
    air.fill(w, "parcel", "rope", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="hat")
    land.first(w, "climber", "line", "rope", "cloth", "sill", "window", "wall", "people", "tree", "leaves", "floor", "grass", "core")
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
    "whole": look(F * 860 + S * 560 + UP * 860, UP * 580, 104, UP),
    "front": look(P(560, 30, 110), P(AX, 0, 150), 104, UP),
    "between": look(P(AX - 44, -212, 100), P(AX - 44, 150, 112), 104, UP),
    "climber": look(P(AX + 190, -212, 250), P(AX + 30, 40, 170), 104, UP),
    "top": look(P(300, 330, 470), P(0, 0, 300), 104, UP),
    "far": look(F * -720 + S * 760 + UP * 340, UP * 440, 104, UP),
}
PARTS = {"nucleus": "Windings", "membrane": "Potholers", "cytoplasm": ("Linen", "layers"), "sky": "Twilight"}
FLORA = [
    {"species": "PowderPuff", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "PussyWillow", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Peacock", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cotton", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Caprella", "Mass", 4), ("Pseudobiceros", "Time", 4), ("Pteridophora", "Charge", 4), ("Cassida", "Mass", 3), ("PeacockSpider", "Space", 4))]
HIVES = []
