"""A desert blown right round the core: crescent dunes on the march, and a star dune at each place the winds meet.

One wind circles the core. It drives fifteen crescents, horns first, each a team's colour with its lee in blue shade;
at the wind's two still poles the sand piles up from every side into a star with four ridges. Smoke of sand blows off
the brinks. A pilot runs the street between two crescents, climbs a back, drops off the brink and rides the hollow of
the lee; under the sheet of ripples there is a dark crawl to the core.
"""
import functools
import math

import numpy as np

import land
import world as W

KEY = "dunes"
SEED = 83
NAME = "Dunes"
DESCRIPTION = "A desert blown right round the core. Run the streets between crescent dunes, skim up a back and drop off the brink, or climb the four ridges of a star where the winds meet."
ORIGIN = {
    "maker": "small builders that carry loose prisms downwind and set each one in the lee of the last, so heaps rise, slump and march",
    "today": "builder colonies carry loose prisms home and lay them into walls round a nest (BUILDERS_AND_THIEVES 2.4, 3)",
    "needs": "a builder with no nest, that lays what it carries wherever another prism shelters the spot, and takes from the side that has no shelter",
}
FLOOR = 650.0
PIT = 100.0                       # a pit's mouth, across half
TALL = 0.54                       # a crescent's height, as a share of its reach
AXIS = W.unit([0.25, 0.9, 0.35])
STARS = (AXIS, -AXIS)


def wind(d):
    """The way the wind blows at a direction: round the axis, wandering a little to either side."""
    d = np.asarray(d)
    v = np.cross(AXIS, d) + 0.30 * math.sin(3 * math.atan2(d @ W.tangent_pair(AXIS)[0], d @ W.tangent_pair(AXIS)[1])) * (AXIS - d * (AXIS @ d))
    return W.unit(v - d * (v @ d))


class Place:
    """Flat ground round a direction, laid on the sphere: at(x, y, h) is x units downwind, y across, h above the floor."""

    def __init__(self, d, x):
        self.d, self.x = W.unit(d), W.unit(x - W.unit(d) * (W.unit(d) @ x))
        self.y = np.cross(self.d, self.x)

    def at(self, x, y, h=0.0):
        far = math.hypot(x, y)
        if far < 1e-6:
            return self.d * (FLOOR + h)
        a = far / FLOOR
        return (self.d * math.cos(a) + (self.x * x + self.y * y) / far * math.sin(a)) * (FLOOR + h)


def outline(s):
    """A crescent seen from above, by v (-1 one horn, 1 the other): where its brink is, its toe, and how tall it stands."""
    return (lambda v: -0.12 * s + 1.05 * s * abs(v) ** 2.3, lambda v: -1.35 * s + 2.28 * s * abs(v) ** 2.0,
            lambda v: TALL * s * max(0.0, 1 - abs(v) ** 2.2) ** 0.85)


def crescent(p, s):
    """The surfaces of a crescent s units from its middle to a horn: back(u, v) from toe to brink, lee(u, v) from brink to foot."""
    brink, toe, tall = outline(s)

    def back(u, v):
        x = toe(v) + (brink(v) - toe(v)) * u
        return p.at(x, v * s * (1 - 0.10 * u), tall(v) * (0.5 - 0.5 * math.cos(math.pi * u ** 0.92)) * (1.0 + 0.06 * math.sin(math.pi * u)))

    def lee(u, v):
        h = tall(v)
        return p.at(brink(v) + (0.10 + 0.80 * u) * h * (1 - 0.25 * u), v * s * (0.90 + 0.04 * u), h * (1 - u) ** 1.15)
    return back, lee


def pane(w, f, u, v, du, dv, wide, thick, along, dom, floor=5.0):
    """One prism on f at (u, v), long across the wind (along='v') or down the slope (along='u')."""
    lo, hi, left, right = max(0.0, u - du), min(1.0, u + du), max(-1.0, v - dv), min(1.0, v + dv)
    a, b = f(hi, v) - f(lo, v), f(u, right) - f(u, left)
    n = np.cross(a, b)
    c = f(u, v)
    n = n if n @ c > 0 else -n
    run = b if along == "v" else a
    long = np.linalg.norm(run)
    room = np.linalg.norm(n) / max(long, 1e-6)            # what is left across it, however the lines slant
    if min(long, room) >= floor:
        w.plate(c, n, run, (min(wide, room * 0.78), thick, long * 0.86), dom)


def dune(w, d, s, dom, smoke):
    p = Place(d, wind(d))
    back, lee = crescent(p, s)
    w.part = "crest"
    n = max(10, round(2.7 * s / 30))
    edge = [back(1.0, v) for v in np.sin(np.linspace(-math.pi / 2, math.pi / 2, 4 * n)) * 0.985]
    w.rod([q + W.unit(q) * 5 for q in edge], 12, 6, 30, W.BLUE, normal=W.unit, fill=0.9)
    w.part = "back"
    rows = max(5, round(1.23 * s / 27))
    for i in range(rows):
        u = (i + 0.35) / rows
        wide = np.linalg.norm(back(u, 0.98) - back(u, 0)) + 0.6 * s
        m = max(6, round(2 * wide / 46))
        for j in range(m):
            v = -1 + 2 * (j + 0.5) / m
            ripple = 0.35 / rows * math.sin(9 * v + i * 0.7)
            pane(w, back, min(0.97, max(0.02, u + ripple)), v, 0.5 / rows, 1 / m, 17, 4, "v", dom)
    w.part = "lee"
    m = max(12, round(2.5 * s / 20))
    rows = max(2, round(0.8 * s / 50))
    for i in range(rows):
        for j in range(m):
            v = (-1 + 2 * (j + 0.5) / m) * 0.93
            pane(w, lee, (i + 0.55) / rows * 0.97, v, 0.45 / rows, 1 / m, 9, 3, "u", W.BLUE if (i + j // 3) % 4 else dom)
    if smoke:
        w.part = "smoke"
        for j in range(-6, 7):
            v = j / 9.0
            q = back(1.0, v)
            for k in range(7):
                far = 26 + 34 * k + 5 * k * k
                at = q + p.x * far + W.unit(q) * (16 + 0.34 * far + 14 * math.sin(k * 0.9 + j * 1.3)) + p.y * 8 * math.sin(k + j)
                w.plate(at, W.unit(q), p.x + W.unit(q) * 0.3, (4.5 - 0.4 * k, 3, 24 - 2 * k), dom if (j + k) % 3 else W.BLUE)
    for v in (-0.5, -0.2, 0.15, 0.45):
        q = back(0.97, v)
        w.sow(q + W.unit(q) * 8, W.unit(q), W.LEDGE)
    q = p.at(0.85 * s, 0)
    w.sow(q, W.unit(q), W.CLIMB)
    for y in (-0.42, 0.42):
        q = p.at(0.95 * s, y * s)
        w.sow(q, W.unit(q), W.BED)


def star(w, d, s):
    """Four winding ridges from one summit, each flank a team's colour or shade."""
    p = Place(d, W.tangent_pair(d)[0])
    H = 0.72 * s
    arms = 4

    def ridge(q, k):
        a = k * math.tau / arms + 0.75 * math.sin(2.6 * q) * (1 if k % 2 else 0.8)
        return a, s * 1.45 * q * (1 + 0.12 * (k % 2)), H * (1 - q) ** 1.25

    def flank(k, m):
        def f(u, v):                               # u down from the ridge, v out along it
            a, r, h = ridge(v, k)
            b, _r, _h = ridge(v, k + m)
            mid = (a + (b if m > 0 else b)) / 2 if m > 0 else (a + b) / 2
            if k + m < 0 or k + m >= arms or True:
                b = ridge(v, (k + m) % arms)[0] + (math.tau if k + m >= arms else -math.tau if k + m < 0 else 0)
                mid = (a + b) / 2
            t = a + (mid - a) * u
            rr = r * (1 - 0.30 * math.sin(u * math.pi / 2) * (0.4 + v))
            return p.at(rr * math.cos(t), rr * math.sin(t), h * (1 - u) ** 1.2 + 1)
        return f
    w.part = "crest"
    for k in range(arms):
        pts = []
        for q in np.linspace(0.03, 0.99, 60):
            a, r, h = ridge(q, k)
            pts.append(p.at(r * math.cos(a), r * math.sin(a), h + 6))
        w.rod(pts, 12, 6, 28, W.BLUE, normal=W.unit)
    w.part = "back"
    for k in range(arms):
        for m in (-1, 1):
            f = flank(k, m)
            shade = m > 0
            cols = round(1.45 * s / (17 if shade else 40))
            for j in range(cols):
                v = (j + 0.6) / cols
                run = np.linalg.norm(f(1, v) - f(0, v))
                rows = max(1, round(run / (44 if shade else 25)))
                for i in range(rows):
                    pane(w, f, (i + 0.55) / rows * 0.96, v, 0.45 / rows, 0.5 / cols, 9 if shade else 15, 3, "u" if shade else "v",
                         W.BLUE if shade and (i + j // 3) % 4 else W.TEAMS[(k + (d @ AXIS < 0)) % 3])


def buried(q, seats):
    """True where a dune lies over the floor."""
    for i, (d, s) in enumerate(seats):
        c = float(q @ d)
        if c < math.cos(1.7 * s / FLOOR):
            continue
        p = Place(d, wind(d)) if i > 1 else None
        far = math.acos(min(1.0, c)) * FLOOR
        if p is None:
            if far < 1.08 * s:
                return True
            continue
        t = W.unit(q - d * c) * far
        x, v = float(t @ p.x), float(t @ p.y) / s
        if abs(v) < 1:
            brink, toe, tall = outline(s)
            if toe(v) - 14 < x < brink(v) + 0.7 * tall(v) + 16:
                return True
    return False


def floor(w, seats, holes):
    """The open sand: ripples across the wind, forking as the ground widens, each a line of short bars."""
    w.part = "floor"
    u, v = W.tangent_pair(AXIS)
    stray = land.noise(SEED, 5.0)
    M = 96
    for i in range(M):
        half = next(k for k in range(1, 9) if i % 2 ** k or k == 8) - 1       # how often the lines have halved where this one ends
        least = 0.62 / 2 ** half
        lat = np.arange(-math.pi / 2, math.pi / 2, 50.0 / FLOOR)
        for j, b in enumerate(lat):
            if math.cos(b) < least:
                continue
            def at(b):
                d = AXIS * math.sin(b) + (u * math.cos(i * math.tau / M) + v * math.sin(i * math.tau / M)) * math.cos(b)
                a = i * math.tau / M + 0.16 * stray(d) + 0.05 * math.sin(9 * b + i * 0.4)
                return AXIS * math.sin(b) + (u * math.cos(a) + v * math.sin(a)) * math.cos(b)
            q, go = at(b), at(b + 0.02)
            if buried(q, seats) or any(math.acos(min(1.0, float(q @ h))) * FLOOR < PIT + 14 for h in holes):
                continue
            w.plate(q * FLOOR, W.unit(q + wind(q) * 0.25), go - q, (11, 3.5, 43), W.BLUE)
            if (i * 7 + j * 3) % 17 == 0:
                w.sow(q * (FLOOR + 4), q, W.BED if j % 2 else W.CLIMB)


@functools.lru_cache(1)
def seats():
    """[(direction, reach)] of every dune, the two stars first: the big ones first, each as near its neighbours as it fits."""
    out = [(d, 300.0) for d in STARS]
    pool = W.unit(np.random.default_rng(SEED).normal(size=(6000, 3)))
    for s in [265.0] * 5 + [180.0] * 5 + [110.0] * 6:
        gap = np.min([np.arccos(np.clip(pool @ q, -1, 1)) * FLOOR - 1.12 * (t + s) for q, t in out], axis=0)
        gap[gap < 0] = np.inf
        if np.isfinite(gap.min()):
            out.append((pool[int(gap.argmin())], s))
    return out


@functools.lru_cache(1)
def pits():
    """Where the sand runs out through the floor: the openest ground, six times over."""
    out, at = [], seats()
    pool = W.fibonacci(3000)
    for _ in range(6):
        room = np.array([min([math.acos(np.clip(q @ d, -1, 1)) * FLOOR - 1.35 * s for d, s in at] +
                             [math.acos(np.clip(q @ h, -1, 1)) * FLOOR - 420 for h in out]) for q in pool])
        ok = np.array([not any(buried(W.unit(q * FLOOR + PIT * (a * x + b * y)), at) for x, y in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))
                               for a, b in [W.tangent_pair(q)]) for q in pool[np.argsort(-room)[:300]]])
        best = np.argsort(-room)[:300][ok]
        if len(best):
            out.append(pool[best[0]])
    return out


def pit(w, d, k):
    """A funnel where sand drains to the core, as an antlion digs it: rings of plates, steep, with a clear throat."""
    w.part = "pit"
    u, v = W.tangent_pair(d)
    rows = 6
    for i in range(rows):
        t = i / (rows - 1)
        r = 52 + (PIT - 52) * (1 - t) ** 1.7
        h = FLOOR - 4 - (FLOOR - 452) * t
        n = round(math.tau * r / 25)
        for j in range(n):
            a = (j + 0.5 * (i % 2)) * math.tau / n + 0.25 * i
            o = u * math.cos(a) + v * math.sin(a)
            slope = W.unit(d + o * 0.42 * (1 - t))
            w.plate(d * h + o * r, W.unit(o - d * 0.42 * (1 - t)), slope, (19, 3, 26), W.TEAMS[k % 3] if (i + j // 2) % 3 else W.BLUE)


def build(w):
    at = seats()
    for d in STARS:
        star(w, d, 300.0)
    for k, d in enumerate(pits()):
        pit(w, d, k)
    floor(w, at, pits())
    for d, s in at[2:]:
        v = w.by_domain()
        dune(w, d, s, min(W.TEAMS, key=lambda t: v[t]), s > 150)        # each new dune goes to the team with the least sand


def over(k):
    """Above a pit, looking down its throat at the core."""
    d = pits()[k]
    u, _v = W.tangent_pair(d)
    return {"pos": (d * 860 + u * 170).tolist(), "target": (d * 560).tolist(), "fov": 66, "up": u.tolist()}


def view(k, x, y, h, tx, ty, th, fov=78):
    """From one place by dune k to another, in the dune's own ground."""
    p = Place(seats()[k][0], wind(seats()[k][0]))
    s = seats()[k][1]
    return {"pos": p.at(x * s, y * s, h * s).tolist(), "target": p.at(tx * s, ty * s, th * s).tolist(), "fov": fov, "up": p.d.tolist()}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 900, "distance": 0.90, "centreOrigin": True, "fov": 48},
    "star": {"azimuth": 34, "elevation": 65, "radius": 900, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "lee": view(2, 1.75, 0.35, 0.42, -0.2, -0.05, 0.22, 84),
    "pit": over(4),
    "back": view(3, -2.1, -0.5, 0.75, 0.2, 0.2, 0.3),
}
PARTS = {"nucleus": "DesertRose", "membrane": "Ripples", "cytoplasm": ("Grain", "streams"), "sky": "River"}
FLORA = [
    {"species": "Frond", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Coral", "element": "Time", "count": 12, "cap": 16, "sites": W.CLIMB, "scale": 2.2},
    {"species": "RockJasmine", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 3.4},
    {"species": "Earthstar", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.6},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 1.0},
    {"species": "Marram", "element": "Time", "count": 14, "cap": 20, "sites": W.LEDGE, "scale": 1.0},
    {"species": "Welwitschia", "element": "Time", "count": 8, "cap": 11, "sites": W.BED, "scale": 1.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Sidewinder", "Time"), ("Jerboa", "Mass"), ("Plowsnout", "Space"), ("Swift", "Time"), ("Glasscud", "Space"), ("Dragonfly", "Charge"))]
HIVES = []
