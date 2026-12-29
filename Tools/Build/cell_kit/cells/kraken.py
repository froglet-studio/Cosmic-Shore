"""One great octopus that died holding the core: a mantle over one pole and eight arms wrapped down round it.

The mantle is a woven sac with two open eyes and an open siphon, so a pilot can go in at an eye and out at the siphon.
Each arm is a broad ribbon with two rows of suckers on the side it held the core with; the arms wind round, part, and
end in curls at the far pole. The web between the arms' roots is still there. The hooks near the arms' tips still cut.
Its last ink never cleared: it hangs over the core in curls. Under it are the shells of everything it ate.
"""
import math

import numpy as np

import detail as D
import world as W
from lineup import Seat, surface

KEY = "kraken"
SEED = 101
NAME = "Kraken"
DESCRIPTION = "Eight arms still hold the core. Go in at an eye and out at the siphon, then run the suckers down to the curls, and mind the hooks near the tips."
ORIGIN = {
    "maker": "one giant octopus that took the core for prey and was jousted for every crystal while it held on",
    "today": "a living Kraken circles outside, small Octopuses hunt within, and a giant's body is laid down whole, stings live (ECOSYSTEM 26.11)",
    "needs": "the eight-armed Octopus as a giant; the Kraken the game has is a squid that circles outside the cell",
}
AX = W.unit(np.array([0.30, 1.0, 0.18]))
U, V = W.tangent_pair(AX)
S0 = Seat(np.zeros(3), AX)
ROOT = 690.0
ARM = 170


def on(r, lat, lon):
    """A point at `lat` from the mantle's pole (0) to the far pole (pi), `lon` round the axis."""
    return (AX * math.cos(lat) + (U * math.cos(lon) + V * math.sin(lon)) * math.sin(lat)) * r


def arm_line(k):
    """An arm's middle line: out of the head, over the shoulder, down round the core in its own slow wave, and a curl."""
    a0 = k * math.tau / 8
    pts = []
    for t in np.linspace(0, 1, ARM):
        lat = 0.22 + 2.36 * t ** 0.92
        lon = a0 + 0.95 * t + 0.42 * math.sin(t * 6.4 + k * 2.2) * t
        r = ROOT + 130 * math.sin(math.pi * min(1, t * 1.5)) ** 2 * (0.75 + 0.25 * math.cos(k * 1.9)) + 95 * math.sin(t * 7.3 + k * 1.7) * t
        pts.append(on(r, lat, lon))
    pts = np.array(pts)
    for _ in range(70):
        pts[1:-1] += 0.5 * ((pts[:-2] + pts[2:]) / 2 - pts[1:-1])
    pts = list(pts)
    # the curl: the last of the arm wound outward in the plane of its travel and the way out
    p, d = pts[-1], W.unit(pts[-1] - pts[-3])
    out = W.unit(p - d * (p @ d))
    R, turn = 92.0, 1.45 + 0.25 * (k % 3)
    c = p + out * R
    for q in np.linspace(0, 1, 62)[1:]:
        a = q * turn * math.tau
        r = R * math.exp(-1.35 * q)
        side = np.cross(d, out) * 46 * q
        pts.append(c - out * r * math.cos(a) + d * r * math.sin(a) + side)
    p = W.resample(pts, 6.5)
    for _ in range(90):                                   # let the bend into the curl run out into the arm on both sides
        p[1:-1] += 0.5 * ((p[:-2] + p[2:]) / 2 - p[1:-1])
    return W.resample(p, 13.0)


def arm(w, k):
    line = arm_line(k)
    n = len(line) - 1
    own, other = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
    wide = lambda t: 62 * (1 - t) ** 0.85 + 7
    for i in range(n):
        t = i / n
        a = W.unit(line[i + 1] - line[i])
        mid = (line[i] + line[i + 1]) / 2
        up = W.unit(mid - a * (mid @ a))
        side = np.cross(up, a)
        b = wide(t)
        w.part = "arm"
        # three plates across: a flat back and two shoulders that turn down, so the arm is round and not a plank
        if i % 2 == 0 and i + 2 <= n:
            L = np.linalg.norm(line[i + 2] - line[i]) * 0.86
            mid2 = line[i + 1]
            band = (i // 2) % 7 == 6
            w.plate(mid2 + up * b * 0.20, up, a, (b * 0.50, 5, L), other if band else own)
            for m in (-1, 1):
                w.plate(mid2 + side * m * b * 0.44 - up * b * 0.02, W.unit(up * 0.62 + side * m), a, (b * 0.40, 5, L), other if band else own)
        # two rows of suckers on the side that held the core, each a cup of six small plates; hooks where the arm is thin
        gap = max(2, int(round(b * 0.52 / 13)))
        if i % gap == 0 and 0.03 < t < 0.93:
            for m in (-1, 1):
                r = b * 0.165
                c = mid + side * m * b * 0.235 - up * (b * 0.20 + 4)
                w.part = "sucker"
                if 0.62 < t < 0.80 and (i // gap) % 3 == 0:
                    w.rod([c, c - up * (18 + b * 0.35) + a * 6], 4.5, 4.5, 30, own, W.DANGER, normal=a)
                elif r > 3.4:
                    w.ring(c, up, r, 4 + b * 0.07, 2.2, 6 if b > 46 else 5, W.BLUE, fill=0.72)
        if i % 9 == 4 and t < 0.75:
            w.sow(mid + up * (b * 0.24 + 7), up, W.BED)
        if i % 13 == 6 and 0.08 < t < 0.8:
            w.sow(mid - up * (b * 0.24 + 16), -up, W.WATER)
    w.sow(line[-1] + W.unit(line[-1]) * 10, W.unit(line[-1]), W.LEDGE)


# the mantle: a sac leaning over the pole, wide at the back and drawn in at the neck
HEAD = Seat(AX * 672, AX)


def sac(u, v):
    """u round, v from the neck (0) to the crown (1)."""
    r = 205 * math.sin(math.pi * (0.17 + 0.79 * v)) ** 0.72
    c = HEAD.o + AX * (440 * v * (1 - 0.10 * v)) + U * (110 * v * v)
    c = c + AX * 14
    return c + (U * math.cos(u * math.tau) * 1.0 + V * math.sin(u * math.tau) * 0.92) * r


def head(w):
    eyes = [(0.21, 0.41), (0.79, 0.41)]
    siphon = (0.5, 0.27)
    def far(i, j, q, nu, nv):
        du = abs(((i + 0.5) / nu - q[0] + 0.5) % 1 - 0.5) * nu
        return math.hypot(du / (3.7 if q in eyes else 3.6), ((j + 0.5) / nv - q[1]) * nv / (4.0 if q in eyes else 3.4))
    nu, nv = 46, 20
    hole = lambda i, j: any(far(i, j, q, nu, nv) < 1 for q in eyes + [siphon])
    w.part = "eye"
    for q in eyes + [siphon]:
        c = sac(*q)
        n = W.unit(np.cross(sac(q[0] + 0.01, q[1]) - c, sac(q[0], q[1] + 0.01) - c))
        n = n if n @ (c - HEAD.o - AX * 120) > 0 else -n
        w.ring(c + n * 10, n, 80 if q in eyes else 56, 18, 7, 30 if q in eyes else 22, W.BLUE, fill=0.88)
        if q in eyes:
            w.ring(c + n * 13, n, 101, 17, 6, 32, W.TEAMS[eyes.index(q)], fill=0.88, face="axis")
            # the slot of the pupil, a bar across the open eye
            along = W.unit(np.cross(n, AX))
            for m in (-1, 1):
                w.rod([c + n * 10 + along * m * 67, c + n * 10 + along * m * 24], 17, 6, 19, W.GOLD if m > 0 else W.RUBY, normal=n)
        else:                                             # the siphon: a short tube that leans out of the neck
            for g in range(5):
                w.ring(c + n * (28 + 19 * g), n, 53 - 5 * g, 15, 5, 22, W.TEAMS[g % 3], fill=0.86)
    w.part = "mantle"
    # two arms in eight are gold, so the skin is: gold, with the great spots an angry octopus wears
    spots = [(0.00, 0.50), (0.00, 0.80), (0.50, 0.62), (0.34, 0.78), (0.66, 0.78)]

    def dom(i, j):
        if any(far(i, j, q, nu, nv) < 1.35 for q in eyes):
            return W.BLUE
        for g, q in enumerate(spots):
            d = far(i, j, q, nu, nv) * (1.1 if g % 2 else 0.95)
            if d < 0.75:
                return W.TEAMS[g % 2]
            if d < 1.12:
                return W.BLUE
        return W.GOLD
    surface(w, sac, nu, nv, dom, 4, 0.86, skip=hole)
    w.sow(sac(0.02, 0.98) + AX * 12, AX, W.CLIMB)
    for i in range(10):
        p = sac(i / 10 + 0.05, 0.72)
        w.sow(p + W.unit(p - HEAD.o - AX * 200) * 8, W.unit(p - HEAD.o - AX * 200), W.BED)
    for i in range(6):
        w.sow(sac(i / 6, 0.92) - AX * 16, -AX, W.BASKET)


def web(w):
    """The skin between the arms' roots, hung in a curve from arm to arm and thinning to its edge."""
    lines = [arm_line(k) for k in range(8)]
    w.part = "web"
    for k in range(8):
        a, b = lines[k], lines[(k + 1) % 8]
        def sheet(u, v, a=a, b=b):
            i = 3 + v * (30 - 13 * math.sin(math.pi * u))
            j = int(i)
            f = i - j
            p = (a[j] * (1 - f) + a[j + 1] * f) * (1 - u) + (b[j] * (1 - f) + b[j + 1] * f) * u
            return p * (1 - 0.045 * math.sin(math.pi * u))
        surface(w, sheet, 7, 11, lambda i, j, k=k: W.BLUE if j == 10 else W.TEAMS[(k + (1 if i > 3 else 0)) % 3], 2.5, 0.82,
                skip=lambda i, j: i in (0, 6) and j > 1)


def ink(w, room, d, go, size, dom, hand):
    """A curl of ink: a ribbon wound into a spiral that lifts toward its eye and thins."""
    side = np.cross(d, go)
    w.part = "ink"
    pts = []
    for t in np.linspace(0, 1, 90):
        a = hand * t * 2.1 * math.tau
        r = size * (1 - t) ** 0.8 + 5
        o = go * math.cos(a) + side * math.sin(a)
        pts.append(W.unit(d * 460 + o * r) * (458 + size * 0.75 * t))
    if room.free(pts[0], 10) and room.free(pts[-1], 12):
        w.rod(pts, 13, 2.8, 17, dom, normal=lambda q: W.unit(q), taper=lambda t: 1.25 - 0.85 * t)


def midden(w, d, go, size, dom):
    """An empty clam, open at the hinge: two ribbed fans."""
    side = np.cross(d, go)
    w.part = "clam"
    for m in (-1, 1):
        up = W.unit(d * (0.75 if m > 0 else 0.12) + go * m)
        n = np.cross(side, up)
        for k in range(4):
            a = (k - 1.5) * 0.42
            o = W.unit(up * math.cos(a) + side * math.sin(a))
            w.plate(d * 434 + o * size * 0.52, n, o, (size * 0.24, 3, size * 0.74), dom if k % 2 else W.BLUE)


def den(w, rng):
    room = D.Room(w)
    swirl = D.wander(6, 1.4)
    n = 0
    for d in D.scatter(rng, 60, 0.42):
        if n < 24:
            ink(w, room, d, swirl(d), 62 + 34 * rng.random(), W.BLUE if n % 3 else W.TEAMS[n // 3 % 3], 1 if n % 2 else -1)
            n += 1
    room.see()
    n = 0
    for d in D.scatter(rng, 120, 0.17):
        size = 26 + 22 * rng.random()
        if n < 56 and room.free(d * 444, size * 0.6, 24):
            midden(w, d, swirl(d), size, W.TEAMS[n % 3])
            n += 1


def build(w):
    for k in range(8):
        arm(w, k)
    head(w)
    web(w)
    den(w, np.random.default_rng(SEED))


SHOTS = {
    "whole": {"azimuth": 34, "elevation": 14, "radius": 1050, "distance": 1.02, "centreOrigin": True, "fov": 48},
    "head": {"pos": [1240, 1080, 700], "target": [300, 800, 150], "fov": 62},
    "arms": {"pos": [900, -300, 760], "target": [300, -260, -200], "fov": 78},
    "ink": {"pos": [430, 60, 300], "target": [40, -160, 430], "fov": 84},
    "under": {"pos": [560, -900, 520], "target": [-120, -520, -100], "fov": 78},
}
PARTS = {"nucleus": "Krakenship", "membrane": "Seaserpent", "cytoplasm": ("Jelly", "clumps"), "sky": "Kelpbeds"}
FLORA = [
    {"species": "Coral", "element": "Time", "count": 16, "cap": 24, "sites": W.BED, "scale": 1.2},
    {"species": "Anemone", "element": "Charge", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.7},
    {"species": "Rosette", "element": "Mass", "count": 12, "cap": 18, "sites": W.BED, "scale": 1.3},
    {"species": "GiantKelp", "element": "Space", "count": 12, "cap": 18, "sites": W.BED, "scale": 4.0},
    {"species": "VeilLantern", "element": "Space", "count": 14, "cap": 20, "sites": W.WATER, "scale": 3.5},
    {"species": "BeardLichen", "element": "Time", "count": 12, "cap": 18, "sites": W.WATER, "scale": 0.8},
    {"species": "Lantern", "element": "Time", "count": 6, "cap": 8, "sites": W.LEDGE, "scale": 1.6},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Octopus", "Time"), ("Octopus", "Charge"), ("Nettle", "Space"), ("Ammon", "Mass"), ("Copepod", "Time"), ("Plume", "Space"))]
COLONIES = [{"colony": "kraken", "head": (-0.2, 0.3, -1.0), "axis": (0.3, 0.93, 0.2)}]
HIVES = []
