"""One long bough with twelve nests hanging from it, at every stage of the weaving.

A weaver bird ties a knot, makes a ring to stand in, and weaves outward from it until there is a globe with a sleeve
to climb in by. Along this bough are all of them: rings, bowls with loose ends, bare globes and finished homes
with eggs. Every strand passes over one and under the next.
"""
import math

import numpy as np

import bodies as B
import ground as G
import world as W

KEY = "weavernests"
SEED = 17
NAME = "Weaver Nests"
DESCRIPTION = "Twelve woven nests hang from one thorny bough, from the first knot to the finished home. Fly up a sleeve into a round chamber, circle the eggs, and slip out between the strands."
PARTS = {"nucleus": "Sloth", "membrane": "Stringsattached", "cytoplasm": ("Nesting", "streams"), "sky": "Yarnballs"}
ORIGIN = {
    "maker": "a colony of living weaver birds, each nest one bird's work, some still being woven",
    "today": "bees lay comb cell by cell (ECOSYSTEM 66) and builder colonies lay walls to a plan (BUILDERS_AND_THIEVES 2)",
    "needs": "a builder that lays strands: long thin prisms end to end along a drawn line, over and under the ones before",
}
STAGES = (4, 1, 3, 2, 4, 0, 2, 4, 1, 3, 0, 4)          # 0 a ring, 1 a bowl, 2 half a globe, 3 a globe, 4 a home with a sleeve and eggs
HANG = 1092.0
HIGH, WIDE = 515.0, 236.0
BIG = WIDE / 172.0                                       # the doorway and the sleeve were drawn on a nest this much smaller
WEAVERS = (1, 2, 3, 5, 6, 8, 9, 10)                       # the nests somebody is still at
SPOTS = W.fibonacci(12)
ORDER = G.tour(SPOTS)


class Nest:
    def __init__(self, i):
        self.d = SPOTS[ORDER[i]]
        self.z = -self.d
        u, v = W.tangent_pair(self.d)
        a = i * 1.3
        self.x, self.y = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
        self.cord = 70 + 26 * (i % 3)

    def p(self, x, y, z):
        return self.d * HANG + self.x * x + self.y * y + self.z * z

    def wall(self, t, a, out=0.0):
        r = WIDE * (math.sin(math.pi * min(1, max(0, t)) ** 1.45) ** 0.85 * 0.95 + 0.05) + out
        return self.p(r * math.cos(a), r * math.sin(a), self.cord + HIGH * t)


def door(t, a):
    return math.hypot(((a + math.pi) % math.tau - math.pi) / 0.52, (t - 0.67) / 0.185) < 1


def weave(w, n, i, stage):
    """Two families of strands wound against each other; where they cross, one is over and the next time under."""
    own = two = W.TEAMS[i % 3]                          # one nest, one colour, both ways: a pale second family made it a ghost
    K, turn = 14, 3.0
    top = {0: 0.10, 1: 0.34, 2: 0.66, 3: 0.985, 4: 0.985}[stage]
    for m in (1, -1):
        for k in range(K):
            a0 = k * math.tau / K
            end = top + (0.05 * math.sin(k * 2.7 + m) if stage in (1, 2) else 0)
            run = []

            def lay(run=run):
                if len(run) > 3:
                    w.rod(run, 25, 4, 40, own if m > 0 else two, normal=lambda p: p - n.p(0, 0, n.cord + HIGH * 0.6))
                run.clear()
            for t in np.linspace(0.02, end, max(6, int(96 * end))):
                a = a0 + m * turn * t
                if stage > 1 and door(t, a):
                    lay()
                    continue
                run.append(n.wall(t, a, m * 6.5 * math.cos(math.pi * 2 * turn * t * K / math.tau)))
            if stage in (1, 2) and len(run) > 3:                        # a loose end, not tucked in yet
                go = W.unit(run[-1] - run[-3])
                out = W.unit(run[-1] - n.p(0, 0, n.cord + HIGH * end))
                L = 26 + 30 * ((k * 5) % 7) / 6
                run += [run[-1] + go * L * q + (out * 0.8 + n.z * 0.4) * L * q * q for q in (0.33, 0.66, 1.0)]
            lay()


def ring_door(w, n, i, stage):
    """The ring the bird stood in while it wove, a rope of three; it became the doorway."""
    c = n.wall(0.67, 0.0)
    if stage == 0:
        c = n.p(0, 0, n.cord + 165)
    for s in range(3):
        pts = []
        for q in np.linspace(0, math.tau, 60, endpoint=False):
            e = 5.5 * np.array([math.cos(9 * q + s * math.tau / 3), math.sin(9 * q + s * math.tau / 3)])
            r = 76 * BIG + e[0] * 1.7
            pts.append(c + n.y * r * math.cos(q) * 0.98 + n.z * r * 0.86 * math.sin(q) + n.x * e[1] * 1.7)
        w.rod(pts, 10, 8, 22, W.BLUE if s else W.TEAMS[(i + 2) % 3], closed=True, normal=n.x)
    if stage == 0:
        for m in (-1, 1):                                        # the first two straps up to the bough
            w.rod([n.p(0, m * (6 + 92 * q ** 0.8), n.cord + (76 + 20 * q) * q) for q in np.linspace(0, 1, 9)], 7, 5, 19, W.TEAMS[i % 3], normal=n.x)


def sleeve(w, n, i):
    own, two = W.TEAMS[i % 3], W.BLUE
    P = np.array([n.p(WIDE * 0.97 + 90 * math.sin(q * 1.9), 0, n.cord + HIGH * 0.67 + 150 * q ** 1.5) for q in np.linspace(0, 1, 40)])
    Z = W.unit(np.gradient(P, axis=0))
    K = 9
    for m in (1, -1):
        for k in range(K):
            line = []
            for j, q in enumerate(np.linspace(0, 1, 40)):
                a = k * math.tau / K + m * q * 2.3
                x = np.cross(n.y, Z[j])
                r = 84 + 10 * q * q + m * 6 * math.cos(math.pi * 2 * 2.3 * q * K / math.tau)
                line.append(P[j] + (x * math.cos(a) + n.y * math.sin(a)) * r)
            w.rod(line[3:], 17, 4, 34, own, normal=lambda p: p - P[int(np.argmin(np.linalg.norm(P - p, axis=1)))])
    w.ring(P[-1] + Z[-1] * 6, Z[-1], 95, 12, 9, 26, W.BLUE)
    w.sow(P[-1] + n.x * 102, n.x, W.LEDGE)


def eggs(w, n, i):
    for k in range(3):
        a = k * math.tau / 3 + i
        c = n.p(48 * math.cos(a), 48 * math.sin(a), n.cord + HIGH * 0.80)
        up = W.unit(n.x * math.cos(a) * 0.3 + n.y * math.sin(a) * 0.3 - n.z)
        x, y = W.tangent_pair(up)
        for b in range(1, 6):
            th = math.pi * b / 6
            r = 26 * math.sin(th)
            m = max(4, int(r * 0.36))
            for j in range(m):
                q = (j + 0.5 * (b % 2)) * math.tau / m
                o = x * math.cos(q) + y * math.sin(q)
                w.plate(c + o * r + up * 38 * math.cos(th), W.unit(o * math.sin(th) + up * 0.6 * math.cos(th)), np.cross(up, o),
                        (13, 4, math.tau * r / m * 0.8), W.BLUE if b != 3 else W.TEAMS[(i + 2) % 3])


def bird(w, n, i, stage):
    """The weaver at work: she hangs on beside the doorway, wings half open, with the next strand trailing from her bill."""
    own, two = W.TEAMS[(i + 1) % 3], W.TEAMS[(i + 2) % 3]
    a = 0.95 if stage > 1 else 0.55
    t0 = {0: 0.52, 1: 0.30, 2: 0.52}.get(stage, 0.60)
    o = W.unit(n.x * math.cos(a) + n.y * math.sin(a))
    side = np.cross(n.z, o)
    foot = n.wall(t0, a) if stage else n.p(0, 0, n.cord + 150) + n.y * 78
    c = foot + o * 78
    up = -n.z                                                     # head toward the bough, tail down
    path = lambda s: c + up * (92 - 190 * s) + o * (26 * math.sin(math.pi * s) - 22 * s)
    body = B.Body(path, [(0, 13), (0.14, 29), (0.27, 25), (0.5, 41), (0.8, 27), (1, 12)], back=o)
    w.part = "bird"
    body.lay(w, 12, 17, lambda s, f, j, k: two if s < 0.24 else W.BLUE if abs(f) > 2.0 or j == 4 else own, 4, stagger=0.5, fill=0.92)
    w.rod([path(0) + (up * 0.75 - o * 0.66) * L for L in (0, 20, 44)], 12, 10, 21, W.BLUE, normal=side, taper=lambda q: 1.1 - 0.7 * q)
    bill = path(0) + (up * 0.75 - o * 0.66) * 44
    for m in (-1, 1):
        w.ring(body.at(0.13, m * 1.1, 3), body.out(0.13, m * 1.1), 7, 5, 5, 6, W.BLUE, face="axis")
        root = body.at(0.36, m * 1.2, 4)
        for k in range(8):                                        # a wing: eight long feathers that open like a fan
            fan = 0.15 + 0.17 * k
            v = W.unit(side * m * math.cos(fan) - up * math.sin(fan) + o * 0.42)
            L = 178 - 9 * k
            w.rod([root + v * L * q + o * 24 * q * q for q in np.linspace(0.14, 1, 7)], 23, 3.5, 32, lambda q, cnt, k=k: W.BLUE if q == cnt - 1 or k == 0 else own, normal=o, taper=lambda q: 0.55 + 0.5 * q)
    for k in range(5):
        v = W.unit(-up + side * 0.17 * (k - 2) + o * 0.1)
        w.rod([path(1) + v * L for L in (4, 45, 92)], 15, 3.5, 28, own if k % 2 else two, normal=o)
    w.part = "strand"
    w.rod([bill + side * 120 * q * (1 if i % 2 else -1) + n.z * (150 * q * q) + o * 34 * math.sin(3 * q) for q in np.linspace(0.05, 1, 12)], 9, 3, 24, W.TEAMS[i % 3], normal=o)


def bough(w):
    """One closed branch through every hanging place, bark of three twisted cords, with thorns in pairs and feathery leaves."""
    knots = np.array([SPOTS[k] * (HANG + 26) for k in ORDER])
    loop = np.vstack([knots[-2:], knots, knots[:3]])
    P = G.smooth(loop, 2400)
    R = np.linalg.norm(P, axis=1)
    P = P * (np.clip(1062 + 58 * np.sin(np.linspace(0, 34, len(P))) * 0.5 + 20, 1040, 1118) / R)[:, None]
    a = int(np.argmin(np.linalg.norm(P[:len(P) // 2] - P[0] * 0 - knots[0], axis=1)))
    b = len(P) // 2 + int(np.argmin(np.linalg.norm(P[len(P) // 2:] - knots[0], axis=1)))
    P = W.resample(P[a:b], 13)
    Z = W.unit(np.gradient(P, axis=0))
    up = W.unit(P)
    x = W.unit(np.cross(Z, up))
    S = np.arange(len(P)) * 13.0
    w.part = "bough"
    for s in range(3):
        ph = s * math.tau / 3 + S / 46
        w.rod(P + (x * np.cos(ph)[:, None] + up * np.sin(ph)[:, None]) * 10, 12, 8, 27, (lambda q, c, s=s: W.TEAMS[q * 3 // c] if s else W.BLUE), normal=lambda p: p)
    w.part = "leaf"
    k = 0
    for i in range(6, len(P) - 6, 13):
        k += 1
        m = 1 if k % 2 else -1
        if k % 3 == 0:                                           # a pair of white thorns
            for q in (-1, 1):
                go = W.unit(x[i] * q + up[i] * -0.5 + Z[i] * 0.3)
                w.plate(P[i] + go * 38, up[i], go, (4, 4, 40), W.BLUE, W.DANGER)
            continue
        go = W.unit(x[i] * m + up[i] * (-0.55 if k % 4 else 0.12) + Z[i] * 0.4)
        L = 92 + 40 * ((k * 3) % 5) / 4
        rib = lambda q: P[i] + go * (18 + L * q) - up[i] * 26 * q * q
        side = W.unit(np.cross(go, up[i]))
        w.rod([rib(q) for q in np.linspace(0, 1, 7)], 3.5, 3.5, 22, W.BLUE)
        for j in range(8):
            q = 0.14 + 0.86 * j / 7
            size = 25 * math.sin(math.pi * (0.16 + 0.70 * q)) + 5
            for h in (-1, 1):
                al = W.unit(side * h + go * 0.45)
                w.plate(rib(q) + al * (size / 2 + 3.5), up[i] + side * h * 0.35, al, (9.5, 2.4, size), W.TEAMS[i * 3 // len(P)])
        w.sow(rib(1.0) + go * 4, go, W.LEDGE)


def build(w):
    for i in range(12):
        n = Nest(i)
        stage = STAGES[i]
        if i in WEAVERS:
            bird(w, n, i, stage)
        w.part = "nest"
        ring_door(w, n, i, stage)
        w.rod([n.p(5 * math.sin(z / 14), 5 * math.cos(z / 14), z) for z in np.linspace(2, n.cord + 4, 12)], 9, 9, 20, W.BLUE)
        if stage:
            weave(w, n, i, stage)
        if stage == 4:
            sleeve(w, n, i)
            eggs(w, n, i)
        if stage >= 2:
            w.sow(n.wall(0.30, math.pi, 8), -n.x, W.BED)
            w.sow(n.wall(0.45, math.pi * 0.6, 8), W.unit(n.wall(0.45, math.pi * 0.6) - n.p(0, 0, n.cord + 150)), W.BED)
        if stage == 3:
            w.sow(n.p(0, 0, n.cord + HIGH * 0.88), -n.z, W.BASKET)
        w.sow(n.d * 424, n.d, W.CLIMB)
        for q in range(3):
            a = q * math.tau / 3 + i
            e = W.unit(n.d + (n.x * math.cos(a) + n.y * math.sin(a)) * 0.28)
            w.sow(e * 424, e, W.WATER)
        w.part = "fallen"                                        # straws dropped under each nest, lying on the shore
        for q in range(46):
            a = q * W.GOLDEN
            e = W.unit(n.d + (n.x * math.cos(a) + n.y * math.sin(a)) * 0.034 * math.sqrt(q) * 1.25)
            t1, t2 = W.tangent_pair(e)
            b = q * 1.7
            w.plate(e * (424 + 4 * (q % 3)), e, t1 * math.cos(b) + t2 * math.sin(b), (5, 3, 21), W.TEAMS[(i + q % 2) % 3])
    bough(w)


def at(i, x, y, z, to, fov):
    n = Nest(i)
    return {"pos": n.p(x, y, z).tolist(), "target": n.p(*to).tolist(), "fov": fov}


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 20, "radius": 1040, "distance": 0.94, "centreOrigin": True, "fov": 48},
    "home": at(0, 620, 420, 380, (40, 0, 360), 70),
    "inside": at(4, -130, -70, 270, (170, 20, 440), 98),
    "weaver": at(3, 560, 520, 400, (110, 150, 320), 66),
}
FLORA = [
    {"species": "Reed", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.6},
    {"species": "Frond", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 1.1},
    {"species": "Haircap", "element": "Space", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.8},
    {"species": "Rosette", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.9},
    {"species": "BeardLichen", "element": "Time", "count": 10, "cap": 14, "sites": W.LEDGE, "scale": 0.5},
    {"species": "MossCampion", "element": "Time", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.4},
    {"species": "Lantern", "element": "Space", "count": 2, "cap": 2, "sites": W.BASKET, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Time"), ("Tern", "Time"), ("Swift", "Mass"), ("Heron", "Space"), ("Dragonfly", "Charge"), ("Beetle", "Time"))]
HIVES = []
