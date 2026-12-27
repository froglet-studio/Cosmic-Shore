"""A hamster's cage, seen from the size of a seed."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, box, choose, line, turned

KEY = "onemorelap"
SEED = 439
NAME = "One More Lap"
DESCRIPTION = "A hamster's cage, from the size of a seed. The bars go all the way round and there is a great deal of sky between them, but nobody here looks out much. There are tubes to run through, and a wheel. They have worked out that the wheel does not go anywhere. They think that is the best thing about it."
ORIGIN = {
    "maker": "bought in a box, then added to a piece at a time by somebody who could not stop",
    "today": "a creature here follows food or flight; these run because it is nice to",
    "needs": "a creature that plays, and a course that it keeps to",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.0, 1.0, 0.0]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def grow(w, start, foot, S):
    """Everything laid since `start`, made S times larger about its foot."""
    for k in range(start, len(w.c)):
        w.c[k] = foot + (w.c[k] - foot) * S
        w.s[k] = np.asarray(w.s[k], float) * S


def hamster(w, foot, up, face, i, S=1.0, asleep=False):
    """A hamster with its cheeks full."""
    start = len(w.c)
    face = W.unit(face - up * float(face @ up))
    s = np.cross(up, face)
    p = lambda x, y, z=0.0: foot + face * x + up * y + s * z
    w.part = "hamster"
    c = p(-26, 76)
    for o in W.fibonacci(92):
        u = np.array([float(o @ face), float(o @ up), float(o @ s)])
        if u[0] > 0.80:
            continue
        q = c + face * u[0] * 92 + up * u[1] * 70 + s * u[2] * 74
        n = W.unit(face * u[0] / 92 + up * u[1] / 70 + s * u[2] / 74)
        w.plate(q, n, W.unit(np.cross(n, up) + 1e-6 * s), (31, 11, 31), JADE if u[1] < -0.35 else GOLD)
    h = p(66, 92)
    look = [W.unit(face * 0.72 + s * e * 0.62 + up * 0.42) for e in (-1, 1)]
    for o in W.fibonacci(58):
        if float(o @ face) > -0.55 and all(angle(o, e) > 0.33 for e in look):
            w.plate(h + o * 56, o, W.unit(np.cross(o, up) + 1e-6), (25, 11, 25), GOLD if float(o @ up) > -0.25 else JADE)
    for e in (-1, 1):                                          # the cheeks, which are full
        for o in W.fibonacci(16):
            if float(o @ s) * e > -0.3:
                w.plate(h + s * e * 44 - up * 20 + face * 20 + o * 27, o, W.unit(np.cross(o, up) + 1e-6), (21, 10, 21), JADE)
        w.ring(h + up * 56 + s * e * 34 - face * 6, W.unit(face + s * e * 0.3), 19, 13, 11, 9, RUBY, fill=0.95)
    w.part = "eye"
    for e in look:
        if asleep:
            w.rod([h + e * 57 - s * 13, h + e * 57 - up * 6, h + e * 57 + s * 13], 10, 9, 12, RUBY, normal=e, fill=0.95)
        else:
            w.ring(h + e * 57, e, 10, 14, 10, 7, RUBY, fill=0.95)
    w.part = "nose"
    w.add(h + face * 61 - up * 2, W.frame(face, up), (20, 14, 14), RUBY)
    for e in (-1, 1):
        w.rod([h + face * 52 + s * e * 16 - up * 8, h + face * 60 + s * e * 78 - up * 2 * e], 7, 7, 30, RUBY, normal=up, fill=0.95)
        w.part = "paw"
        w.add(p(74, 26, e * 30), W.frame(face, up), (20, 16, 38), RUBY)
        w.add(p(-20, 10, e * 52), W.frame(face, up), (26, 17, 56), RUBY)
    grow(w, start, foot, S)


def wheel(w, d, f, R, i):
    """The wheel, on its stand, with somebody in it."""
    a = line(d, f)                                             # the axle
    t = np.cross(d, a)
    c = d * (FLOOR + R + 52)
    w.part = "wheel"
    n = int(round(math.tau * R / 60))
    for e in (-1, 1):
        w.ring(c + a * e * 86, a, R, 20, 26, n, RUBY, fill=0.95)
    for k in range(n):
        q = math.tau * k / n
        o = d * math.cos(q) + t * math.sin(q)
        w.rod([c + o * R - a * 72, c + o * R + a * 72], 24, 11, 48, RUBY, normal=o, fill=0.94)
    w.part = "spoke"
    for k in range(6):
        q = math.tau * k / 6 + 0.3
        o = d * math.cos(q) + t * math.sin(q)
        w.rod([c + a * 92 + o * 26, c + a * 92 + o * (R - 18)], 18, 14, 46, JADE, normal=a, fill=0.95)
    w.ring(c + a * 92, a, 20, 26, 16, 8, JADE, fill=0.95)
    for e in (-1, 1):
        w.rod([c + a * 122, W.unit(c + a * 122 + t * e * 190) * (FLOOR + 10)], 24, 22, 48, JADE, normal=a, fill=0.95)
    q = 0.5
    o = -d * math.cos(q) + t * math.sin(q)
    hamster(w, c + o * (R - 14), -o, d * math.sin(q) + t * math.cos(q), i, (R - 30) / 180)


def pipe(w, pts, team, R=94, gap=5):
    """A run of tube, wide enough to fly down, with a pane left out here and there and a collar at every joint."""
    P = np.asarray(pts, float)
    L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    where = lambda x: np.array([np.interp(x, L, P[:, k]) for k in range(3)])
    n = int(round(L[-1] / 54))
    m = 10
    for a in range(n):
        x = (a + 0.5) / n * L[-1]
        c, go = where(x), W.unit(where(min(L[-1], x + 20)) - where(max(0, x - 20)))
        u = W.unit(np.cross(go, c))
        v = np.cross(go, u)
        if a % 7 == 0 or a == n - 1:
            w.part = "collar"
            w.ring(c, go, R + 4, 40, 18, 15, GOLD, fill=0.95)
            continue
        w.part = "pipe"
        for b in range(m):
            if (a * 3 + b * 7) % gap == 0:
                continue
            f = math.tau * (b + 0.5 * (a % 2)) / m
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c + o * R, o, go, (math.tau * R / m * 0.90, 11, 50), team)


def bottle(w, d):
    """The water bottle, upside down, with one drop on the end."""
    c = d * (WALL - 60)
    w.part = "bottle"
    turned(w, c, -d, [(0, 60), (6, 104), (210, 104), (258, 60)], lambda t, g: JADE, course=44, pane=50)
    for y in (264, 288):
        w.ring(c - d * y, d, 58, 22, 16, 13, RUBY, fill=0.95)
    w.rod([c - d * 300, c - d * 350, c - d * 392 + line(d, 0) * 34], 30, 30, 30, GOLD, normal=line(d, 1.57), fill=0.95)
    w.part = "drop"
    w.add(c - d * 424 + line(d, 0) * 40, W.frame(d), (22, 22, 30), JADE)


def bowl(w, d, i):
    foot = d * (FLOOR + 6)
    w.part = "bowl"
    turned(w, foot, d, [(0, 104), (40, 124), (70, 128)], lambda t, g: RUBY, course=36, pane=48)
    w.ring(foot + d * 76, d, 124, 13, 24, 18, GOLD, fill=0.95)
    for k in range(20):
        seed(w, foot + d * (54 + 16 * (k % 3)) + line(d, 2.4 * k) * 17 * math.sqrt(k), d, 1.7 * k)


def seed(w, c, up, f):
    """A sunflower seed, striped."""
    a = W.unit(line(W.unit(up), f) + up * 0.35 * math.sin(f * 3))
    w.part = "seed"
    w.add(c, W.frame(a, up), (22, 12, 40), GOLD)


def curl(w, d, i):
    """A curl of wood shaving."""
    a = line(d, i * 1.3)
    s = np.cross(d, a)
    R = 34 + 6 * (i % 3)
    w.part = "shaving"
    w.rod([d * (FLOOR + 20 + R) + a * (R * math.cos(t) * (1 - 0.05 * t)) + d * R * math.sin(t) * (1 - 0.05 * t) + s * 11 * t for t in np.linspace(0, 7.4, 18)], 24, 8, 20, JADE, normal=lambda p: s, fill=0.95)


def house(w, d, f):
    """A little wooden house with a round door."""
    a = line(d, f)
    b = np.cross(d, a)
    c = d * (FLOOR + 88)
    w.part = "house"
    box(w, c, a, b, d, (210, 190, 164), RUBY, cut=((0, 1), (2, 1), (2, -1)))
    w.ring(c + a * 100 - d * 6, a, 62, 18, 24, 14, GOLD, fill=0.95)
    for x in (-1, 1):
        for y in (-1, 1):
            w.add(c + a * 100 + b * x * 84 + d * y * 66, W.frame(d, a), (24, 14, 44), RUBY)
    for e in (-1, 1):
        n = W.unit(d + b * e * 0.75)
        for x in range(4):
            for y in range(3):
                w.plate(c + d * (150 - 36 * y) + b * e * (22 + 48 * y) + a * (x - 1.5) * 62, n, a, (54, 12, 57), GOLD)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
WHEEL = at(0.12, 0.0)
SMALL = at(-0.35, 3.0)
HOUSE, BOWL = at(-0.72, 1.45), at(0.25, 1.7)
BOTTLE = at(0.35, 2.55)
WAKING = [(at(0.42, 1.25), 5.2), (at(-0.62, 5.2), 1.0), (at(0.70, 3.9), 2.8)]
TAKEN = [WHEEL, SMALL, HOUSE, BOWL] + [d for d, _ in WAKING]
CURLS = choose(20, 0.27, lambda d: rest(d, 0.42, TAKEN) and rest(d, 0.62, [WHEEL]), 1300)
DOOR = at(0.0, 4.2)


def way(*stops):
    """A smooth line through (latitude, longitude, height) stops."""
    S = np.array(stops, float)
    t = np.linspace(0, len(S) - 1, 24 * (len(S) - 1))
    out = []
    for x in t:
        i = min(int(x), len(S) - 2)
        q = [S[max(0, i - 1)], S[i], S[i + 1], S[min(len(S) - 1, i + 2)]]
        z = x - i
        la, lo, r = 0.5 * (2 * q[1] + (q[2] - q[0]) * z + (2 * q[0] - 5 * q[1] + 4 * q[2] - q[3]) * z * z + (3 * q[1] - q[0] - 3 * q[2] + q[3]) * z ** 3)
        out.append(at(la, lo) * r)
    return out


PIPES = [(way((-0.30, 0.72, 600), (0.25, 0.95, 860), (0.95, 1.6, 930), (1.05, 3.0, 940), (0.45, 3.5, 860), (0.05, 3.75, 640)), JADE),
         (way((-1.0, 0.1, 620), (-0.75, -0.9, 880), (-0.1, -1.0, 940), (0.65, -0.75, 940), (1.1, 0.0, 860), (0.95, 0.7, 640)), RUBY),
         (way((-0.95, 2.3, 640), (-0.55, 2.1, 900), (-0.05, 2.1, 960), (0.0, 2.95, 960), (-0.75, 3.8, 900), (-0.95, 4.6, 640)), JADE)]


def build(w):
    wheel(w, WHEEL, 0.6, 226, 0)
    wheel(w, SMALL, 2.0, 170, 1)
    house(w, HOUSE, 1.0)
    bowl(w, BOWL, 0)
    bottle(w, BOTTLE)
    for i, (d, f) in enumerate(WAKING):
        hamster(w, d * (FLOOR + 8), d, line(d, f), i + 2, 1.15, asleep=i == 1)
    for pts, team in PIPES:
        pipe(w, pts, team)
    for i, d in enumerate(CURLS):
        curl(w, d, i)
    for i, d in enumerate(x for x in W.fibonacci(70) if rest(x, 0.40, TAKEN) and rest(x, 0.13, CURLS)):
        seed(w, d * (FLOOR + 18), d, i * 2.2)
    w.part = "bar"                                             # the bars, and the sky between them
    many = 30
    for k in range(many):
        lon = math.tau * k / many
        far = 1.42 if k % 2 == 0 else 1.05
        run = []
        for la in np.linspace(-far, far, 60):
            if angle(at(la, lon), DOOR) < 0.30:
                if len(run) > 1:
                    w.rod(run, 24, 24, 70, W.BLUE, normal=lambda p: p, fill=0.95)
                run = []
            else:
                run.append(at(la, lon) * WALL)
        w.rod(run, 24, 24, 70, W.BLUE, normal=lambda p: p, fill=0.95)
    w.part = "hoop"
    for la in (-1.40, -0.95, -0.40, 0.40, 0.95, 1.40):
        r = WALL - 26
        pts = [at(la, x) * r for x in np.linspace(0, math.tau, int(20 + 70 * math.cos(la)))[:-1]]
        w.rod(pts, 34, 24, 66, JADE if abs(la) > 0.9 else W.BLUE, normal=lambda p: p, closed=True, fill=0.95)
    w.part = "door"
    u, v = W.tangent_pair(DOOR)
    for r, team in ((0.31, GOLD), (0.36, RUBY)):
        w.rod([W.unit(DOOR + (u * math.cos(x) + v * math.sin(x)) * math.tan(r)) * (WALL - 6) for x in np.linspace(0, math.tau, 33)[:-1]], 44, 40, 66, team, normal=lambda p: p, closed=True, fill=0.95)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.40, TAKEN) and rest(d, 0.62, [WHEEL]) and rest(d, 0.14, CURLS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if rest(x, 0.4, [DOOR, BOTTLE])][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "eye", "nose", "collar")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(WHEEL, 0.6, 760, 640, 660, 0),
    "wheel": front(WHEEL, 0.6 + math.pi, 700, 470, 680, 0),
    "awake": front(WAKING[2][0], WAKING[2][1], 640, 330, 550, 0),
    "bowl": front(BOWL, 1.0, 700, 380, 520, 0),
    "house": front(HOUSE, 1.0, 660, 420, 560, 0),
    "pipes": front(BOTTLE, 0.8, 760, 420, 860, 0),
}
PARTS = {"nucleus": "Orrery", "cytoplasm": ("Splinter", "clumps"), "sky": "Overhang"}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
    {"species": "WaterHyacinth", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Frogspawn", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Cattail", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.55},
]
FAUNA = [
    {"species": "Eel", "element": "Mass", "count": 3},
    {"species": "Otter", "element": "Time", "count": 3},
    {"species": "Minnow", "element": "Charge", "count": 4},
    {"species": "TreeFrog", "element": "Space", "count": 4},
    {"species": "Crab", "element": "Mass", "count": 3},
]
HIVES = []
