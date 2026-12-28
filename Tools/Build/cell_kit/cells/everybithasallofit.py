"""He dropped it, and now there are nine.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "everybithasallofit"
SEED = 2791
NAME = "Every Bit of It Has Got All of It"
DESCRIPTION = "It is a picture of a bird on a piece of glass, only there is no bird on the glass, there are only ripples, much too small to see, where one light ran into another one. Shine the same light through it again and the bird is standing there behind it, and you can walk round and see its other side. And then he dropped it. You would think that somebody would get the beak and somebody would get the tail. But no. Hold up any piece, and look through it like a keyhole, and there is the whole bird. It is a bit more blurred in the small ones. That is all that you lose. There are nine pieces on the floor and there are nine birds, and he has not told anybody about the first eight."
SUBJECT = "A hologram, holography, laser interference fringes recorded on a glass plate, a broken hologram where every piece still shows the whole picture."
ORIGIN = {
    "maker": "one light, split in two, that met itself again on a piece of glass",
    "today": "there are nine birds, and he has not told anybody about the first eight",
    "needs": "the same light through it, and a dustpan",
}
BIRD, GLASS, RIPPLE = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
SHARDS = (((-0.16, 0.30, -1.0), 1.00, 0.2), ((0.86, 0.34, -0.62), 0.78, 1.1), ((-0.92, 0.10, -0.50), 0.82, 2.0), ((0.62, -0.62, -0.60), 0.62, 0.4),
          ((-0.52, -0.74, -0.52), 0.66, 2.7), ((-0.55, 0.88, -0.10), 0.72, 0.9), ((0.60, 0.80, 0.42), 0.66, 1.9), ((0.72, -0.18, 0.80), 0.85, 0.0), ((-0.66, -0.10, 0.86), 0.80, 1.4))


def bird(w, at, f, u, size, blur):
    """The bird, and it is the whole bird. The smaller the piece was, the fewer tiles there are to draw it with."""
    f, u = W.unit(f), W.unit(u)
    s = np.cross(u, f)
    h = lambda a, b, c=0.0: at + size * (f * a + u * b + s * c)
    n = lambda k: max(8, int(k * blur))
    big = 1 / math.sqrt(blur)

    def egg(c, r, count, dom, part, belly=None):
        for q in W.fibonacci(n(count)):
            o = f * q[0] * r[0] + u * q[1] * r[1] + s * q[2] * r[2]
            nn = W.unit(f * q[0] / r[0] + u * q[1] / r[1] + s * q[2] / r[2])
            pane = size * big * 3.05 * math.sqrt((r[0] * r[1] + r[1] * r[2] + r[0] * r[2]) / 3 / count)
            w.part = part
            w.plate(c + o * size, nn, W.tangent_pair(nn)[0], (pane, 12, pane), belly if belly is not None and nn @ (f - 0.8 * u) > 0.62 else dom)
    egg(h(0, 0), (92, 70, 66), 84, BIRD, "bird", W.BLUE)
    egg(h(84, 62), (44, 42, 40), 38, BIRD, "bird")
    for k in range(3):
        w.part = "beak"
        w.plate(h(128 + 15 * k, 60 - 2 * k), u, f, ((22 - 6 * k) * size, 11, 15 * size), RIPPLE)
    for e in (-1, 1):
        w.part = "beak"
        w.plate(h(106, 76, 36 * e), s * e + 0.5 * f, u, (15 * size, 11, 15 * size), RIPPLE)
        for k in range(5):                                                   # wings, a bit open
            for j in range(3):
                w.part = "wing"
                w.plate(h(28 - 38 * k, 26 + 13 * k + 8 * j, e * (72 + 30 * j + 7 * k)), u + 0.45 * s * e, f - 0.4 * s * e * j, (28 * size, 11, 40 * size), BIRD if j != 1 else W.BLUE)
        for k in range(3):
            w.part = "leg"
            w.plate(h(8 + 3 * k, -80 - 24 * k, 22 * e), f, u, (9, 9, 22 * size), RIPPLE)
        for g in (-0.6, 0.0, 0.6):
            w.plate(h(30, -142, 22 * e + 16 * g), u, f + g * s, (9, 9, 34 * size), RIPPLE)
    for k in range(5):
        for j in (-1, 0, 1):
            w.part = "wing"
            w.plate(h(-100 - 32 * k, 26 + 25 * k, j * (17 + 4 * k)), u + 0.7 * f, f - 0.75 * u, (26 * size, 11, 37 * size), BIRD if j else W.BLUE)


def shard(w, d, size, turn):
    """A piece of the glass, and the ripples in it."""
    d = W.unit(d)
    a, b = W.tangent_pair(d)
    a, b = a * math.cos(turn) + b * math.sin(turn), b * math.cos(turn) - a * math.sin(turn)
    rng = np.random.default_rng(int(turn * 100) + 3)
    c = d * 900
    angles = np.sort(rng.uniform(-0.28, 0.28, 6) + np.arange(6) * math.tau / 6)
    pts = [c + size * rng.uniform(290, 380) * (a * math.cos(g) + b * math.sin(g)) for g in angles]
    normal = [np.cross(d, pts[(i + 1) % 6] - pts[i]) for i in range(6)]
    normal = [W.unit(m if m @ (c - pts[i]) > 0 else -m) for i, m in enumerate(normal)]
    room = lambda p: min((p - pts[i]) @ normal[i] for i in range(6))
    for i in range(6):                                                       # the broken edge
        p, q = pts[i], pts[(i + 1) % 6]
        n = max(2, round(np.linalg.norm(q - p) / 42))
        for k in range(n):
            m = p + (q - p) * (k + 0.5) / n
            w.part = "edge"
            w.plate(m, -normal[i], q - p, (38, 10, np.linalg.norm(q - p) / n - 3), GLASS)
    for e, centre in enumerate((c - a * 330 * size + b * 60, c + a * 250 * size - b * 260 * size)):    # two lots of rings, crossing
        for m in range(2, 16):
            r = 78.0 * m
            k = int(math.tau * r / 30)
            for i in range(k):
                g = math.tau * i / k
                o = a * math.cos(g) + b * math.sin(g)
                p = centre + o * r
                p = p - d * ((p - c) @ d) + d * (13 if e else -13)
                if room(p) > 20:
                    w.part = "ripple"
                    w.plate(p, d, np.cross(d, o), (12 if e else 8, 10, math.tau * r / k + 1), RIPPLE if e else W.BLUE)


def build(w):
    for d, size, turn in SHARDS:
        d = W.unit(d)
        u = W.unit(UP - d * (UP @ d)) if abs(d[1]) < 0.8 else W.unit(np.array([0, 0, 1.0]) - d * d[2])
        side = np.cross(u, d)
        bird(w, d * 655 + u * 8, side + 0.25 * d, UP * 0.8 + u * 0.3, 0.66 + 0.30 * size, size ** 2.2)
        shard(w, d, size, turn)
        for k in range(26):                                                  # the light, going through
            g = math.tau * k / 26
            p = d * (720 + 5.4 * k) + 0.62 * size * (60 + 5.5 * k) * (side * math.cos(g * 3) + u * math.sin(g * 3))
            w.part = "ray"
            w.plate(p, side * math.cos(g * 3) + u * math.sin(g * 3), d, (9, 9, 46), GLASS)
    rng = np.random.default_rng(6)                                           # the small bits
    for _ in range(170):
        q = W.unit(rng.normal(size=3))
        if max(q @ W.unit(d) for d, _s, _t in SHARDS) < 0.86:
            p = q * rng.uniform(700, 1050)
            n = W.unit(rng.normal(size=3))
            w.part = "bit"
            w.plate(p, n, W.tangent_pair(n)[0], (rng.uniform(14, 40), 7, rng.uniform(20, 50)), GLASS)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "beak", "leg", "wing", "bird", "edge", "ripple", "ray", "bit")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 60, -1172], [0, 0, 0], 118),
    "left": eye([-1020, 180, -560], [-300, 60, 0], 104),
    "above": eye([120, 1100, -340], [0, 100, 0], 106),
    "behind": eye([260, 160, 1130], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Thegeneral", "membrane": "Puzzle", "cytoplasm": ("Snowflake", "layers"), "sky": "Blackboard"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
