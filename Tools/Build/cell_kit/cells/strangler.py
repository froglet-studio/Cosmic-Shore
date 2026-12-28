"""Six strangler figs, each a woven tower round a tree that is no longer there.

A strangler starts in another tree's crown and sends its roots down the trunk; where two touch they fuse, so in the end
they are a net. The host dies inside and rots, and what is left is its negative: a hollow net the shape of the trunk,
open from the ground to the crown. The roots do not stop at the foot. They run on over the core and fuse with the next
tree's, so the core itself is being held.
"""
import math

import numpy as np

import detail
import world as W
import wood as T

KEY = "strangler"
SEED = 23
NAME = "Strangler Figs"
DESCRIPTION = "Six woven towers stand round trees that rotted away long ago. Climb the hollow inside a tower, slip out through its windows, and race the root bridges to the next."
ORIGIN = {
    "maker": "a climbing plant that grew down round a taller plant, met itself and fused; the plant inside withered and was grazed away",
    "today": "flora grow by limbs that never join, and a withered plant leaves its prisms as food (ECOSYSTEM.md 26.2); no plant grows on another's body",
    "needs": "a plant that follows standing mass: its growing tips keep to any prism within reach, and two tips of one plant that meet become one",
}
AXES = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
STRANDS = 11                              # each way round
FOOT, HEAD = 448.0, 900.0


def tower(w, d, dom, k, rng):
    """The net: strands wound one way and strands wound the other, one layer over the next, each a single line from the
    crown to the ground. Returns [(surface point at t, the strand's angle, inner or outer)]."""
    u, v = W.tangent_pair(d)
    bend = rng.uniform(0, math.tau, 2)

    def at(a, t, lift=0.0):
        r = 108 + 62 * math.exp(-t / 0.09) + 62 * max(0.0, (t - 0.74) / 0.26) ** 1.6 + 7 * math.sin(3 * a + 5 * t + k) + lift
        c = d * (FOOT + (HEAD - FOOT) * t) + (u * math.sin(2.6 * t + bend[0]) + v * math.sin(3.1 * t + bend[1])) * 24 * math.sin(math.pi * t)
        return c + (u * math.cos(a) + v * math.sin(a)) * r, c
    strands = []
    for hand in (1, -1):
        for i in range(STRANDS):
            a0 = (i + 0.5 * (hand < 0)) * math.tau / STRANDS + rng.uniform(-0.10, 0.10)
            f, g, q = rng.uniform(0, math.tau), rng.uniform(0.05, 0.13), rng.uniform(1.0, 1.5)
            wind = lambda t, a0=a0, f=f, g=g, hand=hand, q=q: a0 + hand * q * (1 - t) + g * math.sin(6.5 * t + f)
            strands.append((wind, hand, rng.uniform(0, 1) ** 1.6))
    w.part = "net"
    for wind, hand, heavy in sorted(strands, key=lambda x: (-x[1], -x[2])):
        thick = 9 + 13 * heavy
        lift = 9.0 if hand > 0 else -9.0
        ts = np.linspace(0.015, 1, 40)
        axis = [at(0, t)[1] for t in ts]
        near = lambda p: axis[int(np.argmin([np.linalg.norm(p - c) for c in axis]))]
        w.rod([at(wind(t), t, lift)[0] for t in ts], thick, 9 if hand > 0 else 8, 27, dom if heavy > 0.10 else W.BLUE, normal=lambda p: p - near(p), fill=0.92, taper=lambda x: 1.2 - 0.45 * x)
        for t in (0.3, 0.62):
            if heavy > 0.35:
                p, c = at(wind(t), t, lift + 9)
                w.sow(p, W.unit(W.unit(p - c) + d * 0.5), W.CLIMB)
    return at, strands


def crown(w, d, dom, at, strands, rng):
    """Every other outer strand was a bough before it was a root: the crown grows on from the net's own lines."""
    for wind, _hand, _heavy in [x for x in strands if x[1] > 0][::2] + [x for x in strands if x[1] < 0][:3]:
        p, c = at(wind(1.0), 1.0, 9)
        o = W.unit(p - c)
        s = np.cross(d, o)
        n = 20
        r, a = 70 + 250 * np.sqrt(rng.uniform(0, 1, n)), rng.uniform(-0.40, 0.40, n)
        goals = c + (o * np.cos(a)[:, None] + s * np.sin(a)[:, None]) * (r + 90)[:, None] + d * (205 - 130 * (r / 320) ** 2)[:, None]
        g = T.reach(rng, [p, p + W.unit(o * 0.6 + d) * 28], goals, 31, kill=0.9, hold=0.3)
        w.part = "bough"
        T.limbs(w, g, lambda q: 4.2 + 2.6 * q ** 0.55, dom)
        w.part = "leaf"
        for m, (q, go) in enumerate(T.ends(g)):
            for z in (-1, 0, 1):
                T.leaf(w, q + go * (14 - 10 * abs(z)) + np.cross(d, go) * z * 9, go + np.cross(d, go) * z * 1.9, W.unit(d + go * 0.2), 40 - 4 * abs(z), 21, dom, thick=2.2)
            if m % 5 == 1:                             # roots still on their way down
                w.part = "hanging"
                L = rng.uniform(110, 260)
                w.rod([q - d * (8 + L * x) + s * 7 * math.sin(5 * x + m) for x in np.linspace(0, 1, 10)], 3.6, 3.6, 24, W.BLUE if m % 10 == 1 else dom, normal=o, taper=lambda x: 1.1 - 0.5 * x)
                w.part = "leaf"
            if m % 4 == 3:
                w.sow(q + d * 8, d, W.LEDGE)


def roots(w, d, dom, strands, rng):
    """The same strands, run on over the core and forking until they meet the next tree's."""
    w.part = "root"
    for wind, hand, heavy in strands:
        if heavy < 0.05 and hand < 0:
            continue
        a, wave = wind(0.0), rng.uniform(0, 6)
        far = 225 + 130 * heavy

        def run(s, side=0.0):
            b = a + hand * (0.42 * s) + 0.07 * math.sin(6 * s + wave) * s + side * max(0.0, s - 0.40) ** 1.2
            return T.ground(d, T.round_about(d, b), 182 + far * s, 7 + (6 if hand > 0 else -3) + 12 * (1 - s) ** 3)
        thick = 11 + 10 * heavy
        w.rod([run(s) for s in np.linspace(0, 1, 16)], thick, 8, 25, dom, normal=W.unit, taper=lambda s: 1.2 - 0.8 * s)
        if heavy > 0.25:
            side = 0.62 * hand
            w.rod([run(s, side) for s in np.linspace(0.50, 1, 9)], thick * 0.55, 6, 20, W.BLUE, normal=W.unit, taper=lambda s: 1.1 - 0.6 * s)
        if hand > 0:
            q = run(0.45, -0.9)
            w.sow(W.unit(q) * (T.FLOOR + 2), q, W.BED)
            q = run(0.95, 0.5)
            w.sow(W.unit(q) * (T.FLOOR + 2), q, W.BED)


def bridge(w, a, b, dom, k):
    """Roots that missed the ground and found the next tree: two rails and the rungs that tied them, high over the core."""
    side = W.unit(np.cross(a, b))
    h = 655 + 70 * math.sin(k * 2.4)

    def deck(t, x):
        d = W.unit(a * math.cos(t * math.pi / 2) + b * math.sin(t * math.pi / 2))
        return d * (h - 60 * math.sin(math.pi * t) + 12 * math.sin(9 * t + k) + 0.012 * x * x) + side * (x * (1 + 0.5 * (2 * t - 1) ** 4) + 34 * math.sin(math.pi * t) * math.sin(3 * t + k))
    span = np.linspace(0.185, 0.815, 40)
    w.part = "bridge"
    for x, thick in ((-40, 11), (40, 11), (-44, 6), (44, 6)):
        lift = 0 if thick > 8 else 34
        w.rod([deck(t, x + (5 * math.sin(16 * t + x) if lift else 0)) + W.unit(deck(t, x)) * lift for t in span], thick, thick * 0.8, 28, dom, normal=W.unit, taper=lambda t: 1.35 - 0.55 * math.sin(math.pi * t))
    for q in range(26):
        t = 0.20 + 0.60 * q / 25
        p, r = deck(t, -31), deck(t + 0.010 * (1 if q % 2 else -1), 31)
        w.add((p + r) / 2, W.frame(r - p, p), (6, 4, np.linalg.norm(r - p) * 0.95), dom if q % 4 else W.BLUE)
        for m in (-1, 1):
            if (q + (m > 0)) % 2:
                c = deck(t, 43 * m)
                w.plate(c + W.unit(c) * 17, side, W.unit(c) + 0.25 * (b - a), (3.4, 3.4, 22), dom)
        if q % 5 == 2:
            c = deck(t, 40 if q % 2 else -40)
            L = 60 + 50 * math.sin(q * 2.1 + k)
            w.rod([c - W.unit(c) * (9 + L * x) + side * 6 * math.sin(5 * x + q) for x in np.linspace(0, 1, 7)], 3.4, 3.4, 22, W.BLUE if q % 2 else dom, taper=lambda x: 1.1 - 0.5 * x)
        if q % 6 == 4:
            c = deck(t, 58 if q % 4 else -58)
            w.sow(c, W.unit(c), W.LEDGE)


def build(w):
    for k, d in enumerate(AXES):
        dom = W.TEAMS[k % 3]
        at, strands = tower(w, d, dom, k, w.rng)
        roots(w, d, dom, strands, w.rng)
        crown(w, d, dom, at, strands, w.rng)
        w.sow(d * (T.FLOOR + 6), d, W.BASKET)
    pairs = [(i, j) for i in range(6) for j in range(i) if abs(np.dot(AXES[i], AXES[j])) < 0.1]
    for k, (i, j) in enumerate(pairs):
        bridge(w, AXES[i], AXES[j], W.TEAMS[k % 3], k)
    # by what a thing is, not by which tree it belongs to: the net, the roads its roots make, and the leaves
    detail.paint(w, net=W.TEAMS[1], bough=W.TEAMS[1], root=W.TEAMS[2], bridge=W.TEAMS[2], leaf=W.TEAMS[0], hanging=W.TEAMS[2])


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 24, "radius": 1130, "distance": 0.84, "centreOrigin": True, "fov": 48},
    "tower": {"pos": [660, 330, 330], "target": [690, 0, 0], "fov": 80},
    "hollow": {"pos": [500, 14, 10], "target": [1000, 20, 0], "fov": 92},
    "bridge": {"pos": [250, 700, 90], "target": [660, 330, -20], "fov": 82},
}
PARTS = {"nucleus": "Balconyscene", "membrane": "Matsatthebottom", "cytoplasm": ("Upsidedownday", "clumps"), "sky": "Notcomingdown"}
FLORA = [
    {"species": "GhostBells", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 24, "cap": 34, "sites": W.BED, "scale": 1.5},
    {"species": "Fiddlehead", "element": "Space", "count": 14, "cap": 20, "sites": W.BED, "scale": 1.3},
    {"species": "VeilLantern", "element": "Time", "count": 26, "cap": 36, "sites": W.CLIMB, "scale": 2.6},
    {"species": "Saxifrage", "element": "Charge", "count": 14, "cap": 20, "sites": W.CLIMB, "scale": 1.6},
    {"species": "Lotus", "element": "Time", "count": 6, "cap": 6, "sites": W.BASKET, "scale": 1.6},
    {"species": "Trumpet", "element": "Mass", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Rosette", "element": "Space", "count": 24, "cap": 34, "sites": W.LEDGE, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Toucan", "Time"), ("Hornet", "Space"), ("Gecko", "Time"), ("Weaver", "Space"), ("Dragonfly", "Charge"), ("Wisp", "Time"), ("Rootvole", "Mass"))]
HIVES = [("Bee Hive", "Space")]
