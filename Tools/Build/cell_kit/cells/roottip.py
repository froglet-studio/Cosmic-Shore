"""The end of a root, going down through the dark, with the core for the place where all its new cells are made.

It finds its way by weight. In the cap below the core are rooms with heavy grains of starch loose in them, and whichever wall the grains are lying on
is the floor. The cap is always being rubbed off, and always being made again from inside.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "roottip"
SEED = 1291
NAME = "Whichever Way It Falls"
DESCRIPTION = "The very end of a root, underground, in the dark, working. It has never seen anything. It knows which way is down because it keeps a few rooms with loose stones in, and looks to see which wall they are lying on. The outside is always getting rubbed off on the grit, so it makes more of itself at the front and carries on. Drop in where the wall is open, down through the stone rooms, out by the ragged end, and back up between the hairs."
ORIGIN = {
    "maker": "a root that grows from just behind its own nose",
    "today": "plants root where they are sown and grow out and up from their crystal, with no sense of down",
    "needs": "a plant with a growing end that travels, feels for a direction, and sheds its worn front as loose prisms",
}
ROOT, SOIL, CAP = W.TEAMS
DOWN = W.unit([-0.22, -1.0, 0.16])
UP = -DOWN
FRONT = W.unit(np.array([0.25, 0.0, 1.0]) - UP * (np.array([0.25, 0.0, 1.0]) @ UP))
SIDE = np.cross(UP, FRONT)
Z = (-880, -800, -700, -560, -400, -200, 0, 200, 420, 700, 1000)
R = (90, 215, 325, 425, 492, 522, 520, 496, 448, 405, 392)


def rad(z):
    return float(sum(np.interp(z + s, Z, R) for s in (-60, -20, 20, 60)) / 4)


def way(a):
    return FRONT * math.cos(a) + SIDE * math.sin(a)


def cut(a, z, more=0.0):
    """Where the wall is open: a long wedge toward the front, with a ragged edge, closing toward the top."""
    a = (a + math.pi) % math.tau - math.pi
    return abs(a) < 0.62 - 0.40 * max(0, (z - 250) / 800) + more + 0.05 * math.sin(z / 37)


def skin(w, lo, hi, out, dom, part, thick, tile, gap=None):
    """A coat of brick-shaped cells, longer the further they are from the tip."""
    z = lo
    i = 0
    while z < hi:
        long = tile * (0.72 + 0.75 * max(0, (z + 300) / 1300))
        r0, r1 = rad(z) + out, rad(z + long) + out
        r = (r0 + r1) / 2
        n = max(6, int(math.tau * r / (tile * 0.98)))
        for j in range(n):
            a = math.tau * (j + 0.5 * (i % 2)) / n
            if cut(a, z + long / 2) or (gap and gap(a, z)):
                continue
            o = way(a)
            g = W.unit(UP * long + o * (r1 - r0))
            edge = cut(a, z + long / 2, 0.13)
            w.part = part
            w.plate(UP * (z + long / 2) + o * r, W.unit(np.cross(np.cross(g, o), g)), g, (math.tau * r / n * 0.90, thick, math.hypot(long, r1 - r0) * 0.90), W.BLUE if edge or i % 4 == 3 else dom)
        z += long
        i += 1


def stone(w, c, s, k, dom=CAP):
    """One heavy grain of starch: a lump of six or so faces."""
    rng = np.random.default_rng(400 + k)
    w.part = "stone"
    M = W.frame(rng.normal(size=3))
    for q in np.vstack([np.eye(3), -np.eye(3)]):
        d = M @ q
        w.plate(c + d * s * 0.62, d, W.tangent_pair(d)[0], (s * 0.86, s * 0.34, s * 0.86), dom)


def rooms(w):
    """Three storeys of rooms under the core with the stones lying on their floors."""
    k = 0
    for q, (z, n, r) in enumerate(((-520, 6, 250), (-650, 5, 190), (-770, 3, 95))):
        tall = 118
        for j in range(n):
            a = math.tau * (j + 0.5 * q) / n + 0.3
            c = UP * z + way(a) * r
            half = min(112, math.pi * r / n * 0.90)
            o, t = way(a), W.unit(np.cross(UP, way(a)))
            C = [c + t * half * x + o * 78 * y + UP * tall / 2 * h for h in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            w.part = "room"
            for u in range(4):
                for A, B, f in ((C[u], C[(u + 1) % 4], UP), (C[4 + u], C[4 + (u + 1) % 4], UP), (C[u], C[4 + u], W.unit(C[u] - c))):
                    w.rod([A + (B - A) * 0.07, B - (B - A) * 0.07], 13, 11, 42, W.BLUE, normal=f)
            w.part = "floor"
            for x in (-0.5, 0.5):
                for y in (-0.5, 0.5):
                    w.plate(c + t * half * x + o * 78 * y - UP * tall * 0.45, UP, t, (72, 8, half * 0.86), CAP)
            for m in range(5):
                x, y = 0.62 * math.sin(2.4 * m + j), 0.55 * math.cos(2.4 * m + 1.7 * j)
                stone(w, c + t * half * x + o * 78 * y - UP * (tall * 0.45 - 38 - (30 if m == 4 else 0)), 33 + 6 * (m % 2), k)
                k += 1


def pipes(w):
    """What carries the water up: hollow pipes held open by a coil, from behind the core to the top."""
    for q in range(6):
        a = math.tau * (q + 0.5) / 6
        L = [UP * z + way(a) * (150 - 26 * math.sin(z / 260)) for z in np.linspace(455, 1090, 40)]
        for m in (0, 1):
            P = []
            for i, t in enumerate(np.linspace(0, 1, 150)):
                p = UP * (455 + 635 * t) + way(a) * (150 - 26 * math.sin((455 + 635 * t) / 260))
                f = t * 34 + m * math.pi
                P.append(p + (way(a) * math.cos(f) + W.unit(np.cross(UP, way(a))) * math.sin(f)) * 46)
            w.part = "pipe"
            w.rod(P, 17, 9, 30, W.BLUE if m else ROOT, normal=lambda p, a=a: p - UP * (p @ UP) - way(a) * (150 - 26 * math.sin((p @ UP) / 260)))


def hair(w, z, a, long, k):
    """One hair: a single cell drawn out into a finger, feeling round the grit."""
    o, t = way(a), W.unit(np.cross(UP, way(a)))
    P = []
    for s in np.linspace(0, 1, 30):
        P.append(UP * (z + 70 * math.sin(2.6 * s + k) * s + 40 * s) + o * (rad(z) + 8 + long * s) + t * 95 * math.sin(2.2 * s * math.pi * 0.7 + 1.7 * k) * s)
    P = [p for p in P if np.linalg.norm(p) < 1140]
    if len(P) < 6:
        return
    Q = W.resample(np.array(P), 34)
    n = len(Q) - 1
    for i in range(n):
        g = W.unit(Q[i + 1] - Q[i])
        x, y = W.tangent_pair(g)
        r = 25 - 9 * i / n
        for j in range(6):
            f = math.tau * (j + 0.5 * (i % 2)) / 6
            d = x * math.cos(f) + y * math.sin(f)
            w.part = "hair"
            w.plate((Q[i] + Q[i + 1]) / 2 + d * r, d, g, (r * 0.92, 8, 30), W.BLUE if i % 5 == 4 or i == n - 1 else ROOT)


def grit(w, c, s, k):
    """A grain of the soil: a broken crystal, every face flat."""
    rng = np.random.default_rng(900 + k)
    M = W.frame(rng.normal(size=3))
    L = np.array([1.0, 0.78, 1.25]) * s
    for v in [(x, y, z) for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1)]:
        m = sum(map(abs, v))
        if m == 0 or (m == 3 and rng.random() < 0.25):
            continue
        q = np.array(v, float)
        d = M @ W.unit(q)
        p = M @ (q * L * {1: 0.96, 2: 0.70, 3: 0.60}[m])
        e = s * {1: 1.02, 2: 0.62, 3: 0.50}[m]
        w.part = "grit"
        w.plate(c + p, d, M @ np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]][int(np.argmin(np.abs(q)))], float) if m < 3 else W.tangent_pair(d)[0], (e, s * 0.16, e), W.BLUE if m == 2 and (k + int(q.sum())) % 3 == 0 else SOIL)


def build(w):
    skin(w, -330, 1040, 0, ROOT, "skin", 13, 74, lambda a, z: math.sin(5 * a + z / 90) + math.sin(3 * a - z / 130) > 1.62)
    for q, (lo, hi, out) in enumerate(((-820, -330, 0), (-840, -470, 46), (-850, -590, 92))):      # the cap, coat over coat, the outside worst
        skin(w, lo, hi, out, CAP, "cap", 13, 66, lambda a, z, q=q: math.sin(4 * a + 2 * q) + math.sin(7 * a - z / 50 + q) > 1.7 - 0.55 * q)
    rng = np.random.default_rng(SEED)
    for k in range(46):                                                      # what has just come off
        a, z = math.tau * k * 0.618, -940 + 560 * rng.random() ** 1.3
        c = UP * z + way(a) * (rad(z) + 150 + 110 * rng.random())
        if 560 < np.linalg.norm(c) < 1130 and not cut(a, z, 0.30):
            d = W.unit(way(a) + 0.8 * rng.normal(size=3))
            x, y = W.tangent_pair(d)
            w.part = "shed"
            w.plate(c, d, x, (58, 13, 74), CAP)
            for m in (-1, 1):
                w.plate(c + y * m * 34 + d * 12, W.unit(d + y * m * 1.3), x, (26, 10, 70), W.BLUE)
    rooms(w)
    pipes(w)
    k = 0
    for z in (270, 420, 570, 730, 880):
        n = 7
        for j in range(n):
            a = math.tau * (j + 0.5 * (k // n % 2)) / n + 0.2
            if not cut(a, z, 0.12):
                hair(w, z, a, 330 + 260 * ((k * 0.618) % 1), k)
            k += 1
    e = setting.Empty(w, FRONT, 330)
    for k, p in enumerate(e.places(34, 118, 230, low=560, high=1040)):
        if W.unit(p) @ W.unit(FRONT - 0.7 * UP) > 0.87:                      # keep the way to the stone rooms clear
            continue
        grit(w, p, 52 + 40 * ((k * 0.618) % 1), k)
    e = setting.Empty(w, FRONT, 300)
    for k, p in enumerate(e.places(16, 66, 160)):                            # water, on its way to anybody who asks
        setting.drop(w, p, DOWN, 25 + 12 * ((k * 0.382) % 1), SOIL if k % 2 else ROOT)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 940), d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "skin", "cap", "stone", "floor", "room", "pipe", "hair", "shed", "grit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(FRONT * 1140 - UP * 60, UP * 40, 114),
    "stones": eye(FRONT * 620 - UP * 640 + SIDE * 60, -UP * 640, 104),
    "nose": eye(-UP * 1130 + FRONT * 260 + SIDE * 200, -UP * 300, 104),
    "hairs": eye(-FRONT * 960 + UP * 520 + SIDE * 420, UP * 480, 104),
}
PARTS = {"nucleus": "Allotment", "membrane": "Downbelow", "cytoplasm": ("Tenfold", "even"), "sky": "Upwelling"}
FLORA = [
    {"species": "GlowThreads", "element": "Mass", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Earthstar", "element": "Time", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.8},
    {"species": "LanternCap", "element": "Charge", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Rootvole", "Space"), ("Wisp", "Mass"), ("Beetle", "Charge"))]
HIVES = []
