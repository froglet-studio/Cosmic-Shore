"""A gravitational lens: light from a galaxy far behind bent round something heavy in front, so that one galaxy is seen as four, and as a ring.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "ittakestwo"
SEED = 2644
NAME = "Everything in the Room Leaned a Little"
DESCRIPTION = "There is one of them, and you can see it five times. It is a long way behind. There is something very heavy in the way, and you would think that would be that. But the light went round. It went round by the left, and it went round by the right, and over the top, and all of them were sure that they had gone straight. So there it is, four times, in a cross, and if everybody stands exactly in line it is a ring. They all set out before there was anybody to see it."
ORIGIN = {
    "maker": "something very heavy, that happened to be standing in the way",
    "today": "for the next few million years, from just here",
    "needs": "a light a long way behind, and you, exactly in line",
}
LIGHT, FAR, NEAR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])
BACK = np.array([0.0, 0, 1070])


def spiral(w, c, face, size, dom, part, arms=2, n=20, thick=11):
    """A small galaxy: two arms and a bright middle."""
    face = W.unit(face)
    a, b = W.tangent_pair(face)
    for arm in range(arms):
        for i in range(n):
            t = (i + 1) / n
            f = math.tau * arm / arms + 4.3 * t ** 0.6
            o = a * math.cos(f) + b * math.sin(f)
            along = b * math.cos(f) - a * math.sin(f) + o * 0.55
            w.part = part
            w.plate(c + o * size * (0.18 + 0.82 * t), face, along, (size * (0.20 - 0.10 * t), thick, size * 0.17), dom if i % 4 else W.BLUE)
    for q in W.fibonacci(8):
        w.part = part
        w.plate(c + q * size * 0.11, q, W.tangent_pair(q)[0], (size * 0.11, thick, size * 0.11), W.BLUE)


def seen(w):
    """What you see: the one galaxy four times over, each stretched along the ring, and thin pieces of the ring itself between them."""
    for k in range(4):
        mid = math.pi / 4 + k * math.pi / 2 + 0.12 * math.sin(k * 2.1)
        half = (0.50, 0.36, 0.54, 0.33)[k]
        for row in range(7):
            r = 655 + 40 * (row - 3)
            n = int(2 * half * r / 46)
            for i in range(n):
                t = (i + 0.5) / n * 2 - 1
                if abs(row - 3) > 3.6 * math.sqrt(max(0, 1 - t * t)):
                    continue
                f = mid + half * t
                o = np.array([math.cos(f), math.sin(f), 0])
                w.part = "seen"
                w.plate(o * r + np.array([0, 0, -30.0 * (1 - t * t) * (1 - abs(row - 3) / 4)]), [0, 0, 1], [-o[1], o[0], 0], (36, 11, 42), LIGHT if row != 3 or i % 3 else W.BLUE)
    for r, dom, skip in ((520, W.BLUE, 4), (808, LIGHT, 3), (880, W.BLUE, 5)):
        n = int(math.tau * r / 40)
        for i in range(n):
            f = math.tau * i / n
            if (i // 6) % skip == 0:
                continue
            o = np.array([math.cos(f), math.sin(f), 0])
            w.part = "ring"
            w.plate(o * r, [0, 0, 1], [-o[1], o[0], 0], (22, 13, 36), dom)


def light(w):
    """How it got here: out from behind, round by every side at once, and all of it sure that it went straight."""
    for k in range(12):
        f = math.pi / 4 + k * math.tau / 12
        o = np.array([math.cos(f), math.sin(f), 0])
        pts = []
        for z in np.arange(1000, -1000, -52):
            s = 645 * (1 - (abs(z) / 1060) ** 1.35) + 50
            pts.append(o * s + np.array([0, 0, z]))
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            c = (p + q) / 2
            if not 470 < np.linalg.norm(c) < 1120 or i % 3 == 2 or abs(c[2]) < 60 or c[2] < 0:
                continue
            w.part = "light"
            w.plate(c, np.cross(q - p, np.cross(o, q - p)), q - p, (30 if k % 3 == 0 else 20, 17, 47), NEAR)


def neighbours(w):
    """The rest of the heavy crowd, standing round the middle, and further back the ones that got pulled into commas."""
    for i, d in enumerate(W.fibonacci(17)):
        c = d * np.array([1, 0.8, 0.55])
        c = W.unit(c) * (840 + 210 * ((i * 0.7549) % 1))
        if c[2] < -330 or abs(c[2]) < 120 and np.hypot(c[0], c[1]) < 900:
            continue
        size = 74 + 44 * ((i * 0.5698) % 1)
        face = W.fibonacci(17)[(i * 5) % 17]
        if i % 3:
            spiral(w, c, face, size, FAR if i % 2 else NEAR, "neighbours", 2, 11, 12)
        else:
            for q in W.fibonacci(22):
                w.part = "neighbours"
                w.plate(c + q * size * np.array([0.8, 0.5, 0.6]), q / np.array([0.8, 0.5, 0.6]), W.tangent_pair(q)[0], (size * 0.42, 12, size * 0.36), FAR)
    for i in range(34):
        f = i * W.GOLDEN
        r = 880 + 200 * ((i * 0.7549) % 1)
        o = np.array([math.cos(f), math.sin(f), 0])
        t = np.array([-o[1], o[0], 0])
        z = 190 * math.sin(i * 1.3) + 130
        for e in (-1, 0, 1):
            p = o * (r - 7 * e * e) + t * 36 * e + np.array([0, 0, z])
            if np.linalg.norm(p) < 1130:
                w.part = "commas"
                w.plate(p, [0, 0, 1], t - o * 0.36 * e, (17 - 6 * abs(e), 12, 36), FAR if i % 3 else W.BLUE)


def build(w):
    seen(w)
    spiral(w, BACK, [0.25, 0.3, 1], 112, FAR, "the one", 2, 16, 14)
    light(w)
    neighbours(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the one", "seen", "light", "ring", "neighbours", "commas")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([60, 60, -1150], [0, 0, 0], 100),
    "the way it came": eye([-1010, 420, -330], [0, 0, 180], 106),
    "from behind": eye([560, 520, 860], [0, 0, 60], 106),
    "along the ring": eye([330, 980, -360], [60, 260, 40], 104),
}
PARTS = {"nucleus": "Movealongplease", "membrane": "Observatory", "cytoplasm": ("Stargazing", "even"), "sky": "Eclipse"}
FLORA = [
    {"species": "Asterionella", "element": "Charge", "count": 2, "cap": 3, "sites": W.WATER, "scale": 0.6},
    {"species": "Mistletoe", "element": "Space", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Tern", "Space", 4), ("Firefly", "Time", 5), ("Moth", "Charge", 3), ("Penguin", "Mass", 2))]
HIVES = []
