"""The inside of a whale that has been swallowing things for a hundred years."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, turned

KEY = "swallowed"
SEED = 379
NAME = "Swallowed"
DESCRIPTION = "The inside of a whale that has been swallowing things for a hundred years without looking. There are rowing boats, barrels, an anchor, and a table with a lamp on it, laid for one. Fly between the ribs and under the long bones of the back. It is only polite to leave by the blowhole."
ORIGIN = {
    "maker": "grown round whatever went in, by something that never noticed",
    "today": "what a creature eats is gone; this one keeps it all",
    "needs": "a creature big enough to be a cell, that opens its mouth now and then",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.86, 0.14, 0.49]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def boat(w, d, face, i):
    """A rowing boat, planked and open, with its oars still in it."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + face * x + side * z
    L, team = 172, JADE
    wide = lambda x: 78 * max(0.0, 1 - (abs(x) / L) ** 2.4) + 5
    w.part = "boat"
    for x in range(-4, 5):
        X = x * 38.0
        b = wide(X)
        lift = 40 * (X / L) ** 2 + 16
        for k, (z, y, a) in enumerate(((0.0, 0, 0.0), (0.52, 14, 0.5), (0.90, 52, 1.1), (1.0, 94, 1.45))):
            for e in ((-1, 1) if k else (1,)):
                if b > 16 or k == 0:
                    w.plate(p(X, 26 + y + lift, e * b * z), W.unit(-d * math.cos(a) + side * e * math.sin(a)), face, (min(40, 0.55 * b + 10) if k else 30, 11, 35), GOLD if k == 3 else team)
    for x in (-70, 0, 70):
        w.plate(p(x, 100, 0), d, side, (30, 11, 1.62 * wide(x)), GOLD)
    w.part = "oar"
    for e in (-1, 1):
        a, b = p(-30, 134, e * 30), p(84, 196, e * 236)
        w.rod([a, b], 15, 15, 46, GOLD, normal=d, fill=0.95)
        w.rod([b + (b - a) * 0.02, b + (b - a) * 0.30], 38, 11, 34, GOLD, normal=d, fill=0.95)


def barrel(w, c, up, i):
    """A barrel with its ends knocked in."""
    up = W.unit(up)
    w.part = "barrel"
    turned(w, c - up * 104, up, [(0, 62), (52, 80), (104, 86), (156, 80), (208, 62)], lambda t, f: GOLD if 0.14 < t < 0.27 or 0.73 < t < 0.86 else RUBY, course=52, pane=38)


def fishbone(w, c, go, up):
    """What was left of a fish."""
    go = W.unit(go)
    up = W.unit(up - go * float(up @ go))
    s = np.cross(go, up)
    w.part = "fishbone"
    w.rod([c - go * 140, c + go * 96], 17, 17, 38, JADE, normal=up, fill=0.95)
    for k in range(6):
        h = 66 * math.sin(0.55 + 0.42 * k)
        q = c + go * (70 - 38 * k)
        for e in (-1, 1):
            w.rod([q + up * e * 16, q + up * e * h - go * 26], 13, 12, 34, JADE, normal=s, taper=lambda t: 1 - 0.4 * t)
    hull(w, c + go * 104, go, up, [(0, 42, 24, 0), (34, 44, 26, 0), (76, 24, 16, 0), (96, 9, 8, 0)], JADE, 30, 8, lambda q: np.linalg.norm(q - c - go * 134 - up * 12) < 16)
    for e in (-1, 1):
        w.rod([c - go * 146 + up * e * 8, c - go * 198 + up * e * 58], 30, 12, 36, JADE, normal=s, fill=0.94)


def table(w, d, face):
    """A table laid for one, with a chair and a lamp, because somebody has been here for some time."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "table"
    for x in range(-2, 3):
        for z in (-1, 0, 1):
            w.plate(p(x * 48, 150, z * 46), d, side, (43, 13, 45), GOLD)
    for x in (-1, 1):
        for z in (-1, 1):
            w.rod([p(x * 100, 4, z * 52), p(x * 100, 140, z * 52)], 18, 18, 44, GOLD, normal=face)
    turned(w, p(-26, 160), d, [(0, 20), (4, 40)], lambda t, f: JADE, course=20, pane=26, thick=8)
    w.part = "lamp"
    base = p(66, 158)
    turned(w, base, d, [(0, 34), (18, 30), (24, 14), (66, 14)], lambda t, f: RUBY, course=22, pane=24, thick=9)
    turned(w, base + d * 74, d, [(0, 28), (34, 40), (74, 26), (104, 18)], lambda t, f: GOLD, course=26, pane=24, thick=9)
    w.part = "chair"
    q = lambda x, y, z=0.0: p(x - 26, y, z + 150)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            w.plate(q(a * 36, 84, b * 36), d, side, (33, 12, 34), RUBY)
    for a in (-1, 1):
        w.rod([q(a * 42, 4, -42), q(a * 42, 74, -42)], 14, 14, 34, RUBY, normal=face)
        w.rod([q(a * 42, 4, 48), q(a * 42, 76, 48)], 14, 14, 34, RUBY, normal=face)
        w.rod([q(a * 42, 96, 52), q(a * 42, 236, 62)], 14, 14, 44, RUBY, normal=face)
    for y in (130, 170, 210):
        w.rod([q(-32, y, 56 + (y - 130) * 0.06), q(32, y, 56 + (y - 130) * 0.06)], 24, 11, 32, RUBY, normal=face)


def anchor(w, d, face, i):
    """An anchor, down at last."""
    side = np.cross(d, face)
    a = W.unit(d + 0.35 * side)
    s = np.cross(a, face)
    c = d * (FLOOR + 40)
    w.part = "anchor"
    w.rod([c + a * 30, c + a * 330], 30, 26, 46, RUBY, normal=face, fill=0.95)
    w.rod([c + a * 78 * (1 - math.cos(t)) * 1.3 + s * 160 * math.sin(t) + a * 6 for t in np.linspace(-1.35, 1.35, 22)], 34, 26, 38, RUBY, normal=face, fill=0.94)
    for e in (-1, 1):
        q = c + a * 84 + s * e * 158
        w.rod([q + a * 6 - s * e * 26, q + a * 70 + s * e * 6], 52, 14, 34, RUBY, normal=face, taper=lambda t: 1 - 0.6 * t)
    w.rod([c + a * 290 - s * 96, c + a * 290 + s * 96], 24, 24, 42, GOLD, normal=a, fill=0.95)
    w.ring(c + a * 372, face, 34, 24, 16, 10, GOLD, fill=0.95)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
BACK = _x                                                      # the line of the spine, seen from the middle; AXIS runs to the mouth
MOUTH, BLOW = 0.56, W.unit(_x * 0.90 + AXIS * 0.52)


def cut(d, more=0.0):
    return angle(d, AXIS) < MOUTH + more or angle(d, BLOW) < 0.15 + more


BOATS = choose(5, 1.0, lambda d: angle(d, AXIS) > 0.8, 300)
TABLES = choose(1, 1.0, lambda d: angle(d, AXIS) > 1.0 and rest(d, 0.80, BOATS), 900)
ANCHORS = choose(4, 0.90, lambda d: angle(d, AXIS) > 0.7 and rest(d, 0.60, BOATS) and rest(d, 0.80, TABLES), 1400)
BARRELS = choose(11, 0.48, lambda d: angle(d, AXIS) > 0.6 and rest(d, 0.40, BOATS, ANCHORS) and rest(d, 0.60, TABLES), 1900)
BONES = choose(8, 0.62, lambda d: angle(d, AXIS) > 0.6 and rest(d, 0.40, BARRELS), 2500)


def build(w):
    for i, d in enumerate(BOATS):
        boat(w, d, line(d, 1.3 if i == 2 else i * 1.5), i)
    for i, d in enumerate(TABLES):
        table(w, d, line(d, 0.6))
    for i, d in enumerate(ANCHORS):
        anchor(w, d, line(d, i * 1.3), i)
    for i, d in enumerate(BARRELS):                            # some have come to rest, and some are still going round
        barrel(w, d * (FLOOR + 118 if i % 3 == 0 else 740 + 70 * (i % 3)), d if i % 3 == 0 else line(d, i * 1.2) + 0.4 * d, i)
    for i, d in enumerate(BONES):
        fishbone(w, d * (900 - 50 * (i % 2)), line(d, i * 1.7), d)
    w.part = "spine"                                           # a bone for every pair of ribs, running from the tail to the mouth
    joints = [t for t in np.linspace(MOUTH + 0.22, 2.75, 15)]
    for k, t in enumerate(joints):
        d = W.unit(AXIS * math.cos(t) + BACK * math.sin(t))
        if angle(d, BLOW) < 0.26:
            continue
        go = W.unit(BACK * math.cos(t) - AXIS * math.sin(t))
        s = np.cross(d, go)
        turned(w, d * (WALL - 72) - go * 42, go, [(0, 46), (42, 34), (84, 46)], lambda f, a: RUBY, course=42, pane=32)
        w.rod([d * (WALL - 122), d * (WALL - 206)], 20, 44, 40, RUBY, normal=s, taper=lambda f: 1 - 0.5 * f)
    w.part = "rib"
    for k, t in enumerate(joints):
        for e in (-1, 1):
            run = []
            far = 2.35 - 0.35 * abs(k - 6) / 6
            for a in np.linspace(0.12, far, 60):               # out from the spine and round, stopping short of the belly
                d = W.unit(AXIS * math.cos(t + 0.10 * math.sin(a)) + (BACK * math.cos(a) + _y * e * math.sin(a)) * math.sin(t + 0.10 * math.sin(a)))
                if angle(d, BLOW) > 0.22:
                    run.append(d * (WALL - 30))
            w.rod(run, 38, 20, 50, GOLD, normal=lambda p: p, taper=lambda f: 1.1 - 0.5 * f, fill=0.95)
    w.part = "mouth"
    w.ring(AXIS * (WALL - 26) * math.cos(MOUTH), AXIS, (WALL - 26) * math.sin(MOUTH), 46, 30, 44, RUBY, fill=0.95)
    n = 40
    for k in range(n):                                         # the curtain it strains the sea through, with one gap pushed in it
        a = math.tau * k / n
        o = _x * math.cos(a) + _y * math.sin(a)
        r = (WALL - 40) * math.sin(MOUTH - 0.045)
        q = AXIS * (WALL - 40) * math.cos(MOUTH - 0.045) + o * r
        w.rod([q, q - o * 150 - AXIS * 24, q - o * 236 - AXIS * 74], 30, 11, 42, JADE, normal=np.cross(AXIS, o), taper=lambda t: 1 - 0.6 * t)
    w.ring(BLOW * (WALL - 26), BLOW, WALL * math.sin(0.15) - 2, 42, 30, 22, JADE, fill=0.95)
    w.part = "hide"
    rows = 30
    for a in range(rows):
        la = -math.pi / 2 + math.pi * (a + 0.5) / rows
        n = max(3, int(round(math.tau * math.cos(la) * WALL / 150)))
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
    clear = [d for d in W.fibonacci(300) if rest(d, 0.42, BOATS, TABLES) and rest(d, 0.30, ANCHORS) and rest(d, 0.24, BARRELS)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.12) and x @ BACK < -0.2][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": eye(-AXIS * 760 - BACK * 420, AXIS * 700 + BACK * 700, BACK, 96),
    "boat": front(BOATS[2], 2.88, 760, 460, 620, 0),
    "table": front(TABLES[0], 3.6, 690, 420, 610, 0),
    "anchor": front(ANCHORS[1], 4.6, 760, 430, 680, 0),
    "spine": eye(BACK * 560 - AXIS * 500, BACK * 1050 + AXIS * 200, _y, 96),
    "mouth": eye(AXIS * 470, AXIS * 1110, BACK, 100),
}
PARTS = {"nucleus": "Ribcage", "cytoplasm": ("Dust", "clumps"), "sky": "Stormfront"}
FLORA = [
    {"species": "GhostBells", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "StarMoss", "element": "Mass", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
    {"species": "Haircap", "element": "Charge", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Copepod", "Mass"), ("Copepod", "Time"), ("Isopod", "Space"), ("Firefly", "Time"), ("Isopod", "Charge"))]
HIVES = []
