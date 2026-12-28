"""TWELVE MORE NUCLEI made as those in ovations.py are: a hut on hen's legs, a lion tamer, a knife thrower's wheel, a beekeeper, a milkmaid, a yeti,
an airship, a samovar, a vampire getting up, a griffin on her eggs, a minotaur in his maze and somebody mowing a lawn."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .celebrities import TAU, limb, soft
from .creatures import body
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .notables import profile
from .occasions import seated
from .oddities import AHEAD, ROUND, wheel
from .ovations import star
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .solids import outward
from .sundries import flat
from .toybox import box


def around(n, start=0.0):
    return np.arange(n) * TAU / n + start


def boot(e, x, y, p, size=1.0):
    """A foot pointing along y, its heel at (x, y)."""
    return body([(-0.055 * size, 0.034 * size, 0.030 * size, 0.034 * size), (0.03 * size, 0.046 * size, 0.034 * size, 0.036 * size), (0.105 * size, 0.034 * size, 0.022 * size, 0.024 * size)], 9) + p(x, y, 0)


def wing(e, span, rise, back, feathers=8, root=0.20, thick=0.018):
    """One raised wing as separate long feathers from a shared arm; x is out, z is up, y is ahead."""
    arm = soft([(0, 0, 0), (e * span * 0.42, 0.03, rise * 0.62), (e * span * 0.98, -0.02, rise)], 5); out = [M.tube(arm, 0.052, 0.044, sides=6, taper=lambda t: 1.1 - 0.6 * t)]
    for i, t in enumerate(np.linspace(0.12, 1.0, feathers)):
        a = np.array([np.interp(t, np.linspace(0, 1, len(arm)), arm[:, k]) for k in range(3)]); drop = root + (back - root) * math.sin(0.5 * math.pi * t)
        tip = a + np.array([e * drop * (0.10 + 0.75 * t), -0.06 - 0.10 * t, -drop * (1.0 - 0.50 * t)])
        out.append(M.tube([a, 0.5 * (a + tip) + np.array([0, -0.02, 0]), tip], 0.074, thick, up=(0, 1.0, 0), taper=lambda q: 0.75 + 0.9 * q * (1 - q) * 1.6 - 0.45 * q ** 4))
    return M.join(*out)


def henlegs():
    """It was on the other side of the wood yesterday. She says it gets restless."""
    z = -0.86; p = at(z); s = []
    for e, y, f in ((1, 0.10, 0.09), (-1, -0.06, -0.08)):
        s += [M.tube(soft([p(e * 0.130, 0.0, 0.70), p(e * 0.175, y - 0.12, 0.44), p(e * 0.160, y + f * 0.4, 0.07)], 4), 0.080, sides=9, taper=lambda t: 1.55 - 1.0 * min(1, 1.7 * t)), ball(p(e * 0.140, 0.0, 0.660), (0.110, 0.120, 0.120), 2)]
        s += [M.place(ring(0.043, 0.010, 0, 9, 0.014), None, p(e * 0.168, y - 0.07 + f * 0.1, h)) for h in (0.20, 0.26, 0.32)]
        s += [M.tube(soft([p(e * 0.160, y + f * 0.4, 0.075), p(e * 0.160 + 0.13 * math.sin(b), y + f * 0.4 + 0.13 * math.cos(b), 0.060), p(e * 0.160 + 0.225 * math.sin(b), y + f * 0.4 + 0.225 * math.cos(b), 0.008)], 3), 0.052, sides=6, taper=lambda t: 1.1 - 0.85 * t) for b in (-0.65, 0.0, 0.65, math.pi)]
    s += [box(p(-0.255, -0.255, 0.735), p(0.255, 0.255, 0.775))]
    for j in range(6):                                                  # logs, one on another, with their ends sticking out
        h = 0.805 + 0.062 * j
        s += [M.strut(p(-0.290, e * 0.225, h), p(0.290, e * 0.225, h), 0.062, sides=7) for e in SIDES] + [M.strut(p(e * 0.225, -0.290, h + 0.031), p(e * 0.225, 0.290, h + 0.031), 0.062, sides=7) for e in SIDES]
    s += [flat([(-0.255, 1.165), (0.255, 1.165), (0.0, 1.490)], 0.42) + p(0, 0, 0)]
    for e in SIDES:                                                     # thatch, in long untidy strips
        for i, y in enumerate(np.linspace(-0.300, 0.300, 8)):
            s += [M.tube([p(0, y, 1.535), p(e * 0.170, y, 1.330), p(e * (0.345 + 0.018 * (i % 3)), y, 1.085 - 0.020 * (i % 2))], 0.034, 0.092, up=(e * 0.75, 0, 0.65), taper=lambda t: 1.0 - 0.2 * t ** 3)]
    s += [M.strut(p(0, -0.35, 1.545), p(0, 0.35, 1.545), 0.050, sides=6), *(M.strut(p(e * 0.10, y, 1.62), p(e * -0.02, y, 1.50), 0.024) for e in SIDES for y in (-0.34, 0.34))]
    s += [box(p(-0.075, 0.250, 0.785), p(0.075, 0.278, 1.045)), M.place(ring(0.036, 0.014, 0, 10), AHEAD, p(0, 0.225, 1.300)), ball(p(0.045, 0.290, 0.910), (0.014,) * 3, 0)] + [M.strut(p(a, 0.285, 0.955), p(a + 0.0, 0.285, 1.065), 0.012) for a in (-0.165, -0.125)]
    s += [M.tube([p(0.06 * e, 0.285 + 0.012 * j, 0.765 - 0.055 * j) for j in range(6)] + [p(0.06 * e, 0.40, 0.42)], 0.016) for e in SIDES] + [M.strut(p(-0.06, 0.285 + 0.017 * j, 0.735 - 0.050 * j), p(0.06, 0.285 + 0.017 * j, 0.735 - 0.050 * j), 0.014) for j in range(7)]
    s += [M.tube(soft([p(0.13, -0.12, 1.36), p(0.14, -0.12, 1.55), p(0.17, -0.13, 1.63)], 2), 0.070, sides=6), *(ball(p(0.20 + 0.045 * j, -0.14 - 0.02 * j, 1.655 + 0.036 * j), (0.030 + 0.010 * j,) * 3, 1) for j in range(3)), ring(0.94, 0.013, z, 60)]
    skullpost = M.join(M.strut((0, 0, 0), (0, 0, 0.215), 0.022), ball((0, 0, 0.265), (0.044, 0.050, 0.048), 1), box((-0.026, 0.012, 0.205), (0.026, 0.052, 0.235)), *(ball((e * 0.019, 0.046, 0.268), (0.013,) * 3, 0) for e in SIDES))
    fir = M.join(M.strut((0, 0, 0), (0, 0, 0.08), 0.026), *(cone((0, 0, 0.06 + 0.075 * j), (0, 0, 0.19 + 0.085 * j), 0.092 - 0.021 * j, 7) for j in range(3)))
    witch = M.join(lathe([(0.066, 0.0), (0.056, 0.05), (0.066, 0.15)], 9), walker(None, 0.95) + np.array([0, 0, 0.09]), cone((0, 0, 0.335), (0.0, -0.03, 0.455), 0.046, 6), M.strut((0.07, 0.10, 0.04), (0.05, -0.02, 0.34), 0.012))
    toad = M.join(ball((0, -0.01, 0.045), (0.050, 0.058, 0.042), 1), ball((0, 0.045, 0.066), (0.040, 0.034, 0.028), 1), *(ball((e * 0.024, 0.050, 0.094), (0.013,) * 3, 0) for e in SIDES), *(M.strut((e * 0.040, -0.03, 0.03), (e * 0.078, 0.02, 0.006), 0.022) for e in SIDES))
    return still(*s), [troop(lambda k: (fir, skullpost, fir * 0.8, witch, skullpost, toad)[k % 6] * 1.15, 18, 0.94, z, 1.0, 7)]


def cat(size=1.0, sit=True):
    """A lion sitting up on its own feet, y forward: mane, tail and all."""
    q = lambda *v: np.array(v, float)
    s = [body([(-0.200, 0.080, 0.080, 0.105), (-0.120, 0.128, 0.120, 0.150), (-0.020, 0.118, 0.140, 0.230), (0.060, 0.100, 0.120, 0.330), (0.100, 0.070, 0.080, 0.400)], 14)]
    s += [M.tube([q(e * 0.070, 0.085, 0.330), q(e * 0.078, 0.120, 0.170), q(e * 0.078, 0.125, 0.030)], 0.072, sides=8, taper=lambda t: 1.15 - 0.3 * t) for e in SIDES] + [ball(q(e * 0.078, 0.150, 0.024), (0.044, 0.062, 0.028), 1) for e in SIDES]
    s += [ball(q(e * 0.115, -0.080, 0.115), (0.062, 0.110, 0.100), 1) for e in SIDES] + [ball(q(e * 0.135, 0.030, 0.024), (0.040, 0.075, 0.026), 1) for e in SIDES]
    s += [ball(q(0, 0.130, 0.485), (0.094, 0.094, 0.098), 2), ball(q(0, 0.215, 0.455), (0.052, 0.046, 0.042), 1), ball(q(0, 0.256, 0.472), (0.020, 0.014, 0.014), 0), *(ball(q(e * 0.036, 0.208, 0.520), (0.014,) * 3, 0) for e in SIDES), *(ball(q(e * 0.074, 0.120, 0.590), (0.028, 0.016, 0.030), 1) for e in SIDES)]
    s += [cone(q(0.075 * math.cos(b), 0.085, 0.480 + 0.080 * math.sin(b)), q(0.205 * math.cos(b), 0.055, 0.470 + 0.200 * math.sin(b)), 0.044, 5) for b in around(14)] + [cone(q(0.060 * math.cos(b), 0.050, 0.470 + 0.070 * math.sin(b)), q(0.180 * math.cos(b), -0.040, 0.440 + 0.180 * math.sin(b)), 0.050, 5) for b in around(12, 0.2)]
    s += [M.tube(soft([q(0, -0.190, 0.085), q(0.10, -0.300, 0.060), q(0.22, -0.270, 0.120), q(0.25, -0.200, 0.210)], 4), 0.030, sides=6), ball(q(0.252, -0.196, 0.232), (0.034, 0.034, 0.044), 1)]
    return M.join(*s) * size


def liontamer():
    """One of them is not afraid at all, and it is sitting down."""
    z = -0.78; p = at(z); s = []
    s += [lathe([(0.300, 0.0), (0.320, 0.03), (0.240, 0.36), (0.270, 0.40), (0.255, 0.43)], 20) + p(0, -0.22, 0)] + [M.place(star(0.062, 0.016), lean(12, 0), p(0, -0.22, 0.20)) @ np.eye(3) + 0 for _ in range(0)]
    s += [M.strut(p(0.316 * math.cos(b), -0.22 + 0.316 * math.sin(b), 0.045), p(0.250 * math.cos(c), -0.22 + 0.250 * math.sin(c), 0.350), 0.016) for b in around(10) for c in (b + TAU / 20, b - TAU / 20)]
    s += [cat(1.55) + p(0, -0.20, 0.425)]
    q = lambda x, y, h: p(x - 0.04, y + 0.52, h)                        # himself, with his back to us and a chair out in front
    s += [limb([q(e * 0.065, 0, 0.40), q(e * 0.095, 0.02 + 0.04 * e, 0.21), q(e * 0.100, 0.05 * e, 0.05)], 0.090, 0.2, 8) for e in SIDES] + [boot(e, 0.10 * e, 0, lambda *v: q(*v) + np.array([0, 0.05 * e, 0]), 0.9) @ np.eye(3) for e in SIDES]
    s += [lathe([(0.088, 0.37), (0.100, 0.45), (0.135, 0.60), (0.120, 0.665), (0.045, 0.705)], 13) * np.array([1.0, 0.72, 1.0]) + q(0, 0, 0), *(M.slab(np.array([(e * 0.005, 0.44), (e * 0.095, 0.44), (e * 0.075, 0.22), (e * 0.030, 0.20)]), 0.014) + q(0, 0.078, 0) for e in SIDES)]
    s += [head(q(0, 0, 0.775), 0.068, (0, -1.0, 0.1)), lathe([(0.098, 0.825), (0.098, 0.838), (0.060, 0.842), (0.068, 0.950)], 13) + q(0, 0, 0), *(M.tube([q(0, -0.066, 0.755), q(e * 0.050, -0.070, 0.750), q(e * 0.074, -0.055, 0.785)], 0.018, taper=lambda t: 1.0 - 0.6 * t) for e in SIDES)]
    s += [limb(soft([q(0.120, 0, 0.640), q(0.225, -0.04, 0.580), q(0.260, -0.16, 0.640)], 3), 0.060, 0.2, 7), limb(soft([q(-0.120, 0, 0.640), q(-0.225, 0.04, 0.70), q(-0.245, 0.02, 0.865)], 3), 0.060, 0.2, 7)]
    c = lambda x, y, h: q(0.265 + x, -0.20 - h, 0.640 + y)               # the chair, legs first
    s += [box(c(-0.075, -0.075, 0.030), c(0.075, 0.075, 0.010))] + [M.strut(c(e * 0.065, f * 0.065, 0.02), c(e * 0.070, f * 0.070, 0.150), 0.017) for e in SIDES for f in SIDES] + [M.strut(c(e * 0.065, 0.068, 0.02), c(e * 0.065, 0.068, -0.135), 0.017) for e in SIDES] + [M.strut(c(-0.065, 0.068, -0.05 * j), c(0.065, 0.068, -0.05 * j), 0.013) for j in (1, 2)]
    s += [M.tube(soft([q(-0.245, 0.02, 0.88), q(-0.29, -0.04, 1.04), q(-0.42, 0.02, 1.10), q(-0.50, 0.02, 0.93), q(-0.44, -0.10, 0.80), q(-0.36, -0.22, 0.86)], 5), 0.017, sides=5, taper=lambda t: 1.4 - 0.9 * t)]
    s += [M.place(ring(0.225, 0.030, 0, 26, 0.040), AHEAD @ lean(0, 0), p(-0.58, -0.10, 0.62)), M.strut(p(-0.58, -0.10, 0.0), p(-0.58, -0.10, 0.39), 0.026), lathe([(0.085, 0), (0.060, 0.03)], 11) + p(-0.58, -0.10, 0)] + [cone(p(-0.58 + 0.235 * math.cos(b), -0.10, 0.62 + 0.235 * math.sin(b)), p(-0.58 + 0.335 * math.cos(b + 0.2), -0.10, 0.63 + 0.335 * math.sin(b + 0.2)), 0.030, 4) for b in around(14)]
    s += [ring(0.93, 0.045, z + 0.02, 40, 0.060)]
    lion = cat(0.34); tub = M.join(lathe([(0.095, 0), (0.075, 0.09), (0.085, 0.105)], 12), lion + np.array([0, -0.01, 0.103]))
    clown = M.join(walker(None, 1.25), cone((0, 0, 0.350), (0, 0, 0.445), 0.036, 6), lathe([(0.066, 0.215), (0.030, 0.238)], 9))
    stool = M.join(lathe([(0.095, 0), (0.075, 0.09), (0.085, 0.105)], 12), ball((0, 0, 0.165), (0.062,) * 3, 1), ring(0.063, 0.012, 0.165, 12))
    return still(*s), [troop(lambda k: (tub, clown, stool)[k % 3] * 1.1, 12, 0.93, z + 0.05, 1.0, 7)]


def knifewheel():
    """He has not missed yet. She has asked him to say it another way."""
    z = -0.84; p = at(z); s = []; c = np.array([0, 0, z + 0.92]); u = lambda r, b, y=0.0: c + np.array([r * math.cos(b), y, r * math.sin(b)])
    s += [M.place(lathe([(0.600, -0.045), (0.620, -0.030), (0.620, 0.0), (0.600, 0.015)], 40), AHEAD, c + np.array([0, -0.12, 0])), M.place(ring(0.600, 0.040, 0, 40, 0.040), AHEAD, c + np.array([0, -0.095, 0])), *(M.place(ring(r, 0.012, 0, 34, 0.020), AHEAD, c + np.array([0, -0.098, 0])) for r in (0.20, 0.40))]
    s += [M.strut(p(e * 0.36, -0.42, 0), p(e * 0.05, -0.19, 0.92), 0.050) for e in SIDES] + [M.strut(p(e * 0.36, 0.06, 0), p(e * 0.36, -0.42, 0), 0.044) for e in SIDES] + [M.strut(p(-0.36, -0.42, 0.02), p(0.36, -0.42, 0.02), 0.040)]
    t = 0.22; w = lambda x, y, h: c + np.array([math.cos(t) * x + math.sin(t) * h, y, -math.sin(t) * x + math.cos(t) * h])                                        # her, spread out on it, part way round
    s += [ball(w(0, -0.005, 0.300), (0.072, 0.070, 0.086), 2), *(ball(w(e * 0.026, 0.062, 0.312), (0.012,) * 3, 0) for e in SIDES), M.place(ring(0.018, 0.010, 0, 8), AHEAD, w(0, 0.066, 0.268)), *(M.tube(soft([w(e * 0.02, -0.01, 0.38), w(e * 0.095, -0.02, 0.33), w(e * 0.115, -0.02, 0.20)], 3), 0.046, 0.030, sides=6, taper=lambda q: 1.1 - 0.6 * q) for e in SIDES)]
    s += [M.tube([w(0, -0.02, 0.215), w(0, -0.02, 0.120), w(0, -0.02, 0.020), w(0, -0.02, -0.070)], 0.150, 0.095, up=(0, 1.0, 0), sides=10, taper=lambda q: 1.15 - 0.55 * math.sin(math.pi * q)), M.tube([w(0, -0.02, -0.055), w(0, -0.015, -0.115), w(0, -0.01, -0.165)], 0.180, 0.080, up=(0, 1.0, 0), sides=12, taper=lambda q: 0.85 + 0.75 * q)]
    s += [limb(soft([w(e * 0.075, -0.02, 0.180), w(e * 0.235, 0.0, 0.215), w(e * 0.395, -0.01, 0.315)], 3), 0.050, 0.25, 7) for e in SIDES] + [ball(w(e * 0.415, -0.01, 0.328), (0.030,) * 3, 1) for e in SIDES] + [M.place(ring(0.036, 0.016, 0, 10, 0.024), ROUND @ lean(0, 0), w(e * 0.355, -0.01, 0.288)) for e in SIDES]
    s += [limb(soft([w(e * 0.050, -0.02, -0.120), w(e * 0.150, 0.0, -0.300), w(e * 0.215, -0.01, -0.470)], 3), 0.074, 0.45, 8) for e in SIDES] + [ball(w(e * 0.228, 0.01, -0.505), (0.030, 0.034, 0.046), 1) for e in SIDES]
    for b, r in ((1.57, 0.47), (0.98, 0.36), (2.16, 0.36), (0.17, 0.30), (2.97, 0.30), (-0.45, 0.30), (3.59, 0.30), (-1.57, 0.36), (-0.72, 0.52), (3.86, 0.52)):         # every one of them, so far
        a = u(r, b - t); s += [M.strut(a + np.array([0, -0.09, 0]), a + np.array([0, 0.075, 0.0]), 0.034, 0.010, up=(1.0, 0, 0)), M.strut(a + np.array([-0.030, 0.075, 0]), a + np.array([0.030, 0.075, 0]), 0.014), M.strut(a + np.array([0, 0.080, 0]), a + np.array([0, 0.150, 0]), 0.022, sides=6)]
    q = lambda x, y, h: p(x + 0.36, y + 0.60, h)                          # and him
    s += [limb([q(0.055, 0.02, 0.36), q(0.080, 0.08, 0.19), q(0.080, 0.10, 0.04)], 0.075, 0.2, 8), limb([q(-0.055, -0.02, 0.36), q(-0.085, -0.10, 0.20), q(-0.090, -0.12, 0.04)], 0.075, 0.2, 8), boot(1, 0.08, 0.06, q, 0.8), boot(1, -0.09, -0.15, q, 0.8)]
    s += [lathe([(0.080, 0.33), (0.085, 0.42), (0.118, 0.55), (0.100, 0.61), (0.040, 0.64)], 12) * np.array([1.0, 0.72, 1.0]) + q(0, 0, 0), head(q(0, 0, 0.705), 0.060, (-0.3, -1.0, 0)), lathe([(0.105, 0.748), (0.100, 0.760), (0.052, 0.764), (0.045, 0.810)], 14) + q(0, 0, 0)]
    s += [limb(soft([q(0.105, 0, 0.58), q(0.165, 0.08, 0.68), q(0.10, 0.10, 0.82)], 3), 0.052, 0.2, 7), limb(soft([q(-0.105, 0, 0.58), q(-0.18, -0.08, 0.53), q(-0.24, -0.18, 0.60)], 3), 0.052, 0.2, 7), M.strut(q(0.10, 0.10, 0.83), q(0.085, 0.07, 0.96), 0.026, 0.010), ring(0.95, 0.013, z, 60)]
    knife = M.join(M.strut((0, -0.10, 0), (0, -0.02, 0), 0.026, sides=6), M.strut((-0.036, -0.015, 0), (0.036, -0.015, 0), 0.016), flat([(-0.020, 0), (0.020, 0), (0.022, 0.10), (0.0, 0.16)], 0.010) @ np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]) @ np.diag([1.0, -1.0, 1.0]))
    knife = outward(knife); rose = M.join(M.strut((0, 0, 0), (0, 0, 0.15), 0.012), ball((0, 0, 0.180), (0.036,) * 3, 1), *(ball((0.034 * math.cos(b), 0.034 * math.sin(b), 0.170), (0.024,) * 3, 0) for b in around(5)), *(M.slab(np.array([(0, 0.05), (e * 0.045, 0.085), (e * 0.055, 0.12), (e * 0.015, 0.09)]), 0.008) for e in SIDES))
    crowd = M.join(walker("cap", 1.25), *(M.tube([(e * 0.035, 0, 0.26), (e * 0.085, 0.02, 0.31), (e * 0.075, 0.03, 0.39)], 0.015) for e in SIDES))
    return still(*s), [troop(lambda k: (crowd, rose * 1.2, walker(None, 1.25))[k % 3] * 1.1, 15, 0.95, z, 1.0, 7), troop(lambda k: knife * 1.05, 9, 0.80, 0.30, 1.0, -24, lean(14, 6))]


def beekeeper():
    """He tells them everything. They are the only ones who have never repeated it."""
    z = -0.84; p = at(z); s = []
    s += [M.strut(p(0.12 + x, y, 0), p(0.12 + x, y, 0.20), 0.050) for x in (0.02, 0.40) for y in (-0.13, 0.13)] + [box(p(0.11, -0.19, 0.20), p(0.57, 0.19, 0.235)), box(p(0.11, 0.17, 0.215), p(0.57, 0.275, 0.235))]
    for j in range(3):                                                  # three boxes and a gabled lid
        h = 0.245 + 0.185 * j; s += [box(p(0.13, -0.165, h), p(0.55, 0.165, h + 0.165)), box(p(0.115, -0.18, h + 0.163), p(0.565, 0.18, h + 0.183)), box(p(0.285, 0.165, h + 0.085), p(0.395, 0.180, h + 0.115))]
    s += [box(p(0.22, 0.16, 0.250), p(0.46, 0.178, 0.275)), flat([(-0.265, 0.0), (0.265, 0.0), (0.0, 0.145)], 0.42) + p(0.34, 0, 0.810)]
    q = lambda x, y, h: p(x - 0.20, y + 0.04, h)
    s += [limb([q(e * 0.080, 0, 0.54), q(e * 0.100, 0.02, 0.28), q(e * 0.100, 0, 0.06)], 0.130, 0.1, 9) for e in SIDES] + [boot(e, e * 0.10, -0.01, q, 1.15) for e in SIDES] + [ring(0.070, 0.018, h, 12, 0.024) + q(e * 0.10, 0.01, 0) for e in SIDES for h in (0.13,)]
    s += [lathe([(0.130, 0.48), (0.150, 0.56), (0.140, 0.66), (0.168, 0.84), (0.140, 0.92), (0.060, 0.955)], 16) * np.array([1.0, 0.80, 1.0]) + q(0, 0, 0), ring(0.146, 0.026, 0.640, 18, 0.034) * np.array([1.0, 0.82, 1.0]) + q(0, 0, 0)]
    s += [head(q(0, 0, 1.055), 0.082)] + [M.tube([q(0.132 * math.cos(b), 0.132 * math.sin(b), 1.150), q(0.150 * math.cos(b), 0.150 * math.sin(b), 1.030), q(0.120 * math.cos(b), 0.110 * math.sin(b), 0.915)], 0.010) for b in around(18)] + [ring(r, 0.010, h, 22) + q(0, 0, 0) for r, h in ((0.140, 1.110), (0.152, 1.050), (0.148, 0.990), (0.130, 0.935))]
    s += [lathe([(0.225, 1.145), (0.230, 1.160), (0.115, 1.180), (0.105, 1.260), (0.060, 1.290)], 22) + q(0, 0, 0), ring(0.114, 0.018, 1.195, 18, 0.030) + q(0, 0, 0)]
    s += [limb(soft([q(0.160, 0, 0.860), q(0.250, 0.13, 0.770), q(0.340, 0.265, 0.860)], 3), 0.092, 0.2, 9), ball(q(0.355, 0.285, 0.870), (0.044,) * 3, 1), limb(soft([q(-0.160, 0, 0.860), q(-0.290, 0.06, 0.760), q(-0.310, 0.23, 0.830)], 3), 0.092, 0.2, 9), ball(q(-0.310, 0.255, 0.835), (0.044,) * 3, 1)]
    f = lambda x, y, h: q(0.355 + x, 0.310 + y, 0.90 + h)                # a frame of honey in one hand
    s += [M.strut(f(-0.175, 0, 0.16), f(0.175, 0, 0.16), 0.030, 0.034), *(M.strut(f(e * 0.140, 0, 0.16), f(e * 0.140, 0, -0.08), 0.024, 0.030) for e in SIDES), M.strut(f(-0.14, 0, -0.08), f(0.14, 0, -0.08), 0.024, 0.030), box(f(-0.130, -0.008, -0.070), f(0.130, 0.008, 0.150))]
    s += [M.place(ring(0.019, 0.007, 0, 6, 0.012), AHEAD, f(-0.105 + 0.042 * i + 0.021 * (j % 2), 0.012, -0.045 + 0.037 * j)) for i in range(6) for j in range(5) if i < 5 or j % 2 == 0]
    g = lambda *v: q(-0.310, 0.290, 0.80) + np.array(v)                  # and the smoker in the other
    s += [lathe([(0.055, 0), (0.060, 0.02), (0.060, 0.13), (0.030, 0.19)], 11) + g(0, 0.03, -0.02), M.strut(g(0, 0.05, 0.155), g(0, 0.125, 0.205), 0.036, sides=6), box(g(-0.05, -0.055, -0.01), g(0.05, -0.030, 0.12)), *(ball(g(0.012 * math.sin(3 * j), 0.17 + 0.055 * j, 0.245 + 0.055 * j), (0.030 + 0.011 * j,) * 3, 1) for j in range(5)), ring(0.95, 0.013, z, 60)]
    bee = M.join(ball((0, 0.045, 0), (0.026, 0.026, 0.026), 1), ball((0, -0.015, 0), (0.034, 0.048, 0.032), 1), *(M.place(ring(0.031, 0.010, 0, 9, 0.012), AHEAD, (0, y, 0)) for y in (-0.032, -0.004)), *(M.slab(np.array([(0, 0), (e * 0.045, 0.030), (e * 0.090, 0.055), (e * 0.055, 0.004)]), 0.007) @ lean(60, 0).T + np.array([0, 0.005, 0.026]) for e in SIDES), *(M.strut((e * 0.01, 0.065, 0.012), (e * 0.022, 0.095, 0.030), 0.006) for e in SIDES))
    foxglove = M.join(M.tube([(0, 0, 0), (0.01, 0, 0.18), (0.0, 0, 0.36)], 0.014, taper=lambda t: 1.0 - 0.5 * t), *(cone((0.045 * math.cos(2.4 * j), 0.045 * math.sin(2.4 * j), 0.10 + 0.032 * j), (0, 0, 0.135 + 0.032 * j), 0.026 - 0.0018 * j, 5) for j in range(7)))
    skep = M.join(*(ring(0.078 * math.sqrt(max(1 - (j / 6.4) ** 2.2, 0.03)), 0.030, 0.015 + 0.027 * j, 12, 0.030) for j in range(7)), box((-0.095, -0.095, -0.012), (0.095, 0.095, 0.0)))
    daisy = M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.011), ball((0, 0, 0.18), (0.024, 0.024, 0.016), 0), *(M.strut((0.02 * math.cos(b), 0.02 * math.sin(b), 0.18), (0.068 * math.cos(b), 0.068 * math.sin(b), 0.192), 0.026, 0.008, up=(0, 0, 1.0)) for b in around(7)))
    return still(*s), [troop(lambda k: (foxglove, daisy, skep, daisy * 1.2)[k % 4] * 1.1, 16, 0.95, z, 1.0, 6), troop(lambda k: bee * 1.25, 9, 0.78, 0.18, 1.0, -26, lean(16, 8), hop=0.12), troop(lambda k: bee * 1.1, 8, 0.72, 0.44, 1.0, 21, lean(-14, 10), hop=0.10)]


def milkmaid():
    """The cow is thinking about something else, and has been since 1987."""
    z = -0.66; p = at(z); s = []
    s += [body([(-0.50, 0.090, 0.110, 0.690), (-0.44, 0.175, 0.180, 0.660), (-0.24, 0.215, 0.220, 0.625), (0.02, 0.230, 0.235, 0.610), (0.24, 0.190, 0.200, 0.640), (0.36, 0.115, 0.145, 0.690)], 18) + p(0, 0, 0)]
    s += [body([(0.30, 0.095, 0.135, 0.720), (0.44, 0.078, 0.105, 0.790), (0.52, 0.090, 0.090, 0.850), (0.64, 0.066, 0.066, 0.800), (0.73, 0.068, 0.058, 0.760), (0.765, 0.050, 0.040, 0.755)], 14) + p(0, 0, 0)]
    s += [ball(p(e * 0.078, 0.545, 0.880), (0.018,) * 3, 0) for e in SIDES] + [M.slab(np.array([(e * 0.07, 0.0), (e * 0.17, 0.028), (e * 0.225, -0.030), (e * 0.13, -0.050)]), 0.018) + p(0, 0.485, 0.900) for e in SIDES] + [M.tube([p(e * 0.045, 0.485, 0.930), p(e * 0.115, 0.500, 0.975), p(e * 0.120, 0.530, 1.055)], 0.032, sides=6, taper=lambda t: 1.0 - 0.75 * t) for e in SIDES]
    s += [ball(p(e * 0.026, 0.768, 0.775), (0.010,) * 3, 0) for e in SIDES] + [M.tube([p(0.0, 0.77, 0.735), p(0.06, 0.80, 0.725), p(0.12, 0.79, 0.76)], 0.009), ball(p(0.135, 0.785, 0.775), (0.026,) * 3, 0)]
    for e in SIDES:
        s += [M.tube([p(e * 0.130, 0.230, 0.52), p(e * 0.130, 0.235, 0.27), p(e * 0.130, 0.230, 0.05)], 0.088, sides=8, taper=lambda t: 1.25 - 0.65 * t + 0.25 * t ** 4), M.tube([p(e * 0.140, -0.360, 0.58), p(e * 0.150, -0.330, 0.36), p(e * 0.150, -0.400, 0.25), p(e * 0.150, -0.390, 0.05)], 0.100, sides=8, taper=lambda t: 1.35 - 0.85 * t + 0.20 * t ** 4)]
        s += [lathe([(0.046, 0), (0.038, 0.055)], 8) + p(e * x, y, 0) for x, y in ((0.130, 0.235), (0.150, -0.385))]
        s += [M.place(ball((0, 0, 0), (0.016, w, h), 1), None, p(e * x, y, c)) for y, c, w, h, x in ((-0.26, 0.70, 0.105, 0.080, 0.202), (0.04, 0.61, 0.085, 0.105, 0.232), (0.22, 0.73, 0.060, 0.055, 0.165))]
    s += [ball(p(0, -0.225, 0.380), (0.115, 0.125, 0.085), 2), *(cone(p(e * 0.050, -0.225 + f * 0.045, 0.335), p(e * 0.055, -0.225 + f * 0.050, 0.245), 0.018, 6) for e in SIDES for f in SIDES)]
    s += [M.tube(soft([p(0, -0.500, 0.760), p(0.02, -0.590, 0.640), p(0.0, -0.585, 0.360)], 4), 0.024, sides=6), body([(-0.05, 0.010, 0.014, 0), (0.0, 0.028, 0.030, 0), (0.07, 0.012, 0.014, 0)], 6) @ np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]) + p(0, -0.585, 0.315)]
    s += [ring(0.128, 0.026, 0, 18, 0.034) @ lean(62, 0).T + p(0, 0.375, 0.735), lathe([(0.052, 0), (0.044, 0.045), (0.022, 0.075)], 10) + p(0, 0.445, 0.560)]
    q = lambda x, y, h: p(x + 0.480, y - 0.200, h)                        # her, on three legs, with her cheek against it
    s += [lathe([(0.095, 0.205), (0.098, 0.230), (0.070, 0.238)], 14) + q(0, 0, 0), *(M.strut(q(0.055 * math.cos(b), 0.055 * math.sin(b), 0.205), q(0.095 * math.cos(b), 0.095 * math.sin(b), 0), 0.026) for b in around(3))]
    s += [lathe([(0.160, 0.215), (0.135, 0.275), (0.085, 0.370), (0.100, 0.470), (0.080, 0.525), (0.035, 0.550)], 14) + q(0, 0, 0), *(limb(soft([q(-0.02, e * 0.060, 0.285), q(-0.165, e * 0.085, 0.300), q(-0.175, e * 0.085, 0.045)], 3), 0.085, 0.3, 8) for e in SIDES)]
    s += [ball(q(-0.050, 0, 0.625), (0.074, 0.070, 0.080), 2), ball(q(-0.125, 0, 0.615), (0.014,) * 3, 0), ball(q(-0.030, 0, 0.660), (0.082, 0.082, 0.062), 1), *(M.tube(soft([q(-0.02, e * 0.075, 0.630), q(0.0, e * 0.100, 0.560), q(-0.01, e * 0.095, 0.460)], 3), 0.036, sides=6, taper=lambda t: 1.1 - 0.5 * t) for e in SIDES)]
    s += [limb(soft([q(-0.01, e * 0.090, 0.490), q(-0.170, e * 0.110, 0.400), q(-0.410, e * 0.045, 0.330)], 3), 0.052, 0.25, 7) for e in SIDES]
    s += [lathe([(0.082, 0.0), (0.110, 0.165)], 14) + p(0.04, -0.225, 0), ring(0.112, 0.016, 0.165, 16) + p(0.04, -0.225, 0), *(M.strut(p(e * 0.052 + 0.0, -0.225, 0.240), p(e * 0.045 + 0.02, -0.225, 0.120), 0.006) for e in SIDES), ring(0.96, 0.013, z, 60)]
    churn = M.join(lathe([(0.062, 0), (0.066, 0.02), (0.066, 0.13), (0.036, 0.165), (0.044, 0.200)], 12), *(M.tube([(e * 0.060, 0, 0.13), (e * 0.088, 0, 0.115), (e * 0.066, 0, 0.09)], 0.010) for e in SIDES))
    calf = M.join(body([(-0.085, 0.030, 0.034, 0.150), (0.0, 0.042, 0.042, 0.145), (0.075, 0.032, 0.036, 0.160)], 8), body([(0.07, 0.024, 0.030, 0.185), (0.115, 0.026, 0.026, 0.215), (0.165, 0.018, 0.018, 0.195)], 7), *(M.strut((e * 0.026, y, 0.13), (e * 0.030, y, 0), 0.020) for e in SIDES for y in (-0.06, 0.055)), *(M.strut((e * 0.02, 0.10, 0.23), (e * 0.055, 0.09, 0.235), 0.020, 0.010) for e in SIDES), M.tube([(0, -0.085, 0.165), (0, -0.115, 0.10)], 0.009))
    tuft = M.join(*(M.tube([(0.02 * math.cos(b), 0.02 * math.sin(b), 0), (0.030 * math.cos(b), 0.030 * math.sin(b), 0.07), (0.075 * math.cos(b), 0.075 * math.sin(b), 0.12)], 0.016, 0.008, taper=lambda t: 1.0 - 0.8 * t) for b in around(7)), M.strut((0, 0, 0), (0, 0, 0.13), 0.010), ball((0, 0, 0.145), (0.028, 0.028, 0.020), 0))
    puss = M.join(lathe([(0.042, 0), (0.046, 0.04), (0.030, 0.11)], 9), ball((0, 0.012, 0.145), (0.030, 0.030, 0.028), 1), *(cone((e * 0.016, 0.01, 0.162), (e * 0.022, 0.006, 0.200), 0.011, 4) for e in SIDES), M.tube([(0, -0.04, 0.02), (0.05, -0.07, 0.015), (0.08, -0.03, 0.015)], 0.013))
    return still(*s), [troop(lambda k: (churn, tuft, calf, tuft * 0.9, puss)[k % 5] * 1.15, 15, 0.96, z, 1.0, 6)]


def yeti():
    """He has written to them several times to say that he is quite easy to find."""
    z = -0.86; p = at(z); s = []
    s += [outward(M.skin([np.array([(r * (1 + 0.10 * math.sin(3 * b) + 0.05 * math.sin(7 * b)) * math.cos(b), r * (1 + 0.10 * math.sin(3 * b) + 0.05 * math.sin(7 * b)) * math.sin(b), z + h) for b in around(20)]) for r, h in ((0.52, 0.0), (0.44, 0.09), (0.30, 0.13))]))]
    q = lambda x, y, h: p(x, y, h + 0.10)
    core = [(0.090, 0.20), (0.235, 0.27), (0.275, 0.42), (0.280, 0.60), (0.300, 0.78), (0.270, 0.92), (0.180, 1.03), (0.110, 1.08)]
    s += [lathe(core, 16) * np.array([1.0, 0.80, 1.0]) + q(0, 0, 0)]
    def shag(c, r, out, down, n, w, off=0.0, flat_y=0.80, lo=0.0, hi=TAU):
        """A row of long locks hanging round a ring of radius r."""
        return [M.tube([q(c[0] + r * math.cos(b), c[1] + r * flat_y * math.sin(b), c[2]), q(c[0] + (r + out) * math.cos(b), c[1] + (r + out) * flat_y * math.sin(b), c[2] - down * 0.45), q(c[0] + (r + out * 0.7) * math.cos(b), c[1] + (r + out * 0.7) * flat_y * math.sin(b), c[2] - down)], w, w * 0.5, up=(math.cos(b), math.sin(b), 0.2), taper=lambda t: 1.05 - 0.90 * t ** 1.5) for b in lo + (hi - lo) * np.arange(n) / n + off]
    for i, (r, h) in enumerate(((0.200, 0.38), (0.255, 0.54), (0.265, 0.70), (0.270, 0.86), (0.215, 1.00))):
        s += shag((0, 0, h), r, 0.045, 0.215, 15, 0.090, i * 0.21)
    for e in SIDES:
        s += [M.tube([q(e * 0.130, 0, 0.36), q(e * 0.150, 0.01, 0.20), q(e * 0.155, 0, 0.05)], 0.200, sides=9, taper=lambda t: 1.0 - 0.15 * t), *shag((e * 0.150, 0, 0.27), 0.090, 0.030, 0.215, 8, 0.075, 0.2, 1.0)]
        s += [body([(-0.13, 0.075, 0.045, 0.045), (0.04, 0.105, 0.055, 0.055), (0.16, 0.110, 0.040, 0.042)], 10) + q(e * 0.165, 0.04, -0.02)] + [ball(q(e * 0.165 + 0.046 * j, 0.225 - 0.015 * abs(j), 0.018), (0.026, 0.040, 0.026), 0) for j in (-2, -1, 0, 1, 2)]
    arms = {1: soft([q(0.235, 0, 0.90), q(0.430, 0.03, 0.98), q(0.450, 0.07, 1.260)], 4), -1: soft([q(-0.235, 0, 0.90), q(-0.410, 0.06, 0.74), q(-0.380, 0.27, 0.730)], 4)}                     # one arm up: hello
    for e, a in arms.items():
        s += [M.tube(a, 0.155, sides=9, taper=lambda t: 1.1 - 0.30 * t), ball(a[-1], (0.080, 0.060, 0.080) if e > 0 else (0.075, 0.080, 0.060), 1)]
        s += [M.tube([a[i], a[i] + np.array([e * 0.075 * c, -0.03 + 0.05 * f, -0.09]), a[i] + np.array([e * 0.080 * c, -0.03 + 0.05 * f, -0.205])], 0.080, 0.036, up=(1.0, 0, 0.3), taper=lambda t: 1.05 - 0.9 * t ** 1.5) for i in range(1, len(a), 2) for c, f in ((1.0, 0), (0.2, 1.5), (0.2, -1.5), (-0.7, 0))]
    s += [M.tube([arms[1][-1], arms[1][-1] + np.array([0.030 * j, 0.01, 0.085]), arms[1][-1] + np.array([0.046 * j, 0.02, 0.150 - 0.012 * abs(j)])], 0.034, sides=6, taper=lambda t: 1.0 - 0.25 * t) for j in (-1.4, -0.45, 0.45, 1.4)]
    s += [ball(q(0, 0.03, 1.160), (0.165, 0.150, 0.180), 2), ball(q(0, 0.145, 1.140), (0.108, 0.060, 0.115), 2), ball(q(0, 0.205, 1.135), (0.034, 0.022, 0.022), 0), *(ball(q(e * 0.046, 0.200, 1.185), (0.020,) * 3, 0) for e in SIDES), M.tube([q(-0.065, 0.185, 1.090), q(0, 0.205, 1.070), q(0.065, 0.185, 1.090)], 0.016), M.tube([q(-0.09, 0.185, 1.225), q(0, 0.200, 1.215), q(0.09, 0.185, 1.225)], 0.032, sides=5)]
    s += [M.tube([q(0.10 * math.cos(b), 0.01 + 0.10 * math.sin(b), 1.315), q(0.180 * math.cos(b), 0.01 + 0.170 * math.sin(b), 1.255), q(0.195 * math.cos(b), 0.01 + 0.18 * math.sin(b), 1.08)], 0.070, 0.036, up=(math.cos(b), math.sin(b), 0.3), taper=lambda t: 1.05 - 0.85 * t ** 1.6) for b in np.linspace(2.25, 2.25 + 4.9, 14)] + [cone(q(0.03 * j, 0.02, 1.31), q(0.055 * j, 0.0, 1.44), 0.036, 5) for j in (-1, 0, 1)]
    mug = q(-0.385, 0.345, 0.750); s += [lathe([(0.040, 0), (0.046, 0.085)], 10) + mug, M.place(ring(0.024, 0.010, 0, 8), AHEAD, mug + np.array([-0.058, 0, 0.042])), *(ball(mug + np.array([0.01 * j, 0, 0.115 + 0.040 * j]), (0.016 + 0.006 * j,) * 3, 0) for j in range(3)), ring(0.95, 0.013, z, 60)]
    climber = M.join(walker("cap", 1.25), box((-0.040, -0.085, 0.13), (0.040, -0.025, 0.26)), M.strut((0.075, 0.07, 0.0), (0.055, 0.03, 0.26), 0.011), M.strut((0.02, 0.03, 0.36), (0.11, 0.03, 0.36), 0.012) if False else M.strut((0.045, 0.04, 0.27), (0.085, 0.10, 0.27), 0.014))
    tent = M.join(outward(M.skin([np.array([(-0.105, y, 0), (0.105, y, 0), (0.006, y, 0.140), (-0.006, y, 0.140)]) for y in (-0.105, 0.105)])), M.strut((0, -0.12, 0.145), (0, 0.12, 0.145), 0.014), M.strut((0, 0.11, 0.14), (0, 0.17, 0.0), 0.007))
    peak = M.join(cone((0, 0, 0), (0.01, 0, 0.27), 0.120, 6), cone((0.07, 0.02, 0), (0.08, 0.02, 0.15), 0.070, 5))
    flag = M.join(cone((0, 0, 0), (0, 0, 0.12), 0.100, 6), M.strut((0, 0, 0.09), (0, 0, 0.29), 0.012), M.slab(np.array([(0.004, 0.28), (0.10, 0.262), (0.10, 0.202), (0.004, 0.21)]), 0.010))
    return still(*s), [troop(lambda k: (climber, peak, climber, tent, climber, flag)[k % 6] * 1.1, 15, 0.95, z, 1.0, 6)]


def airship():
    """There is a piano on it, and a smoking room, and nobody has thought about either of those things."""
    s = []; r = lambda y: 0.235 * max(1 - (abs(y + 0.04) / 0.80) ** 2.3, 0.0) ** 0.62; h0 = 0.10
    ys = np.array([-0.835, -0.80, -0.70, -0.55, -0.36, -0.14, 0.10, 0.32, 0.50, 0.63, 0.715, 0.752])
    s += [body([(y, max(r(y), 0.012), max(r(y), 0.012), h0) for y in ys], 20)] + [M.tube([np.array([(r(y) + 0.004) * math.cos(b), y, h0 + (r(y) + 0.004) * math.sin(b)]) for y in ys[1:-1]], 0.013) for b in around(10, 0.31)]
    s += [M.place(ring(r(y) + 0.005, 0.012, 0, 24, 0.016), AHEAD, (0, y, h0)) for y in (-0.55, -0.25, 0.05, 0.34, 0.56)] + [cone((0, 0.74, h0), (0, 0.80, h0), 0.030, 7)]
    for k in range(4):
        b = k * TAU / 4; R = np.array([[math.cos(b), 0, math.sin(b)], [0, 1.0, 0], [-math.sin(b), 0, math.cos(b)]])
        s += [M.place(profile([(-0.86, 0.06), (-0.85, 0.275), (-0.70, 0.285), (-0.50, 0.135), (-0.55, 0.10)], 0.024), R, (0, 0, h0)), M.place(M.strut((0, -0.845, 0.10), (0, -0.845, 0.27), 0.040, 0.016), R, (0, 0, h0))]
    s += [body([(0.14, 0.030, 0.026, -0.155), (0.19, 0.060, 0.044, -0.160), (0.40, 0.066, 0.046, -0.158), (0.50, 0.048, 0.040, -0.150), (0.54, 0.020, 0.018, -0.138)], 12), *(M.strut((e * 0.045, y, -0.125), (e * 0.055, y, -0.090), 0.012) for e in SIDES for y in (0.20, 0.32, 0.44)), *(box((min(e * 0.056, e * 0.070), y, -0.170), (max(e * 0.056, e * 0.070), y + 0.026, -0.142)) for e in SIDES for y in (0.20, 0.25, 0.30, 0.35, 0.40))]
    for e in SIDES:                                                     # four engines on their struts
        for y, x, c in ((-0.05, 0.300, -0.075), (-0.42, 0.270, -0.055)):
            s += [body([(y - 0.085, 0.014, 0.014, c), (y - 0.04, 0.034, 0.034, c), (y + 0.05, 0.036, 0.036, c), (y + 0.09, 0.020, 0.020, c)], 9) + np.array([e * x, 0, 0]), *(M.strut((e * x, y + d, c), (e * 0.165, y + d, -0.045 + 0.02 * (y < -0.2)), 0.014) for d in (-0.02, 0.04))]
            s += [M.strut((e * x + 0.105 * math.cos(b), y - 0.095, c + 0.105 * math.sin(b)), (e * x - 0.105 * math.cos(b), y - 0.095, c - 0.105 * math.sin(b)), 0.022, 0.010) for b in (0.5 + y, 2.07 + y)]
    s += [M.tube(soft([(e * 0.02, 0.70, 0.02), (e * 0.05, 0.62, -0.26), (e * 0.09, 0.54, -0.52)], 4), 0.008) for e in SIDES] + [ring(0.97, 0.012, -0.08, 60), *(ring(q, 0.010, -0.56, 44) for q in (0.50, 0.62))]
    city = []
    for i, b in enumerate(around(22)):                                  # the town underneath, all looking up
        rr = 0.56 + 0.05 * (i % 2); hh = (0.10, 0.19, 0.13, 0.24, 0.15, 0.09, 0.20)[i % 7]; w = 0.040 + 0.008 * (i % 3)
        city += [yaw(M.join(box((-w, -w, 0), (w, w, hh)), *( [cone((0, 0, hh), (0, 0, hh + 0.11), w * 1.0, 4)] if i % 3 == 0 else [flat([(-w * 1.15, hh), (w * 1.15, hh), (0, hh + 0.055)], w * 2)] if i % 3 == 1 else [box((-w * 1.15, -w * 1.15, hh), (w * 1.15, w * 1.15, hh + 0.014)), M.strut((0.015, 0, hh), (0.015, 0, hh + 0.05), 0.018)])), b, (rr * math.cos(b), rr * math.sin(b), -0.56))]
    s += city
    plane = M.join(body([(-0.115, 0.007, 0.010, 0.006), (-0.02, 0.020, 0.024, 0), (0.06, 0.024, 0.026, 0), (0.085, 0.014, 0.014, 0)], 7), *(box((-0.130, 0.005, h), (0.130, 0.055, h + 0.008)) for h in (-0.030, 0.042)), *(M.strut((e * 0.095, 0.03, -0.028), (e * 0.095, 0.03, 0.044), 0.008) for e in SIDES), box((-0.045, -0.115, 0.006), (0.045, -0.085, 0.013)), profile([(-0.12, 0.008), (-0.08, 0.008), (-0.10, 0.052), (-0.12, 0.050)], 0.008), M.strut((-0.045, 0.095, 0.02), (0.045, 0.095, -0.02), 0.012), *(ball((e * 0.030, 0.045, -0.055), (0.008, 0.016, 0.016), 0) for e in SIDES))
    puff = M.join(*(ball((0.0, y, 0.01 * k), (0.038, r, r * 0.8), 1) for k, (y, r) in enumerate(((-0.075, 0.042), (-0.015, 0.060), (0.055, 0.048)))))
    small = M.join(ball((0, 0, 0.0), (0.060, 0.060, 0.070), 1), *(M.strut((0.030 * math.cos(b), 0.030 * math.sin(b), -0.06), (0.018 * math.cos(b), 0.018 * math.sin(b), -0.125), 0.005) for b in around(4)), box((-0.022, -0.022, -0.155), (0.022, 0.022, -0.120)))
    return still(*s), [troop(lambda k: (plane, puff, plane * 0.9, small)[k % 4] * 1.2, 12, 0.92, -0.08, 1.0, 13, lean(5, 4), hop=0.05)]


def samovar():
    """It is only a little tea. You will be here until Thursday."""
    z = -0.84; p = at(z); s = []
    s += [lathe([(0.52, 0), (0.54, 0.02), (0.50, 0.045), (0.30, 0.055)], 34) + p(0, 0, 0), *(M.tube(soft([p(0.12 * math.cos(b), 0.12 * math.sin(b), 0.22), p(0.24 * math.cos(b), 0.24 * math.sin(b), 0.17), p(0.24 * math.cos(b), 0.24 * math.sin(b), 0.075)], 3), 0.050, sides=6) for b in around(4, TAU / 8)), *(ball(p(0.245 * math.cos(b), 0.245 * math.sin(b), 0.075), (0.040,) * 3, 1) for b in around(4, TAU / 8))]
    s += [lathe([(0.115, 0.19), (0.150, 0.215), (0.115, 0.250), (0.105, 0.300), (0.200, 0.355), (0.285, 0.480), (0.315, 0.640), (0.320, 0.780), (0.290, 0.860), (0.310, 0.875), (0.310, 0.900), (0.215, 0.935), (0.190, 0.985), (0.120, 1.005), (0.115, 1.050)], 26) + p(0, 0, 0)]
    s += [M.tube([p(r * math.cos(b), r * math.sin(b), h) for r, h in ((0.215, 0.365), (0.297, 0.490), (0.326, 0.640), (0.330, 0.775), (0.302, 0.850))], 0.016) for b in around(18)] + [ring(0.326, 0.020, h, 30, 0.018) + p(0, 0, 0) for h in (0.625, 0.795)]
    for e in SIDES:
        s += [M.tube(soft([p(e * 0.300, 0, 0.800), p(e * 0.430, 0, 0.860), p(e * 0.455, 0, 0.700), p(e * 0.335, 0, 0.600)], 4), 0.028, sides=6), M.strut(p(e * 0.448, -0.045, 0.790), p(e * 0.448, 0.045, 0.790), 0.034, sides=7), ball(p(e * 0.440, 0, 0.860), (0.028,) * 3, 1)]
    s += [M.tube([p(0, 0.265, 0.430), p(0, 0.390, 0.430), p(0, 0.435, 0.385)], 0.042, sides=8), M.strut(p(0, 0.360, 0.440), p(0, 0.360, 0.520), 0.020), M.tube([p(-0.065, 0.360, 0.545), p(-0.035, 0.360, 0.515), p(0.035, 0.360, 0.515), p(0.065, 0.360, 0.545)], 0.022, sides=6), ball(p(0, 0.360, 0.545), (0.022,) * 3, 0), M.strut(p(0, 0.437, 0.380), p(0, 0.440, 0.200), 0.010)]
    s += [lathe([(0.045, 0.055), (0.050, 0.065), (0.052, 0.170)], 12) + p(0, 0.440, 0), *(M.place(ring(0.055, 0.010, 0, 14), None, p(0, 0.440, h)) for h in (0.080, 0.150)), M.place(ring(0.028, 0.010, 0, 9), ROUND @ lean(0, 0), p(0, 0.500, 0.115)), lathe([(0.085, 0.050), (0.090, 0.062)], 14) + p(0, 0.440, 0)]
    s += [*(M.strut(p(0.075 * math.cos(b), 0.075 * math.sin(b), 1.045), p(0.105 * math.cos(b), 0.105 * math.sin(b), 1.100), 0.018) for b in around(6)), ring(0.108, 0.018, 1.105, 18) + p(0, 0, 0)]
    t = lambda x, y, h: p(x, y, 1.115 + h); s += [lathe([(0.075, 0), (0.135, 0.055), (0.150, 0.120), (0.115, 0.185), (0.070, 0.205), (0.075, 0.215), (0.045, 0.245), (0.018, 0.255)], 18) + t(0, 0, 0), ball(t(0, 0, 0.275), (0.026,) * 3, 1), M.tube(soft([t(0.130, 0, 0.075), t(0.215, 0, 0.110), t(0.250, 0, 0.205)], 3), 0.052, sides=7, taper=lambda q: 1.2 - 0.6 * q), M.tube(soft([t(-0.130, 0, 0.165), t(-0.225, 0, 0.170), t(-0.225, 0, 0.070), t(-0.135, 0, 0.050)], 3), 0.024, sides=6)]
    s += [ball(t(0.150 * math.cos(b), 0.150 * math.sin(b), 0.115), (0.024,) * 3, 0) for b in around(8, 0.39)] + [ball(t(0.285 + 0.03 * j, 0.02 * math.sin(2 * j), 0.245 + 0.055 * j), (0.020 + 0.010 * j,) * 3, 1) for j in range(4)]
    s += [M.tube(np.array([p((0.41 + 0.0) * math.cos(b), 0.41 * math.sin(b), 0.085) for b in np.linspace(2.3, 5.2, 15)]), 0.085, sides=8), *(ball(p(0.41 * math.cos(b), 0.41 * math.sin(b), 0.125), (0.030, 0.030, 0.012), 0) for b in np.linspace(2.4, 5.1, 9)), ring(0.94, 0.013, z, 60)]                        # and something to go with it
    glass = M.join(lathe([(0.088, 0), (0.094, 0.012), (0.040, 0.016)], 13), lathe([(0.042, 0.018), (0.046, 0.030), (0.050, 0.135)], 11), M.place(ring(0.026, 0.010, 0, 9), AHEAD, (0.074, 0, 0.070)), M.strut((0.0, 0.01, 0.05), (-0.035, 0.03, 0.205), 0.011), M.place(ring(0.030, 0.012, 0, 9, 0.010), lean(20, 60), (0.045, 0, 0.148)))
    doll = lathe([(0.048, 0), (0.066, 0.05), (0.056, 0.115), (0.036, 0.145), (0.044, 0.180), (0.032, 0.215), (0.010, 0.225)], 11); cube = M.join(*(M.place(box((-0.028,) * 3, (0.028,) * 3), lean(0, 20 * k), (0.045 * math.cos(2.1 * k), 0.045 * math.sin(2.1 * k), 0.030)) for k in range(3)), box((-0.026, -0.026, 0.058), (0.026, 0.026, 0.110)))
    bun = M.join(lathe([(0.055, 0), (0.078, 0.030), (0.060, 0.070), (0.015, 0.085)], 11), ball((0, 0, 0.088), (0.018,) * 3, 0)); jam = M.join(lathe([(0.046, 0), (0.054, 0.015), (0.054, 0.090), (0.040, 0.105)], 11), lathe([(0.062, 0.102), (0.050, 0.130), (0.012, 0.138)], 9), M.strut((0.03, 0, 0.12), (0.075, 0, 0.215), 0.012))
    return still(*s), [troop(lambda k: (glass, bun, doll, jam, glass, cube)[k % 6] * 1.2, 18, 0.94, z, 1.0, 7)]


def vampire():
    """He is only getting up for a glass of water. He says so every time."""
    z = -0.84; p = at(z); s = []
    out = [(-0.115, -0.62), (0.115, -0.62), (0.235, 0.26), (0.135, 0.62), (-0.135, 0.62), (-0.235, 0.26)]
    loop = lambda k, h: np.array([p(x * k, y * (k if k == 1 else 1 - (1 - k) * 0.42) - 0.14, h) for x, y in out])
    s += [outward(M.skin([loop(0.84, 0.050), loop(0.84, 0.290), loop(1.0, 0.290), loop(1.0, 0.0)])), *(M.tube([p(e * 0.24, y, 0.20), p(e * 0.285, y, 0.185), p(e * 0.285, y + 0.11, 0.185), p(e * 0.24, y + 0.11, 0.20)], 0.014) for e in SIDES for y in (-0.10, 0.10))]
    s += [M.place(outward(M.skin([np.array([(x, y, 0) for x, y in out]), np.array([(x, y, 0.035) for x, y in out]), np.array([(x * 0.8, y * 0.92, 0.055) for x, y in out])])), lean(0, 62), p(0.420, -0.14, 0.250)), *(M.place(M.join(box((-0.018, -0.22, 0.05), (0.018, 0.20, 0.070)), box((-0.085, 0.045, 0.05), (0.085, 0.081, 0.070))), lean(0, 62), p(0.420, -0.14, 0.250)) for _ in (0,))]
    s += [M.tube([p(x * 0.72, y * 0.80 - 0.14 + 0.02, 0.270) for x, y in out], 0.080, 0.070, closed=True, up=(0, 0, 1.0), sides=6)]                             # quilted, of course
    q = lambda x, y, h: p(x, y - 0.12, h + 0.06)
    s += [limb([q(e * 0.060, 0, 0.56), q(e * 0.062, 0.01, 0.30), q(e * 0.065, 0, 0.03)], 0.100, 0.2, 8) for e in SIDES] + [boot(e, e * 0.07, -0.01, q, 0.95) for e in SIDES]
    s += [lathe([(0.100, 0.52), (0.105, 0.62), (0.140, 0.82), (0.130, 0.895), (0.045, 0.935)], 14) * np.array([1.0, 0.72, 1.0]) + q(0, 0, 0), M.slab(np.array([(-0.045, 0.90), (0.045, 0.90), (0.030, 0.66), (-0.030, 0.66)]), 0.020) + q(0, 0.090, 0), *(ball(q(0, 0.108, h), (0.010,) * 3, 0) for h in (0.70, 0.76, 0.82)), *(M.slab(np.array([(0, 0.895), (e * 0.052, 0.920), (e * 0.052, 0.870)]), 0.020) + q(0, 0.105, 0) for e in SIDES), M.place(star(0.036, 0.012, 8, 0.6), None, q(0, 0.112, 0.845))]
    cape = lambda u, v: q((0.140 + 0.410 * v ** 0.8) * math.sin(u) * (1.0 + 0.0 * v), -(0.085 + 0.085 * v) - 0.02 * v * math.cos(6 * u) + 0.13 * abs(math.sin(u)) ** 3 * v, 0.930 - 0.060 * v - 0.66 * v * (0.35 + 0.65 * math.cos(u) ** 2) - 0.055 * v * abs(math.sin(3.5 * u)))
    s += [M.sheet(cape, np.linspace(-1.5, 1.5, 25), np.linspace(0, 1, 8), 0.018)]
    for e in SIDES:                                                     # his arms, holding it open
        s += [limb(soft([q(e * 0.125, 0, 0.860), q(e * 0.300, 0.05, 0.860), q(e * 0.480, 0.06, 0.960)], 3), 0.066, 0.25, 8), ball(q(e * 0.500, 0.065, 0.975), (0.034,) * 3, 1), *(M.strut(q(e * 0.505, 0.065, 0.98), q(e * (0.545 + 0.012 * j), 0.08, 1.030 - 0.028 * j), 0.012) for j in range(3))]
        s += [M.sheet(lambda u, v: q(e * (0.040 + 0.135 * v), -0.075 + 0.090 * u * (1 - 0.2 * v), 0.915 + 0.220 * v - 0.075 * u), np.linspace(0, 1, 4), np.linspace(0, 1, 4), 0.014)]              # and his collar
    s += [ball(q(0, 0.01, 1.045), (0.078, 0.085, 0.104), 2), cone(q(0, 0.080, 1.050), q(0, 0.125, 1.030), 0.018, 5), *(ball(q(e * 0.032, 0.080, 1.070), (0.015, 0.010, 0.012), 0) for e in SIDES), *(M.strut(q(e * 0.012, 0.092, 1.097), q(e * 0.056, 0.076, 1.120), 0.012) for e in SIDES), *(cone(q(e * 0.076, 0, 1.050), q(e * 0.112, -0.015, 1.120), 0.020, 4) for e in SIDES), M.strut(q(-0.034, 0.086, 1.003), q(0.034, 0.086, 1.003), 0.014), *(cone(q(e * 0.020, 0.090, 1.000), q(e * 0.020, 0.094, 0.962), 0.009, 4) for e in SIDES)]
    s += [ball(q(0, -0.012, 1.100), (0.086, 0.084, 0.074), 2), cone(q(0, 0.060, 1.145), q(0, 0.092, 1.082), 0.030, 4), ring(0.95, 0.013, z, 60)]
    bat = M.join(ball((0, 0, 0), (0.024, 0.036, 0.024), 1), ball((0, 0.036, 0.012), (0.020, 0.020, 0.018), 0), *(cone((e * 0.010, 0.036, 0.022), (e * 0.018, 0.034, 0.055), 0.010, 4) for e in SIDES), *(flat([(e * 0.012, 0.018), (e * 0.070, 0.062), (e * 0.150, 0.046), (e * 0.128, 0.004), (e * 0.098, 0.022), (e * 0.074, -0.022), (e * 0.044, 0.004), (e * 0.012, -0.016)], 0.008) for e in SIDES))
    grave = M.join(outward(M.skin([np.array([(x, y, h) for x, h in [(-0.055, 0), (0.055, 0), (0.055, 0.13), (0.035, 0.170), (0, 0.185), (-0.035, 0.170), (-0.055, 0.13)]]) for y in (0.022, -0.022)])), M.strut((0, 0.028, 0.06), (0, 0.028, 0.15), 0.012), M.strut((-0.028, 0.028, 0.12), (0.028, 0.028, 0.12), 0.012), ball((0, 0.075, 0.0), (0.055, 0.085, 0.022), 1))
    stick = M.join(lathe([(0.052, 0), (0.030, 0.015), (0.014, 0.05), (0.014, 0.13), (0.030, 0.145)], 9), M.strut((0, 0, 0.14), (0, 0, 0.235), 0.026, sides=6), cone((0, 0, 0.235), (0, 0, 0.290), 0.013, 5), *(M.tube([(0, 0, 0.09), (e * 0.055, 0, 0.09), (e * 0.060, 0, 0.13)], 0.012) for e in SIDES), *(M.strut((e * 0.060, 0, 0.13), (e * 0.060, 0, 0.20), 0.022) for e in SIDES))
    garlic = M.join(*(ball((0.026 * math.cos(b), 0.026 * math.sin(b), 0.032), (0.026, 0.026, 0.034), 1) for b in around(5)), cone((0, 0, 0.05), (0.01, 0, 0.125), 0.022, 5))
    return still(*s), [troop(lambda k: (grave, stick, grave * 0.85, garlic)[k % 4] * 1.15, 16, 0.95, z, 1.0, 5), troop(lambda k: bat * 1.15, 9, 0.80, 0.22, 1.0, -24, lean(14, 10), hop=0.14)]


def griffin():
    """There were four of them this morning. She has counted twice, and she is looking at you."""
    z = -0.74; p = at(z); s = []
    s += [M.tube(np.array([p((0.46 + 0.02 * math.sin(5 * b + k)) * math.cos(b + 0.4 * k), (0.46 + 0.02 * math.sin(5 * b + k)) * math.sin(b + 0.4 * k), 0.035 + 0.038 * k + 0.014 * math.sin(7 * b + 2 * k)) for b in around(26)]), 0.052 - 0.004 * k, sides=5, closed=True, up=(0, 0, 1.0)) for k in range(4)] + [M.strut(p(0.42 * math.cos(b), 0.42 * math.sin(b), 0.06), p(0.60 * math.cos(b + 0.35), 0.60 * math.sin(b + 0.35), 0.15), 0.018) for b in around(12)]
    s += [body([(-0.36, 0.090, 0.090, 0.330), (-0.26, 0.165, 0.160, 0.330), (-0.05, 0.160, 0.165, 0.370), (0.12, 0.155, 0.190, 0.450), (0.22, 0.115, 0.150, 0.550), (0.26, 0.075, 0.090, 0.640)], 16) + p(0, -0.04, 0)]
    s += [M.tube(soft([p(0, 0.13, 0.56), p(0, 0.20, 0.74), p(0, 0.18, 0.90)], 3), 0.170, sides=10, taper=lambda t: 1.15 - 0.35 * t), ball(p(0, 0.215, 0.950), (0.098, 0.115, 0.098), 2), M.tube([p(0, 0.300, 0.965), p(0, 0.385, 0.960), p(0, 0.430, 0.905), p(0, 0.420, 0.860)], 0.086, sides=7, taper=lambda t: 1.1 - 0.85 * t ** 1.4), M.strut(p(0, 0.30, 0.918), p(0, 0.375, 0.900), 0.044, sides=5)]
    s += [ball(p(e * 0.070, 0.275, 0.975), (0.018,) * 3, 0) for e in SIDES] + [M.strut(p(e * 0.030, 0.320, 1.010), p(e * 0.092, 0.225, 1.010), 0.022) for e in SIDES] + [cone(p(e * 0.055, 0.160, 1.020), p(e * 0.090, 0.080, 1.160), 0.036, 5) for e in SIDES]
    s += [M.tube([p(r * math.cos(b), 0.19 - 0.012 * k + r * math.sin(b) * 0.95, h), p((r + 0.035) * math.cos(b), 0.19 - 0.012 * k + (r + 0.035) * math.sin(b), h - 0.07), p((r + 0.030) * math.cos(b), 0.19 - 0.012 * k + (r + 0.030) * math.sin(b), h - 0.135)], 0.055, 0.020, up=(math.cos(b), math.sin(b), 0.2), taper=lambda t: 1.0 - 0.75 * t ** 1.4) for k, (r, h) in enumerate(((0.082, 0.890), (0.095, 0.800), (0.115, 0.710), (0.135, 0.620))) for b in around(9, 0.35 * k)]
    for e in SIDES:
        s += [M.tube(soft([p(e * 0.100, 0.14, 0.47), p(e * 0.125, 0.23, 0.32), p(e * 0.120, 0.24, 0.185)], 3), 0.080, sides=8, taper=lambda t: 1.3 - 0.75 * t), *(M.tube([p(e * 0.120, 0.24, 0.190), p(e * 0.120 + 0.045 * j, 0.325 - 0.01 * abs(j), 0.200), p(e * 0.120 + 0.055 * j, 0.375 - 0.01 * abs(j), 0.140)], 0.034, sides=5, taper=lambda t: 1.0 - 0.8 * t) for j in (-1, 0, 1))]
        s += [ball(p(e * 0.150, -0.22, 0.300), (0.085, 0.145, 0.135), 2), ball(p(e * 0.185, -0.08, 0.190), (0.050, 0.110, 0.036), 1)]
        s += [M.place(wing(e, 0.52, 0.62, 0.50, 9, 0.24), lean(8, 0), p(e * 0.105, 0.02, 0.560))]
    s += [M.tube(soft([p(0, -0.39, 0.33), p(0.06, -0.55, 0.32), p(0.02, -0.66, 0.46), p(-0.05, -0.60, 0.62)], 4), 0.036, sides=7), body([(-0.05, 0.012, 0.012, 0), (0.01, 0.040, 0.036, 0), (0.09, 0.008, 0.008, 0)], 7) @ lean(-65, 0) + p(-0.055, -0.595, 0.650)]
    s += [lathe([(0.030, 0), (0.066, 0.040), (0.074, 0.085), (0.048, 0.150), (0.012, 0.172)], 12) @ lean(14 * e, 10) + p(x, y, 0.105) for x, y, e in ((0.29, 0.20, 1), (-0.27, 0.23, -1), (-0.31, 0.06, 0.5))] + [ring(0.95, 0.013, z, 60)]
    shell = M.join(lathe([(0.030, 0), (0.066, 0.036), (0.078, 0.075), (0.072, 0.078)], 11), *(cone((0.070 * math.cos(b), 0.070 * math.sin(b), 0.072), (0.074 * math.cos(b), 0.074 * math.sin(b), 0.112), 0.022, 4) for b in around(8)), ball((0, 0, 0.115), (0.050, 0.052, 0.055), 1), cone((0, 0.04, 0.125), (0, 0.095, 0.105), 0.020, 5), *(cone((e * 0.028, -0.01, 0.150), (e * 0.045, -0.02, 0.215), 0.014, 4) for e in SIDES))
    crag = M.join(cone((0, 0, 0), (0.01, 0, 0.25), 0.095, 6), cone((0.065, 0.03, 0), (0.075, 0.03, 0.14), 0.060, 5), cone((-0.06, -0.02, 0), (-0.075, -0.03, 0.17), 0.055, 5))
    chick = M.join(body([(-0.075, 0.022, 0.024, 0.070), (0.0, 0.042, 0.044, 0.080), (0.05, 0.030, 0.036, 0.105)], 8), ball((0, 0.075, 0.150), (0.034,) * 3, 1), cone((0, 0.10, 0.150), (0, 0.140, 0.136), 0.015, 5), *(M.slab(np.array([(e * 0.03, 0.09), (e * 0.085, 0.165), (e * 0.105, 0.120), (e * 0.05, 0.07)]), 0.010) for e in SIDES), *(M.strut((e * 0.024, y, 0.06), (e * 0.028, y, 0), 0.016) for e in SIDES for y in (-0.04, 0.04)), M.tube([(0, -0.07, 0.07), (0, -0.13, 0.10)], 0.010))
    knight = M.join(walker(None, 1.25), lathe([(0.030, 0.265), (0.036, 0.330), (0.012, 0.360)], 8), M.strut((0.06, 0.05, 0.16), (0.06, 0.13, 0.40), 0.012), flat([(-0.045, 0.24), (0.045, 0.24), (0.040, 0.15), (0, 0.105), (-0.040, 0.15)], 0.012) + np.array([-0.045, 0.06, 0]))
    return still(*s), [troop(lambda k: (crag, chick, crag * 0.8, knight, crag, shell)[k % 6] * 1.15, 15, 0.95, z, 1.0, 7)]


def minotaur():
    """He would like it known that he is lost as well."""
    z = -0.82; p = at(z); s = []
    for i, (r, w) in enumerate(((0.62, 0.05), (0.47, 0.05), (0.32, 0.05))):   # the maze, three walls deep, with one way through each
        a0 = (0.35, 2.6, 4.9)[i]; b = np.linspace(a0, a0 + TAU - 0.24 / r, int(34 * r + 8)); h = 0.170 - 0.015 * i
        s += [outward(M.skin([np.array([p((r + dr) * math.cos(t), (r + dr) * math.sin(t), hh) for dr, hh in ((-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h))]) for t in b]))]
    s += [M.strut(p(r0 * math.cos(t), r0 * math.sin(t), 0.075), p(r1 * math.cos(t), r1 * math.sin(t), 0.075), 0.045, 0.150, up=(0, 0, 1.0)) for r0, r1, t in ((0.34, 0.45, 1.0), (0.34, 0.45, 3.6), (0.49, 0.60, 5.6), (0.49, 0.60, 1.9), (0.49, 0.60, 3.3))]
    s += [M.tube([p(e * 0.090, 0, 0.62), p(e * 0.145, 0.075, 0.38), p(e * 0.140, -0.050, 0.20), p(e * 0.140, -0.010, 0.050)], 0.150, sides=10, taper=lambda t: 1.25 - 0.85 * t) for e in SIDES] + [M.tube([p(e * 0.140, -0.01, 0.075), p(e * 0.140, 0.035, 0.0)], 0.110, sides=8, taper=lambda t: 0.9 + 0.4 * t) for e in SIDES]
    s += [lathe([(0.120, 0.55), (0.150, 0.62), (0.140, 0.74), (0.215, 0.95), (0.225, 1.03), (0.120, 1.105)], 18) * np.array([1.0, 0.70, 1.0]) + p(0, 0, 0), *(ball(p(e * 0.090, 0.110, 0.985), (0.090, 0.050, 0.062), 1) for e in SIDES), *(ball(p(e * 0.040, 0.100, 0.72 + 0.062 * j), (0.036, 0.020, 0.027), 0) for e in SIDES for j in range(3))]
    s += [ring(0.154, 0.036, 0.610, 20, 0.044) * np.array([1.0, 0.74, 1.0]) + p(0, 0, 0), *(M.tube([p(0.155 * math.sin(b), 0.115 * math.cos(b), 0.60), p(0.185 * math.sin(b), 0.150 * math.cos(b), 0.40 - 0.02 * (i % 2))], 0.070, 0.016, up=(math.sin(b), math.cos(b), 0), taper=lambda t: 0.85 + 0.25 * t) for i, b in enumerate(around(13)))]
    s += [M.tube(soft([p(0, -0.02, 1.02), p(0, 0.04, 1.14), p(0, 0.08, 1.20)], 3), 0.230, sides=10, taper=lambda t: 1.1 - 0.25 * t), body([(0.00, 0.080, 0.080, 1.240), (0.08, 0.112, 0.105, 1.240), (0.17, 0.092, 0.085, 1.205), (0.26, 0.064, 0.058, 1.160), (0.31, 0.066, 0.052, 1.140), (0.335, 0.046, 0.036, 1.138)], 14) + p(0, 0, 0)]
    s += [M.tube(soft([p(e * 0.070, 0.05, 1.310), p(e * 0.225, 0.06, 1.330), p(e * 0.300, 0.11, 1.440), p(e * 0.260, 0.16, 1.560)], 5), 0.070, sides=8, taper=lambda t: 1.1 - 0.95 * t) for e in SIDES] + [M.slab(np.array([(e * 0.09, 0.0), (e * 0.18, 0.018), (e * 0.225, -0.030), (e * 0.14, -0.048)]), 0.020) + p(0, 0.045, 1.250) for e in SIDES]
    s += [ball(p(e * 0.085, 0.150, 1.255), (0.017,) * 3, 0) for e in SIDES] + [ball(p(e * 0.026, 0.332, 1.150), (0.012,) * 3, 0) for e in SIDES] + [M.place(ring(0.030, 0.010, 0, 12), AHEAD, p(0, 0.345, 1.100))]
    s += [cone(p(0.07 * math.cos(b), 0.03 + 0.05 * math.sin(b), 1.33), p(0.10 * math.cos(b), 0.05 + 0.07 * math.sin(b), 1.395), 0.034, 4) for b in around(7)]
    s += [limb(soft([p(0.215, 0, 1.010), p(0.345, 0.03, 0.830), p(0.330, 0.21, 0.740)], 4), 0.125, 0.3, 10), ball(p(0.330, 0.235, 0.735), (0.056,) * 3, 1), limb(soft([p(-0.215, 0, 1.010), p(-0.350, -0.01, 0.850), p(-0.300, 0.10, 0.690)], 4), 0.125, 0.3, 10), ball(p(-0.290, 0.120, 0.665), (0.056,) * 3, 1)]
    s += [M.strut(p(0.330, 0.240, 0.14), p(0.330, 0.240, 1.300), 0.034, sides=7)]
    blade = [(0.030, 0.10), (0.085, 0.075), (0.185, 0.165), (0.215, 0.0), (0.185, -0.165), (0.085, -0.075), (0.030, -0.10)]
    s += [flat([(e * x, h) for x, h in blade], 0.024) + p(0.330, 0.240, 1.150) for e in SIDES] + [cone(p(0.330, 0.240, 1.29), p(0.330, 0.240, 1.385), 0.026, 5)]
    s += [M.tube(soft([p(0, -0.10, 0.60), p(0.05, -0.23, 0.55), p(0.02, -0.30, 0.36)], 3), 0.022, sides=6), ball(p(0.018, -0.302, 0.330), (0.030, 0.030, 0.045), 1), ring(0.95, 0.013, z, 60)]
    s += [M.tube(soft([p(-0.29, 0.13, 0.66), p(-0.32, 0.16, 0.40), p(-0.24, 0.21, 0.02), p(-0.10, 0.235, 0.012), p(0.04, 0.22, 0.012)], 4), 0.009), ball(p(-0.285, 0.165, 0.665), (0.052,) * 3, 1), *(M.place(ring(0.053, 0.007, 0, 12), lean(30 * j, 50 * j), p(-0.285, 0.165, 0.665)) for j in range(4))]                        # somebody left him their string
    hero = M.join(walker(None, 1.3), lathe([(0.030, 0.275), (0.036, 0.340), (0.010, 0.370)], 8), *(ball((0, y, 0.385 - 6 * y * y), (0.010, 0.020, 0.026), 0) for y in (-0.045, -0.02, 0.005, 0.03)), M.place(lathe([(0.062, 0), (0.030, 0.020)], 12), AHEAD, (-0.045, 0.055, 0.205)), M.strut((0.055, 0.04, 0.02), (0.055, 0.04, 0.44), 0.011))
    column = M.join(box((-0.052, -0.052, 0), (0.052, 0.052, 0.025)), lathe([(0.038, 0.025), (0.034, 0.24)], 9), box((-0.050, -0.050, 0.24), (0.050, 0.050, 0.268))); stump = M.join(box((-0.052, -0.052, 0), (0.052, 0.052, 0.025)), lathe([(0.038, 0.025), (0.036, 0.12), (0.010, 0.145)], 9))
    pot = M.join(lathe([(0.024, 0), (0.056, 0.09), (0.050, 0.140), (0.020, 0.165), (0.032, 0.205)], 11), *(M.tube([(e * 0.018, 0, 0.190), (e * 0.062, 0, 0.180), (e * 0.052, 0, 0.125)], 0.010) for e in SIDES))
    return still(*s), [troop(lambda k: (hero, column, pot, stump)[k % 4] * 1.15, 16, 0.95, z, 1.0, 6)]


def mowing():
    """It is half past seven on a Sunday morning and he is very nearly at your window."""
    z = -0.62; p = at(z); s = []
    s += [lathe([(0.84, -0.07), (0.86, -0.04), (0.84, 0.0)], 44) + p(0, 0, 0)]
    for i, x in enumerate(np.linspace(-0.70, 0.70, 8)):                 # stripes, the last of them not done yet
        w = math.sqrt(0.80 ** 2 - x * x); s += [M.strut(p(x, -w, 0.006), p(x, w if x < 0.05 else (0.13 if x < 0.25 else -w + 0.02), 0.006), 0.090, 0.024, up=(0, 0, 1.0))]
    s += [cone(p(x + 0.03 * math.sin(9 * x + 5 * y), y, 0), p(x + 0.05 * math.sin(7 * y), y + 0.02, 0.105 + 0.03 * math.sin(31 * x + 17 * y)), 0.022, 3) for x in np.linspace(0.27, 0.77, 7) for y in np.linspace(-0.62, 0.68, 14) if x * x + y * y < 0.66 ** 1.0]
    q = lambda x, y, h: p(x + 0.10, y, h)
    s += [body([(0.22, 0.120, 0.050, 0.130), (0.30, 0.150, 0.085, 0.150), (0.46, 0.145, 0.095, 0.155), (0.56, 0.090, 0.060, 0.140)], 12) + q(0, 0, 0), M.place(lathe([(0.050, -0.18), (0.050, 0.18)], 12), ROUND, q(0, 0.60, 0.060)), *(M.place(lathe([(0.105, -0.022), (0.105, 0.022)], 16), ROUND, q(e * 0.185, 0.30, 0.108)) for e in SIDES), *(M.place(ring(0.070, 0.012, 0, 14, 0.052), ROUND, q(e * 0.185, 0.30, 0.108)) for e in SIDES)]
    s += [lathe([(0.070, 0.235), (0.075, 0.300), (0.045, 0.325)], 12) + q(0, 0.40, 0), M.strut(q(0.09, 0.42, 0.27), q(0.15, 0.42, 0.27), 0.030, sides=6), *(ball(q(0.19 + 0.05 * j, 0.43 + 0.02 * j, 0.29 + 0.045 * j), (0.022 + 0.010 * j,) * 3, 1) for j in range(4))]
    s += [outward(M.skin([np.array([q(-w, y0, h), q(w, y0, h), q(w, y1, h), q(-w, y1, h)]) for w, y0, y1, h in ((0.105, 0.63, 0.74, 0.050), (0.135, 0.60, 0.79, 0.210))])), *(cone(q(0.03 * i - 0.09, 0.69 + 0.03 * (i % 2), 0.20), q(0.035 * i - 0.10, 0.69 + 0.05 * (i % 2), 0.275), 0.018, 3) for i in range(7))]
    s += [M.tube(soft([q(e * 0.105, 0.28, 0.17), q(e * 0.105, 0.05, 0.42), q(e * 0.100, -0.06, 0.560)], 3), 0.022, sides=6) for e in SIDES] + [M.strut(q(-0.125, -0.06, 0.565), q(0.125, -0.06, 0.565), 0.030, sides=7)]
    m = lambda x, y, h: q(x, y - 0.30, h)                                 # and him, in shorts
    s += [limb([m(0.070, 0.0, 0.47), m(0.080, 0.10, 0.27), m(0.080, 0.06, 0.05)], 0.070, 0.2, 8), limb([m(-0.070, 0.0, 0.47), m(-0.080, -0.04, 0.26), m(-0.085, -0.16, 0.08)], 0.070, 0.2, 8), boot(1, 0.08, 0.04, m, 0.95), M.place(boot(1, 0, 0, lambda *v: np.array(v, float), 0.95), lean(-24, 0), m(-0.085, -0.17, 0.045)), *(M.tube([m(e * 0.062, 0.0, 0.52), m(e * 0.078, 0.035 * e, 0.34)], 0.135, sides=9, taper=lambda t: 1.0 + 0.1 * t) for e in SIDES)]
    s += [ring(0.043, 0.012, h, 9, 0.016) + m(e * 0.081, 0.055 if e > 0 else -0.125, 0) for e, h in ((1, 0.150), (1, 0.185), (-1, 0.150))]
    s += [lathe([(0.130, 0.46), (0.150, 0.54), (0.150, 0.62), (0.145, 0.74), (0.120, 0.800), (0.045, 0.835)], 15) * np.array([1.0, 0.86, 1.0]) @ lean(-6, 0).T + m(0, 0.03, 0), ball(m(0, 0.115, 0.585), (0.105, 0.075, 0.095), 1), head(m(0, 0.100, 0.920), 0.080), lathe([(0.175, 0.955), (0.180, 0.968), (0.092, 0.980), (0.080, 1.045), (0.050, 1.060)], 18) + m(0, 0.095, 0), M.tube([m(-0.045, 0.180, 0.890), m(0, 0.190, 0.880), m(0.045, 0.180, 0.890)], 0.022, sides=5)]
    s += [limb(soft([m(e * 0.145, 0.03, 0.735), m(e * 0.190, 0.09, 0.590), m(e * 0.110, 0.235, 0.575)], 3), 0.064, 0.2, 8) for e in SIDES] + [ball(m(e * 0.105, 0.245, 0.575), (0.034,) * 3, 1) for e in SIDES]
    s += [ring(0.93, 0.012, z - 0.03, 60)]
    house = M.join(box((-0.095, -0.065, 0), (0.095, 0.065, 0.130)), flat([(-0.120, 0.125), (0.120, 0.125), (0.0, 0.225)], 0.155), box((0.040, -0.02, 0.15), (0.070, 0.02, 0.250)), box((-0.018, 0.060, 0), (0.018, 0.072, 0.070)), *(box((e * 0.060 - 0.018, 0.060, 0.070), (e * 0.060 + 0.018, 0.072, 0.105)) for e in SIDES))
    hedge = M.join(*(ball((0.055 * j, 0, 0.055), (0.045, 0.045, 0.058), 1) for j in (-1, 0, 1))); fence = M.join(*(outward(M.skin([np.array([(x - 0.013, y, 0), (x + 0.013, y, 0), (x + 0.013, y, 0.095), (x, y, 0.118), (x - 0.013, y, 0.095)]) for y in (0.006, -0.006)])) for x in np.linspace(-0.09, 0.09, 6)), *(M.strut((-0.11, -0.008, h), (0.11, -0.008, h), 0.012) for h in (0.035, 0.075)))
    neighbour = M.join(walker(None, 1.2), *(M.tube([(e * 0.035, 0, 0.255), (e * 0.085, 0.01, 0.275), (e * 0.040, 0.01, 0.340)], 0.015) for e in SIDES), *(ball((e * 0.040, 0, 0.325), (0.018,) * 3, 0) for e in SIDES))
    return still(*s), [troop(lambda k: yaw((house, fence, neighbour, hedge)[k % 4] * 1.12, math.pi / 2), 16, 0.93, z - 0.03, 1.0, 5)]


WORKING_CURTAINCALLS = {k: within(f) for k, f in {"Henlegs": henlegs, "Liontamer": liontamer, "Knifewheel": knifewheel, "Beekeeper": beekeeper, "Milkmaid": milkmaid, "Yeti": yeti, "Dirigible": airship, "Samovar": samovar, "Vampire": vampire, "Griffin": griffin, "Minotaur": minotaur, "Mowing": mowing}.items()}
