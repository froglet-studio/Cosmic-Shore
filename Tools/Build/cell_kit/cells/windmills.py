"""Windmills over flower fields: strips of one colour each, straight canals between, and the geese going over.

The fields are strips because that is how they are planted and cut. Each mill faces the one wind, so its sails stand square across a
pilot's way, and there is room between two sails for a wing. Here and there tulips have been let grow as tall as the mills' doors.
"""
import math

import numpy as np

import detail
import world as W

KEY = "windmills"
SEED = 367
NAME = "Mills and Tulips"
DESCRIPTION = "Flower fields lie in strips of colour round the whole ground with great mills standing over them. Time your way between the sails, and fall in with the geese."
ORIGIN = {
    "maker": "a flower that is only let stand beside its own colour, by grazers that eat the odd one out",
    "today": "grazers eat what is nearest whatever its colour (ECOSYSTEM 41.3.3)",
    "needs": "a grazer with a taste, that leaves its own team's plants alone in its own strip",
}
AXIS = W.unit(np.array([0.30, 0.78, 0.55]))
_U = W.unit(np.cross(AXIS, [1.0, 0.1, 0.2]))
_V = np.cross(AXIS, _U)
MILLS = [(0.10, 0.2, 1.0), (0.62, 0.95, 0.86), (-0.52, 0.85, 1.08), (0.02, 1.65, 0.90), (0.55, 2.35, 1.10), (-0.60, 2.25, 0.88), (-0.05, 3.10, 1.05),
         (0.66, 3.75, 0.90), (-0.56, 3.65, 1.0), (0.06, 4.45, 1.12), (0.58, 5.20, 0.96), (-0.60, 5.10, 1.08), (1.30, 1.0, 0.85), (-1.30, 4.0, 0.92)]


def spot(lat, lon):
    return AXIS * math.sin(lat) + (_U * math.cos(lon) + _V * math.sin(lon)) * math.cos(lat)


def stand(i):
    """A mill's own frame: up, into the wind, and across."""
    lat, lon, size = MILLS[i]
    d = spot(lat, lon)
    f = W.unit(np.cross(AXIS, d))
    g = 0.35 * math.sin(2.3 * i)
    f = f * math.cos(g) + np.cross(d, f) * math.sin(g)
    return d, f, np.cross(d, f), size


def mill(w, i):
    d, f, s, size = stand(i)
    H = 286 * size
    team, second, cloth = W.TEAMS                                # jade towers, ruby caps and galleries, gold sails
    m = 8
    w.part = "tower"
    rows = 8

    def girth(t):
        return size * (66 - 30 * t + 10 * (1 - t) ** 4)
    for r in range(rows):
        t0, t1 = r / rows, (r + 1) / rows
        R0, R1 = girth(t0), girth(t1)
        for k in range(m):
            g = math.tau * (k + 0.5) / m
            o = f * math.cos(g) + s * math.sin(g)
            q = s * math.cos(g) - f * math.sin(g)
            run = d * H * (t1 - t0) + o * (R1 - R0)
            c = d * (452 + H * (t0 + t1) / 2) + o * (R0 + R1) / 2
            if r < 2 and k == 3:
                continue                                         # the door
            w.plate(c, np.cross(q, run), run, ((R0 + R1) * math.tan(math.pi / m) * 0.94, 7, np.linalg.norm(run) * 0.93), W.BLUE if r in (2, 7) else team)
    w.part = "stage"
    for k in range(16):                                          # the gallery the miller works the sails from
        g = math.tau * (k + 0.5) / 16
        o = f * math.cos(g) + s * math.sin(g)
        q = s * math.cos(g) - f * math.sin(g)
        w.plate(d * (452 + H * 0.33) + o * (girth(0.33) + 25 * size), d, q, (28 * size, 5, 26 * size), second)
        w.plate(d * (452 + H * 0.33 + 17) + o * (girth(0.33) + 40 * size), o, q, (4, 4, 28 * size), W.BLUE)
    w.part = "cap"
    top = d * (452 + H + 4)
    for r in range(3):
        g = 0.32 + 0.45 * r
        for sg in (-1, 1):
            n = W.unit(s * sg * math.cos(g) + d * math.sin(g))
            for k in range(3):
                w.plate(top + (s * sg * math.cos(g) + d * math.sin(g)) * 42 * size + f * (k - 1) * 28 * size, n, f, (21 * size, 6, 26 * size), second)
    hub = top + d * 20 * size + f * 62 * size
    w.part = "sail"
    w.rod([top + d * 20 * size, hub + f * 14], 11, 11, 40, W.BLUE)
    L = min(232 * size, 1140 - np.linalg.norm(hub))
    L = min(L, np.linalg.norm(hub) - 486)
    lean = 0.30 + 0.41 * i
    for k in range(4):
        g = lean + math.pi / 2 * k
        o = d * math.cos(g) + s * math.sin(g)
        q = s * math.cos(g) - d * math.sin(g)
        w.rod([hub + o * 8, hub + o * L], 8, 8, 58, W.BLUE)
        cells = 7
        for c in range(cells):                                   # cloth on the lattice, reefed toward the tip
            x0, x1 = 0.17 + 0.83 * c / cells, 0.17 + 0.83 * (c + 1) / cells
            wide = 50 * size
            face = W.unit(f + q * (0.34 - 0.22 * x0))
            w.plate(hub + o * L * (x0 + x1) / 2 + q * (wide / 2 + 6), face, o, (wide * 0.94, 5, L * (x1 - x0) * 0.90), cloth)
        w.rod([hub + o * L * 0.17 + q * (wide + 11), hub + o * L + q * (wide + 11)], 4, 4, 62, W.BLUE)
    for sg in (-1, 1):                                           # the tail that turns the cap
        w.rod([top - f * 30 * size + s * sg * 26 * size, d * (452 + H * 0.36) - f * 128 * size], 6, 6, 60, W.BLUE)
    w.sow(d * 458 - f * 116 * size, d, W.LEDGE)
    w.sow(d * 458 + s * 112 * size, d, W.CLIMB)


def fields(w):
    """Strips along the wind, planted in blocks, with a canal between each block and the next."""
    clear = [(spot(a, b), 78 * s / 450) for a, b, s in MILLS]
    rows = 29
    for j in range(rows):
        lat = -1.42 + 2.84 * j / (rows - 1)
        n = max(4, round(math.tau * math.cos(lat) * 446 / 46))
        block = j // 4
        for k in range(n):
            lon = math.tau * (k + 0.5) / n
            d = spot(lat, lon)
            if any(d @ c > math.cos(a) for c, a in clear):
                continue
            along = W.unit(np.cross(AXIS, d))
            if j % 4 == 0:
                w.part = "canal"
                w.plate(d * 449, d, along, (24, 5, 43), W.BLUE)
                if (k * 7 + j) % 15 == 0:
                    w.sow(d * 455, d, W.WATER)
                continue
            w.part = "row"                                       # a ridge of blooms: two sides leaning together
            side = np.cross(d, along)
            team = W.TEAMS[1 + block % 2]
            for sg in (-1, 1):
                w.plate(d * 452 + side * sg * 8, W.unit(d + side * sg * 0.9), along, (21, 5, 44), team)


def tulips(w):
    """The tall ones, in stands along the canals, each bloom six petals round a hollow to look into."""
    rng = np.random.default_rng(SEED)
    room = detail.Room(w)
    laid = 0
    for _ in range(2600):
        if laid == 62:
            break
        d = W.unit(rng.normal(size=3))
        tall = rng.uniform(95, 215)
        R = rng.uniform(25, 40)
        c = d * (456 + tall)
        if not room.free(c + d * R, R * 1.9, 6) or not room.free(d * (470 + tall / 2), 24, 4):
            continue
        u, v = W.tangent_pair(d)
        team = W.TEAMS[1 + laid % 2]
        w.part = "tulip"
        w.rod([d * 452, d * (452 + tall / 2) + u * 7, c], 7, 7, 46, W.BLUE)
        for s in (-1, 1):                                        # two long leaves
            o = W.unit(u * s + v * 0.5)
            q = np.cross(d, o)
            for a, b in (((8, 10), (30, tall * 0.36)), ((31, tall * 0.38), (40, tall * 0.68))):
                p0, p1 = d * (452 + a[1]) + o * a[0], d * (452 + b[1]) + o * b[0]
                w.plate((p0 + p1) / 2, np.cross(q, p1 - p0), p1 - p0, (19 if a[0] == 8 else 12, 5, np.linalg.norm(p1 - p0) * 0.95), W.JADE)
        for k in range(6):
            g = math.tau * k / 6
            o = u * math.cos(g) + v * math.sin(g)
            q = np.cross(d, o)
            rr = R * (1.0 if k % 2 else 0.86)
            for a, b, wide in (((0.25, 0.0), (0.95, 0.62), 0.78), ((0.97, 0.66), (0.80, 1.65), 0.92), ((0.79, 1.70), (0.93, 2.15), 0.50)):
                p0, p1 = c + (o * a[0] + d * a[1]) * rr, c + (o * b[0] + d * b[1]) * rr
                w.plate((p0 + p1) / 2, np.cross(q, p1 - p0), p1 - p0, (rr * wide, 5, np.linalg.norm(p1 - p0) * 0.97), team)
        w.sow(d * 456 + v * 34, d, W.BED)
        room.see()
        laid += 1


def geese(w):
    """Seven skeins, each a wedge with one side longer, all beating on the same wind and a little out of step."""
    rng = np.random.default_rng(SEED + 3)
    P = np.array([W.unit(stand(i)[0]) for i in range(len(MILLS))])
    w.part = "goose"
    done = []
    for _ in range(3000):
        if len(done) == 8:
            break
        d = W.unit(rng.normal(size=3))
        if abs(d @ AXIS) > 0.86 or (P @ d).max() > math.cos(0.27) or any(d @ e > math.cos(0.62) for e in done):
            continue
        done.append(d)
        i = len(done)
        f = W.unit(np.cross(AXIS, d))
        r = 930 + 45 * (i % 3)
        for sd, count in ((1, 6), (-1, 4)):
            for k in range(0 if sd > 0 else 1, count):
                c = d * r + (np.cross(d, f) * sd * 0.78 - f) * k * 62
                c = W.unit(c) * (r + 8 * math.sin(k * 1.7))
                up = W.unit(c)
                go = W.unit(f - up * (f @ up))
                x = np.cross(up, go)
                team = W.JADE
                w.plate(c, up, go, (13, 11, 38), W.BLUE)
                w.plate(c + go * 36 + up * 3, up, go, (5, 5, 32), W.BLUE)
                w.plate(c + go * 57 + up * 4, up, go, (8, 8, 11), team)
                beat = 0.55 * math.sin(k * 0.9 + i)
                for s in (-1, 1):
                    a = W.unit(x * s + up * beat)
                    b = W.unit(x * s - up * beat * 0.7 - go * 0.45)
                    w.plate(c + a * 21 + go * 3, np.cross(a, go) * s, a, (24, 4, 27), team)
                    w.plate(c + a * 36 + b * 16 + go * 1, np.cross(b, go) * s, b, (17, 4, 31), team)


def build(w):
    for i in range(len(MILLS)):
        mill(w, i)
    fields(w)
    tulips(w)
    geese(w)


def at(i, x, y, z, tx, ty, tz, fov=86):
    d, f, s, size = stand(i)
    return {"pos": (d * z + f * x + s * y).tolist(), "target": (d * tz + f * tx + s * ty).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "mill": at(0, 330, 130, 640, 0, 0, 690),
    "sails": at(4, 190, -60, 790, 0, 20, 740, 94),
    "fields": at(3, 150, 240, 720, -160, -330, 480, 88),
    "tulips": at(6, 260, 230, 560, -20, -60, 620, 90),
}
PARTS = {"nucleus": "Sails", "membrane": "Onetopofanother", "cytoplasm": ("Dart", "streams"), "sky": "Longears"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 10, "cap": 14, "sites": W.BED, "scale": 1.6},
    {"species": "Fiddlehead", "element": "Time", "count": 6, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Cattail", "element": "Space", "count": 8, "cap": 11, "sites": W.WATER, "scale": 0.6},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Dragonfly", "Space", 5), ("Koi", "Time", 4), ("Silkmoth", "Time", 4), ("Swift", "Charge", 4), ("Beetle", "Mass", 4))]
HIVES = []
