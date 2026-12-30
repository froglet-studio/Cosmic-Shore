"""The inside of a living cell, at the size of a world. The core is its nucleus, pierced all over by eight-sided pores. Folded sheets
wrap half of it, beaded where things are being made. A stack of bowls stands beside them, budding bubbles from its rims. Five power plants lie
about with a wall cut open on their pleats. From one pair of barrels, roads run out to the wall, and on the roads walkers haul round loads.
"""
import math

import numpy as np

import detail as D
import world as W

KEY = "livingcell"
SEED = 1665
NAME = "The Living Cell"
DESCRIPTION = "Shrink until a cell is a world. Ride a road out from the nucleus past the walkers and their loads, slip between the folded sheets, and dive through the open wall of a power plant."
ORIGIN = {
    "maker": "a giant's own body: this is one cell of it, still running",
    "today": "the world lays it whole; radiolarians and drifters live in its fluid",
    "needs": "a structure that is always being rebuilt: roads that lengthen and shrink, and loads that walk along them",
}
A, B, C = W.TEAMS
HUB = W.unit([0.35, 0.50, 0.80])                       # where the pair of barrels is
SHEETS = W.unit([-0.55, -0.35, -0.75])                 # the middle of the folded sheets
BOWLS = W.unit([0.86, -0.42, 0.10])


def frame(d, turn=0.0):
    x, y = W.tangent_pair(W.unit(d))
    return x * math.cos(turn) + y * math.sin(turn), y * math.cos(turn) - x * math.sin(turn)


def nucleus(w):
    """The double wall round the core: pores with eight wedges and a plug, and scales between them."""
    w.part = "pores"
    pores = W.fibonacci(64)
    for i, d in enumerate(pores):
        x, y = frame(d)
        for k in range(8):
            a = k * math.tau / 8
            out = x * math.cos(a) + y * math.sin(a)
            w.plate(W.unit(d * 452 + out * 43) * 452, d, out, (24, 22, 26), W.TEAMS[i % 3])
        w.plate(d * 446, d, x, (17, 12, 17), W.BLUE)
    w.part = "envelope"
    for d in W.fibonacci(1150):
        if np.max(pores @ d) < math.cos(66 / 440):
            w.plate(d * 440, d, frame(d)[0], (31, 5, 31), W.BLUE)


def sheet_height(k, d):
    """How far out sheet k lies in the direction d: they billow, all together, and keep their distance."""
    return 520 + 66 * k + 17 * math.sin(5.1 * d[0] + 2.2 * d[1]) + 15 * math.sin(4.3 * d[2] - 3.1 * d[1] + 0.35 * k)


def sheets(w):
    """Five nested sheets, each reaching less far round than the one within, joined in pairs along a rolled edge."""
    x, y = frame(SHEETS)
    P = lambda k, polar, az: (lambda d: d * sheet_height(k, d))(SHEETS * math.cos(polar) + (x * math.cos(az) + y * math.sin(az)) * math.sin(polar))
    cut = lambda az: math.exp(-(((az - 2.2 + math.pi) % math.tau - math.pi) / 0.62) ** 2)          # laid open on one side, step below step
    reach = lambda k, az: 1.20 - 0.10 * (k // 2) + 0.10 * math.sin(3 * az + 0.6 * (k // 2)) + 0.05 * math.sin(7 * az) - cut(az) * (0.34 + 0.30 * (k // 2))
    hole = lambda k, polar, az: math.sin(5.0 * polar * math.cos(az) + 1.3 * k) * math.sin(5.0 * polar * math.sin(az) + 0.8 * k) > 0.60
    for k in range(6):
        r = 520 + 66 * k
        step = 47 / r
        for i in range(1, int(1.45 / step)):
            polar = i * step
            n = max(3, round(math.tau * math.sin(polar) * r / 47))
            for j in range(n):
                az = (j + 0.5 * (i % 2)) * math.tau / n
                edge = reach(k, az)
                if polar > edge or hole(k, polar, az):
                    continue
                e = 1e-3
                at = P(k, polar, az)
                u, v = P(k, polar + e, az) - P(k, polar - e, az), P(k, polar, az + e / max(0.05, math.sin(polar))) - P(k, polar, az - e / max(0.05, math.sin(polar)))
                nrm = W.unit(np.cross(u, v))
                w.part = "sheets"
                w.plate(at, nrm, u, (44, 5, 44), (A, C, B)[k // 2])
                if (i * 3 + j) % 4 == 0:
                    w.part = "beads"
                    side = 1 if k % 2 else -1
                    w.plate(at + W.unit(at) * side * 13, nrm, u, (13, 13, 13), (B, B, C)[k // 2] if (i + j) % 3 else W.BLUE)
        if k % 2 == 0:                                      # the rolled edge that joins this sheet to the next
            w.part = "folds"
            n = round(math.tau * math.sin(1.1) * r / 40)
            for j in range(n):
                az = j * math.tau / n
                a, b = P(k, reach(k, az) + 0.02, az), P(k + 1, reach(k, az) + 0.02, az)
                fwd = P(k, reach(k, az) + 0.06, az) - a
                w.plate((a + b) / 2 + W.unit(fwd) * 8, fwd, b - a, (34, 9, 50), W.BLUE)
    for i, d in enumerate(D.scatter(np.random.default_rng(3), 10, 0.34, ok=lambda d: d @ SHEETS > 0.62)):
        w.sow(d * (sheet_height(5, d) + 6), d, W.BED)


def bowls(w, rng):
    """The stack: seven shallow bowls, each thinner towards its middle and swollen at the rim, and the bubbles that leave it."""
    x, y = frame(BOWLS, 0.4)
    for k in range(7):
        rad = 262 - 9 * abs(k - 3) ** 1.6
        base = 560 + 47 * k
        def at(r, a):
            return BOWLS * (base + 95 * (r / 262) ** 2 + 9 * math.sin(3 * a + k)) + (x * math.cos(a) + y * math.sin(a)) * r
        dom = (B, B, A, A, A, C, C)[k]
        w.part = "bowls"
        for r in np.arange(34, rad - 24, 42):
            n = max(5, round(math.tau * r / 45))
            for j in range(n):
                a = (j + 0.5 * (int(r / 42) % 2)) * math.tau / n
                u = at(r + 2, a) - at(r - 2, a)
                v = -x * math.sin(a) + y * math.cos(a)
                w.plate(at(r, a), np.cross(u, v), u, (min(42, math.tau * r / n - 3), 6, 39), dom)
        n = 34
        w.part = "rims"
        for j in range(n):
            a = j * math.tau / n
            v = at(rad, a + 0.02) - at(rad, a - 0.02)
            w.plate(at(rad, a), BOWLS, v, (30, 19, math.tau * rad / n - 4), W.BLUE if (j + k) % 5 == 0 else dom)
        for j in range(5):
            a = rng.uniform(0, math.tau)
            bubble(w, at(rad + rng.uniform(60, 130), a), rng.uniform(17, 27), dom)
    w.sow(BOWLS * 900, BOWLS, W.CLIMB)


def bubble(w, at, r, dom, part="bubbles"):
    """A small ball of twelve faces."""
    w.part = part
    for d in W.fibonacci(14):
        w.plate(at + d * r, d, frame(d)[0], (r * 0.80, r * 0.34, r * 0.80), dom)


PLANTS = [(( -0.15, 0.96, -0.10), 0.5, 800), ((0.72, 0.30, -0.62), 1.9, 830), ((-0.80, 0.35, 0.42), 0.2, 800), ((0.05, -0.80, 0.62), 1.2, 830), ((0.45, -0.72, -0.66), 2.5, 930)]


def plants(w):
    """The power plants: a smooth outer wall with one long window, and an inner wall pleated into shelves."""
    for i, (d, turn, r) in enumerate(PLANTS):
        d = W.unit(d)
        x, y = frame(d, turn)
        at0 = d * r
        L, R, own = 235, 104, W.TEAMS[i % 3]
        face = W.unit(d * 0.8 + y * 0.6)                                       # the window looks outward and a little aside
        side = np.cross(x, face)

        def skin(s, a, rad):
            """s along the body from -1 to 1, a round it from the window's middle."""
            z = s * (L + R)
            over = max(0, abs(z) - L) / R
            q = rad * math.sqrt(max(0, 1 - over * over))
            bend = 34 * (s * s)
            return at0 + x * z - d * bend + (face * math.cos(a) + side * math.sin(a)) * q
        w.part = "outer wall"
        for z in np.arange(-L - 95, L + 96, 38):
            over = max(0, abs(z) - L) / R
            q = R * math.sqrt(1 - over * over)
            n = max(4, round(math.tau * q / 44))
            for j in range(n):
                a = (j + 0.5) * math.tau / n
                off = min(a, math.tau - a)
                if abs(z) < L - 10 and off < 0.86:
                    continue
                s = z / (L + R)
                p = skin(s, a, R)
                nrm = p - (skin(s, a, R * 0.5) if q > 12 else at0)
                w.plate(p, nrm, x, (min(42, math.tau * q / n - 3), 7, 35), own)
        for z in np.arange(-L + 6, L, 34):                                     # the window's frame
            for a in (0.88, -0.88):
                p = skin(z / (L + R), a, R + 3)
                w.plate(p, p - skin(z / (L + R), a, 0), x, (11, 13, 31), W.BLUE)
        w.part = "shelves"
        for k, z in enumerate(np.arange(-L - 10, L + 11, 37)):
            lean = 0.16 * math.sin(1.3 * k)
            for lane in range(5):
                h = -68 + 34 * lane
                wide = math.sqrt(max(0, 84 ** 2 - h ** 2))
                lo, hi = (-wide, wide * 0.55) if k % 2 else (-wide * 0.55, wide)         # the shelves reach in from either side by turns
                c = at0 + x * (z + lean * h) - d * 34 * (z / (L + R)) ** 2 + face * h * 0.92 + side * (lo + hi) / 2
                if hi - lo > 14:
                    w.plate(c, x + face * lean, side, (30, 8, hi - lo), (A, B, C)[(i + 1) % 3])
        w.sow(at0 - face * (R + 8), -face, W.WATER)


def road(d, k):
    """A road from the hub to the wall, at first together with the others, then bending to its own quarter."""
    start = HUB * 600
    end = W.unit(d) * 1125
    x, _y = frame(HUB, k * 2.4)
    m1, m2 = start + (W.unit(d + HUB * 0.9)) * 330, end * 0.80 + x * 70
    t = np.linspace(0, 1, 160)[:, None]
    P = (1 - t) ** 3 * start + 3 * (1 - t) ** 2 * t * m1 + 3 * (1 - t) * t ** 2 * m2 + t ** 3 * end
    r = np.linalg.norm(P, axis=1, keepdims=True)
    return P * np.maximum(1, 575 / r)                        # it goes over the nucleus, never through


def roads(w, rng):
    """Each road is a hollow tube of blocks laid in a rising spiral, and the walkers that use it."""
    w.part = "hub"
    for i, axis in enumerate((frame(HUB)[0], frame(HUB)[1])):
        c = HUB * (640 + 205 * i)
        u, v = W.tangent_pair(axis)
        for j in range(9):
            a = j * math.tau / 9
            out = u * math.cos(a) + v * math.sin(a)
            lean = W.unit(out * 0.7 + (-u * math.sin(a) + v * math.cos(a)) * 0.7)
            for t in range(3):
                for z in (-1, 0, 1):
                    w.plate(c + out * 74 + lean * (t * 17 - 8) + axis * z * 46, lean, axis, (15, 13, 44), (B, C)[i] if t else W.BLUE)
    ways = [d for d in W.fibonacci(26) if d @ SHEETS < 0.45 and d @ BOWLS < 0.80 and all(d @ W.unit(p[0]) < 0.93 for p in PLANTS)]
    for k, d in enumerate(ways):
        pts = W.resample(road(d, k), 34.0)
        w.part = "roads"
        up = frame(pts[1] - pts[0])[0]
        n = 7
        for i in range(1, len(pts) - 1):
            f = W.unit(pts[i + 1] - pts[i - 1])
            up = W.unit(up - f * (up @ f))
            s = np.cross(f, up)
            for j in range(n):
                if i % 2 != j % 2 and i > 6:                           # past the start a road is an open basket: every other block
                    continue
                a = j * math.tau / n
                o = up * math.cos(a) + s * math.sin(a)
                w.plate(pts[i] + o * 17 + f * 34 * (j / n - 0.5), o, f, (13, 8, 31), W.BLUE if (j - i) % n == 0 else W.TEAMS[k % 3])
        for q in np.arange(9 + 3 * (k % 3), len(pts) - 5, 11):
            walker(w, pts, int(q), rng, W.TEAMS[(k + 1) % 3])
        w.sow(pts[-3], -W.unit(pts[-3]), W.CLIMB)


def walker(w, pts, i, rng, dom):
    """Two feet on the road, one ahead of the other, legs that meet, a long neck, and a load many times its size."""
    f = W.unit(pts[i + 1] - pts[i])
    a = rng.uniform(0, math.tau)
    x, y = frame(f)
    out = x * math.cos(a) + y * math.sin(a)
    r = rng.uniform(40, 62)
    neck = pts[i] + out * 74 + f * 8
    top = neck + out * 46 + f * 14
    w.part = "walkers"
    for z in (-1, 1):
        foot = pts[i] + out * 31 + f * 27 * z
        w.plate(foot, out, f, (19, 13, 24), W.BLUE)
        leg = neck - foot
        w.plate(foot + leg * 0.55, f, leg, (7, 7, np.linalg.norm(leg) * 0.72), W.BLUE)
    w.plate((neck + top) / 2, f, top - neck, (8, 8, np.linalg.norm(top - neck) - 3), W.BLUE)
    c = top + out * (r + 5)
    if np.linalg.norm(c) + r < 1170:
        w.part = "loads"
        m = round(r * r * 4 * math.pi / 760)
        for d in W.fibonacci(m):
            w.plate(c + d * r, d, frame(d)[0], (24, 6, 24), dom)


def cages(w):
    """Coats like footballs, that pinch a bubble off the wall and carry it in."""
    import itertools
    g = (1 + 5 ** 0.5) / 2
    ico = [W.unit(np.array(p, float)) for a, b in itertools.product((1, -1), (g, -g)) for p in ((0, a, b), (a, b, 0), (b, 0, a))]
    near = [(i, j) for i, j in itertools.combinations(range(12), 2) if ico[i] @ ico[j] > 0.4]
    vert = {}
    for i, j in near:
        vert[i, j], vert[j, i] = W.unit(ico[i] * 2 + ico[j]), W.unit(ico[j] * 2 + ico[i])
    edges = [(vert[i, j], vert[j, i]) for i, j in near]
    for i in range(12):
        ring = [vert[i, j] for j in range(12) if (i, j) in vert]
        edges += [(a, b) for a, b in itertools.combinations(ring, 2) if a @ b > 0.8]
    w.part = "cages"
    for k, (d, r, dist) in enumerate((((0.1, 0.35, -0.98), 86, 1010), ((-0.98, -0.1, 0.35), 78, 1030), ((0.95, 0.42, 0.45), 80, 1030), ((-0.45, 0.80, 0.60), 74, 1040), ((-0.35, -0.45, 0.98), 84, 1010))):
        at = W.unit(d) * dist
        for a, b in edges:
            p, q = at + a * r, at + b * r
            w.plate((p + q) / 2, a + b, q - p, (9, 9, np.linalg.norm(q - p) - 7), W.TEAMS[k % 3])
        bubble(w, at, r * 0.52, W.BLUE, "cages")


def build(w):
    rng = np.random.default_rng(SEED)
    plants(w)
    bowls(w, rng)
    roads(w, rng)
    sheets(w)
    cages(w)
    nucleus(w)


def _cut(polar):
    """A direction in the middle of the side where the sheets are laid open."""
    x, y = frame(SHEETS)
    return SHEETS * math.cos(polar) + (x * math.cos(2.2) + y * math.sin(2.2)) * math.sin(polar)


SHOTS = {
    "whole": {"azimuth": 70, "elevation": 30, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 78},
    "far": {"azimuth": 215, "elevation": 10, "radius": 1010, "distance": 0.92, "centreOrigin": True, "fov": 78},
    "hub": {"pos": [int(x) for x in HUB * 1060 + frame(HUB)[0] * 170], "target": [int(x) for x in HUB * 560], "fov": 88},
    "plant": {"pos": [250, 1010, 220], "target": [-110, 790, -80], "fov": 80},
    "sheets": {"pos": [int(x) for x in _cut(1.05) * 1090], "target": [int(x) for x in _cut(0.62) * 560], "fov": 84},
    "bowls": {"pos": [int(x) for x in BOWLS * 700 + frame(BOWLS)[1] * 620], "target": [int(x) for x in BOWLS * 700], "fov": 80},
}
PARTS = {"nucleus": "Microscope", "membrane": "Germs", "cytoplasm": ("Tenfold", "streams"), "sky": "Mindyourheads"}
FLORA = [
    {"species": "Radiolarian", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "GlowThreads", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.0},
    {"species": "Tendril", "element": "Space", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.9},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Spore", "Time"), ("Spore", "Space"), ("Wisp", "Space"), ("Salp", "Time"), ("Copepod", "Mass"), ("Glasscud", "Space"))]
HIVES = []
