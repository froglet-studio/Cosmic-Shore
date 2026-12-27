"""The great organ: pipes in towers and flats, a few wide enough to fly up, over a ground that is all keys.

A pipe's length halves with every octave, so each front falls away in the one curve an organ always has. Every pipe has its foot, its
mouth and its lip. The ground is five manuals round the core with the sharps standing up in twos and threes.
"""
import math

import numpy as np

import detail
import world as W

KEY = "organ"
SEED = 349
NAME = "The Great Organ"
DESCRIPTION = "Fronts of pipes stand all round a ground of keys, longest in the middle and falling away by the same curve. The widest are open, so go in at the mouth and out at the top."
ORIGIN = {
    "maker": "tube worms, each building its own hollow tower to the length that hums with it",
    "today": "tubes grow as they are drawn, and no length suits one worm more than another (ECOSYSTEM 41.3.3)",
    "needs": "a tube that goes on growing until the current sounds in it",
}
FRONTS = [np.array(v, float) for v in ((0, 0.18, 1), (0.95, 0.05, 0.31), (0.59, -0.12, -0.81), (-0.59, 0.12, -0.81), (-0.95, -0.05, 0.31), (0.05, 1, -0.12), (-0.05, -1, 0.12))]
SPIN = W.frame([0.22, 0.91, 0.35], [1, 0.1, -0.3])


def pipe(w, d, foot, long, R, m, team, lip, face):
    """A tube standing along d from `foot`: `face` is where its mouth looks."""
    f = W.unit(face - d * (face @ d))
    s = np.cross(d, f)
    base = np.linalg.norm(foot)
    w.part = "foot"
    for k in range(m):                                           # the cone it stands on
        g = math.tau * k / m
        o = f * math.cos(g) + s * math.sin(g)
        run = d * 44 + o * R * 0.62
        w.plate(foot + d * 24 + o * R * 0.66, np.cross(s * math.cos(g) - f * math.sin(g), run), run, (math.tau * R * 0.62 / m * 0.86, 5, 46), lip)
    w.part = "pipe"
    n = max(2, round((long - 50) / 62))
    for r in range(n):
        h0, h1 = 50 + (long - 50) * r / n, 50 + (long - 50) * (r + 1) / n
        for k in range(m):
            g = math.tau * k / m
            o = f * math.cos(g) + s * math.sin(g)
            if r == 0 and (k == 0 or R > 50 and k in (1, m - 1)):
                continue                                         # the mouth
            w.plate(foot + d * (h0 + h1) / 2 + o * R, o, d, (2 * R * math.tan(math.pi / m) * 0.95, 6, (h1 - h0) * 0.97), team)
    w.part = "lip"
    top = 50 + (long - 50) / n
    w.plate(foot + d * (top + 7) + f * (R + 9), W.unit(f + 0.25 * d), s, (17, 6, R * 1.25), lip)
    w.plate(foot + d * 47 + f * (R + 7), d, s, (13, 6, R * 1.25), lip)
    for k in range(m):                                           # a bright rim where it speaks
        g = math.tau * k / m
        o = f * math.cos(g) + s * math.sin(g)
        w.plate(foot + d * (long + 7) + o * (R + 2), o, s * math.cos(g) - f * math.sin(g), (9, 8, 2 * R * math.tan(math.pi / m)), W.BLUE)
    return base


def fronts(w):
    for i, v in enumerate(FRONTS):
        d0 = SPIN @ W.unit(v)
        u, t = W.tangent_pair(d0)
        turn = 0.7 * i + 0.3
        a = u * math.cos(turn) + t * math.sin(turn)
        b = np.cross(d0, a)
        team, second = W.TEAMS[i % 3], W.TEAMS[(i + 1) % 3]
        for s in (-1, 1):
            for k in range(8):
                if k == 0 and s < 0:
                    continue
                # towers at the middle and the ends, flats between, set back in a shallow curve
                R = (62, 27, 25, 23, 38, 21, 19, 30)[k]
                x = (0, 108, 164, 216, 286, 354, 398, 454)[k]
                y = (0, -26, -44, -54, 6, -40, -48, 0)[k]
                long = (590, 440, 372, 314, 430, 262, 222, 300)[k]
                p = d0 * 480 + a * s * x + b * y                 # on the ball, each standing straight up from where it is
                d = W.unit(p)
                long = min(long, 1130 - 482 - R)
                pipe(w, d, d * 480, long, R, 8 if R > 34 else 6, team if k in (0, 4, 7) else second, W.TEAMS[(i + 2) % 3], b)
                if k in (2, 6):
                    w.sow(d * 462 + b * 60, d, (W.LEDGE, W.CLIMB)[k // 4])
            # trumpets, lying straight out over the player's head
        w.part = "trumpet"
        for k in range(-3, 4):
            if k == 0:
                continue
            root = d0 * (690 + 16 * abs(k)) + a * k * 86 + b * 52
            for r in range(5):
                h, R = 34 + 40 * r, 9 + 1.0 * r + 1.3 * r * r
                for q in range(6):
                    g = math.tau * q / 6
                    o = a * math.cos(g) + d0 * math.sin(g)
                    w.plate(root + b * h + o * R, W.unit(o - b * (0.06 + 0.10 * r)), b, (R * 1.02, 5, 36), W.TEAMS[(i + 2) % 3])
            w.rod([root + b * 20, d0 * 640 + a * k * 62 + b * 8], 5, 5, 50, W.BLUE)


def keys(w):
    """Manuals round the core, one above another like steps, seven whites to the octave and the sharps between."""
    axis = SPIN @ np.array([0.1, 1.0, 0.0])
    axis = W.unit(axis)
    u, v = W.tangent_pair(axis)
    rows = 11
    for r in range(rows):
        lat = -1.25 + 2.5 * r / (rows - 1)
        n = 7 * max(1, round(math.tau * math.cos(lat) * 440 / 31 / 7))
        for k in range(n):
            g = math.tau * k / n + 0.13 * r

            def at(q, off=0.0):
                e = g + math.tau * off / n
                return axis * math.sin(lat + q) + (u * math.cos(e) + v * math.sin(e)) * math.cos(lat + q)
            d = at(0.0)
            along = W.unit(at(0.05) - at(-0.05))
            down = (k * 7 + r * 5) % 19 == 0                     # a key held
            w.part = "white"
            w.plate(d * (466 if down else 471), W.unit(d + (0.16 if down else 0.0) * along), along, (math.tau * math.cos(lat) * 466 / n * 0.90, 8, 88), W.TEAMS[r % 3] if not down else W.BLUE)
            if k % 7 in (0, 1, 3, 4, 5):
                q = at(0.035, 0.5)
                w.part = "sharp"
                w.plate(q * 487, q, along, (13, 13, 58), W.BLUE)
            if (k + 4 * r) % 17 == 0:
                w.sow(at(0.118) * 470, d, (W.BED, W.WATER)[r % 2])


def notes(w):
    """What it is playing: long and short bars of sound rising in chords over each front."""
    rng = np.random.default_rng(SEED)
    room = detail.Room(w)
    w.part = "note"
    laid = 0
    for _ in range(2600):
        d = W.unit(rng.normal(size=3))
        r = rng.uniform(560, 1060)
        a, b = W.tangent_pair(d)
        g = rng.uniform(0, math.pi)
        a, b = a * math.cos(g) + b * math.sin(g), b * math.cos(g) - a * math.sin(g)
        c = d * r
        if not room.free(c, 70, 20):
            continue
        pick = int(rng.integers(3))
        for k in range(2 + pick % 2):                            # a beamed pair or three: heads, stems, beam
            q = c + a * (k - 0.5 * (1 + pick % 2)) * 44 - d * 30
            for m in range(6):
                e = math.tau * m / 6
                o = a * math.cos(e) * 1.25 + d * math.sin(e) * 0.85
                w.plate(q + o * 11, W.unit(o), np.cross(b, o), (11, 5, 12.5), W.TEAMS[pick])
            w.plate(q + a * 15 + d * 37, a, d, (6, 5, 62), W.TEAMS[pick])
        w.plate(c + a * 15 + d * 42, d, a, (8, 12, 44 * (1 + pick % 2) + 6), W.TEAMS[pick])
        room.see()
        w.part = "note"
        w.sow(c - d * 60, d, W.BASKET)
        laid += 1
        if laid == 26:
            break


def build(w):
    fronts(w)
    keys(w)
    notes(w)


def before(i, x, y, h, tx, ty, th, fov=86):
    d0 = SPIN @ W.unit(FRONTS[i])
    u, t = W.tangent_pair(d0)
    turn = 0.7 * i + 0.3
    a = u * math.cos(turn) + t * math.sin(turn)
    b = np.cross(d0, a)
    return {"pos": (d0 * h + a * x + b * y).tolist(), "target": (d0 * th + a * tx + b * ty).tolist(), "fov": fov, "up": d0.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "front": before(0, 60, 430, 660, 0, 0, 720),
    "keys": before(1, -260, 260, 560, 120, 0, 560, 92),
    "up": before(2, 0, 20, 560, 0, 0, 900, 96),
    "trumpets": before(3, 190, 230, 800, -60, 40, 690),
}
PARTS = {"nucleus": "Piedpiper", "membrane": "Weathercocks", "cytoplasm": ("Ring", "streams"), "sky": "Intothewind"}
FLORA = [
    {"species": "Fiddlehead", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.BED, "scale": 1.6},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 0.5},
    {"species": "Coral", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.1},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swift", "Charge", 5), ("Beetle", "Mass", 4), ("Silkmoth", "Time", 4), ("Dragonfly", "Space", 4), ("Copepod", "Space", 4))]
HIVES = []
