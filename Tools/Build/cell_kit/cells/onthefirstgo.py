"""A very big new ship at the top of a slope, just let go, with chains piled up on both sides to stop it and a bottle on a string.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onthefirstgo"
SEED = 3918
NAME = "It Has to Break on the First Go"
DESCRIPTION = "If the bottle does not break then it is bad luck for ever, and so they have scratched it a bit beforehand, and nobody is supposed to know. A lady in a hat says the name, and lets go of the string. For a moment nothing happens. That is the worst part. It has taken three years to build, and it weighs as much as a town, and it has never moved in its life. Then somebody at the back says, it is going. And it is. It goes quite slowly, and then it does not. They have put soft soap all the way down. The chains get up off the ground, one heap after another, and there is a great deal of rust. The river is not nearly wide enough. It has been worked out. Everybody has stopped breathing except for the band."
ORIGIN = {
    "maker": "three years, and a lady in a hat",
    "today": "a town that slides into a river",
    "needs": "soft soap",
}
G0 = 456.0
H = W.frame([0.06, 0.98, 0.18], [0.99, -0.09, 0.09])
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


LONG, KEEL, HIGH = 465.0, 610.0, 168.0                              # half as long as it is, where the bottom is, how deep
SLOPE = 0.075


def lie(x, y=0.0, z=0.0):
    """x is towards the bow, y up from the keel, z across. It is all on a slope."""
    return X * x + Y * (KEEL + SLOPE * x + y) + Z * z


F = W.unit(X + Y * SLOPE)
U = W.unit(Y - X * SLOPE)


def half(x, h):
    """Half as wide as it is, at x along and h up. Sharp at the front, round at the back."""
    t = x / LONG
    b = 100 * (1 - max(0, t) ** 2.6) * (1 - 0.55 * max(0, -t) ** 4)
    return max(2.0, b * min(1.0, 0.30 + 1.05 * (h / HIGH) ** 0.42 * (1 - 0.30 * max(0, t)) + 0.22 * max(0, t) * (h / HIGH)))


def ship(w):
    n, m = 24, 8
    dx, dh = 2 * LONG / n, HIGH / m
    for i in range(n):
        x = -LONG + dx * (i + 0.5)
        for h in range(m):
            y = dh * (h + 0.5)
            b = half(x, y)
            for z in (-1, 1):
                gx = (half(x + 9, y) - half(x - 9, y)) / 18
                gy = (half(x, y + 6) - half(x, max(0, y - 6))) / 12
                nrm = W.unit(Z * z - F * gx - U * min(1.2, gy))
                w.part = "hull"
                w.plate(lie(x, y, z * b), nrm, W.unit(F + Z * z * gx), (dh * 0.96 * math.sqrt(1 + min(1.2, gy) ** 2), 9, dx * 0.97 * math.sqrt(1 + gx * gx)), C if h < 4 else W.BLUE if h == 4 else A)
        if half(x, 4) > 12:
            w.plate(lie(x, 0, 0), U, F, (half(x, 4) * 1.6, 9, dx * 0.96), C)
        b = half(x, HIGH)
        if b > 14 and not 4 < i < 9:                              # there is a hatch that they have not shut
            for z in (-1, 1):
                w.part = "deck"
                w.plate(lie(x, HIGH - 4, z * b * 0.48), U, F, (b * 0.90, 7, dx * 0.95), W.BLUE)
        for z in (-1, 1):
            if i % 2:
                w.part = "rail"
                w.plate(lie(x, HIGH + 17, z * (b - 4)), Z, F, (6, 5, dx * 1.6), W.BLUE)
    w.part = "bridge"
    for k, (hw, hl) in enumerate(((62, 118), (54, 92), (42, 66))):
        y = HIGH + 6 + 38 * k
        for z in (-1, 1):
            for j in range(3):
                w.plate(lie(-60 + hl * (j - 1) * 0.66, y + 18, z * hw), Z, F, (34, 7, hl * 0.63), W.BLUE if j != 1 else A)
            w.plate(lie(-60 + z * hl, y + 18, 0), F, Z, (34, 7, hw * 1.86), W.BLUE)
        w.plate(lie(-60, y + 38, 0), U, F, (hw * 2, 6, hl * 2.05), A if k < 2 else B)
    for x in (-100, -26):
        for h in range(3):
            for j in range(8):
                a = math.tau * (j + 0.5) / 8
                e = F * math.cos(a) + Z * math.sin(a)
                w.part = "funnel"
                w.plate(lie(x, HIGH + 142 + 30 * h, 0) + e * 24, e, U, (18, 7, 29), C if h != 1 else W.BLUE)
    w.part = "screw"
    for z in (-1, 1):
        c = lie(-LONG + 6, 34, z * 40)
        for j in range(4):
            a = math.tau * j / 4 + 0.4
            e = U * math.cos(a) + Z * math.sin(a)
            w.plate(c - F * 22 + e * 25, W.unit(F + np.cross(F, e) * 0.6), e, (20, 6, 38), B)
    w.plate(lie(-LONG - 30, 62, 0), Z, U, (44, 9, 112), B)


def slip(w):
    """Two long greased rails, and all the bits of wood that were holding it up until a minute ago."""
    n = 20
    for z in (-1, 1):
        for i in range(n):
            x = -520 + 1010 * (i + 0.5) / n
            w.part = "way"
            w.plate(lie(x, -24, z * 52), U, F, (28, 13, 1010 / n * 0.97), W.BLUE if i % 2 else B)
            if i % 2 == 0 and abs(x) < 430:
                p = lie(x, -34, z * 52)
                low = 470 if abs(x) < 80 else math.sqrt(max(0, 474 ** 2 - x * x - 52 ** 2))
                m = max(1, round((p @ Y - low) / 70))
                for h in range(m):
                    w.part = "prop"
                    w.plate(p - Y * ((p @ Y - low) * (h + 0.5) / m), Z, Y, (17, 17, (p @ Y - low) / m * 0.96), B)
    for i in range(12):                                           # and there they go
        x = -330 + 62 * i
        for z in (-1, 1):
            w.part = "prop"
            v = W.unit(Y * 0.35 + Z * z * (0.6 + 0.2 * math.sin(3 * i)) + X * 0.3 * math.sin(2 * i))
            w.plate(lie(x, 26 + 13 * math.sin(2.7 * i), z * (150 + 22 * (i % 3))), W.tangent_pair(v)[0], v, (13, 13, 116), B)


def chains(w):
    """Eighty tons to a heap. They get up one after another."""
    for z in (-1, 1):
        for k in range(5):
            x = 300 - 150 * k
            a = lie(x, 96, z * (half(x, 96) + 6))
            b = X * (x + 60) + Z * z * 300 + Y * 440
            m = 13
            last = None
            for i in range(m + 1):
                t = i / m
                p = a + (b - a) * t - Y * (90 - 16 * k) * math.sin(math.pi * t) * (0.2 + 0.8 * t)
                if last is not None:
                    v = W.unit(p - last)
                    o = W.unit(np.cross(v, Z * 0.3 + X))
                    if i % 2:
                        o = np.cross(v, o)
                    w.part = "chain"
                    L = np.linalg.norm(p - last)
                    for g in (-1, 1):
                        w.plate((p + last) / 2 + o * g * 11, o, v, (9, 7, L * 1.02), C if k % 2 else A)
                last = p
            d = W.unit(b)
            for i in range(9):
                r = W.tangent_pair(d)
                q = 2.4 * i
                w.part = "chain"
                w.plate(d * (496 + 11 * (i // 3)) + (r[0] * math.cos(q) + r[1] * math.sin(q)) * (9 + 6 * (i % 4)), W.unit(d + r[0] * math.sin(q) * 0.7), r[1] * math.cos(q) + r[0] * math.sin(q) * 0.6, (16, 11, 36), C if k % 2 else A)


def bottle(w):
    """It is on its way."""
    c = lie(LONG + 58, HIGH + 6, 0)
    top = lie(LONG - 18, HIGH + 118, 0)
    v = W.unit(top - c)
    w.part = "bottle"
    f = np.cross(v, Z)
    for h, r in ((-32, 17), (-4, 17), (22, 11), (42, 6)):
        for j in range(6):
            a = math.tau * j / 6
            e = Z * math.cos(a) + f * math.sin(a)
            w.plate(c + v * h + e * r, e, v, (r * 1.1, 5, 26 if h < 20 else 20), A if h != -4 else C)
    w.part = "string"
    for i in range(4):
        w.plate(c + v * 54 + (top - c - v * 54) * (i + 0.5) / 4, Z, v, (4, 4, np.linalg.norm(top - c - v * 54) / 4 * 0.9), C)
    w.plate(lie(LONG - 30, HIGH + 58, 0), Z, U, (9, 9, 124), W.BLUE)
    base = lie(LONG + 175, 40, 0)
    w.part = "stand"
    for z in (-1, 1):
        for x in (-1, 1):
            w.plate(base + X * x * 52 + Z * z * 62 - Y * 60, X, Y, (13, 13, 200), W.BLUE)
        w.plate(base + Z * z * 72 + Y * 64, Z, X, (40, 6, 118), (C, A)[z > 0])
    w.plate(base + Y * 40, Y, X, (150, 9, 126), B)
    w.part = "people"
    person(w, base + Y * 46 - X * 34, Y, -X, C, A, (2.2, 1.4), 1.05)     # the hat
    for i in range(4):
        person(w, base + Y * 46 + X * (12 + 24 * (i // 2)) + Z * (34 if i % 2 else -34), Y, -X, (B, W.BLUE)[i % 2], (C, A)[i % 2], (0.3, 0.3), 0.9)


def cranes(w):
    for k, (x, z, t) in enumerate(((250, -330, 0.9), (-190, -350, 0.3), (60, 350, -0.6), (-300, 330, -0.2))):
        b = W.unit(X * x + Z * z + Y * 300)
        p = X * x + Z * z
        foot = math.sqrt(max(0, 474 ** 2 - x * x - z * z)) if x * x + z * z < 474 ** 2 else 0
        H = 905 - 26 * k
        m = 8
        for h in range(m):
            y0 = foot + (H - foot) * (h + 0.5) / m
            L = (H - foot) / m
            for gx in (-1, 1):
                for gz in (-1, 1):
                    w.part = "crane"
                    w.plate(p + X * gx * 20 + Z * gz * 20 + Y * y0, X, Y, (8, 8, L * 0.98), B if k % 2 else C)
            for s, o in ((X, Z), (Z, X)):
                w.plate(p + o * 20 * (1 if h % 2 else -1) + Y * y0, o, W.unit(Y * L + s * 40 * (1 if h % 2 else -1)), (6, 6, L * 0.96), W.BLUE)
        e, s = frame(t + (math.pi if z > 0 else 0) + 1.5)
        for i in range(8):
            q = p + Y * (H + 12) + e * (-110 + 47 * i)
            w.plate(q, Y, e, (24, 14, 45), B if k % 2 else C)
        w.plate(p + Y * (H - 12) - e * 118, e, Y, (44, 36, 44), A)
        w.part = "string"
        w.plate(p + Y * (H - 48) + e * 205, e, Y, (5, 5, 105), W.BLUE)


def rise(d):
    return 466 + (6 * math.sin(26 * math.acos(max(-1, min(1, -(d @ X))))) if d @ X < -0.42 else 0)


def yard(w):
    def paint(d, i, h):
        if d @ X < -0.42:
            return ("river", A if math.sin(26 * math.acos(max(-1, min(1, -(d @ X))))) > 0.3 else W.BLUE, False, 0)
        if d @ X < -0.34:
            return ("quay", C, False, 0)
        return ("yard", W.BLUE if (i // 2 + h // 2) % 2 else B, (i + 3 * h) % 7 == 0, 0)
    ground(w, rise, 28, paint)
    for r in range(4):                                            # it is not nearly wide enough
        n = 17 - 2 * r
        for i in range(n):
            a = math.pi * (0.04 + 0.92 * (i + 0.5) / n)
            e = Z * math.cos(a) + Y * math.sin(a)
            p = -X * (560 + 24 * r) + Y * 330 + e * (118 + 48 * r)
            w.part = "splash"
            v = W.unit(e - X * (0.5 - 0.2 * r))
            w.plate(p, W.unit(-X + e * 0.2), v, (26, 8, 44), (A, W.BLUE)[(i + r) % 2])
    for i in range(44):                                           # everybody has the day off
        z = -1 if i % 2 else 1
        d = W.unit(X * (0.72 - 0.045 * (i // 2)) + Z * z * (0.60 + 0.12 * (i % 3)) + Y * 0.45)
        w.part = "people"
        person(w, d * 474, d, -Z * z, (A, C, B)[i % 3], (C, B, A)[(i // 3) % 3], (2.6, 0.4) if i % 4 else (2.7, 2.7), 0.85)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    bottle(w)
    ship(w)
    slip(w)
    chains(w)
    cranes(w)
    yard(w)
    core(w)
    air.fill(w, "bottle", "flags", (W.TEAMS[0], W.TEAMS[2], W.TEAMS[1]), SHOTS, SEED, second="trumpet")
    land.first(w, "people", "bottle", "string", "funnel", "screw", "bridge", "rail", "chain", "hull", "deck", "stand", "crane", "way", "prop", "splash", "quay", "river", "yard", "core")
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
    "whole": look(eye(0.95, 830, 860), Y * 480, 106, Y),
    "bottle": look(lie(LONG + 300, 250, 210), lie(LONG - 60, 110, 0), 96, Y),
    "under": look(lie(150, -70, 0) + Z * 118, lie(-260, 20, 0), 106, Y),
    "chains": look(lie(380, 120, 330), lie(-60, 50, 90), 106, Y),
    "stern": look(lie(-LONG - 170, 110, -230), lie(-LONG + 90, 90, 0), 106, Y),
    "far": look(eye(3.9, 980, 480), Y * 330, 104, Y),
}
PARTS = {"nucleus": "Flotilla", "membrane": "Chairstack", "cytoplasm": ("Uncorked", "streams"), "sky": "Dockside"}
FLORA = [
    {"species": "KangarooPaw", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SpiderLily", "element": "Charge", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "CobraLily", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Bottlebrush", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("ViolinBeetle", "Time", 4), ("Jacana", "Charge", 4), ("Cygnus", "Space", 4), ("Agapornis", "Mass", 4), ("Opisthocomus", "Time", 4))]
HIVES = []
