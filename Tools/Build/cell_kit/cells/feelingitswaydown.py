"""It has not decided where yet.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "feelingitswaydown"
SEED = 2790
NAME = "It Is Feeling Its Way Down"
DESCRIPTION = "You think that it comes down all in one go. It does not. It comes down in steps, about as long as a street, and it stops at the end of every one and has a think, and it sends out a bit this way and a bit that way, and you can hardly see it, because it is not bright yet. It is only looking. And everything underneath can feel it looking, and starts to reach up. The church puts up a hand. The tree puts up a hand. So does a man on a hill with a golf club, and he does not know that he has got it up. There is a gap still, and somebody is going to get there first. Then it all goes back up the way that it came, and that is the part that you see."
SUBJECT = "The stepped leader of a lightning strike, branching down from a cloud, upward streamers rising from tall things to meet it, before the return stroke."
ORIGIN = {
    "maker": "a cloud with far too much on its mind",
    "today": "four of them have got their hands up",
    "needs": "one of them to be the tallest",
}
SKY, BOLT, HANDS = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
GROUND = -690.0


def cloud(w):
    """The cloud: heaps on heaps, flat underneath, and lit from inside."""
    rng = np.random.default_rng(12)
    puffs = []
    for i in range(400):
        a = rng.uniform(0, math.tau)
        r = 760 * math.sqrt(rng.uniform(0.0, 1))
        size = rng.uniform(110, 205)
        p = np.array([math.cos(a) * r, 560 + rng.uniform(0, 270) * (1 - (r / 800) ** 2), math.sin(a) * r])
        if np.linalg.norm(p) + size > 1160 or np.linalg.norm(p) - size < 470 or any(np.linalg.norm(p - q) < 0.86 * max(size, s) for q, s in puffs):
            continue
        puffs.append((p, size))
    for n, (p, size) in enumerate(puffs):
        for q in W.fibonacci(int(size * size / 250)):
            c = p + q * size
            if c[1] < 520 or any(np.linalg.norm(c - o) < s - 6 for m, (o, s) in enumerate(puffs) if m != n):
                continue
            w.part = "cloud"
            w.plate(c, q, W.tangent_pair(q)[0], (46, 13, 46), W.BLUE if q[1] > 0.30 else SKY)


def walk(w, rng, p, d, long, wide, n, depth, out):
    """It goes a street at a time and has a think at the end of each."""
    for k in range(n):
        for _ in range(40):
            e = W.unit(d * 0.9 + rng.normal(size=3) * 0.50 - UP * 0.30)
            q = p + e * long
            if fits(q, 500, 1090) and q[1] > GROUND + 250 and np.linalg.norm((p + q) / 2) > 480:
                break
        else:
            return p
        m = max(1, round(long / 40))
        for j in range(m):
            c = p + (q - p) * (j + 0.5) / m
            o = W.unit(c - e * (c @ e))
            w.part = "main" if depth == 0 else "branch"
            w.plate(c, o, e, (wide, wide * 0.8, long / m - 2), BOLT if (j + k) % 5 else W.BLUE)
        w.part = "think"
        for g in W.fibonacci(8 if depth < 2 else 5):
            w.plate(q + g * wide * 0.95, g, W.tangent_pair(g)[0], (wide * 0.7, 8, wide * 0.7), BOLT)
        p = q
        if depth < 3 and k < n - 1 and rng.random() < (0.62 if depth == 0 else 0.40):
            side = W.unit(np.cross(e, rng.normal(size=3)))
            walk(w, rng, p, W.unit(d + side * 1.1), long * 0.82, wide * 0.62, max(2, n - k - 1), depth + 1, out)
    out.append(p)
    return p


def bolt(w):
    out = []
    for seed, start, d in ((7, (-330.0, 530, -420), (0.05, -1, -0.10)), (22, (470.0, 520, -330), (0.0, -1, -0.15)), (31, (120.0, 540, 560), (-0.1, -1, 0.1)), (5, (-620.0, 500, 180), (0.05, -1, 0.1))):
        walk(w, np.random.default_rng(seed), np.array(start), W.unit(d), 128.0, 31.0 if seed < 30 and seed != 5 else 22.0, 8, 0, out)
    return out


def hand(w, foot, tall, seed, wide=17):
    """Something reaching up."""
    rng = np.random.default_rng(seed)
    p = np.asarray(foot, float)
    d = UP
    for k in range(tall):
        e = W.unit(d + rng.normal(size=3) * 0.36)
        q = p + e * 58
        w.part = "hand"
        w.plate((p + q) / 2, W.unit(np.cross(e, [0.3, 0, 1])), e, (wide, wide, 55), HANDS)
        p = q
    for i in range(5):                                                       # fingers
        g = math.tau * i / 5
        e = W.unit(UP + 0.75 * np.array([math.cos(g), 0, math.sin(g)]))
        for k in range(2):
            w.part = "hand"
            w.plate(p + e * (22 + 30 * k), np.cross(e, UP), e, (9, 9, 28), HANDS)


def hill(w):
    """The hill, the church, the tree, and him."""
    for i in range(-14, 15):
        for j in range(-14, 15):
            x, z = 62.0 * i, 62.0 * j
            y = GROUND + 46 * math.sin(x / 210.0) * math.cos(z / 260.0)
            p = np.array([x, y, z])
            if math.hypot(x, z) < 860 and fits(p, 470, 1165):
                n = W.unit([-46 / 210 * math.cos(x / 210.0) * math.cos(z / 260.0), 1, 46 / 260 * math.sin(x / 210.0) * math.sin(z / 260.0)])
                w.part = "land"
                w.plate(p, n, [0, 0, 1], (57, 11, 57), W.BLUE if (i + j) % 2 else HANDS)
    b = np.array([-430.0, GROUND + 25, -330.0])                              # church
    for j in range(8):
        for i in range(-1, 2):
            for f, s in (([1, 0, 0], [0, 0, 1]), ([-1, 0, 0], [0, 0, 1]), ([0, 0, 1], [1, 0, 0]), ([0, 0, -1], [1, 0, 0])):
                f, s = np.array(f, float), np.array(s, float)
                w.part = "church"
                w.plate(b + f * 62 + s * 40 * i + UP * (24 + 34 * j), f, UP, (38, 13, 32), SKY if j == 5 and i == 0 else W.BLUE)
    for j in range(8):
        r = 58 * (1 - j / 8.5)
        for i in range(4):
            g = math.tau * (i + 0.5) / 4
            for e in (-1, 1) if j < 3 else (0,):
                d = np.array([math.cos(g), 0.35, math.sin(g)])
                s = np.array([-math.sin(g), 0, math.cos(g)])
                w.part = "church"
                w.plate(b + UP * (300 + 30 * j) + d * r * 0.8 + s * e * r * 0.35, d, UP - 0.2 * d, (max(12, r * (0.72 if j < 3 else 1.3)), 12, 28), SKY)
    for i in range(5):                                                       # its long back
        for j in range(4):
            for e in (-1, 1):
                w.part = "church"
                w.plate(b + np.array([88 + 44.0 * i, 24 + 36.0 * j, 56.0 * e]), [0, 0, e], UP, (41, 13, 33), W.BLUE if j < 3 else SKY)
        for e in (-1, 1):
            w.plate(b + np.array([88 + 44.0 * i, 172, 27.0 * e]), [0, 1, 0.9 * e], [1, 0, 0], (72, 12, 41), SKY)
    hand(w, b + UP * 566, 3, 3)
    t = np.array([430.0, GROUND + 20, -330.0])                               # tree
    w.part = "tree"
    T.limb(w, [t, t + UP * 90 + np.array([8.0, 0, 0]), t + UP * 190], 27, SKY, 28, lambda k: 1.2 - 0.5 * k)
    for n, (dx, dy, dz, r) in enumerate(((0, 270, 0, 96), (-86, 216, 14, 66), (84, 224, -14, 70), (8, 200, 74, 62))):
        c = t + np.array([dx, dy, dz], float)
        for q in W.fibonacci(int(r * r / 120)):
            w.part = "tree"
            w.plate(c + q * r, q, W.tangent_pair(q)[0], (29, 11, 29), SKY if q[1] < 0.4 else W.BLUE)
    hand(w, t + UP * 384, 4, 6)
    m = np.array([30.0, GROUND + 12, -560.0])                                # him, on the hill, with a club
    h = lambda a, b, c=0.0: m + np.array([a, b, c], float)
    w.part = "him"
    T.limb(w, [h(0, 92), h(4, 130), h(0, 172)], 31, SKY, 20)
    for q in W.fibonacci(22):
        w.plate(h(0, 222) + q * 30, q, W.tangent_pair(q)[0], (20, 10, 20), W.BLUE if q[1] < 0.3 else SKY)
    for e in (-1, 1):
        T.limb(w, [h(14 * e, 76), h(24 * e, 40), h(30 * e, 6)], 12, W.BLUE, 20)
        T.limb(w, [h(28 * e, 162), h(56, 190, -14 * e), h(74, 228)], 10, SKY, 20)
    for k in range(5):
        w.part = "club"
        w.plate(h(80 + 9 * k, 250 + 33 * k), [0, 0, 1], [0.26, 1, 0], (10, 10, 31), HANDS)
    hand(w, h(128, 420), 2, 8, 13)
    for k, (x, z) in enumerate(((-640, 260), (560, 330), (60, 620))):
        hand(w, [x, GROUND + 60, z], 4 + k, 20 + k)


def build(w):
    hill(w)
    bolt(w)
    cloud(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "hand", "club", "him", "think", "main", "branch", "church", "tree", "cloud", "land")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 40, -1172], [0, -20, 0], 118),
    "gap": eye([-120, -260, -1120], [-60, -300, -420], 90),
    "up": eye([260, -560, -860], [0, 260, 0], 110),
    "above": eye([700, 420, -820], [0, -100, 0], 108),
}
PARTS = {"nucleus": "Brassdiver", "membrane": "Steam", "cytoplasm": ("Snowflake", "layers"), "sky": "Blueprint"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
