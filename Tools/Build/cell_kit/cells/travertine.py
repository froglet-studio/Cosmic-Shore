"""Hot-spring terraces: six staircases of scalloped basins come down out of the sky, each basin filling the next one below it.

A basin is a tray of still water in rings, a rim of shell-shaped lobes that leans out over the drop, a fringe of stone drips
underneath and a curtain of water from its lip. Small basins hang on the shoulders of the large ones. The stairs wind as they
come down and end in a floor of pools that covers the core.
"""
import math

import numpy as np

import detail
import land
import setting
import world as W

KEY = "travertine"
SEED = 211
NAME = "Travertine"
DESCRIPTION = "Staircases of scalloped pools wind down out of the sky, each spilling into the next. Skim the water from basin to basin, slip behind the curtains and come out under the dripping rims."
ORIGIN = {
    "maker": "warm water that carried prisms with it and set one down on the rim of its pool wherever it slowed",
    "today": "nothing in a cell carries loose mass downhill, and a prism does not settle against another (ECOSYSTEM 41.3.3)",
    "needs": "a slow current that lays its load where it thins, so that every rim raises itself",
}
FLOOR = 440.0
LEVELS = 6
TILT = W.frame([0.35, 0.8, 0.45], [0.7, -0.2, 0.6])
#        starts towards, comes down towards: each stair a quarter turn on from the last, so no side of the world is bare
STAIRS = [(TILT @ np.array(a, float), TILT @ np.array(b, float)) for a, b in (
    ((1, 0, 0), (0, 1, 0)), ((0, 1, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0)), ((-1, 0, 0), (0, -1, 0)), ((0, -1, 0), (0, 0, -1)), ((0, 0, -1), (-1, 0, 0)))]


def stair(k, t):
    """Where staircase k stands at t, 0 at the top: a direction, swinging from side to side as it comes down."""
    d, to = STAIRS[k]
    a = 0.98 * t
    return W.unit(d * math.cos(a) + to * math.sin(a) + np.cross(d, to) * 0.12 * math.sin(math.tau * 1.1 * t + k))


def height(t):
    return 1080 - 520 * t


def lobed(a, lobes, phase, deep=0.15):
    return 1 - deep + deep * abs(math.cos(lobes * (a + phase) / 2))


def girth(t):
    return 96 + 66 * t


def basin(w, at, size, own, water, phase, open_to):
    """One basin. `at` is the middle of its water; `open_to` the way its lip pours."""
    up = W.unit(at)
    u = W.unit(open_to - up * (open_to @ up))
    v = np.cross(up, u)
    lobes = 8 if size > 80 else 6
    per = 4 if size > 130 else 3
    n = lobes * per
    turn = [math.tau * (i / n + 0.5 / lobes) for i in range(n)]
    ways = [u * math.cos(a) + v * math.sin(a) for a in turn]
    out = [size * lobed(a, lobes, math.pi / lobes, 0.17) for a in turn]
    deep = 0.40 * size
    w.part = "lip"
    walls = []
    for i in range(n):                                          # an unbroken pale lip, and one tall pane of wall under each piece of it
        j = (i + 1) % n
        p, q = at + ways[i] * out[i], at + ways[j] * out[j]
        go, mid, long = W.unit(q - p), (p + q) / 2, np.linalg.norm(q - p)
        face = np.cross(go, up)
        face = W.unit(face if face @ (mid - at) > 0 else -face)
        w.plate(mid + up * 7, up, go, (11, 8, long * 0.96), W.BLUE)
        walls.append((mid, face, go, long))
    w.part = "wall"
    for mid, face, go, long in walls:
        w.plate(mid - up * deep * 0.5 - face * deep * 0.23, W.unit(face - up * 0.42), go, (deep * 0.98, 4, long * 0.86), own)
    w.part = "water"
    for near, far, m, team in ((0.50, 0.78, lobes * 2, water), (0.16, 0.44, lobes, W.BLUE)):
        for i in range(m):
            a = math.tau * (i + 0.5) / m
            c = u * math.cos(a) + v * math.sin(a)
            side = np.cross(up, c)
            mid = (near + far) / 2 * size
            w.plate(at + c * mid - up * 5, up, side, ((far - near) * size, 4, math.tau * near * size / m * 0.99), team)
    w.part = "drip"
    for i in range(0, n, 2):                                    # stone drips from the foot of the wall, longest under the middle of a lobe
        run = size * (0.16 + 0.26 * abs(math.sin(i * 1.9 + phase * 5)))
        p = at + ways[i] * out[i] * 0.62 - up * (deep * 0.94 + 8)
        w.plate(p - up * run / 2, ways[i], up, (13, 6, run), own)


def pour(w, a, b, wide, water, strands=5):
    """A curtain of water from a at one basin's lip down to b on the next one's water: strands side by side."""
    w.part = "pour"
    up = W.unit(a)
    go = b - a
    flat = go - up * (go @ up)
    side = W.unit(np.cross(up, flat))
    for s in range(strands):
        x = (s - (strands - 1) / 2) * wide / strands
        pts = [a + side * x * (1 + 0.25 * t) + flat * (1 - (1 - t) ** 1.8) + up * (go @ up) * t ** 1.7 for t in np.linspace(0, 1, 14)]
        w.rod(pts, wide / strands * 0.78, 4, 30, W.BLUE if s % 2 else water, normal=flat)


def stairs(w):
    for k in range(len(STAIRS)):
        spots = [(stair(k, (i + 0.5) / LEVELS) * height((i + 0.5) / LEVELS), girth((i + 0.5) / LEVELS)) for i in range(LEVELS)]
        for i, (p, size) in enumerate(spots):
            own, water = W.TEAMS[(k + i // 3) % 3], W.TEAMS[(k + i // 3 + 1) % 3]
            down = spots[i + 1][0] - p if i + 1 < LEVELS else p - spots[i - 1][0]
            up = W.unit(p)
            go = W.unit(down - up * (down @ up))
            side = np.cross(up, go) * (-1) ** i
            if i + 1 < LEVELS:
                b, wide = spots[i + 1]
                pour(w, p + go * size * 1.03 + up * 4, b - go * wide * 0.30, size * 0.62, water)
            basin(w, p, size, own, water, k + i * 0.7, down)
            w.sow(p + up * 5, up, W.WATER)
            small = size * 0.46                                 # a small basin on the shoulder, higher and to one side
            q = p + side * (size + small * 0.75) + up * size * 0.50 - go * size * 0.25
            pour(w, q - side * small * 1.0 + up * 4, p + side * size * 0.55, small * 0.5, water, 3)
            basin(w, q, small, W.TEAMS[(k + i // 3 + 2) % 3], water, i * 1.1, p - q)
            w.sow(q + up * 4, up, W.BASKET)


def floor(w):
    """The core lies under pools too: cells that share their rims, with water in the larger ones."""
    seeds = detail.scatter(np.random.default_rng(SEED + 2), 90, 0.29)
    V, _F = land.ball(6)
    near = np.sort(np.arccos(np.clip(V @ seeds.T, -1, 1)), 1)
    edge = near[:, 1] - near[:, 0]
    feet = np.array([stair(k, 0.95) for k in range(len(STAIRS))])
    for level, (width, thick, lift) in ((0.034, (26, 8, 14)), (0.13, (15, 5, 0)), (0.20, (15, 5, -3))):
        w.part = "rim" if level < 0.05 else "pool"
        for run in land.lines(edge, level):
            if land.span(run) < 0.25:
                continue
            C, G, L = land.even(run, max(5, round(land.span(run) * FLOOR / 40)))
            mid = W.unit(C.mean(0))
            own = int((feet @ mid).argmax())
            for j, (c, g, l) in enumerate(zip(C, G, L)):
                side = W.unit(np.cross(g, c))
                normal = side if level < 0.05 else c
                team = W.TEAMS[own % 3] if level < 0.05 else W.TEAMS[(own + 1) % 3] if level > 0.1 or j % 3 else W.BLUE
                w.plate(c * (FLOOR + lift), normal, g, (width, thick, l * FLOOR * 0.84), team)
    for i, s in enumerate(seeds):
        w.sow(s * (FLOOR + 6), s, (W.BED, W.WATER)[i % 2])


def steam(w):
    """Threads of steam that rise from the floor between the stairs and curl."""
    w.part = "steam"
    room = detail.Room(w)
    rng = np.random.default_rng(SEED + 5)
    for k, d in enumerate(detail.scatter(rng, 26, 0.55)):
        u, v = W.tangent_pair(d)
        pts = []
        for t in np.linspace(0, 1, 40):
            h = 500 + 560 * t
            a = k + 5.5 * t
            p = d * h + (u * math.cos(a) + v * math.sin(a)) * (14 + 60 * t)
            if not room.free(p, 26, 4):
                break
            pts.append(p)
        if len(pts) > 12:
            w.rod(pts, 24, 5, 34, lambda j, n, k=k: W.BLUE if j % 4 == 1 else W.TEAMS[k % 3], normal=d, taper=lambda t: 1 - 0.55 * t)


def around(w):
    """It is October up there, and the woods along the top are letting go."""
    e = setting.Empty(w)
    for k, p in enumerate(e.places(38, 115, 240)):
        n = W.unit(np.array([math.sin(1.9 * k), math.cos(2.7 * k), math.sin(0.8 * k + 1)]))
        setting.maple(w, p, n, W.tangent_pair(n)[k % 2], 100 + 42 * ((k * 0.618) % 1), W.TEAMS[1 if k % 3 else 2])


def build(w):
    stairs(w)
    floor(w)
    steam(w)
    for k in range(len(STAIRS)):
        for i in range(LEVELS):
            t = (i + 0.5) / LEVELS
            p = stair(k, t) * height(t)
            w.sow(p - W.unit(p) * (0.5 * girth(t)), -W.unit(p), W.LEDGE)
    stone, still, wet = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
    detail.paint(w, wall=stone, drip=stone, water=wet, pour=wet, pool=wet, rim=still, steam=still)
    around(w)


def on(k, t, up, side=0.0):
    d = stair(k, t)
    go = W.unit(stair(k, t + 0.02) - stair(k, t - 0.02))
    return W.unit(d) * (height(t) + up) + np.cross(d, go) * side


def ride(k, a, ua, sa, b, ub, sb, fov=80):
    return {"pos": on(k, a, ua, sa).tolist(), "target": on(k, b, ub, sb).tolist(), "fov": fov, "up": stair(k, a).tolist()}


SHOTS = {
    "whole": {"azimuth": 40, "elevation": 24, "radius": 980, "distance": 1.18, "centreOrigin": True, "fov": 88},
    "down": ride(0, 0.10, 120, 60, 0.6, 0, 0),
    "up": ride(1, 0.80, 95, 60, 0.42, 20, 0, 84),
    "under": ride(2, 0.62, -110, 150, 0.35, 0, 0, 84),
    "skim": ride(3, 0.44, 46, 20, 0.72, -10, 0, 84),
}
PARTS = {"nucleus": "Ziggurat", "membrane": "Dinoswamp", "cytoplasm": ("Whelk", "even"), "sky": "Wishingwells"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 9, "cap": 13, "sites": W.WATER, "scale": 0.6},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 9, "cap": 13, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Anemone", "element": "Time", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.0},
    {"species": "Frond", "element": "Time", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Swift", "Charge"), ("Ray", "Mass"), ("Copepod", "Space"), ("Salp", "Space"), ("Beetle", "Mass"))]
HIVES = []
