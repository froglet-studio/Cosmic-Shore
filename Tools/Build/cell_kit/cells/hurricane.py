"""A hurricane that has closed round the core: six rainbands wind from one eye to the other.

A line that crosses every meridian at one angle winds into both poles for ever, so a storm drawn on such lines has two eyes
and no edge. The near eye is a stadium open to the sky, the far one a tight funnel. The six bands between them are hollow
clouds, high where a tower has gone up and torn where one has rained out, and the lanes between run from eye to eye.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "hurricane"
SEED = 131
NAME = "Hurricane"
DESCRIPTION = "One storm with two eyes, closed round the core. Drop down the stadium of the great eye, follow a lane between towering clouds all the way round, and climb out by the funnel at the far side."
ORIGIN = {
    "maker": "loose prisms that a turning cell drew in toward its two still points, and that piled up where they were crowded",
    "today": "a cell has no wind of its own; a membrane's push is the same wherever it is touched",
    "needs": "a cell that turns, and drags its loose mass with it: fastest at the waist, still at the poles",
}
SEA = 440.0
AXIS = W.unit([0.3357, 0.9135, 0.2297])                              # leaning 24 degrees: the bands then leave clear starts for 1 to 9 pilots
U, V = W.tangent_pair(AXIS)
BANDS, PITCH = 6, 1.75                                               # how far a band turns for every fold nearer the eye
NEAR, FAR = 0.62, math.pi - 0.42                                     # where the bands leave the two eyewalls
puff = land.noise(SEED, 12.0)
tower = land.noise(SEED + 1, 3.4)


def at(lat, phi, r):
    return (AXIS * math.cos(lat) + (U * math.cos(phi) + V * math.sin(phi)) * math.sin(lat)) * r


def turn(lat):
    return -PITCH * math.log(math.tan(lat / 2))


def lay(w, f, a, b, da, db, wide, long, dom, thick=5):
    """One pane of the sheet f(a, b): its length runs along a."""
    c = f(a, b)
    go, up = f(a + da, b) - f(a - da, b), f(a, b + db) - f(a, b - db)
    n = np.cross(go, up)
    return w.plate(c, n if n @ c > 0 else -n, go, (wide, thick, long), dom)


def eyewall(w, low, top, wide, flare, cols, rows, turns, sense):
    """A bowl of tiers round the axis; the streaks on it climb and wind as the air does."""
    def f(a, t):
        lat = wide + flare * t ** 1.7 + 0.012 * math.sin(9 * a + 14 * t)
        return at(lat if sense > 0 else math.pi - lat, a, low + (top - low) * t)
    for j in range(rows):
        t = (j + 0.5) / rows
        n = round(cols * (0.62 + 0.38 * t))
        for i in range(n):
            a = math.tau * (i + 0.5 * (j % 2)) / n
            s = (a / math.tau * 6 + turns * t) % 6
            if 0.30 < t < 0.92 and (s * 1.0) % 2 < 0.34:                 # three long slots let the bands' lanes in
                continue
            ring = np.linalg.norm(f(a + 0.01, t) - f(a - 0.01, t)) / 0.02 * math.tau / n
            tall = np.linalg.norm(f(a, t + 0.01) - f(a, t - 0.01)) / 0.02 / rows
            dom = W.BLUE if s % 1 > 0.86 or j == rows - 1 else W.TEAMS[int(s) % 3]
            lay(w, f, a, t, 0.01, 0.01, tall * 0.84, ring * 0.86, dom, 6)


def band(w, k):
    """A hollow roll of cloud: billows on its sides, towers along its back, rain under it."""
    own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    lats = np.linspace(NEAR, FAR, 700)
    line = np.array([at(l, turn(l) + math.tau * k / BANDS, 1.0) for l in lats])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))]
    lat = lambda q: float(np.interp(q, s, lats))

    def f(q, x):
        """q along the band in radians, x across it from the windward foot (-1) over the back to the lee foot (1)."""
        d = at(lat(q), turn(lat(q)) + math.tau * k / BANDS, 1.0)
        go = at(lat(q + 0.004), turn(lat(q + 0.004)) + math.tau * k / BANDS, 1.0) - d
        side = W.unit(np.cross(d, go))
        end = min(1, 4 * q / s[-1] + 0.35, 4 * (1 - q / s[-1]) + 0.3)
        high = (205 + 125 * float(tower(d))) * end
        th = x * 0.60 * math.pi
        roll = 0.128 * end * (1 + 0.11 * float(puff(d)))
        p = d * math.cos(roll * math.sin(th)) + side * math.sin(roll * math.sin(th))
        lift = 720 + high * math.cos(th) + 24 * float(puff(p))
        return W.unit(p) * (lift if lift < 900 else 900 + 58 * math.tanh((lift - 900) / 58))     # tops level off under the sky pilots start in

    rows = 11
    step = 0.058
    n = int(s[-1] / step)
    for i in range(n):
        for j in range(rows):
            q, x = (i + 0.5 + 0.5 * (j % 2)) * step, (j - rows // 2) / (rows // 2)
            if q >= s[-1] - 0.02:
                continue
            c = f(q, x)
            if float(tower(W.unit(c) * 2.3 + 0.7)) < -1.05 and abs(x) > 0.15:    # rained out: a door in the side
                continue
            wide = np.linalg.norm(f(q, x + 0.05) - f(q, x - 0.05)) / 0.1 / (rows // 2)
            long = np.linalg.norm(f(q + 0.01, x) - f(q - 0.01, x)) / 0.02 * step
            crown = np.linalg.norm(c) > 922
            w.part = "band"
            lay(w, f, q, x, 0.01, 0.03, wide * 0.82, long * 0.86, W.BLUE if abs(x) > 0.95 else other if crown else own)
            if (i * 5 + j * 3) % 41 == 0:
                w.sow(c * 1.012, W.unit(c), W.LEDGE if j % 2 else W.CLIMB)
    w.part = "rain"
    for i in range(2, n * 2 - 2, 2):                                     # curtains of rain that lean with the wind
        q = (i + 0.5) * step / 2
        for x in (-0.3, 0.3):
            if math.sin(q * 5.1 + k) < 0.15:
                continue
            d = W.unit(f(q, x * 0.9))
            go = W.unit(f(q + 0.01, 0) - f(q, 0))
            top, low = 690 - 40 * abs(math.sin(7 * q)), 500 + 90 * abs(math.sin(3 * q + x))
            w.rod([d * h + go * (top - h) * 0.42 for h in np.linspace(top, low, 5)], 7, 4, 44, own if i % 3 else W.BLUE, normal=go, fill=0.62)


def sea(w):
    """Seas that run before the wind: long crests, short ones behind them, spray off the tallest."""
    w.part = "sea"

    def wind(d):
        phi_way = W.unit(np.cross(AXIS, d))
        down = W.unit(np.cross(phi_way, d))
        return W.unit(phi_way * PITCH + down * 0.75)
    calm = lambda d: abs(math.acos(np.clip(d @ AXIS, -1, 1)) - math.pi / 2) > math.pi / 2 - 0.10
    for i, line in enumerate(detail.streams(lambda d: wind(d), 0.062, 0.03, 26, 7, 2600, SEED, calm)):
        team = W.TEAMS[i % 3]
        n = len(line)
        high = 7 + 13 * abs(math.sin(i * 2.7))
        path = [d * (SEA + high * math.sin(math.pi * j / (n - 1))) for j, d in enumerate(line)]
        w.rod(path, 15, 6, 27, lambda j, m: W.BLUE if j in (0, m - 1) else team,
              normal=lambda c: W.unit(c) * 0.75 + np.cross(W.unit(c), wind(W.unit(c))) * 0.66, taper=lambda t: 0.55 + 0.6 * math.sin(math.pi * t))
        if i % 3 == 0:
            d = line[n // 2]
            w.sow(d * (SEA + high + 14), d, W.BED if i % 2 else W.WATER)
        if high > 16:
            for j in range(1, 4):
                d = line[n // 2]
                w.add(d * (SEA + high + 13 * j) + wind(d) * 17 * j, W.frame(wind(d), d), (6 - j, 4, 13 - 2 * j), W.BLUE)


def outflow(w):
    """High thin cloud, thrown off the top of the eyewall and turning the other way."""
    w.part = "cirrus"
    for i in range(27):
        a0, L = math.tau * i / 27, 0.20 + 0.16 * abs(math.sin(i * 1.9))
        path = [at(0.50 + L * t, a0 + 0.75 * t * t, 1105 + 34 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)]
        w.rod(path, 17, 4, 34, W.TEAMS[i % 3] if i % 2 else W.BLUE, normal=lambda c: c, taper=lambda t: 1.1 - 0.85 * t, fill=0.74)


def build(w):
    w.part = "eyewall"
    eyewall(w, 520, 1100, 0.30, 0.24, 66, 17, 1.6, 1)
    eyewall(w, 520, 1060, 0.17, 0.20, 40, 14, -2.4, -1)
    for k in range(BANDS):
        band(w, k)
    outflow(w)
    sea(w)
    w.part = "gyre"
    for sense, lat in ((1, 0.20), (-1, 0.11)):                          # what still turns in the calm of each eye
        for i in range(3):
            path = [at((lat if sense > 0 else math.pi - lat) * 1.0, math.tau * (i / 3 + 1.35 * t), 500 + 420 * t) for t in np.linspace(0, 1, 60)]
            w.rod(path, 11, 6, 32, lambda k, n, i=i: W.TEAMS[i] if k % 4 else W.BLUE, normal=lambda c: W.unit(c - AXIS * (c @ AXIS)), taper=lambda t: 0.7 + 0.8 * t, fill=0.7)


def see(lat, phi, r, lat2, phi2, r2, fov=80):
    p = at(lat, phi, r)
    return {"pos": p.tolist(), "target": at(lat2, phi2, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


def lane(lat):
    return turn(lat) + math.tau * 0.5 / BANDS


SHOTS = {
    "whole": {"azimuth": 40, "elevation": 44, "radius": 980, "distance": 1.05, "centreOrigin": True, "fov": 48},
    "eye": {"pos": at(0.30, 0.5, 1160).tolist(), "target": at(0.1, 3.4, 560).tolist(), "fov": 84, "up": AXIS.tolist()},
    "lane": see(1.02, lane(1.02), 900, 1.42, lane(1.42), 720, 84),
    "band": see(1.55, turn(1.55), 668, 1.80, turn(1.80), 715, 96),
    "far": see(2.2, lane(2.2), 1120, 3.0, lane(2.6), 640, 80),
}
PARTS = {"nucleus": "Windcups", "membrane": "Northwind", "cytoplasm": ("Millers", "whorl"), "sky": "Comeforsomebody"}
FLORA = [
    {"species": "Frond", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.5},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Anemone", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.2},
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.6},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Tern", "Charge"), ("Ray", "Mass"), ("Dragonfly", "Space"), ("Salp", "Time"), ("Copepod", "Space"))]
HIVES = []
