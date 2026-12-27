"""Five carousels, each a striped roof over two rings of galloping horses, set round the ball like tops.

Every horse is the same horse caught a little further on in its stride, and rides its own brass pole up and down on one long wave. The
roof is gores that dip in a scalloped edge, the deck is boards laid in rings, and strings of lamps run from top to top.
"""
import math

import numpy as np

import detail
import world as W

KEY = "carousel"
SEED = 461
NAME = "Carousel"
DESCRIPTION = "Five great carousels turn under striped roofs, with horses as tall as houses rising and falling on their poles. Join the gallop, weave the poles, and burst out under the scalloped edge."
ORIGIN = {
    "maker": "a herd that found it could run for ever if it ran in a ring",
    "today": "creatures wander or chase, and no herd keeps a shape for its own sake (ECOSYSTEM 41.3.3)",
    "needs": "a gait shared between neighbours, each a step behind the one in front",
}


def places():
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(5)):
        d = W.unit(d + 0.06 * rng.normal(size=3))
        a = W.unit(np.cross(d, rng.normal(size=3)))
        out.append((d, a, np.cross(d, a), (1.0, 0.90, 0.95)[k % 3]))
    return out


P = places()
DECK = 640.0


def horse(w, c, up, go, S, t, team, trim):
    """A galloping horse of solid blocks: barrel, chest, neck, head, mane, tail, saddle, and four legs of two bones."""
    x = np.cross(up, go)

    def at(f, h, s=0.0):
        return c + (go * f + up * h + x * s) * S

    def bone(p, q, wide, thick, tm):
        w.plate((p + q) / 2, x, q - p, (wide * S, thick * S, np.linalg.norm(q - p) * 0.96), tm)
    w.part = "horse"
    for s in (-1, 1):                                            # the barrel: two flanks, a back and a belly
        w.plate(at(-14, 0, s * 11), x, go, (30 * S, 6 * S, 30 * S), team)
        w.plate(at(17, 1, s * 11), x, go, (32 * S, 6 * S, 28 * S), team)
    w.plate(at(0, 16), up, go, (20 * S, 6 * S, 60 * S), team)
    w.plate(at(0, -15), up, go, (18 * S, 5 * S, 54 * S), team)
    w.plate(at(34, 2), go, up, (20 * S, 6 * S, 28 * S), team)
    w.plate(at(-32, 1), go, up, (20 * S, 6 * S, 28 * S), team)
    bone(at(30, 14), at(47, 42), 21, 13, team)
    bone(at(45, 41), at(70, 33), 15, 12, team)
    for s in (-1, 1):
        w.plate(at(44, 53, s * 4), x, up, (6 * S, 3 * S, 10 * S), trim)
    bone(at(17, 21), at(35, 50), 8, 7, trim)                     # mane
    for i in range(3):                                           # tail, streaming
        g = 0.5 * math.sin(t + i)
        bone(at(-34 - 15 * i, 12 + 5 * g - 3 * i), at(-48 - 15 * i, 11 + 5 * g - 5 * i), 10 - 2 * i, 6, trim)
    w.part = "saddle"
    w.plate(at(1, 21), up, go, (26 * S, 5 * S, 25 * S), trim)
    for s in (-1, 1):
        w.plate(at(1, 6, s * 15.5), x, up, (23 * S, 4 * S, 24 * S), trim)
    w.part = "leg"
    for f, s, ph in ((26, 8, 0.0), (26, -8, 0.7), (-25, 8, math.pi), (-25, -8, math.pi + 0.7)):
        a0 = 0.85 * math.sin(t + ph)
        front = f > 0
        knee = at(f + 25 * math.sin(a0), -13 - 25 * math.cos(a0), s)
        bend = a0 + (-0.9 if front else 0.8) * (0.55 + 0.45 * math.cos(t + ph))
        hoof = knee + (go * math.sin(bend) - up * math.cos(bend)) * 24 * S
        bone(at(f, -12, s), knee, 11, 8, team)
        bone(knee, hoof, 7, 6, team)
        w.plate(hoof - up * 3 * S, up, go, (9 * S, 5 * S, 11 * S), trim)


def ride(w, k, d, a, b, S):
    """One ride in one colour and white, as fairground canvas is, with horses in the next colour."""
    t0, t1, t2 = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3], W.TEAMS[(k + 2) % 3]
    R = 250 * S

    def pol(e, r, h):
        return d * (DECK + h * S) + (a * math.cos(e) + b * math.sin(e)) * r

    def ring(r, h, n, team, wide, thick=7, tilt=0.0, part="deck", skip=None):
        w.part = part
        m = max(8, round(math.tau * r / n))
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            tm = team(i, m) if callable(team) else team
            if tm is None:
                continue
            w.plate(pol(e, r, h), W.unit(d + o * tilt), np.cross(d, o), (wide, thick, math.tau * r / m * 0.93), tm)
    for j in range(7):                                           # the deck: boards in rings
        ring((70 + 30 * j) * S, 0, 52, t0 if j % 2 else W.BLUE, 26 * S)
    ring(R * 1.04, 0, 46, t0, 9, 20)
    w.part = "drum"                                              # the middle: mirrors and panels, hollow
    for q in range(5):
        m = 12
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            if q == 1 and i % 4 == 0:
                continue
            w.plate(pol(e, 50 * S, 24 + 42 * q), o, d, (50 * S * 2 * math.tan(math.pi / m) * 0.93, 7, 39 * S), W.BLUE if (i + q) % 2 else t0)
    w.part = "roof"                                              # the roof: striped gores, dipping to a scalloped edge
    m = 24
    prof = [(0.17, 330), (0.38, 286), (0.60, 256), (0.82, 236), (1.05, 224)]
    for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
        for i in range(m):
            e = math.tau * (i + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            t = b * math.cos(e) - a * math.sin(e)
            go = o * (r1 - r0) * R + d * (h1 - h0) * S
            w.plate(pol(e, (r0 + r1) / 2 * R, (h0 + h1) / 2), np.cross(t, go), go, ((r0 + r1) * R * math.tan(math.pi / m) * 0.93, 7, np.linalg.norm(go) * 0.95), t0 if i % 2 else W.BLUE)
    w.part = "edge"
    for i in range(m):
        e = math.tau * (i + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        for q, (wide, h) in enumerate(((0.94, 208), (0.70, 190), (0.38, 176))):
            w.plate(pol(e, R * 1.07, h), o, np.cross(d, o), (15 * S, 6, 2 * R * 1.07 * math.tan(math.pi / m) * wide), t0 if i % 2 else W.BLUE)
    w.part = "crown"
    for q in range(4):
        rr = (26, 34, 24, 10)[q] * S
        ring(rr, 344 + 20 * q, 22, t1, 16 * S, 7, (-0.6, 0.0, 0.7, 1.2)[q], "crown")
    w.rod([pol(0, 0, 420), pol(0, 0, 486)], 6, 6, 36, W.BLUE)
    for i in range(4):
        w.plate(pol(0, (12 + 15 * i) * S, 474 - 2 * i), b, a, (20 - 3 * i, 4, 15 * S), t1)
    for lane, (r, n) in enumerate(((112, 7), (194, 11))):        # the horses
        for i in range(n):
            e = math.tau * (i + 0.5 * lane) / n
            o = a * math.cos(e) + b * math.sin(e)
            go = b * math.cos(e) - a * math.sin(e)
            wave = 3 * e + 1.6 * lane
            c = pol(e, r * S, 98 + 26 * math.sin(wave))
            horse(w, c, d, go, 0.92 * S * (0.86 if lane == 0 else 1.0), 2.0 * wave, (t1, t2)[lane], W.BLUE)
            w.part = "pole"
            top = 330 - (330 - 224) * min(1, r / 262) ** 0.75 - 16
            w.rod([c + d * 27 * S, pol(e, r * S, top)], 6, 6, 40, W.BLUE)
            w.rod([pol(e, r * S, 7), c - d * 21 * S], 6, 6, 40, W.BLUE)
    w.part = "stand"                                             # what it stands on: a stem that flares to the ground
    for q in range(4):
        z0 = 462 + (DECK - 26 - 462) * q / 4
        rr = (104, 74, 62, 78)[q] * S
        m = 10
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            o = a * math.cos(e) + b * math.sin(e)
            if q == 1 and i % 5 == 0:
                continue
            w.plate(d * (z0 + 19) + o * rr, W.unit(o + d * (0.6, 0.25, -0.1, -0.5)[q]), d, (2 * rr * math.tan(math.pi / m) * 0.90, 8, 36), W.BLUE if q % 2 else t0)
    w.sow(pol(0.4, R * 1.09, 6), a, W.CLIMB)
    w.sow(pol(2.5, R * 1.09, 6), W.unit(a * math.cos(2.5) + b * math.sin(2.5)), W.LEDGE)
    w.sow(pol(1.2, 0.9 * R, 250), d, W.BASKET)


def ground(w):
    """The fairground: paving in fans round each stem, and lamps on strings between the roofs."""
    w.part = "paving"
    C = np.array([p[0] for p in P])
    for i, p in enumerate(W.fibonacci(820)):
        dots = C @ p
        k = int(np.argmax(dots))
        if dots[k] > math.cos(0.27):
            continue
        g = W.unit(C[k] - p * dots[k])
        ringn = int(math.acos(min(1, dots[k])) / 0.085)
        w.plate(p * 447, p, np.cross(p, g), (28, 5, 40), W.BLUE if ringn % 3 else W.TEAMS[k % 3])
        if i % 27 == 0:
            w.sow(p * 454, p, (W.BED, W.WATER)[i % 2])
    room = detail.Room(w)
    done = set()
    for k in range(5):
        for q in np.argsort(-(C @ C[k]))[1:4]:
            key = (min(k, int(q)), max(k, int(q)))
            if key in done:
                continue
            done.add(key)
            p0, p1 = P[k][0], P[q][0]
            g = math.acos(np.clip(p0 @ p1, -1, 1))
            side = W.unit(np.cross(p0, p1))
            n = round(g * 1000 / 46)
            for lane in (-1, 1):
                for i in range(1, n):
                    f = i / n
                    c = (p0 * math.sin((1 - f) * g) + p1 * math.sin(f * g)) / math.sin(g)
                    c = W.unit(c + side * lane * 0.10 * math.sin(math.pi * f))
                    r = 1080 - 150 * math.sin(math.pi * f)
                    if not room.free(c * r, 22, 4):
                        continue
                    go = W.unit(np.cross(side, c))
                    w.part = "string"
                    w.plate(c * r, c, go, (5, 5, 40), W.BLUE)
                    w.part = "lamp"
                    tm = W.TEAMS[(len(done) + (lane > 0)) % 3]          # a string of lamps in one colour
                    for z, ww in ((-13, 12), (-25, 18), (-37, 11)):
                        w.plate(c * (r + z), side, go, (10, ww, ww), tm)


def build(w):
    for k, p in enumerate(P):
        ride(w, k, *p)
    ground(w)


def by(k, e, r, h, e2, r2, h2, fov=88):
    d, a, b, S = P[k]
    q = lambda e, r, h: d * (DECK + h * S) + (a * math.cos(e) + b * math.sin(e)) * r * S
    return {"pos": q(e, r, h).tolist(), "target": q(e2, r2, h2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "beside": by(1, 0.3, 560, 170, 0.3, 0, 150, 72),
    "gallop": by(0, 0.62, 160, 130, 1.5, 175, 95, 92),
    "under": by(2, 1.0, 300, 60, 1.6, 0, 150, 92),
    "over": by(3, 2.0, 420, 420, 2.0, 0, 170, 84),
}
PARTS = {"nucleus": "Horses", "membrane": "Circusparade", "cytoplasm": ("Farriery", "layers"), "sky": "Bigwheel"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Marram", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.5},
    {"species": "RockJasmine", "element": "Time", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Fiddlehead", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.5},
    {"species": "Radiolarian", "element": "Space", "count": 3, "cap": 5, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 5), ("Ladybird", "Mass", 5), ("Silkmoth", "Space", 4), ("Hare", "Charge", 4))]
HIVES = []
