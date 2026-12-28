"""You can't get it flat without upsetting somebody.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "greenlandisnot"
SEED = 2810
NAME = "Greenland Is Not As Big As All That"
DESCRIPTION = "Peel an orange, and try to get the peel to lie flat. It won't. It splits. That is what is the matter with every map there has ever been. So he thought, I shall put a roll of paper round it, and I shall put a light on in the middle, and wherever the shadows go I shall draw round them. It was very good for sailors. If you want to go that way then you draw a straight line, and you go that way. But the farther up you are the more it stretches. Greenland has come out as big as Africa, and it is not, you could get fourteen of it in. There is a bear at the top who is as wide as Russia. He says it is just the way that he is standing. Everybody has had it on the wall at school for four hundred years, and it has given some people the wrong idea about themselves."
SUBJECT = "Mercator projection, map projection, globe unrolled onto a cylinder of paper, Greenland and Africa sizes distorted, orange peel gores, Gerardus Mercator, cartography, rhumb line, sailors' chart"
ORIGIN = {
    "maker": "a man with a globe, a light and a very large roll of paper",
    "today": "Greenland has come out as big as Africa, and somebody is standing on Russia",
    "needs": "the world to have been a different shape",
}
SEA, LAND, GREEN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
# The world, very roughly, as longitude and latitude. It is a school map.
SHAPES = {
    "africa": [(-17, 15), (-9, 32), (10, 37), (32, 31), (43, 12), (51, 11), (40, -5), (39, -18), (32, -29), (19, -35), (12, -17), (9, 4), (-8, 5)],
    "eurasia": [(-9, 37), (-9, 43), (0, 48), (5, 54), (6, 62), (25, 71), (60, 69), (75, 73), (105, 77), (140, 73), (178, 69), (162, 60), (155, 52), (140, 54), (128, 40), (121, 30), (108, 20), (105, 9), (100, 13), (92, 21), (80, 8), (73, 19), (60, 25), (55, 17), (44, 13), (35, 30), (27, 37), (15, 39), (3, 42)],
    "north": [(-168, 66), (-156, 71), (-120, 70), (-95, 72), (-82, 66), (-80, 55), (-62, 58), (-55, 50), (-68, 44), (-81, 31), (-81, 25), (-97, 26), (-95, 17), (-80, 8), (-105, 20), (-117, 33), (-125, 48), (-150, 60)],
    "south": [(-80, 8), (-62, 10), (-50, 0), (-35, -7), (-48, -28), (-58, -38), (-68, -54), (-74, -48), (-71, -18), (-81, -5)],
    "australia": [(114, -22), (130, -12), (142, -11), (153, -27), (147, -38), (131, -32), (115, -34)],
    "greenland": [(-73, 78), (-55, 82), (-30, 83.4), (-18, 78), (-22, 70), (-42, 60), (-52, 65)],
}


def where(lon, lat):
    """Whose is it? Nothing, if it is sea."""
    for name, p in SHAPES.items():
        odd = False
        for a, b in zip(p, p[1:] + p[:1]):
            if (a[1] > lat) != (b[1] > lat) and lon < (b[0] - a[0]) * (lat - a[1]) / (b[1] - a[1]) + a[0]:
                odd = not odd
        if odd:
            return name
    return None


S = 222.0                                       # one radian of the roll
MIDDLE = np.array([0.0, 660.0, -105.0])
FACE = W.unit(np.array([0.0, -0.80, -0.60]))           # it leans over you, as they do in a classroom
NORTH = np.array([0.0, 0.60, -0.80])


def paper(x, y):
    """The sheet, which wants to go back in its roll."""
    lift = 170 * max(0.0, abs(x) / 700 - 0.55) ** 2 * 4
    return MIDDLE + np.array([x, 0, 0]) + NORTH * (y - 118) + FACE * lift


def sheet(w):
    t = 28.5
    for j in range(-9, 18):
        for i in range(-25, 26):
            x, y = t * i, t * j
            lon = math.degrees(x / S) + 10
            lat = math.degrees(2 * math.atan(math.exp(y / S)) - math.pi / 2)
            c = paper(x, y)
            if not fits(c, 452, 1150):
                continue
            name = where(lon, lat)
            n = W.unit(np.cross(paper(x + 5, y) - paper(x - 5, y), paper(x, y + 5) - paper(x, y - 5)))
            n = n if n @ FACE > 0 else -n
            if name is None and (i % 6 == 3 or j % 6 == 3):                  # the lines are ruled
                continue
            w.part = "paper"
            w.plate(c + n * (9 if name else 0), n, NORTH, (26.5, 20 if name else 6, 26.5), W.BLUE if name is None else GREEN if name == "greenland" else SEA)


def ball(w, c, r, axis, count, k=1.0, cut=None):
    """The world as it is. Greenland is that little one at the top."""
    a = W.unit(axis)
    e = W.unit(np.cross(a, np.array([0.35, 0, -1.0])))
    f = np.cross(e, a)
    for q in W.fibonacci(count):
        lat = math.degrees(math.asin(np.clip(q @ a, -1, 1)))
        lon = math.degrees(math.atan2(q @ e, q @ f)) - 12
        lon = (lon + 180) % 360 - 180
        name = "south pole" if lat < -72 else where(lon, lat)
        s = r * 3.35 / math.sqrt(count)
        p = c + q * (r + (7 if name else 0))
        if fits(p, 440, 1165):
            w.part = "globe"
            w.plate(p, q, W.tangent_pair(q)[0], (s, 15 if name else 9, s), W.BLUE if name is None else GREEN if name == "greenland" else SEA)


def orange(w):
    """An orange, that somebody has tried it with."""
    c = np.array([-540.0, -400.0, -330.0])
    a = W.unit(np.array([0.3, 0.9, -0.35]))
    e, f = W.tangent_pair(a)
    for q in W.fibonacci(110):                                               # what is left
        w.part = "fruit"
        w.plate(c + q * 118, q, a - q * (q @ a), (34, 12, 34), W.BLUE if int(10 * (math.atan2(q @ e, q @ f) + 4)) % 6 == 0 else GREEN)
    for k in range(7):                                                       # and the peel, that won't lie down
        g = math.tau * k / 7
        d = e * math.cos(g) + f * math.sin(g)
        s = np.cross(a, d)
        p, go = c - a * 150, 0.0
        for m in range(11):
            t = (m + 0.5) / 11
            wide = 118 * math.sin(math.pi * min(0.985, t * 0.92 + 0.07))
            bend = 1.15 * t
            step = d * math.cos(bend) + a * math.sin(bend)
            p = p + step * 34
            for z in (-1, 0, 1):
                q = p + s * wide * z / 3
                if fits(q, 455, 1165):
                    w.part = "peel"
                    w.plate(q, np.cross(s, step), step, (wide / 3 * 0.93, 12, 31), GREEN if z else W.BLUE)


def bear(w):
    """It is just the way that it is standing."""
    x, y = 235.0, 372.0
    c = paper(x, y) + NORTH * 8
    u = NORTH
    f = np.array([-1.0, 0, 0])
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    K = 0.72
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * K
    w.part = "bear"
    T.limb(w, [h(-190, 128), h(-120, 150), h(-30, 150), h(60, 140), h(105, 152)], 70 * K, LAND, 32 * K)
    T.limb(w, [h(128, 168), h(168, 186), h(205, 186)], 46 * K, LAND, 24 * K)
    T.limb(w, [h(222, 176), h(262, 166)], 26 * K, LAND, 20 * K)
    w.plate(h(284, 168), f, s, (24 * K, 13 * K, 28 * K), W.BLUE)
    for e in (-1, 1):
        w.plate(h(172, 238, 32 * e), f, u, (27 * K, 13 * K, 24 * K), W.BLUE)
        w.plate(h(226, 204, 20 * e), f, u, (13 * K, 13 * K, 15 * K), W.BLUE)
        for x in (-150, 62):
            T.limb(w, [h(x, 96, 42 * e), h(x + 14 * e, 56, 44 * e), h(x + 20 * e, 14, 44 * e)], 27 * K, LAND, 26 * K)
            w.plate(h(x + 40 * e, 6, 44 * e), u, f, (46 * K, 13 * K, 28 * K), W.BLUE)


def rolls(w):
    """The rest of the roll, at each end of it."""
    for e in (-1, 1):
        for j in range(-8, 16):
            for k in range(11):
                g = math.tau * k / 11
                c = paper(735 * e, 28.5 * j) + FACE * 62
                o = np.array([math.cos(g), 0, 0]) + FACE * math.sin(g)
                p = c + o * 42
                if fits(p, 455, 1165):
                    w.part = "roll"
                    w.plate(p, o, NORTH, (22, 9, 26), LAND if j % 4 else W.BLUE)


def rays(w):
    """And the light in the middle, going out through the paper one to where it lands."""
    for lon, lat, dom in ((-72, 77, GREEN), (-20, 76, GREEN), (-44, 61, GREEN), (-16, 14, SEA), (50, 11, SEA), (20, -33, SEA)):
        x = math.radians(lon - 10) * S
        y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * S
        b = paper(x, y) + FACE * 24
        a = b / np.linalg.norm(b) * 462
        n = int(np.linalg.norm(b - a) / 27)
        for k in range(n):
            if k % 2 == 0:
                w.part = "ray"
                w.plate(a + (b - a) * (k + 0.5) / n, [1, 0, 0], b - a, (9, 9, 25), dom)


def build(w):
    bear(w)
    ball(w, np.array([510.0, -480.0, -400.0]), 245, np.array([-0.25, 0.80, -0.55]), 760)
    orange(w)
    rays(w)
    rolls(w)
    sheet(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "bear", "globe", "fruit", "peel", "ray", "paper", "roll")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, -20, 0], 118),
    "map": eye([0, -260, -960], [0, 640, -160], 96),
    "globe": eye([200, -260, -1010], [500, -460, -400], 84),
    "side": eye([-1080, 60, -420], [0, -120, 0], 108),
}
PARTS = {"nucleus": "Shewonitatthefair", "membrane": "Contours", "cytoplasm": ("Boat", "layers"), "sky": "Beacon"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
