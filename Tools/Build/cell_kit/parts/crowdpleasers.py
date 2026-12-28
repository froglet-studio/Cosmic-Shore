"""TWELVE MORE NUCLEI made as those in bitparts.py are: a carpet that does not land, two who are not sure which of them is talking, a fox who did not want them
anyway, something in the loch, a bad temper on a cloud, a good dog with three heads, a piano on one last thread, a boulder nearly at the top, two people with
a point to make, a waiter with everybody's plates, a present for the people inside and a tap that only wants a washer."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .bitparts import shoe
from .celebrities import TAU, limb, soft
from .creatures import body
from .curtaincalls import around
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import seated
from .oddities import AHEAD, ROUND
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .standins import cloud, hand, trunk
from .sundries import flat
from .toybox import box
from .walkons import arms, cat, legs, pan


def tower(r, h, n=12, top="dome"):
    """A small round tower with a dome or a point on it."""
    return lathe([(r, 0), (r, h), (r * 1.25, h + 0.02), (r * 1.30, h + 0.55 * r), (r * 0.85, h + 1.5 * r), (r * 0.12, h + 2.2 * r), (0.004, h + 3.0 * r)] if top == "dome" else [(r, 0), (r, h), (r * 1.3, h), (0.004, h + 2.4 * r)], n)


def nolanding():
    """It goes wherever he likes and it does not do landing. He has been up since Tuesday."""
    z = -0.80; p = at(z); s = []; f = lambda y: 1.02 + 0.055 * math.sin(6.5 * y + 0.6) + 0.10 * y; Y = np.linspace(-0.66, 0.66, 27)
    s += [M.tube([p(0, y, f(y)) for y in Y], 0.80, 0.030, up=(0, 0, 1.0))] + [M.tube([p(e * 0.345, y, f(y) + 0.020) for y in Y], 0.050, 0.026, up=(0, 0, 1.0)) for e in SIDES] + [M.tube([p(e * 0.265, y, f(y) + 0.018) for y in Y[1:-1]], 0.018, 0.022, up=(0, 0, 1.0)) for e in SIDES]
    s += [M.strut(p(-0.36, y, f(y) + 0.020), p(0.36, y, f(y) + 0.020), 0.046, 0.026, up=(0, 0, 1.0)) for y in (-0.61, 0.61)] + [M.tube([p(x + 0.055 * c, y + 0.065 * d, f(y + 0.065 * d) + 0.020) for c, d in ((1, 0), (0, 1), (-1, 0), (0, -1))], 0.020, 0.022, up=(0, 0, 1.0), closed=True) for y in (-0.47, -0.30, 0.42) for x in (-0.16, 0, 0.16)]
    s += [M.tube([p(x, e * 0.66, f(e * 0.66)), p(x, e * 0.72, f(e * 0.66) - 0.012), p(x + 0.008, e * 0.76, f(e * 0.66) - 0.055)], 0.020, taper=lambda t: 0.8 + 0.6 * t) for e in SIDES for x in np.linspace(-0.37, 0.37, 13)]
    # him, cross-legged, with a turban, a beard and the tea
    b = f(0.06); q = lambda x, y, h: p(x, 0.06 + y, b + h)
    s += [limb(soft([q(e * 0.07, -0.04, 0.075), q(e * 0.27, 0.07, 0.085), q(e * -0.05, 0.20 + 0.02 * e, 0.055)], 4), 0.115, 0.3, 9) for e in SIDES] + [M.tube([q(e * -0.05, 0.20 + 0.02 * e, 0.050), q(e * -0.14, 0.23, 0.050), q(e * -0.17, 0.24, 0.090)], 0.060, sides=6, taper=lambda t: 1.1 - 0.8 * t) for e in SIDES]
    s += [trunk(q(0, -0.05, 0.04), q(0, -0.03, 0.40), 0.230, 0.160, 0.12, 13), head(q(0, 0.0, 0.50), 0.074), M.tube([q(0.145 * math.cos(t), -0.045 + 0.105 * math.sin(t), 0.165) for t in around(16)], 0.030, 0.060, up=(0, 0, 1.0), closed=True)]
    s += [M.tube([q(0.078 * math.cos(t), 0.0 + 0.078 * math.sin(t), 0.545 + 0.026 * i + 0.012 * math.sin(t + i)) for t in around(16)], 0.050, 0.038, up=(0, 0, 1.0), closed=True, sides=6) for i in range(3)] + [ball(q(0, 0, 0.62), (0.062, 0.062, 0.045), 1), ball(q(0, 0.105, 0.590), (0.020,) * 3, 1), M.tube(soft([q(0, 0.105, 0.60), q(0, 0.085, 0.70), q(0, 0.02, 0.76)], 3), 0.045, 0.012, taper=lambda t: 1.0 - 0.7 * t), cone(q(0, 0.060, 0.475), q(0, 0.105, 0.36), 0.040, 7)]
    s += arms(q, 0.060, ((0.115, -0.02, 0.37), (0.215, 0.08, 0.29), (0.150, 0.215, 0.31)), ((-0.115, -0.02, 0.37), (-0.265, 0.02, 0.33), (-0.345, 0.13, 0.46)))
    s += [lathe([(0.050, 0), (0.044, 0.05), (0.036, 0.05), (0.036, 0.012), (0.004, 0.012)], 10) + q(0.15, 0.225, 0.32), M.join(pan(0.115, 0.020), lathe([(0.030, 0.012), (0.060, 0.05), (0.052, 0.09), (0.016, 0.115), (0.016, 0.135), (0.004, 0.140)], 11), M.tube(soft([(0.05, 0, 0.05), (0.09, 0, 0.07), (0.105, 0, 0.12)], 3), 0.016), M.tube(soft([(-0.05, 0, 0.09), (-0.095, 0, 0.075), (-0.05, 0, 0.035)], 3), 0.012)) + p(0.20, -0.21, f(-0.21) + 0.030), yaw(cat(1.35), 0.4, p(-0.17, -0.30, f(-0.30) + 0.02))]
    # where he would get down, if it did: a town of domes, and the cloud he came through
    s += [cloud(0.95) + p(-0.48, -0.42, 0.62), cloud(0.70) + p(0.52, 0.35, 0.72), tower(0.150, 0.26, 16) + p(0, 0, 0)] + [tower(0.036, 0.46, 8) + p(0.27 * math.cos(t), 0.27 * math.sin(t), 0) for t in around(4, 0.4)] + [M.tube([p(0.36 * math.cos(t), 0.36 * math.sin(t), 0.05) for t in around(8, 0.4)], 0.035, 0.10, up=(0, 0, 1.0), closed=True), ring(0.94, 0.013, z, 60)]
    house = M.join(box((-0.075, -0.065, 0), (0.075, 0.065, 0.13)), M.place(lathe([(0.055, 0), (0.050, 0.03), (0.030, 0.055), (0.004, 0.066)], 10), None, (0, 0, 0.13)), box((-0.022, 0.060, 0), (0.022, 0.072, 0.075))); palm = M.join(M.tube(soft([(0, 0, 0), (0.02, 0, 0.12), (0.05, 0, 0.23)], 3), 0.028, sides=6), *(M.tube(soft([(0.05, 0, 0.23), (0.05 + 0.07 * math.cos(t), 0.07 * math.sin(t), 0.27), (0.05 + 0.13 * math.cos(t), 0.13 * math.sin(t), 0.21)], 3), 0.040, 0.010, up=(0, 0, 1.0), taper=lambda q: 1.0 - 0.7 * q) for t in around(6)))
    waver = M.join(walker(None, 1.2), M.tube([(0.03, 0.0, 0.15), (0.07, 0.02, 0.21), (0.06, 0.03, 0.27)], 0.017)); jar = lathe([(0.030, 0), (0.066, 0.06), (0.060, 0.11), (0.026, 0.14), (0.036, 0.165), (0.026, 0.165), (0.004, 0.13)], 11)
    return still(*s), [troop(lambda k: (house, palm, tower(0.040, 0.17, 9), waver, house, jar)[k % 6] * 1.12, 18, 0.92, z, 1.0, 6)]


def whichofus():
    """One of them is talking. Neither of them is absolutely sure which."""
    z = -0.86; p = at(z); s = []
    # the stool, and him on it, looking at the audience and not moving his lips
    s += [lathe([(0.150, 0.50), (0.160, 0.52), (0.155, 0.55), (0.004, 0.555)], 18) + p(-0.06, 0, 0)] + [M.strut(p(-0.06 + 0.09 * math.cos(t), 0.09 * math.sin(t), 0.51), p(-0.06 + 0.20 * math.cos(t), 0.20 * math.sin(t), 0.01), 0.032, sides=6) for t in around(4, 0.78)] + [M.tube([p(-0.06 + 0.160 * math.cos(t), 0.160 * math.sin(t), 0.20) for t in around(12)], 0.020, closed=True)]
    s += [trunk(p(-0.06, 0, 0.56), p(-0.07, 0.01, 1.02), 0.225, 0.150, 0.16, 13), head(p(-0.07, 0.03, 1.135), 0.082)] + legs(p, 0.100, ((-0.13, 0.03, 0.58), (-0.17, 0.27, 0.57), (-0.17, 0.27, 0.23)), ((0.01, 0.03, 0.58), (0.07, 0.28, 0.60), (0.07, 0.30, 0.10))) + [M.tube([p(-0.17, 0.25, 0.20), p(-0.17, 0.32, 0.19), p(-0.17, 0.37, 0.185)], 0.070, 0.055, sides=7), M.tube([p(0.07, 0.27, 0.05), p(0.07, 0.35, 0.035), p(0.07, 0.40, 0.030)], 0.070, 0.055, sides=7)]
    s += [M.tube([p(-0.07 + 0.080 * math.cos(t), 0.03 + 0.080 * math.sin(t), 1.185) for t in np.linspace(math.pi * 0.95, math.pi * 2.05, 9)], 0.034, 0.05, up=(0, 0, 1.0))] + [M.tube(soft([p(-0.07, 0.115, 1.105), p(-0.07 + e * 0.035, 0.112, 1.112), p(-0.07 + e * 0.062, 0.095, 1.098)], 2), 0.015) for e in SIDES] + [M.slab(np.array([(e * 0.004, 0), (e * 0.055, 0.028), (e * 0.055, -0.028)]), 0.018) + p(-0.07, 0.093, 1.015) for e in SIDES]
    s += [flat([(-0.07 + e * 0.012, 0), (-0.07 + e * 0.085, 0.16), (-0.07 + e * 0.060, 0.19), (-0.07 + e * 0.045, 0.16)], 0.016) + p(0, 0.092, 0.82) for e in SIDES]
    s += arms(p, 0.062, ((-0.185, 0.0, 0.98), (-0.30, 0.10, 0.80), (-0.165, 0.27, 0.66))) + [limb(soft([p(0.045, 0.0, 0.98), p(0.19, -0.03, 0.80), p(0.165, 0.10, 0.76)], 3), 0.062, 0.2, 8)]
    # the other one: a head too big, a jaw on a hinge, eyes that have seen the contract
    d = lambda x, y, h: p(0.130 + x, 0.20 + y, 0.665 + h)
    s += [trunk(d(0, 0, 0), d(0, 0, 0.26), 0.150, 0.105, 0.1, 11), M.strut(d(0, 0, 0.24), d(0, 0, 0.32), 0.050, sides=8), ball(d(0, 0.0, 0.435), (0.108, 0.105, 0.110), 2), ball(d(0, 0.020, 0.360), (0.078, 0.092, 0.040), 2), ball(d(0, 0.112, 0.425), (0.022,) * 3, 1)] + [ball(d(e * 0.044, 0.088, 0.465), (0.030, 0.026, 0.034), 1) for e in SIDES] + [M.tube([d(e * 0.020, 0.105, 0.512), d(e * 0.048, 0.098, 0.532), d(e * 0.078, 0.080, 0.520)], 0.016) for e in SIDES] + [M.strut(d(e * 0.048, 0.092, 0.415), d(e * 0.048, 0.098, 0.350), 0.010) for e in SIDES] + [ball(d(e * 0.108, 0, 0.430), (0.018, 0.026, 0.032), 1) for e in SIDES]
    s += [lathe([(0.118, 0.0), (0.122, 0.012), (0.074, 0.020), (0.070, 0.115), (0.006, 0.120)], 14) @ lean(-8, 12).T + d(0.018, -0.01, 0.520), M.tube([d(0.095 * math.cos(t), 0.004 + 0.080 * math.sin(t), 0.275) for t in around(14)], 0.020, 0.034, up=(0, 0, 1.0), closed=True)]
    s += legs(d, 0.056, ((-0.035, 0.04, 0.02), (-0.040, 0.18, 0.02), (-0.045, 0.21, -0.20)), ((0.035, 0.04, 0.02), (0.045, 0.18, 0.02), (0.055, 0.21, -0.20))) + [M.tube([d(x, 0.19, -0.215), d(x, 0.26, -0.222), d(x, 0.29, -0.224)], 0.058, 0.044, sides=7) for x in (-0.045, 0.055)] + arms(d, 0.040, ((0.078, 0, 0.22), (0.165, 0.05, 0.20), (0.190, 0.10, 0.33)), ((-0.078, 0, 0.22), (-0.130, 0.08, 0.14), (-0.075, 0.15, 0.10)))
    # his case, open, where he sleeps; a microphone; a glass of water nobody has drunk
    s += [box(p(0.36, -0.42, 0), p(0.76, -0.16, 0.13)), M.place(box((-0.20, 0, 0), (0.20, 0.035, 0.26)), lean(14, 0), p(0.56, -0.43, 0.12)), ball(p(0.56, -0.29, 0.135), (0.150, 0.095, 0.035), 1)] + [M.strut(p(x, -0.155, 0.0), p(x, -0.155, 0.13), 0.030, 0.014) for x in (0.44, 0.68)]
    s += [lathe([(0.100, 0), (0.090, 0.018), (0.012, 0.025), (0.012, 0.92), (0.004, 0.92)], 12) + p(-0.38, 0.46, 0), M.strut(p(-0.38, 0.46, 0.90), p(-0.30, 0.44, 1.00), 0.016), ball(p(-0.28, 0.43, 1.02), (0.034, 0.034, 0.042), 1)] + [lathe([(0.14, 0.40), (0.14, 0.42), (0.02, 0.425)], 14) + p(-0.52, -0.05, 0), M.strut(p(-0.52, -0.05, 0), p(-0.52, -0.05, 0.41), 0.030, sides=6), lathe([(0.10, 0), (0.02, 0.03)], 10) + p(-0.52, -0.05, 0), lathe([(0.034, 0.425), (0.042, 0.53), (0.036, 0.53), (0.028, 0.44), (0.004, 0.44)], 10) + p(-0.52, -0.05, 0)]
    s += [lathe([(0.70, 0), (0.70, 0.022), (0.02, 0.024)], 34) + p(0, 0, -0.022)] + [lathe([(0.034, 0), (0.046, 0.05), (0.004, 0.05)], 8) + p(0.67 * math.cos(t), 0.67 * math.sin(t), 0) for t in np.linspace(0.45, math.pi - 0.45, 9)] + [ring(0.94, 0.013, z, 60)]
    seat = lambda who: M.join(who, box((-0.060, -0.065, 0), (0.060, -0.045, 0.20)), box((-0.060, -0.055, 0), (0.060, 0.045, 0.060)))
    a, b, c = (seat(yaw(m, 0, (0, 0, 0.060))) for m in (seated(None, 1.15), seated("hat", 1.15), M.join(cat(1.1))))
    small = M.join(M.strut((0, 0, 0), (0, 0, 0.11), 0.060, sides=8), ball((0, 0, 0.165), (0.056, 0.055, 0.058), 1), ball((0, 0.052, 0.165), (0.013,) * 3, 0), lathe([(0.060, 0.205), (0.036, 0.210), (0.034, 0.262), (0.004, 0.264)], 9), *(M.tube([(e * 0.028, 0, 0.085), (e * 0.075, 0.02, 0.10), (e * 0.085, 0.03, 0.155)], 0.018) for e in SIDES))
    return still(*s), [troop(lambda k: yaw((a, b, a, small, c, b)[k % 6], math.pi / 2) * 1.12, 20, 0.90, z, 1.0, 4)]


def probablysour():
    """He would like it noted that he only came over for the exercise."""
    z = -0.86; p = at(z); s = []
    # the vine: two posts, a trellis, a trunk that has gone up and along, bunches and leaves
    s += [M.strut(p(x, y, 0), p(x, y, 1.50), 0.034, sides=6) for x in (-0.34, 0.34) for y in (-0.22, 0.30)] + [M.strut(p(x, -0.32, 1.50), p(x, 0.42, 1.50), 0.032) for x in (-0.34, 0, 0.34)] + [M.strut(p(-0.44, y, 1.53), p(0.44, y, 1.53), 0.028) for y in (-0.26, -0.10, 0.06, 0.22, 0.36)]
    s += [M.tube(soft([p(-0.40, -0.26, 0), p(-0.30, -0.32, 0.35), p(-0.42, -0.24, 0.75), p(-0.32, -0.28, 1.15), p(-0.36, -0.18, 1.50), p(-0.10, 0.02, 1.58), p(0.20, 0.10, 1.56), p(0.40, 0.30, 1.58)], 4), 0.075, sides=7, taper=lambda t: 1.2 - 0.8 * t)]
    bunch = lambda x, y, h, k: [M.strut(p(x, y, 1.52), p(x, y, h), 0.012)] + [ball(p(x + r * math.cos(t + j), y + r * math.sin(t + j), h - 0.045 * k * j), (0.027 * k,) * 3, 1) for j, (r, n) in enumerate(((0.030 * k, 3), (0.050 * k, 5), (0.036 * k, 4), (0.016 * k, 2))) for t in around(n)] + [ball(p(x, y, h - 0.045 * k * 4), (0.024 * k,) * 3, 1)]
    for x, y, h, k in ((0.02, 0.20, 1.40, 1.15), (0.24, 0.02, 1.38, 0.95), (-0.20, 0.10, 1.38, 0.9), (0.14, -0.18, 1.40, 0.85)): s += bunch(x, y, h, k)
    leaf = flat([(0, -0.02), (0.05, -0.05), (0.085, 0.0), (0.060, 0.025), (0.085, 0.07), (0.03, 0.065), (0, 0.115), (-0.03, 0.065), (-0.085, 0.07), (-0.060, 0.025), (-0.085, 0.0), (-0.05, -0.05)], 0.012)
    s += [M.place(leaf, lean(a, b), p(x, y, h)) for x, y, h, a, b in ((-0.30, -0.14, 1.60, 60, 20), (-0.12, 0.10, 1.62, 70, -20), (0.10, -0.02, 1.62, 60, 30), (0.28, 0.24, 1.61, 75, 0), (0.42, 0.10, 1.50, 10, 40), (-0.44, 0.10, 1.48, 10, -30), (0.36, -0.24, 1.56, 40, 10), (-0.36, 0.34, 1.52, 20, 30), (-0.42, -0.24, 0.95, 20, 20), (-0.30, -0.36, 0.55, 10, -20))]
    # the fox, all the way up on two legs and still that much short
    b = lambda x, y, h: p(0.03 + x, y, h)
    s += [M.tube(soft([b(0, -0.16, 0.42), b(0, -0.10, 0.56), b(0, -0.01, 0.74), b(0, 0.05, 0.90)], 4), 0.190, 0.200, up=(1.0, 0, 0), sides=11, taper=lambda t: np.interp(t, (0, 0.2, 0.55, 0.85, 1), (0.75, 1.05, 0.82, 1.0, 0.70)))]
    s += [M.tube([b(0, 0.05, 0.88), b(0, 0.07, 0.99), b(0, 0.10, 1.04)], 0.120, sides=9), ball(b(0, 0.10, 1.065), (0.088, 0.085, 0.076), 2), M.tube([b(0, 0.14, 1.080), b(0, 0.22, 1.135), b(0, 0.28, 1.175)], 0.085, 0.070, sides=8, taper=lambda t: 1.0 - 0.62 * t), ball(b(0, 0.290, 1.185), (0.018,) * 3, 1)] + [cone(b(e * 0.052, 0.055, 1.110), b(e * 0.088, 0.015, 1.230), 0.038, 5) for e in SIDES] + [ball(b(e * 0.050, 0.150, 1.125), (0.014,) * 3, 1) for e in SIDES] + [cone(b(e * 0.070, 0.09, 1.045), b(e * 0.130, 0.06, 1.000), 0.030, 5) for e in SIDES]
    s += [limb(soft([b(e * 0.075, 0.03, 0.86), b(e * 0.120, 0.16, 0.95), b(e * 0.060, 0.20 + 0.02 * e, 1.15 + 0.06 * e)], 3), 0.062, 0.35, 8) for e in SIDES] + [limb(soft([b(e * 0.070, -0.14, 0.50), b(e * 0.120, 0.05, 0.36), b(e * 0.110, -0.13, 0.17), b(e * 0.110, -0.06, 0.045)], 4), 0.105, 0.50, 8) for e in SIDES] + [M.tube([b(e * 0.110, -0.08, 0.045), b(e * 0.110, 0.0, 0.026), b(e * 0.110, 0.06, 0.022)], 0.058, 0.044, sides=7) for e in SIDES]
    s += [M.tube(soft([b(0, -0.21, 0.44), b(0.04, -0.36, 0.36), b(0.10, -0.52, 0.42), b(0.10, -0.60, 0.62), b(0.06, -0.58, 0.76)], 4), 0.150, sides=9, taper=lambda t: np.interp(t, (0, 0.3, 0.7, 1), (0.35, 0.85, 1.05, 0.10)))]
    s += [lathe([(0.60, 0), (0.55, 0.020), (0.02, 0.026)], 24) + p(0, 0, -0.022), ring(0.94, 0.013, z, 60)] + [ball(p(x, y, 0.028), (0.024,) * 3, 1) for x, y in ((0.20, 0.22), (0.28, 0.14), (-0.14, 0.30), (0.02, 0.40))] + [M.join(box((-0.10, -0.08, 0), (0.10, 0.08, 0.10)), *(ball((a, c, 0.115), (0.026,) * 3, 0) for a in (-0.06, 0, 0.06) for c in (-0.04, 0.04))) + p(0.40, -0.40, 0)]
    vine = M.join(M.strut((0, 0, 0), (0, 0, 0.27), 0.022, sides=5), M.strut((-0.11, 0, 0.23), (0.11, 0, 0.23), 0.016), M.tube(soft([(0.02, 0, 0), (-0.02, 0.01, 0.12), (0.02, 0, 0.22), (0.10, 0, 0.245)], 3), 0.022), *(ball((x + dx, 0.012, 0.185 - 0.030 * j), (0.019,) * 3, 0) for x in (-0.07, 0.07) for j, dxs in enumerate(((-0.018, 0.018), (-0.012, 0.012), (0,))) for dx in dxs), *(M.place(leaf * 0.55, lean(20, 0), (x, 0, 0.245)) for x in (-0.05, 0.05)))
    fox = M.join(body([(-0.10, 0.026, 0.030, 0.090), (-0.05, 0.042, 0.044, 0.088), (0.05, 0.036, 0.042, 0.092), (0.085, 0.026, 0.030, 0.110)], 8), ball((0, 0.110, 0.140), (0.036, 0.036, 0.032), 1), cone((0, 0.130, 0.135), (0, 0.195, 0.125), 0.020, 5), *(cone((e * 0.020, 0.10, 0.160), (e * 0.030, 0.095, 0.205), 0.014, 4) for e in SIDES), *(M.strut((e * 0.026, y, 0.07), (e * 0.026, y, 0), 0.020) for e in SIDES for y in (-0.07, 0.055)), M.tube(soft([(0, -0.10, 0.095), (0, -0.17, 0.10), (0, -0.23, 0.15)], 3), 0.055, sides=6, taper=lambda t: 0.5 + 1.2 * t * (1 - t) * 2 - 0.3 * t))
    picker = M.join(walker("hat", 1.2), M.place(lathe([(0.040, 0), (0.055, 0.09), (0.046, 0.09), (0.004, 0.03)], 8), None, (0, -0.065, 0.10)))
    return still(*s), [troop(lambda k: (vine, vine, picker, vine, fox)[k % 5] * 1.12, 20, 0.92, z, 1.0, 5)]


def otherside():
    """They have come four hundred miles to photograph her. She is behind them."""
    z = -0.62; p = at(z); s = []
    # three humps, a tail, a neck as long as a story
    hump = lambda y, r, h, w: [M.tube(soft([p(0.10 * math.sin(3 * y), y - r, -0.05), p(0.10 * math.sin(3 * y), y - 0.62 * r, 0.72 * h), p(0.10 * math.sin(3 * y), y, h), p(0.10 * math.sin(3 * y), y + 0.62 * r, 0.72 * h), p(0.10 * math.sin(3 * y), y + r, -0.05)], 4), w, sides=11)]
    s += hump(-0.12, 0.17, 0.25, 0.170) + hump(-0.46, 0.13, 0.17, 0.120) + [M.tube(soft([p(-0.10, -0.68, -0.04), p(-0.11, -0.73, 0.14), p(-0.09, -0.77, 0.24)], 3), 0.070, sides=7, taper=lambda t: 1.0 - 0.5 * t), M.place(flat([(0, -0.03), (0.09, 0.06), (0.03, 0.05), (0, 0.08), (-0.03, 0.05), (-0.09, 0.06)], 0.022), lean(20, 0), p(-0.09, -0.77, 0.24))]
    s += [M.tube(soft([p(0.03, 0.17, -0.05), p(0.03, 0.17, 0.25), p(0.02, 0.24, 0.55), p(0.0, 0.18, 0.86), p(-0.02, 0.20, 1.08), p(-0.03, 0.29, 1.17)], 5), 0.200, sides=12, taper=lambda t: 1.15 - 0.52 * t)]
    n = lambda x, y, h: p(-0.03 + x, 0.30 + y, 1.17 + h)
    s += [ball(n(0, 0.0, 0.01), (0.082, 0.095, 0.074), 2), M.tube([n(0, 0.04, 0.0), n(0, 0.15, -0.025), n(0, 0.22, -0.035)], 0.130, 0.095, sides=9, taper=lambda t: 1.0 - 0.20 * t), ball(n(0, 0.225, -0.035), (0.058, 0.040, 0.044), 1)] + [ball(n(e * 0.060, 0.045, 0.045), (0.022,) * 3, 1) for e in SIDES] + [M.tube([n(e * 0.032, -0.02, 0.06), n(e * 0.040, -0.03, 0.12)], 0.016) for e in SIDES] + [ball(n(e * 0.041, -0.032, 0.130), (0.020,) * 3, 1) for e in SIDES] + [M.tube(soft([n(-0.055, 0.17, -0.055), n(0, 0.258, -0.060), n(0.055, 0.17, -0.055)], 3), 0.012)] + [ball(n(e * 0.022, 0.255, -0.015), (0.009,) * 3, 0) for e in SIDES]
    s += [lathe([(0.105, 0), (0.115, 0.020), (0.070, 0.055), (0.004, 0.066)], 14) @ lean(-6, 10).T + n(0.004, -0.030, 0.130), ball(n(0.015, -0.030, 0.205), (0.026,) * 3, 1), cone(n(-0.10, -0.03, 0.14), n(-0.17, -0.04, 0.24), 0.018, 5)]
    s += [M.tube([p(0.02 + 0.125 * math.cos(t), 0.225 + 0.125 * math.sin(t), 0.42 + 0.03 * math.sin(t)) for t in around(16)], 0.070, 0.055, up=(0, 0, 1.0), closed=True, sides=6), M.tube(soft([p(0.13, 0.28, 0.42), p(0.18, 0.30, 0.30), p(0.16, 0.32, 0.17)], 3), 0.075, 0.022, up=(1.0, 0, 0))] + [M.strut(p(0.16 + 0.014 * j, 0.31 + 0.02 * j, 0.17), p(0.165 + 0.018 * j, 0.32 + 0.025 * j, 0.12), 0.010) for j in (-1, 0, 1)]
    s += [M.slab(np.array([(-0.045, 0), (0.045, 0), (0, 0.070)]), 0.020) @ np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]]) + p(x, y, h) for x, y, h in ((-0.02, -0.12, 0.325), (-0.04, -0.21, 0.29), (0.0, -0.03, 0.285), (-0.10, -0.46, 0.220), (-0.095, -0.53, 0.18))]
    # the boat, the two in it, and which way they are looking
    b = lambda x, y, h: p(0.46 + x, 0.10 + y, h)
    s += [M.skin([np.array([b(w * 0.5, y, 0.12 + l), b(w * 0.35, y, 0.015 + 0.5 * l), b(-w * 0.35, y, 0.015 + 0.5 * l), b(-w * 0.5, y, 0.12 + l)])[::-1] for w, y, l in ((0.10, -0.34, 0.03), (0.21, -0.20, 0.0), (0.24, 0.0, 0.0), (0.20, 0.20, 0.005), (0.03, 0.37, 0.05))][::-1])] + [M.strut(b(-0.11, y, 0.125), b(0.11, y, 0.125), 0.050, 0.014, up=(0, 0, 1.0)) for y in (-0.12, 0.10)]
    s += [yaw(M.join(trunk(np.array([0, 0, 0.0]), np.array([0, 0.01, 0.19]), 0.110, 0.080, 0.15, 10), head(np.array([0, 0.02, 0.255]), 0.044), *arms(lambda x, y, h: np.array([x, y, h]), 0.036, *w), *legs(lambda x, y, h: np.array([x, y, h]), 0.050, *(((e * 0.03, 0.02, 0.01), (e * 0.045, 0.11, 0.02), (e * 0.045, 0.12, -0.09)) for e in SIDES)), *g), -math.pi / 2, b(0, y, 0.135)) for y, w, g in ((-0.12, tuple(((e * 0.055, 0, 0.17), (e * 0.105, 0.05, 0.14), (e * 0.045, 0.10, 0.24)) for e in SIDES), (box((-0.050, 0.075, 0.225), (0.050, 0.120, 0.290)), M.strut((0, 0.115, 0.258), (0, 0.165, 0.258), 0.044, sides=9), box((-0.02, 0.080, 0.288), (0.02, 0.110, 0.308)))), (0.10, (((0.055, 0, 0.17), (0.12, 0.08, 0.17), (0.13, 0.20, 0.24)), ((-0.055, 0, 0.17), (-0.09, 0.05, 0.10), (-0.05, 0.11, 0.05))), (lathe([(0.078, 0.280), (0.046, 0.288), (0.040, 0.330), (0.004, 0.334)], 10),)))]
    s += [M.strut(b(-0.22, 0.30, 0.02), b(0.10, 0.14, 0.17), 0.016)] + [M.tube([p(x + k * a * math.cos(t), y + k * c * math.sin(t), 0.004) for t in around(26)], 0.014, 0.010, up=(0, 0, 1.0), closed=True) for x, y, a, c in ((0.03, 0.17, 0.17, 0.15), (-0.05, -0.29, 0.13, 0.36), (0.46, 0.10, 0.17, 0.42)) for k in (1.0, 1.28)]
    s += [ring(0.72, 0.012, z, 52), ring(0.94, 0.013, z, 60)]
    pine = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    castle = M.join(box((-0.085, -0.05, 0), (0.085, 0.05, 0.12)), *(M.join(lathe([(0.036, 0), (0.036, 0.19), (0.046, 0.19), (0.046, 0.215), (0.004, 0.215)], 8)) + np.array([x, y, 0]) for x in (-0.085, 0.085) for y in (-0.05, 0.05)), *(box((x - 0.012, 0.030, 0.12), (x + 0.012, 0.05, 0.145)) for x in (-0.04, 0, 0.04)))
    piper = M.join(walker(None, 1.2), M.place(lathe([(0.058, 0), (0.034, 0.055)], 9), None, (0, 0, 0.065)), ball((0.045, 0.03, 0.135), (0.030, 0.042, 0.030), 1), *(M.strut((0.045, 0.01, 0.15), (0.060 + 0.025 * j, -0.03, 0.27), 0.011) for j in range(3)))
    sheep = M.join(ball((0, 0, 0.085), (0.052, 0.072, 0.048), 1), ball((0, 0.080, 0.105), (0.024, 0.030, 0.026), 1), *(M.strut((e * 0.026, y, 0.05), (e * 0.026, y, 0), 0.016) for e in SIDES for y in (-0.04, 0.04))); sign = M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.020), box((-0.085, -0.008, 0.12), (0.085, 0.008, 0.21)), M.tube([(-0.055, 0.012, 0.145), (-0.03, 0.012, 0.18), (0.0, 0.012, 0.145), (0.03, 0.012, 0.18), (0.055, 0.012, 0.145)], 0.012))
    return still(*s), [troop(lambda k: (pine, pine, sheep, castle, pine, piper, pine, sign)[k % 8] * 1.12, 24, 0.90, z, 1.0, 5)]


def cloudynine():
    """Somebody has been burning the wrong sort of goat."""
    z = -0.80; p = at(z); s = []
    s += [cloud(2.3) + p(0, -0.02, 0.62)] + [ball(p(0.36 * math.cos(t), 0.30 * math.sin(t), 0.60 + 0.03 * math.sin(3 * t)), (0.19, 0.17, 0.125), 2) for t in around(9)] + [ball(p(0.02, -0.02, 0.63), (0.27, 0.24, 0.12), 2)]
    # him: a sheet, a beard with weather in it, a bolt in one hand and the next one ready
    s += [trunk(p(0, -0.02, 0.74), p(0, 0.0, 1.20), 0.280, 0.180, 0.12, 14), head(p(0, 0.05, 1.330), 0.088)] + [M.tube(soft([p(0.05, 0.0, 1.21), p(0.12, 0.06, 1.12), p(-0.02, 0.10, 0.98), p(-0.10, 0.09, 0.84)], 4), 0.050, 0.022, up=(0, 1.0, 0))]
    s += [ball(p(0.075 * math.cos(t), 0.02 + 0.080 * math.sin(t), 1.390 + 0.02 * math.sin(2 * t)), (0.040,) * 3, 1) for t in around(8)] + [ball(p(0, 0.02, 1.420), (0.070, 0.070, 0.045), 1)] + [M.tube(soft([p(x, 0.120 - 0.5 * abs(x), 1.290), p(1.25 * x, 0.160 - 0.4 * abs(x), 1.200), p(1.1 * x, 0.150, 1.125 + 0.9 * abs(x)), p(0.6 * x, 0.185, 1.06 + 0.9 * abs(x))], 3), 0.042, sides=6, taper=lambda t: 1.1 - 0.7 * t) for x in (-0.068, -0.034, 0, 0.034, 0.068)] + [M.tube([p(e * 0.012, 0.150, 1.300), p(e * 0.050, 0.140, 1.288), p(e * 0.080, 0.115, 1.265)], 0.026, taper=lambda t: 1.1 - 0.6 * t) for e in SIDES] + [M.tube([p(e * 0.018, 0.134, 1.352), p(e * 0.050, 0.126, 1.375), p(e * 0.074, 0.100, 1.372)], 0.020) for e in SIDES]
    s += [M.tube([p(0.092 * math.cos(t), 0.04 + 0.092 * math.sin(t), 1.375) for t in np.linspace(-0.4, math.pi + 0.4, 12)], 0.016)] + [M.slab(np.array([(-0.012, 0), (0.012, 0), (0.016, 0.03), (0, 0.055), (-0.016, 0.03)]), 0.010) + p(0.098 * math.cos(t), 0.04 + 0.098 * math.sin(t), 1.375) for t in np.linspace(-0.3, math.pi + 0.3, 9)]
    bolt = lambda k: flat([(-0.02, 0.24), (0.075, 0.24), (0.035, 0.07), (0.095, 0.07), (-0.045, -0.26), (0.000, -0.03), (-0.065, -0.03)], 0.034) * k
    up, dn = p(0.40, 0.02, 1.46), p(-0.36, 0.24, 1.02)
    s += [limb(soft([p(0.145, 0, 1.17), p(0.33, -0.05, 1.22), up], 4), 0.084, 0.25, 9), hand(up, 0.040), limb(soft([p(-0.145, 0, 1.17), p(-0.30, 0.06, 1.02), dn], 4), 0.084, 0.25, 9), hand(dn, 0.038), M.place(bolt(1.15), lean(0, 32), p(0.42, 0.02, 1.49)), M.tube([dn + np.array([0, 0, 0.0]), dn + np.array([-0.02, 0.09, 0.0]), dn + np.array([-0.03, 0.14, -0.02])], 0.024)]
    s += legs(p, 0.120, ((0.08, 0.02, 0.77), (0.14, 0.30, 0.78), (0.15, 0.36, 0.52)), ((-0.08, 0.02, 0.77), (-0.15, 0.29, 0.80), (-0.13, 0.38, 0.56))) + [M.tube([p(x, y - 0.02, h), p(x, y + 0.08, h - 0.02), p(x, y + 0.13, h - 0.025)], 0.075, 0.050, sides=7) for x, y, h in ((0.15, 0.36, 0.49), (-0.13, 0.38, 0.53))]
    # a quiver of more of them, an eagle who has stopped counting, rain, what he has hit so far
    s += [lathe([(0.075, 0), (0.095, 0.17), (0.080, 0.17), (0.060, 0.03), (0.004, 0.03)], 12) + p(0.33, -0.16, 0.70)] + [M.place(bolt(0.55), lean(8 * i, 12 * i), p(0.33 + 0.035 * i, -0.16, 0.92)) for i in (-1, 0, 1)]
    e0 = p(-0.38, -0.10, 0.80); s += [M.place(body([(-0.12, 0.030, 0.014, -0.05), (-0.05, 0.050, 0.050, 0.0), (0.03, 0.062, 0.066, 0.06), (0.09, 0.040, 0.044, 0.13)], 9), lean(35, 0), e0), ball(e0 + np.array([0, 0.015, 0.195]), (0.042,) * 3, 1), M.tube([e0 + np.array([0, 0.045, 0.195]), e0 + np.array([0, 0.085, 0.190]), e0 + np.array([0, 0.098, 0.160])], 0.028, taper=lambda t: 1.0 - 0.6 * t)] + [M.tube([e0 + np.array([e * 0.055, 0.02, 0.13]), e0 + np.array([e * 0.075, -0.05, 0.05]), e0 + np.array([e * 0.040, -0.13, -0.06])], 0.026, 0.090, up=(0, 1.0, 0.4), taper=lambda t: 1.0 - 0.6 * t) for e in SIDES]
    r = np.random.default_rng(3); s += [M.strut(p(x, y, h), p(x, y, h - 0.055), 0.010) for x, y, h in zip(r.uniform(-0.45, 0.45, 34), r.uniform(-0.38, 0.38, 34), r.uniform(0.10, 0.48, 34))] + [M.place(bolt(0.75), None, p(x, y, 0.27)) for x, y in ((0.16, 0.12), (-0.22, -0.10))]
    s += [lathe([(0.55, 0), (0.42, 0.030), (0.02, 0.05)], 22) + p(0, 0, -0.01), ring(0.94, 0.013, z, 60)]
    temple = M.join(box((-0.11, -0.075, 0), (0.11, 0.075, 0.022)), *(M.strut((x, y, 0.02), (x, y, 0.145), 0.024, sides=7) for x in (-0.09, -0.03, 0.03, 0.09) for y in (-0.055, 0.055)), box((-0.11, -0.075, 0.145), (0.11, 0.075, 0.165)), M.slab(np.array([(-0.115, 0), (0.115, 0), (0, 0.065)]), 0.150) + np.array([0, 0, 0.165]))
    runner = M.join(walker(None, 1.2), *(M.tube([(e * 0.03, 0, 0.15), (e * 0.075, 0.01, 0.19), (e * 0.055, 0.01, 0.26)], 0.017) for e in SIDES)); goat = M.join(body([(-0.075, 0.026, 0.030, 0.100), (-0.03, 0.038, 0.042, 0.098), (0.04, 0.034, 0.038, 0.104), (0.07, 0.020, 0.026, 0.125)], 8), ball((0, 0.095, 0.155), (0.022, 0.032, 0.022), 1), cone((0, 0.105, 0.140), (0, 0.105, 0.095), 0.012, 4), *(M.tube([(e * 0.012, 0.085, 0.170), (e * 0.022, 0.060, 0.215), (e * 0.030, 0.025, 0.215)], 0.014, taper=lambda t: 1.0 - 0.6 * t) for e in SIDES), *(M.strut((e * 0.022, y, 0.08), (e * 0.022, y, 0), 0.016) for e in SIDES for y in (-0.055, 0.050)))
    tree = M.join(M.strut((0, 0, 0), (0, 0, 0.13), 0.026, sides=6), ball((0, 0, 0.19), (0.052, 0.052, 0.085), 1))
    return still(*s), [troop(lambda k: (temple, tree, runner, goat, tree, runner)[k % 6] * 1.12, 18, 0.91, z, 1.0, 6)]


def goodboys():
    """One guards, one barks and one has got the ball. They take it in turns."""
    z = -0.86; p = at(z); s = []
    # one body, sitting: a chest like a barrel, haunches, two straight arms
    s += [M.tube(soft([p(0, -0.36, 0.22), p(0, -0.26, 0.36), p(0, -0.10, 0.56), p(0, 0.03, 0.76), p(0, 0.05, 0.90)], 4), 0.400, 0.360, up=(1.0, 0, 0), sides=14, taper=lambda t: np.interp(t, (0, 0.2, 0.5, 0.8, 1.0), (0.70, 1.0, 0.92, 1.08, 0.80)))]
    for e in SIDES:
        s += [ball(p(e * 0.215, -0.20, 0.20), (0.105, 0.200, 0.190), 2), M.tube([p(e * 0.235, -0.12, 0.045), p(e * 0.240, 0.08, 0.040), p(e * 0.240, 0.16, 0.036)], 0.100, 0.075, sides=8), limb(soft([p(e * 0.150, 0.08, 0.74), p(e * 0.165, 0.17, 0.42), p(e * 0.150, 0.20, 0.07)], 4), 0.140, 0.25, 9), ball(p(e * 0.150, 0.245, 0.042), (0.074, 0.100, 0.044), 1)] + [M.strut(p(e * 0.150 + 0.028 * j, 0.325, 0.045), p(e * 0.150 + 0.030 * j, 0.350, 0.018), 0.016) for j in (-1, 0, 1)]
    s += [M.tube(soft([p(0, -0.40, 0.16), p(0.05, -0.58, 0.14), p(0.12, -0.68, 0.30), p(0.08, -0.66, 0.50)], 4), 0.080, sides=7, taper=lambda t: 1.0 - 0.65 * t)]
    # three necks, three collars, three characters
    def one(a, tilt, up, jaw, ears, extra=()):
        c, d = math.cos(a), math.sin(a); base = p(0.13 * d, 0.05 + 0.02 * c, 0.86); tip = p(0.40 * d, 0.05 + 0.26 * c, 1.13 + up)
        o = np.array([math.cos(a + tilt), -math.sin(a + tilt), 0]); v = np.array([math.sin(a + tilt), math.cos(a + tilt), 0]); q = lambda x, y, h: tip + o * x + v * y + np.array([0, 0, h])
        g = [M.tube(soft([base, 0.5 * (base + tip) + np.array([0, -0.02, 0.03]), tip], 4), 0.210, sides=11, taper=lambda t: 1.1 - 0.30 * t), ball(q(0, 0.02, 0.06), (0.112, 0.112, 0.098), 2), M.tube([q(0, 0.07, 0.050), q(0, 0.17, 0.035), q(0, 0.24, 0.030)], 0.125, 0.085, sides=8, taper=lambda t: 1.0 - 0.22 * t), M.tube([q(0, 0.05, 0.0), q(0, 0.14, -0.018 - jaw), q(0, 0.21, -0.012 - 1.7 * jaw)], 0.095, 0.045, sides=7), ball(q(0, 0.250, 0.055), (0.032, 0.022, 0.022), 1)]
        g += [ball(q(e * 0.052, 0.105, 0.110), (0.021,) * 3, 1) for e in SIDES] + ([cone(q(e * 0.070, -0.01, 0.12), q(e * 0.105, -0.03, 0.26), 0.045, 5) for e in SIDES] if ears else [M.tube([q(e * 0.080, 0.0, 0.135), q(e * 0.135, 0.01, 0.100), q(e * 0.145, 0.03, 0.0)], 0.080, 0.026, up=o, taper=lambda t: 1.0 - 0.3 * t) for e in SIDES])
        m = 0.55 * base + 0.45 * tip; k = (tip - base) / np.linalg.norm(tip - base); u = np.cross(k, (0, 1.0, 0.3)); u /= np.linalg.norm(u); w = np.cross(k, u); g += [M.tube([m + 0.108 * (u * math.cos(t) + w * math.sin(t)) for t in around(16)], 0.032, 0.026, up=k, closed=True)] + [cone(m + 0.112 * (u * math.cos(t) + w * math.sin(t)), m + 0.170 * (u * math.cos(t) + w * math.sin(t)), 0.016, 4) for t in around(9)]
        return g + [f(q) for f in extra]
    s += one(0.0, 0.0, 0.20, 0.006, True) + one(1.15, 0.05, 0.06, 0.055, True, tuple((lambda q, x=x, y=y: cone(q(x, y, 0.010), q(x, y, -0.030), 0.011, 4)) for x in (-0.034, 0.034) for y in (0.14, 0.19, 0.225))) + one(-1.15, -0.05, 0.02, 0.040, False, (lambda q: ball(q(0, 0.215, -0.030), (0.052,) * 3, 2),))
    # the chain, the gate he is in front of, a bone each and a sign
    s += [M.tube([p(0.30 + 0.062 * i + 0.030 * math.cos(t), -0.44 + (0.022 * math.sin(t) if i % 2 else 0), 0.030 + (0 if i % 2 else 0.022 * math.sin(t))) for t in around(8)], 0.012, closed=True) for i in range(6)]
    s += [M.join(box((-0.075, -0.075, 0), (0.075, 0.075, 0.05)), lathe([(0.060, 0.05), (0.052, 0.10), (0.046, 1.06), (0.066, 1.10), (0.004, 1.10)], 12), box((-0.075, -0.075, 1.10), (0.075, 0.075, 1.15)), lathe([(0.034, 1.15), (0.062, 1.20), (0.050, 1.20), (0.004, 1.17)], 9), cone((0, 0, 1.18), (0.01, 0, 1.33), 0.036, 6)) + p(e * 0.52, -0.46, 0) for e in SIDES] + [M.strut(p(e * 0.52 - e * 0.09 * i, -0.46, 0), p(e * 0.52 - e * 0.09 * i, -0.46, 0.98 - 0.02 * i), 0.018) for e in SIDES for i in (1, 2, 3)] + [M.strut(p(e * 0.48, -0.46, h), p(e * 0.22, -0.46, h), 0.022) for e in SIDES for h in (0.12, 0.86)]
    bone = M.join(M.strut((0, -0.075, 0.045), (0, 0.075, 0.045), 0.040, sides=7), *(ball((e * 0.026, y, 0.045), (0.034,) * 3, 1) for e in SIDES for y in (-0.090, 0.090)))
    s += [bone * 1.1 + p(x, y, 0) for x, y in ((-0.02, 0.52), (0.44, 0.36), (-0.44, 0.38))] + [ring(0.94, 0.013, z, 60)]
    bowl = M.join(*(lathe([(0.052, 0), (0.044, 0.045), (0.036, 0.045), (0.030, 0.018), (0.004, 0.018)], 10) + np.array([x, 0, 0]) for x in (-0.105, 0, 0.105)))
    shade = M.join(lathe([(0.052, 0.02), (0.044, 0.10), (0.048, 0.18), (0.040, 0.235), (0.004, 0.262)], 9), *(cone((0.036 * math.cos(t), 0.036 * math.sin(t), 0.03), (0.050 * math.cos(t), 0.050 * math.sin(t), -0.0), 0.018, 4) for t in around(6)), *(ball((e * 0.018, 0.042, 0.190), (0.010,) * 3, 0) for e in SIDES), *(M.tube([(e * 0.040, 0.0, 0.14), (e * 0.080, 0.05, 0.15), (e * 0.080, 0.08, 0.12)], 0.020) for e in SIDES))
    ferry = M.join(body([(-0.16, 0.012, 0.030, 0.050), (-0.08, 0.044, 0.030, 0.030), (0.07, 0.044, 0.030, 0.030), (0.17, 0.010, 0.040, 0.065)], 8), yaw(walker("hat", 1.05), 0, (0, -0.07, 0.045)), M.strut((0.045, -0.05, 0.0), (0.035, -0.09, 0.32), 0.011), shade * 0.55 + np.array([0, 0.055, 0.045]))
    return still(*s), [troop(lambda k: (shade, ferry, shade, bowl, bone * 1.2)[k % 5] * 1.12, 15, 0.92, z, 1.0, 6)]


def lovelyday():
    """He has just remarked on how quiet it is."""
    z = -0.86; p = at(z); s = []; T = lean(9, 13); c = p(0.03, 0.02, 1.28); g = lambda x, y, h: c + T @ np.array([x, y, h])
    # the piano, on its way up to the third floor
    rim = [(-0.27, -0.24), (0.27, -0.24), (0.27, 0.02), (0.24, 0.14), (0.14, 0.20), (0.08, 0.28), (0.02, 0.42), (-0.10, 0.48), (-0.22, 0.44), (-0.27, 0.32)]
    lid = lambda t: M.place(flat([(x, -y) for x, y in rim], t), np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]), (0, 0, 0))
    s += [M.place(lid(0.130), T, g(0, 0, 0)), M.place(lid(0.020) * np.array([0.97, 0.97, 1.0]), T @ lean(0, -36), g(-0.055, 0, 0.225)), M.strut(g(0.20, 0.10, 0.065), g(0.115, 0.10, 0.350), 0.014)] + [M.place(box((-0.25, -0.36, -0.045), (0.25, -0.235, -0.005)), T, c)] + [M.place(box((-0.235 + 0.0335 * i, -0.350, -0.005), (-0.207 + 0.0335 * i, -0.250, 0.010)), T, c) for i in range(14)] + [M.place(box((-0.224 + 0.0335 * i, -0.300, 0.010), (-0.206 + 0.0335 * i, -0.250, 0.024)), T, c) for i in range(14) if i % 7 not in (2, 6)]
    s += [M.tube([g(x, y, -0.06), g(x, y, -0.20), g(x, y, -0.30)], 0.062, sides=7, taper=lambda t: 1.0 - 0.4 * t) for x, y in ((-0.21, -0.18), (0.21, -0.18), (-0.13, 0.36))] + [ball(g(x, y, -0.315), (0.026,) * 3, 1) for x, y in ((-0.21, -0.18), (0.21, -0.18), (-0.13, 0.36))] + [M.tube([g(0.0 + 0.03 * e, 0.0, -0.06), g(0.0 + 0.03 * e, 0.0, -0.22)], 0.014) for e in SIDES] + [M.place(box((-0.06, -0.02, -0.25), (0.06, 0.03, -0.22)), T, c)]
    # the slings, the hook, and what is left of the rope
    k = p(0.03, 0.02, 1.80); s += [M.tube([g(x, y, -0.075), g(x * 1.03, y * 1.03, 0.0), k], 0.018, sides=5) for x, y in ((-0.28, -0.12), (0.28, -0.12), (-0.24, 0.38), (0.17, 0.20))] + [M.tube([k + np.array([0.035 * math.cos(t), 0, 0.035 * math.sin(t)]) for t in around(10)], 0.018, closed=True), M.strut(k + np.array([0, 0, 0.03]), k + np.array([0, 0, 0.14]), 0.012)] + [M.tube([k + np.array([0, 0, 0.085]), k + np.array([0.030 * math.cos(t), 0.030 * math.sin(t), 0.11]), k + np.array([0.055 * math.cos(t), 0.055 * math.sin(t), 0.10])], 0.009) for t in around(5)] + [M.tube([k + np.array([0.012 * math.cos(9 * t), 0.012 * math.sin(9 * t), 0.13 + 0.11 * t]) for t in np.linspace(0, 1, 14)], 0.026, sides=5)]
    # him, underneath, on a bench, with the paper; a pigeon who has done the arithmetic
    s += [M.strut(p(-0.36, y, 0.24), p(0.30, y, 0.24), 0.055, 0.020, up=(0, 0, 1.0)) for y in (-0.10, -0.03, 0.04)] + [M.strut(p(-0.36, -0.155, h), p(0.30, -0.155, h), 0.020, 0.055, up=(0, 0, 1.0)) for h in (0.35, 0.43)] + [M.tube(soft([p(x, 0.06, 0.0), p(x, 0.05, 0.22), p(x, -0.13, 0.22), p(x, -0.17, 0.46)], 2), 0.030) for x in (-0.32, 0.26)] + [M.strut(p(x, -0.13, 0.23), p(x, -0.16, 0.0), 0.030) for x in (-0.32, 0.26)]
    q = lambda x, y, h: p(0.08 + x, y, h)
    s += [trunk(q(0, -0.05, 0.25), q(0, -0.07, 0.56), 0.170, 0.115, 0.14, 12), head(q(0, -0.04, 0.655), 0.062), lathe([(0.082, 0), (0.086, 0.010), (0.056, 0.018), (0.052, 0.066), (0.004, 0.070)], 13) + q(0, -0.045, 0.700)] + legs(q, 0.078, ((0.045, 0, 0.27), (0.06, 0.19, 0.29), (0.05, 0.19, 0.05)), ((-0.045, 0, 0.27), (-0.03, 0.20, 0.34), (0.10, 0.27, 0.30))) + [shoe(q(0.05, 0.18, 0.0), 1.0), M.tube([q(0.10, 0.27, 0.285), q(0.145, 0.32, 0.30), q(0.165, 0.34, 0.31)], 0.050, sides=7)]
    s += arms(q, 0.048, ((0.085, -0.05, 0.53), (0.150, 0.05, 0.44), (0.125, 0.155, 0.49)), ((-0.085, -0.05, 0.53), (-0.150, 0.05, 0.44), (-0.125, 0.155, 0.49))) + [M.slab(np.array([(0, 0), (e * 0.155, 0), (e * 0.155, 0.200), (0, 0.200)]), 0.010) @ np.array([[1.0, 0, 0], [-0.25 * e, 1.0, 0], [0, 0, 1.0]]).T + q(0, 0.165, 0.395) for e in SIDES]
    s += [M.join(ball((0, 0, 0.045), (0.034, 0.056, 0.036), 1), ball((0, 0.045, 0.095), (0.022,) * 3, 1), cone((0, 0.062, 0.095), (0, 0.090, 0.092), 0.010, 4), cone((0, -0.04, 0.045), (0, -0.105, 0.035), 0.022, 4)) + p(-0.25, -0.03, 0.25), *(M.join(M.strut((0, 0, 0), (0, 0, 0.52), 0.032, sides=6), lathe([(0.03, 0.52), (0.052, 0.60), (0.004, 0.66)], 7)) + p(x, y, 0) for x, y in ((-0.52, -0.30),)), M.tube([p(0.30 * math.cos(t) + 0.03, 0.22 * math.sin(t) + 0.04, 0.006) for t in around(26)], 0.020, 0.010, up=(0, 0, 1.0), closed=True), lathe([(0.62, 0), (0.60, 0.018), (0.02, 0.020)], 30) + p(0, 0, -0.020), ring(0.94, 0.013, z, 60)]
    note = M.join(ball((0, 0, 0.12), (0.036, 0.016, 0.028), 1), M.strut((0.030, 0, 0.125), (0.030, 0, 0.27), 0.012), M.tube([(0.030, 0, 0.27), (0.075, 0, 0.235), (0.070, 0, 0.195)], 0.018)); pointer = M.join(walker(None, 1.2), M.tube([(0.03, 0.0, 0.15), (0.05, 0.05, 0.20), (0.05, 0.10, 0.27)], 0.017), M.tube([(-0.03, 0.0, 0.15), (-0.075, 0.03, 0.17), (-0.030, 0.045, 0.215)], 0.017))
    van = M.join(box((-0.060, -0.15, 0.040), (0.060, 0.045, 0.190)), box((-0.056, 0.045, 0.040), (0.056, 0.135, 0.130)), *(M.place(lathe([(0.034, -0.012), (0.034, 0.012), (0.004, 0.014)], 10), ROUND, (e * 0.060, y, 0.034)) for e in SIDES for y in (-0.10, 0.085))); front = M.join(box((-0.095, -0.05, 0), (0.095, 0.05, 0.27)), *(box((x - 0.018, 0.048, h), (x + 0.018, 0.060, h + 0.048)) for x in (-0.055, 0.0, 0.055) for h in (0.10, 0.19)), box((-0.020, 0.048, 0), (0.020, 0.060, 0.068)), box((-0.105, -0.06, 0.27), (0.105, 0.06, 0.288)))
    mover = M.join(walker(None, 1.2), M.place(lathe([(0.044, 0), (0.040, 0.02), (0.010, 0.030)], 8), None, (0, 0.006, 0.225)), M.tube(soft([(0.03, 0.02, 0.13), (0.06, 0.07, 0.10), (0.03, 0.13, 0.015), (-0.03, 0.15, 0.010)], 3), 0.013))
    return still(*s), [troop(lambda k: (front, pointer, front, note, van, front, mover)[k % 7] * 1.10, 21, 0.91, z, 1.0, 5)]


def nearlythere():
    """This is the one. He can feel it. He said so yesterday."""
    z = -0.84; p = at(z); s = []
    # the hill, with the road that goes round it and the groove the stone has worn
    H, R = 1.12, 0.72; r = lambda h: R * (1 - h / 1.36) ** 0.92 + 0.02 * math.sin(9 * h)
    s += [lathe([(r(h), h) for h in np.linspace(0, H, 12)] + [(0.004, H + 0.02)], 26) + p(0, 0, 0)]
    way = lambda t, o=0.0, u=0.0: p((r(1.02 * t) + 0.030 + o) * math.cos(3.1 * TAU * t + 0.5), (r(1.02 * t) + 0.030 + o) * math.sin(3.1 * TAU * t + 0.5), 1.02 * t + u)
    s += [M.tube([way(t) for t in np.linspace(0, 0.93, 84)], 0.130, 0.026, up=(0, 0, 1.0)), M.tube([way(t, 0.055, 0.022) for t in np.linspace(0, 0.93, 84)], 0.014, 0.020, up=(0, 0, 1.0))]
    # him, the stone, and the last bit
    a = 0.865; x = way(a, 0.02); y = way(a + 0.012, 0.02); f = y - x; f[2] = 0; f /= np.linalg.norm(f); o = np.cross(f, (0, 0, 1.0)); q = lambda u, v, h: x + o * u + f * v + np.array([0, 0, h + 0.02])
    rock = ball((0, 0, 0), (0.190, 0.185, 0.188), 2); rock = rock * (1 + 0.055 * np.sin(17 * rock[..., :1] + 5) * np.cos(13 * rock[..., 1:2]) * np.cos(11 * rock[..., 2:]))
    s += [rock + q(0, 0.335, 0.215)] + [trunk(q(0, -0.09, 0.225), q(0, 0.085, 0.385), 0.120, 0.090, 0.2, 11), head(q(0, 0.135, 0.420), 0.044, tuple(f)), M.tube([q(0.060 * math.cos(t), -0.085 + 0.02 * math.sin(t), 0.225 + 0.045 * math.sin(t)) for t in around(12)], 0.045, 0.060, up=tuple(f), closed=True)]
    s += legs(q, 0.062, ((0.03, -0.09, 0.22), (0.045, 0.025, 0.13), (0.04, -0.07, 0.02)), ((-0.03, -0.09, 0.22), (-0.045, -0.15, 0.12), (-0.04, -0.29, 0.03))) + arms(q, 0.042, ((0.055, 0.075, 0.375), (0.095, 0.10, 0.30), (0.070, 0.175, 0.275)), ((-0.055, 0.075, 0.375), (-0.095, 0.12, 0.34), (-0.070, 0.190, 0.350)))
    # the flag up there, which he has seen a great many times; a bird; all the stones that got away
    s += [M.strut(p(0, 0, H), p(0, 0, H + 0.42), 0.018), M.slab(np.array([(0, 0), (0.20, 0.055), (0, 0.13)]), 0.014) + p(0, 0, H + 0.28), M.join(ball((0, 0, 0.040), (0.030, 0.050, 0.032), 1), ball((0, 0.042, 0.080), (0.020,) * 3, 1), cone((0, 0.055, 0.080), (0, 0.085, 0.078), 0.010, 4), cone((0, -0.035, 0.045), (0, -0.095, 0.050), 0.020, 4)) + p(0.02, 0.0, H + 0.415)]
    s += [ball(p(0.80 * math.cos(t), 0.80 * math.sin(t), 0.055 * k), (0.066 * k, 0.062 * k, 0.060 * k), 1) for t, k in ((0.2, 1.1), (0.45, 0.8), (1.4, 1.0), (2.6, 1.2), (2.85, 0.8), (3.9, 1.0), (5.1, 1.1), (5.35, 0.7))]
    for t, h, k in ((0.9, 0.10, 1.0), (2.1, 0.42, 0.8), (4.6, 0.12, 1.0), (3.4, 0.52, 0.7)): u = p((r(h) - 0.015) * math.cos(t), (r(h) - 0.015) * math.sin(t), h); s += [M.strut(u, u + np.array([0, 0, 0.09 * k]), 0.020), *(lathe([(0.055 * k - 0.014 * j, 0.06 * k + 0.045 * j * k), (0.004, 0.14 * k + 0.045 * j * k)], 7) + u for j in range(3))]
    s += [M.join(box((-0.045, -0.035, 0), (0.045, 0.035, 0.065)), M.slab(np.array([(-0.055, 0), (0.055, 0), (0, 0.045)]), 0.080) + np.array([0, 0, 0.065])) * k + p((r(h) + 0.018) * math.cos(t), (r(h) + 0.018) * math.sin(t), h) for t, h, k in ((1.5, 0.33, 1.0), (5.3, 0.12, 1.2), (2.9, 0.12, 1.1), (4.1, 0.40, 0.9), (0.3, 0.42, 0.9), (5.9, 0.75, 0.7))]
    s += [ring(0.95, 0.013, z, 60)]
    pusher = M.join(ball((0, 0.105, 0.080), (0.078,) * 3, 1), yaw(M.join(trunk(np.array([0, -0.055, 0.075]), np.array([0, 0.0, 0.155]), 0.055, 0.042, 0.15, 8), ball((0, 0.022, 0.185), (0.026,) * 3, 1), *(M.tube([(e * 0.02, -0.05, 0.08), (e * 0.022, -0.065 - 0.02 * e, 0.04), (e * 0.022, -0.10 - 0.04 * e, 0.006)], 0.022) for e in SIDES), *(M.tube([(e * 0.026, 0.0, 0.145), (e * 0.035, 0.025, 0.12), (e * 0.030, 0.055, 0.11)], 0.016) for e in SIDES)), 0, (0, 0, 0)))
    return still(*s), [troop(lambda k: pusher * 1.15, 14, 0.94, z, 1.0, 9)]


def enguarde():
    """It began over the last biscuit. Nobody can now remember who had the biscuit."""
    z = -0.72; p = at(z); s = []
    def one(e):
        q = lambda x, y, h: p(-e * x, e * (y - 0.50), h); look = (0, float(e), 0); g = []
        g += [trunk(q(0, 0.02, 0.44), q(0, 0.10, 0.80), 0.165, 0.120, 0.22, 12), head(q(0, 0.13, 0.905), 0.066, look), M.tube([q(0.072 * math.cos(t), 0.14 + 0.03, 0.905 + 0.085 * math.sin(t)) for t in around(14)], 0.022, 0.030, up=(0, 1.0, 0), closed=True)] + [M.strut(q(x, 0.205 - 0.6 * abs(x), 0.905 - math.sqrt(max(0, 0.0072 - x * x))), q(x, 0.205 - 0.6 * abs(x), 0.905 + math.sqrt(max(0, 0.0072 - x * x))), 0.007) for x in (-0.045, -0.015, 0.015, 0.045)] + [M.strut(q(-0.070, 0.19, h), q(0.070, 0.19, h), 0.007) for h in (0.865, 0.905, 0.945)]
        g += legs(q, 0.105, ((0.045, 0.04, 0.46), (0.055, 0.32, 0.37), (0.050, 0.33, 0.05)), ((-0.045, 0.00, 0.46), (-0.060, -0.17, 0.27), (-0.060, -0.35, 0.05))) + [M.tube([q(x, y, 0.035), q(x, y + 0.09, 0.028), q(x, y + 0.135, 0.024)], 0.066, 0.050, sides=7) for x, y in ((0.050, 0.31), (-0.060, -0.37))]
        w = q(0.10, 0.37, 0.80); g += [limb(soft([q(0.085, 0.10, 0.77), q(0.125, 0.23, 0.70), w], 3), 0.062, 0.3, 8), hand(w, 0.032), limb(soft([q(-0.085, 0.08, 0.77), q(-0.13, -0.10, 0.80), q(-0.09, -0.17, 0.96)], 3), 0.062, 0.3, 8), hand(q(-0.09, -0.17, 0.97), 0.030)]
        tip = q(0.10 - 0.13, 0.90, 0.93 + 0.05 * e); d = (tip - w) / np.linalg.norm(tip - w); u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u); v = np.cross(d, u); cup = [w + d * a + b * (u * math.cos(t) + v * math.sin(t)) for a, b in ((0.030, 0.070), (0.055, 0.050), (0.066, 0.010)) for t in around(10)]
        g += [M.outward(M.skin([np.array(cup[10 * i:10 * i + 10]) for i in range(3)]) - (w + d * 0.045)) + (w + d * 0.045), M.strut(w - d * 0.06, w + d * 0.04, 0.026, sides=6), M.tube([w + d * 0.05, 0.5 * (w + tip) + np.array([0, 0, 0.025]), tip], 0.015, taper=lambda t: 1.2 - 0.5 * t), ball(tip, (0.014,) * 3, 0)]
        g += [M.tube([q(0.092 * math.cos(t), 0.022 + 0.068 * math.sin(t), 0.475) for t in around(12)], 0.018, 0.030, up=(0, 0, 1.0), closed=True)]
        return g
    s += one(1) + one(-1)
    # the piste, the judge, the biscuit
    s += [box(p(-0.20, -0.96 + 0.09, -0.030), p(0.20, 0.87, -0.004))] + [box(p(-0.20, y - 0.010, -0.004), p(0.20, y + 0.010, 0.004)) for y in (-0.62, -0.25, 0, 0.25, 0.62)]
    j = lambda x, y, h: p(-0.50 + x, y, h); s += [trunk(j(0, 0, 0.42), j(0, 0, 0.78), 0.115, 0.160, 0.12, 12), head(j(0.01, 0, 0.885), 0.062, (1.0, 0, 0)), *(M.tube([j(0, e * 0.045, 0.44), j(0.01, e * 0.050, 0.22), j(0, e * 0.055, 0.03)], 0.075, sides=8, taper=lambda t: 1.0 - 0.3 * t) for e in SIDES), limb(soft([j(0, 0.085, 0.75), j(0.07, 0.16, 0.86), j(0.10, 0.17, 1.05)], 3), 0.050, 0.3, 7), hand(j(0.10, 0.17, 1.06), 0.027), limb(soft([j(0, -0.085, 0.75), j(0.02, -0.17, 0.62), j(0.09, -0.10, 0.52)], 3), 0.050, 0.3, 7)] + [M.tube([j(-0.01, e * 0.055, 0.025), j(0.08, e * 0.060, 0.022)], 0.056, 0.044, sides=7) for e in SIDES]
    b = lambda h: p(0.50, 0, h); s += [lathe([(0.115, 0), (0.095, 0.03), (0.050, 0.06), (0.044, 0.50), (0.090, 0.54), (0.130, 0.56), (0.004, 0.565)], 16) + b(0), ball(b(0.605), (0.150, 0.150, 0.045), 1), M.place(lathe([(0.105, -0.014), (0.110, 0.0), (0.105, 0.014), (0.004, 0.018)], 18), lean(70, 0) , b(0.750))] + [M.place(ball((0, 0, 0), (0.018, 0.018, 0.012), 0), None, b(0.750) + np.array([0.060 * math.cos(t), 0.022, 0.060 * math.sin(t)])) for t in around(5)]
    s += [ring(0.95, 0.013, z, 60)]
    cup = M.join(lathe([(0.050, 0), (0.044, 0.030), (0.012, 0.045), (0.012, 0.080), (0.060, 0.115), (0.072, 0.200), (0.062, 0.200), (0.048, 0.125), (0.004, 0.115)], 12), *(M.tube(soft([(e * 0.066, 0, 0.185), (e * 0.118, 0, 0.170), (e * 0.062, 0, 0.120)], 3), 0.014) for e in SIDES))
    fan = lambda hat: M.join(seated(hat, 1.2) + np.array([0, 0, 0.075]), box((-0.065, -0.060, 0), (0.065, 0.045, 0.075))); mask = M.join(ball((0, 0, 0.115), (0.075, 0.082, 0.095), 1), M.tube([(0.080 * math.cos(t), 0.0, 0.115 + 0.100 * math.sin(t)) for t in around(12)], 0.018, closed=True), box((-0.035, -0.035, 0), (0.035, 0.035, 0.040))); foils = M.join(*(M.join(M.strut((-e * 0.08, 0.008 * e, 0.0), (e * 0.09, 0.008 * e, 0.30), 0.011), M.place(lathe([(0.030, 0), (0.020, 0.014), (0.004, 0.018)], 8), lean(0, 30 * e), (-e * 0.055, 0.008 * e, 0.045))) for e in SIDES))
    return still(*s), [troop(lambda k: yaw((fan(None), fan("hat"), cup, fan(None), foils, fan("hat"), mask)[k % 7], math.pi / 2) * 1.12, 21, 0.92, z, 1.0, 5)]


def allofthem():
    """He was asked if he could manage. He said yes before he had looked."""
    z = -0.90; p = at(z); s = []; plate = lathe([(0.050, 0), (0.105, 0.012), (0.112, 0.022), (0.060, 0.012), (0.004, 0.012)], 14)
    s += [trunk(p(0, 0, 0.52), p(0, -0.03, 0.90), 0.170, 0.125, 0.18, 12), head(p(0, 0.01, 1.005), 0.070), *(M.slab(np.array([(e * 0.004, 0), (e * 0.055, 0.026), (e * 0.055, -0.026)]), 0.018) + p(0, 0.070, 0.905) for e in SIDES), *(M.tube(soft([p(0, 0.075, 0.990), p(e * 0.040, 0.075, 0.982), p(e * 0.075, 0.060, 1.005)], 3), 0.014) for e in SIDES)]
    s += legs(p, 0.095, ((0.05, 0, 0.54), (0.10, 0.17, 0.36), (0.04, 0.02, 0.10)), ((-0.05, 0, 0.54), (-0.07, 0.06, 0.29), (-0.07, -0.02, 0.05))) + [M.tube([p(0.04, 0.0, 0.085), p(0.05, 0.09, 0.10), p(0.05, 0.13, 0.12)], 0.062, 0.048, sides=7), shoe(p(-0.07, -0.03, 0.0), 1.15)] + [M.tube([p(-0.06, 0.055, 0.55), p(-0.03, 0.085, 0.42), p(-0.03, 0.075, 0.27)], 0.180, 0.014, up=(0, 1.0, 0)), M.tube([p(0.098 * math.cos(t), 0.074 * math.sin(t), 0.555) for t in around(14)], 0.020, 0.034, up=(0, 0, 1.0), closed=True)] + [M.tube([p(e * 0.045, -0.075, 0.60), p(e * 0.055, -0.12, 0.45), p(e * 0.045, -0.10, 0.33)], 0.070, 0.016, up=(0, 1.0, 0), taper=lambda t: 1.0 - 0.5 * t) for e in SIDES]
    # a pile on each hand, one on his head, one on a foot, and each of them with its own ideas
    def pile(c, n, a, w, top=None):
        g = []; x = np.array(c, float)
        for i in range(n): x = x + np.array([w * math.sin(0.62 * i + a), w * math.cos(0.50 * i + a), 0.0225]); g.append(M.place(plate, lean(5 * math.sin(i + a), 5 * math.cos(1.3 * i + a)), x))
        return g + ([top + x + np.array([0, 0, 0.022])] if top is not None else [])
    l, r = p(-0.38, 0.10, 0.86), p(0.40, 0.04, 1.00)
    s += [limb(soft([p(-0.095, -0.03, 0.86), p(-0.25, -0.04, 0.72), l], 4), 0.054, 0.25, 8), hand(l, 0.034), limb(soft([p(0.095, -0.03, 0.86), p(0.27, -0.06, 0.82), r], 4), 0.054, 0.25, 8), hand(r, 0.034)]
    tea = M.join(lathe([(0.040, 0), (0.075, 0.05), (0.062, 0.10), (0.022, 0.125), (0.018, 0.145), (0.004, 0.150)], 11), M.tube(soft([(0.06, 0, 0.05), (0.11, 0, 0.07), (0.125, 0, 0.12)], 3), 0.018), M.tube(soft([(-0.055, 0, 0.09), (-0.105, 0, 0.075), (-0.055, 0, 0.035)], 3), 0.013)); glass = M.join(lathe([(0.030, 0), (0.006, 0.010), (0.006, 0.070), (0.034, 0.100), (0.038, 0.145), (0.032, 0.145), (0.004, 0.090)], 9)); fish = M.join(body([(-0.095, 0.008, 0.040, 0.02), (-0.060, 0.010, 0.014, 0.02), (0.0, 0.024, 0.036, 0.022), (0.075, 0.010, 0.014, 0.02)], 7))
    s += pile(l + np.array([0, 0, 0.012]), 15, 0.3, 0.020, tea) + pile(r + np.array([0, 0, 0.012]), 19, 2.2, 0.020, glass) + pile(p(0, 0.005, 1.055), 12, 4.0, 0.016, fish) + pile(p(0.05, 0.135, 0.125), 3, 1.0, 0.010) + [M.place(plate, lean(40, 50), p(0.60, 0.22, 0.95)), M.place(plate, lean(80, 20), p(0.55, 0.30, 0.55)), M.place(plate, lean(-50, 30), p(-0.56, 0.24, 1.10))]
    # the cat; what has already landed; a table still waiting
    s += [yaw(cat(1.7), 0.5, p(0.24, 0.40, 0)), M.join(lathe([(0.20, 0.36), (0.21, 0.385), (0.004, 0.39)], 18), M.skin([np.array([(q * (1 + 0.10 * math.cos(6 * t)) * math.cos(t), q * (1 + 0.10 * math.cos(6 * t)) * math.sin(t), h) for t in around(24)]) for q, h in ((0.235, 0.20), (0.215, 0.375), (0.10, 0.396))]), M.strut((0, 0, 0), (0, 0, 0.36), 0.045, sides=7), lathe([(0.12, 0), (0.03, 0.04)], 10), lathe([(0.024, 0.39), (0.018, 0.50), (0.004, 0.50)], 7), cone((0, 0, 0.50), (0, 0, 0.555), 0.012, 5)) + p(-0.42, -0.36, 0)] + [M.place(flat([(0, 0), (0.085, 0.02), (0.060, 0.075), (0.01, 0.06)], 0.012), lean(80, a), p(x, y, 0.015)) for x, y, a in ((0.45, 0.45, 0), (0.55, 0.38, 60), (0.40, 0.55, 130), (0.56, 0.50, 200))]
    s += [lathe([(0.66, 0), (0.66, 0.018), (0.02, 0.020)], 32) + p(0, 0, -0.020), ring(0.94, 0.013, z, 60)]
    diner = lambda who: M.join(who, lathe([(0.030, 0), (0.014, 0.012), (0.014, 0.115), (0.075, 0.118), (0.075, 0.130), (0.004, 0.130)], 12) + np.array([0, 0.115, 0]), lathe([(0.022, 0.130), (0.046, 0.140), (0.004, 0.137)], 9) + np.array([0, 0.115, 0]), box((-0.045, -0.050, 0), (0.045, 0.030, 0.070)))
    a, b = (diner(seated(h, 1.15) + np.array([0, 0, 0.07])) for h in (None, "hat")); fork = M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.022), M.strut((-0.035, 0, 0.17), (0.035, 0, 0.17), 0.020), *(M.strut((x, 0, 0.17), (x, 0, 0.27), 0.013) for x in (-0.030, -0.010, 0.010, 0.030))); cook = M.join(walker(None, 1.2), lathe([(0.030, 0.225), (0.030, 0.262), (0.050, 0.285), (0.042, 0.318), (0.004, 0.325)], 9), M.tube([(0.03, 0.0, 0.15), (0.07, 0.03, 0.19), (0.06, 0.05, 0.25)], 0.017))
    return still(*s), [troop(lambda k: yaw((a, b, fork, a, cook, b)[k % 6], math.pi / 2) * 1.10, 18, 0.88, z, 1.0, 5)]


def wheelitin():
    """It was on the step this morning with a bow on. It would be rude not to."""
    z = -0.84; p = at(z); s = []
    # the platform, four wheels, and a horse made by somebody with a great many planks
    s += [box(p(-0.27, -0.52, 0.13), p(0.27, 0.52, 0.185))] + [M.join(M.place(lathe([(0.125, -0.024), (0.125, 0.024), (0.004, 0.026)], 18), ROUND, (0, 0, 0)), M.place(lathe([(0.040, -0.040), (0.040, 0.040), (0.004, 0.044)], 9), ROUND, (0, 0, 0))) + p(e * 0.315, y, 0.125) for e in SIDES for y in (-0.36, 0.36)] + [M.strut(p(-0.32, y, 0.125), p(0.32, y, 0.125), 0.040, sides=6) for y in (-0.36, 0.36)]
    B = [(-0.40, 0.150, 0.150), (-0.30, 0.190, 0.200), (0, 0.200, 0.205), (0.24, 0.185, 0.205), (0.36, 0.140, 0.160)]; n = 14
    s += [M.place(body([(y, a, b, 0.0) for y, a, b in B], n), None, p(0, 0, 0.80))] + [M.tube([p(np.interp(y, [b[0] for b in B], [b[1] for b in B]) * 1.02 * math.cos(t), y, 0.80 + np.interp(y, [b[0] for b in B], [b[2] for b in B]) * 1.02 * math.sin(t)) for y in np.linspace(-0.38, 0.34, 7)], 0.022, 0.016, up=(0, 0, 1.0)) for t in around(n, 0.0) if abs(math.cos(t)) > 0.25] + [M.tube([p(1.05 * np.interp(y, [b[0] for b in B], [b[1] for b in B]) * math.cos(t), y, 0.80 + 1.05 * np.interp(y, [b[0] for b in B], [b[2] for b in B]) * math.sin(t)) for t in around(n)], 0.040, 0.020, up=(0, 1.0, 0), closed=True) for y in (-0.28, 0.24)]
    for e in SIDES:
        for y, d in ((-0.30, -0.05), (0.28, 0.04)): s += [M.tube([p(e * 0.125, y, 0.72), p(e * 0.145, y + d, 0.45), p(e * 0.145, y, 0.185)], 0.115, 0.120, sides=6, taper=lambda t: 1.1 - 0.45 * t), box(p(e * 0.145 - 0.060, y - 0.070, 0.185), p(e * 0.145 + 0.060, y + 0.070, 0.235))]
    s += [M.tube([p(0, 0.27, 0.86), p(0, 0.42, 1.07), p(0, 0.50, 1.28)], 0.170, 0.250, up=(1.0, 0, 0), sides=6, taper=lambda t: 1.1 - 0.35 * t), M.tube([p(0, 0.44, 1.31), p(0, 0.60, 1.24), p(0, 0.74, 1.12)], 0.130, 0.150, up=(1.0, 0, 0), sides=6, taper=lambda t: 1.1 - 0.35 * t)] + [cone(p(e * 0.045, 0.43, 1.36), p(e * 0.060, 0.41, 1.50), 0.032, 4) for e in SIDES] + [ball(p(e * 0.070, 0.56, 1.290), (0.020,) * 3, 1) for e in SIDES] + [box(p(-0.020, 0.40 - 0.060 * j - 0.028, 1.34 - 0.095 * j), p(0.020, 0.40 - 0.060 * j + 0.028, 1.44 - 0.095 * j)) for j in range(6)] + [M.tube(soft([p(0, -0.40, 0.86), p(0, -0.52, 0.80), p(0, -0.56, 0.55)], 3), 0.075, sides=6, taper=lambda t: 0.8 + 0.4 * t)]
    s += [M.tube([p(0.072, 0.68, 1.23), p(0, 0.70, 1.255), p(-0.072, 0.68, 1.23), p(-0.060, 0.63, 1.10), p(0.060, 0.63, 1.10)], 0.018, closed=True)]
    # the hatch, the rope ladder, who is on it and who is at the window saying shh; and the bow
    s += [M.place(box((-0.105, -0.10, -0.012), (0.105, 0.0, 0.012)), lean(0, 0), p(0, 0.02, 0.555))] + [M.tube([p(e * 0.060, 0.04, 0.60), p(e * 0.060, 0.05, 0.40), p(e * 0.055, 0.03, 0.19)], 0.012) for e in SIDES] + [M.strut(p(-0.060, 0.045, h), p(0.060, 0.045, h), 0.012) for h in np.linspace(0.23, 0.55, 6)] + [yaw(walker(None, 1.25), math.pi, p(0, 0.085, 0.24))]
    s += [M.tube([p(0.205, y0 + 0.070 * math.cos(t), 0.82 + 0.060 * math.sin(t)) for t in around(12)], 0.020, 0.024, up=(1.0, 0, 0), closed=True) for y0 in (-0.13, 0.08)] + [ball(p(0.225, y0, 0.815), (0.036, 0.036, 0.040), 1) for y0 in (-0.13, 0.08)] + [M.join(lathe([(0.044, 0.0), (0.040, 0.025), (0.012, 0.040)], 9), M.tube([(0, -0.045, 0.030), (0, 0, 0.066), (0, 0.045, 0.020)], 0.020, 0.028, up=(1.0, 0, 0))) + p(0.225, y0, 0.838) for y0 in (-0.13, 0.08)] + [M.tube([p(0.23, 0.11, 0.76), p(0.265, 0.10, 0.775), p(0.268, 0.085, 0.81)], 0.016)]
    s += [M.tube(soft([p(0, -0.02, 1.02), p(e * 0.10, -0.02, 1.13), p(e * 0.17, -0.02, 1.07), p(e * 0.10, -0.02, 1.01), p(0, -0.02, 1.02)], 3), 0.060, 0.016, up=(0, 1.0, 0)) for e in SIDES] + [ball(p(0, -0.02, 1.03), (0.034,) * 3, 1), M.tube([p(0.208 * math.cos(t), -0.02, 0.80 + 0.213 * math.sin(t)) for t in around(20)], 0.055, 0.014, up=(0, 1.0, 0), closed=True)]
    s += [M.tube(soft([p(e * 0.16, 0.52, 0.16), p(e * 0.13, 0.66, 0.07), p(e * 0.09, 0.82, 0.10)], 3), 0.018) for e in SIDES] + [ring(0.95, 0.013, z, 60)]
    guard = M.join(walker(None, 1.25), M.place(lathe([(0.052, 0), (0.046, 0.012), (0.004, 0.020)], 10), AHEAD, (-0.045, 0.05, 0.13)), M.strut((0.050, 0.03, 0.0), (0.050, 0.03, 0.33), 0.011), cone((0.050, 0.03, 0.33), (0.050, 0.03, 0.375), 0.014, 4), M.tube([(0, -0.045, 0.235), (0, 0, 0.275), (0, 0.040, 0.235)], 0.016, 0.030, up=(1.0, 0, 0)))
    wall = M.join(box((-0.135, -0.030, 0), (0.135, 0.030, 0.17)), *(box((x - 0.024, -0.030, 0.17), (x + 0.024, 0.030, 0.205)) for x in (-0.108, -0.036, 0.036, 0.108))); keep = M.join(box((-0.060, -0.060, 0), (0.060, 0.060, 0.27)), *(box((x - 0.016, y - 0.016, 0.27), (x + 0.016, y + 0.016, 0.305)) for x in (-0.044, 0.044) for y in (-0.044, 0.044)), box((-0.012, 0.058, 0.14), (0.012, 0.068, 0.20)))
    return still(*s), [troop(lambda k: yaw((wall, keep, wall, guard)[k % 4], math.pi / 2) * 1.10, 20, 0.92, z, 1.0, 4)]


def onlyawasher():
    """It is a small job. He has brought a small spanner."""
    z = -0.86; p = at(z); s = []
    # the tap: up from the floor, a body, a great wheel on top, a spout and the drop
    s += [M.strut(p(0, -0.22, 0), p(0, -0.22, 0.60), 0.200, sides=14), lathe([(0.175, 0), (0.175, 0.045), (0.115, 0.055), (0.004, 0.056)], 18) + p(0, -0.22, 0), *(lathe([(0.018, 0), (0.018, 0.075), (0.004, 0.08)], 6) + p(0.145 * math.cos(t), -0.22 + 0.145 * math.sin(t), 0.0) for t in around(6)), lathe([(0.110, 0.58), (0.165, 0.64), (0.170, 0.86), (0.120, 0.94), (0.120, 0.97), (0.135, 0.98), (0.135, 1.04), (0.070, 1.07), (0.032, 1.08), (0.032, 1.26), (0.004, 1.26)], 18) + p(0, -0.22, 0)]
    s += [M.tube([p(0.200 * math.cos(t), -0.22 + 0.200 * math.sin(t), 1.235) for t in around(26)], 0.052, sides=8, closed=True), ball(p(0, -0.22, 1.260), (0.056, 0.056, 0.036), 1)] + [M.strut(p(0.04 * math.cos(t), -0.22 + 0.04 * math.sin(t), 1.24), p(0.19 * math.cos(t), -0.22 + 0.19 * math.sin(t), 1.235), 0.032, sides=6) for t in around(5, 0.3)]
    s += [M.tube(soft([p(0, -0.10, 0.76), p(0, 0.10, 0.80), p(0, 0.27, 0.79), p(0, 0.35, 0.70), p(0, 0.35, 0.58)], 5), 0.165, sides=12), lathe([(0.082, 0), (0.104, 0.01), (0.104, 0.055), (0.080, 0.06)], 16) + p(0, 0.35, 0.550), lathe([(0.004, 0), (0.040, 0.030), (0.046, 0.060), (0.026, 0.110), (0.004, 0.165)], 11) + p(0, 0.35, 0.375)]
    # the bucket, which is full; the water, which has been out for a while; a duck in it
    s += [lathe([(0.105, 0.0), (0.150, 0.20), (0.136, 0.20), (0.120, 0.165), (0.004, 0.170)], 18) + p(0, 0.35, 0.010), M.tube([p(0.150 * math.cos(t), 0.35 + 0.05 - 0.09 * math.sin(t), 0.205 + 0.02 - 0.09 * math.sin(t)) for t in np.linspace(math.pi, TAU, 10)], 0.012)] + [M.tube(soft([p(0.140 * math.cos(t), 0.35 + 0.140 * math.sin(t), 0.20), p(0.185 * math.cos(t), 0.35 + 0.185 * math.sin(t), 0.19), p(0.195 * math.cos(t), 0.35 + 0.195 * math.sin(t), 0.03)], 3), 0.036, 0.014) for t in (0.2, 1.3, 2.4, 4.6)] + [lathe([(0.013, 0), (0.016, 0.012), (0.004, 0.034)], 6) + p(x, y, h) for x, y, h in ((0.09, 0.42, 0.28), (-0.10, 0.36, 0.30), (0.05, 0.25, 0.27), (-0.06, 0.46, 0.33))]
    s += [M.skin([np.array([(k * (0.62 + 0.055 * math.sin(5 * t) + 0.04 * math.cos(3 * t)) * math.cos(t), k * (0.62 + 0.055 * math.sin(5 * t) + 0.04 * math.cos(3 * t)) * math.sin(t) + 0.04, h) for t in around(44)]) + p(0, 0, 0) for k, h in ((1.0, -0.016), (0.985, 0.004), (0.4, 0.006))])] + [M.tube([p(x + k * math.cos(t), y + k * math.sin(t), 0.010) for t in around(20)], 0.010, 0.008, up=(0, 0, 1.0), closed=True) for x, y in ((-0.38, 0.16), (0.42, 0.28)) for k in (0.075, 0.13)]
    duck = M.join(ball((0, 0, 0.050), (0.055, 0.080, 0.048), 1), ball((0, 0.052, 0.120), (0.038,) * 3, 1), cone((0, 0.080, 0.115), (0, 0.128, 0.110), 0.020, 5), cone((0, -0.06, 0.06), (0, -0.12, 0.10), 0.024, 4)); s += [duck * 1.25 + p(-0.38, 0.16, 0.0)]
    # the ladder, and him on it, giving it everything
    a, b = p(0.46, -0.24, 0.0), p(0.255, -0.23, 1.06); s += [M.strut(a + np.array([0, e * 0.085, 0]), b + np.array([0, e * 0.075, 0]), 0.026) for e in SIDES] + [M.strut(a + (b - a) * t + np.array([0, -0.085, 0]), a + (b - a) * t + np.array([0, 0.085, 0]), 0.018) for t in np.linspace(0.07, 0.95, 11)]
    q = lambda x, y, h: p(0.385 - y, -0.23 + x, 0.60 + h); s += [trunk(q(0, 0, 0.16), q(0, 0.03, 0.40), 0.130, 0.095, 0.12, 11), head(q(0, 0.06, 0.480), 0.050, (-1.0, 0, 0.2)), M.place(lathe([(0.055, 0), (0.050, 0.030), (0.020, 0.048), (0.004, 0.050)], 10), None, q(0, 0.055, 0.510)), M.tube([q(0, 0.09, 0.525), q(0, 0.135, 0.518)], 0.075, 0.012, up=(0, 0, 1.0))] + legs(q, 0.064, ((0.035, 0, 0.18), (0.045, 0.04, 0.02), (0.045, -0.045, -0.14)), ((-0.035, 0, 0.18), (-0.045, 0.07, 0.10), (-0.045, 0.01, -0.03)))
    s += arms(q, 0.040, ((0.06, 0.03, 0.375), (0.12, 0.10, 0.31), (0.045, 0.175, 0.36)), ((-0.06, 0.03, 0.375), (-0.13, 0.11, 0.36), (-0.030, 0.165, 0.37))) + [M.strut(q(0.05, 0.10, 0.315), q(0.0, 0.225, 0.42), 0.024), M.tube([q(0.0, 0.245, 0.435) + np.array([0.034 * math.cos(t), 0, 0.034 * math.sin(t)]) for t in np.linspace(math.pi * 1.05, math.pi * 2.75, 9)], 0.020)]
    s += [M.join(box((-0.090, -0.045, 0), (0.090, 0.045, 0.080)), M.tube([(-0.06, 0, 0.08), (-0.05, 0, 0.125), (0.05, 0, 0.125), (0.06, 0, 0.08)], 0.014), M.strut((0.04, 0.02, 0.07), (0.07, 0.03, 0.17), 0.016)) + p(-0.42, -0.36, 0), ring(0.94, 0.013, z, 60)]
    bucket = lathe([(0.052, 0), (0.074, 0.115), (0.064, 0.115), (0.056, 0.085), (0.004, 0.088)], 12); wader = M.join(walker("hat", 1.2), *(M.strut((e * 0.028, 0, 0.0), (e * 0.028, 0, 0.055), 0.036, sides=6) for e in SIDES), M.tube([(0.03, 0.0, 0.15), (0.06, 0.05, 0.14), (0.05, 0.10, 0.15)], 0.016), M.tube([(-0.03, 0.0, 0.15), (-0.06, 0.05, 0.14), (-0.05, 0.10, 0.15)], 0.016), lathe([(0.038, 0.10), (0.052, 0.17), (0.044, 0.17), (0.004, 0.14)], 9) + np.array([0, 0.115, 0]))
    drop = lathe([(0.004, 0), (0.040, 0.030), (0.046, 0.062), (0.026, 0.115), (0.004, 0.175)], 10) + np.array([0, 0, 0.05]); wrench = M.join(M.strut((0, 0, 0), (0, 0, 0.20), 0.032, 0.016), M.tube([(0.042 * math.cos(t), 0, 0.240 + 0.042 * math.sin(t)) for t in np.linspace(math.pi * 0.72, math.pi * 2.28, 10)], 0.026, 0.020, up=(0, 1.0, 0))); boat = M.join(flat([(-0.06, 0), (0.06, 0), (0.11, 0.06), (0.025, 0.05), (0, 0.125), (-0.025, 0.05), (-0.11, 0.06)], 0.050))
    return still(*s), [troop(lambda k: (duck * 1.1, bucket, yaw(boat, math.pi / 2), wader, drop, duck * 1.1, wrench)[k % 7] * 1.12, 21, 0.92, z, 1.0, 6)]


WORKING_CROWDPLEASERS = {n: within(f) for n, f in (("Nolanding", nolanding), ("Whichofus", whichofus), ("Probablysour", probablysour), ("Otherside", otherside), ("Cloudynine", cloudynine), ("Goodboys", goodboys), ("Lovelyday", lovelyday),
                                                  ("Nearlythere", nearlythere), ("Afteryou", enguarde), ("Allofthem", allofthem), ("Wheelitin", wheelitin), ("Onlyawasher", onlyawasher))}
