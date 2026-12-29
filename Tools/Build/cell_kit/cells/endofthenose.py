"""A cave with a face on the wall that was drawn in one line, without lifting the pen."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import eye, floor

KEY = "endofthenose"
SEED = 2311
NAME = "It Starts at the End of the Nose"
DESCRIPTION = "He said that he could do it in one line. They said, one line, what, all of it? He said yes. They said, with the eyes? He put down the point of the thing at the very end of the nose, and he began to go round. He did not go in and out. He did not go back. He only went round and round, like water going down a sink, and where there was some light on her he leaned on it, and where there was not he let it off. That is all that is up there. There are no eyes. It is only that the line gets thin, twice, and then remembers. If you put your own nose up against it then there is nobody. You have to come back out to the door, and then there she is, and she has seen you as well. The core is where he started. He said afterwards that the hard part was to stop."
ORIGIN = {
    "maker": "one line, and somebody saying that it could not be done",
    "today": "a face is only thick and thin in the right places",
    "needs": "one line that winds out from the core, thick and thin, round and round the cave, and makes the face of a woman when you stand at the door",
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


DOOR, WALL_R = 1060.0, 1040.0                                   # where you have to stand, and how far it is to the wall
PITCH, STEP = 0.056, 0.052


def soft(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def her(x, y):
    """How much light there is on her here, and what colour that is."""
    x, y = x / 1.25, y / 1.25
    light, team = 0.16, W.BLUE                                  # the room
    hair = math.hypot(x / 1.30, (y - 0.12) / 1.42)
    if hair < 1:
        light, team = 0.42 + 0.22 * math.sin(9 * math.atan2(x, y - 1.6) + 5 * y), RUBY
    face = math.hypot(x / 0.96, (y + 0.10) / (1.20 if y < 0 else 1.02))
    if face < 1:
        light, team = 0.92 - 0.34 * soft((x + 0.1) / 1.1) - 0.45 * soft((face - 0.78) / 0.22), GOLD
        light -= 0.25 * math.exp(-((abs(x) - 0.20) / 0.09) ** 2) * (0 < y < 0.42)
    elif abs(x) < 0.42 and -1.75 < y < -0.9:                    # her neck
        light, team = 0.50 - 0.3 * soft(x / 0.4), GOLD
    for e in (-1, 1):
        dx, dy = x - 0.50 * e, y - 0.32
        if abs(dy - 0.26 + 0.35 * dx * dx + 0.05 * e * dx) < 0.050 and abs(dx) < 0.32:
            light, team = 0.85, RUBY                            # a brow
        lid = 0.165 * (1 - (dx / 0.31) ** 2)
        if abs(dx) < 0.31 and -0.75 * lid < dy < lid:
            light, team = 0.90, W.BLUE
            r = math.hypot(dx + 0.02, dy - 0.01)
            if r < 0.125:
                light, team = (0.95, JADE) if r > 0.055 else (0.10, W.BLUE)
        elif abs(dx) < 0.36 and -0.9 * lid - 0.035 < dy < lid + 0.055:
            light, team = 0.14, RUBY                            # and here the line gets thin
    mx, my = x, y + 0.66
    top = 0.085 * (1 - (mx / 0.36) ** 2) * (1 - 0.45 * math.exp(-(mx / 0.07) ** 2))
    low = 0.125 * (1 - (mx / 0.36) ** 2)
    if abs(mx) < 0.36 and -low < my + 0.02 * math.cos(mx * 6) < top:
        light, team = (0.12 if abs(my + 0.02 * math.cos(mx * 6)) < 0.018 else 0.95), RUBY
    return light, team


def line_(w):
    """He only went round and round."""
    turn = np.linspace(0.05, 2.75, 400)
    out = WALL_R * np.sin(turn) / (DOOR + WALL_R * np.cos(turn))   # how far from the middle a place on the wall looks, from the door
    keep = np.maximum.accumulate(out) == out
    turn, out = turn[keep], out[keep]
    g = math.tau * 0.30 / PITCH
    w.part = "line"
    while True:
        r = PITCH * g / math.tau
        if r > 2.15:
            break
        g2 = g + STEP / r
        m = (g + g2) / 2
        r = PITCH * m / math.tau
        light, team = her(r * math.cos(m), r * math.sin(m))
        p, q, c = (at_wall(float(np.interp(PITCH * k / math.tau, out, turn)), k) for k in (g, g2, m))
        d = W.unit(c)
        if d @ Z < 0.80:
            next_ = at_wall(float(np.interp(r + PITCH, out, turn)), m)
            wide = np.linalg.norm(next_ - c) * (0.12 + 0.76 * min(1.0, max(0.0, light)))
            w.plate(c, d, W.unit(q - p), (wide, 8 + 0.12 * wide, np.linalg.norm(q - p) * 0.98), team)
        g = g2


def at_wall(a, g):
    return (-Z * math.cos(a) + (X * -math.cos(g) + UP * math.sin(g)) * math.sin(a)) * WALL_R


def start(w):
    """The point of the thing, at the very end of the nose."""
    w.part = "start"
    f = W.unit(Z + UP * 0.02)
    s = np.cross(UP, f)
    g = 1.2
    while True:
        r = 0.052 * g
        if r > 2.6:
            break
        step = 52 / (474 * max(0.10, math.sin(r)))
        d = W.unit(f * math.cos(r) + (s * math.cos(g) + UP * math.sin(g)) * math.sin(r))
        t = W.unit(np.cross(f, d))
        wide = 9 + 9 * (0.5 + 0.5 * d @ W.unit(UP - s))
        w.plate(d * 472, d, t, (wide, 12, 50), RUBY if g < 9 else JADE)
        g += step


def build(w):
    start(w)
    line_(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD if d @ Z > 0.62 else JADE if d @ X > 0 else RUBY)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "start", "line")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Windings", "membrane": "Stilldrawingit", "cytoplasm": ("Helix", "even"), "sky": "Askmein"}
FLORA = [
    {"species": "Tendril", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.4},
    {"species": "Orchid", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Ivy", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.7},
    {"species": "Spire", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [
    {"species": "Weaver", "element": "Mass", "count": 4},
    {"species": "Kitten", "element": "Time", "count": 4},
    {"species": "Moth", "element": "Charge", "count": 4},
    {"species": "Mouse", "element": "Space", "count": 4},
    {"species": "BarnOwl", "element": "Mass", "count": 3},
]
HIVES = []
