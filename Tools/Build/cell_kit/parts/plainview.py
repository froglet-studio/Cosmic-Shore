"""NUCLEI FOR CELLS WHOSE MIDDLE IS IN PLAIN VIEW, the sixth set of things with names: cats, dice, letters, hands, telephones, shears,
flasks, cakes, ducks, hearts, padlocks and candles. `cell_parts.py covered` found the cells first: two hundred open ones about small
and domestic things that still wore a knot, a lattice or a heap of balls. Drawn like those in toybox.py; out is up on all of them."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .belongings import ellipse
from .household import ball, stood
from .places import lathe, ring
from .toybox import box, plate
from .wild import blade
from .working import outward, spin


def among(kinds, n, seed, foot, tall, size):
    """n things from these kinds, taken in turn, standing out."""
    return stood(lambda i, rng: kinds[i % len(kinds)], n, seed, foot=foot, tall=tall, size=size)


def turned(s, a):
    """Turned about the way it stands."""
    c, q = math.cos(a), math.sin(a)
    return M.place(s, np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.0]]))


def ears(at, wide, high, apart):
    return [outward(M.spike(np.array(at) + [e * apart, 0, 0], np.array(at) + [e * apart * 1.35, 0, high], wide, 4, shoulder=0.05)) for e in (-1, 1)]


def cats():
    """Cats: sitting up, stretched with their tails in the air, and one curled round asleep."""
    whisk = lambda at: [M.strut(np.array(at) + [e * 0.02, 0.0, 0], np.array(at) + [e * 0.13, 0.02, 0.02 * f], 0.006, sides=3) for e in (-1, 1) for f in (-1, 1)]
    head = lambda at: M.join(ball(at, (0.072, 0.066, 0.062)), ball(np.array(at) + [0, 0.058, -0.018], (0.034, 0.028, 0.024), 0), *ears(np.array(at) + [0, 0, 0.035], 0.034, 0.085, 0.042), *whisk(np.array(at) + [0, 0.075, -0.015]))
    sitting = M.join(ellipse([(0.06, 0.08, 0.0, 0), (0.105, 0.125, 0.04, -0.02), (0.10, 0.115, 0.12, -0.02), (0.066, 0.072, 0.24, 0.01), (0.045, 0.045, 0.31, 0.02)], 12), head((0, 0.035, 0.355)),
                     *(M.tube([(e * 0.04, 0.05, 0.22), (e * 0.042, 0.092, 0.10), (e * 0.042, 0.10, 0.015), (e * 0.042, 0.13, 0.012)], 0.036, sides=5) for e in (-1, 1)), M.tube([(0.03, -0.12, 0.03), (0.13, -0.10, 0.025), (0.17, 0.0, 0.025), (0.14, 0.09, 0.03)], 0.034, sides=5, taper=lambda t: 1.1 - 0.4 * t))
    body = outward(M.skin([np.array([(r * math.cos(t), y, z + q * math.sin(t)) for t in np.arange(10) * math.pi / 5]) for y, z, r, q in ((-0.17, 0.215, 0.035, 0.04), (-0.13, 0.205, 0.062, 0.066), (0.0, 0.195, 0.058, 0.060), (0.10, 0.20, 0.060, 0.064), (0.16, 0.235, 0.035, 0.04))]))
    walking = M.join(body, head((0, 0.215, 0.29)), M.tube([(0, 0.13, 0.22), (0, 0.19, 0.27)], 0.07, sides=6), M.tube([(0, -0.16, 0.23), (0, -0.23, 0.30), (0, -0.215, 0.42), (0.03, -0.17, 0.47)], 0.032, sides=5, taper=lambda t: 1.1 - 0.4 * t),
                     *(M.tube([(e * 0.036, y, 0.19), (e * 0.038, y + b, 0.10), (e * 0.036, y + 2 * f, 0.012), (e * 0.036, y + 2 * f + 0.03, 0.010)], 0.034, sides=5) for e, y, b, f in ((-1, -0.12, -0.03, 0.02), (1, -0.12, -0.02, -0.03), (-1, 0.11, 0.01, -0.02), (1, 0.11, 0.02, 0.03))))
    a = np.linspace(-0.2, 1.62 * math.pi, 15)
    curl = M.tube(np.column_stack([0.115 * np.cos(a), 0.115 * np.sin(a), 0.075 + 0 * a]), 0.13, sides=8, taper=lambda t: 0.55 + 1.9 * t * (1 - t) + 0.25 * (1 - t))
    asleep = M.join(curl, turned(head((0, 0.10, 0.12)), 0.7), M.tube([(-0.03, -0.13, 0.05), (0.09, -0.19, 0.04), (0.19, -0.08, 0.04), (0.20, 0.06, 0.05)], 0.034, sides=5))
    return among((sitting, walking, sitting, asleep, walking), 16, 1001, 0.50, 0.40, (1.05, 1.25))


def dice():
    """Dice in the air, cut corners and raised pips, no two showing the same."""
    h, c = 0.13, 0.026
    pts = np.array([[x * a, y * b, z * d] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for a, b, d in ((h, h - c, h - c), (h - c, h, h - c), (h - c, h - c, h))])
    q = 0.062
    spots = {1: [(0, 0)], 2: [(-q, -q), (q, q)], 3: [(-q, -q), (0, 0), (q, q)], 4: [(-q, -q), (q, q), (-q, q), (q, -q)], 5: [(-q, -q), (q, q), (-q, q), (q, -q), (0, 0)], 6: [(-q, k * q) for k in (-1, 0, 1)] + [(q, k * q) for k in (-1, 0, 1)]}
    s = [outward(pts[M.hull(pts)])]
    for ax, (lo, hi) in enumerate(((1, 6), (2, 5), (3, 4))):
        for e, n in ((-1, lo), (1, hi)):
            z = np.roll(np.array([e, 0, 0.0]), ax)
            x, y = W.tangent_pair(z)
            s += [M.place(lathe([(0.024, -0.004), (0.024, 0.008), (0.012, 0.014)], 7), np.column_stack([x, np.cross(z, x), z]), z * h + x * u + y * v) for u, v in spots[n]]
    one = M.join(*s)
    turns = [W.frame(W.unit(np.array(v, float))) for v in ((1, 1, 1), (1, 0.3, 0.2), (-0.4, 1, 0.6), (0.2, -0.7, 1), (1, -1, 0.3))]
    return among([M.place(one, R, (0, 0, 0.17)) for R in turns], 17, 1003, 0.55, 0.34, (1.0, 1.2))


def post():
    """The morning's letters: envelopes shut and open, a parcel in string, and a pillar box now and then."""
    thin = 0.022
    def envelope(ajar):
        s = [box((-0.17, -thin, 0.02), (0.17, thin, 0.25)), M.strut((-0.165, thin + 0.004, 0.245), (0, thin + 0.008, 0.12), 0.012, sides=4), M.strut((0.165, thin + 0.004, 0.245), (0, thin + 0.008, 0.12), 0.012, sides=4),
             box((0.09, -thin - 0.010, 0.175), (0.15, -thin + 0.002, 0.235)), *(M.strut((-0.11, -thin - 0.003, z), (0.03, -thin - 0.003, z), 0.010, sides=4) for z in (0.09, 0.125))]
        if ajar:
            s += [outward(M.slab(np.array([(-0.17, 0.25), (0.17, 0.25), (0.0, 0.385)]), 0.014)) + [0, thin * 0.6, 0], box((-0.13, -0.010, 0.22), (0.13, 0.004, 0.33))]
        else:
            s.append(outward(M.place(lathe([(0.028, 0.0), (0.022, 0.012)], 8), np.array([[1.0, 0, 0], [0, 0, 1], [0, 1, 0]]), (0, thin + 0.004, 0.13))))
        return M.join(*s)
    tie = lambda p: M.tube(np.array(p), 0.013, sides=4, closed=True, up=np.cross(np.array(p[1], float) - p[0], np.array(p[2], float) - p[1]))
    parcel = M.join(box((-0.14, -0.10, 0.0), (0.14, 0.10, 0.18)), tie([(0, -0.10, 0), (0, 0.10, 0), (0, 0.10, 0.18), (0, -0.10, 0.18)]), tie([(-0.14, 0, 0), (0.14, 0, 0), (0.14, 0, 0.18), (-0.14, 0, 0.18)]), *(M.tube([(0, 0, 0.18), (e * 0.05, 0.03, 0.235), (e * 0.09, 0.0, 0.22), (e * 0.02, -0.01, 0.185)], 0.012, sides=4) for e in (-1, 1)))
    pillar = M.join(lathe([(0.10, 0.0), (0.10, 0.045), (0.088, 0.055), (0.088, 0.33), (0.115, 0.345), (0.115, 0.375), (0.07, 0.415), (0.015, 0.43)], 16), box((-0.055, 0.075, 0.275), (0.055, 0.105, 0.30)), box((-0.045, 0.075, 0.14), (0.045, 0.098, 0.22)))
    return among((envelope(False), envelope(True), parcel, envelope(True), pillar, envelope(False)), 19, 1005, 0.50, 0.42, (1.0, 1.2))


def hands():
    """Hands held up and out: open, pointing, waving, and one with its thumb up."""
    def hand(bends, thumb):
        s = [outward(M.skin([np.array([(x * w, y * d + 0.0, z) for x, y in ((-1, -0.6), (-0.7, -1), (0.7, -1), (1, -0.6), (1, 0.6), (0.7, 1), (-0.7, 1), (-1, 0.6))]) for w, d, z in ((0.048, 0.038, 0.0), (0.045, 0.036, 0.06), (0.080, 0.036, 0.13), (0.088, 0.034, 0.225), (0.080, 0.026, 0.245))])),
             ring(0.055, 0.03, 0.02, 14, 0.04)]
        for k, b in enumerate(bends):
            x, n = -0.064 + 0.043 * k, (0.125, 0.165, 0.175, 0.150)[3 - k]
            p, d = np.array([x, 0, 0.235]), 0.0
            way = [p]
            for j in range(3):
                d += b * (0.55, 1.0, 0.9)[j]
                p = p + n * (0.42, 0.33, 0.25)[j] * np.array([0.35 * x / 0.064 * 0.5 * math.cos(d), math.sin(d), math.cos(d)])
                way.append(p)
            s += [M.tube(way, 0.040, sides=6, taper=lambda t: 1.05 - 0.25 * t), ball(way[-1], (0.0175,) * 3, 0)]
        tip = np.array([0.155, 0.02, 0.24]) if thumb == "out" else np.array([0.115, 0.03, 0.34]) if thumb == "up" else np.array([0.02, 0.075, 0.22])
        s += [M.tube([(0.055, 0.005, 0.10), (0.10, 0.02, 0.16), tip], 0.046, sides=6, taper=lambda t: 1.15 - 0.35 * t), ball(tip, (0.020,) * 3, 0)]
        return M.join(*s)
    kinds = (hand((0.05, 0.0, 0.0, 0.05), "out"), hand((1.35, 1.35, 1.35, 0.0), "in"), hand((0.25, 0.2, 0.2, 0.25), "out"), hand((1.35, 1.35, 1.35, 1.35), "up"), hand((1.35, 1.35, 0.0, 0.0), "in"))
    return among(kinds, 19, 1007, 0.46, 0.45, (1.0, 1.2))


def telephones():
    """Telephones with dials, some on their rests and some off the hook."""
    t = np.linspace(0, 1, 9)
    grip = np.column_stack([0.17 * (2 * t - 1), 0 * t, 0.045 * np.sin(math.pi * t)])
    set_ = M.join(M.tube(grip, 0.036, sides=6), *(M.place(lathe([(0.030, 0.012), (0.058, -0.02), (0.058, -0.045), (0.045, -0.052)], 12), None, (e * 0.165, 0, 0.0)) for e in (-1, 1)))
    foot = M.skin([np.array([(-a, -b, z), (a, -b, z), (a, c, z), (-a, c, z)]) for a, b, c, z in ((0.155, 0.12, 0.15, 0.0), (0.155, 0.12, 0.15, 0.03), (0.085, 0.075, 0.03, 0.17), (0.085, 0.07, 0.02, 0.19))])
    lean = W.unit(np.array([0, 0.85, 0.72]))
    x = np.array([1.0, 0, 0])
    R = np.column_stack([x, np.cross(lean, x), lean])
    dial = M.join(ring(0.066, 0.022, 0.012, 18), lathe([(0.030, 0.0), (0.030, 0.018), (0.02, 0.024)], 10), *(M.place(lathe([(0.0105, 0.010), (0.0105, 0.030)], 5), None, (0.066 * math.cos(a), 0.066 * math.sin(a), 0)) for a in (0.5 + 0.55 * k for k in range(10))))
    cradle = [M.strut((e * 0.06, y, 0.17), (e * 0.075, y, 0.235), 0.02, sides=4) for e in (-1, 1) for y in (-0.055, 0.01)]
    base = M.join(outward(foot), M.place(dial, R, (0, 0.093, 0.105)), *cradle)
    a = np.linspace(0, 9 * 2 * math.pi, 64)
    u = np.linspace(0, 1, 64)
    path = np.column_stack([-0.15 - 0.10 * np.sin(math.pi * u) + 0.05 * u, 0.02 * u, 0.04 + 0.33 * u])
    cord = M.tube(path + np.column_stack([0.018 * np.cos(a), 0.018 * np.sin(a), 0 * a]), 0.010, sides=3)
    on = M.join(base, M.place(set_, None, (0, -0.02, 0.265)))
    c, s = math.cos(0.7), math.sin(0.7)
    off = M.join(base, cord, M.place(set_, np.array([[c, 0, -s], [0, 1.0, 0], [s, 0, c]]), (-0.04, 0.02, 0.44)))
    return among((on, off, on), 12, 1009, 0.52, 0.36, (1.05, 1.25))


def shears():
    """Scissors, open and half open, blades out."""
    def pair(a):
        s = []
        for e in (-1, 1):
            c, q = math.cos(a), e * math.sin(a)
            half = M.join(plate([(-0.018, 0.0), (0.020, 0.0), (0.022, 0.12), (0.002, 0.30), (-0.018, 0.12)], 0.009 * e, 0.016), M.tube([(0, 0.009 * e, 0.01), (-0.004 * e, 0.006 * e, -0.05), (-0.030 * e, 0, -0.09)], 0.022, sides=5),
                          M.tube([(-0.055 * e + 0.044 * math.cos(b), 0, -0.145 + 0.062 * math.sin(b)) for b in (spin(k, 16) for k in range(16))], 0.022, sides=5, closed=True, up=(0, 1, 0)))
            s.append(M.place(half, np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]])))
        pin = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])
        return M.join(*s, M.place(lathe([(0.018, -0.024), (0.018, 0.024)], 8), pin)) * 1.12 + [0, 0, 0.23]
    return among((pair(0.42), pair(0.25), pair(0.62), pair(0.33)), 25, 1011, 0.42, 0.52, (0.95, 1.15))


def flasks():
    """A chemist's shelf: conical flasks, round ones, tubes in a rack and a retort, some of them bubbling over."""
    fizz = lambda z, r: [ball((r * math.cos(3 * k), r * math.sin(3 * k), z + 0.035 * k), (0.016 - 0.002 * k,) * 3, 0) for k in range(4)]
    cone = M.join(lathe([(0.115, 0.0), (0.125, 0.015), (0.120, 0.035), (0.036, 0.23), (0.034, 0.32), (0.048, 0.33), (0.046, 0.342), (0.022, 0.335)], 16), ring(0.092, 0.012, 0.095, 16), *fizz(0.37, 0.022))
    t = np.linspace(0, math.pi * 0.90, 8)
    bulb = M.join(lathe([(0.110 * math.sin(a) + 0.004, 0.115 - 0.110 * math.cos(a)) for a in t] + [(0.032, 0.36), (0.046, 0.37), (0.030, 0.38)], 16), ring(0.118, 0.016, 0.10, 18), *(M.strut((0.11 * math.cos(a), 0.11 * math.sin(a), 0.10), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.0), 0.014, sides=4) for a in (spin(k, 3) for k in range(3))), *fizz(0.41, 0.015))
    retort = M.join(lathe([(0.100 * math.sin(a) + 0.004, 0.135 - 0.100 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], 14), M.tube([(0, 0, 0.21), (0.03, 0, 0.285), (0.12, 0, 0.275), (0.21, 0, 0.185), (0.26, 0, 0.115)], 0.075, sides=8, taper=lambda u: 1.0 - 0.6 * u), ring(0.085, 0.016, 0.055, 16), *(M.strut((0.085 * math.cos(a), 0.085 * math.sin(a), 0.055), (0.11 * math.cos(a), 0.11 * math.sin(a), 0.0), 0.014, sides=4) for a in (spin(k, 3) for k in range(3))))
    rack = M.join(box((-0.16, -0.05, 0.0), (0.16, 0.05, 0.025)), box((-0.16, -0.05, 0.17), (0.16, 0.05, 0.19)), *(box((e * 0.15 - 0.01, -0.05, 0.02), (e * 0.15 + 0.01, 0.05, 0.175)) for e in (-1, 1)), *(M.place(lathe([(0.010, 0.035), (0.028, 0.055), (0.028, 0.30), (0.036, 0.31), (0.028, 0.316)], 9), None, (x, 0, 0)) for x in (-0.095, 0.0, 0.095)))
    return among((cone, bulb, rack, cone, retort), 18, 1013, 0.48, 0.42, (1.0, 1.2))


def cakes():
    """Cakes: one with three tiers and its candles lit, a slice cut out, little ones in paper cases, a cherry on each."""
    def drip(r, z, n):
        return [M.tube([(r * math.cos(a), r * math.sin(a), z), (r * 1.03 * math.cos(a), r * 1.03 * math.sin(a), z - 0.03 - 0.022 * (k % 3))], 0.030, sides=5) for k, a in ((k, spin(k, n)) for k in range(n))]
    candle = lambda x, y, z: [M.strut((x, y, z), (x, y, z + 0.065), 0.014, sides=5), outward(M.spike((x, y, z + 0.068), (x, y, z + 0.108), 0.011, 5, shoulder=0.35))]
    tiers = M.join(lathe([(0.19, 0.0), (0.20, 0.008), (0.19, 0.016)], 20), *(lathe([(r, z), (r, z + 0.095), (r - 0.012, z + 0.105)], 18) for r, z in ((0.160, 0.018), (0.115, 0.123), (0.070, 0.228))), *drip(0.160, 0.120, 12), *drip(0.115, 0.225, 9), *drip(0.070, 0.330, 6), *(p for k in range(5) for p in candle(0.042 * math.cos(spin(k, 5)), 0.042 * math.sin(spin(k, 5)), 0.33)))
    a = np.linspace(-0.36, 0.36, 6)
    wedge = lambda z0, z1, r: outward(M.skin([np.vstack([[(0, -0.13, z)], np.column_stack([r * np.sin(a), r * np.cos(a) - 0.13, 0 * a + z])]) for z in (z0, z1)]))
    piece = M.join(wedge(0.0, 0.062, 0.30), wedge(0.066, 0.082, 0.306), wedge(0.086, 0.150, 0.30), wedge(0.154, 0.176, 0.310), ball((0, 0.09, 0.205), (0.034,) * 3), M.tube([(0, 0.09, 0.235), (0.012, 0.09, 0.27), (0.04, 0.09, 0.29)], 0.008, sides=3))
    n = np.arange(24) * math.pi / 12
    pleat = lambda r, z: np.column_stack([r * (1 + 0.05 * (-1.0) ** np.arange(24)) * np.cos(n), r * (1 + 0.05 * (-1.0) ** np.arange(24)) * np.sin(n), 0 * n + z])
    swirl = np.linspace(0, 1, 26)
    small = M.join(outward(M.skin([pleat(0.075, 0.0), pleat(0.115, 0.12)])), M.tube(np.column_stack([0.082 * (1 - swirl) * np.cos(17 * swirl), 0.082 * (1 - swirl) * np.sin(17 * swirl), 0.135 + 0.11 * swirl]), 0.062, sides=6, taper=lambda u: 1.1 - 0.5 * u), ball((0, 0, 0.275), (0.032,) * 3))
    return among((tiers, small, piece, small, tiers, piece), 17, 1015, 0.50, 0.41, (0.98, 1.2))


def ducks():
    """Ducks and their ducklings, afloat on nothing."""
    def duck(look, up):
        rows = ((-0.215, 0.012, 0.018, 0.165), (-0.17, 0.050, 0.035, 0.130), (-0.09, 0.098, 0.075, 0.095), (0.02, 0.110, 0.092, 0.090), (0.11, 0.080, 0.080, 0.100), (0.155, 0.030, 0.035, 0.120))
        body = outward(M.skin([np.array([(r * math.cos(t), y, z + h * math.sin(t)) for t in np.arange(12) * math.pi / 6]) for y, r, h, z in rows]))
        hd = np.array([0.05 * look, 0.135, 0.285])
        d = W.unit(np.array([0.8 * look, 1.0, 0.0]))
        side = np.cross(d, (0, 0, 1.0))
        bill = outward(M.skin([hd + np.array([d * o + side * x + np.array([0, 0, z]) for x, z in ((-w, 0), (0, -t), (w, 0), (0, t))]) for o, w, t in ((0.045, 0.026, 0.022), (0.085, 0.024, 0.010), (0.125, 0.030, 0.007), (0.135, 0.018, 0.005))]))
        s = [body, M.tube([(0, 0.10, 0.12), (0, 0.135, 0.20), hd - [0, 0, 0.01]], 0.070, sides=7, taper=lambda t: 1.25 - 0.4 * t), ball(hd, (0.056, 0.060, 0.052)), bill]
        s += [ball(hd + d * 0.030 + side * e * 0.045 + [0, 0, 0.016], (0.010,) * 3, 0) for e in (-1, 1)]
        for e in (-1, 1):
            s.append(blade((e * 0.100, 0.08, 0.11), (e * (0.30 if up else 0.085), -0.12, 0.30 if up else 0.165), 0.062, (e * 0.03, 0, 0.02), (0, 0.3, 1) if not up else (0, 1, 0.2), 0.022, 6))
        return M.join(*s)
    small = duck(0, False) * 0.52
    brood = M.join(M.place(small, None, (-0.09, 0.05, 0)), M.place(small, None, (0.10, -0.04, 0)), M.place(small, None, (0.02, 0.21, 0)))
    return among((duck(0, False), duck(1, False), brood, duck(0, True), duck(-1, False)), 18, 1017, 0.54, 0.34, (1.05, 1.25))


def hearts():
    """Hearts, plump, one inside another, and some with an arrow through."""
    t = np.arange(28) * math.pi / 14
    line = np.column_stack([0.0105 * 16 * np.sin(t) ** 3, 0.0105 * (13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))])
    lift = lambda k, y: np.column_stack([line[:, 0] * k, np.full(28, y), line[:, 1] * k + 0.20])
    whole = outward(M.skin([lift(0.35, -0.066), lift(0.72, -0.055), lift(0.95, -0.028), lift(1.0, 0.0), lift(0.95, 0.028), lift(0.72, 0.055), lift(0.35, 0.066)]))
    rim = lambda k, w: M.tube(lift(k, 0.0), w, sides=5, closed=True, up=(0, 1, 0))
    nested = M.join(rim(1.08, 0.030), rim(0.72, 0.026), M.place(whole, None, (0, 0, 0.13), 0.36))
    a, b = np.array([-0.24, 0.10, 0.08]), np.array([0.24, -0.10, 0.34])
    d = W.unit(b - a)
    shot = M.join(whole, M.strut(a, b, 0.016, sides=5), outward(M.spike(b, b + d * 0.07, 0.034, 4, shoulder=0.05)), *(blade(a + d * 0.02 * k, a + d * (0.02 * k - 0.03) + np.array([0, 0, e * 0.055]), 0.014, (0, 0, 0), d, 0.008, 4) for k in range(3) for e in (-1, 1)))
    return among((whole, nested, shot, nested), 19, 1019, 0.50, 0.42, (1.0, 1.22))


def padlocks():
    """Padlocks, sprung and shut, a key in one here and there, and a dial on some."""
    def lock(open_, kind):
        t = np.linspace(0, math.pi, 11)
        hoop = [(0.075 * math.cos(a), 0, 0.27 + 0.075 * math.sin(a)) for a in t]
        up = 0.055 if open_ else 0.0
        bow = M.tube([(0.075, 0, 0.17), *[(x, y, z + up) for x, y, z in hoop], (-0.075, 0, 0.26 if open_ else 0.17)], 0.034, sides=7)
        if open_:
            c, s = math.cos(0.7), math.sin(0.7)
            bow = M.place(bow - [0.075, 0, 0], np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]]), (0.075, 0, 0))
        body = M.join(outward(M.slab(np.array([(-0.125, 0.02), (-0.105, 0.0), (0.105, 0.0), (0.125, 0.02), (0.125, 0.17), (0.105, 0.19), (-0.105, 0.19), (-0.125, 0.17)]), 0.085, 0.06)))
        ahead = np.array([[1.0, 0, 0], [0, 0, 1], [0, 1, 0]])                       # a lathe's up to the lock's front
        if kind == "dial":
            front = [M.place(lathe([(0.066, 0.035), (0.066, 0.058), (0.030, 0.062), (0.026, 0.080)], 16), ahead, (0, 0, 0.095))]
        else:
            front = [M.place(lathe([(0.022, 0.035), (0.022, 0.050)], 10), ahead, (0, 0, 0.115)), box((-0.010, 0.036, 0.050), (0.010, 0.050, 0.110))]
        s = [bow, body, *(outward(f) for f in front)]
        if kind == "key":
            s += [M.strut((0, 0.04, 0.115), (0, 0.165, 0.115), 0.018, sides=6), M.tube([(0.036 * math.cos(a), 0.195 + 0.036 * math.sin(a), 0.115) for a in (spin(k, 14) for k in range(14))], 0.018, sides=5, closed=True, up=(0, 0, 1))]
        return M.join(*s)
    return among((lock(False, "hole"), lock(True, "key"), lock(False, "dial"), lock(True, "hole"), lock(False, "key")), 18, 1021, 0.50, 0.42, (1.05, 1.25))


def candles():
    """Candles, alight and dripping, in saucers with a loop to carry them by."""
    def one(h):
        flame = [(0.006, h + 0.030), (0.026, h + 0.058), (0.028, h + 0.080), (0.014, h + 0.120), (0.004, h + 0.160)]
        s = [lathe([(0.075, 0.0), (0.125, 0.022), (0.130, 0.040), (0.118, 0.040), (0.070, 0.018)], 18), lathe([(0.046, 0.012), (0.046, 0.055), (0.052, 0.060), (0.040, 0.062)], 14), M.tube([(0.120, 0, 0.032), (0.175, 0, 0.055), (0.185, 0, 0.020), (0.128, 0, 0.018)], 0.014, sides=5),
             lathe([(0.038, 0.050), (0.036, h - 0.01), (0.041, h), (0.026, h - 0.006)], 12), M.strut((0, 0, h - 0.01), (0, 0, h + 0.036), 0.007, sides=4), lathe(flame, 9)]
        s += [M.tube([(0.037 * math.cos(a), 0.037 * math.sin(a), h - 0.004), (0.042 * math.cos(a), 0.042 * math.sin(a), h - 0.05), (0.040 * math.cos(a), 0.040 * math.sin(a), h - 0.09 - 0.03 * (k % 2))], 0.018, sides=4, taper=lambda u: 0.7 + 0.6 * u) for k, a in ((k, 0.4 + 1.7 * k) for k in range(3))]
        return M.join(*s)
    return among((one(0.30), one(0.20), one(0.34), one(0.25)), 21, 1023, 0.46, 0.46, (0.95, 1.12))


PLAINVIEW = {"Cats": cats, "Dice": dice, "Post": post, "Hands": hands, "Telephones": telephones, "Shears": shears, "Flasks": flasks, "Cakes": cakes,
             "Ducks": ducks, "Hearts": hearts, "Padlocks": padlocks, "Candles": candles}
