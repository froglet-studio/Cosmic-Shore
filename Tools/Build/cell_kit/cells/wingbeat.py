"""One bird flew once round this world, and every moment of the flight is still standing. Ninety-six pairs of wings follow a
closed line, each a little further through the beat than the one behind, so the still wings rise and fall as a pilot passes
them. The ground kept the wind it made: long combed ripples that open away from the line of flight.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "wingbeat"
SEED = 23
NAME = "Wingbeat"
DESCRIPTION = "One great bird flew round this world and every moment of its flight stayed standing. Fly down the line of its back and the still wings beat above you, then slide out between two moments."
ORIGIN = {
    "maker": "a trail: a great flier crossed here once, and the water set round each beat of its wings",
    "today": "the world lays it whole; terns, swifts and herons live among the wings",
    "needs": "a flier that leaves its outline as prisms at each beat, as a vessel leaves its trail",
}
MOMENTS, BEATS, R = 96, 8, 770.0


def seam(t):
    a = t * math.tau
    p = W.unit(np.array([0.75 * math.cos(a) + 0.25 * math.cos(3 * a), 0.75 * math.sin(a) - 0.25 * math.sin(3 * a), 0.866 * math.sin(2 * a)]))
    return p * (R + 40 * math.sin(4 * a))


def moments():
    T = np.linspace(0, 1, 8001)
    P = np.array([seam(t) for t in T])
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    out = []
    for k in range(MOMENTS):
        t = np.interp(k / MOMENTS * s[-1], s, T)
        c = seam(t)
        go = W.unit(seam(t + 0.001) - seam(t - 0.001))
        up = W.unit(c - go * (c @ go))
        turn = W.unit(seam(t + 0.012) - seam(t)) - W.unit(seam(t) - seam(t - 0.012))        # it banks into the turns
        side = np.cross(go, up)
        roll = float(np.clip((turn @ side) * 2.2, -0.45, 0.45))
        out.append((c, go, up * math.cos(roll) + side * math.sin(roll), side * math.cos(roll) - up * math.sin(roll)))
    return out


BIRD = moments()


def wing(w, k, z):
    """One wing at one moment: an arm that leads the beat, and a hand of seven quills that trails it."""
    c, go, up, side = BIRD[k]
    f = k / MOMENTS * BEATS * math.tau
    arm = 0.18 + 0.72 * math.sin(f)
    hand = arm + 0.62 * math.sin(f - 1.15)
    out = lambda a: side * z * math.cos(a) + up * math.sin(a)
    own = W.TEAMS[(k * 3 // (MOMENTS // BEATS)) % 3]
    fold = 1.0 - 0.16 * max(0.0, math.cos(f))                        # drawn in a little on the way up
    root, wrist = c + out(arm) * 24, c + out(arm) * (24 + 150 * fold)
    w.part = "arm"
    face = [root + go * 24, wrist + go * 32, wrist - go * 21, root - go * 25]
    D.facet(w, face if z > 0 else face[::-1], own, lane=15, thick=4, inset=1.5, along=out(arm))
    w.rod([root + go * 29, wrist + go * 37], 8, 8, 38, W.BLUE, normal=np.cross(go, out(arm)))
    w.part = "hand"
    n = np.cross(go, out(hand)) * z
    for i in range(7):
        u = i / 6
        a = 0.30 - 1.12 * u                                          # the quills open from the leading edge to the trailing one
        way = out(hand) * math.cos(a) + go * math.sin(a)
        long = (190 - 104 * u ** 1.2) * (0.9 + 0.1 * fold)
        start = wrist + out(hand) * 9 + go * (30 - 46 * u) + n * (3.4 * (i % 2) - 1.7)
        w.rod([start, start + way * long], 11 - 2.5 * u, 2.6, 44, lambda j, m, u=u: W.BLUE if j == m - 1 or u == 0 else own, normal=n,
              taper=lambda t: 1.0 - 0.45 * t)


def body(w, k):
    c, go, up, side = BIRD[k]
    w.part = "body"
    for h, size in ((0, 26), (30, 18), (-30, 20)):
        w.plate(c + go * h - up * 3, up, go, (size, size * 0.8, 27), W.BLUE if h else W.TEAMS[(k * 3 // (MOMENTS // BEATS)) % 3])


def wind(w, rng):
    """Ripples on the core, combed away from the line overhead; bigger and in the teams' colours under it."""
    line = np.array([W.unit(b[0]) for b in BIRD])
    ways = np.array([b[1] for b in BIRD])

    def field(d):
        near = line @ d
        g = np.exp((near - near.max()) * 14)
        ahead = (ways * g[:, None]).sum(0) / g.sum()
        v = (d - line[near.argmax()]) * 1.9 - ahead * 0.8
        return v - d * (v @ d)
    w.part = "wind"
    for q, path in enumerate(D.streams(field, 0.070, step=0.03, longest=26, shortest=5, tries=2600, seed=SEED)):
        path = np.asarray(path)
        m = len(path)
        dom = W.TEAMS[q % 3] if q % 5 < 2 else W.BLUE
        for i in range(m - 1):
            a, b = path[i], path[i + 1]
            t = i / (m - 1)
            tall = 5 + 13 * math.sin(math.pi * min(1, t * 1.15)) ** 2
            at = W.unit(a + b)
            w.plate(at * (429 + tall / 2), at, b - a, (6.5, tall, np.linalg.norm(b - a) * 440 * 0.93), dom)


def feathers(w, rng):
    """What it dropped: quills with their barbs, turning in the wake."""
    room = D.Room(w)
    n = 0
    for _ in range(6000):
        p = W.unit(rng.normal(size=3)) * rng.uniform(560, 1120)
        long = rng.uniform(46, 92)
        if n == 54 or not room.free(p, long * 0.55 + 10):
            continue
        x = W.unit(rng.normal(size=3))
        y = W.unit(np.cross(x, rng.normal(size=3)))
        z = np.cross(x, y)
        own = W.TEAMS[n % 3]
        w.part = "feather"
        w.rod([p - x * long * 0.62, p, p + x * long * 0.5 + z * long * 0.10], 3.2, 3.2, long / 3, W.BLUE, normal=z)
        for i in range(6):
            u = (i + 0.5) / 6
            for s in (1, -1):
                way = W.unit(x * 0.75 + y * s)
                b = long * (0.15 + 0.23 * math.sin(math.pi * (0.2 + 0.75 * u)))
                at = p + x * long * (u - 0.45) + z * long * 0.2 * max(0, u - 0.45) ** 1.5
                w.plate(at + way * (b / 2 + 3), z, way, (long * 0.10, 1.8, b), own)
        room.see()
        n += 1


def build(w):
    for k in range(MOMENTS):
        body(w, k)
        for z in (1, -1):
            wing(w, k, z)
        c, _go, up, side = BIRD[k]
        if k % 6 == 0:
            w.sow(c - up * 34, -up, W.WATER)
        if k % 6 == 3:
            w.sow(c + up * 34, up, W.CLIMB)
    rng = np.random.default_rng(SEED)
    wind(w, rng)
    feathers(w, rng)
    for d in D.scatter(rng, 34, 0.42):
        w.sow(d * 442, d, W.BED)


_n = lambda v: [float(round(x)) for x in v]
_c, _g, _u, _s = BIRD[10]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 72},
    "along": {"pos": _n(_c + _u * 95 - _g * 60), "target": _n(BIRD[16][0] + BIRD[16][2] * 70), "fov": 84},
    "beside": {"pos": _n(BIRD[4][0] + BIRD[4][3] * 420 + BIRD[4][2] * 150), "target": _n(BIRD[9][0]), "fov": 82},
    "under": {"pos": _n(_c - _u * 170 - _g * 120 + _s * 60), "target": _n(BIRD[15][0]), "fov": 86},
    "ground": {"pos": _n(W.unit(_c) * 560 + _s * 200), "target": _n(W.unit(_c) * 440 - _s * 120 + _g * 160), "fov": 84},
}
PARTS = {"nucleus": "Pincushion", "membrane": "Everyeye", "cytoplasm": ("Splinter", "streams"), "sky": "Kiteflyers"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
    {"species": "Saxifrage", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.8},
    {"species": "StarMoss", "element": "Time", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Tern", "Space"), ("Swift", "Time"), ("Heron", "Mass"), ("Hummingbird", "Charge"), ("Glasscud", "Time"))]
HIVES = []
