"""Seven pagodas on one round hill, and a paper dragon a mile long winding between them on festival night.

A pagoda is one eight-sided room, drawn again smaller on top of itself, with a roof between each that flares and turns up at its corners.
The floors are left out, so each is a well from door to spire. The dragon is a tube of hoops on a closed line that weaves past every tower.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "pagodas"
SEED = 467
NAME = "Dragon Festival"
DESCRIPTION = "Seven pagodas stand on one round hill, and a paper dragon winds between them all. Fly the length of the dragon from the inside, or drop down a pagoda past every roof to the door."
ORIGIN = {
    "maker": "a long creature that many small ones carry, each lifting when the one in front lifts",
    "today": "a colony is stacked where it stands and is never carried anywhere (ECOSYSTEM 41.3.3)",
    "needs": "members that agree on a wave, and pass it down the line",
}
F = W.frame([0.20, 0.90, 0.38], [0.95, -0.10, -0.29])
rng0 = np.random.default_rng(SEED)
SPOTS = [W.unit(d + 0.05 * rng0.normal(size=3)) for d in W.fibonacci(7)]
SIZE = [1.0, 0.86, 0.94, 1.0, 0.84, 0.96, 0.9]
TIERS = 6


def pagoda(w, k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    S = SIZE[k]
    wall, roof, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    m = 8
    z = 456.0
    for q in range(TIERS):
        R, H = (92 - 10.5 * q) * S, (74 - 5 * q) * S
        w.part = "room"
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            half = R * math.tan(math.pi / m)
            if (g + q) % 2 == 0:                                 # a door between two posts
                for s in (-1, 1):
                    w.plate(d * (z + H * 0.45) + o * R + t * s * half * 0.74, o, d, (half * 0.42, 8, H * 0.84), wall)
            else:                                                # a wall with one long window
                w.plate(d * (z + H * 0.20) + o * R, o, d, (2 * half * 0.92, 8, H * 0.36), wall)
                for s in (-0.62, 0.0, 0.62):
                    w.plate(d * (z + H * 0.62) + o * R + t * s * half, o, d, (half * 0.26, 6, H * 0.42), W.BLUE)
        w.part = "rail"
        if q:
            for g in range(m):
                e = math.tau * (g + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (z + 5) + o * R * 1.22, o, d, (2 * R * 1.22 * math.tan(math.pi / m) * 0.9, 5, 12), trim)
        w.part = "eave"                                          # two courses of tile, the outer one flatter, corners turned up
        out = (1.62, 1.34, 1.0)
        lift = (0.80, 0.96, 1.24)
        for i in range(2):
            for g in range(m):
                e = math.tau * (g + 0.5) / m
                o = a * math.cos(e) + b * math.sin(e)
                t = b * math.cos(e) - a * math.sin(e)
                r0, r1, z0, z1 = R * out[i], R * out[i + 1] * (0.94 if i else 1), z + H * lift[i], z + H * lift[i + 1]
                go = o * (r1 - r0) + d * (z1 - z0)
                for s in (-1, 1):
                    half = (r0 + r1) / 2 * math.tan(math.pi / m)
                    tip = d * (R * 0.055 * (1 - i))
                    x = t * half * 0.94 + tip * s
                    w.plate(o * (r0 + r1) / 2 + d * (z0 + z1) / 2 + s * t * half * 0.49 + tip, np.cross(x, go), go, (half * 0.93, 7, np.linalg.norm(go) * 0.93), roof)
        w.part = "corner"
        for g in range(m):
            e = math.tau * g / m
            o = a * math.cos(e) + b * math.sin(e)
            r = R * out[0] / math.cos(math.pi / m)
            p0 = o * r * 0.93 + d * (z + H * 0.84)
            p1 = o * r * 1.13 + d * (z + H * 0.84 + R * 0.24)
            w.plate((p0 + p1) / 2, np.cross(p1 - p0, np.cross(d, o)), p1 - p0, (9 * S, 7, np.linalg.norm(p1 - p0)), trim)
            if q % 2 == 0:
                w.part = "bell"
                w.plate(o * r * 1.12 + d * (z + H * 0.84 - 9), o, d, (9, 9, 14), W.BLUE)
                w.part = "corner"
        z += H * 1.30
    w.part = "spire"
    w.rod([d * (z - 8), d * min(z + 150 * S, 1120)], 7, 7, 36, W.BLUE)
    for q in range(6):
        R = (30 - 4 * q) * S
        for g in range(6):
            e = math.tau * (g + 0.5) / 6
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * (z + (14 + 19 * q) * S) + o * R, o, np.cross(d, o), (8, 6, R * 1.02), trim)
    w.sow(d * (z + 20) + a * 40, d, W.BASKET)
    for q in range(4):
        o = a * math.cos(math.tau * q / 4) + b * math.sin(math.tau * q / 4)
        w.sow(d * 462 + o * 210 * S, d, (W.BED, W.WATER)[q % 2])
        w.sow(d * (456 + 74 * S * 1.3) + o * 100 * S, o, (W.LEDGE, W.CLIMB)[q % 2])
    w.part = "terrace"                                           # what it stands on: two octagons of paving
    for j, (r, wide) in enumerate(((122, 40), (170, 40))):
        n = 8 * (j + 2)
        for g in range(n):
            e = math.tau * (g + 0.5) / n
            o = a * math.cos(e) + b * math.sin(e)
            c = W.unit(d * 452 + o * r * S)
            w.plate(c * (453 - 3 * j), c, np.cross(c, o), (wide * S, 6, 2 * r * S * math.tan(math.pi / n) * 0.92), trim if j else W.BLUE)


def path():
    """A closed line that goes past every tower on the outside of its bend, found by easing a ring away from them."""
    n = 520
    order = [0]
    left = set(range(1, 7))
    while left:
        q = max(left, key=lambda i: SPOTS[order[-1]] @ SPOTS[i])
        order.append(q)
        left.discard(q)
    best, bo = 9e9, None
    import itertools
    for p in itertools.permutations(range(1, 7)):
        o = (0,) + p
        L = sum(math.acos(np.clip(SPOTS[o[i]] @ SPOTS[o[(i + 1) % 7]], -1, 1)) for i in range(7))
        if L < best:
            best, bo = L, o
    pts = []
    for i in range(7):                                           # pass each tower on alternate sides
        p, c, q = SPOTS[bo[i - 1]], SPOTS[bo[i]], SPOTS[bo[(i + 1) % 7]]
        side = W.unit(np.cross(c, q - p))
        pts.append(W.unit(c + side * (0.40 if i % 2 else -0.40)))
    C = []
    for i in range(7):
        p0, p1, p2, p3 = (pts[(i + j) % 7] for j in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n // 7, endpoint=False):
            C.append(0.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    C = np.array([W.unit(c) for c in C])
    S = np.array(SPOTS)
    for _ in range(300):
        C = (np.roll(C, 1, 0) + np.roll(C, -1, 0) + 2 * C) / 4
        for s in S:
            v = C - s
            g = np.linalg.norm(v, axis=1, keepdims=True)
            C = np.where(g < 0.41, s + v / g * 0.41, C)
        C /= np.linalg.norm(C, axis=1, keepdims=True)
    t = np.arange(len(C)) / len(C) * math.tau
    r = 770 + 95 * np.sin(5 * t) + 45 * np.sin(3 * t + 1)
    P = C * r[:, None]
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    s = np.arange(0, d[-1], 8.0)
    return np.stack([np.interp(s, d, P[:, i]) for i in range(3)], 1)


LINE = path()


BIG = 1.75                                                       # the head against the tube it leads


def dragon(w):
    P = LINE
    N = len(P)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    step = 5
    head = N - 56
    m = 9
    body, belly, fin = W.TEAMS[2], W.TEAMS[0], W.TEAMS[1]
    n = 0
    for i in range(24, head - 6, step):
        f = i / head
        R = 52 * min(1.0, 0.16 + 1.9 * f) * (1 - 0.18 * max(0, (f - 0.93) / 0.07))
        go = T[i]
        up = W.unit(P[i] - go * (P[i] @ go))
        x = np.cross(go, up)
        w.part = "scale"
        for g in range(m):
            e = math.tau * (g + 0.5 * (n % 2)) / m
            o = up * math.cos(e) + x * math.sin(e)
            low = math.cos(e) < -0.6
            if (g + 2 * n) % 11 == 0:
                continue                                         # a gap to look out of
            w.plate(P[i] + o * R, W.unit(o - go * 0.16), go, (2 * R * math.tan(math.pi / m) * (0.92), 6, step * 8 * 0.90), belly if low else body)
        w.part = "fin"
        w.plate(P[i] + up * (R + 15 * min(1, 3 * f)), x, W.unit(up - go * 0.6), (22, 5, 30 * min(1, 0.3 + 2 * f)), fin)
        if n % 24 == 12 and 0.12 < f < 0.94:                     # legs, with claws spread
            w.part = "leg"
            for s in (-1, 1):
                hip = P[i] + (x * s - up * 0.4) * R
                knee = hip + x * s * 34 - up * 18 - go * 18
                foot = knee - up * 34 + go * 26
                w.rod([hip, knee, foot], 13, 11, 36, body)
                for c in (-1, 0, 1):
                    v = W.unit(go + x * c * 0.7 - up * 0.3)
                    w.plate(foot + v * 13, up, v, (6, 6, 22), belly)
        n += 1
    for q in range(5):                                           # tail, a brush of flame
        i = 22
        go = -T[i]
        up = W.unit(P[i])
        x = np.cross(go, up)
        v = W.unit(go + x * 0.32 * (q - 2) + up * 0.2 * (q % 2))
        w.plate(P[i] + v * 34, up, v, (13, 6, 56), fin)
    go = T[head]
    up = W.unit(P[head] - go * (P[head] @ go))
    x = np.cross(go, up)

    def at(f, h, s):
        return P[head] + (go * f + up * h + x * s) * BIG
    w.part = "head"
    lay = w.plate

    def big(c, n, l, size, team):
        lay(c, n, l, tuple(v * (BIG if i != 1 else 1.3) for i, v in enumerate(size)), team)
    for s in (-1, 1):
        big(at(20, 14, s * 40), W.unit(x * s + go * 0.1), go, (54, 8, 62), body)                 # cheek
        big(at(86, 20, s * 27), W.unit(x * s + go * 0.12), go, (26, 8, 74), body)                # muzzle side
        big(at(74, -32, s * 22), W.unit(x * s - up * 0.2), W.unit(go - up * 0.25), (18, 7, 84), belly)     # jaw
        big(at(38, 46, s * 27), W.unit(x * s * 0.7 + up), go, (26, 14, 28), W.BLUE)              # eye
        big(at(38, 62, s * 27), W.unit(up + x * s * 0.3), W.unit(go - up * 0.3), (30, 6, 42), fin)         # brow
        big(at(118, 34, s * 15), up, go, (16, 13, 16), fin)                                      # nostril
        for t in range(4):
            big(at(62 + 17 * t, 0, s * 25), x, up, (7, 6, 17), W.BLUE)                           # teeth
            big(at(62 + 17 * t, -20 - 4 * t, s * 19), x, up, (7, 6, 14), W.BLUE)
        w.rod([at(8, 48, s * 22), at(-42, 82, s * 34), at(-92, 92, s * 52), at(-124, 122, s * 60)], 20, 16, 60, belly)      # horn
        w.rod([at(-58, 87, s * 40), at(-64, 122, s * 56)], 14, 12, 50, belly)
        q = np.linspace(0, 1, 9)
        w.rod([at(116 + 60 * math.sin(2.4 * t), 22 - 62 * t + 20 * math.sin(5 * t), s * (24 + 116 * t)) for t in q], 9, 8, 46, fin)  # whisker
        for t in range(5):                                       # mane
            v = W.unit(-go + x * s * (0.35 + 0.22 * t) + up * (0.6 - 0.32 * t))
            big(at(-22, 34 - 16 * t, s * 44) + v * 26 * BIG, np.cross(v, up), v, (17, 5, 58), fin)
    big(at(24, 56, 0), up, go, (52, 8, 56), body)
    big(at(86, 36, 0), W.unit(up + go * 0.12), go, (44, 8, 76), body)
    big(at(72, -44, 0), up, W.unit(go - up * 0.25), (32, 7, 80), belly)
    big(at(60, -26, 0), up, W.unit(go - up * 0.2), (20, 5, 84), fin)
    w.part = "pearl"                                             # what it is chasing
    c = P[head] + go * 400 + up * 20
    for p in W.fibonacci(38):
        w.plate(c + p * 46, p, np.cross(p, up) + 1e-3, (21, 6, 21), W.BLUE)
    for q in range(8):
        e = math.tau * q / 8
        o = up * math.cos(e) + x * math.sin(e)
        w.plate(c + o * 84, go, W.unit(o + np.cross(go, o) * 0.6), (16, 5, 44), belly)


def ground(w):
    """Stone lanterns and the way between them: strings of steps from terrace to terrace."""
    room = detail.Room(w)
    S = np.array(SPOTS)
    w.part = "step"
    for k in range(7):
        for q in np.argsort(-(S @ S[k]))[1:4]:
            if q < k and k in np.argsort(-(S @ S[q]))[1:4]:
                continue
            g = math.acos(np.clip(S[k] @ S[q], -1, 1))
            side = W.unit(np.cross(S[k], S[q]))
            n = round(g * 452 / 26)
            for i in range(n):
                f = (i + 0.5) / n
                d = W.unit((S[k] * math.sin((1 - f) * g) + S[q] * math.sin(f * g)) / math.sin(g) + side * 0.07 * math.sin(math.tau * f))
                if max(S @ d) > math.cos(0.44):
                    continue
                w.plate(d * 455, d, side, (20, 6, 66), W.TEAMS[(k + int(q)) % 3])
                if i % 5 == 0:
                    for s in (-1, 1):
                        c = W.unit(d + side * s * 0.13)
                        if not room.free(c * 490, 26, 4):
                            continue
                        w.part = "lantern"
                        a, b = W.tangent_pair(c)
                        w.rod([c * 450, c * 486], 9, 9, 36, W.BLUE)
                        for e in range(4):
                            o = a * math.cos(math.pi * e / 2) + b * math.sin(math.pi * e / 2)
                            w.plate(c * 502 + o * 13, o, c, (20, 5, 22), W.TEAMS[int(q) % 3])
                        w.plate(c * 519, c, a, (42, 6, 42), W.TEAMS[k % 3])
                        w.part = "step"


def lanterns(w):
    """Let go from every roof on the same night: files of paper lanterns, going up and round."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 340)
    w.part = "paper lantern"
    for k, L in enumerate(e.lines(21, lambda p: W.unit(np.cross(np.array([0.2, 0.95, 0.24]), p)) + 0.9 * W.unit(p) * math.sin(p[0] / 210 + p[1] / 330), 640, 96, 260)):
        for j, c in enumerate(W.resample(L, 150)):
            q = W.unit(c)
            tilt = W.unit(q + 0.25 * W.tangent_pair(q)[0] * math.sin(3 * j + k))
            setting.lantern(w, c, tilt, 40 + 13 * ((j * 0.618 + k * 0.38) % 1), W.TEAMS[2] if k % 3 else W.TEAMS[1], W.TEAMS[1] if k % 3 else W.TEAMS[2])


def build(w):
    for k in range(7):
        pagoda(w, k)
    dragon(w)
    lanterns(w)
    ground(w)
    wall, tile, paper = W.TEAMS                              # one dragon in one colour, or it is lost among the roofs
    detail.paint(w, eave=tile, spire=tile, scale=paper, fin=paper, head=paper, leg=paper, room=wall, corner=wall, rail=wall, terrace=wall, step=wall, lantern=wall)


def look(i, back, up, side, ahead, fov=88):
    p = LINE[i % len(LINE)]
    t = W.unit(LINE[(i + 3) % len(LINE)] - LINE[i % len(LINE)])
    u = W.unit(p - t * (p @ t))
    x = np.cross(t, u)
    return {"pos": (p - t * back + u * up + x * side).tolist(), "target": (p + t * ahead).tolist(), "fov": fov, "up": u.tolist()}


def tower_shot(k, away, r0, r1, fov=80):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    return {"pos": (d * r0 + a * away).tolist(), "target": (d * r1).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "head": look(len(LINE) - 56, -430, 120, 300, 30, 80),
    "inside": look(len(LINE) // 2, 0, 0, 0, 80, 100),
    "tower": tower_shot(3, 420, 760, 740),
    "well": {**tower_shot(0, 6, 930, 500, 96), "up": W.tangent_pair(SPOTS[0])[1].tolist()},
}
PARTS = {"nucleus": "Dragons", "membrane": "Dragonhoard", "cytoplasm": ("Teahouse", "streams"), "sky": "Pagodas"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefly", "Charge", 6), ("Crane", "Space", 4), ("Silkmoth", "Space", 4), ("Swallow", "Time", 5))]
HIVES = []
