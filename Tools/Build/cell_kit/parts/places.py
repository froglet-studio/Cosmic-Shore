"""NUCLEI THAT ARE PLACES AND MADE THINGS, for the cells about towns, boats, railways, kitchens and winters. Drawn like those in
working.py: a still one returns its triangles, a moving one (still, [(hangs_from or None, axis, degrees a second, triangles)]).
All stand on a ball with no up: out is up. All stay open enough to see the core through."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .working import UP, at, hoop, outward, spin

X, Y, Z = np.eye(3)
SIX = [X, -X, Y, -Y, Z, -Z]
CORNERS = [W.unit(np.array([a, b, c], float)) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]


def seat(n, turn=0.0):
    """A frame whose z looks out along n."""
    c, s = math.cos(turn), math.sin(turn)
    return W.frame(np.asarray(n, float)) @ np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def ring(r, w, z=0.0, n=24, h=None, c=(0, 0), sides=4):
    t = np.arange(n) * 2 * math.pi / n
    return M.tube(np.column_stack([c[0] + r * np.cos(t), c[1] + r * np.sin(t), 0 * t + z]), w, h or w, up=(0, 0, 1), closed=True, sides=sides)


def lathe(profile, sides=10):
    """(radius, height) pairs from the bottom up, standing on z."""
    t = np.arange(sides) * 2 * math.pi / sides
    return outward(M.skin([np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + z]) for r, z in profile]))


def box(x, y, z0, z1, c=(0, 0)):
    p = np.array([(-x, -y), (x, -y), (x, y), (-x, y)], float) / 2 + c
    return outward(M.skin([np.column_stack([p, np.full(4, z)]) for z in (z0, z1)]))


def wrap(points, r):
    """Flat drawing laid on the ball: x, y are lengths along it, z is height above radius r."""
    p = np.asarray(points, float)
    a = np.linalg.norm(p[..., :2], axis=-1) / r
    k = np.where(a > 1e-9, np.sin(a) / np.maximum(a * r, 1e-9), 1 / r)
    return np.stack([p[..., 0] * k, p[..., 1] * k, np.cos(a)], -1) * (r + p[..., 2:3])


def lamp():
    """The lens out of a lighthouse: four bull's-eyes in rings of cut glass, going round in its brass gallery."""
    glass = []
    for k in range(4):
        F = np.column_stack([at(1, spin(k, 4, math.pi / 2)), UP, at(1, spin(k, 4))])
        F = F if np.linalg.det(F) > 0 else F * [-1, 1, 1]
        for i, r in enumerate((0.09, 0.19, 0.29, 0.39, 0.49)):
            t = np.arange(12 + 5 * i) * 2 * math.pi / (12 + 5 * i)
            p = wrap(np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t]), 0.90)
            glass.append(M.place(M.tube(p, 0.055, 0.075, up=(0, 0, 1), closed=True, sides=3), F))
    for y in (0.58, 0.69, 0.79, 0.87):
        for e in (-1, 1):
            glass.append(hoop(math.sqrt(0.90 ** 2 - y * y), e * y, 0.05, 0.05, 28))
    for k in range(4):
        glass.append(M.tube([at(0.92 * math.cos(t), spin(k, 4, math.pi / 4), 0.92 * math.sin(t)) for t in np.linspace(-1.15, 1.15, 17)], 0.035, 0.05, up=at(1, spin(k, 4, math.pi / 4) + math.pi / 2)))
    return M.join(hoop(0.26, -0.93, 0.05), hoop(0.26, 0.93, 0.05)), [(None, UP, 22, M.join(*glass))]


def village():
    """A village that goes right round: houses with chimneys, a few steeples, and lanes between them."""
    rng = np.random.default_rng(501)
    d = M.relaxed(42, 501, rounds=20, jitter=0.4)
    out, high = [], set(rng.choice(42, 6, replace=False).tolist())
    q = np.linalg.norm(d[:, None] - d[None], axis=-1)
    for i, j in zip(*np.nonzero((q < 0.62) & (q > 0))):
        if i < j:
            s = np.linspace(0, 1, 5)[:, None]
            out.append(M.tube(W.unit(d[i] * (1 - s) + d[j] * s) * 0.60, 0.028, 0.02, up=W.unit(d[i] + d[j])))
    for i, n in enumerate(d):
        w, l, h = rng.uniform(0.105, 0.135), rng.uniform(0.15, 0.20), rng.uniform(0.09, 0.15)
        gable = np.array([(-w / 2, 0), (w / 2, 0), (w / 2, h), (0.6 * w, h - 0.006), (0, h + 0.55 * w), (-0.6 * w, h - 0.006), (-w / 2, h)])
        body = outward(M.skin([np.column_stack([gable[:, 0], np.full(7, y), gable[:, 1]]) for y in (-l / 2, l / 2)]))
        parts = [body, box(0.026, 0.026, h, h + 0.55 * w + 0.045, (0.25 * w, 0.28 * l))]
        if i in high:
            parts = [body, box(0.075, 0.075, 0, h + 0.14, (0, l / 2 + 0.03)), outward(M.spike((0, l / 2 + 0.03, h + 0.14), (0, l / 2 + 0.03, 0.385), 0.055, 4, turn=math.pi / 4))]
        out.append(M.place(M.join(*parts), seat(n, rng.uniform(0, 6.28)), n * 0.60))
    return M.join(*out)


def waterwheel():
    """An overshot waterwheel, buckets and all, turning on its axle between two trestles."""
    wheel = []
    zring = lambda r, z, w, h, n=44: ring(r, w, z, n, h)
    for e in (-1, 1):
        wheel += [zring(0.90, 0.21 * e, 0.05, 0.035), zring(0.70, 0.21 * e, 0.045, 0.035, 36), zring(0.13, 0.21 * e, 0.06, 0.06, 12)]
        wheel += [M.strut((0.13 * math.cos(a), 0.13 * math.sin(a), 0.21 * e), (0.89 * math.cos(a), 0.89 * math.sin(a), 0.21 * e), 0.035, 0.05, up=Z) for a in (spin(k, 8) for k in range(8))]
    for k in range(24):
        a = spin(k, 24)
        p = lambda r, da: np.array([r * math.cos(a + da), r * math.sin(a + da)])
        line = np.array([p(0.70, 0), p(0.79, 0.02), p(0.90, 0.14)])
        side = np.array([line[1] - line[0], line[2] - line[0], line[2] - line[1]])
        nrm = np.array([W.unit(np.array([-s[1], s[0]])) for s in side]) * 0.011
        loop = np.concatenate([line + nrm, (line - nrm)[::-1]])
        wheel.append(outward(M.skin([np.column_stack([loop, np.full(6, z)]) for z in (-0.205, 0.205)])))
    still = [M.strut((0, 0, -0.46), (0, 0, 0.46), 0.085, sides=8)]
    for e in (-1, 1):
        still += [M.strut((0, 0.05, 0.38 * e), (x, -0.74, 0.46 * e), 0.05) for x in (-0.36, 0.36)] + [M.strut((-0.24, -0.5, 0.425 * e), (0.24, -0.5, 0.425 * e), 0.035)]
        still += [M.strut((-0.19, 0.95, 0.10 * e), (0.13, 0.945, 0.10 * e), 0.02, 0.05, up=Y)]
    return M.join(*still), [(None, Z, 24, M.join(*wheel))]


def ship(k, sails):
    """A small sailing boat: y is ahead, z is up."""
    hull = [np.array([(-w, y, h), (-0.6 * w, y, 0.0 + lift), (0.6 * w, y, 0.0 + lift), (w, y, h)]) for y, w, h, lift in
            ((-0.15, 0.040, 0.062, 0.012), (-0.05, 0.056, 0.055, 0.0), (0.07, 0.048, 0.058, 0.0), (0.18, 0.004, 0.078, 0.045))]
    out = [outward(M.skin(hull)), M.strut((0, 0.01, 0.04), (0, 0.01, 0.335), 0.013)]
    tri = lambda *p: outward(M.skin([np.array([(x, y, z) for y, z in p]) for x in (-0.006, 0.006)]))
    out.append(tri((-0.005, 0.085), (-0.005, 0.325), (-0.145, 0.095)))
    if sails > 1:
        out.append(tri((0.025, 0.095), (0.165, 0.09), (0.025, 0.285)))
    return M.join(*out) * k


def flotilla():
    """Three fleets under sail on three rings of swell, passing each other."""
    parts, r = [], 0.63
    for lat, n, rate, seed in ((0.0, 9, 9, 0), (0.82, 5, -14, 1), (-0.82, 5, -11, 2)):
        s, waves = [], 2 * n
        t = np.linspace(0, 2 * math.pi, 6 * waves, endpoint=False)
        for off, w in ((-0.10, 0.022), (0.0, 0.03), (0.10, 0.022)):
            q = (r + 0.018 * np.cos(waves * t + 9 * off))
            la = lat + off
            s.append(M.tube(np.column_stack([q * math.cos(la) * np.cos(t), q * math.sin(la), q * math.cos(la) * np.sin(t)]), w, 0.03, up=UP, closed=True))
        for k in range(n):
            a = spin(k, n, seed)
            o = np.array([math.cos(lat) * math.cos(a), math.sin(lat), math.cos(lat) * math.sin(a)])
            ahead = np.array([-math.sin(a), 0, math.cos(a)]) * (-1 if rate > 0 else 1)
            F = np.column_stack([np.cross(ahead, o), ahead, o])
            s.append(M.place(ship(0.97 if k % 3 else 1.04, 1 + (k % 2 == 0)), F, o * (r - 0.005)))
        parts.append((None, UP, rate, M.join(*s)))
    return M.join(hoop(0.19, -0.60, 0.03), hoop(0.19, 0.60, 0.03), hoop(0.08, -0.62, 0.025), hoop(0.08, 0.62, 0.025)), parts


def feast():
    """Six places laid, each with a plate, a fork and a spoon, and a glass standing at every corner."""
    out = []
    for i, n in enumerate(SIX):
        s = [ring(0.265, 0.045, 0.0, 28, 0.03), ring(0.165, 0.02, -0.012, 20, 0.02)]
        fork = [M.strut((-0.40, -0.27, 0), (-0.40, 0.08, 0), 0.026, 0.02, up=Z), M.strut((-0.445, 0.09, 0), (-0.355, 0.09, 0), 0.03, 0.02, up=Z)]
        fork += [M.strut((x, 0.09, 0), (x, 0.25, 0.0), 0.015, 0.018, up=Z, pinch=0.6) for x in (-0.439, -0.413, -0.387, -0.361)]
        t = np.arange(12) * math.pi / 6
        bowl = outward(M.skin([np.column_stack([0.40 + k * 0.048 * np.cos(t), 0.165 + k * 0.078 * np.sin(t), 0 * t + z]) for k, z in ((0.35, -0.028), (1, 0.0), (0.86, 0.004), (0.3, -0.014))]))
        s += fork + [bowl, M.strut((0.40, -0.27, 0), (0.40, 0.095, 0), 0.026, 0.02, up=Z)]
        out.append(M.place(M.join(*s), seat(n, math.pi / 2 * (i // 2)), n * 0.76))
    for n in CORNERS:
        out.append(M.place(lathe([(0.105, 0.60), (0.10, 0.615), (0.018, 0.635), (0.016, 0.75), (0.06, 0.79), (0.098, 0.86), (0.088, 0.985), (0.074, 0.98), (0.080, 0.865), (0.02, 0.81)]), seat(n)))
    return M.join(*out)


def icebloom():
    """Fourteen snow crystals, no two branched alike, set edge to edge in a ball."""
    rng, out = np.random.default_rng(503), []
    for n in SIX + CORNERS:
        size, s = (0.40 if max(abs(n)) > 0.9 else 0.37), []
        plan = [(q, rng.uniform(0.16, 0.42) * (1.15 - q)) for q in np.sort(rng.choice([0.3, 0.42, 0.54, 0.66, 0.78], 3, replace=False))]
        plate, tip = rng.uniform(0.10, 0.26), rng.random() < 0.5
        bars = [((0, 0), (1, 0), 0.075)] + [((q, 0), (q + 0.5 * l, e * 0.866 * l), 0.05) for q, l in plan for e in (-1, 1)]
        if tip:
            bars += [((0.9, 0), (0.98, e * 0.14), 0.05) for e in (-1, 1)]
        for k in range(6):
            c, z = math.cos(k * math.pi / 3), math.sin(k * math.pi / 3)
            put = lambda p: wrap(np.array([[size * (p[0] * c - p[1] * z), size * (p[0] * z + p[1] * c), 0.0]]), 0.93)[0]
            s += [M.strut(put(a), put(b), size * w, size * 0.09, up=Z) for a, b, w in bars]
            a2 = (k + 1) * math.pi / 3
            s.append(M.strut(put((plate, 0)), wrap(np.array([[size * plate * math.cos(a2), size * plate * math.sin(a2), 0]]), 0.93)[0], size * 0.06, size * 0.09, up=Z))
        out.append(M.place(M.join(*s), seat(n, rng.uniform(0, 1.05))))
    return M.join(*out)


def ziggurat():
    """Six step pyramids back to back, a stair up each and a temple at the top."""
    out = []
    for i, n in enumerate(SIX):
        s = []
        for j in range(5):
            h, z = 0.43 - 0.075 * j, 0.50 + 0.068 * j
            c = np.array([(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)])
            s += [M.strut(c[k] + W.unit(c[k] - c[k - 1]) * 0.025, c[k - 1] - W.unit(c[k] - c[k - 1]) * 0.025, 0.034, 0.05, up=Z) for k in range(4)]
        for k in range(10):
            z = 0.50 + 0.034 * k - 0.02
            s.append(M.strut((-0.055, -0.455 + 0.0375 * k, z), (0.055, -0.455 + 0.0375 * k, z), 0.034, 0.03, up=Z))
        s += [box(0.035, 0.035, 0.79, 0.90, (x, y)) for x in (-0.085, 0.085) for y in (-0.085, 0.085)]
        s.append(outward(M.skin([np.array([(-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z)]) for w, z in ((0.125, 0.895), (0.125, 0.92), (0.05, 0.965))])))
        out.append(M.place(M.join(*s), seat(n, math.pi / 2 * (i % 4))))
    return M.join(*out)


def vault():
    """The ribs of a round church: a pier at each corner, pointed arches between them, a rose window in every wall."""
    out, r = [], 0.95
    for i, a in enumerate(CORNERS):
        out.append(M.place(lathe([(0.055, 0.90), (0.085, 0.93), (0.05, 0.96), (0.012, 0.995)], 6), seat(a)))
        for b in CORNERS[i + 1:]:
            if abs(a @ b - 1 / 3) < 0.01:
                m = W.unit(a + b)
                s = np.linspace(0, 1, 11)[:, None]
                for e, w in ((0.0, 0.05), (0.16, 0.026), (-0.16, 0.026)):
                    side = np.cross(W.unit(b - a), m) * e
                    out.append(M.tube(W.unit(a * (1 - s) + b * s + side * np.sin(math.pi * s) ** 0.7) * r, w, w * 1.3, up=m))
    for i, n in enumerate(SIX):
        s = [ring(0.36, 0.045, 0, 32, 0.05), ring(0.095, 0.03, 0, 12, 0.045)]
        for k in range(8):
            c = np.array([math.cos(spin(k, 8)), math.sin(spin(k, 8))])
            d = np.array([-c[1], c[0]])
            s.append(M.strut((*(c * 0.105), 0), (*(c * 0.235), 0), 0.022, 0.035, up=Z))
            m = np.array([math.cos(spin(k + .5, 8)), math.sin(spin(k + .5, 8))])
            g = np.array([-m[1], m[0]])
            s.append(M.tube([(*(m * x + g * y), 0) for x, y in ((0.215, -0.09), (0.275, -0.075), (0.315, -0.035), (0.335, 0), (0.315, 0.035), (0.275, 0.075), (0.215, 0.09))], 0.02, 0.035, up=Z))
        out.append(M.place(wrap(M.join(*s), 0.93), seat(n)))
        for k in range(4):                                     # the window hangs from the corners of its wall
            F = seat(n)
            c = min(CORNERS, key=lambda v: -(v @ (F @ np.array([math.cos(spin(k, 4, 0.785)), math.sin(spin(k, 4, 0.785)), 0.9]))))
            t = W.unit(c - n * (c @ n))
            p = lambda ang: (n * math.cos(ang) + t * math.sin(ang)) * 0.94
            out.append(M.tube([p(x) for x in np.linspace(0.40, 0.93, 6)], 0.03, 0.04, up=n + t))
    return M.join(*out)


def train(r, cars, way):
    """An engine and its carriages on a level ring of radius r, wheels at y 0. way is the direction of travel round it."""
    put = lambda s, a: s @ np.array([at(1, a), UP, np.array([-math.sin(a), 0, math.cos(a)]) * way]) + at(r, a)
    b = lambda x, y0, y1, z0, z1: outward(M.skin([np.array([(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)]) for z in (z0, z1)]))
    wheels = lambda zs, q: [M.strut((e * 0.036, q, z), (e * 0.056, q, z), 2 * q, sides=8) for z in zs for e in (-1, 1)]
    t = np.arange(8) * math.pi / 4
    boiler = outward(M.skin([np.column_stack([k * 0.043 * np.cos(t), 0.088 + k * 0.043 * np.sin(t), 0 * t + z]) for k, z in ((1, -0.03), (1, 0.115), (0.7, 0.13))]))
    funnel = outward(M.skin([np.column_stack([k * np.cos(t), 0 * t + y, 0.085 + k * np.sin(t)]) for k, y in ((0.013, 0.115), (0.013, 0.165), (0.026, 0.185))]))
    engine = M.join(boiler, funnel, b(0.052, 0.035, 0.165, -0.10, -0.035), b(0.062, 0.165, 0.178, -0.115, -0.025), b(0.05, 0.03, 0.05, -0.10, 0.125), *wheels((-0.065, 0.0, 0.065), 0.028))
    car = M.join(b(0.050, 0.035, 0.125, -0.085, 0.085), b(0.058, 0.125, 0.142, -0.092, 0.092), b(0.012, 0.045, 0.06, 0.085, 0.13), *wheels((-0.055, 0.055), 0.022))
    out = [put(engine, 0.0)] + [put(car, -way * (0.235 + 0.225 * i) / r) for i in range(cars)]
    return M.join(*(outward(s) for s in out))


def line(r):
    """Its track: two rails and the sleepers."""
    n = int(46 * r)
    out = [hoop(r - 0.045, -0.008, 0.012, 0.016, 48), hoop(r + 0.045, -0.008, 0.012, 0.016, 48)]
    out += [M.strut(at(r - 0.075, spin(k, n), -0.026), at(r + 0.075, spin(k, n), -0.026), 0.032, 0.018, up=UP) for k in range(n)]
    return M.join(*out)


def railway():
    """Three round railways one inside another, each on its own tilt, a train on every one."""
    still, parts = [], []
    for r, ax, cars, rate in ((0.86, (0.12, 1, 0.1), 8, 13), (0.655, (0.8, 0.55, 0.3), 5, -19), (0.45, (-0.55, 0.45, 0.8), 3, 26)):
        ax = W.unit(np.array(ax, float))
        F = W.frame(ax)[:, [0, 2, 1]] * [1, 1, -1]
        F = F if np.linalg.det(F) > 0 else F * [-1, 1, 1]
        still.append(M.place(line(r), F))
        parts.append((None, tuple(ax), rate, M.place(train(r, cars, -1 if rate > 0 else 1), F)))
    return M.join(*still), parts


def balloons():
    """Hot air balloons, all let go at once, each with its basket."""
    rng, out = np.random.default_rng(505), []
    for n in M.relaxed(15, 505, rounds=30, jitter=0.2):
        k, lift = rng.uniform(0.82, 1.08), rng.uniform(0.40, 0.52)
        t = np.arange(16) * math.pi / 8
        flute = 1 + 0.07 * np.cos(8 * t)
        skin = outward(M.skin([np.column_stack([r * flute * np.cos(t), r * flute * np.sin(t), 0 * t + z]) for r, z in
                               ((0.045, 0.125), (0.10, 0.20), (0.150, 0.275), (0.165, 0.335), (0.145, 0.395), (0.085, 0.437), (0.02, 0.45))]))
        s = [skin, box(0.062, 0.062, 0, 0.05), ring(0.045, 0.012, 0.052, 4)]
        s += [M.strut((0.028 * a, 0.028 * b, 0.05), (0.034 * a, 0.034 * b, 0.13), 0.007, sides=3) for a in (-1, 1) for b in (-1, 1)]
        out.append(M.place(M.join(*s) * k, seat(n, rng.uniform(0, 6)), n * lift))
    return M.join(*out)


def pomegranate():
    """A pomegranate torn open: the husk in four pieces, the crown on top, seeds packed in behind each piece."""
    rng, out = np.random.default_rng(507), []
    for k in range(4):
        a0, wide = spin(k, 4), 0.43
        rag = rng.uniform(-0.09, 0.09, 40)
        rough = lambda u, e: float(np.interp(u, np.linspace(0, 1, 20), rag[:20] if e < 0 else rag[20:]))
        f = lambda u, v: at(1, a0 + v * (wide + rough(u, v)), 0) * (0.90 * math.sin(0.34 + 2.38 * u)) + np.array([0, -0.90 * math.cos(0.34 + 2.38 * u), 0])
        out.append(outward(M.sheet(f, np.linspace(0, 1, 15), np.linspace(-1, 1, 9), 0.05)))
        for _ in range(38):
            u, v = rng.uniform(0.10, 0.90), rng.uniform(-0.80, 0.80)
            p = f(u, v) * rng.uniform(0.80, 0.89)
            o = W.unit(p)
            out.append(outward(M.spike(p + o * 0.03, p - o * 0.075, 0.042, 5, shoulder=0.35)))
    out += [outward(M.spike(at(0.10, spin(k, 6), 0.84), at(0.19, spin(k, 6), 0.965), 0.042, 4)) for k in range(6)] + [hoop(0.12, 0.84, 0.05, 0.05, 18)]
    return M.join(*out)


def masks():
    """Six faces, each in a different mood, looking out all round."""
    out = []
    arc = lambda x0, x1, y, lift, n=7: [(x, y + lift * (1 - ((2 * (x - x0) / (x1 - x0)) - 1) ** 2), 0.0) for x in np.linspace(x0, x1, n)]
    moods = [dict(mouth=-0.11, brow=0.03, slant=0.0, eye=1.0), dict(mouth=0.10, brow=0.02, slant=0.05, eye=0.7), dict(mouth=None, brow=0.07, slant=0.02, eye=1.25),
             dict(mouth=0.0, brow=0.0, slant=-0.06, eye=0.75), dict(mouth=-0.13, brow=0.05, slant=0.0, eye=0.35), dict(mouth=-0.05, brow=0.03, slant=-0.03, eye=1.0)]
    for i, (n, m) in enumerate(zip(SIX, moods)):
        t = np.arange(36) * 2 * math.pi / 36
        face = np.column_stack([0.40 * np.cos(t) * (1 - 0.14 * np.sin(-t)), 0.52 * np.sin(t), 0 * t])
        tube = lambda p, w, closed=False: M.tube(wrap(p, 0.86), w, 0.055, up=Z, closed=closed)
        s = [tube(face, 0.055, True)]
        for e in (-1, 1):
            q = np.arange(16) * math.pi / 8
            s.append(tube(np.column_stack([0.165 * e + 0.085 * np.cos(q), 0.10 + 0.062 * m["eye"] * np.sin(q), 0 * q]), 0.032, True))
            s.append(tube(np.array([(e * x, 0.225 + m["brow"] * (1 - ((x - 0.165) / 0.11) ** 2) + m["slant"] * (0.165 - x) / 0.11, 0) for x in np.linspace(0.055, 0.275, 5)]), 0.038))
        s.append(tube(np.array([(0.02, 0.13, 0.02), (0.035, 0.0, 0.05), (0.05, -0.075, 0.07), (-0.045, -0.095, 0.03)]), 0.034))
        if m["mouth"] is None:
            q = np.arange(14) * math.pi / 7
            s.append(tube(np.column_stack([0.075 * np.cos(q), -0.27 + 0.10 * np.sin(q), 0 * q]), 0.04, True))
        else:
            s.append(tube(np.array(arc(-0.18, 0.18, -0.25 - m["mouth"] * 0.5, m["mouth"])), 0.045))
            if i in (0, 4):
                s.append(tube(np.array([(-0.18, -0.25 - m["mouth"] * 0.5, 0), (0.0, -0.215 - m["mouth"] * 0.5, 0), (0.18, -0.25 - m["mouth"] * 0.5, 0)]), 0.028))
        out.append(M.place(M.join(*(outward(p) for p in s)), seat(n, (0, math.pi / 2, math.pi)[i // 2])))
    return M.join(*out)


PLACES = {"Village": village, "Feast": feast, "Icebloom": icebloom, "Ziggurat": ziggurat, "Vault": vault, "Balloons": balloons, "Pomegranate": pomegranate,
          "Masks": masks}
WORKING_PLACES = {"Lamp": lamp, "Waterwheel": waterwheel, "Flotilla": flotilla, "Railway": railway}
