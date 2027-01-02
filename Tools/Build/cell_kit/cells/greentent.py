"""A field of tents in the dark and the rain, all of them the same, and two people with one torch.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "greentent"
SEED = 4016
NAME = "It Is a Green One"
DESCRIPTION = "They only went to get some chips. It is dark now, and it is raining, and there are nine thousand tents in the field. Theirs is a green one."
ORIGIN = {
    "maker": "nine thousand people who all went to the same shop",
    "today": "a field, the rain, and a very long way back from the chips",
    "needs": "a bigger torch",
}
G0 = 456.0
H = W.frame([0.24, 0.90, 0.38], [-0.68, 0.62, 0.40])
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


UP = Y
S1, S2 = X, Z


def spot(a, lat):
    return W.unit((S1 * math.cos(a) + S2 * math.sin(a)) * math.cos(lat) + UP * math.sin(lat))


STAGE = spot(0.4, 0.95)
LOST = spot(3.0, 0.08)


def rise(d):
    return 467 + 7 * math.sin(4 * (d @ S1) + 1) * math.sin(5 * (d @ UP))


def track(d):
    return abs(math.sin(2 * math.atan2(d @ S2, d @ S1) + 1.6 * (d @ UP)))


def mud(w):
    def paint(d, i, h):
        if track(d) < 0.15:
            return ("mud", C if (i + h) % 3 else W.BLUE, False, 0)
        return ("grass", W.BLUE if (i + h) % 5 else B, (i * 3 + h) % 5 == 0, 0)
    ground(w, rise, 34, paint)


def tent(w, d, f, K):
    s = np.cross(d, f)
    c = d * (rise(d) + 5)
    for j in range(8):
        b = math.tau * (j + 0.5) / 8
        o = f * math.cos(b) + s * math.sin(b)
        t = np.cross(d, o)
        w.part = "tent"
        if j in (0, 7):                                           # the door, which is the wet bit
            w.part = "flap"
            w.plate(c + (o * 38 + d * 16) * K, W.unit(o + d * 0.4), W.unit(d - o * 0.4), (13 * K, 4, 32 * K), W.BLUE)
            continue
        w.plate(c + (o * 38 + d * 17) * K, W.unit(o + d * 0.42), W.unit(d - o * 0.42), (28 * K, 5, 36 * K), A)
        if j % 2:
            q = o * 25 + d * 44
            w.plate(c + q * K, W.unit(o * 0.7 + d), t, (26 * K, 5, 29 * K), A)
    w.plate(c + d * 53 * K, d, f, (25 * K, 5, 25 * K), A)


def tents(w):
    m = 148
    for k, v in enumerate(W.fibonacci(m)):
        d = W.unit(S1 * v[0] + UP * v[1] + S2 * v[2])
        if d @ STAGE > math.cos(0.56) or track(d) < 0.22 or d @ LOST > math.cos(0.13):
            continue
        tent(w, d, turned(d, S1 * math.cos(2.4 * k) + S2 * math.sin(2.4 * k)), 1.0)
        if k % 9 == 4:                                            # a flag, so that you can find it. Everybody had that idea
            x, y = W.tangent_pair(d)
            q = d * (rise(d) + 5) + x * 58
            w.part = "pole"
            w.plate(q + d * 112, x, d, (6, 6, 224), W.BLUE)
            for j in range(3):
                w.part = "flag"
                w.plate(q + d * 200 + y * (20 + 32 * j), W.unit(x + y * 0.35 * (-1) ** j), y, (44 - 9 * j, 5, 30), (B, C)[k % 2])


def lost(w):
    """No, it was by the tall flag. It was not that tall flag."""
    d = LOST
    f = turned(d, spot(3.5, 0.05) - d)
    s = np.cross(d, f)
    for z in (-1, 1):
        q = W.unit(d * 470 + s * z * 27)
        w.part = "lost"
        person(w, q * (rise(q) + 7), q, turned(q, f if z > 0 else -f * 0.3 - s), C, B, (1.55 if z > 0 else 0.4, 0.5), 1.25)
        for m in (-1, 1):                                         # those are good boots
            w.plate(q * (rise(q) + 13) + f * 9 + s * m * 9, q, f, (13, 13, 28), C)
    p = d * (rise(d) + 72) + s * 48 + f * 30
    v = W.unit(f - d * 0.03)
    drum(w, "torch", p, p + v * 26, 7, 11, 6, B)
    for j in range(9):
        drum(w, "beam", p + v * (32 + 41 * j), p + v * (32 + 41 * (j + 1)), 13 + 9 * j, 13 + 9 * (j + 1), 6, C)
    w.part = "chips"
    q = W.unit(d * 470 - s * 27)
    w.plate(q * (rise(q) + 72) + f * 30, W.unit(d + f * 0.3), s, (25, 9, 34), W.BLUE)
    for j in range(5):
        w.plate(q * (rise(q) + 87) + f * 30 + s * (j - 2) * 7, s, W.unit(d + s * 0.2 * math.sin(3 * j)), (5, 5, 22), C)


def stage(w):
    """It is the last one. It is that one that everybody knows."""
    d = STAGE
    f = turned(d, spot(0.4, 0.2) - d)
    s = np.cross(d, f)
    c = d * 482 - f * 34
    w.part = "stage"
    for i in range(6):
        w.plate(c + s * (i - 2.5) * 46 + d * 26, d, f, (43, 9, 126), W.BLUE if i % 2 else B)
        w.plate(c + s * (i - 2.5) * 46 + f * 66 + d * 5, f, s, (38, 7, 43), B)
    w.part = "roof"
    for i in range(9):                                            # half a shell
        b = math.pi * (i + 0.5) / 9
        o = s * math.cos(b) + d * math.sin(b)
        for j in range(3):
            r = 176 - 26 * j
            w.plate(c + d * 24 + o * r + f * (42 - 50 * j), W.unit(o - f * 0.45), W.unit(f + o * 0.45), (math.pi * r / 9 * 0.93, 7, 50), (B, C, B)[j])
    w.part = "band"
    for k, (x, y, hue) in enumerate(((-70, 26, C), (0, 40, A), (66, 24, C), (4, -26, B))):
        person(w, c + s * x + f * y + d * 32, d, f, hue, W.BLUE, (1.2, 0.8 if k != 1 else 2.8), 1.0)
        if k in (0, 2):
            w.plate(c + s * x + f * (y + 20) + d * 78, f, W.unit(s + d * 0.4), (13, 7, 78), A)
    for z in (-1, 1):
        for j in range(4):
            w.part = "speaker"
            w.plate(c + s * z * 212 + d * (30 + 48 * j) + f * 34, f, d, (54, 40, 45), W.BLUE if j % 2 else B)
            w.plate(c + s * z * 212 + d * (30 + 48 * j) + f * 57, f, d, (32, 5, 32), A)
    for k in range(7):                                            # lights
        b = (k - 3) * 0.30
        o = W.unit(d * math.cos(b) + s * math.sin(b) + f * (0.22 if k % 2 else -0.1))
        for j in range(6):
            p = c + d * 205 + s * 74 * math.sin(b)
            q0, q1 = p + o * (12 + 58 * j), p + o * (12 + 58 * (j + 1))
            if np.linalg.norm(q1) > 1090:
                break
            w.part = "ray"
            w.plate((q0 + q1) / 2, W.unit(np.cross(o, s) + s * 0.01), o, (11 + 8 * j, 6, 56), C if k % 2 else B)
    for k in range(46):                                           # everybody
        a = 1.7 * (((k * 0.6180339) % 1.0) - 0.5)
        r = 176 + 25 * (k % 7)
        q = W.unit(d * 470 + (f * math.cos(a) + s * math.sin(a)) * r)
        w.part = "crowd"
        person(w, q * (rise(q) + 6), q, turned(q, d - q), (B, C, W.BLUE)[k % 3], W.BLUE, (2.7, 2.5 if k % 3 else 0.6), 0.72)


def rain(w):
    for k, v in enumerate(W.fibonacci(170)):
        d = W.unit(S1 * v[0] + UP * v[1] + S2 * v[2])
        r = 640 + 330 * ((k * 0.6180339) % 1.0)
        if d @ STAGE > math.cos(0.5) or (d @ LOST > math.cos(0.45) and r < 700):
            continue
        w.part = "rain"
        w.plate(d * r, W.tangent_pair(d)[0], W.unit(d + S1 * 0.16), (6, 6, 76), W.BLUE if k % 4 else B)


def queue(w):
    """And that is the queue for that."""
    for k in range(9):
        d = spot(5.2 + 0.105 * k, -0.52)
        f = turned(d, UP)
        c = d * (rise(d) + 6)
        s = np.cross(d, f)
        w.part = "box"
        w.plate(c + d * 57, f, d, (40, 44, 110), B if k % 2 else C)
        w.plate(c + d * 54 + f * 24, f, d, (30, 4, 88), W.BLUE)
        w.plate(c + d * 118, d, s, (50, 9, 45), W.BLUE)
    for k in range(20):
        d = spot(5.24 + 0.19 * (k % 5), -0.36 + 0.085 * (k // 5))
        w.part = "queue"
        person(w, d * (rise(d) + 6), d, turned(d, -UP), (C, B, W.BLUE)[k % 3], (B, C)[k % 2], (0.3, 0.3), 0.8)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    lost(w)
    stage(w)
    queue(w)
    tents(w)
    rain(w)
    mud(w)
    core(w)
    air.fill(w, "tent", "rope", (W.TEAMS[0], W.TEAMS[1], W.TEAMS[2]), SHOTS, SEED, second="mushroom")
    land.first(w, "chips", "torch", "lost", "beam", "band", "ray", "speaker", "stage", "roof", "crowd", "queue", "box", "flag", "pole", "flap", "tent", "rain", "grass", "mud", "core")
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
    "whole": look(S1 * 700 + UP * 700 + S2 * 560, UP * 60, 104, UP),
    "lost": look(LOST * 640 + spot(3.0 - 0.9, 0.2) * 250 + spot(3.0, 1.4) * 60, spot(3.32, 0.06) * 520, 102, LOST),
    "stage": look(spot(0.4, 0.20) * 690 + UP * 60, STAGE * 600, 102, spot(0.4, 0.6)),
    "rows": look(spot(4.2, 0.1) * 560, spot(4.7, 0.02) * 500, 106, spot(4.4, 0.1)),
    "queue": look(spot(5.0, -0.12) * 640, spot(5.7, -0.48) * 520, 104, spot(5.3, -0.2)),
    "far": look(-S1 * 860 - UP * 300 - S2 * 540, UP * 40, 108, UP),
}
PARTS = {"nucleus": "Marquees", "membrane": "Watchers", "cytoplasm": ("Downpour", "layers"), "sky": "Somewhereelse"}
FLORA = [
    {"species": "Hogweed", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "GlobeThistle", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Daffodil", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Pumpkin", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Acherontia", "Charge", 4), ("BarnOwl", "Space", 4), ("Spoonwing", "Time", 4), ("Macroglossum", "Mass", 4), ("SwordBill", "Charge", 4))]
HIVES = []
