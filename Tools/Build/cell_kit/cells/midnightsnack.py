"""The inside of a fridge at midnight, with the door left ajar: wire shelves, and everything on them as big as a house."""
import math

import numpy as np

import quilt as Q
import room
import world as W

KEY = "midnightsnack"
SEED = 251
NAME = "Midnight Snack"
DESCRIPTION = "Somebody has left the fridge open. Fly into half a watermelon where the spoon has been, through the gap where a slice of cake used to be, and down the neck of a milk bottle. Sausages hang in loops under the wire shelves, and all that is left of the fish is worth threading too."
ORIGIN = {
    "maker": "put by: each thing here is somebody's plan for tomorrow, and there is a bite out of most of them",
    "today": "a creature eats a prism whole and the gap it leaves is square",
    "needs": "a bite that follows the eater's mouth, so that food keeps the shape of the last one to visit it",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, SHELF, FLOOR = 1118.0, 800.0, 440.0
AXIS = W.unit(np.array([0.34, 0.90, -0.27]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def angle(a, b):
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def ball(w, c, r, n, colour):
    """A round thing in n panes."""
    for o in W.fibonacci(n):
        e = math.sqrt(4 * math.pi / n) * r * 0.90
        w.plate(c + r * o, o, W.tangent_pair(o)[0], (e, max(5, r * 0.16), e), colour)


def bottle(w, d, face):
    """A milk bottle, half drunk, with a window in one side and no top on it."""
    foot = d * (FLOOR + 6)
    w.part = "bottle"
    side = np.cross(d, face)
    gap = foot + d * 150 + face * 100
    shape = [(0, 60), (10, 98), (215, 98), (300, 52), (390, 45), (410, 60), (430, 60)]
    turned(w, foot, d, shape, lambda t, f: JADE, course=43, pane=50, skip=lambda c: np.linalg.norm(c - gap) < 78)
    for s in (-1, 1):                                          # the milk that is left, seen through the window
        for z in (-1, 0, 1):
            w.plate(foot + d * 62 + side * s * 34 + face * z * 50, d, face, (62, 12, 46), W.BLUE)


def melon(w, d, face):
    """Half a watermelon, tipped to show its middle, where a spoon has been."""
    a = W.unit(d * 0.62 + face)
    R = 172
    c = d * (FLOOR + R * 0.86)
    w.part = "melon"
    for o in W.fibonacci(150):
        if float(o @ a) < -0.02:
            e = math.sqrt(4 * math.pi / 150) * R * 0.92
            w.plate(c + o * R, o, W.unit(np.cross(a, o)), (e, 13, e), JADE)
    w.ring(c + a * 3, a, R - 4, 17, 30, 26, W.BLUE, fill=0.94)
    u, v = W.tangent_pair(a)
    for r, n, long in ((131, 18, 54), (80, 13, 42)):
        for k in range(n):
            f = math.tau * (k + 0.5 * (r < 120)) / n
            o = u * math.cos(f) + v * math.sin(f)
            w.plate(c + o * r - a * (6 + (131 - r) * 0.5), a - o * 0.45, o, (math.tau * r / n * 0.9, 12, long), GOLD)
            if k % 3 == 1:
                w.plate(c + o * r + (a - o * 0.45) * 10 - a * (4 + (131 - r) * 0.5), a - o * 0.45, o, (10, 7, 21), W.BLUE)


def cake(w, d, face):
    """A cake of three layers on a stand. Somebody has had a slice, and it was a big one."""
    side = np.cross(d, face)
    foot = d * (FLOOR + 78)
    R, H, CUT = 152, 144, 0.56
    w.part = "cake"
    turned(w, d * (FLOOR + 6), d, [(0, 74), (14, 26), (52, 22), (60, 60)], lambda t, f: W.BLUE, course=24, pane=34)
    w.ring(foot - d * 8, d, R + 24, 15, 34, 26, W.BLUE, fill=0.94)
    many = 22
    for k in range(many):
        f = CUT + (math.tau - 2 * CUT) * (k + 0.5) / many
        o = face * math.cos(f) + side * math.sin(f)
        long = (math.tau - 2 * CUT) * R / many * 0.93
        for j in range(3):
            w.plate(foot + d * (H * (j + 0.5) / 3) + o * R, o, d, (long, 14, H / 3 * 0.80), RUBY)
        w.plate(foot + d * (H + 8) + o * (R - 16), d, o, (long, 14, 44), W.BLUE)
        if k % 2 == 0:                                         # a blob of cream, and a cherry on every other one
            w.add(foot + d * (H + 27) + o * (R - 18), W.frame(o, d), (23, 19, 23), W.BLUE)
            if k % 4 == 0:
                w.add(foot + d * (H + 48) + o * (R - 18), W.frame(o, d), (19, 19, 19), GOLD)
    for k in range(13):
        f = CUT + (math.tau - 2 * CUT) * (k + 0.5) / 13
        o = face * math.cos(f) + side * math.sin(f)
        w.plate(foot + d * (H + 5) + o * 82, d, o, (38, 12, 66), RUBY)
    for s in (-1, 1):                                          # the two cut faces: sponge and cream in stripes
        o = face * math.cos(CUT) + side * s * math.sin(CUT)
        n = np.cross(d, o)
        for j in range(3):
            for x in (0, 1):
                w.plate(foot + d * (H * (j + 0.5) / 3) + o * (50 + 62 * x), n, o, (H / 3 * 0.74, 11, 57), RUBY)
            if j:
                w.plate(foot + d * (H * j / 3) + o * 80, n, o, (9, 13, 120), W.BLUE)


def jelly(w, d, face):
    """A jelly out of a fluted mould, and hollow, since it is mostly wobble. There is a way in at the front and at the top."""
    foot = d * (FLOOR + 20)
    w.part = "jelly"
    w.ring(foot - d * 6, d, 168, 14, 40, 28, W.BLUE, fill=0.94)
    side = np.cross(d, face)
    for j, (h, r, tall) in enumerate(((36, 138, 66), (98, 118, 54), (152, 94, 50), (196, 64, 40))):
        for k in range(16):
            f = math.tau * k / 16
            if j < 2 and min(f, math.tau - f) < 0.5:
                continue
            o = face * math.cos(f) + side * math.sin(f)
            q = r * (1.0 if k % 2 else 0.87)
            w.plate(foot + d * h + o * q, W.unit(o + d * 0.30), d - o * 0.36, (math.tau * r / 16 * 0.86, 15, tall), GOLD)


def eggs(w, d, face):
    """Ten eggs in a rack; two of them are only shells, with the top off."""
    side = np.cross(d, face)
    foot = d * (SHELF + 16)
    for x in range(5):
        for y in range(2):
            c = foot + side * (x - 2) * 96 + face * (y - 0.5) * 100 + d * 66
            w.part = "egg"
            empty = (x + 3 * y) % 5 == 1
            shape = [(-46, 12), (-34, 32), (-8, 42), (18, 37), (42, 23), (54, 8)]
            turned(w, c, d, [q for q in shape if q[0] < 20] if empty else shape, lambda t, f: GOLD, course=26, pane=34, thick=9)
            w.part = "rack"
            w.ring(c - d * 44, d, 47, 12, 18, 9, JADE, fill=0.92)
            w.plate(c - d * 57, d, face, (16, 7, 80), JADE)
    for e in (-1, 1):
        w.rod([foot + d * 34 + face * e * 108 + side * x for x in (-250, 250)], 15, 15, 52, JADE, normal=d, fill=0.94)


def fishbone(w, d, face):
    """What is left of the fish: a head, a spine with ribs, and a tail, on its plate."""
    side = np.cross(d, face)
    c = d * (SHELF + 128)
    w.part = "plate"
    w.ring(d * (SHELF + 22), d, 176, 13, 52, 26, W.BLUE, fill=0.94)
    w.part = "fish"
    p = lambda x, y, z=0.0: c + side * x + d * (y + 10 * math.sin(x / 70)) + face * z
    w.rod([p(x, 0) for x in range(-150, 131, 20)], 17, 17, 31, GOLD, normal=face, fill=0.88)
    for k in range(9):
        x = -122 + 27 * k
        long = 92 * math.sin(math.pi * (k + 2.6) / 12.5)
        for e in (-1, 1):
            w.rod([p(x, e * 12), p(x - 10, e * long * 0.55), p(x - 28, e * long)], 10, 10, long * 0.5, GOLD, normal=face, fill=0.94)
    for e in (-1, 1):                                          # the head is hollow, with an eye to look through
        w.rod([p(136, e * 66), p(176, e * 62), p(214, e * 40), p(240, e * 12)], 40, 17, 40, GOLD, normal=face, fill=0.94)
        w.rod([p(-150, 0), p(-186, e * 34), p(-222, e * 76)], 13, 24, 36, GOLD, normal=face, fill=0.92)
    w.rod([p(138, y) for y in (-58, 58)], 34, 15, 38, GOLD, normal=face, fill=0.94)
    w.ring(p(184, 14), face, 17, 10, 20, 7, W.BLUE)


def carrots(w, d, face):
    """A bunch of carrots lying across the shelf, tops and all."""
    side = np.cross(d, face)
    w.part = "carrot"
    for k in range(3):
        a = W.unit(side + face * (k - 1) * 0.34)
        foot = d * (SHELF + 66 + 14 * (k == 1)) - side * 215 + face * (k - 1) * 46
        turned(w, foot, a, [(0, 5), (70, 22), (200, 40), (290, 48), (312, 26)], lambda t, f: GOLD, course=41, pane=36, thick=12)
        for j in range(5):
            f = j * W.GOLDEN
            o = d * math.cos(f) + np.cross(a, d) * math.sin(f)
            top = foot + a * 316
            w.rod([top, top + a * 60 + o * 26, top + a * 118 + o * 70], 15, 6, 44, JADE, normal=o, fill=0.92)


def sausages(w, d, face, swing):
    """A string of sausages, looped three times from the wires of a shelf."""
    side = np.cross(d, face)
    w.part = "sausage"
    knots = [-300, -100, 100, 300]
    for a, b in zip(knots[:-1], knots[1:]):
        x = np.linspace(a, b, 60)
        s = (x - a) / (b - a)
        curve = np.array([d * (SHELF - 22 - swing * 4 * t * (1 - t)) + side * q + face * 30 * math.sin(q / 90) for t, q in zip(s, x)])
        P = W.resample(curve, 86)
        for i in range(len(P) - 1):
            go = W.unit(P[i + 1] - P[i])
            u, v = W.tangent_pair(go)
            m, half = (P[i] + P[i + 1]) / 2, np.linalg.norm(P[i + 1] - P[i]) / 2
            for q in range(6):
                f = math.tau * q / 6
                o = u * math.cos(f) + v * math.sin(f)
                w.plate(m + o * 21, o, go, (22, 11, half * 1.02), GOLD)
                for e in (-1, 1):
                    w.plate(m + o * 15 + go * e * half * 0.70, W.unit(o + go * e * 0.8), go * 1.0 - o * e * 0.8, (15, 9, half * 0.36), GOLD)


def grapes(w, d, face):
    """A bunch of grapes hanging through the wires."""
    w.part = "stalk"
    side = np.cross(d, face)
    w.rod([d * (SHELF - 14), d * (SHELF - 90)], 13, 13, 38, JADE, normal=face)
    w.part = "grape"
    for j, (n, r) in enumerate(((4, 42), (6, 66), (6, 58), (4, 40), (1, 0))):
        for k in range(n):
            f = math.tau * (k + 0.5 * (j % 2)) / n
            ball(w, d * (SHELF - 78 - 56 * j) + (face * math.cos(f) + side * math.sin(f)) * r, 30, 16, RUBY)


def shelf(w, d, face, a):
    """A round of wires in a hoop, dished to the same curve as the wall."""
    side = np.cross(d, face)
    w.part = "shelf"
    R = SHELF * math.sin(a)
    for x in np.arange(-R + 33, R - 20, 66):
        half = math.sqrt(R * R - x * x) - 8
        pts = [face * x + side * y for y in np.linspace(-half, half, 12)]
        w.rod([q + d * math.sqrt(SHELF ** 2 - float(q @ q)) for q in pts], 11, 11, 62, W.BLUE, normal=d, fill=0.95)
    w.ring(d * SHELF * math.cos(a), d, R + 6, 19, 19, 50, W.BLUE, fill=0.95)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


ROUND = 0.47
DOOR = at(0.0, 0.0)


def ajar(d, more=0.0):
    """Is this in the gap where the door does not quite meet the wall?"""
    la, lo = math.asin(float(np.clip(d @ AXIS, -1, 1))), math.atan2(float(d @ _y), float(d @ _x))
    return abs(la) < 1.05 + more and abs(lo) < 0.05 + 0.13 * (1 + math.sin(la)) / 2 / max(0.3, math.cos(la)) + more


SHELVES = choose(7, 1.02, lambda d: angle(d, DOOR) > 0.62, 400)
BOTTLES = choose(5, 0.60, lambda d: all(angle(d, s) > ROUND + 0.09 for s in SHELVES), 1300)
FOOD = choose(11, 0.80, lambda d: all(angle(d, b) > 0.58 for b in BOTTLES), 900)


def build(w):
    for i, d in enumerate(SHELVES):
        face = line(d, i * 1.7)
        (eggs, fishbone, carrots)[i % 3](w, d, face)
        if i % 2:
            grapes(w, d, face)
        else:
            sausages(w, d, face, 130)
        shelf(w, d, face, ROUND)
    for i, d in enumerate(BOTTLES):
        bottle(w, d, line(d, i * 2.0))
    for i, d in enumerate(FOOD):
        (melon, cake, jelly)[i % 3](w, d, line(d, i * 1.3))
    w.part = "wall"                                            # moulded panels, with a rib every so often
    rows = 26
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 134)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not ajar(d, 0.05):
                w.plate(d * (WALL + 12 * (a % 4 == 0) * -1), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.92, 10 + 22 * (a % 4 == 0), math.tau * math.cos(la) * WALL / n * 0.93), W.BLUE)
    w.part = "seal"                                            # the rubber round the gap
    for e in (-1, 1):
        pts = []
        for la in np.linspace(-1.05, 1.05, 60):
            pts.append(at(la, e * (0.05 + 0.13 * (1 + math.sin(la)) / 2 / max(0.3, math.cos(la)))) * (WALL - 20))
        w.rod(pts, 30, 40, 56, JADE, normal=lambda p: p, fill=0.94)
    w.part = "light"
    lamp = at(0.15, math.pi)
    if min(angle(lamp, s) for s in SHELVES) > 0.2:
        ball(w, lamp * (WALL - 74), 52, 40, W.BLUE)
    w.part = "drawer"                                          # the ground is the lid of the salad drawer: slats in rows
    for la in np.arange(-1.5, 1.51, 0.125):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 76)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.125) % 2)) / n)
            w.plate(d * (FLOOR - 5), d, W.unit(np.cross(AXIS, d)), (47, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if min(angle(d, f) for f in BOTTLES + FOOD) > 0.40]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(200) if not ajar(x, 0.15) and all(angle(x, s) > 0.3 for s in SHELVES)][:36]:
        w.sow(d * (WALL - 10), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(FOOD[10], 4.98, 610, 470, 560, 0),
    "melon": front(FOOD[0], 0.0, 650, 330, 570, -120),
    "eggs": front(SHELVES[0], 0.0, 1010, 330, 850, 90),
    "bottle": front(BOTTLES[2], 4.6, 680, 350, 650),
    "fish": front(SHELVES[1], 1.7, 980, 310, 870, 40),
    "jelly": front(FOOD[2], 2.6, 640, 330, 540),
}
PARTS = {"nucleus": "Windings", "cytoplasm": ("Pantry", "clumps"), "sky": "Fjord"}
FLORA = [
    {"species": "VeilLantern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.6},
    {"species": "Trumpet", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.2},
    {"species": "GhostBells", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Thistledown", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Mouse", "element": "Mass", "count": 4},
    {"species": "Tumbleweed", "element": "Time", "count": 4},
    {"species": "Raccoon", "element": "Charge", "count": 4},
    {"species": "Ant", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
