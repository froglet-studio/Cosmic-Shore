"""Observatories on the peaks: domes slit open to the sky, each with a great telescope you can fly down like a tunnel.

A dome is hoops of panels with one slot left out from its foot to over its crown, and the telescope leans out through the slot. What each
one is looking at hangs above it: a ringed world, a cluster, a spiral, drawn small, with its line of sight marked in rings.
"""
import math

import numpy as np

import detail
import land
import setting
import world as W

KEY = "observatory"
SEED = 449
NAME = "Observatories"
DESCRIPTION = "Eight domes stand open to the sky and a telescope as long as a street leans out of each. Fly down a barrel to the mirror, turn under the dome, and follow a line of sight to what it is watching."
ORIGIN = {
    "maker": "a creature with one eye far bigger than it needs, that sits on the high ground and only looks",
    "today": "creatures see what is near enough to eat or flee, and nothing looks up (ECOSYSTEM 41.3.3)",
    "needs": "something far off that is worth knowing about",
}


def sites():
    rng = np.random.default_rng(SEED)
    out = []
    for k, d in enumerate(W.fibonacci(8)):
        d = W.unit(d + 0.08 * rng.normal(size=3))
        a = W.unit(np.cross(d, rng.normal(size=3)))
        out.append((d, a, np.cross(d, a), (142, 112, 126)[k % 3], (0.50, 0.72, 0.36)[(k // 3 + k) % 3]))
    return out


SITES = sites()
FLOOR = 522.0


def dome(w, k, d, a, b, R):
    """The drum, the hoops, the slot (toward a), and two doors rolled back either side of it."""
    c = d * (FLOOR + 48)
    team, trim = W.TEAMS[k % 3], W.BLUE
    m = 18
    w.part = "drum"
    for q in range(2):
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            o = a * math.cos(e) + b * math.sin(e)
            if q == 0 and g % 6 == 2:
                continue
            w.plate(d * (FLOOR + 12 + 24 * q) + o * R * 1.06, o, d, (2 * R * 1.06 * math.tan(math.pi / m) * 0.94, 8, 22), trim if q else team)
    w.part = "dome"
    rows = 6
    for q in range(rows):
        t0, t1 = math.pi / 2 * q / rows, math.pi / 2 * (q + 1) / rows
        t = (t0 + t1) / 2
        ring = R * math.cos(t)
        mm = max(6, round(math.tau * ring / 36))
        for g in range(mm):
            e = math.tau * (g + 0.5) / mm
            o = a * math.cos(e) + b * math.sin(e)
            p = o * math.cos(t) + d * math.sin(t)
            if abs(p @ b) < 0.33 and p @ a > -0.30:
                continue                                         # the slot
            w.plate(c + p * R, p, W.unit(d * math.cos(t) - o * math.sin(t)), (2 * ring * math.tan(math.pi / mm) * 0.93, 7, R * (t1 - t0) * 0.95), team if (g + q) % 7 else W.BLUE)
    w.part = "door"
    for s in (-1, 1):
        for q in range(7):
            t = 0.10 + 1.72 * (q + 0.5) / 7
            p = a * math.cos(t) + d * math.sin(t)
            w.plate(c + p * R * 1.07 + b * s * 58, p, a * -math.sin(t) + d * math.cos(t), (19, 8, R * 1.07 * 1.72 / 7 * 0.93), trim)
    w.sow(d * (FLOOR + 4) + (b * 0.8 - a * 0.6) * R * 1.35, d, W.BED)
    return c


def scope(w, k, c, d, a, b, R, lean):
    """The telescope: a lattice barrel, tube at its foot, mirror in petals, and a small mirror held by four vanes at the top."""
    axis = W.unit(d * math.cos(lean) + a * math.sin(lean))
    u, v = b, np.cross(axis, b)
    team, trim = W.TEAMS[(k + 2) % 3], W.BLUE                    # a second colour, so the telescope stands out of its dome
    r, L = R * 0.31, R * 2.55
    foot = c - axis * R * 0.42
    w.part = "scope"
    m = 8
    rows = max(5, round(L / 50))
    for q in range(rows):
        solid = q < 2 or q == rows - 1 or q == rows // 2
        z0, z1 = L * q / rows, L * (q + 1) / rows
        for g in range(m):
            e = math.tau * (g + 0.5) / m
            o = u * math.cos(e) + v * math.sin(e)
            if solid:
                w.plate(foot + axis * (z0 + z1) / 2 + o * r, o, axis, (2 * r * math.tan(math.pi / m) * 0.94, 7, (z1 - z0) * 0.94), team if q != rows // 2 else trim)
            else:                                                # the open truss: struts that lean one way, then the other
                e0, e1 = math.tau * g / m, math.tau * (g + (1 if g % 2 == 0 else -1)) / m
                p0 = foot + axis * (z0 + 3) + (u * math.cos(e0) + v * math.sin(e0)) * r
                p1 = foot + axis * (z1 - 3) + (u * math.cos(e1) + v * math.sin(e1)) * r
                w.plate((p0 + p1) / 2 + o * 8 * (g % 2), o, p1 - p0, (8, 6, np.linalg.norm(p1 - p0) * 0.78), team)
    w.part = "mirror"
    for g in range(6):
        e = math.tau * (g + 0.5) / 6
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(foot - axis * 5 + o * r * 0.62, W.unit(axis - o * 0.22), np.cross(axis, o), (r * 0.44, 5, r * 0.44), W.BLUE)
    w.part = "fork"
    for s in (-1, 1):
        w.rod([d * (FLOOR + 6) + b * s * (r + 21) - a * 6, c + b * s * (r + 19) + axis * 6], 20, 11, 40, trim)
    end = foot + axis * L
    for g in range(4):
        e = math.tau * g / 4 + 0.4
        o = u * math.cos(e) + v * math.sin(e)
        w.plate(end - axis * 10 + o * r * 0.62, np.cross(axis, o), o, (12, 4, r * 0.62), W.BLUE)
    return end, axis


def seen(w, k, end, axis, a, b):
    """What it looks at, and the line of sight to it in rings that grow."""
    u, v = b, np.cross(axis, b)
    n0 = np.linalg.norm(end)
    reach = 0.0
    while np.linalg.norm(end + axis * (reach + 12)) < 1060:
        reach += 12
    c = end + axis * reach
    team, other = W.TEAMS[(k + 2) % 3], W.BLUE                   # what a telescope looks at wears its colour
    w.part = "sight"
    for i in range(1, 5):
        f = i / 5
        p = end + axis * reach * f
        R = 34 + 6 * i
        m = 10
        if reach * 0.2 < 24:
            break
        for g in range(m):
            e = math.tau * (g + 0.5 * (i % 2)) / m
            o = u * math.cos(e) + v * math.sin(e)
            w.plate(p + o * R, o, u * -math.sin(e) + v * math.cos(e), (9, 5, math.tau * R / m * 0.66), W.BLUE)
    w.part = "sky"
    kind = k % 3
    if kind == 0:                                                # a ringed world
        for q in range(-2, 3):
            t = q * math.pi / 5.4
            m = max(5, round(math.tau * 40 * math.cos(t) / 25))
            for g in range(m):
                e = math.tau * (g + 0.5 * (q % 2)) / m
                o = (u * math.cos(e) + v * math.sin(e)) * math.cos(t) + axis * math.sin(t)
                w.plate(c + o * 40, o, u * -math.sin(e) + v * math.cos(e), (22, 6, math.tau * 40 * math.cos(t) / m * 0.93), team if q % 2 else other)
        x, y = W.unit(u + axis * 0.5), W.unit(np.cross(W.unit(u + axis * 0.5), v + axis * 0.2))
        y = W.unit(np.cross(np.cross(x, v + axis * 0.3), x))
        for R, tm in ((64, other), (78, team), (91, W.BLUE)):
            m = round(math.tau * R / 27)
            for g in range(m):
                e = math.tau * g / m
                o = x * math.cos(e) + y * math.sin(e)
                w.plate(c + o * R, np.cross(x, y), x * -math.sin(e) + y * math.cos(e), (11, 4, math.tau * R / m * 0.92), tm)
    elif kind == 1:                                              # a spiral of two arms
        for arm in range(2):
            pts = []
            for q in range(26):
                e = 0.27 * q + math.pi * arm
                R = 10 + 3.4 * q
                pts.append(c + (u * math.cos(e) + v * math.sin(e)) * R + axis * 3 * math.sin(q))
            for lane in (-1, 0, 1):
                L = np.array(pts)
                mid = L - c
                w.rod(c + mid * (1 + 0.16 * lane * np.minimum(1, np.linalg.norm(mid, axis=1) / 60))[:, None], 7, 5, 24, (team, W.BLUE, other)[lane + 1], normal=lambda q: axis)
    else:                                                        # a cluster: bright points, thickest in the middle
        rng = np.random.default_rng(SEED + k)
        for q in range(70):
            o = W.unit(rng.normal(size=3))
            p = c + o * 92 * rng.random() ** 0.8
            if np.linalg.norm(p) < 1160:
                w.plate(p, o, W.tangent_pair(o)[0], (10, 8, 13), (team, other, W.BLUE)[q % 3])


def peaks(w):
    """The mountain under each dome in level terraces, and the saddles between them in long lines."""
    V, _f = land.ball()
    C = np.array([s[0] for s in SITES])
    ang = np.arccos(np.clip(V @ C.T, -1, 1)).min(1)
    rough = land.noise(SEED, 7.0)(V)
    H = 72 * np.exp(-(ang / 0.27) ** 2.6) + 9 * rough * np.minimum(1, ang / 0.3)
    w.part = "ground"
    for j in range(13):
        level = -5 + 6.0 * j
        for run in land.lines(H, level):
            if land.span(run) < 0.16:
                continue
            P, G, L = land.even(run, max(5, round(land.span(run) * 460 / 46)))
            for i, (c, g, l) in enumerate(zip(P, G, L)):
                r = 448 + max(0, level)
                w.plate(c * r, W.unit(c + 0.35 * np.cross(c, g) * (1 if j % 2 else -1)), g, (23, 6, l * r * 0.93), (W.RUBY, W.GOLD)[(j // 6) % 2] if j % 6 == 3 else W.BLUE)
                if (5 * i + 7 * j) % 31 == 0:
                    w.sow(c * (r + 6), c, (W.LEDGE, W.CLIMB, W.WATER)[j % 3])


def constellations(w):
    """Figures right across the sky: open stars wide enough to thread, joined by lines, wherever no telescope is in the way."""
    rng = np.random.default_rng(SEED + 31)
    room = detail.Room(w)
    laid = 0
    for _ in range(6000):
        if laid == 8:
            break
        d = W.unit(rng.normal(size=3))
        a = W.unit(np.cross(d, rng.normal(size=3)))
        b = np.cross(d, a)
        n, r = 5, rng.uniform(800, 960)
        stars = []
        for i in range(n):                                       # a zigzag along an arc of the sky
            g, h = (i - 2) * 0.23, (0.11 if i % 2 else -0.11) * rng.uniform(0.6, 1.3)
            stars.append(W.unit(d * math.cos(g) + a * math.sin(g) + b * h) * (r + rng.uniform(-40, 40)))
        size = [66 if i in (0, 2, 4) else 48 for i in range(n)]
        if not all(room.free(p, R + 12, 8) for p, R in zip(stars, size)):
            continue
        team = W.TEAMS[laid % 3]
        w.part = "star"
        for p, R in zip(stars, size):
            nn = W.unit(p)
            u, v = W.tangent_pair(nn)
            for g in range(10):                                  # five points, each two strokes, open in the middle
                e0, e1 = math.tau * g / 10, math.tau * (g + 1) / 10
                r0, r1 = (R, R * 0.52) if g % 2 == 0 else (R * 0.52, R)
                p0 = p + (u * math.cos(e0) + v * math.sin(e0)) * r0
                p1 = p + (u * math.cos(e1) + v * math.sin(e1)) * r1
                w.plate((p0 + p1) / 2, nn, p1 - p0, (13, 9, np.linalg.norm(p1 - p0) * 0.86), team)
        w.part = "line"
        for (p, R), (q, Q) in zip(zip(stars, size), zip(stars[1:], size[1:])):
            l = W.unit(q - p)
            w.rod([p + l * (R + 6), q - l * (Q + 6)], 9, 7, 40, W.BLUE)
        w.sow(stars[2] + W.unit(stars[2]) * 9 + a * 40, W.unit(stars[2]), W.BASKET)
        room.see()
        laid += 1


POLE = W.unit(np.array([0.36, 0.86, -0.36]))


def charts(w):
    """The sky as they have measured it: hour circles and parallels, marked in degrees, hung where the stars are."""
    e = setting.Empty(w, np.array([math.cos(math.radians(26)) * 0.5, math.sin(math.radians(26)), math.cos(math.radians(26)) * 0.866]), 330)
    round_, along = (lambda p: np.cross(POLE, p)), (lambda p: POLE - W.unit(p) * (POLE @ W.unit(p)))
    for k, L in enumerate(e.lines(13, round_, 1300, 80, 380)):
        setting.scale(w, L, W.TEAMS[2], W.BLUE)
    for k, L in enumerate(e.lines(11, along, 900, 70, 330)):
        setting.scale(w, L, W.TEAMS[1], W.BLUE, 11)



def build(w):
    for k, (d, a, b, R, lean) in enumerate(SITES):
        w.part = "floor"
        for j in range(3):
            q = R * (0.30 + 0.34 * j)
            m = round(math.tau * q / 40)
            for g in range(m):
                e = math.tau * (g + 0.5 * (j % 2)) / m
                o = a * math.cos(e) + b * math.sin(e)
                w.plate(d * FLOOR + o * q, d, np.cross(d, o), (R * 0.31, 6, math.tau * q / m * 0.90), W.TEAMS[k % 3] if j % 2 else W.BLUE)
        c = dome(w, k, d, a, b, R)
        end, axis = scope(w, k, c, d, a, b, R, lean)
        seen(w, k, end, axis, a, b)
        w.sow(d * (FLOOR + 48 + R * 1.05) - a * R * 0.5, d, W.BASKET)
    peaks(w)
    constellations(w)
    charts(w)


def by(k, x, y, z, tx, tz, fov=86):
    d, a, b, _R, _l = SITES[k]
    return {"pos": (d * z + a * x + b * y).tolist(), "target": (d * tz + a * tx).tolist(), "fov": fov, "up": d.tolist()}


SHOTS = {
    "whole": {"azimuth": 30, "elevation": 26, "radius": 980, "distance": 0.95, "centreOrigin": True, "fov": 48},
    "dome": by(0, 330, 330, 760, 40, 670),
    "inside": by(3, -100, 60, 560, 80, 720, 96),
    "barrel": by(1, 262, 0, 905, 0, 556, 90),
    "sight": by(4, -160, 330, 900, 160, 880),
}
PARTS = {"nucleus": "Satellites", "membrane": "Moonshot", "cytoplasm": ("Stargazing", "arches"), "sky": "Eyepieces"}
FLORA = [
    {"species": "RockJasmine", "element": "Time", "count": 7, "cap": 10, "sites": W.LEDGE, "scale": 1.5},
    {"species": "StarMoss", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.8},
    {"species": "Fiddlehead", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.45},
    {"species": "Lupin", "element": "Charge", "count": 5, "cap": 8, "sites": W.WATER, "scale": 0.7},
    {"species": "Radiolarian", "element": "Space", "count": 4, "cap": 6, "sites": W.BASKET, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Silkmoth", "Time", 5), ("Hare", "Charge", 4), ("Lacewing", "Space", 5), ("Beetle", "Mass", 4))]
HIVES = []
