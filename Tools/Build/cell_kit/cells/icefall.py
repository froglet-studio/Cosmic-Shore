"""One waterfall, frozen, that winds right round the world.

The core is half roofed with ice. Its edge is a single cliff that turns like the seam of a ball, and all along it the melt
ran over, fell to a ledge, ran over that and fell again to the glacier below, which flows away in banded ridges. Three
shafts go down through the roof, each with its own ring of ice. The line to fly is the space behind the falls: one long
gallery that never ends, with a gap between pillars wherever you want to come out.
"""
import functools
import math

import numpy as np

import detail
import land
import world as W

KEY = "icefall"
SEED = 139
NAME = "Icefall"
DESCRIPTION = "One frozen waterfall that winds right round the world. Fly the gallery behind its curtain of ice, slip out between two pillars over the banded glacier, or drop through the roof by a melt shaft."
ORIGIN = {
    "maker": "a slow flood of loose prisms that ran out over the core from one side, set, and hung from its own edge wherever it ran over",
    "today": "mass is laid where a life lays it and never runs (ECOSYSTEM 41.3.3); a hanging plant grows downward the same way",
    "needs": "loose mass that creeps toward the core along whatever stands in its way, and sets when it is still",
}
ROOF, LEDGE, GROUND = 900.0, 672.0, 446.0
STEP = 0.135                                                       # the ledge stands this far out from the roof's edge, in radians
SHAFTS = [W.unit(d) for d in ((0.25, 0.20, 1.0), (0.95, 0.10, 0.42), (-0.95, -0.12, 0.42))]
SHAFT = 0.098


def cliff(D):
    """How far under the roof each direction is, in radians: above nought is roofed. The edge is the seam of a ball,
    pulled about into bays and headlands."""
    D = np.atleast_2d(D)
    x, y, z = D.T
    f = z + 1.15 * (x * x - y * y)
    gx, gy, gz = 2.3 * x, -2.3 * y, np.ones(len(D))
    along = gx * x + gy * y + gz * z
    slope = np.sqrt(np.maximum(gx * gx + gy * gy + gz * gz - along * along, 0.12))
    return f / slope + 0.050 * land.noise(SEED, 7.0)(D) + 0.016 * land.noise(SEED + 1, 21.0)(D)


@functools.lru_cache(1)
def field():
    return cliff(land.ball()[0])


@functools.lru_cache(None)
def edge(at, spacing, r):
    """[(place, along, outward from the ice, length, how far along)] at even steps along the line `at` radians in."""
    out, far = [], 0.0
    for run in sorted(land.lines(field(), at), key=lambda q: -len(q)):
        n = round(land.span(run) * r / spacing)
        if n < 6:
            continue
        mid, go, L = land.even(run, n)
        side = np.cross(go, mid)
        if (cliff(W.unit(mid + 0.02 * side)) - cliff(W.unit(mid - 0.02 * side))).mean() > 0:
            side = -side
        for m, g, s, l in zip(mid, go, side, L):
            out.append((m, W.unit(g), W.unit(s), l * r, far))
            far += l
    return out


def owner(far, width=0.52):
    return W.TEAMS[int(far / width) % 3]


def fall(w, at, high, low, spacing, seed):
    """A curtain from the line `at`, `high` out, down to `low`: pillars where the stream was strong, icicles between."""
    thick = land.noise(seed, 1.0)
    for i, (d, go, out, L, far) in enumerate(edge(at, spacing, high)):
        wave = math.sin(far * 17.0 + seed) + 0.55 * math.sin(far * 41.0 + 2.0 * seed) + 0.5 * float(thick(np.array((far * 9.0, 0, 0))))
        own, white = owner(far), wave > 1.05
        drop = high - low
        lands = wave > 0.30
        long = drop - 12 if lands else drop * (0.16 + 0.46 * max(0.0, (wave + 1.9) / 2.2) ** 1.6)
        w.part = "lip"                                                  # the roll of ice over the edge
        for turn, (x, h) in enumerate(((-13, 6), (3, -6))):
            a = 0.45 + 0.75 * turn
            w.plate(d * (high + h) + out * x, d * math.cos(a) + out * math.sin(a), out * math.cos(a) - d * math.sin(a), (L * 0.84, 7, 20), W.BLUE if turn else own)
        w.part = "ice"
        pieces = max(1, round(long / 40))
        for p in range(pieces):
            t = (p + 0.5) / pieces
            fat = (1.0 - 0.30 * math.sin(math.pi * t) if lands else 1.05 - 0.85 * t) * (1.0 + 0.10 * math.sin(3 * i + 2 * p))
            c = d * (high - 22 - (long - 14) * t) + out * (13 + 5 * math.sin(2.1 * i) * t + (14 * t ** 4 if lands else 0))
            w.plate(c, out, c, (L * 0.80 * fat * (c @ d) / high, 13 * fat, long / pieces * 0.88),
                    W.BLUE if white or (p == pieces - 1 and not lands) else own)
        if i % 2 == 0:                                                  # a row of thin ones behind
            tall = 30 + 46 * abs(math.sin(1.7 * i))
            c = d * (high - 10 - tall / 2) - out * 24
            w.plate(c, out, c, (8, 7, tall), W.TEAMS[(W.TEAMS.index(own) + 1) % 3] if i % 4 else W.BLUE)
        if lands and i % 2:                                             # and the cone each pillar stands on
            w.part = "cone"
            c = d * (low + 15) + out * (44 + 5 * math.sin(i))
            w.plate(c, out + 0.9 * d, d - 0.7 * out, (24, 8, 36), own)
        if i % 9 == 5:
            w.sow(d * (high - 8) - out * 46, -d, W.WATER)
        if i % 13 == 7:
            w.sow(d * (low + 8) + out * 62, d, W.CLIMB if low < 500 else W.LEDGE)


def roof(w):
    """The ice sheet: bands that follow the edge, split by crevasses, and broken into leaning blocks as they near it."""
    grain, field_of = land.noise(SEED + 5, 5.0), land.noise(SEED + 11, 2.1)
    for j in range(17):
        at = 0.032 + 0.053 * j + 0.0009 * j * j
        near = max(0.0, 1 - j / 5)
        for i, (d, go, out, L, far) in enumerate(edge(round(at, 5), 46, ROOF)):
            hole = min(math.acos(float(np.clip(d @ s, -1, 1))) for s in SHAFTS)
            if hole < SHAFT + 0.022:
                continue
            split = math.sin(2.7 * i + 1.3 * j)
            lift = 42 * min(1.0, j / 9) + 13 * near * split + 10 * math.sin(9 * float(grain(d)))
            lean = W.unit(d + near * (0.16 * split * go + 0.20 * math.sin(1.9 * i + j) * out))
            block = 7 + 20 * near * abs(math.sin(1.1 * i + 2.0 * j))
            band = float(field_of(d))
            w.part = "roof"
            w.plate(d * (ROOF + lift), lean, go, (39, block, L * 0.86), W.BLUE if j % 2 or band > 0.42 else W.TEAMS[1])
            if (3 * i + 5 * j) % 23 == 0:
                w.sow(d * (ROOF + lift + block / 2 + 4), d, W.BED if j > 4 else W.BASKET)
            if (2 * i + 3 * j) % 7 == 0:                                 # what hangs from it into the hall below
                tall = 26 + 60 * abs(math.sin(0.7 * i + j)) ** 3
                w.part = "drip"
                c = d * (ROOF + lift - 18 - tall / 2)
                w.plate(c, go, c, (11, 9, tall), W.BLUE if i % 2 else W.TEAMS[(i + j) % 3])


def crowded(laid, d, row, gap):
    """True where the cliff's own bends squeeze this row against another: there the row ends, as a moraine does. Else it is laid."""
    if any(r != row and d @ e > math.cos(gap) for e, r in laid):
        return True
    laid.append((d, row))
    return False


def ledge(w):
    """The shelf halfway down, that the upper fall lands on."""
    w.part = "ledge"
    laid = []
    for j in range(4):
        for i, (d, go, out, L, far) in enumerate(edge(round(-STEP + 0.056 + 0.036 * j, 5), 34, LEDGE)):
            if crowded(laid, d, j, 21 / LEDGE):
                continue
            h = -3 + 5 * math.sin(far * 23 + j) - 3 * j
            w.plate(d * (LEDGE + h), d + 0.10 * math.sin(2 * i + j) * out, go, (21, 8, L * 0.86), owner(far + 0.09 * j) if (i + 2 * j) % 4 else W.BLUE)


def glacier(w):
    """Below the fall the ice flows away in ridges, one for every year, each a colour of its own."""
    w.part = "ridge"
    laid = []
    for j in range(16):
        at = -STEP - 0.10 - 0.082 * j
        tall = 28 * math.exp(-j / 9)
        for i, (d, go, out, L, far) in enumerate(edge(round(at, 5), 40, GROUND)):
            if crowded(laid, d, j, (24 + tall * 0.5) / GROUND):
                continue
            for m in (-1, 1):                                            # a ridge has two faces
                c = d * (GROUND + tall * 0.5) + out * m * (6 + tall * 0.30)
                w.plate(c, d * 0.62 + out * m * (tall / 26), go, (tall * 0.42 + 6, 4.5, L * 0.84), W.TEAMS[j % 3] if m > 0 or j % 2 else W.BLUE)
            if (i * 3 + j) % 29 == 0:
                w.sow(d * (GROUND + tall + 8), d, W.BED)
    w.part = "bed"                                                       # and under the roof, the scratched rock it slid over
    for j in range(9):
        for i, (d, go, out, L, far) in enumerate(edge(round(-0.02 + 0.105 * j, 5), 58, GROUND)):
            if (i + j) % 4 == 3:
                continue
            w.plate(d * (GROUND + 1 + 6 * math.sin(far * 13 + j)), d, out, (15, 5, 40), W.BLUE if (i + j) % 3 else W.TEAMS[(i // 3 + j) % 3])
            if (i * 5 + j) % 31 == 0:
                w.sow(d * (GROUND + 8), d, W.LEDGE)


def shafts(w):
    """Melt shafts: the roof's water went down these in a turning sheet."""
    for k, s in enumerate(SHAFTS):
        u, v = W.tangent_pair(s)
        own = W.TEAMS[k]
        n = 26
        top = ROOF + 40
        for i in range(n):
            a0 = math.tau * i / n
            reach = 300 + 120 * math.sin(2 * a0 + k) if i % 4 else 420
            pieces = round(reach / 38)
            for p in range(pieces):
                t = (p + 0.5) / 12
                a = a0 + 1.5 * t
                wide = ROOF * math.tan(SHAFT) * (1.0 - 0.36 * t + 0.35 * math.exp(-t / 0.05))
                at = lambda e: s * (top - 38 * (p + 0.5 + e)) + (u * math.cos(a + 0.125 * e) + v * math.sin(a + 0.125 * e)) * (wide - 3 * e)
                out = u * math.cos(a) + v * math.sin(a)
                w.part = "shaft"
                if i % 13 in (5, 6) and p > 3:                           # two doors
                    continue
                w.plate(at(0), out, at(0.5) - at(-0.5), (math.tau * wide / n * 0.80, 6, 34), W.BLUE if i % 4 == 0 or p == pieces - 1 else own)


def build(w):
    fall(w, 0.0, ROOF, LEDGE, 23, 1)
    fall(w, -STEP, LEDGE - 6, GROUND + 8, 23, 2)
    ledge(w)
    land.first(w, "lip", "ice", "cone")
    shafts(w)
    roof(w)
    glacier(w)
    ice, sheet, ground = W.TEAMS                                            # what falls, what it falls from, and what it falls on
    detail.paint(w, ice=ice, lip=ice, cone=ice, drip=ice, roof=sheet, ridge=ground, bed=ground, ledge=ground, shaft=ground)


def view(far, x, h, far2, x2, h2, fov=82):
    """Stand `far` along the cliff, x out from it, h from the middle, and look at such another place."""
    P = edge(0.0, 23, ROOF)
    spot = lambda f, x, h: W.unit(P[int(f * len(P)) % len(P)][0] + P[int(f * len(P)) % len(P)][2] * x / ROOF) * h
    a = spot(far, x, h)
    return {"pos": a.tolist(), "target": spot(far2, x2, h2).tolist(), "fov": fov, "up": W.unit(a).tolist()}


SHOTS = {
    "whole": {"azimuth": 180, "elevation": 25, "radius": 1000, "distance": 1.08, "centreOrigin": True, "fov": 48},
    "falls": view(0.10, 420, 760, 0.16, 0, 720, 84),
    "behind": view(0.30, -70, 800, 0.35, -40, 760, 92),
    "lower": view(0.55, 330, 560, 0.60, 90, 600, 84),
    "shaft": {"pos": (SHAFTS[0] * 985).tolist(), "target": (SHAFTS[0] * 450).tolist(), "fov": 88, "up": [0, 1, 0]},
}
PARTS = {"nucleus": "Onthecountofthree", "membrane": "Biggestsnowman", "cytoplasm": ("Thaw", "fountain"), "sky": "Whatisleft"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 0.8},
    {"species": "GlacierMouse", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.4},
    {"species": "Saxifrage", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 2.0},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.5},
    {"species": "ReindeerLichen", "element": "Space", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.0},
    {"species": "Conifer", "element": "Space", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Space"), ("Swift", "Time"), ("Silkmoth", "Space"), ("Glasscud", "Mass"), ("Copepod", "Charge"), ("Beetle", "Time"))]
HIVES = []
