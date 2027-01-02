"""It is quite an ordinary room, so long as you stay where you are put.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "staywhereyouareput"
SEED = 2890
NAME = "She Gets Bigger as She Goes Along"
DESCRIPTION = "You look in through a little hole, with only the one eye. And there is a room. It has got a back wall and two windows, and a floor with squares on, and it is a perfectly nice room. There is a very big lady in that corner. Her hat is touching the ceiling. And there is a very little lady in the other corner, and they are twins. And then they change places. They walk across, and one of them gets smaller and smaller, and the other one gets bigger, and they are waving. It is horrible, and you want to do it again. So then somebody lets you come round and look in at the side. And there is nothing square in it anywhere. That corner is twice as far off as this one, and the floor goes downhill, and the windows are the shape of a kite. They did it all with string, from the hole. So it is all just where a room would be if it was a room. And your eye would sooner have a giant than a crooked wall. That is what he wanted to know. It has seen a great many rooms, he said. It has never once seen one of those. He made it out of plywood. There was a man who would not get any bigger, and it was somebody's husband. They could not explain that at all."
SUBJECT = "Ames room illusion, Adelbert Ames 1946, distorted trapezoidal room, forced perspective, peephole, size constancy, Honi phenomenon"
ORIGIN = {
    "maker": "some plywood, some string, and a little hole",
    "today": "they are just going to change places",
    "needs": "you to keep one eye shut",
}
ROOM, TWIN, PEEP = W.TEAMS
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

EYE = np.array([0.0, 0.0, -1160.0])              # the hole. It is a room from here, and from nowhere else


def real(x, y, d):
    """Where a place in the room really is. x and y go from -1 to 1 and d from the front (0) to the back (1).

    From the hole it looks like a square room. It is the same place seen, further off on the left and nearer on the right."""
    seem = np.array([560.0 * x, 470.0 * y, -330 + 650.0 * d])
    v = seem - EYE
    s = 1.0 / (1.0 + 0.16 * x * d + 0.0)
    return EYE + v * s


def tile(w, corners, n_in, dom, part, thick=12, gap=0.92):
    """One board, whatever shape it has to be: as many strips as it needs."""
    a, b, c, d = corners
    mid = (a + b + c + d) / 4
    u, v = (b + c - a - d) / 2, (d + c - a - b) / 2
    n = W.unit(np.cross(u, v))
    if n @ n_in < 0:
        n = -n
    if fits(mid, 440, 1165):
        w.part = part
        u1 = W.unit(u)
        v1 = v - u1 * (v @ u1)
        w.plate(mid, n, u1, (np.linalg.norm(v1) * gap, thick, np.linalg.norm(u) * gap), dom)


def build(w):
    n = 10
    for i in range(n):                                                       # the floor, with squares on, and the ceiling
        for j in range(n):
            x0, x1, d0, d1 = -1 + 2 * i / n, -1 + 2 * (i + 1) / n, j / n, (j + 1) / n
            for e in (-1, 1):
                q = [real(x0, e, d0), real(x1, e, d0), real(x1, e, d1), real(x0, e, d1)]
                for h in range(2):
                    m0, m1 = h / 2, (h + 1) / 2
                    q2 = [q[0] * (1 - m0) + q[1] * m0, q[0] * (1 - m1) + q[1] * m1, q[3] * (1 - m1) + q[2] * m1, q[3] * (1 - m0) + q[2] * m0]
                    if e < 0:
                        tile(w, q2, UP, ROOM if (i + j) % 2 else W.BLUE, "floor", 8, 0.95)
                    elif (i + j) % 2 == 0 and i % 3 != 1:
                        tile(w, q2, -UP, W.BLUE, "ceiling", 10, 0.95)
    for i in range(12):                                                      # the back wall, and two windows
        for j in range(10):
            x0, x1, y0, y1 = -1 + 2 * i / 12, -1 + 2 * (i + 1) / 12, -1 + 2 * j / 10, -1 + 2 * (j + 1) / 10
            window = i in (2, 3, 8, 9) and 4 <= j <= 7
            if window:
                continue
            frame = (i in (1, 2, 3, 4, 7, 8, 9, 10) and 3 <= j <= 8)
            q = [real(x0, y0, 1), real(x1, y0, 1), real(x1, y1, 1), real(x0, y1, 1)]
            tile(w, q, -Z, PEEP if frame else W.BLUE, "frame" if frame else "wall", 22 if frame else 12)
    for x in (-0.5, 0.5):                                                    # with bars in
        for t in range(6):
            y0, y1 = -0.2 + 0.8 * t / 6, -0.2 + 0.8 * (t + 1) / 6
            a, b = real(x, y0, 1), real(x, y1, 1)
            if fits((a + b) / 2, 440, 1165):
                w.part = "bar"
                w.plate((a + b) / 2, Z, b - a, (15, 15, np.linalg.norm(b - a) * 0.92), PEEP)
    for e in (-1, 1):                                                        # the sides
        for i in range(9):
            for j in range(9):
                d0, d1, y0, y1 = i / 9, (i + 1) / 9, -1 + 2 * j / 9, -1 + 2 * (j + 1) / 9
                q = [real(e, y0, d0), real(e, y0, d1), real(e, y1, d1), real(e, y1, d0)]
                rail = j == 0
                tile(w, q, -X * e, ROOM if rail else W.BLUE, "rail" if rail else "side", 13 if rail else 12)
    for x, d, k, arms in ((-0.80, 0.86, 1.8, ((0.2, 1.2), (0.5, -0.2))), (0.90, 0.92, 1.8, ((0.5, -0.2), (0.2, 0.7)))):       # they are twins
        c = real(x, -1, d)
        f = EYE - c
        man(w, c + UP * 10, UP, f, TWIN, k, arms, hat=TWIN, part="twin")
        for m in range(4):
            r = (26 + 13 * m) * k
            for i in range(12):
                g = math.tau * i / 12
                o = np.array([math.cos(g), 0, math.sin(g)])
                p = c + UP * (76 - 17 * m) * k + o * r
                if fits(p, 430, 1165):
                    w.part = "skirt"
                    w.plate(p, o + UP * 0.6, UP - o * 0.8, (math.tau * r / 12 * 0.9, 10, 20 * k), TWIN if m % 2 == 0 else W.BLUE)
    c = np.array([0.0, 0.0, -905.0])                                         # and here is the hole, and that is you
    for r, dom in ((92, PEEP), (128, W.BLUE), (164, PEEP)):
        k = round(math.tau * r / 40)
        for i in range(k):
            g = math.tau * i / k
            o = np.array([math.cos(g), math.sin(g), 0])
            w.part = "hole"
            w.plate(c + o * r, Z, o, (math.tau * r / k * 0.92, 20, 33), dom)
    for m in range(12):
        p = c + np.array([0, -196.0 - 39 * m, 0])
        if fits(p, 430, 1165):
            w.part = "post"
            w.plate(p, Z, UP, (40, 24, 36), W.BLUE if m % 3 else PEEP)
    for i in range(9):                                                       # they did it all with string, from the hole
        x, y, d = ((-1, -1, 1), (-1, 1, 1), (1, -1, 1), (1, 1, 1), (-0.7, 0.62, 1), (-0.3, 0.62, 1), (0.7, 0.62, 1), (-0.7, -0.22, 1), (0.7, -0.22, 1))[i]
        b = real(x, y, d)
        a = c + W.unit((b - c) * np.array([1.0, 1, 0])) * 92
        L = np.linalg.norm(b - a)
        k = int(L / 60)
        for m in range(k):
            p = a + (b - a) * (m + 0.5) / k
            if fits(p, 430, 1165):
                w.part = "string"
                w.plate(p, W.tangent_pair(W.unit(b - a))[0], b - a, (7, 7, L / k * 0.7), PEEP)
    for i in range(7):                                                       # everybody who has come round to look in at the side
        g = -2.35 - 0.16 * i if i < 4 else 2.4 + 0.2 * (i - 4)
        o = np.array([math.sin(g), 0, -math.cos(g)])
        p = o * 940 + UP * -560
        if fits(p, 440, 1165) and fits(p + UP * 200, 440, 1165):
            man(w, p, UP, -o, PEEP, 0.9, ((0.5, 1.0), (0.4, -0.3)), part="man")
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "twin", "skirt", "hole", "bar", "frame", "man", "string", "post", "rail", "floor", "side", "wall", "ceiling")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-600, 340, -950], [0, -20, -60], 112),
    "hole": eye([0, 0, -880], [0, 0, 0], 118),
    "side": eye([-1020, 420, -420], [0, -40, 100], 104),
    "above": eye([500, 980, -380], [0, -60, 100], 106),
}
PARTS = {"nucleus": "Tophat", "membrane": "Thereismoreofhim", "cytoplasm": ("Movingday", "even"), "sky": "Well"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
