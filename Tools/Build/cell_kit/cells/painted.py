"""A cavern whose roof somebody painted by lamplight: herds as long as streets, all running the same way round the world."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "painted"
SEED = 61
NAME = "Painted Cave"
DESCRIPTION = "Somebody lit fires on the floor of this cavern and painted the whole roof by their light. Bulls, horses, stags and mammoths run one way round the world, each as long as a street. Fly under them and you join the herd."
ORIGIN = {
    "maker": "painted: someone with a lamp laid colour on bare rock, and left their hands beside it",
    "today": "a pilot already paints with every prism of a trail; the world lays this picture and its fires",
    "needs": "a trail that sticks to the wall it is flown along, so that a pilot can leave a drawing for the next one to find",
}
ROOF = 1092.0
AXIS = W.unit(np.array([0.28, 0.93, 0.24]))
_x, _y = W.tangent_pair(AXIS)
_r = np.random.default_rng(SEED)
_K, _P = W.unit(_r.normal(size=(7, 3))) * _r.uniform(3, 6, (7, 1)), _r.uniform(0, math.tau, 7)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


MOUTHS = [(at(1.571, 0), 0.25), (at(-1.571, 0), 0.25), (at(0.05, 0.4), 0.21), (at(-0.10, 2.5), 0.23), (at(0.12, 4.5), 0.20)]

# Each beast faces +x, ten long: a closed outline, then the open strokes that make it that beast.
BEASTS = {
    "horse": ([(9.7, 4.5), (9.3, 5.2), (8.7, 6.0), (8.5, 6.7), (8.1, 6.2), (7.2, 5.9), (6.4, 5.1), (5.0, 4.7), (3.2, 4.9), (2.0, 4.6), (1.4, 3.7), (1.6, 2.9), (1.2, 2.1), (1.4, 1.1), (1.1, 0.3),
               (1.7, 0.3), (2.0, 1.2), (2.2, 2.0), (3.0, 2.5), (4.4, 1.9), (5.8, 2.1), (6.4, 2.1), (6.9, 1.2), (7.5, 0.3), (8.0, 0.5), (7.5, 1.4), (7.3, 2.4), (7.6, 3.4), (8.1, 4.5), (8.7, 4.6), (9.3, 4.1)],
              [[(1.5, 4.2), (0.6, 3.8), (0.1, 2.6), (0.3, 1.4)], [(2.6, 2.3), (3.3, 1.3), (3.2, 0.3)], [(6.0, 2.0), (5.7, 1.1), (6.2, 0.2)], [(8.2, 6.6), (7.2, 6.5), (6.3, 5.7)]]),
    "bull": ([(9.8, 3.9), (9.6, 4.7), (9.0, 5.5), (8.3, 5.7), (7.3, 6.3), (6.2, 6.4), (5.0, 5.4), (3.4, 5.0), (1.9, 5.0), (1.1, 4.3), (1.2, 3.1), (0.9, 2.2), (1.2, 1.2), (0.9, 0.3),
              (1.6, 0.3), (1.9, 1.3), (2.2, 2.2), (3.3, 2.4), (4.8, 1.9), (6.0, 2.0), (6.3, 1.2), (6.1, 0.3), (6.8, 0.3), (7.1, 1.4), (7.4, 2.4), (8.1, 3.1), (8.7, 3.9), (9.3, 3.5)],
             [[(8.9, 5.6), (9.6, 6.1), (9.9, 7.0), (9.5, 7.8)], [(8.4, 5.8), (8.7, 6.8), (8.5, 7.7), (7.9, 8.2)], [(1.1, 4.4), (0.2, 4.0), (0.0, 2.6), (0.3, 1.6)], [(2.6, 2.3), (3.1, 1.2), (2.8, 0.3)], [(7.4, 2.4), (8.1, 1.4), (8.0, 0.4)]]),
    "stag": ([(9.3, 5.6), (8.9, 6.2), (8.3, 6.5), (7.7, 6.4), (7.3, 5.6), (6.6, 4.8), (5.2, 4.5), (3.4, 4.6), (2.2, 4.4), (1.8, 3.7), (2.0, 2.9), (1.5, 2.1), (1.8, 1.1), (1.5, 0.2),
              (2.0, 0.2), (2.4, 1.2), (2.4, 2.0), (3.2, 2.7), (4.8, 2.4), (6.2, 2.5), (6.4, 1.4), (6.2, 0.2), (6.7, 0.2), (7.0, 1.4), (7.1, 2.7), (7.7, 3.7), (8.1, 5.0), (8.8, 5.1)],
             [[(8.0, 6.5), (7.4, 7.6), (6.3, 8.4), (5.6, 9.6)], [(7.4, 7.6), (8.0, 8.8), (7.8, 9.9)], [(6.7, 8.2), (6.9, 9.2), (6.6, 10.1)], [(8.4, 6.5), (8.9, 7.7), (9.8, 8.3), (10.1, 9.4)], [(9.1, 7.9), (8.9, 9.0), (9.2, 9.9)],
              [(3.0, 2.6), (3.6, 1.4), (3.4, 0.2)], [(7.1, 2.7), (8.0, 1.7), (8.4, 0.5)]]),
    "mammoth": ([(8.9, 4.3), (9.0, 5.7), (8.6, 7.0), (7.9, 7.5), (7.2, 6.9), (6.7, 6.6), (5.8, 7.2), (4.5, 6.8), (3.0, 5.7), (1.7, 4.4), (1.1, 3.0), (1.2, 1.6), (1.0, 0.2),
                 (2.5, 0.2), (2.6, 1.4), (3.2, 2.0), (4.6, 1.7), (5.6, 1.8), (5.7, 0.2), (7.2, 0.2), (7.2, 1.7), (7.6, 2.8), (8.1, 3.4)],
                [[(8.8, 4.6), (9.4, 3.2), (9.2, 1.7), (9.7, 0.7), (10.4, 0.9)], [(8.3, 3.7), (9.1, 2.6), (10.3, 2.6), (11.0, 3.6), (10.9, 4.6)], [(1.4, 3.8), (0.7, 3.0), (0.7, 2.0)], [(3.4, 2.0), (3.6, 1.0), (3.4, 0.2)]]),
}
HAND = [[(0, -1.0), (-0.75, -0.4), (-0.85, 0.35), (-0.55, 0.7), (0.55, 0.7), (0.85, 0.3), (0.75, -0.4)], [(-0.95, -0.1), (-1.7, 0.7)], [(-0.55, 0.8), (-0.8, 2.0)], [(-0.18, 0.8), (-0.24, 2.35)], [(0.2, 0.8), (0.28, 2.2)], [(0.55, 0.8), (0.82, 1.75)]]


def swell(d):
    return np.sin(np.atleast_2d(d) @ _K.T + _P).sum(1) / 3


def roof(d):
    """How far out the rock is: a slow roll, as in any old cave."""
    return ROOF + 20 * swell(d)


def curve(pts, closed):
    """A smooth line through the points (Catmull-Rom)."""
    p = np.array(pts, float)
    p = np.vstack([p[-1], p, p[:2]]) if closed else np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, 8, endpoint=False):
            out.append(0.5 * (2 * p[i] + (p[i + 1] - p[i - 1]) * t + (2 * p[i - 1] - 5 * p[i] + 4 * p[i + 1] - p[i + 2]) * t * t + (3 * p[i] - p[i - 1] - 3 * p[i + 1] + p[i + 2]) * t ** 3))
    return np.array(out if closed else out + [p[-2]])


def within(q, poly):
    a, b = poly, np.roll(poly, -1, 0)
    cross = (a[:, 1] > q[1]) != (b[:, 1] > q[1])
    x = a[:, 0] + (q[1] - a[:, 1]) * (b[:, 0] - a[:, 0]) / np.where(b[:, 1] == a[:, 1], 1e-9, b[:, 1] - a[:, 1])
    return bool((cross & (q[0] < x)).sum() % 2)


def herd():
    """[(kind, middle, the way it runs, its up, units per tenth of its length, team)]: the greatest first, each clear of the rest."""
    rng = np.random.default_rng(SEED + 1)
    out = []
    order = [("bull", 92), ("mammoth", 88), ("stag", 84), ("bull", 90), ("horse", 86), ("mammoth", 84), ("horse", 82), ("stag", 80)] + [(k, 60) for k in ("horse", "stag", "bull", "horse", "mammoth") * 3] + [(k, 42) for k in ("horse", "stag", "horse", "bull") * 4]
    for n, (kind, s) in enumerate(order):
        for _ in range(500):
            c = at(math.asin(rng.uniform(-0.86, 0.86)), rng.uniform(0, math.tau))
            ang = 5.0 * s / ROOF
            if any(math.acos(np.clip(c @ m, -1, 1)) < a + ang * 1.02 for m, a in MOUTHS):
                continue
            if any(math.acos(np.clip(c @ o[1], -1, 1)) < 0.88 * (ang + 5.0 * o[4] / ROOF) for o in out):
                continue
            run = W.unit(np.cross(AXIS, c))
            tilt = rng.uniform(-0.16, 0.16)
            up = np.cross(c, run)
            run, up = run * math.cos(tilt) + up * math.sin(tilt), up * math.cos(tilt) - run * math.sin(tilt)
            near = [o[5] for o in sorted(out, key=lambda o: -(o[1] @ c))[:2]]
            out.append((kind, c, run, up, s, min(range(3), key=lambda t: (near.count(t), sum(o[5] == t for o in out)))))
            break
    return out


HERD = herd()


def pillars():
    """Where the roof is held up: never over one of the great beasts, and well apart."""
    room = lambda d: min(min(math.acos(np.clip(d @ m, -1, 1)) - a - 0.17 for m, a in MOUTHS), min(math.acos(np.clip(d @ o[1], -1, 1)) - 4.2 * o[4] / ROOF - 0.12 for o in HERD[:8]))
    out = []
    for d in sorted(W.fibonacci(900), key=room, reverse=True):
        if room(d) > 0 and all(math.acos(np.clip(d @ p, -1, 1)) > 0.62 for p in out) and len(out) < 9:
            out.append(d)
    return out


PILLARS = pillars()


def scaffolds():
    """Where the painters' towers stand: beside the great beasts, clear of the pillars, the mouths and each other."""
    out = []
    for o in HERD[:14]:
        for s in (-1, 1):
            d = W.unit(o[1] + s * o[3] * 4.6 * o[4] / ROOF)
            if len(out) < 8 and all(math.acos(np.clip(d @ p, -1, 1)) > 0.36 for p in PILLARS) and all(math.acos(np.clip(d @ m, -1, 1)) > a + 0.14 for m, a in MOUTHS) and all(math.acos(np.clip(d @ q, -1, 1)) > 0.62 for q, _ in out):
                out.append((d, o[2]))
    return out


TOWERS = scaffolds()


def on_roof(q, o, lift):
    kind, c, run, up, s, team = o
    d = W.unit(c * ROOF + run * (q[0] - 5) * s + up * (q[1] - 4) * s)
    return d * (float(roof(d)[0]) - lift)


def build(w):
    w.part = "outline"                                         # standing out from the rock, so that it catches the light
    inside = lambda m: -W.unit(m)
    for o in HERD:
        body, strokes = BEASTS[o[0]]
        thick = 10 + o[4] * 0.20
        w.rod([on_roof(q, o, 26) for q in curve(body, True)], thick, 14, thick * 1.9, W.TEAMS[o[5]], closed=True, normal=inside, fill=0.93)
        for s in strokes:
            w.rod([on_roof(q, o, 26) for q in curve(s, False)], thick * 0.9, 14, thick * 1.8, W.TEAMS[o[5]], normal=inside, fill=0.93)
        head = {"horse": (8.7, 5.4), "bull": (8.8, 4.8), "stag": (8.4, 5.8), "mammoth": (8.2, 5.8)}[o[0]]
        w.plate(on_roof(head, o, 34), inside(o[1]), o[2], (thick * 0.7, 14, thick * 0.7), W.BLUE)
    w.part = "colour"                                          # colour rubbed on from the back down, and the belly left bare rock
    for o in HERD:
        poly = curve(BEASTS[o[0]][0], True)
        step = 46 / o[4]
        small = poly.mean(0) + (poly - poly.mean(0)) * 1.0
        for x in np.arange(0.6, 10, step):
            col = [y for y in np.arange(0, 8, 0.08) if within((x, y), small)]
            if not col:
                continue
            top, low = max(col), min(col)
            y = top - 0.30 - 0.28 * step
            deep = top - (top - low) * 0.62
            while y > max(deep, low + 0.35):
                w.plate(on_roof((x, y), o, 16), inside(on_roof((x, y), o, 16)), o[2], (step * o[4] * 0.86, 8, step * o[4] * 0.86), W.TEAMS[o[5]])
                y -= step
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * ROOF / 44)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * float(roof(d)[0]), d, np.cross(d, m), (24, 30, 40), W.BLUE)
    w.part = "roof"                                            # bare rock, in courses that run the way the herd does
    rows = 44
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * ROOF / 82)))
        for b in range(n):
            d = at(lat, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(math.acos(np.clip(d @ m, -1, 1)) < r + 0.045 for m, r in MOUTHS):
                continue
            w.plate(d * (float(roof(d)[0]) + 14), d, W.unit(np.cross(AXIS, d)), (70, 8, math.tau * math.cos(lat) * ROOF / n * 0.93), W.BLUE)
    w.part = "pillar"                                          # what holds the roof: waisted rock, its layers one colour
    for i, d in enumerate(PILLARS):
        u, v = W.tangent_pair(d)
        top = float(roof(d)[0]) - 45
        for a, r in enumerate(np.arange(442, top, 47.0)):
            t = (r - 442) / (top - 442)
            half = 46 + 92 * abs(2 * t - 1) ** 2.6 + 6 * math.sin(a * 1.7 + i)
            n = max(7, int(round(math.tau * half / 48)))
            for b in range(n):
                f = math.tau * (b + 0.5 * (a % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                w.plate(d * r + o * half, o, d, (math.tau * half / n * 0.9, 9, 41), W.BLUE if a % 6 == 5 else W.TEAMS[i % 3])
    w.part = "scaffold"                                        # the towers they stood on: four poles, crossed braces, and floors to stop at
    for i, (d, run) in enumerate(TOWERS):
        a = W.unit(run - d * (run @ d))
        b = np.cross(d, a)
        X, Y = 88, 62
        corner = [(-X, -Y), (X, -Y), (X, Y), (-X, Y)]
        for x, y in corner:
            w.rod([d * r + a * x + b * y for r in (436, 1012)], 15, 15, 58, W.BLUE, normal=a, fill=0.94)
        for lv, r in enumerate((560, 705, 850, 995)):
            for j in range(4):
                (x0, y0), (x1, y1) = corner[j], corner[(j + 1) % 4]
                w.rod([d * r + a * x0 + b * y0, d * r + a * x1 + b * y1], 13, 13, 44, W.BLUE, normal=d, fill=0.9)
                s = (lv + j) % 2
                w.rod([d * (r - 140 * s) + a * x0 + b * y0, d * (r - 140 * (1 - s)) + a * x1 + b * y1], 9, 9, 40, W.TEAMS[i % 3], normal=d, fill=0.86)
            if lv:
                for k in range(5):                             # boards, with a gap on alternate sides for the ladder
                    if k == (4 if lv % 2 else 0):
                        continue
                    for h in (-0.5, 0.5):
                        w.plate(d * (r + 11) + a * (-X + 2 * X * (k + 0.5) / 5) + b * h * Y, d, b, (31, 7, 58), W.TEAMS[(i + 1) % 3])
    w.part = "hand"                                            # the painters' own hands, round every way in
    for k, (m, a) in enumerate(MOUTHS):
        u, v = W.tangent_pair(m)
        for j in range(9):
            f = math.tau * (j + 0.3 * (j % 2)) / 9
            o = u * math.cos(f) + v * math.sin(f)
            c = W.unit(m * math.cos(a + 0.085) + o * math.sin(a + 0.085))
            if any(math.acos(np.clip(c @ h[1], -1, 1)) < 4.7 * h[4] / ROOF + 0.02 for h in HERD):
                continue
            up = W.unit(o - c * (o @ c))
            hand = ("hand", c, np.cross(up, c) * (1 if j % 3 else -1), up, 26, 0)
            for s, line in enumerate(HAND):
                P = [on_roof((x + 5, y + 4), hand, 24) for x, y in line]
                if s:
                    w.rod(P, 12, 12, 36, W.TEAMS[(j + k) % 3], normal=inside, fill=0.95)
                else:
                    w.plate(np.mean(P, 0), -c, up, (40, 12, 40), W.TEAMS[(j + k) % 3])
    w.part = "fire"                                            # the fires it was painted by: a ring of stones and a leaning flame
    fires = [d for d in W.fibonacci(26) if min(math.acos(np.clip(d @ p, -1, 1)) for p in PILLARS + [t for t, _ in TOWERS]) > 0.33][:12]
    for i, d in enumerate(fires):
        u, v = W.tangent_pair(d)
        w.ring(d * 440, d, 44, 22, 20, 9, W.BLUE)
        for k in range(7):
            f, tall = k * W.GOLDEN, (150 if k == 0 else 105 - 9 * k)
            o = u * math.cos(f) + v * math.sin(f)
            P = [d * (442 + tall * t) + o * (22 * min(k, 1) * math.cos(1.4 * t)) + v * 14 * math.sin(3 * t + i) * t for t in np.linspace(0, 1, 9)]
            w.rod(P, 20, 11, 27, W.TEAMS[2] if k % 3 else W.TEAMS[1], normal=o, taper=lambda t: 1.05 - 0.85 * t, fill=0.92)
    w.part = "floor"                                           # trodden earth: flat stones in rings round every fire
    for d in W.fibonacci(1100):
        c = [math.acos(np.clip(d @ f, -1, 1)) for f in fires]
        k = int(np.argmin(c))
        if c[k] < 0.15 or min(math.acos(np.clip(d @ p, -1, 1)) for p in PILLARS) < 0.38:
            continue
        w.plate(d * 444, d, W.unit(np.cross(fires[k], d)), (26, 6, 36), W.BLUE if int(c[k] / 0.075) % 2 else W.TEAMS[1 + int(c[k] / 0.075) // 2 % 2])
    clear = [d for d in W.fibonacci(230) if min(math.acos(np.clip(d @ f, -1, 1)) for f in fires) > 0.17 and min(math.acos(np.clip(d @ p, -1, 1)) for p in PILLARS) > 0.40]
    for k, j in enumerate(Q.spaced(np.array(clear) * 440, 110)):
        w.sow(clear[j] * 448, clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    bare = [d for d in W.fibonacci(260) if all(math.acos(np.clip(d @ o[1], -1, 1)) > 5.2 * o[4] / ROOF for o in HERD) and all(math.acos(np.clip(d @ m, -1, 1)) > a + 0.12 for m, a in MOUTHS)]
    for d in bare[:40]:
        w.sow(d * (float(roof(d)[0]) - 8), -d, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_a, _b = HERD[0], HERD[2]
SHOTS = {
    "whole": {"azimuth": -74, "elevation": 5, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "bull": eye(_a[1] * 470 - _a[2] * 150, _a[1] * 1090, _a[3], 80),
    "herd": eye(W.unit(_b[1] - _b[2] * 0.55 - _b[3] * 0.1) * 640, W.unit(_b[1] + _b[2] * 0.25) * 1030, _b[1], 92),
    "mouth": eye(MOUTHS[2][0] * 1340 + W.tangent_pair(MOUTHS[2][0])[0] * 90, MOUTHS[2][0] * 600, None, 74),
}
PARTS = {"nucleus": "Waterhole", "cytoplasm": ("Roost", "clumps"), "sky": "Cavemouth"}
FLORA = [
    {"species": "MapLichen", "element": "Time", "count": 9, "cap": 12, "sites": W.BED, "scale": 1.5},
    {"species": "GlowThreads", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.3},
    {"species": "CaveFlower", "element": "Charge", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "StarMoss", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "MossBeard", "element": "Mass", "count": 7, "cap": 9, "sites": W.WATER, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Time"), ("Silkmoth", "Mass"), ("Flittermouse", "Charge"), ("WhipSpider", "Space"), ("BoneSnake", "Mass"), ("Isopod", "Time"))]
HIVES = []
