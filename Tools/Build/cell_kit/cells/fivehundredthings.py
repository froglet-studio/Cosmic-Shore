"""One small six-sided room of a liver, with the core for the vein down the middle: walls of cells like spokes, and three pipes at every corner.

Blood comes in at the corners and runs inward between the walls. Bile runs the other way, outward, inside the walls. A liver is a million of these.
"""
import math

import numpy as np

import land
import room
import setting
import world as W

KEY = "fivehundredthings"
SEED = 1907
NAME = "Leave It with Me"
DESCRIPTION = "Nobody writes songs about the liver. The heart does one thing, and look at the fuss. This does about five hundred. It keeps the sugar, it makes the heat, it takes the poison out, it remembers where the iron is, and if you cut half of it off it grows back and does not mention it. The core is the vein down the middle of one small six-sided room. The blood comes in at the corners, from three pipes, and runs down between the walls to you, and everything in it gets looked at on the way. Go out against the stream. Somebody was up late, and it was somebody's birthday, and there is quite a queue. It is fine. It is fine. Leave it with me."
ORIGIN = {
    "maker": "a million small rooms, all exactly as busy as this one",
    "today": "it is the morning after the works party",
    "needs": "a road in from every corner, between walls that are reading everything that goes past",
}
CELL, BLOOD, BILE = W.TEAMS
AX = W.unit([0.24, 0.52, 0.82])
S = W.unit(np.cross([0.0, 1.0, 0.0], AX))
T = np.cross(AX, S)
UP = np.array([0.0, 1.0, 0.0])
TALL = 330.0


def at(a, r, h=0.0):
    return (S * math.cos(a) + T * math.sin(a)) * r + AX * h


def ok(p, lo=450, hi=1128):
    return lo < np.linalg.norm(p) < hi


def side(a):
    """How far out the flat side of the room is, in the direction a."""
    return 905 * math.cos(math.pi / 6) / math.cos((a % (math.pi / 3)) - math.pi / 6)


def walls(w):
    """The spokes: walls of cells, one cell thick, wavering, forking in two further out so that the gaps stay the same width."""
    for k in range(18):
        a0 = math.tau * (k + 0.5) / 18
        for fork in (0, -1, 1):
            r0, r1 = (468, 700) if fork == 0 else (712, side(a0 + fork * 0.085) - 20)
            n = int((r1 - r0) / 74)
            for i in range(n):
                r = r0 + (r1 - r0) * (i + 0.5) / n
                a = a0 + fork * 0.085 * min(1.0, (r - 690) / 90 if fork else 0) + 0.035 * math.sin(r / 60 + k * 2.1)
                sl = 0.035 * r / 60 * math.cos(r / 60 + k * 2.1)
                g = W.unit(at(a, 1.0) + at(a + math.pi / 2, sl))
                for j in range(-4, 5):
                    h = j * 76.0 + (38 if i % 2 else 0) - 19
                    if (k * 5 + i * 3 + j * 7) % 13 == 0 or abs(h) > TALL:
                        continue
                    p = at(a, r, h)
                    if ok(p):
                        w.part = "cell"
                        two = (k + i * 2 + j) % 5 == 0
                        w.plate(p, np.cross(AX, g), g, (70, 17, (r1 - r0) / n * 0.92), W.BLUE if two else CELL)
                if i < n - 1:                                                # bile, in a thin channel along the top of the wall
                    for h in (-TALL - 34, TALL + 34):
                        p = at(a, r, h)
                        if ok(p):
                            w.part = "bile"
                            w.plate(p, AX, g, (26, 15, (r1 - r0) / n * 0.93), BILE)


def corners(w):
    """At each corner three pipes side by side, a wide one, a narrow one and the bile's; and thin walls of string between corners."""
    def pipe(c, r, colour, sides):
        for i in range(17):
            h = -640 + 80 * i
            for e in range(sides):
                f = math.tau * (e + 0.5 * (i % 2)) / sides
                d = S * math.cos(f) + T * math.sin(f)
                p = c + AX * h + d * r
                if ok(p, 470, 1165):
                    if abs(h) < TALL and float(d @ W.unit(-c)) > 0.45:
                        continue                                            # it opens towards the middle
                    w.part = "pipe"
                    w.plate(p, d, AX, (math.tau * r / sides * 0.90, 12, 73), W.BLUE if i % 5 == 2 else colour)
    for k in range(6):
        a = math.tau * k / 6
        pipe(at(a, 985), 78, BLOOD, 10)
        pipe(at(a + 0.155, 940), 36, CELL, 6)
        pipe(at(a - 0.155, 940), 42, BILE, 7)
        for i in range(8):
            t = 0.19 + 0.62 * (i + 0.5) / 8
            p0 = at(a, 905) * (1 - t) + at(a + math.pi / 3, 905) * t
            o = W.unit(at(a + math.pi / 6, 1.0))
            for j in range(-2, 3):
                p = p0 + AX * j * 150 + o * 10
                if ok(p):
                    w.part = "string"
                    w.plate(p, o, W.unit(np.cross(AX, o) + AX * (0.5 if (i + j) % 2 else -0.5)), (14, 9, 86), W.BLUE)


def blood(w):
    """Red cells coming in between the walls in single file, each a ring with a dip in it, and one big star-shaped cell that eats the old ones."""
    rng = np.random.default_rng(SEED)
    for k in range(18):
        a = math.tau * k / 18
        for i in range(8):
            r = 485 + 56 * i + rng.normal() * 9
            if r > side(a) - 40:
                continue
            h = rng.uniform(-260, 260)
            c = at(a + rng.normal() * 0.010, r, h)
            n = W.unit(at(a + math.pi / 2, 1.0) + rng.normal(size=3) * 0.25)
            u, v = W.tangent_pair(n)
            R = 23
            for e in range(6):
                f = math.tau * e / 6
                d = u * math.cos(f) + v * math.sin(f)
                if ok(c + d * R):
                    w.part = "blood"
                    w.plate(c + d * R, W.unit(n + d * 0.3), d, (21, 15, 22), BLOOD if i % 5 else W.BLUE)
    for k in range(9):
        a = math.tau * (2 * k + 1) / 18 + math.pi / 18
        c = at(a, 590 + 90 * (k % 3), 200 - 180 * (k % 3))
        for e in range(5):
            f = math.tau * e / 5
            d = W.unit(at(a, 1.0) * math.cos(f) + AX * math.sin(f))
            for q in range(3):
                p = c + d * (22 + 30 * q)
                if ok(p):
                    w.part = "eater"
                    w.plate(p, np.cross(d, at(a + math.pi / 2, 1.0)), d, (26 - 6 * q, 12, 28), BILE)


def build(w):
    blood(w)
    walls(w)
    corners(w)
    for i, d in enumerate(W.fibonacci(30)):
        w.sow(d * (430 if i % 2 else 960), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "blood", "eater", "cell", "bile", "pipe", "string")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye(AX * 1130 - UP * 40, UP * 0, 118),
    "corner": eye(at(0.45, 560, 900), at(0.05, 560, 0), 108),
    "between": eye(at(math.pi / 9 * 4, 890, 30), at(math.pi / 9 * 4, 0, 0), 104, AX),
    "side": eye(at(-1.35, 760, 800), UP * 0, 114),
}
PARTS = {"nucleus": "Thecoral", "membrane": "Bloodstream", "cytoplasm": ("Bloodstream", "even"), "sky": "Colony"}
FLORA = [
    {"species": "Hibiscus", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
    {"species": "Banksia", "element": "Time", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Camel", "Mass", 1), ("Tardigrade", "Time", 3), ("Phage", "Charge", 5), ("Midge", "Space", 5))]
HIVES = []
