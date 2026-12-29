"""A cave of still pools, one spilling into the next, each with a wall round it that the water built."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor, roll

KEY = "noparticularhurry"
SEED = 2293
NAME = "In No Particular Hurry"
DESCRIPTION = "The water has been told about waterfalls. It has heard that they are very exciting. It would sooner do it like this. It comes in at the top, and it fills up a pool, and when the pool is full it leans on the edge, and a little of it goes over. As it goes over it leaves some stone behind, about as much as you would get off a pencil. So the edge gets higher, and the pool gets deeper, and it waits, and it goes over again. It has built all of this. There are pools under pools under pools, and every one of them has a rim like the edge of a pie, and there is not a sound. A drop that came in at the roof when there were mammoths has got about half way down. It says that it has enjoyed it so far. The core is in the deepest one, and has gone a very good colour."
ORIGIN = {
    "maker": "water with a lot of stone in it, and time",
    "today": "if you go slowly enough you leave something behind",
    "needs": "scalloped rims round pools of every size, step below step, with rings of still water inside them",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
TEAM = {"J": JADE, "R": RUBY, "G": GOLD, "B": W.BLUE}
FLOOR = 440.0
UP = np.array([0.0, 1.0, 0.0])
X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
WALL = 1130.0


def at(la, lo):
    return UP * math.sin(la) + (X * math.cos(lo) + Z * math.sin(lo)) * math.cos(la)


def spot(front, x, y, r):
    """A place on the core's face: x to one side and y up, in radians, and the way out from there."""
    side = np.cross(UP, front)
    o = W.unit((front * math.cos(y) + UP * math.sin(y)) * math.cos(x) + side * math.sin(x))
    return o * r, o


def wall(w, team=lambda d: W.BLUE, hole=lambda d: False, rows=40, wide=118):
    w.part = "wall"
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / wide)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not hole(d):
                w.plate(d * (WALL + 12), d, W.unit(np.cross(UP, d)), (math.pi * WALL / rows * 0.92, 14, math.tau * math.cos(la) * WALL / n * 0.95), team(d))

FACE = W.unit(Z + UP * 0.06)


COLS, START = 40, -1.75


def pools():
    rng = np.random.default_rng(SEED)
    got = []
    for gap, tries in ((7.0, 120), (5.0, 300), (3.6, 900)):
        for _ in range(tries):
            p = (rng.uniform(0, COLS), rng.uniform(-1, 22))
            if all(math.hypot((p[0] - a + COLS / 2) % COLS - COLS / 2, p[1] - b) > (gap + g) / 2 for a, b, g in got):
                got.append((*p, gap))
    return got


def where(P, x, y):
    """Which pool this is in, and how far it is from its wall."""
    dx = (P[:, 0] - x + COLS / 2) % COLS - COLS / 2
    dy = P[:, 1] - y
    t = np.hypot(dx, dy) - P[:, 2] * 0.35
    a, b = np.argsort(t)[:2]
    return a, t[b] - t[a], math.atan2(-dy[a], -dx[a])


def rims(w):
    """Every one of them has a rim like the edge of a pie."""
    P = np.array(pools())
    for n, (px, py, gap) in enumerate(P):
        m, a0, _ = roll(px, py, COLS, START)
        deep = 40 * ((n * 7) % 4)
        team = (GOLD, RUBY)[n % 2]
        many = int(9 * gap)
        edge = []
        for k in range(many):                                   # walk out from the middle until next door is as near
            g = math.tau * k / many
            r = 0.4
            while r < 9 and where(P, px + r * math.cos(g), py + r * math.sin(g))[1] > 0.55 and where(P, px + r * math.cos(g), py + r * math.sin(g))[0] == n:
                r += 0.12
            edge.append(min(r, gap * 0.85))
        edge = np.array(edge)
        for _ in range(2):
            edge = np.minimum(edge, (np.roll(edge, 1) + 2 * edge + np.roll(edge, -1)) / 4 + 0.10)
        for f, part, tm, lift, tall in ((1.0, "rim", team, 0, 0.55), (0.80, "lip", W.BLUE, 26, 0.34), (0.56, "water", JADE, 52, 0.20), (0.32, "water", JADE, 52, 0.16)):
            if gap < 4 and f < 0.5:
                continue
            step = 1 if f > 0.7 else 2
            pts = []
            for k in range(0, many, step):
                g = math.tau * k / many
                r = edge[k] * f + (0.13 * abs(math.sin(k * math.pi / 3)) if f > 0.9 else 0)
                pts.append((px + r * math.cos(g), py + r * math.sin(g)))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                d, a, up = roll((x0 + x1) / 2, (y0 + y1) / 2, COLS, START)
                if d @ Z > 0.76 or a < 0.22:
                    continue
                s = np.cross(up, d)
                one = 1000 * math.sin(a) * math.tau / COLS
                g = W.unit(s * (x1 - x0) + up * (y1 - y0))
                w.part = part
                w.plate(d * (1000 + deep * 0.6 + lift), d, g, (0.26 * one if part != "water" else 0.15 * one, tall * one, 0.96 * math.hypot(x1 - x0, y1 - y0) * one), tm)


def deepest(w):
    """It has gone a very good colour."""
    w.part = "rings"
    f = W.unit(Z + UP * 0.12)
    s = np.cross(UP, f)
    for k, team in enumerate((JADE, W.BLUE, JADE, RUBY, JADE)):
        r = 0.30 + 0.27 * k
        many = int(math.tau * 474 * math.sin(r) / 58)
        for i in range(many):
            g = math.tau * i / many
            rr = r + 0.03 * math.sin(7 * g + k)
            d = W.unit(f * math.cos(rr) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(rr))
            w.plate(d * 474, d, W.unit(np.cross(f, d)), (28, 14, math.tau * 474 * math.sin(r) / many * 0.94), team)


def build(w):
    deepest(w)
    rims(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "rings", "rim", "lip", "water")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Meander", "membrane": "Shallibemother", "cytoplasm": ("Boat", "layers"), "sky": "Whatisitfor"}
FLORA = [
    {"species": "FallFern", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.75},
    {"species": "MossBeard", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 1.4},
    {"species": "TubeWorm", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Frogspawn", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [
    {"species": "Olm", "element": "Mass", "count": 3},
    {"species": "CaveFish", "element": "Time", "count": 4},
    {"species": "Isopod", "element": "Charge", "count": 2},
    {"species": "WhipSpider", "element": "Space", "count": 4},
    {"species": "Silverfish", "element": "Mass", "count": 3},
]
HIVES = []
