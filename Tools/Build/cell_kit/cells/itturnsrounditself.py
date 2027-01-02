"""Great propellers standing on the bottom of a narrow sea, turning because the tide is going through.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "itturnsrounditself"
SEED = 4289
NAME = "When the Tide Turns, They Turn Round"
DESCRIPTION = "There is no wind down here, and there does not need to be. The whole of the sea goes through this gap twice a day, one way and then the other, and in the middle of it they have stood a row of propellers on legs. For ten minutes it all stops. Then they turn round, very slowly, and start again the other way. The seals worked it out in a week, and they ride through on purpose. Fly with the tide between the blades, down past the legs to the crabs, and then up to the ferry on top"
ORIGIN = {
    "maker": "the moon, which does most of it",
    "today": "a narrow sea, and something to stand in it",
    "needs": "ten minutes to turn round in",
}
G0 = 456.0
H = W.frame([0.24, 0.92, 0.32], [0.92, 0.18, 0.36])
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
LEV = R + 4.0


def spot(a, r):
    return UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)


def P(x, z, h):
    return UP * (LEV + h) + F * x + S * z


def stick(w, p, q, a, b, t, k=0.97):
    """from here to there"""
    v = W.unit(q - p)
    o = UP if abs(v @ UP) < 0.8 else F
    w.plate((p + q) / 2, W.unit(o - v * (o @ v)), v, (a, b, np.linalg.norm(q - p) * k), t)


def hoop(w, c, v, ref, r, n, wide, thick, cols, tilt=0.0, off=0.0, flat=1.0):
    """a ring of plates round v. Most bodies are made of these"""
    a = W.unit(ref - v * (ref @ v))
    b = np.cross(v, a)
    for j in range(n):
        g = math.tau * (j + off) / n
        o = a * math.cos(g) + b * math.sin(g) * flat
        t = W.unit(-a * math.sin(g) + b * math.cos(g) * flat)
        m = W.unit(np.cross(t, v))
        if m @ o < 0:
            m = -m
        w.plate(c + o * r, W.unit(m + v * tilt), t, (wide, thick, math.tau * r * (1 + flat) / 2 / n * 0.95), cols[j % len(cols)])


def run(t, z=0.0, h=0.0):
    # along the street, and across it
    return W.unit(UP * math.cos(t) + F * math.sin(t) + S * (z / R)) * (R + h)


def rise(d):
    return R + 8 + 9 * math.sin(13 * d @ F + 4 * math.sin(3 * d @ S)) * (0.4 + 0.6 * abs(d @ UP))


def mill(w, d, f, high, r, spin, hue, yellow):
    s = np.cross(d, f)
    b = d * rise(d)
    hub = d * (R + high) + f * 58 * r / 200
    k = r / 200
    w.part = "blade"
    for j in range(3):
        g = spin + math.tau * j / 3
        v = d * math.cos(g) + s * math.sin(g)
        t = np.cross(f, v)
        for i in range(7):                                        # they twist, so that they work both ways
            q = (i + 0.5) / 7
            tw = 0.95 * (1 - q) + 0.12
            n = W.unit(f * math.cos(tw) + t * math.sin(tw))
            w.plate(hub + v * (30 * k + (r - 30 * k) * q), n, v, ((62 - 34 * q) * k, 11 * k, (r - 30 * k) / 7 * 0.96), hue if i != 5 else W.BLUE)
    w.part = "hub"
    for j in range(4):
        hoop(w, hub - f * (20 + 32 * j) * k + f * 12 * k, f, d, (25, 30, 30, 22)[j] * k, 8, 31 * k, 9 * k, (yellow,) if j % 2 == 0 else (W.BLUE,))
    w.plate(hub + f * 30 * k, f, d, (30 * k, 24 * k, 30 * k), yellow)
    top = hub - f * 58 * k - d * 34 * k
    n = max(4, int((high - 34 * k) / 44))
    w.part = "leg"
    for h in range(n):
        q = (h + 0.5) / n
        rr = (31 - 10 * q) * k
        hoop(w, b + (top - b) * q, W.unit(top - b), f, rr, 7, float(np.linalg.norm(top - b)) / n * 0.95, 9 * k, (W.BLUE,) if h % 3 else (yellow,))
    for j in range(3):
        a = math.tau * j / 3 + 0.5
        o = f * math.cos(a) + s * math.sin(a)
        stick(w, b + d * 78 * k, W.unit(b + o * 112 * k) * (R + 14), 17 * k, 17 * k, yellow)
        e = W.unit(b + o * 118 * k)
        w.plate(e * (R + 17), e, turned(e, o), (48 * k, 15, 48 * k), W.BLUE)


def flow(d):
    # which way the tide is going
    return turned(d, F + 0.35 * S * math.sin(2.0 * math.atan2(d @ S, d @ UP)))


FIELD = [(UP, 372.0, 232.0)] + [(spot(a, q), 238.0, 138.0) for a, q in ((0.55, 1.10), (1.75, 1.05), (2.95, 1.15), (4.15, 1.08), (5.35, 1.12), (1.15, 1.95), (3.05, 2.05), (5.0, 1.98))]


def mills(w):
    for i, (d, h, r) in enumerate(FIELD):
        mill(w, d, flow(d), h, r, 0.35 + 0.8 * i, C, B)


def seal(w, c, d, f, k, bank):
    # they worked it out in a week
    u = W.unit(d + np.cross(d, f) * bank)
    s = np.cross(u, f)
    w.part = "seal"
    for j, (x, a, b) in enumerate(((46, 17, 16), (24, 26, 24), (-2, 30, 27), (-28, 24, 21), (-51, 14, 13))):
        w.plate(c + (f * x + u * (7 if j == 0 else 0)) * k, u, f, (a * k, b * k, 25 * k), B)
    for m in (-1, 1):
        w.plate(c + (f * 12 + s * m * 25 - u * 6) * k, W.unit(u + s * m * 0.5), W.unit(s * m - f * 0.5), (14 * k, 5 * k, 30 * k), B)
        w.plate(c + (-f * 74 + s * m * 9) * k, u, W.unit(-f + s * m * 0.5), (11 * k, 5 * k, 26 * k), B)
        w.part = "eye"
        w.plate(c + (f * 55 + s * m * 8 + u * 13) * k, W.unit(u + f * 0.5), s, (5 * k, 4 * k, 5 * k), C)
        w.part = "seal"


def tide(w):
    n = 0
    for i, (d, h, r) in enumerate(FIELD):
        f = flow(d)
        s = np.cross(d, f)
        hub = d * (R + h)
        m = 7 if i == 0 else 5
        for j in range(m):
            g = math.tau * (j + 0.5) / m
            o = d * math.cos(g) + s * math.sin(g)
            w.part = "tide"
            prev = None
            for q in range(15):
                x = (q - 7) * r * 0.26
                turn = 0.0 if x < 0 else 0.0075 * x * 200 / r      # it comes out going round
                e = d * math.cos(g + turn) + s * math.sin(g + turn)
                rad = r * (0.52 + 0.16 * smooth(-0.6 * r, 1.1 * r, x))
                p = hub + f * x + e * rad
                a = float(np.linalg.norm(p))
                if a < R + 40:
                    p = p / a * (R + 40)
                if prev is not None and abs(x) > 0.16 * r:
                    v = p - prev
                    w.plate((p + prev) / 2, W.unit(np.cross(v, np.cross(e, v))), W.unit(v), (17 * r / 200 + 4, 5, float(np.linalg.norm(v)) * 0.90), A)
                prev = p
            if j % 2 == 0:
                x = (-0.9 if j % 4 else 0.62) * r
                seal(w, hub + f * x + W.unit(d * math.cos(g + 0.8) + s * math.sin(g + 0.8)) * r * 0.45, d, f, 0.95 if i == 0 else 0.72, 0.5 * math.sin(j + i))
                n += 1


def ferry(w):
    d = spot(3.6, 0.62)
    f = turned(d, np.cross(d, F))
    s = np.cross(d, f)
    c = d * (R + 505)
    w.part = "ferry"
    for j in range(8):
        x = 36 * (j - 3.5)
        q = 1 - (abs(j - 3.5) / 4.1) ** 2.6
        for m in (-1, 1):
            for h in range(2):
                w.plate(c + f * x + s * m * (24 + 14 * h) * q + d * (10 + 24 * h), W.unit(s * m - d * (0.6 - 0.4 * h)), W.unit(f - s * m * 0.5 * (j - 3.5) / 3.5 * (abs(j - 3.5) > 2)), (27, 9, 36), C if h else B)
        w.plate(c + f * x + d * 46, d, f, (78 * q, 8, 34), W.BLUE)
    for j in range(4):
        for m in (-1, 1):
            w.plate(c + f * (38 * j - 57) + s * m * 24 + d * 68, s, f, (34, 8, 36), W.BLUE if j % 2 else A)
    hoop(w, c + f * 20 + d * 104, d, f, 17, 7, 38, 8, (C,))
    w.part = "top"                                                # and that is the top of the sea
    for h in range(4):
        r = 118 + 52 * h
        n = round(math.tau * r / 60)
        for j in range(n):
            if (j + 2 * h) % 3 == 0:
                continue
            a = math.tau * (j + 0.5 * h) / n
            o = f * math.cos(a) * 1.25 + s * math.sin(a)
            e = W.unit(c + o * r)
            w.plate(e * (R + 522 + 5 * math.sin(3 * a + h)), e, turned(e, np.cross(d, o)), (36, 6, 44), W.BLUE if (j + h) % 2 else A)


def bottom(w):
    made = [e[0] for e in FIELD]
    n = 0
    for i in range(330):
        z = 0.93 - 1.88 * (i + 0.5) / 330
        d = spot(2.399963 * i + 0.3, math.acos(z))
        if any(d @ e > (0.955 if k < len(FIELD) else 0.966) for k, e in enumerate(made)):
            continue
        made.append(d)
        n += 1
        f = flow(d)
        s = np.cross(d, f)
        c = d * (rise(d) + 4)
        k = n % 5
        if k in (0, 2):                                           # it all leans the same way
            w.part = "weed"
            for m in (-1, 0, 1):
                p = c + s * 21 * m
                for h in range(5):
                    v = W.unit(d * (1.15 - 0.17 * h) + f * (0.25 + 0.20 * h) + s * 0.14 * math.sin(2 * h + m + n))
                    w.plate(p + v * 17, W.unit(np.cross(v, s)), v, (15 - 1.5 * h, 5, 33), B if (h + m) % 3 else A)
                    p = p + v * 34
        elif k == 1:
            w.part = "crab"
            w.plate(c + d * 17, d, s, (31, 14, 46), C)
            for m in (-1, 1):
                stick(w, c + s * m * 20 + d * 20, c + s * m * 40 + f * 26 + d * 30, 7, 7, C)
                w.plate(c + s * m * 36 + f * 40 + d * 32, d, W.unit(f - s * m * 0.4), (17, 9, 23), C)
                for g in range(3):
                    stick(w, c + s * m * 22 + f * (9 - 12 * g) + d * 14, c + s * m * 46 + f * (12 - 20 * g), 5, 5, C)
        elif k == 3:
            w.part = "rock"
            w.plate(c + d * 18, W.unit(d + f * 0.4), W.unit(s + d * 0.2), (56, 40, 62), W.BLUE)
            w.plate(c + d * 40 + s * 10, W.unit(d - f * 0.3), f, (34, 26, 38), B)
        else:
            w.part = "star"
            for j in range(5):
                a = math.tau * j / 5 + n
                o = f * math.cos(a) + s * math.sin(a)
                w.plate(c + o * 22 + d * 6, d, o, (12, 7, 32), C)


def floor(w):
    def paint(d, i, h):
        v = math.sin(13 * d @ F + 4 * math.sin(3 * d @ S))
        return ("sand", C if v > 0.45 else W.BLUE if v > -0.6 else B, (i + 2 * h) % 2 == 0, 0)
    ground(w, rise, 52, paint)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    mills(w)
    tide(w)
    ferry(w)
    bottom(w)
    floor(w)
    core(w)
    air.fill(w, "fish", "river", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="boat")
    land.first(w, "eye", "blade", "hub", "seal", "leg", "tide", "ferry", "top", "star", "crab", "weed", "rock", "sand", "core")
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
    "whole": look(F * 820 + S * 460 + UP * 860, UP * 500, 104, UP),
    "front": look(UP * (R + 330) + F * 420 - S * 60, UP * (R + 372), 104, UP),
    "through": look(UP * (R + 420) - F * 210 + S * 90, UP * (R + 330) + F * 260, 104, UP),
    "floor": look(spot(0.55, 0.72) * (R + 90), spot(0.55, 1.12) * (R + 200), 104, spot(0.55, 0.9)),
    "ferry": look(spot(3.4, 0.95) * (R + 260), spot(3.6, 0.62) * (R + 480), 104, UP),
    "far": look(-F * 860 + S * 560 + UP * 460, UP * 260, 104, UP),
}
PARTS = {"nucleus": "Turbine", "membrane": "Greatwave", "cytoplasm": ("Eelgrass", "streams"), "sky": "Windfarm"}
FLORA = [
    {"species": "Padina", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaGrapes", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Enhydra", "Mass", 4), ("Heterocentrotus", "Charge", 4), ("Hapalochlaena", "Time", 4), ("HorseshoeCrab", "Space", 4), ("Octopus", "Mass", 4))]
HIVES = []
