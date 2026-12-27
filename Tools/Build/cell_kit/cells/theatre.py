"""You can hear a coin dropped on the stage from the back row.

They found the right hillside and cut seats into it, row above row, curved like a hand behind an ear. The rows turn back the low murmur of the crowd and let the
actor through. Nobody knew that for two thousand years. They only knew that it worked, and that when they moved the seats it did not.
"""
import math

import numpy as np

import land
import world as W

KEY = "theatre"
SEED = 1429
NAME = "Even the Cheap Seats"
DESCRIPTION = "Six open theatres of stone are cut back into the world, row above row. On every stage a play has stopped in the middle of a line, with the masks and the machinery and the god coming down on a crane. Fly in through the arch, across the stage, up the stairs between the seats, and out over the top row."
ORIGIN = {
    "maker": "a shell that grows its ridges to hear with",
    "today": "a theatre with a roof and a curtain (House Lights)",
    "needs": "a hillside that listens",
}
H = W.frame([0.56, 0.57, 0.60], [0.7, 0.2, -0.8])
G0 = 456.0
SPOTS = [W.unit(H @ np.array(v, float)) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
HALF = 1.72                                                      # the seats go a little more than half way round
ROWS = 11


def axes(k):
    d = SPOTS[k]
    a, b = W.tangent_pair(d)
    t = 0.5 + 1.2 * k
    x = a * math.cos(t) + b * math.sin(t)
    return d, x, np.cross(d, x)


def at(k, r, e, h):
    d, x, y = axes(k)
    return d * (G0 + h) + (x * math.cos(e) + y * math.sin(e)) * r


def seats(w, k):
    """Every row a step up and a step back. Six stairs run up through them, and half way there is a walk to change your mind on."""
    d, x, y = axes(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    stairs = [HALF * (2 * i / 6 - 1) for i in range(7)]
    r, h = 104.0, 26.0
    for j in range(ROWS):
        walk = j == 6
        deep = 34.0 if walk else 20.5
        r += deep / 2
        n = round(2 * HALF * r / 27)
        for i in range(n):
            e = HALF * (2 * (i + 0.5) / n - 1)
            o = x * math.cos(e) + y * math.sin(e)
            t = np.cross(d, o)
            aisle = min(abs(e - s) for s in stairs) * r < 13
            w.part = "stair" if aisle else "seat"
            long = 2 * HALF * (r - deep / 2) / n * 0.94
            w.plate(at(k, r, e, h), d, t, (deep * 0.94, 7, long), W.BLUE if walk else team[2] if aisle else team[0] if j > 6 else W.BLUE if j % 2 else team[1])
            if not walk and not aisle:                           # the upright of the step
                w.part = "riser"
                w.plate(at(k, r + deep / 2 - 2, e, h + 10.5), o, t, (13, 4, long), W.BLUE)
        r += deep / 2
        h += 19.5 if not walk else 28
    w.part = "wall"                                              # the back wall, with a row of arches you can leave by
    m = 19
    for i in range(m + 1):
        e = HALF * (2 * i / m - 1)
        o = x * math.cos(e) + y * math.sin(e)
        t = np.cross(d, o)
        for z in range(3):
            w.plate(at(k, r + 13, e, h + 6 + 27 * z), o, t, (25.5, 17, 14), team[2] if z == 2 else W.BLUE)
        if i < m:
            e2 = e + HALF / m
            o = x * math.cos(e2) + y * math.sin(e2)
            t = np.cross(d, o)
            gap = 2 * HALF * (r + 13) / m
            for f in (-1, 0, 1):
                w.plate(at(k, r + 13, e2, h + 84 + (10 if f == 0 else 0)) + t * f * gap * 0.30, o, W.unit(t - d * f * 0.55), (12, 13, gap * 0.31), team[0])
            w.plate(at(k, r + 13, e2, h + 106), d, t, (24, 9, gap * 0.90), team[2])
    return r, h


def stage(w, k):
    """The round floor for dancing, then the high stage, then the house behind it: two storeys of columns and a gable."""
    d, x, y = axes(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    w.part = "floor"
    for j, r in enumerate((13, 39, 65, 90)):
        n = max(4, round(math.tau * r / 27))
        for i in range(n):
            e = math.tau * i / n
            o = x * math.cos(e) + y * math.sin(e)
            if j == 3 and x @ o < -0.72:
                continue
            w.plate(at(k, r, e, 12), d, np.cross(d, o), (24, 6, math.tau * max(6, r - 11) / n * 0.95), team[(j + 1) % 3] if j % 2 else W.BLUE)
    c = d * (G0 + 34) - x * 108
    w.part = "stage"
    for i in range(10):
        v = (i - 4.5) * 31
        w.plate(c + y * v - x * 14, d, y, (52, 9, 29.5), W.BLUE if i % 2 else team[1])
        w.plate(c + y * v + x * 13 - d * 16, x, y, (23, 5, 29.5), team[2] if i % 2 else W.BLUE)
    b = c - x * 58
    for s in range(2):
        base = 4 + 96 * s
        for i in range(8 if s == 0 else 6):
            v = (i - (3.5 if s == 0 else 2.5)) * 42
            w.part = "column"
            foot = b + y * v + d * base
            for z in range(6):
                e = math.tau * z / 6
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(foot + o * 7.5 + d * 40, o, d, (7.6, 4, 66), team[0] if s == 0 else team[1])
            w.plate(foot + d * 78, d, y, (23, 8, 23), team[2])
            w.plate(foot + d * 3, d, y, (21, 6, 21), team[2])
        w.part = "beam"
        cnt = 11 if s == 0 else 8
        for i in range(cnt):
            wide = (8 if s == 0 else 6) * 42 / cnt
            w.plate(b + y * (i - (cnt - 1) / 2) * wide + d * (base + 90), x, y, (13, 24, wide * 0.95), W.BLUE if i % 2 else team[2])
    top = b + d * 204
    for z in (1, -1):                                            # the gable, open in the middle
        for i in range(5):
            f = (i + 0.5) / 5
            g = W.unit(y * z * 126 - d * 56)
            w.plate(top + d * (62 - 56 * f) + y * z * 126 * f, np.cross(g, x), g, (22, 11, 26), team[0])
    for i in range(12):                                          # and a round window in it
        e = math.tau * i / 12
        o = y * math.cos(e) + d * math.sin(e)
        w.plate(top + d * 27 + o * 21, o, np.cross(x, o), (10, 5, 10.5), team[1])


def person(w, p, up, look, team, k, arms, tall=1.0, wings=False):
    """A long robe in folds, two arms saying something, and a mask much too big for the head."""
    s = np.cross(up, look)
    w.part = "player"
    for j, (r, h) in enumerate(((15, 11), (12.5, 31), (10.5, 50))):
        for i in range(7):
            e = math.tau * i / 7
            o = look * math.cos(e) + s * math.sin(e)
            w.plate(p + up * h * tall + o * r, W.unit(o + up * 0.13), up, (r * 0.74, 4, 18 * tall), team if (i + j) % 3 else W.BLUE)
    m = p + up * 78 * tall + look * 3
    for i in range(9):
        e = math.tau * i / 9
        o = s * math.cos(e) * 0.86 + up * math.sin(e) * 1.1
        w.plate(m + o * 14, W.unit(look + o * 0.5), W.unit(np.cross(look, o)), (8.5, 4, 8), W.TEAMS[(k + 2) % 3])
    for z in (1, -1):
        w.plate(m + s * z * 5 + up * 4 + look * 3, look, s, (3.5, 4, 5.5), W.BLUE)
        u = W.unit(s * z * math.cos(arms[z > 0]) + up * math.sin(arms[z > 0]) + look * 0.35)
        w.plate(p + up * 57 * tall + s * z * 9 + u * 15, np.cross(u, look), u, (8, 6, 22), team)
        w.plate(p + up * 57 * tall + s * z * 9 + u * 35, np.cross(u, look), u, (6, 5, 15), W.BLUE)
        if wings:
            for f in range(4):
                g = W.unit(s * z + up * (0.9 - 0.42 * f) - look * 0.45)
                w.plate(p + up * 58 - look * 14 + s * z * 7 + g * (32 - 3 * f), W.unit(np.cross(g, up) + 1e-3 * look), g, (9, 3, 46 - 6 * f), W.TEAMS[(k + 2) % 3] if f % 2 else team)


def play(w, k):
    d, x, y = axes(k)
    team = [W.TEAMS[(k + i) % 3] for i in range(3)]
    c = d * (G0 + 39) - x * 112
    person(w, c + y * 58, d, W.unit(x - 0.7 * y), team[0], k, (0.9, -0.2))
    person(w, c - y * 62, d, W.unit(x + 0.6 * y), team[1], k, (0.1, 1.0))
    for i in range(9):                                           # the chorus, in a curve, all with the same arm up
        e = 0.95 * (i - 4) / 4 * 1.25
        o = x * math.cos(e) + y * math.sin(e)
        person(w, at(k, 70, e, 15), d, W.unit(-o), team[2], k + 1, (0.75, -0.7), 0.82)
    # the god, on the end of the crane
    b = d * (G0 + 34) - x * 205 + y * 128
    head = d * (G0 + 380) - x * 118 + y * 40
    g = W.unit(head - b)
    L = np.linalg.norm(head - b)
    s = W.unit(np.cross(g, x))
    w.part = "crane"
    m = round(L / 36)
    for z in (1, -1):
        for i in range(m):
            f = (i + 0.5) / m
            w.plate(b + g * L * f + s * z * (20 - 15 * f), x, g, (8, 9, L / m * 0.95), W.BLUE if i % 3 else team[2])
    for i in range(1, m):
        w.plate(b + g * L * i / m, x, s, (6, 6, max(5, 2 * (20 - 15 * i / m) - 10)), team[2])
    god = head - d * 170
    w.rod([head, god + d * 84], 3.5, 3.5, 28, W.BLUE, normal=x, fill=0.94)
    person(w, god - d * 20, W.unit(d + 0.16 * x), W.unit(x - 0.16 * d), team[1], k, (0.5, 0.5), 1.0, True)


def voices(w):
    """What the house is for: a line spoken on each stage, going out as rings, and coming to every row at once."""
    for k in range(6):
        d, x, y = axes(k)
        c = d * (G0 + 100) - x * 90
        for j, r in enumerate((150, 205, 260)):
            up = 0.62
            w.part = "voice"
            n = round(2 * 1.05 * r / 27)
            for i in range(n):
                e = 1.05 * (2 * (i + 0.5) / n - 1)
                o = (x * math.cos(e) + y * math.sin(e)) * math.cos(up) + d * math.sin(up)
                t = W.unit(np.cross(d, o))
                w.plate(c + o * r, o, t, (6, 4, 18), W.TEAMS[(k + 1) % 3])


def ground(w):
    """Bare hill between, in terraces, with a paved road from one house to the next."""
    near = [(i, j) for i in range(6) for j in range(i) if SPOTS[i] @ SPOTS[j] > -0.5]
    for i, d in enumerate(W.fibonacci(2250) @ H.T):
        k = int(np.argmax([s @ d for s in SPOTS]))
        q = math.acos(min(1, SPOTS[k] @ d)) * G0
        if q < 92:
            continue
        _, x, y = axes(k)
        e = math.atan2(d @ y, d @ x)
        road = min(abs(d @ W.unit(np.cross(SPOTS[a], SPOTS[b]))) for a, b in near) * G0 < 15
        t = W.unit(np.cross(SPOTS[k], d))
        ring = int(q / 28) % 3 == 0
        w.part = "road" if road else "hill"
        w.plate(d * (G0 - 14), d, t, (25, 6, 28), W.TEAMS[2] if road else W.TEAMS[k % 2] if ring and abs(e) > HALF else W.BLUE)
        if i % 29 == 0 and abs(e) > HALF + 0.1 and q > 210:
            w.sow(d * (G0 - 8), d, (W.BED, W.CLIMB, W.LEDGE)[(i // 29) % 3])


def build(w):
    for k in range(6):
        play(w, k)
        stage(w, k)
        seats(w, k)
    voices(w)
    ground(w)
    land.first(w, "player", "crane", "column", "beam", "stage", "stair", "seat", "riser", "wall", "floor", "voice", "road", "hill")


def by(k, u, v, h, look=(-60, 0, 90), fov=82):
    d, x, y = axes(k)
    f = lambda u, v, h: d * (G0 + h) + x * u + y * v
    return {"pos": f(u, v, h).tolist(), "target": f(*look).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "back": by(0, 330, 120, 420),
    "stage": by(1, 60, 60, 110, (-160, -10, 130), 92),
    "actor": by(2, -80, 20, 130, (240, 0, 190), 94),
    "side": by(3, -40, 420, 260, (0, 0, 130)),
    "god": by(4, 30, -130, 260, (-118, 40, 230), 80),
}
PARTS = {"nucleus": "Puppetshow", "membrane": "Mobiles", "cytoplasm": ("Meadow", "streams"), "sky": "Curtainup"}
FLORA = [
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Ivy", "element": "Mass", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Allium", "element": "Time", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Space", 6), ("Ram", "Mass", 4), ("Firefly", "Charge", 5), ("Silkmoth", "Time", 4))]
HIVES = []
