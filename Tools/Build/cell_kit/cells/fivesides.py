"""Five sides will not go on a floor, everybody knows that, and here is one, and it goes on.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "fivesides"
SEED = 2732
NAME = "Nobody Has Asked for Their Prize Back"
DESCRIPTION = "You cannot do a floor in fives. There are always gaps. So when a man in Washington melted some aluminium and cooled it very fast, and shone a light through, and got ten spots in a ring, his boss gave him a school book to read. He was asked to leave. It is a crystal, but it never does the same thing twice, all the way down. It took them two years to print it and nearly thirty to give him the prize. There is some in a frying pan. There was one in a stone that had come from outside, before any of us."
SUBJECT = "A quasicrystal of aluminium with fivefold symmetry, its electron diffraction pattern of ten spots, and Penrose tiles."
ORIGIN = {
    "maker": "some aluminium that was cooled too fast to think about it",
    "today": "two years before anybody would print it",
    "needs": "somebody who will not be told",
}
FAT, THIN, SPOT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
PHI = (1 + math.sqrt(5)) / 2


def tiles(n, size):
    """A floor in fives that never does the same thing twice: five sets of straight lines laid over each other, and one tile for each place where two of them cross."""
    e = [np.array([math.cos(math.tau * j / 5), math.sin(math.tau * j / 5)]) for j in range(5)]
    g = [0.21, 0.37, -0.13, -0.29, -0.16]
    for r in range(5):
        for s in range(r + 1, 5):
            for a in range(-n, n + 1):
                for b in range(-n, n + 1):
                    p = np.linalg.solve(np.array([e[r], e[s]]), np.array([a - g[r], b - g[s]]))
                    k = [math.ceil(p @ e[j] + g[j] - 1e-9) for j in range(5)]
                    k[r], k[s] = a, b
                    c = sum((k[j] * e[j] for j in range(5)), np.zeros(2)) + 0.5 * (e[r] + e[s])
                    yield c * size, e[r] * size, e[s] * size, (s - r) in (1, 4)


def floor(w):
    done = set()
    for c, a, b, fat in tiles(8, 104.0):
        q = math.hypot(*c)
        if q > 960:
            continue
        lift = lambda d: np.array([d[0], -430 - 0.00040 * (d @ d), d[1]])
        long = a + b if np.linalg.norm(a + b) > np.linalg.norm(a - b) else a - b
        wide = min(np.linalg.norm(a + b), np.linalg.norm(a - b))
        p = lift(c)
        n = W.unit(np.array([0.0008 * p[0], 1, 0.0008 * p[2]]))
        if fits(p, 470, 1130):
            d = lift(c + long * 0.1) - p
            w.part = "fat" if fat else "thin"
            w.plate(p, n, W.unit(d), ((58, 17, 84) if fat else (26, 30, 92)), FAT if fat else THIN)
        for s, t in ((a, b), (b, a)):                                        # and the lines round them
            for e in (-0.5, 0.5):
                m = c + t * e
                key = (round(m[0]), round(m[1]))
                if key in done:
                    continue
                done.add(key)
                p = lift(m)
                if fits(p, 470, 1130):
                    w.part = "line"
                    w.plate(p + n * 4, n, W.unit(lift(m + s * 0.1) - p), (10, 26, 84), W.BLUE)


def spots(w):
    """What he saw when he shone a light through it: ten in a ring, and ten more, and ten more."""
    c = np.array([0.0, 190.0, 690.0])
    n = np.array([0, 0, -1.0])
    for m, (r, size, off) in enumerate(((0, 60, 0), (142, 22, 0), (230, 40, 0.5), (400, 52, 0), (640, 66, 0.5), (735, 24, 0))):
        for i in range(10 if r else 1):
            f = math.tau * (i + off) / 10
            p = c + np.array([r * math.cos(f), r * math.sin(f), 0]) 
            p = p + np.array([0, 0, -0.00036 * r * r])
            if not fits(p, 480, 1110):
                continue
            for q in W.fibonacci(max(8, int(size * 0.75))):
                w.part = "spot"
                w.plate(p + q * size, q, W.tangent_pair(q)[0], (size * 0.42, 12, size * 0.42), SPOT)
            if r:
                for k in range(3):                                           # the rays, from one ring to the next
                    d = np.array([math.cos(f), math.sin(f), 0])
                    g = p + d * (size + 24 + 26 * k)
                    if fits(g, 480, 1120):
                        w.part = "ray"
                        w.plate(g, n, d, (8, 8, 21), W.BLUE)


def grain(w, c, r, dom):
    """One of the grains in the ladle: twelve sides, and every side has five."""
    c = np.asarray(c, float)
    ico = []
    for a in (-1, 1):
        for b in (-PHI, PHI):
            ico += [(0, a, b), (a, b, 0), (b, 0, a)]
    for v in ico:
        q = W.unit(np.array(v, float) @ np.array([[0.9, 0.1, 0.42], [-0.05, 0.99, -0.13], [-0.43, 0.09, 0.9]]))
        u, t = W.tangent_pair(q)
        near = sorted((W.unit(np.array(x, float) @ np.array([[0.9, 0.1, 0.42], [-0.05, 0.99, -0.13], [-0.43, 0.09, 0.9]])) for x in ico), key=lambda x: -(x @ q))[1:6]
        for x in near:
            o = W.unit(x - q * (x @ q))
            for k, (h, wd) in enumerate(((0.20, 0.24), (0.42, 0.52))):
                p = c + (q * 0.86 + o * h) * r
                if fits(p, far=1135):
                    w.part = "grain"
                    w.plate(p, q, o, (r * wd, 12, r * 0.19), dom if k else W.BLUE)


def shown_the_door(w):
    """Him, with the school book, being asked to leave. He has a medal on already, and nobody has noticed."""
    c = np.array([-560.0, -470.0, -560.0])
    f = W.unit([0.45, 0, -0.9])
    s = np.cross(UP, f)
    T.limb(w, [c + UP * 122, c + UP * 280], 52, SPOT, 31)
    T.ball(w, c + UP * 356, 50, UP, lambda o: SPOT, 24, 11)
    for e in (-1, 1):
        T.limb(w, [c + UP * 122 + s * 26 * e, c + s * 34 * e + f * 24 * e], 24, SPOT, 30)
        T.limb(w, [c + UP * 268 + s * 58 * e, c + UP * 190 + s * 78 * e + f * 22, c + UP * 190 + s * 40 * e + f * 100], 16, SPOT, 26)
    for i in (-1, 0, 1):
        for k in (0, 1):
            w.part = "book"
            w.plate(c + UP * (180 + 40 * k) + f * 140 + s * 38 * i, f, UP, (35, 22, 37), W.BLUE if i else THIN)
    for i in range(5):
        for k in range(8):
            if 0 < i < 4 and k < 7:
                continue
            p = c - f * 110 + s * 62 * (i - 2) + UP * (30 + 58 * k)
            if fits(p, far=1140):
                w.part = "frame"
                w.plate(p, f, UP, (56, 18, 54), W.BLUE)


def build(w):
    shown_the_door(w)
    spots(w)
    for c, r, dom in (([560, 330, -430], 150, FAT), ([-640, 420, -200], 120, THIN), ([330, 640, -480], 92, THIN), ([690, -80, -470], 96, FAT)):
        grain(w, c, r, dom)
    floor(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "book", "frame", "spot", "ray", "grain", "line", "fat", "thin")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 260, -1120], [0, 20, 0], 112),
    "floor": eye([200, 420, -760], [0, -560, 40], 104),
    "spots": eye([-200, 620, -640], [40, 160, 700], 104),
    "him": eye([-330, -160, -1040], [-560, -280, -560], 92),
}
PARTS = {"nucleus": "Kusudama", "membrane": "Crazing", "cytoplasm": ("Star", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Lantern", "Charge", 4), ("Moth", "Space", 3), ("Kitten", "Mass", 3), ("Hare", "Time", 3))]
HIVES = []
