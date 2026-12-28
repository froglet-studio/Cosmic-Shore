"""Where a spider's thread comes from. Six jointed towers stand round the core, each with a crown of taps, and every tap is running.

What comes out is wet, and hard before it has gone its own length. The threads close over the core like the ribs of a cage, meet above it, and are
laid together into one hollow rope, which goes round the sky twice with the glue already on it in beads.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "sixtaps"
SEED = 787
NAME = "Six Taps"
DESCRIPTION = "Where a spider's thread comes from. Six jointed towers with every tap running, and the threads close over the core like a cage. Climb between the ribs to where they meet, then race down the inside of the rope they make."
ORIGIN = {
    "maker": "a builder that makes its thread as it needs it, and never runs out while it is fed",
    "today": "builders here lay prisms one at a time in a place they have picked; none of them spins",
    "needs": "a builder that draws an unbroken line of prisms behind it, and can be followed home along it",
}
SILK, TOWER, GLUE = W.TEAMS
F = W.frame([0.22, 0.26, 0.94], [0.92, -0.37, -0.11])
N = 6
TUBE = 68.0


def go(p):
    return F @ np.asarray(p, float)


def ball(r, th, az):
    return np.array([r * math.sin(th) * math.cos(az), r * math.sin(th) * math.sin(az), r * math.cos(th)])


def axis_of(k):
    az = math.tau * k / N
    return ball(1085, 2.02, az), ball(655, 1.90, az + 0.05)


def tower(w, k):
    """Three joints, each sliding inside the one below, with stiff hairs at the collars and long doors in the sides."""
    a, b = axis_of(k)
    t = W.unit(b - a)
    long = np.linalg.norm(b - a)
    x, y = W.tangent_pair(t)
    big = 1.0 if k % 2 else 0.86
    taps = []
    for j, (u0, u1, r0, r1) in enumerate(((0.02, 0.40, 138, 128), (0.42, 0.74, 114, 104), (0.76, 1.0, 92, 84))):
        rows = max(2, round((u1 - u0) * long / 46))
        for q in range(rows):
            u = u0 + (u1 - u0) * (q + 0.5) / rows
            r = (r0 + (r1 - r0) * (q + 0.5) / rows) * big
            m = round(math.tau * r / 44)
            for i in range(m):
                e = math.tau * (i + 0.5 * (q % 2)) / m
                v = x * math.cos(e) + y * math.sin(e)
                if j < 2 and 0 < q < rows - 1 and math.cos(2 * e + k) > 0.72:
                    continue
                w.part = "tower"
                w.plate(go(a + t * long * u + v * r), go(v), go(t), (math.tau * r / m * 0.92, 9, (u1 - u0) * long / rows * 0.92), TOWER)
        for u in (u0, u1):
            r = (r0 if u == u0 else r1) * big + 9
            m = round(math.tau * r / 40)
            w.part = "collar"
            for i in range(m):
                e = math.tau * i / m
                v = x * math.cos(e) + y * math.sin(e)
                w.plate(go(a + t * long * u + v * r), go(v), go(np.cross(t, v)), (15, 15, math.tau * r / m * 0.93), W.BLUE)
                if u == u1 and i % 3 == 0:
                    w.part = "hair"
                    w.rod([go(a + t * long * u + v * (r + 12 + 74 * s) + t * (8 + 58 * s * s)) for s in np.linspace(0, 1, 4)], 7, 7, 25, W.BLUE, taper=lambda s: 1.3 - 0.8 * s)
                    w.part = "collar"
    for q, (ring, m) in enumerate(((0.0, 1), (0.52, 6), (0.98, 9))):      # the crown: a dome of taps, each a small open cone
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            v = x * math.cos(e) + y * math.sin(e)
            d = W.unit(t + v * ring * 0.55)
            c = b + v * ring * 72 * big + t * (22 - 26 * ring * ring)
            p, s = W.tangent_pair(d)
            w.part = "tap"
            for h, r in ((0, 14), (24, 9)):
                for z in range(6):
                    f = math.tau * z / 6
                    g = p * math.cos(f) + s * math.sin(f)
                    w.plate(go(c + d * h + g * r), go(g + d * 0.2), go(d), (r * 1.0, 6, 22), GLUE)
            if q == 2 and i % 9 != 4 or q == 1 and i % 3 == 0:
                taps.append(c + d * 40)
    o = W.unit(np.array([a[0], a[1], 0]))
    mid = a + t * long * 0.57
    w.sow(go(mid + np.cross(t, o) * 116 * big), go(np.cross(t, o)), W.CLIMB)
    w.sow(go(a + t * long * 0.41 + o * 142 * big), go(o), W.LEDGE)
    return taps


def threads(w, taps):
    """Every thread bows out round the core and comes in again to one ring above it, turning a sixth of the way as it goes."""
    every = sorted(taps, key=lambda c: math.atan2(c[1], c[0]))
    for i, c in enumerate(every):
        az, rho, z = math.atan2(c[1], c[0]), math.hypot(c[0], c[1]), c[2]
        pts = []
        for u in np.linspace(0, 1, 40):
            r = TUBE + (rho - TUBE) * math.cos(math.pi / 2 * u) ** 0.62
            h = z + (745 - z) * u ** 1.12
            e = az + 1.05 * u ** 1.4
            pts.append(np.array([r * math.cos(e), r * math.sin(e), h]))
        w.part = "thread"
        w.rod([go(p) for p in pts], 12, 7, 38, SILK if i % 5 else W.BLUE, normal=W.unit)
    return every


def rope_line():
    pts = [np.array([0, 0, z]) for z in np.linspace(700, 860, 12)]
    for q in np.linspace(0.0, 1, 520):
        th = 0.06 + 1.24 * q ** 0.60
        pts.append(ball(985, th, 0.6 + 2.0 * math.tau * q))
    P = W.resample(np.array(pts), 12)
    for _ in range(26):
        P[1:-1] = (P[:-2] + P[1:-1] * 2 + P[2:]) / 4
    return W.resample(P, 34)


ROPE = rope_line()


def rope(w):
    n = len(ROPE)
    up = np.array([1.0, 0, 0])
    m = 9
    strands = [[] for _ in range(m)]
    for i in range(n):
        t = W.unit(ROPE[min(i + 1, n - 1)] - ROPE[max(i - 1, 0)])
        up = W.unit(up - t * (up @ t))
        s = np.cross(t, up)
        for j in range(m):
            e = math.tau * (j / m + i / 26)
            strands[j].append(ROPE[i] + (up * math.cos(e) + s * math.sin(e)) * TUBE)
        if i % 9 == 5:                                           # a hoop of glue, and round beads hung under it
            w.part = "glue"
            for z in range(12):
                e = math.tau * z / 12
                v = up * math.cos(e) + s * math.sin(e)
                w.plate(go(ROPE[i] + v * (TUBE + 19)), go(v), go(np.cross(t, v)), (30, 19, math.tau * (TUBE + 12) / 12 * 0.93), GLUE)
            o = W.unit(ROPE[i])
            v = W.unit(-o - t * (-o @ t))
            c = ROPE[i] + v * (TUBE + 62)
            if np.linalg.norm(c) > 460:
                w.part = "bead"
                R = 26 if i % 2 else 19
                for g in W.fibonacci(14 if R > 20 else 9):
                    w.plate(go(c + g * R), go(g), go(np.cross(g, [0.3, 0.7, 0.2])), (R * 0.80, 9, R * 0.80), GLUE)
            if i % 27 == 5:
                w.sow(go(ROPE[i] - v * (TUBE + 32)), go(-v), W.BED if i % 2 else W.WATER)
    w.part = "rope"
    for j in range(m):
        w.rod([go(p) for p in strands[j]], 32, 9, 40, W.BLUE if j % 3 == 0 else SILK, normal=None)


def build(w):
    taps = [c for k in range(N) for c in tower(w, k)]
    threads(w, taps)
    rope(w)
    land.first(w, "tap", "glue", "collar", "rope")
    room.open_starts(w)


def eye(p, q, fov=92, up=(0, 0, 1)):
    return {"pos": go(p).round(1).tolist(), "target": go(q).round(1).tolist(), "fov": fov, "up": go(up).round(3).tolist()}


_a, _b = axis_of(4)
_o = W.unit(np.array([_b[0], _b[1], 0]))
SHOTS = {
    "whole": eye((-330, -1120, -60), (0, 0, 130), 104),
    "cage": eye((250, -520, 60), (0, 0, 640), 100),
    "taps": eye(_b + _o * 330 + np.array([0, 0, 260]), _b - np.array([0, 0, 10]), 90),
    "rope": eye(ROPE[44], ROPE[52], 100, ROPE[44]),
    "meet": eye((560, -640, 560), (0, 0, 760), 88),
}
PARTS = {"nucleus": "Hereisyourtrouble", "membrane": "Webweaver", "cytoplasm": ("Cobweb", "streams"), "sky": "Jackolanterns"}
FLORA = [
    {"species": "GlowThreads", "element": "Time", "count": 3, "cap": 5, "sites": W.WATER, "scale": 0.3},
    {"species": "SpiderLily", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.35},
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 6, "sites": W.CLIMB, "scale": 0.3},
    {"species": "PassionFlower", "element": "Space", "count": 5, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Time"), ("WhipSpider", "Charge"), ("Midge", "Mass"), ("Harvestman", "Space"))]
HIVES = []
