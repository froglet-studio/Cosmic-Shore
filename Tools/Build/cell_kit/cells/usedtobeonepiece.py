"""If you push them all back together there are no gaps, and nobody would believe him.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "usedtobeonepiece"
SEED = 2786
NAME = "It All Used to Be One Piece"
DESCRIPTION = "Anybody can see it. If you cut round the edges with some scissors then this one goes into the side of that one. He said so, and they told him to stick to the weather. But the same small lizard is in the rocks on both sides, and it could not swim that far. There is a mountain that stops at the sea and it starts again on the other side. It was all one country once, and you could have walked the whole way, if there had been anybody. Then it tore. It comes up hot in the crack and sets, and pushes, and more comes up. You could watch it for your whole life, and it would go the length of your bed. He went off to measure the ice and he did not come back, and it was thirty years before they said that he was right."
SUBJECT = "Continental drift, Pangaea breaking apart, Wegener, plate tectonics, Africa and South America fitting together, the mid-ocean ridge."
ORIGIN = {
    "maker": "a crack, and what came up in it",
    "today": "it has moved the thickness of a coin since Christmas",
    "needs": "a pair of scissors, and somebody to listen",
}
SEA, LAND, HOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def ll(lon, lat, r=1.0):
    a, b = math.radians(lon), math.radians(lat)
    return r * np.array([math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b)])


SHORE = [(62, -14), (45, -17), (33, -16), (20, -14), (10, -4), (4, 6), (-4, 9), (-10, 2), (-20, -3), (-32, 0), (-44, 5), (-58, 9)]    # the tear, as (how far up, how far along)
WEST = [(-58, -10), (-48, -14), (-36, -18), (-22, -24), (-6, -33), (4, -31), (12, -22), (20, -27), (28, -36), (40, -52), (52, -56), (62, -48)]
EAST = [(62, 12), (50, 24), (38, 32), (26, 33), (14, 41), (8, 48), (0, 41), (-14, 36), (-26, 31), (-38, 22), (-58, 16)]


def tear(lat):
    pts = sorted(SHORE)
    return float(np.interp(lat, [p[0] for p in pts], [p[1] for p in pts]))


def side(lat, edge):
    pts = sorted(edge)
    return float(np.interp(lat, [p[0] for p in pts], [p[1] for p in pts]))


def slab(w, gap):
    """The two halves of it: the same edge, twice, with a sea between."""
    r = 900.0
    for m in range(46):
        lat = -57 + 2.6 * m
        k = math.cos(math.radians(lat))
        step = 2.6 / max(0.3, k)
        for half in (-1, 1):
            lo, hi = (side(lat, WEST) - 26, tear(lat)) if half < 0 else (tear(lat), side(lat, EAST) + 26)
            n = max(1, round((hi - lo) / step))
            for i in range(n):
                lon = lo + (hi - lo) * (i + 0.5) / n
                turn = gap * half * (1 + 0.30 * lat / 60 * -1)
                shore = i == (n - 1 if half < 0 else 0)
                coast = i == (0 if half < 0 else n - 1)
                hill = 26 * max(0.0, math.sin(lon * 0.35 + lat * 0.21) * math.sin(lat * 0.33 - lon * 0.12))
                d = ll(lon + turn, lat)
                q = ll(lon + turn, lat + 1) - ll(lon + turn, lat - 1)
                wide = r * math.radians((hi - lo) / n) * k
                w.part = "land"
                w.plate(d * (r + 14 + hill), d, q, (wide - 3, 7, 38), HOT if False else W.BLUE if hill > 17 else LAND)
                if shore or coast:
                    o = ll(lon + turn + (-1 if (shore and half > 0) or (coast and half < 0) else 1), lat) - d
                    for j in range(2):                                       # it has a thickness
                        w.part = "cliff"
                        w.plate(d * (r - 22 - 34 * j) + W.unit(o) * wide * 0.5, o, q, (31, 12, 38), W.BLUE)
                if 5 < m < 40 and lat in (-57 + 2.6 * 13, -57 + 2.6 * 14, -57 + 2.6 * 15) and abs(lon - tear(lat)) < 19:
                    w.part = "range"                                         # the mountains that stop, and start again on the other side
                    w.plate(d * (r + 52), W.unit(d + 0.5 * q / np.linalg.norm(q) * (1 if m % 2 else -1)), q, (wide - 4, 13, 46), HOT)


def seabed(w):
    """What has come up in between: the newest in the middle, and the same stripes on both sides."""
    for m in range(44):
        lat = -56 + 2.6 * m
        k = math.cos(math.radians(lat))
        for i in range(-8, 9):
            half = 1 if i > 0 else -1 if i < 0 else 0
            open_ = GAP * (1 - 0.30 * lat / 60)
            lon = tear(lat) + open_ * i / 8.6
            d = ll(lon, lat)
            q = ll(lon, lat + 1) - ll(lon, lat - 1)
            r = 800 + (34 if i == 0 else 22 - 3.0 * abs(i))
            wide = r * math.radians(open_ / 8.6) * k
            hot = i == 0
            w.part = "crack" if hot else "bed"
            w.plate(d * r, d, q, (max(10, wide - 3), 24 if hot else 12, 35), HOT if hot else SEA if abs(i) in (1, 3, 4, 7) else W.BLUE)


GAP = 24.0


def inside(w):
    """And what is pushing: round and round, very slowly, like soup."""
    for lat in (-48, -30, -12, 6, 24, 42):
        for half in (-1, 1):
            for j in range(2):
                last = None
                a, b = 23 - 9 * j, 98 - 44 * j
                for k in range(41):
                    g = math.tau * k / 40
                    lon = tear(lat) + half * (29 - a * math.cos(g))
                    p = ll(lon, lat, 628 + b * math.sin(g))
                    if last is not None and k % 10 != 9:
                        w.part = "soup"
                        w.plate((p + last) / 2, np.cross(p - last, UP), p - last, (26, 12, np.linalg.norm(p - last)), HOT if k % 10 < 5 and j == 0 else W.BLUE)
                    last = p


def sea(w):
    """The rest of it is water, all the way round the back."""
    for i, d in enumerate(W.fibonacci(900)):
        lon, lat = math.degrees(math.atan2(d[0], -d[2])), math.degrees(math.asin(d[1]))
        if abs(lat) < 63 and side(lat, WEST) - 56 < lon < side(lat, EAST) + 56:
            continue
        if math.sin(6 * d[1] * 3 + 2 * math.sin(3 * lon / 57.3)) < -0.25:
            continue
        w.part = "sea"
        w.plate(d * 884, d, np.cross(UP, d) if abs(d[1]) < 0.95 else [1, 0, 0], (34, 10, 62), SEA if i % 3 else W.BLUE)


def lizard(w, lon, lat, way):
    """The same small lizard, on both sides."""
    d = ll(lon, lat)
    f = W.unit(ll(lon + way, lat + 0.5) - d)
    s = np.cross(d, f)
    h = lambda a, b, c=0.0: d * (960 + b) + f * a + s * c
    w.part = "lizard"
    T.limb(w, [h(-150, 4, 30), h(-90, 12, -18), h(-20, 22, 8), h(50, 26, 0), h(96, 36, 0)], 25, HOT, 22, lambda t: 0.30 + 0.85 * math.sin(math.pi * (0.08 + 0.62 * t)))
    T.limb(w, [h(104, 40), h(150, 38)], 23, HOT, 20)
    for e in (-1, 1):
        for a in (-40, 60):
            T.limb(w, [h(a, 20, 18 * e), h(a + 10, 18, 54 * e), h(a + 34, 2, 66 * e)], 9, HOT, 20)
        w.part = "eye"
        w.plate(h(142, 54, 19 * e), d, f, (12, 9, 14), SEA)
        w.part = "lizard"


def build(w):
    lizard(w, tear(-20) - 38, -20, 1)
    lizard(w, tear(-20) + 36, -20, -1)
    seabed(w)
    slab(w, GAP)
    inside(w)
    sea(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "eye", "lizard", "crack", "range", "land", "cliff", "bed", "soup", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 120, -1172], [0, 0, 0], 116),
    "crack": eye([-120, 520, -1050], [0, 60, -500], 100),
    "lizards": eye([60, -440, -1160], [0, -260, -760], 96),
    "back": eye([860, 420, 640], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Dinoswamp", "cytoplasm": ("Snowflake", "layers"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
