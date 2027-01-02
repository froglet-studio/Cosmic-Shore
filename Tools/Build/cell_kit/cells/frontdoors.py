"""Seven tall round towers built for pigeons, with thousands of little square doors inside and the pigeons coming home.
"""
import math

import numpy as np

import air
import land
import room
import world as W

KEY = "frontdoors"
SEED = 3904
NAME = "Four Thousand Front Doors"
DESCRIPTION = "The farmer lives over there, in the small house with the hole in the roof. This is where the pigeons live. It is five storeys high, and it is cool in the summer, and every pair of them has a front door of its own with a step outside it to stand on. There is a band of tiles round the middle that a snake cannot climb. All that he asks is that they go to the toilet, and they have never once let him down, and it does wonders for the melons. They go out at sunrise and they come back at five. There are eight thousand of them, all the doors are the same, and it is nearly dark. Nobody has ever been seen to knock at the wrong one."
ORIGIN = {
    "maker": "a farmer with a lot of melons",
    "today": "a city with nobody in it who can read a number",
    "needs": "five o'clock",
}
G0 = 456.0
H = W.frame([0.18, 0.95, -0.25], [-0.95, 0.10, -0.29])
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


N = 7
SITES = [W.unit(X * a + Y * b + Z * c) for a, b, c in ((0.98, 0.18, 0.05), (0.18, 0.60, 0.78), (-0.85, 0.42, 0.30), (0.05, 0.62, -0.79), (0.42, -0.60, 0.68), (-0.62, -0.62, 0.48), (0.02, -0.52, -0.86))]
HIGH = (330, 280, 350, 300, 270, 310, 340)
OPEN = (0, 2, 5)                                                  # these have a side fallen out, so that you can see in


def rise(d):
    return 476 + 6 * math.sin(5 * (d @ X) + 2) * math.sin(6 * (d @ Z)) + 10 * max(0, max(d @ s for s in SITES) - 0.94) / 0.06


def farm(w):
    def paint(d, i, h):
        a = min(math.acos(min(1, d @ s)) for s in SITES)
        if a < 0.30:
            return ("path", W.BLUE, 0, 0)
        if a < 0.37:
            return ("path", C, 0, 0)
        return ("melons", B if h % 3 == 0 else W.BLUE, i % 2 == 0, 0)
    ground(w, rise, 40, paint)


def ring_of(w, c, u, x, y, R, h, n, size, hue, skip=None, turn=0.0, inside=False):
    for j in range(n):
        a = math.tau * (j + turn) / n
        if skip and skip(a):
            continue
        e = x * math.cos(a) + y * math.sin(a)
        w.plate(c + u * h + e * R, -e if inside else e, u, (math.tau * R / n * size[0], size[1], size[2]), hue(j) if callable(hue) else hue)


def towers(w):
    for k in range(N):
        u = SITES[k]
        x, y = W.tangent_pair(u)
        c = u * (rise(u) + 2)
        H = HIGH[k]
        hue = (C, B, A)[k % 3]
        gap = (lambda a: abs(math.atan2(math.sin(a - 0.9), math.cos(a - 0.9))) < 0.62) if k in OPEN else None
        rows = 11
        for h in range(rows):
            g = (h + 0.5) / rows
            R = 86 - 20 * g + 5 * math.cos(math.tau * g)
            w.part = "band" if h == 5 else "tower"
            n = 18
            if h == 5:                                            # the tiles that a snake cannot climb
                ring_of(w, c, u, x, y, R + 9, H * g, n, (0.97, 9, H / rows * 0.9), lambda j: A if j % 2 else C, gap)
            else:
                ring_of(w, c, u, x, y, R, H * g, n, (0.98, 11, H / rows * 0.97), hue if h % 5 == 0 else W.BLUE, gap, 0.5 * (h % 2))
        w.part = "top"
        ring_of(w, c, u, x, y, 78, H + 7, 18, (0.95, 24, 15), hue, gap)
        for j in range(9):                                        # teeth, and a small round house on top for the way in
            a = math.tau * (j + 0.5) / 9
            if gap and gap(a):
                continue
            e = x * math.cos(a) + y * math.sin(a)
            for i in range(2):
                w.plate(c + u * (H + 26 + 20 * i) + e * 76, e, u, (25 - 10 * i, 13, 19), W.BLUE if i else hue)
        for h in range(3):
            R = 38 - 4 * h
            ring_of(w, c, u, x, y, R, H + 14 + 24 * h, 10, (0.78 if h == 1 else 0.96, 7, 22), W.BLUE if h == 1 else hue)
        for h in range(3):
            t = 0.3 + 0.42 * h
            for j in range(9 - 2 * h):
                a = math.tau * j / (9 - 2 * h)
                e = x * math.cos(a) + y * math.sin(a)
                v = e * math.cos(t) + u * math.sin(t)
                w.plate(c + u * (H + 82) + v * 30, v, np.cross(u, e), (13, 7, math.tau * 30 * math.cos(t) / (9 - 2 * h) * 0.9), hue)


def doors(w):
    """The inside: every other square is a hole, and every hole has a step."""
    for k in OPEN:
        u = SITES[k]
        x, y = W.tangent_pair(u)
        c = u * (rise(u) + 2)
        H = HIGH[k]
        hue = (C, B, A)[k % 3]
        rows = 17
        for h in range(rows):
            g = (h + 0.7) / (rows + 0.6)
            R = 72 - 20 * g + 5 * math.cos(math.tau * g)
            n = 24
            for j in range(n):
                a = math.tau * (j + 0.5 * (h % 2)) / n
                if abs(math.atan2(math.sin(a - 0.9), math.cos(a - 0.9))) < 0.66:
                    continue
                e = x * math.cos(a) + y * math.sin(a)
                s = y * math.cos(a) - x * math.sin(a)
                p = c + u * H * g + e * R
                w.part = "door"
                if j % 2:
                    w.plate(p, -e, u, (math.tau * R / n * 0.86, 8, H / rows * 0.84), hue)
                else:
                    w.plate(p - e * 7 - u * (H / rows * 0.42), u, s, (12, 4, math.tau * R / n * 0.80), W.BLUE)
        w.part = "ladder"                                         # a pole in the middle that turns, with a ladder on an arm
        for i in range(6):
            w.plate(c + u * (22 + (H - 40) * (i + 0.5) / 6), x, u, (9, 9, (H - 40) / 6 * 0.95), W.BLUE)
        e = W.unit(x * math.cos(2.6) + y * math.sin(2.6))
        s = np.cross(u, e)
        for h in (0.2, 0.8):
            w.plate(c + u * H * h + e * 20, u, e, (7, 7, 34), C if hue is not C else B)
        for z in (-1, 1):
            w.plate(c + u * H * 0.5 + e * 38 + s * z * 10, s, u, (5, 5, H * 0.80), C if hue is not C else B)
        for i in range(12):
            w.plate(c + u * H * (0.13 + 0.067 * i) + e * 38, u, s, (4, 4, 15), C if hue is not C else B)


def birds(w):
    """Coming home: a long curl of them to every tower."""
    for k in range(N):
        u = SITES[k]
        x, y = W.tangent_pair(u)
        c = u * (rise(u) + 2)
        H = HIGH[k]
        for i in range(56):
            m = i / 55
            a = 1.2 * k + 7.6 * m
            R = 74 + 250 * m ** 1.4 + 9 * math.sin(3.1 * i)
            up = H + 118 + 150 * m - 95 * m * m + 13 * math.sin(2.3 * i)
            e = x * math.cos(a) + y * math.sin(a)
            p = c + u * up + e * R
            if np.linalg.norm(p) > 1075:
                p = p * 1075 / np.linalg.norm(p)
            s = x * math.sin(a) - y * math.cos(a)
            v = W.unit(s - e * 0.45 - u * 0.2)
            o = np.cross(u, v)
            flap = 0.7 * math.sin(1.9 * i)
            w.part = "bird"
            for z in (-1, 1):
                b = W.unit(o * z + u * flap)
                w.plate(p + b * 11, W.unit(np.cross(b, v)), b, (12, 4, 21), (A if k % 3 != 2 else B) if i % 3 == 0 else W.BLUE)
            w.plate(p + v * 4, u, v, (6, 6, 19), W.BLUE)


def melons(w):
    for i in range(130):
        d = W.unit(np.array([math.sin(2.4 * i), math.cos(1.9 * i + 1), math.sin(3.3 * i + 2)]))
        if min(math.acos(min(1, d @ s)) for s in SITES) < 0.40:
            continue
        c, u, f, s = set_up(d, rise(d) + 7, X + Z * math.sin(i))
        w.part = "melon"
        K = 0.8 + 0.4 * math.sin(3 * i) ** 2
        for j in range(5):
            a = math.tau * j / 5
            e = s * math.cos(a) + u * math.sin(a)
            w.plate(c + u * 15 * K + e * 11 * K, e, f, (15 * K, 7 * K, 27 * K), C if j % 2 else B)
    d = W.unit(X * 0.2 + Y * 0.08 - Z * 0.2 + W.unit(X * 0.6 - Z * 0.7 + Y * 0.05))
    c, u, f, s = set_up(d, rise(d) + 2, SITES[0] - d)             # the small house with the hole in the roof
    w.part = "house"
    block(w, c, u, f, (88, 52, 72), W.BLUE)
    for z in (-1, 1):
        w.plate(c + s * z * 24 + u * 73, W.unit(u + s * z * 0.75), f, (52, 7, 80 if z > 0 else 44), C)
    w.plate(c + f * 39 + u * 22, f, u, (21, 5, 42), B)
    w.part = "people"
    person(w, c + f * 86 + s * 20, u, f, C, B, (2.5, 0.3), 0.95)


def core(w):
    ball(w, 32, 12, lambda lat, q: (W.BLUE, 0) if math.sin(7 * lat + math.sin(3 * q)) < 0.4 else (A, 0))


def build(w):
    doors(w)
    towers(w)
    birds(w)
    melons(w)
    farm(w)
    core(w)
    air.fill(w, "gulls", "steps", (W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]), SHOTS, SEED, second="house")
    land.first(w, "people", "ladder", "door", "band", "top", "tower", "bird", "house", "melon", "path", "melons", "core")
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
    "whole": look(eye(0.7, 900, 480), Y * 20, 108, Y),
    "in": look(SITES[0] * 690 + (W.tangent_pair(SITES[0])[0] * math.cos(0.9) + W.tangent_pair(SITES[0])[1] * math.sin(0.9)) * 215, SITES[0] * 640, 88, SITES[0]),
    "up": look(SITES[2] * 505 + (W.tangent_pair(SITES[2])[0] * math.cos(0.9) + W.tangent_pair(SITES[2])[1] * math.sin(0.9)) * 95, SITES[2] * 760, 104, W.tangent_pair(SITES[2])[1]),
    "home": look(SITES[1] * 960 + W.tangent_pair(SITES[1])[0] * 250, SITES[1] * 760, 104, SITES[1]),
    "farm": look(W.unit(SITES[0] + SITES[3]) * 600, SITES[0] * 650, 104, SITES[0]),
    "three": look(W.unit(SITES[4] + SITES[5]) * 980, W.unit(SITES[4] + SITES[5]) * 480, 108, Y),
}
PARTS = {"nucleus": "Bismuth", "membrane": "Shutitquickly", "cytoplasm": ("Feather", "streams"), "sky": "Notbythehair"}
FLORA = [
    {"species": "PassionFlower", "element": "Mass", "count": 4, "cap": 5, "sites": W.CLIMB, "scale": 0.35},
    {"species": "DesertRose", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
    {"species": "Cherry", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.49},
    {"species": "StranglerFig", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Badger", "Space", 4), ("Kangaroo", "Time", 2), ("Heloderma", "Mass", 4), ("AntLion", "Charge", 4), ("Scarab", "Mass", 4))]
HIVES = []
