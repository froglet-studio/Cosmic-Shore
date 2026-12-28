"""A car ferry with both ends open, and the lorries going in at one end and out at the other.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "keepleft"
SEED = 4020
NAME = "Keep Left, Keep Left"
DESCRIPTION = "It opens its mouth, and they drive in, one behind the other, and a man in a yellow coat waves both his arms. Then it opens the other end, and they all drive out, and it is another country."
ORIGIN = {
    "maker": "somebody at a door, waving",
    "today": "a ship that is open at both ends",
    "needs": "another country, and it is not far",
}
G0 = 456.0
H = W.frame([0.18, 0.94, 0.29], [0.92, -0.10, 0.38])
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


def drum(w, part, p, q, r0, r1, m, hue, other=None):
    """A round thing from p to q, of plates."""
    v = W.unit(q - p)
    e, g = W.tangent_pair(v)
    size = np.linalg.norm(q - p)
    w.part = part
    for i in range(m):
        b = math.tau * (i + 0.5) / m
        o = e * math.cos(b) + g * math.sin(b)
        t = W.unit(v * size + o * (r1 - r0))
        s = np.cross(v, o)
        w.plate((p + q) / 2 + o * (r0 + r1) / 2, W.unit(np.cross(s, t)) * (1 if np.cross(s, t) @ o > 0 else -1), t, (math.tau * (r0 + r1) / 2 / m * 0.93, 6, math.hypot(size, r1 - r0) * 0.96), hue if other is None or i % 2 else other)


def flat(d, f):
    return W.unit(f - d * (f @ d))
def lorry(w, c, u, f, hue, cab, long=84, tall=54):
    """c is on the road, in the middle."""
    s = np.cross(u, f)
    w.plate(c + u * (22 + tall / 2) - f * 14, u, f, (45, tall, long), hue)
    w.plate(c + u * 37 + f * (long / 2 + 5), u, f, (41, 40, 29), cab)
    w.plate(c + u * 47 + f * (long / 2 + 22), f, s, (17, 5, 35), W.BLUE)
    for x in (-long * 0.42, long * 0.14, long / 2 + 6):
        for z in (-1, 1):
            w.plate(c + u * 9 + f * x + s * z * 17, s, f, (17, 8, 17), W.BLUE)


def house(w, c, u, f, floors, hue, trim, K=1.0):
    """A tall thin one, with somebody's washing on it."""
    s = np.cross(u, f)
    for h in range(floors):
        z = (28 + 56 * h) * K
        w.part = "house"
        for m in (-1, 1):
            w.plate(c + u * z + f * m * 42 * K, f, s, (52 * K, 9, 92 * K), hue if h % 2 else W.BLUE)
            w.plate(c + u * z + s * m * 42 * K, s, f, (52 * K, 9, 72 * K), W.BLUE if h % 2 else hue)
        w.part = "balcony"
        if h:
            w.plate(c + u * (z - 24 * K) + f * 61 * K, u, s, (26 * K, 6, 84 * K), trim)
            w.plate(c + u * (z - 11 * K) + f * 75 * K, f, s, (19 * K, 4, 84 * K), trim)
    w.part = "roof"
    w.plate(c + u * (56 * floors + 5) * K, u, s, (106 * K, 8, 106 * K), trim)




UP = Y
S1, S2 = X, Z                                                     # the ship points along S1
DECK = 552.0
TOP = 712.0
BOW = 0.60                                                        # how far round the deck goes, each way
SEA = 464.0


def way(t):
    """The road, all the way round. It goes through the ship and out of the other end."""
    t = (t + math.pi) % math.tau - math.pi
    a = abs(t)
    d = UP * math.cos(t) + S1 * math.sin(t)
    if a < BOW:
        r = DECK / math.cos(a)
    elif a < 1.30:
        x = (a - BOW) / (1.30 - BOW)
        r = 488 + (DECK / math.cos(BOW) - 488) * (1 - x) ** 1.35
    else:
        r = 488.0
    return d * r


def road(t):
    c = way(t)
    f = W.unit(way(t - 0.004) - way(t + 0.004)) * -1
    u = W.unit(np.cross(f, S2))
    return c, (u if u @ c > 0 else -u), f


def across(p):
    return W.unit(p)


def driving(w):
    """Leave it in gear."""
    t, k = 0.0, 0
    ts = [0.0]
    while ts[-1] < math.tau:                                      # even steps along the road itself
        q = ts[-1]
        ts.append(q + 4.0 / np.linalg.norm(way(q + 0.001) - way(q)) * 0.001)
    n = len(ts)
    m = round(4.0 * n / 146)
    for j in range(m):
        for lane in (-1, 1):
            i = int((j + (0.25 if lane > 0 else 0)) / m * n) % n
            c, u, f = road(ts[i])
            c = c + u * 6 + S2 * lane * 33
            k = j * 2 + (lane > 0)
            w.part = "lorry"
            if k % 5 == 3:                                        # a family, with everything on the roof
                w.plate(c + u * 20, u, f, (38, 18, 76), (A, C)[j % 2])
                w.plate(c + u * 37 - f * 4, u, f, (33, 14, 44), W.BLUE)
                w.plate(c + u * 53 - f * 4, u, f, (30, 15, 38), (C, A)[j % 2])
                w.plate(c + u * 67 - f * 8, u, f, (20, 9, 26), B)
            elif k % 7 == 5:
                lorry(w, c, u, f, A, C, 92, 34)
            else:
                lorry(w, c, u, f, (C, B, A, C)[k % 4], (A, C, B)[k % 3])


def tarmac(w):
    n = 88
    for i in range(n):
        c, u, f = road(math.tau * i / n)
        inside = abs((math.tau * i / n + math.pi) % math.tau - math.pi) < BOW
        step = np.linalg.norm(way(math.tau * (i + 0.5) / n) - way(math.tau * (i - 0.5) / n))
        w.part = "road"
        for z in (-1, 1):
            w.plate(c + S2 * z * 34, u, f, (55, 8, step * 0.94), W.BLUE if not inside else (B, W.BLUE)[i % 2])
        w.part = "line"
        w.plate(c, u, f, (9, 9, step * 0.6), A)


def bx(x):
    """Half of how wide she is."""
    return 116.0


def ship(w):
    long = DECK * math.tan(BOW)
    n = 18
    for i in range(n):
        x = -long + 2 * long * (i + 0.5) / n
        for z in (-1, 1):
            y = z * bx(x)
            low = math.sqrt(max(0, SEA ** 2 - x * x - y * y)) - 8
            m = max(5, round((TOP - low) / 45))
            for h in range(m):
                q = low + (TOP - low) * (h + 0.5) / m
                port = h == m - 2 and i % 3 == 1
                w.part = "hull"
                w.plate(S1 * x + S2 * y + UP * q, S2 * z, S1, ((TOP - low) / m * 0.95, 9, 2 * long / n * 0.96), A if port else W.BLUE if q > 640 else C)
        for y in (-92, -46, 0, 46, 92):
            w.part = "roof"
            w.plate(S1 * x + S2 * y + UP * (TOP + 6), UP, S1, (43, 8, 2 * long / n * 0.95), W.BLUE if (i + y // 46) % 2 else B)
    w.part = "cabin"
    for h in range(3):
        l, b = 250 - 30 * h, 82 - 8 * h
        for j in range(9):
            x = -30 + l * (j - 4) / 4.5
            for z in (-1, 1):
                w.plate(S1 * x + S2 * z * b + UP * (742 + 47 * h), S2 * z, S1, (43, 8, l / 4.5 * 0.92), A if (j + h) % 2 else W.BLUE)
        for z in (-1, 1):
            for y in (-1, 0, 1):
                w.plate(S1 * (-30 + z * (l + 4)) + S2 * y * b * 0.62 + UP * (742 + 47 * h), S1, S2, (43, 8, b * 0.58), W.BLUE)
        for j in range(5):
            w.plate(S1 * (-30 + l * (j - 2) / 2.5) + UP * (768 + 47 * h), UP, S1, (b * 1.7, 6, l / 2.5 * 0.94), B)
    w.part = "bridge"                                             # somebody up there is having some tea
    for y in range(-3, 4):
        w.plate(S1 * 172 + S2 * y * 35 + UP * 890, W.unit(S1 - UP * 0.2), S2, (32, 6, 32), A)
    for y in range(-3, 4):
        w.plate(S1 * 140 + S2 * y * 35 + UP * 914, UP, S1, (33, 7, 78), C)
    w.part = "funnel"
    for z in (-1, 1):
        p = S1 * -150 + S2 * z * 34 + UP * 878
        drum(w, "funnel", p, p + UP * 44 - S1 * 8, 27, 26, 9, C)
        drum(w, "funnel", p + UP * 46 - S1 * 8, p + UP * 74 - S1 * 14, 26, 25, 9, A)
        drum(w, "funnel", p + UP * 76 - S1 * 14, p + UP * 100 - S1 * 19, 25, 25, 9, B)
    for j in range(5):
        for z in (-1, 1):
            c = S1 * (-190 + 82 * j) + S2 * z * 107 + UP * 762
            w.part = "boat"
            for m in (-1, 1):
                w.plate(c + S2 * m * 9, W.unit(S2 * m - UP * 0.6), S1, (24, 5, 60), C)
            w.plate(c + UP * 15, UP, S1, (28, 5, 48), A)


def jaw(w):
    """It is quite alarming if nobody has told you."""
    x0 = DECK * math.tan(BOW)
    hinge = S1 * x0 + UP * (TOP + 4)
    for way_, tilt in ((1, 1.22), (-1, 1.0)):
        ex = S1 * way_
        out = ex * math.cos(tilt) + UP * math.sin(tilt)
        up = -ex * math.sin(tilt) + UP * math.cos(tilt)
        h0 = ex * x0 + UP * (TOP + 4)
        for j in range(4):
            a, b = j / 4, (j + 1) / 4
            wa, wb = 112 * (1 - a ** 2.2), 112 * (1 - b ** 2.2)
            for h in range(4):
                for z in (-1, 1):
                    p = h0 + out * (150 * a + 6) + S2 * z * (wa + 3) - up * (20 + 38 * h)
                    q = h0 + out * (150 * b + 6) + S2 * z * (wb + 3) - up * (20 + 38 * h)
                    v = W.unit(q - p)
                    w.part = "jaw"
                    w.plate((p + q) / 2, W.unit(np.cross(v, up)), v, (35, 9, np.linalg.norm(q - p) * 0.92), C if h > 1 else W.BLUE)
            w.part = "jaw"
            w.plate(h0 + out * 150 * (a + b) / 2 + up * 2, up, out, ((wa + wb) * 0.92, 8, 34), W.BLUE)
        for z in (-1, 1):                                         # what holds it up
            w.part = "ram"
            bar(w, h0 - UP * 70 + S2 * z * 122, h0 + out * 84 - up * 20 + S2 * z * 122, 3, 11, A)


def land_(w):
    def rise(d):
        return SEA + (12 if d @ UP < 0.58 else 0)

    def paint(d, i, h):
        if abs(d @ S2) < 0.15 and d @ UP < 0.80:
            return None                                           # the road is over it
        if d @ UP > 0.58:
            k = abs(d @ S2) - 0.25
            return ("sea", A if 0 < k < 0.08 else W.BLUE if (i + h) % 3 else B, (i + h) % 4 == 0 and abs(d @ S2) > 0.4, 0)
        here = d @ S1 > 0                                         # and that side is abroad
        return ("land", (W.BLUE if h % 2 else C) if here else (W.BLUE if h % 2 else B), (i * 2 + h) % 5 == 0, 0)
    ground(w, rise, 34, paint)


def waving(w):
    for k, t in enumerate((0.78, 1.0, -0.78, -1.0, 1.5, 2.2, -1.5, -2.2)):
        c, u, f = road(t)
        z = (-1) ** k
        w.part = "man"
        person(w, c + S2 * z * 78, u, W.unit(-S2 * z), A, C, (2.6, 2.6 if k % 2 else 0.9), 1.0)
    for k in range(18):                                           # up on the roof, being ill, or saying goodbye
        z = (-1) ** k
        w.part = "man"
        person(w, S1 * (-290 + 34 * k) + S2 * z * 98 + UP * (TOP + 12) if abs(-290 + 34 * k) > 235 else S1 * (-206 + 82 * (k % 5)) + S2 * z * (70 + 0 * k) + UP * 912, UP, S2 * z, (B, A, C)[k % 3], W.BLUE, (0.5, 2.4 if k % 3 else 0.5), 0.72)
    for side in (-1, 1):                                          # two borders, each with its own hat
        hue = C if side > 0 else B
        for k, (t, y) in enumerate(((1.62, 150), (1.95, -170), (2.25, 165), (1.75, 280), (2.1, -300), (2.6, 230))):
            d = W.unit(UP * math.cos(t) + S1 * side * math.sin(t) + S2 * y / 470)
            f = turned(d, -S2 * np.sign(y))
            s = np.cross(d, f)
            c = d * 482
            w.part = "house"
            K = 0.9 + 0.2 * (k % 2)
            for z in (-1, 1):
                w.plate(c + d * 34 * K + f * z * 40 * K, f, s, (64 * K, 8, 82 * K), A if z > 0 else W.BLUE)
                w.plate(c + d * 34 * K + s * z * 38 * K, s, f, (64 * K, 8, 70 * K), W.BLUE)
                e = f if side > 0 else s                          # they do their roofs the other way
                g = s if side > 0 else f
                w.plate(c + d * (84 if side > 0 else 100) * K + e * z * 25 * K, W.unit(d * (1 if side > 0 else 0.6) + e * z), g, ((62 if side > 0 else 78) * K, 8, 98 * K), hue)
        c, u, f = road(side * 2.75)
        w.part = "gate"
        for z in (-1, 1):
            bar(w, c + S2 * z * 76, c + S2 * z * 76 + u * 150, 3, 13, W.BLUE)
        for j in range(5):
            w.plate(c + u * 164 + S2 * (j - 2) * 37, u, S2, (17, 17, 35), hue if j % 2 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    waving(w)
    jaw(w)
    driving(w)
    ship(w)
    land_(w)
    tarmac(w)
    core(w)
    air.fill(w, "car", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="gulls")
    land.first(w, "man", "lorry", "line", "ram", "jaw", "boat", "bridge", "funnel", "cabin", "gate", "house", "hull", "roof", "road", "land", "sea", "core")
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
    "whole": look(S1 * 760 + UP * 640 + S2 * 700, UP * 220, 104, UP),
    "mouth": look(S1 * 800 + UP * 560 + S2 * 60, S1 * 300 + UP * 640, 96, UP),
    "deck": look(S1 * 330 + UP * 672, UP * 612 - S1 * 200, 104, UP),
    "out": look(-S1 * 790 + UP * 470 + S2 * 300, -S1 * 300 + UP * 600, 100, UP),
    "bridge": look(S1 * 420 + UP * 1000 - S2 * 230, S1 * 40 + UP * 800, 100, UP),
    "far": look(-S1 * 640 - UP * 640 + S2 * 660, UP * 60, 108, UP),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Dinghies", "cytoplasm": ("Angling", "layers"), "sky": "Holdeverything"}
FLORA = [
    {"species": "JadeVine", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.51},
    {"species": "Calla", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Salvinia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "MushroomCoral", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.54},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Egret", "Charge", 4), ("Betta", "Time", 4), ("Heterocentrotus", "Space", 4), ("Megaptera", "Mass", 2), ("TreeFrog", "Charge", 4))]
HIVES = []
