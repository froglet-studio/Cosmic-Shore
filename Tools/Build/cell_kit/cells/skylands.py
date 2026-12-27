"""Nine islands that have come loose and hang over the pits they were pulled out of.

Every island and its pit are one drawing: the same coast, turned up into terraces above and down into a hanging mountain
below, then pressed into the ground beneath as a stepped quarry. Rivers run off the islands' edges and fall all the way home.
Between the pits the ground is farmed: a patchwork of fields, each ploughed its own way, which is how a country looks from the air.
"""
import math

import numpy as np

import detail
import land
import world as W

KEY = "skylands"
SEED = 149
NAME = "Skylands"
DESCRIPTION = "Nine islands float above the pits they were pulled from. Skim the terraces, drop over an edge beside a waterfall, thread the roots beneath, and pull up over a patchwork of ploughed fields."
ORIGIN = {
    "maker": "colonies that quarried the core from below and carried each piece up whole, to live where nothing could reach them",
    "today": "builder colonies carry one prism at a time (BUILDERS_AND_THIEVES 2.4), and standing mass never moves",
    "needs": "a colony that can lift what it has joined together, all at once, and hold it there",
}
GROUND = 452.0
#        towards            reach  floats  peak
ISLES = [(d, r, h, p) for d, r, h, p in zip(
    W.unit(np.array([(0.2, 1, 0.1), (1, 0.15, 0.35), (-0.55, 0.25, 1), (-1, 0.1, -0.35), (0.3, 0.1, -1), (0.45, -1, 0.25),
                     (0.9, -0.62, -0.75), (-0.75, -0.85, -0.45), (0.85, 0.75, -0.6)])),
    (262, 240, 250, 232, 244, 252, 146, 152, 138), (770, 800, 750, 830, 780, 790, 930, 640, 960), (165, 120, 140, 185, 130, 110, 90, 80, 75))]
LINKS = ((0, 8), (8, 1), (1, 6), (6, 5), (5, 7), (7, 3), (3, 2), (2, 0), (4, 8), (4, 6), (3, 0), (7, 4))


class Isle:
    def __init__(self, k):
        (self.d, self.reach, self.r, self.peak), self.k = ISLES[k], k
        self.u, self.v = W.tangent_pair(self.d)
        self.own, self.next, self.last = (W.TEAMS[(k + j) % 3] for j in range(3))
        rng = np.random.default_rng(SEED + k)
        self.wave = [(n, a / n, p) for n, a, p in zip((2, 3, 5, 8), (0.26, 0.30, 0.22, 0.2), rng.uniform(0, math.tau, 4))]
        self.mouths = [rng.uniform(0, math.tau)]
        self.mouths += [self.mouths[0] + 2.3] if self.reach > 180 else []

    def coast(self, a):
        return self.reach * (1 + sum(s * math.sin(n * a + p) for n, s, p in self.wave))

    def at(self, a, out, h):
        """h above the island's shore line; `out` away from its axis."""
        return self.d * (self.r + h) + (self.u * math.cos(a) + self.v * math.sin(a)) * out

    def ring(self, w, f, h, wide, thick, dom, tilt=0.0, step=40, skip=lambda a: False, shift=0.0):
        """A closed line of panes at the fraction f of the coast, lying flat (tilt 0) or standing (tilt 1)."""
        if self.reach * f < 11:
            return
        A = np.linspace(0, math.tau, 181)
        P = np.array([self.at(a, self.coast(a) * f, h(a) if callable(h) else h) for a in A])
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        n = max(5, round(s[-1] / step))
        wide = min(wide, 0.9 * s[-1] / n + 8)
        for i in range(n):
            q = ((i + shift) % n) * s[-1] / n
            a = float(np.interp(q, s, A))
            c = np.array([np.interp(q, s, P[:, j]) for j in range(3)])
            go = np.array([np.interp((q + 2) % s[-1], s, P[:, j]) - np.interp((q - 2) % s[-1], s, P[:, j]) for j in range(3)])
            if skip(a):
                continue
            go = W.unit(go)
            side = W.unit(np.cross(go, self.d))
            w.plate(c, self.d * (1 - tilt) + side * tilt, go, (wide, thick, s[-1] / n * 0.86), dom(a, i) if callable(dom) else dom)

    def top(self, w):
        wet = lambda a: any(abs((a - m + math.pi) % math.tau - math.pi) < 0.17 for m in self.mouths)
        steps = max(4, round(self.reach / 27))
        w.part = "terrace"
        for j in range(steps):
            f = 1 - (j + 0.5) / steps
            h = self.peak * (1 - f) ** 1.5
            self.ring(w, f, h, self.reach / steps * 0.86, 6, W.BLUE if j == 0 else self.own if j % 3 else self.next, 0.12, 40, lambda a, f=f: wet(a) and f > 0.25, 0.5 * (j % 2))
            if j in (1, 3) and self.reach > 150:
                for i in range(5):
                    a = math.tau * i / 5 + j
                    if not wet(a):
                        w.sow(self.at(a, self.coast(a) * f, h + 7), self.d, W.BED if (i + j) % 2 else W.LEDGE)
        w.sow(self.at(0, 0, self.peak + 4), self.d, W.BED)

    def under(self, w):
        """The hanging mountain: beds of rock, each a little narrower, with ribs that run to a point."""
        deep = self.reach * (1.25 if self.reach > 150 else 1.5)
        deep = min(deep, self.r - GROUND - 70)
        rows = max(5, round(deep / 25))
        w.part = "rock"
        for j in range(rows):
            t = (j + 0.5) / rows
            f = 0.98 * (1 - t) ** 0.72 * (1 + 0.09 * math.sin(11 * t + self.k))
            jag = lambda a, t=t: -14 - deep * t - 9 * math.sin(5 * a + self.k) * t
            band = self.last if j % 4 == 1 else self.next if j % 4 == 2 else self.own
            self.ring(w, f, jag, deep / rows * 0.86, 4.5, band, 0.93 - 0.18 * t, 40, shift=0.5 * (j % 2))
        w.part = "root"
        for i in range(9 if self.reach > 150 else 5):
            a = i * W.GOLDEN + self.k
            f = 0.22 + 0.62 * ((i * 0.618) % 1)
            h0 = -14 - deep * (1 - f ** (1 / 0.72)) - 16
            L = 70 + 80 * abs(math.sin(i * 1.9))
            L = min(L, self.r + h0 - GROUND - 40)
            if L < 25:
                continue
            path = [self.at(a + 0.25 * math.sin(4 * x), self.coast(a) * f + 16 * math.sin(5 * x + i), h0 - L * x) for x in np.linspace(0, 1, 9)]
            w.rod(path, 9, 6, 20, W.BLUE if i % 3 == 0 else self.own, normal=self.u, taper=lambda x: 1.2 - 0.9 * x)
            if i % 3 == 1:
                w.sow(self.at(a, self.coast(a) * f, h0 - 6), -self.d, W.CLIMB)

    def falls(self, w):
        """A river from the spring to the edge, then off it: four strands that part as they fall, and the pool they make."""
        for m in self.mouths:
            c = self.coast(m)
            w.part = "river"
            for s in (-1, 0, 1):
                path = [self.at(m + 0.09 * math.sin(7 * x) * (0.5 + 0.5 * x) + s * (15 + 5 * x) / (c * (0.24 + 0.78 * x)), c * (0.24 + 0.78 * x), self.peak * (0.76 - 0.76 * x) ** 1.5 + 6) for x in np.linspace(0, 1, 12)]
                w.rod(path, 12, 5, 25, W.BLUE if s else self.last, normal=self.d)
            w.part = "fall"
            drop = self.r - GROUND - 14
            for s in range(-4, 5):
                path = []
                for x in np.linspace(0, 1, 30):
                    out = 1.03 + 0.20 * math.sqrt(x)
                    path.append(self.at(m + 0.068 * s * (1 + 0.30 * x) * 230 / c, c * out, 4 - drop * x ** 1.25))
                w.rod(path, 14, 4, (34, 44, 39)[s % 3], W.BLUE if s % 3 == 0 else self.last if s % 2 else self.own, normal=lambda p: p - self.d * (p @ self.d), fill=0.80,
                      taper=lambda t: 1.0 - 0.35 * t)
            foot = W.unit(self.at(m, c * 1.23, 4 - drop))
            w.part = "pool"
            for i, rr in enumerate((38, 72, 106)):
                w.ring(foot * (GROUND + 3 + 3 * i), foot, rr, 13, 5, round(math.tau * rr / 27), W.BLUE if i % 2 == 0 else self.last, face="axis")
            u, v = W.tangent_pair(foot)
            for i in range(9):                                           # spray that hangs over it
                a = i * W.GOLDEN
                w.add(foot * (GROUND + 34 + 9 * i) + (u * math.cos(a) + v * math.sin(a)) * (52 - 3 * i), W.frame(foot, u), (6, 6, 12), W.BLUE)

    def pit(self, w):
        """The quarry it came out of, the same coast pressed into the ground."""
        w.part = "pit"
        scale = GROUND / self.r
        for j in range(3):
            f = 0.98 - 0.25 * j
            A = np.linspace(0, math.tau, 121)
            path = [W.unit(self.at(a, self.coast(a) * f / scale * 0.62, 0)) * (GROUND + 26 - 14 * j) for a in A[:-1]]
            w.rod(path, 20, 6, 34, self.own if j % 2 == 0 else self.last, normal=lambda c: c, closed=True)

    def inside(self, d, more=1.0):
        x, y, z = d @ self.u, d @ self.v, d @ self.d
        if z < 0.3:
            return False
        return math.hypot(x, y) / z * GROUND < self.coast(math.atan2(y, x)) * 0.62 * more * GROUND / self.r * self.r / GROUND * 1.0


def fields(w, isles):
    """The farmed ground: about seventy fields, each ploughed one way, with a hedge of light between."""
    from scipy.spatial import cKDTree
    P = detail.scatter(np.random.default_rng(SEED + 40), 74, 0.31)
    tree = cKDTree(P)
    feet = [W.unit(i.at(m, i.coast(m) * 1.23, 4 - (i.r - GROUND - 14))) for i in isles for m in i.mouths]
    w.part = "field"
    for k, d in enumerate(P):
        u, v = W.tangent_pair(d)
        a = k * W.GOLDEN
        x, y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        own = W.TEAMS[k % 3]
        gap = (23, 29, 26)[k % 3]
        for row in range(-6, 7):
            runs, run = [], []
            for s in np.arange(-0.30, 0.301, 0.02):
                p = W.unit(d + x * s + y * row * gap / GROUND)
                dist, near = tree.query(p, 2)
                good = near[0] == k and dist[1] - dist[0] > 0.036 and not any(i.inside(p, 1.16) for i in isles) and all(p @ f < math.cos(0.225) for f in feet)
                if good:
                    run.append(p)
                elif run:
                    runs.append(run)
                    run = []
            runs += [run] if run else []
            for run in runs:
                if len(run) > 2:
                    high = GROUND - 2 + 5 * (row % 2)
                    w.rod([p * high for p in run], 13, 5 + 3 * (row % 2), 33, W.BLUE if row % 6 == 0 else own, normal=lambda c: c)
        if not any(i.inside(d, 1.2) for i in isles) and all(d @ f < math.cos(0.26) for f in feet):
            w.sow(d * (GROUND + 9), d, W.BED if k % 2 else W.BASKET)


def vines(w, isles):
    """What the islands have thrown across to one another: slack vines, hung with leaves."""
    w.part = "vine"
    for i, (p, q) in enumerate(LINKS):
        A, B = isles[p], isles[q]
        rim = lambda I, J: I.at((a := math.atan2(J.d @ I.v, J.d @ I.u)), I.coast(a) * 0.97, 14)
        a, b = rim(A, B), rim(B, A)
        mid = (a + b) / 2
        mid = W.unit(mid) * (np.linalg.norm(a) + np.linalg.norm(b)) / 2 * 0.90
        side = W.unit(np.cross(a, b))
        curve = lambda t: a * (1 - t) ** 2 + 2 * mid * t * (1 - t) + b * t * t
        for s in (0, 1):
            path = [curve(t) + (side * math.cos(9 * t + math.pi * s) + W.unit(mid) * math.sin(9 * t + math.pi * s)) * 9 for t in np.linspace(0.02, 0.98, 60)]
            w.rod(path, 8, 6, 23, A.own if s else B.own, normal=side)
        for j in range(1, 14):
            t = j / 14
            c = curve(t)
            go = W.unit(curve(t + 0.01) - curve(t - 0.01))
            out = side * (1 if j % 2 else -1)
            w.plate(c + out * 27 - W.unit(c) * 6, W.unit(c) + 0.4 * out, out + 0.6 * go, (11, 4, 25), W.BLUE if j % 3 == 0 else A.own if t < 0.5 else B.own)
        if i % 2 == 0:
            w.sow(curve(0.5) * 1.02, W.unit(mid), W.LEDGE)


def crumbs(w, isles):
    """Pieces still on their way up, over every pit."""
    w.part = "crumb"
    room = detail.Room(w)
    for I in isles:
        for i in range(26):
            a = i * W.GOLDEN
            h = GROUND + 60 + (I.r - GROUND + 130) * i / 26
            f = 1.22 + 0.32 * ((i * 0.618) % 1)
            c = W.unit(I.at(a, I.coast(a) * f, 0)) * h
            size = 9 + 11 * ((i * 0.77) % 1)
            if room.free(c, 16):
                R = W.frame(I.u + 0.4 * I.v * math.sin(i), I.d)
                w.add(c, R, (size, size * 0.6, size * 1.3), I.own if i % 3 else W.BLUE)
                w.add(c - I.d * size * 0.8, R, (size * 0.55, size * 0.6, size * 0.7), I.last)


def build(w):
    isles = [Isle(k) for k in range(len(ISLES))]
    for I in isles:
        I.falls(w)
    for I in isles:
        I.top(w)
        I.under(w)
    vines(w, isles)
    for I in isles:
        I.pit(w)
    fields(w, isles)
    crumbs(w, isles)
    grass, heather, rock = W.TEAMS                             # by kind: beds in three teams made every island a striped top
    detail.paint(w, terrace=grass, rock=rock, root=rock, crumb=rock, pit=heather, field=heather, vine=heather, river=W.BLUE, fall=W.BLUE, pool=W.BLUE)


def by(k, a, out, h, a2, out2, h2, fov=82):
    I = Isle(k)
    p = I.at(a, I.coast(a) * out, h)
    return {"pos": p.tolist(), "target": I.at(a2, I.coast(a2) * out2, h2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


M0 = Isle(2).mouths[0]
SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 980, "distance": 0.88, "centreOrigin": True, "fov": 48},
    "isle": by(0, 2.4, 2.0, 210, 2.4, 0.0, -20, 78),
    "fall": by(2, M0 + 0.55, 1.9, -90, M0 - 0.1, 0.95, -110, 84),
    "under": by(1, 2.0, 1.7, -250, 2.0, 0.0, -60, 84),
    "fields": by(4, 4.0, 1.7, -190, 4.0, 0.1, -330, 88),
}
PARTS = {"nucleus": "Castle", "membrane": "Tieddown", "cytoplasm": ("Desertisland", "streams"), "sky": "Nothingtoday"}
FLORA = [
    {"species": "AirPlant", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.0},
    {"species": "Frond", "element": "Time", "count": 12, "cap": 16, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Haircap", "element": "Space", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.9},
    {"species": "RockJasmine", "element": "Time", "count": 14, "cap": 20, "sites": W.BED, "scale": 2.6},
    {"species": "Spire", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.4},
    {"species": "BeardLichen", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Llareta", "element": "Mass", "count": 7, "cap": 10, "sites": W.BASKET, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Tern", "Space"), ("Glasscud", "Mass"), ("Dragonfly", "Charge"), ("Plowsnout", "Space"), ("Beetle", "Time"))]
HIVES = []
