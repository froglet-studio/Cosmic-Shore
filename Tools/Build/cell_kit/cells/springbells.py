"""A colony of bell animals, each one on a stalk that is a spring. Most are stretched out and feeding, their mouths wide and a double wreath
of hairs turning round the rim. Four have just been startled: their stalks have snapped into a tight coil and the bells have shut.
Two have let go and swim off as barrels, looking for somewhere to stand.
"""
import math

import numpy as np

import detail as D
import ground as G
import world as W

KEY = "springbells"
SEED = 1676
NAME = "Spring Bells"
DESCRIPTION = "Bell animals stand all over the core on stalks that are springs. Dive into an open mouth, out through the slits in its side, and wind down the coil to the ground. Four of them have just been startled, and are shut tight."
PARTS = {"nucleus": "Sixgoesforapenny", "membrane": "Clocktower", "cytoplasm": ("Bounce", "fountain"), "sky": "Shafts"}
ORIGIN = {
    "maker": "the bell animals themselves, which are alive: each grows its own stalk and splits in two to make the next",
    "today": "the world lays them standing still; anemones and drifters share their water",
    "needs": "a creature that is fixed to one spot and can pull itself down in an instant, then let itself out again slowly",
}
BELL, SPRING, WREATH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
OPEN, SHUT = 11, 4


def places():
    """Where each stands, and how it leans. The shut ones are scattered among the open."""
    dirs = D.scatter(np.random.default_rng(SEED), OPEN + SHUT, 0.72)
    return [(d, i % 4 == 2) for i, d in enumerate(dirs)]


def spring(w, path, wide, turns, thick):
    """A flat ribbon wound round a path, with a pale thread down its middle edge."""
    path = np.asarray(path, float)
    n = int(turns * 26)
    at = np.linspace(0, 1, len(path))
    ribbon = []
    for i in range(n + 1):
        s = i / n
        c = np.array([np.interp(s, at, path[:, k]) for k in range(3)])
        go = W.unit(np.array([np.interp(min(1, s + 0.02), at, path[:, k]) - np.interp(max(0, s - 0.02), at, path[:, k]) for k in range(3)]))
        x = W.unit(np.cross(go, [0.13, 0.9, 0.41]))
        y = np.cross(go, x)
        a = s * turns * math.tau
        ribbon.append((c, x * math.cos(a) + y * math.sin(a), go, wide * min(1.0, 0.35 + 5 * s, 0.30 + 5 * (1 - s))))
    w.part = "spring"
    w.rod([c + o * r for c, o, g, r in ribbon], thick, 9, 24, SPRING, normal=lambda p, c0=path: p - c0[np.argmin(((c0 - p) ** 2).sum(1))])
    w.part = "thread"
    w.rod([c + o * (r - 15) for c, o, g, r in ribbon[::2]], 5, 5, 34, W.BLUE)
    return ribbon


def bell(w, base, go, size, shut, i):
    """The body from the stalk to the rim. `go` is the way its mouth faces."""
    x, y = W.tangent_pair(go)
    s = np.linspace(0, 1, 24)
    if shut:
        r = [size * 0.80 * math.sin(math.pi * min(0.985, 0.06 + 0.93 * t)) ** 0.62 for t in s]
        long = size * 1.55
    else:
        r = [size * (0.17 + 0.70 * math.sin(math.pi / 2 * min(1, t * 1.25)) ** 0.9 + 0.20 * max(0.0, t - 0.80) / 0.20) for t in s]
        long = size * 1.75
    path = [base + go * long * t for t in s]
    w.part = "bell"
    slits = lambda j, k, m, n: 0.38 < j / m < 0.80 and (6 * k // n) % 2 == i % 2 and not shut and k % (n // 6) not in (0,)
    G.loft(w, path, r, lambda j, k, m, n: W.BLUE if j % 4 == 3 else BELL, step=23, thick=6, count=30, skip=slits, ref=x)
    rim, at = base + go * long, r[-1]
    if shut:
        w.part = "wreath"
        for k in range(14):                                       # the hairs, gathered in one tuft
            a = k * math.tau / 14
            o = x * math.cos(a) + y * math.sin(a)
            w.rod([rim + o * (6 + 10 * t) + go * (4 + 62 * t) for t in np.linspace(0, 1, 5)], 7, 6, 20, WREATH, normal=o)
        w.sow(base + go * long * 0.5 + x * (max(r) + 12), x, W.LEDGE)
        return
    w.part = "rim"
    w.ring(rim + go * 7, go, at + 5, 22, 15, 34, WREATH)
    w.part = "wreath"
    for band, (lift, reach, n) in enumerate(((12, 88, 40), (-6, 54, 40))):
        for k in range(n):                                        # hairs, bending one after another as the wave goes round
            a = (k + 0.5 * band) * math.tau / n
            o, e = x * math.cos(a) + y * math.sin(a), -x * math.sin(a) + y * math.cos(a)
            bend = 0.5 + 0.5 * math.sin(6 * a + 2 * band)
            root = rim + go * lift + o * (at + 20)
            w.rod([root + (o * (0.25 + 0.55 * bend + 0.5 * band) + go * (0.95 - 0.55 * bend - 0.4 * band) + e * 0.45 * t) * reach * t for t in np.linspace(0, 1, 5)], 7, 5, 26, WREATH, normal=o, taper=lambda t: 1.2 - 0.7 * t)
    w.part = "gullet"                                             # the lid over the mouth, wound inward to the throat
    lid = []
    for t in np.linspace(0, 1, 60):
        a = t * 2.2 * math.tau
        o = x * math.cos(a) + y * math.sin(a)
        lid.append(rim + o * at * (0.82 - 0.62 * t) + go * (6 - 78 * t * t))
    w.rod(lid, 26, 6, 26, lambda j, n: W.BLUE if j % 6 == 5 else WREATH, normal=go, taper=lambda t: 1.1 - 0.5 * t)
    w.part = "seed"                                               # its own horseshoe core and a few meals
    shoe = [base + go * long * 0.50 + (x * math.cos(a) + y * math.sin(a)) * size * 0.40 + go * 14 * math.sin(2 * a) for a in np.linspace(0.4, 5.2, 30)]
    w.rod(shoe, 18, 18, 24, SPRING, normal=go)
    w.sow(rim - go * long * 0.30, go, W.WATER)
    w.sow(base + go * long * 0.62 + x * (size * 0.95), x, W.LEDGE)


def swimmer(w, c, go, size):
    """One that has let go of its stalk: a barrel with a belt of hairs."""
    x, y = W.tangent_pair(go)
    s = np.linspace(0, 1, 16)
    w.part = "bell"
    G.loft(w, [c + go * size * 1.5 * (t - 0.5) for t in s], [size * (0.52 + 0.34 * math.sin(math.pi * t)) for t in s], lambda j, k, m, n: W.BLUE if j % 4 == 1 else BELL, step=22, thick=6, count=20, ref=x)
    w.part = "wreath"
    for k in range(26):
        a = k * math.tau / 26
        o = x * math.cos(a) + y * math.sin(a)
        w.rod([c - go * size * 0.35 + o * (size * 0.88 + 70 * t) - go * 60 * t * t for t in np.linspace(0, 1, 5)], 8, 5, 26, WREATH, normal=go, taper=lambda t: 1.2 - 0.7 * t)


def ground(w, at):
    """A crust of mats, thicker where a stalk is glued down, and short rods lying about that the bells are feeding on."""
    rng = np.random.default_rng(SEED + 3)
    w.part = "foot"
    for d in at:
        x, y = W.tangent_pair(d)
        for ring in range(1, 4):
            for k in range(7 * ring):
                a = k * math.tau / (7 * ring) + ring
                e = W.unit(d * 432 + (x * math.cos(a) + y * math.sin(a)) * 27 * ring)
                w.plate(e * (448 - 3 * ring), W.unit(e + (x * math.cos(a) + y * math.sin(a)) * 0.35), -x * math.sin(a) + y * math.cos(a), (22, 6, 21), SPRING if ring < 3 else W.BLUE)
    w.part = "crust"
    field = D.wander(SEED, 2.4)
    for line in D.streams(field, 0.10, step=0.05, longest=22, shortest=3, seed=SEED, stop=lambda d: max(d @ e for e in at) > math.cos(0.21)):
        for j in range(len(line) - 1):
            w.plate(W.unit(line[j]) * 434, line[j], line[j + 1] - line[j], (22, 6, 19), W.TEAMS[(j // 5) % 3])
    w.part = "rods"
    for d in D.scatter(rng, 90, 0.17, ok=lambda d: max(d @ e for e in at) < math.cos(0.20)):
        h, g = rng.uniform(470, 1080), W.unit(rng.normal(size=3))
        w.rod([d * h + g * t for t in np.linspace(-32, 32, 5)], 13, 13, 22, W.BLUE if rng.random() < 0.4 else SPRING, normal=d)
    for k, d in enumerate(W.fibonacci(70)):
        if max(d @ e for e in at) < math.cos(0.17):
            w.sow(d * 424, d, (W.BED, W.CLIMB, W.BASKET)[k % 3])


def build(w):
    rng = np.random.default_rng(SEED + 1)
    at = places()
    for i, (d, shut) in enumerate(at):
        x, y = W.tangent_pair(d)
        a = rng.uniform(0, math.tau)
        lean = x * math.cos(a) + y * math.sin(a)
        size = rng.uniform(88, 112)
        far = 575 if shut else rng.uniform(745, 860)
        sway = 0 if shut else 62
        path = [d * (446 + (far - 446) * t) + lean * sway * math.sin(math.pi * t) for t in np.linspace(0, 1, 20)]
        spring(w, path, 46 if shut else 40, 5.0 if shut else 6.0, 20)
        go = W.unit(path[-1] - path[-2] + (0 if shut else 1) * lean * 6)
        bell(w, path[-1] + go * 8, go, size, shut, i)
    free = D.scatter(rng, 2, 1.2, ok=lambda d: max(d @ e for e, _ in at) < math.cos(0.36))
    for d in free:
        swimmer(w, d * 930, W.unit(np.cross(d, AWAY)), 88)
    ground(w, np.array([d for d, _ in at]))


AWAY = W.unit([0.3, 0.8, -0.5])
_n = lambda v: [int(round(x)) for x in v]
_open = [d for d, shut in places() if not shut]
_shut = [d for d, shut in places() if shut]
_side = lambda d: W.tangent_pair(d)[0]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 1010, "distance": 0.95, "centreOrigin": True, "fov": 84},
    "mouth": {"pos": _n(_open[0] * 1150 + _side(_open[0]) * 130), "target": _n(_open[0] * 780), "fov": 86},
    "coil": {"pos": _n(_open[1] * 640 + _side(_open[1]) * 330), "target": _n(_open[1] * 700), "fov": 88},
    "shut": {"pos": _n(_shut[0] * 760 + _side(_shut[0]) * 330), "target": _n(_shut[0] * 590), "fov": 84},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Mass", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Radiolarian", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Frogspawn", "element": "Time", "count": 6, "cap": 9, "sites": W.BASKET, "scale": 0.8},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.6},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Time"), ("Spore", "Space"), ("Salp", "Time"), ("Nettle", "Time"), ("Glasscud", "Space"))]
HIVES = []
