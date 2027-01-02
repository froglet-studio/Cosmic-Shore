"""People racing across a lake in pumpkins, which they grew themselves.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "rowthepumpkin"
SEED = 4136
NAME = "It Floats, but It Does Not Steer"
DESCRIPTION = "They grow them all summer, and by October they weigh as much as a horse. Then they cut the top off, scoop out the middle, get in with a paddle, and go once round the buoy and back. A pumpkin has no front. It goes round and round. One of them is dressed as a duck. The one in the lead is only in the lead because of the wind, and somebody has started to eat hers. Come in low over the water, between the pumpkins."
ORIGIN = {
    "maker": "a lake, on the second Saturday in October",
    "today": "sixteen pumpkins, that were asked to be something else",
    "needs": "any idea which end is the front",
}
G0 = 456.0
H = W.frame([0.23, 0.94, 0.25], [0.91, 0.03, -0.42])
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
R = 466.0
LAKE = 1.02


def on(a, r):
    """a place on the lake, r out from the middle of it"""
    d = UP * math.cos(r) + (F * math.cos(a) + S * math.sin(a)) * math.sin(r)
    f = W.unit(S * math.cos(a) - F * math.sin(a))
    f = W.unit(f - d * (f @ d))
    return d, f, np.cross(d, f)


def pumpkin(w, c, u, f, r, col, k):
    """with the top off. It has ribs, and somebody has painted one of them"""
    s = np.cross(u, f)
    n = 10
    for j in range(n):
        g = math.tau * j / n
        o = f * math.cos(g) + s * math.sin(g)
        for h in range(4):
            t = -0.95 + 0.52 * h
            q = math.cos(t)
            v = W.unit(o * math.cos(t) + u * math.sin(t) * 0.8)
            w.part = "pumpkin"
            w.plate(c + o * r * q + u * r * 0.74 * math.sin(t), v, W.unit(u * math.cos(t) - o * math.sin(t)), (math.tau * r * q / n * 0.86, 11, r * 0.44), col if j % 5 or h != 2 else W.BLUE)
    for j in range(8):
        g = math.tau * j / 8
        o = f * math.cos(g) + s * math.sin(g)
        w.part = "rim"
        w.plate(c + o * r * 0.70 + u * r * 0.68, u, np.cross(u, o), (11, 8, r * 0.48), A)


def rower(w, c, u, f, r, k):
    s = np.cross(u, f)
    w.part = "rower"
    K = r / 72
    person(w, c + u * r * 0.06, u, f, (B, A, W.BLUE)[k % 3], (A, B, C)[k // 2 % 3], ((1.9, 0.9), (0.9, 1.9), (2.9, 2.9))[k % 3], 1.0 * K)
    m = 1 if k % 2 else -1
    if k % 3 != 2:
        q = W.unit(u * 0.75 - s * m * 0.9 + f * 0.2)
        w.part = "paddle"
        for i in range(3):
            w.plate(c + u * r * 1.02 + f * 22 * K + s * m * 42 * K + q * (i - 1) * 45 * K, f, q, (8, 8, 43 * K), W.BLUE)
        w.plate(c + u * r * 1.02 + f * 22 * K + s * m * 42 * K - q * 88 * K, f, q, (30 * K, 6, 42 * K), B)
    if k == 3:                                                    # that one is dressed as a duck
        w.part = "duck"
        for i in range(3):
            w.plate(c + f * r * (0.95 + 0.10 * i) + u * r * (0.55 + 0.38 * i), f, u, (25, 22, 27), W.BLUE)
        w.plate(c + f * r * 1.30 + u * r * 1.62, u, f, (32, 32, 38), W.BLUE)
        w.plate(c + f * r * 1.72 + u * r * 1.56, u, f, (24, 9, 27), C)


def race(w):
    AT.clear()
    k = 0
    for ring, n, r0 in ((0.15, 3, 78), (0.47, 6, 72), (0.75, 7, 66)):
        for j in range(n):
            a = math.tau * (j + 0.3 * ring) / n + 0.7 * ring + 0.16 * math.sin(5 * j)
            if ring == 0.15:
                ring2 = 0.24
            else:
                ring2 = ring + 0.03 * math.sin(4 * j)
            d, f, s = on(a, ring2)
            g = 0.9 * math.sin(3.3 * k)                           # they do go round and round
            f = W.unit(f * math.cos(g) + s * math.sin(g))
            tip = W.unit(d + s * 0.13 * math.sin(2 * k) + f * 0.10 * math.cos(3 * k))
            f = turned(tip, f)
            r = r0
            c = d * (R + r * 0.45)
            pumpkin(w, c, tip, f, r, C, k)
            rower(w, c, tip, f, r, k)
            AT.append((c, tip, f, r))
            for i in range(9):
                h = math.tau * i / 9
                e = W.unit(d * R + (f * math.cos(h) + s * math.sin(h)) * (r * 1.30))
                w.part = "splash"
                w.plate(e * (R + 6), e, np.cross(e, turned(e, e * R - c)), (13, 9, 41), W.BLUE)
            k += 1


def buoy(w):
    for h in range(8):
        r = (30, 37, 34, 28, 22, 17, 12, 8)[h]
        for j in range(6):
            g = math.tau * (j + 0.5 * h) / 6
            o = F * math.cos(g) + S * math.sin(g)
            w.part = "buoy"
            w.plate(UP * (R + 12 + 29 * h) + o * r, W.unit(o + UP * 0.12), UP, (math.tau * r / 6 * 0.86, 7, 27), B if h % 2 else W.BLUE)
    w.plate(UP * (R + 264) + F * 25, S, F, (30, 5, 52), A)
    w.plate(UP * (R + 260), F, UP, (6, 6, 56), W.BLUE)


def shore(w):
    for k in range(9):                                            # jetties, with aunts on
        a = math.tau * (k + 0.5) / 9
        for i in range(4):
            d, f, s = on(a, LAKE + 0.03 - 0.045 * i)
            o = np.cross(d, f)
            w.part = "jetty"
            w.plate(d * (R + 27), d, o, (60, 8, 20), W.BLUE)
            if i in (1, 3):
                for m in (-1, 1):
                    w.plate(d * (R + 8) + f * m * 26, o, d, (9, 9, 30), B)
        d, f, s = on(a, LAKE - 0.07)
        up = turned(d, UP)
        for m in (-1, 1):
            w.part = "aunt"
            person(w, d * (R + 32) + f * m * 17, d, up, (A, C, B)[(k + m) % 3], (B, A, C)[k % 3], ((2.9, 0.6), (2.8, 2.8))[k % 2], 0.62)
    for k in range(44):
        a = math.tau * k / 44
        if k % 5 == 2:
            continue
        d, f, s = on(a, LAKE + 0.075)
        w.part = "aunt"
        person(w, d * (R + 24), d, turned(d, UP), (A, B, C, W.BLUE)[k * 7 % 4], (C, W.BLUE, B)[k % 3], ((2.8, 0.5), (0.5, 0.5), (0.6, 2.9))[k % 3], 0.60)
    n = 46
    for k in range(n):
        d, f, s = on(math.tau * k / n, LAKE + 0.02)
        w.part = "bank"
        w.plate(d * (R + 10), d, f, (30, 14, math.tau * R * math.sin(LAKE) / n * 0.94), B)


def fields(w):
    SEEN.clear()
    for k in range(300):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = UP * z + (F * math.cos(a) + S * math.sin(a)) * math.sqrt(1 - z * z)
        if d @ UP > math.cos(LAKE + 0.24) or any(d @ q > math.cos(0.185) for q in SEEN):
            continue
        SEEN.append(d)
        n = len(SEEN)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 17)
        if n % 3 == 0:                                            # next year's, or the ones that were too small
            for i in range(3):
                g = 2.1 * i + n
                q = c + (f * math.cos(g) + s * math.sin(g)) * 40
                r = 19 + 6 * i
                for j in range(6):
                    b = math.tau * j / 6
                    o = f * math.cos(b) + s * math.sin(b)
                    w.part = "squash"
                    w.plate(q + o * r * 0.8 + d * r * 0.72, o, d, (r * 0.80, 8, r * 1.35), C)
                w.plate(q + d * (r * 1.4 + 8), f, d, (8, 8, 15), A)
        elif n % 3 == 1:
            for h in range(4):
                r = 40 - 9 * h
                for j in range(6):
                    b = math.tau * (j + 0.5 * h) / 6
                    o = f * math.cos(b) + s * math.sin(b)
                    w.part = "tree"
                    w.plate(c + d * (54 + 33 * h) + o * r, W.unit(o + d * 0.45), W.unit(d - o * 0.45), (r * 0.92, 6, 38), A if n % 2 else B)
            w.plate(c + d * 17, f, d, (15, 15, 36), W.BLUE)
        else:
            for m in (-1, 1):
                w.part = "barn"
                w.plate(c + f * m * 34 + d * 27, f, s, (52, 7, 76), B if n % 2 else W.BLUE)
                w.plate(c + s * m * 41 + d * 27, s, f, (52, 7, 60), B if n % 2 else W.BLUE)
                w.part = "roof"
                w.plate(c + f * m * 20 + d * 69, W.unit(d + f * m * 0.8), s, (51, 7, 92), W.BLUE if n % 2 else C)

    def paint(d, i, h):
        if d @ UP > math.cos(LAKE):
            return ("lake", A if (i + 2 * h) % 6 else W.BLUE, False, 0)
        return ("field", (W.BLUE, B, W.BLUE, C)[(i // 3 + h) % 4], d @ UP < math.cos(LAKE + 0.2) and (i + 2 * h) % 2 == 0, 0)
    ground(w, lambda d: R - 5 if d @ UP > math.cos(LAKE) else R + 9, 46, paint)


AT, SEEN = [], []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    race(w)
    buoy(w)
    shore(w)
    fields(w)
    core(w)
    air.fill(w, "pumpkin", "river", (W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]), SHOTS, SEED, second="flower")
    land.first(w, "rower", "duck", "paddle", "buoy", "rim", "pumpkin", "splash", "aunt", "squash", "jetty", "bank", "tree", "roof", "barn", "lake", "field", "core")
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
    "whole": look(F * 420 + S * 560 + UP * 960, UP * 480, 104, UP),
    "low": look(on(0.9, 0.62)[0] * 590, on(-0.5, 0.10)[0] * 545, 104, UP),
    "inside": look(on(2.9, 0.37)[0] * 565, on(3.6, 0.47)[0] * 535, 104, UP),
    "buoy": look(on(2.0, 0.42)[0] * 740, UP * 580, 104, UP),
    "aunts": look(on(4.4, LAKE + 0.17)[0] * 620, on(4.4, 0.35)[0] * 530, 104, UP),
    "far": look(F * 900 - S * 560 + UP * 480, UP * 330, 104, UP),
}
PARTS = {"nucleus": "Pumpkins", "membrane": "Holdthereins", "cytoplasm": ("Harvest", "clumps"), "sky": "Stillwater"}
FLORA = [
    {"species": "OrganPipe", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "Acacia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Hoodia", "element": "Mass", "count": 3, "cap": 6, "sites": W.LEDGE, "scale": 0.35},
    {"species": "QuiverTree", "element": "Charge", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Chameleon", "Time", 3), ("Heloderma", "Space", 4), ("Watusi", "Charge", 2), ("AntLion", "Mass", 4), ("Camel", "Mass", 1))]
HIVES = []
