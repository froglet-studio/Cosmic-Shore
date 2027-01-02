"""It is as long as this, and there were two of them, and it took seven years.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "aslongasthis"
SEED = 2912
NAME = "He Never Told Anybody That It Was Wrong"
DESCRIPTION = "Everybody had a different one. It was as long as the king's foot, or it was as long as somebody's arm, and the bread was never the same size in the next town. So they said, we will have one that is nobody's, and it will be a bit of the world. And they cut the world up, from the top to the middle, in ten million bits, and one of those is it. But first you have to know how long the world is. So two men set off, one up and one down. They went up all the church towers, and from the top of one you can see two more, and that is a triangle. And if you have got a lot of triangles then you do not have to walk. But there was a war on. They got arrested, because they had telescopes. People had burned down some of the towers. One of them fell down a mountain. And when they had finished, after seven years, one of them looked at his sums, and there was a bit that did not fit. It was only a very little bit. But he did not say so, he told his friend that it was all right, and he got thinner and thinner, and he went all the way back to do it again, and he died. So it is wrong. It is about as much as two pages of a book. But we had all got used to it by then."
SUBJECT = "Delambre and Mechain meridian survey 1792 to 1799, definition of the metre, triangulation Dunkirk to Barcelona, repeating circle"
ORIGIN = {
    "maker": "two men, a lot of church towers, and the world",
    "today": "there is a bit that does not fit",
    "needs": "him to say so",
}
LINE, TOWER, WORLD = W.TEAMS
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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])

R = 800.0


def spot(lat, lon, r=R):
    """A place on the world, the way that a map has it. Nought and nought is in front."""
    return np.array([math.cos(lat) * math.sin(lon), math.sin(lat), -math.cos(lat) * math.cos(lon)]) * r


def rod(w, a, b, wide, dom, part, dash=0, step=54):
    L = np.linalg.norm(b - a)
    n = max(1, round(L / step))
    for m in range(n):
        p = a + (b - a) * (m + 0.5) / n
        if dash and m % dash == dash - 1:
            continue
        if fits(p, 440, 1168):
            w.part = part
            w.plate(p, W.unit(p), b - a, (wide, wide * 0.8, L / n * 0.92), dom)


def church(w, c, k, broken):
    u = W.unit(c)
    a, b = W.tangent_pair(u)
    high = 3 if broken else 5
    for m in range(high):
        for d in (a, -a, b, -b):
            w.part = "tower"
            q = c + (u * (17 + 28 * m) + d * 19) * k
            if fits(q, 440, 1172) and not (broken and m == 2 and (d is a or d is b)):
                w.plate(q, d, u, (31 * k, 9 * k, 26 * k), TOWER if m == high - 1 else W.BLUE)
    if not broken:
        for m in range(4):
            q = c + u * (165 + 23 * m) * k
            if fits(q, 440, 1172):
                w.plate(q, a, u, (33 * k * (1 - m / 4.4), 33 * k * (1 - m / 4.4), 21 * k), TOWER)
    else:
        for m in range(4):
            q = c + (u * (98 + 21 * m) + a * 10 * math.sin(2.0 * m)) * k
            if fits(q, 440, 1172):
                w.plate(q, b, u + a * 0.5 * math.cos(2.0 * m), (15 * k, 9 * k, 21 * k), WORLD)


def build(w):
    lats = [1.02 - 0.215 * i for i in range(10)]                             # they went up all the church towers
    left = [spot(l, -0.17 - 0.045 * math.sin(3 * l) - (0.03 if i % 2 else 0)) for i, l in enumerate(lats)]
    right = [spot(l - 0.107, 0.17 + 0.04 * math.sin(4 * l + 1)) for l in lats]
    for i in range(10):                                                      # and from the top of one you can see two more, and that is a triangle
        up = lambda p: W.unit(p) * (R + 128)
        rod(w, up(left[i]), up(right[i]), 17, LINE, "line")
        if i < 9:
            rod(w, up(right[i]), up(left[i + 1]), 17, LINE, "line")
            rod(w, up(left[i]), up(left[i + 1]), 17, LINE, "line")
            rod(w, up(right[i]), up(right[i + 1]), 17, LINE, "line")
        church(w, left[i], 1.0, i in (3, 6))
        church(w, right[i], 1.0, i in (5,))
    for i in range(110):                                                     # from the top to the middle
        l = math.pi / 2 - math.pi * 1.0 * (i + 0.5) / 110
        for lon in (0.0, math.pi):
            if lon == 0.0 or i % 2 == 0:
                p = spot(l, lon, R - 14)
                d = spot(l - 0.01, lon) - spot(l + 0.01, lon)
                if fits(p, 440, 1168):
                    w.part = "middle"
                    w.plate(p, p, d, (20, 14, 20), LINE if i % 10 < 5 else WORLD)
    for k in range(1, 8):                                                    # they cut the world up
        l = math.pi / 2 - math.pi * k / 8
        r = R * math.cos(l)
        n = max(8, round(math.tau * r / 62))
        for i in range(n):
            g = math.tau * i / n
            if abs((g + math.pi) % math.tau - math.pi) < 0.34:
                continue
            p = spot(l, g, R - 20)
            w.part = "world"
            w.plate(p, p, spot(l, g + 0.01) - spot(l, g - 0.01), (20 if k != 4 else 42, 14, math.tau * r / n * 0.9), WORLD if k == 4 else W.BLUE)
    for k in range(1, 12):
        g = math.tau * k / 12
        if k == 6:
            continue
        for i in range(36):
            l = 1.36 - 2.72 * (i + 0.5) / 36
            p = spot(l, g, R - 20)
            w.part = "world"
            w.plate(p, p, spot(l + 0.01, g) - spot(l - 0.01, g), (16, 13, 55), W.BLUE)
    for i, q in enumerate(W.fibonacci(900)):                                 # and there is only some sea and some land
        l, g = math.asin(q[1]), math.atan2(q[0], -q[2])
        land_ = math.sin(3.1 * g + 1.0) * math.cos(2.3 * l + 0.5) + 0.6 * math.sin(5.7 * g + 3 * l) > 0.42
        if land_ and abs(g) > 0.42 and abs(l) < 1.3:
            w.part = "country"
            w.plate(q * (R - 58), q, W.tangent_pair(q)[0], (54, 15, 54), W.BLUE if i % 5 else WORLD)
    for l, dom, hat, f in ((1.20, TOWER, LINE, -1), (-1.02, LINE, TOWER, 1)):    # so two men set off, one up and one down
        c = spot(l, 0.06, R + 6)
        u = W.unit(c)
        d = W.unit(spot(l + 0.02 * f, 0.06) - spot(l, 0.06))
        man(w, c, u, d, dom, 1.25, ((0.9, 0.5), (0.3, 0.2)), stride=0.7, hat=hat, part="man")
        t0 = c + d * 92 + u * 66
        for i in range(3):                                                   # with a telescope
            g = math.tau * i / 3
            foot = c + d * 92 + (d * math.cos(g) + np.cross(u, d) * math.sin(g)) * 40
            w.part = "telescope"
            w.plate((t0 + foot) / 2, np.cross(t0 - foot, u), t0 - foot, (9, 9, np.linalg.norm(t0 - foot) * 0.86), dom)
        for m in range(4):
            q = t0 + u * 16 + d * (-32 + 27 * m)
            if fits(q, 440, 1172):
                w.plate(q, u, d, (17 + 3 * m, 17 + 3 * m, 25), WORLD)
    for m in range(24):                                                      # and this is it. It is as long as this
        p = np.array([-690 + 60.0 * m, -868.0 + 0.00012 * (-690 + 60.0 * m) ** 2, -560.0])
        if fits(p, 440, 1170):
            for y in (0, 1):
                w.part = "metre"
                w.plate(p + UP * 25 * y, Z, X, (23, 60, 56), LINE if m % 2 == 0 and y else W.BLUE if y else TOWER)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "man", "telescope", "line", "metre", "tower", "middle", "world", "country")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 0, -1178], [0, -30, 0], 124),
    "tops": eye([460, 420, -1000], [0, 240, -700], 88),
    "ruler": eye([-420, -640, -960], [120, -840, -540], 92),
    "side": eye([1130, 260, -160], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Worldturtle", "membrane": "Bunting", "cytoplasm": ("Star", "even"), "sky": "Mostofithere"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
