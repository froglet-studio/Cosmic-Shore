"""TWELVE MORE NUCLEI made as those in scenestealers.py are: an owl and a cat in a boat, an egg on a wall, three people in a tub, a spider beside somebody's
tuffet, a moose in a canoe, a man with a very big pole, a fox on a penny-farthing, a snowball with somebody in it, an ostrich and its rider, an ape at a
typewriter, a hedge being cut into a swan and a hippopotamus on a swing."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .bitparts import shoe
from .celebrities import limb, soft
from .creatures import body, outward
from .curtaincalls import around
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import mouse, seated
from .oddities import ROUND
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .scenestealers import bird, leafy
from .standins import trunk
from .sundries import flat
from .toybox import box
from .walkons import arms, cat, legs

EAST = np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])                # what looked along y looks along x


def floor(z, r=0.64):
    """A round piece of ground and the ring the company goes along."""
    p = at(z)
    return [lathe([(r, 0), (0.92 * r, 0.018), (0.02, 0.024)], 28) + p(0, 0, -0.020), ring(0.94, 0.013, z, 60)]


def hull(rows, n=9):
    """A boat's shell from (y, half width, keel height, rim height) rows: the outside, over the rim and the inside."""
    loops = []
    for y, w, k, r in rows:
        t = np.linspace(-0.5 * math.pi, 0.5 * math.pi, n); o = [(w * math.sin(a), y, r - (r - k) * math.cos(a)) for a in t]
        i = [(0.84 * w * math.sin(a), y, r - 0.006 - 0.84 * (r - k) * math.cos(a)) for a in t[::-1]]
        loops.append(np.array(o + i))
    return outward(M.skin(loops))


def ripple(z, *rings):
    """Rings of water."""
    return [ring(r, 0.012, z, 44) for r in rings]


def fishy(size=1.0):
    """A fish, going along y."""
    return M.join(body([(-0.085, 0.006, 0.020, 0.06), (-0.03, 0.020, 0.040, 0.06), (0.03, 0.026, 0.048, 0.06), (0.085, 0.010, 0.016, 0.06)], 8), M.place(M.slab(np.array([(-0.115, 0.060), (-0.150, 0.105), (-0.075, 0.060), (-0.150, 0.015)]), 0.012), np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])), *(ball((e * 0.022, 0.05, 0.070), (0.008,) * 3, 0) for e in SIDES)) * size


def runcible():
    """They took some honey. It has gone everywhere."""
    z = -0.80; p = at(z); s = []
    s += [hull([(y, 0.30 * math.cos(1.46 * y / 0.70) ** 0.7, 0.03 + 0.10 * abs(y / 0.70) ** 3, 0.30 + 0.13 * abs(y / 0.70) ** 2.2) for y in np.linspace(-0.70, 0.70, 15)]) + p(0, 0, 0)]
    s += [M.tube([p(e * 0.30 * math.cos(1.46 * y / 0.70) ** 0.7, y, 0.30 + 0.13 * abs(y / 0.70) ** 2.2) for y in np.linspace(-0.70, 0.70, 15)], 0.040, sides=5) for e in SIDES] + [box((-0.26, y - 0.06, 0.25), (0.26, y + 0.06, 0.285)) + p(0, 0, 0) for y in (-0.34, 0.30)]
    # the mast, a sail, a flag
    s += [M.strut(p(0, 0, 0.06), p(0, 0, 1.52), 0.036, sides=7), M.strut(p(0, -0.36, 0.58), p(0, 0.40, 0.58), 0.026, sides=6), M.strut(p(0, -0.24, 1.36), p(0, 0.28, 1.36), 0.022, sides=6)]
    a = [[p((0.02 + 0.11 * math.sin(math.pi * v)) * math.cos(0.5 * math.pi * u) + 0.02, (0.37 - 0.11 * v) * u + 0.02, 0.59 + 0.76 * v) for u in np.linspace(-1, 1, 9)] for v in np.linspace(0, 1, 7)]
    s += [outward(M.skin([np.array(q + [w + np.array([0.022, 0, 0]) for w in q[::-1]]) for q in a])), M.place(flat([(0, 0), (0.17, 0.045), (0, 0.10)], 0.014), EAST, p(0, 0, 1.43))]
    # the owl, with a small guitar, facing the cat
    o = lambda x, y, h: p(x, -0.36 + y, 0.29 + h)
    s += [ball(o(0, 0, 0.17), (0.125, 0.110, 0.185), 2), ball(o(0, 0.02, 0.37), (0.118, 0.100, 0.095), 2)] + [cone(o(e * 0.070, 0.02, 0.42), o(e * 0.105, 0.03, 0.54), 0.036, 5) for e in SIDES] + [M.place(lathe([(0.052, 0), (0.046, 0.016), (0.022, 0.018), (0.022, 0.030), (0.003, 0.034)], 12), lean(-90, 0), o(e * 0.050, 0.105, 0.385)) for e in SIDES] + [cone(o(0, 0.115, 0.365), o(0, 0.165, 0.325), 0.022, 5)]
    s += [M.place(ball((0, 0, 0), (0.030, 0.080, 0.140), 1), None, o(e * 0.120, 0.03, 0.17)) for e in SIDES] + [M.place(M.join(ball((-0.07, 0, 0), (0.070, 0.026, 0.060), 1), ball((0.02, 0, 0), (0.050, 0.026, 0.046), 1), M.strut((0.06, 0, 0), (0.25, 0, 0.03), 0.024), box((0.24, -0.012, 0.01), (0.29, 0.012, 0.055))), lean(0, -18), o(0.01, 0.140, 0.13))]
    s += [M.place(cat(2.3), lean(0, 0) @ np.diag([-1.0, -1.0, 1.0]), p(0, 0.32, 0.285))]
    # the sea, a jar of honey, a lantern on the bow; behind them: a pig with a ring, a turkey, fish, a moon
    s += ripple(z + 0.10, 0.46, 0.78) + [ring(0.94, 0.013, z, 60)] + [lathe([(0.036, 0), (0.044, 0.02), (0.044, 0.06), (0.030, 0.07), (0.036, 0.075), (0.036, 0.09), (0.003, 0.094)], 9) + p(0.12, 0.06, 0.10)]
    pig = M.join(body([(-0.100, 0.030, 0.034, 0.085), (-0.05, 0.056, 0.058, 0.090), (0.04, 0.054, 0.056, 0.092), (0.085, 0.036, 0.040, 0.100)], 9), ball((0, 0.105, 0.115), (0.044, 0.040, 0.042), 1), M.strut((0, 0.13, 0.110), (0, 0.165, 0.108), 0.036, sides=7), M.tube([(0.020 * math.cos(t), 0.172, 0.088 + 0.020 * math.sin(t)) for t in around(9)], 0.010, up=(0, 1.0, 0), closed=True), *(cone((e * 0.026, 0.10, 0.145), (e * 0.036, 0.115, 0.185), 0.016, 4) for e in SIDES), *(M.strut((e * 0.032, y, 0.06), (e * 0.032, y, 0), 0.022) for e in SIDES for y in (-0.06, 0.055)), M.tube(soft([(0, -0.10, 0.10), (0.02, -0.12, 0.12), (-0.015, -0.135, 0.13), (0.01, -0.15, 0.15)], 3), 0.010))
    turkey = M.join(ball((0, 0, 0.085), (0.048, 0.062, 0.052), 1), M.tube([(0, 0.045, 0.10), (0, 0.075, 0.15), (0, 0.075, 0.185)], 0.024), ball((0, 0.082, 0.195), (0.021,) * 3, 1), cone((0, 0.10, 0.193), (0, 0.128, 0.186), 0.009, 4), *(M.place(M.slab(np.array([(-0.012, 0.02), (0.012, 0.02), (0.020, 0.125), (0, 0.140), (-0.020, 0.125)]), 0.010), lean(0, a), (0, -0.055 - 0.0008 * abs(a), 0.095)) for a in (-75, -50, -25, 0, 25, 50, 75)), *(M.strut((e * 0.018, 0, 0.05), (e * 0.020, 0.01, 0), 0.010) for e in SIDES))
    return still(*s), [troop(lambda k: (pig, fishy(1.0), turkey, fishy(1.15), bird(0.95))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def satonawall():
    """The horses have asked, reasonably, what they are supposed to do."""
    z = -0.86; p = at(z); s = []
    # the wall, course by course; the egg, his belt, bow tie and shoes
    for j in range(6):
        w = 0.225 if j % 2 else 0.150
        s += [box((x + 0.006, -0.105, 0.105 * j), (min(x + 0.225, 0.45) - 0.006, 0.105, 0.105 * j + 0.096)) + p(0, 0, 0) for x in [-0.45, *np.arange(-0.45 + w, 0.44, 0.225)] if min(x + 0.225, 0.45) - x > 0.1 and not (x == -0.45 and w < 0.2)] + ([box((-0.45, -0.105, 0.105 * j), (-0.306, 0.105, 0.105 * j + 0.096)) + p(0, 0, 0)] if w < 0.2 else [])
    s += [box((-0.49, -0.135, 0.63), (0.49, 0.135, 0.685)) + p(0, 0, 0)]
    y = np.linspace(0, 1, 13); s += [lathe([(max(0.300 * math.sin(math.pi * v) ** 0.72 * (1.06 - 0.24 * v), 0.004), 0.80 * v) for v in y], 20) + p(0, 0, 0.665)] + [lathe([(0.292, 0), (0.312, 0.012), (0.312, 0.052), (0.292, 0.064)], 20) + p(0, 0, 0.895), box((-0.045, 0.29, 0.892), (0.045, 0.33, 0.962)) + p(0, 0, 0)]
    s += [M.place(flat([(0, 0.022), (e * 0.105, 0.062), (e * 0.105, -0.062), (0, -0.022)], 0.030), None, p(0, 0.305, 1.030)) for e in SIDES] + [ball(p(0, 0.312, 1.03), (0.026,) * 3, 1)]
    s += [ball(p(e * 0.088, 0.262, 1.235), (0.030, 0.020, 0.040), 1) for e in SIDES] + [M.tube(soft([p(e * 0.04, 0.262, 1.305), p(e * 0.09, 0.240, 1.335), p(e * 0.135, 0.205, 1.310)], 3), 0.018) for e in SIDES] + [ball(p(0, 0.300, 1.180), (0.028, 0.030, 0.024), 1), M.tube([p(0.055 * math.cos(t), 0.296 - 0.012 * math.sin(t), 1.110 + 0.022 * math.sin(t)) for t in around(10)], 0.016, up=(0, 1.0, 0), closed=True)]
    s += legs(p, 0.075, *(((e * 0.11, 0.22, 0.76), (e * 0.13, 0.40, 0.72), (e * 0.13 + 0.03, 0.40 + 0.03 * e, 0.42)) for e in SIDES)) + [shoe(p(e * 0.13 + 0.03, 0.41 + 0.03 * e, 0.375), 1.4) for e in SIDES]
    s += arms(p, 0.058, ((0.255, 0.05, 1.04), (0.43, 0.06, 1.16), (0.47, 0.08, 1.36)), ((-0.255, 0.05, 1.04), (-0.44, 0.04, 1.00), (-0.40, 0.02, 0.72))) + [M.place(lathe([(0.115, 0), (0.115, 0.012), (0.070, 0.018), (0.074, 0.150), (0.004, 0.154)], 14), lean(-6, 12), p(0.02, -0.01, 1.445))]
    s += [M.tube(soft([p(0.10 * e, 0.10, 0.10), p(0.13 * e, 0.115, 0.30), p(0.10 * e + 0.02, 0.112, 0.52)], 3), 0.014) for e in (-3, 3)] + [ball(p(0.10 * e + 0.03 * (-1) ** j, 0.118, 0.14 + 0.09 * j), (0.026, 0.010, 0.022), 1) for e in (-3, 3) for j in range(5)] + [M.place(M.slab(np.array([(-0.15, 0), (0.15, 0), (0.15, 0.12), (-0.15, 0.12)]), 0.018), lean(0, -4), p(0.02, 0.120, 0.18))] + floor(z)
    horse = M.join(body([(-0.120, 0.030, 0.034, 0.165), (-0.06, 0.044, 0.050, 0.165), (0.04, 0.038, 0.046, 0.165), (0.10, 0.030, 0.042, 0.180)], 9), M.tube([(0, 0.09, 0.185), (0, 0.140, 0.265), (0, 0.150, 0.290)], 0.044, 0.056, sides=6, up=(1.0, 0, 0)), M.tube([(0, 0.135, 0.300), (0, 0.185, 0.275), (0, 0.215, 0.250)], 0.034, 0.040, sides=6, up=(1.0, 0, 0)), *(cone((e * 0.012, 0.135, 0.31), (e * 0.016, 0.132, 0.350), 0.010, 4) for e in SIDES), *(M.tube([(e * 0.028, y, 0.15), (e * 0.028, y + 0.02 * e * d, 0.07), (e * 0.028, y - 0.01 * e * d, 0.0)], 0.020) for e in SIDES for y, d in ((-0.085, 1), (0.075, -1))), M.tube([(0, -0.12, 0.185), (0, -0.165, 0.14), (0, -0.17, 0.07)], 0.018)); rider = M.join(horse, M.place(seated("hat", 0.80), None, (0, -0.02, 0.185)), M.strut((0.045, 0.03, 0.24), (0.045, 0.04, 0.47), 0.009), M.slab(np.array([(0.045, 0.40), (0.115, 0.435), (0.045, 0.47)]), 0.010) + np.array([0, 0.04, 0]))
    man = M.join(walker("hat", 1.2), M.strut((0.04, -0.03, 0.06), (0.04, 0.02, 0.36), 0.009))
    return still(*s), [troop(lambda k: (rider, man, man, horse, man)[k % 5] * 1.0, 20, 0.92, z, 1.0, 6)]


def threeofus():
    """One bakes, one butchers, one makes candles. None of them can steer."""
    z = -0.80; p = at(z); s = []
    # the tub: staves, two hoops, handles
    s += [lathe([(0.34, 0.04), (0.43, 0.40), (0.395, 0.40), (0.34, 0.20), (0.004, 0.20)], 26) + p(0, 0, 0)] + [ring(0.36 + 0.225 * (h - 0.04), 0.026, z + h, 32, 0.050) for h in (0.12, 0.32)] + [M.strut(p(0.345 * math.cos(t), 0.345 * math.sin(t), 0.05), p(0.434 * math.cos(t), 0.434 * math.sin(t), 0.40), 0.014) for t in around(18)]
    s += [M.tube(soft([p(e * 0.43, -0.07, 0.39), p(e * 0.46, -0.06, 0.50), p(e * 0.46, 0.06, 0.50), p(e * 0.43, 0.07, 0.39)], 3), 0.030, sides=6) for e in SIDES]
    # the baker, tall hat, a loaf up; the butcher, striped, a string of sausages; the candlestick maker, a candle
    A = around(3, 0.5 * math.pi)
    for i, a in enumerate(A):
        R = np.array([[math.sin(a), math.cos(a), 0], [-math.cos(a), math.sin(a), 0], [0, 0, 1.0]]); c = p(0.17 * math.cos(a), 0.17 * math.sin(a), 0.20); q = lambda x, y, h, R=R, c=c: c + R @ np.array([x, y, h])
        s += [M.place(trunk((0, 0, 0.0), (0, 0.02, 0.52), 0.230, 0.165, 0.10, 12), R, c), head(q(0, 0.035, 0.650), 0.090, (R @ np.array([0, 1.0, 0.1])))] + [ball(q(e * 0.034, 0.118, 0.672), (0.012,) * 3, 0) for e in SIDES]
        if i == 0:
            s += [M.place(lathe([(0.076, 0), (0.076, 0.07), (0.115, 0.11), (0.120, 0.165), (0.080, 0.205), (0.004, 0.215)], 13), R @ lean(-6, 0), q(0, 0.02, 0.715))] + arms(q, 0.062, ((0.125, 0.02, 0.46), (0.25, 0.07, 0.52), (0.27, 0.10, 0.74)), ((-0.125, 0.02, 0.46), (-0.24, 0.10, 0.36), (-0.13, 0.20, 0.30)))
            s += [M.place(ball((0, 0, 0), (0.13, 0.050, 0.048), 2), R @ lean(0, 20), q(0.27, 0.11, 0.80))] + [M.place(box((-0.007, -0.052, -0.01), (0.007, 0.052, 0.052)), R @ lean(0, 20), q(0.27 + 0.05 * j, 0.11, 0.802 - 0.018 * j)) for j in (-1, 0, 1)]
        elif i == 1:
            s += [M.place(lathe([(0.125, 0), (0.125, 0.012), (0.080, 0.018), (0.080, 0.065), (0.004, 0.070)], 14), R @ lean(-6, 0), q(0, 0.02, 0.715)), M.tube(soft([q(-0.055, 0.128, 0.622), q(0, 0.140, 0.634), q(0.055, 0.128, 0.622)], 3), 0.026)] + arms(q, 0.066, ((0.125, 0.02, 0.46), (0.25, 0.08, 0.40), (0.30, 0.13, 0.56)), ((-0.125, 0.02, 0.46), (-0.25, 0.08, 0.40), (-0.30, 0.13, 0.56)))
            s += [M.place(ball((0, 0, 0), (0.048, 0.026, 0.026), 1), R @ lean(0, 50 * math.cos(math.pi * t)), q(0.30 - 0.60 * t, 0.15, 0.56 - 0.20 * math.sin(math.pi * t))) for t in np.linspace(0.03, 0.97, 9)] + [box((-0.07, 0, 0.12), (0.07, 0.02, 0.36)) @ R.T + q(0, 0.092, 0)]
        else:
            s += [M.place(lathe([(0.095, 0), (0.090, 0.03), (0.070, 0.07), (0.004, 0.085)], 12), R @ lean(-10, 0), q(0, 0.015, 0.700)), cone(q(0, 0.095, 0.585), q(0, 0.125, 0.470), 0.055, 6)] + arms(q, 0.062, ((-0.125, 0.02, 0.46), (-0.24, 0.08, 0.50), (-0.24, 0.13, 0.68)), ((0.125, 0.02, 0.46), (0.25, 0.05, 0.34), (0.20, 0.15, 0.24)))
            s += [M.place(lathe([(0.060, 0), (0.060, 0.014), (0.020, 0.024), (0.018, 0.075), (0.034, 0.085), (0.034, 0.100), (0.022, 0.102), (0.022, 0.230), (0.004, 0.234)], 10), None, q(-0.24, 0.14, 0.69)), ball(q(-0.24, 0.14, 0.955), (0.017, 0.017, 0.034), 1)]
    s += ripple(z + 0.15, 0.56, 0.72) + [ring(0.94, 0.013, z, 60)]
    duck = M.join(ball((0, 0, 0.055), (0.060, 0.085, 0.050), 1), ball((0, 0.055, 0.125), (0.042,) * 3, 1), cone((0, 0.085, 0.122), (0, 0.135, 0.115), 0.020, 5), cone((0, -0.06, 0.07), (0, -0.125, 0.115), 0.028, 5)); bun = M.join(ball((0, 0, 0.045), (0.080, 0.080, 0.050), 1), *(M.strut((-0.05, d, 0.090), (0.05, -d, 0.090), 0.012) for d in (-0.045, 0.045)))
    candle = M.join(lathe([(0.065, 0), (0.065, 0.014), (0.024, 0.026), (0.024, 0.19), (0.003, 0.194)], 9), ball((0, 0, 0.225), (0.015, 0.015, 0.032), 1), M.tube([(0.050 + 0.024 * math.cos(t), 0, 0.045 + 0.024 * math.sin(t)) for t in around(8)], 0.010, up=(0, 1.0, 0), closed=True))
    return still(*s), [troop(lambda k: (duck, bun, fishy(1.1), candle, fishy(1.0), bun)[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def besideher():
    """It only wanted to know what whey was."""
    z = -0.86; p = at(z); s = []
    # the tuffet, buttoned, with a fringe; her: a wide skirt, a bonnet, both feet up, the bowl in the air
    s += [lathe([(0.24, 0.05), (0.31, 0.10), (0.33, 0.20), (0.28, 0.28), (0.004, 0.31)], 22) + p(-0.20, 0, 0)] + [ball(p(-0.20 + 0.318 * math.cos(t), 0.318 * math.sin(t), 0.16), (0.022,) * 3, 1) for t in around(12)] + [M.strut(p(-0.20 + 0.255 * math.cos(t), 0.255 * math.sin(t), 0.06), p(-0.20 + 0.262 * math.cos(t), 0.262 * math.sin(t), 0.0), 0.012) for t in around(24)]
    c = p(-0.22, 0, 0.30); q = lambda x, y, h: c + EAST @ np.array([x, y, h])
    s += [M.place(lathe([(0.25, 0), (0.26, 0.03), (0.19, 0.12), (0.115, 0.20), (0.004, 0.22)], 18) * np.array([1.0, 1.08, 1.0]), EAST, c), M.place(trunk((0, 0, 0.16), (0, -0.05, 0.50), 0.165, 0.125, 0.25, 12), EAST, c), head(q(0, -0.045, 0.610), 0.078, (1.0, 0, 0.0))] + [M.tube([q(0.120 * math.cos(t), -0.060 + 0.03 * math.cos(2 * t), 0.625 + 0.120 * math.sin(t)) for t in around(16)], 0.030, 0.050, up=EAST @ np.array([0, 1.0, 0]), closed=True), ball(q(0, -0.095, 0.625), (0.080, 0.095, 0.095), 2)] + [ball(q(e * 0.030, 0.030, 0.630), (0.014,) * 3, 1) for e in SIDES] + [ball(q(0, 0.034, 0.572), (0.013, 0.019, 0.022), 1)]
    s += legs(q, 0.066, *(((e * 0.08, 0.14, 0.09), (e * 0.10, 0.32, 0.17), (e * 0.12, 0.46, 0.20 + 0.06 * e)) for e in SIDES)) + [M.place(shoe((0, 0, 0), 1.15), EAST @ lean(70, 0), q(e * 0.12, 0.47, 0.17 + 0.06 * e)) for e in SIDES] + arms(q, 0.052, *(((e * 0.09, -0.04, 0.46), (e * 0.22, 0.00, 0.54), (e * 0.26, 0.02, 0.72)) for e in SIDES))
    s += [M.place(lathe([(0.045, 0), (0.105, 0.06), (0.110, 0.075), (0.090, 0.075), (0.004, 0.030)], 14), lean(0, 40), p(-0.36, -0.02, 1.28)), M.strut(p(-0.18, 0.13, 1.20), p(-0.04, 0.16, 1.26), 0.014), ball(p(-0.03, 0.163, 1.264), (0.024, 0.020, 0.014), 1)] + [ball(p(x, y, h), (r,) * 3, 1) for x, y, h, r in ((-0.24, 0.0, 1.33, 0.030), (-0.18, 0.02, 1.27, 0.024), (-0.16, -0.04, 1.36, 0.020), (-0.10, 0.0, 1.31, 0.017), (-0.26, -0.06, 1.42, 0.016))]
    # the spider, down on its thread, in a hat, which it is raising
    b = p(0.42, 0, 0.92)
    s += [ball(b + np.array([0.06, 0, 0.08]), (0.185, 0.170, 0.175), 3), ball(b + np.array([-0.135, 0, 0.0]), (0.110, 0.115, 0.100), 2), M.strut(b + np.array([0.06, 0, 0.23]), p(0.48, 0, 1.70), 0.010)] + [ball(b + np.array([-0.225, e * y, h]), (r,) * 3, 1) for e in SIDES for y, h, r in ((0.040, 0.025, 0.028), (0.080, 0.050, 0.016))] + [cone(b + np.array([-0.215, e * 0.030, -0.055]), b + np.array([-0.250, e * 0.022, -0.105]), 0.014, 4) for e in SIDES]
    s += [limb(soft([b + np.array([-0.10 + 0.05 * j, e * 0.10, -0.02]), b + np.array([-0.16 + 0.13 * j, e * 0.33, 0.20 - 0.02 * j]), b + np.array([-0.20 + 0.17 * j, e * 0.44, -0.06 - 0.03 * j]), b + np.array([-0.21 + 0.18 * j, e * 0.42, -0.30 - 0.03 * j])], 4), 0.036, 0.45, 6) for e in SIDES for j in range(4) if not (e > 0 and j == 0)]
    s += [limb(soft([b + np.array([-0.10, 0.10, 0.0]), b + np.array([-0.16, 0.30, 0.16]), b + np.array([-0.15, 0.22, 0.36])], 4), 0.036, 0.4, 6), M.place(lathe([(0.115, 0), (0.115, 0.012), (0.068, 0.018), (0.072, 0.135), (0.004, 0.140)], 14), lean(0, -24), b + np.array([-0.15, 0.15, 0.335]))]
    s += [M.join(ball((0, 0, 0), (0.05, 0.015, 0.09), 1)) + p(0.42 + 0.12 * math.cos(t), 0.30 * math.sin(t), 0.05) for t in around(5, 0.4)] + floor(z)
    fly = M.join(ball((0, 0, 0.13), (0.030, 0.050, 0.030), 1), ball((0, 0.055, 0.135), (0.026,) * 3, 1), *(M.place(ball((0, 0, 0), (0.060, 0.026, 0.006), 1), lean(0, -e * 28), (e * 0.065, -0.02, 0.165)) for e in SIDES)); stool = M.join(lathe([(0.075, 0.10), (0.075, 0.125), (0.004, 0.128)], 11), *(M.strut((0.045 * math.cos(t), 0.045 * math.sin(t), 0.11), (0.075 * math.cos(t), 0.075 * math.sin(t), 0), 0.015) for t in around(3)))
    small = M.join(ball((0, -0.03, 0.075), (0.048, 0.056, 0.044), 1), ball((0, 0.038, 0.066), (0.030,) * 3, 1), *(M.tube([(e * 0.025, 0.03 - 0.022 * j, 0.07), (e * 0.085, 0.055 - 0.040 * j, 0.115), (e * 0.115, 0.065 - 0.050 * j, 0.0)], 0.010) for e in SIDES for j in range(4)), lathe([(0.032, 0.090), (0.032, 0.095), (0.019, 0.098), (0.019, 0.135), (0.002, 0.137)], 8) + np.array([0, 0.036, 0])); bowl = lathe([(0.030, 0), (0.080, 0.055), (0.084, 0.068), (0.068, 0.068), (0.004, 0.030)], 13)
    return still(*s), [troop(lambda k: (small, fly, bowl, small, fly, stool)[k % 6] * 1.15, 18, 0.92, z, 1.0, 6)]


def paddlefaster():
    """He is in the front because he said he knew the way."""
    z = -0.80; p = at(z); s = []
    s += [hull([(y, max(0.215 * math.cos(1.45 * y / 0.80) ** 0.75, 0.018), 0.02 + 0.10 * abs(y / 0.80) ** 4, 0.22 + 0.22 * abs(y / 0.80) ** 4) for y in np.linspace(-0.80, 0.80, 17)]) + p(0, 0, 0)] + [M.tube([p(e * max(0.215 * math.cos(1.45 * y / 0.80) ** 0.75, 0.018), y, 0.22 + 0.22 * abs(y / 0.80) ** 4) for y in np.linspace(-0.80, 0.80, 17)], 0.030, sides=5) for e in SIDES] + [M.strut(p(-0.20, y, 0.21), p(0.20, y, 0.21), 0.026) for y in (-0.42, 0.52)]
    # the moose: a barrel in the boat, a hump, a long nose, a dewlap and the antlers, which are most of him
    s += [M.place(body([(-0.30, 0.110, 0.120, -0.02), (-0.22, 0.165, 0.180, 0), (0.0, 0.180, 0.210, 0.02), (0.16, 0.155, 0.215, 0.06), (0.25, 0.10, 0.15, 0.10)], 13), lean(28, 0), p(0, 0.0, 0.44)), ball(p(0, 0.09, 0.70), (0.120, 0.150, 0.110), 2)]
    s += [M.tube(soft([p(0, 0.16, 0.66), p(0, 0.27, 0.80), p(0, 0.32, 0.90)], 3), 0.190, 0.240, up=(1.0, 0, 0), sides=10), M.tube(soft([p(0, 0.24, 0.95), p(0, 0.40, 0.94), p(0, 0.54, 0.83), p(0, 0.62, 0.74)], 4), 0.165, 0.180, up=(1.0, 0, 0), sides=10, taper=lambda t: 1.0 - 0.10 * math.sin(math.pi * t)), ball(p(0, 0.62, 0.745), (0.092, 0.080, 0.085), 2)] + [ball(p(e * 0.040, 0.692, 0.770), (0.014,) * 3, 0) for e in SIDES] + [ball(p(e * 0.080, 0.385, 0.975), (0.019,) * 3, 1) for e in SIDES]
    s += [M.place(ball((0, 0, 0), (0.075, 0.018, 0.034), 1), lean(0, -e * 20), p(e * 0.145, 0.25, 0.975)) for e in SIDES] + [cone(p(0, 0.36, 0.84), p(0, 0.37, 0.64), 0.045, 6)]
    for e in SIDES:
        s += [M.tube(soft([p(e * 0.055, 0.27, 1.02), p(e * 0.16, 0.25, 1.07), p(e * 0.24, 0.24, 1.13)], 3), 0.048, sides=7), M.place(flat([(0.20 * e, 1.05), (0.34 * e, 1.08), (0.50 * e, 1.18), (0.53 * e, 1.30), (0.44 * e, 1.40), (0.30 * e, 1.34), (0.20 * e, 1.18)], 0.044), None, p(0, 0.24, 0))] + [cone(p(e * a, 0.24, b), p(e * c, 0.24, d), 0.030, 5) for a, b, c, d in ((0.40, 1.12, 0.46, 1.02), (0.50, 1.20, 0.64, 1.16), (0.52, 1.28, 0.66, 1.33), (0.48, 1.37, 0.57, 1.50), (0.38, 1.37, 0.41, 1.53), (0.27, 1.31, 0.24, 1.45))]
    # his paddle; the mouse behind, who is doing the work; a bag, a kettle, birds on the antlers
    s += arms(p, 0.080, ((0.12, 0.18, 0.60), (0.24, 0.30, 0.52), (0.26, 0.36, 0.42)), ((-0.12, 0.18, 0.60), (-0.10, 0.36, 0.62), (0.12, 0.42, 0.60))) + [M.strut(p(0.06, 0.42, 0.68), p(0.36, 0.33, 0.20), 0.026, sides=6), M.place(flat([(-0.045, 0), (0.045, 0), (0.060, -0.20), (0, -0.25), (-0.060, -0.20)], 0.022), lean(0, -30), p(0.355, 0.335, 0.215))]
    s += [M.place(mouse() * 1.9, lean(52, 0), p(0, -0.56, 0.33)), M.strut(p(-0.08, -0.52, 0.48), p(-0.28, -0.46, 0.14), 0.014), ball(p(-0.29, -0.457, 0.12), (0.034, 0.012, 0.055), 1)] + [M.place(body([(-0.11, 0.05, 0.05, 0), (-0.09, 0.07, 0.07, 0), (0.09, 0.07, 0.07, 0), (0.11, 0.05, 0.05, 0)], 10), EAST, p(0, -0.36, 0.28))] + [bird(0.85) + p(x, 0.24, h) for x, h in ((-0.37, 1.39), (0.36, 1.385))]
    s += ripple(z + 0.11, 0.50, 0.84) + [ring(0.94, 0.013, z, 60)]
    beaver = M.join(body([(-0.09, 0.034, 0.030, 0.045), (-0.02, 0.056, 0.050, 0.055), (0.06, 0.042, 0.042, 0.065)], 9), ball((0, 0.095, 0.085), (0.036, 0.042, 0.034), 1), box((-0.012, 0.128, 0.050), (0.012, 0.138, 0.078)), ball((0, -0.145, 0.035), (0.040, 0.075, 0.012), 1), *(ball((e * 0.028, 0.078, 0.115), (0.012,) * 3, 0) for e in SIDES)); fir = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    return still(*s), [troop(lambda k: (fir, fishy(1.0), fir, beaver, fir, bird(1.0))[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def mindtheback():
    """It is not how far. It is whether it goes over. Everybody has moved back anyway."""
    z = -0.86; p = at(z); s = []
    # him: boots, bare knees, a pleated kilt, a vest, a beard, a small hat; both hands under it
    s += legs(p, 0.120, *(((e * 0.09, 0, 0.42), (e * 0.15, 0.09, 0.26), (e * 0.15, 0.02 * e, 0.06)) for e in SIDES)) + [shoe(p(e * 0.15, 0.02 * e, 0), 1.75) for e in SIDES] + [M.tube([p(e * 0.15 + 0.058 * math.cos(t), 0.05 + 0.02 * e + 0.058 * math.sin(t), 0.185) for t in around(10)], 0.026, closed=True) for e in SIDES]
    t = around(36); s += [outward(M.skin([np.array([p((0.27 + 0.020 * (i % 2)) * math.cos(a), 0.24 * math.sin(a) + 0.020 * (i % 2) * math.sin(a), 0.32) for i, a in enumerate(t)]), np.array([p(0.165 * math.cos(a), 0.135 * math.sin(a), 0.62) for a in t])]))] + [ball(p(0, 0.215, 0.44), (0.052, 0.034, 0.066), 1)] + [M.strut(p(d, 0.240, 0.39), p(d, 0.252, 0.33), 0.010) for d in (-0.02, 0, 0.02)]
    s += [trunk(p(0, 0, 0.58), p(0, -0.05, 1.02), 0.300, 0.200, 0.06, 13), head(p(0, -0.055, 1.150), 0.090, (0, 0.8, 0.6)), cone(p(0, 0.010, 1.105), p(0, 0.095, 0.960), 0.080, 7), M.place(lathe([(0.092, 0), (0.096, 0.03), (0.070, 0.055), (0.004, 0.062)], 12), lean(20, 0), p(0, -0.085, 1.205)), ball(p(0, -0.112, 1.275), (0.022,) * 3, 1)] + [M.tube(soft([p(e * 0.05, -0.14, 1.20), p(e * 0.07, -0.21, 1.13), p(e * 0.06, -0.20, 1.02)], 3), 0.022) for e in SIDES]
    s += arms(p, 0.095, *(((e * 0.155, -0.03, 0.96), (e * 0.235, 0.13, 0.76), (e * 0.055, 0.30, 0.74)) for e in SIDES))
    # the pole: a whole tree, nearly, a squirrel still on the top of it
    a, b = p(0, 0.28, 0.70), p(0.02, 0.12, 1.92); s += [M.tube([a, 0.5 * (a + b), b], 0.110, sides=10, taper=lambda t: 0.72 + 0.42 * t)] + [M.tube([b * k + a * (1 - k) + np.zeros(3), b * k + a * (1 - k) + np.array([d * 0.11, 0.03, 0.10])], 0.034, sides=6, taper=lambda t: 1.0 - 0.5 * t) for k, d in ((0.45, 1), (0.62, -1), (0.78, 1))]
    s += [M.join(body([(-0.045, 0.026, 0.030, 0.035), (0, 0.034, 0.042, 0.050), (0.035, 0.024, 0.032, 0.070)], 8), ball((0, 0.055, 0.112), (0.026, 0.032, 0.026), 1), *(cone((e * 0.015, 0.05, 0.128), (e * 0.018, 0.045, 0.160), 0.009, 4) for e in SIDES), M.tube(soft([(0, -0.05, 0.03), (0, -0.10, 0.08), (0, -0.075, 0.15), (0, -0.115, 0.185)], 3), 0.046, sides=6)) * 1.35 + b + np.array([0, 0, -0.01])]
    s += [M.tube([p(0.52 * math.cos(q), 0.52 * math.sin(q), 0.01) for q in around(28)], 0.018, closed=True)] + [M.join(*(cone((0.02 * i, 0, 0), (0.035 * i, 0.01, 0.07), 0.009, 3) for i in (-1, 0, 1))) + p(0.40 * math.cos(q), 0.40 * math.sin(q), 0) for q in around(9, 0.2)] + floor(z)
    thistle = M.join(M.strut((0, 0, 0), (0, 0, 0.13), 0.014), ball((0, 0, 0.155), (0.034, 0.034, 0.032), 1), *(M.strut((0.012 * math.cos(q), 0.012 * math.sin(q), 0.17), (0.045 * math.cos(q), 0.045 * math.sin(q), 0.235), 0.009) for q in around(6)), *(cone((0, 0, 0.05), (e * 0.075, 0, 0.09), 0.014, 4) for e in SIDES)); judge = M.join(walker("hat", 1.2), box((0.03, 0.05, 0.13), (0.09, 0.062, 0.21))); duck = M.join(walker(None, 1.1), *(M.tube([(e * 0.03, 0, 0.14), (e * 0.075, 0.01, 0.17), (e * 0.030, 0.01, 0.245)], 0.016) for e in SIDES))
    drum = M.join(walker(None, 1.2), M.place(lathe([(0.060, -0.03), (0.060, 0.03)], 12), ROUND, (0, 0.085, 0.12)))
    return still(*s), [troop(lambda k: (judge, thistle, duck, thistle, drum, thistle)[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


def nohurrying():
    """The hounds are somewhere behind. He has a basket and a bell and he isn't using the bell."""
    z = -0.86; p = at(z); s = []
    # along y: the great wheel, the small one, the spine, a saddle, bars, a basket
    wheel = lambda y, r, n: [M.tube([p(0, y + r * math.cos(t), r + r * math.sin(t)) for t in around(max(20, n))], 0.034, up=(1.0, 0, 0), sides=6, closed=True), M.strut(p(-0.05, y, r), p(0.05, y, r), 0.045, sides=7)] + [M.strut(p(0, y, r), p(0, y + 0.98 * r * math.cos(t), r + 0.98 * r * math.sin(t)), 0.010) for t in around(n)]
    s += wheel(0.12, 0.46, 18) + wheel(-0.56, 0.16, 8) + [M.tube(soft([p(0, 0.10, 1.06), p(0, -0.12, 1.02), p(0, -0.36, 0.80), p(0, -0.53, 0.42), p(0, -0.56, 0.18)], 4), 0.034, sides=6)] + [M.strut(p(e * 0.045, 0.12, 0.46), p(e * 0.045, 0.11, 1.04), 0.022) for e in SIDES] + [M.strut(p(-0.045, 0.11, 1.03), p(0.045, 0.11, 1.03), 0.026), ball(p(0, -0.08, 1.075), (0.066, 0.110, 0.030), 1)]
    s += [M.tube(soft([p(-0.24, 0.10, 1.13), p(-0.12, 0.17, 1.12), p(0, 0.13, 1.09), p(0.12, 0.17, 1.12), p(0.24, 0.10, 1.13)], 3), 0.024, sides=6)] + [M.strut(p(0, 0.11, 1.03), p(0, 0.13, 1.09), 0.026)] + [outward(M.skin([np.array([p(r * 0.13 * math.cos(t), 0.31 + r * 0.095 * math.sin(t), h) for t in around(12)]) for r, h in ((0.8, 1.0), (1.05, 1.15), (0.9, 1.15), (0.7, 1.03))]))] + [M.strut(p(d, 0.31 + 0.01 * d, 1.08), p(d * 1.6, 0.33, 1.30), 0.030, sides=6) for d in (-0.05, 0.03)] + [ball(p(0.06, 0.28, 1.17), (0.050, 0.050, 0.044), 1)]
    # the fox, upright, in a waistcoat and goggles, scarf and brush out behind
    s += [trunk(p(0, -0.09, 1.08), p(0, -0.03, 1.45), 0.170, 0.140, 0.06, 12), ball(p(0, 0.0, 1.565), (0.098, 0.098, 0.088), 2), M.tube([p(0, 0.05, 1.555), p(0, 0.14, 1.530), p(0, 0.215, 1.520)], 0.090, sides=8, taper=lambda t: 1.0 - 0.70 * t), ball(p(0, 0.222, 1.522), (0.019,) * 3, 1)] + [M.place(flat([(e * 0.030, 0.05), (e * 0.105, 0.05), (e * 0.090, 0.20)], 0.026), lean(6, 0), p(0, -0.01, 1.575)) for e in SIDES] + [M.place(lathe([(0.036, 0), (0.036, 0.020), (0.003, 0.024)], 10), lean(-80, 0), p(e * 0.042, 0.082, 1.590)) for e in SIDES] + [M.tube([p(0.102 * math.cos(t), 0.102 * math.sin(t), 1.590) for t in around(14)], 0.014, 0.024, up=(0, 0, 1.0), closed=True)]
    s += arms(p, 0.052, *(((e * 0.085, -0.02, 1.40), (e * 0.20, 0.03, 1.27), (e * 0.225, 0.10, 1.15)) for e in SIDES)) + legs(p, 0.074, ((0.06, -0.07, 1.10), (0.115, 0.12, 0.90), (0.075, 0.10, 0.62)), ((-0.06, -0.07, 1.10), (-0.115, 0.10, 0.72), (-0.075, 0.13, 0.34))) + [M.place(ball((0, 0, 0), (0.036, 0.066, 0.026), 1), None, p(e * 0.075, 0.135 + 0.02 * e, 0.45 + 0.145 * e)) for e in SIDES] + [M.strut(p(0.045, 0.12, 0.46), p(0.075, 0.12, 0.59), 0.016), M.strut(p(-0.045, 0.12, 0.46), p(-0.075, 0.12, 0.33), 0.016)]
    s += [M.tube(soft([p(0, -0.14, 1.10), p(0, -0.30, 1.10), p(0, -0.46, 1.20), p(0, -0.62, 1.24)], 4), 0.150, sides=9, taper=lambda t: 0.30 + 0.95 * math.sin(math.pi * min(t * 0.92 + 0.04, 1)) ** 0.8), M.tube(soft([p(0.02, -0.06, 1.47), p(0.06, -0.24, 1.52), p(0.03, -0.38, 1.47), p(0.06, -0.52, 1.52)], 3), 0.016, 0.062, up=(0, 0, 1.0)), M.tube([p(0.090 * math.cos(t), -0.03 + 0.080 * math.sin(t), 1.470) for t in around(12)], 0.034, closed=True)] + floor(z, 0.60)
    hound = M.join(body([(-0.10, 0.028, 0.034, 0.115), (0.0, 0.034, 0.042, 0.115), (0.09, 0.030, 0.042, 0.130)], 8), ball((0, 0.135, 0.185), (0.034, 0.042, 0.034), 1), M.strut((0, 0.16, 0.178), (0, 0.215, 0.168), 0.030, sides=6), *(M.tube([(e * 0.024, y, 0.10), (e * 0.024, y + 0.03 * d, 0.05), (e * 0.024, y + 0.055 * d, 0.0)], 0.017) for e in SIDES for y, d in ((-0.08, -1), (0.075, 1))), M.tube([(0, -0.10, 0.13), (0, -0.15, 0.19), (0, -0.155, 0.23)], 0.013), *(ball((e * 0.038, 0.12, 0.165), (0.010, 0.022, 0.036), 1) for e in SIDES)); hen = M.join(ball((0, 0, 0.085), (0.046, 0.066, 0.050), 1), M.tube([(0, 0.045, 0.10), (0, 0.065, 0.155)], 0.034, sides=5), ball((0, 0.070, 0.165), (0.024,) * 3, 1), cone((0, 0.09, 0.163), (0, 0.120, 0.155), 0.010, 4), ball((0, 0.066, 0.195), (0.007, 0.020, 0.014), 1), cone((0, -0.045, 0.09), (0, -0.105, 0.155), 0.032, 5), *(M.strut((e * 0.016, 0, 0.045), (e * 0.018, 0.012, 0), 0.010) for e in SIDES))
    return still(*s), [troop(lambda k: (hound, hound, leafy(1.1), hen, leafy(1.0))[k % 5] * 1.08, 20, 0.92, z, 1.0, 8)]


def somebodysin():
    """It was a very small one at the top."""
    z = -0.86; p = at(z); s = []; c = p(0, 0, 0.66); r = 0.52
    s += [M.place(M.join(ball((0, 0, 0), (r,) * 3, 4)), None, c)] + [ball(c + 0.93 * r * np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]), (k,) * 3, 1) for a, b, k in ((0.4, 0.5, 0.10), (2.2, -0.4, 0.12), (3.9, 0.7, 0.10), (5.3, -0.2, 0.11), (1.3, 1.1, 0.09), (4.6, -0.9, 0.10))]
    d = lambda a, b: np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)])
    def out(a, b, long, bend, w=0.085):
        u = d(a, b); v = d(a + bend, b + 0.3 * bend); return [c + 0.90 * r * u, c + (r + 0.55 * long) * u, c + (r + 0.55 * long) * u + 0.55 * long * v]
    # what sticks out: two legs with skis on, an arm with a pole, a hat and half a face; a dog's back half; a sledge; a fir; somebody else's hand
    for a, b, bend in ((0.65, 0.95, 0.5), (0.05, 1.10, -0.6)):
        q = out(a, b, 0.26, bend); s += [limb(soft(q, 3), 0.105, 0.2, 9)]; u = q[2] - q[1]; u /= np.linalg.norm(u); e = np.cross(u, (0, 0, 1.0)); e /= np.linalg.norm(e); s += [M.strut(q[2] - 0.32 * e + 0.03 * u, q[2] + 0.36 * e + 0.03 * u, 0.060, 0.018, up=u), M.tube([q[2] + 0.36 * e + 0.03 * u, q[2] + 0.44 * e + 0.05 * u, q[2] + 0.48 * e + 0.10 * u], 0.055, 0.018, up=u), ball(q[2], (0.062,) * 3, 1)]
    q = out(2.7, 0.45, 0.26, 0.6); s += [limb(soft(q, 3), 0.085, 0.2, 8), ball(q[2], (0.055,) * 3, 1), M.strut(q[2] - np.array([0.05, 0, 0.18]), q[2] + np.array([0.06, 0, 0.34]), 0.018), M.place(ring(0.050, 0.010, 0, 10), None, q[2] + np.array([0.05, 0, 0.28]))]
    f = c + 1.02 * r * d(4.35, 0.20); u = d(4.35, 0.0); s += [head(f + np.array([0, 0, 0.02]), 0.105, u), M.place(lathe([(0.112, 0), (0.114, 0.045), (0.092, 0.050), (0.080, 0.12), (0.030, 0.19), (0.004, 0.20)], 12), None, f + np.array([0, 0, 0.055])), ball(f + np.array([0, 0, 0.275]), (0.038,) * 3, 1)] + [ball(f + 0.092 * u + e * 0.040 * np.array([-u[1], u[0], 0]) + np.array([0, 0, 0.035]), (0.020,) * 3, 1) for e in SIDES] + [ball(f + 0.105 * u + np.array([0, 0, -0.045]), (0.020, 0.020, 0.028), 1)]
    u = d(5.6, -0.05); w = np.array([-u[1], u[0], 0]); b = c + 1.0 * r * u; s += [ball(b, (0.120,) * 3, 2), M.tube(soft([b + 0.09 * u + np.array([0, 0, 0.05]), b + 0.20 * u + np.array([0, 0, 0.14]), b + 0.20 * u + np.array([0, 0, 0.26])], 3), 0.040, sides=6, taper=lambda t: 1.0 - 0.6 * t)] + [limb(soft([b + e * 0.06 * w - np.array([0, 0, 0.04]), b + 0.15 * u + e * 0.10 * w - np.array([0, 0, 0.05]), b + 0.25 * u + e * 0.12 * w + np.array([0, 0, 0.04 * e])], 3), 0.052, 0.3, 7) for e in SIDES]
    u = d(1.65, 0.10); s += [M.join(*(M.strut((e * 0.10, -0.24, 0), (e * 0.10, 0.20, 0), 0.026) for e in SIDES), *(M.tube(soft([(e * 0.10, 0.20, 0), (e * 0.10, 0.29, 0.03), (e * 0.10, 0.28, 0.11)], 3), 0.024) for e in SIDES), *(box((-0.13, y, 0.05), (0.13, y + 0.055, 0.070)) for y in (-0.20, -0.11, -0.02, 0.07)), *(M.strut((e * 0.10, y, 0), (e * 0.10, y, 0.055), 0.018) for e in SIDES for y in (-0.16, 0.10))) @ (np.array([[1.0, 0, 0], [0, math.cos(0.9), -math.sin(0.9)], [0, math.sin(0.9), math.cos(0.9)]]).T) + c + 1.10 * r * u]
    q = out(3.4, 1.05, 0.22, -0.5); s += [limb(soft(q, 3), 0.070, 0.2, 8), ball(q[2], (0.048,) * 3, 1), limb([q[2], q[2] + np.array([-0.05, 0, 0.07])], 0.026), limb([q[2], q[2] + np.array([0.0, 0.02, 0.085])], 0.024)]
    u = d(3.1, -0.45); s += [M.strut(c + 0.9 * r * u, c + 1.14 * r * u, 0.05, sides=6), cone(c + 1.10 * r * u, c + 1.75 * r * u, 0.150, 9), cone(c + 1.32 * r * u, c + 1.90 * r * u, 0.115, 9)]
    # the slope it came down, with its track
    s += [ball(p(0.30 * math.cos(t), 0.30 * math.sin(t), 0.05), (0.15, 0.15, 0.09), 2) for t in around(6)] + floor(z)
    man = lambda e: M.join(lathe([(0.004, 0), (0.060, 0.02), (0.066, 0.06), (0.045, 0.105), (0.004, 0.110)], 10), ball((0, 0, 0.145), (0.044,) * 3, 1), cone((0, 0.04, 0.145), (0, 0.095, 0.140), 0.011, 4), lathe([(0.052, 0.180), (0.052, 0.187), (0.032, 0.190), (0.032, 0.235), (0.003, 0.238)], 9), *(M.strut((d * 0.05, 0, 0.09), (d * 0.12, 0.01, 0.09 + 0.05 * e), 0.009) for d in SIDES)); ski = M.join(walker("hat", 1.2), *(M.strut((e * 0.026, -0.12, 0.004), (e * 0.026, 0.15, 0.004), 0.026, 0.010) for e in SIDES), *(M.strut((e * 0.075, 0.05, 0.16), (e * 0.095, -0.03, 0.0), 0.008) for e in SIDES)); fir = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    return still(*s), [troop(lambda k: (fir, ski, fir, man(1), fir, ski)[k % 6] * 1.12, 18, 0.92, z, 1.0, 7)]


def headdown():
    """He was winning. Then somebody dropped a biscuit."""
    z = -0.86; p = at(z); s = []
    s += [M.place(ball((0, 0, 0), (0.230, 0.310, 0.220), 3), lean(8, 0), p(0, -0.02, 0.80))] + [M.tube(soft([p(0, 0.22, 0.88), p(0, 0.36, 0.96), p(0, 0.38, 1.18), p(0, 0.34, 1.40), p(0, 0.42, 1.52)], 5), 0.092, sides=9, taper=lambda t: 1.25 - 0.55 * t), ball(p(0, 0.45, 1.545), (0.068, 0.088, 0.060), 2), outward(M.skin([np.array([p(w * math.cos(t), y, 1.530 + h * math.sin(t)) for t in around(8)]) for y, w, h in ((0.50, 0.044, 0.026), (0.58, 0.038, 0.018), (0.64, 0.018, 0.010))]))] + [ball(p(e * 0.056, 0.465, 1.572), (0.022,) * 3, 1) for e in SIDES] + [cone(p(0.02 * i, 0.40, 1.59), p(0.035 * i, 0.34, 1.66), 0.008, 3) for i in (-1, 0, 1)]
    # legs at full stretch, two toes to a foot; wings a little out; the tail
    for e, a, b, f in ((1, (0.13, 0.20, 0.52), (0.13, 0.06, 0.30), (0.13, 0.32, 0.06)), (-1, (-0.13, 0.02, 0.44), (-0.13, -0.26, 0.36), (-0.13, -0.48, 0.14))):
        s += [limb(soft([p(e * 0.12, 0.0, 0.68), p(*a)], 3), 0.150, 0.45, 10), limb([p(*a), p(*b)], 0.052, 0.1, 7), limb([p(*b), p(*f)], 0.042, 0.1, 7), ball(p(*a), (0.045,) * 3, 1), ball(p(*b), (0.034,) * 3, 1)] + [M.strut(p(*f), p(f[0] + d, f[1] + 0.13, f[2] - 0.04 * e - 0.02), 0.032, 0.026, sides=5) for d in (-0.035, 0.035)]
    s += [cone(p(e * (0.17 + 0.012 * i), 0.02 - 0.055 * i, 0.86 - 0.02 * i), p(e * (0.36 + 0.03 * i), -0.18 - 0.085 * i, 0.98 - 0.06 * i), 0.065, 5) for e in SIDES for i in range(5)] + [cone(p(0.045 * i, -0.28, 0.86), p(0.090 * i, -0.52 + 0.03 * abs(i), 1.02 - 0.05 * abs(i)), 0.055, 5) for i in (-2, -1, 0, 1, 2)]
    # the jockey: silks, cap, knees up, reins, a number
    j = lambda x, y, h: p(x, -0.06 + y, 1.01 + h)
    s += [lathe([(0.170, 0), (0.165, 0.030), (0.120, 0.045), (0.004, 0.050)], 14) * np.array([1.0, 1.3, 1.0]) + p(0, -0.06, 0.985), M.place(trunk((0, 0, 0.02), (0, 0, 0.32), 0.185, 0.130, 0.10, 12), lean(-34, 0), j(0, -0.07, 0.05)), head(j(0, 0.185, 0.395), 0.076, (0, 1.0, 0)), M.place(lathe([(0.086, 0), (0.084, 0.03), (0.060, 0.065), (0.004, 0.078)], 13), lean(-6, 0), j(0, 0.178, 0.420)), ball(j(0, 0.265, 0.425), (0.050, 0.055, 0.010), 1), ball(j(0, 0.170, 0.505), (0.016,) * 3, 0)] + [ball(j(e * 0.030, 0.258, 0.400), (0.012,) * 3, 0) for e in SIDES]
    s += arms(j, 0.052, *(((e * 0.085, 0.12, 0.28), (e * 0.14, 0.20, 0.14), (e * 0.05, 0.31, 0.17)) for e in SIDES)) + legs(j, 0.072, *(((e * 0.07, -0.05, 0.08), (e * 0.225, 0.13, 0.03), (e * 0.235, -0.01, -0.17)) for e in SIDES)) + [shoe(j(e * 0.235, -0.02, -0.22), 1.1) for e in SIDES] + [M.tube(soft([j(e * 0.05, 0.31, 0.17), j(e * 0.06, 0.42, 0.28), j(e * 0.046, 0.54, 0.51)], 3), 0.010) for e in SIDES] + [M.place(M.slab(np.array([(-0.055, -0.05), (0.055, -0.05), (0.055, 0.05), (-0.055, 0.05)]), 0.014), lean(-34, 0), j(0, 0.015, 0.290))]
    s += [M.strut(p(e * 0.60, y, 0), p(e * 0.60, y, 0.24), 0.026) for e in SIDES for y in (-0.30, 0, 0.30)] + [M.tube([p(e * 0.60, y, 0.25) for y in (-0.36, 0, 0.36)], 0.030, sides=6) for e in SIDES] + [ball(p(0.10 * i, -0.52 - 0.05 * abs(i), 0.05 + 0.03 * abs(i)), (0.040,) * 3, 1) for i in (-2, -1, 0, 1)] + floor(z, 0.70)
    chick = M.join(ball((0, 0, 0.150), (0.044, 0.062, 0.044), 1), M.tube([(0, 0.045, 0.165), (0, 0.075, 0.225), (0, 0.085, 0.265)], 0.020), ball((0, 0.095, 0.278), (0.020, 0.026, 0.018), 1), cone((0, 0.112, 0.276), (0, 0.145, 0.270), 0.010, 4), *(M.tube([(e * 0.020, 0, 0.12), (e * 0.022, -0.01 + 0.03 * e, 0.065), (e * 0.022, 0.03 * e, 0.0)], 0.014) for e in SIDES)); cheer = M.join(walker("hat", 1.2), *(M.tube([(e * 0.03, 0, 0.15), (e * 0.085, 0.01, 0.19), (e * 0.075, 0.02, 0.28)], 0.017) for e in SIDES)); post = M.join(M.strut((0, 0, 0), (0, 0, 0.26), 0.018), M.place(lathe([(0.055, -0.008), (0.055, 0.008)], 12), lean(90, 0), (0, 0, 0.27)))
    egg = ball((0, 0, 0.070), (0.055, 0.055, 0.070), 2)
    return still(*s), [troop(lambda k: (chick, cheer, chick, egg, post)[k % 5] * 1.08, 20, 0.92, z, 1.0, 9)]


def almosthamlet():
    """To be or not to be, that is the grapefruit."""
    z = -0.84; p = at(z); s = []
    # the desk, the machine with its keys, roller and sheet, the pile he has done, a banana, a skull
    s += [box((-0.42, 0.10, 0.46), (0.42, 0.52, 0.50)) + p(0, 0, 0)] + [M.strut(p(x, y, 0.47), p(x * 1.04, y, 0), 0.042) for x in (-0.38, 0.38) for y in (0.14, 0.48)] + [box((0.20, 0.12, 0.30), (0.40, 0.50, 0.46)) + p(0, 0, 0), ball(p(0.30, 0.105, 0.38), (0.018,) * 3, 1)]
    s += [M.place(M.slab(np.array([(-0.17, 0.0), (0.17, 0.0), (0.16, 0.06), (-0.16, 0.06)]), 0.24), None, p(0, 0.30, 0.50)), M.strut(p(-0.205, 0.38, 0.625), p(0.205, 0.38, 0.625), 0.062, sides=10), box((-0.14, 0.33, 0.55), (0.14, 0.41, 0.60)) + p(0, 0, 0)] + [ball(p(e * 0.215, 0.38, 0.625), (0.018, 0.038, 0.038), 1) for e in SIDES] + [M.strut(p(-0.12 + 0.048 * i + 0.012 * j, 0.215 + 0.035 * j, 0.555), p(-0.12 + 0.048 * i + 0.012 * j, 0.215 + 0.035 * j, 0.582 + 0.006 * j), 0.028, sides=6) for j in range(3) for i in range(6)]
    s += [M.tube(soft([p(0, 0.375, 0.66), p(0, 0.40, 0.76), p(0, 0.46, 0.88)], 3), 0.230, 0.012, up=(0, 1.0, 0))] + [box((-0.40 + 0.008 * (-1) ** i, 0.24, 0.50 + 0.022 * i), (-0.25 + 0.008 * (-1) ** i, 0.46, 0.518 + 0.022 * i)) + p(0, 0, 0) for i in range(9)] + [ball(p(0.325, 0.34, 0.560), (0.052, 0.062, 0.056), 2), box((0.295, 0.265, 0.505), (0.355, 0.320, 0.535)) + p(0, 0, 0)] + [ball(p(0.325 + e * 0.022, 0.287, 0.562), (0.014, 0.012, 0.017), 1) for e in SIDES]
    # him: a great back, long arms, a brow, spectacles, a ruff, a quill behind one ear
    s += [ball(p(0, -0.20, 0.62), (0.270, 0.210, 0.300), 3), ball(p(0, -0.16, 0.86), (0.235, 0.170, 0.150), 2), ball(p(0, -0.06, 1.08), (0.150, 0.150, 0.165), 2), ball(p(0, 0.055, 1.030), (0.105, 0.090, 0.080), 2), M.tube(soft([p(-0.11, 0.045, 1.125), p(0, 0.092, 1.140), p(0.11, 0.045, 1.125)], 3), 0.046, sides=6)] + [M.tube([p(e * 0.054 + 0.044 * math.cos(t), 0.115, 1.092 + 0.040 * math.sin(t)) for t in around(12)], 0.012, up=(0, 1.0, 0), closed=True) for e in SIDES] + [ball(p(e * 0.050, 0.090, 1.092), (0.018,) * 3, 1) for e in SIDES] + [ball(p(e * 0.030, 0.142, 1.042), (0.012,) * 3, 0) for e in SIDES] + [ball(p(e * 0.158, -0.05, 1.08), (0.028, 0.044, 0.050), 1) for e in SIDES] + [M.tube(soft([p(-0.050, 0.128, 0.995), p(0, 0.142, 0.982), p(0.050, 0.128, 0.995)], 3), 0.012)]
    t = around(32); s += [outward(M.skin([np.array([p(0.225 * math.cos(a), -0.05 + 0.190 * math.sin(a), h + 0.022 * (-1) ** i) for i, a in enumerate(t)]) for h in (0.915, 0.945)])), M.tube(soft([p(0.150, -0.02, 1.10), p(0.20, -0.14, 1.24), p(0.20, -0.24, 1.36)], 3), 0.016, 0.066, up=(0, 0, 1.0), taper=lambda u: 0.5 + 0.9 * math.sin(math.pi * u))]
    s += [limb(soft([p(e * 0.20, -0.12, 0.84), p(e * 0.38, 0.0, 0.66), p(e * 0.12, 0.17, 0.63)], 4), 0.120, 0.25, 9) for e in SIDES] + [ball(p(e * 0.105, 0.20, 0.625), (0.052, 0.050, 0.036), 1) for e in SIDES] + [limb([p(e * 0.09 + 0.028 * d, 0.225, 0.62), p(e * 0.08 + 0.032 * d, 0.262, 0.595)], 0.020) for e in SIDES for d in (-1, 0, 1)]
    s += [limb(soft([p(e * 0.14, -0.16, 0.46), p(e * 0.26, 0.05, 0.36), p(e * 0.18, 0.06, 0.09)], 3), 0.125, 0.3, 9) for e in SIDES] + [ball(p(e * 0.18, 0.11, 0.040), (0.062, 0.110, 0.040), 1) for e in SIDES] + [lathe([(0.17, 0.30), (0.17, 0.34), (0.004, 0.345)], 16) + p(0, -0.18, 0)] + [M.strut(p(0.11 * math.cos(a), -0.18 + 0.11 * math.sin(a), 0.31), p(0.18 * math.cos(a), -0.18 + 0.18 * math.sin(a), 0), 0.032) for a in around(4, 0.8)]
    s += [M.join(ball((0, 0, 0), (0.044,) * 3, 0), ball((0.014, 0.01, 0.02), (0.034,) * 3, 0)) + p(x, y, 0.035) for x, y in ((0.46, -0.10), (0.38, -0.30), (-0.44, -0.16), (-0.36, -0.36), (0.18, -0.46), (0.52, 0.10))] + [lathe([(0.060, 0), (0.082, 0.19), (0.070, 0.19), (0.052, 0.02), (0.004, 0.02)], 12) + p(-0.50, 0.12, 0)] + [ball(p(-0.50, 0.12, 0.19), (0.050,) * 3, 0)] + floor(z, 0.66)
    banana = M.join(*(M.tube(soft([(0.012 * i, -0.075, 0.075 + 0.016 * abs(i)), (0.030 * i, 0, 0.030), (0.034 * i, 0.075, 0.070)], 3), 0.036, sides=5, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * t)) for i in (-1, 0, 1)), M.strut((0, -0.07, 0.08), (0, -0.095, 0.115), 0.024)); reader = M.join(seated("hat", 1.25), M.place(M.slab(np.array([(-0.05, 0), (0.05, 0), (0.05, 0.075), (-0.05, 0.075)]), 0.008), lean(-24, 0), (0, 0.10, 0.075)))
    chimp = M.join(ball((0, -0.01, 0.075), (0.050, 0.044, 0.060), 1), ball((0, 0.012, 0.165), (0.040, 0.038, 0.040), 1), ball((0, 0.045, 0.153), (0.025, 0.020, 0.020), 1), *(ball((e * 0.043, 0.005, 0.17), (0.010, 0.014, 0.017), 1) for e in SIDES), *(M.tube([(e * 0.04, 0, 0.11), (e * 0.09, 0.03, 0.06), (e * 0.06, 0.075, 0.075)], 0.020) for e in SIDES), *(M.tube([(e * 0.03, 0, 0.04), (e * 0.055, 0.05, 0.05), (e * 0.045, 0.07, 0.0)], 0.022) for e in SIDES)); page = M.place(M.slab(np.array([(-0.055, 0), (0.055, 0), (0.055, 0.15), (-0.055, 0.15)]), 0.008), lean(-12, 10), (0, 0, 0.03))
    return still(*s), [troop(lambda k: (chimp, banana, page, chimp, reader, banana, page)[k % 7] * 1.12, 21, 0.92, z, 1.0, 5)]


def abitofftheside():
    """It was going to be a cube."""
    z = -0.86; p = at(z); s = []; r = np.random.default_rng(11)
    def leaves(c, k, n, w=0.050):
        """Clipped tufts all over a rounded piece."""
        g = math.pi * (3 - math.sqrt(5)); out = []
        for i in range(n):
            h = 1 - 2 * (i + 0.5) / n; q = math.sqrt(1 - h * h); u = np.array([q * math.cos(g * i), q * math.sin(g * i), h]); out += [ball(np.array(c) + u * np.array(k) * 0.97, (w * r.uniform(0.85, 1.2),) * 3, 0)]
        return out
    # the tub; the bird: body, wings lifted, a neck in an S, a beak that is mostly twig
    s += [box((-0.23, -0.23, 0.02), (0.23, 0.23, 0.27)) + p(0, 0, 0), box((-0.255, -0.255, 0.27), (0.255, 0.255, 0.31)) + p(0, 0, 0)] + [ball(p(a * 0.22, b * 0.22, 0.340), (0.036,) * 3, 1) for a in SIDES for b in SIDES] + [M.strut(p(0.02 * i, 0.01, 0.29), p(0.05 * i, 0.0, 0.52), 0.034, sides=6) for i in (-1, 0, 1)]
    s += [ball(p(0, -0.03, 0.70), (0.235, 0.350, 0.200), 2)] + leaves(p(0, -0.03, 0.70), (0.235, 0.350, 0.200), 70)
    for e in SIDES: s += [M.place(ball((0, 0, 0), (0.060, 0.260, 0.150), 2), lean(24, e * 18), p(e * 0.215, -0.14, 0.86))] + [ball(p(e * (0.225 + 0.05 * v), -0.14 + 0.24 * math.cos(t) * k, 0.86 + 0.13 * math.sin(t) * k - 0.10 * math.cos(t) * k), (0.046,) * 3, 0) for v in (1,) for k in (0.95, 0.5) for t in around(9 if k > 0.6 else 5)]
    neck = soft([p(0, 0.24, 0.78), p(0, 0.41, 0.92), p(0, 0.38, 1.12), p(0, 0.27, 1.28), p(0, 0.30, 1.45), p(0, 0.42, 1.48)], 4); s += [M.tube(neck, 0.125, sides=8, taper=lambda t: 1.15 - 0.35 * t)] + [ball(q + np.array([0.052 * math.cos(1.9 * i), 0.0, 0.052 * math.sin(1.9 * i)]), (0.043,) * 3, 0) for i, q in enumerate(neck)] + [ball(q + np.array([-0.052 * math.cos(1.9 * i), 0.02, -0.03 * math.sin(1.9 * i)]), (0.040,) * 3, 0) for i, q in enumerate(neck)]
    s += [ball(p(0, 0.45, 1.480), (0.082, 0.105, 0.074), 2), cone(p(0, 0.53, 1.470), p(0, 0.68, 1.425), 0.036, 6)] + [ball(p(e * 0.068, 0.49, 1.505), (0.018,) * 3, 1) for e in SIDES] + [cone(p(0.03 * i, -0.33, 0.76), p(0.06 * i, -0.52, 0.92 - 0.02 * abs(i)), 0.060, 6) for i in (-1, 0, 1)]
    # her, up a ladder, in a big hat, with shears; clippings; a watering can; a cat asleep in the barrow
    s += [M.strut(p(0.56, -0.10 + e * 0.06, 0), p(0.36, -0.04 + e * 0.06, 0.78), 0.022) for e in SIDES] + [M.strut(p(0.56 - 0.20 * t, -0.16 + 0.06 * t, 0.78 * t), p(0.56 - 0.20 * t, -0.04 + 0.06 * t, 0.78 * t), 0.018) for t in np.linspace(0.10, 0.95, 7)] + [M.strut(p(0.20, 0.30 + e * 0.05, 0.0), p(0.36, -0.02 + e * 0.05, 0.78), 0.018) for e in SIDES]
    g = lambda x, y, h: p(0.47 - y, -0.06 + x, 0.56 + h); R = np.array([[0, -1.0, 0], [1.0, 0, 0], [0, 0, 1.0]])
    s += [M.place(trunk((0, 0, 0.26), (0, 0.02, 0.56), 0.165, 0.125, 0.20, 12), R, p(0.47, -0.06, 0.56)), head(g(0, 0.03, 0.665), 0.072, (-1.0, 0.1, 0.1)), M.place(lathe([(0.165, 0), (0.165, 0.010), (0.076, 0.022), (0.070, 0.075), (0.004, 0.090)], 16), R @ lean(-8, 0), g(0, 0.02, 0.700))] + legs(g, 0.075, ((0.05, 0, 0.30), (0.06, 0.09, 0.14), (0.05, 0.0, -0.02)), ((-0.05, 0, 0.30), (-0.06, 0.07, 0.10), (-0.05, -0.05, -0.12))) + [M.place(shoe((0, 0, 0), 1.0), R, g(0.05, 0.0, -0.055)), M.place(shoe((0, 0, 0), 1.0), R, g(-0.05, -0.05, -0.160))]
    s += arms(g, 0.048, *(((e * 0.085, 0.02, 0.51), (e * 0.17, 0.10, 0.46), (e * 0.060, 0.20, 0.56)) for e in SIDES)) + [M.tube([g(e * 0.060, 0.19, 0.56), g(0, 0.31, 0.60), g(-e * 0.050, 0.46, 0.66)], 0.022, 0.014) for e in SIDES]
    s += [ball(p(x, y, 0.025), (0.034,) * 3, 0) for x, y in zip(r.uniform(-0.5, 0.5, 18), r.uniform(-0.52, 0.52, 18)) if max(abs(x), abs(y)) > 0.28] + [M.join(lathe([(0.062, 0), (0.070, 0.10), (0.004, 0.105)], 11), M.strut((0, 0.05, 0.04), (0, 0.16, 0.13), 0.020, sides=5), M.tube(soft([(0, -0.06, 0.03), (0, -0.12, 0.09), (0, -0.05, 0.14)], 3), 0.014)) + p(-0.44, 0.26, 0)] + [M.place(cat(1.3), None, p(-0.40, -0.26, 0))] + floor(z, 0.66)
    cube = M.join(lathe([(0.045, 0), (0.055, 0.05), (0.004, 0.052)], 8), M.strut((0, 0, 0.05), (0, 0, 0.10), 0.018), box((-0.062, -0.062, 0.09), (0.062, 0.062, 0.214))); pair = M.join(lathe([(0.045, 0), (0.055, 0.05), (0.004, 0.052)], 8), M.strut((0, 0, 0.05), (0, 0, 0.27), 0.016), ball((0, 0, 0.125), (0.066,) * 3, 1), ball((0, 0, 0.225), (0.048,) * 3, 1), ball((0, 0, 0.295), (0.031,) * 3, 1)); spire = M.join(lathe([(0.045, 0), (0.055, 0.05), (0.004, 0.052)], 8), lathe([(0.030, 0.06), (0.068, 0.08), (0.004, 0.31)], 10)); barrow = M.join(walker("hat", 1.15), M.strut((-0.03, 0.03, 0.10), (-0.03, 0.20, 0.06), 0.010), M.strut((0.03, 0.03, 0.10), (0.03, 0.20, 0.06), 0.010), lathe([(0.030, 0.06), (0.055, 0.115), (0.004, 0.13)], 8) + np.array([0, 0.18, 0]), M.place(lathe([(0.026, -0.008), (0.026, 0.008)], 9), ROUND, (0, 0.225, 0.028)))
    return still(*s), [troop(lambda k: (cube, spire, barrow, pair, spire, bird(1.0))[k % 6] * 1.08, 18, 0.92, z, 1.0, 5)]


def higherplease():
    """The frame has asked that it be somebody else's turn."""
    z = -0.86; p = at(z); s = []; top = 1.62
    # the frame, bending in the middle; the ropes; the seat
    s += [M.strut(p(e * 0.62, d * 0.40, 0), p(e * 0.52, 0, top), 0.050, sides=7) for e in SIDES for d in SIDES] + [M.strut(p(e * 0.585, -0.235, 0.66), p(e * 0.585, 0.235, 0.66), 0.032, sides=6) for e in SIDES] + [M.tube(soft([p(-0.56, 0, top), p(-0.25, 0, top - 0.05), p(0, 0, top - 0.075), p(0.25, 0, top - 0.05), p(0.56, 0, top)], 4), 0.062, sides=8)]
    B = lean(20, 0); o = p(0, 0.30, 0.52); q = lambda x, y, h: o + B @ np.array([x, y, h])
    s += [M.strut(p(e * 0.30, 0, top - 0.05), q(e * 0.30, 0, 0), 0.020) for e in SIDES] + [M.place(box((-0.34, -0.12, -0.02), (0.34, 0.12, 0.02)), B, o)]
    # her: sitting back, legs out, mouth open, ears, a bow, a skirt that has given up
    s += [M.place(ball((0, 0, 0), (0.265, 0.235, 0.270), 3), None, q(0, 0.0, 0.25)), ball(q(0, 0.03, 0.55), (0.165, 0.150, 0.150), 2)]
    s += [M.place(ball((0, 0, 0), (0.160, 0.175, 0.090), 2), lean(-10, 0), q(0, 0.21, 0.61)), M.place(ball((0, 0, 0), (0.130, 0.140, 0.050), 2), lean(-34, 0), q(0, 0.15, 0.455))] + [ball(q(e * 0.080, 0.335, 0.655), (0.032, 0.030, 0.028), 1) for e in SIDES] + [ball(q(e * 0.082, 0.125, 0.700), (0.036,) * 3, 1) for e in SIDES] + [ball(q(e * 0.086, 0.155, 0.712), (0.016,) * 3, 0) for e in SIDES] + [ball(q(e * 0.115, 0.02, 0.710), (0.034, 0.018, 0.038), 1) for e in SIDES] + [M.strut(q(e * 0.070, 0.265, 0.545), q(e * 0.070, 0.260, 0.495), 0.034, sides=6) for e in SIDES]
    s += [M.place(flat([(0, 0.022), (e * 0.105, 0.062), (e * 0.105, -0.062), (0, -0.022)], 0.030), lean(0, 8), q(0.03, 0.015, 0.735)) for e in SIDES] + [ball(q(0.03, 0.015, 0.735), (0.028,) * 3, 1)]
    t = around(30); s += [outward(M.skin([np.array([q((0.33 + 0.022 * (i % 2)) * math.cos(a), 0.02 + (0.30 + 0.022 * (i % 2)) * math.sin(a), 0.105) for i, a in enumerate(t)]), np.array([q(0.262 * math.cos(a), 0.232 * math.sin(a), 0.265) for a in t])]))]
    s += [limb(soft([q(e * 0.13, 0.16, 0.10), q(e * 0.17, 0.37, 0.10), q(e * 0.18, 0.56, 0.16 + 0.05 * e)], 3), 0.165, 0.15, 10) for e in SIDES] + [ball(q(e * 0.18, 0.585, 0.17 + 0.05 * e), (0.090, 0.050, 0.095), 1) for e in SIDES] + [ball(q(e * 0.18 + 0.045 * d, 0.625, 0.215 + 0.05 * e), (0.022,) * 3, 0) for e in SIDES for d in (-1, 0, 1)]
    s += [limb(soft([q(e * 0.17, 0.03, 0.42), q(e * 0.32, 0.06, 0.34), q(e * 0.295, 0.0, 0.50)], 3), 0.095, 0.2, 9) for e in SIDES]
    # who is pushing: a mouse, both hands up, and who has gone to get help; what came loose
    s += [M.place(mouse() * 2.3, lean(74, 0), p(0.02, -0.34, 0.09)), M.strut(p(-0.05, -0.31, 0.26), p(-0.07, -0.16, 0.36), 0.018), M.strut(p(0.08, -0.31, 0.26), p(0.09, -0.16, 0.36), 0.018)] + [ball(p(e * 0.62, d * 0.40, 0.02), (0.085, 0.085, 0.040), 1) for e in SIDES for d in SIDES] + [M.strut(p(0.30 + 0.03 * i, -0.32 - 0.05 * i, 0.55 - 0.13 * i), p(0.33 + 0.03 * i, -0.30 - 0.05 * i, 0.60 - 0.13 * i), 0.026, sides=6) for i in range(3)] + floor(z, 0.72)
    small = M.join(M.place(ball((0, 0, 0), (0.060, 0.085, 0.058), 1), None, (0, 0, 0.085)), ball((0, 0.095, 0.115), (0.046, 0.055, 0.042), 1), *(ball((e * 0.026, 0.080, 0.155), (0.012,) * 3, 0) for e in SIDES), *(M.strut((e * 0.034, y, 0.05), (e * 0.034, y, 0), 0.030, sides=5) for e in SIDES for y in (-0.05, 0.05))); saw = M.join(M.place(M.strut((0, -0.14, 0), (0, 0.14, 0), 0.050, 0.016), lean(14, 0), (0, 0, 0.115)), cone((0, 0, 0), (0, 0, 0.11), 0.040, 4), ball((0, -0.12, 0.115), (0.026,) * 3, 1), ball((0, 0.12, 0.175), (0.026,) * 3, 1)); pail = lathe([(0.042, 0), (0.060, 0.10), (0.050, 0.10), (0.036, 0.012), (0.004, 0.012)], 11)
    return still(*s), [troop(lambda k: (small, leafy(1.0), saw, small, pail, leafy(1.1))[k % 6] * 1.12, 18, 0.92, z, 1.0, 5)]


WORKING_SHOWSTOPPERS = {n: within(f) for n, f in (("Runcible", runcible), ("Satonawall", satonawall), ("Threeofus", threeofus), ("Besideher", besideher), ("Paddlefaster", paddlefaster), ("Mindtheback", mindtheback), ("Nohurrying", nohurrying),
                                                  ("Somebodysin", somebodysin), ("Headdown", headdown), ("Almosthamlet", almosthamlet), ("Abitofftheside", abitofftheside), ("Higherplease", higherplease))}
