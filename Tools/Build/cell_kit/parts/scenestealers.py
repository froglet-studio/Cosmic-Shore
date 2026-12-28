"""TWELVE MORE NUCLEI made as those in crowdpleasers.py are: an elephant in the bath, a cow over the moon, somebody sawing off the branch they are on, a pair of
boots in a chimney, five acrobats and the one underneath, a cat with a vase, a general with a pigeon, a tyrant who cannot reach, a hammock, six plates, a very
small bucket and a queen whose turn it is."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .bitparts import shoe
from .celebrities import TAU, limb, soft
from .creatures import body, outward
from .curtaincalls import around
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import seated
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .spectacles import lizard
from .standins import cloud, hand, trunk
from .sundries import flat
from .toybox import box
from .walkons import arms, cat, legs

BRIM = [(0.105, 0), (0.105, 0.012), (0.060, 0.018), (0.056, 0.085), (0.004, 0.090)]


def bird(size=1.0):
    """A plain small bird, standing, looking along y."""
    return M.join(body([(-0.085, 0.008, 0.006, 0.050), (-0.040, 0.026, 0.026, 0.056), (0.015, 0.034, 0.036, 0.066), (0.045, 0.018, 0.022, 0.088)], 7), ball((0, 0.050, 0.108), (0.022,) * 3, 1), cone((0, 0.066, 0.108), (0, 0.098, 0.102), 0.009, 4), *(M.strut((e * 0.012, 0.0, 0.040), (e * 0.012, 0.006, 0), 0.007) for e in SIDES)) * size


def leafy(size=1.0):
    """A round tree."""
    return M.join(M.strut((0, 0, 0), (0, 0, 0.12), 0.030, sides=6), ball((0, 0, 0.19), (0.085, 0.085, 0.080), 1), ball((0.05, 0.02, 0.15), (0.055,) * 3, 1), ball((-0.05, -0.02, 0.16), (0.055,) * 3, 1)) * size


def behindtheears():
    """She does her own back. She would like that noted."""
    z = -0.78; p = at(z); s = []
    # the bath: a rolled rim, a round bottom, four feet, taps
    oval = lambda r, h: np.array([p(0.36 * r * math.cos(t), 0.52 * r * math.sin(t), h) for t in around(26)])
    s += [outward(M.skin([oval(0.55, 0.09), oval(0.80, 0.12), oval(0.94, 0.28), oval(1.0, 0.52), oval(0.90, 0.52), oval(0.85, 0.44), oval(0.02, 0.44)])), M.tube([p(0.355 * math.cos(t), 0.515 * math.sin(t), 0.52) for t in around(30)], 0.060, sides=6, closed=True)]
    s += [M.tube(soft([p(a * 0.22, b * 0.33, 0.16), p(a * 0.30, b * 0.42, 0.09), p(a * 0.27, b * 0.40, 0.02), p(a * 0.33, b * 0.47, 0.015)], 3), 0.055, sides=6) for a in SIDES for b in SIDES]
    s += [M.tube(soft([p(e * 0.07, -0.50, 0.52), p(e * 0.07, -0.51, 0.62), p(e * 0.07, -0.43, 0.62), p(e * 0.07, -0.42, 0.58)], 3), 0.030, sides=6) for e in SIDES] + [M.strut(p(e * 0.07 - 0.035, -0.505, 0.645), p(e * 0.07 + 0.035, -0.505, 0.645), 0.018) for e in SIDES]
    # her: a back, a great head, ears out, the trunk right up and over
    s += [ball(p(0, -0.05, 0.56), (0.270, 0.330, 0.300), 3), ball(p(0, 0.25, 0.86), (0.180, 0.180, 0.185), 2), ball(p(0, 0.23, 0.99), (0.115, 0.115, 0.085), 2)]
    s += [M.tube(soft([p(0, 0.36, 0.84), p(0, 0.50, 0.80), p(0, 0.60, 0.95), p(0, 0.56, 1.17), p(0, 0.41, 1.33), p(0, 0.24, 1.34), p(0, 0.17, 1.27)], 4), 0.155, sides=10, taper=lambda t: 1.0 - 0.55 * t)]
    s += [M.place(flat([(0, 0.14), (0.16, 0.20), (0.30, 0.13), (0.32, -0.04), (0.22, -0.20), (0.10, -0.22), (0, -0.09)] if e > 0 else [(0, 0.14), (-0.16, 0.20), (-0.30, 0.13), (-0.32, -0.04), (-0.22, -0.20), (-0.10, -0.22), (0, -0.09)], 0.032), None, p(e * 0.135, 0.20, 0.87)) for e in SIDES]
    s += [ball(p(e * 0.105, 0.385, 0.920), (0.020,) * 3, 1) for e in SIDES] + [M.tube(soft([p(e * 0.085, 0.38, 0.77), p(e * 0.115, 0.48, 0.72), p(e * 0.110, 0.55, 0.78)], 3), 0.044, sides=6, taper=lambda t: 1.0 - 0.75 * t) for e in SIDES]
    s += [limb(soft([p(e * 0.17, 0.20, 0.56), p(e * 0.23, 0.42, 0.62), p(e * 0.22, 0.53, 0.55)], 3), 0.140, 0.1, 9) for e in SIDES] + [ball(p(e * 0.22 + 0.034 * j, 0.590, 0.545), (0.017,) * 3, 0) for e in SIDES for j in (-1, 0, 1)]
    # the shower she is giving herself, foam, a cap, a duck, a mat, a mouse with a towel
    s += [M.tube(soft([p(0.03 * i, 0.16 - 0.02 * abs(i), 1.25), p(0.075 * i, 0.09 - 0.05 * (i % 2), 1.19), p(0.115 * i, 0.03 - 0.06 * (i % 2), 1.04)], 3), 0.013) for i in range(-3, 4)] + [ball(p(x, y, h), (0.017, 0.017, 0.024), 0) for x, y, h in ((0.22, 0.02, 1.08), (-0.24, 0.0, 1.06), (0.10, -0.10, 1.02), (-0.12, -0.12, 1.05), (0.02, -0.06, 1.12))]
    r = np.random.default_rng(5); s += [ball(p(0.30 * math.cos(t) * k, 0.44 * math.sin(t) * k, 0.54 + 0.03 * q), (0.045 + 0.02 * q,) * 3, 1) for t, k, q in zip(around(18, 0.1), r.uniform(0.86, 1.04, 18), r.uniform(0, 1, 18))]
    s += [M.join(ball((0, 0, 0.03), (0.050, 0.070, 0.038), 1), ball((0, 0.045, 0.085), (0.032,) * 3, 1), cone((0, 0.07, 0.083), (0, 0.105, 0.080), 0.014, 5)) + p(0.17, -0.34, 0.50), lathe([(0.60, 0), (0.60, 0.014), (0.02, 0.018)], 30) + p(0, 0, -0.014), ring(0.94, 0.013, z, 60)]
    duck = M.join(ball((0, 0, 0.055), (0.060, 0.085, 0.050), 1), ball((0, 0.055, 0.125), (0.042,) * 3, 1), cone((0, 0.085, 0.122), (0, 0.135, 0.115), 0.020, 5), cone((0, -0.06, 0.07), (0, -0.125, 0.115), 0.028, 5)); soap = M.join(box((-0.06, -0.04, 0), (0.06, 0.04, 0.045)), *(ball(q, (k,) * 3, 1) for q, k in (((0.03, 0, 0.07), 0.030), ((-0.02, 0.01, 0.10), 0.038), ((0.02, -0.01, 0.16), 0.022))))
    brush = M.join(M.strut((0, -0.14, 0.02), (0, 0.05, 0.02), 0.024), ball((0, 0.09, 0.022), (0.036, 0.062, 0.018), 1), *(M.strut((x, y, 0.03), (x, y, 0.075), 0.010) for x in (-0.016, 0.016) for y in (0.06, 0.09, 0.12))); towel = M.join(walker(None, 1.2), box((-0.05, 0.045, 0.10), (0.05, 0.095, 0.14)))
    return still(*s), [troop(lambda k: (duck, duck, soap, towel, duck, brush)[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def overitwent():
    """She cleared it by four feet. The dish and the spoon missed it entirely."""
    z = -0.86; p = at(z); s = []
    # the moon, on its back a little, with a nose; the cow, going over
    t = np.linspace(-0.62 * math.pi, 0.62 * math.pi, 21); out = [(0.42 * math.sin(a) + 0.02, 0.62 - 0.42 * math.cos(a)) for a in t]; inn = [(0.335 * math.sin(a), 0.80 - 0.40 * math.cos(a)) for a in np.linspace(0.60 * math.pi, -0.60 * math.pi, 19)]
    s += [M.place(flat(out + inn, 0.200), None, p(0, 0, 0))]
    s += [ball(p(e * 0.10, 0.115 * d, 0.330), (0.020,) * 3, 1) for e in SIDES for d in SIDES] + [cone(p(0, 0.10 * d, 0.300), p(0, 0.18 * d, 0.270), 0.028, 5) for d in SIDES] + [M.tube(soft([p(-0.09, 0.105 * d, 0.255), p(0, 0.108 * d, 0.232), p(0.09, 0.105 * d, 0.255)], 3), 0.016) for d in SIDES]
    B = np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]) @ lean(16, 0); c = p(0, 0, 1.06); q = lambda x, y, h: c + B @ np.array([x, y, h])
    s += [M.place(body([(-0.34, 0.060, 0.080, 0.02), (-0.30, 0.115, 0.130, 0.01), (-0.12, 0.135, 0.150, -0.01), (0.10, 0.130, 0.145, 0.0), (0.25, 0.110, 0.130, 0.02), (0.31, 0.065, 0.085, 0.04)], 13), B, c)]
    s += [M.tube([q(0, 0.26, 0.05), q(0, 0.36, 0.12), q(0, 0.42, 0.16)], 0.125, 0.160, up=B @ np.array([1.0, 0, 0]), sides=9), M.tube([q(0, 0.38, 0.21), q(0, 0.45, 0.18), q(0, 0.53, 0.11), q(0, 0.575, 0.075)], 0.120, 0.115, up=B @ np.array([1.0, 0, 0]), sides=9, taper=lambda u: 1.0 - 0.22 * u)]
    s += [M.tube(soft([q(e * 0.035, 0.39, 0.25), q(e * 0.095, 0.40, 0.29), q(e * 0.090, 0.42, 0.355)], 3), 0.028, sides=5, taper=lambda u: 1.0 - 0.7 * u) for e in SIDES] + [M.place(ball((0, 0, 0), (0.052, 0.016, 0.026), 1), B, q(e * 0.110, 0.385, 0.215)) for e in SIDES] + [ball(q(e * 0.056, 0.455, 0.215), (0.015,) * 3, 1) for e in SIDES]
    for e in SIDES: s += [limb(soft([q(e * 0.075, 0.22, -0.05), q(e * 0.085, 0.36, -0.14), q(e * 0.085, 0.49 + 0.04 * e, -0.10)], 3), 0.075, 0.4, 8), limb(soft([q(e * 0.080, -0.26, -0.04), q(e * 0.090, -0.42, -0.12), q(e * 0.090, -0.57 + 0.04 * e, -0.19)], 3), 0.085, 0.45, 8), ball(q(e * 0.085, 0.49 + 0.04 * e, -0.10), (0.026,) * 3, 1), ball(q(e * 0.090, -0.57 + 0.04 * e, -0.19), (0.026,) * 3, 1)]
    s += [M.tube(soft([q(0, -0.33, 0.06), q(0.02, -0.44, 0.17), q(0.03, -0.54, 0.16), q(0.02, -0.60, 0.24)], 3), 0.022, sides=5), ball(q(0.02, -0.61, 0.26), (0.026, 0.026, 0.040), 1), ball(q(0, -0.16, -0.155), (0.070, 0.075, 0.050), 1)] + [M.place(ball((0, 0, 0), (0.016, r1, r2), 1), B, q(e * 0.128, y, h)) for e in SIDES for y, h, r1, r2 in ((-0.16, 0.03, 0.060, 0.045), (0.02, -0.03, 0.045, 0.055), (0.14, 0.05, 0.040, 0.035))]
    s += [ball(q(0, 0.27, -0.10), (0.030, 0.030, 0.036), 1), cloud(1.1) + p(-0.40, 0.10, 0.10), cloud(1.3) + p(0.36, -0.14, 0.06), cloud(0.9) + p(0.10, 0.30, 0.02)] + [M.tube(soft([p(0.62, 0.0, 0.52 + 0.10 * j), p(0.52, 0.0, 0.70 + 0.10 * j), p(0.44, 0.0, 0.80 + 0.08 * j)], 3), 0.013) for j in range(3)]
    s += [ring(0.94, 0.013, z, 60)]
    small = [(e * 0.030, 0.0, 0.0) for e in SIDES]; feet = lambda: [M.tube([(x, 0, 0.07), (x, 0.03 * (1 if x > 0 else -1), 0.035), (x, 0.045 * (1 if x > 0 else -1), 0.0)], 0.016) for x, _, _ in small]
    dish = M.join(M.place(lathe([(0.105, 0), (0.115, 0.016), (0.080, 0.022), (0.004, 0.016)], 16), lean(-90, 0), (0, 0, 0.175)), *(ball((e * 0.032, 0.026, 0.20), (0.011,) * 3, 0) for e in SIDES), M.tube([(-0.035, 0.026, 0.160), (0, 0.028, 0.145), (0.035, 0.026, 0.160)], 0.010), *(M.tube([(e * 0.105, 0, 0.17), (e * 0.150, 0.02, 0.21)], 0.014) for e in SIDES), *feet())
    spoon = M.join(ball((0, 0, 0.265), (0.050, 0.022, 0.066), 1), M.strut((0, 0, 0.07), (0, 0, 0.21), 0.026, sides=6), *(ball((e * 0.018, 0.022, 0.28), (0.008,) * 3, 0) for e in SIDES), *(M.tube([(e * 0.01, 0, 0.17), (e * 0.065, 0.02, 0.145)], 0.013) for e in SIDES), *feet())
    fiddler = M.join(cat(1.15), M.place(M.join(ball((0, 0, 0), (0.034, 0.016, 0.040), 1), ball((0, 0, 0.045), (0.027, 0.015, 0.030), 1), M.strut((0, 0, 0.05), (0, 0, 0.15), 0.012)), lean(0, 60), (0.02, 0.085, 0.115)), M.strut((-0.06, 0.105, 0.06), (0.08, 0.105, 0.17), 0.008)); star = M.join(flat([((0.085 if i % 2 == 0 else 0.036) * math.sin(TAU * i / 10), 0.16 + (0.085 if i % 2 == 0 else 0.036) * math.cos(TAU * i / 10)) for i in range(10)], 0.028))
    dog = M.join(body([(-0.08, 0.026, 0.030, 0.095), (0.0, 0.034, 0.038, 0.095), (0.07, 0.030, 0.036, 0.110)], 8), ball((0, 0.105, 0.165), (0.034, 0.040, 0.032), 1), M.strut((0, 0.13, 0.160), (0, 0.17, 0.150), 0.026, sides=6), *(M.strut((e * 0.022, y, 0.08), (e * 0.022, y, 0), 0.018) for e in SIDES for y in (-0.06, 0.055)), M.tube([(0, -0.08, 0.115), (0, -0.13, 0.17)], 0.016), *(ball((e * 0.036, 0.095, 0.155), (0.010, 0.020, 0.030), 1) for e in SIDES))
    return still(*s), [troop(lambda k: (dish, spoon, star, fiddler, star, dog, star)[k % 7] * 1.12, 21, 0.92, z, 1.0, 7)]


def wrongside():
    """He was asked if he was sure. He said he had been doing this for years."""
    z = -0.86; p = at(z); s = []
    # the tree, and the branch, with a nest at the good end
    s += [M.tube(soft([p(-0.34, 0, 0), p(-0.32, 0, 0.35), p(-0.36, 0, 0.80), p(-0.32, 0, 1.20)], 4), 0.270, sides=12, taper=lambda t: 1.10 - 0.42 * t)] + [M.tube(soft([p(-0.34, 0, 0.12), p(-0.34 + 0.20 * math.cos(t), 0.20 * math.sin(t), 0.05), p(-0.34 + 0.32 * math.cos(t), 0.32 * math.sin(t), 0.0)], 3), 0.085, sides=6, taper=lambda u: 1.0 - 0.7 * u) for t in around(6, 0.3)]
    s += [M.tube(soft([p(-0.34, 0, 0.74), p(-0.05, 0, 0.84), p(0.25, 0, 0.80), p(0.60, 0, 0.86)], 5), 0.130, sides=9, taper=lambda t: 1.15 - 0.55 * t), M.tube(soft([p(0.40, 0, 0.82), p(0.48, 0.10, 0.92), p(0.56, 0.18, 0.94)], 3), 0.045, sides=6, taper=lambda t: 1.0 - 0.5 * t), M.tube(soft([p(-0.33, 0, 1.0), p(-0.50, -0.08, 1.12), p(-0.60, -0.10, 1.26)], 3), 0.080, sides=7, taper=lambda t: 1.0 - 0.5 * t)]
    s += [ball(p(x, y, h), (r, r, 0.82 * r), 2) for x, y, h, r in ((-0.32, 0, 1.40, 0.24), (-0.54, -0.08, 1.33, 0.16), (-0.14, 0.08, 1.33, 0.17), (-0.30, -0.18, 1.32, 0.16), (-0.36, 0.18, 1.30, 0.15), (0.66, 0.02, 0.92, 0.11), (0.60, 0.20, 0.98, 0.09))]
    # him, astride the wrong half of it, sawing between himself and the trunk
    f = lambda x, y, h: p(0.30 - x, y, 0.86 + h)
    R = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
    s += [M.place(trunk((0, 0, 0.03), (0, 0.05, 0.42), 0.220, 0.150, 0.14, 12), R, p(0.30, 0, 0.86)), head(f(0.08, 0, 0.525), 0.078, (-1.0, 0, -0.15))] + [M.place(lathe(BRIM, 14), R @ lean(-8, 0), f(0.075, 0, 0.575))]
    s += [limb(soft([f(0.02, e * 0.06, 0.05), f(0.12, e * 0.13, -0.05), f(0.04, e * 0.12, -0.30)], 3), 0.095, 0.3, 9) for e in SIDES] + [M.place(shoe((0, 0, 0), 1.25), R, f(0.05, e * 0.12, -0.355)) for e in SIDES]
    s += [limb(soft([f(0.05, 0.11, 0.37), f(0.17, 0.16, 0.22), f(0.255, 0.07, 0.275)], 3), 0.060, 0.3, 8), limb(soft([f(0.05, -0.11, 0.37), f(0.16, -0.17, 0.24), f(0.250, -0.05, 0.235)], 3), 0.060, 0.3, 8), hand(f(0.260, 0.05, 0.275), 0.030), hand(f(0.255, -0.04, 0.235), 0.030)]
    s += [M.place(flat([(-0.05, -0.36), (0.055, -0.36), (0.075, 0.12), (-0.075, 0.12)], 0.016), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), p(0.035, 0.03, 0.965)), M.place(M.tube(soft([(-0.05, 0, 0.12), (-0.055, 0, 0.22), (0.055, 0, 0.22), (0.05, 0, 0.12)], 3), 0.030, 0.034, up=(0, 1.0, 0)), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), p(0.035, 0.03, 0.965))]
    s += [cone(p(0.015 + 0.0, y, 0.892), p(0.0, y + 0.012, 0.866), 0.012, 4) for y in np.linspace(-0.27, 0.10, 11)] + [ball(p(x, y, h), (0.012,) * 3, 0) for x, y, h in ((0.03, 0.09, 0.70), (0.00, 0.05, 0.60), (0.05, 0.10, 0.52), (0.02, 0.07, 0.42), (0.06, 0.03, 0.34), (0.00, 0.10, 0.25))] + [cone(p(0.03, 0.06, 0.0), p(0.03, 0.06, 0.09), 0.10, 9)]
    s += [M.tube([p(0.60 + 0.055 * math.cos(t), -0.05 + 0.055 * math.sin(t), 0.945 + 0.012 * j) for t in around(10)], 0.026, closed=True) for j in (0, 1)] + [bird(0.8) + p(0.60, -0.05, 0.95)]
    s += [M.strut(p(-0.60, e * 0.05, 0), p(-0.40, e * 0.05, 0.74), 0.020) for e in SIDES] + [M.strut(p(-0.60 + 0.20 * t, -0.05, 0.74 * t), p(-0.60 + 0.20 * t, 0.05, 0.74 * t), 0.016) for t in np.linspace(0.12, 0.92, 8)]
    s += [lathe([(0.66, 0), (0.60, 0.018), (0.02, 0.026)], 26) + p(0, 0, -0.02), ring(0.94, 0.013, z, 60)]
    stump = M.join(lathe([(0.070, 0), (0.058, 0.08), (0.004, 0.082)], 10), M.strut((0.0, 0.0, 0.08), (0.05, 0, 0.21), 0.016), M.slab(np.array([(-0.01, -0.03), (0.045, -0.05), (0.045, 0.03), (-0.01, 0.02)]), 0.016) + np.array([0.0, 0, 0.09])); logs = M.join(*(M.strut((x, -0.10, h), (x, 0.10, h), 0.066, sides=7) for x, h in ((-0.07, 0.033), (0, 0.033), (0.07, 0.033), (-0.035, 0.092), (0.035, 0.092), (0, 0.150))))
    waver = M.join(walker("hat", 1.2), *(M.tube([(e * 0.03, 0, 0.15), (e * 0.08, 0.02, 0.19), (e * 0.055, 0.03, 0.27)], 0.017) for e in SIDES)); fir = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    return still(*s), [troop(lambda k: (fir, stump, waver, fir, logs, fir)[k % 6] * 1.12, 20, 0.92, z, 1.0, 5)]


def halfwayin():
    """It was built for a thinner person. So was the coat."""
    z = -0.86; p = at(z); s = []
    # the roof, two slopes with tiles, and the stack
    s += [outward(M.skin([np.array([p(x, -0.52, 0.10), p(x, 0.52, 0.10), p(x, 0, 0.58)]) for x in (-0.44, 0.44)]))]
    s += [M.strut(p(-0.45, e * y, 0.585 - 0.923 * y), p(0.45, e * y, 0.585 - 0.923 * y), 0.030, 0.030, up=(0, e * 0.68, 0.73)) for e in SIDES for y in (0.10, 0.20, 0.30, 0.40, 0.50)] + [M.strut(p(-0.46, 0, 0.60), p(0.46, 0, 0.60), 0.060, sides=6), box(p(-0.38, -0.40, 0), p(0.38, 0.40, 0.12))]
    s += [box(p(-0.20, -0.17, 0.30), p(0.20, 0.17, 0.92)), box(p(-0.24, -0.21, 0.90), p(0.24, 0.21, 0.97))] + [M.tube([p(a * 0.205, b * 0.175, h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.014, closed=True) for h in (0.66, 0.74, 0.82)]
    # him, from the belt up as far as the boots, and the snow he has knocked off
    w = lambda x, y, h: p(x, y, 0.97 + h)
    s += [ball(w(0, 0, 0.03), (0.200, 0.170, 0.150), 2), M.tube([w(0.196 * math.cos(t), 0.166 * math.sin(t), 0.045) for t in around(20)], 0.030, 0.055, up=(0, 0, 1.0), closed=True), box(w(-0.045, 0.155, 0.012), w(0.045, 0.190, 0.078))]
    s += [limb(soft([w(0.085, 0.0, 0.12), w(0.12, 0.06, 0.29), w(0.10, -0.02, 0.44)], 3), 0.145, 0.25, 10), limb(soft([w(-0.085, 0.0, 0.12), w(-0.17, -0.02, 0.26), w(-0.27, 0.05, 0.39)], 3), 0.145, 0.25, 10)]
    for a, d in ((np.array([0.10, -0.02, 0.44]), np.array([-0.03, -0.05, 0.18])), (np.array([-0.27, 0.05, 0.39]), np.array([-0.09, 0.03, 0.16]))):
        a = w(*a); s += [M.tube([a - 0.1 * d, a + 0.2 * d], 0.155, sides=10), M.tube([a + 0.1 * d, a + 0.6 * d, a + d], 0.125, sides=9), M.tube([a + 0.92 * d + np.array([0, -0.04, 0]), a + d + np.array([0, 0.07, 0.01]), a + d + np.array([0, 0.15, 0.0])], 0.105, 0.080, sides=8, taper=lambda t: 1.0 - 0.25 * t), M.strut(a + 1.18 * d + np.array([0, -0.05, 0]), a + 1.18 * d + np.array([0, 0.14, 0]), 0.090, 0.022, up=d)]
    s += [ball(w(e * 0.21, 0.20 * d, 0.00), (0.050, 0.045, 0.030), 1) for e in SIDES for d in SIDES] + [ball(p(x, e * y, 0.60 - 0.923 * y + 0.02), (0.090, 0.060, 0.030), 1) for x, y, e in ((-0.34, 0.12, 1), (0.34, 0.20, 1), (-0.30, 0.38, 1), (0.10, 0.42, 1), (0.36, 0.40, -1), (-0.32, 0.22, -1), (0.04, 0.38, -1))]
    s += [ball(p(0.32, -0.02, 0.72), (0.120, 0.095, 0.115), 2), M.tube([p(0.32, -0.02, 0.80), p(0.33, -0.01, 0.86), p(0.36, 0.0, 0.90)], 0.075, sides=8, taper=lambda t: 1.0 + 0.3 * t), box(p(0.27, -0.03, 0.86), p(0.32, 0.02, 0.93)), ball(p(0.39, -0.04, 0.90), (0.030,) * 3, 1), M.strut(p(0.35, -0.05, 0.86), p(0.35, -0.05, 0.98), 0.014)]
    # the one who drives, on the ridge, looking down the hole
    e0 = p(-0.33, 0.0, 0.62); R = np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])
    deer = M.join(body([(-0.10, 0.028, 0.034, 0.150), (-0.02, 0.046, 0.050, 0.145), (0.06, 0.040, 0.048, 0.155), (0.09, 0.024, 0.030, 0.170)], 8), M.tube([(0, 0.07, 0.17), (0, 0.10, 0.24)], 0.044, sides=7), ball((0, 0.13, 0.265), (0.028, 0.050, 0.030), 1), ball((0, 0.182, 0.258), (0.018,) * 3, 1), *(M.strut((e * 0.028, y, 0.13), (e * 0.030, y, 0), 0.018) for e in SIDES for y in (-0.075, 0.055)), *(M.tube([(e * 0.014, 0.10, 0.29), (e * 0.045, 0.085, 0.345), (e * 0.040, 0.10, 0.405)], 0.012) for e in SIDES), *(M.strut((e * 0.042, 0.088, 0.340), (e * 0.080, 0.095, 0.375), 0.010) for e in SIDES), *(cone((e * 0.022, 0.095, 0.275), (e * 0.062, 0.080, 0.285), 0.012, 4) for e in SIDES))
    s += [M.place(deer, R, e0) * 1.0, ring(0.94, 0.013, z, 60)]
    gift = M.join(box((-0.07, -0.07, 0), (0.07, 0.07, 0.11)), M.strut((-0.072, 0, 0.055), (0.072, 0, 0.055), 0.022, 0.118, up=(0, 0, 1.0)), M.strut((0, -0.072, 0.055), (0, 0.072, 0.055), 0.022, 0.118, up=(0, 0, 1.0)), *(M.tube(soft([(0, 0, 0.115), (e * 0.045, 0, 0.165), (e * 0.055, 0, 0.12), (0, 0, 0.115)], 3), 0.014) for e in SIDES))
    snowy = M.join(ball((0, 0, 0.065), (0.072,) * 3, 1), ball((0, 0, 0.165), (0.050,) * 3, 1), cone((0, 0.045, 0.168), (0, 0.10, 0.164), 0.011, 4), lathe([(0.056, 0.205), (0.034, 0.21), (0.032, 0.262), (0.004, 0.264)], 9), *(M.strut((e * 0.045, 0, 0.175 - 0.02), (e * 0.115, 0.02, 0.21), 0.009) for e in SIDES)); fir = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    return still(*s), [troop(lambda k: (fir, gift, deer * 0.8, fir, snowy, deer * 0.8)[k % 6] * 1.12, 18, 0.92, z, 1.0, 7)]


def bottomrow():
    """It is always the same one at the bottom, and he has stopped asking."""
    z = -0.86; p = at(z); s = []
    # one with his arms out, two on his shoulders, then two on theirs, then a very small one with a flag
    def body_(x, y, h, k, *paths, knees=((0.055, 0.0), (-0.055, 0.0)), face=(0, 1.0, 0)):
        q = lambda a, b, c: p(x + k * a, y + k * b, h + k * c)
        o = [trunk(q(0, 0, 0.36), q(0, 0.01, 0.74), 0.200 * k, 0.130 * k, 0.12, 11), head(q(0, 0.02, 0.835), 0.068 * k, face)] + [limb(soft([q(0.05 * e, 0, 0.38), q(1.1 * u, 0.03, 0.20), q(u + 0.0, v, 0.035)], 3), 0.088 * k, 0.35, 8) for e, (u, v) in zip((1, -1), knees)] + [shoe(q(u, v - 0.01, -0.002), 1.1 * k) for u, v in knees]
        return o + arms(q, 0.055 * k, *paths)
    up = lambda e: ((e * 0.095, 0, 0.70), (e * 0.19, 0.02, 0.80), (e * 0.17, 0.02, 0.97)); out = lambda e: ((e * 0.095, 0, 0.70), (e * 0.23, 0.01, 0.72), (e * 0.36, 0.02, 0.76))
    s += body_(0, 0, 0.10, 0.78, ((0.095, 0, 0.70), (0.26, 0.02, 0.60), (0.30, 0.04, 0.80)), ((-0.095, 0, 0.70), (-0.26, 0.02, 0.60), (-0.30, 0.04, 0.80)), knees=((0.14, 0.02), (-0.14, 0.02)))
    s += body_(0.150, 0, 0.675, 0.52, out(1), ((-0.095, 0, 0.70), (-0.19, 0.05, 0.62), (-0.28, 0.03, 0.70)), knees=((0.09, 0), (-0.09, 0))) + body_(-0.150, 0, 0.675, 0.52, out(-1), ((0.095, 0, 0.70), (0.19, 0.05, 0.62), (0.28, 0.03, 0.70)), knees=((0.09, 0), (-0.09, 0)))
    s += body_(0, 0, 1.055, 0.46, up(1), up(-1), knees=((0.23, 0), (-0.23, 0)))
    c = p(0, 0.0, 1.055 + 0.46 * 0.98)
    s += [M.strut(c + np.array([-0.10, 0, 0]), c + np.array([0.10, 0, 0]), 0.018)] + [M.join(ball((0, 0, 0.055), (0.036, 0.040, 0.050), 1), ball((0, 0.01, 0.125), (0.034,) * 3, 1), *(ball((e * 0.030, 0.005, 0.150), (0.016, 0.008, 0.016), 1) for e in SIDES), *(limb([(e * 0.018, 0, 0.03), (e * 0.045, 0.04, 0.045), (e * 0.035, 0.035, 0.0)], 0.022) for e in SIDES), M.tube([(0.03, 0, 0.08), (0.07, 0.02, 0.10), (0.075, 0.02, 0.15)], 0.016), M.strut((0.075, 0.02, 0.12), (0.075, 0.02, 0.27), 0.010), flat([(0.078, 0.26), (0.17, 0.235), (0.078, 0.205)], 0.010) + np.array([0, 0.02, 0]), M.tube(soft([(0, -0.03, 0.03), (-0.05, -0.05, 0.03), (-0.08, -0.05, 0.09)], 3), 0.011)) + c + np.array([0, 0, 0.005])]
    # the drum they are on, bunting, a net somebody forgot to put up
    s += [lathe([(0.27, 0), (0.24, 0.10), (0.004, 0.10)], 20) + p(0, 0, 0), ring(0.262, 0.020, z + 0.02, 24), ring(0.245, 0.020, z + 0.095, 24)] + [M.tube([p(0.255 * math.cos(t), 0.255 * math.sin(t), 0.085), p(0.268 * math.cos(t + 0.13), 0.268 * math.sin(t + 0.13), 0.02), p(0.255 * math.cos(t + 0.26), 0.255 * math.sin(t + 0.26), 0.085)], 0.012) for t in around(24)]
    for a in around(4, 0.78): s += [M.strut(p(0.60 * math.cos(a), 0.60 * math.sin(a), 0), p(0.60 * math.cos(a), 0.60 * math.sin(a), 1.02), 0.026, sides=6), ball(p(0.60 * math.cos(a), 0.60 * math.sin(a), 1.04), (0.030,) * 3, 1)]
    for a in around(4, 0.78):
        u, v = (np.array([0.60 * math.cos(t), 0.60 * math.sin(t), 0]) for t in (a, a + math.pi / 2)); q = lambda t: p(*(u + (v - u) * t)) + np.array([0, 0, 1.0 - 0.36 * t * (1 - t)])
        s += [M.tube([q(t) for t in np.linspace(0, 1, 9)], 0.010)] + [M.place(M.slab(np.array([(-0.034, 0), (0.034, 0), (0, -0.075)])[::-1], 0.010), np.column_stack([(v - u) / np.linalg.norm(v - u), np.cross((0, 0, 1.0), (v - u) / np.linalg.norm(v - u)), (0, 0, 1.0)]), q(t)) for t in np.linspace(0.1, 0.9, 7)]
    s += [ring(0.68, 0.030, z + 0.01, 44), ring(0.94, 0.013, z, 60)]
    seat = lambda who: yaw(M.join(who + np.array([0, 0, 0.05]), box((-0.055, -0.05, 0), (0.055, 0.04, 0.05))), math.pi / 2)
    clap = seat(M.join(seated(None, 1.15), *(M.tube([(e * 0.045, 0.0, 0.11), (e * 0.055, 0.05, 0.13), (e * 0.008, 0.075, 0.155)], 0.017) for e in SIDES))); dog = M.join(ball((0, 0, 0.085), (0.085,) * 3, 1), M.place(cat(0.8), None, (0, 0, 0.165)))
    return still(*s), [troop(lambda k: (clap, seat(seated("hat", 1.15)), clap, dog, seat(seated(None, 1.15)))[k % 5] * 1.12, 25, 0.90, z, 1.0, 4)]


def lookingatyou():
    """She can see you. That is why she is doing it."""
    z = -0.84; p = at(z); s = []
    # the table, with a cloth on
    s += [lathe([(0.47, 0.60), (0.48, 0.63), (0.47, 0.655), (0.004, 0.66)], 30) + p(0, 0, 0), lathe([(0.055, 0.04), (0.040, 0.20), (0.070, 0.34), (0.045, 0.48), (0.10, 0.60), (0.004, 0.60)], 14) + p(0, 0, 0)] + [M.tube(soft([p(0, 0, 0.14), p(0.17 * math.cos(t), 0.17 * math.sin(t), 0.12), p(0.28 * math.cos(t), 0.28 * math.sin(t), 0.02), p(0.33 * math.cos(t), 0.33 * math.sin(t), 0.02)], 3), 0.060, sides=7) for t in around(3, 0.5)]
    s += [M.tube([p(0.475 * math.cos(t), 0.475 * math.sin(t), 0.60 - 0.035 * abs(math.sin(10 * t))) for t in around(80)], 0.012, 0.050, up=(0, 0, 1.0), closed=True)]
    # her: large, upright, one paw out, and not looking at the vase
    f = lambda x, y, h: p(-0.10 + x, -0.02 + y, 0.66 + h)
    s += [M.tube(soft([f(0, -0.10, 0.10), f(0, -0.08, 0.24), f(0, 0.0, 0.40), f(0, 0.03, 0.50)], 4), 0.290, 0.300, up=(1.0, 0, 0), sides=13, taper=lambda t: np.interp(t, (0, 0.25, 0.6, 1), (0.88, 1.08, 0.80, 0.52))), ball(f(0, -0.09, 0.10), (0.170, 0.160, 0.100), 2), ball(f(0, 0.055, 0.590), (0.118, 0.105, 0.100), 2)]
    s += [cone(f(e * 0.068, 0.045, 0.655), f(e * 0.100, 0.035, 0.785), 0.048, 5) for e in SIDES] + [ball(f(e * 0.048, 0.145, 0.605), (0.026, 0.018, 0.028), 1) for e in SIDES] + [ball(f(e * 0.024, 0.155, 0.555), (0.030, 0.022, 0.022), 1) for e in SIDES] + [ball(f(0, 0.170, 0.572), (0.012,) * 3, 1)] + [M.strut(f(e * 0.04, 0.155, 0.553 + 0.006 * j), f(e * 0.155, 0.150, 0.560 + 0.026 * j), 0.007) for e in SIDES for j in (-1, 0, 1)]
    s += [limb(soft([f(-0.075, 0.06, 0.36), f(-0.085, 0.13, 0.18), f(-0.080, 0.14, 0.025)], 3), 0.080, 0.15, 8), ball(f(-0.080, 0.165, 0.025), (0.044, 0.058, 0.028), 1), limb(soft([f(0.085, 0.06, 0.36), f(0.20, 0.11, 0.27), f(0.285, 0.11, 0.26)], 3), 0.076, 0.15, 8), ball(f(0.310, 0.11, 0.262), (0.048, 0.042, 0.038), 1)]
    s += [M.tube(soft([f(-0.05, -0.20, 0.06), f(-0.22, -0.22, 0.05), f(-0.33, -0.08, 0.02), f(-0.40, 0.02, -0.14), f(-0.36, 0.05, -0.30), f(-0.44, 0.06, -0.36)], 4), 0.065, sides=8, taper=lambda t: 1.0 - 0.35 * t)] + [M.tube([f(0.09 * math.cos(t), 0.03 + 0.09 * math.sin(t), 0.475) for t in around(12)], 0.020, closed=True)] + [ball(f(0, 0.125, 0.455), (0.022,) * 3, 1)]
    # the vase, past the point; what has gone already
    V = lean(-10, 24); v = p(0.36, 0.09, 0.665)
    vase = lathe([(0.055, 0), (0.095, 0.08), (0.100, 0.15), (0.050, 0.23), (0.042, 0.27), (0.062, 0.30), (0.052, 0.30), (0.030, 0.26), (0.004, 0.255)], 14)
    s += [M.place(vase, V, v)] + [M.place(M.join(M.tube(soft([(0, 0, 0.26), (0.06 * math.cos(t), 0.06 * math.sin(t), 0.38), (0.12 * math.cos(t), 0.12 * math.sin(t), 0.46 - 0.02 * i)], 3), 0.013), ball((0.12 * math.cos(t), 0.12 * math.sin(t), 0.475 - 0.02 * i), (0.020,) * 3, 1), *(ball((0.12 * math.cos(t) + 0.034 * math.cos(u), 0.12 * math.sin(t) + 0.034 * math.sin(u), 0.475 - 0.02 * i), (0.020, 0.020, 0.012), 0) for u in around(5))), V, v) for i, t in enumerate(around(5, 0.4))]
    s += [M.place(M.slab(np.array(q) * 0.9, 0.014), lean(80, 10 * i), p(x, y, 0.015)) for i, (x, y, q) in enumerate(((0.40, 0.20, ((0, 0), (0.09, 0.01), (0.05, 0.08))), (0.52, 0.10, ((0, 0), (0.07, 0.03), (0.01, 0.07))), (0.46, 0.0, ((0, 0), (0.06, -0.01), (0.07, 0.05), (0.02, 0.06))), (0.56, 0.22, ((0, 0), (0.05, 0.02), (0.02, 0.06)))))] + [M.tube([p(0.50 + 0.045 * math.cos(t), -0.08 + 0.045 * math.sin(t), 0.04 + 0.03 * math.cos(t)) for t in np.linspace(0.4, 5.2, 9)], 0.014)]
    s += [ring(0.66, 0.030, z, 44), ring(0.60, 0.014, z, 44), ring(0.94, 0.013, z, 60)]
    pot = M.place(vase, None, (0, 0, 0)) * 0.62; cup = M.join(lathe([(0.030, 0), (0.055, 0.03), (0.062, 0.085), (0.054, 0.085), (0.046, 0.03), (0.004, 0.02)], 11), M.tube(soft([(0.055, 0, 0.07), (0.095, 0, 0.065), (0.085, 0, 0.03), (0.052, 0, 0.03)], 3), 0.013)); frame = M.join(M.place(M.tube([(-0.055, 0, 0), (0.055, 0, 0), (0.055, 0, 0.15), (-0.055, 0, 0.15)], 0.022, closed=True), lean(-12, 0), (0, 0, 0.012)), M.strut((0, -0.05, 0.005), (0, -0.025, 0.12), 0.012), M.place(ball((0, 0, 0.085), (0.026, 0.008, 0.028), 1), lean(-12, 0), (0, 0, 0)))
    worried = M.join(walker(None, 1.2), *(M.tube([(e * 0.03, 0, 0.15), (e * 0.080, 0.03, 0.165), (e * 0.036, 0.025, 0.205)], 0.017) for e in SIDES)); lampy = M.join(lathe([(0.050, 0), (0.044, 0.015), (0.012, 0.03), (0.012, 0.14), (0.004, 0.14)], 9), lathe([(0.080, 0.12), (0.045, 0.21), (0.038, 0.21), (0.070, 0.125)] + [(0.004, 0.13)], 10))
    return still(*s), [troop(lambda k: (pot, worried, cup, frame, cat(1.0), lampy)[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def thegeneral():
    """He won eleven battles and he cannot do a thing about it."""
    z = -0.86; p = at(z); s = []
    # the plinth, with steps and a plate
    s += [box(p(-0.40, -0.46, 0), p(0.40, 0.46, 0.05)), box(p(-0.33, -0.39, 0.05), p(0.33, 0.39, 0.10)), box(p(-0.22, -0.30, 0.10), p(0.22, 0.30, 0.48)), box(p(-0.26, -0.34, 0.48), p(0.26, 0.34, 0.54)), box(p(-0.13, 0.298, 0.20), p(0.13, 0.316, 0.38))] + [M.strut(p(-0.10, 0.320, h), p(0.10 - 0.05 * (j == 2), 0.320, h), 0.012) for j, h in enumerate((0.34, 0.29, 0.24))]
    # a horse up on its back legs
    c = p(0, -0.06, 0.94); B = lean(38, 0); q = lambda x, y, h: c + B @ np.array([x, y, h])
    s += [M.place(body([(-0.28, 0.050, 0.065, 0.02), (-0.22, 0.105, 0.120, 0.01), (-0.08, 0.112, 0.125, 0.0), (0.08, 0.105, 0.120, 0.0), (0.19, 0.100, 0.125, 0.02), (0.26, 0.060, 0.085, 0.04)], 13), B, c)]
    s += [M.tube(soft([q(0, 0.20, 0.05), q(0, 0.29, 0.15), q(0, 0.34, 0.27)], 3), 0.090, 0.145, up=(1.0, 0, 0), sides=9, taper=lambda t: 1.15 - 0.45 * t), M.tube([q(0, 0.31, 0.295), q(0, 0.38, 0.250), q(0, 0.45, 0.150), q(0, 0.48, 0.095)], 0.080, 0.095, up=(1.0, 0, 0), sides=9, taper=lambda t: 1.0 - 0.35 * t)] + [cone(q(e * 0.028, 0.31, 0.32), q(e * 0.036, 0.29, 0.395), 0.020, 5) for e in SIDES] + [ball(q(e * 0.040, 0.385, 0.255), (0.012,) * 3, 1) for e in SIDES]
    s += [M.tube([q(0, 0.17 + 0.045 * j, 0.16 + 0.04 * j), q(0.02, 0.10 + 0.045 * j, 0.21 + 0.04 * j), q(0.02 * (-1) ** j, 0.05 + 0.05 * j, 0.17 + 0.05 * j)], 0.042, 0.014, up=(1.0, 0, 0), taper=lambda t: 1.0 - 0.75 * t) for j in range(4)] + [M.tube(soft([q(0, -0.27, 0.04), p(0, -0.36, 0.83), p(0.02, -0.40, 0.66), p(0.0, -0.36, 0.56)], 3), 0.070, 0.050, up=(1.0, 0, 0), sides=6, taper=lambda t: 0.6 + 1.6 * t * (1 - t))]
    for e in SIDES: s += [limb(soft([q(e * 0.070, -0.20, -0.02), p(e * 0.085, -0.06, 0.72), p(e * 0.085, -0.22 + 0.04 * e, 0.66), p(e * 0.085, -0.16 + 0.04 * e, 0.56)], 3), 0.090, 0.45, 8), limb(soft([q(e * 0.065, 0.17, -0.04), q(e * 0.075, 0.31, -0.10 + 0.03 * e), q(e * 0.075, 0.27, -0.24 + 0.05 * e)], 3), 0.070, 0.35, 8), M.strut(q(e * 0.075, 0.27, -0.235 + 0.05 * e), q(e * 0.075, 0.255, -0.285 + 0.05 * e), 0.050, sides=7)]
    # him, with a hat and a sword up, and who is on the hat
    g = c + B @ np.array([0, -0.05, 0.13]); u = lambda x, y, h: g + np.array([x, y, h])
    s += [trunk(u(0, 0, 0), u(0, 0.03, 0.29), 0.160, 0.110, 0.15, 12), head(u(0, 0.055, 0.365), 0.052)] + legs(u, 0.070, ((0.045, 0, 0.02), (0.135, 0.10, 0.03), (0.135, 0.11, -0.12)), ((-0.045, 0, 0.02), (-0.135, 0.10, 0.03), (-0.135, 0.11, -0.12))) + [shoe(u(e * 0.135, 0.11, -0.150), 0.95) for e in SIDES]
    s += arms(u, 0.044, ((0.075, 0.02, 0.26), (0.15, 0.05, 0.32), (0.19, 0.12, 0.44)), ((-0.075, 0.02, 0.26), (-0.12, 0.08, 0.16), (-0.05, 0.17, 0.15))) + [M.tube([u(0.19, 0.11, 0.44), u(0.24, 0.24, 0.62), u(0.27, 0.34, 0.76)], 0.026, 0.010, up=(1.0, 0, 0), taper=lambda t: 1.0 - 0.6 * t), M.strut(u(0.165, 0.13, 0.47), u(0.225, 0.13, 0.46), 0.014)]
    s += [M.place(flat([(-0.125, 0.012), (-0.06, 0.0), (0.06, 0.0), (0.125, 0.012), (0.055, 0.075), (0, 0.092), (-0.055, 0.075)], 0.060), None, u(0, 0.05, 0.405)), bird(1.15) + u(0, 0.045, 0.490), bird(0.95) + p(0.17, 0.20, 0.54), yaw(bird(0.95), 2.0, p(-0.18, -0.22, 0.54)), yaw(bird(0.9), -1.0, q(0.0, -0.19, 0.12))]
    s += [M.tube(soft([u(e * 0.05, 0, 0.27), u(e * 0.09, -0.12, 0.18), u(e * 0.12, -0.26, 0.10)], 3), 0.110, 0.014, up=(0, 0.4, 1.0)) for e in SIDES] + [M.tube([q(0.118 * math.cos(t), -0.04, 0.132 * math.sin(t)) for t in around(16)], 0.030, 0.012, up=B @ np.array([0, 1.0, 0]), closed=True)]
    s += [ring(0.94, 0.013, z, 60)]
    bench = M.join(*(M.strut((-0.13, y, h), (0.13, y, h), 0.026, 0.012) for y, h in ((0.03, 0.07), (0.0, 0.07), (-0.035, 0.11), (-0.045, 0.145))), *(M.strut((x, y, 0), (x, y, 0.07), 0.014) for x in (-0.11, 0.11) for y in (0.03, -0.03)), seated("hat", 1.05) + np.array([0.04, 0.0, 0.05])); post = M.join(lathe([(0.036, 0), (0.028, 0.03), (0.012, 0.05), (0.012, 0.24), (0.004, 0.24)], 8), ball((0, 0, 0.265), (0.032, 0.032, 0.038), 1)); feeder = M.join(walker(None, 1.2), M.tube([(0.03, 0.0, 0.15), (0.05, 0.05, 0.13), (0.05, 0.095, 0.13)], 0.017), ball((0.05, 0.105, 0.125), (0.022,) * 3, 1))
    flock = M.join(bird(0.95) + np.array([-0.05, 0, 0]), bird(0.95) + np.array([0.05, 0.05, 0]), yaw(bird(0.95), 0.6, (0.0, -0.10, 0)))
    return still(*s), [troop(lambda k: (flock, yaw(bench, math.pi / 2), flock, post, feeder, leafy(1.1))[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def shortarms():
    """He bought it himself. He is not going to ask."""
    z = -0.84; p = at(z); s = []
    # tail, back, a very large head, legs like a hen's
    s += [M.tube(soft([p(0, -0.78, 0.60), p(0, -0.52, 0.52), p(0, -0.24, 0.62), p(0, 0.02, 0.72), p(0, 0.16, 0.92), p(0, 0.20, 1.10)], 5), 0.330, 0.390, up=(1.0, 0, 0), sides=14, taper=lambda t: np.interp(t, (0, 0.2, 0.45, 0.62, 0.8, 1), (0.05, 0.34, 0.88, 1.0, 0.66, 0.54)))]
    n = lambda x, y, h: p(x, 0.22 + y, 1.18 + h)
    s += [ball(n(0, -0.01, 0.02), (0.125, 0.140, 0.125), 2), M.tube([n(0, 0.02, 0.045), n(0, 0.16, 0.040), n(0, 0.30, 0.020), n(0, 0.37, 0.005)], 0.200, 0.140, up=(0, 0, 1.0), sides=10, taper=lambda t: 1.05 - 0.35 * t), M.tube([n(0, 0.02, -0.075), n(0, 0.15, -0.100), n(0, 0.31, -0.115)], 0.165, 0.060, up=(0, 0, 1.0), sides=9, taper=lambda t: 1.0 - 0.30 * t)]
    s += [cone(n(e * (0.080 - 0.022 * j), 0.10 + 0.055 * j, 0.000), n(e * (0.080 - 0.022 * j), 0.105 + 0.055 * j, -0.050), 0.016, 4) for e in SIDES for j in range(5)] + [ball(n(e * 0.100, 0.09, 0.095), (0.028, 0.030, 0.030), 1) for e in SIDES] + [M.tube([n(e * 0.112, 0.045, 0.118), n(e * 0.108, 0.10, 0.140), n(e * 0.088, 0.15, 0.132)], 0.026) for e in SIDES] + [ball(n(e * 0.038, 0.365, 0.045), (0.011,) * 3, 0) for e in SIDES]
    for e in SIDES:
        y = 0.12 * e; s += [limb(soft([p(e * 0.12, -0.12, 0.60), p(e * 0.17, 0.02 + 0.5 * y, 0.42), p(e * 0.16, -0.12 + y, 0.22), p(e * 0.16, -0.06 + y, 0.045)], 4), 0.190, 0.62, 10)] + [M.tube([p(e * 0.16, -0.08 + y, 0.045), p(e * 0.16 + 0.055 * j, 0.03 + y, 0.028), p(e * 0.16 + 0.085 * j, 0.11 + y, 0.012)], 0.048, sides=6, taper=lambda t: 1.0 - 0.5 * t) for j in (-1, 0, 1)]
        s += [limb(soft([p(e * 0.125, 0.18, 0.86), p(e * 0.170, 0.25, 0.78), p(e * 0.130, 0.33, 0.80)], 3), 0.050, 0.3, 7)] + [cone(p(e * 0.130 + 0.012 * j, 0.33, 0.80), p(e * 0.130 + 0.022 * j, 0.375, 0.79), 0.011, 4) for j in (-1, 1)]
    s += [cone(p(0, y, h - 0.03), p(0, y - 0.03, h + 0.060), 0.040, 4) for y, h in ((-0.62, 0.615), (-0.50, 0.620), (-0.38, 0.670), (-0.26, 0.755), (-0.14, 0.840), (-0.03, 0.935), (0.05, 1.045))]
    # what he bought: held as far out as they go
    s += [cone(p(0, 0.385, 0.865), p(0, 0.385, 0.66), 0.060, 11), ball(p(0, 0.385, 0.900), (0.072, 0.072, 0.062), 2), ball(p(0.0, 0.385, 0.985), (0.056, 0.056, 0.050), 2), ball(p(0.0, 0.385, 1.040), (0.018,) * 3, 1), M.strut(p(0.030, 0.375, 0.99), p(0.075, 0.355, 1.055), 0.018)] + [M.strut(p(e * 0.125, 0.345, 0.80), p(e * 0.045, 0.375, 0.81), 0.024) for e in SIDES] + [ball(p(0.055, 0.41, h), (0.013, 0.013, 0.020), 0) for h in (0.82, 0.74, 0.62)]
    s += [M.tube(soft([n(0, 0.24, -0.075), n(0.02, 0.40, -0.095), n(0.03, 0.46, -0.150), n(0.03, 0.44, -0.20)], 3), 0.060, 0.016, up=(0, 0.6, 1.0))]
    s += [lathe([(0.55, 0), (0.50, 0.018), (0.02, 0.026)], 24) + p(0, 0, -0.022), ring(0.94, 0.013, z, 60)]
    fern = M.join(*(M.tube(soft([(0, 0, 0), (0.07 * math.cos(t), 0.07 * math.sin(t), 0.14), (0.15 * math.cos(t), 0.15 * math.sin(t), 0.13)], 3), 0.034, 0.010, up=(0, 0, 1.0), taper=lambda u: 1.0 - 0.75 * u) for t in around(7))); van = M.join(box((-0.075, -0.14, 0.04), (0.075, 0.06, 0.20)), box((-0.070, 0.06, 0.04), (0.070, 0.13, 0.12)), *(M.strut((e * 0.062, y, 0.04), (e * 0.088, y, 0.04), 0.075, sides=9) for e in SIDES for y in (-0.085, 0.075)), cone((0, -0.03, 0.27), (0, -0.03, 0.19), 0.030, 7), ball((0, -0.03, 0.285), (0.036,) * 3, 1), box((0.074, -0.11, 0.11), (0.110, 0.02, 0.122)))
    volcano = M.join(lathe([(0.13, 0), (0.045, 0.17), (0.030, 0.17), (0.020, 0.14), (0.004, 0.14)], 11), ball((0.01, 0, 0.215), (0.036,) * 3, 1), ball((0.035, 0, 0.265), (0.045,) * 3, 1)); eater = M.join(walker(None, 1.2), M.tube([(0.03, 0.0, 0.15), (0.05, 0.05, 0.13), (0.03, 0.085, 0.165)], 0.017), cone((0.03, 0.090, 0.185), (0.03, 0.090, 0.135), 0.014, 5), ball((0.03, 0.090, 0.195), (0.018,) * 3, 1))
    return still(*s), [troop(lambda k: (fern, lizard(0.62), van, eater, fern, volcano)[k % 6] * 1.12, 18, 0.92, z, 1.0, 6)]


def donotdisturb():
    """He is thinking. He has been thinking since a quarter past two."""
    z = -0.72; p = at(z); s = []
    # two palms leaning apart, with the weight of him
    crown = lambda c, e: [M.tube(soft([c, c + np.array([0.18 * math.cos(t), 0.18 * math.sin(t), 0.08]), c + np.array([0.32 * math.cos(t), 0.32 * math.sin(t), -0.01]), c + np.array([0.37 * math.cos(t), 0.37 * math.sin(t), -0.13])], 3), 0.095, 0.020, up=(0, 0, 1.0), taper=lambda u: 0.55 + 1.9 * u * (1 - u) - 0.35 * u) for t in around(8, 0.3 * e)] + [ball(c + np.array([0.05 * math.cos(t), 0.05 * math.sin(t), -0.045]), (0.040,) * 3, 1) for t in around(3, e)]
    stem = lambda t, e: p(e * np.interp(t, (0, 0.4, 0.75, 1), (0.54, 0.50, 0.52, 0.60)), -0.06, 1.24 * t)
    for e in SIDES: s += [M.tube([stem(t, e) for t in np.linspace(0, 1, 11)], 0.095, sides=9, taper=lambda t: 1.15 - 0.45 * t)] + [M.tube([stem(t, e) + np.array([(0.053 - 0.020 * t) * math.cos(a), (0.053 - 0.020 * t) * math.sin(a), 0]) for a in around(9)], 0.014, closed=True) for t in np.linspace(0.1, 0.92, 9)] + crown(stem(1.0, e), e)
    # the hammock: ropes, bars, a net; him in it, a hat over his face, one leg out
    sag = lambda x: 0.34 + 0.62 * x * x; w = lambda x: 0.20 * math.sqrt(max(0.0, 1 - (x / 0.46) ** 2)) + 0.03
    X = np.linspace(-0.36, 0.36, 17); Y = lambda x, v: p(x, -0.06 + w(x) * v, sag(x) + 0.13 * v * v)
    s += [M.tube([Y(x, v) for x in X], 0.018 if abs(v) < 1 else 0.028, sides=5) for v in (-1.0, -0.66, -0.33, 0, 0.33, 0.66, 1.0)] + [M.tube([Y(x, v) for v in np.linspace(-1, 1, 7)], 0.014) for x in X] + [M.strut(Y(e * 0.36, v), stem(0.60, e), 0.010) for e in SIDES for v in (-1.0, -0.5, 0, 0.5, 1.0)] + [M.tube([stem(0.60, e) + np.array([0.056 * math.cos(a), 0.056 * math.sin(a), 0]) for a in around(9)], 0.026, closed=True) for e in SIDES]
    f = lambda x, y, h: p(x, -0.06 + y, sag(x) + h)
    s += [M.tube([f(-0.20, 0, 0.12), f(-0.12, 0, 0.115), f(0.0, 0, 0.125), f(0.09, 0, 0.115)], 0.200, 0.170, up=(0, 0, 1.0), sides=11, taper=lambda t: np.interp(t, (0, 0.3, 0.7, 1), (0.55, 0.95, 1.10, 0.75))), head(f(-0.275, 0, 0.155), 0.070, (0.35, 0, 0.94)), M.place(lathe([(0.135, 0), (0.138, 0.012), (0.078, 0.022), (0.072, 0.090), (0.004, 0.100)], 15), lean(0, 24), f(-0.265, 0, 0.225))]
    s += [limb(soft([f(0.08, 0.05, 0.12), f(0.22, 0.055, 0.16), f(0.35, 0.04, 0.10)], 3), 0.088, 0.3, 8), ball(f(0.375, 0.04, 0.115), (0.030, 0.030, 0.055), 1), limb(soft([f(0.08, -0.05, 0.12), f(0.18, 0.14, 0.20), p(0.17, 0.215, 0.36), p(0.15, 0.215, 0.20)], 3), 0.088, 0.3, 8), shoe(p(0.15, 0.215, 0.145), 1.1)]
    s += arms(f, 0.056, ((-0.17, 0.08, 0.13), (-0.10, 0.13, 0.20), (0.0, 0.04, 0.225)), ((-0.17, -0.08, 0.13), (-0.10, -0.13, 0.20), (0.02, -0.03, 0.222))) + [cat(0.95) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]).T + f(0.075, 0.0, 0.205)]
    # his table, his book, the island
    s += [lathe([(0.090, 0.20), (0.090, 0.215), (0.004, 0.217)], 13) + p(-0.20, 0.30, 0), M.strut(p(-0.20, 0.30, 0.02), p(-0.20, 0.30, 0.205), 0.024, sides=6), lathe([(0.024, 0.217), (0.040, 0.32), (0.034, 0.32), (0.018, 0.23), (0.004, 0.23)], 9) + p(-0.21, 0.29, 0), M.strut(p(-0.21, 0.29, 0.25), p(-0.175, 0.29, 0.385), 0.009), M.place(lathe([(0.055, 0), (0.030, 0.026), (0.004, 0.036)], 8), lean(0, 20), p(-0.180, 0.29, 0.355))] + [M.place(M.slab(np.array([(-0.075, 0), (0, 0.030), (0.075, 0), (0.075, 0.014), (0, 0.044), (-0.075, 0.014)]), 0.110), None, p(0.32, 0.26, 0.055))]
    s += [lathe([(0.76, 0), (0.70, 0.030), (0.45, 0.055), (0.02, 0.065)], 34) + p(0, 0, -0.045), ring(0.94, 0.013, z, 60), ring(0.82, 0.012, z, 54)]
    crab = M.join(ball((0, 0, 0.045), (0.060, 0.042, 0.030), 1), *(M.tube([(e * 0.045, 0.02, 0.05), (e * 0.095, 0.04, 0.06), (e * 0.085, 0.085, 0.085)], 0.020) for e in SIDES), *(ball((e * 0.085, 0.095, 0.095), (0.026, 0.030, 0.018), 1) for e in SIDES), *(M.tube([(e * 0.045, 0.012 * j, 0.045), (e * 0.090, 0.022 * j, 0.055), (e * 0.105, 0.028 * j, 0.0)], 0.010) for e in SIDES for j in (-1, 0, 1)), *(ball((e * 0.018, 0.038, 0.090), (0.010,) * 3, 0) for e in SIDES)); shell = M.join(ball((0, 0, 0.045), (0.060, 0.085, 0.045), 1), *(M.tube(soft([(0.055 * j, -0.06, 0.03), (0.040 * j, 0, 0.09 - 0.02 * abs(j)), (0.015 * j, 0.08, 0.05)], 3), 0.010) for j in (-1, -0.5, 0, 0.5, 1)))
    boat = M.join(outward(M.skin([np.array([(a * 0.5, y, 0.07 + l), (a * 0.32, y, 0.0), (-a * 0.32, y, 0.0), (-a * 0.5, y, 0.07 + l)]) for a, y, l in ((0.05, -0.11, 0.01), (0.10, -0.05, 0), (0.10, 0.04, 0), (0.015, 0.13, 0.02))])), M.strut((0, 0.01, 0.05), (0, 0.01, 0.30), 0.012), M.place(M.slab(np.array([(0.0, 0.09), (0.11, 0.09), (0.0, 0.28)]), 0.010), np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]]).T, (0, 0.0, 0))); gull = M.join(M.strut((0, 0, 0), (0, 0, 0.15), 0.030, sides=6), bird(1.1) + np.array([0, 0, 0.15]))
    return still(*s), [troop(lambda k: (boat, crab, gull, boat, shell, crab)[k % 6] * 1.12, 18, 0.91, z, 1.0, 5)]


def keepthemgoing():
    """The trick is not to think about the third one."""
    z = -0.86; p = at(z); s = []
    # a long low table, and six of them, some of them in trouble
    s += [box(p(-0.56, 0.10, 0.30), p(0.56, 0.38, 0.34))] + [M.strut(p(x, y, 0), p(x, y, 0.30), 0.036) for x in (-0.50, 0.50) for y in (0.14, 0.34)] + [M.tube([p(x, 0.385, 0.30 - 0.05 * abs(math.sin(TAU * (x + 0.56) / 0.45))) for x in np.linspace(-0.56, 0.56, 36)], 0.012, 0.060, up=(0, 0, 1.0))]
    plate = lathe([(0.055, -0.004), (0.140, 0.026), (0.134, 0.034), (0.050, 0.008), (0.004, 0.008)], 18)
    for i, (x, h, tx, ty) in enumerate(((-0.48, 0.62, 10, -26), (-0.29, 0.86, -4, 5), (-0.10, 0.70, 6, 4), (0.10, 0.94, -5, -6), (0.29, 0.74, 24, 26), (0.48, 0.88, 4, -5))):
        top = p(x + 0.012 * ty / 6, 0.24 - 0.002 * tx, 0.34 + h); s += [M.tube(soft([p(x, 0.24, 0.34), p(x - 0.0006 * ty, 0.24, 0.34 + 0.5 * h), top], 4), 0.016, sides=5, taper=lambda t: 1.2 - 0.6 * t), lathe([(0.036, 0), (0.030, 0.014), (0.004, 0.02)], 8) + p(x, 0.24, 0.34), M.place(plate, lean(tx, ty), top)]
        if abs(tx) + abs(ty) < 20: s += [M.tube([top + np.array([(0.175) * math.cos(t), 0.175 * math.sin(t), 0.02]) for t in np.linspace(a, a + 1.0, 5)], 0.010) for a in (0.4, 0.4 + math.pi)]
    # him, in tails, running, with a plate still to go; the ones that did not make it
    f = lambda x, y, h: p(-0.02 + x, -0.16 + y, h)
    s += [trunk(f(0, 0, 0.42), f(0.05, 0.02, 0.82), 0.200, 0.135, 0.15, 12), head(f(0.065, 0.045, 0.925), 0.074, (0.5, 0.8, 0.5))] + [limb(soft([f(0.04, 0, 0.44), f(0.19, 0.03, 0.30), f(0.15, 0.0, 0.07)], 3), 0.095, 0.35, 9), limb(soft([f(-0.04, 0, 0.44), f(-0.10, -0.02, 0.24), f(-0.30, -0.04, 0.17)], 3), 0.095, 0.35, 9), shoe(f(0.16, 0.0, 0.015), 1.2), M.place(shoe((0, 0, 0), 1.2), lean(-60, 0), f(-0.33, -0.05, 0.14))]
    s += arms(f, 0.056, ((0.135, 0.02, 0.77), (0.27, 0.10, 0.72), (0.300, 0.27, 0.80)), ((-0.050, 0.0, 0.78), (-0.22, 0.05, 0.86), (-0.255, 0.05, 1.06))) + [M.place(plate, lean(6, 0), f(-0.255, 0.05, 1.095))] + [M.tube(soft([f(e * 0.05, -0.05, 0.46), f(e * 0.07 - 0.04, -0.13, 0.36), f(e * 0.07 - 0.11, -0.19, 0.27)], 3), 0.080, 0.018, up=(0, 1.0, 0.6), taper=lambda t: 1.0 - 0.5 * t) for e in SIDES] + [M.slab(np.array([(e * 0.004, 0), (e * 0.046, 0.024), (e * 0.046, -0.024)]), 0.016) + f(0.06, 0.085, 0.815) for e in SIDES]
    s += [M.place(M.slab(np.array(q), 0.012), lean(84, 8 * i), p(x, y, 0.012)) for i, (x, y, q) in enumerate(((0.40, -0.22, ((0, 0), (0.10, 0.01), (0.06, 0.08))), (0.50, -0.12, ((0, 0), (0.08, 0.03), (0.01, 0.08))), (0.34, -0.36, ((0, 0), (0.07, -0.01), (0.09, 0.05), (0.02, 0.07))), (-0.42, -0.26, ((0, 0), (0.08, 0.02), (0.03, 0.08))), (-0.34, -0.38, ((0, 0), (0.07, 0.03), (0.01, 0.06)))))] + [plate + p(-0.50, -0.08, 0.004 + 0.018 * i) for i in range(6)]
    s += [lathe([(0.70, 0), (0.70, 0.022), (0.02, 0.024)], 34) + p(0, 0, -0.022), ring(0.94, 0.013, z, 60)]
    seat = lambda who: yaw(M.join(who + np.array([0, 0, 0.05]), box((-0.055, -0.05, 0), (0.055, 0.04, 0.05))), math.pi / 2)
    ducking = seat(M.join(seated(None, 1.15), *(M.tube([(e * 0.045, 0.0, 0.11), (e * 0.085, 0.02, 0.155), (e * 0.030, 0.01, 0.215)], 0.017) for e in SIDES))); juggler = M.join(walker(None, 1.2), M.strut((0, 0, 0.21), (0, 0, 0.30), 0.010), M.place(plate, None, (0, 0, 0)) * 0.5 + np.array([0, 0, 0.30])); sweeper = M.join(walker("hat", 1.2), M.strut((0.05, 0.03, 0.17), (0.06, 0.13, 0.03), 0.012), M.slab(np.array([(-0.045, 0), (0.045, 0), (0.030, 0.035), (-0.030, 0.035)]), 0.022) + np.array([0.06, 0.135, 0.0]))
    return still(*s), [troop(lambda k: (seat(seated("hat", 1.15)), ducking, juggler, seat(seated(None, 1.15)), sweeper)[k % 5] * 1.12, 20, 0.92, z, 1.0, 5)]


def smallbucket():
    """They did ask for a bigger one. It is on order."""
    z = -0.90; p = at(z); s = []
    # the tower and its board; somebody at the top who is next
    P = [(-0.44, -0.11), (-0.22, -0.11), (-0.22, 0.11), (-0.44, 0.11)]; q = lambda i, h: p(-0.33 + (P[i % 4][0] + 0.33) * (1.35 - 0.35 * h / 1.35), P[i % 4][1] * (1.35 - 0.35 * h / 1.35), h)
    s += [M.strut(q(i, 0), q(i, 1.36), 0.034) for i in range(4)] + [M.strut(q(i, h), q(i + 1, h), 0.020) for h in (0.27, 0.54, 0.81, 1.08) for i in range(4)] + [M.strut(q(i, h + 0.27 * (i % 2)), q(i + 1, h + 0.27 * (1 - i % 2)), 0.014) for h in (0.0, 0.27, 0.54, 0.81, 1.08) for i in range(4)]
    s += [box(p(-0.47, -0.13, 1.36), p(-0.19, 0.13, 1.385)), box(p(-0.22, -0.055, 1.385), p(0.06, 0.055, 1.405))] + [M.strut(p(-0.45, y, 1.385), p(-0.45, y, 1.52), 0.014) for y in (-0.11, 0.11)] + [M.strut(p(-0.45, -0.11, 1.52), p(-0.45, 0.11, 1.52), 0.014)] + [walker(None, 1.05) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]).T + p(-0.34, 0, 1.385)]
    # him, on the way down: arms out in front, toes together, a striped costume
    d = p(0.20, 0, 0.98); w = lambda x, y, h: d + np.array([x, y, -h])
    s += [M.place(trunk((0, 0, -0.10), (0, 0, 0.26), 0.190, 0.125, 0.14, 12), np.diag([1.0, -1.0, -1.0]), d), ball(w(0, 0.02, 0.345), (0.060, 0.062, 0.070), 2), ball(w(0, 0.082, 0.350), (0.013,) * 3, 0), M.tube([w(0.062 * math.cos(t), 0.02 + 0.064 * math.sin(t), 0.375) for t in around(12)], 0.018, 0.030, up=(0, 0, 1.0), closed=True)]
    s += [limb(soft([w(e * 0.085, 0, 0.21), w(e * 0.115, 0.03, 0.35), w(e * 0.030, 0.02, 0.51)], 3), 0.056, 0.25, 8) for e in SIDES] + [ball(w(0, 0.02, 0.535), (0.042, 0.024, 0.048), 1)] + [limb(soft([w(e * 0.050, 0, -0.08), w(e * 0.045, 0.01, -0.26), w(e * 0.028, -0.01, -0.44)], 3), 0.088, 0.4, 8) for e in SIDES] + [M.tube([w(e * 0.026, -0.01, -0.43), w(e * 0.024, -0.02, -0.52)], 0.044, sides=6, taper=lambda t: 1.0 - 0.5 * t) for e in SIDES]
    s += [M.tube([w(0.5 * k * math.cos(t), 0.5 * g * math.sin(t), h) for t in around(14)], 0.014, 0.020, up=(0, 0, 1.0), closed=True) for h, k, g in ((0.18, 0.200, 0.135), (0.11, 0.186, 0.125), (0.04, 0.176, 0.120), (-0.03, 0.176, 0.120))] + [M.strut(w(x, y, -0.60), w(x, y, -0.60 - l), 0.010) for x, y, l in ((0.10, 0.03, 0.12), (-0.09, 0.03, 0.14), (0.0, -0.09, 0.16), (0.03, 0.10, 0.10))]
    # the bucket; a man with a stopwatch, a stretcher, a nurse
    s += [lathe([(0.075, 0.0), (0.105, 0.16), (0.094, 0.16), (0.090, 0.135), (0.004, 0.135)], 16) + p(0.20, 0, 0), M.tube(soft([p(0.20 - 0.10, 0, 0.155), p(0.20 - 0.10, -0.06, 0.075), p(0.20, -0.115, 0.045), p(0.30, -0.06, 0.075), p(0.30, 0, 0.155)], 3), 0.012)] + [M.tube([p(0.20 + r * math.cos(t), r * math.sin(t), 0.006) for t in around(28)], 0.014, 0.010, up=(0, 0, 1.0), closed=True) for r in (0.17, 0.25)] + [M.tube([p(0.20 + 0.052 * math.cos(t), 0.052 * math.sin(t), 0.140) for t in around(12)], 0.010, closed=True)]
    s += [yaw(M.join(walker("hat", 1.9), M.tube([(0.05, 0, 0.27), (0.12, 0.03, 0.22), (0.10, 0.12, 0.25)], 0.028), lathe([(0.032, 0), (0.032, 0.016), (0.004, 0.018)], 10) + np.array([0.10, 0.14, 0.25])), math.pi / 2, p(0.52, 0.02, 0))]
    s += [lathe([(0.70, 0), (0.66, 0.018), (0.02, 0.022)], 30) + p(0, 0, -0.02), ring(0.94, 0.013, z, 60)]
    seat = lambda who: yaw(M.join(who + np.array([0, 0, 0.05]), box((-0.055, -0.05, 0), (0.055, 0.04, 0.05))), math.pi / 2)
    hidden = seat(M.join(seated(None, 1.15), *(M.tube([(e * 0.045, 0.0, 0.11), (e * 0.075, 0.05, 0.14), (e * 0.018, 0.055, 0.185)], 0.017) for e in SIDES))); bucket = M.join(lathe([(0.045, 0), (0.065, 0.10), (0.057, 0.10), (0.052, 0.085), (0.004, 0.085)], 11), M.tube(soft([(-0.062, 0, 0.10), (0, 0, 0.19), (0.062, 0, 0.10)], 4), 0.010)); bearers = M.join(walker(None, 1.1) + np.array([0, 0.14, 0]), walker(None, 1.1) + np.array([0, -0.14, 0]), *(M.strut((e * 0.045, -0.17, 0.085), (e * 0.045, 0.17, 0.085), 0.012) for e in SIDES), box((-0.043, -0.09, 0.082), (0.043, 0.09, 0.092)))
    return still(*s), [troop(lambda k: (hidden, seat(seated("hat", 1.15)), bucket, hidden, bearers)[k % 5] * 1.12, 20, 0.92, z, 1.0, 5)]


def herturn():
    """It is always her turn. The hedgehogs have asked for a word."""
    z = -0.86; p = at(z); s = []
    # her: a wide skirt with hearts, a waist, a ruff, a crown, very cross
    s += [lathe([(0.360, 0.02), (0.350, 0.06), (0.270, 0.30), (0.160, 0.52), (0.092, 0.62), (0.004, 0.62)], 24) + p(-0.08, -0.06, 0), M.tube([p(-0.08 + 0.352 * math.cos(t), -0.06 + 0.352 * math.sin(t), 0.045 + 0.016 * math.sin(12 * t)) for t in around(72)], 0.040, sides=5, closed=True)]
    heart = [(0, -0.055), (0.050, 0.004), (0.046, 0.038), (0.022, 0.046), (0, 0.026), (-0.022, 0.046), (-0.046, 0.038), (-0.050, 0.004)]
    s += [M.place(flat(heart, 0.018), np.column_stack([(-math.sin(t), math.cos(t), 0), (math.cos(t) * 0.92, math.sin(t) * 0.92, 0.38), (-math.cos(t) * 0.38, -math.sin(t) * 0.38, 0.92)]) , p(-0.08 + 0.318 * math.cos(t), -0.06 + 0.318 * math.sin(t), 0.185)) for t in around(9, 0.35)]
    f = lambda x, y, h: p(-0.08 + x, -0.06 + y, 0.60 + h)
    s += [trunk(f(0, 0, 0), f(0, 0.01, 0.35), 0.200, 0.140, 0.10, 13), head(f(0, 0.035, 0.465), 0.082), lathe([(0.060, 0), (0.150, 0.022), (0.155, 0.032), (0.062, 0.030), (0.004, 0.030)], 22) @ lean(-6, 0).T + f(0, 0.02, 0.350)] + [M.tube([f(e * 0.016, 0.112, 0.485), f(e * 0.050, 0.108, 0.512), f(e * 0.076, 0.085, 0.510)], 0.018) for e in SIDES] + [ball(f(0, 0.108, 0.425), (0.024, 0.014, 0.016), 1)] + [ball(f(e * 0.080, 0.0, 0.500), (0.048, 0.060, 0.062), 1) for e in SIDES] + [ball(f(0, -0.03, 0.51), (0.070, 0.060, 0.065), 1)]
    s += [M.tube([f(0.056 * math.cos(t), 0.01 + 0.056 * math.sin(t), 0.560) for t in around(12)], 0.022, 0.030, up=(0, 0, 1.0), closed=True)] + [cone(f(0.056 * math.cos(t), 0.01 + 0.056 * math.sin(t), 0.565), f(0.074 * math.cos(t), 0.01 + 0.074 * math.sin(t), 0.650), 0.020, 4) for t in around(7)] + [ball(f(0.076 * math.cos(t), 0.01 + 0.076 * math.sin(t), 0.655), (0.012,) * 3, 0) for t in around(7)]
    # the bird she is holding by the legs, and how it feels about it
    s += arms(f, 0.062, ((0.100, 0.01, 0.31), (0.23, 0.10, 0.22), (0.270, 0.25, 0.20)), ((-0.100, 0.01, 0.31), (-0.10, 0.20, 0.20), (0.150, 0.29, 0.25)))
    b = p(0.27, 0.24, 0.62); s += [ball(b, (0.092, 0.120, 0.090), 2), M.tube([b + np.array([0, -0.10, 0.02]), b + np.array([0, -0.17, 0.05])], 0.080, 0.030, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.6 * t)] + [M.tube([b + np.array([e * 0.025, -0.02, 0.07]), p(0.235 + e * 0.012, 0.215, 0.83), p(0.17 + e * 0.012, 0.225, 0.98)], 0.016, sides=5) for e in SIDES] + [cone(p(0.17 + e * 0.012, 0.225, 0.98), p(0.15 + 0.03 * e, 0.25, 1.02), 0.020, 4) for e in SIDES]
    s += [M.tube(soft([b + np.array([0, 0.09, 0.0]), b + np.array([0.02, 0.19, -0.08]), b + np.array([0.03, 0.14, -0.22]), b + np.array([0.03, 0.10, -0.34]), b + np.array([0.02, 0.17, -0.45])], 4), 0.048, sides=8, taper=lambda t: 1.1 - 0.25 * t), ball(b + np.array([0.02, 0.18, -0.48]), (0.036, 0.046, 0.036), 1), M.tube([b + np.array([0.02, 0.21, -0.485]), b + np.array([0.02, 0.265, -0.500]), b + np.array([0.02, 0.275, -0.545])], 0.040, sides=6, taper=lambda t: 1.0 - 0.6 * t)] + [ball(b + np.array([0.02 + e * 0.034, 0.185, -0.470]), (0.010,) * 3, 0) for e in SIDES] + [M.tube([b + np.array([e * 0.080, 0.05, 0.02]), b + np.array([e * 0.135, -0.03, 0.03]), b + np.array([e * 0.110, -0.12, 0.02])], 0.030, 0.090, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.5 * t) for e in SIDES]
    # the ball, which has looked round; hoops made of cards bending over
    hog = lambda k: M.join(ball((0, 0, 0.075), (0.080, 0.095, 0.070), 1), *(cone(np.array([0.074 * math.cos(a) * math.cos(t), -0.02 + 0.080 * math.sin(a) * math.cos(t), 0.078 + 0.066 * math.sin(t)]), np.array([0.122 * math.cos(a) * math.cos(t), -0.04 + 0.128 * math.sin(a) * math.cos(t), 0.082 + 0.120 * math.sin(t)]), 0.013, 3) for t, n in ((0.35, 11), (0.85, 7), (1.35, 3)) for a in np.linspace(math.pi * 0.92, math.pi * 2.08, n)), cone((0, 0.075, 0.062), (0, 0.150, 0.050), 0.040, 6), ball((0, 0.152, 0.050), (0.012,) * 3, 0), *(ball((e * 0.028, 0.100, 0.082), (0.009,) * 3, 0) for e in SIDES)) * k
    s += [yaw(hog(1.0), -2.2, p(0.20, 0.52, 0))]
    def hoop(a, x, y):
        card = [M.tube(soft([(0, -0.13, 0.0), (0, -0.12, 0.12), (0, 0, 0.21), (0, 0.12, 0.12), (0, 0.13, 0.0)], 4), 0.120, 0.014, up=(1.0, 0, 0))]; return yaw(M.join(*card, ball((0, 0.165, 0.055), (0.032,) * 3, 1), *(M.tube([(e * 0.045, 0.13, 0.03), (e * 0.060, 0.17, 0.0)], 0.014) for e in SIDES)), a, p(x, y, 0))
    s += [hoop(0.4, 0.52, 0.22), hoop(1.9, -0.36, 0.48), hoop(2.8, -0.56, -0.14)]
    s += [ring(0.68, 0.020, z, 44), ring(0.94, 0.013, z, 60)]
    card = lambda g: M.join(M.slab(np.array([(-0.065, 0.055), (0.065, 0.055), (0.065, 0.235), (-0.065, 0.235)]), 0.018), ball((0, 0, 0.270), (0.034,) * 3, 1), *(M.strut((e * 0.03, 0, 0.055), (e * 0.03, 0.02 * e, 0), 0.016) for e in SIDES), *(M.tube([(e * 0.065, 0, 0.19), (e * 0.095, 0.03, 0.14)], 0.014) for e in SIDES), g)
    suits = card(flat([(x * 0.8, 0.145 + h * 0.8) for x, h in heart], 0.030)), card(flat([(0, 0.095), (0.036, 0.145), (0, 0.195), (-0.036, 0.145)], 0.030)); rose = M.join(M.strut((0, 0, 0), (0, 0, 0.15), 0.018, sides=5), ball((0, 0, 0.18), (0.075,) * 3, 1), *(ball((0.066 * math.cos(t), 0.066 * math.sin(t), 0.18 + 0.03 * math.sin(3 * t)), (0.024,) * 3, 0) for t in around(7)))
    return still(*s), [troop(lambda k: (suits[0], rose, hog(0.75), suits[1], rose)[k % 5] * 1.12, 20, 0.92, z, 1.0, 5)]


WORKING_SCENESTEALERS = {n: within(f) for n, f in (("Behindtheears", behindtheears), ("Overitwent", overitwent), ("Wrongside", wrongside), ("Halfwayin", halfwayin), ("Bottomrow", bottomrow), ("Lookingatyou", lookingatyou), ("Thegeneral", thegeneral),
                                                   ("Cannotreach", shortarms), ("Donotdisturb", donotdisturb), ("Keepthemgoing", keepthemgoing), ("Smallbucket", smallbucket), ("Herturn", herturn))}
