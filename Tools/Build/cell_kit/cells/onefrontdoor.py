"""Great round houses made of earth, each one a ring four floors high with a whole village inside it, looking in.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onefrontdoor"
SEED = 3916
NAME = "There Is Only One Front Door"
DESCRIPTION = "It is one house. It has got two hundred and six rooms and three hundred people, and they are all called Lin. From the outside it is a wall, quite plain, as thick as a car is long, and it goes all the way round. There were bandits. There is one door, and somebody's grandmother sits in it. But then you go in, and it is all balconies, four floors of them, going round and round, with everybody's washing on, and everybody can see what everybody is having for supper. There is another ring inside that, and another one inside that, and in the very middle is the place where they get married. The bandits did come, once. They looked at it for two days, and then they went to see about somebody else."
ORIGIN = {
    "maker": "earth, and bandits",
    "today": "a village that looks at itself",
    "needs": "somebody's grandmother",
}
G0 = 456.0
H = W.frame([0.18, 0.95, -0.25], [0.95, -0.24, -0.20])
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


HOMES = []
for i, v in enumerate(W.fibonacci(9)):
    HOMES.append((W.unit(X * v[0] + Y * v[1] + Z * v[2]), (186.0, 158.0, 172.0)[i % 3], 4 if i % 3 != 1 else 3))


def rise(d):
    for u, R, F in HOMES:
        if math.acos(min(1.0, d @ u)) * 480 < R + 18:
            return 478.0
    return 474 + 10 * math.floor(2.5 * (1 + math.sin(3.1 * (d @ X) + 2 * (d @ Y)) * math.sin(2.7 * (d @ Z) - (d @ Y))))


def ringof(w, u, R, h, n, size, hue, tilt=0.0, part=None, skip=()):
    """One course of a ring: size is how high and how thick, tilt leans its face up."""
    x, y = W.tangent_pair(u)
    if part:
        w.part = part
    for j in range(n):
        if j in skip:
            continue
        a = math.tau * (j + 0.5) / n
        e = x * math.cos(a) + y * math.sin(a)
        w.plate(u * h + e * R, W.unit(e * math.cos(tilt) + u * math.sin(tilt)), np.cross(u, e), (size[0], size[1], math.tau * R / n * 0.96), hue if not callable(hue) else hue(j))


def homes(w):
    for k, (u, R, F) in enumerate(HOMES):
        x, y = W.tangent_pair(u)
        n = 26
        H = 47.0
        g = 484.0
        door = (0, n - 1)
        for f in range(F):                                        # the wall is plain until you are too high up to reach
            ringof(w, u, R, g + H * (f + 0.5), n, (H * 0.96, 15), (lambda j: C if (j + f) % 2 == 0 else W.BLUE) if f >= F - 1 else W.BLUE if f % 2 else C, 0.05, "wall", door if f == 0 else ())
            for j in range(n):                                    # and inside it is all balcony
                a = math.tau * (j + 0.5) / n
                e = x * math.cos(a) + y * math.sin(a)
                s = np.cross(u, e)
                L = math.tau * (R - 40) / n
                if f:
                    w.part = "floor"
                    w.plate(u * (g + H * f) + e * (R - 26), u, s, (34, 6, L * 0.98), W.BLUE)
                    w.part = "rail"
                    w.plate(u * (g + H * f + 13) + e * (R - 44), e, s, (18, 5, L * 0.90), A)
                if j % 2 == 0:
                    w.part = "post"
                    w.plate(u * (g + H * (f + 0.5)) + e * (R - 53) + s * L * 0.5, e, u, (7, 7, H * 0.96), B)
                if (j * 5 + f * 3 + k) % 7 == 0 and f:
                    w.part = "washing"
                    w.plate(u * (g + H * f - 14) + e * (R - 60), e, s, (22, 4, L * 0.5), (C, A, B)[(j + f) % 3])
        top = g + H * F
        ringof(w, u, R + 13, top + 14, n, (46, 8), B, 1.12, "roof")
        ringof(w, u, R - 27, top + 14, n - 4, (46, 8), B, math.pi - 1.12, "roof")
        ringof(w, u, R - 7, top + 27, n, (13, 13), W.BLUE, math.pi / 2, "ridge")
        r = R * 0.47
        ringof(w, u, r, g + 21, 15, (40, 9), lambda j: W.BLUE if j % 3 else A, 0, "inner", (0,))
        ringof(w, u, r + 11, g + 50, 15, (34, 7), B, 1.1, "roof")
        ringof(w, u, r - 16, g + 50, 12, (31, 7), B, math.pi - 1.1, "roof")
        ringof(w, u, 24, g + 24, 7, (46, 8), C, 0, "hall", (0,))
        ringof(w, u, 21, g + 58, 8, (44, 7), A, 1.0, "hall")
        for j in range(3):
            a = 0.9 + 2.1 * j
            e = x * math.cos(a) + y * math.sin(a)
            w.part = "people"
            person(w, u * g + e * (R * 0.66), u, np.cross(u, e), (A, C, B)[j], (C, A, W.BLUE)[j], (0.4, 1.6), 0.62)
        e = x                                                     # the grandmother is in the door
        person(w, u * g + e * (R + 26), u, e, C, B, (0.7, 0.7), 0.8)
        w.part = "door"
        for z in (-1, 1):
            w.plate(u * (g + 24) + e * (R + 2) + y * z * 24, y, u, (30, 9, 48), A)
        w.plate(u * (g + 50) + e * (R + 4), u, y, (32, 9, 58), A)


def fields(w):
    def paint(d, i, h):
        for u, R, F in HOMES:
            a = math.acos(min(1.0, d @ u)) * 480
            if a < R + 18:
                return ("yard", W.BLUE, False, 0)
        lev = round((rise(d) - 474) / 10)
        return ("field", (A, W.BLUE, B, W.BLUE, A, B)[lev % 6], (i + 2 * h) % 4 == 0, 0)
    ground(w, rise, 34, paint)


def lanterns(w):
    """There is a wedding in the big one."""
    for k, (u, R, F) in enumerate(HOMES):
        if k % 3:
            continue
        x, y = W.tangent_pair(u)
        for q in range(5):
            a = math.tau * q / 5 + 0.3
            e = x * math.cos(a) + y * math.sin(a)
            p0 = u * (484 + 47 * F + 34) + e * (R - 8)
            p1 = u * (484 + 47 * F + 128)
            last = p0
            for i in range(1, 7):
                p = p0 + (p1 - p0) * i / 6 - u * 24 * math.sin(math.pi * i / 6)
                w.part = "string"
                w.plate((p + last) / 2, np.cross(u, e), W.unit(p - last), (4, 4, np.linalg.norm(p - last) * 0.9), W.BLUE)
                if i < 6:
                    w.part = "lantern"
                    for j in range(5):
                        b = math.tau * j / 5
                        o = e * math.cos(b) + np.cross(u, e) * math.sin(b)
                        w.plate(p - u * 18 + o * 9, o, u, (12, 4, 21), C)
                last = p


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    lanterns(w)
    homes(w)
    fields(w)
    core(w)
    air.fill(w, "lantern", "washing", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="pot")
    land.first(w, "people", "door", "washing", "lantern", "hall", "string", "rail", "ridge", "post", "roof", "inner", "wall", "floor", "yard", "field", "core")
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
    "whole": look(eye(0.5, 1000, 330), Y * 0, 104, Y),
    "in": look(HOMES[3][0] * 905 + W.tangent_pair(HOMES[3][0])[0] * 160, HOMES[3][0] * 520, 98, W.tangent_pair(HOMES[3][0])[1]),
    "yard": look(HOMES[4][0] * 590 + W.tangent_pair(HOMES[4][0])[0] * 95, HOMES[4][0] * 545 - W.tangent_pair(HOMES[4][0])[0] * 80 + W.tangent_pair(HOMES[4][0])[1] * 70, 108, HOMES[4][0]),
    "door": look(HOMES[6][0] * 600 + W.tangent_pair(HOMES[6][0])[0] * 400, HOMES[6][0] * 560, 96, HOMES[6][0]),
    "over": look(HOMES[2][0] * 830 - W.tangent_pair(HOMES[2][0])[1] * 300, HOMES[2][0] * 540, 100, HOMES[2][0]),
    "far": look(eye(3.5, 980, -430), Y * 0, 104, Y),
}
PARTS = {"nucleus": "Village", "membrane": "Hecametostay", "cytoplasm": ("Leaf", "layers"), "sky": "Notbythehair"}
FLORA = [
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Clematis", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "PassionFlower", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Poodle", "Space", 4), ("Dryocopus", "Time", 4), ("Corgi", "Charge", 4), ("Caprella", "Mass", 4), ("Greyhound", "Space", 4))]
HIVES = []
