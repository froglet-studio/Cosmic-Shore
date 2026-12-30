"""FOURTEEN MORE NUCLEI, half of them with a wheel that stands up: a big wheel, a hamster's wheel, a paddle steamer, a spinning wheel, a log and the man on it,
a unicycle on a wire, a school globe; and the rest with company going round them as in callers.py: the teacups, a palace and its carpets, a piper, a kraken,
a wolf on a rock, a hen house and an ice cream van."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on, out
from .creatures import body
from .gatherings import cone, wheel
from .household import ball
from .places import lathe, ring
from .processions import TO_Y, lean, person, still, troop, within
from .roundabouts import ears, legs, stone
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi
UP = np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]])                                          # a lathe's z laid along x, for a wheel that stands up


def rolls(rate, *soups, axis=(1.0, 0, 0)):
    """What turns about a level axle through the core."""
    return None, tuple(TO_Y @ np.asarray(axis, float)), rate, M.place(M.join(*soups), TO_Y)


def rim(r, x, w=0.014, n=40):
    return M.place(ring(r, w, 0, n), UP, (x, 0, 0))


def spoke(r, a, x=0.0):
    return np.array([x, r * math.cos(a), r * math.sin(a)])


def walker(hat=None, size=1.0, stride=0.05):
    """Somebody walking, y forward, feet at nothing."""
    return M.join(*person(0.105, 0.012, hat), *(M.tube([(e * 0.020, 0, 0.115), (e * 0.020, e * stride * 0.5, 0.060), (e * 0.020, e * stride, 0.006)], 0.024, sides=4) for e in (-1, 1))) * size


def fairwheel():
    """The big wheel, everybody in it, and the queue."""
    n, s, w = 12, [], []
    w += [rim(0.62, x, 0.016, 48) for x in (-0.085, 0.085)] + [rim(0.36, x, 0.010, 32) for x in (-0.085, 0.085)] + [M.strut((-0.12, 0, 0), (0.12, 0, 0), 0.075, sides=10)]
    for a in np.arange(n) * TAU / n:
        w += [M.strut(spoke(0.03, a, x), spoke(0.62, a, x), 0.010, sides=3) for x in (-0.085, 0.085)] + [M.strut(spoke(0.62, a, -0.10), spoke(0.62, a, 0.10), 0.012, sides=4), M.strut(spoke(0.36, a, -0.085), spoke(0.62, a + TAU / n, 0.085), 0.007, sides=3)]
        w += [ball(spoke(0.665, a), (0.060, 0.050, 0.050), 1), M.place(ring(0.062, 0.010, 0, 12), UP, spoke(0.665, a)), M.place(ring(0.062, 0.010, 0, 12), None, spoke(0.665, a))]
    s += [M.strut((e * 0.15, 0, 0.02), (e * 0.22, y, -0.80), 0.030, sides=5) for e in (-1, 1) for y in (-0.30, 0.30)] + [M.strut((e * 0.195, -0.20, -0.52), (e * 0.195, 0.20, -0.52), 0.016, sides=4) for e in (-1, 1)] + [ring(0.52, 0.018, -0.80, 40), ring(0.30, 0.012, -0.80, 30)]
    s += [M.join(box((-0.07, -0.05, 0), (0.07, 0.05, 0.10)), lathe([(0.105, 0.10), (0.10, 0.11), (0.012, 0.18)], 8)) + on(0.41, a, -0.80) for a in (0.4, 2.75)]
    s += [M.place(walker(("cap", None)[k % 2], 0.95), np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]]), on(0.50, a, -0.80)) for k, a in enumerate(np.linspace(3.6, 5.8, 7))]
    return still(*s), [rolls(12, *w)]


def hamsterwheel():
    """It is five past three in the morning."""
    r, w = 0.60, []
    w += [rim(r, x, 0.022, 44) for x in (-0.20, 0.20)] + [M.strut(spoke(r, a, -0.20), spoke(r, a, 0.20), 0.016, sides=4) for a in np.arange(40) * TAU / 40] + [q for a in np.arange(5) * TAU / 5 for q in (M.strut((-0.20, 0, 0), spoke(r, a, -0.20), 0.018, sides=4),)] + [M.strut((-0.27, 0, 0), (-0.18, 0, 0), 0.080, sides=10)]
    h = [body([(-0.250, 0.02, 0.02, -0.40), (-0.235, 0.085, 0.085, -0.40), (-0.13, 0.135, 0.135, -0.385), (0.0, 0.140, 0.140, -0.375), (0.10, 0.115, 0.115, -0.350), (0.19, 0.095, 0.092, -0.325), (0.26, 0.055, 0.050, -0.340), (0.290, 0.016, 0.016, -0.345)], 14)]
    h += [M.tube([(e * 0.070, 0.13 * f, -0.44), (e * 0.080, 0.13 * f + 0.06 * e * f, -0.51), (e * 0.080, 0.13 * f + 0.11 * e * f, -0.545 + 0.02 * abs(f))], 0.036, sides=5) for e in (-1, 1) for f in (-1, 1)]
    h += [M.place(lathe([(0.012, 0), (0.042, 0.012), (0.046, 0.026), (0.036, 0.026), (0.010, 0.012)], 9), lean(-55, 25 * e), (e * 0.066, 0.115, -0.262)) for e in (-1, 1)] + [ball((e * 0.070, 0.215, -0.300), (0.018, 0.018, 0.020), 1) for e in (-1, 1)] + [M.strut((e * 0.03, 0.27, -0.345), (e * 0.12, 0.25, -0.33 + 0.03 * k), 0.004, sides=3) for e in (-1, 1) for k in (-1, 0, 1)]
    s = [*h, M.strut((-0.30, 0, 0), (-0.22, 0, 0), 0.045, sides=8)] + [M.strut((-0.30, 0, 0.02), (-0.32, y, -0.78), 0.036, sides=5) for y in (-0.32, 0.32)] + [M.strut((-0.32, y, -0.78), (0.30, y, -0.78), 0.036, sides=5) for y in (-0.32, 0.32)]
    s += [M.join(lathe([(0.075, 0), (0.105, 0.02), (0.090, 0.075), (0.074, 0.075), (0.070, 0.055), (0.01, 0.050)], 14), *(ball((0.045 * math.cos(b), 0.045 * math.sin(b), 0.070), (0.022, 0.014, 0.012), 0) for b in np.arange(6) * TAU / 6)) + np.array([0.40, 0.18, -0.78]), blade((0.42, -0.26, -0.76), (0.62, -0.02, -0.70), 0.05, (0, 0, 0.03), (0.6, -0.6, 0.4), 0.02, 7)]
    return still(*s), [rolls(-46, *w)]


def paddlesteamer():
    """The three o'clock boat, both wheels going, and everybody who races it."""
    rows = [(-0.62, 0.02, -0.13), (-0.52, 0.13, -0.15), (-0.20, 0.17, -0.17), (0.20, 0.17, -0.17), (0.46, 0.10, -0.15), (0.66, 0.012, -0.11)]
    hull = outward(M.skin([np.array([(-0.55 * a, y, z), (0.55 * a, y, z), (a, y, -0.02), (a, y, 0), (-a, y, 0), (-a, y, -0.02)]) for y, a, z in rows]))
    s = [hull, box((-0.125, -0.42, 0.0), (0.125, 0.34, 0.085)), box((-0.150, -0.46, 0.085), (0.150, 0.38, 0.098)), box((-0.095, -0.30, 0.098), (0.095, 0.22, 0.165)), box((-0.120, -0.34, 0.165), (0.120, 0.26, 0.176)), box((-0.060, 0.10, 0.176), (0.060, 0.22, 0.255)), box((-0.075, 0.085, 0.255), (0.075, 0.235, 0.266))]
    s += [box((e * 0.1255 - 0.004, y, 0.030), (e * 0.1255 + 0.004, y + 0.035, 0.065)) for e in (-1, 1) for y in (-0.38, -0.30, -0.22, 0.17, 0.25)] + [q for e in (-1, 1) for y in np.linspace(-0.44, 0.36, 9) for q in (M.strut((e * 0.142, y, 0.098), (e * 0.142, y, 0.145), 0.006, sides=3),)] + [M.strut((e * 0.142, -0.44, 0.145), (e * 0.142, 0.36, 0.145), 0.008, sides=3) for e in (-1, 1)]
    for e in (-1, 1):
        s += [M.join(lathe([(0.038, 0.0), (0.034, 0.27), (0.052, 0.29), (0.056, 0.32), (0.030, 0.325)], 10), ring(0.040, 0.014, 0.16, 12)) + np.array([e * 0.060, -0.08, 0.17])] + [ball((e * 0.060, -0.10 - 0.10 * k, 0.55 + 0.055 * k), (0.045 + 0.016 * k,) * 3, 1) for k in range(3)]
        s += [M.place(M.tube([(0.245 * math.cos(b), 0.245 * math.sin(b), 0) for b in np.linspace(0, math.pi, 13)], 0.020, 0.13, up=(0, 0, 1), sides=4), UP, (e * 0.245, 0, 0.0))]
    s += [M.strut((0, 0.50, -0.02), (0, 0.50, 0.30), 0.012, sides=4), blade((0, 0.50, 0.27), (0, 0.33, 0.27), 0.030, (0.03, 0, 0), (0, 0, 1), 0.008, 5), M.strut((0, 0.30, 0.176), (0, 0.30, 0.30), 0.010, sides=4)] + [np.array([0, y, 0.098]) + walker(None, 0.8, 0.02) + np.array([x, 0, 0]) for x, y in ((-0.118, 0.10), (0.118, -0.20), (0.0, 0.31))]
    w = [q for e in (-1, 1) for q in (*(rim(r, e * x, 0.012, 24) for r in (0.215, 0.13) for x in (0.195, 0.295)), *(M.strut(spoke(0.02, a, e * x), spoke(0.215, a, e * x), 0.009, sides=3) for a in np.arange(9) * TAU / 9 for x in (0.195, 0.295)), *(M.tube([spoke(0.150, a, e * 0.245), spoke(0.232, a, e * 0.245)], 0.115, 0.012, up=spoke(1, a + TAU / 4), sides=4) for a in np.arange(9) * TAU / 9))] + [M.strut((-0.31, 0, 0), (0.31, 0, 0), 0.030, sides=6)]
    duck = M.join(body([(-0.10, 0.012, 0.014, 0.062), (-0.06, 0.040, 0.030, 0.036), (0.01, 0.050, 0.038, 0.028), (0.065, 0.020, 0.024, 0.036)], 8), M.tube([(0, 0.045, 0.045), (0, 0.070, 0.085), (0, 0.075, 0.105)], 0.030, sides=5), ball((0, 0.082, 0.115), (0.024, 0.028, 0.024), 0), cone((0, 0.100, 0.112), (0, 0.140, 0.106), 0.014, 4))
    s += [M.tube([(r * math.cos(b), r * math.sin(b), -0.165 + 0.014 * math.sin(14 * b)) for b in np.arange(84) * TAU / 84], 0.012, up=(0, 0, 1), closed=True, sides=4) for r in (0.76, 0.95)]
    return still(*s), [rolls(-34, *w), troop(lambda k: duck * (1.25 if k % 4 == 0 else 0.8), 12, 0.855, -0.165, 1.1, 9)]


def spinningwheel():
    """A spinning wheel, a basket of wool, and a cat who is helping."""
    r = 0.46
    w = [rim(r, 0, 0.040, 40), rim(r - 0.035, 0, 0.018, 36), M.strut((-0.07, 0, 0), (0.07, 0, 0), 0.085, sides=10)]
    for a in np.arange(12) * TAU / 12:
        w += [M.tube([spoke(0.04 + (r - 0.07) * t, a) for t in np.linspace(0, 1, 9)], 0.022, sides=6, taper=lambda t: 0.7 + 0.7 * abs(math.sin(3 * math.pi * t)))]
    s = [box((-0.10, -0.62, -0.50), (0.10, 0.72, -0.455))] + [M.strut((e * 0.075, 0, 0.02), (e * 0.075, 0, -0.46), 0.032, sides=6) for e in (-1, 1)] + [M.strut((e * 0.07, y, -0.49), (e * 0.17, 1.12 * y, -0.80), 0.036, sides=6) for e in (-1, 1) for y in (-0.52, 0.62)]
    s += [M.strut((-0.13, 0, 0), (-0.075, 0, 0), 0.030, sides=6), M.strut((-0.12, 0.0, -0.05), (-0.12, 0.05, -0.74), 0.012, sides=4), box((-0.15, -0.16, -0.765), (0.02, 0.20, -0.745))]
    s += [M.strut((e * 0.08, 0.60, -0.46), (e * 0.08, 0.60, -0.16), 0.026, sides=6) for e in (-1, 1)] + [M.strut((-0.13, 0.60, -0.19), (0.17, 0.60, -0.19), 0.018, sides=5), M.place(lathe([(0.050, -0.055), (0.050, -0.045), (0.020, -0.040), (0.036, 0.0), (0.020, 0.040), (0.050, 0.045), (0.050, 0.055)], 10), UP, (0, 0.60, -0.19))]
    s += [M.strut((0.0, 0.69, -0.46), (0.0, 0.69, 0.34), 0.020, sides=5), lathe([(0.02, 0), (0.075, 0.05), (0.085, 0.14), (0.045, 0.25), (0.010, 0.30)], 10) + np.array([0, 0.69, 0.12])] + [M.tube([(0.088 * math.cos(b + 2 * t) * (1 - 0.5 * t), 0.69 + 0.088 * math.sin(b + 2 * t) * (1 - 0.5 * t), 0.17 + 0.20 * t) for t in np.linspace(0, 1, 6)], 0.012, sides=3) for b in np.arange(5) * TAU / 5]
    s += [M.tube([(0.02, 0.69, 0.18), (0.10, 0.66, 0.0), (0.12, 0.60, -0.19)], 0.007, sides=3)] + [M.tube([spoke(r + 0.024, a, 0.010 * e) for a in np.linspace(0.42, TAU - 1.22, 26)] + [(0.010 * e, 0.60, -0.23 + 0.04 * (e > 0))] + [spoke(r + 0.024, 0.42, 0.010 * e)], 0.006, sides=3) for e in (-1, 1)]
    cat = [body([(-0.12, 0.03, 0.04, 0.075), (-0.07, 0.075, 0.080, 0.085), (0.02, 0.070, 0.080, 0.110), (0.09, 0.045, 0.055, 0.150), (0.13, 0.02, 0.03, 0.165)], 10), ball((0, 0.150, 0.215), (0.052, 0.048, 0.046), 1), *(p + np.array([0, 0.155, 0.0]) for p in ears(0.0, 0.250, 0.026, 0.045, 0.018)), M.tube([(0, -0.10, 0.07), (0.05, -0.22, 0.03), (0.02, -0.32, 0.06), (0.06, -0.36, 0.13)], 0.026, sides=5), M.tube([(0.03, 0.08, 0.11), (0.05, 0.19, 0.12), (0.05, 0.27, 0.075)], 0.028, sides=5), M.tube([(-0.03, 0.08, 0.10), (-0.035, 0.12, 0.05), (-0.035, 0.15, 0.012)], 0.028, sides=5)]
    yarn = lambda c, q: M.join(ball(c, (q,) * 3, 1), *(M.place(ring(q * 1.02, 0.012, 0, 16), lean(x, y), c) for x, y in ((0, 0), (50, 20), (-40, 60), (80, -30))))
    s += [M.join(*cat) * 1.15 + np.array([0.42, -0.42, -0.80]), yarn((0.48, -0.02, -0.735), 0.070), yarn((-0.42, 0.16, -0.745), 0.060), yarn((-0.36, 0.30, -0.750), 0.055), lathe([(0.12, 0), (0.165, 0.13), (0.150, 0.13), (0.11, 0.02)], 14) + np.array([-0.42, -0.22, -0.80]), *(ball((-0.42 + 0.07 * math.cos(b), -0.22 + 0.07 * math.sin(b), -0.66), (0.062,) * 3, 1) for b in (0, 2.1, 4.2)), ring(0.60, 0.014, -0.80, 44)]
    s += [M.tube([(0.44, -0.08, -0.79), (0.30, 0.06, -0.795), (0.20, -0.06, -0.795), (0.10, -0.20, -0.79), (-0.10, -0.24, -0.79), (-0.28, -0.10, -0.79)], 0.009, sides=3)]
    return still(*s), [rolls(-26, *w)]


def logrollers():
    """A man on a log in a river. The log is winning."""
    r = 0.17
    w = [M.tube([(x, 0, 0) for x in np.linspace(-0.72, 0.72, 9)], 2 * r, sides=14, taper=lambda t: 1 + 0.05 * math.sin(17 * t))] + [M.strut((x, 0.9 * r * math.cos(a), 0.9 * r * math.sin(a)), (x + 0.05, 1.5 * r * math.cos(a), 1.5 * r * math.sin(a)), 0.055, sides=6) for x, a in ((-0.56, 0.4), (-0.22, 3.7), (0.10, 1.9), (0.42, 5.2), (0.60, 2.9))]
    w += [M.place(ring(q, 0.010, 0, 20), UP, (e * 0.722, 0, 0)) for e in (-1, 1) for q in (0.05, 0.10, 0.145)] + [M.tube([spoke(r * 1.03, a + 0.4 * math.sin(9 * x), x) for x in np.linspace(-0.68, 0.68, 13)], 0.011, sides=3) for a in np.arange(9) * TAU / 9]
    def man(x, tip, e):
        p = [M.tube([(0, 0, 0.18), (0, 0.02 * e, 0.27), (0, 0.05 * e, 0.35)], 0.105, 0.080, sides=8, taper=lambda t: 0.85 + 0.25 * t), ball((0, 0.075 * e, 0.425), (0.045, 0.045, 0.050), 1), lathe([(0.062, 0), (0.060, 0.010), (0.044, 0.012), (0.038, 0.050), (0.006, 0.062)], 10) + np.array([0, 0.078 * e, 0.450]), M.tube([(-0.03, 0.115 * e, 0.40), (0, 0.120 * e, 0.375), (0.03, 0.115 * e, 0.40)], 0.026, sides=4)]
        p += [M.tube([(q * 0.032, 0, 0.19), (q * 0.040, 0.055 * q * e + 0.03 * e, 0.105 + 0.02 * q), (q * 0.040, 0.050 * q * e, 0.012 + 0.03 * (q > 0))], 0.048, sides=6) for q in (-1, 1)] + [M.tube([(q * 0.055, 0.04 * e, 0.335), (q * 0.150, 0.07 * e + 0.03 * q, 0.36 + 0.03 * q), (q * 0.235, 0.05 * e, 0.43 + 0.05 * q)], 0.032, sides=5) for q in (-1, 1)]
        return M.place(M.join(*p), lean(tip, 0), (x, 0, r))
    s = [man(-0.34, 7, 1), man(0.32, -8, -1)]
    otter = M.join(body([(-0.20, 0.010, 0.010, 0.02), (-0.10, 0.030, 0.026, 0.028), (0.0, 0.042, 0.036, 0.030), (0.08, 0.034, 0.030, 0.040), (0.125, 0.034, 0.030, 0.062), (0.165, 0.014, 0.014, 0.056)], 8), *ears(0.115, 0.084, 0.018, 0.016, 0.010))
    s += [M.tube([(q * math.cos(b), q * math.sin(b), -0.13 + 0.018 * math.sin(k * b)) for b in np.arange(90) * TAU / 90], 0.012, up=(0, 0, 1), closed=True, sides=4) for q, k in ((0.50, 11), (0.80, 15), (0.96, 18))]
    trout = M.join(body([(-0.15, 0.006, 0.050, 0), (-0.10, 0.010, 0.014, 0), (-0.02, 0.024, 0.042, 0), (0.06, 0.024, 0.040, 0), (0.12, 0.006, 0.010, 0)], 8), blade((0, 0.0, 0.03), (0, -0.05, 0.07), 0.018, (0, 0, 0), (0, 1, 0), 0.008, 4))
    return still(*s), [rolls(38, *w), troop(lambda k: otter, 5, 0.88, -0.135, 1.25, 13), troop(lambda k: M.place(trout, lean(28 * (-1) ** k, 0)), 6, 0.66, -0.36, 1.2, -17, off=0.3, hop=0.05)]


def unicycle():
    """One wheel, one wire, one bear, and six things in the air."""
    r = 0.24
    w = [rim(r, 0, 0.036, 32), M.strut((-0.05, 0, 0), (0.05, 0, 0), 0.050, sides=8), M.strut((0.05, 0, 0), spoke(0.09, 0.0, 0.055), 0.016, sides=4), M.strut((-0.05, 0, 0), spoke(0.09, math.pi, -0.055), 0.016, sides=4), box((0.050, 0.065, -0.012), (0.120, 0.115, 0.012)), box((-0.120, -0.115, -0.012), (-0.050, -0.065, 0.012))] + [M.strut((0, 0, 0), spoke(r, a), 0.008, sides=3) for a in np.arange(16) * TAU / 16]
    s = [M.strut((e * 0.052, 0, 0), (e * 0.052, 0, 0.27), 0.018, sides=5) for e in (-1, 1)] + [box((-0.062, -0.02, 0.262), (0.062, 0.02, 0.285)), M.strut((0, 0, 0.28), (0, 0, 0.34), 0.022, sides=6), box((-0.045, -0.09, 0.335), (0.045, 0.08, 0.365))]
    s += [M.tube([(0, 0, 0.37), (0, 0.01, 0.46), (0, 0.02, 0.57), (0, 0.02, 0.62)], 0.23, 0.20, sides=10, taper=lambda t: 0.75 + 0.45 * math.sin(math.pi * t) - 0.12 * t), ball((0, 0.05, 0.705), (0.088, 0.080, 0.078), 1), ball((0, 0.135, 0.685), (0.036, 0.036, 0.030), 1), *(ball((e * 0.072, 0.03, 0.770), (0.030, 0.018, 0.030), 1) for e in (-1, 1)), cone((0, 0.03, 0.765), (0, 0.0, 0.90), 0.046, 8), ball((0, 0.0, 0.905), (0.018,) * 3, 0)]
    s += [M.tube([(e * 0.06, 0.02, 0.40), (e * 0.095, 0.13, 0.24), (e * 0.085, 0.09 * e, 0.02)], 0.068, sides=7) for e in (-1, 1)] + [M.tube([(e * 0.09, 0.03, 0.57), (e * 0.20, 0.08, 0.50), (e * 0.29, 0.10, 0.60)], 0.052, sides=7) for e in (-1, 1)] + [M.place(ring(0.105, 0.034, 0, 14), None, (0, 0.02, 0.615))]
    s += [ball((0.36 * math.cos(a), 0.10, 0.52 + 0.36 * math.sin(a)), (0.038,) * 3, 1) for a in np.linspace(0.35, math.pi - 0.35, 6)]
    s += [M.strut((0, -0.92, -0.255), (0, 0.92, -0.255), 0.014, sides=5)]
    for e in (-1, 1):
        s += [M.strut((q * 0.02, e * 0.78, -0.24), (q * 0.20, e * 0.70, -0.62), 0.022, sides=5) for q in (-1, 1)] + [M.strut((-0.11, e * 0.74, -0.44), (0.11, e * 0.74, -0.44), 0.014, sides=4), box((-0.09, e * 0.80 - 0.05, -0.245), (0.09, e * 0.80 + 0.05, -0.225))]
    s += [ring(0.62, 0.022, -0.62, 44), ring(0.56, 0.012, -0.62, 40)]
    seal = M.join(body([(-0.12, 0.012, 0.010, 0.016), (-0.06, 0.040, 0.034, 0.038), (0.02, 0.046, 0.050, 0.060)], 8), M.tube([(0, 0.0, 0.06), (0, 0.05, 0.12), (0, 0.06, 0.18), (0, 0.085, 0.215)], 0.070, sides=7, taper=lambda t: 1.1 - 0.5 * t), ball((0, 0.105, 0.275), (0.050,) * 3, 1), *(blade((e * 0.03, 0.02, 0.05), (e * 0.11, 0.03, 0.005), 0.022, (0, 0, 0.01), (0, 1, 0), 0.012, 4) for e in (-1, 1)))
    return still(*s), [rolls(-30, *w), troop(lambda k: seal, 8, 0.62, -0.61, 1.0, 12)]


def schoolglobe():
    """The globe off the top of the cupboard, with most of the pins still in."""
    r, tip = 0.60, lean(0, 23.4)
    a = lambda la, lo, q=r: q * np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
    d = math.pi / 180
    w = [M.tube([a(la * d, u) for u in np.arange(48) * TAU / 48], 0.008, up=(0, 0, 1), closed=True, sides=3) for la in (-60, -30, 30, 60)] + [M.tube([a(0, u) for u in np.arange(56) * TAU / 56], 0.016, up=(0, 0, 1), closed=True, sides=4)] + [M.tube([a(u, lo * d) for u in np.linspace(-1.45, 1.45, 24)], 0.008, sides=3) for lo in range(0, 360, 30)]
    lands = ([(72, -160), (70, -95), (60, -65), (47, -55), (30, -82), (26, -98), (16, -95), (9, -80), (20, -105), (35, -121), (58, -140)], [(11, -73), (5, -52), (-7, -36), (-23, -43), (-38, -58), (-53, -70), (-37, -73), (-18, -71), (-4, -80)],
             [(36, -6), (37, 10), (31, 32), (12, 44), (11, 51), (-5, 40), (-25, 34), (-34, 20), (-17, 12), (4, 9), (5, -8), (15, -17), (28, -12)], [(70, 25), (76, 100), (70, 180), (58, 160), (40, 128), (22, 112), (10, 105), (22, 90), (8, 78), (24, 66), (30, 48), (37, 28), (38, -8), (50, 0), (58, 10)],
             [(-12, 132), (-12, 142), (-28, 153), (-38, 146), (-32, 132), (-34, 116), (-21, 114)], [(82, -30), (70, -22), (60, -44), (76, -65)])
    for L in lands:                                                                        # a country is a rim and a skin of spokes to its middle
        P = np.array([a(la * d, lo * d, 1.0) for la, lo in L]); c = P.mean(0); c /= np.linalg.norm(c)
        fine = [p / np.linalg.norm(p) for i in range(len(P)) for t in (0, 0.34, 0.67) for p in [P[i] * (1 - t) + P[(i + 1) % len(P)] * t]]
        w += [M.tube([p * (r + 0.004) for p in fine], 0.024, closed=True, sides=5, up=c)]
        for q in (0.68, 0.36):
            w += [M.tube([(lambda v: v / np.linalg.norm(v) * (r + 0.004))(c + (p - c) * q) for p in fine[::2]], 0.018, closed=True, sides=4, up=c)]
    pins = [M.join(M.strut(a(la * d, lo * d, r), a(la * d, lo * d, r + 0.10), 0.006, sides=3), ball(a(la * d, lo * d, r + 0.11), (0.020,) * 3, 1)) for la, lo in ((51, 0), (40, -74), (-34, 151), (30, 31), (-23, -43), (28, 77), (36, 140), (64, -22), (-1, 37), (-54, -68), (19, -155))]
    w = M.place(M.join(*w, *pins), tip)
    s = [M.place(M.join(M.tube([(0.78 * math.sin(u), 0, 0.78 * math.cos(u)) for u in np.linspace(0, math.pi, 25)], 0.030, 0.050, up=(0, 1, 0), sides=4), *(M.strut((0, 0, e * 0.58), (0, 0, e * 0.83), 0.022, sides=6) for e in (-1, 1)), *(M.strut((0.745 * math.sin(u), 0, 0.745 * math.cos(u)), (0.70 * math.sin(u), 0, 0.70 * math.cos(u)), 0.010, sides=3) for u in np.linspace(0.3, 2.84, 11))), tip)]
    foot = tip @ np.array([0.78 * math.sin(2.75), 0, 0.78 * math.cos(2.75)])
    s += [M.tube([foot, (0.0, 0, -0.80), (0, 0, -0.84)], 0.045, sides=7), lathe([(0.34, -0.905), (0.34, -0.885), (0.25, -0.865), (0.07, -0.835), (0.04, -0.80)], 22)]
    return still(*s), [(None, tuple(TO_Y @ tip @ np.array([0, 0, 1.0])), 9, M.place(w, TO_Y))]


def teacups():
    """The ride nobody should go on after lunch."""
    pot = [lathe([(0.12, -0.10), (0.14, -0.08), (0.23, 0.02), (0.26, 0.13), (0.22, 0.24), (0.13, 0.30), (0.12, 0.31)], 18), lathe([(0.135, 0.31), (0.12, 0.345), (0.05, 0.375), (0.02, 0.385), (0.040, 0.42), (0.010, 0.45)], 14), M.tube([(0, 0.22, 0.08), (0, 0.33, 0.10), (0, 0.39, 0.21), (0, 0.47, 0.28)], 0.085, sides=8, taper=lambda t: 1.15 - 0.5 * t), M.tube([(0, -0.20, 0.23), (0, -0.33, 0.25), (0, -0.38, 0.12), (0, -0.30, 0.02), (0, -0.20, 0.02)], 0.042, sides=6)] + [ring(0.266, 0.014, 0.13, 26)] + [ball((0.262 * math.cos(b), 0.262 * math.sin(b), 0.17), (0.022,) * 3, 0) for b in np.arange(14) * TAU / 14]
    pot += [M.tube([(0.02 * math.cos(3 * t + e), 0.47 + 0.03 * math.sin(4 * t + e), 0.30 + 0.22 * t) for t in np.linspace(0, 1, 7)], 0.014, sides=3) for e in (0.0, 2.5)]
    s = [*pot, lathe([(0.30, -0.19), (0.30, -0.17), (0.16, -0.12), (0.11, -0.10)], 20), ring(0.94, 0.030, -0.235, 56), ring(0.40, 0.022, -0.235, 36)] + [M.strut(on(0.29, b, -0.20), on(0.94, b, -0.235), 0.014, sides=4) for b in np.arange(16) * TAU / 16]
    s += [M.join(M.strut((0, 0, 0), (0, 0, 0.34), 0.016, sides=5), ball((0, 0, 0.365), (0.034,) * 3, 1)) + on(0.94, b, -0.235) for b in np.arange(8) * TAU / 8 + 0.2] + [M.tube([on(0.94, b, 0.10), on(0.93, b + TAU / 16, 0.04), on(0.94, b + TAU / 8, 0.10)], 0.008, sides=3) for b in np.arange(8) * TAU / 8 + 0.2]
    def cup(k):
        t = 1.3 * k
        c = [lathe([(0.145, 0), (0.150, 0.012), (0.075, 0.018), (0.060, 0.030), (0.100, 0.060), (0.125, 0.140), (0.114, 0.140), (0.090, 0.070), (0.02, 0.050)], 14), M.tube([(0.115, 0, 0.115), (0.175, 0, 0.110), (0.165, 0, 0.055), (0.100, 0, 0.055)], 0.022, sides=5), M.strut((0, 0, 0.05), (0, 0, 0.135), 0.014, sides=4), lathe([(0.034, 0.135), (0.034, 0.143)], 9)]
        c += [M.place(M.join(*person(0.055, 0.015, h)), np.array([[math.cos(b), -math.sin(b), 0], [math.sin(b), math.cos(b), 0], [0, 0, 1]]), (0.066 * math.sin(b), -0.066 * math.cos(b), 0)) for b, h in ((0.3, None), (2.4, "cap"), (4.5, None))]
        return M.place(M.join(*c), np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1]]))
    return still(*s), [troop(cup, 7, 0.66, -0.22, 1.10, 24)]


def carpets():
    """A palace at rush hour, for those who have carpets."""
    onion = lambda r, z: lathe([(r * 0.86, z), (r * 0.80, z + 0.10 * r), (r * 1.12, z + 0.7 * r), (r * 0.98, z + 1.2 * r), (r * 0.40, z + 1.75 * r), (r * 0.10, z + 2.1 * r), (0.004, z + 2.7 * r)], 14)
    s = [box((-0.20, -0.20, -0.42), (0.20, 0.20, -0.06)), box((-0.225, -0.225, -0.06), (0.225, 0.225, -0.03)), lathe([(0.150, -0.03), (0.150, 0.05)], 14), onion(0.165, 0.05), box((-0.31, -0.31, -0.47), (0.31, 0.31, -0.42))]
    for x in (-1, 1):
        for y in (-1, 1):
            c = np.array([0.27 * x, 0.27 * y, 0])
            s += [M.join(lathe([(0.044, -0.42), (0.034, 0.12)], 8), lathe([(0.036, 0.12), (0.062, 0.14), (0.062, 0.165), (0.034, 0.17)], 9), lathe([(0.028, 0.17), (0.028, 0.23)], 7), onion(0.042, 0.23)) + c, onion(0.060, -0.03) + np.array([0.15 * x, 0.15 * y, 0])]
    arch = lambda w, h: [M.tube([(-w, 0, 0), (-w, 0, 0.6 * h), (-0.75 * w, 0, 0.82 * h), (0, 0, h), (0.75 * w, 0, 0.82 * h), (w, 0, 0.6 * h), (w, 0, 0)], 0.016, sides=4)]
    for q in range(4):
        c, k = math.cos(q * TAU / 4), math.sin(q * TAU / 4); R = np.array([[c, -k, 0], [k, c, 0], [0, 0, 1]])
        s += [M.place(M.join(*(p + np.array([x, 0.203, -0.42]) for x, w, h in ((0, 0.055, 0.27), (-0.13, 0.034, 0.17), (0.13, 0.034, 0.17)) for p in arch(w, h))), R)]
    s += [ring(0.52, 0.016, -0.47, 40)] + [M.join(M.tube([(0, 0, 0), (0.01, 0.0, 0.10), (0, 0.01, 0.19)], 0.020, sides=5), *(blade((0, 0, 0.19), (0.10 * math.cos(b), 0.10 * math.sin(b), 0.165), 0.016, (0, 0, 0.03), (-math.sin(b), math.cos(b), 0), 0.008, 4) for b in np.arange(6) * TAU / 6)) + on(0.52, a, -0.47) for a in np.arange(8) * TAU / 8 + 0.4]
    def rug(k):
        z = lambda u: 0.022 * math.sin(7.5 * u / 0.16 * 0.5 + k)
        c = [outward(M.skin([np.array([(-0.085, u, z(u)), (0.085, u, z(u)), (0.085, u, z(u) + 0.010), (-0.085, u, z(u) + 0.010)]) for u in np.linspace(-0.17, 0.17, 11)]))]
        c += [M.strut((x, e * 0.17, z(e * 0.17) + 0.005), (x, e * 0.205, z(e * 0.17) - 0.012), 0.006, sides=3) for e in (-1, 1) for x in np.linspace(-0.075, 0.075, 6)]
        c += [p * 1.35 + np.array([0, -0.03, 0.020]) for p in person(0.02, 0.02)] + [lathe([(0.038, 0), (0.048, 0.018), (0.034, 0.038), (0.006, 0.050)], 8) + np.array([0, 0.006, 0.262]), M.tube([(-0.075, 0.03, 0.03), (0, 0.055, 0.045), (0.075, 0.03, 0.03)], 0.036, sides=5)]
        return M.join(*c)
    return still(*s), [troop(rug, 6, 0.78, 0.04, 1.15, 17, lean(10, 6), bank=0.25, hop=0.07), troop(rug, 4, 0.60, 0.42, 1.0, -21, lean(-8, 8), bank=0.3, hop=0.04)]


def piedpiper():
    """A man with a tune, and everyone it is meant for."""
    s = [M.tube([(0, 0, 0.36), (0, 0.01, 0.50), (0, 0.02, 0.66), (0, 0.02, 0.71)], 0.175, 0.13, sides=9, taper=lambda t: 0.85 + 0.35 * t - 0.5 * max(0, t - 0.8)), lathe([(0.20, 0.27), (0.15, 0.33), (0.080, 0.42)], 12), ball((0, 0.045, 0.800), (0.066, 0.066, 0.076), 1), cone((0, 0.10, 0.800), (0, 0.145, 0.790), 0.020, 4), lathe([(0.105, 0), (0.100, 0.012), (0.066, 0.016), (0.052, 0.080), (0.006, 0.130)], 12) + np.array([0, 0.035, 0.845]), blade((0.06, 0.02, 0.87), (0.20, -0.10, 0.99), 0.030, (0, 0, 0.03), (0, 0.3, 1), 0.010, 6)]
    s += [M.tube([(e * 0.045, 0, 0.36), (e * 0.060, 0.05 * e + 0.03, 0.19), (e * 0.060, 0.07 * e, 0.03)], 0.070, sides=7, taper=lambda t: 1.1 - 0.35 * t) for e in (-1, 1)] + [M.tube([(e * 0.060, 0.07 * e - 0.03, 0.015), (e * 0.060, 0.07 * e + 0.06, 0.015), (e * 0.060, 0.07 * e + 0.11, 0.055)], 0.045, sides=6, taper=lambda t: 1.1 - 0.7 * t) for e in (-1, 1)]
    s += [M.strut((0, 0.105, 0.775), (0.05, 0.42, 0.640), 0.030, sides=7, pinch=1.5)] + [M.tube([(e * 0.085, 0.02, 0.665), (e * 0.140, 0.09, 0.55), (0.02 * e + 0.02, 0.20 + 0.05 * e, 0.725)], 0.042, sides=6) for e in (-1, 1)] + [blade((0, -0.05, 0.68), (0.04, -0.26, 0.24), 0.14, (0, -0.06, 0), (1, 0, 0), 0.014, 8)]
    s = [M.join(*s) * 0.90 + np.array([0, 0, -0.42])] + [stone((0, 0, -0.46), (0.23, 0.23, 0.07), 26, np.random.default_rng(5))]
    note = M.join(ball((0, 0, 0), (0.034, 0.012, 0.026), 0), M.strut((0.028, 0, 0), (0.028, 0, 0.130), 0.009, sides=3), M.tube([(0.028, 0, 0.130), (0.070, 0, 0.100), (0.062, 0, 0.060)], 0.012, sides=3))
    def rat(k):
        up = 0.0 if k % 5 else 1.0
        q = [body([(-0.095, 0.020, 0.020, 0.036), (-0.05, 0.044, 0.042, 0.048), (0.02, 0.038, 0.036, 0.050), (0.070, 0.027, 0.026, 0.058), (0.125, 0.006, 0.006, 0.046)], 8), M.tube([(0, -0.09, 0.035), (0.03, -0.16, 0.018), (-0.02, -0.22, 0.015), (0.02, -0.28, 0.030)], 0.012, sides=4, taper=lambda t: 1.3 - 0.9 * t), *(ball((e * 0.026, 0.055, 0.088), (0.018, 0.008, 0.020), 0) for e in (-1, 1)), *legs(((0.045, -0.055), 0.028), 0.036, 0.004, 0.014, 0.022)]
        return M.place(M.join(*q), lean(38 * up, 0), (0, 0, 0.05 * up))
    road = [ring(r, 0.012, -0.505, n) for r, n in ((0.42, 36), (0.97, 60))]
    return still(*s, *road), [troop(rat, 13, 0.84, -0.50, 1.0, 13), troop(rat, 9, 0.56, -0.50, 0.9, 17, off=0.2), troop(lambda k: note, 6, 0.52, 0.28, 1.0, -19, lean(12, 14), hop=0.10)]


def krakenship():
    """It was a very calm day until about four o'clock."""
    hull = outward(M.skin([np.array([(-0.4 * a, y, -0.13 + z), (0.4 * a, y, -0.13 + z), (a, y, -0.02 + z), (0.92 * a, y, 0.05 + z), (-0.92 * a, y, 0.05 + z), (-a, y, -0.02 + z)]) for y, a, z in ((-0.36, 0.085, 0.07), (-0.30, 0.105, 0.045), (-0.10, 0.125, 0.0), (0.12, 0.115, 0.0), (0.28, 0.065, 0.025), (0.37, 0.010, 0.065))]))
    ship = [hull, box((-0.080, -0.35, 0.10), (0.080, -0.18, 0.16)), M.strut((0, 0.34, 0.08), (0, 0.55, 0.17), 0.018, sides=5)]
    for y, h in ((-0.20, 0.42), (0.0, 0.56), (0.19, 0.44)):
        ship += [M.strut((0, y, 0.03), (0, y, h + 0.06), 0.020, sides=5)]
        for z0, z1, w in ((0.14, 0.50 * h + 0.06, 0.155), (0.54 * h + 0.06, h, 0.115)):
            ship += [outward(M.sheet(lambda u, v: [w * (1.0 - 0.18 * u) * v, y + 0.025 + 0.050 * math.sin(math.pi * u) * (1 - 0.5 * v * v), z0 + (z1 - z0) * u], np.linspace(0, 1, 5), np.linspace(-1, 1, 5), 0.010)), M.strut((-w * 0.95, y + 0.01, z1 + 0.008), (w * 0.95, y + 0.01, z1 + 0.008), 0.012, sides=4)]
        ship += [blade((0, y, h + 0.055), (0, y + 0.09, h + 0.045), 0.016, (0.02, 0, 0), (0, 0, 1), 0.006, 4)]
    s = [M.place(M.join(*ship) * 1.05, lean(10, 9), (0, 0, -0.10))]
    for i, (b, high, k) in enumerate(zip(np.arange(8) * TAU / 8 + 0.2, (0.52, 0.36, 0.60, 0.30, 0.46, 0.40, 0.56, 0.34), (1, -1, 1, 1, -1, 1, -1, -1))):
        p = []
        for t in np.linspace(0, 1, 18):
            r = 0.44 + 0.13 * math.sin(2.4 * t) - (0.24 * max(0, t - 0.55) / 0.45 if i % 2 == 0 else 0)
            p.append(on(r, b + k * 0.5 * t * t, -0.40 + (high + 0.40) * math.sin(1.75 * t)))
        if i % 2:                                                                           # the end of it curls over outwards
            c = p[-1]; p += [c + 0.075 * (1 - 0.12 * j) * np.array([math.cos(b) * math.sin(0.8 * j), math.sin(b) * math.sin(0.8 * j), math.cos(0.8 * j) - 1]) for j in range(1, 6)]
        s += [M.tube(p, 0.090, sides=8, taper=lambda t: 1.15 - 0.95 * t)] + [ball(np.array(q) * (1 - 0.042 / max(0.2, np.linalg.norm(q[:2]))) + np.array([0, 0, 0.0]), (0.018 - 0.0007 * j,) * 3, 0) for j, q in enumerate(p[2:15])]
    s += [ball((0.0, 0.0, -0.52), (0.22, 0.22, 0.20), 1)] + [ball((e * 0.13, 0.13, -0.42), (0.055,) * 3, 1) for e in (-1, 1)]
    s += [M.tube([(r * math.cos(b), r * math.sin(b), -0.225 + 0.022 * math.sin(k * b)) for b in np.arange(96) * TAU / 96], 0.013, up=(0, 0, 1), closed=True, sides=4) for r, k in ((0.70, 12), (0.95, 17))]
    boat = M.join(outward(M.skin([np.array([(-0.5 * a, y, z), (0.5 * a, y, z), (a, y, 0.055 + z * 0.6), (-a, y, 0.055 + z * 0.6)]) for y, a, z in ((-0.13, 0.034, 0.008), (0, 0.046, 0.0), (0.09, 0.034, 0.006), (0.145, 0.004, 0.030))])), *(p * 0.95 + np.array([0, y, 0.030]) for y in (-0.075, 0.025) for p in person(0.0, -0.02)), *(M.strut((e * 0.03, -0.02, 0.07), (e * 0.17, -0.07, 0.0), 0.008, sides=3) for e in (-1, 1)))
    return still(*s), [troop(lambda k: boat, 6, 0.83, -0.225, 1.15, 14, hop=0.015)]


def wolfpack():
    """The one who sings, and those who have heard it before."""
    rng = np.random.default_rng(11)
    s = [stone((0, 0, -0.36), (0.36, 0.33, 0.14), 40, rng), stone((0.02, -0.03, -0.20), (0.24, 0.22, 0.15), 34, rng), stone((0.02, 0.06, -0.06), (0.14, 0.17, 0.09), 26, rng)]
    wolf = [body([(-0.17, 0.040, 0.045, 0.075), (-0.10, 0.075, 0.085, 0.105), (0.0, 0.070, 0.085, 0.185), (0.075, 0.062, 0.080, 0.265), (0.115, 0.040, 0.055, 0.330)], 10), M.tube([(0, 0.07, 0.29), (0, 0.10, 0.38), (0, 0.125, 0.45)], 0.105, sides=8, taper=lambda t: 1.2 - 0.45 * t), M.tube([(0, 0.105, 0.44), (0, 0.145, 0.50), (0, 0.185, 0.575), (0, 0.20, 0.605)], 0.072, sides=7, taper=lambda t: 1.15 - 0.70 * t), M.tube([(0, 0.150, 0.470), (0, 0.205, 0.520), (0, 0.228, 0.555)], 0.034, sides=5, taper=lambda t: 1.1 - 0.5 * t)]
    wolf += [cone((e * 0.030, 0.110, 0.480), (e * 0.050, 0.030, 0.500), 0.024, 4) for e in (-1, 1)] + [M.tube([(e * 0.045, 0.08, 0.24), (e * 0.050, 0.105, 0.12), (e * 0.050, 0.120, 0.008)], 0.040, sides=6) for e in (-1, 1)] + [M.tube([(e * 0.055, -0.09, 0.09), (e * 0.085, 0.0, 0.055), (e * 0.080, -0.03, 0.012), (e * 0.080, 0.045, 0.010)], 0.046, sides=6) for e in (-1, 1)] + [M.tube([(0, -0.15, 0.07), (0.05, -0.26, 0.03), (0.02, -0.37, 0.05), (-0.03, -0.44, 0.03)], 0.062, sides=7, taper=lambda t: 0.6 + 1.9 * t * (1 - t))]
    s += [M.join(*wolf) * 1.0 + np.array([0.02, 0.0, 0.0])]
    s += [M.place(M.join(ring(0.30, 0.022, 0, 34), ring(0.262, 0.010, 0, 30), *(ring(q, 0.010, 0, 12, c=c) for q, c in ((0.055, (-0.11, 0.09)), (0.040, (0.13, -0.10)), (0.030, (0.05, 0.16)), (0.034, (-0.06, -0.15))))), np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float), (0.0, -0.20, 0.46))]
    fir = M.join(M.strut((0, 0, 0), (0, 0, 0.08), 0.030, sides=5), *(lathe([(r, z), (r * 0.94, z + 0.012), (0.006, z + 0.15)], 8) for r, z in ((0.095, 0.06), (0.076, 0.13), (0.055, 0.20))))
    s += [fir * k + on(r, a, -0.45) for a, r, k in ((0.3, 0.52, 1.1), (0.75, 0.50, 0.8), (1.9, 0.54, 1.2), (2.6, 0.50, 0.9), (3.6, 0.53, 1.15), (4.15, 0.50, 0.75), (5.2, 0.54, 1.05), (5.75, 0.50, 0.85))] + [ring(0.60, 0.012, -0.455, 44), ring(0.97, 0.012, -0.455, 60)]
    def run(k):
        g = 1 if k % 2 else -1
        q = [body([(-0.135, 0.022, 0.026, 0.145), (-0.07, 0.038, 0.042, 0.145), (0.03, 0.042, 0.050, 0.148), (0.095, 0.030, 0.038, 0.160)], 8), M.tube([(0, 0.085, 0.165), (0, 0.135, 0.190)], 0.058, sides=6), body([(0.120, 0.030, 0.030, 0.196), (0.160, 0.026, 0.024, 0.194), (0.225, 0.010, 0.010, 0.180)], 7), *ears(0.135, 0.215, 0.020, 0.036, 0.013), M.tube([(0, -0.125, 0.150), (0, -0.20, 0.150), (0, -0.275, 0.130)], 0.036, sides=5, taper=lambda t: 0.6 + 1.7 * t * (1 - t))]
        q += [M.tube([(e * 0.024, y, 0.130), (e * 0.026, y + 0.5 * f * g * 0.09 + 0.01, 0.070), (e * 0.026, y + f * g * 0.10, 0.012 + 0.012 * e)], 0.020, sides=4) for e in (-1, 1) for y, f in ((0.075, 1 + 0.2 * e), (-0.095, -1 + 0.2 * e))]
        return M.join(*q)
    return still(*s), [troop(run, 8, 0.80, -0.45, 1.05, 18, hop=0.012)]


def henhouse():
    """A house on legs, eleven hens, and somebody who only came to ask the time."""
    s = [box((-0.17, -0.22, -0.10), (0.17, 0.22, 0.12)), outward(M.skin([np.array([(-0.23, y, 0.10), (0.23, y, 0.10), (0.23, y, 0.125), (0.0, y, 0.32), (-0.23, y, 0.125)]) for y in (-0.28, 0.28)]))] + [M.strut((e * 0.14, y, -0.10), (e * 0.17, 1.1 * y, -0.42), 0.034, sides=5) for e in (-1, 1) for y in (-0.18, 0.18)]
    s += [M.strut((e * 0.172, y, -0.10), (e * 0.172, y, 0.115), 0.010, sides=3) for e in (-1, 1) for y in np.linspace(-0.20, 0.20, 8)] + [M.tube([(-0.055, 0.224, -0.10), (-0.055, 0.224, 0.02), (0, 0.224, 0.065), (0.055, 0.224, 0.02), (0.055, 0.224, -0.10)], 0.016, sides=4), box((-0.060, 0.22, -0.112), (0.060, 0.26, -0.098))]
    a, b = np.array([0, 0.25, -0.105]), np.array([0, 0.56, -0.41])
    s += [M.strut(a + (e * 0.055, 0, 0), b + (e * 0.055, 0, 0), 0.016, sides=4) for e in (-1, 1)] + [M.strut(a + (b - a) * t - (0.06, 0, 0), a + (b - a) * t + (0.06, 0, 0), 0.012, sides=4) for t in np.linspace(0.06, 0.94, 9)]
    s += [M.join(M.strut((0, 0, 0.30), (0, 0, 0.47), 0.010, sides=4), M.strut((-0.07, 0, 0.42), (0.07, 0, 0.42), 0.008, sides=3), M.strut((0, -0.07, 0.42), (0, 0.07, 0.42), 0.008, sides=3)) + np.array([0, -0.16, 0])]
    def hen(k, z=0.0):
        peck = k % 3 == 1
        q = [body([(-0.075, 0.010, 0.020, 0.115), (-0.05, 0.036, 0.040, 0.092), (0.01, 0.050, 0.046, 0.078), (0.055, 0.030, 0.034, 0.090), (0.075, 0.010, 0.014, 0.100)], 9)]
        n = [(0, 0.045, 0.100), (0, 0.085, 0.085), (0, 0.105, 0.045)] if peck else [(0, 0.045, 0.100), (0, 0.070, 0.140), (0, 0.078, 0.170)]
        q += [M.tube(n, 0.036, sides=6, taper=lambda t: 1.2 - 0.4 * t), ball(n[-1], (0.021, 0.025, 0.021), 0), cone(np.array(n[-1]) + (0, 0.018, 0), np.array(n[-1]) + ((0, 0.035, -0.022) if peck else (0, 0.050, -0.004)), 0.009, 4), blade(np.array(n[-1]) + (0, -0.018, 0.014), np.array(n[-1]) + (0, 0.020, 0.030), 0.014, (0, 0, 0.012), (0, 0.4, 1), 0.007, 4)]
        q += [blade((0, -0.055, 0.105), (0, -0.115 + 0.012 * j, 0.150 + 0.022 * j), 0.018, (0, 0, 0.01), (0, 1, 1), 0.008, 4) for j in range(3)] + [M.tube([(e * 0.018, 0, 0.045), (e * 0.018, 0.018 * e, 0.022), (e * 0.018, 0.012 * e, 0.0), (e * 0.018, 0.012 * e + 0.022, 0.0)], 0.007, sides=3) for e in (-1, 1)]
        return M.join(*q)
    s += [hen(0) * 1.15 + np.array([0, -0.02, 0.305]), hen(2) + np.array([0, 0.30, -0.13])]
    fox = [body([(-0.13, 0.022, 0.024, 0.085), (-0.06, 0.036, 0.038, 0.080), (0.04, 0.036, 0.038, 0.074), (0.10, 0.026, 0.030, 0.082)], 8), M.tube([(0, 0.09, 0.085), (0, 0.135, 0.105)], 0.046, sides=6), body([(0.120, 0.030, 0.028, 0.112), (0.155, 0.024, 0.020, 0.108), (0.215, 0.006, 0.007, 0.098)], 7), *ears(0.132, 0.130, 0.022, 0.046, 0.015), M.tube([(0, -0.12, 0.088), (0, -0.20, 0.080), (0, -0.30, 0.100), (0, -0.36, 0.13)], 0.060, sides=7, taper=lambda t: 0.45 + 2.6 * t * (1 - t)), *legs(((0.08, -0.09), 0.026), 0.066, 0.004, 0.017, 0.05)]
    fence = [ring(0.95, 0.010, z, 60) for z in (-0.335, -0.255)] + [M.join(M.strut((0, 0, 0), (0, 0, 0.19), 0.020, 0.012, sides=4)) + on(0.95, a, -0.42) for a in np.arange(26) * TAU / 26] + [ring(0.50, 0.012, -0.42, 40)]
    s += [ball(on(0.40 + 0.05 * math.sin(7 * a), a, -0.415), (0.009,) * 3, 0) for a in np.arange(30) * TAU / 30]
    return still(*s, *fence), [troop(lambda k: M.join(*fox) * 1.15 if k == 0 else hen(k), 11, 0.74, -0.42, 1.12, 15)]


def icecreamvan():
    """A van playing a tune, and everybody in the street running."""
    slab = lambda rows: outward(M.skin([np.array([(-a, y, z0), (a, y, z0), (b, y, z1), (-b, y, z1)]) for y, z0, z1, a, b in rows]))
    s = [slab([(-0.30, -0.22, 0.14, 0.140, 0.132), (0.10, -0.22, 0.14, 0.140, 0.132)]), slab([(0.10, -0.22, 0.12, 0.140, 0.125), (0.17, -0.22, 0.06, 0.140, 0.130), (0.19, -0.22, -0.06, 0.140, 0.136), (0.30, -0.22, -0.08, 0.136, 0.126), (0.325, -0.20, -0.11, 0.125, 0.115)]), box((-0.155, -0.33, 0.14), (0.155, 0.13, 0.16))]
    s += [M.join(*(M.strut((e * 0.128, y, -0.225), (e * 0.155, y, -0.225), 0.115, sides=12) for e in (-1, 1) for y in (-0.19, 0.20)))]
    s += [box((0.136, -0.24, -0.015), (0.150, 0.03, 0.095)), box((0.140, -0.26, -0.035), (0.205, 0.05, -0.020))] + [outward(M.skin([np.array([(0.135, y, 0.105), (0.135, y, 0.118), (0.265, y, 0.068), (0.265, y, 0.055)]) for y in (-0.27, 0.06)]))] + [box((e * 0.139 - 0.004, y, -0.14), (e * 0.139 + 0.004, y + 0.045, -0.075)) for e in (-1, 1) for y in np.linspace(-0.27, 0.05, 6)]
    s += [M.strut((e * 0.095, 0.315, -0.150), (e * 0.095, 0.342, -0.150), 0.050, sides=9) for e in (-1, 1)] + [box((-0.13, 0.31, -0.225), (0.13, 0.35, -0.195))] + [M.join(*person(-0.02, 0.0, "cap")) + np.array([0.165, -0.10, 0.0])]
    cornet = [cone((0, 0, 0.30), (0, 0, 0.0), 0.110, 14)] + [M.tube([(0.112 * (1 - t) * math.cos(b + e * 2.4 * t), 0.112 * (1 - t) * math.sin(b + e * 2.4 * t), 0.295 * (1 - t)) for t in np.linspace(0, 0.85, 8)], 0.010, sides=3) for b in np.arange(6) * TAU / 6 for e in (-1, 1)]
    cornet += [M.tube([(0.085 * (1 - t) * math.cos(17 * t), 0.085 * (1 - t) * math.sin(17 * t), 0.33 + 0.20 * t) for t in np.linspace(0, 1, 26)], 0.085, sides=6, taper=lambda t: 1.1 - 0.75 * t), box((0.03, -0.02, 0.34), (0.065, 0.02, 0.60))]
    s += [M.join(*cornet) * 1.05 + np.array([0, -0.10, 0.15]), M.place(lathe([(0.012, 0), (0.022, 0.05), (0.070, 0.10), (0.060, 0.10), (0.010, 0.05)], 10), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), (0, 0.06, 0.20))]
    s += [ring(0.52, 0.014, -0.285, 44), ring(0.97, 0.014, -0.285, 60)] + [M.strut(on(0.52, a, -0.285), on(0.97, a, -0.285), 0.010, sides=3) for a in np.arange(14) * TAU / 14]
    def child(k):
        q = [walker("cap" if k % 3 == 0 else None, 1.0, 0.075)]
        if k % 3 == 1:
            q += [M.tube([(e * 0.030, 0.012, 0.232), (e * 0.055, -0.02, 0.215), (e * 0.060, -0.05, 0.225)], 0.016, sides=4) for e in (-1, 1)]
        if k % 3 == 2:
            q += [M.strut((0.03, 0.09, 0.16), (0.05, 0.02, 0.36), 0.004, sides=3), ball((0.05, 0.0, 0.40), (0.044, 0.044, 0.052), 1)]
        return M.join(*q) * (1.0 + 0.18 * (k % 2))
    dog = M.join(body([(-0.10, 0.022, 0.024, 0.085), (-0.03, 0.028, 0.030, 0.083), (0.05, 0.030, 0.032, 0.088)], 7), M.tube([(0, 0.045, 0.095), (0, 0.080, 0.130)], 0.036, sides=5), body([(0.065, 0.026, 0.026, 0.142), (0.10, 0.020, 0.019, 0.138), (0.145, 0.009, 0.010, 0.130)], 6), *(blade((e * 0.022, 0.075, 0.160), (e * 0.045, 0.060, 0.105), 0.014, (0, 0, 0), (0, 1, 0), 0.008, 4) for e in (-1, 1)), M.tube([(0, -0.09, 0.095), (0, -0.13, 0.13), (0, -0.14, 0.17)], 0.014, sides=4), *legs(((0.045, -0.08), 0.020), 0.070, 0.004, 0.014, 0.045))
    return still(*s), [troop(lambda k: dog * 1.2 if k in (4, 9) else child(k), 12, 0.76, -0.285, 1.12, 16)]


WORKING_FAIRGROUND = {name: within(make) for name, make in {
    "Fairwheel": fairwheel, "Hamsterwheel": hamsterwheel, "Paddlesteamer": paddlesteamer, "Spinningwheel": spinningwheel, "Logrollers": logrollers, "Unicycle": unicycle, "Schoolglobe": schoolglobe,
    "Teacups": teacups, "Carpets": carpets, "Piedpiper": piedpiper, "Krakenship": krakenship, "Wolfpack": wolfpack, "Henhouse": henhouse, "Icecreamvan": icecreamvan}.items()}
