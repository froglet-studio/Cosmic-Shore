"""Inside every living cell small machines walk. Each has two feet, a long twisted stalk and a load on its back, and it goes along a hollow track
one foot over the other. Here the load is the core, in a harness, and three of them haul it together along the great track that rings the cell,
every one caught at its own point in the stride. Hollow bubbles wait on a cable round each pole for a walker of their own.
"""
import math

import numpy as np

import bodies as B
import detail as D
import ground as G
import land
import world as W

KEY = "thehaul"
SEED = 1985
NAME = "The Haul"
DESCRIPTION = "Three giant walkers haul the core along a great hollow track. Weave between their legs as they stride, dive into the track where a plate is missing, race round inside it, then swing out to a pole and thread the bubbles on their cable."
PARTS = {"nucleus": "Mindtheback", "membrane": "Bodyworks", "cytoplasm": ("Solution", "streams"), "sky": "Highwheelers"}
ORIGIN = {
    "maker": "the walkers, which live in the cell and carry what it needs from one side to the other",
    "today": "the world lays them in mid stride",
    "needs": "a creature that walks along a tunnel wall with its load behind it, and a core that can be moved",
}
FEET, STALK, TRACK = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]      # feet and legs; stalks, straps and loads; the tracks
MAIN = W.unit([0.24, 0.90, -0.36])                          # what the great track turns about


class Track:
    """A hollow track that rings the cell: thirteen rows of paired blocks, each row a little ahead of the last."""

    def __init__(self, axis, radius, girth, wave, phase):
        self.axis, self.radius, self.girth, self.wave, self.phase = W.unit(axis), radius, girth, wave, phase
        self.x, self.y = W.tangent_pair(self.axis)

    def at(self, a):
        d = self.x * math.cos(a) + self.y * math.sin(a) + self.axis * self.wave * math.sin(2 * a + self.phase)
        return W.unit(d) * (self.radius + 26 * math.sin(3 * a + self.phase))

    def frame(self, a):
        """(middle, forward, away from the core, to the side)"""
        p = self.at(a)
        go = W.unit(self.at(a + 0.01) - self.at(a - 0.01))
        up = W.unit(p)
        up = W.unit(up - go * float(up @ go))
        return p, go, up, np.cross(go, up)

    def lay(self, w, rows, gap, dom=TRACK):
        w.part = "track"
        n = int(math.tau * self.radius / 43)
        for i in range(n):
            for k in range(rows):
                a = (i + k * 3.0 / rows) * math.tau / n
                if gap(i, k):
                    continue
                p, go, up, side = self.frame(a)
                b = k * math.tau / rows
                o = up * math.cos(b) + side * math.sin(b)
                w.plate(p + o * self.girth, o, go, (math.tau * self.girth / rows * 0.84, 3.2, 37), W.BLUE if i % 3 == 0 else dom)


def ball(w, c, size, n, dom, flat=0.0, along=None, pale=5):
    for i, d in enumerate(W.fibonacci(n)):
        s = size * (1.0 + flat * (abs(float(d @ along)) if along is not None else 0))
        w.plate(c + d * s, d, W.tangent_pair(d)[0], (size * 3.1 / math.sqrt(n), 8, size * 3.1 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def walker(w, track, a, stride, load, reach, big=2.0):
    """One walker on the inner face of `track` at angle a. `stride` runs 0 to 1: how far the hind foot has swung to the front.
    `load` is the middle of what it carries and `reach` how far from there its straps take hold."""
    p, go, up, side = track.frame(a)
    face = lambda ahead, off: (lambda f: f[0] - f[2] * (track.girth + off) + f[3] * 0)(track.frame(a + ahead / track.radius))
    down = up                                                     # its feet point away from the core
    step = 176 * big
    planted = face(0, 30 * big)
    swing = face(step * math.cos(math.pi * (1 - stride)), (30 + 120 * math.sin(math.pi * stride)) * big) + side * 30 * big * math.sin(math.pi * stride)
    hip = p - up * (track.girth + 196 * big) + go * step * 0.42 * (stride - 0.35)
    w.part = "foot"
    for c, lift in ((planted, 0.0), (swing, math.sin(math.pi * stride))):
        toe = W.unit(go * (1 - 0.5 * lift) + down * (0.35 - 0.9 * lift))
        ball(w, c, 27 * big, 52, FEET, 1.15, toe)
        for s in (-1, 1):                                         # the switch that grips: two short claws below
            w.rod([c + down * 30 * big + side * s * 22 * big + (down * 30 + toe * 14) * big * t for t in (0, 0.5, 1)], 13 * big, 11 * big, 18 * big, W.BLUE, normal=side)
        heel = c - down * 34 * big
        knee = (heel + hip) / 2 + go * 62 * big * (1 if lift else -0.5)
        w.part = "leg"
        w.rod(B.bezier([heel, knee, hip], 22), 36 * big, 27 * big, 13 * big, lambda i, n: W.BLUE if i % 5 == 4 else FEET, normal=side, taper=lambda t: 1.15 - 0.3 * t)
        w.part = "foot"
    w.part = "stalk"
    hold = load + W.unit(hip - load) * reach
    line = B.bezier([hip, hip - up * 14 * big - go * 60, (hip + hold) / 2 - go * 40 * big, hold], 24)
    n = len(line)
    for s in (0, 1):
        P = []
        for i in range(n):
            t = i / (n - 1)
            f = W.unit(line[min(i + 1, n - 1)] - line[max(i - 1, 0)])
            u = W.unit(np.cross(f, side))
            q = 6.0 * t + s * math.pi
            P.append(line[i] + (u * math.cos(q) + side * math.sin(q)) * 23 * big)
        w.rod(P, 28 * big, 16 * big, 23, lambda i, m: W.BLUE if i % 6 == 0 else STALK, normal=lambda c, L=line: c - L[int(np.argmin(((L - c) ** 2).sum(1)))] + 1e-3 * side)
    w.part = "hub"                                                # the joint the two legs swing from
    for i, o in enumerate(W.fibonacci(40)):
        w.plate(hip + o * 30 * big, o, W.tangent_pair(o)[0], (15 * big, 9, 15 * big), W.BLUE if i % 4 == 0 else STALK)
    w.part = "strap"                                              # the harness: straps that spread from the stalk half way round the load
    d = W.unit(hold - load)
    x, y = W.tangent_pair(d)
    for k in range(9):
        b = k * math.tau / 9 + a
        o = x * math.cos(b) + y * math.sin(b)
        w.rod([load + W.unit(d * math.cos(f) + o * math.sin(f)) * (reach + 34 * math.exp(-f / 0.12)) for f in np.linspace(0.05, 0.98, 18)], 27, 11, 26, lambda i, n: W.BLUE if i % 5 == 2 else STALK, normal=lambda c: c - load, taper=lambda t: 1.25 - 0.5 * t)
    return hold


def bubble(w, c, size, face):
    """A hollow load with one round door in it."""
    w.part = "bubble"
    n = int(4 * math.pi * size * size / 34 ** 2)
    for i, d in enumerate(W.fibonacci(n)):
        if d @ face > 0.70:
            continue
        w.plate(c + d * size, d, W.tangent_pair(d)[0], (30, 4, 30), W.BLUE if i % 6 == 0 else STALK)
        if i % 13 == 0:
            w.rod([c + d * (size + 6 + 44 * t) for t in (0, 0.5, 1)], 8, 8, 20, TRACK)
            w.plate(c + d * (size + 58), d, W.tangent_pair(d)[0], (20, 9, 20), TRACK)
    x, y = W.tangent_pair(face)
    w.rod([c + (face * 0.71 + (x * math.cos(t) + y * math.sin(t)) * 0.70) * size for t in np.linspace(0, math.tau, 26)], 14, 14, 22, W.BLUE, normal=face)
    w.sow(c - face * size * 0.6, face, W.BASKET)


def garland(w, pole, lat, radius, phase, count):
    """A twisted cable round one pole, with bubbles threaded on it."""
    x, y = W.tangent_pair(pole)

    def at(a):
        u = lat + 0.10 * math.sin(3 * a + phase)
        return ((x * math.cos(a) + y * math.sin(a)) * math.cos(u) + pole * math.sin(u)) * (radius + 60 * math.sin(2 * a + phase))

    w.part = "cable"
    n = 190
    for s in (0, 1):
        P = []
        for i in range(n + 1):
            a = i * math.tau / n
            p, go = at(a), W.unit(at(a + 0.01) - at(a - 0.01))
            u = W.unit(np.cross(go, p))
            v = np.cross(u, go)
            q = 26 * a + s * math.pi
            P.append(p + (u * math.cos(q) + v * math.sin(q)) * 15)
        w.rod(P, 17, 11, 24, W.BLUE if s else TRACK, normal=lambda c: c)
    for j in range(count):
        a = (j + 0.5) * math.tau / count + phase
        p, go = at(a), W.unit(at(a + 0.01) - at(a - 0.01))
        size = 96 + 22 * math.sin(2.3 * j + phase)
        o = W.unit(np.cross(go, p)) * (1 if j % 2 else -1)
        bubble(w, p + W.unit(p) * (size + 30) * (1 if radius < 850 else -1), size, W.unit(o + go * 0.4))


def build(w):
    great = Track(MAIN, 1030, 94, 0.13, 0.4)
    great.lay(w, 13, lambda i, k: (i % 24 in (9, 10, 11) and k in (4, 5, 6, 7, 8)))
    zero = np.zeros(3)
    for j in range(3):
        a = 0.35 + j * math.tau / 3
        walker(w, great, a, (0.08, 0.90, 0.80)[j], zero, 450)
        for q in (0.45, -0.45):
            p, _go, up, side = great.frame(a + 1.05 + q)
            w.sow(p - up * 200, side, W.WATER)
    garland(w, MAIN, 0.80, 800, 0.3, 5)
    garland(w, -MAIN, 0.80, 900, 1.9, 6)
    w.part = "net"
    for i, d in enumerate(W.fibonacci(190)):                      # what the core is wrapped in: a loose net of flat links
        x, y = W.tangent_pair(d)
        for k in range(3):
            o = x * math.cos(k * math.tau / 3 + i) + y * math.sin(k * math.tau / 3 + i)
            w.plate(d * 441 + o * 17, d, o, (11, 7, 32), W.BLUE if k == 0 else TRACK)
        if i % 3 == 0:
            w.sow(d * 428, d, (W.BED, W.CLIMB)[i // 3 % 2])
    B.plots(w, W.LEDGE, 10, parts=("track",))
    land.first(w, "hub")


_T = Track(MAIN, 1030, 94, 0.13, 0.4)
_n = lambda v: [int(round(x)) for x in v]


def _on(a, ahead, high, off):
    p, go, up, side = _T.frame(a)
    return _n(p + go * ahead + up * high + side * off)


SHOTS = {
    "stride": {"pos": _on(0.35 + math.tau / 3, 170, -300, 470), "target": _on(0.35 + math.tau / 3, 170, -270, 0), "fov": 104},
    "whole": {"pos": _n(W.unit(MAIN * 0.90 + _T.x * 0.42) * 1168), "target": [0, 0, 0], "fov": 114},
    "inside": {"pos": _on(3.4, 0, 0, 0), "target": _on(3.8, 0, 10, 0), "fov": 100},
    "between": {"pos": _on(0.35 + 0.75, 0, -330, 90), "target": _on(0.35, 0, -270, 0), "fov": 100},
}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Radiolarian", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Tendril", "element": "Space", "count": 4, "cap": 5, "sites": W.WATER, "scale": 0.5},
    {"species": "Anemone", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Phage", "Charge"), ("Phage", "Time"), ("Spore", "Space"), ("Wisp", "Space"), ("Glasscud", "Space"))]
HIVES = []
