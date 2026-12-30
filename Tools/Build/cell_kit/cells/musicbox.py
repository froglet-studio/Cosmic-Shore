"""A music box opened up: three pinned drums turning against their combs, a dancer on each, and the tune drawn out into the air.

A drum is staves with pins set where a real tune puts them, one row to a note. The comb's teeth get shorter as the notes go up, and a tooth
a pin has caught is bent. From every tooth that has just let go, rings spread along the line of the sound.
"""
import math

import numpy as np

import detail
import setting
import world as W

KEY = "musicbox"
SEED = 509
NAME = "Music Box"
DESCRIPTION = "Three great drums turn against their combs and the tune hangs in the air. Skim the pins, slip between the teeth, fly through a drum from end to end, and circle the dancers on top."
ORIGIN = {
    "maker": "a colony that remembers one thing by where its spines are, and says it again each time it turns",
    "today": "a body's spines mean nothing to anything but itself (ECOSYSTEM 41.3.3)",
    "needs": "a pattern kept in a body, and something with a voice for it to pluck",
}
F = W.frame([0.22, 0.90, 0.38], [0.95, -0.12, -0.28])
SPOTS = [F @ np.array([math.cos(t), 0.10 * s, math.sin(t)]) for t, s in ((0.3, 1), (0.3 + math.tau / 3, -1), (0.3 + 2 * math.tau / 3, 1))]
SPOTS = [W.unit(d) for d in SPOTS]
LEN, RAD, UP = 560.0, 116.0, 640.0
NOTES = 16
# an old round: which of sixteen notes sounds on each of 32 beats, two hands
TUNE = [0, 4, 7, 12, 7, 4, 0, 4, 2, 5, 9, 14, 9, 5, 2, 5, 4, 7, 11, 15, 11, 7, 4, 7, 5, 9, 12, 14, 11, 7, 4, 2]


def fr(k):
    d = SPOTS[k]
    ax = W.unit(np.cross(d, F[:, 1]))                            # the drum lies along the way round
    return d, ax, np.cross(d, ax)


def drum(w, k):
    d, ax, x = fr(k)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    o = d * UP
    m = 16

    def at(s, e, r):
        return o + ax * s + (d * math.cos(e) + x * math.sin(e)) * r
    turn = 0.7 * k
    w.part = "drum"
    for q in range(NOTES // 2):
        s = -LEN / 2 + LEN * (q + 0.5) / (NOTES // 2)
        for i in range(m):
            e = math.tau * (i + 0.5) / m + turn
            if (i * 3 + q) % 13 == 0:
                continue                                         # a stave gone, to see the works through
            w.plate(at(s, e, RAD), d * math.cos(e) + x * math.sin(e), ax, (2 * RAD * math.tan(math.pi / m) * 0.94, 8, LEN / (NOTES // 2) * 0.95), A if q % 2 else W.BLUE)
    w.part = "pin"
    for beat, n in enumerate(TUNE):
        for hand, note in ((0, n), (1, (n + 7) % NOTES)):
            if hand and beat % 2:
                continue
            e = math.tau * (beat + 0.5) / len(TUNE) + turn
            s = -LEN / 2 + LEN * (note + 0.5) / NOTES
            v = d * math.cos(e) + x * math.sin(e)
            w.plate(at(s, e, RAD + 17), ax, v, (12, 12, 26), B if hand else C)
    w.part = "cheek"                                             # the ends: a toothed wheel, open in the middle
    for s in (-1, 1):
        for r, wide, n, tm in ((RAD + 8, 34, 18, B), (RAD - 32, 30, 14, C)):
            for i in range(n):
                e = math.tau * (i + 0.5) / n
                v = d * math.cos(e) + x * math.sin(e)
                w.plate(at(s * (LEN / 2 + 12), e, r), ax, np.cross(ax, v), (wide, 9, 2 * r * math.tan(math.pi / n) * 0.93), tm)
        for i in range(24):
            e = math.tau * i / 24
            w.plate(at(s * (LEN / 2 + 12), e, RAD + 36), ax, d * math.cos(e) + x * math.sin(e), (15, 10, 20), B)
    w.part = "comb"                                              # one tooth to a note, on a bar
    for n in range(NOTES):
        s = -LEN / 2 + LEN * (n + 0.5) / NOTES
        L = 178 - 5.6 * n
        hot = n in (TUNE[8], TUNE[9], TUNE[24], TUNE[17])
        for q in range(4):
            f = (q + 0.5) / 4
            lift = (26 * f * f if hot else 0)
            c = o + ax * s + x * (RAD + 34 + L * (1 - f)) + d * (4 + lift)
            w.plate(c, W.unit(d + x * (0.30 * f if hot else 0)), x, (LEN / NOTES * 0.66, 9 - q, L / 4 * 0.95), C if hot else B)
        w.part = "bar"
        for q in range(2):
            w.plate(o + ax * s + x * (RAD + 34 + L + 26) - d * (4 + 34 * q), x if q else d, ax, (46 if q == 0 else 34, 12, LEN / NOTES * 0.96), A)
        w.part = "comb"
    w.part = "note"                                              # rings going out from the teeth that have just let go
    for n in (TUNE[8], TUNE[9], TUNE[24], TUNE[17]):
        s = -LEN / 2 + LEN * (n + 0.5) / NOTES
        p0 = o + ax * s + x * (RAD + 60) + d * 40
        go = W.unit(d * 1.0 + x * 0.42 + ax * 0.0011 * s)
        a, b = W.tangent_pair(go)
        for q in range(6):
            r = 16 + 11 * q + (15 - n) * 0.8
            c = p0 + go * (40 + 52 * q)
            if np.linalg.norm(c) > 1120:
                break
            g = max(6, round(math.tau * r / 30))
            for i in range(g):
                e = math.tau * (i + 0.5 * (q % 2)) / g
                v = a * math.cos(e) + b * math.sin(e)
                w.plate(c + v * r, v, np.cross(go, v), (9, 6, math.tau * r / g * 0.90), C if q % 2 == 0 else W.BLUE)
    w.part = "leg"
    for s in (-1, 1):
        for t in (-1, 1):
            p0, p1 = o + ax * s * (LEN / 2 + 42) + x * t * 30 - d * 20, o + ax * s * (LEN / 2 + 26) + x * t * 96 - d * (UP - 470)
            w.rod([p0, p1], 20, 14, 40, A)
        w.plate(o + ax * s * (LEN / 2 + 40), ax, x, (64, 14, 76), A)
    w.sow(o + x * (RAD + 260) - d * 30, x, W.LEDGE)
    w.sow(o - x * (RAD + 44), -x, W.CLIMB)
    for s in (-1, 1):
        w.sow(W.unit(d + ax * s * 0.42 + x * 0.5) * 462, d, (W.BED, W.WATER)[s > 0])


def dancer(w, k):
    """One foot down, one leg back, arms up: skirt in three flounces, on a turning stand."""
    d = W.unit(SPOTS[k] * 0.12 + (F[:, 1] if k % 2 == 0 else -F[:, 1]) * (1.0 if k < 2 else 0.35) + (SPOTS[1] * -1.0 if k == 2 else 0))
    a, b = W.tangent_pair(d)
    A, B, C = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    w.part = "stand"

    def ring(h, r, m, wide, thick, team, tilt=0.0):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            v = a * math.cos(e) + b * math.sin(e)
            w.plate(d * h + v * r, W.unit(v * math.cos(tilt) + d * math.sin(tilt)), np.cross(d, v), (wide, thick, 2 * r * math.tan(math.pi / m) * 0.94), team)
    for q, (h, r) in enumerate(((462, 176), (486, 150), (510, 122))):
        ring(h, r, 22 - 3 * q, 26, 8, C if q % 2 else B)
        ring(h + 14, r - 15, 20 - 3 * q, 26, 7, W.BLUE, math.pi / 2)
    S = 1.35

    def at(f, h, s=0.0):
        return d * (526 + h * S) + (a * f + b * s) * S
    w.part = "leg"
    w.rod([at(0, 0), at(3, 74), at(0, 150)], 17, 15, 40, A)      # the standing leg, on its point
    w.rod([at(0, 150), at(-66, 176), at(-150, 236)], 17, 14, 40, A)
    w.plate(at(0, -4), d, a, (15, 12, 20), C)
    w.plate(at(-160, 243), b, W.unit(a * -1 + d * 0.6), (14, 12, 26), C)
    w.part = "skirt"
    for q, (h, r0, r1, dz, m) in enumerate(((168, 26, 96, -8, 18), (160, 34, 112, -24, 20), (150, 40, 104, -44, 18))):
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            v = a * math.cos(e) + b * math.sin(e)
            z1 = dz + 9 * math.cos(4 * e + q)
            for j in range(2):
                f0, f1 = j / 2, (j + 1) / 2
                p0, p1 = d * (526 + (h + z1 * f0) * S) + v * (r0 + (r1 - r0) * f0) * S, d * (526 + (h + z1 * f1) * S) + v * (r0 + (r1 - r0) * f1) * S
                rr = (r0 + (r1 - r0) * (f0 + f1) / 2) * S
                w.plate((p0 + p1) / 2, np.cross(np.cross(d, v), p1 - p0), p1 - p0, (2 * rr * math.tan(math.pi / m) * 0.92, 6, np.linalg.norm(p1 - p0) * 0.94), (B, W.BLUE, B)[q])
    w.part = "body"
    for q, (h, r) in enumerate(((178, 21), (200, 19), (222, 25))):
        for i in range(8):
            e = math.tau * (i + 0.5) / 8
            v = a * math.cos(e) + b * math.sin(e)
            w.plate(at(4, h) + v * r * S, v, d, (r * S * 0.80, 7, 28), A)
    w.rod([at(6, 236), at(8, 258)], 12, 12, 30, A)
    for p in W.fibonacci(26):
        w.plate(at(10, 280) + p * 21 * S, p, np.cross(p, a) + 1e-3, (15, 7, 15), A if p @ d < 0.35 else C)
    w.plate(at(4, 312), a, b, (20, 18, 20), C)
    w.part = "arm"
    for s in (-1, 1):
        w.rod([at(6, 230, 24 * s), at(18, 272, 66 * s), at(16, 330, 62 * s), at(10, 366, 20 * s)], 11, 10, 34, A)
    w.sow(d * 480 + a * 205, d, W.BED)
    w.sow(d * 480 - b * 205, d, W.WATER)
    w.sow(at(0, 200, 0), d, W.BASKET)


def ground(w):
    """The case they stand in: a marquetry of long lozenges, laid in stars round every foot."""
    room = detail.Room(w)
    w.part = "inlay"
    axis = F[:, 1]
    rows = 22
    for q in range(rows):
        l = -math.pi / 2 + math.pi * (q + 0.5) / rows
        m = max(5, round(math.cos(l) * 44))
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            c = (F[:, 0] * math.cos(e) + F[:, 2] * math.sin(e)) * math.cos(l) + axis * math.sin(l)
            if not room.free(c * 455, 14, 1):
                continue
            east = W.unit(np.cross(axis, c))
            north = np.cross(c, east)
            lean = 1 if (q // 2) % 2 else -1
            w.plate(c * 455, c, W.unit(north + east * lean * 0.55), (24, 6, 58), W.BLUE if q % 2 else W.TEAMS[(q // 2) % 3])


def strips(w):
    """The tunes themselves: long strips of card with the holes punched in them, unrolling through the air."""
    e = setting.Empty(w, W.unit(np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866])), 340)
    axis = W.unit(np.array([0.22, 0.90, 0.38]))
    way = lambda p: np.cross(axis, p) + 330 * axis * math.sin(p[0] / 240 + p[2] / 300)
    for k, L in enumerate(e.lines(17, way, 980, 118, 310)):
        w.part = "tune"
        up = lambda p, k=k: W.unit(W.unit(p) + axis * 0.9 * math.sin(p[1] / 170 + k))
        setting.punched(w, L, up, 118, W.TEAMS[k % 3], W.BLUE, k)


def build(w):
    for k in range(3):
        drum(w, k)
        dancer(w, k)
    strips(w)
    ground(w)


def shot(k, s, e, r, ts, te, tr, fov=88):
    d, ax, x = fr(k)
    q = lambda s, e, r: d * UP + ax * s + (d * math.cos(e) + x * math.sin(e)) * r
    return {"pos": q(s, e, r).tolist(), "target": q(ts, te, tr).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "comb": shot(0, -330, 0.95, 390, 40, 1.2, 130, 84),
    "through": shot(1, -230, 0, 0, 200, 0, 0, 104),
    "pins": shot(2, 240, 0.2, 190, -120, 0.9, 120, 92),
    "dancer": {"pos": (F[:, 1] * 760 + F[:, 0] * 470 + F[:, 2] * 120).tolist(), "target": (F[:, 1] * 740).tolist(), "fov": 72, "up": F[:, 1].tolist()},
}
PARTS = {"nucleus": "Waltz", "membrane": "Theatre", "cytoplasm": ("Ballgown", "streams"), "sky": "Notoverinthestalls"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 4, "cap": 7, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 4, "cap": 7, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 3, "cap": 5, "sites": W.CLIMB, "scale": 0.5},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Cicada", "Time", 5), ("Silkmoth", "Space", 4), ("Beetle", "Mass", 4), ("Swallow", "Charge", 5))]
HIVES = []
