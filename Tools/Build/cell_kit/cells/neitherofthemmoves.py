"""A field so big that the horses gave up, ploughed by pairs of steam engines that pull a plough between them on a wire.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "neitherofthemmoves"
SEED = 3902
NAME = "Neither of Them Moves"
DESCRIPTION = "The ground was too heavy for horses, and an engine that drove onto it went down to its axles and is still there. So nobody drives on it. There is an engine on this side, and an engine on that side, and a wire in between, and a plough on the wire. This one winds it in, and then that one winds it back. The plough is a see-saw with six blades on each end, so it never has to turn round, and the man who steers it only has to change seats. They whistle to each other. One for go, two for stop, and three for lunch. They have been working together for eleven years and have never met, but each of them knows what the other one had on his sandwich, because it is on the wire."
ORIGIN = {
    "maker": "mud, and two engines who would not go into it",
    "today": "a comb that goes to and fro",
    "needs": "somebody to whistle back",
}
G0 = 456.0
H = W.frame([0.22, 0.94, 0.25], [-0.30, -0.18, 0.94])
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


FIELDS = [(q, t, done) for q, t, done in ((0.20, 0.02, 0.45), (2.30, 0.10, 0.70), (4.38, -0.06, 0.25))]
ACROSS, ALONG = 0.72, 0.62                                        # half of a field between the engines, and half the other way


def local(d, k):
    """Where d is in field k: x from engine to engine, y the way that the work goes, both from -1 to 1 inside it."""
    q0, t0, _ = FIELDS[k]
    q, t = math.atan2(d @ Z, d @ X), math.asin(max(-1, min(1, d @ Y)))
    a = math.atan2(math.sin(q - q0), math.cos(q - q0))
    return a * math.cos(t) / ACROSS, (t - t0) / ALONG


def spot(k, x, y):
    q0, t0, _ = FIELDS[k]
    t = t0 + y * ALONG
    return dirn(q0 + x * ACROSS / math.cos(t), t)


def rise(d):
    t = d @ Y
    out = min(max(abs(a), abs(b)) for a, b in (local(d, k) for k in range(3)))
    return 484 + 7 * math.sin(4 * (d @ X) + 1) * math.sin(3 * t) + 34 * smooth(1.25, 1.9, out)


def country(w):
    def paint(d, i, h):
        for k in range(3):
            a, b = local(d, k)
            if abs(a) < 0.97 and abs(b) < 1:
                return None
        out = min(max(abs(a), abs(b)) for a, b in (local(d, k) for k in range(3)))
        if out < 1.16:
            return ("lane", W.BLUE, 0, 0)
        return ("grass", (A, W.BLUE, B, W.BLUE)[(h // 2) % 4] if h % 2 == 0 else W.BLUE, i % 2 == 0, 0)
    ground(w, rise, 38, paint)


def furrows(w):
    """The lines run from engine to engine. What has been done is turned up on its edge, and shines."""
    for k in range(3):
        done = FIELDS[k][2]
        rows = 34
        hue = (C, B, C)[k]
        for h in range(rows):
            y = -1 + 2 * (h + 0.5) / rows
            n = 15
            turned = (y + 1) / 2 < done
            for i in range(n):
                x = -0.95 + 1.90 * (i + 0.5) / n
                d = spot(k, x, y)
                t = W.unit(spot(k, x + 0.02, y) - spot(k, x - 0.02, y))
                g = np.cross(d, t)
                g = g if g @ Y > 0 else -g
                L = 1.90 * ACROSS / n * 492
                if turned:
                    w.part = "furrow"
                    w.plate(d * (rise(d) + 5), W.unit(d - g * 0.85), t, (2 * ALONG / rows * 492 * 1.05, 9, L * 0.96), hue if h % 2 else W.BLUE)
                else:
                    w.part = "stubble"
                    w.plate(d * rise(d), d, t, (2 * ALONG / rows * 492 * 0.95, 10, L * 0.96), W.BLUE if h % 3 else A)


def rope(w, a, b, n, hue, fat=6, drop=0.0):
    pts = [a + (b - a) * i / n - W.unit(a) * drop * math.sin(math.pi * i / n) for i in range(n + 1)]
    for x, y in zip(pts, pts[1:]):
        t = W.unit(y - x)
        w.plate((x + y) / 2, W.tangent_pair(t)[0], t, (fat, fat, np.linalg.norm(y - x) * 0.96), hue)


def engine(w, k, side):
    """A great traction engine with a drum of wire hung underneath, standing sideways to the field."""
    y = -1 + 2 * FIELDS[k][2]
    d = spot(k, side * 1.09, y)
    u = d
    into = spot(k, 0, y) - d
    into = W.unit(into - u * (into @ u))
    f = np.cross(u, into) * side                                  # it faces up the field, the way that the work goes
    c = d * (rise(d) + 4)
    s = into
    hue = (B, C, B)[k] if side > 0 else (C, B, A)[k]
    w.part = "engine"
    for h in range(4):                                            # boiler
        for j in range(8):
            e = s * math.cos(math.tau * j / 8) + u * math.sin(math.tau * j / 8)
            w.plate(c + u * 82 + f * (h * 27 - 12) + e * 29, e, f, (22, 7, 26), hue if h % 3 else W.BLUE)
    w.plate(c + u * 82 + f * 89, f, u, (46, 7, 46), W.BLUE)
    for h in range(3):
        w.plate(c + u * (124 + 27 * h) + f * 72, f, u, (23, 23, 25), hue if h < 2 else C if hue is not C else B)
    w.plate(c + u * 62 - f * 52, u, s, (70, 9, 62), W.BLUE)       # where he stands
    for z in (-1, 1):
        w.plate(c + u * 84 - f * 52 + s * z * 33, s, f, (38, 7, 66), hue)
    for z in (-1, 1):                                             # posts and a roof with a frill
        for g in (-84, 40):
            w.plate(c + u * 136 + f * g + s * z * 30, s, u, (6, 6, 62), W.BLUE)
    w.plate(c + u * 171 - f * 20, u, f, (84, 8, 166), hue)
    w.part = "wheel"
    for R, g, n in ((56, -34, 16), (33, 74, 11)):
        for z in (-1, 1):
            m = c + s * z * 45 + f * g + u * R
            for j in range(n):
                a = math.tau * j / n
                e = f * math.cos(a) + u * math.sin(a)
                w.plate(m + e * (R - 6), e, u * math.cos(a) - f * math.sin(a), (17, 9, math.tau * R / n * 0.82), C if hue is not C else B)
                if j % 2 == 0:
                    w.plate(m + e * (R - 13) * 0.52, s, e, (6, 6, (R - 13) * 0.8), W.BLUE)
    m = c + s * 40 + u * 118 + f * 14                             # the flywheel
    for j in range(12):
        a = math.tau * j / 12
        e = f * math.cos(a) + u * math.sin(a)
        w.plate(m + e * 24, e, u * math.cos(a) - f * math.sin(a), (9, 6, 11), A)
    w.part = "drum"
    for j in range(12):
        a = math.tau * j / 12
        e = f * math.cos(a) + s * math.sin(a)
        w.plate(c + f * 22 + u * 40 + e * 25, e, u, (12, 6, 13), A if j % 2 else W.BLUE)
    w.part = "people"
    person(w, c + u * 68 - f * 56, u, into, (A, W.BLUE)[k % 2], C, (2.7, 0.6) if side > 0 else (0.5, 2.0), 0.85)
    w.part = "smoke"
    p0 = c + u * 214 + f * 72
    for i in range(12):
        p = p0 + u * 24 * math.sqrt(i) * 1.7 - f * 0.9 * i * i + s * 9 * i
        R = 15 + 4 * i
        for j in range(5):
            a = math.tau * j / 5 + 0.8 * i
            e = f * math.cos(a) + s * math.sin(a)
            w.plate(p + e * R * 0.8, W.unit(e + u * 0.4), np.cross(u, e), (R * 0.9, 7, R * 0.95), W.BLUE if j % 2 else hue)
    return c + f * 22 + u * 40 + s * 28


def engines(w):
    for k in range(3):
        a, b = engine(w, k, 1), engine(w, k, -1)
        y = -1 + 2 * FIELDS[k][2]
        x = (0.35, -0.40, 0.05)[k]
        d = spot(k, x, y)
        t = W.unit(spot(k, x + 0.02, y) - spot(k, x - 0.02, y))
        g = np.cross(d, t)
        g = g if g @ Y > 0 else -g
        c = d * (rise(d) + 42)
        hue = (A, A, B)[k]
        w.part = "wire"
        for e in (a, b):
            z = 1 if (e - c) @ t > 0 else -1
            p = c + t * z * 40 - d * 12
            N = 11
            last = p
            for i in range(1, N + 1):                             # it lies just over the ground all the way
                v = W.unit(p + (e - p) * i / N)
                r = np.linalg.norm(p) + (np.linalg.norm(e) - np.linalg.norm(p)) * i / N
                q = v * max(r, rise(v) + 24)
                m = W.unit(q - last)
                w.plate((q + last) / 2, W.tangent_pair(m)[0], m, (6, 6, np.linalg.norm(q - last) * 0.96), W.BLUE)
                last = q
        w.part = "plough"                                         # the see-saw
        for z in (-1, 1):
            v = W.unit(t * z + d * (0.32 if z > 0 else -0.10))
            for i in range(5):
                w.plate(c + v * (20 + 32 * i), d, v, (17 + 9 * i, 9, 31), hue)
            for i in range(6):                                    # six blades on each end
                p = c + v * (38 + 24 * i) + g * (i * 13 - 32)
                w.plate(p - d * 25, W.unit(g + t * z * 0.7), W.unit(d - t * z * 0.35), (22, 5, 40), C if hue is not C else B)
            m = c + g * z * 50 - d * 6
            for j in range(12):
                a_ = math.tau * j / 12
                e = t * math.cos(a_) + d * math.sin(a_)
                w.plate(m + e * 30, e, d * math.cos(a_) - t * math.sin(a_), (13, 7, 14), W.BLUE if j % 2 else hue)
        w.part = "people"
        person(w, c + t * 78 + d * 34, d, t, C, B, (1.3, 1.3), 0.8)
        for i in range(22):                                       # and everybody who likes worms
            z = -1 - 0.35 * i / 3
            r = 100 + 40 * math.sin(2.1 * i) ** 2 + 5 * i
            p = c + t * (z * 34) + g * 46 * math.sin(1.7 * i) + d * r * 0.8
            v = W.unit(t + g * 0.5 * math.sin(3 * i))
            o = np.cross(d, v)
            w.part = "gull"
            for y_ in (-1, 1):
                w.plate(p + o * y_ * 15, W.unit(d - o * y_ * (0.5 if i % 2 else -0.35)), W.unit(o * y_ + d * (0.5 if i % 2 else -0.35)), (12, 4, 28), W.BLUE if i % 3 else A)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    engines(w)
    furrows(w)
    country(w)
    core(w)
    air.fill(w, "wheel", "rope", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="sheep")
    land.first(w, "people", "plough", "engine", "drum", "wheel", "wire", "gull", "furrow", "stubble", "smoke", "lane", "grass", "core")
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
    "whole": look(eye(0.75, 900, 420), Y * 20, 106, Y),
    "engine": look(spot(0, 0.72, 0.42) * 690, spot(0, 1.10, -0.12) * 570, 98, spot(0, 1, 0)),
    "plough": look(spot(0, 0.02, 0.16) * 640, spot(0, 0.36, -0.12) * 535, 96, spot(0, 0.2, 0)),
    "wire": look(spot(1, 1.02, 0.12) * 660, spot(1, -0.6, 0.42) * 520, 104, spot(1, 0.4, 0.3)),
    "furrow": look(spot(1, -0.7, -0.95) * 620, spot(1, 0.1, 0.1) * 500, 106, spot(1, -0.3, -0.4)),
    "gulls": look(spot(2, 0.25, -0.05) * 720, spot(2, -0.1, -0.5) * 560, 100, spot(2, 0, 0)),
}
PARTS = {"nucleus": "Railway", "membrane": "Trojanhorse", "cytoplasm": ("Farriery", "even"), "sky": "Pylons"}
FLORA = [
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Maize", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Hops", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "Rambutan", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Helix", "Space", 4), ("Heterocentrotus", "Charge", 4), ("Gurnard", "Time", 4), ("Fregata", "Mass", 4), ("Eunice", "Space", 4))]
HIVES = []
