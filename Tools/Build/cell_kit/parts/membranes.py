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


STILL = lambda n: (lambda phase: np.zeros((n, 3)))


def girders():
    """A dome of open girders, three-sided and cross-braced, with bays never closed in."""
    v, t = M.icosphere(1)
    e = sorted({(min(a, b), max(a, b)) for tri in t for a, b in zip(tri, np.roll(tri, -1))})
    rng = np.random.default_rng(2)
    at, along, size = [], [], []
    for a, b in e:
        if thicket(W.unit(v[a] + v[b])[None], 2)[0] + 0.3 * rng.normal() < -0.55:
            continue
        n = 7
        line = W.unit(np.array([v[a] * (1 - s) + v[b] * s for s in np.linspace(0, 1, n + 1)])) * RADIUS
        for p, q in zip(line, line[1:]):
            at.append((p + q) / 2)
            along.append(q - p)
            size.append([1, np.linalg.norm(q - p) / 100, 1])
    corner = [np.array([-26, 0, 16]), np.array([26, 0, 16]), np.array([0, 0, -30])]
    y = np.array([0, 50, 0])
    out = [M.strut(c - y, c + y, 9, up=(0, 0, 1), sides=4) for c in corner]
    for i in range(3):
        a, b = corner[i], corner[(i + 1) % 3]
        out.append(M.strut(a - y * 0.96, b + y * 0.04, 5, up=(0, 0, 1), sides=3))
        out.append(M.strut(b + y * 0.04, a + y * 0.96, 5, up=(0, 0, 1), sides=3))
    at = np.array(at)
    return M.join(*out), at, seated(at, np.array(along)), np.array(size), STILL(len(at))


def constellation():
    """Bright knots joined by hairlines, a few to a figure, and most of the wall left empty."""
    p = M.relaxed(250, 71, rounds=4, jitter=1.0)
    group = (p @ M.relaxed(26, 7, jitter=0.8).T).argmax(1)
    rng = np.random.default_rng(71)
    ends = []
    for g in range(26):
        i = np.flatnonzero(group == g)[:8]
        done, left = list(i[:1]), list(i[1:])
        while left:                                            # each figure is the shortest tree over its knots
            d = np.linalg.norm(p[done][:, None] - p[left][None], axis=2)
            a, b = np.unravel_index(d.argmin(), d.shape)
            if d[a, b] < 0.21:                                 # too far to be one figure
                ends.append((p[done[a]], p[left[b]]))
            done.append(left.pop(b))
    ends = np.array(ends) * RADIUS
    gap = W.unit(ends[:, 1] - ends[:, 0]) * 24
    ends[:, 0] += gap
    ends[:, 1] -= gap
    c, R, size = bars(ends, np.full(len(ends), 5.0), np.full(len(ends), 5.0))
    F = spun(seated(p), rng.uniform(0, 6.28, len(p)))          # a knot is three bars crossed, each lying along its own axis
    arms = np.concatenate([F[:, :, i] for i in ([0, 1, 2], [1, 2, 0], [2, 0, 1])])
    long_ = np.tile(0.30 + 0.62 * rng.random(len(p)) ** 3, 3)
    size = np.vstack([size, np.column_stack([11 + 9 * long_, long_, 11 + 9 * long_])])
    at = np.vstack([c, np.tile(p, (3, 1)) * RADIUS])
    return GEM, at, np.concatenate([R, arms]), size, STILL(len(at))


def bunting():
    """Strings of pennants from post to post all round, sagging every which way, each flag lifting as the wind goes by."""
    v, t = M.icosphere(1)
    e = sorted({(min(a, b), max(a, b)) for tri in t for a, b in zip(tri, np.roll(tri, -1))})
    rng = np.random.default_rng(5)
    at, along, size = [], [], []
    for a, b in e:
        if rng.random() < 0.34:
            continue
        x, y = (v[a], v[b]) if rng.random() < 0.5 else (v[b], v[a])
        sag = np.cross(W.unit(x + y), y - x)
        line = np.array([x * (1 - s) + y * s + sag * 0.34 * 4 * s * (1 - s) for s in np.linspace(0, 1, 40)])
        line = W.resample(W.unit(line) * RADIUS, 58)
        for p, q in zip(line, line[1:]):
            at.append((p + q) / 2)
            along.append(q - p)
            size.append([1, np.linalg.norm(q - p) / 58, 1])
    # x points away from the string on the side it sags to: the flag hangs there
    flag = M.sheet(lambda s, q: [-(3 + 62 * s), q * 23 * (1 - 0.97 * s), 9 * math.sin(math.pi * s) * (1 - 0.3 * q)], (0, 0.5, 1), (-1, 0, 1), 2.4)
    flag = flag if M.volume(flag) > 0 else flag[:, ::-1]
    piece = M.join(M.strut((0, -29.5, 0), (0, 29.5, 0), 4.5, sides=3, up=(0, 0, 1)), flag)
    at = np.array(at)
    d, wind = W.unit(at), W.unit(np.array([0.55, 0.42, 0.72]))
    own = rng.uniform(0, 0.9, len(at))

    def turn(phase):
        a = 2 * math.pi * phase - (d @ wind) * 8 + own
        return np.column_stack([np.zeros(len(at)), -0.35 + 0.42 * np.sin(a) + 0.14 * np.sin(3 * a), np.zeros(len(at))])
    return piece, at, seated(at, np.array(along)), np.array(size), turn


def beads():
    """Bead curtains: threads that fall along one current, big beads and small, swinging down their length."""
    step = 74.0
    rng = np.random.default_rng(43)
    at, along, size, lag = [], [], [], []
    for k, p in enumerate(M.relaxed(190, 43, rounds=8, jitter=0.8)):
        if thicket(p[None], 43)[0] < -0.45:
            continue
        q = p
        for j in range(int(rng.integers(7, 13))):
            nxt = W.unit(q + W.unit(current(q[None], 43)[0]) * step / RADIUS)
            at.append((q + nxt) / 2)
            along.append(nxt - q)
            big = (0.7, 1.25, 0.85)[j % 3]
            size.append([big, 1, big])
            lag.append(k * 1.3 - j * 0.5)
            q = nxt
    ball = M.icosphere(0)[0][M.icosphere(0)[1]]
    small = M.skin([M.loop(5, r)[:, [0, 2, 1]][::-1] + np.array([0, y, 0]) for y, r in ((-36, 2.5), (-30, 7.5), (-21, 7.5), (-15, 2.5))])
    piece = M.join(M.strut((0, -37, 0), (0, 37, 0), 3.0, sides=3, up=(0, 0, 1)), ball * np.array([13, 15, 13]) + np.array([0, 9, 0]),
                   small if M.volume(small) > 0 else small[:, ::-1])
    at, lag = np.array(at), np.array(lag)

    def turn(phase):
        a = 2 * math.pi * phase + lag
        return np.column_stack([0.07 * np.sin(a), np.zeros(len(at)), 0.13 * np.sin(a + 1)])
    return piece, W.unit(at) * RADIUS, seated(at, np.array(along)), np.array(size), turn


FACES = [np.column_stack([np.roll([1, 0, 0], i), np.roll([0, s, 0], i), np.roll([0, 0, s], i)]) * np.array([1, 1, 1]) for i in range(3) for s in (1, -1)]


def cube(face, u, v):
    """A point of the ball by a cube's face and two angles, -1 to 1 each: a square grid that bends but hardly stretches."""
    F = FACES[face]
    s = 1 if face % 2 == 0 else -1
    return W.unit(s * F[:, 0] + np.tan(u * math.pi / 4)[..., None] * F[:, 1] + np.tan(v * math.pi / 4)[..., None] * F[:, 2])


def masonry():
    """Old brickwork, six arches of it: courses in running bond, gone in places and ragged where it went."""
    rng = np.random.default_rng(29)
    rows, cols = 30, 13
    at, along, size = [], [], []
    for f in range(6):
        for r in range(rows):
            u = (np.arange(cols) + 0.5 * (r % 2) + 0.25) / cols * 2 - 1
            w = np.full(cols, (r + 0.5) / rows * 2 - 1)
            a, b = cube(f, u - 0.92 / cols, w), cube(f, u + 0.92 / cols, w)
            up = cube(f, u, w + 0.9 / rows) - cube(f, u, w - 0.9 / rows)
            for i in range(cols):
                at.append(W.unit(a[i] + b[i]))
                along.append(b[i] - a[i])
                size.append([np.linalg.norm(up[i]) * RADIUS / 100, np.linalg.norm(b[i] - a[i]) * RADIUS / 100, 0.9 + 0.35 * rng.random()])
    at, along, size = np.array(at), np.array(along), np.array(size)
    keep = thicket(at, 29) + 0.11 * rng.normal(size=len(at)) > 0.30
    ring = lambda k, z: np.array([[-50 * k, -50 * (1 - (1 - k) / 2.2), z], [50 * k, -50 * (1 - (1 - k) / 2.2), z],
                                  [50 * k, 50 * (1 - (1 - k) / 2.2), z], [-50 * k, 50 * (1 - (1 - k) / 2.2), z]])
    piece = M.skin([ring(0.82, -30), ring(1.0, -20), ring(1.0, 22)])
    at, along, size = at[keep], along[keep], size[keep]
    R = seated(at + 0.03 * rng.normal(size=at.shape), along)
    return piece, at * (RADIUS + rng.uniform(-6, 6, (len(at), 1))), R, size, STILL(len(at))


def circuit():
    """Tracks on a board: they run straight, turn by half a right angle, keep off one another, and end in a pad."""
    rng = np.random.default_rng(37)
    n = 26
    ends, pads = [], []
    step = [(1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1)]
    for f in range(6):
        used = np.zeros((n + 1, n + 1), bool)
        for _ in range(170):
            x, y = rng.integers(0, n + 1, 2)
            if used[x, y]:
                continue
            way, line = int(rng.integers(0, 4)) * 2, [(x, y)]
            used[x, y] = True
            for _s in range(int(rng.integers(5, 20))):
                if rng.random() < 0.26:
                    way = (way + int(rng.choice([-1, 1]))) % 8
                a, b = x + step[way][0], y + step[way][1]
                if not (0 <= a <= n and 0 <= b <= n) or used[a, b]:
                    break
                x, y = a, b
                used[x, y] = True
                line.append((x, y))
            if len(line) < 4:
                continue
            g = np.array(line, float) / n * 2 - 1
            p = cube(f, g[:, 0], g[:, 1]) * RADIUS
            ends += list(zip(p, p[1:]))
            pads += [p[0], p[-1]]
    ends, pads = np.array(ends), np.array(pads)
    keep = thicket(W.unit(ends.mean(1)), 37) > -0.5
    ends = ends[keep]
    pads = pads[thicket(W.unit(pads), 37) > -0.5]
    c, R, size = bars(ends, np.full(len(ends), 11.0), np.full(len(ends), 8.0))
    size[:, 1] *= 1.06
    R2 = seated(pads)
    size2 = np.tile([26.0, 0.30, 16.0], (len(pads), 1))
    return GEM, np.vstack([c, pads]), np.concatenate([R, R2]), np.vstack([size, size2]), STILL(len(c) + len(pads))


def stitches():
    """A quilter's running stitch: one thread, in and out, along lines that keep their distance."""
    v, t, u = M.fingerprint(5, 6.2, 53, steps=460)
    at, along, size = [], [], []
    for line in M.contour(v, t, u, 0.0):
        p = W.resample(line * RADIUS, 33)
        for a, b in zip(p[::2], p[1::2]):
            at.append((a + b) / 2)
            along.append(b - a)
            size.append([1, np.linalg.norm(b - a) / 33 * 1.25, 1])
    piece = M.tube([(0, y, -9 * (1 - (y / 17) ** 2) + 3) for y in (-17, -11, 0, 11, 17)], 13, 9, up=(0, 0, 1), sides=5,
                   taper=lambda s: 0.45 + 0.55 * math.sin(math.pi * s) ** 0.6)
    at = np.array(at)
    return piece, W.unit(at) * RADIUS, seated(at, np.array(along)), np.array(size), STILL(len(at))


def webs():
    """Orb webs hung in the gaps, no two the same size, every one trembling when the last is touched."""
    rng = np.random.default_rng(83)
    ends, wide, lag = [], [], []
    for k, d in enumerate(M.relaxed(30, 83, rounds=16, jitter=0.7)):
        x, y = W.tangent_pair(d)
        spokes = int(rng.integers(11, 16))
        a = (np.arange(spokes) + rng.uniform(-0.22, 0.22, spokes)) * 2 * math.pi / spokes
        reach = rng.uniform(0.21, 0.33) * (1 + 0.16 * np.sin(a + rng.uniform(0, 6)))
        spot = lambda i, s: W.unit(d + (x * math.cos(a[i % spokes]) + y * math.sin(a[i % spokes])) * math.tan(reach[i % spokes] * s)) * RADIUS
        for i in range(spokes):
            ends.append((d * RADIUS, spot(i, 1.18)))
            wide.append(5.0)
            lag.append(k)
            for s in np.linspace(0.2, 1.0, 8):                 # the thread sags in toward the hub between two spokes
                p, q = spot(i, s), spot(i + 1, s + 0.8 / 8 / spokes)
                m = W.unit((p + q) / 2 - (p + q - 2 * d * RADIUS) / 2 * 0.06) * RADIUS
                ends += [(p, m), (m, q)]
                wide += [3.8, 3.8]
                lag += [k, k]
    c, R, size = bars(np.array(ends), np.array(wide), np.array(wide))
    lag = np.array(lag) * 2.4

    def turn(phase):
        a = 0.012 * np.sin(2 * math.pi * 3 * phase + lag)
        return np.column_stack([a, np.zeros(len(a)), np.zeros(len(a))])
    return GEM, c, R, size, turn


def drawn(lines, width, step=46.0, depth=1.0):
    """Bars laid down curves on the wall: lines of unit points, one width a line or a function of 0..1 along it."""
    ends, wide = [], []
    for k, line in enumerate(lines):
        p = W.resample(np.asarray(line) * RADIUS, step)
        if len(p) < 2:
            continue
        w = width[k] if isinstance(width, (list, np.ndarray)) else width
        s = (np.arange(len(p) - 1) + 0.5) / (len(p) - 1)
        ends += list(zip(p, p[1:]))
        wide += [w(x) if callable(w) else w for x in s]
    wide = np.array(wide, float)
    at, R, size = bars(np.array(ends), wide, wide * depth)
    size[:, 1] *= 1.10                                         # the cut ends overlap, so a curve has no gaps
    return GEM, at, R, size, STILL(len(at))


def circle(d, r, n=48):
    """A closed ring of unit points, r radians about d."""
    x, y = W.tangent_pair(d)
    a = np.linspace(0, 2 * math.pi, n + 1)[:, None]
    return d * math.cos(r) + (x * np.cos(a) + y * np.sin(a)) * math.sin(r)


def contours():
    """A map's contour lines: closed loops round hills nobody has climbed, every fourth one heavier."""
    v, t = M.icosphere(5)
    u = thicket(v, 61) + 0.5 * thicket(v[:, [1, 2, 0]], 62)
    lines, wide = [], []
    for k, level in enumerate(np.linspace(-1.9, 1.9, 17)):
        for line in M.contour(v, t, u, level):
            if len(line) > 14:
                lines.append(line)
                wide.append(9.0 if k % 4 == 0 else 4.6)
    return drawn(lines, wide, 40)


def crazing():
    """Ice on a pond: long cracks, each stopping dead where it meets an older one."""
    rng = np.random.default_rng(67)
    step = 0.016
    seen, owner = np.zeros((0, 3)), np.zeros(0, int)
    lines, wide = [], []
    for k in range(150):
        p = W.unit(rng.normal(size=3))
        if len(seen) and np.linalg.norm(seen - p, axis=1).min() < 0.075:
            continue
        x, y = W.tangent_pair(p)
        a = rng.uniform(0, 6.28)
        way = x * math.cos(a) + y * math.sin(a)
        halves = []
        for s in (1, -1):
            q, w, line = p, s * way, [p]
            for _ in range(int(150 if k < 9 else 70)):
                n = np.cross(q, w)
                w = W.unit(w + n * rng.normal() * 0.035)
                q = W.unit(q + w * step)
                w = W.unit(w - q * (w @ q))
                line.append(q)
                if len(seen) and np.linalg.norm(seen - q, axis=1).min() < step * 0.75:
                    break
            halves.append(line)
        line = np.array(halves[1][::-1] + halves[0][1:])
        if len(line) < 9:
            continue
        seen = np.vstack([seen, line])
        lines.append(line)
        wide.append(13.0 if k < 9 else 8.0 if k < 40 else 5.0)
    return drawn(lines, wide, 44, 1.6)


def orbits():
    """A clockmaker's sky: a dozen great hoops at every tilt, each with the one bead that runs on it."""
    d = M.relaxed(24, 5, rounds=20, jitter=0.5)
    d = d[d[:, 1] > 0][:12]
    lines = [circle(x, math.pi / 2, 120) for x in d]
    _p, at, R, size, _t = drawn(lines, [5.0, 5.0, 8.0] * 4, 64)
    rng = np.random.default_rng(5)
    bead = np.array([line[int(rng.integers(120))] for line in lines])
    n = len(bead)
    s = rng.uniform(24, 46, n)
    # a bead is two gems crossed on the hoop
    F = seated(bead)
    size = np.vstack([size] + [np.column_stack([s, s / 62, s])] * 2)
    return GEM, np.vstack([at, bead * RADIUS, bead * RADIUS]), np.concatenate([R, F, F[:, :, [1, 2, 0]]]), size, STILL(len(size))


def swirl():
    """Sixteen lines wound from one pole of the cell to the other, all at one slant, like the grain of a shell."""
    axis = W.frame(W.unit(np.array([0.42, 0.78, 0.46])))
    lines = []
    for k in range(16):
        lat = np.linspace(-1.36, 1.36, 260)
        lon = 1.15 * np.log(np.tan(math.pi / 4 + lat / 2)) + k * 2 * math.pi / 16
        lines.append(np.column_stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)]) @ axis.T)
    wide = [(lambda s, a=a: a * (0.25 + 0.75 * math.sin(math.pi * s))) for a in (11.0, 5.0, 7.0, 5.0) * 4]
    return drawn(lines, wide, 46)


def filings():
    """Iron filings over two magnets: every needle lies along the pull, thick at the poles and lost between them."""
    rng = np.random.default_rng(73)
    d = M.relaxed(2300, 73, rounds=4, jitter=0.9)
    poles = [(W.unit(np.array(p, float)), s) for p, s in (((0.6, 0.5, 0.62), 1), ((-0.35, 0.72, 0.6), -1), ((0.1, -0.8, -0.6), 1), ((0.75, -0.25, -0.6), -1))]
    f = sum(s * (d - p) / (np.linalg.norm(d - p, axis=1, keepdims=True) ** 3 + 0.01) for p, s in poles)
    f -= d * (f * d).sum(1, keepdims=True)
    pull = np.linalg.norm(f, axis=1)
    strong = np.clip(np.log1p(pull) / 2.2, 0, 1)
    keep = rng.random(len(d)) < 0.22 + 1.1 * strong
    n = int(keep.sum())
    size = np.column_stack([5 + 5 * strong[keep], 0.34 + 0.42 * strong[keep] + 0.1 * rng.random(n), 6 + 6 * strong[keep]])
    return GEM, d[keep] * RADIUS, seated(d[keep], f[keep] + 1e-6), size, STILL(n)


def tendrils():
    """Climbing tendrils: a long reach, then a coil that winds tighter and tighter on nothing."""
    rng = np.random.default_rng(79)
    lines, wide = [], []
    for k, p in enumerate(M.relaxed(52, 79, rounds=14, jitter=0.8)):
        for part in range(2):
            if part == 0:
                x, y = W.tangent_pair(p)
                a = rng.uniform(0, 6.28)
                w, q, hand, n = x * math.cos(a) + y * math.sin(a), p, rng.choice([-1, 1]), 92
            else:                                              # a side shoot leaves the stem on its outer side
                i = int(rng.integers(20, 38))
                q, w = line[i], W.unit(line[i + 1] - line[i])
                w = W.unit(w - 0.75 * hand * np.cross(q, w))
                hand, n = -hand, 60
            line = [q]
            for i in range(n):
                s = i / n
                w = W.unit(w + np.cross(q, w) * hand * (0.012 + 0.30 * s ** 2.6))
                q = W.unit(q + w * 0.0125)
                w = W.unit(w - q * (w @ q))
                line.append(q)
            lines.append(line)
            wide.append(lambda s, a=(11.0, 7.0)[part]: a * (1 - 0.62 * s))
    return drawn(lines, wide, 24)


def tussock():
    """Tufts of thin grass a long way apart, bending together when the wind goes over."""
    rng = np.random.default_rng(89)
    d = M.relaxed(760, 89, rounds=5, jitter=1.0)
    d = d[thicket(d, 89) + 0.35 * rng.normal(size=len(d)) > 0.10]
    n = len(d)
    out = []
    for a, long_, lean in ((0.2, 128, 30), (1.3, 96, 52), (2.3, 142, 22), (3.4, 88, 58), (4.3, 118, 40), (5.4, 104, 46)):
        x = np.array([math.cos(a), math.sin(a), 0])
        out.append(M.tube([x * 4 + [0, 0, 22], x * (4 + lean * 0.2) - [0, 0, long_ * 0.5], x * (4 + lean) - [0, 0, long_]], 9, 4, up=x, sides=3,
                          taper=lambda s: 1.0 - 0.86 * s))
    wind = W.unit(np.array([0.7, 0.2, 0.68]))
    own = rng.uniform(0, 0.7, n)

    def turn(phase):
        a = 2 * math.pi * phase - (d @ wind) * 7 + own
        return np.column_stack([0.24 * np.sin(a) + 0.08 * np.sin(2 * a), 0.14 * np.cos(a), np.zeros(n)])
    return M.join(*out), d * RADIUS, spun(seated(d), rng.uniform(0, 6.28, n)), np.repeat(rng.uniform(0.55, 1.0, (n, 1)), 3, 1), turn


def spillikins():
    """A dropped box of sticks: heaps of long thin ones, lying as they fell."""
    rng = np.random.default_rng(97)
    at, along, size = [], [], []
    for heart in M.relaxed(27, 97, rounds=12, jitter=0.8):
        for _ in range(int(rng.integers(9, 26))):
            d = W.unit(heart + rng.normal(size=3) * 0.085)
            at.append(d * (RADIUS + rng.uniform(-40, 14)))
            along.append(rng.normal(size=3))
            size.append([rng.uniform(5, 8), rng.uniform(1.5, 2.9), rng.uniform(5, 8)])
    at = np.array(at)
    return GEM, at, seated(W.unit(at) + 0.10 * rng.normal(size=at.shape), np.array(along)), np.array(size), STILL(len(at))


def drizzle():
    """Fine rain on the outside of a window: straight streaks, all one way, long ones few."""
    rng = np.random.default_rng(101)
    fall = W.unit(np.array([0.16, -1.0, 0.10]))
    d = M.relaxed(1500, 101, rounds=3, jitter=1.0)
    away = d - fall * (d @ fall)[:, None]
    d = d[(np.linalg.norm(away, axis=1) > 0.22) & (thicket(d, 101) + 0.5 * rng.normal(size=len(d)) > -0.1)]
    n = len(d)
    long_ = 0.35 + 1.9 * rng.random(n) ** 3
    w = 4.2 + 2.6 * rng.random(n)
    return GEM, d * RADIUS, seated(d, np.broadcast_to(fall, d.shape) + 0.012 * rng.normal(size=d.shape)), np.column_stack([w, long_, w]), STILL(n)


def lace():
    """Crochet: roundels of loops, each a different count, with nothing between them."""
    rng = np.random.default_rng(103)
    lines, wide = [], []
    for d in M.relaxed(30, 103, rounds=20, jitter=0.5):
        big, n = rng.uniform(0.16, 0.255), int(rng.integers(7, 12))
        x, y = W.tangent_pair(d)
        lines += [circle(d, big * 0.16, 14), circle(d, big * 0.98, 60)]
        wide += [7.0, 6.0]
        for ring, reach, count in ((0.42, 0.24, n), (0.80, 0.17, 2 * n)):
            for i in range(count):
                a = (i + 0.5 * (ring > 0.5)) * 2 * math.pi / count
                c = W.unit(d + (x * math.cos(a) + y * math.sin(a)) * math.tan(big * ring))
                lines.append(circle(c, big * min(reach, 0.95 * ring * math.sin(math.pi / count)), 10))
                wide.append(4.6)
    return drawn(lines, wide, 24)


class Pen:
    """Draws on the wall: a sheet laid at p with its own up, points (u, v) in radians across and along it."""

    def __init__(self):
        self.lines, self.wide = [], []

    def sheet(self, p, up):
        self.p = W.unit(np.asarray(p, float))
        self.v = W.unit(up - self.p * (np.asarray(up, float) @ self.p))
        self.u = np.cross(self.v, self.p)
        return self

    def at(self, uv):
        uv = np.atleast_2d(np.asarray(uv, float))
        return W.unit(self.p + self.u * uv[:, :1] + self.v * uv[:, 1:])

    def line(self, uv, width):
        self.lines.append(self.at(uv))
        self.wide.append(width)

    def world(self, points, width):
        self.lines.append(W.unit(np.asarray(points, float)))
        self.wide.append(width)

    def done(self, step=30.0, bold=1.0):
        """`bold` thickens every line: in the game's own light a wall under 6 units wide is lost against a dark sky."""
        return drawn(self.lines, [(lambda s, w=w: bold * (w(s) if callable(w) else w)) for w in self.wide], step)


SKY_UP = np.array([0.05, 1.0, 0.08])


def heading(p, a):
    """A direction on the wall at p, turned a from one side."""
    x, y = W.tangent_pair(p)
    return x * math.cos(a) + y * math.sin(a)


def trellis():
    """Panels of garden trellis, laths crossed on the slant, each hung a little out of true."""
    rng = np.random.default_rng(111)
    pen = Pen()
    for p in M.relaxed(22, 111, rounds=20, jitter=0.6):
        pen.sheet(p, heading(p, rng.uniform(0, 6.28)))
        w, h = rng.uniform(0.13, 0.19), rng.uniform(0.24, 0.34)
        top = lambda u: h * (1 + 0.35 * (1 - (u / w) ** 2))    # an arched head
        for e in (1, -1):
            pen.line([[e * w, -h], [e * w, h]], 10)
        pen.line([[-w, -h], [w, -h]], 10)
        pen.line([[u, top(u)] for u in np.linspace(-w, w, 9)], 10)
        for e in (1, -1):
            for c in np.arange(-w - 2 * h, w + 2 * h, 0.072):
                u = np.linspace(-w, w, 25)
                v = (u - c) * e if e > 0 else -(u - c)
                inside = (v > -h) & (v < top(u))
                if inside.sum() > 2 and rng.random() < 0.93:
                    pen.line(np.column_stack([u, v])[inside], 5.0)
    return pen.done(60, bold=1.5)


def paperchains():
    """Paper chains swagged from hook to hook: every other link is seen edge on."""
    v, t = M.icosphere(1)
    e = sorted({(min(a, b), max(a, b)) for tri in t for a, b in zip(tri, np.roll(tri, -1))})
    rng = np.random.default_rng(113)
    pen = Pen()
    for a, b in e:
        if rng.random() < 0.42:
            continue
        sag = np.cross(W.unit(v[a] + v[b]), v[b] - v[a]) * rng.choice([-1, 1])
        s = np.linspace(0, 1, 60)[:, None]
        line = W.unit(v[a] * (1 - s) + v[b] * s + sag * 1.25 * s * (1 - s))
        q = W.unit(W.resample(line, 0.044))
        for k in range(1, len(q) - 1):
            pen.sheet(q[k], q[k + 1] - q[k - 1])
            c = np.linspace(0, 2 * math.pi, 8)
            if k % 2:
                pen.line(np.column_stack([0.024 * np.cos(c), 0.030 * np.sin(c)]), 6.5)
            else:
                pen.line([[0, -0.030], [0, 0.030]], 9.0)
    return pen.done(24, bold=1.35)


def rails():
    """Railway lines on long curves, sleepers and all, that part and meet and never arrive."""
    rng = np.random.default_rng(117)
    pen = Pen()
    for k, d in enumerate(M.relaxed(9, 117, rounds=20, jitter=0.5)):
        r = rng.uniform(0.62, 1.35)
        x, y = W.tangent_pair(d)
        start, run = rng.uniform(0, 6.28), rng.uniform(3.0, 5.2)
        a = np.linspace(start, start + run, 90)[:, None]
        for off in (-0.021, 0.021):
            pen.world(d * math.cos(r + off) + (x * np.cos(a) + y * np.sin(a)) * math.sin(r + off), 6.0)
        for a in np.arange(start, start + run, 0.046 / math.sin(r)):
            q = x * math.cos(a) + y * math.sin(a)
            pen.world([d * math.cos(r + o) + q * math.sin(r + o) for o in (-0.037, 0.037)], 8.5)
    return pen.done(70, bold=1.7)


def telegraph():
    """Telegraph poles over the hills, four wires sagging from each to the next."""
    rng = np.random.default_rng(119)
    pen = Pen()
    up = W.unit(SKY_UP)
    x, y = W.tangent_pair(up)
    for lat, swing, phase, n in ((-0.78, 0.10, 0.4, 13), (-0.22, 0.16, 2.0, 17), (0.34, 0.15, 4.1, 16), (0.86, 0.08, 1.2, 11)):
        foot = lambda a: W.unit(up * math.tan(lat + swing * math.sin(2 * a + phase) + 0.05 * math.sin(5 * a)) + x * math.cos(a) + y * math.sin(a))
        heads = []
        for a in np.arange(n) * 2 * math.pi / n + rng.uniform(-0.03, 0.03, n):
            p = foot(a)
            pen.sheet(p, up + 0.05 * rng.normal(size=3))
            pen.line([[0, -0.03], [0, 0.20]], lambda s: 11.0 - 4 * s)
            pins = []
            for h, half in ((0.178, 0.050), (0.142, 0.040)):
                pen.line([[-half, h], [half, h]], 7.0)
                for e in (-1, 1):
                    pen.line([[e * half * 0.86, h], [e * half * 0.86, h + 0.017]], 9.0)
                    pins.append(pen.at([e * half * 0.86, h + 0.017])[0])
            heads.append(pins)
        for one, two in zip(heads, heads[1:] + heads[:1]):
            for i in range(4):
                s = np.linspace(0, 1, 14)[:, None]
                pen.world(one[i] * (1 - s) + two[i] * s - up * 0.17 * s * (1 - s), 3.4)
    return pen.done(52, bold=1.7)


def fronds():
    """Fern fronds in clumps, each a rib that arches over and two rows of leaflets that shorten to the tip."""
    rng = np.random.default_rng(127)
    pen = Pen()
    for p in M.relaxed(17, 127, rounds=16, jitter=0.7):
        turn0 = rng.uniform(0, 6.28)
        count = int(rng.integers(4, 7))
        for k in range(count):
            a = turn0 + (k - (count - 1) / 2) * 0.52 + 0.1 * rng.normal()
            pen.sheet(p, heading(p, a))
            long_, bend = rng.uniform(0.30, 0.46), rng.choice([-1, 1]) * rng.uniform(0.5, 1.3)
            s = np.linspace(0, 1, 24)
            rib = np.column_stack([bend * long_ * 0.5 * s ** 2.4, long_ * s])
            pen.line(rib, lambda x: 8.0 - 5 * x)
            for s0 in np.linspace(0.16, 0.97, 17):
                i = s0 * 23
                c = np.array([np.interp(i, np.arange(24), rib[:, j]) for j in (0, 1)])
                g = rib[min(23, int(i) + 1)] - rib[int(i)]
                g /= np.linalg.norm(g)
                n = np.array([-g[1], g[0]])
                reach = 0.105 * math.sin(math.pi * (0.10 + 0.88 * (1 - s0))) ** 0.8 + 0.006
                for e in (-1, 1):
                    q = c + (n * e * 0.88 + g * 0.42) * reach
                    pen.line([c, (c + q) / 2 + n * e * 0.004, q], lambda x: 9.0 * (1.05 - x))
    return pen.done(44, bold=1.25)


def brambles():
    """Bramble canes, arching from where they rooted to where they mean to, thorns raked back along them."""
    rng = np.random.default_rng(131)
    pen = Pen()
    for p in M.relaxed(30, 131, rounds=12, jitter=0.9):
        for _ in range(2):
            q, w, bend, line = p, heading(p, rng.uniform(0, 6.28)), rng.choice([-1, 1]) * rng.uniform(0.6, 1.5), [p]
            n = int(rng.integers(46, 78))
            for i in range(n):
                w = W.unit(w + np.cross(q, w) * bend * 0.0165 * (0.4 + 1.6 * i / n))
                q = W.unit(q + w * 0.0165)
                line.append(q)
            pen.world(line, lambda s: 11.0 - 7 * s)
            for i in range(2, n - 1, 3):
                g = W.unit(line[i + 1] - line[i - 1])
                n_ = np.cross(line[i], g) * (1 if (i // 3) % 2 else -1)
                pen.world([line[i], line[i] + n_ * 0.012 - g * 0.002, line[i] + n_ * 0.024 - g * 0.013], lambda s: 9.0 * (1.1 - s))
    return pen.done(34, bold=1.6)


def geese():
    """Skeins of geese going over, bound the same way: a bird is two pieces, a wing and half the body each, and it beats them."""
    rng = np.random.default_rng(137)
    south = W.unit(np.array([0.72, 0.34, 0.60]))
    wing = M.sheet(lambda s, q: [2 + 80 * s, 17 * s * (1 - s) * 4 - 26 * s * s + q * 13 * (1 - 0.86 * s) * (0.8 + 0.8 * s * (1 - s)), 9 * s * (1 - s) * 4],
                   (0, 0.3, 0.6, 1), (-1, 1), 3.0)
    wing = wing if M.volume(wing) > 0 else wing[:, ::-1]
    piece = M.join(wing, M.spike((0, 16, 0), (0, 74, 0), 6.0, 4, shoulder=0.75), M.spike((0, 18, 0), (0, -34, 0), 8.5, 4, shoulder=0.3))
    at, frame, size, beat = [], [], [], []
    for p in M.relaxed(26, 137, rounds=16, jitter=0.7):
        if abs(p @ south) > 0.93:
            continue
        lead = W.unit(south - p * (south @ p))
        side = np.cross(lead, p)
        arms = (int(rng.integers(3, 9)), int(rng.integers(2, 6)))
        spread, hand, start = rng.uniform(0.42, 0.62), rng.choice([-1, 1]), rng.uniform(0, 6.28)
        for u, v in [(0.0, 0.0)] + [(e * hand * 0.092 * k * spread, -0.092 * k) for e, m in ((1, arms[0]), (-1, arms[1])) for k in range(1, m + 1)]:
            d = W.unit(p + side * (u + 0.005 * rng.normal()) + lead * (v + 0.005 * rng.normal()))
            z = d
            y = W.unit(lead - z * (lead @ z))
            x = np.cross(y, z)
            k, own = rng.uniform(0.88, 1.1), start + 9 * v + 0.5 * rng.normal()       # the beat runs back down the skein
            for e in (1, -1):                                  # the other wing is this one turned over the spine
                at.append(d * RADIUS)
                frame.append(np.column_stack([x * e, y, z * e]))
                size.append([k, k, k])
                beat.append(own)
    beat = np.array(beat)

    def turn(phase):                                           # four beats a loop: quick down, slow up
        a = 4 * 2 * math.pi * phase + beat
        flap = 0.42 * np.sin(a) + 0.10 * np.sin(2 * a)
        return np.column_stack([np.zeros(len(a)), flap * np.tile([1, -1], len(a) // 2), np.zeros(len(a))])
    return piece, np.array(at), np.array(frame), np.array(size), turn


def rigging():
    """A ship's rigging: shrouds drawn up to each masthead with ratlines across, and long stays from head to head."""
    rng = np.random.default_rng(139)
    pen = Pen()
    heads = []
    for p in M.relaxed(16, 139, rounds=20, jitter=0.5):
        h = rng.uniform(0.40, 0.56)
        pen.sheet(p, SKY_UP + 0.18 * rng.normal(size=3) if abs(p[1]) < 0.9 else heading(p, 1.0))
        foot, top = rng.uniform(0.13, 0.18), 0.014
        width = lambda v: foot + (top - foot) * v ** 0.86
        for q in np.linspace(-1, 1, 6):
            pen.line([[q * width(s), h * (s - 0.5)] for s in np.linspace(0, 1, 9)], 5.6)
        for s in np.arange(0.05, 0.9, 0.036 / h):
            pen.line([[q * width(s), h * (s - 0.5) - 0.004 * (1 - q * q)] for q in (-1, 0, 1)], 3.6)
        for q in np.linspace(-1, 1, 6):                        # a deadeye at the foot of each shroud
            pen.line([[q * foot, -h * 0.5 - 0.018], [q * foot, -h * 0.5 + 0.006]], 13.0)
        heads.append(pen.at([0, h * 0.5])[0])
    heads = np.array(heads)
    for i, a in enumerate(heads):
        for j in np.argsort(-(heads @ a))[1:3]:
            s = np.linspace(0, 1, 20)[:, None]
            pen.world(a * (1 - s) + heads[j] * s, 4.2)
    return pen.done(66, bold=1.7)


def score():
    """Ribbons of music: five lines that ripple round the world together, and the notes standing on them."""
    rng = np.random.default_rng(149)
    pen = Pen()
    for d, r, waves in zip(M.relaxed(6, 149, rounds=30, jitter=0.4), (1.45, 1.1, 0.75, 1.3, 0.95, 0.55), (3, 4, 3, 5, 2, 3)):
        x, y = W.tangent_pair(d)
        start, run = rng.uniform(0, 6.28), rng.uniform(2.6, 4.4)
        mid = lambda a: r + 0.075 * math.sin(waves * (a - start) + 1)
        spot = lambda a, o: d * math.cos(mid(a) + o) + (x * math.cos(a) + y * math.sin(a)) * math.sin(mid(a) + o)
        arc = np.linspace(start, start + run, 70)
        gap = 0.0185
        for k in range(-2, 3):
            pen.world([spot(a, k * gap) for a in arc], 3.8)
        for a in (start, start + run):
            pen.world([spot(a, o) for o in (-2 * gap, 2 * gap)], 8.0)
        a = start + 0.10 / math.sin(r)
        while a < start + run - 0.08:
            o = gap * 0.5 * int(rng.integers(-4, 5))
            t = 0.011 / math.sin(r)
            e = 1 if o > 0 else -1
            pen.world([spot(a - t, o + 0.004), spot(a, o), spot(a + t, o - 0.004)], 21.0)
            pen.world([spot(a + t * e, o), spot(a + t * e, o - e * 0.062)], 4.6)
            if rng.random() < 0.4:
                pen.world([spot(a + t * e, o - e * 0.062), spot(a + t * e + 2.0 * t, o - e * 0.040)], 7.0)
            a += rng.choice([0.05, 0.07, 0.07, 0.11]) / math.sin(r)
    return pen.done(38, bold=1.5)


def tracery():
    """The stone of tall windows with the glass long gone: two lancets and a wheel under one pointed arch."""
    rng = np.random.default_rng(151)
    pen = Pen()

    def arch(cx, foot, spring, half, width):
        """An equal-sided pointed arch on two posts."""
        for e in (-1, 1):
            a = np.linspace(0, math.pi / 3, 9)
            pen.line([[cx + e * half, foot], [cx + e * half, spring]], width)
            pen.line(np.column_stack([cx - e * half + e * 2 * half * np.cos(a), spring + 2 * half * np.sin(a)]), width)

    for p in M.relaxed(20, 151, rounds=24, jitter=0.5):
        pen.sheet(p, SKY_UP if abs(p[1]) < 0.86 else heading(p, rng.uniform(0, 6.28)))
        half = rng.uniform(0.085, 0.115)
        foot, spring = -2.5 * half, 0.55 * half
        arch(0, foot, spring, half, 10.0)
        for e in (-1, 1):
            arch(e * half / 2, foot, spring - 0.35 * half, half / 2, 6.0)
        c = np.linspace(0, 2 * math.pi, 15)
        middle, r = spring + 0.72 * half, 0.40 * half
        pen.line(np.column_stack([r * np.cos(c), middle + r * np.sin(c)]), 6.0)
        for a in np.arange(6) * math.pi / 3:
            pen.line([[0, middle], [r * math.cos(a), middle + r * math.sin(a)]], 4.2)
        pen.line([[-half * 1.12, foot], [half * 1.12, foot]], 12.0)
        for v in np.linspace(foot, spring - 0.35 * half, 5)[1:]:
            pen.line([[-half, v], [half, v]], 3.4)
    return pen.done(34, bold=1.5)


def outward(s):
    return s if M.volume(s) > 0 else s[:, ::-1]


def clockwork():
    """Trains of thin wheels, tooth in gap, each turning against its neighbours."""
    rng = np.random.default_rng(163)
    teeth, spokes = 20, 5
    a = np.arange(24) * 2 * math.pi / 24
    parts = [M.tube(np.column_stack([84 * np.cos(a), 84 * np.sin(a), 0 * a]), 9, 8, up=(0, 0, 1), sides=3, closed=True)]
    for t in np.arange(teeth) * 2 * math.pi / teeth:
        c = np.array([math.cos(t), math.sin(t), 0])
        parts.append(M.strut(c * 86, c * 104, 11, 8, up=(0, 0, 1), sides=3))
    for t in np.arange(spokes) * 2 * math.pi / spokes:
        c = np.array([math.cos(t), math.sin(t), 0])
        parts.append(M.strut(c * 12, c * 82, 7, 7, up=(0, 0, 1), sides=3))
    b = np.arange(8) * math.pi / 4
    parts.append(M.tube(np.column_stack([15 * np.cos(b), 15 * np.sin(b), 0 * b]), 8, 8, up=(0, 0, 1), sides=3, closed=True))
    spots, frame, size, way = [], [], [], []
    for p in M.relaxed(30, 163, rounds=14, jitter=0.7):
        k = rng.uniform(0.45, 1.25)
        step = 2 * 95 * k / RADIUS                             # centres so far apart that teeth sit in gaps
        d, hand, on = p, 1, 0.0
        w = heading(p, rng.uniform(0, 6.28))
        for i in range(int(rng.integers(2, 6))):
            if any(math.acos(np.clip(d @ q, -1, 1)) < 1.03 * 95 * (k + s[0]) / RADIUS and abs(math.acos(np.clip(d @ q, -1, 1)) - step) > 1e-6 for q, s in zip(spots, size)):
                break
            y = W.unit(w - d * (w @ d))
            x = np.cross(y, d)                                 # x, y, z = d; the train leaves along y
            turn0 = on if i else 0.0
            c, s = math.cos(turn0), math.sin(turn0)
            spots.append(d)
            frame.append(np.column_stack([x * c + y * s, y * c - x * s, d]))
            size.append([k, k, k])
            way.append(hand)
            nxt = W.unit(d * math.cos(step) + y * math.sin(step))
            back = W.unit(d - nxt * (d @ nxt))
            bend = rng.uniform(-1.0, 1.0)
            w = W.unit(-back * math.cos(bend) + np.cross(nxt, -back) * math.sin(bend))
            # tooth of this wheel along y at angle pi/2 - turn0; the next must show a gap to it
            here = (math.pi / 2 - turn0) % (2 * math.pi / teeth)
            yy = W.unit(w - nxt * (w @ nxt))
            xx = np.cross(yy, nxt)
            there = math.atan2(back @ yy, back @ xx)
            on = there + here - math.pi / teeth
            d, hand = nxt, -hand
    way = np.array(way)

    def turn(phase):
        return np.column_stack([np.zeros((len(way), 2)), way * phase * 2 * math.pi / spokes])
    return M.join(*parts), np.array(spots) * RADIUS, np.array(frame), np.array(size), turn


def pinwheels():
    """Paper pinwheels, every one catching the wind at its own moment."""
    rng = np.random.default_rng(167)
    sails = []
    for a in np.arange(6) * math.pi / 3:
        c, s = math.cos(a), math.sin(a)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
        sail = M.sheet(lambda u, q: [6 + 66 * u, (q + 1) * 17 * u * (1.25 - u) * 1.6, -(q + 1) * 13 * u * (1.2 - u)], (0.04, 0.5, 1), (-1, 1), 3.0)
        sails.append(M.place(outward(sail), R))
    v, t = M.icosphere(0)
    d = M.relaxed(300, 167, rounds=10, jitter=0.9)
    d = d[thicket(d, 167) > -0.45]
    n = len(d)
    speed = rng.choice([1, 2, 2, 3], n)

    def turn(phase):
        a = 2 * math.pi * phase
        return np.column_stack([np.zeros((n, 2)), speed * a + 0.5 * np.sin(a + d[:, 0] * 5)])
    return (M.join(*sails, outward(v[t] * 9.0)), d * RADIUS, spun(seated(d + 0.22 * rng.normal(size=d.shape)), rng.uniform(0, 6.28, n)),
            np.repeat(rng.uniform(0.6, 1.35, (n, 1)), 3, 1), turn)


def butterflies():
    """Butterflies resting in drifts, opening and closing their wings, never quite together."""
    rng = np.random.default_rng(173)
    fore = M.sheet(lambda s, q: [2 + 52 * s, 9 + 27 * s + q * 25 * math.sin(math.pi * (0.10 + 0.62 * s)), 0], (0, 0.5, 1), (-1, 1), 2.6)
    hind = M.sheet(lambda s, q: [2 + 40 * s, -9 - 22 * s + q * 19 * math.sin(math.pi * (0.12 + 0.66 * s)), 0], (0, 0.5, 1), (-1, 1), 2.6)
    piece = M.join(outward(fore), outward(hind), M.spike((0, -26, 0), (0, 26, 0), 3.6, 4, shoulder=0.6), M.spike((0, 24, 0), (13, 47, 0), 1.6, 3))
    d = M.relaxed(620, 173, rounds=4, jitter=1.0)
    d = d[thicket(d, 173) + 0.3 * rng.normal(size=len(d)) > 0.12]
    R = spun(seated(d), rng.uniform(0, 6.28, len(d)))
    n, k, own = len(d), rng.uniform(0.6, 1.15, len(d)), rng.uniform(0, 6.28, len(d))
    beats = rng.choice([2, 3], n)
    other = R * np.array([-1, 1, -1])                          # the other wing is this one turned over the body

    def turn(phase):
        shut = 0.62 + 0.52 * np.sin(beats * 2 * math.pi * phase + own)
        return np.concatenate([np.column_stack([0 * shut, shut, 0 * shut]), np.column_stack([0 * shut, -shut, 0 * shut])])
    return piece, np.vstack([d, d]) * RADIUS, np.concatenate([R, other]), np.repeat(np.r_[k, k][:, None], 3, 1), turn


def lampions():
    """Strings of paper lanterns from hook to hook, each swinging from the string."""
    v, t = M.icosphere(1)
    e = sorted({(min(a, b), max(a, b)) for tri in t for a, b in zip(tri, np.roll(tri, -1))})
    rng = np.random.default_rng(179)
    at, along, size = [], [], []
    for a, b in e:
        if rng.random() < 0.45:
            continue
        x, y = (v[a], v[b]) if (v[b] - v[a]) @ np.cross(SKY_UP, v[a] + v[b]) < 0 else (v[b], v[a])
        sag = np.cross(W.unit(x + y), y - x)
        s = np.linspace(0, 1, 40)[:, None]
        line = W.resample(W.unit(x * (1 - s) + y * s + sag * 0.9 * s * (1 - s)) * RADIUS, 74)
        for p, q in zip(line, line[1:]):
            at.append((p + q) / 2)
            along.append(q - p)
            size.append([1, np.linalg.norm(q - p) / 74, 1])
    ribs = []
    for r, h in ((9, 20), (21, 31), (23, 44), (17, 57), (8, 64)):      # a lantern drawn in its hoops
        ribs.append(M.place(M.loop(7, r), None, (0, 0, 0))[:, [2, 0, 1]] + np.array([-h, 0, 0]))
    lamp = outward(M.skin(ribs))
    piece = M.join(M.strut((0, -37.5, 0), (0, 37.5, 0), 5.0, sides=3, up=(0, 0, 1)), M.strut((0, 0, 0), (-21, 0, 0), 3.4, sides=3, up=(0, 0, 1)), lamp,
                   M.spike((-63, 0, 0), (-88, 0, 0), 3.4, 3))
    d, own = W.unit(np.array(at)), rng.uniform(0, 1.2, len(at))

    def turn(phase):
        a = 2 * math.pi * 2 * phase + own - d[:, 0] * 5
        return np.column_stack([np.zeros(len(own)), 0.26 * np.sin(a), np.zeros(len(own))])
    return piece, np.array(at), seated(np.array(at), np.array(along)), np.array(size), turn


def flames():
    """Tongues of flame in outline, one inside another, licking up all round."""
    rng = np.random.default_rng(181)
    fire = [(-22, 0), (-46, 22), (-56, 56), (-50, 92), (-60, 134), (-34, 112), (-24, 92), (-26, 136), (-10, 178), (-14, 232), (18, 190), (30, 146), (28, 108),
            (44, 126), (48, 160), (60, 118), (58, 66), (46, 24), (22, 0)]
    heart = [(-10, 8), (-26, 36), (-20, 66), (-2, 88), (-2, 118), (18, 84), (26, 50), (12, 8)]
    rings = [M.tube(np.array([(x, y, 0.0) for x, y in line]), w, w, up=(0, 0, 1), sides=3, closed=True) for line, w in ((fire, 7.0), (heart, 5.5))]
    d = M.relaxed(300, 181, rounds=12, jitter=0.9)
    d = d[(thicket(d, 181) + 0.3 * rng.normal(size=len(d)) > -0.05) & (np.abs(d[:, 1]) < 0.95)]
    n = len(d)
    flip = rng.choice([-1.0, 1.0], n)
    R = seated(d, np.broadcast_to(SKY_UP, d.shape) + 0.10 * rng.normal(size=d.shape)) * np.stack([flip, np.ones(n), flip], 1)[:, None, :]
    k, own = rng.uniform(0.45, 1.25, n), rng.uniform(0, 6.28, n)

    def turn(phase):
        a = 2 * math.pi * phase
        return np.column_stack([np.zeros((n, 2)), 0.10 * np.sin(3 * a + own) + 0.06 * np.sin(5 * a + 2 * own)])
    return M.join(*rings), d * RADIUS, R, np.column_stack([k, k * rng.uniform(0.8, 1.2, n), k]), turn


def lightning():
    """Forked lightning, caught: long broken strokes that split and split again."""
    rng = np.random.default_rng(191)
    pen = Pen()

    def stroke(q, w, n, width, depth):
        line, aim = [q], w
        for i in range(n):
            w = W.unit(aim + 0.85 * rng.normal() * np.cross(q, aim))
            q = W.unit(q + w * rng.uniform(0.022, 0.05))
            aim = W.unit(aim - q * (aim @ q))
            line.append(q)
            if depth and i > 1 and rng.random() < 0.30:
                side = rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)
                stroke(q, W.unit(aim * math.cos(side) + np.cross(q, aim) * math.sin(side)), max(3, int((n - i) * 0.6)), width * 0.6, depth - 1)
        pen.world(line, lambda s: width * (1.1 - 0.75 * s))

    for p in M.relaxed(34, 191, rounds=20, jitter=0.6):
        stroke(p, W.unit(heading(p, rng.uniform(0, 6.28)) * 0.5 - (SKY_UP - p * (p @ SKY_UP))), int(rng.integers(14, 24)), 21.0, 3)
    return pen.done(60, bold=1.5)


def steam():
    """Steam off something hot: wisps that rise, waver and roll over at the top."""
    rng = np.random.default_rng(193)
    pen = Pen()
    for p in M.relaxed(34, 193, rounds=14, jitter=0.8):
        for k in range(int(rng.integers(2, 5))):
            pen.sheet(p, SKY_UP if abs(p[1]) < 0.93 else heading(p, 0.5))
            h, hand, start, x0 = rng.uniform(0.20, 0.38), rng.choice([-1, 1]), rng.uniform(0, 6.28), 0.052 * (k - 1) + 0.01 * rng.normal()
            s = np.linspace(0, 1, 22)
            x, y = x0 + 0.020 * np.sin(7 * s + start) * (0.3 + s), h * (s - 0.5)
            a, r = np.linspace(0, 4.6, 16), np.linspace(0.034, 0.010, 16)
            c = np.array([x[-1] + hand * 0.034, y[-1]])
            curl = np.column_stack([c[0] - hand * r * np.cos(a), c[1] + r * np.sin(a)])
            pen.line(np.vstack([np.column_stack([x, y]), curl[1:]]), lambda s: 4.0 + 9.0 * math.sin(math.pi * min(1.0, s * 1.05)) ** 0.7)
    return pen.done(30, bold=1.45)


def pawprints():
    """The tracks of something that walked all round the world in the night, and of something smaller that followed."""
    rng = np.random.default_rng(197)
    v, t = M.icosphere(0)
    ball = lambda r, at: outward(v[t] * np.asarray(r, float) + np.asarray(at, float))
    paw = M.join(ball((20, 16, 5), (0, -9, 0)), *(ball((7, 10.5, 4.5), (x, y, 0)) for x, y in ((-22, 9), (-8.5, 21), (8.5, 21), (22, 9))))
    at, along, size = [], [], []
    for i, p in enumerate(M.relaxed(11, 197, rounds=14, jitter=0.6)):
        k = (1.5, 0.75, 1.1)[i % 3]
        q, w, bend = p, heading(p, rng.uniform(0, 6.28)), 0.0
        for step in range(int(rng.integers(38, 66) / k ** 0.5)):
            bend = 0.86 * bend + 0.075 * rng.normal()
            w = W.unit(w + np.cross(q, w) * bend)
            q = W.unit(q + w * 0.047 * k)
            w = W.unit(w - q * (w @ q))
            side = np.cross(w, q) * (1 if step % 2 else -1)
            at.append(W.unit(q + side * 0.021 * k))
            along.append(w + side * 0.12)
            size.append(k)
    at = np.array(at)
    return paw, at * RADIUS, seated(at, np.array(along)), np.repeat(np.array(size)[:, None], 3, 1), STILL(len(at))


def ammonites():
    """A sea bed on its side: ammonites of every age, ribbed, lying as they settled."""
    rng = np.random.default_rng(199)
    a = np.linspace(0, 2 * math.pi * 2.6, 44)
    r = 9 * np.exp(0.148 * a)
    coil = np.column_stack([r * np.cos(a), r * np.sin(a), 0 * a])
    parts = [M.tube(coil, 9, 7, up=(0, 0, 1), sides=3, taper=lambda s: 0.45 + 0.75 * s)]
    for b in np.arange(2 * math.pi * 1.5, 2 * math.pi * 2.6, 0.36):    # ribs, from each whorl in to the one before
        out, inn = 9 * math.exp(0.148 * b), 9 * math.exp(0.148 * (b - 2 * math.pi))
        parts.append(M.strut((out * math.cos(b), out * math.sin(b), 0), (inn * math.cos(b - 0.22), inn * math.sin(b - 0.22), 0), 5, 5, up=(0, 0, 1), sides=3))
    d = M.relaxed(300, 199, rounds=9, jitter=1.0)
    d = d[thicket(d, 199) + 0.3 * rng.normal(size=len(d)) > -0.15]
    n = len(d)
    k = 0.45 + 1.15 * rng.random(n) ** 2.2
    return M.join(*parts), d * RADIUS, spun(seated(d + 0.10 * rng.normal(size=d.shape)), rng.uniform(0, 6.28, n)), np.repeat(k[:, None], 3, 1), STILL(n)


def labyrinths():
    """Round mazes scratched on the wall, each with one way in and one way to the middle."""
    rng = np.random.default_rng(211)
    pen = Pen()
    for p, rings in zip(M.relaxed(15, 211, rounds=30, jitter=0.4), [7, 5, 6, 8, 5] * 3):
        pen.sheet(p, heading(p, rng.uniform(0, 6.28)))
        gap = 0.040
        doors = rng.uniform(0, 6.28, rings + 1)
        for k in range(1, rings + 1):
            r, half = gap * k, 0.55 * gap / (gap * k)
            a = np.linspace(doors[k] + half, doors[k] + 2 * math.pi - half, 12 + 7 * k)
            pen.line(np.column_stack([r * np.cos(a), r * np.sin(a)]), 8.5 if k == rings else 6.0)
            if k > 1:                                          # a wall across each passage, off to one side of the door
                for side in (1, -1)[:1 + (k > 4)]:
                    b = doors[k] + side * rng.uniform(1.4 / k, 2.6)
                    pen.line([[r * math.cos(b), r * math.sin(b)], [(r - gap) * math.cos(b), (r - gap) * math.sin(b)]], 6.0)
    return pen.done(30)


MEMBRANES = {"Honeycomb": honeycomb, "Scales": scales, "Wicker": wicker, "Ripples": ripples, "Canopy": canopy, "Fangs": fangs,
             "Foam": foam, "Veins": veins, "Cilia": cilia, "Roots": roots, "Columns": columns, "Strata": strata,
             "Shoal": shoal, "Kelp": kelp, "Mudflat": mudflat, "Plumage": plumage,
             "Girders": girders, "Constellation": constellation, "Bunting": bunting, "Beads": beads, "Masonry": masonry,
             "Circuit": circuit, "Stitches": stitches, "Webs": webs,
             # the quiet ones: thin, dark and mostly open, for a world that is busy already
             "Contours": contours, "Crazing": crazing, "Orbits": orbits, "Swirl": swirl, "Filings": filings, "Tendrils": tendrils,
             "Tussock": tussock, "Spillikins": spillikins, "Drizzle": drizzle, "Lace": lace,
             "Trellis": trellis, "PaperChains": paperchains, "Rails": rails, "Telegraph": telegraph, "Fronds": fronds,
             "Brambles": brambles, "Geese": geese, "Rigging": rigging, "Score": score, "Tracery": tracery,
             "Clockwork": clockwork, "Pinwheels": pinwheels, "Butterflies": butterflies, "Lampions": lampions, "Flames": flames,
             "Lightning": lightning, "Steam": steam, "Pawprints": pawprints, "Ammonites": ammonites, "Labyrinths": labyrinths}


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
