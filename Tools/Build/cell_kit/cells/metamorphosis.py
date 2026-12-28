"""A floor that flies away. Below lies a paved court of plain diamond slabs. Where the court turns up round the core its joints begin to
bend; a little higher every slab is a bird locked wing to wing among its neighbours, no gap between them; higher still the birds come
loose, take their true shape, and pour out of the top as a flock.

One edge makes it all: each slab has the same bent line on its four sides, turned over, so whatever the line does the slabs still fit.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "metamorphosis"
SEED = 41
NAME = "Metamorphosis"
DESCRIPTION = "A paved court curves up into a spout, and on the way its slabs turn into birds. Skim the court, climb the wall as the joints bend, then burst out through the gaps with the flock."
ORIGIN = {
    "maker": "a colony of flat birds that rest locked edge to edge, as scales do, and leave from the top when the wall is full",
    "today": "the world lays it whole; swifts, terns and herons fly out of the spout",
    "needs": "a colony whose resting members fit together into a surface, and that sheds them one row at a time",
}
ROUND = 9                                   # slabs in a ring
B = math.pi / ROUND                          # half a slab's width, as an angle round the axis
A = B / 2.4                                  # half its length, on the same scale
AX = W.unit([0.20, 1.0, 0.12])
EX, EZ = W.tangent_pair(AX)
# the court and the spout, from the rim in: distance from the axis, height
PROFILE = np.array([(1010, -545), (900, -540), (780, -505), (670, -425), (590, -300), (545, -130), (535, 40), (560, 220), (610, 390), (690, 560), (790, 700), (880, 750)], float)
# the bent side, from the tail to the wing tip, and the same points on the straight side of a plain slab
BENT = np.array([(-1, 0), (-1.36, .10), (-.56, .085), (-.32, .42), (.20, .78), (.02, .90), (-.80, .92), (0, 1)])
PLAIN = np.array([(s - 1, s) for s in (0, .10, .16, .42, .72, .84, .90, 1)])
# a true bird's rear and front edges, point for point: forked tail, swept wing, a head on a neck
REAR = np.array([(-1.05, 0), (-1.95, .17), (-.95, .09), (-.28, .13), (-.12, .45), (-.42, .78), (-.98, 1.06), (-.92, 1.10)])
FRONT = np.array([(-.92, 1.10), (-.20, .84), (.34, .58), (.52, .36), (.60, .13), (.95, .085), (1.42, .07), (1.62, 0)])


def _spline():
    n = np.r_[0, np.cumsum(np.linalg.norm(np.diff(PROFILE, axis=0), axis=1))]
    t = np.linspace(0, n[-1], 3000)
    r, y = (np.interp(t, n, PROFILE[:, k]) for k in (0, 1))
    k = np.hanning(301) / np.hanning(301).sum()
    pad = lambda v: np.r_[2 * v[0] - v[150:0:-1], v, 2 * v[-1] - v[-2:-152:-1]]
    r, y = np.convolve(pad(r), k, "valid"), np.convolve(pad(y), k, "valid")
    q = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(y)) / ((r[1:] + r[:-1]) / 2))]
    return q, r, y


Q, R, Y = _spline()
ROWS = int(Q[-1] / A)


def on(q, th):
    r, y = np.interp(q, Q, R), np.interp(q, Q, Y)
    return (EX * math.cos(th) + EZ * math.sin(th)) * r + AX * y


def rise(x, a, b):
    x = min(1, max(0, (x - a) / (b - a)))
    return x * x * (3 - 2 * x)


BEND = lambda q: rise(q / Q[-1], 0.20, 0.50)             # how far the joints have bent
FREE = lambda q: rise(q / Q[-1], 0.55, 0.86)             # how far a bird is out of the wall


class Bird:
    def __init__(self, k, m, rng):
        self.q, self.th, self.dom = (k + 1) * A, m * B, W.TEAMS[m % 3]
        self.free = f = FREE(self.q)
        q, th = self.q, self.th
        fwd = W.unit(on(q + 0.01, th) - on(q - 0.01, th))
        side = -EX * math.sin(th) + EZ * math.cos(th)
        out = np.cross(side, fwd)
        if out @ on(q, th) < 0:
            out = -out
        self.out = out
        r = np.interp(q, Q, R)
        lift = f * ((80, 0, -50)[m % 3] + rng.normal() * 14)
        at = on(q, th) + out * lift + side * f * rng.normal() * 16 + fwd * f * rng.normal() * 18
        yaw, bank, pitch = f * (0.35 + 0.16 * rng.normal()), f * 0.28 * rng.normal(), f * 0.20 * rng.normal()
        fwd, side = fwd * math.cos(yaw) + side * math.sin(yaw), side * math.cos(yaw) - fwd * math.sin(yaw)
        fwd, out = fwd * math.cos(pitch) + out * math.sin(pitch), out * math.cos(pitch) - fwd * math.sin(pitch)
        side, out = side * math.cos(bank) + out * math.sin(bank), out * math.cos(bank) - side * math.sin(bank)
        size = r * (1 - 0.24 * f)
        self.at, self.fwd, self.side, self.up = at, fwd, side, out
        self.a, self.b = A * size, B * size * (1 - 0.10 * f)
        self.flap = f * 0.62 * math.sin(1.9 * k + 2.1 * m) + f * 0.12

    @classmethod
    def loose(cls, at, fwd, up, size, dom, flap):
        """A bird on the wing, anywhere."""
        b = cls.__new__(cls)
        b.q, b.th, b.free, b.dom, b.at, b.flap = Q[-1], 0.0, 1.0, dom, at, flap
        b.fwd = W.unit(fwd)
        b.up = b.out = W.unit(up - b.fwd * (up @ b.fwd))
        b.side = np.cross(b.up, b.fwd)
        b.a, b.b = A * size, B * size * 0.9
        return b

    def p(self, x, y):
        """A point of the bird, in halves of its length and width."""
        f = min(1, self.free * 4)
        wall = on(self.q + x * A, self.th + y * B) if f < 1 else 0
        if f == 0:
            return wall
        h = abs(y) * self.b
        droop = self.flap * h * (0.6 + 0.4 * abs(y))
        loose = self.at + self.fwd * x * self.a + self.side * y * self.b * math.cos(self.flap) + self.up * droop
        return wall * (1 - f) + loose * f

    def outline(self):
        """Rear edge (tail to tip) and front edge (tip to beak) of the near half."""
        def side(p):
            return p * [1, 1]
        bend = [BEND(self.q + x * A) for x, _ in PLAIN]
        rear = np.array([a + (b - a) * t for a, b, t in zip(PLAIN, BENT, bend)])
        bend = [BEND(self.q + (x + 1) * A) for x, _ in PLAIN]
        front = np.array([(a + (b - a) * t) * [1, -1] + [1, 1] for a, b, t in zip(PLAIN, BENT, bend)])
        f = rise(self.free, 0.05, 0.7)
        return rear + (REAR - rear) * f, front + (FRONT - front) * f


def spans(poly, y):
    """Where the line at y crosses the half bird, as pairs."""
    xs = []
    for a, b in zip(poly, np.roll(poly, -1, 0)):
        if (a[1] <= y) != (b[1] <= y):
            xs.append(a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]))
    xs.sort()
    return list(zip(xs[::2], xs[1::2]))


JOINT = 5.0


def inside(poly, y0, y1):
    """The stretch of the half bird that is inside its outline at every height from y0 to y1: what one straight strip may cover."""
    got = spans(poly, (y0 + y1) / 2)
    for y in (y0 + 1e-4, y1 - 1e-4):
        here = spans(poly, y)
        got = [(max(a, c), min(b, d)) for a, b in got for c, d in here if min(b, d) > max(a, c)]
    return got


def joints(w, bird, z, edges):
    """The pale line round a slab, or a loose bird's own rim."""
    for e in edges:
        pts = [bird.p(x, z * y) for x, y in e]
        if BEND(bird.q) < 0.03:
            pts = [pts[0] + (pts[-1] - pts[0]) * t for t in np.linspace(0, 1, 5)]
        for a, b in zip(pts, pts[1:]):
            n = np.linalg.norm(b - a)
            m = max(1, round(n / 58))
            for i in range(m):
                if n / m > 11:
                    w.plate(a + (b - a) * (i + 0.5) / m, bird.up if bird.free else bird.out, b - a, (JOINT, 7.0, n / m - 7.0), W.BLUE if bird.free < 0.3 else bird.dom)


def slab(w, bird, lanes):
    rear, front = bird.outline()
    poly = np.r_[rear, front[1:]]
    f = bird.free
    w.part = "joint"
    for z in (1, -1):
        joints(w, bird, z, [rear] if f < 0.04 else [rear, front])
    w.part = "slab" if BEND(bird.q) < 0.05 else "bird" if f > 0.05 else "locked"
    top = poly[:, 1].max()
    if f > 0.3:                                          # a loose bird has a back, from beak to tail
        for x0, x1, wide in ((-0.95, 0.10, 22), (0.10, 0.92, 24), (0.94, 1.50, 15)):
            a, b = bird.p(x0, 0), bird.p(x1, 0)
            w.plate((a + b) / 2 + bird.up * 5, bird.up, b - a, (wide, 9, np.linalg.norm(b - a) - 2), W.BLUE)
    for z in (1, -1):
        body = 0.085 if BEND(bird.q) > 0.5 else 0
        cuts = [0, body] if body and f <= 0.3 else [body]
        cuts = cuts + [body + (top - body) * (i + 1) / lanes for i in range(lanes)]
        for y0, y1 in zip(cuts, cuts[1:]):
            mid = (y0 + y1) / 2
            for lo, hi in inside(poly, y0, y1):
                a, b = bird.p(lo, z * mid), bird.p(hi, z * mid)
                full = np.linalg.norm(b - a)
                long = full - 2 * JOINT
                if long < 6:
                    continue
                x = (lo + hi) / 2
                across = bird.p(x, z * y1) - bird.p(x, z * y0)
                n = np.cross(across, b - a) * z
                m = max(1, math.ceil(long / 62))
                for j in range(m):
                    ends = [lo + (hi - lo) * (JOINT + (j + e) * long / m) / full for e in (0, 1)]        # the court widens outward
                    wide = min(np.linalg.norm(bird.p(e, z * y1) - bird.p(e, z * y0)) for e in ends) - 2.2
                    w.plate(a + (b - a) * (JOINT + (j + 0.5) * long / m) / full, n, b - a, (wide, 3.4, long / m - 1.6), bird.dom)


def rows(w, rng):
    for k in range(ROWS - 1):
        for m in range(k % 2, 2 * ROUND, 2):
            bird = Bird(k, m, rng)
            if bird.free > 0.5 and rng.random() < 0.4 * bird.free - 0.1:          # the flock thins as it spreads
                continue
            slab(w, bird, 8 if bird.free < 0.3 else 7)


HOME = np.array([(930, 500), (1000, 290), (1030, 60), (1025, -160), (985, -350)], float)        # the way back down, outside the spout


def beds(w):
    """Ground for the plants: moss and thistles in the court, climbers up the wall, beards from its underside."""
    for k in range(0, ROWS - 1):
        for m in range(k % 2, 2 * ROUND, 2):
            q, th = (k + 1) * A, m * B
            if FREE(q) > 0.05:
                continue
            at = on(q, th)
            fwd = W.unit(on(q + 0.01, th) - on(q - 0.01, th))
            out = np.cross(-EX * math.sin(th) + EZ * math.cos(th), fwd)
            up = out if out @ AX > 0 else -out                          # the face the sky sees
            if k < 6:
                w.sow(at + up * 4, up, W.BED)
                if k % 2:
                    w.sow(at - up * 4, -up, W.WATER)
            elif (k + m) % 3 == 0:
                w.sow(at + up * 4, up, W.CLIMB)


def homing(w, rng):
    """The flock comes round the outside and drops back to the rim of the court, where the next slabs are laid."""
    for k, (r, y) in enumerate(HOME):
        dr, dy = np.gradient(HOME, axis=0)[k]
        for m in range(8):
            th = (m + 0.5 * (k % 2)) * math.tau / 8 + rng.normal() * 0.07
            out, side = EX * math.cos(th) + EZ * math.sin(th), -EX * math.sin(th) + EZ * math.cos(th)
            fwd = W.unit(out * dr + AX * dy) + side * (0.75 + 0.15 * rng.normal())
            up = out + AX * 0.25 + side * 0.25 * rng.normal()
            at = out * (r - 30 * rng.random()) + AX * (y + 40 * rng.normal())
            at = at * min(1, 1050 / np.linalg.norm(at))
            slab(w, Bird.loose(at, fwd, up, rng.uniform(400, 480), W.TEAMS[(m + k) % 3], 0.55 * math.sin(2.3 * m + 1.7 * k) + 0.1), 6)


def shoal_of_slabs(w):
    """The core wears the same court in small, still flat: what every bird was."""
    n = 18
    b = math.pi / n
    a = b / 1.5
    w.part = "ground"
    for k in range(-7, 8):
        for m in range(k % 2, 2 * n, 2):
            def at(i, j):
                u, th = (k + i) * a, (m + j) * b                       # equal angles at every latitude
                return (AX * math.tanh(u) + (EX * math.cos(th) + EZ * math.sin(th)) / math.cosh(u)) * 446
            D.facet(w, [at(-1, 0), at(0, 1), at(1, 0), at(0, -1)], W.TEAMS[m % 3], lane=17, thick=4, inset=3, longest=36)


def build(w):
    rng = np.random.default_rng(SEED)
    rows(w, rng)
    homing(w, rng)
    shoal_of_slabs(w)
    beds(w)


SHOTS = {
    "whole": {"azimuth": 205, "elevation": 24, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 78},
    "above": {"azimuth": 60, "elevation": 48, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 74},
    "court": {"pos": [900, -250, 330], "target": [420, -330, -160], "fov": 84},
    "wall": {"pos": [900, 80, 420], "target": [420, 90, 40], "fov": 82},
    "inside": {"pos": [250, 640, 330], "target": [-480, 330, -120], "fov": 88},
}
PARTS = {"nucleus": "Pillarbox", "membrane": "Seacliff", "cytoplasm": ("Bookshop", "streams"), "sky": "Settled"}
FLORA = [
    {"species": "Thistledown", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 1.0},
    {"species": "StarMoss", "element": "Time", "count": 12, "cap": 16, "sites": W.BED, "scale": 1.6},
    {"species": "Tendril", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Swift", "Space"), ("Tern", "Time"), ("Heron", "Time"), ("Hummingbird", "Charge"), ("Silkmoth", "Mass"))]
HIVES = []
