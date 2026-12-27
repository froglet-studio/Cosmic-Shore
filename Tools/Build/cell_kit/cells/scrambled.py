"""Turning cubes: the puzzle with one right answer and more wrong ones than anybody could ever visit.

Every cube here is the same twenty-seven blocks (less the one in the middle, which is only a pivot) and has been turned by the rules alone, so
each really can be put right. One is solved. One has been stopped with a layer half way round, and another has been thrown at a wall.
"""
import itertools
import math

import numpy as np

import land
import world as W

KEY = "scrambled"
SEED = 1061
NAME = "Forty-Three Quintillion"
DESCRIPTION = "Eleven puzzle cubes hang about the core, one of them solved, the rest nearly. Fly through the gap of a layer that has stopped half way round, circle the one that has burst, and try to see how few turns it would take."
ORIGIN = {
    "maker": "a colony of twenty-six that can only move nine at a time",
    "today": "the members of a colony keep their places (/fauna-ladder)",
    "needs": "a body whose parts trade places and stay joined",
}
H = W.frame([0.31, 0.63, 0.71], [0.9, -0.4, 0.0])
G0 = 456.0
FACES = [np.array(v, float) for v in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
# six sides and three teams: opposite sides share a team, one of each pair ringed with a pale frame so that they still differ
SIDE = [(0, 0), (0, 1), (1, 0), (1, 1), (2, 0), (2, 1)]


def turn(axis, angle):
    c, s = math.cos(angle), math.sin(angle)
    x, y, z = axis
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s],
                     [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s],
                     [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])


def scramble(moves, seed):
    """The twenty-six blocks after so many quarter turns: (place, the way it is turned, which block it was)."""
    rng = np.random.default_rng(seed)
    B = [(np.array(p, float), np.eye(3), p) for p in itertools.product((-1, 0, 1), repeat=3) if any(p)]
    last = -1
    for _ in range(moves):
        ax = int(rng.integers(3))
        while ax == last:
            ax = int(rng.integers(3))
        last = ax
        side = int(rng.choice((-1, 1)))
        R = turn(np.eye(3)[ax], math.pi / 2 * int(rng.choice((-1, 1))))
        B = [(np.round(R @ p), np.round(R @ Q), o) if round(p[ax]) == side else (p, Q, o) for p, Q, o in B]
    return B


# direction, height, half size, how it is tipped, how many turns, what is happening to it
CUBES = [((1, 0.1, 0.1), 860, 150, 0, "still"), ((-1, 0.25, 0.1), 850, 140, 9, "layer"), ((0.05, 1, 0.2), 870, 148, 14, "layer"), ((0.1, -1, 0.1), 850, 140, 11, "burst"),
         ((0.2, 0.1, 1), 860, 145, 12, "two"), ((-0.2, 0.05, -1), 850, 140, 7, "layer"),
         ((0.75, 0.72, -0.62), 960, 62, 10, "still"), ((-0.7, -0.68, 0.70), 720, 58, 8, "layer"), ((0.72, -0.70, 0.68), 960, 66, 13, "two"), ((-0.72, 0.74, 0.66), 990, 60, 6, "still"), ((0.70, -0.72, -0.70), 740, 56, 9, "layer")]


def block(w, c, R, unit, turned, was, far=1.0):
    """One of the twenty-six: a sticker on each side that shows, on a pale frame, open behind."""
    h = unit / 2
    for f, n0 in enumerate(FACES):
        out = was @ n0 > 0.5
        n = R @ turned @ n0
        x0 = FACES[(f + 2) % 6]
        x = R @ turned @ x0
        y = np.cross(n, x)
        if out:
            team, ringed = SIDE[f]
            w.part = "sticker"
            if ringed:
                for i, j in ((-1, -1), (-1, 1), (1, -1), (1, 1)):    # the other of the pair is four small tiles
                    w.plate(c + n * h + (x * i + y * j) * unit * 0.205, n, x, (unit * 0.35, 5, unit * 0.35), W.TEAMS[team])
            else:
                w.plate(c + n * h, n, x, (unit * 0.76, 5, unit * 0.76), W.TEAMS[team])
            w.part = "frame"
            for i in (-1, 1):
                w.plate(c + n * (h - 1) + x * i * unit * 0.445, n, y, (unit * 0.07, 6, unit * 0.90), W.BLUE)
                w.plate(c + n * (h - 1) + y * i * unit * 0.445, n, x, (unit * 0.07, 6, unit * 0.78), W.BLUE)
        elif far > 1.02:
            w.part = "back"
            w.plate(c + n * h * 0.94, n, x, (unit * 0.72, 5, unit * 0.72), W.BLUE)


def cube(w, k):
    d0, r, half, moves, state = CUBES[k]
    d = W.unit(H @ np.array(d0, float))
    c = d * r
    ax = W.unit(W.unit(np.array([1, 1, 1.0])) + 0.5 * np.array([math.sin(k), math.cos(2 * k), math.sin(3 * k)]))
    Q = W.frame(d, W.tangent_pair(d)[0]) @ turn(ax, 0.62 + 0.9 * k)
    unit = 2 * half / 3
    B = scramble(moves, SEED + k)
    axis = k % 3
    spin = {"layer": {1: 0.62 + 0.2 * math.sin(k)}, "two": {1: 0.45, -1: -0.70}}.get(state, {})
    burst = state == "burst"
    for m, (p, T, o) in enumerate(B):
        R = Q
        place = p.copy()
        if round(p[axis]) in spin:                               # a layer stopped on its way, drawn a little off so there is air between
            R = Q @ turn(np.eye(3)[axis], spin[round(p[axis])])
            place[axis] *= 1.10
        far = 1.0
        if burst:
            far = 1.42 + 0.35 * ((m * 0.618) % 1.0)
            tilt = W.unit(np.array([math.sin(m), math.cos(1.7 * m), math.sin(2.3 * m + 1)]))
            place = place * far
            block(w, c + R @ place * unit, R @ turn(tilt, 0.55), unit * 0.96, T, np.array(o, float), far)
            continue
        block(w, c + R @ place * unit, R, unit, T, np.array(o, float), 1.05 if spin else 1.0)
    w.part = "pivot"                                             # the cross in the middle that everything turns on
    for n in FACES:
        w.rod([c + Q @ n * unit * 0.26, c + Q @ n * unit * (1.24 if not burst else 1.6)], unit * 0.17, unit * 0.17, unit * 0.45, W.BLUE, normal=Q @ np.roll(n, 1), fill=0.93)
    for n in FACES:
        w.plate(c + Q @ n * unit * 0.17, Q @ n, Q @ np.roll(n, 1), (unit * 0.30, 5, unit * 0.30), W.TEAMS[axis])


def arrows(w):
    """The way each one is about to be turned: an arrow bent round the layer."""
    for k, (d0, r, half, moves, state) in enumerate(CUBES[:6]):
        if state == "still":
            continue
        d = W.unit(H @ np.array(d0, float))
        c = d * r
        ax = W.unit(W.unit(np.array([1, 1, 1.0])) + 0.5 * np.array([math.sin(k), math.cos(2 * k), math.sin(3 * k)]))
        Q = W.frame(d, W.tangent_pair(d)[0]) @ turn(ax, 0.62 + 0.9 * k)
        e0 = np.eye(3)
        n, x, y = Q @ e0[k % 3], Q @ e0[(k + 1) % 3], Q @ e0[(k + 2) % 3]
        m = c + n * half * 0.72
        R = half * 1.72
        ring = [m + (x * math.cos(e) + y * math.sin(e)) * R for e in np.linspace(0.3, 2.1, 40)]
        team = W.TEAMS[(k + 1) % 3]
        w.part = "arrow"
        w.rod(np.array(ring), 19, 6, 27, team, normal=lambda q: n, fill=0.93)
        tip = np.array(ring[-1])
        go = W.unit(tip - ring[-2])
        s = np.cross(n, go)
        for i in range(4):
            w.plate(tip + go * (12 + 12.5 * i), n, s, (11.5, 6, 58 - 15 * i), team)


def floor(w):
    """The instructions, all over the ground: rows of little flat patterns, each three by three, every one a step on the way."""
    rng = np.random.default_rng(SEED)
    P = W.fibonacci(150) @ H.T
    for k, d in enumerate(P):
        a0, b0 = W.tangent_pair(d)
        t = math.pi / 4 * (k % 2)
        a, b = a0 * math.cos(t) + b0 * math.sin(t), -a0 * math.sin(t) + b0 * math.cos(t)
        done = 0.30 + 0.65 * (0.5 + 0.5 * d @ H[:, 0])           # nearer one side of the world, nearer to solved
        main = int(k * 0.618 * 3) % 3
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                m = d * (G0 - 4) + (a * i + b * j) * 20.5
                colour = W.TEAMS[main] if rng.random() < done or i == j == 0 else (W.TEAMS[(main + 1) % 3], W.TEAMS[(main + 2) % 3], W.BLUE)[int(rng.integers(3))]
                w.part = "tile"
                w.plate(m, d, a, (17.5, 7, 17.5), W.BLUE if (i + j + k) % 2 and colour != W.TEAMS[main] else colour)
        w.part = "tray"
        for z in (1, -1):
            w.plate(d * (G0 - 5) + a * z * 34, d, b, (5, 11, 73), W.BLUE)
            w.plate(d * (G0 - 5) + b * z * 34, d, a, (5, 11, 61), W.BLUE)
        if k % 4 == 0:
            w.sow(d * (G0 + 3), d, (W.BED, W.CLIMB, W.WATER)[(k // 4) % 3])
    for i, d in enumerate(W.fibonacci(170) @ H.T):               # loose blocks, on their way back
        r = 540 + 540 * ((i * 0.618) % 1.0)
        c = d * r
        if any(np.linalg.norm(c - W.unit(H @ np.array(q[0], float)) * q[1]) < q[2] * 2.1 + 40 for q in CUBES):
            continue
        R = turn(W.unit(np.array([math.sin(i), math.cos(3 * i), math.sin(2 * i + 1)])), 2.0 * i)
        w.part = "loose"
        for f, n in enumerate(FACES):
            w.plate(c + R @ n * 10.5, R @ n, R @ np.roll(n, 1), (17, 4, 17), W.TEAMS[(f // 2 + i) % 3] if f < 3 else W.BLUE)


def build(w):
    for k in range(len(CUBES)):
        cube(w, k)
    arrows(w)
    floor(w)
    land.first(w, "sticker", "frame", "back", "arrow", "pivot", "tile", "tray", "loose")


def by(k, x, y, z, fov=80):
    d = W.unit(H @ np.array(CUBES[k][0], float))
    a, b = W.tangent_pair(d)
    c = d * CUBES[k][1]
    return {"pos": (c + a * x + b * y + d * z).tolist(), "target": c.tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 58, "elevation": 34, "radius": 960, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "solved": by(0, 330, 260, 90),
    "layer": by(2, 320, -230, 120),
    "burst": by(3, 360, 210, 60, 88),
    "two": by(4, -300, 260, 80),
}
PARTS = {"nucleus": "Puzzlecube", "membrane": "Filings", "cytoplasm": ("Salt", "streams"), "sky": "Winterroom"}
FLORA = [
    {"species": "Clover", "element": "Mass", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.5},
    {"species": "Allium", "element": "Charge", "count": 4, "cap": 7, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Lotus", "element": "Space", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Beetle", "Mass", 7), ("Firefly", "Charge", 6), ("Dragonfly", "Time", 6), ("Hummingbird", "Space", 4))]
HIVES = []
