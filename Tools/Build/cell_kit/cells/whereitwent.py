"""Something came through here, and you can't see it, but look what it did to the fog.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "whereitwent"
SEED = 2752
NAME = "All We Have Is Where It Went"
DESCRIPTION = "It is a glass box with fog in it, or rather with something that would be fog if anybody gave it a reason. A man thought of it on the top of Ben Nevis, looking at clouds. Along comes a thing much too small to see. It does not stop. But the fog settles down behind it all along the way, like the white line after an aeroplane, and for about a second you can see just where it went. Put a magnet round it, and they curl. Some go round to the left and some to the right. One day there was one that went round the wrong way, and that was a new sort of thing."
SUBJECT = "A cloud chamber, tracks of fog left by particles, curling into spirals in a magnetic field."
ORIGIN = {
    "maker": "a bit of something under the bed of a lead box",
    "today": "the last one was about a second ago",
    "needs": "fog, and a magnet",
}
LEFT, STUBBY, RIGHT = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def bead(w, p, u, size, long, dom, part):
    """One length of fog: a square sleeve of four small panes, so it is round from any side."""
    if not fits(p, 440, 1150):
        return
    a, b = W.tangent_pair(u)
    for o in (a, b, -a, -b):
        w.part = part
        w.plate(p + o * size * 0.5, o, u, (size * 0.8, size * 0.34, long), dom)


def curl(w, start, way, turn, dom, part, r0=330, loops=2.6, size=30):
    """A track in a magnet: it goes round and round, and in as it gets tired."""
    n = W.unit(np.array([0.12, 1.0, 0.10]))
    x = W.unit(way - n * (way @ n))
    y = np.cross(n, x) * turn
    c = start + y * r0
    m = int(loops * 44)
    last = None
    for k in range(m):
        t = k / m
        f = math.tau * loops * t
        r = r0 * (1 - 0.86 * t)
        mid = c - y * 0.35 * r0 * t
        p = mid - y * r * math.cos(f) + x * r * math.sin(f) + n * 260 * t * (1 if turn > 0 else -1)
        if last is not None:
            u = p - last
            long = np.linalg.norm(u)
            if long > 9:
                bead(w, (p + last) / 2, W.unit(u), max(11, size * (1 - 0.45 * t)), long - 3, W.BLUE if k % 9 == 0 else dom, part)
        last = p


def straight(w, a, b, dom, part, size=22):
    a, b = np.array(a, float), np.array(b, float)
    u = W.unit(b - a)
    n = int(np.linalg.norm(b - a) / 40)
    for k in range(n):
        bead(w, a + (b - a) * (k + 0.5) / n, u, size, 34, W.BLUE if k % 7 == 3 else dom, part)


def pin(w):
    """A bit of radium on the end of a wire, and the short fat tracks that come off it."""
    c = np.array([0.0, -610.0, -330.0])
    for q in W.fibonacci(18):
        w.part = "radium"
        w.plate(c + q * 40, q, W.tangent_pair(q)[0], (27, 13, 27), W.BLUE)
    for k in range(9):
        w.part = "radium"
        w.plate(c - UP * (62 + 46 * k), [0, 0, 1], UP, (17, 17, 42), W.BLUE)
    for i, d in enumerate(W.fibonacci(44)):
        if d[1] < -0.35 or np.linalg.norm(c + d * 200) < 520:
            continue
        reach = 9 if i % 5 else 12
        for k in range(reach):
            bead(w, c + d * (72 + 33 * k), d, 27 - 0.9 * k, 28, STUBBY, "stub")


def floor_(w):
    """The black plate at the bottom, and the ring of the glass, and the two coils."""
    for m in range(9):
        r = 60 + 74.0 * m
        n = max(6, int(math.tau * r / 92))
        for i in range(n):
            f = math.tau * i / n
            o = np.array([math.cos(f), 0, math.sin(f)])
            w.part = "plate"
            w.plate(o * r + UP * -905, UP, o, (math.tau * r / n - 6, 12, 67), W.BLUE if (m + i) % 5 else STUBBY)
    for y in (-790, 790):
        for lap in range(4):
            r = 770
            n = 96
            for i in range(n):
                f = math.tau * i / n
                o = np.array([math.cos(f), 0, math.sin(f)])
                w.part = "coil"
                w.plate(o * r + UP * (y + (lap - 1.5) * 34), o, np.cross(UP, o), (27, 17, math.tau * r / n - 3), STUBBY if lap in (0, 3) else W.BLUE)


def build(w):
    pin(w)
    straight(w, [-930, 640, -420], [700, -760, 420], W.BLUE, "line", 17)
    straight(w, [650, 700, 560], [820, -700, -250], W.BLUE, "line", 17)
    straight(w, [-560, 690, 640], [-760, -720, 330], W.BLUE, "line", 17)
    rng = np.random.default_rng(4)
    for v, way in (([60, 330, -690], [0.35, 0, -1]), ([-690, -60, 60], [-1, 0, -0.3]), ([640, -210, 250], [1, 0, 0.5]), ([-130, 250, 700], [-0.2, 0, 1])):
        v, way = np.array(v, float), W.unit(way)
        curl(w, v, way, 1, LEFT, "left", rng.uniform(190, 230))                     # one each way, out of nothing
        curl(w, v, way, -1, RIGHT, "right", rng.uniform(190, 230))
    for k in range(11):
        f = k * W.GOLDEN + 0.4
        r = rng.uniform(600, 860)
        v = np.array([math.cos(f) * r, rng.uniform(-430, 620), math.sin(f) * r])
        t = 1 if k % 2 else -1
        curl(w, v, W.unit(rng.normal(size=3)), t, LEFT if t > 0 else RIGHT, "left" if t > 0 else "right", rng.uniform(70, 130), 2.2, 20)
    floor_(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stub", "radium", "left", "right", "line", "coil", "plate")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([560, 330, -1010], [0, -20, 0], 112),
    "pair": eye([420, 700, -960], [60, 260, -640], 92),
    "pin": eye([-460, -360, -1000], [0, -560, -320], 92),
    "above": eye([-300, 1080, 360], [0, 0, 0], 104),
}
PARTS = {"nucleus": "Allthewayround", "membrane": "Contours", "cytoplasm": ("Pencil", "layers"), "sky": "Pencil"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
