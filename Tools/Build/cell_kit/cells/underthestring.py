"""It is only one yard longer than it was.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "underthestring"
SEED = 2821
NAME = "You Could Get a Cat Under It"
DESCRIPTION = "There is a piece of string that goes all the way round the world, over the sea and everything, and it fits exactly. You could not get a hair under it. And here is one more yard of string. So cut it, and tie that bit in, and go round and pull it up a little everywhere, so that it is the same all the way. How far off the ground is it? You would think that it would not show. It is twenty-five thousand miles of string. But it has come up nearly six inches, and there is a cat going underneath, in Peru, and there is one going underneath in Wales. The best of it is that it does not matter how big the world is. Do it round an orange, and put in a yard, and it comes up six inches. Nobody ever believes it. They go away and do the sum on the back of something, and they come back, and they have gone rather quiet."
SUBJECT = "The string girdling the Earth puzzle, rope round the equator one metre longer, circumference two pi r, gap of sixteen centimetres, William Whiston, counterintuitive geometry, cat under the rope"
ORIGIN = {
    "maker": "twenty-five thousand miles of string, and one more yard",
    "today": "there is a cat going underneath, in Peru, and another one in Wales",
    "needs": "somebody to go away and do the sum",
}
LAND, CAT, STRING = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)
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


R = 590.0
ROPE = 800.0                                    # drawn a good deal higher than it is, so that you can see the cat
POLE = W.unit(np.array([0.30, 0.88, -0.36]))
EAST = W.unit(np.cross(POLE, np.array([0.15, 0.0, -1.0])))
NOON = np.cross(EAST, POLE)


def spot(lon, lat):
    a, b = math.radians(lon), math.radians(lat)
    return (NOON * math.cos(a) + EAST * math.sin(a)) * math.cos(b) + POLE * math.sin(b)


def world(w):
    for i, q in enumerate(W.fibonacci(2300)):
        lat = math.degrees(math.asin(np.clip(q @ POLE, -1, 1)))
        lon = (math.degrees(math.atan2(q @ EAST, q @ NOON)) - 40 + 180) % 360 - 180
        name = "south" if lat < -72 else where(lon, lat)
        if name is None and (i % 3 or abs(lat) > 62):                        # the sea is mostly left out
            continue
        w.part = "world"
        w.plate(q * (R + (9 if name else -9)), q, W.tangent_pair(q)[0], (41, 17, 41) if name else (26, 9, 26), LAND if name else W.BLUE)


def string(w):
    """All the way round, and the same height everywhere."""
    n = 124
    for k in range(n):
        g = 360 * k / n
        o = spot(g, 0)
        t = W.unit(spot(g + 1, 0) - spot(g - 1, 0))
        for m in range(3):                                                   # three strands, laid together
            a = math.tau * (m / 3 + k / 8)
            out = o * math.cos(a) + POLE * math.sin(a)
            w.part = "string"
            w.plate(o * ROPE + out * 15, out, t + 0.5 * (POLE * math.cos(a) - o * math.sin(a)), (19, 13, 39), STRING if k % 31 > 2 else W.BLUE)
    for g in (22, 112, 202, 292):                                            # and people holding it up
        o = spot(g, 0)
        f = W.unit(spot(g + 20, 0) - o)
        f = W.unit(f - o * (f @ o))
        man(w, o * (R + 26) - POLE * 78, o, W.unit(POLE + 0.4 * f), STRING, 1.0, ((0.75, 0.42), (0.75, 0.42)), part="holder")


def cat(w, g, dom, k):
    """Going underneath. It has not looked up."""
    u = spot(g, 0)
    c = u * (R + 18)
    f = W.unit(POLE * 0.55 + EAST * 0.0 + 0.84 * (spot(g + 10, 0) - u) / math.radians(10))
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = "cat"
    T.limb(w, [h(-74, 66), h(-30, 72), h(30, 68), h(62, 76)], 27 * k, dom, 21 * k)
    for q in W.fibonacci(22):
        w.plate(h(96, 98) + q * 28 * k, q, W.tangent_pair(q)[0], (18 * k, 10 * k, 18 * k), W.BLUE if q @ f > 0.6 else dom)
    for e in (-1, 1):
        for m in range(2):
            w.plate(h(92, 128 + 13 * m, 16 * e), f, u, ((20 - 8 * m) * k, 11 * k, 13 * k), dom)
        for x, y in ((-62, 14), (48, -12)):
            T.limb(w, [h(x, 46, 17 * e), h(x + y * e, 24, 18 * e), h(x + 1.6 * y * e, 3, 18 * e)], 9 * k, dom, 17 * k)
    T.limb(w, [h(-96, 72), h(-126, 96), h(-134, 134), h(-118, 160)], 8 * k, dom, 18 * k)


def build(w):
    for i, g in enumerate((-8, 62, 150, 240, 322)):
        cat(w, g, CAT, 1.15)
    string(w)
    o = spot(4, 33)                                                          # one more yard of it, and him with his hands apart
    f = np.array([-0.2, -0.1, -1.0])
    f = W.unit(f - o * (f @ o))
    man(w, o * (R + 20), o, f, CAT, 1.55, ((0.9, 0.6), (0.9, 0.6)), part="holder")
    s = np.cross(o, f)
    for k in range(-5, 6):
        w.part = "string"
        w.plate(o * (R + 20 + 150 + 2.4 * k * k) + f * 118 + s * 30 * k, f, s + o * 0.16 * k, (20, 17, 28), STRING)
    world(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "cat", "holder", "string", "world")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1174], [0, 0, 0], 118),
    "cat": eye([-260, 160, -1140], [0, -140, -700], 88),
    "side": eye([1120, 160, 200], [0, 0, 0], 112),
    "above": eye([200, 1120, -260], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Guitarist", "membrane": "Thereismoreofhim", "cytoplasm": ("Boat", "rings"), "sky": "Frost"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
