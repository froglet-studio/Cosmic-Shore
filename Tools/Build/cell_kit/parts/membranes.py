"""The membranes: the wall of the cell, drawn as many copies of one small solid. Each function returns
(piece, at, R, size, turn): the piece's triangles in its own space, in world units; where each copy stands (n, 3), about
1,200 from the centre; its rotation (n, 3, 3); its size (n, 3); and turn(phase) -> (n, 3) rotation vectors in radians that
loop as phase goes 0..1, or None for the shared slow breath. A piece's local z looks out of the cell and y lies on the
wall. The wall has no collider and its radius, 1,200, is a rule of the game: only its look is made here."""
from __future__ import annotations

import heapq
import math

import numpy as np

import world as W
from . import mesh as M

RADIUS = 1200.0


def seated(d, along=None):
    """Frames for pieces at directions d: z out of the cell, y along `along` (n, 3), or any way on the wall."""
    z = W.unit(d)
    if along is None:
        along = np.where(np.abs(z[:, 1:2]) < 0.9, [[0.0, 1, 0]], [[1.0, 0, 0]])
    y = W.unit(along - z * (along * z).sum(1, keepdims=True))
    return np.stack([np.cross(y, z), y, z], 2)


def spun(R, a):
    """Each frame turned about its own z by its own angle."""
    c, s = np.cos(a), np.sin(a)
    o, i = np.zeros(len(a)), np.ones(len(a))
    return R @ np.stack([np.stack([c, -s, o], 1), np.stack([s, c, o], 1), np.stack([o, o, i], 1)], 1)


def ones(n):
    return np.ones((n, 3))


def thicket(d, seed):
    """A slow swell over the ball, about -1 to 1: where a wall is thick and where it opens."""
    rng = np.random.default_rng(seed)
    return sum(np.sin(d @ k + p) for k, p in zip(W.unit(rng.normal(size=(5, 3))) * 5.5, rng.uniform(0, 6.28, 5))) / 1.6


def honeycomb():
    """Open six-sided cells, wall to wall, twelve of them five-sided as any ball of hexagons must have."""
    v, t = M.icosphere(3)
    nb = M.neighbours(t, len(v))
    near = np.array([np.linalg.norm(v[x] - v[i], axis=1).mean() for i, x in enumerate(nb)])
    R = seated(v, np.array([v[x[0]] - v[i] for i, x in enumerate(nb)]))
    k = math.pi / 6
    ring = lambda r, z: M.loop(6, r, turn=0) @ np.eye(3) + np.array([0, 0, z])
    rings = [ring(1.0, 0.0), ring(0.93, 0.22), ring(0.80, 0.0), ring(0.86, -0.34)]
    piece = M.skin(rings[::-1], closed=True)
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    size = near * RADIUS / 2 / math.cos(k) * 0.965
    return piece * 100, v * RADIUS, R, np.repeat(size[:, None] / 100, 3, 1), None


def scales():
    """Overlapping scales in twelve rosettes, each opening from its own centre until it meets its neighbours', and shed in places."""
    d = W.fibonacci(1500)
    d = d[thicket(d, 3) > -0.35]                               # bare sky where the scales have come away
    c = M.icosphere(0)[0]
    home = c[(d @ c.T).argmax(1)]
    away = d - home * (d * home).sum(1, keepdims=True)
    lone = np.linalg.norm(away, axis=1) < 1e-6
    away[lone] = seated(d[lone])[:, :, 1]
    R = seated(d, away)
    tilt = math.radians(30)                                    # the free edge lifts off the wall, into the cell
    R = R @ np.array([[1, 0, 0], [0, math.cos(tilt), math.sin(tilt)], [0, -math.sin(tilt), math.cos(tilt)]])

    def scale(s, q):                                           # a shield: broad shoulders, one blunt point, a keel
        w = 62 * (1 - 0.92 * s ** 3.2) * (0.62 + 0.38 * math.sin(math.pi * min(1, 0.25 + s)))
        return [q * w, -62 + 148 * s, -15 * (1 - abs(q)) * (1 - 0.4 * s)]
    piece = M.sheet(scale, (0, 0.35, 0.7, 0.9, 1.0), (-1, 0, 1), 7)
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    centre = np.arccos(np.clip((d * home).sum(1), -1, 1))

    def turn(phase):                                           # a breath that runs outward from every rosette's heart
        return np.outer(0.13 * np.sin(2 * math.pi * phase - centre * 7), [1, 0, 0])
    return piece, d * RADIUS, R, np.repeat((0.42 + 0.44 * np.minimum(1, centre / 0.5))[:, None], 3, 1), turn


def wicker():
    """Cane woven three ways, over and under, each strand running right round the cell."""
    v, t = M.icosphere(2)
    mid = lambda a, b: W.unit(v[a] + v[b])
    at, R, size = [], [], []
    for a, b, c in t:
        m = [mid(a, b), mid(b, c), mid(c, a)]
        for i in range(3):
            p, q = m[i] * (RADIUS + 9), m[(i + 1) % 3] * (RADIUS - 9)   # over where it starts, under where it ends
            y = q - p
            n = np.linalg.norm(y)
            z = W.unit(W.unit(p + q) - y / n * (W.unit(p + q) @ (y / n)))
            at.append((p + q) / 2)
            R.append(np.column_stack([np.cross(y / n, z), y / n, z]))
            size.append([1, n * 1.10 / 200, 1])
    along = np.linspace(-100, 100, 5)
    piece = M.tube([(0, y, 5 * (1 - (y / 100) ** 2)) for y in along], 34, 13, up=(0, 0, 1), sides=6, turn=0)
    return piece, np.array(at), np.array(R), np.array(size), lambda phase: np.zeros((len(at), 3))


def ripples():
    """Wind ripples: long low crests that keep their distance, fork where they must, and never agree on a direction."""
    v, t, u = M.fingerprint(5, 11, 4, steps=500)
    at, out, along, size = [], [], [], []
    for line in M.contour(v, t, u, 0.0):
        p = W.resample(line * RADIUS, 62)
        if len(p) < 3:
            continue
        for a, b in zip(p, p[1:]):
            at.append((a + b) / 2)
            along.append(b - a)
            size.append([1, np.linalg.norm(b - a) / 62, 1])
    at = W.unit(np.array(at))
    crest = [(-30, 9), (8, -17), (22, 9)]                      # a long back, a sharp crest, a steep face
    rings = [np.array([[x * f, y, z * f + 9 * (1 - f)] for x, z in crest]) for y, f in ((-37, 0.86), (-24, 1), (24, 1), (37, 0.86))]
    piece = M.skin(rings)
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    R = seated(at, np.array(along))
    wind = W.unit(np.array([0.5, 0.31, 0.81]))

    def turn(phase):
        return np.outer(0.10 * np.sin(2 * math.pi * phase - (at @ wind) * 9), [0, 1, 0])
    return piece, at * RADIUS, R, np.array(size), turn


def canopy():
    """Leaves with light between them: sprays of seven, no two turned alike, stirring in gusts that cross the cell."""
    d = M.relaxed(980, 8, rounds=8, jitter=0.9)
    rng = np.random.default_rng(8)
    d = d[thicket(d, 8) + 0.25 * rng.normal(size=len(d)) > -0.2]          # boughs, and clearings the sky shows through

    def leaf(length, width):
        f = lambda s, q: [q * width / 2 * math.sin(math.pi * (0.04 + 0.92 * s)) ** 0.8, s * length, -9 * abs(q) + 10 * s * s]
        x = M.sheet(f, (0, 0.3, 0.65, 1.0), (-1, 0, 1), 2.4)
        return x if M.volume(x) > 0 else x[:, ::-1]
    out = [M.strut((0, -58, 0), (0, 44, 0), 4, up=(0, 0, 1), sides=3)]
    for y, a, size in ((44, 0, 1.0), (22, 52, 0.95), (22, -52, 0.95), (-6, 62, 0.86), (-6, -62, 0.86), (-32, 72, 0.7), (-32, -72, 0.7)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(M.place(leaf(62 * size, 34 * size), np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]), (0, y, 0)))
    piece = M.join(*out)
    R = spun(seated(d), rng.uniform(0, 2 * math.pi, len(d)))
    size = np.repeat(rng.uniform(0.62, 1.25, (len(d), 1)), 3, 1)
    gust, own = np.array([0.8, 0.36, -0.48]), rng.uniform(0, 1, len(d)) * 0.9

    def turn(phase):
        a = 2 * math.pi * phase - (d @ gust) * 6 + own
        return np.column_stack([0.24 * np.sin(a), 0.16 * np.sin(2 * a + 1), 0.05 * np.sin(a + 2)])
    return piece, d * (RADIUS + rng.uniform(-14, 26, (len(d), 1))), R, size, turn


def fangs():
    """A cave's ceiling on every side: crystal teeth in clusters, all pointing in."""
    rng = np.random.default_rng(3)
    d = M.relaxed(1250, 13, rounds=5, jitter=0.8)
    heart = M.relaxed(46, 6)
    near = np.sort(np.linalg.norm(d[:, None] - heart[None], axis=2), axis=1)[:, 0]
    long_ = np.exp(-(near / 0.19) ** 2)
    size = 0.24 + 1.9 * long_ * rng.uniform(0.5, 1.0, len(d)) + 0.12 * rng.random(len(d))    # bare sky between clusters
    lean = rng.normal(size=(len(d), 3)) * 0.13
    R = spun(seated(W.unit(d + lean)), rng.uniform(0, 6.28, len(d)))
    piece = M.spike((0, 0, 48), (0, 0, -100), 27, sides=6, shoulder=0.52)
    wide = 0.60 + 0.42 * size
    return piece, d * (RADIUS + 30 * size[:, None]), R, np.column_stack([wide, wide, size]), lambda phase: np.zeros((len(d), 3))


def foam():
    """Bubbles of every size, each touching the next."""
    rng = np.random.default_rng(17)
    at, r = np.zeros((0, 3)), np.zeros(0)
    for size, tries in ((0.150, 900), (0.105, 1500), (0.072, 3000), (0.047, 6000), (0.031, 9000)):
        for d in W.unit(rng.normal(size=(tries, 3))):
            gap = np.arccos(np.clip(at @ d, -1, 1)) - r if len(at) else np.array([9.0])
            room = gap.min()
            if room >= size:
                at, r = np.vstack([at, d]), np.append(r, min(room, size * 1.35))
    piece = M.tube([(100 * math.cos(a), 100 * math.sin(a), 0) for a in np.arange(14) * 2 * math.pi / 14], 9, 15,
                   up=(0, 0, 1), sides=4, closed=True)
    n = len(at)
    s = np.tan(r) * RADIUS / 100
    own = rng.uniform(0, 1, n)
    R = seated(at)

    def turn(phase):
        a = 2 * math.pi * (phase + own)
        return 0.16 * np.column_stack([np.sin(a), np.cos(a), np.zeros(n)])
    return piece, at * RADIUS * np.cos(r)[:, None] ** 0.5, R, np.column_stack([s, s, 0.45 + 0.55 * s]), turn


def edges_of(points, tris, coarse):
    """A Voronoi net's bars with a rank: 1 where the bar parts two of the coarse regions, else 0."""
    corners, e = M.dual(tris, points)
    region = (points @ coarse.T).argmax(1)
    return corners, [(i, j, int(region[p] != region[q])) for i, j, p, q in e]


def bars(ends, width, depth):
    """Pieces of one bar stretched between pairs of points; ends (n, 2, 3), width and depth arrays."""
    y = ends[:, 1] - ends[:, 0]
    n = np.linalg.norm(y, axis=1)
    c = ends.mean(1)
    return c, seated(c, y), np.column_stack([width, n / 100, depth])


GEM = M.skin([M.loop(4, r)[:, [0, 2, 1]][::-1] + np.array([0, y, 0]) for y, r in ((-50, 0.30), (-36, 0.5), (36, 0.5), (50, 0.30))])
GEM = GEM if M.volume(GEM) > 0 else GEM[:, ::-1]


def veins():
    """A dragonfly's wing: a few strong veins round fields of fine ones."""
    p = M.relaxed(620, 31, rounds=9, jitter=0.9)
    corners, e = edges_of(p, M.hull(p), M.relaxed(34, 4, jitter=0.9))
    ends = np.array([(corners[i], corners[j]) for i, j, _k in e]) * RADIUS
    strong = np.array([k for _i, _j, k in e], float)
    long_ = np.linalg.norm(ends[:, 1] - ends[:, 0], axis=1) > 6
    ends, strong = ends[long_], strong[long_]
    at, R, size = bars(ends, 5.5 + 17 * strong, 9 + 26 * strong)
    return GEM, at, R, size, lambda phase: np.zeros((len(at), 3))


def cilia():
    """A coat of hairs that beats: waves of lean run through it from one side of the cell to the other."""
    d = W.fibonacci(2400)
    piece = M.tube([(0, 0, 40), (0, 0, -12), (0, 6, -62), (0, 20, -112)], 11, 11, up=(0, 1, 0), sides=3, taper=lambda t: 1.15 - 0.95 * t)
    wind = np.array([0.36, 0.48, 0.80])
    R = seated(d, np.broadcast_to(wind, d.shape) + 1e-3)

    def turn(phase):
        a = 2 * math.pi * phase - (d @ wind) * 13
        return np.column_stack([0.42 * np.sin(a) + 0.16 * np.sin(2 * a), 0.16 * np.cos(a), np.zeros(len(d))])
    return piece, d * (RADIUS + 12), R, ones(len(d)), turn


def tree(p, seeds, seed, stray=1.6):
    """Shortest wandering ways over a point set from a few starts: (parent of each point, the load each carries)."""
    n = len(p)
    nb = M.neighbours(M.hull(p), n)
    rng = np.random.default_rng(seed)
    far, came = np.full(n, np.inf), np.full(n, -1)
    heap = [(0.0, s) for s in seeds]
    far[seeds] = 0
    order = []
    done = np.zeros(n, bool)
    while heap:
        x, i = heapq.heappop(heap)
        if done[i]:
            continue
        done[i] = True
        order.append(i)
        for j in nb[i]:
            y = x + np.linalg.norm(p[i] - p[j]) ** stray * rng.uniform(0.6, 1.4)
            if y < far[j]:
                far[j], came[j] = y, i
                heapq.heappush(heap, (y, j))
    load = np.ones(n)
    for i in order[::-1]:
        if came[i] >= 0:
            load[came[i]] += load[i]
    return came, load


def roots():
    """Roots, or a river seen from above: twelve trunks that fork and fork until the whole wall is held."""
    p = M.relaxed(1900, 9, rounds=5, jitter=1.0)
    came, load = tree(p, [int((p @ c).argmax()) for c in M.icosphere(0)[0]], 9)
    kids = np.flatnonzero(came >= 0)
    ends = np.stack([p[came[kids]], p[kids]], 1) * RADIUS
    w = 5.0 * load[kids] ** 0.43
    ends += W.unit(ends) * (-0.35 * w)[:, None, None]          # a thick root stands further in
    at, R, size = bars(ends, w, w * 1.1)
    size[:, 1] *= 1.12
    return GEM, at, R, size, lambda phase: np.zeros((len(at), 3))


def current(d, seed):
    """A current over the ball that neither gathers nor thins: the swell of `thicket`, turned a quarter."""
    e = 1e-3
    slope = np.column_stack([(thicket(W.unit(d + e * a), seed) - thicket(W.unit(d - e * a), seed)) / (2 * e) for a in np.eye(3)])
    return np.cross(d, slope)


def columns():
    """Basalt: six-sided columns shoulder to shoulder, broken off at steps, with the sky where a face has fallen."""
    v, t = M.icosphere(4)
    nb = M.neighbours(t, len(v))
    near = np.array([np.linalg.norm(v[x] - v[i], axis=1).mean() for i, x in enumerate(nb)])
    R = seated(v, np.array([v[x[0]] - v[i] for i, x in enumerate(nb)]))
    rng = np.random.default_rng(6)
    tall = thicket(v, 6) + 0.10 * rng.normal(size=len(v))
    keep = tall > 0.14
    step = np.round(tall * 5) / 5                     # they break at the same joints
    ring = lambda r, z: M.loop(6, r) + np.array([0, 0, z])
    piece = M.skin([ring(0.80, -1.0), ring(1.0, -0.94), ring(1.0, 0.0)])
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    wide = near * RADIUS / 2 / math.cos(math.pi / 6) * 0.93
    long_ = 24 + 125 * np.clip(step, 0, 1.0) + 7 * rng.random(len(v))
    size = np.column_stack([wide, wide, long_])
    return piece, (v * (RADIUS + 22))[keep], R[keep], size[keep], lambda phase: np.zeros((int(keep.sum()), 3))


def strata():
    """A canyon's walls all round: ledge under ledge, each following the one above it and standing further in."""
    v, t, u = M.fingerprint(5, 3.1, 12, steps=420)
    levels = np.linspace(-0.12, 0.86, 8)
    at, along, size, rise = [], [], [], []
    for k, level in enumerate(levels):
        for line in M.contour(v, t, u, level):
            p = W.resample(line * RADIUS, 74)
            if len(p) < 4:
                continue
            for a, b in zip(p, p[1:]):
                at.append((a + b) / 2)
                along.append(b - a)
                size.append([1.0 + 0.55 * (k % 3 == 0), np.linalg.norm(b - a) / 74, 0.8 + 0.5 * (k % 2)])
                rise.append(16 * k)
    ledge = [(-9, 10), (-9, -4), (3, -12), (13, -9), (13, 10)]
    piece = M.skin([np.array([[x, y, z] for x, z in ledge]) for y in (-39, 39)])
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    d = W.unit(np.array(at))
    return piece, d * (RADIUS + 60 - np.array(rise))[:, None], seated(d, np.array(along)), np.array(size), lambda phase: np.zeros((len(d), 3))


def shoal():
    """A shoal that goes round the whole cell: thousands of small fish on one current, and turns that flash through it."""
    d = M.relaxed(3000, 15, rounds=3, jitter=1.0)
    rng = np.random.default_rng(15)
    d = d[thicket(d, 15) + 0.22 * rng.normal(size=len(d)) > -0.05]
    n = len(d)
    girth = lambda y: (3 + 15 * math.sin(math.pi * min(1, (y + 40) / 84)) ** 0.8)
    rings = [np.array([[0, y, -girth(y)], [-0.45 * girth(y), y, 0], [0, y, 0.85 * girth(y)], [0.45 * girth(y), y, 0]]) for y in (-34, -8, 20, 40)]
    body = M.skin(rings)
    body = body if M.volume(body) > 0 else body[:, ::-1]
    tail = M.skin([np.array([[x * w, y, z] for x, z in ((0, -h), (-1, 0), (0, h), (1, 0))]) for y, h, w in ((-56, 17, 0.8), (-31, 3, 1.6))])
    tail = tail if M.volume(tail) > 0 else tail[:, ::-1]
    R = seated(d, current(d, 15) + 0.05 * rng.normal(size=(n, 3)))
    size = np.repeat(rng.uniform(0.55, 1.0, (n, 1)), 3, 1)
    own = rng.uniform(0, 0.8, n)
    way = W.unit(np.array([0.3, -0.8, 0.52]))

    def turn(phase):                                           # each beats its tail; a roll crosses the shoal
        a = 2 * math.pi * phase - (d @ way) * 5
        return np.column_stack([np.zeros(n), 0.95 * np.maximum(0, np.sin(a)) ** 3, 0.13 * np.sin(2 * math.pi * 4 * phase + own * 8)])
    return M.join(body, tail), d * (RADIUS + rng.uniform(-45, 45, (n, 1))), R, size, turn


def kelp():
    """Kelp laid over by a current: long stalks, a float and two blades at every joint, all swaying down their length."""
    step = 92.0
    starts = M.relaxed(150, 23, rounds=8, jitter=0.9)
    at, along, reach, stalk = [], [], [], []
    for k, p in enumerate(starts):
        q, line = p.copy(), [p]
        for _ in range(9):
            q = W.unit(q + W.unit(current(q[None], 23)[0]) * step / RADIUS)
            line.append(q)
        for j, (a, b) in enumerate(zip(line, line[1:])):
            at.append((a + b) / 2)
            along.append(b - a)
            reach.append(1.12 - 0.075 * j)
            stalk.append(k * 1.7 - j * 0.55)
    blade = lambda side: M.sheet(lambda s, q: [side * (6 + 60 * s) + q * 4 * s, 18 + 92 * s + q * 15 * math.sin(math.pi * (0.08 + 0.88 * s)),
                                               -10 * s * s - 3 * abs(q)], (0, 0.35, 0.7, 1), (-1, 0, 1), 3.0)
    blades = [b if M.volume(b) > 0 else b[:, ::-1] for b in (blade(1), blade(-1))]
    ball = M.icosphere(0)[0][M.icosphere(0)[1]] * 8.5 + np.array([0, 16, -5])
    piece = M.join(M.strut((0, -50, 0), (0, 50, 0), 6, sides=3, up=(0, 0, 1)), ball, *blades)
    d = W.unit(np.array(at))
    stalk = np.array(stalk)

    def turn(phase):
        a = 2 * math.pi * phase + stalk
        return np.column_stack([0.10 * np.sin(a), 0.26 * np.sin(a + 1), 0.11 * np.sin(a)])
    r = np.array(reach)[:, None]
    return piece, d * RADIUS, seated(d, np.array(along)), np.hstack([r, np.ones_like(r), r]), turn


def mudflat():
    """A dried lake: plates that shrank apart and curled up at the rim, and holes where they have blown away."""
    d = M.relaxed(1150, 19, rounds=9, jitter=0.95)
    rng = np.random.default_rng(19)
    r = np.linalg.norm(d[:, None] - d[None], axis=2) + np.eye(len(d)) * 9
    near = np.sort(r, axis=1)[:, :5].mean(1)
    keep = thicket(d, 19) + 0.12 * rng.normal(size=len(d)) > -0.05
    k = 7
    rough = np.array([1, 0.9, 1.04, 0.95, 1.08, 0.92, 1.0])[:, None]
    ring = lambda f, z: M.loop(k, 1.0) * np.where(rough, rough, 1) * f + np.array([0, 0, z])
    piece = M.skin([ring(0.55, 0.05), ring(0.86, -0.02), ring(1.0, -0.20), ring(1.02, -0.13), ring(0.88, 0.12), ring(0.55, 0.20)][::-1])
    piece = piece if M.volume(piece) > 0 else piece[:, ::-1]
    wide = near * RADIUS * 0.58
    R = spun(seated(d + 0.05 * rng.normal(size=d.shape)), rng.uniform(0, 6.28, len(d)))
    size = np.column_stack([wide * rng.uniform(0.85, 1.1, len(d)), wide * rng.uniform(0.85, 1.1, len(d)), wide * rng.uniform(0.7, 1.5, len(d))])
    return piece, d[keep] * RADIUS, R[keep], size[keep], lambda phase: np.zeros((int(keep.sum()), 3))


def plumage():
    """The inside of a wing: feathers laid along one sweep, lifting where the air gets under them."""
    d = M.relaxed(1300, 27, rounds=8, jitter=0.7)
    rng = np.random.default_rng(27)
    d = d[thicket(d, 27) + 0.12 * rng.normal(size=len(d)) > -0.30]
    n = len(d)

    def vane(s, q):
        w = 27 * math.sin(math.pi * (0.10 + 0.84 * s)) ** 0.7
        return [q * w, -80 + 160 * s - 22 * abs(q), -6 * (1 - abs(q)) - 26 * s * s]
    piece = M.sheet(vane, (0, 0.3, 0.6, 0.85, 1), (-1, 0, 1), 2.6)
    piece = M.join(piece if M.volume(piece) > 0 else piece[:, ::-1], M.strut((0, -112, 2), (0, -70, -5), 5, sides=3, up=(0, 0, 1)))
    R = seated(d, current(d, 27) + 0.10 * rng.normal(size=(n, 3)))
    size = np.repeat(rng.uniform(0.72, 1.12, (n, 1)), 3, 1)
    way = W.unit(np.array([0.62, 0.35, -0.7]))

    def turn(phase):
        a = 2 * math.pi * phase - (d @ way) * 7
        return np.column_stack([-0.20 - 0.22 * np.maximum(0, np.sin(a)) ** 2, 0.10 * np.cos(a), np.zeros(n)])
    return piece, d * RADIUS, R, size, turn


MEMBRANES = {"Honeycomb": honeycomb, "Scales": scales, "Wicker": wicker, "Ripples": ripples, "Canopy": canopy, "Fangs": fangs,
             "Foam": foam, "Veins": veins, "Cilia": cilia, "Roots": roots, "Columns": columns, "Strata": strata,
             "Shoal": shoal, "Kelp": kelp, "Mudflat": mudflat, "Plumage": plumage}


def breath(n, d, phase, amount=0.10):
    """The shipped wall's slow unrest: each piece leans a little, near ones alike."""
    a = 2 * math.pi * phase
    return amount * np.column_stack([np.sin(a + d[:, 1] * 5 + d[:, 2] * 3), np.sin(a + d[:, 2] * 5 - d[:, 0] * 3 + 2), np.zeros(n)])


def posed(parts, phase=0.0):
    """Frames at a moment of the loop: the turn is in the piece's own space."""
    _piece, at, R, _size, turn = parts
    v = turn(phase) if turn else breath(len(at), W.unit(at), phase)
    a = np.linalg.norm(v, axis=1)
    k = v / np.where(a < 1e-9, 1, a)[:, None]
    K = np.zeros((len(v), 3, 3))
    K[:, 0, 1], K[:, 0, 2], K[:, 1, 2] = -k[:, 2], k[:, 1], -k[:, 0]
    K = K - K.transpose(0, 2, 1)
    s, c = np.sin(a)[:, None, None], (1 - np.cos(a))[:, None, None]
    return R @ (np.eye(3) + s * K + c * (K @ K))


def laid(parts, phase=0.0):
    """Every copy's triangles in the cell."""
    piece, at, _R, size, _t = parts
    R = posed(parts, phase)
    return (np.einsum("nij,tcj,nj->ntci", R, piece, size) + at[:, None, None]).reshape(-1, 3, 3)
