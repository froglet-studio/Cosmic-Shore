"""The biggest ear in the world, a bowl of mesh in a hollow of the hills, with nine hundred tons hung over it on cables.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "donotdropanything"
SEED = 3894
NAME = "Do Not Drop Anything"
DESCRIPTION = "They looked for a hole. It had to be round, and a thousand feet across, and somewhere warm, and they found one with a farm in it. They lined it with mesh, and hung a thing like a railway bridge over the middle of it on three towers' worth of cable, and pointed it at the sky. It cannot be aimed. It waits for the sky to come round. It has heard a star that ticks, and the weather on another planet, and once, for a minute and twelve seconds, something else. Ferns grow underneath, where the light comes through the holes. The man who paints the cables has a hammer on a string tied to his wrist, and so has everybody."
ORIGIN = {
    "maker": "a hole in some hills that was already round",
    "today": "an ear for things that are not talking to us",
    "needs": "somebody to go up and paint it",
}
G0 = 456.0
H = W.frame([0.14, 0.97, -0.18], [0.96, -0.10, 0.25])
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


BOWL = 0.86                                                       # from the middle of the bowl to its edge
TOWERS = [0.3 + math.tau * k / 3 for k in range(3)]
HUNG = 900.0


def away(d):
    return math.acos(max(-1, min(1, d @ Y)))


def dish(a):
    return 474 + 176 * (a / BOWL) ** 2


def rise(d):
    a, q = away(d), math.atan2(d @ Z, d @ X)
    if a < BOWL:
        return dish(a)
    k = a - BOWL
    return 650 - 150 * smooth(0.02, 0.62, k) + 34 * smooth(0.0, 0.25, k) * math.sin(5 * q + 2 * math.sin(3 * a)) * math.sin(4 * a + 1) + 30 * math.exp(-((k - 0.12) / 0.10) ** 2)


def bowl(w):
    rings = 13
    for k in range(rings):
        a = BOWL * (k + 0.5) / rings
        n = max(6, round(math.tau * math.sin(a) * dish(a) / 50))
        for i in range(n):
            q = math.tau * (i + 0.5 * (k % 2)) / n
            d = dirn(q, math.pi / 2 - a)
            r = dish(a)
            s = frame(q)[1]
            m = np.cross(s, d)
            m = m if m @ Y < 0 else -m
            slope = 2 * 176 * a / BOWL ** 2 / r
            u = W.unit(d - m * slope)
            w.part = "mesh"
            w.plate(d * r, u, s, (BOWL * r / rings * 1.02 * math.sqrt(1 + slope * slope), 8, math.tau * math.sin(a) * r / n * 0.93), (A, W.BLUE)[k % 2])
    n = 58
    for i in range(n):                                            # a road round the edge, for looking over
        q = math.tau * i / n
        d = dirn(q, math.pi / 2 - BOWL - 0.03)
        w.part = "edge"
        w.plate(d * 668, W.unit(d + Y * 0.2), frame(q)[1], (34, 13, math.tau * math.sin(BOWL) * 668 / n * 0.94), C)


def hills(w):
    def paint(d, i, h):
        a = away(d)
        if a < BOWL + 0.07:
            return None
        return ("hill", B if h % 4 == 0 else W.BLUE, i % 3 != 1, 0)
    ground(w, rise, 34, paint)
    for i in range(46):                                           # the jungle
        a = BOWL + 0.28 + 1.5 * ((i * 0.618) % 1)
        d = dirn(2.4 * i, math.pi / 2 - a)
        r = rise(d)
        x, y = W.tangent_pair(d)
        w.part = "palm"
        w.plate(d * (r + 40), x, d, (11, 11, 74), W.BLUE)
        for j in range(5):
            b = math.tau * j / 5 + i
            e = x * math.cos(b) + y * math.sin(b)
            w.plate(d * (r + 80) + e * 28, W.unit(d + e * 0.5), W.unit(e - d * 0.5), (17, 5, 46), B)


def top(k):
    d = dirn(TOWERS[k], math.pi / 2 - BOWL - 0.14)
    return d, rise(d)


def towers(w):
    for k in range(3):
        d, r = top(k)
        s = frame(TOWERS[k])[1]
        f = np.cross(d, s)
        u = W.unit(d + Y * 0.35)
        high = 330
        w.part = "tower"
        for h in range(6):
            for x in (-1, 1):
                for y in (-1, 1):
                    q = (1 - 0.07 * h)
                    w.plate(d * r + u * (28 + high / 6 * h) + s * x * 30 * q + f * y * 24 * q, s, u, (15, 15, high / 6 * 0.97), C)
            w.plate(d * r + u * (54 + high / 6 * h), u, s, (44, 7, 50), W.BLUE if h % 2 else C)
        p = d * r + u * (high + 34)
        for j, (dx, dz) in enumerate(((-1, 0), (1, 0), (-1, 1), (1, 1))):
            a, b = p + s * dx * 22, hang(TOWERS[k], dx, dz)
            m = 14
            w.part = "cable"
            pts = [a + (b - a) * i / m - Y * 34 * math.sin(math.pi * i / m) for i in range(m + 1)]
            for x, y in zip(pts, pts[1:]):
                w.plate((x + y) / 2, np.cross(W.unit(y - x), s), W.unit(y - x), (7, 7, np.linalg.norm(y - x) * 0.97), A)
        back = dirn(TOWERS[k], math.pi / 2 - BOWL - 0.75)         # and it is held from behind, or it would all go in
        b = back * (rise(back) + 10)
        for dx in (-1, 1):
            a = p + s * dx * 16
            m = 9
            for i in range(m):
                x, y = a + (b + s * dx * 30 - a) * i / m, a + (b + s * dx * 30 - a) * (i + 1) / m
                w.plate((x + y) / 2, s, W.unit(y - x), (7, 7, np.linalg.norm(y - x) * 0.96), A)
        w.part = "block"
        w.plate(b, back, s, (60, 40, 90), W.BLUE)


def hang(q, dx, dz):
    f, s = frame(q)
    return f * 116 + s * dx * 26 + Y * (HUNG + 20 + 44 * dz)


def platform(w):
    """A three-cornered bridge with nothing under it."""
    P = [hang(q, 0, 0) for q in TOWERS]
    for k in range(3):
        a, b = P[k], P[(k + 1) % 3]
        t = W.unit(b - a)
        o = np.cross(t, Y)
        L = np.linalg.norm(b - a)
        for i in range(6):
            p = a + t * L * (i + 0.5) / 6
            w.part = "bridge"
            for h in (0, 44):
                w.plate(p + Y * h, Y, t, (17, 9, L / 6 * 0.95), C if h else B)
            v = W.unit(Y * 0.8 + t * (0.6 if i % 2 else -0.6))
            w.plate(p + Y * 22, o, v, (9, 7, 40), W.BLUE)
    n = 15                                                        # the bow that it slides along
    for i in range(n):
        x = -1 + 2 * (i + 0.5) / n
        e = X * math.cos(1.1) + Z * math.sin(1.1)
        p = e * x * 190 + Y * (HUNG - 96 + 62 * x * x)
        t = W.unit(e * 190 + Y * 124 * x)
        w.part = "bow"
        w.plate(p, np.cross(t, np.cross(e, Y)), t, (24, 20, 380 / n * 1.02), C)
        if abs(x) < 0.7 and i % 3 == 1:
            w.plate(p + Y * (52 - 31 * x * x), e, Y, (9, 9, 66), W.BLUE)
    e = X * math.cos(1.1) + Z * math.sin(1.1)
    s = np.cross(e, Y)
    c = e * 104 + Y * (HUNG - 138)
    for h in range(4):                                            # the round room, where the listening is done
        a = 0.35 + 0.42 * h
        for j in range(12):
            b = math.tau * (j + 0.5 * (h % 2)) / 12
            v = Y * math.cos(a + 0.6) + (e * math.cos(b) + s * math.sin(b)) * math.sin(a + 0.6)
            w.part = "dome"
            w.plate(c + v * 46, v, s * math.cos(b) - e * math.sin(b), (20, 8, 46 * math.sin(a + 0.6) * math.tau / 12 * 0.95), B if h % 2 else W.BLUE)
    w.part = "line"                                               # and the long thin one, that goes nearly into the bowl
    for h in range(5):
        w.plate(-e * 92 + Y * (HUNG - 100 - 27 * h), e, Y, (17 - 2 * h, 17 - 2 * h, 26), C)
    w.part = "people"
    for k, (x, y) in enumerate(((-60, 1), (60, -1))):
        person(w, e * x + Y * (HUNG + 52), Y, e * y, (A, B)[k], C, (2.0, 0.5), 0.7)


def signal(w):
    """It comes straight down, touches the bowl, and goes up to one place."""
    e = X * math.cos(1.1) + Z * math.sin(1.1)
    c = e * 104 + Y * (HUNG - 190)
    for i in range(12):
        q = math.tau * i / 12 + 0.2
        d = dirn(q, math.pi / 2 - 0.62 * BOWL)
        a = d * (dish(0.62 * BOWL) + 16)
        for j in range(5):
            x, y = a + (c - a) * (j + 0.15) / 5, a + (c - a) * (j + 0.75) / 5
            w.part = "signal"
            w.plate((x + y) / 2, W.unit(np.cross(y - x, Y)), W.unit(y - x), (9 - j, 5, np.linalg.norm(y - x)), B)


def visitors(w):
    for i, q in enumerate((0.9, 1.05, 1.2, 3.1, 3.3, 5.0)):
        d = dirn(q, math.pi / 2 - BOWL - 0.035)
        w.part = "people"
        person(w, d * 678, d, Y - d * (Y @ d), (A, B, C)[i % 3], (C, A, B)[i % 3], (0.4, 2.0) if i % 2 else (0.3, 0.3), 0.85)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    platform(w)
    towers(w)
    visitors(w)
    bowl(w)
    signal(w)
    hills(w)
    core(w)
    air.fill(w, "star", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="note")
    land.first(w, "people", "cable", "bow", "dome", "line", "bridge", "tower", "block", "edge", "mesh", "signal", "palm", "hill", "core")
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
    "whole": look(eye(2.2, 760, 900), Y * 420, 108, Y),
    "under": look(dirn(2.2, 0.98) * 640, Y * 880, 106, dirn(2.2, 0.5)),
    "over": look(eye(2.0, 260, 1090), Y * 560, 104, frame(2.0)[0]),
    "tower": look(dirn(TOWERS[0] + 0.45, 0.45) * 960, dirn(TOWERS[0], 0.75) * 760, 104, Y),
    "edge": look(dirn(1.35, 0.62) * 760, dirn(4.2, 1.2) * 560, 106, dirn(1.35, 0.7)),
    "hills": look(dirn(5.4, -0.15) * 860, dirn(5.1, 0.45) * 660, 106, dirn(5.4, 0.3)),
}
PARTS = {"nucleus": "Moire", "membrane": "Signals", "cytoplasm": ("Spore", "even"), "sky": "Notwhereitwasput"}
FLORA = [
    {"species": "Fritillary", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PampasGrass", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "BleedingHeart", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.2},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Triturus", "Mass", 4), ("Sagittarius", "Space", 4), ("Owlfly", "Time", 4), ("Merops", "Space", 4))]
HIVES = []
