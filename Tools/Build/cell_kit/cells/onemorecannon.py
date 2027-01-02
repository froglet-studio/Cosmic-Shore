"""The best ship that anybody ever built, on its first day, and the king had asked for some more cannons.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "onemorecannon"
SEED = 4121
NAME = "He Asked for One More Row"
DESCRIPTION = "A warship covered in carvings, leaning right over in the harbour a few minutes after it set off, with water coming in at the lowest row of cannon doors."
ORIGIN = {
    "maker": "a king who had seen somebody else's ship",
    "today": "one more row of them, along the bottom",
    "needs": "a great deal more weight, at the other end",
}
G0 = 456.0
H = W.frame([0.21, 0.95, 0.23], [0.94, 0.0, 0.35])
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
F, S = X, Z                                                       # F is where she was going
R = 462.0
LEAN = 0.58
U = W.unit(UP * math.cos(LEAN) + S * math.sin(LEAN))              # up, as far as anybody on board knows
P = np.cross(U, F)
P = P if P @ S > 0 else -P                                        # the side that is going under
KEEL = UP * 424 - S * 26
LEN = 640.0


def rib(x):
    """half width, and how far down and up the side goes, x from -1 to 1"""
    q = 1 - 0.80 * max(0.0, x) ** 2.6 - 0.34 * max(0.0, -x) ** 3
    return 88 * q, 30 + 74 * abs(x) ** 3, 176 + 62 * max(0.0, -x) ** 1.6 + 26 * max(0.0, x) ** 2


def side(x, v, m):
    """a place on the hull; v from 0 at the bottom to 1 at the rail"""
    h, lo, hi = rib(x)
    y = lo + (hi - lo) * v
    z = h * (min(1.0, (v / 0.42) ** 0.55) * (1 - 0.20 * max(0.0, v - 0.45)))
    return KEEL + F * x * LEN / 2 + U * y + P * m * z


def ship(w):
    n, rows = 17, 6
    for m in (-1, 1):
        for i in range(n):
            x0, x1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n
            for j in range(rows):
                v0, v1 = j / rows + 0.02, (j + 1) / rows
                a, b, c, d = side(x0, v0, m), side(x1, v0, m), side(x0, v1, m), side(x1, v1, m)
                mid = (a + b + c + d) / 4
                g, t = W.unit((b + d - a - c) / 2), (c + d - a - b) / 2
                nn = np.cross(g, W.unit(t))
                nn = nn if nn @ (P * m) > 0 else -nn
                gun = j in (2, 3) and 1 < i < n - 2 and (i + j) % 2
                w.part = "hull"
                w.plate(mid, nn, g, (np.linalg.norm(t) * 0.94, 9, np.linalg.norm(b + d - a - c) / 2 * 0.95), W.BLUE if gun else (C, C, C, C, B, A)[j])
                if gun:                                           # with a door on it, which is open
                    w.part = "cannon"
                    w.plate(mid + nn * 23, nn, g, (13, 34, 13), B)
                    w.plate(mid + nn * 19 + U * 22, W.unit(U + nn * 0.4), nn, (22, 5, 25), A)
                    if m > 0 and j == 2:                          # and here comes the harbour
                        for q in range(3):
                            w.part = "splash"
                            w.plate(mid + nn * (42 + 11 * q) - UP * 12 * q + g * 13 * (-1) ** q, W.unit(nn + UP), g, (18, 9, 21), A)
    for i in range(n - 1):
        x = -0.93 + 1.80 * i / (n - 1)
        h, lo, hi = rib(x)
        w.part = "deck"
        w.plate(KEEL + F * x * LEN / 2 + U * (hi - 24), U, F, (h * 1.55, 7, LEN / n * 0.92), W.BLUE)
    for i in range(3):
        w.part = "bow"
        w.plate(KEEL + F * (LEN / 2 + 14 + 40 * i) + U * (196 + 17 * i), P, W.unit(F + U * 0.42), (17 - 3 * i, 17 - 3 * i, 42), B)
    for h in range(5):                                            # the back of it is four floors of lions
        z = 62 - 5 * h
        for j in range(3):
            c = KEEL - F * (LEN / 2 + 8 + 4 * h) + U * (96 + 41 * h) + P * (j - 1) * z * 0.72
            w.part = "stern"
            w.plate(c, F, U, (z * 0.68, 11, 39), (A if (h + j) % 2 else W.BLUE) if h % 2 else B)
            w.plate(c - F * 14 + U * 6, F, U, (17, 15, 21), C)
    for m in (-1, 1):
        for h in range(3):
            w.part = "lantern"
            w.plate(KEEL - F * (LEN / 2 + 12) + U * (304 + 14 * h) + P * m * 38, F, U, ((9, 25, 13)[h], (9, 25, 13)[h], 13), A)
    for q, (x, H) in enumerate(((0.48, 330), (-0.02, 400), (-0.55, 270))):
        b = KEEL + F * x * LEN / 2 + U * (rib(x)[2] - 18)
        nn = round(H / 48)
        for h in range(nn):
            w.part = "mast"
            w.plate(b + U * (H * (h + 0.5) / nn), F, U, (19 - 1.4 * h, 19 - 1.4 * h, H / nn * 0.95), B)
        for t, wd in ((0.44, 1.0), (0.78, 0.72)):
            y = H * t
            w.part = "yard"
            for m in (-1, 1):
                w.plate(b + U * (y + H * 0.15) + F * 15 + P * m * H * 0.17 * wd, F, P, (9, 9, H * 0.33 * wd), B)
            for j in range(4):                                    # it was only a small gust
                for g in range(3):
                    e = (j - 1.5) / 1.5
                    v = (g - 1) / 1
                    w.part = "sail"
                    w.plate(b + U * (y - 3 + v * H * 0.092) + P * e * H * 0.122 * wd * (1 - 0.06 * v) + F * (44 - 15 * e * e - 11 * v * v), W.unit(F + P * e * 0.42 + U * v * 0.34), U, (H * 0.078 * wd, 6, H * 0.087), W.BLUE if (q + g) % 3 else C)
        w.part = "flag"
        for j in range(4):
            w.plate(b + U * (H + 14) - F * (15 + 23 * j) + P * 5 * math.sin(2 * j), W.unit(P + U * 0.2 * (-1) ** j), F, (31 - 5 * j, 5, 22), (A, C)[j % 2])
        for m in (-1, 1):
            a, z = b + U * H * 0.92, KEEL + F * (x * LEN / 2 - 20) + U * (rib(x)[2]) + P * m * rib(x)[0] * 0.88
            for j in range(4):
                w.part = "rope"
                w.plate(a + (z - a) * (j + 0.55) / 4.2, F, W.unit(z - a), (4.5, 4.5, np.linalg.norm(z - a) / 4.4), W.BLUE)
    for k in range(17):                                           # everybody has gone to the high side, which is a good idea
        x = -0.72 + 1.34 * k / 16
        h, lo, hi = rib(x)
        w.part = "crew"
        person(w, KEEL + F * x * LEN / 2 + U * (hi - 18) - P * (h * 0.60 - 6 * (k % 3)), W.unit(U + UP), F if k % 3 else -P, (A, B, W.BLUE, C)[k % 4], (C, B, A)[k % 3], ((2.7, 2.6), (0.5, 2.8), (2.6, 0.7))[k % 3], 0.60)


def sea(d):
    """Flat, where she was meant to be"""
    v = min(1.0, max(0.0, (d @ UP - 0.68) / 0.16)) * min(1.0, max(0.0, 1 - (abs(d @ S) - 0.20) / 0.18))
    return 454 + v * v * (3 - 2 * v) * (456 / max(0.5, d @ UP) - 454)


def quay(d):
    return d @ S < -0.50 - 0.04 * math.sin(5 * (d @ F)) or d @ UP < -0.45


def harbour(w):
    d0 = W.unit(UP * 0.62 - S * 0.80)                             # the king, who would like to know whose fault it is
    f0 = turned(d0, UP)
    s0 = np.cross(d0, f0)
    c0 = d0 * (R + 14)
    for h in range(3):
        w.part = "platform"
        for m in (-1, 1):
            w.plate(c0 + d0 * (6 + 15 * h) + s0 * m * (33 - 7 * h), d0, f0, (64 - 14 * h, 13, 104 - 22 * h), (B, W.BLUE, C)[h])
    w.part = "king"
    person(w, c0 + d0 * 46, d0, f0, C, A, (1.6, 2.0), 1.25)
    for j in range(5):
        g = math.tau * j / 5
        w.plate(c0 + d0 * 193 + (f0 * math.cos(g) + s0 * math.sin(g)) * 16, d0, f0, (7, 21, 7), A)
    for k in range(52):                                           # and everybody else, who had brought a picnic
        a = 0.55 + 0.028 * (k % 4)
        x = -0.80 + 1.6 * k / 51
        if abs(x) < 0.13 and k % 4 < 3:
            continue
        d = W.unit(UP * math.sqrt(max(0.05, 1 - a * a)) - S * a + F * x)
        w.part = "crowd"
        person(w, d * (R + 14), d, turned(d, UP - F * x * 0.6), (A, B, C, W.BLUE)[k % 4], (C, A, B)[k % 3], ((0.3, 2.9), (2.6, 2.6), (1.7, 1.7), (0.5, 0.5))[k % 4], 0.68)
    HOUSES.clear()
    for k in range(260):
        z = 1 - 2 * ((k * 0.7549) % 1.0)
        a = math.tau * ((k * 0.5698) % 1.0)
        d = F * z + (S * math.cos(a) + UP * math.sin(a)) * math.sqrt(1 - z * z)
        if not quay(d) or d @ UP > 0.42 or any(d @ g > math.cos(0.20) for g in HOUSES):
            continue
        HOUSES.append(d)
        q = len(HOUSES)
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (R + 10)
        H = 2 + q % 2
        col = (C, W.BLUE, B, W.BLUE)[q % 4]
        for h in range(H):
            for m in (-1, 1):
                w.part = "house"
                w.plate(c + f * m * 34 + d * (22 + 44 * h), f, s, (42, 7, 58), col)
                w.plate(c + s * m * 27 + d * (22 + 44 * h), s, f, (42, 7, 60), col)
        for m in (-1, 1):
            w.part = "roof"
            w.plate(c + s * m * 17 + d * (44 * H + 22), W.unit(d * 0.7 + s * m), f, (57, 7, 78), B if col is not B else A)
        if q % 6 == 2:
            for h in range(4):
                w.part = "roof"
                w.plate(c + d * (44 * H + 62 + 36 * h), s, d, (22 - 5 * h, 22 - 5 * h, 34), A)
    for k in range(9):                                            # small boats, going to help
        d = W.unit(UP * math.cos(0.75 + 0.2 * (k % 3)) + (F * math.cos(0.9 * k - 1.2) + S * abs(math.sin(0.9 * k - 1.2))) * math.sin(0.75 + 0.2 * (k % 3)))
        if quay(d):
            continue
        f = turned(d, UP)
        s = np.cross(d, f)
        c = d * (sea(d) + 8)
        for i in range(4):
            x = 19 - 3.4 * (i - 1.5) ** 2
            for m in (-1, 1):
                w.part = "boat"
                w.plate(c + f * (i - 1.5) * 26 + s * m * x + d * 12, W.unit(s * m - d * 0.3), f, (23, 6, 25), C if k % 2 else B)
        for i in range(2):
            w.part = "rower"
            person(w, c + f * (i * 44 - 22) + d * 5, W.unit(d - f * 0.25), -f, (A, W.BLUE)[i], (C, B)[k % 2], (1.6, 1.6), 0.60)
        for m in (-1, 1):
            w.part = "boat"
            w.plate(c + s * m * 52 + d * 17 - f * 4, W.unit(d + s * m * 0.3), W.unit(s * m - d * 0.25 + f * 0.2), (7, 5, 58), W.BLUE)
    for j in range(26):                                           # the water, all round her
        g = math.tau * j / 26
        o = F * math.cos(g) * 1.0 + S * math.sin(g) * 0.42
        d = W.unit(UP + o * 0.66 + S * 0.06)
        w.part = "foam"
        w.plate(d * (sea(d) + 14), W.unit(d + o * 0.3), turned(d, -F * math.sin(g) + S * math.cos(g) * 0.42), (21, 13, 56), W.BLUE)

    def paint(d, i, h):
        if quay(d):
            return ("quay", W.BLUE if (i + h) % 4 else B, (i + 2 * h) % 2 == 0, 0)
        return ("water", A if (i + 2 * h) % 5 else W.BLUE, False, 0)
    ground(w, lambda d: R + 10 if quay(d) else sea(d), 46, paint)


HOUSES = []


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (C, 0))


def build(w):
    ship(w)
    harbour(w)
    core(w)
    air.fill(w, "anchor", "river", (W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]), SHOTS, SEED, second="crown")
    land.first(w, "cannon", "lantern", "bow", "flag", "crew", "king", "crowd", "rower", "stern", "mast", "yard", "sail", "hull", "deck", "rope", "splash", "platform", "boat", "roof", "house", "foam", "quay", "water", "core")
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
    "whole": look(S * 800 + UP * 760 + F * 300, UP * 600 + S * 60, 104, UP),
    "guns": look(S * 330 + UP * 560 + F * 250, UP * 560 + S * 80 - F * 60, 104, UP),
    "crowd": look(-S * 480 + UP * 560 + F * 150, UP * 650, 104, UP),
    "deck": look(KEEL + F * -300 + U * 330 - P * 60, KEEL + F * 160 + U * 190, 104, U),
    "stern": look(F * -620 + UP * 700 + S * 170, KEEL + U * 190 - F * 200, 104, UP),
    "far": look(F * 860 - S * 560 + UP * 640, UP * 560, 104, UP),
}
PARTS = {"nucleus": "Castle", "membrane": "Chesswar", "cytoplasm": ("Moorings", "streams"), "sky": "Tallships"}
FLORA = [
    {"species": "SeaSquirt", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.42},
    {"species": "TubeSponge", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "SeaLily", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Solaster", "Mass", 4), ("WhaleShark", "Space", 2), ("Hammerhead", "Time", 2), ("Physalia", "Charge", 4), ("CombJelly", "Mass", 4))]
HIVES = []
