"""Six seed heads as big as a vessel's turn, and the wind that carries their seeds from each to the next.

The heads are plants (Thistledown, Tools/Build/author_drawn_flora_assets.py): a wide one of long bristles and a small
bright one in its middle. The world laid here is what the heads stand on and what they have let go: six stems with their
spined leaves, and one closed stream of seeds that passes every head, which is the line to fly. Under them the core is a
meadow, its grass combed over by the same wind, with buds that have not opened yet.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "thistledown"
SEED = 5
PARTS = {"nucleus": "SeedHead", "membrane": "Canopy", "cytoplasm": ("Pappus", "streams"), "sky": "River"}
NAME = "Thistledown"
DESCRIPTION = "Six seed heads as wide as your turn. Burst through the bristles to the bright heart, then ride the stream of loose seeds to the next one."
ORIGIN = {
    "maker": "a living plant (Garrett, 2026-12-23): every seed is a shoot that grew straight out from the crystal",
    "today": "the Thistledown species grows the heads at this cell's PlantScale; stems and loose seeds are laid by the world",
    "needs": "a plant that lets its seeds go: a grazed bristle drifting down the cell and taking root where it lands",
}
HEAD = 800.0
# the order the wind visits the octahedron's corners: every step goes to a neighbour, and the last returns to the first
ROUND = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
LEAN = W.unit(np.array([0.55, 0.35, 0.75]))


def stem(w, d, dom, turn):
    """A stem that rises from the core's shore, bowing to one side, to just under its head."""
    u, v = W.tangent_pair(d)
    side = u * math.cos(turn) + v * math.sin(turn)
    path = lambda t: d * (424 + (HEAD - 78 - 424) * t) + side * 46 * math.sin(math.pi * t)
    w.part = "stem"
    pts = [path(t) for t in np.linspace(0, 1, 30)]
    w.rod(pts, 13, 13, 17, dom, normal=side, taper=lambda t: 1.25 - 0.55 * t)
    w.part = "cup"                      # the bracts under the head: three closing rows
    for row, (y, r, n) in enumerate(((-6, 24, 9), (6, 36, 13), (20, 46, 17))):
        for k in range(n):
            a = (k + row * 0.5) * math.tau / n
            o = u * math.cos(a) + v * math.sin(a)
            w.plate(path(1) + d * y + o * r, W.unit(o - d * 0.5), W.unit(d + o * 0.55), (8, 3, 20), W.BLUE if row == 2 else dom)
    w.part = "leaf"                     # spined leaves up the stem at the golden angle, longest at the foot
    for k in range(9):
        t = 0.06 + 0.085 * k
        a = turn + k * W.GOLDEN
        o = u * math.cos(a) + v * math.sin(a)
        L = 190 - 14 * k
        rib = lambda s: path(t) + o * (12 + L * s) + d * (70 * math.sin(s * 2.2) - 34 * s * s)
        w.rod([rib(s) for s in np.linspace(0, 1, 14)], 9, 4, 15, dom, normal=d, taper=lambda s: 1.2 - 0.7 * s)
        across = np.cross(o, d)
        for j in range(2, 12):
            s = j / 12.5
            for m in (-1, 1):
                reach = 34 * math.sin(math.pi * min(1, s * 1.05)) ** 0.7 * (1.25 if j % 2 else 0.7) + 6
                p = rib(s) + across * m * 7
                q = p + across * m * reach + o * reach * 0.55 + d * reach * 0.22
                w.rod([p, q], 6, 2.5, reach * 1.2 + 1, dom, normal=d, fill=0.92)
        if k % 2 == 0:
            w.sow(rib(0.55) + d * 7, d, W.BED)
        else:
            w.sow(rib(0.98) + d * 6, W.unit(d + o * 0.4), W.LEDGE)


def seed(w, at, go, dom, size):
    """One loose seed: a grain, a thread and an open parasol of bristles, falling backwards along its way."""
    u, v = W.tangent_pair(go)
    w.part = "seed"
    w.add(at, W.frame(go, u), (5 * size, 5 * size, 17 * size), W.BLUE)
    w.rod([at - go * 12 * size, at - go * 52 * size], 2.2, 2.2, 21 * size, dom)
    top = at - go * 53 * size
    for k in range(9):
        a = k * math.tau / 9
        o = u * math.cos(a) + v * math.sin(a)
        w.rod([top + o * 5 * size + (-go) * 2, top + o * 38 * size - go * 17 * size], 2.6, 2.2, 19 * size, dom)


def stream(k, t):
    """The way from head k to the next: past each head's flank, never through a stem."""
    a, b = ROUND[k], ROUND[(k + 1) % 6]
    g = t * math.pi / 2
    d = a * math.cos(g) + b * math.sin(g)
    flank = W.unit(np.cross(a, b))
    return d * (HEAD + 30 + 90 * math.sin(math.pi * t)) + flank * 150 * math.cos(math.pi * t * 2)


WIND = D.wander(9, 1.1, lean=LEAN)


def meadow(w, rng):
    """Grass on the core in tufts, every blade bowed the way the wind runs there, and thistles still in bud among it."""
    room = D.Room(w)
    ground = 429.0
    for n, d in enumerate(D.scatter(rng, 330, 0.090)):
        if not room.free(d * 440, 15, 24):
            continue
        go = WIND(d)
        side = np.cross(d, go)
        tall = 62 + 100 * rng.random() ** 1.8
        w.part = "grass"
        for b in range(3):
            off = side * (b - 1) * 9 + go * 7 * math.sin(b * 2.1 + n)
            L = tall * (0.65 + 0.35 * rng.random())
            fan = side * (b - 1) * 0.2
            tip = lambda s, L=L, off=off, fan=fan: d * (ground + L * (s - 0.30 * s ** 3)) + off + (go * (0.72 * s * s) + fan * s) * L
            w.rod([tip(s) for s in np.linspace(0.02, 1, 7)], 6.5, 1.8, L / 3.6, W.BLUE if (n + b) % 3 else W.TEAMS[n % 3], normal=W.unit(d - go * 0.4), taper=lambda s: 1.2 - 0.85 * s)
        if n % 11 == 4:
            w.part = "bud"
            H = tall * 1.15 + 40
            top = d * (ground + H) + go * H * 0.22
            w.rod([d * ground - side * 26, d * (ground + H * 0.5) - side * 15 + go * H * 0.05, top], 5, 5, 16, W.TEAMS[n % 3])
            for row, (y, r, m) in enumerate(((6, 9, 6), (15, 13, 8), (26, 11, 8), (37, 6, 5))):
                for k in range(m):
                    a = (k + 0.5 * (row % 2)) * math.tau / m
                    o = side * math.cos(a) + go * math.sin(a)
                    w.plate(top + d * y + o * r, W.unit(o + d * 0.2 * (row - 1)), W.unit(d + o * (0.4 - 0.25 * row)), (r * 0.62, 2.2, 12), W.BLUE if row == 3 else W.TEAMS[(n + 1) % 3])


def drifters(w, rng):
    """Seeds the stream has lost, at every height, all leaning down the wind."""
    room = D.Room(w)
    n = 0
    for _ in range(420):
        d = W.unit(rng.normal(size=3))
        size = 0.45 + 0.65 * rng.random() ** 2
        p = d * rng.uniform(540, 1110)
        if room.free(p, 58 * size + 16):
            seed(w, p, W.unit(WIND(d) + 0.35 * d * math.sin(n)), W.TEAMS[n % 3], size)
            room.see()
            n += 1
        if n == 62:
            break


def build(w):
    for k, d in enumerate(ROUND):
        stem(w, d, W.TEAMS[k % 3], k * 1.3)
        w.sow(d * HEAD, d, W.WATER)
        w.sow(d * HEAD + LEAN * 1.0, d, W.BASKET)
    for k in range(6):
        for j in range(15):
            t = 0.17 + 0.66 * j / 14
            at, nxt = stream(k, t), stream(k, t + 0.01)
            go = W.unit(nxt - at)
            u, v = W.tangent_pair(go)
            a = j * W.GOLDEN + k
            off = 62 + 26 * (j % 3)                 # an open lane down the middle, seeds round it
            seed(w, at + (u * math.cos(a) + v * math.sin(a)) * off, W.unit(go + (u * math.sin(a) + v * math.cos(a)) * 0.35),
                 W.TEAMS[(j + k) % 3], 0.8 + 0.25 * (j % 3))
    rng = np.random.default_rng(SEED)
    meadow(w, rng)
    drifters(w, rng)


SHOTS = {
    "whole": {"azimuth": 32, "elevation": 22, "radius": 1010, "distance": 0.80, "centreOrigin": True, "fov": 48},
    "head": {"pos": [1090, 330, 420], "target": [760, 0, 0], "fov": 62},
    "stream": {"pos": [760, 560, -330], "target": [330, 900, 160], "fov": 78},
    "meadow": {"pos": [420, 330, 90], "target": [240, 420, -330], "fov": 84},
}
FLORA = [
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 6, "sites": W.WATER, "scale": 5.0, "pace": 0.25},
    {"species": "Thistledown", "element": "Charge", "count": 6, "cap": 6, "sites": W.BASKET, "scale": 2.3},
    {"species": "Spire", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Rosette", "element": "Time", "count": 10, "cap": 16, "sites": W.BED, "scale": 1.2},
    {"species": "Saxifrage", "element": "Space", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.6},
    {"species": "RockJasmine", "element": "Mass", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 2.0},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Plume", "Time"), ("Wisp", "Time"), ("Weaver", "Space"), ("Glasscud", "Time"), ("Spore", "Mass"), ("Ray", "Space"))]
HIVES = [("Bee Hive", "Time")]
