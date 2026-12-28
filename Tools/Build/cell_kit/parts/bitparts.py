"""TWELVE MORE NUCLEI made as those in walkons.py are: a dancer with castanets, a coach with an hour to go, the world on its elephants on its turtle, a
pelican with the post, a tyrant and a jumper, a dog that goes all the way round, a very big pizza, somebody who has finished with their peas, a lady it is
better not to look at, a dragon asleep on its savings, two on a saw and somebody who does not mind the rain."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .celebrities import TAU, limb, soft, star
from .creatures import body
from .curtaincalls import around
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import mouse, seated
from .oddities import AHEAD, ROUND
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .standins import cloud, hand, trunk
from .sundries import flat
from .toybox import box
from .walkons import arms, cat, legs
from .working import outward


def shoe(p, size=1.0):
    return ball(np.array(p, float) + np.array([0, 0.028 * size, 0.026 * size]), (0.034 * size, 0.062 * size, 0.028 * size), 1)


def castanets():
    """The floor has been told. The floor is thinking about it."""
    z = -0.86; p = at(z); s = []
    # the skirt: five flounces, each with its own waves, swung round to one side
    for j, (h, r, w) in enumerate(((0.05, 0.50, 0.050), (0.17, 0.43, 0.046), (0.29, 0.35, 0.040), (0.41, 0.270, 0.032), (0.52, 0.195, 0.022))):
        n = 44; c = lambda k, f: p(0.10 * (0.6 - h) * k, -0.10 * (0.6 - h), 0)
        lo = [c(1, 0) + np.array([(r + w * math.cos(9 * t + j)) * math.cos(t), (r + w * math.cos(9 * t + j)) * math.sin(t), h + 0.030 * math.sin(9 * t + j)]) for t in around(n)]
        hi = [c(1, 0) + np.array([r * 0.66 * math.cos(t), r * 0.66 * math.sin(t), h + 0.155]) for t in around(n)]
        li = [q * 1.0 + np.array([-0.022 * math.cos(t), -0.022 * math.sin(t), 0.012]) for q, t in zip(lo, around(n))]
        s += [M.skin([np.array(li), np.array(lo), np.array(hi)])]
        s += [M.tube(lo, 0.026, 0.020, up=(0, 0, 1.0), closed=True)]
    s += [trunk(p(0, 0, 0.62), p(0, -0.05, 1.03), 0.200, 0.135, 0.36, 13), head(p(-0.01, -0.030, 1.125), 0.068, (0.35, 1.0, 0.25)), ball(p(-0.02, -0.090, 1.150), (0.050,) * 3, 1), ball(p(-0.01, -0.050, 1.155), (0.070, 0.064, 0.062), 2)]
    s += [M.slab(np.array([(-0.055, 0), (0.055, 0), (0.080, 0.115), (0.040, 0.135), (0, 0.142), (-0.040, 0.135), (-0.080, 0.115)]), 0.014) + p(-0.02, -0.105, 1.175)] + [M.tube([p(0.055 + 0.022 * math.cos(t), -0.035 + 0.012 * math.cos(t), 1.190 + 0.022 * math.sin(t)) for t in around(7)], 0.024, up=(0, 1.0, 0), closed=True)]
    up, side = p(0.17, -0.02, 1.46), p(-0.36, 0.06, 0.86)
    s += [limb(soft([p(0.085, -0.04, 0.98), p(0.240, -0.03, 1.18), up], 4), 0.050, 0.3, 8), limb(soft([p(-0.085, -0.04, 0.98), p(-0.260, -0.06, 1.03), side], 4), 0.050, 0.3, 8), hand(up, 0.028), hand(side, 0.028)]
    for c, a in ((up, 25), (side, -60)): s += [M.place(M.join(*(lathe([(0.012, 0), (0.046, 0.012), (0.040, 0.030), (0.010, 0.036)], 11) if e > 0 else outward(lathe([(0.012, 0), (0.046, 0.012), (0.040, 0.030), (0.010, 0.036)], 11) * np.array([1, 1, -1.0])) for e in SIDES)), lean(a, 40), c + np.array([0.0, 0.040, 0.030]))]
    s += [M.tube([p(0.13 * math.cos(t), 0.095 * math.sin(t) - 0.02, 0.90 + 0.05 * math.sin(2 * t)) for t in around(24)], 0.070, 0.016, up=(0, 0, 1.0), closed=True)] + [M.strut(p(-0.13 + 0.03 * i, 0.075, 0.88), p(-0.14 + 0.03 * i, 0.105, 0.77), 0.008) for i in range(9)]
    s += [lathe([(0.62, 0), (0.60, 0.022), (0.02, 0.024)], 30) + p(0, 0, -0.02), ring(0.94, 0.013, z, 60)]
    guitar = M.join(M.place(body([(-0.11, 0.045, 0.026, 0), (-0.05, 0.080, 0.028, 0), (0.01, 0.050, 0.028, 0), (0.06, 0.062, 0.028, 0), (0.10, 0.030, 0.024, 0)], 11), lean(66, 0), (0, 0, 0.12)), M.strut((0, 0.045, 0.20), (0, 0.125, 0.38), 0.022), box((-0.020, 0.112, 0.37), (0.020, 0.142, 0.42)))
    player = M.join(seated("hat", 1.15) + np.array([0, 0, 0.10]), box((-0.055, -0.055, 0), (0.055, 0.045, 0.10)), M.place(body([(-0.07, 0.022, 0.018, 0), (-0.03, 0.045, 0.020, 0), (0.02, 0.034, 0.018, 0), (0.05, 0.018, 0.014, 0)], 8), np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]), (0.0, 0.075, 0.175)), M.strut((0.04, 0.075, 0.18), (0.15, 0.080, 0.22), 0.012))
    rose = M.join(M.tube([(0, 0, 0), (0.012, 0, 0.09), (0, 0, 0.19)], 0.015), ball((0, 0, 0.215), (0.045, 0.045, 0.042), 1), *(M.tube([(0, 0, h), (0.065 * d, 0.01, h + 0.035)], 0.028, 0.008, up=(0, 1.0, 0)) for h, d in ((0.06, 1), (0.10, -1))))
    fan = M.join(*(M.slab(np.array([(-0.006, 0.02), (0.006, 0.02), (0.022, 0.19), (0, 0.20), (-0.022, 0.19)]), 0.010) @ lean(0, a).T + np.array([0, 0.004 * (i % 2), 0.02]) for i, a in enumerate(np.linspace(-66, 66, 9))))
    return still(*s), [troop(lambda k: (guitar, rose, player, fan)[k % 4] * 1.12, 16, 0.92, z, 1.0, 6)]


def midnightcoach():
    """Eleven fifty-four. The mice would like to get going, and so would the lizard."""
    z = -0.74; p = at(z); s = []; c = p(-0.02, 0, 0.62)
    # a pumpkin, in ribs, with a door, two windows and a stalk that has grown into a crown of curls
    for t in around(10): s += [ball(c + np.array([0.150 * math.cos(t), 0.150 * math.sin(t), 0]), (0.190, 0.190, 0.290), 2)]
    s += [M.tube(soft([c + np.array([0, 0, 0.25]), c + np.array([0.02, 0, 0.36]), c + np.array([0.09, 0, 0.42])], 4), 0.070, sides=7, taper=lambda t: 1.2 - 0.6 * t)] + [M.tube(soft([c + np.array([0.02 * math.cos(t), 0.02 * math.sin(t), 0.30]), c + np.array([0.17 * math.cos(t), 0.17 * math.sin(t), 0.39]), c + np.array([0.27 * math.cos(t), 0.27 * math.sin(t), 0.32]), c + np.array([0.22 * math.cos(t), 0.22 * math.sin(t), 0.25])], 4), 0.026, sides=5, taper=lambda q: 1.1 - 0.6 * q) for t in around(5, 0.3)]
    for e in SIDES:
        f = c[1] + e * 0.345; q = lambda x, h, d=0.0: np.array([c[0] + x, f + e * d, c[2] + h])
        s += [M.tube([q(0.105 * math.cos(t), 0.02 + 0.155 * math.sin(t)) for t in around(18)], 0.026, 0.030, up=(0, 1.0, 0), closed=True), box(q(-0.092, -0.11, -0.012) if e > 0 else q(-0.092, -0.11, 0.004), q(0.092, 0.13, 0.004) if e > 0 else q(0.092, 0.13, -0.012)), M.strut(q(-0.10, 0.02, 0.012), q(0.10, 0.02, 0.012), 0.016), M.strut(q(0, 0.03, 0.012), q(0, 0.17, 0.012), 0.012), ball(q(0.070, -0.03, 0.020), (0.014,) * 3, 0)]
        s += [box(p(-0.10, e * 0.30 - 0.05, 0.24), p(0.07, e * 0.30 + 0.05, 0.262)), M.strut(p(-0.02, e * 0.30, 0.25), p(-0.02, e * 0.20, 0.38), 0.022)]
    # four wheels with vines for spokes, a frame, a box for the driver
    for x, r in ((-0.40, 0.235), (0.42, 0.180)):
        for e in SIDES:
            w = p(x, e * 0.30, r); s += [M.tube([w + np.array([r * math.cos(t), 0, r * math.sin(t)]) for t in around(24)], 0.034, 0.030, up=(0, 1.0, 0), closed=True), ball(w, (0.038, 0.030, 0.038), 1)]
            s += [M.tube(soft([w, w + np.array([0.55 * r * math.cos(t), 0, 0.55 * r * math.sin(t)]), w + np.array([0.98 * r * math.cos(t + 0.35), 0, 0.98 * r * math.sin(t + 0.35)])], 3), 0.017) for t in around(8)]
        s += [M.strut(p(x, -0.30, r), p(x, 0.30, r), 0.028)]
    s += [M.tube(soft([p(-0.40, e * 0.14, 0.24), p(-0.44, e * 0.14, 0.42), p(-0.25, e * 0.14, 0.38), p(0.02, e * 0.14, 0.33), p(0.30, e * 0.14, 0.38), p(0.42, e * 0.14, 0.20)], 4), 0.034, sides=6) for e in SIDES]
    s += [box(p(0.35, -0.13, 0.46), p(0.50, 0.13, 0.50)), M.strut(p(0.42, 0, 0.20), p(0.43, 0, 0.47), 0.034)] + [box(p(0.50, -0.12, 0.31), p(0.60, 0.12, 0.33)), M.strut(p(0.47, 0, 0.47), p(0.56, 0, 0.32), 0.030)]
    # the driver, who is a lizard in a hat, and his whip
    d = lambda x, y, h: p(0.43 + y, -x, h)
    s += [trunk(d(0, 0, 0.49), d(0, -0.01, 0.76), 0.115, 0.090, 0.2, 9), M.tube([d(0, -0.03, 0.80), d(0, 0.04, 0.82), d(0, 0.12, 0.80), d(0, 0.17, 0.79)], 0.085, 0.066, up=(0, 0, 1.0), sides=8, taper=lambda t: 1.1 - 0.6 * t), M.tube(soft([d(0, -0.03, 0.52), d(0, -0.12, 0.47), d(0.02, -0.19, 0.38), d(0.05, -0.21, 0.28)], 3), 0.050, sides=6, taper=lambda t: 1.0 - 0.8 * t), lathe([(0.075, 0), (0.075, 0.010), (0.046, 0.012), (0.050, 0.100), (0.006, 0.100)], 12) + d(0, 0.0, 0.850)] + [ball(d(e * 0.030, 0.050, 0.855), (0.017,) * 3, 1) for e in SIDES]
    s += legs(d, 0.044, ((0.035, 0, 0.51), (0.05, 0.10, 0.50), (0.05, 0.12, 0.35)), ((-0.035, 0, 0.51), (-0.05, 0.10, 0.50), (-0.05, 0.12, 0.35))) + arms(d, 0.032, ((0.055, 0, 0.72), (0.10, 0.06, 0.62), (0.04, 0.15, 0.64)), ((-0.055, 0, 0.72), (-0.12, 0.02, 0.72), (-0.12, 0.08, 0.86))) + [M.tube(soft([d(-0.12, 0.08, 0.86), d(-0.10, 0.20, 1.10), d(-0.02, 0.42, 1.16), d(0.04, 0.50, 1.02)], 5), 0.011)]
    # a clock behind it, that is not helping
    k = p(-0.74, 0, 0); s += [box(k + np.array([-0.07, -0.09, 0]), k + np.array([0.07, 0.09, 0.72])), box(k + np.array([-0.09, -0.12, 0]), k + np.array([0.09, 0.12, 0.05])), M.place(lathe([(0.145, -0.075), (0.150, 0.075)], 20), ROUND, k + np.array([0, 0, 0.80])), M.strut(k + np.array([0.088, 0, 0.80]), k + np.array([0.088, 0.018, 0.92]), 0.014), M.strut(k + np.array([0.088, 0, 0.80]), k + np.array([0.088, 0.036, 0.885]), 0.020), cone(k + np.array([0, 0, 0.93]), k + np.array([0, 0, 1.08]), 0.075, 7), M.place(lathe([(0.145, -0.004), (0.145, 0.004)], 1 + 11), ROUND, k + np.array([0, 0, 0.80]))]
    s += [ring(0.94, 0.013, z, 60)]
    m = mouse(); run = M.join(m * 1.0, M.tube(soft([(0, -0.02, 0.10), (0, 0.0, 0.14), (0, 0.03, 0.10)], 3), 0.012)); slipper = M.join(M.tube(soft([(0, -0.10, 0.115), (0, -0.05, 0.085), (0, 0.04, 0.030), (0, 0.12, 0.022)], 4), 0.066, 0.026, up=(1.0, 0, 0), sides=6, taper=lambda t: 0.8 + 0.5 * t - 0.75 * t ** 4), M.strut((0, -0.09, 0.10), (0, -0.095, 0), 0.016), M.tube([(0.030 * math.cos(t), 0.095 + 0.020 * math.sin(t), 0.045) for t in around(8)], 0.012, up=(0, 0, 1.0), closed=True))
    gourd = M.join(*(ball((0.045 * math.cos(t), 0.045 * math.sin(t), 0.060), (0.055, 0.055, 0.062), 1) for t in around(6)), M.strut((0, 0, 0.11), (0.02, 0, 0.165), 0.018))
    return still(*s), [troop(lambda k: (run, run, slipper * 1.4, run, run, gourd * 1.25)[k % 6] * 1.15, 18, 0.93, z, 1.0, 9)]


def worldturtle():
    """You are very clever, young man. It is turtles all the way down, but this is the one who does the work."""
    z = -0.62; p = at(z); s = []
    # the turtle, swimming
    s += [ball(p(0, 0, 0.30), (0.50, 0.60, 0.215), 3), lathe([(0.10, 0), (0.44, 0.02), (0.47, 0.06), (0.30, 0.07)], 24) * np.array([1.08, 1.30, 1]) + p(0, 0, 0.20)]
    for i in range(3):
        for j, t in enumerate(around((1, 6, 11)[i], 0.26)):
            r = (0, 0.24, 0.42)[i]; h = 0.30 + 0.222 * math.sqrt(max(0.05, 1 - (r / 0.50) ** 2)); s += [M.place(lathe([(0.100 - 0.012 * i, -0.02), (0.085 - 0.012 * i, 0.022), (0.030, 0.034)], 6), lean(-55 * r / 0.5 * math.sin(t), 62 * r / 0.5 * math.cos(t)), p(r * math.cos(t), 1.2 * r * math.sin(t), h - 0.006))]
    s += [M.tube(soft([p(0, 0.50, 0.28), p(0, 0.66, 0.34), p(0, 0.78, 0.42)], 4), 0.165, 0.140, sides=10, taper=lambda t: 1.1 - 0.2 * t), ball(p(0, 0.850, 0.450), (0.105, 0.140, 0.092), 2), cone(p(0, 0.955, 0.440), p(0, 1.015, 0.405), 0.045, 6)] + [ball(p(e * 0.078, 0.895, 0.490), (0.026,) * 3, 1) for e in SIDES] + [M.tube(soft([p(e * 0.09, 0.90, 0.415), p(e * 0.05, 0.965, 0.410), p(0, 0.985, 0.412)], 3), 0.010) for e in SIDES]
    s += [M.tube(soft([p(e * 0.36, 0.34, 0.24), p(e * 0.62, 0.42, 0.20), p(e * 0.86, 0.20, 0.10 + 0.10 * (e > 0))], 5), 0.200, 0.050, up=(0.3 * e, 0, 1.0), sides=7, taper=lambda t: 0.75 + 0.9 * t * (1 - t) - 0.40 * t ** 2) for e in SIDES] + [M.tube(soft([p(e * 0.30, -0.44, 0.22), p(e * 0.44, -0.62, 0.18), p(e * 0.46, -0.76, 0.14)], 4), 0.150, 0.044, up=(0, 0, 1.0), sides=7, taper=lambda t: 0.9 - 0.3 * t) for e in SIDES] + [cone(p(0, -0.58, 0.24), p(0, -0.75, 0.20), 0.040, 6)]
    # four elephants looking outwards
    el = M.join(body([(-0.15, 0.040, 0.050, 0.150), (-0.09, 0.082, 0.085, 0.160), (0.02, 0.085, 0.090, 0.165), (0.09, 0.062, 0.070, 0.175)], 10), ball((0, 0.130, 0.195), (0.058, 0.062, 0.062), 1), M.tube(soft([(0, 0.175, 0.185), (0, 0.225, 0.130), (0, 0.225, 0.060), (0, 0.265, 0.030)], 3), 0.044, sides=6, taper=lambda t: 1.1 - 0.5 * t), *(M.strut((e * 0.050, y, 0.13), (e * 0.052, y, 0), 0.056, sides=7) for e in SIDES for y in (-0.095, 0.055)), *(M.place(lathe([(0.066, -0.006), (0.060, 0.008)], 9), ROUND @ lean(0, 0), (e * 0.066, 0.100, 0.190)) for e in SIDES), *(M.tube(soft([(e * 0.028, 0.170, 0.160), (e * 0.036, 0.215, 0.140), (e * 0.034, 0.245, 0.170)], 3), 0.014, taper=lambda t: 1.0 - 0.7 * t) for e in SIDES))
    s += [yaw(el * 1.05, a, p(0.15 * -math.sin(a), 0.15 * math.cos(a), 0.500)) for a in (0.785, 2.356, 3.927, 5.498)]
    # the world: a dish with the sea going over the edge, land, a mountain, a town, and the weather
    w = 0.80; s += [lathe([(0.10, 0), (0.44, 0.045), (0.46, 0.070), (0.42, 0.082), (0.02, 0.082)], 32) + p(0, 0, w)] + [M.tube([p(r * math.cos(t), r * math.sin(t), w + 0.088 + 0.006 * math.sin(9 * t)) for t in around(36)], 0.016, 0.010, up=(0, 0, 1.0), closed=True) for r in (0.40, 0.33)]
    s += [M.tube([p(0.455 * math.cos(t), 0.455 * math.sin(t), w + 0.065), p(0.490 * math.cos(t), 0.490 * math.sin(t), w + 0.02), p(0.500 * math.cos(t), 0.500 * math.sin(t), w - 0.07 - 0.05 * (i % 3))], 0.034, 0.010, up=(-math.sin(t), math.cos(t), 0), taper=lambda q: 1.0 - 0.4 * q) for i, t in enumerate(around(34))]
    s += [ball(p(x, y, w + 0.085), (a, b, 0.030), 1) for x, y, a, b in ((-0.05, 0.02, 0.22, 0.17), (0.17, -0.14, 0.12, 0.10), (-0.20, -0.17, 0.09, 0.07), (0.12, 0.22, 0.09, 0.06))] + [cone(p(x, y, w + 0.09), p(x, y, w + 0.09 + h), r, 7) for x, y, h, r in ((-0.06, 0.03, 0.300, 0.085), (0.02, 0.07, 0.190, 0.065), (-0.13, -0.02, 0.170, 0.060))] + [box(p(x, y, w + 0.10), p(x + 0.026, y + 0.026, w + 0.10 + h)) for x, y, h in ((0.13, -0.16, 0.06), (0.17, -0.17, 0.09), (0.20, -0.12, 0.05), (0.16, -0.12, 0.07))] + [cone(p(x, y, w + 0.10), p(x, y, w + 0.17), 0.022, 5) for x, y in ((0.09, 0.0), (0.12, 0.03), (0.07, -0.04), (-0.20, -0.17), (-0.17, -0.19), (0.12, 0.22))]
    s += [cloud(0.62) + p(-0.22, 0.12, w + 0.33), cloud(0.50) + p(0.20, 0.05, w + 0.29)]
    st = M.join(M.slab(np.array(star(0.080)), 0.024)); far = M.join(ball((0, 0, 0), (0.050,) * 3, 1), M.place(ring(0.085, 0.022, 0, 16, h=0.006), lean(24, 12))); moon = ball((0, 0, 0), (0.060,) * 3, 1)
    return still(*s), [troop(lambda k: (st, st * 0.6, far, st * 0.8, moon, st * 0.6)[k % 6], 18, 0.86, 0.30, 1.0, 7, lean(16, 8))]


def pelicanpost():
    """It all gets there. It is all a bit fishy."""
    z = -0.84; p = at(z); s = []
    s += [M.strut(p(0, -0.02, -0.02), p(0, -0.02, 0.34), 0.170, sides=11), lathe([(0.105, 0), (0.105, 0.03), (0.01, 0.04)], 12) + p(0, -0.02, 0.33)] + [M.tube([p(0.088 * math.cos(t), 0.088 * math.sin(t) - 0.02, h) for t in around(14)], 0.022, up=(0, 0, 1.0), closed=True) for h in (0.10, 0.135, 0.17)]
    s += [M.place(body([(-0.40, 0.030, 0.020, -0.02), (-0.28, 0.120, 0.095, 0.0), (-0.10, 0.205, 0.180, 0.01), (0.08, 0.195, 0.185, 0.02), (0.20, 0.110, 0.120, 0.05)], 14), lean(20, 0), p(0, -0.04, 0.66))]
    s += [M.tube(soft([p(0, 0.13, 0.76), p(0, 0.225, 0.88), p(0, 0.165, 1.03), p(0, 0.130, 1.16), p(0, 0.215, 1.265)], 5), 0.150, 0.150, sides=10, taper=lambda t: 1.10 - 0.42 * t), ball(p(0, 0.245, 1.275), (0.074, 0.095, 0.074), 2)] + [ball(p(e * 0.062, 0.275, 1.300), (0.019,) * 3, 1) for e in SIDES] + [M.tube(soft([p(0.012 * j, 0.175, 1.33), p(0.02 * j, 0.09, 1.38 - 0.02 * abs(j)), p(0.03 * j, 0.02, 1.35 - 0.03 * abs(j))], 3), 0.016, taper=lambda t: 1.0 - 0.7 * t) for j in (-1, 0, 1)]
    s += [M.tube([p(0, 0.31, 1.285), p(0, 0.55, 1.225), p(0, 0.80, 1.160), p(0, 0.845, 1.120)], 0.105, 0.036, up=(1.0, 0, 0), sides=7, taper=lambda t: 1.0 - 0.45 * t)]
    # the pouch, open, full of letters
    s += [M.tube(soft([p(0, 0.27, 1.190), p(0, 0.40, 1.040), p(0, 0.60, 0.985), p(0, 0.775, 1.080)], 4), 0.175, 0.170, up=(1.0, 0, 0), sides=11, taper=lambda t: 0.55 + 2.0 * t * (1 - t) - 0.25 * t)]
    letter = lambda k: M.join(box((-0.070, -0.006, -0.045), (0.070, 0.006, 0.045)), *(M.strut((-0.070, e * 0.009, 0.045), (0, e * 0.009, -0.005), 0.007) for e in SIDES), *(M.strut((0.070, e * 0.009, 0.045), (0, e * 0.009, -0.005), 0.007) for e in SIDES)) * k
    s += [M.place(letter(1.1), lean(12 * j, 25 * j) @ np.array([[0.2, -0.98, 0], [0.98, 0.2, 0], [0, 0, 1.0]]), p(0.030 * j, 0.45 + 0.09 * j, 1.150 + 0.012 * abs(j))) for j in (-1, 0, 1)]
    s += [M.place(ball((0, 0, 0), (0.075, 0.260, 0.150), 2), lean(16, 0), p(e * 0.190, -0.10, 0.69)) for e in SIDES] + [M.tube(soft([p(e * 0.215, 0.02 - 0.06 * j, 0.72 - 0.035 * j), p(e * 0.225, -0.22 - 0.05 * j, 0.60 - 0.030 * j), p(e * 0.140, -0.42 - 0.03 * j, 0.52 - 0.020 * j)], 4), 0.052, 0.018, up=(e, 0, 0.3), taper=lambda t: 1.0 - 0.4 * t) for e in SIDES for j in range(4)]
    s += [M.strut(p(e * 0.055, -0.02, 0.50), p(e * 0.055, 0.0, 0.385), 0.040, sides=6) for e in SIDES] + [M.tube([p(e * 0.055, 0.0, 0.390), p(e * 0.055 + 0.05 * j, 0.115, 0.375)], 0.050, 0.014, up=(0, 0, 1.0), taper=lambda t: 0.6 + 0.6 * t) for e in SIDES for j in (-0.6, 0, 0.6)]
    # a cap and a satchel
    s += [M.place(M.join(lathe([(0.068, 0), (0.072, 0.040), (0.088, 0.055), (0.080, 0.075), (0.006, 0.082)], 13), M.tube([(0.055, 0.050, 0.004), (0, 0.115, -0.010), (-0.055, 0.050, 0.004)], 0.040, 0.010, up=(0, 0, 1.0))), lean(-10, 0), p(0, 0.240, 1.340))]
    s += [M.tube(soft([p(-0.16, 0.10, 0.86), p(0.02, 0.215, 0.82), p(0.200, 0.12, 0.62), p(0.255, -0.04, 0.50)], 4), 0.034, 0.014, up=(0, 0.7, 0.7)), box(p(0.230, -0.17, 0.34), p(0.315, 0.10, 0.53)), box(p(0.315, -0.17, 0.44), p(0.330, 0.10, 0.535)), ball(p(0.335, -0.035, 0.455), (0.012, 0.022, 0.022), 0)] + [ring(0.94, 0.013, z, 60)]
    s += [M.tube([p(r * math.cos(b), r * math.sin(b), 0.010 + 0.014 * math.sin(7 * b + 9 * r)) for b in around(40)], 0.026, 0.014, up=(0, 0, 1.0), closed=True) for r in (0.30, 0.50, 0.70)]
    pillar = M.join(lathe([(0.056, 0), (0.056, 0.03), (0.048, 0.035), (0.048, 0.20), (0.062, 0.21), (0.056, 0.235), (0.006, 0.255)], 11), box((-0.028, 0.040, 0.165), (0.028, 0.056, 0.180)))
    parcel = M.join(box((-0.075, -0.055, 0), (0.075, 0.055, 0.105)), M.tube([(0, -0.058, 0), (0, -0.058, 0.108), (0, 0.058, 0.108), (0, 0.058, 0)], 0.014), M.strut((-0.078, 0, 0.108), (0.078, 0, 0.108), 0.014), *(M.tube(soft([(0, 0, 0.11), (e * 0.045, 0, 0.150), (e * 0.040, 0, 0.115), (0, 0, 0.11)], 3), 0.010) for e in SIDES))
    boat = M.join(M.tube([(0, -0.15, 0.04), (0, 0, 0.03), (0, 0.10, 0.04), (0, 0.17, 0.07)], 0.100, 0.070, up=(1.0, 0, 0), sides=6, taper=lambda t: 1.0 - 0.85 * t ** 2), seated("hat", 0.95) + np.array([0, -0.04, 0.05]), M.strut((0.02, 0.04, 0.12), (0.11, 0.06, 0.0), 0.012))
    fly = M.join(M.place(letter(1.15), lean(-14, 8), (0, 0, 0.16)), *(M.tube(soft([(e * 0.07, 0, 0.17), (e * 0.13, -0.01, 0.23), (e * 0.19, -0.04, 0.20)], 3), 0.050, 0.010, up=(0, 1.0, 0), taper=lambda t: 1.0 - 0.6 * t) for e in SIDES))
    return still(*s), [troop(lambda k: (pillar, fly, parcel, boat, fly)[k % 5] * 1.12, 15, 0.92, z, 1.0, -6)]


def shortarms():
    """She has been trying to get into this jumper since the Cretaceous."""
    z = -0.86; p = at(z); s = []
    s += [M.tube(soft([p(0, -0.92, 0.42), p(0, -0.70, 0.40), p(0, -0.42, 0.50), p(0, -0.12, 0.62), p(0, 0.10, 0.80), p(0, 0.20, 1.02), p(0, 0.23, 1.16)], 4), 0.300, 0.330, up=(1.0, 0, 0), sides=14, taper=lambda t: np.interp(t, (0, 0.17, 0.34, 0.52, 0.68, 0.85, 1.0), (0.06, 0.28, 0.62, 1.05, 1.10, 0.72, 0.60)))]
    for e in SIDES:
        f = 0.05 * e
        s += [ball(p(e * 0.150, -0.10 + f, 0.560), (0.095, 0.165, 0.190), 2), limb(soft([p(e * 0.165, -0.06 + f, 0.46), p(e * 0.175, 0.10 + f, 0.34), p(e * 0.175, -0.06 + f, 0.17), p(e * 0.175, 0.02 + f, 0.045)], 4), 0.135, 0.45, 9)] + [M.tube([p(e * 0.175, 0.0 + f, 0.035), p(e * 0.175 + 0.07 * j, 0.16 + f, 0.030), p(e * 0.175 + 0.09 * j, 0.21 + f, 0.012)], 0.062, 0.050, sides=6, taper=lambda t: 1.0 - 0.75 * t ** 2) for j in (-1, 0, 1)]
    # the head, with a great many teeth, looking down at the trouble
    H = lambda x, y, h: p(0, 0.20, 1.24) + lean(-14, 0) @ np.array([x, y, h])
    s += [M.tube([H(0, -0.12, 0.03), H(0, 0.02, 0.06), H(0, 0.18, 0.045), H(0, 0.34, 0.025), H(0, 0.42, 0.015)], 0.200, 0.170, up=(1.0, 0, 0), sides=10, taper=lambda t: np.interp(t, (0, 0.25, 0.6, 0.9, 1), (0.75, 1.08, 0.88, 0.70, 0.40))), M.tube([H(0, -0.08, -0.07), H(0, 0.06, -0.125), H(0, 0.22, -0.145), H(0, 0.36, -0.145)], 0.160, 0.070, up=(1.0, 0, 0), sides=8, taper=lambda t: 1.0 - 0.35 * t)]
    s += [cone(H(e * (0.082 - 0.10 * (y - 0.08) * 0.5), y, -0.020), H(e * (0.082 - 0.10 * (y - 0.08) * 0.5), y + 0.008, -0.072), 0.015, 4) for e in SIDES for y in np.linspace(0.08, 0.37, 7)] + [cone(H(e * (0.066 - 0.05 * (y - 0.08)), y, -0.110), H(e * (0.066 - 0.05 * (y - 0.08)), y, -0.070), 0.012, 4) for e in SIDES for y in np.linspace(0.12, 0.34, 6)] + [ball(H(e * 0.088, 0.060, 0.105), (0.026,) * 3, 1) for e in SIDES] + [M.tube([H(e * 0.060, 0.12, 0.115), H(e * 0.095, 0.05, 0.150), H(e * 0.085, -0.02, 0.135)], 0.030, 0.022) for e in SIDES] + [ball(H(e * 0.030, 0.395, 0.055), (0.012,) * 3, 0) for e in SIDES]
    # the jumper: over one arm and round her neck, and no further
    s += [M.tube([p(0.215 * math.cos(t), 0.215 + 0.03 + 0.200 * math.sin(t), 0.985 + 0.02 * math.sin(3 * t) - 0.08 * math.sin(t)) for t in around(22)], 0.080, 0.110, up=(0, 0, 1.0), closed=True, sides=7), M.tube(soft([p(-0.02, 0.38, 0.95), p(-0.02, 0.44, 0.78), p(-0.01, 0.42, 0.60), p(0.01, 0.44, 0.50)], 4), 0.330, 0.050, up=(0, 1.0, 0), sides=8), M.tube([p(x, 0.455 + 0.01 * math.cos(20 * x), 0.500) for x in np.linspace(-0.16, 0.18, 8)], 0.060, 0.034, up=(0, 1.0, 0))] + [M.tube([p(x, 0.462, h + 0.022 * (i % 2)) for i, x in enumerate(np.linspace(-0.145, 0.125, 9))], 0.022, 0.014, up=(0, 1.0, 0)) for h in (0.60, 0.70, 0.80)]
    s += [limb(soft([p(-0.15, 0.24, 0.80), p(-0.26, 0.34, 0.74), p(-0.25, 0.46, 0.80)], 3), 0.050, 0.3, 7), limb(soft([p(0.15, 0.24, 0.80), p(0.27, 0.34, 0.80), p(0.32, 0.44, 0.92)], 3), 0.050, 0.3, 7), M.tube(soft([p(0.24, 0.31, 0.79), p(0.30, 0.40, 0.88), p(0.37, 0.52, 1.02), p(0.45, 0.55, 0.94)], 4), 0.095, 0.085, sides=8, taper=lambda t: 1.0 - 0.15 * t)] + [cone(p(-0.25 + 0.016 * j, 0.46, 0.80), p(-0.25 + 0.034 * j, 0.50, 0.835), 0.012, 4) for j in (-1, 1)]
    s += [M.slab(np.array([(-0.05, 0), (0.05, 0), (0, 0.085)]), 0.022) @ np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]]) + p(0, y, h) for y, h in ((-0.62, 0.465), (-0.47, 0.560), (-0.30, 0.690), (-0.12, 0.800))]
    s += [ring(0.94, 0.013, z, 60)]
    egg = M.join(ball((0, 0, 0.105), (0.070, 0.070, 0.105), 2), *(ball((0.066 * math.cos(t), 0.066 * math.sin(t), h), (0.018,) * 3, 0) for t, h in ((0.5, 0.10), (1.6, 0.15), (2.9, 0.09), (4.0, 0.14), (5.2, 0.08))))
    fern = M.join(*(M.tube(soft([(0, 0, 0), (0.07 * math.cos(t), 0.07 * math.sin(t), 0.17), (0.16 * math.cos(t), 0.16 * math.sin(t), 0.15)], 3), 0.052, 0.012, up=(0, 0, 1.0), taper=lambda q: 1.0 - 0.75 * q) for t in around(7)))
    little = M.join(M.tube(soft([(0, -0.17, 0.11), (0, -0.07, 0.115), (0, 0.02, 0.145), (0, 0.06, 0.225)], 3), 0.082, 0.082, sides=7, taper=lambda t: np.interp(t, (0, 0.4, 0.7, 1), (0.12, 0.8, 1.0, 0.6))), ball((0, 0.085, 0.240), (0.036, 0.058, 0.036), 1), *(limb([(e * 0.034, 0.01 + 0.03 * e, 0.11), (e * 0.036, 0.04 + 0.03 * e, 0.055), (e * 0.036, 0.01 + 0.05 * e, 0)], 0.036, 0.3, 6) for e in SIDES))
    jumper = flat([(-0.055, 0), (0.055, 0), (0.055, 0.10), (0.115, 0.035), (0.145, 0.065), (0.070, 0.165), (0.028, 0.165), (0, 0.148), (-0.028, 0.165), (-0.070, 0.165), (-0.145, 0.065), (-0.115, 0.035), (-0.055, 0.10)], 0.030)
    return still(*s), [troop(lambda k: (little, egg, fern, jumper, little, fern)[k % 6] * 1.15, 18, 0.93, z, 1.0, 7)]


def allthewayround():
    """He set off after the postman this morning, and has just caught up with somebody he knows."""
    z = -0.52; p = at(z); s = []
    A = np.linspace(0.30, TAU - 0.42, 44); R = 0.56; c = lambda a, h=0.0, r=0.0: p((R + r) * math.cos(a), (R + r) * math.sin(a), 0.42 + 0.035 * math.sin(3 * a) + h)
    s += [M.tube([c(a) for a in A], 0.225, 0.240, up=(0, 0, 1.0), sides=12, taper=lambda t: np.interp(t, (0, 0.05, 0.12, 0.88, 0.95, 1.0), (0.35, 0.82, 1.0, 1.0, 1.05, 0.72)))]
    # five pairs of legs, since somebody has to; the head, turned to see whose tail that is
    for a in (0.62, 1.95, 3.15, 4.35, 5.40):
        for e in SIDES:
            f = a + 0.05 * e; s += [limb([c(f, -0.05, e * 0.075), c(f + 0.02, -0.24, e * 0.095), p((R + e * 0.095) * math.cos(f), (R + e * 0.095) * math.sin(f), 0.03)], 0.088, 0.25, 8), ball(p((R + e * 0.095) * math.cos(f + 0.05), (R + e * 0.095) * math.sin(f + 0.05), 0.028), (0.056, 0.056, 0.030), 1)]
    a = A[-1]; T = np.array([-math.sin(a), math.cos(a), 0]); O = np.array([math.cos(a), math.sin(a), 0]); q = lambda x, y, h: c(a) + O * x + T * y + np.array([0, 0, h])
    s += [M.tube(soft([q(0, -0.06, 0.03), q(0, 0.04, 0.14), q(0, 0.09, 0.25)], 3), 0.165, 0.160, sides=10, taper=lambda t: 1.1 - 0.3 * t), ball(q(0, 0.12, 0.300), (0.098, 0.098, 0.088), 2), M.tube([q(0, 0.15, 0.290), q(0, 0.26, 0.255), q(0, 0.36, 0.235), q(0, 0.385, 0.235)], 0.120, 0.105, sides=9, taper=lambda t: 1.05 - 0.55 * t), ball(q(0, 0.390, 0.255), (0.026,) * 3, 1)] + [ball(q(e * 0.060, 0.190, 0.345), (0.018,) * 3, 1) for e in SIDES] + [M.tube(soft([q(e * 0.075, 0.09, 0.360), q(e * 0.135, 0.07, 0.270), q(e * 0.140, 0.09, 0.140), q(e * 0.120, 0.10, 0.100)], 3), 0.105, 0.030, up=O, sides=7, taper=lambda t: 0.75 + 0.9 * t * (1 - t)) for e in SIDES] + [M.tube([q(0.090 * math.cos(t), 0.055 + 0.055 * math.sin(t) * 0.6, 0.170 - 0.045 * math.sin(t)) for t in around(16)], 0.030, 0.016, up=(0, 0, 1.0), closed=True)]
    b = A[0]; Tb = np.array([-math.sin(b), math.cos(b), 0]); s += [M.tube(soft([c(b, 0.04), c(b, 0.12) - Tb * 0.10, c(b, 0.27) - Tb * 0.13, c(b, 0.38) - Tb * 0.09], 4), 0.052, sides=6, taper=lambda t: 1.0 - 0.75 * t)]
    # a jacket for the middle of him, and who is having the ride
    s += [M.tube([c(t, 0.002) for t in np.linspace(2.55, 3.75, 12)], 0.262, 0.276, up=(0, 0, 1.0), sides=12)] + [M.tube([c(t) + 0.150 * (math.cos(u) * np.array([math.cos(t), math.sin(t), 0]) + math.sin(u) * np.array([0, 0, 1.0])) for u in around(14)], 0.034, 0.024, up=(-math.sin(t), math.cos(t), 0), closed=True) for t in (2.55, 3.75)]
    s += [yaw(cat(1.15) if i % 2 else seated("hat" if i == 2 else None, 1.2), t, c(t, 0.110)) for i, t in enumerate((1.15, 1.65, 2.10, 4.15, 4.70, 5.15))]
    # in the middle: the lamp post they are all going round
    s += [lathe([(0.12, 0), (0.11, 0.04), (0.050, 0.07), (0.044, 0.22), (0.026, 0.25), (0.022, 0.98), (0.050, 1.00)], 11) + p(0, 0, 0), M.strut(p(-0.13, 0, 0.90), p(0.13, 0, 0.90), 0.020), lathe([(0.050, 1.00), (0.095, 1.20), (0.100, 1.205), (0.030, 1.30), (0.006, 1.34)], 6) + p(0, 0, 0)] + [ring(0.94, 0.013, z, 60)]
    bone = M.join(M.strut((0, -0.075, 0.045), (0, 0.075, 0.045), 0.040, sides=7), *(ball((e * 0.026, y, 0.045), (0.034, 0.034, 0.034), 1) for e in SIDES for y in (-0.090, 0.090)))
    bowl = M.join(lathe([(0.095, 0), (0.075, 0.060), (0.062, 0.060), (0.055, 0.025), (0.004, 0.025)], 13), *(ball((0.03 * math.cos(t), 0.03 * math.sin(t), 0.045), (0.022,) * 3, 0) for t in around(5)))
    pup = M.join(body([(-0.13, 0.026, 0.030, 0.085), (-0.07, 0.042, 0.044, 0.082), (0.06, 0.040, 0.044, 0.088), (0.10, 0.028, 0.032, 0.105)], 8), ball((0, 0.125, 0.150), (0.036, 0.040, 0.034), 1), M.strut((0, 0.14, 0.145), (0, 0.195, 0.132), 0.034, sides=6), *(M.strut((e * 0.028, y, 0.07), (e * 0.030, y, 0), 0.026) for e in SIDES for y in (-0.085, 0.060)), *(M.tube([(e * 0.030, 0.115, 0.170), (e * 0.050, 0.11, 0.110)], 0.034, 0.012, up=(0, 1.0, 0)) for e in SIDES), M.tube([(0, -0.13, 0.10), (0, -0.17, 0.15), (0, -0.16, 0.20)], 0.016))
    ballp = M.join(ball((0, 0, 0.060), (0.060,) * 3, 2), M.place(ring(0.061, 0.010, 0, 14), lean(40, 20), (0, 0, 0.060)))
    return still(*s), [troop(lambda k: (pup, bone, bowl, pup, ballp)[k % 5] * 1.12, 15, 0.93, z, 1.0, 10)]


def pizzatoss():
    """The ceiling has had two already."""
    z = -0.90; p = at(z); s = []
    s += legs(p, 0.105, ((0.060, 0, 0.44), (0.085, 0.03, 0.24), (0.095, 0.0, 0.03)), ((-0.060, 0, 0.44), (-0.085, 0.03, 0.24), (-0.095, 0.0, 0.03))) + [shoe(p(e * 0.095, 0.01, 0), 1.25) for e in SIDES]
    s += [M.tube([p(0, 0, h) for h in (0.36, 0.46, 0.58, 0.70, 0.80, 0.87)], 0.310, 0.290, up=(1.0, 0, 0), sides=14, taper=lambda t: np.interp(t, (0, 0.2, 0.43, 0.67, 0.86, 1.0), (0.62, 0.95, 1.05, 0.92, 0.78, 0.40))), M.tube([p(0, 0.115, 0.76), p(0, 0.150, 0.62), p(0, 0.160, 0.46), p(0, 0.120, 0.26)], 0.230, 0.026, up=(0, 1.0, 0), sides=8), M.tube([p(0.157 * math.cos(t), 0.147 * math.sin(t), 0.52) for t in around(20)], 0.022, 0.014, up=(0, 0, 1.0), closed=True)]
    c = p(0, 0.0, 0.965); s += [head(c, 0.082, (0, 1.0, 0.45)), lathe([(0.075, 0), (0.080, 0.06), (0.012, 0.06)], 14) @ lean(12, 0).T + c + np.array([0, -0.020, 0.055])] + [ball(c + lean(12, 0) @ np.array([0.070 * math.cos(t), 0.070 * math.sin(t) - 0.018, 0.145]), (0.056, 0.056, 0.052), 1) for t in around(6)] + [ball(c + np.array([0, -0.045, 0.165]), (0.070, 0.070, 0.060), 1)] + [M.tube(soft([c + np.array([0, 0.082, 0.010]), c + np.array([e * 0.045, 0.088, -0.006]), c + np.array([e * 0.080, 0.070, 0.024])], 3), 0.026, taper=lambda t: 1.1 - 0.8 * t) for e in SIDES]
    hands = [p(0.20, 0.09, 1.16), p(-0.17, 0.13, 1.20)]
    s += [limb(soft([p(0.120, 0, 0.80), p(0.265, 0.03, 0.92), hands[0]], 4), 0.070, 0.3, 8), limb(soft([p(-0.120, 0, 0.80), p(-0.255, 0.05, 0.94), hands[1]], 4), 0.070, 0.3, 8), hand(hands[0], 0.036), hand(hands[1], 0.036)]
    # the pizza, on its way round, drooping a little at the rim
    B = lean(-12, 14); m = p(0.0, 0.06, 1.42); n = 36; dish = lambda r, h: np.array([m + B @ np.array([r * math.cos(t), r * math.sin(t), h - 0.055 * (r / 0.5) ** 2 * (1 + 0.9 * math.sin(4 * t))]) for t in around(n)])
    s += [M.skin([dish(0.03, -0.012), dish(0.25, -0.012), dish(0.49, -0.012), dish(0.49, 0.012), dish(0.25, 0.012), dish(0.03, 0.012)]), M.tube(dish(0.50, 0.010), 0.062, 0.055, up=(0, 0, 1.0), closed=True, sides=7), M.tube(dish(0.36, 0.020), 0.014, up=(0, 0, 1.0), closed=True)]
    s += [M.place(lathe([(0.052, -0.004), (0.046, 0.020)], 10), B, dish(r, 0.012)[int(i) % n]) for r, i in ((0.14, 2), (0.15, 14), (0.13, 26), (0.33, 0), (0.34, 6), (0.32, 11), (0.35, 17), (0.33, 22), (0.34, 28), (0.33, 33))]
    s += [M.place(M.slab(np.array([(-0.040, 0), (0, -0.022), (0.040, 0), (0, 0.022)]), 0.010), B @ lean(90, 0) @ lean(0, 40 * i), dish(r, 0.024)[j]) for i, (r, j) in enumerate(((0.24, 4), (0.25, 12), (0.24, 20), (0.23, 31), (0.40, 9), (0.41, 25)))]
    # an oven behind him, and a table with the flour on it
    o = p(0, -0.52, 0); s += [M.join(ball(o + np.array([0, 0, 0.36]), (0.30, 0.24, 0.27), 2), box(o + np.array([-0.32, -0.25, 0]), o + np.array([0.32, 0.25, 0.34])), M.strut(o + np.array([0.02, -0.04, 0.58]), o + np.array([0.02, -0.04, 0.86]), 0.110, sides=9), lathe([(0.075, 0), (0.075, 0.03)], 9) + o + np.array([0.02, -0.04, 0.85]), M.tube([o + np.array([0.135 * math.cos(t), 0.245, 0.36 + 0.150 * math.sin(t)]) for t in np.linspace(0, math.pi, 11)], 0.045, 0.040, up=(0, 1.0, 0)))]
    s += [ring(0.94, 0.013, z, 60)]
    tomato = M.join(ball((0, 0, 0.070), (0.080, 0.080, 0.068), 2), M.place(M.slab(np.array(star(0.052)), 0.012), lean(90, 0), (0, 0, 0.138)), M.strut((0, 0, 0.13), (0.01, 0, 0.170), 0.012))
    shroom = M.join(lathe([(0.030, 0), (0.028, 0.08)], 8), lathe([(0.085, 0.075), (0.078, 0.115), (0.045, 0.155), (0.006, 0.168)], 11)); slice_ = M.place(M.join(M.slab(np.array([(0, -0.13), (0.085, 0.08), (0, 0.095), (-0.085, 0.08)]), 0.020), M.tube([(-0.092, 0, 0.085), (0, 0, 0.105), (0.092, 0, 0.085)], 0.036), *(M.place(lathe([(0.022, -0.016), (0.022, 0.016)], 8), AHEAD, q) for q in ((0.0, 0, -0.03), (0.034, 0, 0.045), (-0.032, 0, 0.040)))), np.eye(3), (0, 0, 0.16))
    mill = M.join(lathe([(0.045, 0), (0.050, 0.03), (0.024, 0.09), (0.040, 0.16), (0.026, 0.20), (0.034, 0.225), (0.004, 0.26)], 10)); waiter = M.join(walker(None, 1.15), M.strut((0.03, 0.02, 0.17), (0.07, 0.04, 0.27), 0.014), lathe([(0.075, 0), (0.075, 0.010)], 12) + np.array([0.07, 0.04, 0.27]))
    return still(*s), [troop(lambda k: (tomato, shroom, waiter, slice_, mill)[k % 5] * 1.12, 15, 0.92, z, 1.0, 6)]


def finishedwithpeas():
    """There were forty-one. Six are in the baby."""
    z = -0.84; p = at(z); s = []
    s += [M.strut(p(e * 0.34, y, 0), p(e * 0.20, y * 0.62, 0.62), 0.044, sides=7) for e in SIDES for y in (-0.32, 0.32)] + [M.strut(p(e * 0.285, -0.265, 0.24), p(e * 0.285, 0.265, 0.24), 0.028) for e in SIDES] + [M.strut(p(-0.285, 0.262, 0.24), p(0.285, 0.262, 0.24), 0.030), box(p(-0.20, 0.200, 0.300), p(0.20, 0.300, 0.322))]
    s += [box(p(-0.23, -0.22, 0.61), p(0.23, 0.20, 0.65)), M.tube([p(0, -0.215, 0.64), p(0, -0.245, 0.85), p(0, -0.260, 1.10), p(0, -0.262, 1.18)], 0.420, 0.036, up=(0, 1.0, 0), sides=8, taper=lambda t: 1.0 - 0.28 * t ** 3)] + [M.tube(soft([p(e * 0.215, -0.22, 0.86), p(e * 0.235, 0.0, 0.875), p(e * 0.235, 0.17, 0.850)], 3), 0.040) for e in SIDES]
    s += [box(p(-0.32, 0.12, 0.840), p(0.32, 0.42, 0.862)), M.tube([p(-0.32, 0.12, 0.872), p(-0.32, 0.42, 0.872), p(0.32, 0.42, 0.872), p(0.32, 0.12, 0.872)], 0.028)]
    # the baby: mostly head
    s += [ball(p(0, -0.03, 0.80), (0.150, 0.130, 0.165), 2), ball(p(0, 0.015, 1.115), (0.165, 0.160, 0.158), 3), ball(p(0, 0.180, 1.090), (0.024,) * 3, 1), M.tube(soft([p(0, 0.0, 1.265), p(0.02, 0.03, 1.32), p(-0.02, 0.06, 1.335), p(-0.03, 0.03, 1.300)], 3), 0.018)] + [ball(p(e * 0.066, 0.150, 1.135), (0.020, 0.014, 0.026), 1) for e in SIDES] + [ball(p(e * 0.160, 0.01, 1.105), (0.026, 0.034, 0.042), 1) for e in SIDES] + [ball(p(e * 0.095, 0.130, 1.055), (0.040, 0.030, 0.034), 1) for e in SIDES] + [M.tube([p(0.042 * math.cos(t), 0.158, 1.030 + 0.030 * math.sin(t)) for t in around(11)], 0.014, up=(0, 1.0, 0), closed=True)]
    s += [M.tube([p(0, 0.115, 0.960), p(0, 0.150, 0.90), p(0, 0.150, 0.80)], 0.180, 0.018, up=(0, 1.0, 0), sides=7)] + [limb(soft([p(e * 0.075, 0.05, 0.71), p(e * 0.115, 0.24, 0.70), p(e * 0.125, 0.28, 0.53)], 3), 0.095, 0.15, 8) for e in SIDES] + [ball(p(e * 0.125, 0.310, 0.50), (0.042, 0.062, 0.036), 1) for e in SIDES]
    up, by = p(0.33, 0.12, 1.24), p(-0.23, 0.27, 0.93); s += [limb(soft([p(0.110, 0, 0.92), p(0.235, 0.06, 0.99), up], 4), 0.072, 0.2, 8), limb(soft([p(-0.110, 0, 0.92), p(-0.215, 0.08, 0.90), by], 4), 0.072, 0.2, 8), hand(up, 0.040), hand(by, 0.040)]
    # a spoon, up; a bowl, over; the peas, everywhere
    s += [M.strut(up - np.array([0.03, 0, 0.07]), up + np.array([0.075, 0.04, 0.18]), 0.020), M.place(ball((0, 0, 0), (0.044, 0.016, 0.062), 1), lean(-10, 20), up + np.array([0.100, 0.052, 0.235]))]
    s += [M.place(lathe([(0.066, 0), (0.115, 0.080), (0.104, 0.080), (0.058, 0.014), (0.004, 0.014)], 16), lean(158, 14), p(0.02, 0.33, 1.005) - np.array([0, 0, 0.055]) + np.array([0.0, 0, 0.0]))]
    r = np.random.default_rng(8); s += [ball(p(float(r.uniform(-0.28, 0.28)), float(r.uniform(0.15, 0.39)), 0.880), (0.020,) * 3, 0) for _ in range(16)] + [ball(p(0.42 * math.cos(t) * k, 0.42 * math.sin(t) * k + 0.10, h), (0.021,) * 3, 0) for t, k, h in ((0.2, 1.1, 1.30), (0.6, 1.3, 1.12), (1.1, 1.0, 1.42), (1.5, 1.2, 0.72), (2.2, 1.2, 0.60), (0.9, 1.5, 0.42), (2.6, 1.3, 1.10), (1.9, 0.9, 1.36), (0.4, 1.2, 0.30), (1.3, 1.5, 1.05))]
    s += [yaw(M.join(body([(-0.16, 0.036, 0.045, 0.120), (-0.08, 0.062, 0.065, 0.120), (0.07, 0.058, 0.066, 0.130), (0.12, 0.040, 0.050, 0.150)], 9), ball((0, 0.155, 0.215), (0.052, 0.056, 0.050), 1), M.strut((0, 0.17, 0.215), (0, 0.255, 0.235), 0.052, sides=7), ball((0, 0.262, 0.245), (0.014,) * 3, 0), *(M.strut((e * 0.040, y, 0.10), (e * 0.042, y, 0), 0.038) for e in SIDES for y in (-0.10, 0.075)), *(M.tube([(e * 0.045, 0.14, 0.250), (e * 0.075, 0.13, 0.170)], 0.044, 0.014, up=(0, 1.0, 0)) for e in SIDES), M.tube([(0, -0.16, 0.14), (0, -0.21, 0.20), (0, -0.20, 0.27)], 0.022)) * 1.15, 2.75, p(0.02, 0.62, 0))]
    s += [ring(0.94, 0.013, z, 60)]
    block = M.join(box((-0.065, -0.065, 0), (0.065, 0.065, 0.13)), *(M.tube([(-0.045, e * 0.068, 0.02), (-0.045, e * 0.068, 0.11), (0.045, e * 0.068, 0.11), (0.045, e * 0.068, 0.02)], 0.012, closed=True, up=(0, 1.0, 0)) for e in SIDES)); tower = M.join(block, block * 0.9 + np.array([0.012, 0, 0.13]))
    duck = M.join(ball((0, 0, 0.058), (0.064, 0.090, 0.056), 1), ball((0, 0.055, 0.135), (0.045,) * 3, 1), cone((0, 0.090, 0.130), (0, 0.140, 0.125), 0.022, 5), cone((0, -0.07, 0.07), (0, -0.125, 0.12), 0.030, 5)); rings = M.join(lathe([(0.030, 0), (0.024, 0.20), (0.006, 0.225)], 8), *(ring(0.064 - 0.010 * j, 0.044, 0.030 + 0.044 * j, 14, sides=6) for j in range(4)))
    bear = M.join(ball((0, 0, 0.075), (0.062, 0.055, 0.072), 1), ball((0, 0.005, 0.175), (0.052,) * 3, 1), *(ball((e * 0.042, 0, 0.220), (0.021,) * 3, 0) for e in SIDES), ball((0, 0.052, 0.165), (0.020,) * 3, 0), *(limb([(e * 0.04, 0.02, 0.04), (e * 0.055, 0.095, 0.030)], 0.044, 0.0, 6) for e in SIDES), *(limb([(e * 0.05, 0, 0.115), (e * 0.095, 0.03, 0.080)], 0.036, 0.0, 6) for e in SIDES))
    rattle = M.join(M.strut((0, 0, 0), (0, 0, 0.13), 0.022, sides=6), ring(0.030, 0.014, 0.0, 9), ball((0, 0, 0.175), (0.055,) * 3, 1), ring(0.058, 0.012, 0.175, 12))
    return still(*s), [troop(lambda k: (tower, duck, bear, rings, rattle)[k % 5] * 1.15, 15, 0.92, z, 1.0, 5)]


def donotlook():
    """She has lovely hair. It would like to meet you. Do keep your eyes on the floor."""
    z = -0.72; p = at(z); s = []
    s += [lathe([(0.26, 0), (0.26, 0.04), (0.20, 0.06), (0.17, 0.16), (0.22, 0.19), (0.02, 0.20)], 16) + p(0, 0, 0), M.tube([p(0, 0, 0.18), p(0, -0.01, 0.30), p(0, -0.02, 0.44)], 0.250, 0.230, sides=12, taper=lambda t: 1.2 - 0.35 * t), M.tube([p(-0.30, -0.01, 0.20), p(-0.16, 0.02, 0.275), p(0, 0.05, 0.28), p(0.16, 0.02, 0.275), p(0.30, -0.01, 0.20)], 0.150, 0.110, sides=8, taper=lambda t: 0.45 + 2.2 * t * (1 - t))]
    c = p(0, 0.0, 0.68); s += [ball(c, (0.235, 0.255, 0.300), 3), ball(c + np.array([0, 0.090, -0.170]), (0.130, 0.130, 0.110), 2), M.tube([c + np.array([0, 0.235, 0.070]), c + np.array([0, 0.300, -0.030]), c + np.array([0, 0.270, -0.062])], 0.062, 0.050, sides=7, taper=lambda t: 0.7 + 0.5 * t)]
    s += [q for e in SIDES for q in (ball(c + np.array([e * 0.098, 0.208, 0.045]), (0.050, 0.030, 0.034), 2), ball(c + np.array([e * 0.096, 0.236, 0.045]), (0.018,) * 3, 1), M.tube(soft([c + np.array([e * 0.030, 0.255, 0.085]), c + np.array([e * 0.100, 0.245, 0.128]), c + np.array([e * 0.185, 0.165, 0.100])], 3), 0.032, 0.026, taper=lambda t: 1.1 - 0.5 * t))]
    s += [M.tube(soft([c + np.array([-0.085, 0.215, -0.128]), c + np.array([0, 0.252, -0.120]), c + np.array([0.085, 0.215, -0.128])], 3), 0.030, 0.024, taper=lambda t: 0.4 + 2.4 * t * (1 - t)), M.tube(soft([c + np.array([-0.075, 0.215, -0.142]), c + np.array([0, 0.248, -0.160]), c + np.array([0.075, 0.215, -0.142])], 3), 0.030, 0.026, taper=lambda t: 0.4 + 2.4 * t * (1 - t))]
    # the hair, all of it awake: each comes off her head, thinks better of it and looks round
    r = np.random.default_rng(3); n = 26
    for i in range(n):
        h = 1.0 - 1.15 * (i + 0.5) / n; t = 2.39996 * i + 0.4; d = np.array([math.sqrt(max(0, 1 - h * h)) * math.cos(t), math.sqrt(max(0, 1 - h * h)) * math.sin(t), h])
        if d[1] > 0.45 and h < 0.62: continue
        q = np.cross(d, (0, 0, 1.0)) if abs(d[2]) < 0.9 else np.array([1.0, 0, 0]); q /= np.linalg.norm(q); L = float(r.uniform(0.30, 0.42)); g = 1 if i % 2 else -1; u = np.array([0, 0, 1.0])
        root = c + d * np.array([0.215, 0.235, 0.275]); way = [root, root + d * L * 0.40 + q * g * 0.075, root + d * L * 0.72 - q * g * 0.060 + u * 0.04, root + d * L * 1.00 + q * g * 0.030 + u * 0.09, root + d * L * 1.16 + q * g * 0.090 + u * 0.06]
        s += [M.tube(soft(way, 4), 0.062, sides=6, taper=lambda t: np.interp(t, (0, 0.6, 0.80, 0.90, 1.0), (1.1, 0.80, 0.62, 1.15, 0.45)))]; tip, back = np.array(way[-1]), np.array(way[-1]) - np.array(way[-2]); back /= np.linalg.norm(back)
        s += [M.strut(tip, tip + back * 0.055 + u * 0.004, 0.008)] + [ball(tip - back * 0.035 + u * 0.026 + e * np.cross(back, u) * 0.020, (0.010,) * 3, 0) for e in SIDES]
    s += [ring(0.94, 0.013, z, 60)]
    # those who looked, on plinths; one with a mirror; one snake having a day out
    plinth = box((-0.060, -0.060, 0), (0.060, 0.060, 0.055)); did = M.join(plinth, walker("hat", 1.25) + np.array([0, 0, 0.055])); him = M.join(plinth, walker(None, 1.25) + np.array([0, 0, 0.055]), M.strut((-0.03, 0.02, 0.23), (-0.08, 0.10, 0.30), 0.016), M.strut((0.03, 0.02, 0.23), (0.08, 0.10, 0.30), 0.016))
    clever = M.join(walker(None, 1.2), M.place(lathe([(0.070, 0), (0.060, 0.016), (0.012, 0.024)], 12), AHEAD, (0.03, 0.065, 0.15)), M.strut((-0.04, 0.02, 0.14), (-0.10, 0.13, 0.20), 0.014)); column = M.join(lathe([(0.062, 0), (0.062, 0.02), (0.044, 0.03), (0.040, 0.24), (0.060, 0.26), (0.060, 0.28)], 11))
    snake = M.join(M.tube(soft([(0.03, -0.17, 0.02), (-0.04, -0.09, 0.02), (0.04, 0.0, 0.02), (-0.02, 0.07, 0.025), (0, 0.12, 0.09), (0, 0.17, 0.10)], 4), 0.044, sides=6, taper=lambda t: np.interp(t, (0, 0.4, 0.85, 0.93, 1), (0.2, 1, 0.8, 1.2, 0.5))))
    return still(*s), [troop(lambda k: (did, column, him, snake, clever)[k % 5] * 1.15, 15, 0.92, z, 1.0, 5)]


def savings():
    """She is not asleep. She is on nine hundred and six thousand, four hundred and eleven, and you have made her lose count."""
    z = -0.56; p = at(z); s = []; r = np.random.default_rng(11)
    s += [lathe([(0.72, 0), (0.62, 0.07), (0.46, 0.16), (0.28, 0.22), (0.02, 0.25)], 26) + p(0, 0, 0)]
    coin = lathe([(0.036, -0.005), (0.036, 0.007)], 8)
    for _ in range(95):
        a, q = float(r.uniform(0, TAU)), 0.74 * math.sqrt(float(r.uniform(0.02, 1))); h = np.interp(q, (0, 0.28, 0.46, 0.62, 0.72), (0.25, 0.22, 0.16, 0.07, 0.0)); s += [M.place(coin, lean(float(r.uniform(-45, 45)), float(r.uniform(-45, 45))), p(q * math.cos(a), q * math.sin(a), h + 0.012))]
    # curled right round, tail over nose, one eye open
    A = np.linspace(0, 1, 40); way = [p((0.50 - 0.10 * t) * math.cos(5.55 * t + 0.25), (0.50 - 0.10 * t) * math.sin(5.55 * t + 0.25), 0.27 + 0.055 * math.sin(math.pi * t)) for t in A]
    s += [M.tube(way, 0.270, 0.270, up=(0, 0, 1.0), sides=12, taper=lambda t: np.interp(t, (0, 0.18, 0.42, 0.66, 0.84, 1.0), (0.10, 0.42, 0.92, 1.12, 0.72, 0.58)))] + [M.place(M.slab(np.array([(-0.045, 0), (0.045, 0), (0.0, 0.092)]), 0.022), np.column_stack([v, np.cross((0, 0, 1.0), v), (0, 0, 1.0)]), way[i] + np.array([0, 0, 0.130 * np.interp(A[i], (0, 0.18, 0.42, 0.66, 0.84, 1.0), (0.10, 0.42, 0.92, 1.12, 0.72, 0.58)) - 0.008])) for i in range(4, 38, 2) for v in [(way[i + 1] - way[i - 1]) / np.linalg.norm(way[i + 1] - way[i - 1])]]
    s += [M.place(flat([(0, 0.13), (0.075, 0.0), (0.02, 0.02), (0, -0.05), (-0.02, 0.02), (-0.075, 0.0)], 0.024), lean(90, 0) , way[0] + np.array([0.0, -0.06, 0.0]))]
    e0 = way[-1]; v = way[-1] - way[-4]; v[2] = 0; v /= np.linalg.norm(v); o = np.cross(v, (0, 0, 1.0)); H = lambda x, y, h: e0 + o * x + v * y + np.array([0, 0, h])
    s += [ball(H(0, 0.09, 0.015), (0.110, 0.110, 0.085), 2), M.tube([H(0, 0.10, 0.010), H(0, 0.22, -0.010), H(0, 0.33, -0.025), H(0, 0.37, -0.025)], 0.150, 0.115, up=(0, 0, 1.0), sides=9, taper=lambda t: np.interp(t, (0, 0.5, 0.9, 1.0), (1.1, 0.80, 0.82, 0.45)))] + [ball(H(e * 0.040, 0.350, 0.035), (0.022, 0.022, 0.018), 1) for e in SIDES] + [M.tube(soft([H(e * 0.060, 0.03, 0.070), H(e * 0.095, -0.07, 0.150), H(e * 0.080, -0.17, 0.190)], 3), 0.042, sides=6, taper=lambda t: 1.0 - 0.8 * t) for e in SIDES] + [ball(H(0.080, 0.135, 0.062), (0.026,) * 3, 1), M.tube([H(-0.055, 0.175, 0.070), H(-0.085, 0.130, 0.072), H(-0.092, 0.085, 0.062)], 0.020), cloud(0.42) + H(0.02, 0.44, 0.08), cloud(0.60) + H(0.05, 0.50, 0.24)]
    # one wing folded over her, the other put up like a tent, and a paw round the good crown
    for (i, up_, sp) in ((23, 0.78, 0.62), (28, 0.52, 0.60)):
        b = way[i]; d = b - p(0, 0, b[2] - z); d /= np.linalg.norm(d); f = (way[i + 1] - way[i - 1]) / np.linalg.norm(way[i + 1] - way[i - 1]); u = np.array([0, 0, 1.0]); s0 = b + u * 0.10; elbow = s0 + u * up_ * 0.80 - f * 0.05; tips = [elbow + u * 0.02 - f * sp * 0.55 + d * 0.02, elbow - f * sp * 0.92 - u * 0.17, elbow - f * sp * 1.00 - u * 0.36, elbow - f * sp * 0.72 - u * 0.50]
        s += [M.tube([s0, elbow], 0.050, sides=6, taper=lambda t: 1.1 - 0.4 * t), cone(elbow, elbow + u * 0.09 + f * 0.03, 0.020, 5)] + [M.tube([elbow, 0.5 * (elbow + q) + u * 0.045, q], 0.026, taper=lambda t: 1.1 - 0.7 * t) for q in tips]
        for q, w in zip([s0] and tips, tips[1:] + [s0 - f * 0.10]):
            a, m1 = elbow, 0.5 * (q + w) + 0.10 * (elbow - 0.5 * (q + w)); k = 0.006 * np.cross(q - elbow, w - elbow) / np.linalg.norm(np.cross(q - elbow, w - elbow)); s += [M.skin([np.array([a + g * k, q + g * k, m1 + g * k, w + g * k]) for g in SIDES])]
    s += [limb(soft([way[31] + np.array([0, 0, -0.03]), p(0.02, -0.17, 0.33), p(0.02, -0.03, 0.31)], 4), 0.105, 0.35, 8)] + [cone(p(0.02 + 0.030 * j, -0.03, 0.31), p(0.02 + 0.050 * j, 0.045, 0.30), 0.016, 5) for j in (-1, 0, 1)]
    crown = M.join(ring(0.085, 0.020, 0.0, 16, h=0.045), *(cone((0.085 * math.cos(t), 0.085 * math.sin(t), 0.015), (0.098 * math.cos(t), 0.098 * math.sin(t), 0.105), 0.020, 4) for t in around(7)), *(ball((0.099 * math.cos(t), 0.099 * math.sin(t), 0.112), (0.013,) * 3, 0) for t in around(7)))
    s += [M.place(crown, lean(14, 10), p(0.02, 0.09, 0.300)), M.strut(p(-0.12, 0.10, 0.20), p(-0.17, 0.16, 0.60), 0.030, sides=6), M.strut(p(-0.225, 0.135, 0.455), p(-0.090, 0.140, 0.470), 0.022), ball(p(-0.174, 0.165, 0.625), (0.024,) * 3, 1), ring(0.94, 0.013, z, 60)]
    knight = M.join(walker(None, 1.2), M.place(lathe([(0.050, 0), (0.044, 0.012)], 9), AHEAD, (-0.045, 0.05, 0.13)), M.strut((0.045, 0.03, 0.12), (0.075, 0.13, 0.27), 0.014), cone((0, 0.0, 0.235), (0, -0.06, 0.300), 0.018, 5)); chest = M.join(box((-0.095, -0.060, 0), (0.095, 0.060, 0.080)), M.place(lathe([(0.062, -0.095), (0.062, 0.095)], 12), ROUND, (0, 0, 0.082)), box((-0.018, 0.058, 0.055), (0.018, 0.072, 0.100)), *(M.tube([(x, 0.066 * math.cos(t), 0.082 + 0.066 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], 0.018, 0.012, up=(1.0, 0, 0)) for x in (-0.07, 0.07)))
    cup = M.join(lathe([(0.050, 0), (0.044, 0.012), (0.012, 0.030), (0.012, 0.075), (0.060, 0.110), (0.070, 0.190), (0.060, 0.190), (0.048, 0.120), (0.004, 0.110)], 12), *(M.tube(soft([(e * 0.064, 0, 0.175), (e * 0.115, 0, 0.160), (e * 0.062, 0, 0.115)], 3), 0.014) for e in SIDES)); thief = M.join(walker("hat", 1.1), ball((0, -0.050, 0.135), (0.050, 0.045, 0.055), 1))
    return still(*s), [troop(lambda k: (knight, chest, thief, cup)[k % 4] * 1.12, 16, 0.92, z, 1.0, 5)]


def twoonasaw():
    """One of them wanted firewood. The other lives in it."""
    z = -0.74; p = at(z); s = []
    s += [M.place(M.join(lathe([(0.205, -0.62), (0.205, 0.66), (0.170, 0.665), (0.02, 0.665)], 16), *(ring(0.205 * k, 0.012, 0.668, 18) for k in (0.30, 0.55, 0.80)), *(ring(0.205 * k, 0.012, -0.622, 18) for k in (0.30, 0.55, 0.80)), *(M.strut((0.206 * math.cos(t), 0.206 * math.sin(t), -0.60 + 0.05 * (i % 3)), (0.206 * math.cos(t + 0.05), 0.206 * math.sin(t + 0.05), 0.62 - 0.07 * (i % 4)), 0.020) for i, t in enumerate(around(17)))), ROUND, p(0, 0, 0.56))]
    for x in (-0.42, 0.42): s += [M.strut(p(x, e * 0.30, 0), p(x, -e * 0.17, 0.62), 0.060, sides=6) for e in SIDES]
    s += [M.strut(p(-0.42, e * 0.205, 0.12), p(0.42, e * 0.205, 0.12), 0.036) for e in SIDES]
    # the saw, half way through
    saw = [(-0.66, 0.02)] + [(x, 0.0 - 0.06 * math.cos(1.9 * x) - (0.030 if i % 2 else 0.0)) for i, x in enumerate(np.linspace(-0.62, 0.62, 35))] + [(0.66, 0.02)] + [(x, 0.085 - 0.02 * math.cos(2.0 * x)) for x in np.linspace(0.62, -0.62, 9)]
    s += [flat(saw, 0.016) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]) + p(0.0, 0, 0.69)] + [M.strut(p(0, e * 0.655, 0.665), p(0, e * 0.665, 0.860), 0.036, sides=7) for e in SIDES]
    s += [cone(p(0, 0, 0), p(0, 0, 0.13), 0.170, 12)] + [ball(p(0.02 * math.sin(5 * i), 0.03 * math.cos(7 * i), 0.17 + 0.028 * i), (0.010,) * 3, 0) for i in range(6)]
    # a lumberjack, pulling
    m = lambda x, y, h: p(-x, 0.92 + 0.0 - y, h)
    s += legs(m, 0.095, ((0.055, 0, 0.46), (0.080, 0.14, 0.27), (0.085, 0.10, 0.03)), ((-0.055, 0, 0.46), (-0.080, 0.0, 0.25), (-0.085, -0.17, 0.03))) + [M.tube([m(e * 0.085, y - 0.04, 0.03), m(e * 0.085, y + 0.09, 0.028)], 0.078, 0.060, up=(0, 0, 1.0), sides=7) for e, y in ((1, 0.10), (-1, -0.17))]
    s += [trunk(m(0, 0.0, 0.43), m(0, -0.060, 0.84), 0.225, 0.150, 0.14, 12), head(m(0, -0.045, 0.930), 0.072, (0, -1.0, -0.1)), ball(m(0, 0.010, 0.880), (0.062, 0.040, 0.068), 1), ball(m(0, -0.055, 0.985), (0.070, 0.070, 0.046), 1), ball(m(0, -0.075, 1.045), (0.026,) * 3, 1)] + [M.tube(soft([m(e * 0.055, 0.060, 0.50), m(e * 0.065, 0.055, 0.68), m(e * 0.060, -0.02, 0.84), m(e * 0.050, -0.125, 0.70), m(e * 0.040, -0.085, 0.50)], 3), 0.024, 0.012, up=(1.0, 0, 0)) for e in SIDES]
    s += arms(m, 0.062, ((0.100, -0.05, 0.79), (0.190, 0.06, 0.70), (0.015, 0.250, 0.785)), ((-0.100, -0.05, 0.79), (-0.190, 0.06, 0.70), (-0.015, 0.250, 0.845)))
    # a bear, also pulling
    b = lambda x, y, h: p(x, -0.95 + y, h)
    s += [M.tube([b(0, 0.0, 0.14), b(0, -0.01, 0.30), b(0, -0.02, 0.50), b(0, 0.0, 0.70), b(0, 0.03, 0.82)], 0.340, 0.310, up=(1.0, 0, 0), sides=12, taper=lambda t: np.interp(t, (0, 0.25, 0.5, 0.8, 1), (0.72, 1.05, 1.0, 0.78, 0.52))), ball(b(0, 0.055, 0.930), (0.118, 0.120, 0.108), 2), M.tube([b(0, 0.13, 0.905), b(0, 0.225, 0.890)], 0.100, 0.085, sides=8, taper=lambda t: 1.0 - 0.2 * t), ball(b(0, 0.238, 0.915), (0.026, 0.018, 0.020), 1)] + [ball(b(e * 0.085, 0.02, 1.025), (0.040, 0.022, 0.040), 1) for e in SIDES] + [ball(b(e * 0.046, 0.158, 0.965), (0.015,) * 3, 0) for e in SIDES]
    s += [limb([b(e * 0.10, 0.0, 0.20), b(e * 0.125, 0.03, 0.05)], 0.150, 0.1, 8) for e in SIDES] + [ball(b(e * 0.130, 0.075, 0.034), (0.062, 0.100, 0.036), 1) for e in SIDES] + arms(b, 0.100, ((0.120, 0.03, 0.74), (0.215, 0.10, 0.66), (0.015, 0.285, 0.785)), ((-0.120, 0.03, 0.74), (-0.215, 0.10, 0.66), (-0.015, 0.285, 0.845)))
    # an owl in the log, who has come to the door about the noise
    s += [M.place(lathe([(0.085, 0), (0.070, 0.014), (0.008, 0.016)], 14), lean(0, 0), p(0.30, 0, 0.760)), ball(p(0.30, 0, 0.830), (0.056, 0.050, 0.080), 2)] + [ball(p(0.30 + e * 0.022, 0.044, 0.865), (0.019,) * 3, 1) for e in SIDES] + [cone(p(0.30 + e * 0.032, 0, 0.890), p(0.30 + e * 0.045, 0, 0.945), 0.016, 4) for e in SIDES] + [cone(p(0.30, 0.050, 0.850), p(0.30, 0.066, 0.825), 0.010, 4)]
    s += [ring(0.98, 0.013, z, 60)]
    fir = M.join(M.strut((0, 0, 0), (0, 0, 0.07), 0.030), *(lathe([(q, h), (0.012, h + t)], 8) for q, h, t in ((0.110, 0.05, 0.13), (0.086, 0.135, 0.12), (0.060, 0.215, 0.12)))); stump = M.join(lathe([(0.090, 0), (0.066, 0.03), (0.062, 0.095), (0.004, 0.095)], 11), M.strut((0.0, 0, 0.09), (0.085, 0, 0.225), 0.018), M.slab(np.array([(-0.05, 0.0), (0.02, -0.018), (0.02, 0.022), (-0.05, 0.05)]), 0.018) + np.array([0.03, 0, 0.10]))
    logs = M.join(*(M.place(lathe([(0.036, -0.10), (0.036, 0.10)], 9), ROUND, q) for q in ((0, -0.038, 0.036), (0, 0.038, 0.036), (0, 0, 0.100))))
    hedge = M.join(ball((0, 0, 0.045), (0.050, 0.070, 0.045), 1), cone((0, 0.05, 0.040), (0, 0.105, 0.030), 0.024, 6), *(cone((0.036 * math.cos(t), y, 0.050 + 0.030 * math.sin(t)), (0.075 * math.cos(t), y - 0.03, 0.050 + 0.070 * math.sin(t)), 0.011, 4) for y in (-0.04, -0.01, 0.02) for t in (0.3, 0.95, 1.57, 2.2, 2.85)))
    return still(*s), [troop(lambda k: (fir, stump, fir * 0.85, logs, fir, hedge)[k % 6] * 1.05, 18, 0.99, z, 1.0, 5)]


def inthewet():
    """The policeman has asked them to come down. They asked him if he knew the words."""
    z = -0.88; p = at(z); s = []
    s += [lathe([(0.13, 0), (0.12, 0.05), (0.060, 0.08), (0.052, 0.26), (0.034, 0.29), (0.028, 1.28), (0.055, 1.30)], 12) + p(0, 0, 0), M.strut(p(-0.15, 0, 1.16), p(0.15, 0, 1.16), 0.024), lathe([(0.055, 1.30), (0.115, 1.53), (0.122, 1.535), (0.040, 1.64), (0.008, 1.69)], 6) + p(0, 0, 0)] + [ball(p(e * 0.15, 0, 1.16), (0.022,) * 3, 0) for e in SIDES] + [box(p(-0.07, -0.07, 0.0), p(0.07, 0.07, 0.02))]
    s += [box(p(-0.42, -0.30, 0), p(0.42, 0.30, 0.050))] + [M.strut(p(x, -0.30, 0.052), p(x, 0.30, 0.052), 0.008) for x in (-0.21, 0.0, 0.21)]
    # one foot on the base, one hand on the post, and the rest of them out over the road
    hip, neck = p(0.20, 0.0, 0.66), p(0.375, 0.0, 1.01); s += [M.tube([hip + (neck - hip) * t for t in (0, 0.18, 0.42, 0.70, 0.88, 1.0)], 0.175, 0.125, up=(0, 1.0, 0), sides=12, taper=lambda t: np.interp(t, (0, 0.18, 0.42, 0.70, 0.88, 1.0), (0.80, 0.90, 0.80, 1.05, 0.95, 0.42))), head(p(0.425, 0.0, 1.115), 0.072, (0.5, 0.4, 0.75)), M.place(lathe([(0.110, 0), (0.114, 0.010), (0.064, 0.016), (0.058, 0.070), (0.008, 0.064)], 14), lean(-8, 38), p(0.450, -0.010, 1.165))]
    s += [limb(soft([p(0.19, -0.03, 0.66), p(0.185, -0.04, 0.46), p(0.085, -0.03, 0.29)], 3), 0.092, 0.3, 8), limb(soft([p(0.21, 0.04, 0.66), p(0.40, 0.10, 0.55), p(0.56, 0.12, 0.38)], 3), 0.092, 0.3, 8), M.tube([p(0.10, -0.03, 0.28), p(0.03, -0.055, 0.272)], 0.060, 0.044, sides=7), M.tube([p(0.55, 0.12, 0.38), p(0.64, 0.13, 0.36)], 0.060, 0.044, sides=7), M.tube([p(0.11, 0.0, 0.60), p(0.17, 0.0, 0.56), p(0.24, 0.0, 0.55)], 0.10, 0.030, up=(0, 0, 1.0))]
    s += [limb(soft([p(0.335, -0.07, 0.95), p(0.20, -0.08, 1.02), p(0.030, -0.030, 1.080)], 4), 0.056, 0.25, 8), hand(p(0.020, -0.030, 1.085), 0.034)]
    grip = p(0.72, 0.13, 1.02); s += [limb(soft([p(0.345, 0.07, 0.95), p(0.54, 0.13, 0.90), grip], 4), 0.056, 0.25, 8), hand(grip, 0.032)]
    # the umbrella, out there keeping nobody dry
    U = lean(-10, 42); q = lambda x, y, h: grip + U @ np.array([x, y, h]); n = 8
    s += [M.strut(q(0, 0, -0.08), q(0, 0, 0.42), 0.018), M.tube(soft([q(0, 0, -0.08), q(0.0, 0, -0.14), q(0.04, 0, -0.155), q(0.055, 0, -0.11)], 3), 0.020), cone(q(0, 0, 0.41), q(0, 0, 0.50), 0.014, 5)]
    can = lambda r, h: np.array([q((r * (1.0 if i % 2 == 0 else 0.90)) * math.cos(t), (r * (1.0 if i % 2 == 0 else 0.90)) * math.sin(t), h + (0.0 if i % 2 == 0 else 0.018)) for i, t in enumerate(around(2 * n))])
    s += [M.skin([can(0.375, 0.215), can(0.330, 0.310), can(0.210, 0.390), can(0.030, 0.425), can(0.026, 0.410), can(0.200, 0.374), can(0.318, 0.296), can(0.362, 0.210)][::-1], closed=True)] + [M.strut(q(0, 0, 0.22), q(0.25 * math.cos(t), 0.25 * math.sin(t), 0.355), 0.008) for t in around(n)]
    # the rain, slanting; puddles; one gutter doing its best
    r = np.random.default_rng(6); s += [M.strut(p(x, y, h), p(x - 0.022, y, h - 0.100), 0.010) for x, y, h in ((float(a), float(b), float(c)) for a, b, c in zip(r.uniform(-0.75, 0.75, 62), r.uniform(-0.75, 0.75, 62), r.uniform(0.20, 1.75, 62))) if 0.16 < math.hypot(x, y) < 0.80 and not (abs(y) < 0.28 and x > 0)]
    s += [M.tube([p(x + k * a * math.cos(t), y + k * b * math.sin(t), 0.008) for t in around(18)], 0.012, 0.008, up=(0, 0, 1.0), closed=True) for x, y, a, b in ((0.60, 0.20, 0.16, 0.10), (-0.60, -0.15, 0.14, 0.10), (0.30, -0.55, 0.15, 0.10), (-0.35, 0.55, 0.16, 0.10)) for k in (1.0, 0.55)] + [ring(0.94, 0.013, z, 60)]
    brolly = M.join(walker(None, 1.15), M.strut((0.035, 0.03, 0.14), (0.035, 0.03, 0.34), 0.011), lathe([(0.135, 0.285), (0.115, 0.325), (0.060, 0.355), (0.006, 0.370)], 8) + np.array([0.035, 0.03, 0]))
    police = M.join(walker(None, 1.25), lathe([(0.048, 0), (0.040, 0.045), (0.010, 0.070)], 9) + np.array([0, 0.0, 0.235])); duck = M.join(ball((0, 0, 0.050), (0.050, 0.075, 0.044), 1), ball((0, 0.050, 0.115), (0.034,) * 3, 1), cone((0, 0.075, 0.110), (0, 0.118, 0.105), 0.018, 5))
    lamp = M.join(lathe([(0.040, 0), (0.026, 0.02), (0.011, 0.04), (0.011, 0.26)], 7), lathe([(0.024, 0.26), (0.044, 0.32), (0.048, 0.322), (0.008, 0.365)], 6)); boots = M.join(*(M.join(M.strut((x, 0, 0.03), (x, -0.005, 0.15), 0.062, sides=8), M.tube([(x, -0.02, 0.030), (x, 0.05, 0.030), (x, 0.085, 0.025)], 0.060, 0.056, sides=7, taper=lambda t: 1.0 - 0.3 * t)) for x in (-0.042, 0.042)))
    note = M.join(ball((0, 0, 0.12), (0.036, 0.016, 0.028), 1), M.strut((0.030, 0, 0.125), (0.030, 0, 0.27), 0.012), M.tube([(0.030, 0, 0.27), (0.075, 0, 0.235), (0.070, 0, 0.195)], 0.018))
    return still(*s), [troop(lambda k: (brolly, lamp, duck * 1.2, police, note * 1.1, boots)[k % 6] * 1.12, 18, 0.92, z, 1.0, 6)]


WORKING_BITPARTS = {n: within(f) for n, f in (("Castanets", castanets), ("Midnightcoach", midnightcoach), ("Worldturtle", worldturtle), ("Pelicanpost", pelicanpost), ("Shortarms", shortarms), ("Allthewayround", allthewayround), ("Pizzatoss", pizzatoss),
                                             ("Finishedwithpeas", finishedwithpeas), ("Donotlook", donotlook), ("Savings", savings), ("Twoonasaw", twoonasaw), ("Inthewet", inthewet))}
