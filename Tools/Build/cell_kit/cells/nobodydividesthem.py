"""Everybody who is standing in line behind somebody can sit down.
"""
import math

import numpy as np

import land
import room
import world as W

KEY = "nobodydividesthem"
SEED = 2833
NAME = "Cross Out Every Second One and Then Every Third"
DESCRIPTION = "They are all in a row, with their numbers on. We will begin with two. Two can stay. But then every second one after that has to sit down, four and six and eight, all the way along until you can't see them. Three can stay. Then every third one sits down, and some of them are sitting already. Four has gone. Five can stay. You go on like that, and there are fewer and fewer still on their feet, and they look a bit lonely. Nobody can be shared out by them, and they can't be shared out by anybody. You would think that they must stop. You would think there would be a last one, with nobody left standing after him. There isn't. A man in Egypt showed why in about four lines, and it has not needed mending in two thousand three hundred years. Sometimes there are two with only one between them, and nobody knows if that goes on for ever. They wave to each other."
SUBJECT = "The sieve of Eratosthenes, prime numbers, crossing out multiples, Euclid's proof of infinitely many primes, twin primes, composite numbers in a spiral"
ORIGIN = {
    "maker": "a man in Egypt with a very long row of numbers",
    "today": "nearly everybody has sat down",
    "needs": "somebody who can say if there is a last one",
}
SAT, STAND, PAIR = W.TEAMS
UP = np.array([0.0, 1.0, 0.0])


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
TILT = W.unit(np.array([0.08, 0.84, -0.53]))      # the ground is tipped up, so that you can see the back rows
A = W.unit(np.cross(TILT, X))
B = np.cross(TILT, A)
LAST = 430


def sieve(n):
    """Do it the way he said. Who made each of them sit down? Nought, if nobody has."""
    by = [0] * (n + 1)
    for p in range(2, n + 1):
        if by[p] == 0:
            for k in range(2 * p, n + 1, p):
                if by[k] == 0:
                    by[k] = p
    return by


def spot(k):
    """They stand in one row, and it goes round and round. A square number is always on the same line."""
    r = 470 + 640 * math.sqrt(k / LAST)
    turns = 5.0
    g = math.tau * turns * (math.sqrt(k / LAST))
    return A * r * math.cos(g) + B * r * math.sin(g), W.unit(A * math.cos(g) + B * math.sin(g))


def number(w, k, by, primes):
    c, out = spot(k)
    c = c + TILT * (-150 + 62 * math.cos(3.0 * math.sqrt(k / LAST) * 2))
    t = np.cross(TILT, out)
    f = W.unit(-Z - TILT * (-Z @ TILT))                                      # everybody is looking your way
    s = np.cross(TILT, f)
    if not fits(c, 470, 1140):
        return
    w.part = "tile"
    w.plate(c - TILT * 9, TILT, t, (34, 9, 34), W.BLUE if by[k] != 2 else SAT)
    if by[k]:                                                                # sitting down
        w.part = "sat"
        if by[k] > 2:
            w.plate(c + TILT * 12, f, TILT, (24, 20, 26), SAT)
            w.plate(c + TILT * 34, f, TILT, (15, 14, 14), W.BLUE if by[k] == 3 else SAT)
        return
    twin = k + 2 in primes or k - 2 in primes
    dom = PAIR if twin else STAND
    tall = 1.0
    w.part = "stand"
    for e in (-1, 1):
        w.plate(c + (TILT * 17 + s * 8 * e) * tall, f, TILT, (11, 12, 32), W.BLUE)
    for m in range(3):
        w.plate(c + TILT * (46 + 23 * m), f, TILT, (27 + 4 * m, 18, 21), dom)
    for q in W.fibonacci(10):
        w.plate(c + TILT * 126 + q * 15, q, W.tangent_pair(q)[0], (15, 8, 15), W.BLUE if q @ f > 0.4 else dom)
    lift = twin
    for e in (-1, 1):
        up = lift and (e > 0) == (k + 2 in primes)                           # they wave to each other
        w.plate(c + s * 26 * e + TILT * (110 if up else 78), f, TILT + s * 0.45 * e * (1 if up else -0.4), (9, 11, 46), dom)


def build(w):
    by = sieve(LAST)
    primes = {k for k in range(2, LAST + 1) if by[k] == 0}
    assert len(primes) == 82 and {11, 13, 419, 421} <= primes and 1 not in primes
    for k in sorted(primes) + [k for k in range(4, LAST + 1) if by[k]]:
        number(w, k, by, primes)
    for k in range(8, LAST * 2):                                             # the row they are in
        a, b = spot(k / 2)[0], spot(k / 2 + 0.25)[0]
        c = (a + b) / 2 + TILT * (-178 + 62 * math.cos(3.0 * math.sqrt(k / 2 / LAST) * 2))
        if fits(c, 470, 1140):
            w.part = "row"
            w.plate(c, TILT, b - a, (9, 9, min(30, 2.2 * np.linalg.norm(b - a))), STAND if k % 9 == 0 else W.BLUE)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "stand", "sat", "tile", "row")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([0, 330, -1120], [0, -20, 0], 118),
    "near": eye([60, -40, -1130], [40, -420, -560], 96),
    "above": eye([80, 1040, -520], [0, 0, 0], 112),
    "side": eye([-1080, 330, -200], [0, 0, 0], 108),
}
PARTS = {"nucleus": "Nestingdolls", "membrane": "Signals", "cytoplasm": ("Coin", "rings"), "sky": "Well"}
FLORA = [
    {"species": "Horsetail", "element": "Mass", "count": 2, "cap": 3, "sites": W.CLIMB, "scale": 0.35},
    {"species": "JoshuaTree", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": n} for s, e, n in (
    ("Moth", "Space", 3), ("Lantern", "Charge", 3), ("Kitten", "Mass", 2), ("Hare", "Time", 3))]
HIVES = []
