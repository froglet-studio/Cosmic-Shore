"""Walls drawn as crowds of one thing with a name: beasts on a cave's wall, hands, starfish, sliced fruit, a drawer of beetles.
They return what membranes.py says. All are quiet, open drawings in thin bars; six of them move, each piece about its own middle."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .membranes import RADIUS, STILL, heading, seated, thicket
from .moving_walls import TAU, about, bar, level, outline, ring, row, same
from .walls import upright

IN = (0, 0, 1)


def smoothed(points, n=3):
    """A closed curve through the points, n steps to each."""
    p = np.array(points, float)
    a, b, c, d = np.roll(p, 1, 0), p, np.roll(p, -1, 0), np.roll(p, -2, 0)
    t = (np.arange(n) / n)[:, None, None]
    q = 0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)
    return q.transpose(1, 0, 2).reshape(-1, p.shape[1])


def shifted(points, at=(0, 0), k=1.0):
    return [(x * k + at[0], y * k + at[1]) for x, y in points]


def spread(n, seed, clump=-0.3, noise=0.25, jitter=0.6):
    """Places in loose crowds, with bare wall between."""
    rng = np.random.default_rng(seed)
    d = M.relaxed(n, seed, rounds=18, jitter=jitter)
    return d[thicket(d, seed) + noise * rng.normal(size=len(d)) > clump], rng


def lying(d, rng):
    return seated(d, np.array([heading(p, a) for p, a in zip(d, rng.uniform(0, TAU, len(d)))]))


def herds():
    """The wall of a painted cave: a bull, a horse and a deer with all its antlers, running, over and over."""
    bull = [(-78, 8), (-70, 34), (-44, 44), (-12, 42), (18, 56), (44, 50), (62, 40), (84, 26), (90, 12), (78, 8), (62, 14), (50, 2), (52, -26), (66, -46), (56, -48), (40, -28), (32, -8), (-6, -12), (-34, -6), (-44, -28), (-62, -46), (-70, -42), (-58, -24), (-62, -4), (-74, -2)]
    horse = [(-60, 14), (-48, 30), (-20, 28), (8, 32), (30, 54), (46, 72), (54, 66), (74, 48), (68, 42), (50, 46), (42, 24), (40, 4), (62, -14), (74, -32), (66, -34), (46, -16), (28, -4), (-8, -4), (-34, 0), (-48, -18), (-72, -30), (-74, -24), (-58, -8), (-56, 2)]
    deer = [(-46, 14), (-36, 26), (-6, 22), (16, 28), (28, 50), (34, 62), (44, 62), (58, 50), (44, 46), (38, 26), (32, 6), (46, -14), (44, -38), (38, -38), (36, -14), (20, 0), (-8, -4), (-28, 0), (-36, -18), (-52, -36), (-56, -32), (-46, -12), (-48, 4)]
    b, h, e = (-96, -34), (98, -62), (30, 70)
    piece = M.join(outline(smoothed(shifted(bull, b), 2), 5.5), bar(*shifted([(66, 40), (84, 52), (92, 70)], b), w=4.5), bar(*shifted([(54, 46), (64, 62), (62, 80)], b), w=4.5), bar(*shifted([(-78, 10), (-94, 2), (-98, -18)], b), w=4),
                   outline(smoothed(shifted(horse, h, 0.9), 2), 5), bar(*shifted([(-60, 14), (-82, 18), (-92, 4)], h, 0.9), w=4),
                   outline(smoothed(shifted(deer, e, 0.95), 2), 5), *(bar(*shifted(s, e, 0.95), w=3.6) for s in ([(36, 62), (22, 84), (30, 106), (22, 122)], [(26, 80), (10, 92)], [(29, 100), (44, 112)], [(44, 62), (52, 84), (68, 96)], [(51, 82), (44, 100)])))
    d, rng = spread(52, 501, -0.5)
    return piece, d * RADIUS, level(d), same(rng.uniform(1.15, 1.6, len(d))), STILL(len(d))


def hands():
    """Hands put up on a cave's wall by everybody who was there, large ones and small ones."""
    p = [(-20, -44), (-26, -12), (-50, 4), (-58, 18), (-50, 24), (-28, 12), (-27, 36), (-31, 66), (-22, 69), (-14, 40), (-8, 42), (-7, 80), (3, 80), (6, 42), (12, 40), (20, 72), (29, 69), (24, 34), (30, 24), (44, 48), (52, 43), (38, 8), (30, -16), (24, -44)]
    a = np.linspace(0, TAU, 11)[1:-1] - math.pi / 2
    mist = M.join(*(M.strut((r * math.cos(t), 14 + 1.12 * r * math.sin(t), 0), ((r + 15) * math.cos(t), 14 + 1.12 * (r + 15) * math.sin(t), 0), 3.6, sides=3) for r, off in ((82, 0.0), (100, 0.31)) for t in a + off))
    d, rng = spread(230, 503, -0.05, 0.2)
    lean = np.array([upright(q) + 0.45 * rng.normal(size=3) for q in d])
    return M.join(outline(smoothed(p, 2), 5), mist), d * RADIUS, seated(d, lean), same(rng.choice([0.7, 0.95, 1.2], len(d))), STILL(len(d))


def starfish():
    """Starfish on a rock at low water, each with its five arms a little bent, and beads down the back of every one."""
    s = []
    for k in range(5):
        a, c = TAU * k / 5, (0.35, -0.25, 0.3, -0.4, 0.1)[k]
        line = [(r * math.cos(a + c * (r / 74) ** 2), r * math.sin(a + c * (r / 74) ** 2), -9 * (1 - r / 90)) for r in (8, 30, 54, 80)]
        s.append(M.tube(line, 25, 13, up=IN, sides=5, taper=lambda t: 1.15 - 0.2 * t - 0.8 * t ** 3))
        s += [M.strut(np.array(q) - (0, 0, 5), np.array(q) - (0, 0, 13), 7 * w, sides=4, pinch=0.4) for q, w in zip(line[1:3], (1, 0.75))]
    d, rng = spread(330, 505, -0.05, 0.25, 0.7)
    return M.join(*s), d * RADIUS, lying(d, rng), same(rng.uniform(0.55, 1.35, len(d))), STILL(len(d))


def slices():
    """Oranges and lemons cut across, wheels of them, hung up to dry and turning."""
    n = 9
    s = [ring(82, 7, 30), ring(70, 3.5, 26), ring(9, 4, 8)]
    for k in range(n):
        a, b = TAU * k / n + 0.05, TAU * (k + 1) / n - 0.05
        s.append(outline([(14 * math.cos((a + b) / 2), 14 * math.sin((a + b) / 2)), (62 * math.cos(a), 62 * math.sin(a)), (66 * math.cos((a + b) / 2), 66 * math.sin((a + b) / 2)), (62 * math.cos(b), 62 * math.sin(b))], 3.6))
        if k % 2:
            m = (a + b) / 2
            s.append(M.strut((24 * math.cos(m), 24 * math.sin(m), 0), (38 * math.cos(m), 38 * math.sin(m), 0), 6, sides=4, pinch=0.3))
    d = M.relaxed(150, 507, rounds=20, jitter=0.5)
    rng = np.random.default_rng(507)
    late = rng.uniform(0, TAU, len(d))
    return M.join(*s), d * RADIUS, lying(d, rng), same(rng.uniform(0.6, 1.25, len(d))), lambda phase: about((1, 0, 0), 0.75 * np.sin(TAU * phase + late))


def fishbones():
    """What the cats left: backbones with their ribs on, a head at one end and a tail at the other."""
    spine = lambda x: 9 * math.sin(x / 46)
    s = [bar(*((x, spine(x)) for x in range(-78, 62, 14)), w=5)]
    for i, x in enumerate(range(-52, 46, 11)):
        h = 34 * math.sin(math.pi * (x + 74) / 150)
        s += [bar((x, spine(x)), (x - 9, spine(x) + e * h * 0.6), (x - 20, spine(x) + e * h), w=3.4) for e in (-1, 1)]
    y = spine(48)
    s += [outline(smoothed([(48, y + 22), (72, y + 17), (98, y - 2), (84, y - 8), (94, y - 14), (70, y - 24), (48, y - 22), (56, y)], 2), 4.5), ring(6, 3.4, 8, at=(73, y + 3))]
    y = spine(-78)
    s += [bar((-76, y), (-94, y + e * k), w=3.8) for e in (-1, 1) for k in (10, 22, 34)]
    d, rng = spread(200, 509, -0.2, 0.3, 0.7)
    return M.join(*s), d * RADIUS, lying(d, rng), same(rng.uniform(0.85, 1.75, len(d))), STILL(len(d))


def beetles():
    """A collector's drawers: beetles in level rows, sizes in order, every leg set straight."""
    s = [outline(smoothed([(0, -58), (-22, -44), (-28, -12), (-22, 14), (0, 18), (22, 14), (28, -12), (22, -44)], 2), 4.6), bar((0, -56), (0, 17), w=3.6),
         outline(smoothed([(-20, 20), (-18, 34), (0, 40), (18, 34), (20, 20)], 2), 4.4), ring(9.5, 4, 8, at=(0, 49))]
    for e in (-1, 1):
        s += [bar((e * 21, 12), (e * 40, 26), (e * 46, 48), w=3.8), bar((e * 27, -10), (e * 50, -8), (e * 60, -26), w=3.8), bar((e * 23, -34), (e * 44, -46), (e * 48, -72), w=3.8),
              bar((e * 6, 56), (e * 16, 72), (e * 34, 82), w=3.2), bar((e * 12, -40), (e * 15, 4), w=2.8), bar((e * 4, 57), (e * 9, 66), (e * 2, 72), w=3.4)]
    d, size = [], []
    for i, p in enumerate(M.relaxed(15, 511, rounds=30, jitter=0.35)):
        up = upright(p)
        for j in range(3 + i % 2):
            k = (1.15, 0.95, 0.75, 0.6)[j]
            q = W.unit(p + up * (0.20 - 0.155 * j + 0.012 * j * j))
            r = row(q, up, 5 + (i + j) % 2 + (j > 1), 0.125 * k)
            d.append(r)
            size += [k] * len(r)
    d = np.concatenate(d)
    return M.join(*s), d * RADIUS, level(d), same(size), STILL(len(d))


def autumn():
    """Maple leaves coming down with no wind, each rocking from side to side the way they do."""
    half = [(0, 74), (9, 56), (20, 60), (17, 34), (36, 46), (40, 36), (62, 38), (54, 22), (64, 12), (36, -4), (42, -16), (12, -14), (4, -22)]
    s = [outline(half + [(-x, y) for x, y in half[::-1] if x], 4.6), bar((0, 62), (0, -22), (5, -56), w=4), *(bar((0, -16), (e * x, y), w=3.2) for e in (-1, 1) for x, y in ((50, 26), (28, -8)))]
    d = M.relaxed(260, 513, rounds=14, jitter=0.8)
    rng = np.random.default_rng(513)
    d = d[thicket(d, 513) + 0.4 * rng.normal(size=len(d)) > -0.35]
    late, n, w = rng.uniform(0, TAU, len(d)), rng.integers(1, 4, len(d)), rng.uniform(0, TAU, len(d))
    ax = np.column_stack([np.cos(w), np.sin(w), 0 * w])
    return M.join(*s), d * RADIUS, lying(d, rng), same(rng.uniform(0.95, 1.8, len(d))), lambda phase: ax * (0.85 * np.sin(TAU * phase * n + late))[:, None] + about(IN, 0.35 * np.cos(TAU * phase * n + late))


def whales():
    """Pods of whales going the same way, calves beside, each rising and sinking a little at the nose as it swims."""
    body = [(-88, 6), (-60, 16), (-20, 32), (26, 38), (66, 30), (92, 12), (94, 0), (78, -14), (40, -26), (0, -24), (-40, -10), (-72, -2)]
    s = [outline(smoothed(body, 3), 5.5), outline([(-86, 4), (-112, 26), (-128, 28), (-114, 8), (-130, -10), (-112, -10)], 4.6), bar((94, 0), (74, 2), (54, -4), (44, -14), w=3.8), ring(4, 3.2, 6, at=(50, 8)),
         outline([(34, -22), (16, -52), (2, -58), (12, -24)], 4.4), outline([(-28, 28), (-40, 42), (-42, 25)], 4), *(bar((84 - 5 * k, -8 - 3.4 * k), (40 - 9 * k, -20 - 1.2 * k), w=2.4) for k in range(3)),
         M.join(*(bar((60 + 5 * e, 36), (64 + 14 * e, 58), (62 + 26 * e, 62), w=3.2) for e in (-1, 1)))]
    rng = np.random.default_rng(515)
    d, size, late = [], [], []
    for p in M.relaxed(26, 515, rounds=20, jitter=0.5):
        up = upright(p)
        side = np.cross(up, p)
        for k in range(int(rng.integers(3, 6))):
            q = W.unit(p + side * rng.uniform(-0.22, 0.22) + up * (0.17 * (k - 1.8)))
            d.append(q)
            size.append((1.7, 1.3, 0.75, 1.45, 0.85)[k])
            late.append(rng.uniform(0, TAU))
    d, late = np.array(d), np.array(late)
    return M.join(*s), d * RADIUS, level(d), same(size), lambda phase: about(IN, 0.20 * np.sin(TAU * phase * 2 + late)) + about((1, 0, 0), 0.22 * np.cos(TAU * phase * 2 + late))


def puzzle():
    """A jigsaw nobody has finished: the pieces that fit stand still in their places, and the loose ones turn over and over."""
    edge = [(-50, -50), (-12, -50), (-8, -44), (-17, -30), (0, -20), (17, -30), (8, -44), (12, -50)]
    quarter = lambda q, a: [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in q]
    knob = [(x, -100 - y) for x, y in edge]
    p = edge + quarter(knob, math.pi / 2) + quarter(knob, math.pi) + quarter(edge, 3 * math.pi / 2)
    s = M.join(outline(p, 5.5))
    rng = np.random.default_rng(517)
    d, y, loose = [], [], []
    for p in M.relaxed(20, 517, rounds=30, jitter=0.35):
        up = W.unit(heading(p, rng.uniform(0, TAU)))
        side = np.cross(up, p)
        for i in range(-2, 3):
            for j in range(-2, 3):
                r = rng.random() + 0.16 * (i * i + j * j)
                if r > 1.35:
                    continue
                out = r > 0.95
                k = 1.0 + 0.32 * out
                d.append(W.unit(p + (side * i + up * j) * k * 100 / RADIUS))
                y.append(up + side * (rng.normal() if out else 0))
                loose.append(out)
    d, loose = np.array(d), np.array(loose)
    a = rng.uniform(0, TAU, len(d))
    ax = np.column_stack([np.cos(a), np.sin(a), 0 * a]) * loose[:, None]
    return s, d * RADIUS, seated(d, np.array(y)), same(np.full(len(d), 1.0)), lambda phase: ax * TAU * phase


def cutlery():
    """A place laid, and laid, and laid: a plate, a fork, a knife and a spoon, for a very large party."""
    s = [ring(48, 5, 26), ring(33, 3.4, 20), bar((-68, -50), (-68, 6), w=6), bar((-79, 48), (-79, 14), (-68, 6), (-57, 14), (-57, 48), w=4), bar((-68, 6), (-68, 48), w=4),
         bar((68, -50), (68, 0), w=6.5), outline([(63, 0), (63, 50), (71, 44), (75, 26), (74, 0)], 4), bar((94, -50), (94, 14), w=5.5), ring(12.5, 4.4, 12, squash=1.45, at=(94, 32))]
    d = M.relaxed(120, 519, rounds=40, jitter=0.15)
    rng = np.random.default_rng(519)
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(1.15, 1.45, len(d))), STILL(len(d))


def planets():
    """Worlds with rings, large ones near and small ones far, a moon going round each."""
    v, t = M.icosphere(1)
    orb = lambda r, at=(0, 0, 0): M.outward(v[t] * r) + np.array(at, float)
    hoop = M.join(ring(66, 6, 30), ring(78, 3.5, 32), ring(54, 3, 26))
    piece = M.join(orb(34), hoop, orb(9, (98, 0, 0)), M.strut((0, 0, -30), (0, 0, -46), 4, sides=3), M.strut((0, 0, 30), (0, 0, 46), 4, sides=3))
    d = M.relaxed(110, 521, rounds=14, jitter=0.7)
    rng = np.random.default_rng(521)
    size = rng.choice([0.45, 0.7, 1.0, 1.7], len(d), p=[0.35, 0.3, 0.25, 0.1])
    lean = np.array([_tilt(a, b) for a, b in zip(rng.uniform(0, TAU, len(d)), rng.uniform(0.7, 1.3, len(d)))])
    n = rng.choice([-2, -1, 1, 2, 3], len(d))
    return piece, d * RADIUS, lying(d, rng) @ lean, same(size), lambda phase: about(IN, TAU * phase * n)


def _tilt(a, b):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[1, 0, 0], [0, math.cos(b), -math.sin(b)], [0, math.sin(b), math.cos(b)]])


def germs():
    """Bacteria on a slide, rods with a bunch of tails, each shivering on the spot and now and then turning end for end."""
    a = np.linspace(-math.pi / 2, math.pi / 2, 7)
    rod = [(34 + 18 * math.cos(t), 18 * math.sin(t)) for t in a] + [(-34 - 18 * math.cos(t), -18 * math.sin(t)) for t in a]
    tail = lambda y, k, q: bar(*((-52 - 11 * i, y + 0.7 * y * i / 4 + 7 * math.sin(i * 1.25 + q)) for i in range(k)), w=2.8)
    s = [outline(rod, 5), *(M.strut((x, y, 0), (x + 9, y + 3, 0), 5.5, sides=4) for x, y in ((-26, -6), (-6, 4), (14, -4), (28, 6))), tail(-9, 8, 0), tail(0, 10, 2), tail(9, 8, 4),
         *(bar((x, e * 18), (x + 4, e * 30), w=2.4) for x in range(-30, 40, 15) for e in (-1, 1))]
    d, rng = spread(300, 523, -0.1, 0.35, 0.9)
    late, n = rng.uniform(0, TAU, len(d)), rng.integers(3, 6, len(d))
    flip = rng.choice([0, 0, 1, -1], len(d))
    return M.join(*s), d * RADIUS, lying(d, rng), same(rng.uniform(0.95, 1.8, len(d))), lambda phase: about(IN, 0.16 * np.sin(TAU * phase * n + late) + flip * (TAU * phase + np.sin(TAU * phase + late) - np.sin(late)))


def wheat():
    """Wheat, ripe, leaning all one way as each gust goes over it."""
    s = [bar((0, -110), (0, -40), (0, 74), w=4)]
    for i, y in enumerate(range(-6, 74, 13)):
        for e in (-1, 1):
            s.append(outline([(e * 2, y), (e * 14, y + 8), (e * 13, y + 25), (e * 4, y + 15)], 3.8))
            s.append(bar((e * 13, y + 24), (e * (21 - i), y + 62), w=2.3))
    s.append(outline([(0, 72), (7, 84), (0, 100), (-7, 84)], 3.8))
    s += [bar((0, -70), (e * 22, -40), (e * 34, -62), w=3.4) for e in (-1, 1)]
    d, rng = spread(330, 525, -0.15, 0.2, 0.7)
    late = d @ W.unit(np.array([0.8, 0.1, -0.5])) * 3.0
    return M.join(*s), d * RADIUS, level(d), same(rng.uniform(0.95, 1.5, len(d))), lambda phase: about(IN, -0.18 + 0.26 * np.sin(2 * TAU * phase - late) + 0.10 * np.sin(3 * TAU * phase - 2.1 * late))


def geckos():
    """Geckos going up a wall after dark, every toe spread, each tail in its own curl."""
    s = [outline(smoothed([(0, 84), (-14, 66), (-8, 48), (-16, 24), (-13, -4), (-6, -28), (2, -54), (18, -72), (36, -66), (40, -72), (20, -84), (2, -72), (6, -30), (14, -4), (16, 24), (8, 48), (14, 66)], 2), 4.6), bar((0, 44), (0, -16), w=2.8), *(ring(3.4, 2.8, 6, at=(x, 68)) for x in (-7, 7))]
    for e, y, k in ((-1, 34, 1), (1, 34, -0.2), (-1, -8, -0.8), (1, -8, 0.6)):
        foot = np.array([e * 48, y + 26 * k])
        s.append(bar((e * 13, y), (e * 30, y - 9 * (1 if y < 0 else -1)), tuple(foot), w=4.4))
        s += [bar(tuple(foot), tuple(foot + 13 * np.array([e * math.cos(t), math.sin(t)])), w=3.4) for t in np.linspace(-1.25, 1.25, 5) + 0.4 * k]
    d, rng = spread(190, 527, -0.1, 0.3, 0.7)
    lean = np.array([upright(q) + 0.55 * rng.normal(size=3) for q in d])
    return M.join(*s), d * RADIUS, seated(d, lean), same(rng.uniform(0.85, 1.6, len(d))), STILL(len(d))


CROWDS = {"Herds": herds, "Hands": hands, "Starfish": starfish, "Slices": slices, "Fishbones": fishbones, "Beetles": beetles, "Autumn": autumn,
          "Whales": whales, "Puzzle": puzzle, "Cutlery": cutlery, "Planets": planets, "Germs": germs, "Wheat": wheat, "Geckos": geckos}
