"""It had been in the drawer for two thousand years.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "onebreadcut"
SEED = 2820
NAME = "One Cut and Everybody Gets Half"
DESCRIPTION = "There is a slice of bread and a slice of ham and a slice of bread, and somebody has dropped it. They are all over the place. One bit is on the floor and one of them is on the dog. You have got a very long knife, and you may only have one go. And you can do it. Wherever they are, and whatever shape they are, there is always one straight cut that goes through all three of them and leaves exactly half of each on this side and exactly half on that. Somebody has proved it. He did not say how you find it. It works for three things and it does not work for four, so if you wanted cheese as well then you should have said. The dog has got half the ham, and he would like it to be written down that he was very good about the other half."
SUBJECT = "The ham sandwich theorem, bisecting three volumes with one plane, Stone and Tukey, Borsuk-Ulam theorem, topology, fair division, one straight cut halves bread, ham and bread"
ORIGIN = {
    "maker": "somebody who dropped it, and somebody who proved that it did not matter",
    "today": "one go, with a very long knife, and it has come out exactly",
    "needs": "you not to have wanted cheese",
}
THIS, THAT, KNIFE = W.TEAMS                     # what is on this side of the cut, and what is on that
CUT = W.unit(np.array([0.16, 0.90, -0.40]))      # the way the knife was held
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


def halves(w, c, n, inside, thick, step, part, look):
    """A slice of something, at c, flat to n. It is sorted by which side of the knife each bit is on, and then the two are drawn apart."""
    n = W.unit(n)
    a = W.unit(CUT - n * (CUT @ n))                                          # across the cut
    b = np.cross(n, a)
    cells = []
    for j in range(-22, 23):
        for i in range(-22, 23):
            x, y = step * (i + 0.5), step * j
            t = inside(x, y)
            if t is not None:
                cells.append((x, y, t))
    left = [q for q in cells if q[0] < 0]
    right = [q for q in cells if q[0] > 0]
    assert abs(len(left) - len(right)) <= 0.03 * len(cells), (part, len(left), len(right))
    for x, y, t in cells:
        side = 1 if x > 0 else -1
        for m in range(thick):
            p = c + a * (x + 34 * side) + b * y + n * (28 * (m - (thick - 1) / 2) + look(x, y))
            if fits(p, 455, 1160):
                w.part = part
                w.plate(p, n, b, (step * 0.93, 24, step * 0.93), W.BLUE if t == "pale" and m in (0, thick - 1) else THIS if side < 0 else THAT)


def bread(x, y):
    """A slice off a tin loaf, with its top. It is the same on both sides, or it would not have been this easy."""
    x, y = x / 1.18, y / 1.18
    r = 0
    if abs(x) < 205 and -235 < y < 90:
        r = min(205 - abs(x), y + 235)
    elif y >= 90 and (abs(x) / 245) ** 2 + ((y - 90) / 150) ** 2 < 1:
        r = 260 * (1 - math.sqrt((abs(x) / 245) ** 2 + ((y - 90) / 150) ** 2))
    else:
        return None
    for i in range(17):                                                      # the holes, which are the same on both sides as well
        if math.hypot(abs(x) - 24 - 150 * (i * 0.618 % 1), y + 190 - 340 * (i * 0.7549 % 1)) < 13 + 9 * (i % 3):
            return None
    return "crust" if r < 34 else "pale"


def ham(x, y):
    x, y = x / 1.2, y / 1.2
    g = math.atan2(y, abs(x))
    r = math.hypot(x, y)
    edge = 238 + 26 * math.sin(3 * g + 0.6) + 14 * math.cos(5 * g)
    if r > edge:
        return None
    return "pale" if r > edge - 44 or math.hypot(abs(x) - 90, y - 60) < 32 else "meat"


def knife(w):
    """A very long one. It goes past all three."""
    f = W.unit(np.array([-0.12, 0.10, -1.0]))
    f = W.unit(f - CUT * (f @ CUT))
    u = np.cross(CUT, f)
    c = f * 560
    for i in range(-15, 13):
        t = (i + 15) / 27
        for j in range(3):
            if j == 0 and t < 0.10 or j == 2 and t > 0.94:
                continue
            p = c + u * 39 * i - f * (40 * (j - 1))
            if fits(p, 455, 1165):
                w.part = "blade"
                w.plate(p, CUT, u, (37, 15 - 4 * j, 36), W.BLUE if j == 2 else KNIFE)
    for i in range(6):
        for e in (-1, 1):
            for j in (-1, 0):
                p = c + u * (39 * 13 + 37 * i) - f * (30 * j + 4) + CUT * 17 * e
                if fits(p, 455, 1165):
                    w.part = "handle"
                    w.plate(p, CUT, u, (28, 21, 35), KNIFE if i % 3 != 1 or j else W.BLUE)


def dog(w, c, f, dom):
    """He was very good about the other half."""
    f = W.unit(f)
    s = np.cross(UP, f)
    k = 1.45
    h = lambda x, y, z=0.0: c + (f * x + UP * y + s * z) * k
    w.part = "dog"
    T.limb(w, [h(-64, 40), h(-40, 84), h(4, 128), h(22, 152)], 40 * k, dom, 24 * k)
    for q in W.fibonacci(28):
        w.plate(h(40, 190) + q * 40 * k, q, W.tangent_pair(q)[0], (24 * k, 11 * k, 24 * k), W.BLUE if q @ f > 0.6 else dom)
    T.limb(w, [h(72, 182), h(104, 176), h(122, 174)], 22 * k, W.BLUE, 17 * k)
    w.plate(h(132, 184), f, s, (16 * k, 13 * k, 20 * k), W.BLUE)
    for e in (-1, 1):
        for m in range(3):
            w.plate(h(30, 204 - 26 * m, 46 * e + 4 * m * e), s, UP, (31 * k, 11 * k, 25 * k), dom)
        w.plate(h(76, 206, 18 * e), f, UP, (12 * k, 12 * k, 14 * k), THIS)
        T.limb(w, [h(30, 104, 26 * e), h(38, 56, 27 * e), h(42, 6, 27 * e)], 13 * k, dom, 23 * k)
        T.limb(w, [h(-56, 38, 38 * e), h(-14, 26, 46 * e), h(8, 4, 46 * e)], 16 * k, dom, 22 * k)
    T.limb(w, [h(-94, 26), h(-134, 44), h(-150, 84)], 11 * k, dom, 21 * k)
    for m in range(3):                                                       # and a bit of it still on his nose
        w.plate(h(126 + 4 * m, 204 + 9 * m, -24 + 24 * m), UP, f, (22 * k, 9 * k, 34 * k), THAT if dom != THAT else THIS)


def build(w):
    f = W.unit(np.array([-0.12, 0.10, -1.0]))
    f = W.unit(f - CUT * (f @ CUT))
    u = np.cross(CUT, f)
    flat = lambda x, y: 0.0
    halves(w, u * 815 + f * 120, f + u * 0.12, bread, 3, 32.0, "bread", flat)
    halves(w, -u * 800 + f * 120, f - u * 0.12, ham, 3, 32.0, "ham", lambda x, y: 26 * math.sin(abs(x) / 55) * math.cos(y / 70))
    halves(w, -f * 760, -f, bread, 3, 32.0, "bread", flat)
    knife(w)
    c = f * 560 + u * 590                                                    # and whoever has got hold of the other end
    g = W.unit(-u * 0.8 + f * 0.5)
    man(w, c - UP * 175 + f * 70 + u * 60, UP, W.unit(g - UP * (g @ UP)), KNIFE, 1.45, ((1.0, 0.45), (1.0, 0.3)), part="man")
    dog(w, np.array([190.0, -690.0, -540.0]), np.array([-0.8, 0, -0.6]), KNIFE)
    rng = np.random.default_rng(9)
    for i in range(260):                                                      # crumbs
        p = W.unit(rng.normal(size=3)) * rng.uniform(560, 1120)
        if abs(p @ CUT) < 60 or p[2] < -620:
            continue
        n = W.unit(rng.normal(size=3))
        w.part = "crumb"
        w.plate(p, n, W.tangent_pair(n)[0], (rng.uniform(12, 24), 14, rng.uniform(14, 26)), W.BLUE if i % 3 else THIS if p @ CUT < 0 else THAT)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "dog", "man", "handle", "blade", "ham", "bread", "crumb")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 60, -1172], [0, 0, 0], 118),
    "dog": eye([-160, -420, -1080], [160, -500, -400], 88),
    "side": eye([-1080, 300, -260], [0, 0, 0], 110),
    "behind": eye([420, 300, 1050], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Toaster", "membrane": "PaperChains", "cytoplasm": ("Shaving", "even"), "sky": "Trilithons"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
