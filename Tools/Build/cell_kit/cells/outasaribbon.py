"""A red hot brick of steel going round and round through rollers, longer and thinner every time.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "outasaribbon"
SEED = 3790
NAME = "It Goes In as a Brick and Comes Out as a Ribbon"
DESCRIPTION = "At one end there is a bucket as big as a house, and they tip it, and what comes out is steel, and it is so bright that you have to look at it through a piece of blue glass. It sets into a brick. Then the brick goes in between two rollers that are nearly touching, and it comes out flatter and longer and in more of a hurry. Then there are two more rollers. There are thirteen pairs of them. It is the same amount of steel all the way along, so every time that it gets thinner it has to go faster, and by the end the brick is a ribbon half a mile long and it is going as fast as a train. The man at the end has to roll it up. He has never once looked round. Do not fly too close to it."
ORIGIN = {
    "maker": "a bucket as big as a house",
    "today": "the same amount of steel, all the way along",
    "needs": "a man who has not looked round",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.95, -0.16, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


TURNS, STANDS = 2.35, 13


def path(g):
    """In from the outside, round and round, and down."""
    q = math.tau * TURNS * g
    r = 950 - 385 * max(0.0, g) ** 0.9
    return frame(q)[0] * r + Y * (215 - 485 * g)


def going(g):
    p = path(g)
    f = W.unit(path(g + 0.0015) - path(g - 0.0015))
    s = W.unit(np.cross(Y, f))
    return p, f, np.cross(f, s), s


def shape(g):
    """How wide it is and how thick. It only changes where there are rollers."""
    k = min(STANDS, int(max(0.0, g) * (STANDS + 1))) / STANDS
    return 66 + 78 * k, 66 * (1 - k) ** 1.5 + 8


def even(n):
    P = np.stack([path(g) for g in np.linspace(0, 1, 4001)])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    return np.interp(np.linspace(0, d[-1], n), d, np.linspace(0, 1, 4001)), d[-1]


def steel(w):
    n = 176
    G, L = even(n + 1)
    for i in range(n):
        g = (G[i] + G[i + 1]) / 2
        p, f, u, s = going(g)
        a, b = shape(g)
        if b > 24:                                                # a brick, so it has sides
            w.part = "steel"
            w.plate(p, u, f, (a, b, L / n * 0.985), C)
        else:
            w.part = "steel"
            w.plate(p + u * 0.5, u, f, (a, max(9, b), L / n * 0.985), C)
        w.part = "table"
        if i % 2 == 0:                                            # little rollers underneath, that carry it
            w.plate(p - u * (b / 2 + 14), u, s, (15, 14, a + 44), W.BLUE)
        for z in (-1, 1):
            w.plate(p + s * z * (a / 2 + 32) - u * (b / 2 + 10), s, f, (30, 9, L / n * 0.985), W.BLUE if i % 4 else A)


def stands(w):
    for k in range(STANDS):
        g = (k + 1) / (STANDS + 1)
        p, f, u, s = going(g)
        a, b = shape(g)
        a = max(a, 80)
        w.part = "roller"
        for z in (-1, 1):
            for r, off in ((26, b / 2 + 27), (38, b / 2 + 94)):   # a small one that touches it, and a big one to lean on the small one
                c = p + u * z * off
                for j in range(8):
                    x = math.tau * (j + 0.5) / 8
                    e = u * math.cos(x) + f * math.sin(x)
                    w.plate(c + e * (r - 5), e, s, (math.tau * r / 8 * 0.86, 8, a + 26), A if r > 30 else W.BLUE)
        w.part = "frame"
        H = b / 2 + 146
        for z in (-1, 1):
            c = p + s * z * (a / 2 + 38)
            for y in (-1, 1):
                w.plate(c + f * y * 48, s, u, (24, 24, 2 * H), B)
            for y in (-1, 1):
                w.plate(c + u * y * (H + 9), u, f, (24, 26, 122), B)
        w.plate(p + u * (H + 33), u, s, (54, 17, a + 98), B)
        w.part = "spark"
        for j in range(9):
            x = 2.4 * j
            c = p + f * (62 + 9 * j) + s * (a / 2 + 12 + 5 * j) * math.cos(x) + u * (18 + 9 * j) * abs(math.sin(x))
            d = W.unit(f + u * math.sin(x) + s * math.cos(x))
            w.plate(c, W.tangent_pair(d)[0], d, (6, 6, 22), C)


def ladle(w):
    """The bucket, tipping, and what comes out."""
    p, f, u, s = going(0.0)
    c = p - f * 150 + Y * 150
    a = W.unit(Y + f * 0.85)                                      # which way up it is
    x = W.unit(np.cross(a, s))
    w.part = "bucket"
    for h in range(4):
        r = 78 + 9 * h
        for j in range(12):
            t = math.tau * (j + 0.5 * (h % 2)) / 12
            e = x * math.cos(t) + s * math.sin(t)
            w.plate(c + a * (-68 + 44 * h) + e * r, W.unit(e - a * 0.2), a, (math.tau * r / 12 * 0.94, 14, 42), B if h != 2 else W.BLUE)
    for j in range(3):
        w.plate(c - a * 94 + s * (j - 1) * 46, a, x, (44, 12, 120), B)
        w.plate(c + a * 34 + s * (j - 1) * 48, a, x, (46, 12, 130), C)
    w.part = "hook"
    for z in (-1, 1):
        for h in range(3):
            w.plate(c + s * z * 122 + Y * (24 + 58 * h), s, Y, (24, 12, 56), A)
    w.plate(c + Y * 186, Y, s, (34, 24, 268), A)
    w.part = "pour"
    for j in range(7):
        t = j / 6
        q = c + a * 70 + f * (88 + 40 * t) + Y * (-30 * t - 120 * t * t)
        w.plate(q, W.unit(f + Y * 0.3), W.unit(-Y + f * (0.6 - 0.5 * t)), (52 - 14 * t, 17, 30), C)


def coil(w):
    """Where it all gets rolled up, and the man who has not looked round."""
    p, f, u, s = going(1.0)
    c = p + f * 92 - u * 78
    w.part = "coil"
    for h in range(3):
        r = 40 + 19 * h
        m = 9 + 4 * h
        for j in range(m):
            t = math.tau * j / m
            e = f * math.cos(t) + u * math.sin(t)
            w.plate(c + e * r, e, s, (math.tau * r / m * 0.88, 10, 132), C if h % 2 == 0 else W.BLUE)
    w.part = "people"
    person(w, c + f * 150 - u * 96, Y, f, B, A, (1.5, 1.5), 1.0)
    w.plate(c + f * 150 - u * 103, Y, f, (90, 9, 110), W.BLUE)
    for k, (g, z, arms) in enumerate(((0.10, 1, (2.4, 0.3)), (0.22, 1, (0.4, 0.4)), (0.37, 1, (1.5, 1.5)), (0.52, 1, (0.3, 2.7)), (0.66, 1, (0.4, 0.4)))):
        p, f, u, s = going(g)
        a, b = shape(g)
        c = p + s * z * (a / 2 + 98) - Y * (b / 2 + 26)
        w.part = "stage"
        w.plate(c - Y * 6, Y, f, (74, 9, 190), W.BLUE)
        w.part = "people"
        person(w, c, Y, -s * z, (A, B)[k % 2], C, arms, 0.85)


def floor(w):
    w.part = "floor"
    for g in range(8):
        r = 460 + 74 * g
        n = round(math.tau * r / 92)
        for i in range(n):
            q = math.tau * (i + 0.5 * (g % 2)) / n
            o, t = frame(q)
            p = o * r - Y * 470
            if np.linalg.norm(p) > 1130:
                continue
            w.plate(p, Y, t, (70, 9, math.tau * r / n * 0.95), W.BLUE if (g + i // 3) % 3 else A)
            if g == 3 and i % 2 == 0:
                w.sow(p + Y * 8, Y, (W.BED, W.CLIMB, W.LEDGE)[i // 2 % 3])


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


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if int(q / math.tau * 32) % 4 else (B, 0))


def build(w):
    coil(w)
    ladle(w)
    stands(w)
    steel(w)
    floor(w)
    core(w)
    land.first(w, "people", "pour", "bucket", "hook", "roller", "steel", "coil", "frame", "spark", "table", "stage", "floor", "core")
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




def by(g, up, side=0.0):
    p, f, u, s = going(g)
    return p + u * up + s * side


SHOTS = {
    "whole": look(eye(0.8, 760, 830), Y * -60, 110, X),
    "line": look(by(0.05, 150, 60), by(0.14, 30), 104, Y),
    "rollers": look(by(0.245, 90, 210), by(0.2857, 0), 98, Y),
    "ladle": look(by(0.06, 220, 170), by(0.0, 130) - going(0.0)[1] * 120, 102, Y),
    "ribbon": look(by(0.742, 75), by(0.80, 0), 104, Y),
    "man": look(by(0.965, 250), by(1.0, -70), 104, Y),
}
PARTS = {"nucleus": "Peel", "membrane": "Bigdipper", "cytoplasm": ("Redrag", "streams"), "sky": "Millchimneys"}
FLORA = [
    {"species": "Welwitschia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "TortoisePlant", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.54},
    {"species": "DragonTree", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hoodia", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chlamyphorus", "Space", 4), ("Orycteropus", "Charge", 4), ("Gazelle", "Time", 4), ("Litocranius", "Mass", 4), ("AntLion", "Charge", 4))]
HIVES = []
