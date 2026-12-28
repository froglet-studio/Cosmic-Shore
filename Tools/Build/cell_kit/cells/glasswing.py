"""Two colossal dragonflies hold the core between them, one at each pole, their wings spread to the wall of the world. Every
wing is leaded like a church window into panes that shrink toward the trailing edge. Some panes have fallen out, and those are
the ways through. The panes lie about the ground and hang in the air in scraps of the same lace.
"""
import math

import numpy as np

import detail as D
import setting
import world as W

KEY = "glasswing"
SEED = 31
NAME = "Glasswing"
DESCRIPTION = "Two giant dragonflies clasp the core with wings leaded like windows. Skim a wing from root to tip, dive through a missing pane, and follow the long curl of a tail back under the world."
ORIGIN = {
    "maker": "two bodies left standing: giants that landed here to dry their wings, and whose crystals were taken before they flew",
    "today": "the world lays them whole; small dragonflies and hummingbirds live round them",
    "needs": "a giant dragonfly, one of the flying colonies, that settles on a core before it dies",
}
UP0 = 600.0


class Fly:
    """A dragonfly's own frame: side along the wings, up away from the core, ahead toward the head."""

    def __init__(self, pole, turn):
        self.pole = pole
        a = turn
        self.ahead = np.array([math.cos(a), 0.0, math.sin(a)])
        self.up = np.array([0.0, float(pole), 0.0])
        self.side = np.cross(self.ahead, self.up)

    def p(self, s, u, a):
        return self.side * s + self.up * u + self.ahead * a


FLIES = (Fly(1, 0.5), Fly(-1, 0.5 + math.pi / 2))
FORE = [(0, -22), (0, 30), (180, 74), (520, 90), (800, 76), (915, 38), (930, -12), (880, -90), (700, -150), (430, -158), (170, -102)]
HIND = [(0, -40), (0, 34), (180, 66), (500, 72), (760, 50), (850, 8), (846, -56), (740, -156), (480, -244), (250, -250), (80, -164)]


def leaf(outline, rng, n):
    """Points for the panes: a row of long ones behind the leading edge, then smaller and smaller toward the trailing edge."""
    O = np.array(outline, float)
    E = np.roll(O, -1, 0) - O
    E = E / np.linalg.norm(E, axis=1)[:, None]
    Q = np.c_[rng.uniform(0, O[:, 0].max(), 6000), rng.uniform(O[:, 1].min(), O[:, 1].max(), 6000)]
    d = Q[:, None] - O[None]
    Q = Q[(E[:, 1] * d[:, :, 0] - E[:, 0] * d[:, :, 1]).min(1) > 11]
    lead = np.interp(Q[:, 0], O[1:7, 0], O[1:7, 1]) - Q[:, 1]
    apart = np.interp(lead, [0, 70, 260], [66, 58, 42]) * (1.14 - 0.24 * Q[:, 0] / 900)
    P = np.empty((0, 2))
    for q, a in zip(Q, apart):
        if not len(P) or ((q - P) ** 2 @ np.array([0.8, 1.2])).min() > a * a:
            P = np.vstack([P, q])
        if len(P) == n:
            break
    return P


def wing(w, fly, z, outline, root, sweep, lift, droop, hue, rng):
    """One wing. The plane is swept fore or aft, lifted at the root and let down a little toward the tip."""
    ca, sa = math.cos(sweep), math.sin(sweep)

    def at(q):
        x, y = q
        return fly.p(z * (52 + x * ca + y * sa), root[0] + lift * x - droop * (x / 900) ** 2 * 900, root[1] + y * ca - x * sa)
    w.part = "vein"
    edge = [at((q[0], q[1] + 9)) for q in outline[1:7]]
    w.rod(edge, 13, 11, 40, W.BLUE, normal=fly.up, fill=0.95, taper=lambda t: 1.25 - 0.6 * t)
    pts = leaf(outline, rng, 150)
    w.part = "wing"
    for n, (p, poly) in enumerate(zip(pts, D.panes(pts, outline))):
        if len(poly) < 3:
            continue
        P = [at(q) for q in poly]
        lead = np.interp(p[0], [o[0] for o in outline[1:7]], [o[1] for o in outline[1:7]]) - p[1]
        band = int((p[0] + 0.9 * lead) // 170)
        own = W.TEAMS[(band + hue) % 3]
        spot = 660 < p[0] < 790 and lead < 34                               # the dark cell near the tip of every dragonfly's wing
        open_ = not spot and (n * 7 + hue) % 9 < 2
        D.facet(w, P, lambda i, j, own=own, spot=spot: own if i >= 0 or spot else W.BLUE, lane=21, thick=3.6, inset=1.2, border=4.2, fill=not open_, longest=60)


def eye(w, c, r, dom):
    """A faceted ball: three hundred lenses would be true, a hundred and thirty read."""
    w.part = "eye"
    for i, d in enumerate(W.fibonacci(130)):
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (r * 0.27, 6, r * 0.27), W.BLUE if i % 7 == 0 else dom)


def body(w, fly, hue):
    own = [W.TEAMS[(hue + k) % 3] for k in range(3)]

    def barrel(a, b, ra, rb, rings, dom, part="body", n=12):
        a, b = np.asarray(a, float), np.asarray(b, float)
        axis = W.unit(b - a)
        w.part = part
        for k in range(rings):
            t = (k + 0.5) / rings
            r = (ra + (rb - ra) * t) * (1 + 0.10 * math.sin(math.pi * t))
            w.ring(a + (b - a) * t, axis, r, np.linalg.norm(b - a) / rings * 0.9, 7, n, dom(k) if callable(dom) else dom)
    barrel(fly.p(0, UP0 - 30, -142), fly.p(0, UP0 - 4, 96), 58, 80, 8, lambda k: W.BLUE if k in (0, 3, 7) else own[0], n=18)
    barrel(fly.p(0, UP0 + 4, 106), fly.p(0, UP0 + 2, 134), 40, 40, 1, W.BLUE)
    for z in (1, -1):
        eye(w, fly.p(z * 54, UP0 + 14, 206), 66, own[1])
    # the tail: ten segments that curl down round the core
    w.part = "tail"
    P = []
    for t in np.linspace(0, 1, 41):
        a = 0.23 + 2.05 * t
        r = UP0 - 24 - 62 * math.sin(math.pi * min(1, t * 1.5)) * 0.5 + 70 * t
        P.append(fly.up * r * math.cos(a) - fly.ahead * r * math.sin(a))
    P = np.array(P)
    for k in range(40):
        seg = k // 4
        c, axis = (P[k] + P[k + 1]) / 2, W.unit(P[k + 1] - P[k])
        r = (46 - 19 * math.sin(math.pi * min(1, seg / 7))) + (8 if seg == 8 else 0)
        w.ring(c, axis, r + (3 if k % 4 == 0 else 0), np.linalg.norm(P[k + 1] - P[k]) * 0.88, 7, 11, W.BLUE if k % 4 == 0 else own[seg % 3])
    tip, way = P[-1], W.unit(P[-1] - P[-2])
    for z in (1, -1):
        w.rod([tip + way * 6 + fly.side * z * 14, tip + way * 60 + fly.side * z * 26, tip + way * 96 + fly.side * z * 12], 9, 7, 30, W.BLUE, normal=fly.up, kind=W.DANGER)
    w.sow(P[14] * 1.09, W.unit(P[14]), W.CLIMB)
    w.sow(P[26] * 1.09, W.unit(P[26]), W.CLIMB)
    # six legs, jointed, spined, standing on the core
    w.part = "leg"
    for k, a in enumerate((64, 8, -56)):
        for z in (1, -1):
            foot = W.unit(fly.p(z * (210 + 26 * k), 380, a * 3.4)) * 446
            knee = fly.p(z * (170 + 20 * k), UP0 - 26, a * 2.2)
            hip = fly.p(z * 74, UP0 - 44, a)
            w.rod([hip, knee], 21, 18, 34, own[2], normal=fly.up, taper=lambda t: 1.2 - 0.4 * t)
            w.rod([knee, foot], 15, 13, 34, W.BLUE, normal=fly.up, taper=lambda t: 1.1 - 0.5 * t)
            for j in range(5):
                q = knee + (foot - knee) * (0.15 + 0.15 * j)
                w.plate(q + fly.side * z * 17, fly.up, W.unit(fly.side * z - fly.up * 0.5), (2.5, 2.5, 22), own[2])


def scrap(w, at, n, u, size, count, dom, rng, thick=3.0):
    """A piece of the lace: a few panes still joined, one or two of them empty."""
    v = np.cross(n, u)
    m = 9
    outline = [(size * math.cos(a) * rng.uniform(0.8, 1.05), 0.72 * size * math.sin(a) * rng.uniform(0.8, 1.05)) for a in np.arange(m) * math.tau / m]
    P = []
    for _ in range(4000):
        q = np.array([rng.uniform(-size, size), rng.uniform(-0.72 * size, 0.72 * size)])
        if (q[0] / size) ** 2 + (q[1] / size / 0.72) ** 2 < 0.62 and all(np.linalg.norm(q - p) > size * 1.25 / count ** 0.5 for p in P):
            P.append(q)
    if len(P) < 2:
        return
    for i, poly in enumerate(D.panes(P, outline)):
        if len(poly) > 2:
            D.facet(w, [at + u * q[0] + v * q[1] for q in poly], lambda a, b: dom if a >= 0 else W.BLUE, lane=13, thick=thick, inset=1.0, border=3.4, fill=i % 3 != 2)


def litter(w, rng):
    """Fallen glass on the core, lying the way a wind laid it, and more of it adrift."""
    field = D.wander(SEED)
    room = D.Room(w)
    w.part = "litter"
    k = 0
    for d in D.scatter(rng, 210, 0.16):
        size = rng.choice([30.0, 44.0, 66.0], p=[0.35, 0.4, 0.25])
        tilt = W.unit(d + W.unit(rng.normal(size=3)) * 0.16)
        at = d * (430 + size * 0.22)
        if not room.free(at, size * 0.55, 8):
            continue
        u = field(d)
        u = W.unit(u - tilt * (u @ tilt))
        scrap(w, at, tilt, u, size, {30.0: 3, 44.0: 5, 66.0: 9}[float(size)], W.TEAMS[int((field(d) @ np.array([1.0, 0.4, 0.2]) + 2) * 2.2) % 3], rng)
        k += 1
        if k % 9 == 0:
            w.sow(d * 428, d, W.BED)
    room.see()
    w.part = "adrift"
    n = 0
    for _ in range(5000):
        p = W.unit(rng.normal(size=3)) * rng.uniform(540, 1110)
        size = rng.uniform(34, 70)
        if n == 40 or not room.free(p, size + 12):
            continue
        z = W.unit(rng.normal(size=3))
        scrap(w, p, z, W.tangent_pair(z)[0], size, 5, W.TEAMS[n % 3], rng)
        room.see()
        n += 1


def around(w):
    """The edge of the pond: bulrushes standing about them, and the rings where something has just touched the water."""
    e = setting.Empty(w, np.array(SHOTS["whole"]["pos"]), 460)
    up = FLIES[0].up
    lean = lambda p: W.unit(up - W.unit(p) * (up @ W.unit(p)) * 0.6) + 0.16 * np.cross(up, W.unit(p))
    for k, L in enumerate(e.lines(15, lean, 700, 95, 250, 380)):
        setting.reed(w, L, W.TEAMS[1], W.TEAMS[2], seed=k)
    e.see()
    w.part = "ripple"
    for k, p in enumerate(e.places(6, 130, 330)):
        for r in (42, 78, 116):
            w.ring(p, W.unit(up + 0.2 * W.unit(p)), r, 34, 7, max(8, int(r / 6)), W.BLUE, face="axis")


def build(w):
    rng = np.random.default_rng(SEED)
    for i, fly in enumerate(FLIES):
        body(w, fly, i)
        for z in (1, -1):
            wing(w, fly, z, FORE, (UP0 + 82, 74), -0.10, 0.13, 0.17, i + (z < 0), rng)
            wing(w, fly, z, HIND, (UP0 + 40, -84), 0.20, 0.02, 0.10, i + 1 + (z < 0), rng)
        w.sow(fly.p(0, UP0 + 104, 0), fly.up, W.CLIMB)
        for z in (1, -1):
            w.sow(fly.p(z * 420, UP0 + 20, -10), fly.up, W.WATER)
    litter(w, rng)
    a, b, c = W.TEAMS
    D.paint(w, tail=c, wing=a, adrift=a, litter=a, eye=b, body=b, leg=b)      # clear wings, a gold tail, a purple body
    around(w)


_n = lambda v: [float(round(x)) for x in v]
_a = FLIES[0]
SHOTS = {
    "whole": {"pos": _n(_a.p(420, 1040, -420)), "target": _n(_a.p(20, 520, 40)), "fov": 88},
    "face": {"pos": _n(_a.p(170, UP0 + 130, 520)), "target": _n(_a.p(-20, UP0 - 10, 60)), "fov": 80},
    "wing": {"pos": _n(_a.p(620, UP0 + 330, 300)), "target": _n(_a.p(380, UP0 + 40, -40)), "fov": 82},
    "under": {"pos": _n(_a.p(640, UP0 - 110, 220)), "target": _n(_a.p(180, UP0 + 60, -60)), "fov": 86},
    "tail": {"pos": _n(_a.p(330, 330, -760)), "target": _n(_a.p(-20, 260, -480)), "fov": 82},
}
PARTS = {"nucleus": "Betterorworse", "membrane": "Lasttoleave", "cytoplasm": ("Splinter", "streams"), "sky": "Firebreathers"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.0},
    {"species": "BeardLichen", "element": "Time", "count": 4, "cap": 6, "sites": W.WATER, "scale": 0.9},
    {"species": "StarMoss", "element": "Time", "count": 9, "cap": 13, "sites": W.BED, "scale": 1.8},
    {"species": "Saxifrage", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Dragonfly", "Time"), ("Dragonfly", "Charge"), ("Dragonfly", "Space"), ("Hummingbird", "Time"), ("WaterStrider", "Time"), ("Silkmoth", "Mass"))]
HIVES = []
