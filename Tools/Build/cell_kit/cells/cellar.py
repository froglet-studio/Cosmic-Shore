"""A cellar under a whole world: barrels as wide as a road, lying in rows on the floor and round the vault, some with both ends out."""
import math

import numpy as np

import quilt as Q
import world as W

KEY = "cellar"
SEED = 101
NAME = "The Great Cellar"
DESCRIPTION = "Something has been left down here to get better with age. Barrels as wide as a road lie in rows round the vault, bottles stand racked between the ribs, and one tap in the floor has been dripping for a century. Half the barrels have lost their ends, so take the short way, straight through one and into the next."
ORIGIN = {
    "maker": "built: coopers bent every stave over a fire and drove the hoops down on them",
    "today": "a crystal is worth the same whenever it is taken; the world lays the cellar and nothing in it ripens yet",
    "needs": "a crystal that grows richer the longer it is left, so that a team can guard a barrel and choose when to open it",
}
JADE, RUBY, GOLD = W.TEAMS
WALL = 1100.0
AXIS = W.unit(np.array([-0.22, 0.95, 0.24]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


MOUTHS = [(at(1.571, 0), 0.27), (at(-1.571, 0), 0.27), (at(0.0, 0.79), 0.20), (at(0.0, 2.88), 0.20), (at(0.0, 4.97), 0.20)]
RIBS = 12


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, at, up, profile, colour, course=50, pane=52, thick=9):
    """A thing off a potter's wheel, in level courses. profile = [(height, radius)]; colour(t) for t up the profile, 0 to 1."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        slant = math.hypot(h1 - h0, r1 - r0)
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            out = W.unit(o * (h1 - h0) - up * (r1 - r0))
            w.plate(at + up * h + o * r, out, go, (math.tau * r / many * 0.92, thick, slant * 0.92), colour(t))


def barrel(w, c, axis, R, L, wood, hoop, ends=(False, False), up=None):
    """A barrel about c: bent staves, six hoops, a bung, and a head let into any end that still has one."""
    u, v = W.tangent_pair(axis)
    if up is not None:
        u = W.unit(up - axis * (up @ axis))
        v = np.cross(axis, u)
    n, m = 14, 4
    r = lambda z: R * (1 - 0.23 * (2 * z) ** 2)
    for k in range(n):
        f = math.tau * (k + 0.5) / n
        o = u * math.cos(f) + v * math.sin(f)
        for j in range(m):
            z0, z1 = j / m - 0.5, (j + 1) / m - 0.5
            a, b = c + axis * z0 * L + o * r(z0), c + axis * z1 * L + o * r(z1)
            go = W.unit(b - a)
            w.plate((a + b) / 2, W.unit(o - go * (o @ go)), go, (math.tau * r((z0 + z1) / 2) / n * 0.91, 12, np.linalg.norm(b - a) * 0.95), wood)
    for z in (-0.45, -0.20, 0.20, 0.45):
        w.ring(c + axis * z * L, axis, r(z) + 23, 30, 13, 14, W.BLUE if abs(z) > 0.3 else hoop, fill=0.97)
    if up is not None:
        w.plate(c + u * (R + 17), u, axis, (40, 18, 40), hoop)
    for e, shut in zip((-1, 1), ends):
        if not shut:
            continue
        at_, q = c + axis * e * L * 0.445, r(0.445) - 12
        for k in range(7):
            x = -q + 2 * q * (k + 0.5) / 7
            h = math.sqrt(max(0, q * q - x * x))
            for s in (-0.5, 0.5):
                w.plate(at_ + u * x + v * s * h, axis * e, v, (2 * q / 7 * 0.92, 10, h * 0.95), wood if k != 3 else hoop)


def bottle(w, foot, up, H, glass, wax):
    turned(w, foot, up, [(0.02 * H, 0.13 * H), (0.56 * H, 0.145 * H), (0.70 * H, 0.052 * H), (0.90 * H, 0.044 * H)], lambda t: glass, 0.17 * H, 0.13 * H)
    w.add(foot + up * 0.955 * H, W.frame(up), (0.085 * H, 0.085 * H, 0.10 * H), wax)
    u, v = W.tangent_pair(up)
    for k in range(3):                                         # a label, a little askew
        a = 0.62 * (k - 1)
        o = u * math.cos(a) + v * math.sin(a)
        w.plate(foot + up * 0.33 * H + o * 0.155 * H, o, W.unit(up + 0.08 * v), (0.088 * H, 9, 0.21 * H), W.BLUE)


def rack():
    """[(middle, axis, up, half width, length, ends, colour)]: barrels on the wall between the ribs, along each row or across it."""
    out = []
    for t, lat in enumerate((0.92, 0.42, -0.42, -0.92)):
        for k in range(RIBS):
            c = at(lat, math.tau * (k + 0.5) / RIBS)
            if abs(lat) > 0.6 and k % 2:
                continue
            if any(angle(c, m) < a + 0.17 for m, a in MOUTHS):
                continue
            big = abs(lat) < 0.6
            round_ = W.unit(np.cross(AXIS, c))
            axis = round_ if (k + t) % 3 else W.unit(np.cross(round_, c))
            R, L = (158, 400) if big else (128, 340)
            out.append((c * (1068 - R), axis, -c, R, L, ((k + t) % 2 == 0, False) if (k * 2 + t) % 3 == 0 else (False, False), (k + 2 * t) % 3))
    return out


RACK = rack()
CASKS = W.fibonacci(9) @ W.frame(AXIS, _x).T                   # standing on the floor


def build(w):
    w.part = "barrel"
    for c, axis, up, R, L, ends, t in RACK:
        barrel(w, c, axis, R, L, W.TEAMS[t], W.TEAMS[(t + 1) % 3], ends, up)
        side = np.cross(axis, up)
        for e in (-1, 1):                                      # chocks, so that nothing rolls
            for z in (-0.27, 0.27):
                w.plate(c - up * (R * 0.80) + side * e * R * 0.72 + axis * z * L, W.unit(up + side * -e), axis, (52, 40, 34), W.BLUE)
    for k, d in enumerate(CASKS):
        lie = W.unit(np.cross(AXIS + 0.1 * _x, d))
        if k % 3 == 1:                                         # standing on end, open at the top
            barrel(w, d * 598, d, 112, 290, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3])
        else:
            barrel(w, d * 552, lie, 104, 290, W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], (k % 3 == 0, False), d)
        if k % 3 == 0:                                         # and a tap in the end, with what it has dripped
            u = -lie
            q = d * 516 + u * 142
            w.rod([q, q + u * 44], 20, 20, 23, W.BLUE, normal=d)
            w.plate(q + u * 28 + d * 24, d, np.cross(d, u), (14, 30, 50), W.TEAMS[2])
            for j in range(3):
                w.add(q + u * 42 - d * (22 + 20 * j), W.frame(d), (9, 9, 13), W.TEAMS[(k + 1) % 3])
    w.part = "rib"                                             # the vault: a round arch from pole to pole between every two stacks
    for k in range(RIBS):
        lon = math.tau * k / RIBS
        side = W.unit(np.cross(AXIS, at(0, lon)))
        runs, run = [], []
        for lat in np.linspace(-1.27, 1.27, 90):
            c = at(lat, lon)
            if any(angle(c, m) < a + 0.05 for m, a in MOUTHS):
                runs, run = runs + [run], []
            else:
                run.append(c)
        for run in runs + [run]:
            if len(run) < 6:
                continue
            w.rod([c * 1062 for c in run], 46, 44, 96, W.BLUE, normal=lambda p: -W.unit(p), fill=0.93)
            for e in (-1, 1):
                w.rod([c * 1030 + side * e * 14 for c in run], 13, 14, 88, W.TEAMS[k % 3], normal=lambda p: -W.unit(p), fill=0.92)
    w.part = "band"
    for lat in (1.27, 0.68, -0.68, -1.27):
        n = int(round(math.tau * math.cos(lat) * 1060 / 60))
        for k in range(n):
            c = at(lat, math.tau * (k + 0.5) / n)
            w.plate(c * 1058, -c, np.cross(AXIS, c), (34, 34, 54), W.BLUE)
    w.part = "bottle"                                          # bottles stood in threes where a barrel would not go
    k = 0
    for lat in (0.0, 1.12, -1.12):
        for j in range(RIBS):
            c = at(lat, math.tau * (j + 0.5) / RIBS)
            if any(angle(c, m) < a + 0.10 for m, a in MOUTHS) or lat and j % 2 == 0:
                continue
            s = np.cross(AXIS, c)
            for e in (-1, 0, 1):
                d = W.unit(c + W.unit(s) * e * 0.095)
                bottle(w, d * 1078, -d, 330.0 - 40 * abs(e), W.TEAMS[(k + e) % 3], W.TEAMS[(k + e + 1) % 3])
            k += 1
    w.part = "mouth"
    for m, a in MOUTHS:
        u, v = W.tangent_pair(m)
        n = int(math.tau * math.sin(a) * WALL / 48)
        for k in range(n):
            f = math.tau * k / n
            d = W.unit(m * math.cos(a) + (u * math.cos(f) + v * math.sin(f)) * math.sin(a))
            w.plate(d * WALL, d, np.cross(d, m), (30, 32, 43), W.BLUE)
    w.part = "rock"                                            # plain dark courses, so that what stands before them shows
    rows = 42
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * WALL / 94)))
        for b in range(n):
            d = at(lat, math.tau * (b + 0.5 * (a % 2)) / n)
            if any(angle(d, m) < r + 0.05 for m, r in MOUTHS):
                continue
            w.plate(d * (WALL + 13), d, W.unit(np.cross(AXIS, d)), (74, 9, math.tau * math.cos(lat) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"                                           # flagstones, worn in a path from cask to cask, and puddles under the taps
    for d in W.fibonacci(950):
        a = np.arccos(np.clip(CASKS @ d, -1, 1))
        k = int(np.argmin(a))
        if a[k] < 0.13 and k % 3 == 1:
            continue
        wet = k % 3 == 0 and a[k] > 0.22 and math.acos(float(np.clip(d @ W.unit(CASKS[k] * 516 - W.unit(np.cross(AXIS + 0.1 * _x, CASKS[k])) * 185), -1, 1))) < 0.17
        w.plate(d * (438 if wet else 444), d, W.unit(np.cross(AXIS, d)), (27, 6, 36), W.TEAMS[(k + 1) % 3] if wet else W.TEAMS[k % 3] if int(a[k] / 0.08) == 4 else W.BLUE)
    open_ = [d for d in W.fibonacci(260) if (CASKS @ d).max() < math.cos(0.36)]
    for k, j in enumerate(Q.spaced(np.array(open_) * 440, 100)):
        w.sow(open_[j] * 437, open_[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for lat in (0.68, -0.68, 0.2, -0.2):
        for k in range(RIBS):
            c = at(lat, math.tau * (k + 0.03) / RIBS)
            if all(angle(c, m) > a + 0.1 for m, a in MOUTHS):
                w.sow(c * 1030, -c, W.WATER)
    Q.first(w, "barrel", "rib")
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0), (7, 700, 0))


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_b = next(b for b in RACK if b[3] == 158 and not any(b[5]))
_c, _a, _u = _b[:3]
_t = at(0.0, math.tau * 0.5 / RIBS + math.tau * 5 / RIBS)
SHOTS = {
    "whole": {"azimuth": -147, "elevation": 4, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "through": eye(_c - _a * 175, _c + _a * 400 + _u * 60, _u, 92),
    "vault": eye(at(0.0, 1.45) * 600, at(0.12, 2.35) * 960, -at(0.05, 2.0), 92),
    "floor": eye(W.unit(CASKS[3] + 0.75 * W.tangent_pair(CASKS[3])[0]) * 720, CASKS[3] * 540, CASKS[3], 88),
}
PARTS = {"nucleus": "Rootball", "cytoplasm": ("Drop", "clumps"), "sky": "Hearth"}
FLORA = [
    {"species": "LanternCap", "element": "Charge", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.3},
    {"species": "GlowThreads", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "GhostBells", "element": "Space", "count": 7, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Time", "count": 8, "cap": 12, "sites": W.CLIMB, "scale": 1.5},
    {"species": "MossBeard", "element": "Time", "count": 8, "cap": 10, "sites": W.WATER, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Flittermouse", "Space"), ("Harvestman", "Time"), ("Harvestman", "Mass"), ("Isopod", "Charge"), ("Firefly", "Space"), ("Copepod", "Charge"))]
HIVES = []
