"""One grand piano whose keyboard has no ends: it runs round the world and its lowest note is next to its highest.

A key goes down, a hammer goes up, a string rings, and nothing else in the world is needed. The strings are long where the notes are low, so
the iron frame that holds their far ends winds outward once round the axis as a shell does.
"""
import math

import numpy as np

import land
import world as W

KEY = "piano"
SEED = 787
NAME = "Eighty-Eight"
DESCRIPTION = "A grand piano whose keyboard runs right round the world, caught in the middle of a chord. Skim the keys, dive between the hammers, and follow the strings from the shortest to the longest."
ORIGIN = {
    "maker": "a colony of one form in every size, each answering to its own touch",
    "today": "every member of a colony here is the same size and does the same thing (ECOSYSTEM 41.3)",
    "needs": "members whose size is their voice",
}
B = W.frame([0.42, 0.55, 0.72], [0.8, -0.5, -0.1])
OCTAVES = 8
WHITE = 52                                                       # a real piano's, from A up to C, and with its 36 black ones 88
BLACK = (0, 2, 3, 5, 6)                                          # which white keys, counted from A, have a black one after them
R = 474.0
CHORD = {3, 10, 12, 21, 24, 26, 28, 37, 40, 42, 49}          # the white keys that are down


def at(f):
    """(outward, round) at a share f of the way round the keyboard"""
    a = math.tau * f
    return B[:, 0] * math.cos(a) + B[:, 1] * math.sin(a), -B[:, 0] * math.sin(a) + B[:, 1] * math.cos(a)


Z = B[:, 2]


def reach(f):
    """How far along the axis a string runs, from the top note's to the bottom one's."""
    return 190 + 330 * (1 - f) ** 1.5


def note(w, i, f, black):
    o, t = at(f)
    down = not black and i in CHORD or black and i % 11 == 5
    team = W.TEAMS[(i // 7) % 3]
    wide = math.tau * R / WHITE
    w.part = "key"
    if black:
        tilt = 0.10 if down else 0.0
        run = W.unit(Z + o * tilt)
        for s in range(2):
            w.plate(o * (R + 22 - (9 if down else 0)) + Z * (4 + 46 * s) + o * tilt * 23 * s, o, run, (wide * 0.5, 16, 43), team)
    else:
        tilt = 0.16 if down else 0.0
        run = W.unit(Z + o * tilt)
        for s in range(3):
            w.plate(o * (R - (15 if down else 0) + tilt * 48 * s) + Z * (-70 + 48 * s), W.unit(o - Z * tilt), run, (wide * 0.92, 11, 45), W.TEAMS[(i // 7 + 1) % 3] if down else W.BLUE)
        w.plate(o * (R - 16 - (13 if down else 0)) - Z * 96, Z, t, (22, 6, wide * 0.9), W.BLUE)
    # the hammer: a shank from its pivot to a felt head, which stands on the string when the key is down
    w.part = "hammer"
    pivot = o * 548 + Z * 176
    head = o * (650 if down else 604) + Z * (106 if down else 82)
    w.rod([pivot, head - W.unit(head - pivot) * 12], 6, 6, 40, team, normal=lambda _c: t)
    w.plate(head, t, o, (22, 13 if not black else 10, 30), W.TEAMS[(i // 7 + 1) % 3] if down else team)
    w.part = "string"
    far = reach(f)
    n = max(3, round((far - 60) / 62))
    zs = np.linspace(52, far, n + 1)
    for a, b in zip(zs[:-1], zs[1:]):
        m = (a + b) / 2
        shake = 9 * math.sin(math.pi * (m - 52) / (far - 52)) * math.sin(m / 21) if down else 0
        w.plate(o * (674 + shake) + Z * m, o, Z, (9 if not down else 13, 7, (b - a) * 0.93), W.TEAMS[(i // 7 + 1) % 3] if down else team)
    w.part = "pin"
    w.plate(o * 688 + Z * 36, o, Z, (8, 13, 8), team)
    if down:
        w.part = "ring"                                          # the note, leaving the string
        c = o * 760 + Z * (60 + far) / 2
        for j in range(3):
            r = 24 + 17 * j
            m = 8 + 2 * j
            for q in range(m):
                e = math.tau * (q + 0.5) / m
                u = t * math.cos(e) + Z * math.sin(e)
                w.plate(c + o * 46 * j + u * r, u, np.cross(o, u), (8, 5, 2 * r * math.tan(math.pi / m) * 0.92), W.TEAMS[(i // 7 + 1) % 3])


def frame(w):
    """The iron: a ring where the strings start, the long curve where they end, and the bars between."""
    n = 96
    for i in range(n):
        f = (i + 0.5) / n
        o, t = at(f)
        w.part = "iron"
        w.plate(o * 690 + Z * 14, Z, t, (30, 11, math.tau * 690 / n * 0.93), W.TEAMS[1])
        a, b = at(i / n)[0] * 684 + Z * (reach(i / n) + 24), at((i + 1) / n)[0] * 684 + Z * (reach((i + 1) / n) + 24)
        w.plate((a + b) / 2, np.cross(b - a, o), b - a, (36, 13, np.linalg.norm(b - a) * 0.92), W.TEAMS[1])
        w.part = "rail"
        w.plate(o * 536 + Z * 196, o, t, (26, 10, math.tau * 536 / n * 0.93), W.TEAMS[2])
        w.plate(o * 500 - Z * 124, W.unit(o - Z), t, (30, 9, math.tau * 500 / n * 0.93), W.TEAMS[0])
        if i % 12 == 0:
            w.sow(b + Z * 24, Z, W.BASKET)
    for i in range(OCTAVES):
        f = i / OCTAVES + 0.5 / WHITE
        o, t = at(f)
        w.part = "iron"
        w.rod([o * 712 + Z * 30, o * 712 + Z * (reach(f) + 12)], 15, 12, 60, W.TEAMS[1], normal=lambda _c: o)
    a, b = at(0.002)[0], None                                    # where the longest string stands beside the shortest
    w.rod([a * 684 + Z * (reach(1) + 50), a * 684 + Z * (reach(0) + 4)], 34, 13, 56, W.TEAMS[1], normal=lambda _c: a)
    w.part = "leg"
    for i in range(3):
        for z, r in ((-124, 482), (240, 668)):
            o, t = at(i / 3 + 0.1)
            foot = W.unit(o * 400 + Z * z * (1.0 if z < 0 else 1.3)) * 458
            if z > 0:
                w.rod([foot, o * r + Z * z], 26, 26, 54, W.TEAMS[0])


def case(w):
    """Below the strings the soundboard, ribbed; on the player's side the desk, with the score blown off it."""
    w.part = "board"
    for j in range(8):
        c = 0.40 + 0.155 * j
        m = round(math.tau * 452 * math.sin(c) / 54)
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = B[:, 0] * math.cos(e) + B[:, 1] * math.sin(e)
            d = Z * math.cos(c) + o * math.sin(c)
            if d @ Z * 455 > 118:
                w.plate(d * 450, d, np.cross(Z, d), (58, 7, math.tau * 452 * math.sin(c) / m * 0.92), W.TEAMS[2] if j % 3 == 0 else W.BLUE)
                if i % 9 == 0 and j % 2:
                    w.sow(d * 456, d, (W.BED, W.CLIMB)[i // 9 % 2])
    for j in range(8):
        c = math.pi - 0.16 - 0.145 * j
        m = max(5, round(math.tau * 452 * math.sin(c) / 58))
        for i in range(m):
            e = math.tau * (i + 0.5 * (j % 2)) / m
            o = B[:, 0] * math.cos(e) + B[:, 1] * math.sin(e)
            d = Z * math.cos(c) + o * math.sin(c)
            if d @ Z * 455 < -150:
                w.plate(d * 450, d, np.cross(Z, d), (54, 7, math.tau * 452 * math.sin(c) / m * 0.92), W.TEAMS[0] if j % 3 == 1 else W.BLUE)
                if i % 5 == 0:
                    w.sow(d * 456, d, (W.WATER, W.LEDGE)[j % 2])
    w.part = "score"                                             # sheets in the air, each with its five lines and some notes
    for k in range(11):
        e = 2.4 * k
        o = B[:, 0] * math.cos(e) + B[:, 1] * math.sin(e)
        d = W.unit(-Z * (1.1 - 0.075 * k) + o * (0.28 + 0.075 * k))
        c = d * (600 + 34 * k)
        n = W.unit(d + 0.8 * (o * math.sin(3 * k) + np.cross(d, o) * math.cos(2 * k)))
        x, y = W.tangent_pair(n)
        team = W.TEAMS[k % 3]
        for q in range(-3, 4):                                   # the sheet bends
            lift = 3.2 * q * q
            for s in (-1, 1):
                w.plate(c + x * q * 27 + n * lift + y * s * 40, W.unit(n - x * 0.23 * q), y, (25, 4, 76), W.BLUE)
            for l in range(4):
                w.plate(c + x * q * 27 + n * (lift + 8) + y * (l - 1.5) * 31, W.unit(n - x * 0.23 * q), x, (5, 4, 26), team)
            w.plate(c + x * q * 27 + n * (lift + 15) + y * (31 * ((5 * q + 3 * k) % 4) - 46), W.unit(n - x * 0.23 * q), W.unit(x + 0.4 * y), (10, 7, 15), W.TEAMS[(k + 1) % 3])


def build(w):
    for i in range(WHITE):
        note(w, i, (i + 0.5) / WHITE, False)
        if i % 7 in BLACK and i < WHITE - 1:
            note(w, i, (i + 1) / WHITE, True)
    frame(w)
    case(w)
    land.first(w, "hammer", "key", "pin", "string", "ring", "iron")


def by(f, r, z, g, tr, tz, fov=92):
    o, _t = at(f)
    p, _u = at(g)
    return {"pos": (o * r + Z * z).tolist(), "target": (p * tr + Z * tz).tolist(), "fov": fov, "up": o.tolist()}


SHOTS = {
    "whole": {"azimuth": 75, "elevation": 8, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 44},
    "keys": by(0.38, 640, -190, 0.45, 490, 10),
    "hammers": by(0.60, 590, 30, 0.72, 590, 120, 104),
    "strings": by(0.10, 900, 420, 0.20, 660, 160),
    "score": {"pos": (-Z * 980 + B[:, 0] * 260).tolist(), "target": (-Z * 350).tolist(), "fov": 88, "up": B[:, 1].tolist()},
}
PARTS = {"nucleus": "Pianos", "membrane": "Keys", "cytoplasm": ("Sonata", "streams"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "Calla", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.7},
    {"species": "Allium", "element": "Charge", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.7},
    {"species": "Clover", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hummingbird", "Charge", 5), ("Swallow", "Time", 6), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 5), ("Firefly", "Charge", 5), ("Jerboa", "Time", 4))]
HIVES = []
