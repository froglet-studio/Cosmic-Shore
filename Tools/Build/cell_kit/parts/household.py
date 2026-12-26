"""NUCLEI OUT OF A HOUSE, A SCHOOL AND A WOOD, the third set of things with names: trees, flowers and insects, then instruments, clocks,
tools and reels. Drawn like those in wild.py; a moving one returns (still, parts), as in working.py. Out is up on all of them."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .places import SIX, Z, lathe, ring, seat
from .wild import blade
from .working import outward, spin


def stood(make, n, seed, foot=0.40, tall=0.56, jitter=0.1, size=(0.85, 1.05)):
    """n things standing out from a ball of radius foot, each tall high at its largest."""
    rng, out = np.random.default_rng(seed), []
    for i, d in enumerate(M.relaxed(n, seed, rounds=40, jitter=jitter)):
        k = rng.uniform(*size)
        out.append(M.place(make(i, rng) * k, seat(d, rng.uniform(0, 6.28)), d * (foot + tall * (size[1] - k))))
    return M.join(*out)


def ball(p, r, level=1):
    v, t = M.icosphere(level)
    return outward(v[t] * np.asarray(r, float) + np.asarray(p, float))


def firs():
    """A wood of small firs, each in four skirts, standing out from the middle."""
    def fir(i, rng):
        s, skirts = [lathe([(0.026, 0.0), (0.020, 0.16)], 6)], 4 + i % 2
        for k in range(skirts):
            z, r = 0.10 + 0.38 * k / skirts, 0.155 * (1 - 0.78 * k / skirts)
            t = np.arange(14) * math.pi / 7
            jag = np.where(np.arange(14) % 2, 0.78, 1.0) * r
            rim = np.column_stack([jag * np.cos(t), jag * np.sin(t), z - 0.02 * (np.arange(14) % 2 == 0)])
            top = np.column_stack([0.012 * np.cos(t), 0.012 * np.sin(t), 0 * t + z + 0.155])
            s.append(outward(M.skin([rim * [0.3, 0.3, 1] + [0, 0, 0.035], rim, top])))
        return M.join(*s)
    return stood(fir, 26, 701, foot=0.40, tall=0.53)


def grove():
    """Round-headed trees, trunk, three boughs and a crown in lumps, as a child draws them."""
    def tree(i, rng):
        s = [lathe([(0.045, 0.0), (0.028, 0.06), (0.024, 0.24)], 7)]
        for k in range(3):
            a = spin(k, 3, rng.uniform(0, 1))
            e = np.array([0.10 * math.cos(a), 0.10 * math.sin(a), 0.33])
            s += [M.strut((0, 0, 0.20), e, 0.022), ball(e + [0, 0, 0.03], rng.uniform(0.075, 0.10))]
        return M.join(*s, ball((0, 0, 0.42), 0.105))
    return stood(tree, 19, 703, foot=0.42, tall=0.53)


def posy():
    """Open flowers on short stalks, five petals or eight, each with its boss of stamens."""
    def flower(i, rng):
        n, r = (5, 0.20) if i % 3 else (8, 0.185)
        s = [M.tube([(0, 0, 0), (0.02, 0.01, 0.18), (0, 0, 0.37)], 0.022, sides=5)]
        for k in range(n):
            a = spin(k, n)
            d, side = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            s.append(blade(np.array([0, 0, 0.375]) + d * 0.02, np.array([0, 0, 0.44 + 0.03 * (n == 8)]) + d * r, 0.085 if n == 5 else 0.05, (0, 0, -0.022), side, 0.016, 6))
        s += [M.strut((0, 0, 0.37), (0.045 * math.cos(a), 0.045 * math.sin(a), 0.475), 0.009, sides=3) for a in (spin(k, 7) for k in range(7))]
        leaf = blade((0.01, 0, 0.12), (0.14, 0, 0.22), 0.035, (0, 0, 0.025), (0, 1, 0), 0.012, 5)
        return M.join(*s, ball((0, 0, 0.385), (0.042, 0.042, 0.03), 0), leaf)
    return stood(flower, 23, 705, foot=0.44, tall=0.48)


def butterfly(spread):
    """A butterfly: y is ahead, z is up."""
    s = [outward(M.spike((0, -0.10, 0), (0, 0.10, 0), 0.016, 5, shoulder=0.8))]
    c, h = math.cos(spread), math.sin(spread)
    for e in (-1, 1):
        for out, y0, y1, w in ((0.20, 0.03, 0.13, 0.078), (0.145, -0.02, -0.12, 0.066)):
            tip = np.array([e * out * c, y1, out * h])
            s.append(blade((e * 0.008, y0, 0.0), tip, w, (0, 0, 0), (0.25 * e * c, 1, 0.25 * h), 0.010, 6, lambda t: math.sin(math.pi * min(1, 0.10 + 0.80 * t)) ** 0.7))
        s.append(M.strut((0, 0.09, 0.0), (e * 0.045, 0.17, 0.035), 0.006, sides=3))
    return M.join(*s)


def circling(makes, rows):
    """Rings of small things going round the middle, each ring its own way: rows are (axis, radius, how many, rate). A thing faces along its ring."""
    parts = []
    for i, (ax, r, n, rate) in enumerate(rows):
        ax = W.unit(np.array(ax, float))
        x, y = W.tangent_pair(ax)
        s = []
        for k in range(n):
            a = spin(k, n, 0.5 * i)
            o = x * math.cos(a) + y * math.sin(a)
            way = np.cross(ax, o) * (1 if rate > 0 else -1)
            s.append(M.place(makes(k, i), np.column_stack([np.cross(way, o), way, o]), o * r))
        parts.append((None, tuple(ax), rate, M.join(*s)))
    return parts


def flutter():
    """Butterflies going round and round the middle on four tilted ways."""
    lifts = (0.25, 0.75, 1.1, 0.5)
    parts = circling(lambda k, i: butterfly(lifts[(k + i) % 4]) * 1.12, (((0.1, 1, 0.1), 0.80, 7, 13), ((0.9, 0.35, 0.3), 0.64, 5, -17), ((-0.4, 0.4, 0.9), 0.48, 4, 21)))
    return ring(0.07, 0.02, 0.0, 12), parts


def ant():
    """An ant: y is ahead, z is up."""
    s = [ball((0, -0.075, 0.045), (0.036, 0.054, 0.034), 1), ball((0, 0.0, 0.045), (0.021, 0.034, 0.021), 0), ball((0, 0.062, 0.05), (0.030, 0.028, 0.025), 0), M.strut((0, -0.04, 0.045), (0, 0.045, 0.047), 0.014, sides=4)]
    for e in (-1, 1):
        for y, f in ((0.018, 0.075), (0.0, 0.0), (-0.015, -0.08)):
            s.append(M.tube([(e * 0.014, y, 0.04), (e * 0.058, y + 0.5 * f, 0.068), (e * 0.088, y + f, 0.0)], 0.009, sides=3))
        s.append(M.tube([(e * 0.012, 0.08, 0.06), (e * 0.035, 0.105, 0.085), (e * 0.040, 0.145, 0.065)], 0.007, sides=3))
    return M.join(*s)


def marchers():
    """Ants in file round three hoops of twig, every other one carrying a leaf over its head."""
    one = ant() * 1.35
    laden = M.join(one, blade((0.0, 0.06, 0.10), (0.03, -0.05, 0.27), 0.075, (0, 0, 0), (1, 0.2, 0), 0.010, 6), M.strut((0, 0.08, 0.07), (0, 0.055, 0.11), 0.01, sides=3))
    rows = (((0.15, 1, 0.1), 0.72, 9, -7), ((0.95, 0.3, 0.1), 0.55, 6, 9), ((-0.2, 0.3, 0.95), 0.39, 4, -11))
    twigs = []
    for ax, r, _n, _rate in rows:
        x, y = W.tangent_pair(W.unit(np.array(ax, float)))
        a = np.arange(48) * 2 * math.pi / 48
        bump = r - 0.018 + 0.006 * np.sin(5 * a)
        twigs.append(M.tube(np.outer(bump * np.cos(a), x) + np.outer(bump * np.sin(a), y), 0.030, sides=5, closed=True, up=ax))
    return M.join(*twigs), circling(lambda k, i: laden if k % 2 else one, rows)


def band():
    """Horns, drums and bells, all let go of at once and pointing outward."""
    t = np.linspace(0, 2 * math.pi * 0.92, 16)
    def horn():
        coil = np.column_stack([0.085 * np.cos(t), 0.022 * (t / t[-1] - 0.5) * 2, 0.15 + 0.085 * np.sin(t)])
        return M.join(M.tube(coil, 0.024, sides=5, up=(0, 1, 0)), M.tube([coil[-1], coil[-1] + [0.012, 0, 0.09], (0.03, 0.02, 0.36)], 0.026, sides=6),
                      M.place(lathe([(0.012, 0.0), (0.022, 0.07), (0.05, 0.13), (0.115, 0.17), (0.105, 0.172), (0.03, 0.12)], 12), None, (0.03, 0.02, 0.34)), M.tube([coil[0], coil[0] + [0.01, 0, -0.12]], 0.018, sides=5))
    def drum():
        s = [ring(0.12, 0.022, z, 16, 0.03) for z in (0.12, 0.34)] + [lathe([(0.112, 0.345), (0.112, 0.352)], 16)]
        zig = [(0.122 * math.cos(spin(k, 14)), 0.122 * math.sin(spin(k, 14)), 0.135 if k % 2 else 0.325) for k in range(14)]
        s += [M.strut(zig[k - 1], zig[k], 0.010, sides=3) for k in range(14)]
        return M.join(*s, *(M.join(M.strut((e * 0.10, 0.02, 0.50), (e * 0.015, -0.01, 0.385), 0.012), ball((e * 0.012, -0.01, 0.38), 0.018, 0)) for e in (-1, 1)))
    def bell():
        return M.join(lathe([(0.018, 0.0), (0.024, 0.10), (0.018, 0.17)], 8), lathe([(0.02, 0.17), (0.055, 0.19), (0.07, 0.25), (0.082, 0.33), (0.125, 0.40), (0.112, 0.40), (0.065, 0.32), (0.02, 0.22)], 14), M.strut((0, 0, 0.22), (0.02, 0, 0.42), 0.010, sides=3), ball((0.02, 0, 0.425), 0.026, 0))
    kinds = (horn(), drum(), bell())
    return stood(lambda i, rng: kinds[i % 3], 17, 707, foot=0.40, tall=0.54)


def clocks():
    """Six clock faces looking out, every one going, no two agreeing."""
    still, parts = [], []
    for i, n in enumerate(SIX):
        F = seat(n)
        s = [ring(0.43, 0.05, 0.70, 36, 0.05), ring(0.37, 0.014, 0.70, 30, 0.014), ring(0.045, 0.022, 0.70, 10, 0.03)]
        s += [M.strut(((0.31 if k % 3 else 0.27) * math.cos(a), (0.31 if k % 3 else 0.27) * math.sin(a), 0.70), (0.36 * math.cos(a), 0.36 * math.sin(a), 0.70), 0.018 if k % 3 else 0.034, 0.022, up=Z) for k, a in ((k, spin(k, 12)) for k in range(12))]
        a = 1.1 + 2.3 * i
        s.append(M.strut((0, 0, 0.715), (0.19 * math.cos(a), 0.19 * math.sin(a), 0.715), 0.034, 0.014, up=Z, pinch=0.5))
        still.append(M.place(M.join(*s), F))
        a = 0.4 + 1.7 * i
        hand = M.join(M.strut((-0.07 * math.cos(a), -0.07 * math.sin(a), 0.745), (0.31 * math.cos(a), 0.31 * math.sin(a), 0.745), 0.022, 0.014, up=Z, pinch=0.5), lathe([(0.028, 0.735), (0.028, 0.757)], 8))
        parts.append((None, tuple(n), (24, 30, 20, 36, 27, 22)[i], M.place(hand, F)))
    return M.join(*still), parts


def atom():
    """An atom as the old books drew it: a knot of balls, and smaller ones racing round it on tilted hoops."""
    still, parts = [ball(p * 0.105, 0.085) for p in np.concatenate([M.relaxed(12, 709, rounds=40, jitter=0.0), np.zeros((1, 3))])], []
    for i, (ax, r, n, rate) in enumerate((((0.0, 1, 0.12), 0.90, 3, 34), ((0.95, 0.35, 0.2), 0.80, 2, -46), ((-0.75, 0.5, 0.6), 0.70, 3, 40), ((0.3, 0.45, -0.9), 0.60, 2, -58), ((0.55, -0.7, 0.55), 0.46, 1, 75))):
        ax = W.unit(np.array(ax, float))
        x, y = W.tangent_pair(ax)
        t = np.arange(48) * 2 * math.pi / 48
        still.append(M.tube(r * (np.outer(np.cos(t), x) + np.outer(np.sin(t), y)), 0.016, sides=4, up=ax, closed=True))
        parts.append((None, tuple(ax), rate, M.join(*(ball(r * (x * math.cos(a) + y * math.sin(a)), 0.058) for a in (spin(k, n, i) for k in range(n))))))
    return M.join(*still), parts


def toolbox():
    """Hammers, spanners, saws and screwdrivers, handles together."""
    flat = lambda pts, w: outward(M.skin([np.array([(x, y, z) for x, z in pts]) for y in (-w / 2, w / 2)]))
    def hammer():
        return M.join(lathe([(0.020, 0.0), (0.026, 0.08), (0.016, 0.22), (0.016, 0.44)], 7), M.strut((-0.02, 0, 0.42), (0.10, 0, 0.42), 0.065, sides=8), M.strut((-0.02, 0, 0.42), (-0.12, 0, 0.40), 0.05, 0.03, up=Z, pinch=0.5))
    def spanner():
        a = np.linspace(-0.95, math.pi + 0.95, 13)
        jaw = M.tube(np.column_stack([0.058 * np.cos(a), 0 * a, 0.44 - 0.058 * np.sin(a)]), 0.045, 0.030, up=(0, 1, 0))
        q = np.arange(10) * math.pi / 5
        return M.join(jaw, M.strut((0, 0, 0.08), (0, 0, 0.37), 0.042, 0.022, up=(0, 1, 0)), M.tube(np.column_stack([0.042 * np.cos(q), 0 * q, 0.045 + 0.042 * np.sin(q)]), 0.026, 0.028, up=(0, 1, 0), closed=True))
    def saw():
        teeth = [M.strut((0.085, 0, z), (0.110, 0, z + 0.012), 0.020, 0.010, up=(0, 1, 0), sides=3) for z in np.arange(0.17, 0.49, 0.030)]
        grip = [(-0.045, 0, 0.0), (0.06, 0, 0.0), (0.075, 0, 0.12), (-0.03, 0, 0.13)]
        return M.join(flat([(-0.055, 0.13), (0.088, 0.13), (0.088, 0.50), (0.030, 0.50)], 0.012), M.tube(grip, 0.032, 0.032, up=(0, 1, 0), closed=True), *teeth)
    def driver():
        return M.join(lathe([(0.018, 0.0), (0.036, 0.03), (0.034, 0.15), (0.016, 0.18)], 6), M.strut((0, 0, 0.17), (0, 0, 0.45), 0.020, sides=6), M.strut((0, 0, 0.44), (0, 0, 0.50), 0.040, 0.010, up=(0, 1, 0)))
    kinds = (hammer(), spanner(), saw(), driver())
    return stood(lambda i, rng: kinds[i % 4], 25, 711, foot=0.42, tall=0.51)


def reels():
    """Cotton reels, wound, their loose ends going from each to the next."""
    rng, out = np.random.default_rng(713), []
    d = M.relaxed(16, 713, rounds=40, jitter=0.0)
    for i, n in enumerate(d):
        s = [lathe([(0.115, 0.0), (0.115, 0.028), (0.045, 0.045), (0.045, 0.255), (0.115, 0.272), (0.115, 0.30), (0.03, 0.30)], 12)]
        s += [ring(0.062 + 0.020 * math.sin(math.pi * (z - 0.05) / 0.2), 0.026, z, 12, 0.024) for z in np.arange(0.065, 0.24, 0.028)]
        out.append(M.place(M.join(*s), seat(W.unit(n + 0.35 * rng.normal(size=3)), rng.uniform(0, 6)), n * 0.60))
        m = d[np.argsort(np.linalg.norm(d - n, axis=1))[1 + i % 3]]
        u = np.linspace(0, 1, 12)[:, None]
        way = W.unit(n * (1 - u) + m * u)
        side = W.unit(np.cross(n, m))
        out.append(M.tube(way * (0.76 + 0.12 * np.sin(math.pi * u)) + side * 0.10 * np.sin(2 * math.pi * u), 0.013, sides=3))
    return M.join(*out)


HOUSEHOLD = {"Firs": firs, "Grove": grove, "Posy": posy, "Band": band, "Toolbox": toolbox, "Reels": reels}
WORKING_HOUSEHOLD = {"Flutter": flutter, "Marchers": marchers, "Clocks": clocks, "Atom": atom}
