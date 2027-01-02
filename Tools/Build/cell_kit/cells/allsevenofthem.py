"""A town with a river and two islands and seven bridges, and a ribbon that goes over six of them.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "allsevenofthem"
SEED = 3720
NAME = "Nobody Has Managed It Yet"
DESCRIPTION = "There are seven bridges. On Sunday afternoons the whole town goes for a walk, and what they try to do is to go over every bridge once, and not one of them twice. It sounds easy. Everybody has got as far as six. You come round the last corner, feeling pleased, and there is the seventh bridge, and you are on the wrong side of it. The baker says that it was done once by his uncle. Then somebody wrote to a clever man in another town, and he did not even come and look. He counted how many bridges there were to each bit of land, on his fingers, and wrote back and said go home. Each bit has an odd number. The ribbon shows how far you can get. Try it, there is nobody watching."
ORIGIN = {
    "maker": "four bits of land and a river",
    "today": "an odd number of bridges to every one of them",
    "needs": "Sunday, after lunch",
}
G0 = 456.0
H = W.frame([0.16, 0.95, 0.26], [0.96, -0.10, -0.26])
X, Z, Y = H[:, 0], H[:, 1], H[:, 2]
A, B, C = W.TEAMS


def eye(q, r, y):
    return (X * math.cos(q) + Z * math.sin(q)) * r + Y * y


def frame(q):
    return X * math.cos(q) + Z * math.sin(q), Z * math.cos(q) - X * math.sin(q)


def at(q, r, t):
    """q round, r out, t up or down as an angle."""
    return (frame(q)[0] * math.cos(t) + Y * math.sin(t)) * r


BED, BANK = 470.0, 572.0
# the two islands, on the river, as (round, up, how long, how wide)
ISLES = ((0.0, 0.0, 0.40, 0.21), (1.42, 0.0, 0.62, 0.21))
WATER = 0.46                                                      # how far the river goes on each side of the middle


def shore(q):
    """The river gets wide where the islands are, and is narrow all the rest of the way round."""
    d = (q - 0.75 + math.pi) % math.tau - math.pi
    return 0.20 + (WATER - 0.20) / (1 + math.exp((abs(d) - 1.75) / 0.13)) + 0.018 * math.sin(7 * q)


def isle(q, lat, grow=0.0):
    for k, (a, b, L, H) in enumerate(ISLES):
        d = (q - a + math.pi) % math.tau - math.pi
        if (abs(d) / (L + grow)) ** 3 + (abs(lat - b) / (H + grow)) ** 3 < 1:
            return k
    return None


def land_(w):
    """The river, and the four bits of land, one colour to each."""
    rows = 32
    for h in range(rows):
        lat = math.pi * ((h + 0.5) / rows - 0.5)
        n = max(5, round(math.tau * math.cos(lat) * 530 / 58))
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n
            o, t = frame(q)
            d = W.unit(at(q, 1, lat))
            v = np.cross(t, d)
            k = isle(q, lat)
            dry = abs(lat) > shore(q)
            r = BANK if dry or k is not None else BED
            w.part = "bank" if r == BANK else "river"
            wave = 5 * math.sin(9 * q + 14 * lat) if r == BED else 0
            hue = W.BLUE if r == BED else A if k is not None else W.BLUE if h % 3 else A
            w.plate(d * (r + wave), d, t, (math.pi * r / rows * 0.95, 13, math.tau * math.cos(lat) * r / n * 0.95), hue)
            if dry and h in (5, 26, 9, 22) and i % 4 == 1:
                w.sow(d * (r + 8), d, (W.BED, W.CLIMB, W.LEDGE)[i // 4 % 3])
    w.part = "wall"                                               # and stone walls down to the water
    for z in (-1, 1):
        n = 74
        for i in range(n):
            q = math.tau * (i + 0.5) / n
            a, b = at(q - math.pi / n, 1, z * shore(q - math.pi / n)), at(q + math.pi / n, 1, z * shore(q + math.pi / n))
            d, f = W.unit(a + b), W.unit(b - a)
            for g in (0.22, 0.72):
                r = BED + (BANK - BED) * g
                w.plate(d * r, np.cross(d, f), f, (48, 9, np.linalg.norm(b - a) * r * 0.95), W.BLUE)
    for a, b, L, H in ISLES:
        n = 26
        ring = [at(a + L * abs(math.cos(x)) ** (2 / 3) * math.copysign(1, math.cos(x)), 1, b + H * abs(math.sin(x)) ** (2 / 3) * math.copysign(1, math.sin(x))) for x in np.linspace(0, math.tau, n, endpoint=False)]
        for i in range(n):
            x, y = ring[i], ring[(i + 1) % n]
            d, f = W.unit(x + y), W.unit(y - x)
            for g in (0.22, 0.72):
                r = BED + (BANK - BED) * g
                w.plate(d * r, np.cross(d, f), f, (48, 9, np.linalg.norm(y - x) * r * 0.95), W.BLUE)


def ends():
    """The seven: two and two to the first island, one and one to the second, and one between them."""
    out = []
    for q, z in ((-0.20, 1), (0.20, 1), (-0.20, -1), (0.20, -1), (1.42, 1), (1.42, -1)):
        out.append(((q, z * 0.17), (q, z * (shore(q) + 0.05))))
    out.append(((0.34, 0.0), (0.88, 0.0)))
    return out


def over(b, g, up=0.0):
    """Along bridge b: g is 0 at one end and 1 at the other, and it goes up in the middle."""
    (q0, l0), (q1, l1) = ends()[b]
    return at(q0 + (q1 - q0) * g, BANK + 16 + 46 * math.sin(math.pi * g) + up, l0 + (l1 - l0) * g)


def bridges(w):
    for b in range(7):
        m = 8
        for i in range(m):
            p, q = over(b, i / m), over(b, (i + 1) / m)
            f, u = W.unit(q - p), W.unit(p + q)
            u = W.unit(u - f * (u @ f))
            s = np.cross(u, f)
            c, L = (p + q) / 2, np.linalg.norm(q - p)
            w.part = "bridge"
            w.plate(c, u, f, (62, 13, L * 0.98), A if b < 6 else C)
            for z in (-1, 1):
                w.plate(c + s * z * 34 + u * 14, s, f, (30, 7, L * 0.98), W.BLUE)
            if i in (2, 5):                                       # piers, with a point to them, for the ice
                r = np.linalg.norm(c)
                o = c / r
                for g in (0.25, 0.75):
                    h = (r - 12 - BED) / 2
                    w.plate(o * (BED + 2 * h * g), f, o, (56, 22, h * 0.97), B)


def walk():
    """As far as you can get: over six of them, and stop."""
    P = []

    def ride(b, back=False):
        P.extend(over(b, 1 - g if back else g, 24) for g in np.linspace(0, 1, 9))

    def stroll(*S):
        P.extend(at(q, BANK + 26, lat) for q, lat in S)

    ride(0, True)                                                 # north to the first island
    stroll((-0.20, 0.0))
    ride(2)                                                       # to the south
    stroll((-0.12, -0.58), (0.10, -0.58))
    ride(3, True)                                                 # back to the island
    stroll((0.20, 0.0))
    ride(1)                                                       # to the north again
    stroll((0.42, 0.60), (0.80, 0.63), (1.22, 0.60))
    ride(4, True)                                                 # to the second island
    stroll((1.42, 0.0))
    ride(5)                                                       # to the south, and the last one is the one between the islands
    stroll((1.42, -0.60), (1.60, -0.64))
    return P


def ribbon(w):
    w.part = "ribbon"
    P = walk()
    for p, q in zip(P, P[1:]):
        L = np.linalg.norm(q - p)
        if L < 4:
            continue
        m = max(1, round(L / 56))
        f = W.unit(q - p)
        for i in range(m):
            c = p + (q - p) * (i + 0.5) / m
            u = W.unit(c)
            c = u * max(np.linalg.norm(c), BANK + 26)
            w.plate(c, W.unit(u - f * (u @ f)), f, (17, 7, L / m * 0.96), C)


def house(w, c, u, f, size, hue):
    s = np.cross(u, f)
    w.part = "house"
    for z in (-1, 1):
        w.plate(c + size * (s * z * 32 + u * 24), s, f, (46 * size, 9, 84 * size), hue)
        w.plate(c + size * (f * z * 42 + u * 24), f, s, (46 * size, 9, 58 * size), W.BLUE)
        w.plate(c + size * (f * z * 42 + u * 56), f, s, (22 * size, 9, 34 * size), hue)
        w.plate(c + size * (s * z * 24 + u * 62), W.unit(u + s * z * 0.72), f, (62 * size, 8, 112 * size), B)
    w.plate(c + size * (f * 20 + s * 13 + u * 96), f, u, (15 * size, 15 * size, 36 * size), W.BLUE)


def clear(d, far):
    """Not in the river, not on a bridge or the ribbon."""
    return all(d @ W.unit(p) < math.cos(far) for p in WALK)


WALK = [p for a, b in zip(walk(), walk()[1:]) for p in (a, (a + b) / 2)] + [over(6, g) for g in (0, 0.3, 0.7, 1)]


def town(w):
    k = 0
    for h, lat in enumerate((0.70, 0.98, 1.25, -0.70, -0.98, -1.25, 0.0, 0.42, -0.42)):
        n = round(math.tau * math.cos(lat) * BANK / 158)
        for i in range(n):
            q = math.tau * (i + 0.5 * (h % 2)) / n + 0.02 * math.sin(3 * i)
            d = W.unit(at(q, 1, lat))
            if isle(q, lat, -0.09) is None and abs(lat) < shore(q) + 0.12 or not clear(d, 0.17):
                continue
            k += 1
            f = frame(q)[1]
            house(w, d * (BANK + 6), d, f if k % 3 else np.cross(d, f), 0.98 + 0.12 * math.sin(2.1 * k), W.BLUE)


def church(w, q, lat, size, hue):
    d = W.unit(at(q, 1, lat))
    f = frame(q)[1]
    s = np.cross(d, f)
    c = d * (BANK + 6)
    w.part = "church"
    for h in range(5):
        for e, g in ((f, s), (-f, s), (s, f), (-s, f)):
            w.plate(c + size * (e * 27 + d * (24 + 46 * h)), e, g, (44 * size, 9, 52 * size), hue if h % 2 == 0 else W.BLUE)
    for h in range(4):
        r = 42 - 10 * h
        for j in range(4):
            a = math.tau * (j + 0.5) / 4
            e = f * math.cos(a) + s * math.sin(a)
            w.plate(c + size * (e * r * 0.7 + d * (252 + 36 * h)), W.unit(e + d * 0.3), np.cross(d, e), (38 * size, 7, max(9, r * 1.4 * size)), C)


def folk(w):
    w.part = "people"
    P = walk()
    for k, (i, arms) in enumerate(((4, (0.4, 0.4)), (15, (0.3, 2.8)), (28, (0.4, 0.4)), (40, (0.4, 0.4)), (52, (0.3, 0.3)))):
        p, q = P[i], P[i + 1]
        u = W.unit(p)
        f = W.unit((q - p) - u * ((q - p) @ u))
        person(w, p + u * 6 + np.cross(u, f) * 14, u, f, (A, B, C)[k % 3], (B, W.BLUE, A)[k % 3], arms, 0.6)
    p, q = P[-1], over(6, 0.9)                                    # and one who has got to the end, and is looking at the last bridge
    u = W.unit(p)
    f = W.unit((q - p) - u * ((q - p) @ u))
    person(w, p + u * 2, u, f, B, A, (2.5, 2.5), 0.95)
    w.part = "boat"
    for i, (q, lat) in enumerate(((2.9, 0.0), (3.7, 0.05), (4.6, -0.04), (0.66, 0.31), (2.0, -0.32))):
        c = at(q, BED + 12, lat)
        u, f = W.unit(c), frame(q)[1]
        s = np.cross(u, f)
        for z in (-1, 1):
            w.plate(c + s * z * 18 + u * 9, W.unit(s * z - u * 0.3), f, (24, 7, 72), C)
            w.plate(c + s * z * 8 + f * 48 + u * 10, W.unit(s * z + f * 0.8), W.unit(f - s * z * 0.8), (24, 7, 32), C)
        w.plate(c + u * 55 - f * 4, s, u, (52, 6, 76), W.BLUE)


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
    ball(w, 32, 12, lambda lat, q: (C, 0) if int((lat + 1.6) * 9) % 4 else (W.BLUE, 0))


def build(w):
    folk(w)
    ribbon(w)
    bridges(w)
    church(w, 0.02, 0.0, 0.95, A)
    church(w, 1.72, 0.03, 0.8, A)
    church(w, 0.55, 0.84, 1.15, B)
    town(w)
    land_(w)
    core(w)
    air.fill(w, "boat", "road", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="duck")
    land.first(w, "people", "ribbon", "bridge", "church", "boat", "house", "wall", "bank", "river", "core")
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
    "whole": look(at(0.7, 1090, 0.12), Y * 0, 108, Y),
    "bridges": look(at(-0.55, 860, 0.05), at(0.1, 600, 0.0), 104, at(0.0, 1, 0)),
    "seventh": look(at(1.62, 860, -0.95), at(0.75, 610, 0.0), 106, at(1.1, 1, -0.4)),
    "river": look(at(-0.75, 545, 0.0), at(0.0, 600, 0.12), 104, at(-0.4, 1, 0)),
    "street": look(at(0.95, 780, 1.0), at(1.42, 590, 0.35), 104, at(1.2, 1, 0.7)),
    "boats": look(at(4.9, 640, 0.02), at(4.0, 500, 0.0), 104, at(4.5, 1, 0)),
}
PARTS = {"nucleus": "Books", "membrane": "Towpath", "cytoplasm": ("Leaf", "streams"), "sky": "Rooftops"}
FLORA = [
    {"species": "Salvinia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "Liverwort", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.35},
    {"species": "WaterNet", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dytiscus", "Space", 4), ("Tadpole", "Mass", 4), ("Triops", "Time", 4), ("Cygnus", "Charge", 4), ("Matamata", "Mass", 4))]
HIVES = []
