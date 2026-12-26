"""A temple cut into the living rock: eight giant faces asleep between six doorways, and a pillar at every edge between."""
import detail
import itertools
import math

import numpy as np

import quilt as Q
import world as W

KEY = "faces"
SEED = 89
NAME = "Stone Sleepers"
DESCRIPTION = "Someone hollowed a temple out of solid rock and left eight giants asleep in its walls. Come in under a doorway of seven frames, weave between the lotus pillars, and fly close enough to a face to count its eyelashes. So far nobody has woken one."
ORIGIN = {
    "maker": "carved, not built: every piece here is rock that was left when the rest was taken away",
    "today": "a blast already clears mass out of what stands; no one can choose a shape to leave, so the world lays the temple",
    "needs": "a fine cut that takes one prism at a time, so that pilots can carve a wall between them and sign it",
}
WALL = 1100.0
_T = W.frame([0.25, 0.2, 0.95], [-0.1, 0.97, 0.2])
NORTH = _T @ np.array([0.0, 1, 0])
DOORS = [_T @ np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1), (0, 1, 0), (0, -1, 0))]
HEADS = [_T @ W.unit(np.array(v, float)) for v in itertools.product((-1, 1), repeat=3)]
PILLARS = [_T @ W.unit(np.array(v, float)) for v in itertools.product((-1, 0, 1), repeat=3) if sum(abs(x) for x in v) == 2]
LAMPS = [W.unit(d + 0.62 * h) for d in DOORS for h in HEADS if d @ h > 0]
DOOR = (185.0, 235.0)                                          # half its width, half its height


def upright(c):
    """(right, up) on the wall at c, up towards the north door."""
    up = NORTH - c * (NORTH @ c)
    up = W.unit(up) if np.linalg.norm(up) > 0.1 else W.unit(_T @ np.array([0.0, 0, 1]))
    return np.cross(up, -c), up


def bump(x, y, a, b, p, q):
    return math.exp(-((x - a) / p) ** 2 - ((y - b) / q) ** 2)


def relief(x, y):
    """How far a sleeping face stands out at (x, y), in half widths: x across, y up from the bridge of the nose."""
    k = 1 - (x / 1.02) ** 2 - ((y + 0.12) / 1.22) ** 2
    if k <= 0.01:
        return None
    z = 0.80 * k ** 0.42
    s = abs(x)
    z += 0.27 * math.exp(-(x / (0.10 + 0.05 * max(0, 0.3 - y))) ** 2) * (1 / (1 + math.exp(-(y + 0.33) / 0.03))) * (1 / (1 + math.exp((y - 0.30) / 0.10))) * (1.25 - 0.9 * y)
    z += 0.13 * bump(s, y, 0.15, -0.26, 0.09, 0.08)            # nostrils
    z += 0.11 * math.exp(-((y - 0.33 - 0.10 * math.sin(s * 2.6)) / 0.07) ** 2) * (1 if s < 0.80 else 0)      # brow
    z -= 0.13 * bump(s, y, 0.42, 0.20, 0.24, 0.10)             # the socket, and the lid closed over the eye
    z += 0.19 * bump(s, y, 0.42, 0.08, 0.22, 0.105)
    z += 0.09 * math.exp(-((y + 0.57 - 0.30 * x * x) / 0.05) ** 2) * math.exp(-(x / 0.30) ** 4)            # a closed mouth, turned up at the ends
    z += 0.10 * math.exp(-((y + 0.71 - 0.30 * x * x) / 0.055) ** 2) * math.exp(-(x / 0.24) ** 4)
    z += 0.10 * bump(x, y, 0, -1.02, 0.26, 0.14)               # chin
    z += 0.05 * bump(s, y, 0.55, -0.28, 0.22, 0.22)            # cheek
    return z


def part_of(x, y):
    s = abs(x)
    if s < 0.78 and abs(y - 0.33 - 0.10 * math.sin(s * 2.6)) < 0.045:
        return "brow"
    if ((s - 0.42) / 0.27) ** 2 + ((y - 0.08) / 0.115) ** 2 < 1:
        return "lid"
    return "skin"


def face(w, c, S, skin, trim):
    """One sleeper: S is half the width of its face."""
    r, up = upright(c)
    to = lambda x, y, z: c * (WALL - 18 - z * S) + (r * x + up * (y - 0.16)) * S
    n = 20
    g = 2.0 / n
    e = 0.02
    for i in range(n):
        for j in range(int(2.5 / g)):
            x, y = -1 + g * (i + 0.5), -1.32 + g * (j + 0.5)
            z = relief(x, y)
            if z is None:
                continue
            zx = ((relief(x + e, y) or z) - (relief(x - e, y) or z)) / (2 * e)
            zy = ((relief(x, y + e) or z) - (relief(x, y - e) or z)) / (2 * e)
            zx, zy = np.clip(zx, -1.8, 1.8), np.clip(zy, -1.8, 1.8)
            normal = W.unit(-c - r * zx - up * zy)
            along = W.unit(up - c * zy)
            what = part_of(x, y)
            w.plate(to(x, y, z + (0.02 if what != "skin" else 0)), normal, along, (g * S * 0.93 * math.sqrt(1 + zx * zx), 10 if what == "skin" else 17, g * S * 0.93 * math.sqrt(1 + zy * zy)), {"skin": skin, "brow": W.BLUE, "lid": trim}[what])
    smile = [to(x, -0.64 + 0.42 * x * x, relief(x, -0.64 + 0.42 * x * x) + 0.12) for x in np.linspace(-0.38, 0.38, 25)]
    w.rod(smile, 0.034 * S, 13, 0.075 * S, W.BLUE, normal=-c, fill=0.94)
    for s in (-1, 1):                                          # lashes along the closed lid, and long ears with a ring in each
        for k in range(8):
            q = 0.20 + 0.062 * k
            y = 0.005 - 0.055 * math.sin(math.pi * k / 7)
            w.plate(to(s * q, y - 0.05, relief(s * q, y) + 0.05), W.unit(-c - up * 0.5), W.unit(-up - c * 0.9 + r * s * (q - 0.42) * 1.2), (0.034 * S, 9, 0.115 * S), W.BLUE)
        ear = [(1.03, 0.32), (1.16, 0.36), (1.19, 0.12), (1.12, -0.18), (1.10, -0.50), (1.04, -0.66), (1.00, -0.48), (1.02, -0.10)]
        w.rod([to(s * x, y, 0.16) for x, y in ear], 0.10 * S, 0.12 * S, 0.14 * S, skin, normal=-c, closed=True, fill=0.94)
        w.ring(to(s * 1.05, -0.86, 0.20), r, 0.15 * S, 0.05 * S, 0.06 * S, 10, trim)
    for row in range(6):                                       # a crown of lotus petals, tier over tier
        wide, y, z = (1.0, 0.96, 0.82, 0.64, 0.44, 0.22)[row], 0.80 + 0.235 * row, (0.60, 0.62, 0.56, 0.48, 0.38, 0.30)[row]
        many = max(2, int(round(wide * 9)))
        for k in range(many):
            f = math.pi * ((k + 0.5) / many - 0.5) * 0.94
            o = r * math.sin(f) - c * math.cos(f)
            at_ = c * (WALL - 18) + up * (y - 0.16) * S + r * math.sin(f) * wide * S - c * math.cos(f) * z * S
            w.plate(at_, W.unit(o + up * 0.25), W.unit(up + o * 0.2), (math.pi * wide * 0.80 * S / many * 0.92, 13, 0.225 * S), (W.BLUE, trim, skin, trim, skin, trim)[row])
            if row and k < many:
                w.plate(at_ + W.unit(o) * 11 + up * 0.03 * S, W.unit(o + up * 0.25), W.unit(up + o * 0.2), (0.075 * S, 10, 0.11 * S), W.BLUE)


def door(w, c, trim):
    """Seven frames, each inside and behind the last, and a stair that comes down from the sill."""
    r, up = upright(c)
    for k in range(7):
        X, Y, z = DOOR[0] + 21 * k, DOOR[1] + 21 * k, 60 - 22 * (6 - k) + 40
        z = WALL + 26 - 17 * k
        col = W.BLUE if k % 2 else W.TEAMS[(trim + k // 2) % 3]
        for a, b in (((-X, Y), (X, Y)), ((X, Y), (X, -Y)), ((X, -Y), (-X, -Y)), ((-X, -Y), (-X, Y))):
            w.rod([c * z + r * a[0] + up * a[1], c * z + r * b[0] + up * b[1]], 19, 24, 50, col, normal=-c, fill=0.95)
    for k in range(9):                                         # an arch of flames over the lintel
        f = math.pi * (k + 0.5) / 9
        o = r * math.cos(f) + up * math.sin(f)
        p = c * (WALL - 135) + up * (DOOR[1] + 150) + r * math.cos(f) * 250 + up * math.sin(f) * 62
        w.plate(p, -c, W.unit(o + up * 0.6), (52, 16, 66), W.TEAMS[trim])
        w.plate(p + W.unit(o + up * 0.6) * 50 - c * 4, -c, W.unit(o + up * 0.6), (26, 14, 34), W.BLUE)
    for k in range(6):
        w.rod([c * (WALL - 118 - 24 * k) - up * (DOOR[1] + 168 - 2 * k) + r * x for x in (-150 + 12 * k, 150 - 12 * k)], 24, 20, 48, W.BLUE if k % 2 else W.TEAMS[(trim + 1) % 3], normal=up, fill=0.95)


def pillar(w, c, col):
    """Square at the foot, eight-sided, then fluted; tied with bands; a lotus opening under the roof."""
    u, v = W.tangent_pair(c)
    def ring(r0, r1, half, n, team, turn=0.0, thick=11, flare=0.0):
        for b in range(n):
            f = math.tau * (b + turn) / n
            o = u * math.cos(f) + v * math.sin(f)
            slope = (half[1] - half[0]) / (r1 - r0)
            h = (half[0] + half[1]) / 2
            w.plate(c * (r0 + r1) / 2 + o * h, W.unit(o - c * slope), W.unit(c + o * slope), (2 * h * math.tan(math.pi / n) * 0.94 + flare, thick, math.hypot(r1 - r0, half[1] - half[0]) * 0.94), team)
    for r0, r1, h in ((440, 468, 104), (470, 496, 88)):
        for k in range(4):
            f = math.tau * k / 4
            o, s = u * math.cos(f) + v * math.sin(f), v * math.cos(f) - u * math.sin(f)
            for e in (-0.5, 0.5):
                w.plate(c * (r0 + r1) / 2 + o * h + s * e * h, o, s, (r1 - r0 - 2, 12, h * 0.94), W.BLUE if h > 100 else col)
    ring(500, 540, (92, 66), 8, W.BLUE)
    for a in range(9):
        r0 = 544 + 42 * a
        if a in (3, 6):
            ring(r0, r0 + 38, (72, 72), 12, W.BLUE, thick=18)
        else:
            ring(r0, r0 + 38, (58, 58), 8, col, 0.5 if a < 3 else 0.0)
    ring(924, 984, (60, 96), 10, W.BLUE)
    ring(966, 1050, (72, 158), 10, col, 0.5)
    ring(1000, 1072, (112, 206), 14, W.TEAMS[(W.TEAMS.index(col) + 1) % 3], 0.25)


def build(w):
    w.part = "face"
    for k, c in enumerate(HEADS):
        t = (0, 1, 2, 0, 2, 0, 1, 2)[k]
        face(w, c, 235.0, W.TEAMS[t], W.TEAMS[(t + 1 + k % 2) % 3])
    w.part = "door"
    for k, c in enumerate(DOORS):
        door(w, c, k // 2)
    w.part = "pillar"
    for k, c in enumerate(PILLARS):
        pillar(w, c, W.TEAMS[(k * 2 + k // 3) % 3])
    w.part = "lamp"                                            # oil lamps let down on chains
    for k, c in enumerate(LAMPS):
        u, v = W.tangent_pair(c)
        for r in np.arange(1070, 912, -26.0):
            w.add(c * r, W.frame(c, u if int(r / 26) % 2 else v), (13, 7, 21), W.BLUE)
        for j in range(8):
            f = math.tau * j / 8
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c * 878 + o * 34, W.unit(o - c * 0.7), W.unit(c * 0.7 + o), (24, 8, 38), W.TEAMS[(k + k // 4) % 3])
        w.add(c * 905, W.frame(c, u), (18, 18, 36), W.TEAMS[2])
    w.part = "rock"                                            # the wall, dressed in level courses
    rows = 46
    for a in range(rows):
        lat = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(lat) * WALL / 94)))
        for b in range(n):
            f = math.tau * (b + 0.5 * (a % 2)) / n
            d = _T @ np.array([math.cos(lat) * math.cos(f), math.sin(lat), math.cos(lat) * math.sin(f)])
            k = int(np.argmax([d @ m for m in DOORS]))
            r, up = upright(DOORS[k])
            flat = d * WALL / (d @ DOORS[k])
            if abs(flat @ r) < DOOR[0] + 46 and abs(flat @ up) < DOOR[1] + 46:
                continue
            w.plate(d * (WALL + 15), d, _T @ np.array([-math.sin(f), 0, math.cos(f)]), (69, 9, math.tau * math.cos(lat) * WALL / n * 0.94), W.BLUE)
    w.part = "floor"                                           # six great lotuses inlaid in the floor, one under every door
    for k, c in enumerate(DOORS):
        u, v = W.tangent_pair(c)
        for ring in range(9):
            t = 0.045 + 0.082 * ring
            n = max(4, 6 * (ring + 1) if ring < 6 else 42)
            for b in range(n):
                f = math.tau * (b + 0.5 * (ring % 2)) / n
                o = u * math.cos(f) + v * math.sin(f)
                d = W.unit(c * math.cos(t) + o * math.sin(t))
                if max(d @ m for m in DOORS) > d @ c + 1e-6 or max(d @ p for p in PILLARS) > math.cos(0.26):
                    continue
                w.plate(d * (438 + 6 * (ring % 2)), W.unit(d + 0.12 * o), W.unit(o - d * (o @ d)), (math.tau * math.sin(t) * 440 / n * 0.80, 7, 33), W.BLUE if ring % 3 == 2 else W.TEAMS[(k // 2 + ring // 3) % 3])
    detail.paint(w, face=W.TEAMS[2], pillar=W.TEAMS[1], door=W.TEAMS[0], floor=W.TEAMS[0], lamp=W.TEAMS[2])
    for k, d in enumerate(HEADS):                              # a clear pool before every face
        for j in range(26):
            u, v = W.tangent_pair(d)
            f, t = j * W.GOLDEN, 0.036 * math.sqrt(j + 0.5)
            q = W.unit(d + (u * math.cos(f) + v * math.sin(f)) * t)
            if j % 5 == 0:
                w.sow(q * 432, q, (W.BED, W.CLIMB, W.LEDGE)[(j // 5 + k) % 3])
    for k, p in enumerate(PILLARS):
        u, v = W.tangent_pair(p)
        for s in (-1, 1):
            d = W.unit(p + u * s * 0.33)
            w.sow(d * 442, d, W.LEDGE if k % 2 else W.BED)
            q = W.unit(p + v * s * 0.27)
            w.sow(q * (WALL - 4), -q, W.WATER)
    Q.open_lane(w, STARTS, 100)


STARTS = ((9, 700, 0),)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


_h = HEADS[7]
_r, _u = upright(_h)
SHOTS = {
    "whole": {"azimuth": 106, "elevation": 11, "radius": 1010, "distance": 1.04, "centreOrigin": True, "fov": 48},
    "face": eye(_h * 470 + _r * 90, _h * 1000 + _u * 40, _u, 78),
    "hall": eye(W.unit(DOORS[0] + 0.15 * _u) * 610 - _r * 30, W.unit(DOORS[2] + 0.45 * DOORS[0]) * 800, W.unit(DOORS[0] + DOORS[2]), 92),
    "door": eye(W.unit(DOORS[2] - 0.75 * DOORS[4] * 0.6) * 620, DOORS[2] * 1080, upright(DOORS[2])[1], 88),
}
PARTS = {"nucleus": "Vault", "cytoplasm": ("Sherd", "streams"), "sky": "Hearth"}
FLORA = [
    {"species": "Lotus", "element": "Mass", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "GlowThreads", "element": "Charge", "count": 9, "cap": 12, "sites": W.WATER, "scale": 1.3},
    {"species": "CaveFlower", "element": "Time", "count": 8, "cap": 10, "sites": W.LEDGE, "scale": 1.7},
    {"species": "StarMoss", "element": "Space", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.5},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Firefly", "Space"), ("Firefly", "Mass"), ("Flittermouse", "Time"), ("Harvestman", "Charge"), ("Glasscud", "Space"), ("Beetle", "Mass"))]
HIVES = []
