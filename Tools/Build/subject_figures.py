"""Four plants that are the subject of a cell, drawn: one function each, returning a finished flora_figure.Figure.

They are drawn at a fifth of the size a cell plants them (PlantScale 5 as Time or Charge, 2.5 as Space), so the numbers
below are the cell's own units over K. The frame here is a surveyor's: x runs along the ground, z is up from the
crystal. `figure` turns it to the plant's own, where +y is up and z is the way the form lies.

    python3 Tools/Build/subject_figures.py [species ...] [--elements]    # pictures, and each figure's numbers
"""
from __future__ import annotations

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flora_figure import TAU, Figure, W  # noqa: E402

K = 5.0
ROOM = 6.6              # what the crystal needs around it (flora_figure.problems)
GROUND = 424.0          # the radius of the ground these stand on: a cell's core, and a little
Z = np.array([0.0, 0, 1])


class Sketch:
    """Prisms in the surveyor's frame, in cell units."""

    def __init__(self):
        self.p = []

    def chain(self, pts, width, height, normal, part, root=False, fill=0.86, taper=None):
        """A prism between each point and the next. `normal` is a vector or a function of the point."""
        n = len(pts) - 1
        for i in range(n):
            a, b = np.asarray(pts[i], float), np.asarray(pts[i + 1], float)
            k = taper(i / max(1, n - 1)) if taper else 1.0
            mid = (a + b) / 2
            self.p.append((mid, b - a, normal(mid) if callable(normal) else normal,
                           (width * k, height * k, np.linalg.norm(b - a) * fill), part, root and i == 0))

    def plate(self, at, along, normal, size, part):
        self.p.append((np.asarray(at, float), along, normal, size, part, False))

    def figure(self):
        f = Figure()
        turn = lambda v: np.array([v[1], v[2], v[0]])
        for at, along, normal, size, part, root in self.p:
            f.plate(turn(at) / K, turn(normal), turn(W.unit(along)), np.array(size) / K, part, root)
        return f


def venus_basket(ribs=10, H=560.0, R=112.0, hoops=26, lean=66.0):
    """A glass sponge: a woven basket with ledges winding up its outside and a frilled mouth, the crystal in its foot."""
    g = Sketch()
    low = -74.0                                    # the basket's foot, below the crystal

    def rad(t):
        return 14 + (R - 14) * math.sin(math.pi / 2 * min(1, t / 0.55)) ** 0.75 * (1 - 0.2 * max(0, (t - 0.6) / 0.4) ** 1.5)

    def mid(t):
        return np.array([lean * math.sin(2.3 * t) * t, 0, low + H * t])

    def at(t, a, out=0.0):
        return mid(t) + (rad(t) + out) * np.array([math.cos(a), math.sin(a), 0])
    ray = lambda a: np.array([math.cos(a), math.sin(a), 0.0])
    ts = np.linspace(0, 1, hoops + 1)
    seat = min(range(hoops), key=lambda j: abs(mid(ts[j])[2]))       # the hoop level with the crystal
    half = TAU / ribs / 2
    for k in range(ribs):
        a, o = k * TAU / ribs, ray(k * TAU / ribs)
        for j in range(hoops):
            g.chain([at(ts[j], a), at(ts[j + 1], a)], 5.4, 4.2, o, "rib", root=j == seat)
        L = [at(1, a) + o * 7 + Z * 4]
        for i in range(1, 4):
            L.append(at(1, a) + o * 16 * i + Z * (20 * i - 5.5 * i * i))
        g.chain(L, 25, 2.8, Z, "frill", taper=lambda t: 1 + 0.35 * t)
        if k % 2 == 0:                             # the sieve over the mouth, open enough to dive through
            g.chain([at(1, a, -5) + Z * 4, mid(1) + (rad(1) * 0.5) * o + Z * 14], 4, 3.4, Z, "sieve")
        for m in range(2):                         # two ledges wind up the outside
            for j in range(4, hoops - 1):
                if (j + m * ribs // 2) % ribs == k and rad(ts[j]) > 45:
                    side = np.array([-math.sin(a), math.cos(a), 0.35])
                    g.plate(at(ts[j] + 0.5 / hoops, a, 17), side, Z, (20, 2.8, 50 * rad(ts[j]) / R), "ledge")
    for j in range(1, hoops + 1, 2):               # hoops: half from either rib
        t = ts[j]
        if rad(t) < 34:
            continue
        for k in range(ribs):
            a, e = k * TAU / ribs, 5.5 / rad(t)
            for m in (-1, 1):
                g.chain([at(t, a + m * e), at(t, a + m * half * 0.97)], 3.6, 3.2, ray(a + m * half / 2), "hoop", fill=0.94)
                if (j // 2 + k) % 2 and rad(t) > 60 and j + 1 <= hoops:     # and the weave across every other pane
                    q = ray(a) * 6
                    g.chain([at(t + 0.018, a + m * half * 0.34) + q, at(ts[j + 1] + 0.002, a + m * half * 0.93) + q], 3.4, 2.8, ray(a), "weave", fill=0.9)
    f = g.figure()
    f.pace = 0.7
    return f.finish(11.5, heart=ROOM)


def helix_line(L, rise=430.0, n=400):
    """The line a twist winds on: straight up out of the ground, then over, until it circles the core. (points, headings)"""
    r, th, ds, P, H = GROUND, 0.0, L / (n - 1), [], []
    for i in range(n):
        u = min(1.0, i * ds / rise)
        lean = math.pi / 2 * u * u * (3 - 2 * u)
        up, along = np.array([math.sin(th), 0, math.cos(th)]), np.array([math.cos(th), 0, -math.sin(th)])
        P.append(up * r - Z * GROUND)
        H.append(up * math.cos(lean) + along * math.sin(lean))
        r += math.cos(lean) * ds
        th += math.sin(lean) * ds / r
    return np.array(P), np.array(H)


def twin_helix(turns=4.4, L=1180.0, R=74.0, rungs=36):
    """Two strands wound round one line, half of each rung grown from either: it climbs, leans over and rides the core's curve."""
    g = Sketch()
    P, H = helix_line(L)
    across, n = np.array([0.0, 1, 0]), len(P) - 1
    groove = 2.45                                  # one side of the twist is wider than the other, as in the real thing

    def line(t):
        i = min(n - 1, int(t * n))
        f = t * n - i
        return P[i] * (1 - f) + P[i + 1] * f, W.unit(H[i] * (1 - f) + H[i + 1] * f)

    def at(t, turn):
        c, z = line(t)
        r = (44 + (R - 44) * min(1, t * 6) ** 0.8) * (1 - 0.45 * max(0, (t - 0.82) / 0.18) ** 2)
        q = t * turns * TAU + turn
        return c + r * (np.cross(across, z) * math.cos(q) + across * math.sin(q))
    ts = np.linspace(0, 1, rungs * 2 + 1)
    for turn in (0.0, groove):
        for i in range(len(ts) - 1):
            a, b = at(ts[i], turn), at(ts[i + 1], turn)
            g.chain([a, b], 19 if ts[i] > 0.08 else 12, 6.5, W.unit((a + b) / 2 - line((ts[i] + ts[i + 1]) / 2)[0]), "strand", root=i == 0, fill=0.9)
        for k in range(1, rungs):
            a, b = at(ts[2 * k], turn), at(ts[2 * k], groove - turn)
            c, z = line(ts[2 * k])
            o, middle = W.unit(a - c), (a + b) / 2
            s = 9 / np.linalg.norm(middle - a)
            g.chain([a + (middle - a) * s, a + (middle - a) * 0.95], 8, 5, z, "rung", fill=0.96)
            g.plate(a + o * 15, o, z, (6, 15, 17), "fin")
    f = g.figure()
    f.faces, f.pace = True, 0.36
    return f.finish(10.5, heart=ROOM, foot=2.0)


def aurora(half=360.0, high=470.0, fold=92.0, step=13.5):
    """A curtain of light: a runner winds over the ground both ways from the crystal, and each joint sends up a ribbon."""
    g = Sketch()

    def lane(s):
        return fold * math.sin(s / half * 6.6) * (0.35 + 0.65 * min(1, abs(s) / 150)) + 24 * math.sin(s / half * 15)

    def ground(s):
        d = W.unit([math.tan(s / GROUND), math.tan(lane(s) / GROUND), 1])
        return d * GROUND - Z * GROUND, d
    for sign in (-1, 1):
        along = [sign * 42.0]                      # the middle is a gate, with the crystal in it
        while abs(along[-1]) < half:
            s = along[-1]
            along.append(s + sign * step / math.hypot(1, lane(s + sign) - lane(s)))
        spots = [ground(s) for s in along]
        g.chain([p + d * 3 for p, d in spots], 8, 6, lambda q: W.unit(q + Z * GROUND), "runner", root=True, fill=0.9)
        for k in range(1, len(along) - 1, 2):
            (p, d), s = spots[k], along[k]
            go = spots[k + 1][0] - spots[k - 1][0]
            tall = high * (0.55 + 0.45 * math.cos(s / half * 1.9)) * (1 + 0.10 * math.sin(s * 0.045))
            face, n = W.unit(np.cross(go, d)), max(4, round(tall / 42))
            up = [p + d * (12 + tall * v) + face * 30 * math.sin(v * 2.9 + s * 0.016) * v + W.unit(go) * 10 * math.sin(v * 3 + s * 0.01) * v
                  for v in np.linspace(0, 1, n + 1)]
            g.chain(up, np.linalg.norm(go) * 0.8, 2.8, face, "ribbon", fill=0.9,
                    taper=lambda t: 0.92 + 0.25 * math.sin(t * 2.4) - 0.72 * max(0, (t - 0.6) / 0.4) ** 1.6)
    f = g.figure()
    f.faces, f.pace = True, 0.6
    return f.finish(10.5, heart=ROOM, foot=2.0)


def sea_fan(high=640.0, wide=720.0, step=17.0, twigs=2600, seed=8):
    """A lace fan: twigs reach for free water in a plane, and every branch is as thick as the twigs it carries."""
    rng = np.random.default_rng(seed)
    a, r = rng.uniform(-1.25, 1.25, twigs), np.sqrt(rng.uniform(0.05, 1, twigs))
    lobes = 1 + 0.10 * np.cos(5 * a + 1.0)
    goal = np.column_stack([np.sin(a) * r * wide / 2 * lobes, 110 + np.cos(a) * r * lobes * (high - 110)])
    for x, y in ((-0.22 * wide, 0.56 * high), (0.20 * wide, 0.74 * high)):      # two windows a vessel can dive through
        goal = goal[np.hypot(goal[:, 0] - x, goal[:, 1] - y) > 70]
    pos, parent = [np.array([0.0, 36 + step * k]) for k in range(5)], [-1, 0, 1, 2, 3]
    live = np.ones(len(goal), bool)
    for _ in range(90):
        P = np.array(pos)
        if not live.any():
            break
        near = np.linalg.norm(goal[live][:, None] - P[None], axis=2).argmin(1)
        pulls = {}
        for q, n in zip(goal[live], near):
            pulls.setdefault(int(n), []).append(W.unit(q - P[n]))
        before = len(pos)
        for n, v in pulls.items():
            q = P[n] + W.unit(np.sum(v, axis=0) + rng.normal(size=2) * 0.08) * step
            if np.linalg.norm(np.array(pos) - q, axis=1).min() > step * 0.8:
                pos.append(q)
                parent.append(n)
        live &= np.linalg.norm(goal[:, None] - np.array(pos)[None], axis=2).min(1) > step * 0.95
        if len(pos) == before:
            break
    load = np.ones(len(pos))
    for n in range(len(pos) - 1, 0, -1):
        load[parent[n]] += load[n]
    place = lambda p: np.array([0.00042 * p[0] ** 2 + 24 * math.sin(p[1] / 170), p[0], p[1]])       # cupped to the current
    g = Sketch()
    for n in sorted(range(1, len(pos)), key=lambda n: -load[n]):       # the thick limbs first, so a twig yields to them
        t = 3.6 + 1.35 * load[n] ** 0.42
        g.chain([place(pos[parent[n]]), place(pos[n])], t, t * 0.66, np.array([1.0, 0, 0]), "branch", root=n == 1)
    f = g.figure()
    f.faces, f.pace = True, 0.5
    return f.finish(7.0, heart=ROOM, foot=2.0)


# species -> (drawing, one line)
SPECIES = {
    "VenusBasket": (venus_basket, "a woven glass basket to dive into, ledges winding up it"),
    "TwinHelix": (twin_helix, "two strands wound together, a rung at every step"),
    "SeaFan": (sea_fan, "a lace fan spread square to the current, with two windows in it"),
    "Aurora": (aurora, "a folded curtain of light with a gate at the crystal"),
}

if __name__ == "__main__":
    import fungi_figures
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
