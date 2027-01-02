"""It depends how small your feet are.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "dependsonyourfeet"
SEED = 2807
NAME = "How Long Is the Seaside"
DESCRIPTION = "He was asked how long the seaside was. It is not a silly question. So he got a long stick, and he went round it end over end, and he wrote it down. But the stick had gone straight across all the little bays. So he went round again with a short one, and went in and out of them, and it had got longer. There were rocks in the bays. He got a ruler. It was longer again. A winkle came round after him, and it went in and out of every crack in every rock, and it got a number that he did not like at all. It never settles down. It is all the same island, and you can walk round it in a week, and it has got as much edge as you want. He wrote back and asked them how long they would like it to be."
SUBJECT = "The coastline paradox, how long is the coast of Britain, Mandelbrot, Richardson, fractal, Koch snowflake curve, fractal dimension, infinite perimeter round a finite area, measuring with rulers of different lengths"
ORIGIN = {
    "maker": "somebody who wrote to ask how long the seaside was",
    "today": "it has been round four times, and it was longer every time",
    "needs": "to be told when to stop",
}
FINE, MIDDLE, LONG = W.TEAMS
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
BIG = 985.0


def coast(n):
    """The same island, gone round with a stick a third as long each time. Every straight bit has a headland in it."""
    p = [BIG * np.array([math.cos(g), math.sin(g)]) for g in (math.pi / 2, math.pi / 2 - math.tau / 3, math.pi / 2 - 2 * math.tau / 3)]
    for _ in range(n):
        out = []
        for a, b in zip(p, p[1:] + p[:1]):
            d = (b - a) / 3
            out += [a, a + d, a + d + np.array([0.5 * d[0] - 0.8660254 * d[1], 0.8660254 * d[0] + 0.5 * d[1]]), a + 2 * d]
        p = out
    return p


DEEP = (-330.0, -130.0, 60.0, 250.0)            # the long stick's walk is the nearest to you


def walks(w):
    for n, z in enumerate(DEEP):
        p = coast(n)
        dom = (LONG, MIDDLE, FINE, FINE)[n]
        fat = (46, 34, 24, 15)[n]
        for i, (a, b) in enumerate(zip(p, p[1:] + p[:1])):
            long = np.linalg.norm(b - a)
            t = (b - a) / long
            bits = max(1, round((long - fat) / 58))
            for k in range(bits):
                q = a + (b - a) * (fat * 0.5 + (long - fat) * (k + 0.5) / bits) / long
                c = np.array([q[0], q[1], z])
                if fits(c, 455, 1150):
                    w.part = "walk"
                    w.plate(c, [t[1], -t[0], 0], [t[0], t[1], 0], (fat * 1.5, fat * (0.8 if n < 3 else 1), (long - fat) / bits - 3), W.BLUE if n == 3 else dom if k % 4 or n > 1 else W.BLUE)
            c = np.array([a[0], a[1], z])                                    # where he put the stick down
            if n < 3 and fits(c, 455, 1150):
                w.part = "peg"
                w.plate(c - np.array([0, 0, 26.0]), [t[0], t[1], 0], [0, 0, 1], (fat * 0.8, fat * 0.8, 74), W.BLUE if n == 0 else dom)


def inside(p, q):
    """Is q in the shape p?"""
    odd = False
    for a, b in zip(p, p[1:] + p[:1]):
        if (a[1] > q[1]) != (b[1] > q[1]) and q[0] < (b[0] - a[0]) * (q[1] - a[1]) / (b[1] - a[1]) + a[0]:
            odd = not odd
    return odd


def island(w):
    """What is inside it, which stays the same however you go round."""
    p = coast(3)
    z = DEEP[3] + 34
    s = 47.0
    for j in range(-26, 27):
        for i in range(-26, 27):
            q = np.array([s * (i + 0.5 * (j % 2)), s * 0.866 * j])
            r = np.hypot(*q)
            if r < 480 or not inside(p, q * 1.03):
                continue
            hill = 60 * max(0, math.sin(q[0] / 170 + 1) * math.cos(q[1] / 150)) ** 2
            c = np.array([q[0], q[1], z - hill])
            if fits(c, 480, 1150):
                w.part = "island"
                w.plate(c, [0, 0, -1], [1, 0, 0], (42, 8 + hill * 0.3, 38), FINE if hill > 9 else W.BLUE)


def winkle(w, c, k):
    """And it is not going to miss any of it."""
    f, u = np.array([0.95, 0.1, -0.3]), np.array([-0.05, 1.0, 0.0])
    f = W.unit(f)
    s = np.cross(u, f)
    for m in range(30):
        g = m * 0.62
        r = 96 * 0.93 ** m * k
        o = u * math.cos(g) + f * math.sin(g) * 0.95
        p = c + u * 105 * k + o * r * 0.62 + s * (5.2 * m - 40) * k
        if fits(p, 455, 1160):
            w.part = "winkle"
            w.plate(p, o, np.cross(s, o), (r * 0.72, 20 * k, r * 0.44), MIDDLE if m % 4 else W.BLUE)
    for m in range(7):
        w.part = "winkle"
        w.plate(c + f * (36 * m - 95) * k + u * 8 * k, u, f, ((70 - 7 * abs(m - 3)) * k, 22 * k, 33 * k), W.BLUE)
    for e in (-1, 1):
        T.limb(w, [c + f * 128 * k + u * 16 * k + s * 14 * e * k, c + f * 170 * k + u * 70 * k + s * 24 * e * k], 8 * k, W.BLUE, 20 * k)


def build(w):
    z = DEEP[0]
    a = coast(0)
    along = W.unit(np.append(a[1] - a[0], 0))
    out = np.array([-along[1], along[0], 0])
    spot = np.append(a[0] * 0.42 + a[1] * 0.58, z)
    man(w, spot + out * 30, out, along, LONG, 1.5, ((1.0, 0.1), (0.8, 0.5)), stride=1.1, part="walker")
    b = coast(1)
    q = np.append((b[-3] + b[-2]) / 2, DEEP[1])
    t = W.unit(np.append(b[-2] - b[-3], 0))
    o = np.array([-t[1], t[0], 0])
    man(w, q + o * 26, o, t, MIDDLE, 1.05, ((1.0, 0.1), (0.8, 0.5)), stride=1.1, part="walker")
    winkle(w, np.array([-90.0, -760.0, -420.0]), 1.15)
    walks(w)
    island(w)
    rng = np.random.default_rng(5)
    for i in range(170):                                                     # the sea, coming in
        g = rng.uniform(0, math.tau)
        r = rng.uniform(700, 1070)
        c = np.array([math.cos(g) * r, math.sin(g) * r, 330 + rng.uniform(-30, 30)])
        if inside(coast(3), c[:2] / 1.06) or not fits(c, 455, 1150):
            continue
        w.part = "sea"
        w.plate(c, [0, 0, -1], [1, 0.1 * math.sin(c[0] / 60), 0], (12, 10, 62), MIDDLE if i % 3 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "walker", "winkle", "walk", "peg", "island", "sea")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, 0, 0], 118),
    "winkle": eye([240, -700, -900], [-80, -640, -300], 92),
    "side": eye([900, 420, -640], [0, 0, 0], 108),
    "behind": eye([-300, 260, 1110], [0, 0, 0], 110),
}
PARTS = {"nucleus": "Wheresthelastone", "membrane": "Drizzle", "cytoplasm": ("Gull", "clumps"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
