"""Six lightning strikes, turned to glass where they stood.

Each bolt is a hollow, kinked tube from the sky to the core. On the ground it spread out as a fern until it met the ferns
of its neighbours, and under the sky it gathered from a second, thinner fern. Forks leave it on the way down and die in
the air. A pilot dives down the inside of one bolt, comes out among the ferns, and follows a main branch to the next.
"""
import math

import numpy as np

import land
import world as W

KEY = "lightning"
SEED = 131
NAME = "Lightning Glass"
DESCRIPTION = "Six bolts of lightning, turned to glass where they struck. Dive down the inside of one, burst out over the ferns it burned into the ground, and follow a branch to the foot of the next."
ORIGIN = {
    "maker": "a discharge that ran from the membrane to the nucleus through loose prisms, and fused every one it passed",
    "today": "a cell's charge is a number its crystals carry; nothing jumps between two of them",
    "needs": "a strike that seeks the easiest way through standing mass, forks where two ways are even, and leaves shielded prisms behind it",
}
GROUND, SKY = 446.0, 1105.0
D = W.unit(np.array([(1, 0.2, -0.1), (0.1, 1, 0.25), (-0.15, 0.1, 1), (-1, -0.3, 0.2), (0.2, -1, -0.2), (0.1, 0.25, -1)]))
GREAT = (0, 1, 2)                                                 # one great bolt for each team, the lesser one across from it
TEAM = (0, 1, 2, 0, 1, 2)


def zigzag(rng, a, b, swing, step):
    """A way from a to b in straight runs with sharp corners, thrown to one side and then the other."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = max(2, round(np.linalg.norm(b - a) / step))
    go = W.unit(b - a)
    u, v = W.tangent_pair(go)
    turn = rng.uniform(0, math.tau)
    out = [a]
    for i in range(1, n):
        turn += math.pi + rng.normal() * 0.7
        x = (i + rng.uniform(-0.26, 0.26)) / n
        out.append(a + (b - a) * x + (u * math.cos(turn) + v * math.sin(turn)) * swing * (0.7 + 0.6 * rng.random()))
    return np.array(out + [b])


class Bolt:
    def __init__(self, k):
        rng = np.random.default_rng(SEED * 10 + k)
        self.k, self.rng, self.great = k, rng, k in GREAT
        self.own, self.other = W.TEAMS[TEAM[k]], W.TEAMS[(TEAM[k] + 1) % 3]
        self.foot = W.unit(D[k])
        self.head = W.unit(D[k] + 0.34 * W.unit(np.cross(D[k], rng.normal(size=3))))
        self.wide = 56.0 if self.great else 38.0
        self.line = zigzag(rng, self.foot * (GROUND + 52), self.head * (SKY - 62), 84.0 if self.great else 72.0, 128)

    def radius(self, x):
        """Wide at the foot where the ground boiled, and at the head where it gathered."""
        return self.wide * (1 + 0.9 * math.exp(-x / 0.045) + 0.7 * math.exp(-(1 - x) / 0.06) + 0.10 * math.sin(23 * x + self.k))


def tube(w, b):
    """Every straight run of the bolt is a faceted tube of long panes; each corner bursts in a ring of splinters."""
    sides = 12 if b.great else 9
    P = b.line
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    u = W.tangent_pair(P[1] - P[0])[0]
    b.rings, b.corners = [], []
    for i in range(len(P) - 1):
        go = W.unit(P[i + 1] - P[i])
        u = W.unit(u - go * (u @ go))
        v = np.cross(go, u)
        run = s[i + 1] - s[i]
        rows = max(2, round(run / 36))
        for j in range(rows):
            q = (j + 0.5) / rows
            x = (s[i] + q * run) / s[-1]
            r, mid = b.radius(x), P[i] + go * q * run
            b.rings.append((mid, go, u, v, r))
            wide = 2 * r * math.tan(math.pi / sides)
            for k in range(sides):
                a = math.tau * k / sides
                out = u * math.cos(a) + v * math.sin(a)
                if (k * 5 + (i + 1) * (j + 3)) % 14 == 0 or (x < 0.05 and k % 3 == 0):      # holes the steam blew
                    continue
                w.part = "tube"
                line = k % 3
                w.plate(mid + out * r, out, go, (wide * 0.84, 5, run / rows * 0.88), W.BLUE if line == 0 else b.other if k == 4 else b.own)
                if line == 1 and (i + j + k) % 9 == 2:
                    w.sow(mid + out * (r + 9), out, W.CLIMB if j % 2 else W.LEDGE)
        if i:
            back = W.unit(P[i] - P[i - 1])
            b.corners.append((P[i], back, go, b.radius(s[i] / s[-1])))
            w.part = "splinter"
            bend = W.unit(back - go)                                                    # the outside of the corner
            side = np.cross(bend, W.unit(back + go))
            for k in range(-3, 4):
                out = W.unit(bend * math.cos(0.42 * k) + side * math.sin(0.42 * k))
                tall = b.wide * (1.35 - 0.2 * abs(k)) * (1.0 if k % 2 else 0.62)
                lean = W.unit(out + 0.35 * back)
                w.plate(P[i] + out * (b.radius(s[i] / s[-1]) + 13) + lean * tall * 0.5, np.cross(out, side + 0.1 * back), lean, (10, 5, tall), W.BLUE if k % 2 else b.own)


def branch(w, rng, a, go, reach, width, dom, deep):
    """A fork: straight runs and sharp corners, thinner as it goes. Where it turns, a smaller one keeps straight on."""
    if reach < 40:
        return
    P = zigzag(rng, a, a + go * reach, 0.13 * reach + 6, 52)
    far = np.linalg.norm(P, axis=1)
    if min(far) < GROUND + 130 or max(far) > SKY - 30:
        return
    n = len(P) - 1
    for i in range(n):
        f = 1.15 - 0.8 * (i + 0.5) / n
        ab = P[i + 1] - P[i]
        L = np.linalg.norm(ab)
        parts = max(1, round(L / 32))
        for j in range(parts):
            w.plate(P[i] + ab * (j + 0.5) / parts, P[i], ab, (width * f, width * f * 0.5, L / parts * 0.88), W.BLUE if i == n - 1 or (i + j) % 4 == 3 else dom)
        if i and deep and i < n:
            on = W.unit(W.unit(P[i] - P[i - 1]) + 0.35 * go - 0.25 * W.unit(P[i]))
            branch(w, rng, P[i] + on * width, on, reach * (0.7 - 0.4 * i / n), width * 0.7, dom, deep - 1)


def forks(w, b):
    """They leave at the corners, straight on where the bolt itself turned, and in between, always bound for the ground."""
    w.part = "fork"
    big = 1.0 if b.great else 0.72
    for c, _back, go, r in b.corners:                          # the line runs up, the bolt came down: straight on is -go
        way = W.unit(-go - 0.35 * W.unit(c))
        branch(w, b.rng, c + way * (r + 14), way, 400 * big * (0.75 + 0.5 * b.rng.random()), 21 * big, b.own, 2)
    for j in range(3 if b.great else 2):
        mid, go, u, v, r = b.rings[int((0.2 + 0.7 * j / 5) * len(b.rings))]
        a = j * W.GOLDEN + b.k
        out = u * math.cos(a) + v * math.sin(a)
        branch(w, b.rng, mid + out * (r + 9), W.unit(out - 0.7 * W.unit(mid)), 210 * big, 14 * big, b.other if j % 2 else b.own, 1)


def leaps(w, bolts):
    """The sparks that jumped from bolt to bolt halfway down: a flat kinked ribbon each, with forks, to follow across."""
    pairs = [(a, b) for i, a in enumerate(bolts) for b in bolts[i + 1:] if abs(a.foot @ b.foot) < 0.6]
    for n, (a, b) in enumerate(pairs):
        i, j = (1 + (n + k) % (len(q.corners) - 1) for k, q in enumerate((a, b)))
        p, q = a.corners[i][0], b.corners[j][0]
        d = W.unit(q - p)
        P = zigzag(a.rng, p + d * (a.wide + 30), q - d * (b.wide + 30), 56, 118)
        far = np.linalg.norm(p) * (1 - np.linspace(0, 1, len(P))) + np.linalg.norm(q) * np.linspace(0, 1, len(P))
        P = W.unit(P) * (far + 60 * np.sin(math.pi * np.linspace(0, 1, len(P))))[:, None]      # bowed out, clear of the ground
        w.part = "leap"
        for k in range(len(P) - 1):
            ab = P[k + 1] - P[k]
            L = np.linalg.norm(ab)
            up = W.unit(P[k])
            side = W.unit(np.cross(ab, up))
            parts = max(1, round(L / 34))
            for m in range(parts):
                c = P[k] + ab * (m + 0.5) / parts
                for lane, dom in ((-1, a.own), (0, W.BLUE), (1, b.own)):
                    w.plate(c + side * lane * 15, up, ab, (12, 5 if lane else 9, L / parts * 0.84), dom)
            if 0 < k:
                on = W.unit(W.unit(P[k] - P[k - 1]) - 0.4 * up)
                branch(w, a.rng, P[k] + on * 30, on, 150, 11, a.own if k % 2 else b.own, 1)
                w.sow(P[k] + up * 14, up, W.CLIMB)


def spread(w, part, bolts, roots, r, spacing, step, cone, width, most):
    """The fern of every bolt over the ground, or under the sky: a branch is as wide as the tips it carries."""
    rng = np.random.default_rng(SEED + round(r))
    G = W.unit(W.fibonacci(round(4 * math.pi * (r / spacing) ** 2)) + rng.normal(size=(round(4 * math.pi * (r / spacing) ** 2), 3)) * 0.42 * spacing / r)
    G = G[(G @ np.array(roots).T).max(1) > math.cos(cone)]
    G = G[(G @ np.array(roots).T).max(1) < math.cos(75 / r)]
    P, parent, root, load = land.ferns(roots, G, step / r, 0.62 * spacing / r)
    w.part = part
    sign = 1 if r < 700 else -1
    for i in np.argsort(-load):
        j = parent[i]
        if j < 0:
            continue
        b = bolts[root[i]]
        fat = min(most, width * load[i] ** 0.42)
        lift = sign * 0.55 * fat
        p, q = P[j] * (r + lift), P[i] * (r + lift)
        L = np.linalg.norm(q - p)
        if min(L, np.linalg.norm(p - roots[root[i]] * (r + lift))) < 6:
            continue
        w.plate((p + q) / 2, P[i], q - p, (fat, fat * 0.6, L * 0.86), W.BLUE if load[i] < 2.5 else b.own)
        if load[i] == 1 and i % 9 == 0:
            w.sow(q + sign * P[i] * 8, sign * P[i], W.BED if sign > 0 else W.WATER)
        if load[i] == 6 and i % 2 == 0 and sign > 0:
            w.sow(q + P[i] * 14, P[i], W.BASKET)


def crater(w, b):
    """What the strike threw up: a ring of shards round the foot, leaning away from it."""
    w.part = "shard"
    u, v = W.tangent_pair(b.foot)
    n = 26 if b.great else 18
    for i in range(n):
        a = math.tau * i / n
        out = u * math.cos(a) + v * math.sin(a)
        far = b.wide * 2.15 + 14 * (i % 2)
        tall = (46 if b.great else 32) * (0.7 + 0.6 * abs(math.sin(i * 2.1)))
        d = W.unit(b.foot * GROUND + out * far)
        lean = W.unit(d + (0.45 + 0.3 * (i % 2)) * out)
        w.plate(d * (GROUND + 12) + lean * tall * 0.5, out, lean, (13, 5, tall), W.BLUE if i % 2 else b.own)


def build(w):
    bolts = [Bolt(k) for k in range(6)]
    for b in bolts:
        tube(w, b)
        crater(w, b)
    for b in bolts:
        forks(w, b)
    leaps(w, bolts)
    spread(w, "ground", bolts, [b.foot for b in bolts], GROUND, 33, 28, 2.0, 7.0, 40)
    spread(w, "sky", bolts, [b.head for b in bolts], SKY, 70, 46, 0.60, 8.0, 46)


def look(k, x, out, side, x2, fov=80):
    b = Bolt(k)
    P = b.line
    a = P[int(x * (len(P) - 1))]
    c = P[int(x2 * (len(P) - 1))]
    n = W.unit(a)
    s = W.unit(np.cross(n, W.tangent_pair(n)[0] * math.cos(side) + W.tangent_pair(n)[1] * math.sin(side)))
    return {"pos": (a + s * out).tolist(), "target": c.tolist(), "fov": fov, "up": n.tolist()}


SHOTS = {
    "whole": {"azimuth": 45, "elevation": 25, "radius": 1000, "distance": 1.12, "centreOrigin": True, "fov": 48},
    "strike": look(1, 0.25, 380, 0.5, 0.3, 84),
    "inside": look(1, 0.72, 0, 0, 0.45, 92),
    "ferns": look(0, 0.18, 330, 2.2, 0.0, 84),
}
PARTS = {"nucleus": "SeedHead", "membrane": "Roots", "cytoplasm": ("Barb", "streams"), "sky": "Lattice"}
FLORA = [
    {"species": "Snowflake", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 0.8},
    {"species": "Spire", "element": "Charge", "count": 8, "cap": 12, "sites": W.BASKET, "scale": 1.0},
    {"species": "RockJasmine", "element": "Time", "count": 12, "cap": 18, "sites": W.BED, "scale": 2.4},
    {"species": "MapLichen", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 0.6},
    {"species": "Coral", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Tendril", "element": "Time", "count": 8, "cap": 12, "sites": W.WATER, "scale": 0.7},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Swift", "Charge"), ("Nettle", "Charge"), ("Silkmoth", "Time"), ("Tern", "Space"), ("Beetle", "Mass"), ("Glasscud", "Time"))]
HIVES = []
