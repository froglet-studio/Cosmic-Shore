"""One castle that has gone right round its hill: curtain walls in rings, a tower at every corner, gates with their teeth up.

Three rings of wall, each higher than the last, close on a keep at one end of the ball, and three more close on its twin at the other. A
bridge goes over the ditch between them. Every tower is hollow and every window is a real one.
"""
import math

import numpy as np

import land
import detail
import world as W

KEY = "castle"
SEED = 433
NAME = "Two Keeps"
DESCRIPTION = "Two castles share one round hill and a dry moat runs between them. Race the wall walks, shoot the gates, dive down a hollow tower, and look for the banner on each keep."
ORIGIN = {
    "maker": "two colonies too evenly matched, each adding a wall whenever the other did",
    "today": "a colony builds until its mass is spent and never answers a neighbour (ECOSYSTEM 41.3.3)",
    "needs": "a builder that measures what stands across the way",
}
F = W.frame([0.24, 0.86, 0.45], [0.94, -0.10, -0.32])
#        angle out from the pole, corners, foot, top of wall, top of towers, tower half width
RINGS = [(0.40, 6, 455, 720, 830, 40), (0.76, 9, 455, 625, 730, 40), (1.13, 12, 455, 565, 650, 38)]


def at(pole, lat, lon, r=1.0):
    ax = F[:, 1] * pole
    u, v = F[:, 0], F[:, 2]
    return (ax * math.cos(lat) + (u * math.cos(lon) + v * math.sin(lon)) * math.sin(lat)) * r


def tower(w, d, a, R, foot, top, team, trim, roof, n):
    """Courses of stone on a round plan, slits, a flared top with teeth, and on some a tall cap."""
    b = np.cross(d, a)
    m = 8
    rows = round((top - foot) / 48)
    w.part = "tower"
    for q in range(rows):
        z = foot + (top - foot) * (q + 0.5) / rows
        flare = 1.18 if q == rows - 1 else 1.10 if q == 0 else 1.0
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            if 0 < q < rows - 1 and (g + 3 * q + n) % 11 == 0:
                continue                                         # a window
            if q == 1 and g == 0:
                continue
            o = a * math.cos(e) + b * math.sin(e)
            w.plate(d * z + o * R * flare, o, d, (2 * R * flare * math.tan(math.pi / m) * 0.95, 8, (top - foot) / rows * 0.94), trim if q == rows - 1 else team)
    w.part = "teeth"
    for g in range(m):
        e = math.tau * (g + 0.5) / m
        o = a * math.cos(e) + b * math.sin(e)
        w.plate(d * (top + 11) + o * R * 1.20, o, d, (R * 0.50, 9, 18), team)
    if roof:
        w.part = "roof"
        H = R * 2.7
        for q, (r0, r1, mm) in enumerate(((1.42, 1.02, 8), (1.0, 0.62, 8), (0.60, 0.24, 5))):
            z0, z1 = top + 32 + H * q / 3, top + 32 + H * (q + 1) / 3
            for g in range(mm):
                e = math.tau * (g + 0.5) / mm
                o = a * math.cos(e) + b * math.sin(e)
                t = b * math.cos(e) - a * math.sin(e)
                go = d * (z1 - z0) + o * (r1 - r0) * R
                w.plate(d * (z0 + z1) / 2 + o * R * (r0 + r1) / 2, np.cross(t, go), go, ((r0 + r1) * R * math.tan(math.pi / mm) * 0.86, 7, np.linalg.norm(go) * 0.94), trim)
        w.part = "flag"
        w.rod([d * (top + 34 + H), d * (top + 34 + H + 62)], 5, 5, 34, W.BLUE)
        for q in range(4):
            w.plate(d * (top + H + 82 - q * 1.5) + a * (12 + 17 * q) + b * 5 * math.sin(1.5 * q), W.unit(b + a * 0.3 * math.cos(1.5 * q)), a, (24 - 4 * q, 4, 16), W.TEAMS[(n + 1) % 3])
    else:
        w.sow(d * (top + 4) + a * R * 1.32, a, W.CLIMB)
    if n % 3 == 0:
        w.sow(d * (foot + 4) + b * R * 1.7, d, W.BED)


def wall(w, pole, lat, l0, l1, foot, top, team, trim, gate):
    """Two faces of coursed stone with a walk between them; a gate is a pointed arch through both."""
    p0, p1 = at(pole, lat, l0), at(pole, lat, l1)
    g = math.acos(np.clip(p0 @ p1, -1, 1))
    side = W.unit(np.cross(p0, p1))
    f0 = 44 / 600 / g
    n = max(3, round((1 - 2 * f0) * g * 560 / 52))
    rows = round((top - foot) / 44)

    def on(f):
        return W.unit(p0 * math.sin((1 - f) * g) + p1 * math.sin(f * g))
    for j in range(n):
        f = f0 + (1 - 2 * f0) * (j + 0.5) / n
        d = on(f)
        along = W.unit(on(f + 0.01) - on(f - 0.01))
        x = np.cross(d, along)
        for q in range(rows):
            z = foot + (top - foot) * (q + 0.5) / rows
            L = (1 - 2 * f0) * g * z / n
            w.part = "wall"
            c = abs(f - 0.5) * g * z
            if gate and c - L * 0.6 < 63 and z < foot + 122:               # cut back to the gate's own frame
                a, b = max(63.0, c - L * 0.47), c + L * 0.47
                if z < foot + 122 and b - a > 9:
                    for s in (-1, 1):
                        w.plate(on(0.5 + math.copysign((a + b) / 2, f - 0.5) / (g * z)) * z + x * s * 13, x, along, ((top - foot) / rows * 0.94, 8, b - a), team)
                continue
            brick = 0.25 if q % 2 else -0.25
            for s in (-1, 1):
                w.plate(d * z + x * s * 13 + along * brick * 8, x, along, ((top - foot) / rows * 0.94, 8, L * 0.94), team)
        L = (1 - 2 * f0) * g * top / n
        w.part = "walk"
        w.plate(d * (top + 2), d, along, (40, 6, L * 0.94), trim)
        w.part = "teeth"
        for t in (-0.25, 0.25):
            w.plate(d * (top + 15) + along * t * L + x * (20 if pole > 0 else -20), x, along, (20, 8, L * 0.27), team)
    if gate:
        d = on(0.5)
        along = W.unit(on(0.51) - on(0.49))
        x = np.cross(d, along)
        w.part = "gate"
        for s in (-1, 1):
            for e0, e1 in ((0, 0.45), (0.45, 0.9), (0.9, 1.32)):
                q0 = d * (foot + 48 + 62 * math.sin(e0)) + along * s * (78 * math.cos(e0) - 22)
                q1 = d * (foot + 48 + 62 * math.sin(e1)) + along * s * (78 * math.cos(e1) - 22)
                w.plate((q0 + q1) / 2, W.unit(np.cross(x, q1 - q0)), q1 - q0, (58, 10, np.linalg.norm(q1 - q0) * 0.84), trim)
            w.plate(d * (foot + 22) + along * s * 56, along, d, (58, 10, 44), trim)
        for t in range(-2, 3):                                   # the teeth of the raised portcullis
            w.plate(d * (foot + 80 - 7 * abs(t)) + along * t * 14, x, d, (5, 5, 26), W.BLUE)
        w.sow(d * foot + x * 60 + along * 74, d, W.WATER)


def keep(w, pole, team, trim, n):
    """A square great tower with four turrets, floors open in the middle, and a hall of columns at its foot."""
    d, a, b = at(pole, 0.0, 0.0), F[:, 0], F[:, 2]
    S, foot, top = 88, 458, 905
    rows = 9
    w.part = "keep"
    for q in range(rows):
        z = foot + (top - foot) * (q + 0.5) / rows
        for o, t in ((a, b), (b, a), (-a, b), (-b, a)):
            for j in range(3):
                x = (j - 1) * S * 0.62
                if j == 1 and q in (0, 1, 3, 5, 7):
                    continue                                     # doors below, tall windows above
                w.plate(d * z + o * S + t * x, o, d, (S * 0.59, 9, (top - foot) / rows * 0.94), trim if q in (2, 8) else team)
        if q in (2, 4, 6):
            for g in range(8):
                e = math.tau * (g + 0.5) / 8
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (z + 26) + o * S * 0.72, d, o, (S * 0.50, 6, S * 0.40), W.BLUE if g % 2 else trim)
    for sx in (-1, 1):
        for sy in (-1, 1):
            o = (a * sx + b * sy) * S * 1.06
            for q in range(10):
                z = foot + (top + 60 - foot) * (q + 0.5) / 10
                for g in range(5):
                    e = math.tau * g / 5 + 0.3
                    r = a * math.cos(e) + b * math.sin(e)
                    w.plate(d * z + o + r * 19, r, d, (25, 7, 47), team if q % 5 != 4 else trim)
            for g in range(4):
                e = math.tau * g / 4 + 0.3
                r = a * math.cos(e) + b * math.sin(e)
                w.plate(d * (top + 92) + o + r * 13, W.unit(r + d * 0.45), W.unit(d - r * 0.45), (24, 6, 58), trim)
    w.part = "flag"
    w.rod([d * (top - 40), d * (top + 180)], 7, 7, 46, W.BLUE)
    for q in range(6):
        for h in range(2):
            c = d * (top + 160 - 28 * h) + a * (16 + 21 * q) + b * 9 * math.sin(1.2 * q)
            w.plate(c, W.unit(b - a * 0.5 * math.cos(1.2 * q)), a, (26, 4, 20), team if (q + h) % 2 else trim)
    w.sow(d * (top + 6) + a * S * 1.02, d, W.LEDGE)
    w.sow(d * (top + 6) - a * S * 1.02, d, W.BASKET)


def yards(w):
    """Cobbles in rings between the walls, streets left bare, and the moat with its bridges."""
    w.part = "yard"
    for pole in (1, -1):
        for j, lat in enumerate(np.arange(0.27, 1.42, 0.075)):
            if min(abs(lat - r[0]) for r in RINGS) < 0.05:
                continue
            n = round(math.tau * math.sin(lat) * 446 / 47)
            for k in range(n):
                lon = math.tau * (k + 0.5 * (j % 2)) / n
                d = at(pole, lat, lon)
                e = W.unit(at(pole, lat, lon + 0.01) - at(pole, lat, lon - 0.01))
                w.plate(d * 446, d, e, (27, 5, 41), W.BLUE if (k + j) % 5 == 0 else W.TEAMS[(2 if j % 2 else 0) if pole > 0 else (2 if j % 2 else 1)])
                if (7 * k + 3 * j) % 47 == 0:
                    w.sow(d * 453, d, (W.BED, W.WATER, W.LEDGE)[k % 3])
    w.part = "moat"
    for x in range(-2, 3):
        pts = [at(1, math.pi / 2 + 0.028 * x + 0.012 * math.sin(6 * t + x), t, 446) for t in np.linspace(0, math.tau, 130, endpoint=False)]
        w.rod(np.array(pts), 9, 4, 40, W.BLUE, normal=lambda c: c, closed=True)
    w.part = "bridge"
    for k in range(4):
        lon = math.tau * (k + 0.25) / 4
        for q in range(-8, 9):
            f = q / 8
            d = at(1, math.pi / 2 + 0.30 * f, lon)
            go = W.unit(at(1, math.pi / 2 + 0.30 * f + 0.01, lon) - at(1, math.pi / 2 + 0.30 * f - 0.01, lon))
            x = np.cross(d, go)
            z = 470 + 74 * math.cos(f * math.pi / 2)
            slope = W.unit(go - d * 0.55 * math.sin(f * math.pi / 2))
            w.plate(d * z, np.cross(slope, x), slope, (58, 7, 18), W.TEAMS[2])
            for s in (-1, 1):
                w.plate(d * (z + 14) + x * s * 32, x, slope, (17, 6, 17), W.TEAMS[q % 2])


def build(w):
    n = 0
    for pole, team, trim in ((1, W.TEAMS[0], W.TEAMS[2]), (-1, W.TEAMS[1], W.TEAMS[2])):
        keep(w, pole, team, trim, n)
        for r, (lat, m, foot, top, tall, R) in enumerate(RINGS):
            off = 0.35 * r + (0.4 if pole < 0 else 0)
            for k in range(m):
                l0, l1 = off + math.tau * k / m, off + math.tau * (k + 1) / m
                d = at(pole, lat, l0)
                out = at(pole, lat + 0.01, l0) - at(pole, lat - 0.01, l0)
                tower(w, d, W.unit(out), R, foot, tall + 26 * (k % 2), team, trim, (k + r) % 2 == 0, n)
                wall(w, pole, lat, l0, l1, foot, top, team, trim, k % 3 == r % 3)
                n += 1
    yards(w)
    # one team to a kind of thing, never handed out by turn, so each kind can be told from across the cell
    detail.paint(w, tower=W.TEAMS[0], wall=W.TEAMS[1], keep=W.TEAMS[1], yard=W.TEAMS[2], roof=W.TEAMS[2], gate=W.TEAMS[2], walk=W.TEAMS[2], teeth=W.TEAMS[2], bridge=W.TEAMS[2], flag=W.TEAMS[2])
    land.first(w, "gate")


def eye(pole, lat, lon, r, lat2, lon2, r2, fov=88):
    p = at(pole, lat, lon, r)
    return {"pos": p.tolist(), "target": at(pole, lat2, lon2, r2).tolist(), "fov": fov, "up": W.unit(p).tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "keep": eye(1, 0.62, 0.5, 860, 0.0, 0.0, 740),
    "yard": eye(1, 0.95, 1.2, 560, 0.80, 2.0, 600, 92),
    "bridge": eye(1, 1.60, 1.15, 640, 1.30, 1.57, 560),
    "over": eye(-1, 1.0, 2.0, 1040, 0.25, 2.0, 640, 90),
}
PARTS = {"nucleus": "PuzzleBall", "membrane": "Weathercocks", "cytoplasm": ("Joinery", "streams"), "sky": "Timeofitslife"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 8, "cap": 12, "sites": W.LEDGE, "scale": 1.3},
    {"species": "Marram", "element": "Time", "count": 7, "cap": 10, "sites": W.BED, "scale": 0.5},
    {"species": "Fiddlehead", "element": "Time", "count": 7, "cap": 10, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Cattail", "element": "Space", "count": 6, "cap": 9, "sites": W.WATER, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Swallow", "Time", 6), ("Swift", "Charge", 4), ("Crane", "Space", 3), ("Beetle", "Mass", 4), ("FrilledLizard", "Charge", 3))]
HIVES = []
