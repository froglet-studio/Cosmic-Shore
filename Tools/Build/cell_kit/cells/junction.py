"""Grand Junction: four railways round one world, trains on all of them, and two great halls where the lines come together.

Track is two rails on sleepers, carried on trestles, each line at its own height so that none meets another. A hall is ribs of arched
glass, open at both ends and along the ridge, with platforms down the middle and a clock hung in the mouth.
"""
import math

import numpy as np

import detail
import world as W

KEY = "junction"
SEED = 463
NAME = "Grand Junction"
DESCRIPTION = "Four railways cross over one another right round the world, with a train on every one. Run beside the engine, fly the length of a station roof, and go in through the open end of a carriage."
ORIGIN = {
    "maker": "long colonies that always go the same way round, and wear a road where they go",
    "today": "a creature leaves no road behind it, and nothing follows a way because it is there (ECOSYSTEM 41.3.3)",
    "needs": "a trail that lasts, and is easier to follow than to leave",
}
F = W.frame([0.26, 0.88, 0.40], [0.94, -0.16, -0.30])


def line(axis, lat, wob, r):
    """A ring of track: round an axis, off its middle by lat, wandering by wob."""
    axis = W.unit(np.array(axis, float) @ F.T)
    u, v = W.tangent_pair(axis)

    def at(t):
        l = lat + wob * math.sin(3 * t)
        return W.unit((u * math.cos(t) + v * math.sin(t)) * math.cos(l) + axis * math.sin(l))
    return at, r


LINES = [line((0, 1, 0), 0.0, 0.0, 560), line((1, 0.15, 0), 0.10, 0.10, 660), line((0.1, 0.2, 1), -0.12, 0.10, 770), line((0.7, 0.55, 0.7), 0.05, 0.16, 900)]
HALLS = [0.9, 0.9 + math.pi]                                     # both on the lowest line


def here(n, t):
    at, r = LINES[n]
    d = at(t)
    go = W.unit(at(t + 0.004) - at(t - 0.004))
    return d, go, np.cross(d, go), r


def track(w):
    for n in range(4):
        r = LINES[n][1]
        team = W.TEAMS[(n + 2) % 3]
        m = round(math.tau * r / 30)
        for i in range(m):
            d, go, x, _ = here(n, math.tau * i / m)
            w.part = "sleeper"
            w.plate(d * (r - 7), d, x, (12, 6, 62), team)
        m = round(math.tau * r / 52)
        for i in range(m):
            d, go, x, _ = here(n, math.tau * (i + 0.5) / m)
            w.part = "rail"
            for s in (-1, 1):
                w.plate(d * r + x * s * 21, d, go, (6, 8, math.tau * r / m * 0.95), W.BLUE)
        m = round(math.tau * r / 112)
        for i in range(m):                                       # trestles: legs that splay, braced, down to whatever is below
            t = math.tau * (i + 0.5) / m
            d, go, x, _ = here(n, t)
            if any(abs((d @ here(q, s)[0]) - 1) < 0.0065 for q in range(n) for s in np.linspace(0, math.tau, 220)):
                continue
            if n == 0 and any(abs((t - h + math.pi) % math.tau - math.pi) < 0.34 for h in HALLS):
                continue
            w.part = "trestle"
            foot, top = 452, r - 15
            rows = max(1, round((top - foot) / 62))
            for q in range(rows):
                z0, z1 = foot + (top - foot) * q / rows, foot + (top - foot) * (q + 1) / rows
                s0, s1 = 20 + 0.16 * (top - z0), 20 + 0.16 * (top - z1)
                for s in (-1, 1):
                    p0, p1 = d * z0 + x * s * s0, d * z1 + x * s * s1
                    w.plate((p0 + p1) / 2, x, p1 - p0, (11, 9, np.linalg.norm(p1 - p0) * 0.94), W.TEAMS[n % 3])
                if q:
                    w.plate(d * z0, d, x, (9, 7, 2 * s0 - 14), W.TEAMS[n % 3])
            if i % 5 == 0:
                w.sow(d * (foot + 4) + x * 74, d, (W.BED, W.WATER)[i % 2])
            if i % 7 == 3:
                w.sow(d * (r - 14) + x * 40, x, W.CLIMB)


def car(w, n, t, kind, team, trim):
    """An engine, a tender, or a carriage that is open from end to end; long along the line, wheels on the rails."""
    d, go, x, r = here(n, t)
    c = d * (r + 12)
    if kind == "engine":
        w.part = "engine"
        m = 10
        for q in range(4):                                       # the boiler, hollow, with bright bands
            for i in range(m):
                e = math.tau * (i + 0.5) / m
                o = d * math.cos(e) + x * math.sin(e)
                w.plate(c + d * 40 + go * (62 - 31 * q) + o * 25, o, go, (15.4, 6, 29), team if q % 2 else trim)
        for i in range(6):                                       # smokebox door
            e = math.tau * (i + 0.5) / 6
            o = d * math.cos(e) + x * math.sin(e)
            w.plate(c + d * 40 + go * 80 + o * 14, go, np.cross(go, o), (20, 6, 15), W.BLUE)
        for z, R in ((78, 9), (94, 9), (109, 14)):               # chimney
            for i in range(6):
                e = math.tau * (i + 0.5) / 6
                o = go * math.cos(e) + x * math.sin(e)
                w.plate(c + d * z + go * 60 + o * R, o, d, (R * 1.08, 5, 15), trim)
        for s in (-1, 1):                                        # cab
            w.plate(c + d * 36 - go * 60 + x * s * 30, x, go, (38, 6, 40), team)
            w.plate(c + d * 78 - go * 76 + x * s * 30, x, d, (9, 6, 36), team)
            w.plate(c + d * 78 - go * 44 + x * s * 30, x, d, (9, 6, 36), team)
        w.plate(c + d * 100 - go * 60, d, go, (72, 7, 54), trim)
        w.plate(c + d * 6 + go * 98, W.unit(go + d * 0.7), x, (30, 6, 56), trim)
        wheels = [(-58, 17), (-18, 17), (22, 17), (64, 11)]
    else:
        w.part = "car"
        w.plate(c + d * 14, d, go, (50, 7, 118), trim)
        for s in (-1, 1):
            w.plate(c + d * 33 + x * s * 28, x, go, (28, 6, 118), team)
            for f in (-52, -17, 17, 52):                         # window posts
                w.plate(c + d * 62 + go * f + x * s * 28, x, d, (12, 6, 27), team)
            w.plate(c + d * 82 + x * s * 28, x, go, (11, 6, 118), W.BLUE)
            w.plate(c + d * 95 + x * s * 17, W.unit(d + x * s * 0.45), go, (30, 6, 122), trim)
        wheels = [(-42, 12), (-16, 12), (16, 12), (42, 12)]
    w.part = "wheel"
    for f, R in wheels:
        for s in (-1, 1):
            for i in range(6):
                e = math.tau * (i + 0.5) / 6
                o = d * math.cos(e) + go * math.sin(e)
                w.plate(c + d * (R - 8) + go * f + x * s * 21 + o * R * 0.60, x, np.cross(x, o), (R * 0.72, 5, R * 0.66), W.BLUE if i % 3 else trim)


def smoke(w, n, t, team):
    """Puffs over the track behind the chimney, each a wider ring than the last."""
    r = LINES[n][1]
    w.part = "smoke"
    for q in range(9):
        d, go, x, _ = here(n, t + (52 - 62 * q) / r)
        c = d * (r + 160 + 15 * q - 0.6 * q * q)
        R = 13 + 5 * q
        m = max(6, round(math.tau * R / 24))
        nn = W.unit(d * 0.6 + go * 0.8)
        u, v = W.tangent_pair(nn)
        if np.linalg.norm(c) + R > 1150:
            break
        for i in range(m):
            e = math.tau * (i + 0.5 * (q % 2)) / m
            o = u * math.cos(e) + v * math.sin(e)
            w.plate(c + o * R, W.unit(o + nn * 0.3), np.cross(nn, o), (13 + q, 8, math.tau * R / m * 0.88), team if q % 2 else W.BLUE)


TRAINS = [(0, 2.45, 6), (0, 5.55, 5), (1, 0.6, 7), (1, 3.8, 5), (2, 2.0, 7), (2, 5.0, 6), (3, 0.9, 8), (3, 3.9, 8)]


def trains(w):
    for k, (n, t, cars) in enumerate(TRAINS):
        r = LINES[n][1]
        team, trim = W.TEAMS[k % 3], W.TEAMS[(k + 1) % 3]
        car(w, n, t, "engine", team, trim)
        for q in range(cars):
            car(w, n, t - (166 + 132 * q) / r, "car", team, trim)
        smoke(w, n, t, trim)


def hall(w, h):
    """Ribs and glass over the lowest line, stepping up to a taller middle, with platforms, lamps and a clock."""
    r = LINES[0][1]
    span, bays = 200, 9
    d0, go0, _x, _ = here(0, h)
    team, trim = W.TEAMS[1 if h < 3 else 0], W.TEAMS[2]
    for q in range(bays + 1):
        t = h + (q - bays / 2) * 66 / r
        d, go, x, _ = here(0, t)
        lift = 1.0 + 0.16 * math.sin(math.pi * q / bays)
        m = 12

        def rib(e, k=1.0):
            return d * (r - 40 + 205 * lift * k * math.sin(e)) + x * span * k * math.cos(e)
        w.part = "rib"
        for i in range(m):
            e0, e1 = math.pi * i / m, math.pi * (i + 1) / m
            p0, p1 = rib(e0), rib(e1)
            w.plate((p0 + p1) / 2, np.cross(go, p1 - p0), p1 - p0, (15, 13, np.linalg.norm(p1 - p0) * 0.95), team)
        if q < bays:
            t = t + 33 / r
            d, go, x, _ = here(0, t)
            w.part = "glass"
            for i in range(m):
                if i in (5, 6) or (i + q) % 5 == 0:
                    continue                                     # the ridge is open, and some panes are out
                p0, p1 = rib(math.pi * i / m, 1.03), rib(math.pi * (i + 1) / m, 1.03)
                w.plate((p0 + p1) / 2, np.cross(go, p1 - p0), go, (np.linalg.norm(p1 - p0) * 0.90, 4, 44), W.BLUE if (i + q) % 2 else trim)
        w.part = "platform"
        for s in (-1, 1):
            for j in range(3):
                w.plate(d * (r + 6) + x * s * (62 + 34 * j), d, go, (31, 8, 61), trim if j == 0 else team)
            if q % 2:
                w.part = "lamp"
                w.rod([d * (r + 12) + x * s * 96, d * (r + 74) + x * s * 96], 6, 6, 32, W.BLUE)
                for i in range(6):
                    e = math.tau * i / 6
                    o = go * math.cos(e) + x * math.sin(e)
                    w.plate(d * (r + 86) + x * s * 96 + o * 11, o, d, (11, 5, 17), trim)
                w.part = "platform"
        if q % 4 == 1:
            w.sow(d * (r + 14) + x * 140, d, W.LEDGE)
            w.sow(d * (r + 230 * lift), d, W.BASKET)
    d, go, x, _ = here(0, h + (bays / 2 + 0.35) * 66 / r)        # the clock
    c = d * (r + 108)
    w.part = "clock"
    for i in range(12):
        e = math.tau * (i + 0.5) / 12
        o = d * math.cos(e) + x * math.sin(e)
        w.plate(c + o * 46, o, np.cross(go, o), (17, 7, 23), trim)
        g = math.tau * i / 12
        o = d * math.cos(g) + x * math.sin(g)
        w.plate(c + o * 32, go, o, (5, 5, 11), W.BLUE)
    for g, L in ((0.9, 24), (5.2, 17)):
        o = d * math.cos(g) + x * math.sin(g)
        w.plate(c + o * L / 2, go, o, (6, 6, L), team)


def ground(w):
    """Points and sidings: the ground is old track, laid every way, with grass between."""
    rng = np.random.default_rng(SEED)
    w.part = "siding"
    for k in range(17):
        ax = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(ax)
        off = rng.uniform(-0.5, 0.5)
        t0, L = rng.uniform(0, math.tau), rng.uniform(1.3, 2.6)
        n = round(L * 452 / 27)
        for i in range(n):
            t = t0 + L * i / n
            d = W.unit((u * math.cos(t) + v * math.sin(t)) * math.cos(off) + ax * math.sin(off))
            go = W.unit(np.cross(ax, d))
            x = np.cross(d, go)
            w.plate(d * 445, d, x, (11, 5, 50), W.TEAMS[k % 3])
            if i % 2 == 0:
                for s in (-1, 1):
                    w.plate(d * 452 + x * s * 16, d, go, (5, 5, 51), W.BLUE)


def build(w):
    trains(w)
    for h in HALLS:
        hall(w, h)
    track(w)
    ground(w)


def by(n, t, f, s, z, f2, z2, fov=88):
    d, go, x, r = here(n, t)
    return {"pos": (d * (r + z) + go * f + x * s).tolist(), "target": (d * (r + z2) + go * f2).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "engine": by(1, 0.6, 230, 190, 110, -60, 40, 84),
    "hall": by(0, 0.9, -240, 40, 120, 200, 70, 94),
    "beside": by(3, 3.9, -90, 210, 100, -190, 50),
    "over": by(2, 2.0, -200, -260, 280, 0, 0, 90),
}
PARTS = {"nucleus": "Windings", "membrane": "Veins", "cytoplasm": ("Ash", "streams"), "sky": "Starfield"}
FLORA = [
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.WATER, "scale": 0.5},
    {"species": "StarMoss", "element": "Space", "count": 5, "cap": 8, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "RockJasmine", "element": "Time", "count": 3, "cap": 5, "sites": W.LEDGE, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Swift", "Charge", 4), ("Hare", "Space", 4), ("Beetle", "Mass", 5))]
HIVES = []
