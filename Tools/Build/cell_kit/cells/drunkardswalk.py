"""A bit of soot in a drop of water is being hit on all sides, and it is going nowhere in particular.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "drunkardswalk"
SEED = 2746
NAME = "It Is Going Nowhere and It Never Stops"
DESCRIPTION = "A man looked down a glass at some dust out of a flower, in a drop of water, and it was dancing. He thought that it was alive. So he tried it with soot, and with a bit of the Sphinx, and that danced too. It is being bumped. There are millions of them in there, much too small to see, all in a hurry, and now and then there are a few more on the left than on the right. So it goes a bit to the right. Then it goes somewhere else. Nobody could be sure that there were such things as atoms, till a clerk in Bern worked out how far it ought to get by teatime."
SUBJECT = "Brownian motion, a grain of soot or pollen in water knocked about at random by molecules."
ORIGIN = {
    "maker": "nobody, and that was the trouble",
    "today": "it has moved about the width of a hair since Tuesday",
    "needs": "a drop of water",
}
WATER, SOOT, PATH = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def wander():
    """Where it has been: every step any way it likes, but never through the middle and never out of the drop."""
    rng = np.random.default_rng(17)
    p = np.array([-640.0, 330.0, 240.0])
    way = [p]
    while len(way) < 40:
        q = p + W.unit(rng.normal(size=3)) * rng.uniform(330, 640)
        mid = [np.linalg.norm(p + (q - p) * t) for t in np.linspace(0, 1, 9)]
        if min(mid) > 560 and max(mid) < 1010 and all(np.linalg.norm(q - z) > 190 for z in way):
            way.append(q)
            p = q
    return way


def path(w, way):
    for a, b in zip(way, way[1:]):
        u = b - a
        long = np.linalg.norm(u)
        n = max(2, int(long / 62))
        side = W.unit(np.cross(a, u))
        for i in range(n):
            c = a + u * (i + 0.5) / n
            w.part = "path"
            w.plate(c, W.unit(c), u, (66, 15, long / n - 9), PATH if i % 5 else W.BLUE)
        T_ball(w, b, 50, PATH, 20)


def T_ball(w, c, r, dom, n=12, part="turn"):
    for q in W.fibonacci(n):
        w.part = part
        w.plate(c + q * r, q, W.tangent_pair(q)[0], (r * 3.0 / math.sqrt(n), 12, r * 3.0 / math.sqrt(n)), dom)


def soot(w, c):
    """The bit of soot, which is not a round thing at all but a lot of small ones that stuck."""
    rng = np.random.default_rng(5)
    lumps = [np.zeros(3)]
    while len(lumps) < 15:
        q = lumps[rng.integers(len(lumps))] + W.unit(rng.normal(size=3)) * 88
        if min(np.linalg.norm(q - o) for o in lumps) > 70 and np.linalg.norm(q) < 235 and fits(c + q, 520, 1070):
            lumps.append(q)
    for o in lumps:
        for i, q in enumerate(W.fibonacci(38)):
            if min([np.linalg.norm(o + q * 54 - z) for z in lumps if z is not o]) > 52:
                w.part = "soot"
                w.plate(c + o + q * 54, q, W.tangent_pair(q)[0], (27, 13, 27), SOOT if i % 6 else W.BLUE)


def crowd(w, c, way):
    """Everybody who is bumping it. Each has two ears, and a streak behind it to show the hurry."""
    rng = np.random.default_rng(8)
    put = []
    for d in W.fibonacci(420):
        p = d * rng.uniform(530, 1010)
        near = np.linalg.norm(p - c)
        if near < 250 or any(np.linalg.norm(p - q) < (118 if near < 560 else 215) for q in put) or any(np.linalg.norm(p - q) < 80 for q in way) or any(np.linalg.norm(p - (a + (b - a) * t)) < 85 for a, b in zip(way, way[1:]) for t in np.linspace(0, 1, 7)):
            continue
        put.append(p)
        go = W.unit(c - p) if near < 480 else W.unit(rng.normal(size=3))
        s, t = W.tangent_pair(go)
        T_ball(w, p, 25, WATER, 14, "water")
        for e in (-1, 1):
            w.part = "ear"
            w.plate(p + s * 35 * e + go * 16, W.unit(s * e + 0.5 * go), t, (21, 14, 21), W.BLUE)
        for k in range(3):
            w.part = "streak"
            w.plate(p - go * (52 + 30 * k), t, go, (12 - 3 * k, 7, 22), WATER)


def glass(w):
    """The end of the microscope, looking down into it."""
    for m, (r, y) in enumerate(((210, 1010), (230, 958), (230, 906), (205, 856), (160, 812), (118, 772))):
        n = int(math.tau * r / 40)
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "tube"
            w.plate(o * r + UP * y, W.unit(o - UP * (0 if m < 3 else 0.6)), UP, (math.tau * r / n - 4, 13, 47), SOOT if m != 2 else W.BLUE)
    for r in (34, 74):
        for i in range(int(r / 6)):
            f = math.tau * i / int(r / 6)
            w.part = "lens"
            w.plate(np.array([math.cos(f) * r, 752, math.sin(f) * r]), UP, [math.cos(f), 0, math.sin(f)], (32, 11, 33), W.BLUE)


def build(w):
    c = np.array([250.0, -120.0, -760.0])
    way = wander()
    way = [q for q in way if np.linalg.norm(q - c) > 300] + [c + np.array([-190.0, 150, 0])]
    glass(w)
    soot(w, c)
    path(w, [q for q in way])
    crowd(w, c, way)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "tube", "lens", "soot", "turn", "path", "water", "ear", "streak")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-200, 260, -1130], [0, 0, 0], 112),
    "soot": eye([520, 120, -1160], [200, -110, -700], 92),
    "glass": eye([-560, 300, -960], [0, 700, 0], 100),
    "back": eye([700, -300, 860], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Hummingtop", "membrane": "Pondwater", "cytoplasm": ("Snowflake", "layers"), "sky": "Edge"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
