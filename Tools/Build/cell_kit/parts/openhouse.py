"""TWELVE MORE NUCLEI made as those in fullhouse.py are: somebody bringing all of the books back, a ghost with cold feet, a dragon doing marshmallows, a bear in the
refrigerator, two ends of one piece of spaghetti, a balloon seller who sold too few, a lion with a thorn and a mouse with the pliers, a rhinoceros on one toe, a
tortoise with the sofa, a seal at the horns, an elephant being ironed, and a postman up a lamp post."""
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
from .fullhouse import AHEAD, cheerer, disc, dots
from .gatherings import cone
from .household import ball
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .scenestealers import leafy
from .showstoppers import EAST, floor
from .standins import trunk
from .toybox import box
from .walkons import arms

UP = (0, 0, 1.0)


def somebody(b, tall=1.0, wide=0.23, look=(0, 1.0, 0), stride=0.0):
    """A grown person on their feet at b, facing y: legs, body and a bare head, a unit high at tall 1."""
    t = tall; s = [trunk(b(0, 0, 0.43 * t), b(0, 0.01, 0.80 * t), wide, 0.70 * wide, 0.06, 13), head(b(0, 0.02, 0.92 * t), 0.088 * t, look)] + dots(b, 0.034 * t, 0.02 + 0.095 * t, 0.945 * t, 0.013 * t)
    return s + [limb([b(e * 0.055 * t, 0, 0.46 * t), b(e * 0.062 * t, 0.02 + e * 0.4 * stride, 0.24 * t), b(e * 0.066 * t, e * stride, 0.03)], 0.092 * t, 0.2, 8) for e in SIDES] + [M.place(shoe((0, 0, 0), 1.5 * t), None, b(e * 0.066 * t, e * stride, 0)) for e in SIDES]


def book(w=0.16, d=0.22, h=0.05):
    """A shut book lying down: two boards, a spine and the pages between them."""
    return M.join(box((-w / 2, -d / 2, 0), (w / 2, d / 2, 0.16 * h)), box((-w / 2, -d / 2, 0.84 * h), (w / 2, d / 2, h)), box((-w / 2, -d / 2, 0), (-0.44 * w, d / 2, h)), box((-0.46 * w, -0.45 * d, 0.14 * h), (0.42 * w, 0.45 * d, 0.86 * h)))


def turned(deg):
    """A turn about the way up."""
    a = math.radians(deg); return np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])


def mouse(size=1.0):
    """A mouse on its back feet, looking along y."""
    s = [ball((0, 0, 0.085), (0.052, 0.050, 0.080), 1), ball((0, 0.035, 0.185), (0.040, 0.052, 0.038), 1), ball((0, 0.090, 0.180), (0.010,) * 3, 0), M.tube(soft([(0, -0.04, 0.03), (0.02, -0.12, 0.02), (0.08, -0.16, 0.06)], 3), 0.014)] + dots(lambda *v: np.array(v), 0.020, 0.075, 0.200, 0.008)
    return M.join(*s, *(M.place(disc(0.036, 0.007, 10), lean(-90, 0), (e * 0.042, 0.015, 0.232)) for e in SIDES), *(M.tube([(e * 0.035, 0.02, 0.13), (e * 0.050, 0.07, 0.12)], 0.016) for e in SIDES), *(ball((e * 0.028, 0.035, 0.012), (0.020, 0.036, 0.014), 0) for e in SIDES)) * size


def pup(size=1.0):
    """A dog sitting, looking up along y."""
    s = [M.tube([(0, -0.09, 0.05), (0, -0.05, 0.13), (0, 0.03, 0.24)], 0.120, sides=8, taper=lambda t: 1.1 - 0.4 * t), ball((0, 0.055, 0.300), (0.058, 0.062, 0.056), 1), ball((0, 0.115, 0.300), (0.030, 0.046, 0.028), 1), ball((0, 0.160, 0.308), (0.012,) * 3, 0)] + dots(lambda *v: np.array(v), 0.024, 0.102, 0.330, 0.010)
    return M.join(*s, *(M.tube([(e * 0.05, 0.04, 0.335), (e * 0.085, 0.04, 0.29), (e * 0.080, 0.05, 0.245)], 0.040, 0.014) for e in SIDES), *(M.strut((e * 0.035, 0.05, 0.18), (e * 0.038, 0.085, 0.0), 0.030) for e in SIDES), *(ball((e * 0.060, -0.03, 0.045), (0.036, 0.075, 0.046), 1) for e in SIDES), M.tube(soft([(0, -0.13, 0.05), (0, -0.20, 0.08), (0.02, -0.22, 0.17)], 3), 0.024)) * size


def overdue():
    """The first of them was due back in 1974. She has read the ending."""
    z = -0.86; p = at(z); s = []; b = lambda x, y, h: p(x, -0.12 + y, 0.17 + h)
    # the library steps, two lions no bigger than they need to be, a returns box with a slot
    s += [box((-0.52 + 0.05 * i, -0.46 + 0.05 * i, 0.0 + 0.055 * i), (0.52 - 0.05 * i, 0.34 - 0.11 * i, 0.058 + 0.055 * i)) + p(0, 0, 0) for i in range(3)]
    s += [box((0.34, 0.12, 0.0), (0.58, 0.32, 0.34)) + p(0, 0, 0), box((0.32, 0.10, 0.34), (0.60, 0.34, 0.37)) + p(0, 0, 0), box((0.38, 0.32, 0.25), (0.54, 0.345, 0.285)) + p(0, 0, 0), M.place(book(0.12, 0.16, 0.035), lean(-52, 0), p(0.46, 0.365, 0.285))]
    # her: coat, hat with a flower, arms under it all, one foot feeling for the step
    s += [trunk(b(0, 0, 0.38), b(0, 0.0, 0.76), 0.24, 0.17, 0.08, 13), lathe([(0.150, 0.08), (0.105, 0.42)], 14) + b(0, 0, 0), head(b(-0.10, 0.03, 0.88), 0.085, (-0.5, 0.86, 0))] + dots(lambda x, y, h: b(-0.10 + x, y, h), 0.030, 0.115, 0.900, 0.013) + [limb([b(e * 0.05, 0, 0.12), b(e * 0.055, 0.03 + 0.05 * e, 0.0 + 0.045 * (e > 0))], 0.060, 0.1, 7) for e in SIDES] + [M.place(shoe((0, 0, 0), 1.5), None, b(e * 0.055, 0.03 + 0.06 * e, -0.005 + 0.045 * (e > 0))) for e in SIDES]
    s += [lathe([(0.150, 0), (0.148, 0.014), (0.086, 0.018), (0.076, 0.085), (0.004, 0.095)], 16) + b(-0.10, 0.01, 0.945), M.strut(b(-0.03, 0.05, 1.0), b(0.03, 0.08, 1.12), 0.012), ball(b(0.035, 0.085, 1.135), (0.034, 0.030, 0.034), 1)]
    s += arms(b, 0.066, *(((e * 0.12, 0.02, 0.70), (e * 0.19, 0.14, 0.52), (e * 0.10, 0.31, 0.50)) for e in SIDES))
    # the books: seventeen of them, leaning, and the cat on the top one
    for i in range(17):
        w = 0.19 + 0.05 * math.sin(2.3 * i); d = 0.24 + 0.04 * math.sin(1.7 * i + 1); hh = 0.050 + 0.012 * (i % 3)
        s += [M.place(book(w, d, hh), turned(16 * math.sin(2.1 * i)), b(0.004 * i + 0.055 * math.sin(0.42 * i), 0.27 + 0.012 * math.sin(i), 0.525 + 0.0625 * i))]
    c = lambda u, y, h: b(0.068 + u + 0.02, 0.25 + y, 1.588 + h); s += [ball(c(0, -0.02, 0.040), (0.090, 0.060, 0.042), 1), ball(c(-0.085, 0.02, 0.060), (0.040, 0.040, 0.036), 1), M.tube(soft([c(0.08, 0, 0.03), c(0.14, 0.04, 0.0), c(0.13, 0.07, -0.09)], 3), 0.020)] + [cone(c(-0.085 + e * 0.022, 0.02, 0.085), c(-0.085 + e * 0.030, 0.02, 0.125), 0.016, 4) for e in SIDES]
    # those that have already gone
    s += [M.place(book(0.15, 0.20, 0.045), lean(a, c_), p(x_, y, h)) for x_, y, h, a, c_ in ((-0.30, 0.36, 0.01, 0, 0), (-0.27, 0.35, 0.06, 0, 6), (-0.44, 0.24, 0.02, 0, 0), (-0.40, 0.02, 0.50, 40, 30), (0.33, -0.05, 0.62, -30, 50))] + floor(z, 0.68)
    open_ = M.join(*(M.place(box((0, -0.09, 0), (0.12, 0.09, 0.016)), lean(0, -28 if e > 0 else 208), (0, 0, 0.03)) for e in SIDES)); pile = M.join(*(M.place(book(0.12, 0.16, 0.04), turned(20 * k), (0, 0, 0.042 * k)) for k in range(3))); reader = M.join(walker("hat", 1.25), box((-0.045, 0.085, 0.13), (0.045, 0.100, 0.20)))
    return still(*s), [troop(lambda k: (reader, pile, mouse(0.8), open_, leafy(1.1))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def coldfeet():
    """It has asked for a carpet every winter since 1640."""
    z = -0.84; p = at(z); s = []
    # the sheet: a dome that falls in folds to a hem, arms out in it, two eyes and a mouth
    rows = ((0.46, 0.16, 0.050), (0.40, 0.30, 0.036), (0.32, 0.52, 0.022), (0.265, 0.76, 0.010), (0.235, 0.94, 0.004), (0.215, 1.06, 0), (0.175, 1.17, 0), (0.100, 1.245, 0), (0.012, 1.27, 0)); t = np.arange(36) * math.tau / 36
    s += [outward(M.skin([np.column_stack([(r + f * np.cos(9 * t)) * np.cos(t), (r + f * np.cos(9 * t)) * np.sin(t), 0 * t + h + 0.6 * f * np.cos(9 * t)]) + p(0, 0, 0) for r, h, f in rows]))]
    s += [M.place(ball((0, 0, 0), (0.042, 0.022, 0.066), 1), None, p(e * 0.080, 0.212, 1.06)) for e in SIDES] + [M.tube([p(0.050 * math.cos(a), 0.238, 0.925 + 0.030 * math.sin(a)) for a in around(10)], 0.016, up=(0, 1.0, 0), closed=True)]
    for e in SIDES:
        a = soft([(e * 0.20, 0.02, 0.86), (e * 0.36, 0.13, 0.86), (e * 0.47, 0.25, 0.92 if e > 0 else 0.80)], 4); s += [M.tube([p(*v) for v in a], 0.090, 0.110, up=UP, sides=9, taper=lambda t: 1.15 - 0.45 * t), outward(M.skin([np.array([p(x, y - 0.016, h), p(x, y + 0.016, h), p(x, y + 0.016, h - 0.30 * (1 - i / 9) - 0.05), p(x, y - 0.016, h - 0.30 * (1 - i / 9) - 0.05)]) for i, (x, y, h) in enumerate(a)]))]
    # a candle in one hand, a hot water bottle under the other arm, a nightcap, and the slippers, which are rabbits
    c = lambda x, y, h: p(0.49 + x, 0.28 + y, 0.92 + h); s += [lathe([(0.075, 0), (0.085, 0.022), (0.022, 0.026), (0.022, 0.15)], 12) + c(0, 0, 0.02), cone(c(0, 0, 0.175), c(0.006, 0, 0.265), 0.024, 6), M.place(ring(0.030, 0.012, 0, 8), lean(90, 0), c(0.105, 0, 0.035))]
    s += [M.tube([p(-0.47, 0.30, 0.86), p(-0.47, 0.31, 0.80), p(-0.47, 0.31, 0.62), p(-0.47, 0.31, 0.57)], 0.180, 0.060, up=(0, 1.0, 0), sides=8, taper=lambda t: 0.55 + 0.6 * math.sin(math.pi * min(1, 0.15 + 0.8 * t))), lathe([(0.026, 0), (0.030, 0.05)], 8) + p(-0.47, 0.30, 0.85)]
    s += [M.tube(soft([p(0, 0, 1.18), p(0.03, -0.01, 1.32), p(0.14, 0.02, 1.40), p(0.24, 0.05, 1.28)], 4), 0.260, sides=11, taper=lambda t: 1.0 - 0.86 * t), ball(p(0.245, 0.05, 1.25), (0.042,) * 3, 1), M.tube([p(0.192 * math.cos(a), 0.192 * math.sin(a), 1.165) for a in around(16)], 0.042, up=UP, closed=True)]
    for e in SIDES:
        f = lambda x, y, h: p(e * 0.15 + x, 0.42 + y, h); s += [ball(f(0, 0, 0.055), (0.078, 0.130, 0.058), 2), ball(f(0, 0.110, 0.075), (0.020,) * 3, 0)] + [M.tube(soft([f(d * 0.035, 0.03, 0.10), f(d * 0.050, -0.01, 0.19), f(d * 0.085, 0.02, 0.26)], 2), 0.036, 0.018) for d in SIDES] + dots(f, 0.032, 0.105, 0.098, 0.011) + [limb([p(e * 0.13, 0.20, 0.22), p(e * 0.145, 0.33, 0.10)], 0.058, 0.0, 7)]
    # a suit of armour's helmet on a stand that has seen it before, a chest, a chain nobody has been using
    s += [lathe([(0.075, 0), (0.020, 0.03), (0.018, 0.22)], 9) + p(-0.46, -0.24, 0), ball(p(-0.46, -0.24, 0.30), (0.085, 0.100, 0.095), 2), cone(p(-0.46, -0.24, 0.385), p(-0.46, -0.34, 0.50), 0.034, 6)] + [M.strut(p(-0.46 + d, -0.145, 0.27), p(-0.46 + d, -0.145, 0.33), 0.010) for d in (-0.035, 0, 0.035)]
    s += [box((0.32, -0.42, 0.0), (0.58, -0.22, 0.16)) + p(0, 0, 0), M.place(outward(M.skin([np.column_stack([0 * t + x, 0.10 * np.cos(t), 0.10 * np.sin(t)]) for t in (np.arange(12) * math.tau / 12,) for x in (-0.135, 0.135)])), None, p(0.45, -0.32, 0.16))] + [M.place(ring(0.034, 0.014, 0, 8) * (1.0, 1.5, 1.0), lean(0, 90 * (i % 2)), p(0.30 - 0.055 * i, -0.46 - 0.01 * i, 0.035)) for i in range(8)] + floor(z, 0.66)
    boo = M.join(outward(M.skin([np.column_stack([r * np.cos(t) * (1 + f * np.cos(6 * t)), r * np.sin(t) * (1 + f * np.cos(6 * t)), 0 * t + h]) for t in (np.arange(18) * math.tau / 18,) for r, h, f in ((0.080, 0.03, 0.14), (0.062, 0.14, 0.05), (0.052, 0.21, 0), (0.012, 0.255, 0))])), *dots(lambda *v: np.array(v), 0.020, 0.050, 0.205, 0.012)); lamp = M.join(lathe([(0.055, 0), (0.060, 0.018), (0.020, 0.02), (0.018, 0.13)], 9), cone((0, 0, 0.14), (0, 0, 0.21), 0.018, 5)); runner = cheerer(1.25)
    return still(*s), [troop(lambda k: (boo, runner, lamp, boo, mouse(0.9))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def nearlydone():
    """She holds that it is all in the wrist. It is all in the breath."""
    z = -0.86; p = at(z); s = []
    # the dragon, sat up like a teapot: belly in bands, wings half open, a tail round the fire
    q = lambda x, y, h: p(x, -0.24 + y, h); s += [M.tube([q(0, -0.10, 0.04), q(0, -0.08, 0.20), q(0, 0.0, 0.46), q(0, 0.03, 0.66), q(0, 0.02, 0.84), q(0, 0.06, 1.02), q(0, 0.16, 1.14)], 0.440, 0.400, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.95 + 0.16 * math.sin(3.6 * t) - 0.66 * t)]
    s += [M.tube([q(0.150 * w * math.sin(a), d + 0.045 * w * math.cos(a), h) for a in np.linspace(-1.1, 1.1, 7)], 0.020) for h, d, w in ((0.20, 0.10, 1.2), (0.30, 0.135, 1.25), (0.40, 0.155, 1.2), (0.50, 0.16, 1.05), (0.60, 0.155, 0.90), (0.70, 0.13, 0.75))]
    s += [body([(0.00, 0.075, 0.075, 0), (0.09, 0.105, 0.095, 0), (0.18, 0.085, 0.070, -0.015), (0.27, 0.072, 0.052, -0.025), (0.33, 0.040, 0.032, -0.025)], 12) + q(0, 0.08, 1.17)] + dots(q, 0.066, 0.215, 1.245, 0.026) + [ball(q(e * 0.030, 0.400, 1.175), (0.014,) * 3, 0) for e in SIDES] + [M.tube(soft([q(e * 0.05, 0.10, 1.25), q(e * 0.085, 0.02, 1.33), q(e * 0.075, -0.07, 1.36)], 3), 0.040, taper=lambda t: 1.0 - 0.8 * t) for e in SIDES] + [cone(q(e * 0.09, 0.12, 1.19), q(e * 0.20, 0.06, 1.22), 0.030, 5) for e in SIDES]
    s += [cone(q(0, y, h), q(0, y - 0.075, h + 0.075), 0.034, 4) for y, h in ((0.05, 1.23), (-0.045, 1.05), (-0.09, 0.90), (-0.115, 0.74), (-0.155, 0.58), (-0.20, 0.42), (-0.24, 0.26))] + [ball(q(e * 0.19, 0.04, 0.12), (0.095, 0.180, 0.115), 2) for e in SIDES] + [ball(q(e * 0.20, 0.24, 0.045), (0.066, 0.110, 0.044), 1) for e in SIDES] + [cone(q(e * 0.20 + d, 0.32, 0.04), q(e * 0.20 + d, 0.40, 0.02), 0.018, 4) for e in SIDES for d in (-0.04, 0, 0.04)]
    s += [M.tube(soft([q(0.10, -0.16, 0.08), q(0.40, -0.06, 0.07), q(0.58, 0.20, 0.06), q(0.52, 0.50, 0.06), q(0.34, 0.66, 0.06)], 4), 0.140, sides=9, taper=lambda t: 1.0 - 0.72 * t), cone(q(0.36, 0.645, 0.06), q(0.22, 0.735, 0.08), 0.060, 4)]
    for e in SIDES:
        w0 = q(e * 0.12, -0.10, 0.74); tips = [q(e * 0.36, -0.16, 1.16), q(e * 0.55, -0.12, 0.98), q(e * 0.56, -0.10, 0.74), q(e * 0.42, -0.10, 0.56)]; s += [M.tube([w0, 0.5 * (w0 + v) + np.array([0, 0, 0.03]), v], 0.032, taper=lambda t: 1.0 - 0.6 * t) for v in tips]
        s += [outward(M.skin([np.array([w0 + k * (a - w0) + np.array([0, d, 0]) for a, k in ((tips[i], 0.98), (0.5 * (tips[i] + tips[i + 1]), 0.80), (tips[i + 1], 0.98))] + [w0 + np.array([0, d, 0])]) for d in (-0.007, 0.007)])) for i in range(3)]
    # the long fork with five on it, held out over a fire; the flame she is adding
    s += arms(q, 0.070, ((0.14, 0.06, 0.74), (0.25, 0.20, 0.62), (0.17, 0.36, 0.64)), ((-0.14, 0.06, 0.74), (-0.27, 0.16, 0.60), (-0.17, 0.26, 0.52))) + [M.tube([q(0.20, 0.28, 0.66), q(0.10, 0.50, 0.58), q(0.0, 0.72, 0.50)], 0.018)]
    s += [M.place(lathe([(0.036, 0), (0.042, 0.02), (0.042, 0.060), (0.034, 0.078)], 9), lean(-70, 0), q(0.125 - 0.045 * i, 0.44 + 0.10 * i, 0.60 - 0.036 * i)) for i in range(4)] + [cone(q(0.2 * x, 0.41, 1.140), q(x, 0.41 + d, 1.140 - k), w, 6) for x, d, k, w in ((0, 0.30, 0.16, 0.034), (0.07, 0.22, 0.10, 0.026), (-0.07, 0.22, 0.10, 0.026), (0, 0.20, 0.03, 0.022))]
    s += [M.strut(q(0.15 * math.cos(a), 0.74 + 0.13 * math.sin(a), 0.03), q(-0.05 * math.cos(a), 0.74 - 0.05 * math.sin(a), 0.12), 0.040, sides=6) for a in around(6)] + [cone(q(0.055 * math.cos(a), 0.74 + 0.055 * math.sin(a), 0.09), q(0.025 * math.cos(a + 1), 0.74 + 0.025 * math.sin(a + 1), 0.25 + 0.06 * (i % 2)), 0.042, 5) for i, a in enumerate(around(5))]
    # two knights on a log with biscuits ready, a sack of them, a shield for a tray
    for x, a in ((-0.42, 30), (-0.34, 10)): s += [M.place(M.join(walker(None, 1.7), lathe([(0.036, 0), (0.044, 0.02), (0.040, 0.060), (0.004, 0.085)], 9) + np.array([0, 0.055, 0.395]), cone((0, 0.05, 0.47), (0, -0.02, 0.55), 0.020, 5), M.strut((0.05, 0.12, 0.27), (0.05, 0.22, 0.36), 0.016)), turned(-a), p(x, 0.18 + 0.3 * (x + 0.42), 0))]
    s += [lathe([(0.075, 0), (0.090, 0.08), (0.045, 0.15), (0.070, 0.19)], 10) + p(0.34, 0.12, 0)] + floor(z, 0.68)
    knight = M.join(walker(None, 1.3), lathe([(0.030, 0), (0.036, 0.014), (0.030, 0.050), (0.004, 0.066)], 8) + np.array([0, 0.045, 0.300]), M.strut((0.045, 0.09, 0.18), (0.045, 0.16, 0.34), 0.012), ball((0.045, 0.165, 0.350), (0.022, 0.022, 0.026), 1)); sheep = M.join(*(ball((0.045 * math.cos(b), y, 0.12 + 0.04 * math.sin(b)), (0.046,) * 3, 1) for y in (-0.05, 0.05) for b in around(3)), ball((0, 0.125, 0.155), (0.026, 0.040, 0.028), 1), *(M.strut((e * 0.03, y, 0.08), (e * 0.03, y, 0), 0.018) for e in SIDES for y in (-0.05, 0.05)))
    return still(*s), [troop(lambda k: (knight, sheep, leafy(1.1), knight, mouse(0.8))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def shutthatdoor():
    """He only came down for some milk. He has been down since June."""
    z = -0.86; p = at(z); s = []
    # the refrigerator: back, sides, top, shelves, feet; its door wide open with bottles in the door
    B = lambda a, b: box(a, b) + p(0, 0, 0)
    s += [B((-0.36, -0.40, 0.04), (0.36, -0.36, 1.50)), B((-0.36, -0.40, 0.04), (-0.31, 0.08, 1.50)), B((0.31, -0.40, 0.04), (0.36, 0.08, 1.50)), B((-0.36, -0.40, 1.46), (0.36, 0.08, 1.51)), B((-0.36, -0.40, 0.04), (0.36, 0.08, 0.10)), B((-0.31, -0.36, 1.10), (0.31, 0.02, 1.125)), B((-0.31, -0.36, 1.32), (0.31, 0.02, 1.34))] + [lathe([(0.03, 0), (0.03, 0.05)], 8) + p(x, y, 0) for x in (-0.30, 0.30) for y in (-0.34, 0.02)]
    door = M.join(box((0, -0.03, 0.04), (0.64, 0.02, 1.50)), *(box((0.06, 0.02, h), (0.58, 0.12, h + 0.03)) for h in (0.22, 0.62, 1.04)), *(box((0.06, 0.105, h + 0.06), (0.58, 0.12, h + 0.09)) for h in (0.22, 0.62, 1.04)), M.tube([(0.60, -0.03, 0.70), (0.60, -0.075, 0.74), (0.60, -0.075, 0.96), (0.60, -0.03, 1.00)], 0.022), *(lathe([(0.034, 0), (0.034, 0.13), (0.014, 0.18), (0.014, 0.22)], 9) + np.array([0.13 + 0.12 * i, 0.065, h + 0.03]) for h in (0.22, 0.62) for i in range(4)), *(ball((0.13 + 0.08 * i, 0.065, 1.105), (0.030, 0.030, 0.040), 1) for i in range(6)))
    s += [M.place(door, turned(50), p(0.36, 0.08, 0))]
    # him: a great white bear sat in the bottom of it, feet out, one arm round a jar, something half way to his mouth
    q = lambda x, y, h: p(x, -0.10 + y, 0.10 + h); s += [M.tube([q(0, -0.02, 0.02), q(0, 0, 0.16), q(0, 0.02, 0.36), q(0, 0.03, 0.54), q(0, 0.05, 0.66)], 0.560, 0.480, up=(1.0, 0, 0), sides=15, taper=lambda t: 0.90 + 0.18 * math.sin(3.0 * t) - 0.44 * t), ball(q(0, 0.09, 0.79), (0.158, 0.145, 0.140), 2), ball(q(0, 0.225, 0.750), (0.074, 0.075, 0.056), 1), ball(q(0, 0.295, 0.775), (0.026, 0.018, 0.020), 1)] + dots(q, 0.060, 0.215, 0.835, 0.017) + [ball(q(e * 0.125, 0.06, 0.910), (0.046, 0.026, 0.046), 1) for e in SIDES]
    s += [limb(soft([q(e * 0.15, 0.10, 0.10), q(e * 0.24, 0.32, 0.12), q(e * 0.23, 0.50, 0.08)], 3), 0.180, 0.2, 9) for e in SIDES] + [M.place(ball((0, 0, 0), (0.088, 0.034, 0.105), 2), None, q(e * 0.23, 0.555, 0.105)) for e in SIDES] + [ball(q(e * 0.23 + 0.046 * c, 0.595, 0.150 - 0.012 * c * c), (0.018, 0.012, 0.018), 0) for e in SIDES for c in (-1, 0, 1)] + [ball(q(e * 0.23, 0.592, 0.085), (0.038, 0.012, 0.030), 1) for e in SIDES]
    s += arms(q, 0.120, ((0.21, 0.06, 0.54), (0.33, 0.22, 0.44), (0.16, 0.33, 0.68)), ((-0.21, 0.06, 0.54), (-0.31, 0.20, 0.34), (-0.12, 0.30, 0.30))) + [lathe([(0.070, 0), (0.082, 0.03), (0.082, 0.13), (0.056, 0.16), (0.066, 0.165), (0.066, 0.195)], 12) + q(-0.10, 0.34, 0.20), M.place(M.join(ball((0, 0, 0), (0.044, 0.044, 0.085), 1), M.strut((0, 0, 0.07), (0, 0, 0.15), 0.022), ball((0, 0, 0.155), (0.026, 0.018, 0.018), 0)), lean(0, -60), q(0.12, 0.37, 0.72))]
    # what is left on the shelves, a penguin on the top one, everything he has had on the floor, a mouse with one pea
    s += [lathe([(0.09, 0), (0.10, 0.02), (0.075, 0.03), (0.06, 0.13), (0.004, 0.14)], 12) + p(-0.17, -0.12, 1.125), lathe([(0.055, 0), (0.055, 0.12)], 9) + p(0.20, -0.14, 1.125), lathe([(0.055, 0), (0.055, 0.10)], 9) + p(0.06, -0.18, 1.125), ball(p(0.10, -0.08, 1.585), (0.052, 0.050, 0.080), 1), ball(p(0.10, -0.075, 1.680), (0.036,) * 3, 1), cone(p(0.10, -0.045, 1.680), p(0.10, 0.015, 1.670), 0.012, 4)] + [M.tube([p(0.10 + e * 0.045, -0.08, 1.63), p(0.10 + e * 0.075, -0.07, 1.55)], 0.012, 0.036, up=(0, 1.0, 0)) for e in SIDES]
    s += [M.place(lathe([(0.030, 0), (0.030, 0.11), (0.013, 0.15), (0.013, 0.18)], 8), lean(a, b), p(x, y, 0.03)) for x, y, a, b in ((-0.42, 0.16, 90, 20), (-0.50, 0.02, 0, 0), (-0.30, 0.50, 80, 60))] + [M.place(M.join(ring(0.05, 0.012, 0, 10), *(M.strut((0.05 * c, -0.1, 0), (0.05 * c, 0.1, 0), 0.008) for c in (-0.5, 0.5))), None, p(-0.46, 0.33, 0.02)), M.place(mouse(0.95), turned(160), p(0.02, 0.60, 0)), ball(p(0.0, 0.50, 0.12), (0.020,) * 3, 1)] + floor(z, 0.70)
    bottle = M.join(lathe([(0.040, 0), (0.044, 0.02), (0.044, 0.13), (0.018, 0.18), (0.018, 0.22), (0.024, 0.225), (0.024, 0.24)], 9)); chicken = M.join(lathe([(0.10, 0), (0.105, 0.012)], 12), ball((0, 0, 0.065), (0.060, 0.080, 0.055), 1), *(limb([(e * 0.04, 0.04, 0.06), (e * 0.055, 0.11, 0.10)], 0.030, 0.3, 5) for e in SIDES)); cub = M.join(ball((0, -0.03, 0.09), (0.055, 0.085, 0.055), 1), ball((0, 0.085, 0.130), (0.040, 0.046, 0.038), 1), ball((0, 0.130, 0.120), (0.018, 0.022, 0.015), 0), *(ball((e * 0.030, 0.075, 0.168), (0.013,) * 3, 0) for e in SIDES), *(M.strut((e * 0.03, y, 0.07), (e * 0.03, y, 0), 0.032) for e in SIDES for y in (-0.08, 0.03)))
    return still(*s), [troop(lambda k: (bottle, cub, chicken, cub, mouse(0.8))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def meetinthemiddle():
    """One of them is being romantic. One of them is having his dinner."""
    z = -0.86; p = at(z); s = []
    # the table and its cloth, a bottle with a candle in, the bowl, its hill of it
    s += [lathe([(0.40, 0.30), (0.385, 0.50), (0.375, 0.52), (0.01, 0.525)], 28) + p(0, 0, 0), lathe([(0.20, 0), (0.05, 0.04), (0.045, 0.40)], 14) + p(0, 0, 0)] + [cone(p(0.395 * math.cos(a), 0.395 * math.sin(a), 0.315), p(0.415 * math.cos(a), 0.415 * math.sin(a), 0.225), 0.040, 4) for a in around(14)]
    s += [lathe([(0.055, 0), (0.060, 0.02), (0.060, 0.12), (0.020, 0.18), (0.020, 0.23)], 11) + p(0, -0.26, 0.52), lathe([(0.013, 0), (0.013, 0.10)], 6) + p(0, -0.26, 0.75), cone(p(0, -0.26, 0.86), p(0, -0.26, 0.94), 0.016, 5), lathe([(0.09, 0), (0.17, 0.055), (0.18, 0.075), (0.165, 0.07)], 18) + p(0, 0.02, 0.525)]
    s += [M.tube([p(r * math.cos(t + o) * (1 - 0.3 * math.sin(2 * t)), 0.02 + r * math.sin(t + o), h + 0.02 * math.sin(3 * t + o)) for t in around(14)], 0.022, closed=True) for r, h, o in ((0.135, 0.600, 0), (0.115, 0.630, 1), (0.095, 0.655, 2), (0.070, 0.680, 3), (0.045, 0.700, 4))] + [ball(p(x, 0.02 + y, h), (0.040,) * 3, 1) for x, y, h in ((0.05, 0.04, 0.725), (-0.05, 0.05, 0.715), (0, -0.05, 0.735), (0.0, 0.115, 0.665))]
    # him on a chair with a napkin, hands under his chin; the dog on hers, ears down; both looking
    b = lambda x, y, h: p(-0.52 + y, -x, h); s += [trunk(b(0, 0, 0.34), b(0, 0.04, 0.76), 0.25, 0.18, 0.06, 13), head(b(0, 0.09, 0.89), 0.105, (1.0, 0, 0))] + dots(b, 0.040, 0.195, 0.920, 0.015) + [M.tube(soft([b(e * 0.004, 0.205, 0.862), b(e * 0.050, 0.195, 0.852), b(e * 0.085, 0.165, 0.885)], 3), 0.022, taper=lambda t: 1.0 - 0.7 * t) for e in SIDES] + arms(b, 0.066, *(((e * 0.13, 0.05, 0.70), (e * 0.20, 0.19, 0.56), (e * 0.11, 0.28, 0.62)) for e in SIDES))
    s += [limb(soft([b(e * 0.07, 0.02, 0.34), b(e * 0.085, 0.20, 0.33), b(e * 0.085, 0.22, 0.04)], 3), 0.085, 0.2, 7) for e in SIDES] + [ball(b(e * 0.085, 0.25, 0.03), (0.062, 0.036, 0.030), 1) for e in SIDES] + [cone(b(0, 0.115, 0.76), b(0, 0.150, 0.56), 0.075, 3), lathe([(0.095, 0), (0.092, 0.02), (0.062, 0.05)], 12) + b(0, 0.075, 0.975)]
    g = lambda x, y, h: p(0.50 - y, x, h); s += [M.tube([g(0, -0.06, 0.32), g(0, -0.04, 0.44), g(0, 0.03, 0.62), g(0, 0.06, 0.74)], 0.270, 0.240, up=(0, 1.0, 0), sides=12, taper=lambda t: 1.05 - 0.45 * t), ball(g(0, 0.09, 0.86), (0.110, 0.108, 0.108), 2), ball(g(0, 0.195, 0.830), (0.085, 0.056, 0.048), 1), ball(g(0, 0.275, 0.850), (0.018, 0.024, 0.018), 0)] + dots(g, 0.045, 0.185, 0.905, 0.016) + [M.tube(soft([g(e * 0.07, 0.07, 0.95), g(e * 0.13, 0.06, 0.93), g(e * 0.145, 0.08, 0.78)], 3), 0.036, 0.075, up=(1.0, 0, 0), taper=lambda t: 0.7 + 0.5 * t) for e in SIDES]
    s += [limb([g(e * 0.07, 0.07, 0.64), g(e * 0.085, 0.13, 0.55), g(e * 0.080, 0.17, 0.535)], 0.062, 0.1, 7) for e in SIDES] + [ball(g(e * 0.11, 0.02, 0.36), (0.12, 0.060, 0.080), 1) for e in SIDES] + [M.tube(soft([g(0, -0.16, 0.36), g(0.02, -0.28, 0.40), g(0.05, -0.30, 0.54)], 3), 0.040, taper=lambda t: 1.0 - 0.5 * t), M.tube([g(0.093 * math.cos(a), 0.055 + 0.093 * math.sin(a), 0.745) for a in around(12)], 0.022, up=UP, closed=True)]
    for c in (b, g): s += [M.place(box((-0.17, -0.15, 0), (0.17, 0.16, 0.035)), None if c is None else EAST, c(0, 0, 0.27)), *(M.strut(c(e * 0.14, y, 0.28), c(e * 0.15, y, 0.0), 0.026) for e in SIDES for y in (-0.13, 0.13)), *(M.strut(c(e * 0.14, -0.14, 0.28), c(e * 0.13, -0.20, 0.78), 0.024) for e in SIDES), *(M.strut(c(-0.13, -0.19 - 0.0, h), c(0.13, -0.19, h), 0.022) for h in (0.52, 0.64, 0.76))]
    # the one piece, over the candle's hill, from the one mouth to the other
    s += [M.tube(soft([b(0, 0.195, 0.832), p(-0.17, 0, 0.80), p(-0.04, 0.01, 0.775), p(0.08, 0, 0.78), g(0, 0.262, 0.815)], 5), 0.018)] + floor(z, 0.70)
    fiddler = M.join(walker("hat", 1.35), M.place(M.join(ball((0, 0, 0), (0.026, 0.016, 0.040), 1), M.strut((0, 0, 0.03), (0, 0, 0.12), 0.010)), lean(0, 60), (0.03, 0.10, 0.23)), M.strut((-0.06, 0.13, 0.24), (0.09, 0.12, 0.30), 0.007)); plate = M.join(lathe([(0.06, 0), (0.10, 0.02), (0.095, 0.018)], 12), *(M.tube([(r * math.cos(t), r * math.sin(t), 0.03 + 0.5 * (0.06 - r)) for t in around(8)], 0.014, closed=True) for r in (0.06, 0.035)), ball((0, 0, 0.055), (0.022,) * 3, 1)); flask = M.join(lathe([(0.035, 0), (0.046, 0.03), (0.046, 0.08), (0.014, 0.14), (0.014, 0.21)], 9))
    return still(*s), [troop(lambda k: (fiddler, plate, pup(0.72), flask)[k % 4] * 1.15, 20, 0.92, z, 1.0, 5)]


def onetoomany():
    """He should have sold one before lunch."""
    z = -0.86; p = at(z); s = []; q = lambda x, y, h: p(x, y, 0.42 + h)
    # him, going: legs running on nothing, a striped jacket, hat leaving, all the strings in both hands
    s += [trunk(q(0, 0, 0.20), q(0, 0.02, 0.50), 0.21, 0.15, 0.05, 13), head(q(0, 0.03, 0.605), 0.085, (0.1, 1.0, 0))] + dots(q, 0.034, 0.115, 0.632, 0.016) + [ball(q(0, 0.118, 0.572), (0.022, 0.012, 0.026), 1)] + [M.tube([q(0.112 * math.cos(a), 0.012 + 0.080 * math.sin(a), h) for a in around(14)], 0.014, up=UP, closed=True) for h in (0.28, 0.35, 0.42)]
    s += [limb(soft([q(0.05, 0, 0.22), q(0.10, 0.15, 0.10), q(0.09, 0.09, -0.08)], 3), 0.082, 0.2, 8), limb(soft([q(-0.05, 0, 0.22), q(-0.08, -0.04, 0.02), q(-0.09, -0.19, -0.08)], 3), 0.082, 0.2, 8), M.place(shoe((0, 0, 0), 1.5), lean(-20, 0), q(0.09, 0.08, -0.13)), M.place(shoe((0, 0, 0), 1.5), lean(-70, 0), q(-0.09, -0.20, -0.12))]
    s += arms(q, 0.060, *(((e * 0.10, 0.01, 0.46), (e * 0.16, 0.06, 0.60), (e * 0.025, 0.05, 0.78)) for e in SIDES)) + [M.place(M.join(lathe([(0.10, 0), (0.098, 0.012), (0.060, 0.015), (0.056, 0.075), (0.004, 0.080)], 13)), lean(20, 40), q(0.24, -0.02, 0.44))]
    # the balloons, a great bunch, two of them animals and one a fish
    k = 0
    for h, r, n in ((1.02, 0.24, 6), (1.18, 0.30, 7), (1.32, 0.17, 4), (1.42, 0.0, 1)):
        for a in around(n, 0.4 * h * 7):
            c = q(r * math.cos(a), 0.05 + r * math.sin(a), h); s += [ball(c, (0.092, 0.092, 0.108), 2 if k % 3 == 0 else 1), cone(c - np.array([0, 0, 0.10]), c - np.array([0, 0, 0.135]), 0.018, 4), M.strut(c - np.array([0, 0, 0.12]), q(0, 0.05, 0.80), 0.006, sides=3)]
            if k in (2, 9, 11): s += [ball(c + np.array([e * 0.075, 0, 0.095]), (0.046, 0.030, 0.046), 1) for e in SIDES]
            k += 1
    # what he has left behind: his cart, its wheels and parasol, a small girl with the one that she did buy, everybody's arms up
    s += [box((-0.52, -0.30, 0.16), (-0.18, -0.08, 0.32)) + p(0, 0, 0), M.strut(p(-0.35, -0.19, 0.32), p(-0.35, -0.19, 0.66), 0.018), lathe([(0.20, 0), (0.12, 0.08), (0.004, 0.12)], 10) + p(-0.35, -0.19, 0.62), M.strut(p(-0.18, -0.10, 0.28), p(-0.03, -0.10, 0.34), 0.020), M.strut(p(-0.18, -0.28, 0.28), p(-0.03, -0.28, 0.34), 0.020), M.strut(p(-0.03, -0.30, 0.34), p(-0.03, -0.08, 0.34), 0.022)]
    s += [M.place(M.join(ring(0.10, 0.022, 0, 16), *(M.strut((0.095 * math.cos(a), 0.095 * math.sin(a), 0), (-0.095 * math.cos(a), -0.095 * math.sin(a), 0), 0.012) for a in np.arange(4) * math.pi / 4)), lean(90, 0), p(-0.40, y, 0.10)) for y in (-0.33, -0.05)]
    s += [M.place(walker("hat", 1.7), turned(35), p(0.36, 0.12, 0)), M.strut(p(0.34, 0.22, 0.24), p(0.38, 0.24, 0.62), 0.007, sides=3), ball(p(0.38, 0.24, 0.72), (0.080, 0.080, 0.094), 2), M.place(cheerer(1.8), turned(200), p(0.12, 0.44, 0)), M.place(cheerer(1.6), turned(120), p(0.44, -0.26, 0)), M.place(cheerer(1.7), turned(-160), p(-0.20, 0.42, 0)), M.place(pup(0.85), turned(150), p(-0.42, 0.26, 0))] + floor(z, 0.64)
    kid = M.join(walker(None, 1.15), M.strut((0.045, 0.07, 0.10), (0.050, 0.08, 0.36), 0.006, sides=3), ball((0.050, 0.08, 0.42), (0.052, 0.052, 0.062), 1)); bench = M.join(box((-0.12, -0.04, 0.09), (0.12, 0.04, 0.105)), box((-0.12, -0.05, 0.13), (0.12, -0.04, 0.20)), *(M.strut((e * 0.10, y, 0.10), (e * 0.10, y, 0), 0.014) for e in SIDES for y in (-0.035, 0.035)), *(M.strut((e * 0.10, -0.045, 0.10), (e * 0.10, -0.045, 0.20), 0.012) for e in SIDES))
    return still(*s), [troop(lambda k: (kid, leafy(1.2), bench, kid, pup(0.65))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def thismaysting():
    """The mouse has asked him to think of somewhere nice."""
    z = -0.86; p = at(z); s = []; q = lambda x, y, h: p(x, -0.12 + y, h)
    # him, sat down hard: haunches, chest, a mane in three rows of points, eyes shut, teeth together, tail stiff
    s += [M.tube([q(0, -0.20, 0.05), q(0, -0.16, 0.24), q(0, -0.06, 0.50), q(0, 0.02, 0.74), q(0, 0.04, 0.88)], 0.500, 0.470, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.90 + 0.12 * math.sin(3.0 * t) - 0.38 * t), ball(q(0, 0.09, 1.06), (0.165, 0.150, 0.165), 2), ball(q(0, 0.235, 1.005), (0.090, 0.070, 0.062), 2), ball(q(0, 0.300, 1.040), (0.034, 0.020, 0.022), 1)]
    for i, (n, r0, r1, y0) in enumerate(((15, 0.150, 0.310, 0.10), (15, 0.150, 0.340, 0.02), (13, 0.130, 0.320, -0.06))): s += [cone(q(r0 * math.cos(a), y0, 1.05 + r0 * math.sin(a)), q(r1 * math.cos(a), y0 - 0.07, 1.04 + r1 * math.sin(a)), 0.060, 5) for a in around(n, 0.2 * i)]
    s += [M.tube([q(e * 0.030, 0.232, 1.115), q(e * 0.065, 0.225, 1.130), q(e * 0.100, 0.195, 1.112)], 0.016) for e in SIDES] + [M.tube([q(e * 0.025, 0.240, 1.165), q(e * 0.11, 0.190, 1.205)], 0.022) for e in SIDES] + [M.tube([q(x, 0.300, 0.968 + 0.012 * (i % 2)) for i, x in enumerate(np.linspace(-0.062, 0.062, 8))], 0.012)] + [M.tube([q(e * 0.05, 0.285, 1.00 + 0.014 * i), q(e * 0.22, 0.27, 0.99 + 0.045 * i)], 0.007) for e in SIDES for i in (-1, 0, 1)]
    s += [ball(q(e * 0.21, -0.06, 0.15), (0.120, 0.200, 0.150), 2) for e in SIDES] + [ball(q(e * 0.23, 0.17, 0.045), (0.080, 0.110, 0.046), 1) for e in SIDES] + [limb(soft([q(-0.14, 0.10, 0.70), q(-0.18, 0.19, 0.38), q(-0.16, 0.19, 0.05)], 3), 0.140, 0.15, 9), ball(q(-0.16, 0.24, 0.045), (0.080, 0.095, 0.045), 1)]
    s += [M.tube(soft([q(0.05, -0.38, 0.06), q(0.20, -0.44, 0.22), q(0.34, -0.36, 0.50), q(0.38, -0.32, 0.78)], 4), 0.050), *(cone(q(0.38, -0.32, 0.77), q(0.38 + 0.07 * math.cos(a), -0.32 + 0.07 * math.sin(a), 0.93), 0.034, 5) for a in around(5)), cone(q(0.38, -0.32, 0.77), q(0.38, -0.32, 0.97), 0.040, 5)]
    # the paw held out, pads up, the thorn in it, the mouse on a stool with both feet against him
    w = lambda x, y, h: q(0.24 + x, 0.50 + y, 0.46 + h); s += [limb(soft([q(0.14, 0.10, 0.70), q(0.26, 0.26, 0.52), w(0, -0.08, 0)], 3), 0.140, 0.10, 9), ball(w(0, 0, 0), (0.105, 0.060, 0.105), 2), ball(w(0, 0.055, -0.025), (0.052, 0.018, 0.040), 1)] + [ball(w(d, 0.052, 0.055 - 6 * d * d), (0.022, 0.016, 0.026), 1) for d in (-0.066, -0.023, 0.023, 0.066)] + [cone(w(0.0, 0.055, -0.02), w(0.0, 0.200, 0.005), 0.020, 5)]
    s += [M.place(mouse(1.25), turned(180), p(0.24, 0.66, 0.22)), box((0.14, 0.585, 0.19), (0.34, 0.735, 0.22)) + p(0, 0, 0), *(M.strut(p(0.24 + e * 0.08, y, 0.19), p(0.24 + e * 0.09, y, 0), 0.018) for e in SIDES for y in (0.60, 0.72)), *(M.tube([p(0.24 + e * 0.045, 0.60, 0.395), p(0.24 + e * 0.020, 0.575, 0.435), p(0.24 - e * 0.012, 0.545, 0.460)], 0.014) for e in SIDES)]
    # the bag, bandage, a lamp, a nurse who is another mouse with a very long roll
    s += [box((0.42, 0.34, 0), (0.60, 0.46, 0.12)) + p(0, 0, 0), M.tube([p(0.47, 0.40, 0.12), p(0.48, 0.40, 0.17), p(0.54, 0.40, 0.17), p(0.55, 0.40, 0.12)], 0.014), box((0.495, 0.462, 0.03), (0.525, 0.472, 0.10)) + p(0, 0, 0), box((0.475, 0.462, 0.05), (0.545, 0.472, 0.08)) + p(0, 0, 0), M.place(mouse(1.0), turned(-60), p(-0.44, 0.34, 0)), M.place(lathe([(0.065, -0.05), (0.065, 0.05)], 13), lean(90, 0), p(-0.34, 0.42, 0.065)), M.tube(soft([p(-0.34, 0.42, 0.005), p(-0.18, 0.48, 0.008), p(-0.02, 0.50, 0.03), p(0.10, 0.46, 0.008)], 3), 0.080, 0.010, up=UP)] + floor(z, 0.68)
    palm = M.join(M.tube([(0, 0, 0), (0.02, 0, 0.14), (0, 0, 0.27)], 0.028, sides=5), *(M.tube([(0, 0, 0.27), (0.07 * math.cos(a), 0.07 * math.sin(a), 0.30), (0.13 * math.cos(a), 0.13 * math.sin(a), 0.23)], 0.034, 0.008, taper=lambda t: 1.1 - 0.8 * t) for a in around(6))); bird_ = M.join(M.strut((0.01, 0, 0), (0.01, 0, 0.07), 0.008), M.strut((-0.01, 0, 0), (-0.01, 0, 0.07), 0.008), ball((0, 0, 0.10), (0.036, 0.060, 0.038), 1), ball((0, 0.055, 0.145), (0.026,) * 3, 1), cone((0, 0.075, 0.145), (0, 0.120, 0.140), 0.012, 4)); cub = M.join(ball((0, -0.03, 0.09), (0.050, 0.085, 0.050), 1), ball((0, 0.075, 0.140), (0.044,) * 3, 1), *(ball((e * 0.034, 0.065, 0.180), (0.014,) * 3, 0) for e in SIDES), *(M.strut((e * 0.03, y, 0.07), (e * 0.03, y, 0), 0.028) for e in SIDES for y in (-0.08, 0.03)), M.tube([(0, -0.11, 0.09), (0.03, -0.16, 0.13), (0.02, -0.17, 0.19)], 0.014))
    return still(*s), [troop(lambda k: (cub, palm, bird_, mouse(0.85), palm)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def andpointe():
    """Madame says lightly. Madame has moved the piano."""
    z = -0.86; p = at(z); s = []; q = lambda x, y, h: p(x, y, 0.40 + h)
    # her: up on one toe, the other leg out behind, body, a skirt that stands out, a bodice, arms over her head
    s += [M.tube([q(0, 0, 0.16), q(0, 0, 0.26), q(0, 0, 0.42), q(0, 0.02, 0.58), q(0, 0.04, 0.70)], 0.420, 0.370, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.80 + 0.26 * math.sin(2.8 * t) - 0.24 * t)]
    t = np.arange(40) * math.tau / 40; s += [outward(M.skin([np.column_stack([r * np.cos(t), r * np.sin(t), h + f * np.cos(10 * t + o)]) + q(0, 0, 0) for r, h, f in ((0.17, 0.270, 0), (0.46, 0.265 + d, 0.030), (0.47, 0.250 + d, 0.030), (0.17, 0.245, 0))])) for d, o in ((0.05, 0), (-0.02, 1.6))]
    s += [limb([q(0.05, 0, 0.20), q(0.03, 0.01, 0.0), q(0.0, 0, -0.24)], 0.150, 0.35, 9), cone(q(0, 0, -0.22), q(0, 0.0, -0.375), 0.066, 9), limb(soft([q(-0.06, -0.03, 0.20), q(-0.18, -0.26, 0.24), q(-0.24, -0.50, 0.36)], 3), 0.140, 0.35, 9), cone(q(-0.238, -0.49, 0.355), q(-0.29, -0.60, 0.44), 0.060, 8)] + [M.tube([q(0.056 * math.cos(9 * u), 0.056 * math.sin(9 * u), -0.20 + 0.16 * u) for u in np.linspace(0, 1, 14)], 0.012)]
    # the head, turned up: a long face, two horns, ears like leaves, a small tiara, lashes
    f = lambda x, y, h: q(x, 0.06 + y, 0.82 + h); s += [body([(-0.08, 0.090, 0.090, 0.0), (0.02, 0.120, 0.120, 0.02), (0.13, 0.100, 0.095, 0.03), (0.23, 0.088, 0.078, 0.045), (0.30, 0.060, 0.056, 0.055)], 12) + f(0, 0, 0), M.tube([q(0, 0.03, 0.66), q(0, 0.03, 0.80)], 0.220, sides=11), M.tube(soft([f(0, 0.255, 0.11), f(0, 0.300, 0.21), f(0, 0.270, 0.33)], 3), 0.070, sides=8, taper=lambda t: 1.0 - 0.9 * t), cone(f(0, 0.155, 0.12), f(0, 0.165, 0.21), 0.030, 7)] + dots(f, 0.088, 0.115, 0.080, 0.018)
    s += [M.tube([f(e * 0.095, 0.110 + 0.012 * d, 0.095), f(e * 0.125, 0.130 + 0.025 * d, 0.125)], 0.007) for e in SIDES for d in (-1, 0, 1)] + [M.tube(soft([f(e * 0.07, -0.01, 0.12), f(e * 0.125, -0.02, 0.20), f(e * 0.115, -0.02, 0.27)], 3), 0.066, 0.026, taper=lambda t: 0.5 + 1.9 * t * (1 - t)) for e in SIDES] + [ball(f(e * 0.030, 0.345, 0.065), (0.010,) * 3, 0) for e in SIDES] + [cone(f(d, 0.03 + 0.02 * (1 - abs(d) / 0.06), 0.135), f(1.2 * d, 0.02, 0.235 - 0.6 * abs(d)), 0.018, 4) for d in (-0.06, -0.03, 0, 0.03, 0.06)]
    s += [limb(soft([q(e * 0.17, 0.04, 0.60), q(e * 0.36, 0.05, 0.76), q(e * 0.33, 0.06, 1.02), q(e * 0.10, 0.06, 1.24)], 4), 0.110, 0.35, 9) for e in SIDES] + [ball(q(e * 0.085, 0.06, 1.25), (0.046, 0.036, 0.036), 1) for e in SIDES] + [M.tube([q(e * 0.10, 0.17, 0.42), q(e * 0.02, 0.20, 0.52), q(e * 0.11, 0.17, 0.62)], 0.014) for e in SIDES]
    # the barre, the mirror's worth of a small class doing it properly, boards that have gone, the pianist looking round
    s += [lathe([(0.018, 0), (0.018, 0.42)], 7) + p(x, -0.46, 0) for x in (0.10, 0.50)] + [M.strut(p(0.06, -0.46, 0.41), p(0.54, -0.46, 0.41), 0.026, sides=6)] + [M.strut(p(0.04 * math.cos(a), 0.04 * math.sin(a), 0.03), p(0.17 * math.cos(a), 0.17 * math.sin(a), 0.045), 0.012) for a in around(9)] + [M.place(box((-0.09, -0.02, 0), (0.09, 0.02, 0.014)), lean(30, 40 * e), p(e * 0.20, 0.10, 0.04)) for e in SIDES]
    s += [box((-0.60, 0.10, 0), (-0.34, 0.24, 0.32)) + p(0, 0, 0), box((-0.60, 0.24, 0.16), (-0.34, 0.31, 0.20)) + p(0, 0, 0), M.place(walker("hat", 1.6), turned(200), p(-0.46, 0.46, 0)), M.place(M.join(walker(None, 1.8), M.strut((0.05, 0.10, 0.20), (0.05, 0.13, 0.0), 0.012)), turned(-60), p(0.40, 0.30, 0))] + floor(z, 0.70)
    small = M.join(ball((0, 0, 0.17), (0.036, 0.032, 0.050), 1), ball((0, 0.004, 0.25), (0.028,) * 3, 1), lathe([(0.020, 0.15), (0.095, 0.145), (0.020, 0.135)], 14), M.strut((0, 0, 0.14), (0, 0, 0.0), 0.016), M.tube([(0, -0.01, 0.13), (0.01, -0.07, 0.13), (0.01, -0.13, 0.16)], 0.016), *(M.tube(soft([(e * 0.03, 0, 0.20), (e * 0.075, 0.01, 0.25), (e * 0.020, 0.01, 0.33)], 2), 0.012) for e in SIDES)); note = M.join(ball((0, 0, 0.06), (0.036, 0.018, 0.026), 1), M.strut((0.030, 0, 0.06), (0.030, 0, 0.20), 0.010), M.tube([(0.030, 0, 0.20), (0.065, 0, 0.17), (0.060, 0, 0.13)], 0.016, 0.010)); hippo = M.join(ball((0, 0, 0.13), (0.062, 0.056, 0.075), 1), ball((0, 0.04, 0.24), (0.046, 0.062, 0.042), 1), lathe([(0.04, 0.115), (0.115, 0.110), (0.04, 0.10)], 14), *(M.strut((e * 0.03, 0, 0.09), (e * 0.03, 0, 0), 0.030) for e in SIDES), *(ball((e * 0.028, 0.01, 0.285), (0.012,) * 3, 0) for e in SIDES))
    return still(*s), [troop(lambda k: (small, note, hippo, small, note)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def homedelivery():
    """Between nine and one, they said. They did not say of what."""
    z = -0.86; p = at(z); s = []
    # the tortoise: a high shell in plates, legs like drums, a neck out, a delivery cap
    t = np.arange(22) * math.tau / 22; s += [outward(M.skin([np.column_stack([0.40 * r * np.cos(t), 0.50 * r * np.sin(t), 0 * t + h]) + p(0, 0, 0) for r, h in ((0.86, 0.17), (1.0, 0.20), (1.0, 0.235), (0.94, 0.33), (0.78, 0.44), (0.52, 0.52), (0.02, 0.55))]))]
    s += [M.tube([p(0.41 * k * math.cos(a) + cx, 0.51 * k * math.sin(a) + cy, h) for a in around(6)], 0.022, up=UP, closed=True) for cx, cy, k, h in ((0, 0, 0.36, 0.548),)] + [M.tube([p(0.40 * r * math.cos(a), 0.50 * r * math.sin(a), h + 0.006) for r, h in ((0.36, 0.540), (0.55, 0.512), (0.80, 0.430), (0.95, 0.325), (1.0, 0.235))], 0.020) for a in around(10, 0.3)] + [M.tube([p(0.40 * 0.80 * math.cos(a), 0.50 * 0.80 * math.sin(a), 0.436) for a in around(20)], 0.018, up=UP, closed=True)]
    s += [M.tube([p(e * 0.27, y, 0.24), p(e * 0.31, 1.06 * y, 0.12), p(e * 0.31, 1.08 * y, 0.0)], 0.140, sides=9, taper=lambda t: 0.95 + 0.12 * t) for e in SIDES for y in (-0.30, 0.31)] + [cone(p(e * 0.31 + d, y + 0.065, 0.02), p(e * 0.31 + d, y + 0.11, 0.006), 0.015, 4) for e in SIDES for y in (-0.32, 0.335) for d in (-0.035, 0, 0.035)]
    h_ = lambda x, y, h: p(x, 0.68 + y, 0.40 + h); s += [M.tube(soft([p(0, 0.38, 0.25), p(0, 0.54, 0.27), h_(0, -0.02, -0.04)], 3), 0.150, sides=10, taper=lambda t: 1.1 - 0.25 * t), ball(h_(0, 0.03, 0.02), (0.088, 0.112, 0.082), 2), M.tube([h_(0.060 * math.cos(a), 0.065 + 0.075 * math.sin(a), -0.015) for a in np.linspace(0, math.pi, 7)], 0.010)] + dots(h_, 0.058, 0.090, 0.050, 0.017) + [lathe([(0.076, 0), (0.080, 0.035), (0.088, 0.060), (0.004, 0.072)], 13) + h_(0, 0.0, 0.080), M.place(ball((0, 0, 0), (0.060, 0.050, 0.008), 1), lean(-10, 0), h_(0, 0.095, 0.088)), cone(p(0, -0.48, 0.21), p(0, -0.62, 0.15), 0.036, 6)]
    # the sofa on top, roped on, its cushions, two people still on it with the tea, the lamp, the cat and the clock
    B = lambda a, b: box(a, b) + p(0, 0, 0.53); s += [B((-0.17, -0.42, 0.05), (0.19, 0.42, 0.17)), B((-0.24, -0.42, 0.05), (-0.15, 0.42, 0.42))] + [M.place(lathe([(0.055, -0.21), (0.055, 0.21)], 12), lean(0, 90), p(-0.01, e * 0.42, 0.53 + 0.27)) for e in SIDES] + [B((-0.20, e * 0.42 - 0.05, 0.05), (0.19, e * 0.42 + 0.05, 0.27)) for e in SIDES] + [B((-0.14, y, 0.172), (0.20, y + 0.255, 0.215)) for y in (-0.365, -0.110, 0.115)] + [lathe([(0.022, 0), (0.016, 0.06)], 7) + p(x, y, 0.525) for x in (-0.18, 0.15) for y in (-0.38, 0.38)]
    s += [M.tube([p(0.42 * math.cos(a), y, 0.50 + 0.47 * math.sin(a)) for a in np.linspace(-0.55, math.pi + 0.55, 14)], 0.016) for y in (-0.30, 0.30)]
    for y, hat, m in ((-0.17, True, 1), (0.16, False, -1)):
        r = lambda x, v, h: p(-0.02 + v, y - x, 0.745 + h); s += [trunk(r(0, -0.02, 0.0), r(0, -0.02, 0.24), 0.155, 0.115, 0.05, 11), head(r(0, 0.0, 0.325), 0.062, (1.0, 0.3 * m, 0))] + [limb(soft([r(e * 0.04, 0.0, 0.02), r(e * 0.05, 0.20, 0.03), r(e * 0.05, 0.23, -0.17)], 3), 0.056, 0.2, 7) for e in SIDES] + arms(r, 0.040, *(((e * 0.075, 0, 0.21), (e * 0.11, 0.09, 0.12), (e * 0.030, 0.15, 0.17)) for e in SIDES)) + [lathe([(0.020, 0), (0.028, 0.040)], 8) + r(0, 0.165, 0.175)] + ([lathe([(0.105, 0), (0.100, 0.010), (0.056, 0.014), (0.050, 0.055)], 12) + r(0, 0, 0.365)] if hat else [ball(r(0, -0.02, 0.385), (0.055, 0.060, 0.035), 1)])
    s += [lathe([(0.060, 0), (0.012, 0.02), (0.012, 0.30)], 9) + p(-0.10, 0.42, 0.855), lathe([(0.095, 0), (0.055, 0.11)], 12) + p(-0.10, 0.42, 1.13), ball(p(-0.06, -0.42, 0.90), (0.070, 0.055, 0.045), 1), ball(p(0.02, -0.42, 0.945), (0.036,) * 3, 1)] + [cone(p(0.02, -0.42 + e * 0.020, 0.97), p(0.02, -0.42 + e * 0.026, 1.015), 0.014, 4) for e in SIDES] + floor(z, 0.72)
    carton = M.join(box((-0.07, -0.07, 0), (0.07, 0.07, 0.12)), box((-0.075, -0.02, 0.115), (0.075, 0.02, 0.125))); mover = M.join(walker("cap", 1.35), box((-0.05, 0.10, 0.12), (0.05, 0.19, 0.21))); little = M.join(outward(M.skin([np.column_stack([0.070 * r * np.cos(t), 0.090 * r * np.sin(t), 0 * t + h]) for t in (np.arange(10) * math.tau / 10,) for r, h in ((0.9, 0.035), (1.0, 0.05), (0.7, 0.10), (0.05, 0.12))])), ball((0, 0.120, 0.075), (0.026, 0.034, 0.026), 1), M.strut((0, 0.07, 0.05), (0, 0.11, 0.07), 0.026), *(M.strut((e * 0.05, y, 0.05), (e * 0.06, 1.2 * y, 0), 0.030) for e in SIDES for y in (-0.05, 0.05))); stool = M.join(lathe([(0.06, 0.12), (0.06, 0.14)], 10), *(M.strut((0.04 * math.cos(a), 0.04 * math.sin(a), 0.12), (0.055 * math.cos(a), 0.055 * math.sin(a), 0), 0.012) for a in around(3)))
    return still(*s), [troop(lambda k: (little, carton, mover, stool, little)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def secondverse():
    """He knows one song. Nobody has asked for the other one."""
    z = -0.86; p = at(z); s = []
    # the tub with stars round it, a deck to put the horns on
    s += [lathe([(0.40, 0), (0.34, 0.24), (0.38, 0.25), (0.38, 0.285), (0.01, 0.29)], 24) + p(0, -0.14, 0)] + [M.strut(p(0.395 * math.cos(a), -0.14 + 0.395 * math.sin(a), 0.02), p(0.348 * math.cos(a), -0.14 + 0.348 * math.sin(a), 0.235), 0.026) for a in around(14)]
    # him: chest up, neck, head back, whiskers, flippers, tail over the edge behind
    q = lambda x, y, h: p(x, -0.14 + y, 0.29 + h); s += [M.tube(soft([q(0, -0.42, 0.15), q(0, -0.26, 0.10), q(0, -0.08, 0.12), q(0, 0.02, 0.30), q(0, 0.02, 0.52), q(0, 0.06, 0.70), q(0, 0.12, 0.78)], 4), 0.330, 0.310, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.30 + 0.95 * math.sin(math.pi * min(1, 0.05 + 0.62 * t)) - 0.55 * max(t - 0.55, 0)), ball(q(0, 0.14, 0.82), (0.100, 0.120, 0.095), 2), ball(q(0, 0.250, 0.835), (0.055, 0.050, 0.042), 1), ball(q(0, 0.300, 0.850), (0.018, 0.014, 0.014), 0)] + dots(q, 0.060, 0.215, 0.885, 0.017)
    s += [M.tube([q(e * 0.035, 0.270, 0.825 + 0.012 * i), q(e * 0.17, 0.29, 0.800 + 0.040 * i)], 0.007) for e in SIDES for i in (-1, 0, 1)] + [M.tube(soft([q(e * 0.12, 0.05, 0.36), q(e * 0.27, 0.14, 0.24), q(e * 0.34, 0.24, 0.05)], 3), 0.150, 0.040, up=(0, 1.0, 0.3), taper=lambda t: 1.0 - 0.45 * t) for e in SIDES] + [M.tube([q(e * 0.02, -0.43, 0.15), q(e * 0.10, -0.52, 0.22), q(e * 0.15, -0.58, 0.32)], 0.110, 0.026, taper=lambda t: 0.8 + 0.4 * math.sin(3 * t)) for e in SIDES]
    s += [cone(q(0, 0.10, 0.905), q(0.02, 0.02, 1.14), 0.066, 10), ball(q(0.02, 0.02, 1.15), (0.028,) * 3, 1), M.tube([q(0.120 * math.cos(a), 0.065 + 0.110 * math.sin(a), 0.655) for a in around(16)], 0.034, up=UP, closed=True)]
    # eight horns with bulbs, up by size, in a rack; the ball he was meant to be doing
    s += [M.strut(p(-0.54, 0.40, 0.30), p(0.54, 0.40, 0.30), 0.026), *(M.strut(p(e * 0.50, 0.40, 0.31), p(e * 0.50, 0.40 + d, 0.0), 0.022) for e in SIDES for d in (-0.08, 0.08))]
    for i in range(8):
        x = -0.455 + 0.13 * i; k = 1.35 - 0.085 * i; s += [ball(p(x, 0.32, 0.36), (0.040 * k, 0.050 * k, 0.040 * k), 1), M.place(lathe([(0.012, 0), (0.014, 0.10 * k), (0.026 * k, 0.15 * k), (0.066 * k, 0.21 * k), (0.060 * k, 0.205 * k), (0.012, 0.14 * k)], 11), lean(-65, 0), p(x, 0.36, 0.365)), M.strut(p(x, 0.40, 0.30), p(x, 0.385, 0.38), 0.014)]
    s += [ball(p(0.46, 0.02, 0.13), (0.13,) * 3, 2), M.tube([p(0.46 + 0.132 * math.cos(a), 0.02 + 0.132 * math.sin(a), 0.13) for a in around(16)], 0.018, up=UP, closed=True), M.place(walker("hat", 2.1), turned(-70), p(-0.50, 0.02, 0)), M.tube(soft([p(-0.42, 0.06, 0.28), p(-0.30, 0.10, 0.44), p(-0.20, 0.14, 0.60)], 2), 0.010)] + floor(z, 0.68)
    fishy_ = M.join(M.place(body([(-0.07, 0.010, 0.012, 0), (-0.02, 0.022, 0.036, 0), (0.04, 0.020, 0.032, 0), (0.08, 0.006, 0.008, 0)], 8), lean(50, 0), (0, 0, 0.12)), M.place(cone((0, -0.06, 0), (0, -0.12, 0), 0.036, 4), lean(50, 0), (0, 0, 0.12)), lathe([(0.075, 0), (0.085, 0.07), (0.080, 0.065)], 11)); small = M.join(M.tube([(0, -0.12, 0.03), (0, -0.04, 0.05), (0, 0.02, 0.13), (0, 0.05, 0.20)], 0.080, sides=8, taper=lambda t: 0.5 + 1.0 * math.sin(math.pi * min(1, 0.15 + 0.7 * t))), ball((0, 0.065, 0.220), (0.032, 0.040, 0.032), 1), *(M.tube([(e * 0.03, 0.02, 0.10), (e * 0.09, 0.05, 0.01)], 0.044, 0.012) for e in SIDES), ball((0, 0.085, 0.300), (0.046,) * 3, 1)); honk = M.join(ball((0, -0.07, 0.10), (0.032, 0.040, 0.032), 1), M.place(lathe([(0.010, 0), (0.016, 0.09), (0.055, 0.16), (0.050, 0.155)], 10), AHEAD, (0, -0.04, 0.10)), M.strut((0, 0, 0.10), (0, 0, 0), 0.016), lathe([(0.05, 0), (0.05, 0.012)], 9))
    return still(*s), [troop(lambda k: (small, fishy_, honk, cheerer(1.2), small, honk)[k % 6] * 1.15, 18, 0.92, z, 1.0, 5)]


def allthecreases():
    """She has a wedding on Saturday. They have got as far as the ear."""
    z = -0.86; p = at(z); s = []
    # her, standing side on, being good about it: body, legs, ears, a trunk holding her own ticket
    g = lambda x, y, h: p(-0.02 + y, x, h); s += [M.place(body([(-0.42, 0.10, 0.12, 0.62), (-0.34, 0.205, 0.225, 0.61), (-0.12, 0.245, 0.265, 0.60), (0.10, 0.225, 0.245, 0.62), (0.24, 0.150, 0.170, 0.68), (0.30, 0.09, 0.10, 0.72)], 15), EAST, p(-0.02, 0, 0))]
    s += [M.tube([g(e * 0.13, y, 0.52), g(e * 0.135, y, 0.25), g(e * 0.135, y, 0.0)], 0.150, sides=10, taper=lambda t: 1.1 - 0.15 * math.sin(3.1 * t)) for e in SIDES for y in (-0.28, 0.14)] + [ball(g(e * 0.135 + d, y + 0.075, 0.025), (0.018, 0.020, 0.024), 0) for e in SIDES for y in (-0.28, 0.14) for d in (-0.042, 0, 0.042)]
    s += [ball(g(0, 0.40, 0.86), (0.175, 0.150, 0.190), 2), M.tube(soft([g(0, 0.50, 0.82), g(0, 0.62, 0.68), g(0, 0.64, 0.46), g(0, 0.70, 0.32), g(0, 0.80, 0.36)], 4), 0.130, sides=10, taper=lambda t: 1.0 - 0.62 * t)] + [ball(g(e * 0.105, 0.500, 0.915), (0.022,) * 3, 0) for e in SIDES] + [cone(g(e * 0.075, 0.51, 0.74), g(e * 0.10, 0.69, 0.70), 0.026, 6) for e in SIDES] + [M.tube([g(0, -0.42, 0.68), g(0.02, -0.50, 0.55), g(0.02, -0.50, 0.40)], 0.026), ball(g(0.02, -0.50, 0.37), (0.026, 0.026, 0.040), 1), box((0.76, -0.045, 0.37), (0.78, 0.045, 0.46)) + p(0, 0, 0)]
    # one ear down, one out flat along a board with a man ironing it; wrinkles still to do
    s += [M.tube(soft([g(-0.13, 0.33, 0.98), g(-0.24, 0.28, 0.86), g(-0.27, 0.27, 0.62)], 3), 0.250, 0.030, up=(1.0, 0, 0.2), sides=6, taper=lambda t: 0.65 + 0.75 * math.sin(math.pi * min(1, 0.2 + 0.75 * t)))]
    t = np.arange(16) * math.tau / 16; s += [outward(M.skin([np.column_stack([0.36 + 0.150 * np.cos(t), 0.315 + 0.205 * np.sin(t), 0 * t + h]) + p(0, 0, 0) for h in (0.900, 0.925)]))] + [M.tube([p(0.37, 0.09, 0.95), p(0.36, 0.17, 0.915)], 0.170, 0.050, up=(1.0, 0, 0))]
    s += [outward(M.skin([np.array([p(x, y, h) for x, y in ((0.22, 0.14), (0.50, 0.14), (0.50, 0.50), (0.43, 0.62), (0.29, 0.62), (0.22, 0.50))]) for h in (0.865, 0.893)])), M.strut(p(0.28, 0.20, 0.866), p(0.44, 0.58, 0.0), 0.024), M.strut(p(0.44, 0.20, 0.866), p(0.28, 0.58, 0.0), 0.024), M.strut(p(0.26, 0.58, 0.02), p(0.46, 0.58, 0.02), 0.020)]
    i_ = lambda x, y, h: p(0.33 + x, 0.36 + y, 0.928 + h); s += [outward(M.skin([np.array([i_(0.055 * k, -0.06 * k, h), i_(0.055 * k, 0.03 * k, h), i_(0.0, 0.10 * k, h), i_(-0.055 * k, 0.03 * k, h), i_(-0.055 * k, -0.06 * k, h)]) for k, h in ((1.0, 0), (1.0, 0.018), (0.72, 0.055))])), M.tube([i_(0, -0.045, 0.05), i_(0, -0.045, 0.10), i_(0, 0.045, 0.10), i_(0, 0.045, 0.05)], 0.018), M.tube(soft([i_(0, -0.05, 0.10), i_(0.12, 0.10, 0.02), i_(0.17, 0.16, -0.40), i_(0.16, 0.10, -0.91)], 4), 0.010)] + [M.tube(soft([i_(d, 0.09, 0.05), i_(d + 0.02, 0.12, 0.12), i_(d - 0.01, 0.12, 0.18)], 2), 0.012) for d in (-0.05, 0.03)]
    m = lambda x, y, h: p(0.10 + 0.5 * y - 0.866 * x, 0.62 - 0.866 * y - 0.5 * x, 0.16 + h); s += somebody(m, 0.92, 0.21, (0.5, -0.866, 0.1)) + arms(m, 0.056, ((-0.10, 0.02, 0.66), (-0.19, 0.12, 0.62), (-0.15, 0.24, 0.83)), ((0.10, 0.02, 0.66), (0.15, 0.10, 0.52), (0.05, 0.20, 0.60))) + [box((-0.04, 0.50, 0), (0.24, 0.74, 0.16)) + p(0, 0, 0), M.tube([m(0.105 * math.cos(a), 0.012 + 0.080 * math.sin(a), 0.50) for a in around(12)], 0.020, up=UP, closed=True)]
    s += [M.tube([g(e * (w + 0.010), y, h), g(e * (w + 0.013), y + 0.05, h + 0.018), g(e * (w + 0.010), y + 0.10, h)], 0.010) for e in SIDES for w, y, h in ((0.236, -0.20, 0.66), (0.238, -0.08, 0.60), (0.225, -0.26, 0.55))] + [M.tube([g(0.062 * math.cos(a) * (1.10 - 0.12 * i), 0.622 + 0.070 * math.sin(a), 0.66 - 0.055 * i) for a in around(10)], 0.010, up=UP, closed=True) for i in range(4)]
    # what is done already: a pile, folded; a basket; a rail with a zebra's stripes on hangers; the hat for Saturday
    s += [box((-0.60, 0.26, 0.055 * i), (-0.36, 0.44, 0.046 + 0.055 * i)) + p(0.01 * math.sin(3 * i), 0, 0) for i in range(6)] + [lathe([(0.13, 0), (0.012, 0.012), (0.080, 0.018), (0.070, 0.09), (0.004, 0.10)], 14) + g(0, 0.37, 1.035), ball(g(0.07, 0.42, 1.09), (0.036,) * 3, 1), lathe([(0.10, 0), (0.14, 0.15), (0.13, 0.145)], 12) + p(-0.46, -0.32, 0), ball(p(-0.46, -0.32, 0.15), (0.11, 0.11, 0.06), 1)] + floor(z, 0.72)
    coat = M.join(M.tube([(0, 0, 0.29), (0.014, 0, 0.32), (0, 0, 0.34)], 0.008), M.strut((-0.075, 0, 0.235), (0, 0, 0.29), 0.010), M.strut((0.075, 0, 0.235), (0, 0, 0.29), 0.010), M.tube([(0, 0, 0.26), (0, 0, 0.18), (0, 0, 0.05)], 0.110, 0.030, up=(1.0, 0, 0), taper=lambda t: 0.8 + 0.5 * t)); calf = M.join(ball((0, -0.02, 0.13), (0.056, 0.080, 0.058), 1), ball((0, 0.075, 0.170), (0.042,) * 3, 1), M.tube([(0, 0.105, 0.165), (0, 0.140, 0.11), (0, 0.165, 0.125)], 0.024), *(M.strut((e * 0.03, y, 0.09), (e * 0.03, y, 0), 0.034) for e in SIDES for y in (-0.065, 0.035)), *(ball((e * 0.052, 0.055, 0.170), (0.012, 0.034, 0.040), 1) for e in SIDES)); basket = M.join(lathe([(0.055, 0), (0.080, 0.09), (0.074, 0.085)], 10), ball((0, 0, 0.09), (0.06, 0.06, 0.036), 1))
    return still(*s), [troop(lambda k: (calf, coat, basket, calf, mouse(0.85))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def goodboy():
    """It has never once bitten him. It would like to be asked."""
    z = -0.86; p = at(z); s = []
    # the lamp post: a stepped foot, a shaft, the bar for ladders, a lantern
    s += [lathe([(0.12, 0), (0.12, 0.05), (0.075, 0.07), (0.065, 0.24), (0.040, 0.28), (0.030, 1.36), (0.046, 1.38)], 13) + p(0, 0, 0), M.strut(p(-0.17, 0, 1.24), p(0.17, 0, 1.24), 0.022), *(ball(p(e * 0.17, 0, 1.24), (0.024,) * 3, 1) for e in SIDES)] + [lathe([(0.052, 1.38), (0.058, 1.40)], 6) + p(0, 0, 0)] + [M.strut(p(0.056 * math.cos(a), 0.056 * math.sin(a), 1.39), p(0.105 * math.cos(a), 0.105 * math.sin(a), 1.62), 0.016) for a in around(6)] + [M.tube([p(0.105 * math.cos(a), 0.105 * math.sin(a), 1.62) for a in around(6)], 0.020, up=UP, closed=True), lathe([(0.130, 1.625), (0.06, 1.70), (0.020, 1.715), (0.004, 1.76)], 6) + p(0, 0, 0), ball(p(0, 0, 1.49), (0.036, 0.036, 0.060), 1)]
    # him, wrapped round it as high as it goes, cap crooked, one shoe gone, his bag open and the letters coming down
    q = lambda x, y, h: p(x, 0.115 + y, 0.70 + h); s += [M.tube([q(0, 0.03, 0.0), q(0, 0.045, 0.12), q(0, 0.03, 0.28), q(0, 0.02, 0.36)], 0.215, 0.160, up=(1.0, 0, 0), sides=12, taper=lambda t: 0.92 + 0.10 * math.sin(3 * t) - 0.10 * t), head(q(0.045, 0.05, 0.455), 0.085, (0.45, 0.9, -0.2)), lathe([(0.082, 0), (0.086, 0.035), (0.096, 0.060), (0.004, 0.072)], 13) + q(0.040, 0.035, 0.510), M.place(ball((0, 0, 0), (0.060, 0.050, 0.008), 1), lean(-14, 0), q(0.075, 0.125, 0.520))] + dots(lambda x, y, h: q(0.075 + x, y, h), 0.030, 0.128, 0.482, 0.014)
    s += [limb(soft([q(e * 0.09, 0.02, 0.32), q(e * 0.17, -0.06, 0.42), q(e * 0.06, -0.155, 0.47)], 3), 0.064, 0.25, 8) for e in SIDES] + [limb(soft([q(e * 0.06, 0.03, 0.02), q(e * 0.20, 0.01, -0.03), q(e * 0.10, -0.13, -0.10), q(-e * 0.03, -0.165, -0.14)], 3), 0.082, 0.3, 8) for e in SIDES] + [M.place(shoe((0, 0, 0), 1.5), lean(0, 90), q(0.05, -0.16, -0.15))]
    s += [M.tube(soft([q(-0.09, 0.05, 0.36), q(0.03, 0.125, 0.18), q(0.16, 0.06, 0.02)], 3), 0.022), M.place(M.join(box((-0.09, -0.045, -0.15), (0.09, 0.045, 0.0)), M.place(box((-0.09, 0, 0), (0.09, 0.012, 0.12)), lean(-60, 0), (0, 0.045, 0))), lean(0, 25), q(0.22, 0.05, 0.0))] + [M.place(M.join(box((-0.055, -0.004, -0.035), (0.055, 0.004, 0.035)), M.tube([(-0.050, 0.006, 0.030), (0, 0.006, -0.004), (0.050, 0.006, 0.030)], 0.007)), lean(35 * math.sin(3 * i), 50 * math.sin(2 * i + 1)), q(0.30 + 0.07 * math.sin(2.4 * i), 0.10 + 0.06 * math.cos(1.7 * i), -0.10 - 0.085 * i)) for i in range(7)]
    # the dog: sat very nicely at the bottom with the shoe, looking up, tail a blur
    d = lambda x, y, h: p(-0.30 + 0.5 * y + 0.866 * x, 0.40 - 0.866 * y + 0.5 * x, h); s += [M.tube([d(0, -0.16, 0.05), d(0, -0.12, 0.17), d(0, -0.02, 0.34), d(0, 0.05, 0.47)], 0.240, 0.230, up=(0.866, 0.5, 0), sides=12, taper=lambda t: 1.0 + 0.08 * math.sin(3 * t) - 0.42 * t), ball(d(0, 0.08, 0.575), (0.092, 0.092, 0.090), 2), ball(d(0, 0.165, 0.605), (0.056, 0.060, 0.044), 1), ball(d(0, 0.222, 0.632), (0.018,) * 3, 0)] + dots(d, 0.038, 0.140, 0.652, 0.015) + [M.tube(soft([d(e * 0.07, 0.05, 0.64), d(e * 0.135, 0.03, 0.60), d(e * 0.140, 0.05, 0.49)], 3), 0.070, 0.022, taper=lambda t: 0.7 + 0.5 * t) for e in SIDES]
    s += [limb(soft([d(e * 0.07, 0.07, 0.36), d(e * 0.075, 0.13, 0.19), d(e * 0.075, 0.14, 0.03)], 3), 0.066, 0.1, 8) for e in SIDES] + [ball(d(e * 0.075, 0.170, 0.025), (0.038, 0.048, 0.026), 1) for e in SIDES] + [ball(d(e * 0.12, -0.06, 0.09), (0.085, 0.100, 0.090), 1) for e in SIDES] + [M.tube(soft([d(0, -0.24, 0.05), d(c, -0.36, 0.09), d(1.8 * c, -0.40, 0.22)], 3), 0.036, taper=lambda t: 1.0 - 0.6 * t) for c in (-0.06, 0.06)] + [M.tube([d(0.075 * math.cos(a), 0.052 + 0.075 * math.sin(a), 0.475) for a in around(12)], 0.022, up=UP, closed=True), M.place(shoe((0, 0, 0), 1.6), lean(0, 0), d(0.0, 0.32, 0.0))]
    # his bicycle on its side, a gate with a notice about it, a wall's worth of letter box
    s += [M.place(M.join(*(ring(0.125, 0.018, 0, 20) + np.array([x, 0, 0]) for x in (-0.17, 0.17)), *(M.strut((x + 0.12 * math.cos(a), 0.12 * math.sin(a), 0), (x - 0.12 * math.cos(a), -0.12 * math.sin(a), 0), 0.006) for x in (-0.17, 0.17) for a in np.arange(4) * math.pi / 4), *(M.strut((*a, 0.0), (*b_, 0.0), 0.018) for a, b_ in (((-0.17, 0), (-0.06, 0.15)), ((-0.06, 0.15), (0.12, 0.15)), ((0.12, 0.15), (0.17, 0)), ((-0.17, 0), (0.0, 0.0)), ((0.0, 0.0), (0.12, 0.15)), ((0.0, 0.0), (-0.07, 0.19)), ((0.12, 0.15), (0.11, 0.23)))), M.strut((0.11, 0.23, -0.07), (0.11, 0.23, 0.07), 0.018), ball((-0.075, 0.195, 0), (0.05, 0.018, 0.03), 1)), turned(-35), p(0.34, -0.26, 0.05))]
    s += [lathe([(0.026, 0), (0.026, 0.40), (0.004, 0.45)], 7) + p(x, 0.42, 0) for x in (0.22, 0.52)] + [M.strut(p(0.22, 0.42, h), p(0.52, 0.42, h), 0.020) for h in (0.08, 0.32)] + [M.strut(p(0.265 + 0.052 * i, 0.42, 0.05), p(0.265 + 0.052 * i, 0.42, 0.38), 0.018) for i in range(5)] + [box((0.29, 0.432, 0.15), (0.45, 0.445, 0.27)) + p(0, 0, 0), ball(p(0.37, 0.450, 0.205), (0.034, 0.010, 0.030), 1)] + [ball(p(0.37 + e * 0.030, 0.450, 0.235), (0.014, 0.010, 0.018), 0) for e in SIDES] + floor(z, 0.68)
    kennel = M.join(box((-0.07, -0.08, 0), (0.07, 0.08, 0.12)), outward(M.skin([np.array([(-0.09, y, 0.115), (0.09, y, 0.115), (0, y, 0.20)]) for y in (-0.095, 0.095)])), M.place(disc(0.038, 0.006, 10), lean(90, 0), (0, 0.082, 0.055))); letter = M.place(M.join(box((-0.075, -0.006, -0.05), (0.075, 0.006, 0.05)), M.tube([(-0.070, 0.010, 0.045), (0, 0.010, -0.005), (0.070, 0.010, 0.045)], 0.010)), lean(-15, 0), (0, 0, 0.09)); postbox = M.join(lathe([(0.052, 0), (0.052, 0.02), (0.044, 0.025), (0.044, 0.20), (0.056, 0.205), (0.050, 0.235), (0.004, 0.25)], 11), box((-0.026, 0.040, 0.165), (0.026, 0.050, 0.175)))
    return still(*s), [troop(lambda k: (pup(0.75), letter, kennel, pup(0.75), postbox, leafy(1.1))[k % 6] * 1.15, 18, 0.92, z, 1.0, 5)]


WORKING_OPENHOUSE = {n: within(f) for n, f in (("Overdue", overdue), ("Coldfeet", coldfeet), ("Nearlydone", nearlydone), ("Shutthatdoor", shutthatdoor), ("Meetinthemiddle", meetinthemiddle), ("Onetoomany", onetoomany),
                                               ("Thismaysting", thismaysting), ("Andpointe", andpointe), ("Homedelivery", homedelivery), ("Secondverse", secondverse), ("Allthecreases", allthecreases), ("Goodboy", goodboy))}
