"""A mail train going through a small station at full speed, and catching a bag of letters off a hook.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "offthehook"
SEED = 4146
NAME = "It Did Not Even Slow Down"
DESCRIPTION = "There is no time to stop, so it doesn't. They hang the bag on a post by the line, and the train puts out an arm, and it has gone. There is a net on the side for that. Inside there are forty people standing up at a very long wall of little holes, sorting letters, with the train going round a bend. They know where everywhere is. One of them has a postcard with no stamp, and has read it to the others. Go along inside the train between the sorters, out through the door with the net, and catch the next one."
ORIGIN = {
    "maker": "a small station, that the fast train does not stop at",
    "today": "a hook, a net, and a man who is very good at it",
    "needs": "a postcard, that everybody has read",
}
G0 = 456.0
H = W.frame([0.22, 0.95, 0.22], [0.92, 0.02, 0.39])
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
S1, S2 = X, Z
R = 468.0


def at(b, y=0.0, r=1.0):
    return ((S1 * math.cos(b) + S2 * math.sin(b)) * math.cos(y) + UP * math.sin(y)) * r


def seat(b, y=0.0, way=1):
    d = at(b, y)
    f = turned(d, at(b + 0.02 * way, y) - d)
    return d * (R + 5), d, f, np.cross(d, f)


def lat(d):
    return math.asin(max(-1.0, min(1.0, d @ UP)))


B0 = 0.9                                                          # where the hook is
LEN = 232.0
D, H = 128.0, 128.0


def van(w, k):
    """forty people, standing up, going round a bend"""
    b = B0 + 0.10 - 0.535 * k
    p, u, f, s = seat(b, 0.0)
    s = s if s @ UP > 0 else -s                                   # the side with the net
    c = p + u * 26
    n = 6
    for i in range(n):
        x = (i - 2.5) * LEN / n
        for m in (-1, 1):
            door = m > 0 and i == 3 and k == 0
            if not door:
                w.part = "van"
                w.plate(c + f * x + s * m * D / 2 + u * 22, s, f, (44, 8, LEN / n * 0.95), C)
                w.plate(c + f * x + s * m * D / 2 + u * (H - 18), s, f, (24, 8, LEN / n * 0.95), C if i % 2 else B)
                w.part = "rack"                                   # little holes, one for everywhere there is
                for h in range(2):
                    w.plate(c + f * x + s * m * (D / 2 - 14) + u * (56 + 27 * h), u, f, (22, 4, LEN / n * 0.92), W.BLUE)
                for j in range(3):
                    w.plate(c + f * (x + (j - 1) * 12) + s * m * (D / 2 - 16) + u * 69, s, u, (6, 15, 12), (A, W.BLUE, A)[j])
            w.part = "van"
            w.plate(c + f * x + s * m * D * 0.27 + u * (H + 9), W.unit(u + s * m * 0.4), f, (73, 8, LEN / n * 0.95), B)
        w.plate(c + f * x, u, f, (D, 7, LEN / n * 0.95), W.BLUE if i % 2 else B)
        for m in (-1, 1):
            if (i + k) % 2 == (m > 0) or m > 0 and i == 3 and k == 0:
                continue
            w.part = "sorter"
            person(w, c + f * x + s * m * 27 + u * 4, u, s * m, (A, C, W.BLUE)[(i + k) % 3], B, ((1.7, 1.2), (1.2, 2.0))[i % 2], 0.94)
        if i % 3 == 1:
            w.part = "lamp"
            w.plate(c + f * x + u * (H - 2), u, f, (17, 8, 28), A)
        w.part = "letter"
        w.plate(c + f * x + s * 5 * math.sin(3 * i) + u * (9 + 0 * i), W.unit(u + f * 0.2 * math.sin(2 * i)), W.unit(f + s * math.sin(5 * i + k)), (13, 4, 19), W.BLUE if i % 2 else A)
    for e in (-1, 1):
        for m in (-1, 1):
            w.part = "van"
            w.plate(c + f * e * LEN / 2 + s * m * D * 0.37 + u * H / 2, f, u, (32, 7, H * 0.95), C)
            for z in (-1, 1):
                w.part = "wheel"
                w.plate(c + f * (e * LEN * 0.33 + z * 20) + s * m * 38 - u * 13, s, f, (27, 8, 27), B)


def engine(w):
    p, u, f, s = seat(B0 + 0.10 + 0.545, 0.0)
    c = p + u * 26
    for i in range(7):
        for j in range(8):
            g = math.tau * (j + 0.5) / 8
            o = s * math.cos(g) + u * math.sin(g)
            r = 44 if i < 6 else 32
            w.part = "engine"
            w.plate(c + f * (i * 34 - 62) + u * 54 + o * r, W.unit(o + f * (0.6 if i == 6 else 0)), f, (32, 9, 32), B if i % 3 else A)
    w.plate(c + f * 163 + u * 54, f, u, (36, 9, 36), A)
    for m in (-1, 1):
        w.plate(c - f * 104 + s * m * 54 + u * 57, s, f, (104, 8, 52), B)
        for i in range(4):
            w.part = "wheel"
            for t in (0, 1):
                g = math.pi / 4 * t
                w.plate(c + f * (i * 58 - 84) + s * m * 54 + u * 9, s, f * math.cos(g) + u * math.sin(g), (47, 8, 47), C)
        w.part = "engine"
        w.plate(c + s * m * 62 + u * 5 + f * 2, s, f, (9, 6, 176), W.BLUE)
    w.plate(c - f * 104 + u * 118, u, f, (118, 8, 66), W.BLUE)
    for i in range(12):
        t = i / 11
        q, u2, f2, s2 = seat(B0 + 0.10 + 0.60 - 1.75 * t, 0.0)
        w.part = "steam"
        w.plate(q + u2 * (222 + 120 * t ** 0.6) + s2 * 24 * math.sin(2.4 * i), W.unit(u2 + s2 * 0.3 * math.sin(i)), f2, (38 + 40 * t, 17, 46 + 30 * t), W.BLUE)


def hook(w):
    """there. No. You have to be quicker than that"""
    p, u, f, s = seat(B0 + 0.10 + 0.04, 0.0)
    s = s if s @ UP > 0 else -s
    c = p + u * 26 + s * (D / 2 + 6)
    w.part = "net"                                                # on the side of the train
    for i in range(6):
        a = c + f * (i * 21 - 52)
        w.plate(a + s * 44 + u * 22, W.unit(u - s * 0.3), s, (6, 6, 84), W.BLUE)
        w.plate(a + s * 88 + u * 51, s, u, (6, 6, 50), W.BLUE)
    for h in range(4):
        w.plate(c + s * (20 + 23 * h) + u * (14 + 5 * h), u, f, (6, 6, 122), W.BLUE)
    for h in range(3):
        w.plate(c + s * 90 + u * (37 + 20 * h), s, f, (6, 6, 122), A if h == 2 else W.BLUE)
    w.part = "bag"
    w.plate(c + s * 52 + u * 66 - f * 6, W.unit(u + f * 0.5), W.unit(f - u * 0.5), (35, 31, 58), C)
    w.plate(c + s * 52 + u * 84 + f * 31, W.unit(u + f * 0.5), W.unit(f - u * 0.5), (17, 15, 19), A)
    for k, a in enumerate((0.33, 0.52, 0.71)):                    # and the next ones, waiting
        p, u, f, s = seat(B0 + a, 0.0)
        s = s if s @ UP > 0 else -s
        q = p + s * 176
        w.part = "hook"
        for h in range(5):
            w.plate(q + u * (18 + 37 * h), f, u, (13, 13, 35), W.BLUE if h % 2 else C)
        w.plate(q + u * 178 - s * 27, u, s, (11, 11, 66), C)
        w.part = "bag"
        w.plate(q + u * 134 - s * 54, f, u, (34, 34, 58), C if k % 2 else A)
        w.plate(q + u * 168 - s * 54, f, u, (15, 15, 15), W.BLUE)
        w.part = "man"
        person(w, q + s * 34 + f * 34, u, -s, B, C, (2.8, 0.5), 0.86)


def station(w):
    for i in range(12):
        p, u, f, s = seat(B0 - 0.72 + 0.095 * i, -0.33)
        w.part = "platform"
        w.plate(p + u * 24, u, f, (112, 12, 44), W.BLUE if i % 2 else B)
        if i % 3 == 1:                                            # everybody has let go of something
            w.part = "man"
            person(w, p + u * 31 + UP * 21, u, UP, (A, C, B, W.BLUE)[i // 3], B, ((2.9, 2.7), (0.5, 2.8))[i // 3 % 2], 0.80)
            w.part = "letter"
            for j in range(3):
                w.plate(p + u * (118 + 21 * j) + f * (24 + 23 * j) + UP * 14 * math.sin(4 * j), W.unit(u + f * math.sin(3 * j)), W.unit(f + UP * math.cos(2 * j)), (15, 4, 21), W.BLUE if j % 2 else A)
        if i % 3 == 0:
            for h in range(4):
                w.part = "post"
                w.plate(p - UP * 18 + u * (48 + 37 * h), f, u, (12, 12, 35), C)
        for m in (-1, 1):
            w.part = "canopy"
            w.plate(p - UP * 18 + UP * m * 34 + u * 192, W.unit(u + UP * m * -0.35), f, (66, 8, 45), C if i % 2 else W.BLUE)


def track(w):
    engine(w)
    for k in range(5):
        van(w, k)
    n = 104
    for i in range(n):
        p, u, f, s = seat(math.tau * i / n, 0.0)
        w.part = "sleeper"
        w.plate(p, u, UP, (13, 7, 116), B)
        for m in (-1, 1):
            w.part = "rail"
            w.plate(p + u * 7 + s * m * 39, u, f, (8, 7, math.tau * R / n * 0.95), W.BLUE)


def night(w):
    SEEN.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        e = UP * z + (S1 * math.cos(a) + S2 * math.sin(a)) * math.sqrt(1 - z * z)
        near = math.cos(a - B0) > 0.55
        if abs(lat(e)) < (0.56 if near else 0.30) or any(e @ q > math.cos(0.20) for q in SEEN):
            continue
        SEEN.append(e)
        n = len(SEEN)
        f = turned(e, -UP * np.sign(z))
        s = np.cross(e, f)
        c = e * (R + 1)
        if n % 3 == 0:                                            # all of these people are going to get a letter
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 28 + e * 24, f, s, (45, 7, 74), B if n % 2 else W.BLUE)
                w.plate(c + s * m * 40 + e * 24, s, f, (45, 7, 48), B if n % 2 else W.BLUE)
                w.part = "roof"
                w.plate(c + f * m * 18 + e * 60, W.unit(e + f * m * 0.8), s, (44, 7, 90), C if n % 2 else B)
            w.part = "lamp"
            w.plate(c + f * 35 + s * 17 + e * 27, f, e, (17, 5, 21), A)
        else:
            for j in range(8):
                g = 2.4 * j
                o = f * math.cos(g) + s * math.sin(g)
                w.part = "tree"
                w.plate(c + e * (55 + 9 * j) + o * (30 - 2.7 * j), W.unit(o + e * 0.4), np.cross(e, o), (30, 8, 33), A if n % 2 else B)
            w.plate(c + e * 21, f, e, (14, 14, 40), W.BLUE)

    def paint(e, i, h):
        return ("field", (W.BLUE, A, W.BLUE, B, C)[(i // 3 + h // 2) % 5], abs(lat(e)) > 0.32 and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda e: R - 6, 46, paint)


SEEN = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    hook(w)
    track(w)
    station(w)
    night(w)
    core(w)
    air.fill(w, "letter", "train", (W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]), SHOTS, SEED, second="lamp")
    land.first(w, "letter", "bag", "net", "man", "hook", "sorter", "lamp", "rack", "wheel", "engine", "van", "steam", "rail", "sleeper", "post", "canopy", "platform", "roof", "house", "tree", "field", "core")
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
    "whole": look(at(B0 + 0.1, 0.62, 1100), at(B0 + 0.1, 0.0, 520), 104, at(B0)),
    "inside": look(at(B0 - 0.13, 0.004, 588), at(B0 + 0.24, 0.0, 556), 104, at(B0)),
    "net": look(at(B0 + 0.44, 0.30, 640), at(B0 + 0.12, 0.20, 545), 104, at(B0 + 0.3)),
    "platform": look(at(B0 - 0.86, -0.34, 610), at(B0 - 0.2, -0.28, 555), 104, at(B0 - 0.5)),
    "engine": look(at(B0 + 1.25, 0.12, 680), at(B0 + 0.66, 0.0, 555), 104, at(B0 + 0.9)),
    "far": look(at(B0 - 1.1, 0.72, 1130), at(B0 - 0.7, 0.0, 480), 104, at(B0 - 0.8)),
}
PARTS = {"nucleus": "Railway", "membrane": "Lostproperty", "cytoplasm": ("Mailroom", "streams"), "sky": "Thatisabigone"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "SpiderPlant", "element": "Mass", "count": 3, "cap": 4, "sites": W.BED, "scale": 0.4},
    {"species": "Monstera", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dryocopus", "Space", 4), ("Musca", "Charge", 4), ("Greyhound", "Time", 4), ("Poodle", "Mass", 4), ("Dachshund", "Charge", 4))]
HIVES = []
