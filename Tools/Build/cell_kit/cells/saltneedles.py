"""A lake with hills of salt standing in it like cauliflowers.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "saltneedles"
SEED = 3954
NAME = "Do Not Get It in Your Eyes"
DESCRIPTION = "Towers of limestone tufa stand in a shrinking salt lake, knobbly like cauliflower, where springs came up under the water."
ORIGIN = {
    "maker": "a spring, at the bottom of a lake, for a very long time",
    "today": "a cauliflower as high as a house",
    "needs": "the water back, please",
}
G0 = 456.0
H = W.frame([0.17, 0.96, 0.21], [0.95, -0.22, 0.20])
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


OLD = 0.62


def rise(d):
    """The lake used to come all the way up here. You can see where it stopped, every year, on its way down."""
    a = math.acos(max(-1, min(1, float(d @ Y))))
    b = max(0.0, 1.02 - a) / 1.02
    return 468 + 11 * math.floor(9.99 * smooth(0.0, 0.75, b)) + 2 * math.sin(9 * (d @ X)) * math.sin(8 * (d @ Z))


def towers():
    out = []
    for i in range(27):
        q = 2.39996 * i
        a = 1.16 + 1.72 * (i + 0.5) / 27
        out.append((W.unit(Y * math.cos(a) + frame(q)[0] * math.sin(a)), (340, 130, 205, 95, 265, 160)[i % 6], i))
    return out


def tower(w, d, H, k):
    """It is made of soda and it never had a plan."""
    x, y = W.tangent_pair(d)
    lean = W.unit(d + x * 0.10 * math.sin(k) + y * 0.10 * math.cos(2 * k))
    x = W.unit(x - lean * (x @ lean))
    y = np.cross(lean, x)
    m = max(3, round(H / 33))
    for h in range(m):
        t = (h + 0.5) / m
        r = (0.21 * H + 16) * (1 - 0.62 * t ** 1.4) * (1 + 0.24 * math.sin(2.6 * h + k)) + 3
        n = max(6, round(math.tau * r / 31))
        for i in range(n):
            a = math.tau * (i + 0.5 * (h % 2)) / n
            o = x * math.cos(a) + y * math.sin(a)
            knob = 7 * math.sin(2.7 * i + 1.9 * h + k)
            w.part = "tufa"
            hue = A if h == 0 else (C if (h + k) % 3 == 0 else W.BLUE)
            w.plate(d * 462 + lean * H * t + o * (r + knob), W.unit(o + lean * 0.5 * math.sin(3.1 * i + h)), lean, (math.tau * r / n * 0.88, 17, H / m * 0.94), hue)
    top = d * 462 + lean * H
    for i in range(7 if H > 150 else 4):                          # and it goes off like a cauliflower at the top
        a = 2.39996 * i
        o = x * math.cos(a) + y * math.sin(a)
        R = 0.055 * H + 9
        c = top + o * R * 1.35 * math.sqrt(i / 2.2) + lean * (6 + 9 * math.cos(1.7 * i))
        for j, n in enumerate(W.fibonacci(9)):
            if n @ Z < -0.4:
                continue
            v = W.unit(x * (n @ X) + y * (n @ Y) + lean * (n @ Z))
            w.part = "curd"
            w.plate(c + v * R * 0.80, v, W.tangent_pair(v)[0], (R * 0.86, 7, R * 0.86), C if k % 2 else B)
    if k % 2 == 0:
        w.sow(d * 462 + lean * (H + 0.055 * H + 30), lean, (W.BED, W.CLIMB, W.LEDGE)[k // 2 % 3])


def needles(w):
    for d, H, k in towers():
        tower(w, d, H, k)


def jetty(w):
    """When they built this it was a perfectly good jetty."""
    q0 = 0.35
    o, f = frame(q0)
    n = 13
    for i in range(n):
        a = 0.52 + 0.70 * i / (n - 1)
        d = W.unit(Y * math.cos(a) + o * math.sin(a))
        p0 = W.unit(Y * math.cos(0.52) + o * math.sin(0.52)) * 566
        v = W.unit(o * 0.955 - Y * 0.30)
        p = p0 + v * 39 * i
        u = W.unit(np.cross(f, v))
        u = u if u @ Y > 0 else -u
        w.part = "plank"
        w.plate(p, u, f, (35, 8, 74), B if i % 2 else W.BLUE)
        if i % 3 == 0:
            for z in (-1, 1):
                g = W.unit(p + f * z * 34)
                lo, hi = rise(g) - 6, np.linalg.norm(p) - 6
                m = max(1, round((hi - lo) / 60))
                for h in range(m):
                    w.part = "post"
                    w.plate(g * (lo + (hi - lo) * (h + 0.5) / m), f, g, (11, 11, (hi - lo) / m * 0.95), C if h % 2 else B)
    end = p + v * 48 - u * 92                                     # and that is a perfectly good boat
    for i in range(3):
        w.part = "rope"
        w.plate(p + v * 26 - u * (14 + 22 * i), v, u, (5, 5, 20), A)
    s = np.cross(u, v)
    for i in range(5):
        wide = (17, 25, 27, 23, 12)[i]
        w.part = "boat"
        for z in (-1, 1):
            w.plate(end + v * (-52 + 26 * i) + s * z * wide, W.unit(s * z - u * 0.4), v, (25, 6, 26), C)
        w.plate(end + v * (-52 + 26 * i) - u * 11, u, v, (2 * wide - 9, 6, 25), W.BLUE)
    w.part = "people"
    person(w, end - u * 7, u, v, A, C, (0.6, 0.6), 0.72)
    person(w, p - v * 40 + u * 5, u, v, C, B, (0.4, 1.9), 0.85)


def marks(w):
    """One post for every time they had to come and move the sign."""
    for i in range(9):
        a = 0.16 + 0.105 * i
        q = 2.2 + 0.05 * i
        d = W.unit(Y * math.cos(a) + frame(q)[0] * math.sin(a))
        f = W.unit(frame(q)[0] - d * (frame(q)[0] @ d))
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        w.part = "sign"
        w.plate(c + d * 28, f, d, (8, 8, 54), W.BLUE)
        w.plate(c + d * 62 + f * 6, f, s, (26, 6, 46), (C, A)[i % 2])
    for i in range(26):
        a = 0.25 + 0.72 * ((i * 0.618) % 1)
        d = W.unit(Y * math.cos(a) + frame(2.39996 * i)[0] * math.sin(a))
        w.sow(d * (rise(d) + 3), d, (W.BED, W.CLIMB, W.LEDGE)[i % 3])


def gulls(w):
    for i in range(34):
        d, H, k = towers()[(i * 7) % 27]
        x, y = W.tangent_pair(d)
        a = 1.7 * i
        o = x * math.cos(a) + y * math.sin(a)
        t = W.unit(-x * math.sin(a) + y * math.cos(a))
        c = d * (500 + 0.8 * H + 25 * (i % 3)) + o * (82 + 0.12 * H)
        w.part = "gull"
        for z in (-1, 1):
            w.plate(c + o * z * 17, W.unit(d - o * z * 0.45), o, (12, 4, 31), A if i % 2 else W.BLUE)


def lake(w):
    def paint(d, i, h):
        a = math.acos(max(-1, min(1, float(d @ Y))))
        if a < 1.03:
            return ("shore", (C, W.BLUE, B)[int((rise(d) - 466) // 11) % 3], False, 0)
        return ("lake", B if (i + 2 * h) % 4 == 0 else (A if (i + 2 * h) % 4 == 2 else W.BLUE), False, 0)
    ground(w, rise, 36, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    jetty(w)
    needles(w)
    gulls(w)
    marks(w)
    lake(w)
    core(w)
    air.fill(w, "flake", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="boat")
    land.first(w, "people", "boat", "rope", "plank", "post", "sign", "curd", "tufa", "gull", "shore", "lake", "core")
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
    "whole": look(frame(0.9)[0] * 1050 + Y * 230, frame(0.6)[0] * 280, 106, Y),
    "jetty": look(frame(0.95)[0] * 780 + Y * 420, frame(0.35)[0] * 790 + Y * 330, 104, Y),
    "between": look(W.unit(towers()[3][0] + towers()[6][0]) * 600, towers()[4][0] * 660, 110, towers()[3][0]),
    "top": look(towers()[12][0] * 920 + Y * 150, towers()[12][0] * 760, 104, Y),
    "rings": look(Y * 860 + X * 300 + Z * 220, Y * 520, 104, X),
    "far": look(frame(3.7)[0] * 1040 - Y * 340, Y * 0, 106, Y),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Flamingos", "cytoplasm": ("Saltlake", "clumps"), "sky": "Shallows"}
FLORA = [
    {"species": "Columbine", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GiantPad", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Papyrus", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.55},
    {"species": "Turnip", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Triturus", "Time", 4), ("Calopteryx", "Mass", 4), ("Carassius", "Charge", 4), ("Sturgeon", "Space", 4), ("Manatee", "Space", 2))]
HIVES = []
