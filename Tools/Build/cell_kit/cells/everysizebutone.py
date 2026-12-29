"""A toolbox with the lid down, and the one that is wanted is not in it."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, local, rim, turned

KEY = "everysizebutone"
SEED = 353
NAME = "Every Size But One"
DESCRIPTION = "A toolbox with the lid down. There are screws as tall as towers with a road winding up each, nuts to fly through, a hammer, a saw, and spanners in every size but one. The one that is missing is the one that somebody came to look for."
ORIGIN = {
    "maker": "filled by a grandfather, and borrowed from by everybody",
    "today": "a tool in a cell is a weapon or it is nothing; these were all for mending",
    "needs": "a thing a pilot can use to put a broken cell right",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.22, 0.86, 0.46]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def screw(w, d, i):
    """A wood screw standing on its head, with its thread winding up to the point."""
    u, v = W.tangent_pair(d)
    H = 380 + 50 * (i % 2)
    w.part = "screw"
    turned(w, d * (FLOOR + 5), d, [(0, 96), (20, 96), (52, 40)], lambda t, f: JADE, course=30, pane=40)
    turned(w, d * (FLOOR + 60), d, [(0, 32), (H * 0.62, 30), (H - 60, 9)], lambda t, f: JADE, course=44, pane=36, thick=10)
    w.part = "thread"
    n = H / 48
    pts = [d * (FLOOR + 84 + (H - 80) * t) + (u * math.cos(math.tau * n * t) + v * math.sin(math.tau * n * t)) * (66 - 40 * max(0, t - 0.55) / 0.45) for t in np.linspace(0, 1, 220)]
    w.rod(pts, 36, 10, 32, GOLD, normal=lambda p: d, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def hammer(w, d, face):
    """A claw hammer balanced on the end of its handle."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "handle"
    hull(w, p(0, 6), d, face, [(0, 22, 30, 0), (80, 27, 36, 0), (220, 18, 24, 0), (356, 22, 28, 0)], GOLD, 42, 9)
    w.part = "hammer"
    turned(w, p(-30, 402), -side, [(0, 44), (36, 40), (54, 34), (76, 60), (112, 60), (116, 26)], lambda t, f: RUBY, course=34, pane=38)
    hull(w, p(-26, 402), side, d, [(0, 42, 42, 0), (56, 42, 42, 0)], RUBY, 30, 8)
    for e in (-1, 1):
        w.rod([p(36, 404, e * 22), p(92, 416, e * 28), p(142, 392, e * 36), p(176, 344, e * 42)], 30, 38, 34, RUBY, normal=face, taper=lambda t: 1 - 0.5 * t, fill=0.95)


def spanner(w, c, n, go, team, S):
    """A spanner: a ring at one end and a jaw at the other."""
    n = W.unit(n)
    go = W.unit(go - n * float(go @ n))
    s = np.cross(n, go)
    w.part = "spanner"
    w.rod([c - go * 118 * S, c + go * 104 * S], 44 * S, 17, 42, team, normal=n, fill=0.95)
    w.ring(c - go * 178 * S, n, 54 * S, 22, 26 * S, 11, team, fill=0.95)
    q = c + go * 178 * S
    w.rod([q + (go * math.cos(a) + s * math.sin(a)) * 56 * S for a in np.linspace(0.72, math.tau - 0.72, 26)], 22, 38 * S, 32, team, normal=lambda p: W.unit(p - q), fill=0.95)


def nut(w, c, axis, team, R=92):
    """A six-sided nut, wide enough to fly through."""
    u, v = W.tangent_pair(axis)
    w.part = "nut"
    for k in range(6):
        a = math.tau * k / 6
        o, t = u * math.cos(a) + v * math.sin(a), -u * math.sin(a) + v * math.cos(a)
        for j in (-1, 1):
            w.plate(c + o * R + t * j * R * 0.28, o, axis, (R * 0.53, 13, 78), team)
            for e in (-1, 1):
                w.plate(c + o * (R - 20) + t * j * R * 0.22 + axis * e * 46, axis * e, t, (28, 11, R * 0.40), team)
    w.ring(c, axis, R - 40, 72, 9, 12, W.BLUE, fill=0.94)


def saw(w, d, face, team):
    """A saw hung by its handle, teeth to one side. The teeth are danger prisms."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (WALL - 40 - y) + side * x + face * z
    w.part = "saw"
    loop = [p(82 * math.cos(a) * (1 + 0.16 * math.cos(2 * a)), 86 + 66 * math.sin(a)) for a in np.linspace(0, math.tau, 40)[:-1]]
    w.rod(np.array(loop), 34, 28, 36, GOLD, normal=face, closed=True, fill=0.95)
    for j in range(10):
        y = 184 + 37 * j
        wide = 150 - 9.5 * j
        n = 3 if j < 6 else 2
        for k in range(n):
            w.plate(p(-72 + wide * (k + 0.5) / n, y), face, d, (wide / n * 0.93, 10, 35), team)
    w.part = "teeth"
    for j in range(17):
        y = 178 + 21.5 * j
        w.add(p(80 + 6 - 9.5 * (y - 184) / 37, y), W.frame(side, d), (9, 13, 17), RUBY if team != RUBY else GOLD, W.DANGER)


def tape(w, d, face, i):
    """A tape measure with a length of it out."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "tape"
    for z in (-1, 1):
        w.ring(p(0, 112, z * 40), face, 92, 20, 26, 18, RUBY, fill=0.95)
        w.ring(p(0, 112, z * 40), face, 36, 20, 22, 9, GOLD, fill=0.95)
    n = 14
    for k in range(n):
        a = math.tau * (k + 0.5) / n
        o = d * math.cos(a) + side * math.sin(a)
        w.plate(p(0, 112) + o * 100, o, face, (math.tau * 100 / n * 0.92, 11, 58), JADE)
    w.part = "ruler"
    pts = [p(96, 24), p(150, 34), p(200, 70), p(230, 124), p(240, 190), p(228, 262), p(194, 330)]
    s = np.concatenate([[0], np.cumsum([np.linalg.norm(b - a) for a, b in zip(pts, pts[1:])])])
    for k in range(20):
        a, b = (np.array([np.interp(s[-1] * x / 20, s, np.array(pts)[:, j]) for j in range(3)]) for x in (k, k + 1))
        go = W.unit(b - a)
        w.plate((a + b) / 2, np.cross(face, go), go, (54, 9, s[-1] / 20 * 0.92), GOLD if k % 4 else RUBY)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
OPENINGS = [(d, line(d, 1.3 * i)) for i, d in enumerate(choose(6, 0.98, lambda d: True, 300))]


def hole(x, y, more=0.0):
    """A six-sided socket."""
    return max(abs(x) * 0.866 + abs(y) * 0.5, abs(y)) < 0.17 + more


def cut(d, more=0.0):
    """Is a direction in one of the openings, or within `more` of one?"""
    return any((q := local(d, m, go)) and hole(*q, more) for m, go in OPENINGS)


HAMMERS = choose(5, 1.0, lambda d: True, 700)
TAPES = choose(5, 0.85, lambda d: rest(d, 0.66, HAMMERS), 1300)
SCREWS = choose(8, 0.46, lambda d: rest(d, 0.50, HAMMERS) and rest(d, 0.52, TAPES), 1900)
SAWS = choose(5, 0.90, lambda d: rest(d, 0.40, HAMMERS) and rest(d, 0.34, [m for m, _ in OPENINGS], SCREWS), 2500)
NUTS = choose(12, 0.42, lambda d: rest(d, 0.36, SAWS) and rest(d, 0.24, SCREWS), 3000)
SPANNERS = choose(8, 0.60, lambda d: rest(d, 0.42, SAWS) and rest(d, 0.36, NUTS), 3600)


def build(w):
    for i, d in enumerate(HAMMERS):
        hammer(w, d, line(d, i * 1.6))
    for i, d in enumerate(TAPES):
        tape(w, d, line(d, i * 1.3), i)
    for i, d in enumerate(SCREWS):
        screw(w, d, i)
    for i, d in enumerate(SAWS):
        saw(w, d, line(d, i * 1.9), JADE)
    for i, d in enumerate(NUTS):
        nut(w, d * (860 + 60 * (i % 3)), W.unit(d + 0.9 * line(d, i * 1.2)), (JADE, RUBY, GOLD)[i % 3], 82 + 12 * (i % 2))
    for i, d in enumerate(SPANNERS):                           # every size but one
        spanner(w, d * 950, d + 0.4 * line(d, i * 1.1), line(d, i * 1.1 + 1.57), (JADE, RUBY)[i % 2], 0.66 + 0.09 * (i + (i > 3)))
    w.part = "socket"
    for m, go in OPENINGS:
        w.rod(np.array(rim(m, go, hole)) * (WALL - 26), 27, 32, 42, GOLD, normal=lambda p: p, closed=True, fill=0.94)
    w.part = "tin"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 124)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (a % 2)) / n)
            if not cut(d, 0.045):
                w.plate(d * (WALL + 8), d, W.unit(np.cross(AXIS, d)), (math.pi / rows * WALL * 0.93, 13, math.tau * math.cos(la) * WALL / n * 0.95), W.BLUE)
    w.part = "floor"
    for la in np.arange(-1.5, 1.51, 0.15):
        n = max(3, int(round(math.tau * math.cos(la) * FLOOR / 66)))
        for b in range(n):
            d = at(la, math.tau * (b + 0.5 * (round(la / 0.15) % 2)) / n)
            w.plate(d * (FLOOR - 8), d, W.unit(np.cross(AXIS, d)), (60, 8, math.tau * math.cos(la) * FLOOR / n * 0.93), W.BLUE)
    clear = [d for d in W.fibonacci(300) if rest(d, 0.34, HAMMERS, TAPES) and rest(d, 0.26, SCREWS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10) and rest(x, 0.16, SAWS)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "teeth")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


S = max(SPANNERS, key=lambda d: min(angle(d, x) for x in HAMMERS + SAWS + SCREWS))
SHOTS = {
    "whole": front(HAMMERS[2], 3.14, 780, 580, 720, 0),
    "hammer": front(HAMMERS[3], 4.85, 770, 460, 715, 0),
    "screw": front(SCREWS[2], 5.24, 760, 420, 680, 0),
    "saw": front(SAWS[4], 4.45, 780, 470, 870, 0),
    "spanner": eye(S * 560, S * 950, line(S, 1.0), 84),
    "tape": front(TAPES[0], 0.2, 700, 420, 610, 0),
}
PARTS = {"nucleus": "Jackinthebox", "membrane": "Girders", "cytoplasm": ("Dust", "clumps"), "sky": "Smoke"}
FLORA = [
    {"species": "StarMoss", "element": "Space", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "Morel", "element": "Charge", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.1},
    {"species": "GlowThreads", "element": "Mass", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "LanternCap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Beetle", "Mass"), ("Isopod", "Time"), ("Firefly", "Charge"), ("WhipSpider", "Mass"), ("Weaver", "Charge"))]
HIVES = []
