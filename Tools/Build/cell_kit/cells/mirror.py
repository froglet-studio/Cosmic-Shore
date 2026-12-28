"""A salt plain under a finger of still water: whatever stands on it hangs under it too, so every arch is a circle and every hill a gem.

The plain is a thin net of salt ridges halfway out, open enough to fly through anywhere. Everything is laid once, above, and laid
again below by `both`, in the next team's colour. Rainbows close into rings, salt heaps into spindles, cloud towers into hourglasses.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "mirror"
SEED = 251
NAME = "Mirror Flat"
DESCRIPTION = "A salt plain under still water, where everything above hangs below in another colour. Fly a rainbow all the way round, down through the plain and up again on the far side."
ORIGIN = {
    "maker": "a skin of still water that copied every prism that settled above it",
    "today": "mass is never copied, and nothing in a cell tells one side of a surface from the other (ECOSYSTEM 41.3.3)",
    "needs": "a surface that answers a prism laid on one side with one laid on the other",
}
FLAT, SQUEEZE = 770.0, 0.84                                     # how far out the plain lies, and how much shorter the lower world is
OTHER = {W.JADE: W.RUBY, W.RUBY: W.GOLD, W.GOLD: W.JADE, W.BLUE: W.BLUE}


def both(w, at, normal, along, size, dom):
    """One prism above the plain, and its reflection under it."""
    w.plate(at, normal, along, size, dom)
    r = np.linalg.norm(at)
    d = at / r
    flip = lambda v: v - 2 * d * (v @ d)
    w.plate(d * (FLAT - (r - FLAT) * SQUEEZE), flip(np.asarray(normal)), flip(np.asarray(along)), size, OTHER[dom])


def strand(w, points, width, thick, step, dom, normal, taper=None):
    p = W.resample(points, step)
    n = len(p) - 1
    for k in range(n):
        c, go = (p[k] + p[k + 1]) / 2, p[k + 1] - p[k]
        s = taper((k + 0.5) / n) if taper else 1
        both(w, c, normal(c), go, (width * s, thick, np.linalg.norm(go) * 0.87), dom(k, n) if callable(dom) else dom)


def local(d, x, y, up):
    """x and y units along the plain from d, `up` units over it."""
    u, v = W.tangent_pair(d)
    return W.unit(d + (u * x + v * y) / FLAT) * (FLAT + up)


def salt(w):
    """The ridges: every edge between two cells of the plain once, heavier where three meet."""
    from scipy.spatial import SphericalVoronoi
    seeds = detail.scatter(np.random.default_rng(SEED), 150, 0.225)
    net = SphericalVoronoi(seeds)
    net.sort_vertices_of_regions()
    edges = {tuple(sorted((r[i], r[i - 1]))) for r in net.regions for i in range(len(r))}
    big = W.fibonacci(9)
    w.part = "salt"
    for x, y in sorted(edges):
        a, b = net.vertices[x], net.vertices[y]
        long = np.linalg.norm(b - a) * FLAT
        if long < 24:
            continue
        n = max(1, round(long / 40))
        own = int((big @ W.unit(a + b)).argmax())
        for j in range(n):
            t = (j + 0.5) / n
            c = W.unit(a * (1 - t) + b * t)
            w.plate(c * FLAT, c, b - a, (17 + 9 * abs(2 * t - 1), 15, long / n * 0.86), W.BLUE if own % 2 else W.TEAMS[(own // 2) % 3])


BOWS = [(W.unit(np.array(d, float)), a, r) for d, a, r in (
    ((0.3, 1, 0.25), 0.4, 300), ((1, -0.2, 0.3), 1.5, 260), ((-0.5, 0.1, 1), 2.4, 300), ((-0.9, 0.2, -0.5), 0.9, 250), ((0.35, 0.05, -1), 2.0, 290), ((0.1, -1, 0.1), 0.2, 300))]


def bows(w):
    """Five bands of a rainbow each, from foot to foot above; the reflection closes the ring."""
    w.part = "bow"
    for k, (d, a, r) in enumerate(BOWS):
        for band in range(5):
            q = r - band * 21
            pts = [local(d, q * math.cos(t) * math.cos(a), q * math.cos(t) * math.sin(a), 8 + q * math.sin(t)) for t in np.linspace(0, math.pi, 50)]
            strand(w, pts, 19, 6, 41, W.BLUE if band == 2 else W.TEAMS[(k + (band > 2)) % 3], lambda c, d=d: c - d * FLAT * 0.97)


def heaps(w, spots):
    """Raked salt: cones wound from one long ridge, in lines, as they are left to dry."""
    w.part = "heap"
    for i, d in enumerate(spots):
        r0, tall = 46 + 10 * (i % 3), 74 + 24 * (i % 4)
        turns = 5
        pts = [local(d, r0 * (1 - t) * math.cos(turns * math.tau * t + i), r0 * (1 - t) * math.sin(turns * math.tau * t + i), 14 + tall * t) for t in np.linspace(0, 0.93, 140)]
        axis = d
        strand(w, pts, tall / turns * 0.92, 6, 25, lambda k, n, i=i: W.BLUE if k % 6 == 0 else W.TEAMS[i % 3], lambda c, axis=axis: W.unit(c - axis * (c @ axis) + axis * 0.5 * 30))
        w.sow(local(d, r0 + 22, 0, 8), d, W.BED)


def spires(w, spots):
    """Tufa: crooked towers of knuckles, and a cap of thin salt shelves on each."""
    w.part = "spire"
    for i, d in enumerate(spots):
        tall = 190 + 45 * (i % 4)
        own = W.TEAMS[(i + 1) % 3]
        levels = round(tall / 21)
        for q in range(levels):
            z = (q + 0.5) / levels
            r = (34 - 17 * z) * (1 + 0.28 * math.sin(2.7 * q + i))
            x, y = 15 * math.sin(3.1 * z + i), 15 * math.cos(2.6 * z + 2 * i)
            n = max(5, round(math.tau * r / 25))
            for j in range(n):
                a = math.tau * (j + 0.5 * (q % 2)) / n
                c, e = local(d, x + r * math.cos(a), y + r * math.sin(a), 14 + z * tall), local(d, x, y, 14 + z * tall)
                both(w, c, c - e, np.cross(d, c - e), (tall / levels * 0.86, 7, math.tau * r / n * 0.84), W.BLUE if (q + i) % 5 == 4 else own)
        for shelf in range(2):
            r = 46 - 14 * shelf
            for j in range(9):
                a = math.tau * (j + 0.5 * shelf) / 9
                c, e = local(d, r * math.cos(a), r * math.sin(a), 26 + tall + 15 * shelf), local(d, 0, 0, 26 + tall + 15 * shelf)
                both(w, c, d, np.cross(d, c - e), (26, 5, math.tau * r / 9 * 0.85), W.TEAMS[(i + 2) % 3] if shelf else W.BLUE)
        w.sow(local(d, 0, 0, 52 + tall), d, W.LEDGE)
        w.sow(local(d, 0, 0, -(52 + tall) * SQUEEZE), -d, W.CLIMB)


def clouds(w, spots):
    """Lens clouds, plate over plate, each plate a few rings wide."""
    w.part = "cloud"
    for i, d in enumerate(spots):
        for plate in range(4):
            big = (104, 88, 64, 38)[plate]
            high = 215 + 34 * plate + 16 * (i % 3)
            x = 14 * plate * math.cos(i)
            y = 14 * plate * math.sin(i)
            for ring in range(3 if plate < 2 else 2):
                r = big - 25 * ring
                if r < 12:
                    continue
                n = max(6, round(math.tau * r / 40))
                for j in range(n):
                    a = math.tau * (j + 0.5 * ring) / n
                    c, e = local(d, x + r * math.cos(a), y + r * math.sin(a), high + 7 * ring), local(d, x, y, high + 7 * ring)
                    both(w, c, d + 0.3 * W.unit(c - e) * (ring == 0), np.cross(d, c - e), (21, 6, math.tau * r / n * 0.84), W.BLUE if ring == 1 else W.TEAMS[(i + plate // 2) % 3])
        w.sow(local(d, 0, 0, 200), -d, W.BASKET)


def flocks(w, spots):
    """Birds in a wedge, and the same wedge under the water."""
    w.part = "bird"
    for i, d in enumerate(spots):
        a, high = 1.7 * i, 105 + 40 * (i % 4)
        fx, fy = math.cos(a), math.sin(a)
        for j in range(-6, 7):
            back, side = -abs(j) * 23, j * 19
            x, y = fx * back - fy * side, fy * back + fx * side
            flap = 0.45 * math.sin(1.3 * j + i)
            for s in (-1, 1):
                c = local(d, x - fy * s * 7, y + fx * s * 7, high + 6 * abs(flap))
                out = local(d, x - fy * s * 20, y + fx * s * 20, high + 20 * flap) - c
                both(w, c, np.cross(out, local(d, fx, fy, high) - local(d, 0, 0, high)), out, (7, 4, 13), W.TEAMS[i % 3] if j % 3 else W.BLUE)


def rings(w, spots):
    """Ripples on the water round whatever stands in it."""
    w.part = "ripple"
    for i, d in enumerate(spots):
        for q in range(3):
            r = 82 + 27 * q
            n = round(math.tau * r / 38)
            for j in range(n):
                if (j + 2 * q + i) % 9 > 6 - q:
                    continue
                a = math.tau * j / n
                c = local(d, r * math.cos(a), r * math.sin(a), 0)
                w.plate(c, c, local(d, r * math.cos(a + 0.1), r * math.sin(a + 0.1), 0) - c, (9, 5, math.tau * r / n * 0.84), W.BLUE if q % 2 else W.TEAMS[(i + q) % 3])


def deep(w):
    """The core: brine drying in long curved lines, each one shore inside the last."""
    n1, n2 = land.noise(SEED + 3, 3.2), land.noise(SEED + 4, 7.0)
    V, _F = land.ball(6)
    h = n1(V) + 0.25 * n2(V)
    w.part = "shore"
    for q, level in enumerate(np.linspace(-1.9, 1.9, 13)):
        for run in land.lines(h, level):
            long = land.span(run)
            if long < 0.3:
                continue
            C, G, L = land.even(run, max(5, round(long * 440 / 38)))
            for j, (c, g, l) in enumerate(zip(C, G, L)):
                w.plate(c * 440, c, g, (24 if q % 2 else 14, 5, l * 440 * 0.86), W.BLUE if q % 3 == 1 else W.TEAMS[(q // 3) % 3])


def build(w):
    rng = np.random.default_rng(SEED + 7)
    under = [d for d, _a, _r in BOWS]
    clear = lambda gap: (lambda d: all(d @ e < math.cos(gap) for e in under))
    places = detail.scatter(rng, 60, 0.30, clear(0.12))
    bows(w)
    spires(w, places[:11])
    heaps(w, places[11:35])
    rings(w, places[:11])
    salt(w)
    high = detail.scatter(rng, 11, 0.62, lambda d: all(d @ e < math.cos(0.17) for e in places[:11]) and clear(0.42)(d))
    clouds(w, high)
    flocks(w, detail.scatter(rng, 14, 0.5, clear(0.3)))
    deep(w)
    water, sky, land_ = W.TEAMS                                             # a kind of thing has one colour above the plain and one below
    over = lambda up, down: (lambda c, _i: up if np.linalg.norm(c) > FLAT else down)
    detail.paint(w, salt=water, ripple=water, shore=water, cloud=over(sky, water), bird=over(sky, water), spire=over(land_, sky), heap=over(land_, sky))


def seen(k, x, y, up, x2, y2, up2, fov=84):
    d = BOWS[k][0]
    p = local(d, x, y, up)
    return {"pos": p.tolist(), "target": local(d, x2, y2, up2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 35, "elevation": 28, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "bow": seen(0, 330, -420, 30, 0, 0, 20, 88),
    "plain": seen(2, -520, 120, 60, 0, 0, 40, 88),
    "under": seen(4, 420, 260, -90, 0, 0, -60, 88),
    "through": seen(5, 60, 90, 300, 0, 0, -200, 92),
}
PARTS = {"nucleus": "Neutralexpression", "membrane": "Doublewindsor", "cytoplasm": ("Salt", "layers"), "sky": "Waders"}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.6},
    {"species": "Spire", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.45},
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Snowflake", "element": "Space", "count": 8, "cap": 11, "sites": W.BASKET, "scale": 0.5},
    {"species": "CenturyPlant", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Tern", "Time"), ("Swift", "Charge"), ("Ray", "Mass"), ("Dragonfly", "Space"), ("Glasscud", "Mass"), ("Salp", "Space"))]
HIVES = []
