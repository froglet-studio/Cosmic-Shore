"""It listens, and if nobody says anything for a second, it says it.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "onlyifnobodyelse"
SEED = 2767
NAME = "It Only Says It If Nobody Else Does"
DESCRIPTION = "There is a flat tin box under the skin, just below the collar bone, about as big as a biscuit. A wire goes down from it inside a vein, and round the corner, and it is screwed into the wall of the heart. It does not do the beating. It listens. If the heart says now, then it says nothing, it is very polite. If the heart has stopped to think about something, it counts to one, and then it gives it a small tap. It goes on like that, day and night, for ten years, and he has forgotten that it is there. He plays bowls. You are not supposed to lean over an engine."
SUBJECT = "A pacemaker, a small box under the collar bone with a coiled wire screwed into the wall of the heart that gives it a tap when it misses a beat."
ORIGIN = {
    "maker": "somebody who picked up the wrong part out of the box",
    "today": "it has not had to say anything since Thursday",
    "needs": "a new battery in about ten years",
}
HEART, WIRE, TIN = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far
BOX = np.array([-540.0, 600.0, -350.0])
END = np.array([360.0, -560.0, -190.0])                                      # where it is screwed in


def heart(w):
    """The wall of it, in two sheets wound opposite ways, and it goes right round underneath you."""
    for sheet, r0, dom in ((0, 800, HEART), (1, 890, W.BLUE)):
        for s in range(46):
            for k in range(44):
                t = k / 43
                y = 300 - 1330 * t
                f = math.tau * s / 46 + (1.9 if sheet else -1.9) * t
                g = max(0.0, 1 - ((y + 330) / 720.0) ** 2)
                r = r0 * g ** 0.5
                p = np.array([math.cos(f) * r + 60 * t, y * 0.93, math.sin(f) * r * 0.92])
                if r < 90 or not fits(p, 470, 1150):
                    continue
                if p[2] < -120 and p[1] > -330 + 0.35 * abs(p[0]) - 60 * sheet:     # open in front
                    continue
                t2 = t + 0.01
                y2 = 300 - 1330 * t2
                f2 = math.tau * s / 46 + (1.9 if sheet else -1.9) * t2
                r2 = r0 * max(0.0, 1 - ((y2 + 330) / 720.0) ** 2) ** 0.5
                u = np.array([math.cos(f2) * r2 + 60 * t2, y2 * 0.93, math.sin(f2) * r2 * 0.92]) - p
                o = W.unit([math.cos(f) * g ** 0.5, (y + 330) / 720.0, math.sin(f) * g ** 0.5])
                w.part = "wall" if not sheet else "outer wall"
                w.plate(p, o, u, (max(16, math.tau * r / 46 * 0.62), 7 if not sheet else 13, 40), dom if k % 4 < 2 or sheet else W.BLUE)


def box(w):
    """The box, about as big as a biscuit."""
    f = W.unit([0.50, -0.10, -0.86])
    s = W.unit(np.cross(UP, f))
    v = np.cross(f, s)
    for i in range(-5, 6):
        for j in range(-4, 5):
            x, y = 56.0 * i, 56.0 * j
            if (abs(x) / 300) ** 3.2 + (abs(y) / 250) ** 3.2 > 1:
                continue
            for e in (-1, 1):
                p = BOX + s * x + v * y + f * 44 * e
                beat = {-4: 0, -3: 0, -2: 0, -1: 1, 0: -2, 1: 3, 2: -1, 3: 0, 4: 0}.get(i, 9)
                if fits(p, 450, 1160):
                    w.part = "tin"
                    w.plate(p, f * e, v, (51, 26, 51), WIRE if e > 0 and j == beat else W.BLUE if e > 0 and j == -4 else TIN)
    n = 40
    for i in range(n):
        g = math.tau * i / n
        c, d = math.cos(g), math.sin(g)
        k = (abs(c / 300) ** 3.2 + abs(d / 250) ** 3.2) ** (-1 / 3.2)
        p = BOX + s * c * k + v * d * k
        if fits(p, 450, 1165):
            w.part = "tin"
            w.plate(p, s * c + v * d, f, (44, 14, 58), W.BLUE)
    return BOX - v * 252 + s * 90, s, v


def road(start):
    """The way that the wire goes: down the vein, round the corner, and in."""
    way = [start, np.array([-770.0, 180, -480]), np.array([-820.0, -170, -120]), np.array([-560.0, -330, 420]), np.array([60.0, -240, 720]),
           np.array([620.0, -200, 390]), np.array([720.0, -330, -90]), END + np.array([50.0, 130, -70]), END]
    P = [2 * way[0] - way[1]] + way + [2 * way[-1] - way[-2]]
    pts = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        for k in range(24):
            t = k / 24
            pts.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return pts + [way[-1]]


def wire(w, start):
    pts = road(start)
    along, last = 0.0, None
    at = [0.0]
    for a, b in zip(pts, pts[1:]):
        at.append(at[-1] + np.linalg.norm(b - a))
    total = at[-1]
    n = int(total / 7.6)
    for k in range(n):
        s = total * k / n
        i = min(len(pts) - 2, int(np.searchsorted(at, s, side="right")) - 1)
        t = (s - at[i]) / max(1e-6, at[i + 1] - at[i])
        c = pts[i] + (pts[i + 1] - pts[i]) * t
        u = W.unit(pts[i + 1] - pts[i])
        a = W.unit(np.cross(u, [0.31, 0.9, 0.2]))
        b = np.cross(u, a)
        g = s / 8.4
        o = a * math.cos(g) + b * math.sin(g)
        p = c + o * 46
        if last is not None and fits(p, 455, 1155):
            q = p - last
            w.part = "wire"
            w.plate((p + last) / 2, o, q, (27, 21, max(12, np.linalg.norm(q) - 2)), WIRE)
        last = p
    return W.unit(pts[-1] - pts[-3])


def tap(w, d):
    """The screw on the end of it, and the tap that it gave."""
    a, b = W.tangent_pair(d)
    last = None
    for k in range(34):
        g = 0.62 * k
        p = END + d * (6 + 5.4 * k) + (a * math.cos(g) + b * math.sin(g)) * (46 - 0.9 * k)
        if last is not None and fits(p, 450, 1160):
            w.part = "screw"
            w.plate((p + last) / 2, d, p - last, (15, 15, np.linalg.norm(p - last) - 1), TIN)
        last = p
    n = W.unit(END)
    a, b = W.tangent_pair(n)
    for m in range(7):
        r = 120 + 74 * m
        k = int(math.tau * r / 44)
        for i in range(k):
            g = math.tau * i / k
            q = W.unit(n * 700 + (a * math.cos(g) + b * math.sin(g)) * r)
            p = q * (640 + 6 * m)
            u = W.unit(np.cross(q, a * math.cos(g) + b * math.sin(g)))
            if fits(p, 470, 1150) and p[1] < 60:
                w.part = "tap"
                w.plate(p, q, u, (24 - 2 * m, 10, math.tau * r / k - 7), TIN if m % 2 == 0 else W.BLUE)


def build(w):
    start, s, v = box(w)
    d = wire(w, start)
    tap(w, d)
    heart(w)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "screw", "tin", "wire", "tap", "wall", "outer wall")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-60, 200, -1160], [0, 0, 0], 114),
    "box": eye([-260, 560, -1060], [-560, 560, -300], 82),
    "screw": eye([260, -60, -1080], [330, -480, -160], 88),
    "wire": eye([-1000, 220, 420], [0, -160, 0], 108),
}
PARTS = {"nucleus": "Telephones", "membrane": "Tendrils", "cytoplasm": ("Immunity", "layers"), "sky": "Phonographs"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
