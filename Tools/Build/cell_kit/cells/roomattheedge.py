"""A cave tiled with eight-sided rooms that all think they are the same size."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import ball, eye, floor

KEY = "roomattheedge"
SEED = 2243
NAME = "There Is Always Room at the Edge"
DESCRIPTION = "They are all the same. Ask any of them. Every one of these rooms has eight sides, and eight neighbours, and exactly as much space as everybody else, and if you walk from one to the next you will not notice anything. It is only from here that they seem to get smaller. There are eight next to the first one. There are more than that next to those. By the time that you have gone past five or six doors there are so many that nobody could tell you, and there is still a further one, and there is always a room free in it. People set out for the edge. They write home. They say that it is very nice, and quite roomy, and that they can see the edge from the window, and that they will be there by Friday. The core was the first one in. It has never been able to see what all the fuss is about."
ORIGIN = {
    "maker": "one room with too many neighbours",
    "today": "near and far depend on who is walking",
    "needs": "eight-sided tiles in three colours that get smaller and smaller towards a bright rim and never get there",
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


RIM = 2.02                                                      # how far round from the back the edge is


def turn_over(z, a, b):
    """The other side of the wall between a and b, in a world where walls like these are straight."""
    # the circle through a and b that meets the edge of the world square on
    turn = a * b.conjugate() - b * a.conjugate()
    if abs(turn) < 1e-9:                                        # this one runs through the middle, and is straight for us as well
        return (a - b) / (a - b).conjugate() * z.conjugate()
    c = (a * (1 + abs(b) ** 2) - b * (1 + abs(a) ** 2)) / turn
    rr = abs(c) ** 2 - 1
    return c + rr / (z - c).conjugate()


def rooms():
    """Everybody has eight neighbours, and three rooms meet at a corner, so three colours will do."""
    p = 8
    r = math.sqrt(math.cos(math.pi / p + math.pi / 3) / math.cos(math.pi / p - math.pi / 3))
    first = [r * complex(math.cos(math.tau * (k + 0.5) / p), math.sin(math.tau * (k + 0.5) / p)) for k in range(p)]
    seen, todo, done = {(0, 0)}, [(0j, first, 0, (1, 2))], []
    while todo:
        c, V, team, beyond = todo.pop(0)
        done.append((c, V, team))
        for k in range(p):
            a, b = V[k], V[(k + 1) % p]
            c2 = turn_over(c, a, b)
            key = (round(c2.real, 4), round(c2.imag, 4))
            V2 = [turn_over(z, a, b) for z in V]
            if key in seen or max(abs(z - c2) for z in V2) < 0.030:
                continue
            seen.add(key)
            t2 = beyond[k % 2]
            other = 3 - team - t2
            todo.append((c2, V2, t2, (team, other) if k % 2 == 0 else (other, team)))
    return done


def back(z):
    """The whole of that world, laid on the back of the cave, with nothing squashed."""
    a = 2 * math.atan(abs(z) * math.tan(RIM / 2))
    g = math.atan2(z.imag, z.real)
    return W.unit(-Z * math.cos(a) + (X * math.cos(g) + UP * math.sin(g)) * math.sin(a))


def tiles(w):
    teams = (GOLD, JADE, RUBY)
    for c, V, t in rooms():
        big = max(abs(z - c) for z in V)
        m = back(c)
        for size, part, far, share in ((0.86, "room", 1030, 0.20), (0.50, "hall", 1070, 0.16)):
            if big < 0.07 and size < 0.8:
                continue
            for k in range(8):
                a, b = V[k], V[(k + 1) % 8]
                p, q = back(c + (a - c) * size), back(c + (b - c) * size)
                if p @ Z > 0.80:
                    continue
                n = 3 if big > 0.24 and size > 0.8 else 2 if big > 0.24 else 1
                for i in range(n):
                    u, v = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
                    d = W.unit(u + v)
                    long = np.linalg.norm(u - v) * far
                    deep = np.linalg.norm(back(a) - m) * far * share
                    w.part = part
                    w.plate(d * far, d, W.unit(v - u), (max(5, deep), max(5, deep * 0.6), long * 0.93), teams[t] if part == "room" else W.BLUE)
        if abs(c) < 0.01:                                       # the first room of all has a rose in the floor
            w.part = "lamp"
            for r, many, team in ((60, 8, JADE), (130, 16, GOLD), (200, 24, RUBY), (270, 32, JADE)):
                for i in range(many):
                    g = math.tau * i / many
                    o = X * math.cos(g) + UP * math.sin(g)
                    if r == 200 and i % 3 == 2:
                        continue
                    w.plate(-Z * (1060 - 0.12 * r) + o * r, Z, W.unit(o + np.cross(Z, o) * (0.6 if r == 200 else 0)), (math.tau * r / many * 0.72, 16, 56), team)
        elif big > 0.07:
            w.part = "lamp"
            r = np.linalg.norm(back(V[0]) - m) * 1000
            if m @ Z < 0.8 and m @ Z > -0.999:
                ball(w, m * 1040, 0.16 * r, m, teams[t], 0.12 * r + 5, 0.06 * r + 4)


def first(w):
    """It has never been able to see what all the fuss is about."""
    w.part = "first"
    for k in range(8):
        for n in range(-9, 10):
            y = 0.155 * n
            d = at(y, math.tau * k / 8)
            w.plate(d * 474, d, UP, (30, 16, 68), JADE)
    for y in (-0.62, 0.62):
        for i in range(48):
            d = at(y, math.tau * i / 48)
            w.plate(d * 484, d, np.cross(UP, d), (30, 16, 48), RUBY)


def build(w):
    first(w)
    tiles(w)
    w.part = "floor"
    floor(w, UP, FLOOR, lambda d: GOLD)
    for n, d in enumerate(W.fibonacci(60)):
        if d @ FACE < 0.0 and abs(d[1]) < 0.6:
            w.sow(d * (FLOOR + 4), d, (W.BED, W.CLIMB)[n % 2])
    for k in range(18):
        d = at((0.25, -0.25)[k % 2], math.tau * (k + 0.25) / 18)
        w.sow(d * 1085, -d, (W.WATER, W.LEDGE)[k % 2])
    Q.first(w, "first", "room", "lamp", "hall")
    room.open_starts(w)


SHOTS = {
    "whole": eye(Z * 1060 + UP * 20, UP * 20, UP, 118),
    "in": eye(X * 560 + Z * 480, X * 700 - Z * 900 + UP * 160, UP, 100),
    "back": eye(X * 520 + UP * 120 - Z * 260, -Z * 1000, UP, 100),
    "up": eye(Z * 700 - UP * 260, UP * 900 - Z * 300, UP, 110),
}
PARTS = {"nucleus": "Radiolarian", "membrane": "Honeycomb", "cytoplasm": ("Splinter", "layers"), "sky": "Abyss"}
FLORA = [
    {"species": "Orchid", "element": "Time", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Iris", "element": "Charge", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.4},
    {"species": "Protea", "element": "Mass", "count": 4, "cap": 7, "sites": W.LEDGE, "scale": 0.8},
    {"species": "Wisteria", "element": "Space", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.7},
]
FAUNA = [
    {"species": "Gecko", "element": "Mass", "count": 4},
    {"species": "Hobby", "element": "Time", "count": 4},
    {"species": "Flittermouse", "element": "Charge", "count": 4},
    {"species": "Swallow", "element": "Space", "count": 4},
    {"species": "Salamander", "element": "Mass", "count": 3},
]
HIVES = []
