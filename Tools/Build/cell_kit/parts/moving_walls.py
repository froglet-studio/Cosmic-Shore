"""Membranes whose every piece moves by itself, drawn like those in membranes.py (which says what a wall function returns). A
piece turns about its own origin and cannot travel, so each of these is a thing that swings, tips, turns or looks. All are quiet:
open shapes of thin bars. A turn is baked at 24 keys in a 12 second loop, so nothing here swings more than six times in one."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .membranes import RADIUS, heading, outward, seated, spun, thicket
from .walls import upright

TAU = 2 * math.pi


def ring(r, w, n=16, z=0.0, squash=1.0, at=(0, 0)):
    a = np.arange(n) * TAU / n
    return M.tube(np.column_stack([at[0] + r * np.cos(a), at[1] + squash * r * np.sin(a), 0 * a + z]), w, w, up=(0, 0, 1), sides=3, closed=True)


def bar(*points, w=5.0):
    p = [(*q, 0) if len(q) == 2 else q for q in points]
    return M.tube(p, w, w, up=(0, 0, 1), sides=4)


def outline(points, w=5.0):
    p = np.array([(*q, 0) if len(q) == 2 else q for q in points], float)
    return M.tube(p, w, w, up=(0, 0, 1), sides=3, closed=True)


def level(d):
    """Frames whose y is up on the wall."""
    return seated(d, np.array([upright(p) for p in d]))


def same(k):
    return np.repeat(np.asarray(k, float)[:, None], 3, 1)


def about(axis, angle):
    return np.outer(angle, axis)


def row(p, y, n, gap):
    """n places in a level row round p, y being up."""
    x = W.unit(np.cross(y, p))
    s = (np.arange(n) - (n - 1) / 2) * gap
    return W.unit(np.outer(np.cos(s), p) + np.outer(np.sin(s), x))


def pendulums():
    """Rows of pendulums let go together, each swinging a little faster than the last: they part into waves, and meet again."""
    rng = np.random.default_rng(401)
    piece = M.join(bar((0, 0), (0, -112), w=4.0), ring(17, 5.5, 14, at=(0, -129)), ring(8, 4, 8, at=(0, -129)), bar((-7, 0), (7, 0), w=6))
    d, count = [], []
    for p in M.relaxed(17, 401, rounds=24, jitter=0.5):
        n = int(rng.integers(6, 10))
        d.append(row(p, upright(p), n, 0.080))
        count += [2 + i // 3 for i in range(n)]
    d, count = np.concatenate(d), np.array(count)
    return piece, d * RADIUS, level(d), same(np.full(len(d), 1.9)), lambda phase: about((0, 0, 1), 0.55 * np.cos(TAU * phase * count))


def weathercocks():
    """Weathercocks, all swinging to one wind that keeps changing its mind."""
    rng = np.random.default_rng(403)
    cock = [(-24, 12), (-40, 34), (-30, 46), (-14, 30), (6, 32), (16, 50), (26, 56), (34, 48), (25, 42), (24, 24), (10, 10)]
    piece = M.join(outline(cock, 5), bar((0, -104), (0, 11), w=6), bar((-46, 0), (46, 0), w=5), outline([(46, 9), (64, 0), (46, -9)], 4.5),
                   outline([(-46, 0), (-62, 11), (-54, 0), (-62, -11)], 4.5), M.tube([(0, -52, -30), (0, -52, 30)], 4, sides=3), bar((-30, -52), (30, -52), w=4))
    d = M.relaxed(84, 403, rounds=16, jitter=0.7)
    d = d[thicket(d, 403) + 0.25 * rng.normal(size=len(d)) > -0.45]
    late = d @ W.unit(np.array([0.6, 0.2, 0.7])) * 1.6
    return piece, d * RADIUS, level(d), same(rng.uniform(1.5, 2.5, len(d))), lambda phase: about((0, 1, 0), 0.75 * np.sin(TAU * phase - late) + 0.35 * np.sin(2 * TAU * phase - 2.3 * late))


def toward(R, phase, deep, tilt=0.35):
    """Turns that lean every piece's inner face toward a light that goes once round the cell in a loop."""
    s = W.unit(np.array([math.cos(TAU * phase), tilt * math.sin(2 * TAU * phase) + 0.25, math.sin(TAU * phase)]))
    x, y = R[:, :, 0] @ s, R[:, :, 1] @ s
    return deep * np.column_stack([y, -x, 0 * x])


def sunflowers():
    """Sunflowers with their faces turned to a sun that goes right round them."""
    rng = np.random.default_rng(405)
    petals = []
    for a in np.arange(13) * TAU / 13:
        c, s = math.cos(a), math.sin(a)
        petals += [bar((20 * c, 20 * s, 0), (38 * c - 7 * e * s, 38 * s + 7 * e * c, -5), (56 * c, 56 * s, 3), w=3.6) for e in (1, -1)]
    piece = M.join(*petals, ring(20, 5, 13), ring(11, 3.4, 9, z=-5), M.spike((0, 0, 4), (0, 0, -9), 5, 5))
    d = M.relaxed(120, 405, rounds=14, jitter=0.7)
    d = d[thicket(d, 405) + 0.2 * rng.normal(size=len(d)) > -0.05]
    R = level(d)
    return piece, d * RADIUS, R, same(rng.uniform(1.2, 2.4, len(d))), lambda phase: toward(R, phase, 0.85)


def watchers():
    """Pairs of eyes, all following something that is going round behind you."""
    rng = np.random.default_rng(407)
    piece = M.join(ring(30, 5.5, 18), ring(16, 4.5, 12, z=-15), M.spike((0, 0, -10), (0, 0, -30), 7.5, 6, shoulder=0.75),
                   *(M.strut((29 * math.cos(a), 29 * math.sin(a), 0), (16 * math.cos(a), 16 * math.sin(a), -15), 2.6, sides=3) for a in np.arange(12) * TAU / 12))
    d, size = [], []
    for p in M.relaxed(62, 407, rounds=12, jitter=0.9):
        if thicket(p[None], 407)[0] < -0.35:
            continue
        k = rng.choice([1.1, 1.5, 2.1, 3.0], p=[0.3, 0.35, 0.25, 0.1])
        lean = W.unit(upright(p) + 0.25 * heading(p, rng.uniform(0, 6.28)))
        d.append(row(p, lean, 2, 0.068 * k))
        size += [k, k]
    d = np.concatenate(d)
    R = level(d)
    return piece, d * RADIUS, R, same(size), lambda phase: toward(R, phase, 0.95)


def compasses():
    """Compasses, their needles all hunting for a north that will not stay where it is."""
    rng = np.random.default_rng(409)
    needle = lambda e: outward(np.concatenate([M.fan([(-7 * 1, 0, 0), (0, 0, -4), (0, 34 * e, 0)]), M.fan([(0, 0, -4), (7, 0, 0), (0, 34 * e, 0)]),
                                               M.fan([(7, 0, 0), (0, 0, 4), (0, 34 * e, 0)]), M.fan([(0, 0, 4), (-7, 0, 0), (0, 34 * e, 0)]),
                                               M.fan([(0, 0, -4), (-7, 0, 0), (0, 0, 4), (7, 0, 0)])]))
    piece = M.join(ring(44, 5.5, 22), ring(38, 2.6, 22), needle(1), bar((-4.5, -5), (0, -34), (4.5, -5), w=3.2), ring(7, 3.4, 8, z=-5))
    d = M.relaxed(110, 409, rounds=20, jitter=0.6)
    d = d[thicket(d, 409) + 0.2 * rng.normal(size=len(d)) > -0.15]
    R = level(d)
    own = rng.uniform(-0.12, 0.12, len(d))

    def turn(phase):
        a = TAU * phase
        n = W.unit(np.array([0.9 * math.cos(a), 0.55 * math.sin(2 * a), 0.9 * math.sin(a)]))
        return about((0, 0, 1), np.arctan2(-(R[:, :, 0] @ n), R[:, :, 1] @ n) + own * np.sin(4 * a + own * 90))
    return piece, d * RADIUS, R, same(rng.uniform(1.2, 2.4, len(d))), turn


def brollies():
    """A crowd of umbrellas in the rain, seen from above, each being twirled."""
    rng = np.random.default_rng(411)
    out = [M.spike((0, 0, -18), (0, 0, -30), 3.5, 4)]
    tip = [np.array([54 * math.cos(a), 54 * math.sin(a), 8.0]) for a in np.arange(8) * TAU / 8]
    for a, b in zip(tip, tip[1:] + tip[:1]):
        out += [bar((0, 0, -18), a * (0.55, 0.55, 0) + [0, 0, -10], a, w=4.0), bar(a, (a + b) * (0.445, 0.445, 0.5) + [0, 0, -1], b, w=4.6),
                bar(a * (0.5, 0.5, 0) + [0, 0, -11], (a + b) * (0.24, 0.24, 0) + [0, 0, -11], b * (0.5, 0.5, 0) + [0, 0, -11], w=2.4)]
    d = M.relaxed(170, 411, rounds=10, jitter=0.8)
    d = d[thicket(d, 411) + 0.2 * rng.normal(size=len(d)) > -0.05]
    n, own, way = len(d), rng.uniform(0, 6.28, len(d)), rng.choice([-1, 1], len(d))
    R = spun(seated(W.unit(d + 0.12 * rng.normal(size=d.shape))), rng.uniform(0, 6.28, n))

    def turn(phase):                                           # whole turns only: the loop's last key blends straight to its first
        a = TAU * phase
        return np.column_stack([0.10 * np.sin(2 * a + own), 0.10 * np.cos(a + own), way * a + own])
    return M.join(*out), d * RADIUS, R, same(rng.uniform(1.1, 2.0, n)), turn


def carillon():
    """Bells rung in rounds: every row swings one after another, down the row and back to its head."""
    rng = np.random.default_rng(413)
    prof = [(0, -8), (10, -12), (15, -22), (17, -42), (22, -58), (31, -70)]
    side = lambda e: bar(*((e * r, y) for r, y in prof), w=5)
    piece = M.join(side(1), side(-1), bar((-31, -70), (-16, -73), (16, -73), (31, -70), w=6), bar((-18, -48), (18, -48), w=3), bar((-14, 0), (14, 0), w=7), bar((0, 0), (0, -9), w=5),
                   bar((0, -30), (0, -78), w=3.4), M.place(M.icosphere(0)[0][M.icosphere(0)[1]] * 7.5, None, (0, -82, 0)))
    d, turnof = [], []
    for p in M.relaxed(20, 413, rounds=24, jitter=0.5):
        n = int(rng.integers(4, 8))
        d.append(row(p, upright(p), n, 0.132))
        turnof += (np.arange(n) / n + rng.uniform(0, 1)).tolist()
    d, turnof = np.concatenate(d), np.array(turnof)
    return piece, d * RADIUS, level(d), same(np.full(len(d), 1.75)), lambda phase: about((0, 0, 1), 0.55 * np.sin(TAU * (3 * phase - turnof)))


def mobiles():
    """Hanging mobiles: arms under arms, a leaf at each end, every arm drifting round at its own pace."""
    rng = np.random.default_rng(415)
    leaf = lambda x, y, k: outline([(x, y), (x + 9 * k, y - 11 * k), (x + 7 * k, y - 26 * k), (x, y - 36 * k), (x - 7 * k, y - 26 * k), (x - 9 * k, y - 11 * k)], 4.2)
    piece = M.join(M.tube([(-62, -4, 0), (-30, 3, 0), (0, 5, 0), (34, 2, 0), (54, -5, 0)], 4.6, sides=4), bar((0, 5), (0, 46), w=3), bar((-62, -4), (-62, -16), w=2.6),
                   bar((54, -5), (54, -12), w=2.6), leaf(-62, -16, 1.0), leaf(54, -12, 0.72))
    d, size, way, own = [], [], [], []
    for p in M.relaxed(34, 415, rounds=16, jitter=0.7):
        y = W.unit(upright(p) - p * (p @ upright(p)))
        s, k = 0.11, rng.uniform(1.4, 2.0)
        for i in range(int(rng.integers(2, 6))):
            d.append(W.unit(p + y * s))
            size.append(k)
            way.append(rng.choice([-1, 1]))
            own.append(rng.uniform(0, 6.28))
            s -= 0.040 * k
            k *= rng.uniform(0.74, 0.92)
    d, way, own = np.array(d), np.array(way), np.array(own)
    return piece, d * RADIUS, level(d), same(size), lambda phase: about((0, 1, 0), way * TAU * phase + own + 0.4 * np.sin(TAU * phase + own))


def dominoes():
    """Long winding rows of dominoes, going down one after another, and then, one after another, getting up."""
    rng = np.random.default_rng(417)
    piece = M.join(outline([(-5, 0), (5, 0), (5, 62), (-5, 62)], 3.6), M.place(outline([(-5, 0), (5, 0), (5, 62), (-5, 62)], 3.6), None, (0, 0, 26)),
                   *(M.strut((x, y, 0), (x, y, 26), 3.6) for x in (-5, 5) for y in (0, 62)), M.strut((-5, 31, 0), (-5, 31, 26), 2.4))
    d, up, when = [], [], []
    for p in M.relaxed(13, 417, rounds=24, jitter=0.6):
        q, w, bend, n = p, heading(p, rng.uniform(0, 6.28)), 0.0, int(rng.integers(20, 34))
        start = rng.uniform(0, 1)
        for i in range(n):
            bend = 0.9 * bend + 0.035 * rng.normal()
            w = W.unit(w + np.cross(q, w) * bend)
            q = W.unit(q + w * 0.040)
            w = W.unit(w - q * (w @ q))
            d.append(q)
            up.append(np.cross(q, w))                          # y, so that x runs along the row
            when.append(start + 0.36 * i / n)
    d, up, when = np.array(d), np.array(up), np.array(when)
    ease = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
    R = seated(d, up)

    def turn(phase):
        t = np.mod(phase - when, 1.0)
        return about((0, 0, 1), 1.12 * (ease(t / 0.07) - ease((t - 0.52) / 0.12)))
    return piece, d * RADIUS, R, same(np.full(len(d), 1.9)), turn


def kites():
    """Kites on a good day, all leaning on the same wind, nodding, with their tails out behind them."""
    rng = np.random.default_rng(419)
    s = np.linspace(0, 1, 12)
    tail = np.column_stack([13 * np.sin(s * 11) * s ** 0.6, -52 - 118 * s, 0 * s])
    bows = [outline([(x - 8, y + 5), (x + 8, y - 5), (x + 8, y + 5), (x - 8, y - 5)], 2.8) for x, y, _z in tail[[4, 7, 10]]]
    piece = M.join(outline([(0, 46), (34, 8), (0, -52), (-34, 8)], 5.5), bar((0, 46), (0, -52), w=3.4), bar((-34, 8), (34, 8), w=3.4), M.tube(tail, 3.4, 3.4, up=(0, 0, 1), sides=3), *bows)
    d = M.relaxed(90, 419, rounds=16, jitter=0.8)
    d = d[thicket(d, 419) + 0.25 * rng.normal(size=len(d)) > -0.2]
    n, own, gust = len(d), rng.uniform(0, 1.4, len(d)), d @ np.array([3.0, 1.0, -2.2])
    R = spun(level(d), rng.uniform(-0.75, -0.25, n))
    return piece, d * RADIUS, R, same(rng.uniform(1.3, 2.5, n)), lambda phase: np.column_stack(
        [0.22 * np.sin(2 * TAU * phase - gust + own), 0.20 * np.sin(TAU * phase - gust), 0.24 * np.sin(2 * TAU * phase - gust + own + 1.2) + 0.08 * np.sin(5 * TAU * phase + 4 * own)])


def cranes():
    """Tower cranes over a town that is never finished, slewing about, each with something on its hook."""
    rng = np.random.default_rng(421)
    z, out = 7, []
    for x in (-7, 7):
        out += [bar((x, -150, 0), (x, 62, 0), w=3.6)]
    ys = np.arange(-150, 60, 21)
    out += [bar((-7 if i % 2 else 7, a, 0), (7 if i % 2 else -7, a + 21, 0), w=2.6) for i, a in enumerate(ys)]
    out += [bar((-46, 62, 0), (122, 62, 0), w=4), bar((7, 76, 0), (118, 72, 0), w=3), bar((0, 62, 0), (0, 98, 0), w=4), bar((0, 98, 0), (74, 74, 0), w=2.4), bar((0, 98, 0), (-44, 63, 0), w=2.4)]
    out += [bar((x, 62, 0), (x + 7, 75, 0), (x + 14, 62, 0), w=2.4) for x in range(8, 108, 14)]
    out += [M.strut((-46, 50, 0), (-32, 50, 0), 20, 14, up=(0, 1, 0)), bar((88, 62, 0), (88, 6, 0), w=2.4), outline([(76, -8), (100, -8), (100, 4), (76, 4)], 3.6), bar((88, 6), (76, 4), w=2.2), bar((88, 6), (100, 4), w=2.2)]
    d = M.relaxed(84, 421, rounds=14, jitter=0.9)
    d = d[thicket(d, 421) + 0.25 * rng.normal(size=len(d)) > -0.1]
    n, own, base = len(d), rng.uniform(0, 6.28, len(d)), rng.choice([0.0, math.pi], len(d)) + rng.uniform(-0.5, 0.5, len(d))
    return M.join(*out), d * RADIUS, level(d), same(rng.uniform(0.95, 1.2, n)), lambda phase: about((0, 1, 0), base + 0.8 * np.sin(TAU * phase + own) + 0.25 * np.sin(2 * TAU * phase + 2 * own))


MOVING_WALLS = {"Pendulums": pendulums, "Weathercocks": weathercocks, "Sunflowers": sunflowers, "Watchers": watchers, "Compasses": compasses,
                "Brollies": brollies, "Carillon": carillon, "Mobiles": mobiles, "Dominoes": dominoes, "Kites": kites, "Cranes": cranes}
