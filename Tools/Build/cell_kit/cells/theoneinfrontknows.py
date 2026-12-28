"""It has been going since Tuesday.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "theoneinfrontknows"
SEED = 2792
NAME = "The One in Front Knows the Way"
DESCRIPTION = "They can't see, so everybody keeps their nose on the one in front. It is a good rule. It works nearly every time. It got a hundred thousand of them through the forest, and over a river on each other's backs. But there was some rain, and it washed out a bit of the road, and the one in front came round a tree and found a lovely fresh trail, and followed it, and it was ours. Now there is no one in front. Somebody measured a big one once, and it took each ant two and a half hours to go round. They will go on until they drop. All that it needs is for one of them to be bad at following. She is over there by the edge, look. Everybody says that she never listens."
SUBJECT = "An ant mill, the death spiral of army ants following each other's scent trail in a circle, pheromone, blind ants."
ORIGIN = {
    "maker": "some rain, and a rule that nearly always works",
    "today": "two and a half hours for one lap",
    "needs": "one of them to be bad at following",
}
ANT, TRAIL, HER = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
TILT = W.unit([0.16, 0.90, -0.42])
A = W.unit(np.cross(TILT, [0, 0, 1.0]))
B = np.cross(TILT, A)


def at(r, g):
    """The ground, which dips a little toward the middle."""
    o = A * math.cos(g) + B * math.sin(g)
    return o * r + TILT * (-150 + 190 * ((r - 460) / 640) ** 2 + 18 * math.sin(3 * g)), o


def ant(w, r, g, size, dom, turn=0.0, lift=0.0, step=0):
    p, o = at(r, g)
    q, _ = at(r, g + 0.02)
    f = W.unit(q - p)
    u = W.unit(TILT * 1.0 - o * 0.25 * (r - 460) / 640)
    u = W.unit(u - f * (u @ f))
    s = np.cross(u, f)
    f, s = f * math.cos(turn) + s * math.sin(turn), s * math.cos(turn) - f * math.sin(turn)
    p = p + u * (62 * size + lift)
    h = lambda a, b, c=0.0: p + size * (f * a + u * b + s * c)

    def lump(c, rx, ry, rz, n, pale=False):
        for q in W.fibonacci(n):
            nn = W.unit(f * q[0] / rx + u * q[1] / ry + s * q[2] / rz)
            pane = size * 3.2 * math.sqrt((rx * ry + ry * rz + rx * rz) / 3 / n)
            w.part = "ant"
            w.plate(c + size * (f * q[0] * rx + u * q[1] * ry + s * q[2] * rz), nn, W.tangent_pair(nn)[0], (pane, 11, pane), W.BLUE if pale and abs(q[0]) < 0.34 else dom)
    lump(h(-74, 12), 56, 36, 38, 34, True)
    lump(h(0, 0), 36, 22, 21, 14)
    lump(h(64, 10), 34, 27, 35, 20)
    for e in (-1, 1):
        for k in range(3):
            w.part = "jaw"
            w.plate(h(98 + 15 * k, -2, e * (19 - 5 * k * k * 0.9)), u, f - 0.5 * e * k * s, (10 * size, 9, 20 * size), TRAIL)
        for a, b, c, d in ((82, 26, 112, 60), (112, 60, 160, 34)):
            w.part = "feel"
            x, y = h(a, b, 17 * e), h(c, d, (17 + 0.36 * (c - 82)) * e)
            y2 = h(c, d, (17 + 0.40 * (c - 82)) * e)
            x = h(a, b, (17 + 0.40 * (a - 82)) * e)
            w.plate((x + y2) / 2, W.unit(np.cross(y2 - x, s)), y2 - x, (7, 7, np.linalg.norm(y2 - x)), dom)
        for k in range(3):
            swing = 17 * math.sin(math.pi * (step + k + (e > 0)))+ 15 * (1 if (step + k + (e > 0)) % 2 else -1)
            root, knee, foot = h(24 - 24 * k, -4, 17 * e), h(30 - 34 * k + swing * 0.5, 34, 66 * e), h(42 - 50 * k + swing, -58, 98 * e)
            for x, y in ((root, knee), (knee, foot)):
                w.part = "legs"
                w.plate((x + y) / 2, W.unit(np.cross(y - x, f)), y - x, (9, 9, np.linalg.norm(y - x)), dom)


def build(w):
    for ring_, (r, n, size) in enumerate(((620, 7, 1.45), (930, 11, 1.5))):
        for i in range(n):
            g = math.tau * (i + 0.36 * ring_) / n
            if ring_ == 1 and i == 8:
                continue
            ant(w, r + 14 * math.sin(2.0 * i), g, size, ANT, 0.05 * math.sin(3 * i), 0, i)
    ant(w, 960, math.tau * 8.4 / 11, 1.55, HER, -1.0, 60, 1)              # her
    for ring_, r in enumerate((620, 930)):                             # the trail, and it was ours
        for lane in (-1, 0, 1):
            n = int(math.tau * r / 50)
            for i in range(n):
                g = math.tau * i / n
                p, o = at(r + 56 * lane, g)
                q, _ = at(r + 56 * lane, g + 0.02)
                if fits(p, 440, 1165):
                    w.part = "trail"
                    w.plate(p, TILT, q - p, (24 if lane else 36, 12, 40), TRAIL if (i + ring_) % 5 else W.BLUE)
    rng = np.random.default_rng(4)                                           # leaves, underneath, and what is left of the rain
    for k in range(34):
        g = k * W.GOLDEN
        r = 500 + 560 * math.sqrt((k * 0.7549) % 1)
        p, o = at(r, g)
        p = p - TILT * rng.uniform(90, 230)
        d = W.unit(A * math.cos(5.1 * k) + B * math.sin(5.1 * k) + 0.25 * TILT * math.sin(k))
        s = W.unit(np.cross(TILT, d))
        long = rng.uniform(120, 190)
        for i in range(8):
            t = (i + 0.5) / 8
            wide = 62 * math.sin(math.pi * t ** 0.8)
            for e in (-1, 1):
                c = p + d * long * (2 * t - 1) + s * e * (wide * 0.5 + 5) + TILT * 0.18 * wide
                if fits(c, 440, 1165):
                    w.part = "leaf"
                    w.plate(c, TILT - 0.45 * e * s, d + 0.45 * e * s, (max(9, wide - 4), 9, long / 4 - 3), HER if k % 3 == 0 else W.BLUE)
            c = p + d * long * (2 * t - 1)
            if fits(c, 440, 1165):
                w.plate(c, TILT, d, (7, 11, long / 4), HER)
    for k in range(26):
        g = 0.4 + k * W.GOLDEN
        p, o = at(520 + 560 * ((k * 0.5698) % 1), g)
        p = p + TILT * rng.uniform(210, 560)
        if not fits(p, 500, 1080):
            continue
        r = rng.uniform(16, 34)
        for q in W.fibonacci(12):
            w.part = "rain"
            w.plate(p + q * r, q, W.tangent_pair(q)[0], (r * 0.85, 9, r * 0.85), W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "jaw", "feel", "legs", "ant", "trail", "leaf", "rain")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 640, -980], [0, -60, 0], 116),
    "low": eye([420, 160, -1120], [0, -20, -200], 104),
    "her": eye([-480, 420, -1020], [-420, 120, -760], 92),
    "above": eye([200, 1130, -260], [0, 0, 0], 112),
}
PARTS = {"nucleus": "Bigparade", "membrane": "Crazing", "cytoplasm": ("Snowflake", "layers"), "sky": "Moonrise"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
