"""Twenty one elephants being walked over a brand new bridge, to show everybody that it will not fall down.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "twentyoneelephants"
SEED = 4113
NAME = "If It Holds Them It Will Hold You"
DESCRIPTION = "Two stone towers in a river with a road hung between them on wires. In 1884 nobody believed in it, so a circus took its elephants across in a line, and after that everybody went on it."
ORIGIN = {
    "maker": "a river with a city on each side, and a ferry that was always late",
    "today": "a road hung up on wires",
    "needs": "twenty one volunteers",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.26], [0.91, 0.03, -0.41])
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
L, S = X, Z                                                       # L is along the bridge
R = 464.0
PIER = 300.0
HEAD = 1012.0


def floor(x, z=0.0):
    return math.sqrt(max(0.0, R * R - x * x - z * z))


def road(x):
    return 662 - 0.00030 * x * x


def cable(x):
    a = abs(x)
    if a <= PIER:
        return road(0) + 42 + (HEAD - 24 - road(0) - 42) * (a / PIER) ** 2
    t = (a - PIER) / (790 - PIER)
    return (HEAD - 24) * (1 - t) + (road(790) + 16) * t - 78 * math.sin(math.pi * t) * (1 - 0.4 * t)


def run(w, p, q, wide, team, face, step=56, thick=None):
    v = q - p
    n = max(1, round(np.linalg.norm(v) / step))
    for i in range(n):
        w.plate(p + v * (i + 0.5) / n, turned(W.unit(v), face), W.unit(v), (wide, thick or wide, np.linalg.norm(v) / n * 0.95), team)


def elephant(w, x, k, K=0.80):
    c = L * x + UP * (road(x) + 9)
    f = W.unit(L - UP * 0.0006 * x)
    u = np.cross(f, S)
    u = u if u @ UP > 0 else -u
    c = c + S * 9 * math.sin(2.2 * k)
    col = C if k % 5 != 3 else B
    w.part = "elephant"
    for i in range(2):
        w.plate(c + f * (i - 0.5) * 32 * K + u * (59 + 3 * i) * K, u, f, (46 * K, 42 * K, 31 * K), col)
    h = c + f * 42 * K + u * 72 * K
    w.plate(h, f, u, (32 * K, 27 * K, 36 * K), col)
    for m in (-1, 1):
        w.plate(h + S * m * 30 * K - f * 5 * K, W.unit(f + S * m * 0.4), u, (30 * K, 5 * K, 38 * K), col)
        w.plate(h + S * m * 9 * K + f * 22 * K - u * 13 * K, S, W.unit(f + u * 0.4), (5 * K, 5 * K, 18 * K), W.BLUE)
        for e in (-1, 1):
            g = 0.24 * math.sin(1.7 * k + 1.5 * e + m)
            w.plate(c + f * e * 25 * K + S * m * 14 * K + u * 20 * K, S, W.unit(u + f * g), (17 * K, 16 * K, 38 * K), col)
    for j in range(3):                                            # holding on to the one in front, in case
        w.plate(h + f * (22 + 13 * j) * K - u * (14 + 6 * j - 5 * j * j) * K, W.unit(u + f * 0.5), W.unit(f - u * (0.7 - 0.6 * j)), ((12 - 2 * j) * K, (12 - 2 * j) * K, 16 * K), col)
    w.part = "rug"
    w.plate(c + u * 83 * K, u, f, (38 * K, 5 * K, 34 * K), A if k % 2 else W.BLUE)
    if k % 4 == 0:
        w.part = "rider"
        person(w, c + u * 86 * K, u, f, B if col is C else C, A, (2.7, 0.6), 0.50)


def bridge(w):
    for k in range(21):
        elephant(w, 665 - 66.5 * k, k)
    X = [-775 + 50 * i for i in range(32)]
    for i, x in enumerate(X[:-1]):
        p, q = L * x + UP * road(x), L * (x + 50) + UP * road(x + 50)
        v = W.unit(q - p)
        n = W.unit(np.cross(S, v))
        n = n if n @ UP > 0 else -n
        for e in (-1, 0, 1):
            w.part = "road"
            w.plate((p + q) / 2 + S * e * 41, n, v, (39, 9, 48), W.BLUE if (i + e) % 4 else B)
        for m in (-1, 1):
            w.part = "truss"
            w.plate((p + q) / 2 + S * m * 67 + UP * 26, S, v, (7, 7, 48), W.BLUE)
            w.plate((p + q) / 2 + S * m * 67 - UP * 24, S, v, (12, 9, 48), B)
            a, b = (p - UP * 20, q + UP * 22) if i % 2 else (p + UP * 22, q - UP * 20)
            w.plate((a + b) / 2 + S * m * 67, S, W.unit(b - a), (6, 6, np.linalg.norm(b - a) * 0.86), B)
    for m in (-1, 1):
        z = S * m * 82
        for i in range(32):
            x0, x1 = -790 + 1580 * i / 32, -790 + 1580 * (i + 1) / 32
            w.part = "cable"
            run(w, L * x0 + UP * cable(x0) + z, L * x1 + UP * cable(x1) + z, 14, A, S, 58)
        for i in range(39):
            x = -741 + 39 * i
            if abs(abs(x) - PIER) < 26 or cable(x) - road(x) < 38:
                continue
            w.part = "wire"
            run(w, L * x + UP * (road(x) + 30) + z * 0.94, L * x + UP * (cable(x) - 8) + z, 4.5, A if i % 2 else W.BLUE, S, 78)


def towers(w):
    for e in (-1, 1):
        x = L * e * PIER
        for zc in (-112, 0, 112):
            lo = floor(PIER, zc) - 6
            n = round((HEAD - 118 - lo) / 50)
            for i in range(n):
                y = lo + (HEAD - 118 - lo) * (i + 0.5) / n
                for s in (-1, 1):
                    w.part = "tower"
                    w.plate(x + S * zc + L * s * 25 + UP * y, L, UP, (38, 10, 48), W.BLUE if (i + (zc > 0)) % 3 else B)
                    w.plate(x + S * (zc + s * 19) + UP * y, S, UP, (38, 10, 48), W.BLUE if i % 4 else B)
        for zc in (-56, 56):                                      # two arches with a point at the top, like a church
            for m in (-1, 1):
                for j in range(3):
                    g0, g1 = j / 3, (j + 1) / 3
                    a = S * (zc + m * 37 * math.cos(g0 * math.pi / 2)) + UP * (HEAD - 158 + 74 * g0 ** 0.8)
                    b = S * (zc + m * 37 * math.cos(g1 * math.pi / 2)) + UP * (HEAD - 158 + 74 * g1 ** 0.8)
                    w.part = "arch"
                    w.plate(x + (a + b) / 2, L, W.unit(b - a), (15, 60, np.linalg.norm(b - a) * 0.94), C)
        for j in range(6):
            for h in range(2):
                w.part = "tower"
                w.plate(x + S * (j - 2.5) * 46 + UP * (HEAD - 66 + 48 * h), L, S, (44, 62 + 14 * h, 44), W.BLUE if (j + h) % 3 else B)
        w.part = "flag"
        w.plate(x + UP * (HEAD + 58), L, UP, (6, 6, 58), W.BLUE)
        for j in range(3):
            w.plate(x + UP * (HEAD + 72) + S * (17 + 24 * j), W.unit(L + S * 0.3 * (-1) ** j), S, (28, 5, 23), (C, W.BLUE, C)[j])


HOMES = []


def city(w):
    HOMES.clear()
    for k in range(230):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = S * z + (L * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        x = d @ L
        if abs(x) < 0.52 or d @ UP < -0.75 or (d @ UP > 0 and abs(z) < 0.24) or any(d @ g > math.cos(0.17) for g in HOMES):
            continue
        HOMES.append(d)
        n = len(HOMES)
        f = turned(d, -L * np.sign(x) + UP * 0.2)
        s = np.cross(d, f)
        c = d * (R + 1)
        H = 2 + n % 4
        col = (B, W.BLUE, C, W.BLUE)[n % 4]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 23 + d * (22 + 44 * h), f, s, (42, 7, 54), col)
                w.plate(c + s * m * 26 + d * (22 + 44 * h), s, f, (42, 7, 38), col)
                w.part = "window"
                w.plate(c + f * 28 + s * m * 12 + d * (22 + 44 * h), f, d, (12, 4, 22), W.BLUE if col is not W.BLUE else A)
        w.part = "roof"
        w.plate(c + d * (44 * H + 6), d, f, (62, 9, 58), A if n % 3 == 0 else (B if col is not B else W.BLUE))
        if n % 3 == 1:                                            # everybody who said that it would fall down
            person(w, c + d * (44 * H + 10), d, f, C if col is not C else A, B, (2.7, 0.7), 0.52)


def river(w):
    for k in range(13):
        d = W.unit(L * (0.36 * math.sin(2.7 * k)) + UP * (0.95 - 0.12 * k) + S * (0.55 if k % 2 else -0.55) * (0.6 + 0.12 * k))
        f = turned(d, S * (1 if k % 2 else -1) + UP * 0.2)
        s = np.cross(d, f)
        c = d * (R + 2)
        w.part = "boat"
        for i in range(5):
            x = 17 * (1 - 0.13 * (i - 2) ** 2)
            for m in (-1, 1):
                w.plate(c + f * (i - 2) * 24 + s * m * x + d * 10, W.unit(s * m - d * 0.3), f, (21, 6, 23), (C, B, W.BLUE)[k % 3])
            w.plate(c + f * (i - 2) * 24 + d * 6, d, f, (2 * x, 6, 23), W.BLUE)
        w.plate(c + d * 66, f, d, (6, 6, 104), W.BLUE)
        for h in range(3):
            w.part = "sail"
            w.plate(c + d * (42 + 29 * h) + s * 6 + f * (24 - 8 * h), W.unit(s + f * 0.3), f, (27, 5, 46 - 13 * h), C if k % 3 else A)

    def paint(d, i, h):
        if abs(d @ L) < 0.47:
            return ("river", A if (i + 2 * h) % 4 else W.BLUE, False, 0)
        return ("street", B if (i + h) % 3 else W.BLUE, (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - (12 if abs(d @ L) < 0.47 else 3), 46, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bridge(w)
    towers(w)
    river(w)
    city(w)
    core(w)
    air.fill(w, "flower", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="crown")
    land.first(w, "rug", "rider", "elephant", "flag", "arch", "cable", "wire", "tower", "truss", "road", "sail", "boat", "window", "roof", "house", "river", "street", "core")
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
    "whole": look(S * 900 + UP * 560 + L * 240, UP * 740, 104, UP),
    "line": look(L * 740 + UP * 620 + S * 48 + UP * 70, L * 200 + UP * 690, 104, UP),
    "tower": look(L * -20 + UP * 800 + S * 20, L * PIER + UP * 800, 104, UP),
    "below": look(S * 330 + UP * 480 + L * -90, UP * 720 + L * 100, 104, UP),
    "cable": look(L * -210 + UP * 960 + S * 150, L * 170 + UP * 680, 104, UP),
    "far": look(L * 860 - S * 560 + UP * 520, UP * 680, 104, UP),
}
PARTS = {"nucleus": "Viaducts", "membrane": "Roundandup", "cytoplasm": ("Coronation", "even"), "sky": "Longbridge"}
FLORA = [
    {"species": "PassionFlower", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Flytrap", "element": "Mass", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Rafflesia", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chelodina", "Mass", 4), ("Gharial", "Charge", 2), ("Symphysodon", "Space", 4), ("Hydrochoerus", "Time", 4), ("Clawfish", "Charge", 4))]
HIVES = []
