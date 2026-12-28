"""A cupboard where the puppets are hung up between shows."""
import math

import numpy as np

import quilt as Q
import room
import world as W
from things import angle, choose, hull, line, local, rim, tube, turned

KEY = "nostrings"
SEED = 347
NAME = "No Strings"
DESCRIPTION = "A cupboard where the puppets are hung up between shows. There is a king, a dancer, a jester and a guard, and a dragon that takes three people to work it. Mind the strings on the way through. The show is over, the door is locked, and one of them has just let go of the wood above it."
ORIGIN = {
    "maker": "carved by a family who gave every one of them the same nose",
    "today": "a creature here is worked from the inside; these are worked from above, and nobody is there",
    "needs": "a creature led by lines from somewhere else, that falls down when they are cut",
}
JADE, RUBY, GOLD = W.TEAMS                                       # cyan, violet, orange
WALL, FLOOR = 1118.0, 440.0
AXIS = W.unit(np.array([0.28, 0.90, -0.33]))
_x, _y = W.tangent_pair(AXIS)


def at(lat, lon):
    return AXIS * math.sin(lat) + (_x * math.cos(lon) + _y * math.sin(lon)) * math.cos(lat)


def limb(w, a, b, r, team):
    """A turned wooden limb, fat in the middle, with a gap at each end where the joint is."""
    go = b - a
    n = float(np.linalg.norm(go))
    go = go / n
    hull(w, a, go, W.tangent_pair(go)[0], [(9, r * 0.6, r * 0.6, 0), (n * 0.35, r, r, 0), (n - 9, r * 0.62, r * 0.62, 0)], team, 32, 7)


def cross_bar(w, c, up, side, face):
    """The wooden cross the strings are tied to."""
    w.part = "bar"
    w.rod([c - side * 150, c + side * 150], 24, 20, 50, GOLD, normal=up, fill=0.95)
    w.rod([c - face * 92 + up * 22, c + face * 92 + up * 22], 24, 20, 46, GOLD, normal=up, fill=0.95)


def puppet(w, c, up, face, kind, i):
    """One marionette, jointed at every place a person is, with its strings taut."""
    side = np.cross(up, face)
    p = lambda x, y, z=0.0: c + side * x + up * y + face * z
    coat, trim = ((RUBY, GOLD), (JADE, GOLD), (GOLD, RUBY), (JADE, RUBY))[kind]
    w.part = "body"
    tube(w, [p(0, 70), p(0, 0), p(0, -62)], lambda t: 60 - 14 * math.sin(math.pi * t), lambda t: 44, side, lambda t, f: trim if 0.70 < t < 0.86 else coat)
    w.part = "head"
    hull(w, p(0, 138), up, -face, [(-54, 20, 22, 0), (-34, 46, 48, 0), (0, 54, 56, 0), (34, 44, 46, 0), (54, 16, 18, 0)], GOLD if kind != 2 else JADE, 36, 9)
    w.rod([p(0, 134, 60), p(0, 128, 98)], 18, 18, 38, RUBY, normal=up, taper=lambda t: 1 - 0.4 * t)
    for e in (-1, 1):
        w.plate(p(e * 23, 154, 56), face, up, (17, 12, 22), W.BLUE)
    w.part = "limb"
    s = 0.5 + 0.5 * math.sin(i * 2.3)
    hands, knees = [], []
    for e in (-1, 1):
        lift = s if e > 0 else 1 - s
        a, b = p(e * 74, 54), p(e * (126 + 14 * lift), 0 + 58 * lift, 16)
        h = p(e * (150 + 8 * lift), -58 + 168 * lift, 58)
        limb(w, a, b, 22, coat)
        limb(w, b, h, 19, coat)
        w.add(h + W.unit(h - b) * 14, W.frame(up, face), (32, 32, 32), GOLD)
        hands.append(h)
        a, b = p(e * 32, -70), p(e * 46, -122 + 26 * (1 - lift), 52 * (1 - lift))
        f = b - up * 84 + side * e * 8
        limb(w, a, b, 24, trim)
        limb(w, b, f, 21, trim)
        w.add(f - up * 14 + face * 14, W.frame(face, up), (32, 24, 62), coat)
        knees.append(b)
    if kind == 0:                                              # the king: a crown and a cloak
        w.ring(p(0, 196), up, 46, 26, 13, 11, GOLD, fill=0.95)
        for k in range(6):
            o = side * math.cos(math.tau * k / 6) + face * math.sin(math.tau * k / 6)
            w.add(p(0, 226) + o * 46, W.frame(o, up), (18, 13, 34), GOLD)
        for a in range(-2, 3):
            for b in range(5):
                w.plate(p(a * (26 + 5 * b), 62 - b * 42, -58 - 7 * b), -face, up, (24 + 5 * b, 10, 39), RUBY)
    elif kind == 1:                                            # the dancer: a skirt like a plate, and a bun
        for r, n in ((84, 13), (124, 18), (164, 24)):
            w.ring(p(0, -56 - 0.10 * r), up, r, 12, 36, n, GOLD if r != 124 else JADE, fill=0.94)
        w.ring(p(0, 208), up, 22, 30, 18, 7, RUBY, fill=0.95)
    elif kind == 2:                                            # the jester: three horns with a bell on each
        for k, a in enumerate((-1.0, 0.0, 1.0)):
            o = side * math.sin(a) + up * math.cos(a)
            q = [p(0, 180) + o * 20, p(0, 180) + o * 74, p(0, 160) + o * 116 + side * 44 * math.sin(a), p(0, 120) + o * 130 + side * 66 * math.sin(a) + face * (40 if k == 1 else 0)]
            w.rod(q, 36, 30, 30, (RUBY, JADE, RUBY)[k], normal=face, taper=lambda t: 1 - 0.6 * t, fill=0.95)
            w.add(q[-1] - up * 22, W.frame(up), (26, 26, 26), GOLD)
    else:                                                      # the guard: a tall hat
        turned(w, p(0, 186), up, [(0, 50), (84, 56), (100, 30)], lambda t, f: RUBY if t < 0.8 else GOLD, course=30, pane=34, thick=11)
    bar = p(0, 300)
    cross_bar(w, bar, up, side, face)
    w.part = "string"
    for a, b in ((p(0, 196 if kind != 3 else 292, -30), bar - face * 60), (hands[0] + up * 22, bar - side * 138), (hands[1] + up * 22, bar + side * 138),
                 (knees[0] + up * 20 + face * 26, bar - side * 60 + face * 84 + up * 10), (knees[1] + up * 20 + face * 26, bar + side * 60 + face * 84 + up * 10)):
        w.rod([a, b], 7, 7, 52, W.BLUE, normal=face, fill=0.97)


def dragon(w, d, go):
    """A dragon in nine pieces, on three crosses."""
    side = np.cross(d, go)
    mid = [d * (760 + 46 * math.sin(k * 1.05)) + go * (k - 4.2) * 78 + side * 34 * math.sin(k * 0.8) for k in range(10)]
    for k in range(1, 9):
        a = W.unit(mid[k + 1] - mid[k - 1])
        r = 60 * math.sin(0.55 + 2.2 * k / 9) + 6
        up = W.unit(d - a * float(d @ a))
        w.part = "dragon"
        turned(w, mid[k] - a * 34, a, [(0, r * 0.86), (36, r), (68, r * 0.8)], lambda t, f: JADE, course=36, pane=40)
        w.add(mid[k] + up * (r + 28), W.frame(np.cross(a, up), up), (40, 13, 46), GOLD)
    h, a = mid[9] + go * 26, W.unit(go + d * 0.1)
    up = W.unit(d - a * float(d @ a))
    s = np.cross(up, a)
    hull(w, h, a, up, [(-34, 34, 34, 0), (0, 56, 50, 0), (46, 48, 36, 8), (104, 34, 22, 12), (128, 20, 14, 12)], JADE, 38, 9)
    w.part = "jaw"
    for j in range(4):
        w.plate(h + a * (26 + 30 * j) - up * (62 + 9 * j), -up, a, (62 - 11 * j, 12, 28), RUBY)
        for e in (-1, 1):
            w.add(h + a * (30 + 28 * j) + s * e * (30 - 5 * j) - up * (42 + 5 * j), W.frame(s, up), (12, 10, 20), W.BLUE)
    for e in (-1, 1):
        w.rod([h + up * 50 + s * e * 24, h + up * 92 + s * e * 42 - a * 34, h + up * 104 + s * e * 48 - a * 84], 20, 17, 34, GOLD, normal=s, taper=lambda t: 1 - 0.5 * t)
        w.add(h + a * 26 + s * e * 54 + up * 26, W.frame(s * e), (22, 18, 24), RUBY)
    for k in (2, 5, 9):
        bar = d * 1040 + go * (k - 4.2) * 78 * 0.94
        cross_bar(w, bar, d, side, go)
        w.part = "string"
        for e in (-1, 1):
            w.rod([mid[k] + side * e * 30 + d * 92, bar + side * e * 130], 7, 7, 52, W.BLUE, normal=go, fill=0.97)


def stage(w, d, face):
    """A little theatre with its curtain half up."""
    side = np.cross(d, face)
    p = lambda x, y, z=0.0: d * (FLOOR + y) + side * x + face * z
    w.part = "stage"
    for x in range(-3, 4):
        for z in range(-2, 3):
            w.plate(p(x * 48, 40, z * 44), d, face, (45, 13, 41), GOLD)
    for e in (-1, 1):
        w.rod([p(e * 176, 26, 84), p(e * 176, 268, 84)], 36, 26, 46, RUBY, normal=side, fill=0.95)
    w.rod([p(196 * math.cos(a), 270 + 76 * math.sin(a), 84) for a in np.linspace(0.12, math.pi - 0.12, 14)], 40, 26, 44, GOLD, normal=face, fill=0.95)
    w.part = "curtain"
    for e in (-1, 1):
        for j in range(4):
            x = 134 - 30 * j
            low = 58 + 62 * j
            w.rod([p(e * (x + 8 * math.sin(y / 34)), y, 54 + 9 * (j % 2)) for y in range(low, 262, 14)], 27, 13, 42, RUBY, normal=face, fill=0.95)


rest = lambda d, a, *lots: all(angle(d, x) > a for lot in lots for x in lot)
OPENINGS = [(d, line(d, 1.3 * i)) for i, d in enumerate(choose(5, 1.05, lambda d: True, 300))]


def hole(x, y, more=0.0):
    """A keyhole: a round top and a foot that widens."""
    return math.hypot(x, y - 0.03) < 0.13 + more or (-0.30 - more < y < 0.03 and abs(x) < 0.065 + 0.11 * (0.03 - y) + more)


def cut(d, more=0.0):
    """Is a direction in one of the openings, or within `more` of one?"""
    return any((q := local(d, m, go)) and hole(*q, more) for m, go in OPENINGS)


STAGES = choose(4, 1.15, lambda d: True, 700)
DRAGONS = choose(3, 1.3, lambda d: rest(d, 0.62, STAGES), 1300)
FOLK = choose(12, 0.66, lambda d: rest(d, 0.50, STAGES) and rest(d, 0.74, DRAGONS), 1900)


def build(w):
    for i, d in enumerate(FOLK):
        a = line(d, (3.9, 4.7, 0.4)[i] if i < 3 else i * 1.7)
        puppet(w, d * 770, W.unit(d + 0.12 * np.cross(d, a) * (i % 3 - 1)), a, i % 4, i)
    for i, d in enumerate(DRAGONS):
        dragon(w, d, line(d, 0.7 + i * 1.3))
    for i, d in enumerate(STAGES):
        stage(w, d, line(d, (0.0, 1.57, 0.26, 1.57)[i]))
    w.part = "keyhole"
    for m, go in OPENINGS:
        w.rod(np.array(rim(m, go, hole)) * (WALL - 26), 27, 32, 42, GOLD, normal=lambda p: p, closed=True, fill=0.94)
    w.part = "board"
    rows = 28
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
    clear = [d for d in W.fibonacci(300) if rest(d, 0.44, STAGES)]
    for k, j in enumerate(Q.spaced(np.array(clear) * FLOOR, 80)):
        w.sow(clear[j] * (FLOOR + 1), clear[j], (W.BED, W.LEDGE, W.CLIMB)[k % 3])
    for d in [x for x in W.fibonacci(240) if not cut(x, 0.10)][:36]:
        w.sow(d * (WALL - 2), -d, W.WATER)
    Q.first(w, "string")
    room.open_starts(w)


def eye(at, to, up=None, fov=84):
    out = {"pos": np.asarray(at, float).tolist(), "target": np.asarray(to, float).tolist(), "fov": fov}
    return out if up is None else {**out, "up": np.asarray(up, float).tolist()}


def front(d, f, r, back, aim, across=60.0):
    q = line(d, f)
    return eye(d * r + q * back + np.cross(d, q) * across, d * aim, d, 84)


SHOTS = {
    "whole": front(FOLK[0], 3.93, 790, 560, 780, 0),
    "king": front(FOLK[4], 6.8, 790, 430, 790, 0),
    "dancer": front(FOLK[1], 4.71, 790, 430, 780, 0),
    "jester": front(FOLK[2], 0.4, 790, 430, 800, 0),
    "dragon": front(DRAGONS[0], 2.36, 800, 620, 790, 0),
    "stage": front(STAGES[3], 1.57, 640, 400, 610, 0),
}
PARTS = {"nucleus": "Puppetshow", "cytoplasm": ("Wardrobe", "clumps"), "sky": "Attic"}
FLORA = [
    {"species": "StarMoss", "element": "Charge", "count": 7, "cap": 10, "sites": W.BED, "scale": 1.3},
    {"species": "GhostBells", "element": "Space", "count": 6, "cap": 9, "sites": W.LEDGE, "scale": 1.2},
    {"species": "Haircap", "element": "Mass", "count": 6, "cap": 9, "sites": W.CLIMB, "scale": 1.3},
    {"species": "GlowThreads", "element": "Time", "count": 6, "cap": 9, "sites": W.WATER, "scale": 1.2},
]
FAUNA = [{"species": s, "element": e, "count": 4} for s, e in (
    ("Weaver", "Space"), ("Silkmoth", "Charge"), ("Beetle", "Time"), ("Firefly", "Mass"), ("Harvestman", "Time"))]
HIVES = []
