"""Walls that are one long picture going all the way round, some of them travelling: a train, a caravan, a file of animals, a sea serpent, a dog
with too much middle. Five bands stand on the wall, one above another. A band is one piece of a picture set eight (or six) times round the pole,
and its pieces turn about the cell's own middle, so the picture goes round and never comes apart. LOOPS holds how long each takes, in seconds."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .membranes import RADIUS, STILL
from .moving_walls import TAU, about, same

BANDS = (0.0, 26.0, -26.0, 50.0, -50.0)                                                  # degrees up the wall


# ── strokes: (points, closed, width). A figure is a list of them, facing right, its feet on y = 0 ───────────────────────

def line(*points, w=5.0):
    return [(np.array(points, float), False, w)]


def soft(*points, w=5.0, closed=False, n=3):
    """A curve through the points."""
    p = np.array(points, float)
    q = np.concatenate([[p[-1]], p, p[:2]]) if closed else np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for t in np.arange(n) / n:
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [(np.array(out if closed else out + [p[-1]]), closed, w)]


def shape(*points, w=5.0):
    return [(np.array(points, float), True, w)]


def ringed(x, y, r, w=5.0, n=12, squash=1.0):
    a = np.arange(n) * TAU / n
    return [(np.column_stack([x + r * np.cos(a), y + squash * r * np.sin(a)]), True, w)]


def wheel(x, y, r, spokes=6, w=4.6):
    s = ringed(x, y, r, w, max(10, int(r / 2.4)))
    for a in np.arange(spokes) * math.pi / spokes + 0.2:
        s += line((x - r * math.cos(a), y - r * math.sin(a)), (x + r * math.cos(a), y + r * math.sin(a)), w=2.8)
    return s


def put(strokes, x=0.0, y=0.0, k=1.0, flip=False, turn=0.0):
    c, s = math.cos(turn), math.sin(turn)
    out = []
    for p, closed, w in strokes:
        q = p * k * np.array([-1 if flip else 1, 1])
        out.append((np.column_stack([x + c * q[:, 0] - s * q[:, 1], y + s * q[:, 0] + c * q[:, 1]]), closed, w))
    return out


def band(strokes, times, bands=BANDS, still=False):
    """The picture's piece on its cylinder, and its places. Every line is cut short enough to lie on the curve."""
    R, tubes = RADIUS, []
    for p, closed, w in strokes:
        q = np.concatenate([p, p[:1]]) if closed else p
        cut = [q[:1]]
        for a, b in zip(q, q[1:]):
            n = max(1, math.ceil(abs(b[0] - a[0]) / 70.0))
            cut.append(a + (b - a) * (np.arange(1, n + 1) / n)[:, None])
        q = np.concatenate(cut)
        q = q[:-1] if closed else q
        q = q[np.r_[True, np.linalg.norm(np.diff(q, axis=0), axis=1) > 0.2]]
        tubes.append(M.tube(np.column_stack([q, 0 * q[:, 0]]), 1.35 * w, 1.35 * w, up=(0, 0, 1), sides=3 if closed or w < 4 else 4, closed=closed))
    flat = M.join(*tubes).reshape(-1, 3)
    a, r = flat[:, 0] / R, R + flat[:, 2]
    piece = np.column_stack([r * np.sin(a), flat[:, 1], r * np.cos(a)]).reshape(-1, 3, 3)
    at, turn0, size = [], [], []
    for j, deg in enumerate(bands):
        h = math.radians(deg)
        for i in range(times):
            at.append((0, R * math.sin(h), 0))
            turn0.append(TAU * (i + 0.37 * j) / times)
            size.append(math.cos(h))
    c, s = np.cos(turn0), np.sin(turn0)
    o, one = 0 * c, 0 * c + 1
    frames = np.stack([np.stack([c, o, s], 1), np.stack([o, one, o], 1), np.stack([-s, o, c], 1)], 1)
    n = len(at)
    return piece, np.array(at, float), frames, same(np.array(size)), STILL(n) if still else lambda phase: about((0, 1, 0), np.full(n, TAU * phase))


def span(times):
    return TAU * RADIUS / times


# ── who is in the pictures ──────────────────────────────────────────────────────────────────────────────────────────────

def man(step=0.0, arms=((10, 34), (18, 44)), hat=None):
    """Seventy high, walking."""
    s = ringed(1, 63, 7.5, 4.2, 9) + line((0, 55), (-1, 28), w=6)
    s += line((-1, 28), (9 + 4 * step, 15), (13 + 6 * step, 0), (19 + 6 * step, 0), w=4.4) + line((-1, 28), (-5, 14), (-16 - 5 * step, 3), (-12 - 5 * step, -1), w=4.4)
    s += line((0, 50), *arms, w=4)
    if hat == "tall":
        s += shape((-7, 69), (-6, 84), (8, 84), (9, 69), w=3.6)
    elif hat == "cone":
        s += line((-9, 68), (2, 90), (11, 67), w=3.8)
    elif hat == "helm":
        s += line((-8, 64), (-6, 74), (3, 82), (10, 72), (11, 62), w=3.8)
    return s


def horse(gait=0, tack=True):
    """A hundred and ten long. gait 0 at a gallop, 1 trotting, 2 walking."""
    s = soft((-50, 60), (-46, 76), (-24, 78), (4, 74), (24, 80), (38, 100), (50, 116), (58, 114), (74, 94), (70, 86), (56, 92), (46, 78), (40, 58), (24, 50), (-8, 52), (-32, 48), closed=True, w=5.2)
    s += line((48, 114), (46, 126), (55, 117), w=3.6) + ringed(60, 104, 2.4, 2.6, 5) + soft((-50, 72), (-68, 78), (-84, 66), (-94, 70), w=5)
    s += [q for k in range(4) for q in line((44 - 7 * k, 112 - 9 * k), (32 - 7 * k, 112 - 9 * k), w=3)]
    legs = (((36, 56), (62, 46), (80, 56)), ((30, 52), (52, 34), (74, 34)), ((-36, 52), (-56, 34), (-82, 30)), ((-42, 58), (-70, 46), (-92, 48))), \
           (((36, 54), (54, 38), (46, 16), (52, 14)), ((26, 50), (24, 26), (16, 2), (23, 0)), ((-34, 50), (-28, 28), (-16, 4), (-9, 4)), ((-42, 54), (-54, 32), (-66, 14), (-60, 9))), \
           (((36, 54), (42, 28), (42, 2), (49, 0)), ((28, 50), (22, 26), (14, 2), (21, 0)), ((-34, 50), (-34, 28), (-26, 2), (-19, 0)), ((-42, 54), (-48, 30), (-56, 2), (-49, 0)))
    for leg in legs[gait]:
        s += line(*leg, w=4.8)
    return s + (line((62, 92), (30, 88), (10, 92), w=2.8) if tack else [])


def rider(arm=((14, 104), (30, 96)), helm=True):
    s = ringed(-2, 128, 8, 4.2, 9) + line((-4, 119), (-6, 82), w=6.4) + line((-5, 82), (14, 66), (10, 44), (18, 42), w=4.6) + line((-4, 112), *arm, w=4.2)
    return s + (line((-11, 128), (-3, 144), (8, 130), w=3.8) + line((8, 132), (8, 122), w=3) if helm else [])


def camel(pack=0):
    s = soft((-52, 62), (-50, 84), (-34, 90), (-18, 118), (0, 92), (14, 90), (28, 84), (40, 74), (58, 82), (64, 112), (70, 122), (88, 118), (96, 110), (92, 104), (80, 106), (74, 90), (68, 66), (52, 54), (24, 58), (-24, 56), closed=True, w=5.2)
    s += ringed(78, 114, 2.2, 2.6, 5) + line((68, 120), (64, 128), (72, 124), w=3.2) + soft((-52, 80), (-60, 66), (-58, 50), w=3.8)
    for a, b, c in (((40, 58), (46, 30), (48, 0)), ((30, 58), (24, 30), (18, 0)), ((-34, 58), (-28, 30), (-22, 0)), ((-46, 62), (-52, 32), (-56, 0))):
        s += line(a, b, c, (c[0] + 8, 0), w=4.8)
    if pack == 1:
        s += put(rider(((12, 106), (34, 98)), False), -20, 26, 0.86) + soft((-30, 148), (-20, 146), (-10, 134), w=4) + soft((-30, 138), (-40, 122), (-46, 108), w=3.6)
    elif pack == 2:
        s += [q for x in (-38, 4) for q in soft((x - 14, 92), (x - 14, 68), (x, 62), (x + 14, 68), (x + 14, 92), closed=True, w=4)] + line((-46, 100), (-18, 128), (12, 98), w=3.6) + ringed(-18, 134, 8, 3.6, 8)
    elif pack == 3:
        s += line((-46, 96), (-46, 140), (-18, 162), (12, 140), (12, 96), w=4) + soft((-46, 140), (-32, 132), (-18, 140), (-4, 132), (12, 140), w=3.4) + line((-18, 162), (-18, 172), w=3.4) + line((-18, 138), (-18, 100), w=3)
    return s


def bird(k=1.0, wing=0):
    s = soft((-26, 2), (-10, 12), (10, 14), (18, 22), (28, 20), (30, 14), (24, 8), (14, -2), (-6, -6), closed=True, w=4) + line((30, 16), (40, 12), w=3.2) + ringed(24, 16, 1.8, 2.2, 5)
    return s + (soft((-8, 8), (-22, 34), (-2, 30), (8, 12), w=3.8) if wing else soft((-18, 2), (0, 6), (10, 2), w=3))


def meander(x0, x1, y, k=16.0, w=4.0):
    """A key pattern between x0 and x1, whole steps of it."""
    n = max(1, round((x1 - x0) / (4 * k)))
    u = (x1 - x0) / (4 * n)
    out = []
    for i in range(n):
        x = x0 + 4 * u * i
        out += line((x, y), (x, y + 2.6 * k), (x + 3 * u, y + 2.6 * k), (x + 3 * u, y + 0.9 * k), (x + 1.5 * u, y + 0.9 * k), (x + 1.5 * u, y + 1.7 * k), (x + 2.2 * u, y + 1.7 * k), w=w) + line((x, y), (x + 4 * u, y), w=w)
    return out


# ── the walls ───────────────────────────────────────────────────────────────────────────────────────────────────────────

def nightmail():
    """The night mail: an engine, its coal, the sorting carriages with somebody at every window, and its own smoke."""
    W = span(6); h = W / 2
    s = line((-h, -62), (h, -62), w=5) + line((-h, -70), (h, -70), w=3.4)
    e = shape((-150, 0), (130, 0), (130, 14), (-150, 14), w=4.4) + shape((-22, 24), (116, 24), (116, 72), (-22, 72), w=5.2) + ringed(116, 48, 24, 4.6, 14) + shape((-78, 14), (-78, 92), (-90, 100), (-14, 100), (-22, 92), (-22, 14), w=5.2) + shape((-66, 58), (-66, 86), (-36, 86), (-36, 58), w=3.6)
    e += line((88, 72), (84, 108), (80, 116), (104, 116), (100, 108), (98, 72), w=4.8) + soft((36, 72), (38, 88), (50, 92), (62, 88), (64, 72), w=4.6) + soft((4, 72), (6, 82), (14, 84), (22, 82), (24, 72), w=4) + line((130, 8), (150, -14), (158, -52), (118, -52), (126, 0), w=4.4) + [q for x in (134, 144) for q in line((x, 2 - 0.9 * (x - 130)), (x - 2, -52), w=3)]
    e += [q for x in (-44, 14, 72) for q in wheel(x, -26, 32, 6)] + wheel(120, -42, 16, 4) + wheel(-104, -42, 16, 4) + line((-44, -40), (72, -40), w=5) + line((72, -40), (108, -14), w=4) + shape((96, -20), (124, -20), (124, 0), (96, 0), w=4) + [q for y in (32, 64) for q in line((-14, y), (112, y), w=2.6)] + ringed(116, 84, 6, 3.6, 8)
    s += put(e, 330, 0)
    t = shape((-56, 0), (56, 0), (56, 62), (-56, 62), w=4.8) + soft((-52, 62), (-34, 78), (-10, 74), (10, 84), (34, 74), (52, 62), w=4.6) + [q for x in (-34, 0, 34) for q in wheel(x, -42, 17, 4)] + line((-56, -8), (56, -8), w=3.6)
    s += put(t, 330 - 226, 0) + line((330 - 150, -6), (104 + 56, -6), w=4) + put(put(man(0, ((14, 40), (26, 34)), "cone"), 0, 0), 330 - 112, 14, 0.9)
    for c, x in enumerate((-84, -334, -584 + 40)):
        long = 116 if c < 2 else 78
        k = shape((-long, -4), (long, -4), (long, 74), (-long, 74), w=5) + soft((-long - 5, 74), (-long + 14, 90), (0, 94), (long - 14, 90), (long + 5, 74), w=4.6) + line((-long, 24), (long, 24), w=3) + [q for b in (-long + 34, long - 34) for d in (-17, 17) for q in wheel(b + d, -44, 15, 3)] + [q for b in (-long + 34, long - 34) for q in line((b - 28, -24), (b + 28, -24), w=3.6)]
        for i, wx in enumerate(np.arange(-long + 26, long - 10, 41)):
            k += shape((wx - 13, 34), (wx + 13, 34), (wx + 13, 64), (wx - 13, 64), w=3.4)
            if (i + c) % 3 != 2:
                k += ringed(wx + (-1) ** i * 3, 52, 6, 3, 7) + soft((wx - 9, 36), (wx - 5, 43), (wx + 6, 43), (wx + 9, 36), w=3)
        s += put(k, x, 0) + line((x + long, -10), (x + long + 18, -10), w=4)
    s += line((-584 + 40 - 78, 40), (-584 + 40 - 92, 40), w=3.4) + ringed(-584 + 40 - 98, 40, 6, 3.4, 7)
    for i in range(11):                                                                  # the smoke, bigger as it is left behind
        x, r = 400 - 84 * i, 12 + 2.7 * i
        a = np.linspace(0.25 + i, 0.25 + i + 5.0, 12)
        s += soft(*[(x + r * (1.5 - 0.10 * j) * math.cos(b), 134 + 4.0 * i + 5 * (-1) ** i + r * (1 - 0.06 * j) * math.sin(b)) for j, b in enumerate(a)], w=3.8, n=2)
    return band(s, 6)


def caravan():
    """Camels nose to tail, all night, with somebody walking in front who knows the way."""
    W = span(8); h = W / 2
    s = line((-h, 0), (h, 0), w=4.4) + [q for k, x in enumerate((-392, -238, -84, 70, 224)) for q in put(camel((2, 1, 3, 2, 1)[k]), x, 0, 1.06)]
    s += [q for x in (-392, -238, -84, 70) for q in soft((x + 100, 116), (x + 112, 92), (x + 100, 84), w=2.6)] + soft((224 + 100, 116), (344, 84), (372, 48), w=2.6) + put(man(1, ((14, 38), (12, 30))), 392, 0, 1.25) + line((408, 0), (400, 92), w=3.4) + soft((388, 60), (376, 34), (374, 14), w=3.6) + ringed(424, 52, 6, 3.4, 7) + line((410, 62), (424, 60), w=3)
    for x, k in ((-300, 1), (-20, 0.7), (260, 1.2)):                                      # the last stars, the ground they cover
        s += [q for a in range(3) for q in line((x - 9 * k * math.cos(a * math.pi / 3), 196 - 9 * k * math.sin(a * math.pi / 3)), (x + 9 * k * math.cos(a * math.pi / 3), 196 + 9 * k * math.sin(a * math.pi / 3)), w=2.8)]
    s += [q for x in np.linspace(-440, 440, 9) for q in soft((x - 30, -16 - 5 * math.sin(x)), (x, -11 - 5 * math.sin(x)), (x + 30, -16 - 5 * math.sin(x)), w=3)]
    return band(s, 8)


def elephant():
    s = soft((-62, 76), (-54, 106), (-24, 118), (10, 112), (28, 122), (52, 120), (66, 100), (68, 76), (56, 62), (44, 64), (38, 50), (-40, 50), closed=True, w=5.4)
    s += soft((68, 96), (82, 72), (80, 40), (92, 26), (104, 34), w=6) + soft((30, 116), (12, 108), (8, 82), (22, 66), (38, 78), (42, 100), closed=True, w=4.4) + ringed(54, 100, 2.6, 2.8, 5) + soft((64, 78), (80, 62), (96, 64), w=4) + soft((-62, 92), (-74, 78), (-74, 54), w=3.6)
    return s + [q for x, d in ((34, 8), (14, -4), (-28, 4), (-50, -6)) for q in shape((x - 9, 54), (x - 9 + d, 0), (x + 9 + d, 0), (x + 9, 54), w=4.4)]


def giraffe():
    s = soft((-44, 92), (-34, 108), (0, 112), (20, 124), (44, 186), (52, 214), (60, 222), (80, 208), (78, 200), (64, 202), (56, 182), (42, 118), (34, 92), (0, 84), (-34, 82), closed=True, w=5)
    s += line((56, 220), (54, 234), w=3.6) + line((62, 220), (64, 233), w=3.6) + ringed(64, 211, 2.2, 2.6, 5) + soft((-44, 100), (-54, 84), (-52, 62), w=3.6)
    s += [q for a, b, c in (((32, 94), (36, 50), (40, 0)), ((22, 88), (18, 46), (12, 0)), ((-30, 86), (-26, 46), (-20, 0)), ((-38, 88), (-44, 46), (-50, 0))) for q in line(a, b, c, (c[0] + 7, 0), w=4.6)]
    return s + [q for x, y in ((-24, 96), (-6, 98), (12, 102), (28, 126), (36, 150), (44, 174)) for q in shape((x - 6, y - 5), (x + 5, y - 6), (x + 7, y + 5), (x - 4, y + 6), w=2.8)]


def lion(mane=True):
    s = soft((-52, 44), (-46, 60), (-12, 60), (22, 64), (36, 60), (34, 38), (-10, 36), (-36, 34), closed=True, w=5) + soft((-50, 54), (-72, 52), (-82, 70), (-76, 82), w=4) + ringed(-75, 87, 6, 3.6, 7) + ringed(50, 68, 13, 4.6, 10) + line((60, 66), (68, 62), (60, 57), w=3.4) + ringed(53, 72, 2, 2.4, 5)
    if mane:
        s += soft(*[(48 + (25 + 4 * (-1) ** i) * math.cos(a), 68 + (25 + 4 * (-1) ** i) * math.sin(a)) for i, a in enumerate(np.arange(16) * TAU / 16)], closed=True, w=4, n=1)
    return s + [q for a, b, c in (((28, 42), (34, 20), (38, 0)), ((18, 38), (12, 20), (4, 0)), ((-34, 38), (-26, 20), (-22, 0)), ((-46, 42), (-54, 20), (-62, 0))) for q in line(a, b, c, (c[0] + 8, 0), w=4.8)]


def ostrich():
    return soft((-34, 74), (-20, 92), (8, 88), (18, 100), (22, 140), (28, 158), (40, 156), (36, 148), (30, 140), (28, 96), (18, 74), (-10, 64), closed=True, w=4.8) + line((40, 154), (52, 150), w=3.4) + ringed(32, 154, 2, 2.4, 5) + [q for d in (0, 9, 18) for q in soft((-32, 84 - d), (-48, 90 - d), (-58, 80 - d), w=3.4)] + line((2, 66), (12, 34), (2, 2), (14, 0), w=4) + line((-6, 66), (-14, 38), (-34, 18), (-26, 10), w=4)


def tortoise():
    return soft((-34, 14), (-28, 34), (-6, 46), (18, 38), (32, 14), closed=True, w=4.6) + line((-20, 40), (-14, 16), w=2.8) + line((-2, 45), (0, 16), w=2.8) + line((18, 38), (14, 16), w=2.8) + soft((30, 20), (44, 32), (56, 30), (56, 22), (44, 18), (32, 14), w=4.2) + ringed(50, 27, 1.8, 2.2, 5) + line((-24, 14), (-28, 0), (-16, 0), (-14, 14), w=4) + line((16, 14), (20, 0), (30, 0), (26, 14), w=4)


def twobytwo():
    """Everybody, two by two, and the tortoises, who were told to set out early."""
    W = span(6); h = W / 2
    s = line((-h, 0), (h, 0), w=4.4)
    for make, x, d, k in ((giraffe, 440, 74, 0.92), (elephant, 176, 156, 0.96), (lion, -52, 128, 0.94), (ostrich, -232, 74, 0.96), (camel, -400, 118, 0.88), (tortoise, -560, 88, 0.86)):
        s += put(make(), x + d / 2, 0, k) + put(make(False) if make is lion else make(), x - d / 2, 0, k * 0.94)
    for i, x in enumerate((-300, 36, 300)):
        s += put(bird(1, 1), x, 178 + 10 * (i % 2), 0.9) + put(bird(1, 0 if i % 2 else 1), x - 62, 190 + 8 * (i % 2), 0.8)
    s += [q for x in np.linspace(-590, 590, 13) for q in line((x, -8), (x + 5, -20 - 5 * math.sin(3 * x)), w=3)]
    return band(s, 6)


def serpent():
    """One sea serpent in hoops, in and out of the water, and a very small boat."""
    W = span(8); h = W / 2
    y0 = -30
    wave = [(x, y0 + 7 * math.sin(TAU * 10 * (x + h) / W)) for x in np.linspace(-h, h, 61)]
    s = line(*wave, w=4.6) + [q for j in (1, 2) for q in line(*[(x, y0 - 24 * j + 5 * math.sin(TAU * (10 - 2 * j) * (x + h) / W + j)) for x in np.linspace(-h, h, 41)], w=3)]
    for c, r, t in ((-330, 58, 15), (-160, 78, 21), (24, 92, 26)):                       # tail to head, each hoop bigger
        a = np.linspace(-0.12, math.pi + 0.12, 15)
        s += line(*[(c + (r + t) * math.cos(b), y0 + (r + t) * 1.12 * math.sin(b)) for b in a], w=5.4) + line(*[(c + (r - t) * math.cos(b), y0 + (r - t) * 1.12 * math.sin(b)) for b in a], w=5)
        for b in np.linspace(0.18, math.pi - 0.18, 11):
            s += line((c + (r + t) * math.cos(b - 0.05), y0 + (r + t) * 1.12 * math.sin(b - 0.05)), (c + (r + t * 1.75) * math.cos(b + 0.05), y0 + (r + t * 1.75) * 1.12 * math.sin(b + 0.05)), (c + (r + t) * math.cos(b + 0.10), y0 + (r + t) * 1.12 * math.sin(b + 0.10)), w=3.2)
            s += soft((c + (r - 0.2 * t) * math.cos(b - 0.06), y0 + (r - 0.2 * t) * 1.12 * math.sin(b - 0.06)), (c + (r + 0.4 * t) * math.cos(b), y0 + (r + 0.4 * t) * 1.12 * math.sin(b)), (c + (r - 0.2 * t) * math.cos(b + 0.06), y0 + (r - 0.2 * t) * 1.12 * math.sin(b + 0.06)), w=2.6, n=2)
    s += soft((-404, y0), (-420, y0 + 40), (-442, y0 + 56), (-452, y0 + 40), (-436, y0 + 44), w=5)
    s += soft((168, y0 - 6), (164, 50), (182, 116), (214, 158), (250, 166), (282, 152), (318, 140), (316, 128), (284, 126), (254, 124), (232, 102), (222, 54), (226, y0 - 6), w=5.6) + soft((314, 129), (290, 116), (262, 110), (250, 118), w=4.4) + ringed(262, 148, 6, 3.6, 8) + line((222, 162), (204, 186), (236, 168), w=4) + line((240, 166), (228, 194), (254, 166), w=4) + soft((318, 136), (334, 138), (344, 130), w=3) + line((334, 138), (346, 142), w=3)
    s += [q for k, (x, y) in enumerate(((163, 20), (166, 52), (174, 86), (188, 118))) for q in line((x, y), (x - 17, y + 12), (x + 5, y + 18), w=3.4)] + [q for y, a, b in ((0, 174, 218), (26, 172, 218), (52, 172, 220), (78, 178, 224), (102, 188, 232)) for q in soft((a + 8, y - 4), ((a + b) / 2, y + 4), (b - 4, y - 4), w=2.8)]
    s += soft((384, y0 + 14), (392, y0 - 2), (436, y0 - 2), (446, y0 + 16), closed=True, w=4.4) + line((414, y0 + 14), (414, y0 + 76), w=3.6) + shape((419, y0 + 22), (419, y0 + 72), (444, y0 + 24), w=3.6) + ringed(400, y0 + 24, 4, 3, 6)
    return band(s, 8)


def longdog():
    """A dachshund. It goes all the way round. It has more than the usual number of legs, and has not caught up with itself yet."""
    W = span(4); h = W / 2
    x0, x1 = -h + 86, h - 180
    s = line((x0, 116), (x1, 116), w=6) + line((x0 + 30, 50), (x1 - 10, 50), w=6)
    s += soft((x0, 116), (x0 - 26, 108), (x0 - 30, 78), (x0 - 12, 56), (x0 + 30, 50), w=6) + soft((x0 - 22, 108), (x0 - 48, 124), (x0 - 64, 152), (x0 - 60, 172), w=5.4)
    s += soft((x1, 116), (x1 + 26, 134), (x1 + 48, 170), (x1 + 76, 182), (x1 + 106, 170), (x1 + 158, 150), (x1 + 166, 138), (x1 + 152, 130), (x1 + 104, 132), (x1 + 82, 122), (x1 + 62, 84), (x1 + 34, 56), (x1 - 10, 50), w=6)
    s += soft((x1 + 58, 176), (x1 + 36, 158), (x1 + 34, 118), (x1 + 52, 106), (x1 + 68, 124), (x1 + 72, 160), closed=True, w=5) + ringed(x1 + 100, 158, 4, 3.6, 7) + ringed(x1 + 163, 146, 5, 4.6, 7) + soft((x1 + 148, 134), (x1 + 128, 140), (x1 + 116, 136), w=3.4) + soft((x1 + 140, 130), (x1 + 142, 114), (x1 + 152, 114), (x1 + 152, 130), w=3.4)
    s += soft((x1 + 14, 126), (x1 + 34, 104), (x1 + 58, 92), w=4.2) + ringed(x1 + 44, 88, 7, 3.4, 8)
    n = 11
    for i in range(n):
        x = x0 + 6 + (x1 - x0 - 4) * i / (n - 1)
        st = 9 * math.sin(2.1 * i)
        s += line((x - 12, 52), (x - 12 + st, 24), (x - 14 + 1.6 * st, 2), (x + 8 + 1.6 * st, 0), (x + 6 + st, 24), (x + 12, 52), w=4.8)
    for i, (x, y) in enumerate((x0 + 100 + 137 * k, 84 + 16 * math.sin(2.7 * k)) for k in range(12)):    # what is written along the side of it: fur
        s += [q for d in (0, 13, 26) for q in line((x + d, y), (x + d - 9, y - 5), w=3)]
    for x in np.linspace(x0 + 130, x1 - 160, 5):                                         # people it has stopped to be patted by
        s += put(man(0, ((16, 46), (28, 47))), x, 116, 0.86) if int(x) % 2 else put(bird(), x, 123, 0.9)
    s += line((-h, -4), (h, -4), w=4)
    return band(s, 4)


def paperdragon():
    """The new year's dragon, carried round on poles by the whole street."""
    W = span(8); h = W / 2
    mid = lambda x: 118 + 26 * math.sin(TAU * 2.5 * (x + 40) / W)
    xs = np.linspace(-420, 250, 34)
    s = line((-h, 0), (h, 0), w=4) + line(*[(x, mid(x) + 24 * min(1, (x + 440) / 130)) for x in xs], w=5.4) + line(*[(x, mid(x) - 22 * min(1, (x + 440) / 130)) for x in xs], w=5)
    for i, x in enumerate(np.linspace(-390, 236, 27)):
        k = min(1, (x + 440) / 130)
        s += line((x - 10, mid(x) + 24 * k), (x - 3, mid(x) + 44 * k), (x + 10, mid(x) + 25 * k), w=3.4) + soft((x - 9, mid(x) + 6 * k), (x + 6, mid(x) - 2), (x - 7, mid(x) - 12 * k), w=3)
    s += [q for d in (-1, 0, 1) for q in soft((-420, mid(-420)), (-444, mid(-420) + 16 * d + 6), (-464, mid(-420) + 30 * d + 14), w=4)]
    y = mid(262)
    s += soft((250, y + 24), (262, y + 48), (292, y + 58), (318, y + 46), (352, y + 40), (366, y + 28), (356, y + 14), (322, y + 12), (300, y + 6), w=5.4) + soft((250, y - 22), (280, y - 36), (320, y - 34), (350, y - 22), (346, y - 12), (312, y - 14), (300, y + 6), w=5) + [q for x in (318, 332, 346) for q in line((x, y + 13), (x + 3, y + 2), (x + 8, y + 14), w=3)] + ringed(302, y + 36, 11, 4, 10) + ringed(304, y + 36, 4, 3, 6)
    s += soft((276, y + 54), (262, y + 78), (238, y + 84), w=4.4) + soft((290, y + 58), (284, y + 84), (264, y + 98), w=4.4) + soft((352, y + 30), (378, y + 42), (392, y + 24), w=3.2) + soft((280, y - 34), (270, y - 56), (286, y - 64), w=3.4) + soft((300, y - 34), (298, y - 58), (316, y - 62), w=3.4) + soft((262, y + 30), (244, y + 44), (228, y + 38), w=3.4)
    for i, x in enumerate(np.linspace(-366, 268, 8)):
        s += put(man(math.sin(2.2 * i), ((8, 60), (10, 74)), "cone"), x, 0, 0.98) + line((x + 10, 46), (x + 10, mid(x + 10) - 22 * min(1, (x + 450) / 130)), w=3.8)
    s += put(man(1, ((12, 56), (22, 66)), "cone"), 404, 0, 1.02) + line((422, 40), (430, 150), w=3.6) + ringed(432, 170, 17, 4.2, 12) + [q for a in np.arange(6) * TAU / 6 for q in line((432 + 23 * math.cos(a), 170 + 23 * math.sin(a)), (432 + 32 * math.cos(a), 170 + 32 * math.sin(a)), w=3)]
    return band(s, 8)


def tapestry():
    """A very long piece of sewing about an invasion: ships, horsemen, a castle, and animals in the margins who are not taking sides."""
    W = span(6); h = W / 2
    s = [q for y in (-34, -66, 176, 208) for q in line((-h, y), (h, y), w=3.8)]
    for i in range(7):                                                                   # the margins
        x = -h + W * (i + 0.5) / 7
        for y in (-60, 182):
            s += put(bird(1, (i + (y > 0)) % 2), x - 12, y + 9, 0.62, flip=bool(i % 2)) if (i + (y > 0)) % 3 else put(lion(False), x, y - 1, 0.27, flip=bool(i % 2))
            s += line((x + W / 14, y - 6), (x + W / 14 - 8, y + 26), w=3)
    def ship(x, k):
        b = soft((-130, 62), (-124, 26), (-92, 4), (0, -4), (92, 4), (124, 26), (130, 66), w=5) + soft((-124, 38), (-84, 24), (0, 18), (84, 24), (124, 40), w=4) + soft((130, 66), (138, 80), (128, 88), (120, 78), w=4) + soft((-130, 62), (-140, 76), (-128, 82), w=4) + line((0, 18), (0, 150), w=4.4) + soft((0, 146), (52, 118), (66, 70), (40, 42), (0, 60), (-34, 92), closed=True, w=4.4) + soft((14, 136), (36, 100), (30, 52), w=3) + line((0, 150), (-22, 157), (0, 162), w=3)
        b += [q for x_ in np.linspace(-84, 84, 5) for q in ringed(x_, 26 + 0.0011 * x_ * x_, 12, 3.9, 7)] + [q for x_ in (-96, -70, -46, 76, 98) for q in ringed(x_, 56 + 0.0012 * x_ * x_, 7, 3.4, 7) + line((x_, 48 + 0.001 * x_ * x_), (x_, 36 + 0.001 * x_ * x_), w=4)]
        return put(b, x, -8, k)
    s += ship(-470, 0.98) + ship(-206, 0.92) + line(*[(x, -16 + 6 * math.sin(x / 17)) for x in np.linspace(-h + 4, -76, 40)], w=3.8)
    c = shape((-70, 0), (-70, 92), (70, 92), (70, 0), w=5) + [q for x in (-84, 84) for q in shape((x - 20, 0), (x - 20, 122), (x + 20, 122), (x + 20, 0), w=4.8) + line((x - 25, 122), (x, 156), (x + 25, 122), w=4.4) + line((x, 98), (x, 78), w=5)] + line(*[(x, y) for i in range(6) for x, y in ((-62 + 22 * i, 92), (-62 + 22 * i, 106), (-51 + 22 * i, 106), (-51 + 22 * i, 92))], w=3.6) + soft((-20, 0), (-20, 36), (0, 54), (20, 36), (20, 0), w=4.4) + [q for x in (-8, 8) for q in line((x, 0), (x, 44), w=3)] + put(man(0, ((14, 60), (22, 76)), "helm"), 0, 98, 0.72)
    s += put(c, 26, -30, 1.0)
    for i, x in enumerate((226, 372, 524)):
        s += put(horse(0 if i else 1) + rider(((16, 118), (34, 124)) if i % 2 else ((14, 108), (26, 102))) + soft((-30, 112), (-14, 116), (-8, 100), (-14, 76), (-22, 66), (-34, 88), closed=True, w=4) + line((-30 if i % 2 else -20, 90 if i % 2 else 80), (92, 158 if i % 2 else 132), w=3.6) + (line((74, 146), (52, 158), (66, 141), w=3) if i % 2 else []), x, -30, 0.94)
    s += line((112, -30), (h, -30), w=3.4)
    return band(s, 6, still=True)


def chariots():
    """Round the side of a jar: four horses, a chariot, somebody holding on, and the pattern under them that goes on for ever."""
    W = span(8); h = W / 2
    s = [q for y in (-8, 170) for q in line((-h, y), (h, y), w=4.2)] + meander(-h, h, -62, 15) + line((-h, -70), (h, -70), w=4.2)
    s += [q for x in np.linspace(-h, h, 25)[:-1] for q in soft((x + 6, 178), (x + 12, 204), (x + 20, 214), (x + 28, 204), (x + 34, 178), w=3.4, n=2)]
    for c in (-h / 2 - 20, h / 2 - 20):
        for k in (2, 1, 0):
            s += put(horse(0, False), c + 78 + 15 * k, 4 + 7 * k, 1.02)
        s += wheel(c - 84, 32, 36, 4, 5) + soft((c - 126, 52), (c - 122, 92), (c - 106, 100), (c - 92, 82), (c - 60, 76), (c - 48, 40), w=5) + line((c - 84, 34), (c - 20, 48), (c + 70, 66), w=4.2)
        s += put(man(0.2, ((22, 46), (40, 44)), "helm"), c - 98, 48, 1.18) + [q for d in (0, 8) for q in soft((c - 50, 100 - d), (c + 20, 88 - d), (c + 128, 100 - d), w=2.6)] + line((c - 100, 102), (c - 124, 142), (c - 96, 160), w=3.4) + soft((c - 106, 104), (c - 126, 92), (c - 142, 96), (c - 156, 86), w=3.8)
    return band(s, 8)


def jousting():
    """Knights, one behind another, all of them late."""
    W = span(8); h = W / 2
    s = line((-h, 0), (h, 0), w=4)
    for i, x in enumerate((-354, -118, 118, 354)):
        k = horse(0, False) + soft((-52, 74), (-58, 36), (-34, 24), (-12, 38), (10, 26), (30, 40), (44, 62), w=4.4) + rider(((10, 100), (22, 104)), False) + soft((-10, 122), (-12, 134), (-4, 142), (8, 138), (9, 124), (0, 119), closed=True, w=4) + line((-8, 131), (9, 130), w=3) + soft((-6, 142), (-22, 156), (-44, 148), w=4.6) + line((-46, 92), (130, 122), w=4.6) + line((20, 97), (27, 112), (32, 98), w=3.6)
        k += shape((10, 114), (34, 112), (34, 92), (22, 78), (10, 92), w=4) + (line((22, 113), (22, 80), w=3) + line((10, 100), (34, 99), w=3) if i % 2 else line((11, 113), (33, 90), w=3)) + soft((104, 118), (94, 140), (74, 136), (62, 146), (68, 128), (84, 112), w=3.6)
        s += put(k, x - 10, 0, 1.04)
    for x in (-236, 0, 236, h - 2):                                                      # tents, away behind
        s += line((x - 26, 0), (x - 22, 36), (x, 66), (x + 22, 36), (x + 26, 0), w=3) + line((x, 66), (x, 82), (x - 14, 77), (x, 73), w=2.8) + line((x - 22, 36), (x + 22, 36), w=2.8)
    return band(s, 8)


def conga():
    """Everybody at the party, holding on to the one in front. It got out of the kitchen some time ago."""
    W = span(8); h = W / 2
    s, n = line((-h, 0), (h, 0), w=4), 12
    for i in range(n):
        x, k = -h + W * (i + 0.5) / n, 1.42 + 0.20 * math.sin(4.1 * i)
        kick = i % 3 == 0
        p = ringed(1, 63, 7.5, 4.2, 10) + soft((-8, 54), (-10, 40), (-9, 28), (8, 28), (9, 42), (8, 54), closed=True, w=4) + line((4, 50), (26, 56), (W / n / k - 10, 54), w=4) + line((3, 47), (25, 51), (W / n / k - 10, 50), w=3.6)
        p += line((-4, 28), (-8, 14), (-6, 0), (1, 0), w=4.4) + (line((4, 28), (18, 26), (32, 16), (36, 21), w=4.4) if kick else line((4, 28), (12, 14), (10, 0), (17, 0), w=4.4))
        p += [line((-8, 69), (2, 92), (10, 68), w=3.6) + ringed(2, 95, 3, 2.8, 6), soft((-7, 66), (-14, 74), (-8, 82), (4, 80), (12, 74), (8, 68), w=3.6), shape((-8, 69), (-6, 84), (8, 84), (10, 69), w=3.6), soft((-7, 64), (-16, 56), (-15, 42), w=4), line((-6, 70), (-9, 80), (-2, 75), (1, 83), (5, 75), (11, 79), (9, 69), w=3.4)][i % 5]
        if i % 4 == 1:                                                                   # somebody came in a long frock
            p += line((-9, 30), (-19, 6), (20, 6), (9, 30), w=4)
        s += put(p, x, 0, k) + (soft((x - 20, 158), (x - 16, 176), (x - 24, 188), w=3) + ringed(x - 26, 203, 15, 3.6, 11, 1.15) if i % 4 == 2 else [])
    s += [q for i in range(16) for q in line((-h + W * (i + 0.3) / 16, 176 + 24 * math.sin(5.3 * i)), (-h + W * (i + 0.3) / 16 + 9, 182 + 24 * math.sin(5.3 * i)), w=4)]
    return band(s, 8)


def longships():
    """Longships in line ahead, oars down, every shield along the side a different one."""
    W = span(6); h = W / 2
    s = line(*[(x, -10 + 9 * math.sin(TAU * 12 * (x + h) / W)) for x in np.linspace(-h, h, 97)], w=4.8) + [q for j in (1, 2) for q in line(*[(x, -10 - 24 * j + 6 * math.sin(TAU * (12 - 3 * j) * (x + h) / W + j)) for x in np.linspace(-h, h, 49)], w=3)]
    for c in (-h / 2, h / 2):
        b = soft((-220, 128), (-232, 110), (-214, 104), (-206, 70), (-172, 24), (-100, 2), (0, -4), (100, 2), (172, 24), (206, 72), (214, 118), w=5.4) + soft((-198, 62), (-120, 40), (0, 32), (120, 40), (198, 64), w=4.6) + soft((214, 118), (220, 142), (238, 152), (264, 142), (266, 134), (246, 130), (240, 116), (222, 104), w=5) + ringed(238, 142, 3, 3, 6) + [q for k in range(4) for q in line((212 - 2 * k, 112 - 13 * k), (199 - 3 * k, 118 - 13 * k), w=3)] + soft((256, 131), (252, 122), (240, 122), w=3)
        b += line((0, 34), (0, 222), w=5) + line((-98, 206), (98, 206), w=4.4) + soft((-96, 204), (-84, 140), (-92, 84), w=4.6) + soft((96, 204), (112, 140), (100, 84), w=4.6) + soft((-92, 84), (0, 72), (100, 84), w=4.6) + [q for x in (-58, -20, 20, 60) for q in soft((x, 205), (x + 12, 140), (x + 3, 80), w=3.2)] + line((0, 222), (-30, 230), (0, 236), w=3.4) + line((-92, 84), (-196, 66), w=2.8) + line((100, 84), (196, 72), w=2.8)
        for i, x in enumerate(np.linspace(-156, 156, 9)):
            y = 44 + 0.00072 * x * x
            b += ringed(x, y, 16, 4, 12) + ([line((x - 16, y), (x + 16, y), w=3) + line((x, y - 16), (x, y + 16), w=3), ringed(x, y, 6, 3, 7), soft((x - 11, y - 11), (x + 5, y), (x - 9, y + 12), w=3)][i % 3]) + line((x + 10, y - 18), (x - 24, -30), w=3.6) + line((x - 22, -26), (x - 30, -44), w=6) + (ringed(x + 16, y + 28, 7, 3.6, 8) if i % 2 else [])
        s += put(b, c, 0, 0.98)
    return band(s, 6)


def ducklings():
    """A duck, and eleven more, one of whom has seen something."""
    W = span(8); h = W / 2
    duck = soft((-62, 40), (-44, 52), (-6, 50), (20, 56), (28, 82), (44, 98), (62, 90), (62, 74), (54, 62), (54, 38), (32, 14), (-14, 8), (-44, 18), closed=True, w=5.2) + soft((62, 86), (84, 82), (88, 74), (62, 74), w=4.4) + ringed(50, 84, 3, 3, 6) + soft((-36, 40), (-6, 40), (18, 32), (8, 18), (-20, 20), closed=True, w=4) + line((-22, 34), (0, 30), w=3) + line((-16, 27), (2, 24), w=3) + line((4, 10), (6, 0), (18, 0), w=4.4) + line((-14, 10), (-20, 0), (-8, 0), w=4.4)
    chick = soft((-24, 22), (-10, 30), (4, 30), (6, 46), (18, 54), (30, 48), (30, 36), (22, 28), (18, 12), (-4, 7), closed=True, w=4.2) + line((30, 45), (41, 41), (30, 38), w=3.4) + ringed(21, 44, 2, 2.4, 5) + soft((-12, 22), (2, 22), (8, 15), w=3) + line((4, 9), (5, 0), (12, 0), w=3.4) + line((-4, 9), (-8, 0), (-1, 0), w=3.4)
    s = line((-h, 0), (h, 0), w=4) + put(duck, 372, 0, 1.45)
    xs = np.linspace(-424, 246, 11)
    for i, x in enumerate(xs):
        s += put(chick, x, 9 * (i % 3 == 1), 1.0 + 0.10 * math.sin(3 * i), flip=i == 3)
    x = xs[3] - 40
    s += line((x - 6, 84), (x + 10, 92), w=3) + soft((x - 4, 88), (x - 22, 104), (x - 10, 110), (x - 1, 92), w=3.2) + soft((x + 4, 91), (x + 4, 112), (x + 16, 110), (x + 7, 93), w=3.2)   # it was a butterfly
    for i, x in enumerate(np.linspace(-430, 430, 7)):                                     # reeds behind, their tops going by
        for d, l in ((-14, 138), (0, 168), (16, 122)):
            s += soft((x + d, 0), (x + d * 1.3, l * 0.5), (x + d * 2 + 8, l), w=3) + (soft((x + d * 2 + 4, l - 2), (x + d * 2 + 9, l + 12), (x + d * 2 + 14, l + 30), w=8) if d == 0 or i % 2 else [])
    s += [q for x in np.linspace(-420, 420, 9) for q in soft((x - 26, -14), (x, -20), (x + 26, -14), w=3)]
    return band(s, 8)


def scrollwork():
    """A vine that has been going round the top of the same wall for two thousand years, with birds in it."""
    W = span(8); h = W / 2
    m, u = 4, W / 4
    s = line((-h, -120), (h, -120), w=4.2) + line((-h, 120), (h, 120), w=4.2)
    s += line(*[(x, 74 * math.sin(TAU * (x + h) / (2 * u))) for x in np.linspace(-h, h, 73)], w=6.4)
    for i in range(m):
        c, e = -h + u * (i + 0.5), -1 if i % 2 else 1
        t = np.linspace(0, 1, 30)
        r = 84 * (1 - 0.86 * t)
        a = math.pi * 1.0 + 2.35 * TAU * t * 0.86
        s += line(*[(c + q * math.cos(b), e * (-14 + q * math.sin(b))) for q, b in zip(r, a)], w=5)
        for k in range(4, 26, 3):                                                         # leaves off the coil
            p, q = np.array([c + r[k] * math.cos(a[k]), e * (-14 + r[k] * math.sin(a[k]))]), np.array([math.cos(a[k] + 0.7), e * math.sin(a[k] + 0.7)])
            l = 26 - 0.6 * k; n = np.array([-q[1], q[0]])
            s += soft(p, p + q * l * 0.5 + n * l * 0.28, p + q * l, p + q * l * 0.5 - n * l * 0.28, closed=True, w=3.2, n=2)
        x = c
        if i % 2:
            s += [q for j, w_ in enumerate((4, 3, 2, 1)) for v in range(w_) for q in ringed(x - 9 * (w_ - 1) + 18 * v, 38 - 16 * j, 8.4, 3, 7)] + line((x, 46), (x + 6, 62), w=3.6)
        else:
            s += put(bird(1, i % 4 == 0), x - 6, -20, 1.0, flip=i % 4 == 2)
        for d in (-1, 1):                                                                 # and in the corners
            s += soft((x + d * u * 0.42, -e * 112), (x + d * u * 0.34, -e * 96), (x + d * u * 0.40, -e * 82), (x + d * u * 0.47, -e * 94), closed=True, w=3.4)
    s += [q for x in np.linspace(-h, h, 33)[:-1] for y in (-134, 134) for q in ringed(x + W / 64, y, 7, 3.2, 6)]
    return band(s, 8, still=True)


def coaster():
    """A big dipper with no way off it."""
    W = span(4); h = W / 2
    top = lambda x: 46 + 88 * math.sin(TAU * 2 * (x + h) / W) + 48 * math.sin(TAU * 3 * (x + h) / W + 0.8)
    xs = np.linspace(-h, h, 109)
    s = line(*[(x, top(x)) for x in xs], w=6) + line(*[(x, top(x) - 11) for x in xs], w=4.2) + line((-h, -118), (h, -118), w=4.4)
    posts = np.linspace(-h, h, 41)
    for i, (a, b) in enumerate(zip(posts, posts[1:])):
        s += line((a, -118), (a, top(a) - 11), w=3.8)
        lo = min(top(a), top(b)) - 11
        for y in np.arange(-118, lo - 24, 62):
            t = min(y + 62, lo)
            s += line((a, y) if i % 2 else (a, t), (b, t) if i % 2 else (b, y), w=2.8) + (line((a, t), (b, t), w=2.8) if t < lo else [])
    for c, n in ((-560, 5), (330, 6)):                                                    # two trains, hands in the air
        for k in range(n):
            x = c + 58 * k
            s += put(soft((-25, 8), (-27, 30), (-14, 34), (-10, 24), (14, 24), (24, 18), (26, 8), closed=True, w=4.4) + ringed(-14, 6, 5, 3, 7) + ringed(14, 6, 5, 3, 7) + ringed(-6, 47, 7, 3.6, 8) + line((-6, 40), (-6, 25), w=4) + line((-6, 36), (-20, 58), w=3.2) + line((-6, 36), (4, 60), w=3.2), x, top(x), 1.0, turn=math.atan2(top(x + 5) - top(x - 5), 10))
    s += [q for x in (-690, -120, 640) for q in line((x, top(x) + 6), (x, top(x) + 44), (x + 32, top(x) + 34), (x, top(x) + 24), w=3.4)]
    return band(s, 4, still=True)


def rooftops():
    """The tops of houses, late, with cats."""
    W = span(6); h = W / 2
    rng = np.random.default_rng(1511)
    s = line((-h, -100), (h, -100), w=4)
    wide = rng.uniform(80, 150, 11); wide *= W / wide.sum()
    x = -h
    for i, w in enumerate(wide):
        y, kind = rng.uniform(-14, 62), i % 4
        a, b, c = x + 3, x + w - 3, x + w / 2
        s += line((a, -100), (a, y), w=4.4) + line((b, -100), (b, y), w=4.4)
        if kind == 0:
            s += line((a - 5, y - 4), (c, y + 62), (b + 5, y - 4), w=5) + ringed(c, y + 22, 9, 3.6, 9)
        elif kind == 1:
            s += line((a, y), (a, y + 18), (a + w * 0.2, y + 18), (a + w * 0.2, y + 38), (c - 9, y + 38), (c - 9, y + 58), (c + 9, y + 58), (c + 9, y + 38), (b - w * 0.2, y + 38), (b - w * 0.2, y + 18), (b, y + 18), (b, y), w=4.6)
        elif kind == 2:
            s += line((a - 4, y), (a + 16, y + 42), (b - 16, y + 42), (b + 4, y), w=5) + shape((c - 13, y + 8), (c - 13, y + 32), (c + 13, y + 32), (c + 13, y + 8), w=3.4) + line((a - 4, y), (b + 4, y), w=3.6)
        else:
            s += soft((a, y), (a + 6, y + 26), (c - 8, y + 44), (c, y + 74), (c + 8, y + 44), (b - 6, y + 26), (b, y), w=5) + line((c, y + 74), (c, y + 94), w=3.4) + line((a, y), (b, y), w=3.6)
        for row in np.arange(-78, y - 24, 38):
            for q in np.linspace(a + 18, b - 18, max(2, int(w // 36))):
                if rng.random() < 0.8:
                    s += shape((q - 7, row), (q + 7, row), (q + 7, row + 19), (q - 7, row + 19), w=3) + (line((q, row), (q, row + 19), w=2.4) if rng.random() < 0.5 else [])
        if kind in (0, 2):                                                               # a chimney, and what comes out of it
            p = b - 20 if kind == 2 else c + w * 0.24
            z = y + 42 if kind == 2 else y + 28
            s += line((p - 9, z - 8), (p - 9, z + 26), (p + 9, z + 26), (p + 9, z - 8), w=4) + line((p - 4, z + 26), (p - 4, z + 38), (p + 4, z + 38), (p + 4, z + 26), w=3.4) + soft((p, z + 44), (p + 12, z + 58), (p - 4, z + 72), (p + 14, z + 88), (p + 4, z + 104), w=3.6)
        if kind == 2:
            s += put(soft((-16, 0), (-15, 14), (-4, 24), (6, 22), (12, 12), (12, 0), closed=True, w=3.8) + ringed(8, 31, 9, 3.8, 9) + line((2, 38), (1, 47), (8, 40), w=3) + line((10, 40), (16, 46), (15, 36), w=3) + soft((-15, 4), (-30, 2), (-34, 18), (-28, 28), w=3.6), c - 12, y + 44, 0.95)
        x += w
    return band(s, 6, still=True)


def glyphs():
    """A wall somebody covered in writing that was all birds, eyes and people walking one way."""
    W = span(6); h = W / 2
    s = [q for y in (-104, -96, 148, 156) for q in line((-h, y), (h, y), w=3.6)] + line((-h, 88), (h, 88), w=3.2)
    def walker(head, held):
        p = line((-14, 78), (14, 78), w=5) + line((-12, 78), (-5, 48), (7, 48), (12, 78), w=4) + line((-7, 48), (-13, 26), (14, 28), (7, 48), w=4) + line((-3, 26), (-14, 0), (-2, 0), w=4.6) + line((6, 28), (18, 0), (30, 0), w=4.6)
        p += line((14, 77), (24, 58), (40, 64), w=4) + line((-14, 77), (-20, 54), (-17, 38), w=4)
        p += {"bird": ringed(0, 95, 9, 4, 9) + soft((8, 98), (20, 96), (30, 84), w=4) + ringed(0, 116, 9, 3.4, 9), "dog": soft((-7, 84), (-6, 100), (6, 102), (26, 94), (24, 89), (8, 88), closed=True, w=4) + line((-5, 100), (-5, 118), (1, 102), w=3.6) + line((2, 101), (5, 117), (8, 101), w=3.6), "crown": ringed(1, 94, 8.5, 4, 9) + line((-9, 98), (-11, 122), (0, 130), (9, 116), (10, 99), w=3.8) + line((-8, 92), (-16, 80), w=4), "wig": ringed(2, 94, 8, 4, 9) + line((2, 104), (-12, 101), (-13, 82), (-5, 82), w=4.4)}[head]
        p += {"staff": line((40, 0), (40, 108), (33, 116), (48, 112), w=3.6), "ankh": line((40, 64), (40, 40), w=3.6) + line((33, 56), (47, 56), w=3.6) + ringed(40, 73, 6, 3.4, 8, 1.3), "jar": soft((34, 68), (30, 82), (36, 94), (46, 94), (52, 82), (48, 68), closed=True, w=3.6), "lotus": line((40, 40), (40, 84), w=3.4) + soft((30, 100), (36, 86), (40, 84), (44, 86), (50, 100), w=3.4) + line((40, 86), (40, 102), w=3)}[held]
        return p
    for i, x in enumerate(np.linspace(-572, -92, 7)):
        s += put(walker(("bird", "wig", "dog", "wig", "crown", "wig", "bird")[i], ("staff", "jar", "ankh", "lotus", "staff", "jar", "ankh")[i]), x, -92, 1.32)
    b = soft((-170, 62), (-150, 26), (-90, 4), (60, 0), (140, 20), (176, 70), w=5.2) + soft((-158, 40), (-80, 22), (60, 18), (150, 40), w=4) + soft((176, 70), (186, 92), (174, 102), w=4) + [q for d in (-10, 0, 10) for q in line((-170, 62), (-178 + d, 92), w=3.4)] + shape((-34, 20), (-34, 78), (44, 78), (44, 20), w=4) + soft((-42, 78), (4, 92), (54, 78), w=4) + put(walker("crown", "ankh"), -8, 20, 0.5) + put(walker("wig", "staff"), 92, 22, 0.8) + line((-104, 20), (-128, -22), w=4) + line((-122, -10), (-136, -34), w=7) + put(man(0, ((12, 40), (8, 30))), -106, 20, 0.86)
    s += put(b, 214, -64, 1.0) + line(*[(x, -72 + (6 if i % 2 else -6)) for i, x in enumerate(np.linspace(20, 410, 40))], w=3.4)
    e = soft((-34, 0), (-10, 17), (16, 15), (36, 0), (10, -11), (-14, -9), closed=True, w=4.4) + ringed(2, 3, 9, 4, 10) + soft((-38, 14), (-8, 30), (26, 24), (42, 10), w=4) + line((4, -11), (4, -34), w=3.8) + soft((-6, -10), (-22, -34), (-42, -30), (-36, -20), w=3.6)
    s += put(e, 510, 6, 2.0)
    small = [soft((-14, 0), (-8, 14), (6, 14), (14, 26), (22, 24), (18, 14), (10, 0), closed=True, w=3.4) + line((22, 23), (30, 20), w=3) + line((0, 0), (0, -10), (8, -10), w=3), line(*[(-20 + 7 * k, 6 * (k % 2)) for k in range(7)], w=3.4) + line(*[(-20 + 7 * k, 14 + 6 * (k % 2)) for k in range(7)], w=3.4), ringed(0, 10, 13, 3.6, 11) + ringed(0, 10, 3.6, 3, 6), line((-12, -6), (-12, 26), (-4, 34), (4, 26), (4, -6), (-12, -6), w=3.4) + line((14, -6), (14, 32), w=3.6), soft((-18, 18), (0, -4), (18, 18), w=3.8) + line((-18, 18), (18, 18), w=3.6), soft((-22, 0), (-8, 6), (-2, 22), (10, 18), (22, 28), w=4) + ringed(24, 28, 3.6, 3, 6), line((-16, -6), (0, 32), (16, -6), (-16, -6), w=3.6), soft((-16, 2), (-12, 24), (0, 8), (12, 24), (16, 2), w=3.6)]
    rng = np.random.default_rng(1513)
    for i, x in enumerate(np.linspace(-h + 24, h - 24, 24)):
        s += put(small[(5 * i + int(rng.integers(0, 3))) % 8], x, 106, 1.0)
    return band(s, 6, still=True)


FRIEZES = {"Nightmail": nightmail, "Caravan": caravan, "Twobytwo": twobytwo, "Seaserpent": serpent, "Longdog": longdog, "Paperdragon": paperdragon, "Tapestry": tapestry, "Chariots": chariots,
           "Jousting": jousting, "Conga": conga, "Longships": longships, "Ducklings": ducklings, "Scrollwork": scrollwork, "Bigdipper": coaster, "Rooftops": rooftops, "Glyphs": glyphs}
LOOPS = {"Nightmail": 120, "Caravan": 360, "Twobytwo": 300, "Seaserpent": 200, "Longdog": 240, "Paperdragon": 240, "Chariots": 150, "Jousting": 140, "Conga": 300, "Longships": 240, "Ducklings": 300}
