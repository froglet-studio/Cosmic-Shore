"""They go ahead of him and they go behind him, and none of them has ever caught up.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theygoahead"
SEED = 2688
NAME = "Half Go Ahead, Half Go Behind, and He Never Looks"
DESCRIPTION = "The largest planet has company. A sixth of the way round in front of it is a crowd of thousands of stones, and a sixth of the way round behind it is another, and they keep that distance and have done since there were planets. Those are the two places where the pull of the star and the pull of the planet come out even, so whatever drifts in there stays, going slowly round and round nothing. The ones in front are called after the Greeks and the ones behind after the Trojans, with one spy in each camp. Somebody has sent one of the camps a horse."
SUBJECT = "The Trojan asteroids, two swarms ahead of and behind Jupiter on its orbit, at the Lagrange points."
ORIGIN = {
    "maker": "two pulls that come out even",
    "today": "the same distance as yesterday, and as every day before it",
    "needs": "a planet too big to notice",
}
BEHIND, PLANET, AHEAD = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
AXIS = W.unit([-0.16, 0.90, -0.40])
A = W.unit(np.cross(AXIS, [0.0, 0.0, 1.0]))
B = np.cross(AXIS, A)
ROAD = 860.0
HERE = 2.15                                                                 # where the planet is on its road


def on(r, f, y=0.0):
    return (A * math.cos(f) + B * math.sin(f)) * r + AXIS * y


def stone(w, c, s, dom, k, part):
    """A stone, not round: slabs knocked together. A small one is a single slab."""
    rng = np.random.default_rng(k)
    w.part = part
    if s < 21:
        d = W.unit(rng.normal(size=3))
        w.plate(c, d, W.tangent_pair(d)[0], (s * 1.5, s * 1.1, s * 1.9), dom)
        return
    for i, q in enumerate(W.fibonacci(10)):
        w.plate(c + q * s * (0.80 + 0.35 * rng.random()), W.unit(q + rng.normal(0, 0.2, 3)), W.tangent_pair(q)[0], (s * 0.92, 15, s * 0.92), W.BLUE if i == 4 else dom)


def crowd(w, middle, dom, spy, seed, part):
    """Everybody who has drifted in and stayed, thick in the middle and thin at the ends, going slowly round nothing."""
    rng = np.random.default_rng(seed)
    placed = []
    for _ in range(14000):
        if len(placed) == 270:
            break
        x, y, z = rng.normal(size=3)
        f = middle + 0.30 * x
        c = on(ROAD + 84 * y - 150 * (f - middle) ** 2, f, 74 * z)
        s = 10 + 32 * rng.random() ** 3.6
        if fits(c, 500, 1090) and all(np.linalg.norm(c - q) > s * 1.6 + t * 1.6 + 8 for q, t in placed):
            placed.append((c, s))
            one = len(placed) == 12
            stone(w, c, 34 if one else s, spy if one else dom, seed * 1000 + len(placed), "spy" if one else part)
    for m, wide in enumerate((0.44, 0.62)):                                  # the way they go: a long bent loop round an empty place
        def way(g):
            return on(ROAD + (128 + 34 * m) * math.sin(g) - 60 * math.cos(g) ** 2, middle + wide * math.cos(g))
        n = 64 + 18 * m
        for i in range(n):
            g = math.tau * i / n
            if fits(way(g)) and i % 4:
                w.part = "way round nothing"
                w.plate(way(g), AXIS, way(g + 0.01) - way(g), (13, 9, 34), dom)


def planet(w):
    """Him, with his stripes on and his one eye, not looking."""
    c = on(ROAD, HERE)
    s = 172
    tilt = W.unit(AXIS + 0.18 * A)
    p, q = W.tangent_pair(tilt)
    for j in range(11):
        lat = -1.32 + 2.64 * j / 10
        rad = s * math.cos(lat)
        n = max(5, int(math.tau * rad / 47))
        for i in range(n):
            f = math.tau * i / n + 0.4 * j
            d = (p * math.cos(f) + q * math.sin(f)) * math.cos(lat) + tilt * math.sin(lat)
            w.part = "planet"
            w.plate(c + d * s, d, np.cross(tilt, d), (40, 20, math.tau * rad / n * 0.86), W.BLUE if j in (3, 7) else PLANET)
    e = W.unit([0.0, 0.30, -0.95])
    u, v = W.tangent_pair(e)
    for r, n in ((34, 7), (62, 12)):
        for i in range(n):
            f = math.tau * i / n
            o = u * math.cos(f) * 1.3 + v * math.sin(f) * 0.8
            w.part = "eye"
            w.plate(c + W.unit(e * s + o * r) * (s + 30), e, np.cross(e, o), (22, 14, 25), PLANET)
    for r, f in ((236, 0.4), (272, 2.3), (236, 4.0), (300, 5.2)):            # four moons
        o = p * math.cos(f) + q * math.sin(f)
        if fits(c + o * r, 460, 1120):
            ball(w, c + o * r, 21, PLANET, "moon", 9, 12, 4)


def road(w):
    for i in range(150):
        f = math.tau * i / 150
        near = min(abs((f - HERE - a + math.pi) % math.tau - math.pi) for a in (0, 1.047, -1.047))
        if near > 0.30:
            w.part = "road"
            w.plate(on(ROAD, f), AXIS, on(1, f + math.pi / 2), (24, 12, 26), PLANET)
    for r, count, f0 in ((520, 130, 0.7), (640, 160, 3.4)):                  # two smaller ones on roads inside
        for i in range(count):
            f = math.tau * i / count
            if i % 3:
                w.part = "inner road"
                w.plate(on(r, f), AXIS, on(1, f + math.pi / 2), (11, 9, 24), PLANET)
        ball(w, on(r, f0), 36, PLANET, "small world", 12, 13, 5)


def horse(w):
    """Somebody has sent one of the camps a horse."""
    c = on(ROAD + 20, HERE - 1.047, 236)
    y = AXIS
    x = W.unit(np.cross(y, W.unit(c)))
    z = np.cross(x, y)

    def box(p, size, dom=AHEAD, lean=0.0):
        w.part = "horse"
        w.plate(c + x * p[0] + y * p[1] + z * p[2], z, W.unit(y + x * lean), (size[0], size[2], size[1]), dom)
    for i in range(4):
        box((-75 + 50 * i, 0, 0), (44, 62, 58), AHEAD if i % 2 else W.BLUE)
    for i in range(3):
        box((100 + 20 * i, 52 + 40 * i, 0), (46, 38, 40), AHEAD, 0.4)
    box((168, 156, 0), (76, 36, 34))
    box((132, 190, 0), (14, 28, 30), W.BLUE)
    box((-112, 6, 0), (16, 70, 18), AHEAD, 0.5)
    box((0, -110, 0), (230, 16, 78), W.BLUE)
    for sx in (-1, 1):
        for sz in (-1, 1):
            box((74 * sx, -66, 22 * sz), (22, 62, 18))
            for i in range(8):
                f = math.tau * i / 8
                o = x * math.cos(f) + y * math.sin(f)
                w.part = "wheels"
                w.plate(c + x * 88 * sx - y * 122 + z * 54 * sz + o * 30, o, np.cross(z, o), (12, 13, 20), AHEAD)


def ball(w, c, r, dom, part, n=12, thick=13, pale=0):
    """A round thing, made of n tiles."""
    for i, q in enumerate(W.fibonacci(n)):
        w.part = part
        w.plate(np.asarray(c, float) + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), thick, r * 3.0 / math.sqrt(n)), W.BLUE if pale and i % pale == 0 else dom)


def build(w):
    planet(w)
    horse(w)
    crowd(w, HERE + 1.047, AHEAD, BEHIND, 5, "Greeks")
    crowd(w, HERE - 1.047, BEHIND, AHEAD, 6, "Trojans")
    road(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "horse", "wheels", "eye", "planet", "moon", "spy", "small world", "Greeks", "Trojans", "road", "way round nothing", "inner road")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 700, -920], [0, 0, 0], 114),
    "him": eye(on(1040, HERE - 0.62, 380), on(700, HERE), 96, AXIS),
    "camp": eye(on(1010, HERE - 1.62, 430), on(780, HERE - 1.0, 100), 98, AXIS),
    "far side": eye([260, 560, 940], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Goodspot", "membrane": "Constellation", "cytoplasm": ("Parade", "rings"), "sky": "Lanterns"}
FLORA = [
    {"species": "BarrelCactus", "element": "Mass", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "SpiralAloe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Rhino", "Mass", 2), ("Hobby", "Time", 3), ("Trilobite", "Space", 4), ("Pelican", "Charge", 3))]
HIVES = []
