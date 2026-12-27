"""NUCLEI WITH SOMETHING GOING ROUND THEM: one thing in the middle and its company circling, every one about the core.

Each returns the still body and its parts, as those in toybox.py do. A figure is drawn at its own size with y forward and z up from its
feet (or from its middle, for what flies or swims); `troop` stands a row of them on a circle, facing the way they go. The row's rate
carries the sign of the way it faces, so nobody goes backwards."""
from __future__ import annotations

import functools
import math

import numpy as np

from . import mesh as M
from .creatures import body
from .gatherings import beast, cone, pyramid, wheel
from .household import ball
from .places import lathe, ring
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi
TO_Y = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])                # z up to the world's y up


def lean(x=0.0, y=0.0):
    """A circle tipped by x degrees about x, then y about y."""
    a, b = math.radians(x), math.radians(y)
    return np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def troop(make, n, r, z=0.0, size=1.0, rate=14.0, tip=None, off=0.0, bank=0.0, hop=0.0):
    """n figures round a circle of radius r, z above the middle: a moving part, ready for the nucleus."""
    sense, out = (1 if rate > 0 else -1), []
    for k in range(n):
        a = off + TAU * k / n
        o, way, up = np.array([math.cos(a), math.sin(a), 0]), sense * np.array([-math.sin(a), math.cos(a), 0]), np.array([0, 0, 1.0])
        up = up * math.cos(bank) - o * math.sin(bank)
        out.append(M.place(make(k) * size, np.column_stack([np.cross(way, up), way, up]), o * r + np.array([0, 0, z + hop * math.sin(2.4 * k)])))
    T = TO_Y if tip is None else TO_Y @ tip
    return None, tuple(T @ np.array([0, 0, 1.0])), rate, M.place(M.join(*out), T)


def still(*soups):
    return M.place(M.join(*soups), TO_Y)


def within(make):
    """The same nucleus, drawn as large as the ball allows and no larger."""
    @functools.wraps(make)
    def fitted():
        body_, parts = make()
        k = 0.97 / np.linalg.norm(M.join(body_, *(p[3] for p in parts)).reshape(-1, 3), axis=1).max()
        return body_ * k, [(hangs, axis, rate, soup * k) for hangs, axis, rate, soup in parts]
    return fitted


def posts(n, r, z0, z1, w=0.012):
    return [M.strut((r * math.cos(a), r * math.sin(a), z0), (r * math.cos(a), r * math.sin(a), z1), w, sides=4) for a in np.arange(n) * TAU / n]


def person(seat=0.0, bend=0.06, hat=None):
    """Somebody small, from the hips up, leaning forward by bend."""
    s = [M.tube([(0, 0, seat), (0, bend * 0.6, seat + 0.06), (0, bend, seat + 0.10)], 0.050, 0.040, sides=5, taper=lambda t: 0.8 + 0.4 * t), ball((0, bend * 1.35, seat + 0.142), (0.030, 0.030, 0.034), 0)]
    s += [M.tube([(e * 0.026, bend * 0.9, seat + 0.092), (e * 0.034, bend + 0.030, seat + 0.05), (e * 0.018, bend + 0.080, seat + 0.052)], 0.014, sides=3) for e in (-1, 1)]
    if hat == "witch":
        s += [cone((0, bend * 1.35, seat + 0.165), (0, bend * 1.0 - 0.03, seat + 0.27), 0.030, 6), lathe([(0.056, 0), (0.054, 0.007)], 9) + np.array([0, bend * 1.35, seat + 0.163])]
    elif hat == "cap":
        s.append(M.strut((0, bend * 1.35, seat + 0.170), (0, bend * 1.35 + 0.055, seat + 0.160), 0.034, 0.008, sides=4))
    return s


def horse(rider=True):
    s = beast([(-0.150, 0.022, 0.026, 0.232), (-0.02, 0.054, 0.052, 0.222), (0.130, 0.026, 0.034, 0.240)],
              ([(0, 0.105, 0.245), (0, 0.170, 0.290), (0, 0.215, 0.325)], 0.062, lambda u: 1.25 - 0.55 * u), [(0.195, 0.018, 0.022, 0.346), (0.232, 0.024, 0.027, 0.334), (0.300, 0.012, 0.013, 0.296)], (0.095, -0.115, 0.205), 0.028, 0.105, 0.034)
    s += [M.tube([(0, -0.145, 0.245), (0, -0.215, 0.262), (0, -0.290, 0.225)], 0.030, sides=4, taper=lambda u: 0.55 + 1.6 * u * (1 - u))]
    return s + ([p + np.array([0, -0.01, 0.0]) for p in person(0.262, 0.085, "cap")] if rider else [])


def derby():
    """A race meeting: three rows of horses with their riders up, round a stand full of flags."""
    one = M.join(*horse())
    rails = [p for r in (0.93, 0.60) for p in (ring(r, 0.012, -0.10, 40), ring(r, 0.012, -0.17, 40), *posts(16, r, -0.24, -0.09))]
    stand = [lathe([(0.24, -0.30), (0.24, -0.20), (0.15, -0.18), (0.15, 0.06), (0.03, 0.10)], 8), ring(0.20, 0.02, -0.02, 16), pyramid(0.21, 0.10, 0.26)]
    stand += [q for a in np.arange(8) * TAU / 8 for q in (M.strut((0.20 * math.cos(a), 0.20 * math.sin(a), -0.20), (0.20 * math.cos(a), 0.20 * math.sin(a), 0.32), 0.012, sides=4),
                                                         blade((0.20 * math.cos(a), 0.20 * math.sin(a), 0.29), (0.31 * math.cos(a), 0.31 * math.sin(a), 0.30), 0.032, (0, 0, 0.012), (0, 0, 1), 0.008, 4))]
    return still(*rails, *stand), [troop(lambda k: one, 7, 0.78, -0.24, 1.08, 15), troop(lambda k: one, 4, 0.45, -0.24, 0.92, 21)]


def velodrome():
    """A bicycle track banked like a bowl, and everybody on it."""
    def rider(k):
        s = [q for y in (-0.10, 0.10) for q in wheel(0.075, (0, y, 0.078), 0.012, 12, 5)]
        s += [M.tube(p, 0.013, sides=3) for p in ([(0, -0.10, 0.078), (0, -0.02, 0.080), (0, 0.075, 0.175), (0, -0.045, 0.18), (0, -0.10, 0.078)], [(0, 0.10, 0.078), (0, 0.072, 0.195), (0, 0.105, 0.185)], [(0, -0.02, 0.080), (0, -0.052, 0.20)])]
        return M.join(*s, *(p + np.array([0, -0.05, 0]) for p in person(0.205, 0.095, "cap")), *(M.tube([(e * 0.018, -0.045, 0.205), (e * 0.024, 0.02, 0.150 + 0.02 * e), (e * 0.020, -0.02, 0.070 + 0.03 * e)], 0.020, sides=4) for e in (-1, 1)))
    a = rider(0)
    bowl = [ring(r, 0.016, z, 44) for r, z in ((0.60, -0.26), (0.74, -0.18), (0.86, -0.07), (0.94, 0.06))]
    bowl += [M.tube([(r * math.cos(t), r * math.sin(t), z - 0.012) for r, z in ((0.60, -0.26), (0.74, -0.18), (0.86, -0.07), (0.94, 0.06))], 0.014, sides=3) for t in np.arange(26) * TAU / 26]
    clock = [lathe([(0.16, -0.34), (0.16, -0.28), (0.03, -0.26), (0.03, 0.04)], 8)] + [M.strut((0.05 * math.cos(t), 0.05 * math.sin(t), 0.13), (0.14 * math.cos(t), 0.14 * math.sin(t), 0.13), 0.24, 0.18, up=(0, 0, 1), sides=4) for t in (0, math.pi / 2, math.pi, -math.pi / 2)]
    return still(*bowl, *clock), [troop(lambda k: a, 5, 0.80, -0.115, 1.3, 26, bank=0.75), troop(lambda k: a, 4, 0.655, -0.215, 1.2, 34, bank=0.55, off=0.3)]


def skaters():
    """A round rink with a fire in the middle: some skate one way, some the other, one on one leg."""
    def skater(k):
        up = 0.05 if k % 3 else 0.17
        s = [M.tube([(0.018, 0, 0.21), (0.022, 0.030, 0.12), (0.018, 0.005, 0.018)], 0.026, sides=5), M.tube([(-0.018, 0, 0.21), (-0.030, -0.06, 0.13 + up * 0.3), (-0.034, -0.15, 0.03 + up)], 0.026, sides=5)]
        s += [M.strut((0.018, -0.035, 0.006), (0.018, 0.055, 0.006), 0.007, 0.014, up=(0, 0, 1), sides=3), M.strut((-0.034, -0.185, 0.03 + up), (-0.034, -0.105, 0.015 + up), 0.007, 0.014, up=(0, 0, 1), sides=3)]
        s += [body([(-0.045, 0.04, 0.02, 0.23), (0.0, 0.055, 0.045, 0.225), (0.03, 0.03, 0.02, 0.235)], 7), M.tube([(0, 0, 0.21), (0, 0.022, 0.28), (0, 0.040, 0.335)], 0.056, 0.042, sides=6), ball((0, 0.058, 0.392), (0.034, 0.034, 0.038), 1)]
        s += [M.tube([(e * 0.03, 0.035, 0.325), (e * 0.10, 0.03 + 0.03 * e, 0.315), (e * 0.155, 0.05 * e, 0.34)], 0.018, sides=4) for e in (-1, 1)]
        return M.join(*s, M.tube([(0, 0.035, 0.352), (-0.02, -0.03, 0.345), (0.01, -0.09, 0.365), (-0.01, -0.15, 0.345)], 0.024, 0.008, sides=4))
    two = [skater(0), skater(1)]
    rink = [ring(r, 0.012, -0.25, 48, 0.010) for r in (0.36, 0.56, 0.74)] + [ring(0.93, 0.024, -0.23, 48, 0.05), ring(0.93, 0.02, -0.13, 48)] + posts(24, 0.93, -0.25, -0.12, 0.014)
    fire = [lathe([(0.05, -0.36), (0.12, -0.26), (0.17, -0.12), (0.155, -0.12), (0.10, -0.24)], 10), ring(0.17, 0.018, -0.12, 12)] + [M.strut((0.13 * math.cos(t), 0.13 * math.sin(t), -0.14), (0.20 * math.cos(t), 0.20 * math.sin(t), -0.36), 0.016, sides=4) for t in np.arange(3) * TAU / 3]
    fire += [M.tube([(0.07 * math.cos(t), 0.07 * math.sin(t), -0.16), (0.10 * math.cos(t + 0.5), 0.10 * math.sin(t + 0.5), 0.0), (0.03 * math.cos(t + 1), 0.03 * math.sin(t + 1), h)], 0.07, sides=5, taper=lambda u: 1.0 - 0.96 * u ** 1.3) for t, h in ((0, 0.22), (2.1, 0.14), (4.2, 0.30))]
    return still(*rink, *fire), [troop(lambda k: two[k % 2], 8, 0.78, -0.24, 1.15, 15), troop(lambda k: two[(k + 1) % 2], 5, 0.46, -0.24, 1.05, -20)]


def maypole():
    """A maypole, eight dancers and the ribbon each of them has hold of."""
    n = 8
    def dancer(k):
        s = [lathe([(0.105, 0.045), (0.060, 0.13), (0.030, 0.20), (0.040, 0.275), (0.018, 0.30)], 10), ball((0, 0, 0.345), (0.037, 0.037, 0.042), 1), ball((0, -0.032, 0.372), (0.020,) * 3, 0)]
        s += [M.tube([(e * 0.024, 0.02 * e, 0.06), (e * 0.026, 0.05 * e, 0.0)], 0.020, sides=4) for e in (-1, 1)]
        return M.join(*s, M.tube([(0.034, 0, 0.27), (0.075, 0.02, 0.235), (0.05, 0.055, 0.21)], 0.018, sides=4), M.tube([(-0.034, 0, 0.27), (-0.075, 0.015, 0.32), (-0.095, 0.02, 0.385)], 0.018, sides=4))
    one = dancer(0)
    ribbons = []
    for a in np.arange(n) * TAU / n:
        o = np.array([math.cos(a), math.sin(a), 0])
        p = [np.array([0, 0, 0.74]) + o * 0.05, o * 0.32 + np.array([0, 0, 0.50]), o * 0.56 + np.array([0, 0, 0.27]), o * 0.735 + np.array([0, 0, 0.075])]
        ribbons.append(M.tube(p, 0.038, 0.007, up=(-math.sin(a), math.cos(a), 0), sides=4))
    _, axis, rate, dancers = troop(lambda k: one, n, 0.82, -0.32, 1.0, 13)
    crown = [ring(0.13, 0.04, 0.70, 14), ring(0.085, 0.03, 0.78, 12)] + [ball((0.13 * math.cos(t), 0.13 * math.sin(t), 0.715), (0.03,) * 3, 0) for t in np.arange(7) * TAU / 7]
    pole = [lathe([(0.032, -0.50), (0.026, 0.80)], 8), ball((0, 0, 0.83), (0.045,) * 3, 1), lathe([(0.34, -0.36), (0.34, -0.33), (0.10, -0.29)], 14)]
    pole += [M.tube([(0.036 * math.cos(t), 0.036 * math.sin(t), z) for t, z in zip(np.linspace(0, 5 * TAU, 46), np.linspace(-0.28, 0.66, 46))], 0.018, sides=3)]
    green = [ring(r, 0.012, -0.335, 40) for r in (0.62, 0.95)]
    return still(*pole, *green), [(None, axis, rate, M.join(dancers, M.place(M.join(*ribbons, *crown), TO_Y)))]


def bee(k=0):
    s = [body([(-0.115, 0.006, 0.006, -0.012), (-0.085, 0.038, 0.036, -0.008), (-0.03, 0.050, 0.047, 0.0), (0.012, 0.022, 0.022, 0.006)], 8), ball((0, 0.045, 0.008), (0.040, 0.040, 0.038), 1), ball((0, 0.096, 0.002), (0.026, 0.022, 0.026), 0)]
    s += [M.place(ring(r, 0.012, 0, 9), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0, y, -0.004)) for y, r in ((-0.075, 0.041), (-0.035, 0.049))]
    s += [blade((e * 0.012, 0.045, 0.040), (e * l, 0.045 - b, 0.085), 0.030, (0, 0, 0.012), (0, 1, 0), 0.007, 5) for e in (-1, 1) for l, b in ((0.150, 0.025), (0.105, 0.085))]
    return M.join(*s, *(M.tube([(e * 0.01, 0.112, 0.016), (e * 0.026, 0.142, 0.040), (e * 0.032, 0.172, 0.034)], 0.007, sides=3) for e in (-1, 1)))


def hive():
    """An old straw hive, and the whole of it out and about."""
    b = bee()
    rows = [(0.02, -0.33), (0.215, -0.33)] + [(0.235 * math.sqrt(max(1 - (z / 0.36) ** 2.4, 0)) + 0.02, z - 0.30) for z in np.linspace(0.02, 0.33, 6)] + [(0.03, 0.06)]
    skep = [lathe(rows, 16), *(ring(0.235 * math.sqrt(max(1 - (z / 0.36) ** 2.4, 0)) + 0.022, 0.036, z - 0.30, 18) for z in np.linspace(0.03, 0.32, 8)), ring(0.035, 0.022, 0.06, 8), box((-0.045, -0.30, -0.32), (0.045, -0.20, -0.24))]
    table = [lathe([(0.33, -0.375), (0.33, -0.34)], 12)] + [M.strut((0.24 * math.cos(t), 0.24 * math.sin(t), -0.36), (0.29 * math.cos(t), 0.29 * math.sin(t), -0.60), 0.03, sides=4) for t in np.arange(3) * TAU / 3 + 0.4]
    return still(*skep, *table), [troop(lambda k: b, 7, 0.80, 0.0, 1.15, 21, lean(24, 8), hop=0.05), troop(lambda k: b, 6, 0.68, 0.02, 1.15, -27, lean(-38, 20), hop=0.05), troop(lambda k: b, 6, 0.62, 0.05, 1.05, 33, lean(70, -25), hop=0.04)]


def sharks():
    """A very small boat, and what is going round it."""
    def shark(k):
        s = [body([(-0.30, 0.006, 0.014, 0.012), (-0.18, 0.022, 0.030, 0.006), (-0.04, 0.058, 0.060, 0.0), (0.10, 0.056, 0.054, 0.0), (0.20, 0.034, 0.030, 0.008), (0.262, 0.006, 0.008, 0.012)], 9)]
        s += [blade((0, 0.03, 0.045), (0, -0.045, 0.155), 0.042, (0, -0.012, 0.0), (0, 1, 0), 0.014, 5), blade((0, -0.285, 0.01), (0, -0.385, 0.125), 0.028, (0, 0.01, 0), (0, 1, 0), 0.012, 5), blade((0, -0.285, 0.01), (0, -0.345, -0.065), 0.022, (0, 0.01, 0), (0, 1, 0), 0.012, 4)]
        s += [blade((e * 0.045, 0.085, -0.02), (e * 0.195, -0.005, -0.075), 0.036, (0, 0, 0.01), (0, 1, 0), 0.012, 5) for e in (-1, 1)]
        return M.join(*s, blade((0, -0.13, 0.028), (0, -0.17, 0.06), 0.016, (0, 0, 0), (0, 1, 0), 0.008, 4))
    one = shark(0)
    hull = [body([(-0.22, 0.070, 0.045, 0.045), (-0.12, 0.100, 0.055, 0.045), (0.06, 0.098, 0.055, 0.045), (0.20, 0.045, 0.045, 0.055), (0.27, 0.008, 0.030, 0.075)], 10)]
    hull += [M.strut((0, 0.03, 0.05), (0, 0.03, 0.50), 0.018, sides=5), blade((0, 0.045, 0.115), (0, 0.045, 0.49), 0.10, (0, 0.05, 0), (1, 0, 0), 0.010, 6, shape=lambda t: 1.0 - 0.72 * t), *(p + np.array([0, -0.12, 0.08]) for p in person(0, 0.02))]
    sea = [M.tube([(r * math.cos(t), r * math.sin(t), 0.018 * math.sin(w * t)) for t in np.arange(48) * TAU / 48], 0.013, sides=3, closed=True) for r, w in ((0.34, 7), (0.52, 9), (0.72, 12), (0.94, 15))]
    return still(*hull, *sea), [troop(lambda k: one, 5, 0.72, -0.10, 1.0, 14, bank=0.10), troop(lambda k: one, 4, 0.46, -0.36, 0.95, -18, bank=0.16), troop(lambda k: one, 3, 0.36, -0.66, 0.85, 23, bank=0.2)]


def koi(k=0):
    bend = 0.05
    c = lambda y: bend * math.sin(9 * y)
    t = np.arange(9) * TAU / 9
    rows = [np.column_stack([a * np.cos(t) + c(y), 0 * t + y, b * np.sin(t)]) for y, a, b in ((-0.20, 0.008, 0.026), (-0.12, 0.030, 0.038), (0.0, 0.056, 0.056), (0.10, 0.052, 0.050), (0.17, 0.032, 0.030), (0.20, 0.014, 0.014))]
    s = [outward(M.skin(rows))] + [blade((c(-0.19), -0.19, e * 0.008), (c(-0.19) + 0.05, -0.355, e * 0.075), 0.036, (0.03, 0, 0), (0, 0.4, 1), 0.007, 5) for e in (-1, 1)]
    s += [blade((e * 0.045, 0.085, -0.02), (e * 0.165, 0.005, -0.04), 0.034, (0, 0, 0.015), (0, 1, 0), 0.007, 5) for e in (-1, 1)]
    return M.join(*s, blade((0, 0.06, 0.045), (c(-0.10), -0.11, 0.085), 0.034, (0, 0, 0.03), (0, 0, 1), 0.008, 5), *(M.tube([(e * 0.012, 0.195, -0.006), (e * 0.034, 0.225, -0.022)], 0.007, sides=3) for e in (-1, 1)))


def koipond():
    """A lotus open in the middle, and the koi going round under it."""
    one = koi()
    two = (one * np.array([-1.0, 1, 1]))[:, ::-1]                                    # the mirror of it, wound outward again
    lotus = [q for n, r, h, w, o in ((8, 0.33, 0.12, 0.085, 0.0), (8, 0.25, 0.24, 0.075, 0.39), (6, 0.13, 0.31, 0.062, 0.1)) for q in (blade((0.05 * math.cos(a), 0.05 * math.sin(a), 0.0), (r * math.cos(a), r * math.sin(a), h), w, (0.05 * math.cos(a), 0.05 * math.sin(a), -0.05), (-math.sin(a), math.cos(a), 0), 0.014, 7) for a in np.arange(n) * TAU / n + o)]
    lotus += [lathe([(0.03, -0.02), (0.062, 0.09), (0.058, 0.10)], 9), M.tube([(0, 0, 0), (0.03, 0.02, -0.22), (-0.02, 0, -0.42), (0.01, 0, -0.62)], 0.035, sides=5)]
    pads = []
    for a, r, w in ((0.3, 0.62, 0.16), (1.7, 0.70, 0.13), (2.9, 0.58, 0.17), (4.1, 0.72, 0.12), (5.2, 0.60, 0.15)):
        pads.append(lathe([(w, -0.006), (w * 1.02, 0.008), (w * 0.2, 0.0)], 14) + np.array([r * math.cos(a), r * math.sin(a), 0.02]))
    ripples = [ring(r, 0.010, 0.0, 44) for r in (0.44, 0.93)]
    return still(*lotus, *pads, *ripples), [troop(lambda k: one, 6, 0.70, -0.20, 1.05, 12, bank=0.1), troop(lambda k: two, 5, 0.50, -0.42, 1.05, -16, bank=0.15), troop(lambda k: one, 3, 0.30, -0.62, 0.95, 21, bank=0.2)]


def sushibelt():
    """A sushi bar: the belt goes round the cook, and the plates go round with it."""
    def plate(k):
        s = [lathe([(0.045, 0.0), (0.095, 0.018), (0.092, 0.024), (0.03, 0.012)], 14)]
        if k % 4 == 0:
            for e in (-1, 1):
                x = e * 0.036
                s += [body([(-0.052, 0.012, 0.012, 0.040), (-0.03, 0.022, 0.020, 0.042), (0.03, 0.022, 0.020, 0.042), (0.052, 0.012, 0.012, 0.040)], 7) + np.array([x, 0, 0]), M.tube([(x, -0.070, 0.050), (x, -0.02, 0.070), (x, 0.03, 0.070), (x, 0.072, 0.052)], 0.046, 0.014, sides=4)]
        elif k % 4 == 1:
            s += [q for a in np.arange(3) * TAU / 3 for q in (lathe([(0.032, 0.02), (0.032, 0.065)], 9) + np.array([0.042 * math.cos(a), 0.042 * math.sin(a), 0]), ball((0.042 * math.cos(a), 0.042 * math.sin(a), 0.067), (0.014,) * 3, 0))]
        elif k % 4 == 2:
            s += [lathe([(0.030, 0.015), (0.045, 0.085), (0.040, 0.085)], 9), *(ball((0.024 * math.cos(a), 0.024 * math.sin(a), 0.092), (0.016,) * 3, 0) for a in np.arange(5) * TAU / 5)]
        else:
            s += [body([(-0.055, 0.010, 0.010, 0.045), (-0.02, 0.024, 0.022, 0.045), (0.045, 0.026, 0.024, 0.045)], 7), blade((0, -0.05, 0.05), (0, -0.115, 0.095), 0.022, (0, 0, 0.01), (1, 0, 0), 0.010, 4), lathe([(0.016, 0.02), (0.012, 0.045), (0.002, 0.055)], 6) + np.array([0.06, 0.02, 0])]
        return M.join(*s)
    four = [plate(k) for k in range(4)]
    belt = [ring(r, 0.020, -0.21, 44, 0.05) for r in (0.62, 0.90)] + [ring(0.76, 0.22, -0.225, 44, 0.012)] + [lathe([(0.03, -0.42), (0.03, -0.24)], 6) + np.array([0.76 * math.cos(a), 0.76 * math.sin(a), 0]) for a in np.arange(10) * TAU / 10]
    cook = [lathe([(0.12, -0.42), (0.10, -0.12), (0.135, 0.06), (0.05, 0.12)], 10), ball((0, 0, 0.20), (0.080, 0.080, 0.088), 1), ring(0.080, 0.026, 0.235, 14), M.tube([(0, -0.08, 0.235), (-0.03, -0.14, 0.21), (-0.02, -0.18, 0.16)], 0.026, 0.008, sides=4)]
    cook += [M.tube([(e * 0.11, 0, 0.05), (e * 0.19, 0.10, -0.05), (e * 0.09, 0.22, -0.07)], 0.052, sides=6) for e in (-1, 1)] + [box((-0.20, 0.15, -0.16), (0.20, 0.32, -0.12)), M.strut((0.10, 0.22, -0.05), (0.02, 0.36, -0.03), 0.012, 0.045, up=(0, 0, 1), sides=4)]
    roof = [M.tube([(0.30 * math.cos(a), 0.30 * math.sin(a), 0.62), (0.62 * math.cos(a), 0.62 * math.sin(a), 0.50)], 0.012, sides=3) for a in np.arange(8) * TAU / 8]
    roof += [ring(0.62, 0.014, 0.50, 32)] + [q for a in np.arange(8) * TAU / 8 for q in (lathe([(0.022, 0.30), (0.062, 0.33), (0.072, 0.385), (0.060, 0.44), (0.022, 0.47)], 9) + np.array([0.62 * math.cos(a), 0.62 * math.sin(a), 0]),)]
    return still(*belt, *cook, *roof), [troop(lambda k: four[k % 4], 16, 0.76, -0.215, 1.15, 9)]


def toytrain():
    """A fir with everything on it, and a toy train going round under it."""
    def engine(k):
        s = [M.strut((0, -0.02, 0.105), (0, 0.125, 0.105), 0.085, sides=10), box((-0.052, -0.115, 0.05), (0.052, -0.015, 0.185)), box((-0.062, -0.125, 0.185), (0.062, -0.005, 0.198)), lathe([(0.016, 0.14), (0.016, 0.19), (0.030, 0.215), (0.026, 0.215)], 8) + np.array([0, 0.095, 0]), ball((0, 0.045, 0.152), (0.022,) * 3, 1)]
        return M.join(*s, box((-0.045, -0.115, 0.038), (0.045, 0.135, 0.058)), cone((0, 0.13, 0.03), (0, 0.185, 0.012), 0.045, 4), *(M.strut((-0.056, y, 0.032), (0.056, y, 0.032), 0.062, sides=8) for y in (-0.08, 0.0, 0.08)))
    def truck(k):
        s = [box((-0.050, -0.085, 0.045), (0.050, 0.085, 0.060)), *(M.strut((-0.054, y, 0.030), (0.054, y, 0.030), 0.055, sides=8) for y in (-0.05, 0.05)), M.strut((0, 0.08, 0.045), (0, 0.135, 0.045), 0.012, sides=3)]
        s += [box((x, -0.085, 0.06), (x + 0.008, 0.085, 0.115)) for x in (-0.050, 0.042)] + [box((-0.05, y, 0.06), (0.05, y + 0.008, 0.115)) for y in (-0.085, 0.077)]
        if k % 3 == 0:
            s += [box((-0.032, -0.05, 0.06), (0.032, 0.03, 0.15)), M.strut((0, -0.055, 0.105), (0, 0.035, 0.105), 0.016, 0.098, up=(0, 0, 1), sides=4)]
        elif k % 3 == 1:
            s += [ball((x, y, 0.115), (0.028,) * 3, 1) for x, y in ((-0.018, -0.045), (0.02, 0.0), (-0.015, 0.045))]
        else:
            s += [ball((0, -0.01, 0.12), (0.032, 0.030, 0.042), 1), ball((0, 0.0, 0.178), (0.026,) * 3, 1), *(ball((e * 0.021, 0, 0.202), (0.010,) * 3, 0) for e in (-1, 1))]
        return M.join(*s)
    cars = lambda k: engine(k) if k == 0 else truck(k)
    r, train = 0.74, []
    for k in range(9):                                                                   # one engine and its trucks, close behind it
        a = -k * 0.262
        o, way = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        train.append(M.place(cars(k), np.column_stack([np.cross(way, (0, 0, 1.0)), way, (0, 0, 1.0)]), o * r + np.array([0, 0, -0.42])))
    track = [ring(r + e * 0.045, 0.010, -0.425, 56, 0.014) for e in (-1, 1)] + [M.strut(((r - 0.08) * math.cos(a), (r - 0.08) * math.sin(a), -0.438), ((r + 0.08) * math.cos(a), (r + 0.08) * math.sin(a), -0.438), 0.024, 0.012, up=(0, 0, 1), sides=4) for a in np.arange(36) * TAU / 36]
    tree = [lathe([(0.05, -0.48), (0.045, -0.30)], 8), lathe([(0.10, -0.56), (0.13, -0.44), (0.12, -0.44)], 10)]
    for z, w in ((-0.32, 0.40), (-0.12, 0.32), (0.08, 0.24), (0.27, 0.165)):
        n = 11
        t = np.arange(2 * n) * TAU / (2 * n)
        q = np.where(np.arange(2 * n) % 2, 0.72, 1.0) * w
        tree.append(outward(M.skin([np.column_stack([q * np.cos(t), q * np.sin(t), z - 0.05 * (q / w - 0.72) / 0.28]), np.column_stack([q * 0.97 * np.cos(t), q * 0.97 * np.sin(t), z + 0.02 - 0.05 * (q / w - 0.72) / 0.28]), np.column_stack([0.12 * w * np.cos(t), 0.12 * w * np.sin(t), 0 * t + z + 0.27])])))
        tree += [ball((w * 0.98 * math.cos(a), w * 0.98 * math.sin(a), z - 0.075), (0.028,) * 3, 1) for a in np.arange(5) * TAU / 5 + 3 * z]
    star = [cone((0, 0, 0.62), (0.085 * math.cos(a), 0, 0.62 + 0.085 * math.sin(a)), 0.026, 4) for a in np.arange(5) * TAU / 5 + TAU / 4]
    return still(*track, *tree, *star), [(None, (0.0, 1.0, 0.0), 17, M.place(M.join(*train), TO_Y))]


def broomsticks():
    """The new moon, and a busy night going round it."""
    def witch(k):
        s = [M.strut((0, -0.17, 0), (0, 0.24, 0.02), 0.014, sides=4), *(M.spike((0, -0.15, 0), (0.045 * math.cos(a), -0.33, 0.045 * math.sin(a)), 0.020, 4) for a in np.arange(6) * TAU / 6), M.strut((0, -0.185, 0), (0, -0.165, 0), 0.055, sides=6)]
        s += person(0.012, 0.055, "witch") + [blade((0, 0.03, 0.115), (0, -0.20, 0.075), 0.062, (0, 0, 0.035), (1, 0, 0), 0.012, 6), M.tube([(0.02, 0, 0.02), (0.034, 0.05, -0.03), (0.03, 0.02, -0.085), (0.03, 0.05, -0.095)], 0.018, sides=4)]
        cat = [ball((0, -0.105, 0.032), (0.022, 0.030, 0.026), 0), ball((0, -0.085, 0.066), (0.018,) * 3, 0), M.tube([(0, -0.13, 0.03), (0, -0.165, 0.065), (0, -0.155, 0.10)], 0.009, sides=3), *(cone((e * 0.010, -0.085, 0.078), (e * 0.014, -0.085, 0.099), 0.007, 3) for e in (-1, 1))]
        return M.join(*s, *(cat if k % 2 else []))
    def bat(k):
        s = [ball((0, 0, 0), (0.020, 0.036, 0.020), 0), *(cone((e * 0.010, 0.03, 0.012), (e * 0.015, 0.036, 0.045), 0.010, 3) for e in (-1, 1))]
        return M.join(*s, *(blade((e * 0.01, 0, 0), p, w, (0, 0.02, 0.02), (0, 1, 0), 0.007, 5) for e in (-1, 1) for p, w in (((e * 0.16, 0.0, 0.045), 0.040), ((e * 0.105, -0.055, 0.02), 0.030))))
    two, b = [witch(0), witch(1)], bat(0)
    t = np.linspace(-1.95, 1.95, 26)
    moon = M.tube([(-0.05 - 0.37 * math.cos(a) + 0.12, 0, 0.37 * math.sin(a)) for a in t], 0.24, 0.18, sides=9, up=(0, 1, 0), taper=lambda u: 0.02 + 0.98 * math.sin(math.pi * u) ** 0.8)
    stars = [q for x, z, h in ((0.24, 0.10, 0.07), (0.16, -0.14, 0.05), (0.34, -0.04, 0.045)) for q in (cone((x, 0, z), (x + h * math.cos(a), 0, z + h * math.sin(a)), h * 0.3, 4) for a in np.arange(5) * TAU / 5 + TAU / 4)]
    return still(moon, *stars), [troop(lambda k: two[k % 2], 6, 0.76, 0.0, 1.15, 17, lean(18, 10), hop=0.06, bank=0.15), troop(lambda k: two[k % 2], 4, 0.60, 0.0, 1.0, -22, lean(-46, 14), hop=0.05, bank=0.15), troop(lambda k: b, 10, 0.86, 0.0, 1.0, -28, lean(62, -12), hop=0.07)]


def sleigh():
    """One sleigh, eight reindeer and a village asleep underneath."""
    def deer(k):
        s = beast([(-0.150, 0.020, 0.024, 0.232), (-0.02, 0.046, 0.046, 0.222), (0.130, 0.026, 0.034, 0.240)], ([(0, 0.105, 0.245), (0, 0.160, 0.300), (0, 0.185, 0.350)], 0.050, lambda u: 1.25 - 0.55 * u), [(0.165, 0.018, 0.022, 0.366), (0.202, 0.023, 0.026, 0.356), (0.265, 0.013, 0.014, 0.332)], (0.095, -0.115, 0.205), 0.024, 0.115, 0.030)
        for e in (-1, 1):
            s += [M.tube([(e * 0.012, 0.175, 0.380), (e * 0.050, 0.150, 0.440), (e * 0.070, 0.165, 0.505), (e * 0.055, 0.200, 0.555)], 0.013, sides=3), *(M.spike((e * x, y, z), (e * (x + 0.01), y + 0.055, z + 0.035), 0.007, 3) for x, y, z in ((0.050, 0.150, 0.440), (0.069, 0.163, 0.495)))]
        return M.join(*s)
    one, parts, r = deer(0), [], 0.80
    seat = lambda a: (np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0]))
    for k in range(4):
        o, way = seat(-0.44 * k)
        for e in (-1, 1):
            parts.append(M.place(one * 0.78, np.column_stack([np.cross(way, (0, 0, 1.0)), way, (0, 0, 1.0)]), o * (r + 0.072 * e) + np.array([0, 0, 0.02 * k - 0.06])))
    o, way = seat(-0.44 * 3 - 0.62)
    sl = [body([(-0.17, 0.075, 0.075, 0.15), (-0.10, 0.092, 0.070, 0.125), (0.06, 0.090, 0.050, 0.105), (0.15, 0.060, 0.060, 0.135)], 9), ball((0, -0.12, 0.245), (0.085, 0.080, 0.095), 1), *(M.tube([(e * 0.075, -0.20, 0.0), (e * 0.075, 0.12, 0.0), (e * 0.075, 0.215, 0.04), (e * 0.075, 0.225, 0.11), (e * 0.075, 0.18, 0.125)], 0.018, sides=4) for e in (-1, 1)), *(M.strut((e * 0.075, y, 0.0), (e * 0.065, y, 0.10), 0.014, sides=3) for e in (-1, 1) for y in (-0.10, 0.08))]
    sl += [p + np.array([0, 0.03, 0.14]) for p in person(0, 0.015)] + [cone((0, 0.05, 0.30), (0, -0.015, 0.385), 0.030, 6), ball((0, -0.018, 0.388), (0.013,) * 3, 0)]
    parts.append(M.place(M.join(*sl), np.column_stack([np.cross(way, (0, 0, 1.0)), way, (0, 0, 1.0)]), o * r + np.array([0, 0, 0.02])))
    reins = [M.tube([seat(-t)[0] * (r + 0.05 * e) + np.array([0, 0, 0.13 + 0.05 * t]) for t in np.linspace(0.0, 1.80, 16)], 0.008, sides=3) for e in (-1, 1)]
    T = TO_Y @ lean(16, -8)
    ride = (None, tuple(T @ np.array([0, 0, 1.0])), 15, M.place(M.join(*parts, *reins), T))
    town = [lathe([(0.10, -0.66), (0.44, -0.47), (0.50, -0.42), (0.40, -0.40)], 18)]
    for a, q, w, h in ((0.2, 0.30, 0.060, 0.12), (1.3, 0.28, 0.070, 0.15), (2.3, 0.33, 0.055, 0.11), (3.3, 0.27, 0.066, 0.14), (4.4, 0.32, 0.060, 0.12), (5.4, 0.30, 0.068, 0.13)):
        at = np.array([q * math.cos(a), q * math.sin(a), -0.41])
        town += [M.join(box((-w, -w, 0), (w, w, h)), pyramid(w * 1.25, h - 0.01, h + 0.10), box((w * 0.35, -0.014, h + 0.02), (w * 0.35 + 0.028, 0.014, h + 0.12)), *(box((e * w - 0.005, -0.016, h * 0.35), (e * w + 0.005, 0.016, h * 0.65)) for e in (-1, 1))) + at]
    town += [box((-0.055, -0.10, -0.41), (0.055, 0.06, -0.20)), box((-0.042, 0.05, -0.41), (0.042, 0.13, -0.10)), M.place(pyramid(0.055, 0, 0.24), None, (0, 0.09, -0.11))]
    return still(*town), [ride]


def vultures():
    """One cactus, one old skull and a number of vultures who have seen it."""
    def vulture(k):
        s = [body([(-0.13, 0.010, 0.010, 0.0), (-0.06, 0.036, 0.032, 0.0), (0.03, 0.040, 0.036, 0.0), (0.09, 0.018, 0.018, 0.004)], 7), M.tube([(0, 0.085, 0.004), (0, 0.125, -0.010), (0, 0.150, -0.032)], 0.022, sides=5), ball((0, 0.158, -0.038), (0.019, 0.022, 0.018), 0), cone((0, 0.168, -0.040), (0, 0.204, -0.066), 0.010, 4)]
        for e in (-1, 1):
            s.append(blade((e * 0.02, 0.03, 0.02), (e * 0.24, 0.015, 0.075), 0.068, (0, 0.01, 0.02), (0, 1, 0), 0.012, 6, shape=lambda t: 0.75 + 0.35 * math.sin(math.pi * t)))
            s += [blade((e * 0.225, 0.015 + 0.030 * j, 0.070), (e * (0.345 - 0.012 * abs(j)), 0.0 + 0.055 * j, 0.115), 0.013, (0, 0, 0.012), (0, 1, 0), 0.006, 4) for j in (-1.4, -0.5, 0.5, 1.3)]
        return M.join(*s, *(blade((0, -0.11, 0), (x, -0.215, 0.0), 0.022, (0, 0, 0.004), (1, 0, 0), 0.007, 4) for x in (-0.045, 0, 0.045)))
    one = vulture(0)
    def ribbed(p, w):
        return M.tube(p, w, sides=10, taper=lambda t: (1 - 0.12 * math.cos(10 * t)) * (1.0 if t < 0.86 else math.sqrt(max(1 - ((t - 0.86) / 0.15) ** 2, 0.02))))
    cactus = [ribbed([(0, 0, z) for z in np.linspace(-0.55, 0.36, 12)], 0.17), ribbed([(0.02, 0, -0.18), (0.18, 0, -0.17), (0.235, 0, -0.10), (0.24, 0, 0.02), (0.24, 0, 0.14)], 0.105), ribbed([(-0.02, 0, -0.05), (-0.16, 0, -0.04), (-0.21, 0, 0.03), (-0.215, 0, 0.13), (-0.215, 0, 0.24)], 0.10)]
    cactus += [M.spike((0.085 * math.cos(a), 0.085 * math.sin(a), z), (0.135 * math.cos(a), 0.135 * math.sin(a), z + 0.012), 0.007, 3) for j, z in enumerate(np.linspace(-0.45, 0.28, 9)) for a in np.arange(6) * TAU / 6 + 0.5 * (j % 2)]
    sand = [lathe([(0.05, -0.70), (0.34, -0.60), (0.42, -0.555), (0.30, -0.535)], 16)]
    skull = [body([(-0.06, 0.045, 0.030, 0.035), (0.0, 0.055, 0.036, 0.040), (0.06, 0.028, 0.022, 0.028), (0.12, 0.020, 0.014, 0.018)], 7) + np.array([0.26, -0.14, -0.55]), *(M.tube([(0.26 + e * 0.04, -0.16, -0.50), (0.26 + e * 0.11, -0.16, -0.49), (0.26 + e * 0.14, -0.15, -0.42)], 0.022, sides=4, taper=lambda t: 1 - 0.8 * t) for e in (-1, 1))]
    return still(*cactus, *sand, *skull), [troop(lambda k: one, 5, 0.66, 0.30, 0.95, 12, lean(9, 4), bank=0.35, hop=0.04), troop(lambda k: one, 4, 0.44, 0.58, 0.85, 16, lean(-6, 8), bank=0.42, hop=0.03), troop(lambda k: one, 5, 0.80, -0.06, 0.95, -10, lean(-8, 6), bank=0.3, hop=0.05)]


def biplanes():
    """An airship, and the little aeroplanes that have come out to look."""
    def plane(k):
        s = [body([(-0.20, 0.008, 0.012, 0.010), (-0.05, 0.026, 0.030, 0.0), (0.06, 0.034, 0.038, 0.0), (0.115, 0.030, 0.034, 0.0)], 8), cone((0, 0.115, 0), (0, 0.150, 0), 0.012, 5)]
        s += [M.strut((-0.21, 0.045, z), (0.21, 0.045, z), 0.078, 0.010, up=(0, 0, 1), sides=4) for z in (-0.035, 0.075)] + [M.strut((x, y, -0.035), (x, y, 0.075), 0.008, sides=3) for x in (-0.17, -0.06, 0.06, 0.17) for y in (0.02, 0.07)]
        s += [M.strut((-0.085, -0.185, 0.015), (0.085, -0.185, 0.015), 0.045, 0.008, up=(0, 0, 1), sides=4), blade((0, -0.18, 0.01), (0, -0.215, 0.085), 0.026, (0, 0, 0), (0, 1, 0), 0.008, 4), M.strut((-0.085, 0.135, 0), (0.085, 0.135, 0), 0.018, 0.006, up=(0, 1, 0), sides=4)]
        s += [M.strut((e * 0.052, 0.06, -0.088), (e * 0.066, 0.06, -0.088), 0.046, sides=8) for e in (-1, 1)] + [M.strut((e * 0.02, 0.06, -0.03), (e * 0.055, 0.06, -0.088), 0.008, sides=3) for e in (-1, 1)]
        return M.join(*s, ball((0, -0.035, 0.050), (0.020,) * 3, 0), M.tube([(0, -0.045, 0.045), (0.01, -0.10, 0.060), (-0.01, -0.15, 0.050)], 0.012, 0.005, sides=3))
    one = plane(0)
    n, t = 12, np.arange(12) * TAU / 12
    rows = [(y, 0.190 * math.sqrt(max(1 - abs(y / 0.50) ** 2.3, 0.002))) for y in np.linspace(-0.50, 0.50, 11)]
    ship = [outward(M.skin([np.column_stack([r * np.cos(t), 0 * t + y, r * np.sin(t)]) for y, r in rows]))] + [M.tube([(r * 1.02 * math.cos(a), y, r * 1.02 * math.sin(a)) for y, r in rows], 0.010, sides=3) for a in t]
    ship += [blade((0.10 * math.cos(a), -0.36, 0.10 * math.sin(a)), (0.25 * math.cos(a), -0.52, 0.25 * math.sin(a)), 0.085, (0, 0, 0), (0, 1, 0), 0.014, 5, shape=lambda u: 0.75 + 0.25 * u) for a in np.arange(4) * TAU / 4 + TAU / 8]
    ship += [body([(-0.14, 0.026, 0.022, -0.235), (-0.08, 0.040, 0.032, -0.235), (0.10, 0.040, 0.032, -0.235), (0.16, 0.022, 0.020, -0.230)], 7), *(M.strut((e * 0.03, y, -0.215), (e * 0.05, y, -0.17), 0.009, sides=3) for e in (-1, 1) for y in (-0.08, 0.10))]
    return still(*ship), [troop(lambda k: one, 5, 0.76, 0.0, 1.0, 20, lean(14, 6), bank=0.45, hop=0.05), troop(lambda k: one, 4, 0.62, 0.0, 0.95, -25, lean(-52, 10), bank=0.45, hop=0.04), troop(lambda k: one, 3, 0.72, 0.0, 0.95, 23, lean(66, 30), bank=0.4)]


def butterflybush():
    """A bush in flower, and everybody who has come to it."""
    def fly(k):
        lift = 0.55 + 0.45 * math.sin(1.7 * k)
        s = [body([(-0.075, 0.004, 0.004, 0.0), (-0.02, 0.010, 0.010, 0.0), (0.035, 0.012, 0.012, 0.0), (0.055, 0.005, 0.005, 0.0)], 5)]
        for e in (-1, 1):
            s += [blade((e * 0.008, 0.02, 0.005), (e * 0.135, 0.095, 0.13 * lift), 0.062, (0, 0.015, 0), (0, 1, 0), 0.007, 6, shape=lambda t: 0.25 + 0.85 * math.sin(math.pi * min(1, 0.15 + 0.62 * t))), blade((e * 0.008, -0.01, 0.005), (e * 0.095, -0.105, 0.10 * lift), 0.050, (e * 0.02, 0, 0), (1, 0.4, 0), 0.007, 6),
                  M.tube([(e * 0.004, 0.052, 0.004), (e * 0.020, 0.085, 0.018), (e * 0.034, 0.108, 0.018)], 0.005, sides=3)]
        return M.join(*s)
    four = [fly(k) for k in range(4)]
    rng, bush = np.random.default_rng(77), []
    for i, d in enumerate(M.relaxed(15, 77, rounds=40, jitter=0.1)):
        d = d / np.linalg.norm(d)
        side = np.cross(d, (0.3, 0.8, 0.5)); side /= np.linalg.norm(side)
        q = d * 0.45 + 0.05 * side
        bush.append(M.tube([d * 0.03, d * 0.18 + 0.03 * side, d * 0.32 + 0.05 * side, q], 0.022, sides=4, taper=lambda t: 1.2 - 0.6 * t))
        up2 = np.cross(d, side)
        for j in range(6):                                                                # a spire of small flowers
            c, w = d * (0.30 + 0.045 * j) + 0.05 * side, 0.052 * (1 - 0.13 * j)
            bush += [ball(c + w * (math.cos(a) * side + math.sin(a) * up2), (0.024 - 0.002 * j,) * 3, 0) for a in np.arange(4) * TAU / 4 + 0.7 * j]
        bush += [blade(d * 0.12, d * 0.24 + e * 0.13 * up2, 0.032, d * 0.02, side, 0.008, 5) for e in (-1, 1)]
    return still(*bush), [troop(lambda k: four[k % 4], 7, 0.80, 0.0, 1.2, 13, lean(20, 6), hop=0.08), troop(lambda k: four[(k + 1) % 4], 6, 0.70, 0.0, 1.2, -17, lean(-44, 16), hop=0.07), troop(lambda k: four[(k + 2) % 4], 5, 0.84, 0.0, 1.1, 21, lean(74, -14), hop=0.06)]


def swifts():
    """A church tower on a summer evening, and the swifts screaming round it."""
    def swift(k):
        s = [body([(-0.10, 0.010, 0.008, 0.0), (0.0, 0.024, 0.022, 0.0), (0.065, 0.020, 0.018, 0.0), (0.095, 0.004, 0.004, 0.0)], 6)]
        s += [M.tube([(e * 0.012, 0.03, 0.006), (e * 0.085, 0.045, 0.022), (e * 0.165, 0.005, 0.030), (e * 0.225, -0.075, 0.020)], 0.052, 0.009, up=(0, 0, 1), sides=4, taper=lambda t: 1.1 - 1.02 * t) for e in (-1, 1)]
        return M.join(*s, *(blade((e * 0.006, -0.09, 0), (e * 0.034, -0.175, 0), 0.012, (0, 0, 0), (1, 0, 0), 0.006, 4) for e in (-1, 1)))
    one = swift(0)
    tower = [box((-0.13, -0.13, -0.62), (0.13, 0.13, 0.12)), box((-0.15, -0.15, -0.30), (0.15, 0.15, -0.27)), box((-0.15, -0.15, 0.10), (0.15, 0.15, 0.135)), box((-0.17, -0.17, -0.68), (0.17, 0.17, -0.62))]
    tower += [outward(M.skin([np.array([(0.115 * (0.012 if z > 0.5 else 1) * math.cos(a), 0.115 * (0.012 if z > 0.5 else 1) * math.sin(a), z) for a in np.arange(8) * TAU / 8 + TAU / 16]) for z in (0.13, 0.64)])), ring(0.030, 0.012, 0.70, 8), M.strut((0, 0, 0.62), (0, 0, 0.80), 0.010, sides=4), M.strut((-0.05, 0, 0.77), (0.06, 0, 0.77), 0.010, 0.03, up=(0, 0, 1), sides=4)]
    for a in np.arange(4) * TAU / 4:
        R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
        side = [cone((0.125, 0.125, 0.12), (0.125, 0.125, 0.26), 0.026, 4), M.tube([(0.065, -0.133, -0.20), (0.065, -0.133, -0.06), (0.0, -0.133, 0.02), (-0.065, -0.133, -0.06), (-0.065, -0.133, -0.20)], 0.018, sides=4)] + [M.strut((-0.06, -0.133, z), (0.06, -0.133, z), 0.022, 0.012, sides=4) for z in (-0.18, -0.14, -0.10, -0.06)]
        side += [M.place(ring(0.062, 0.014, 0, 16), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0, -0.136, -0.40)), M.strut((0, -0.140, -0.40), (0, -0.140, -0.35), 0.010, sides=3), M.strut((0, -0.140, -0.40), (0.032, -0.140, -0.42), 0.010, sides=3)]
        tower.append(M.place(M.join(*side), R))
    return still(*tower), [troop(lambda k: one, 9, 0.70, 0.20, 1.05, 32, lean(12, 6), bank=0.6, hop=0.08), troop(lambda k: one, 7, 0.52, 0.34, 1.0, -38, lean(-16, 8), bank=0.65, hop=0.06), troop(lambda k: one, 8, 0.82, -0.10, 1.05, 27, lean(-10, -12), bank=0.5, hop=0.09)]


def hareandtortoise():
    """The race: hares going round twice while the tortoises go round once."""
    def hare(k):
        s = [body([(-0.13, 0.018, 0.018, 0.115), (-0.08, 0.044, 0.050, 0.120), (0.02, 0.036, 0.038, 0.125), (0.10, 0.026, 0.028, 0.140)], 8), body([(0.095, 0.020, 0.024, 0.180), (0.130, 0.027, 0.028, 0.180), (0.185, 0.010, 0.010, 0.165)], 7), ball((0, -0.138, 0.135), (0.020,) * 3, 0)]
        for e in (-1, 1):
            s += [blade((e * 0.012, 0.118, 0.200), (e * 0.030, 0.010, 0.275), 0.017, (0, 0.012, 0.025), (1, 0, 0), 0.009, 5), M.tube([(e * 0.030, -0.08, 0.105), (e * 0.036, -0.03, 0.055), (e * 0.034, -0.13, 0.030), (e * 0.034, -0.205, 0.040)], 0.026, sides=4), M.tube([(e * 0.020, 0.09, 0.125), (e * 0.022, 0.15, 0.075), (e * 0.020, 0.215, 0.070)], 0.018, sides=4)]
        return M.join(*s)
    def tortoise(k):
        shell = [(0.145, 0.045), (0.150, 0.062), (0.122, 0.110), (0.075, 0.142), (0.015, 0.152)]
        s = [lathe(shell, 12) * np.array([0.82, 1.0, 1.0]), M.tube([(0, 0.12, 0.070), (0, 0.165, 0.090), (0, 0.190, 0.100)], 0.040, sides=5), ball((0, 0.205, 0.106), (0.028, 0.034, 0.026), 1), cone((0, -0.14, 0.05), (0, -0.185, 0.040), 0.014, 4)]
        s += [ring(r, 0.008, z, 12) * np.array([0.82, 1.0, 1.0]) for r, z in ((0.120, 0.114), (0.072, 0.146))] + [M.strut((e * 0.085, y, 0.055), (e * 0.108, y * 1.15, 0.0), 0.046, sides=6) for e in (-1, 1) for y in (-0.08, 0.085)]
        return M.join(*s, *(M.tube([(0.83 * r * math.cos(a), r * math.sin(a), z + 0.004) for r, z in shell[1:4]], 0.008, sides=3) for a in np.arange(6) * TAU / 6))
    h, o = hare(0), tortoise(0)
    lanes = [ring(r, 0.012, -0.20, 48) for r in (0.44, 0.66, 0.93)]
    sign = [lathe([(0.16, -0.30), (0.12, -0.20), (0.02, -0.18)], 9), M.strut((0, 0, -0.22), (0, 0, 0.40), 0.028, sides=6), ball((0, 0, 0.42), (0.03,) * 3, 0)]
    for z, a, l in ((0.30, 0.4, 0.26), (0.19, 2.6, 0.22), (0.08, 4.6, 0.24)):
        c, q = math.cos(a), math.sin(a)
        sign += [M.strut((-0.05 * c, -0.05 * q, z), (l * c, l * q, z), 0.012, 0.075, up=(0, 0, 1), sides=4), cone((l * c, l * q, z), ((l + 0.06) * c, (l + 0.06) * q, z), 0.045, 4)]
    finish = [M.strut((r, 0, -0.20), (r, 0, 0.22), 0.020, sides=5) for r in (0.42, 0.95)] + [M.tube([(r, 0, 0.20 - 0.02 * math.sin(math.pi * (r - 0.42) / 0.53)) for r in np.linspace(0.42, 0.95, 7)], 0.075, 0.008, up=(0, 0, 1), sides=4)]
    return still(*lanes, *sign, *finish), [troop(lambda k: h, 5, 0.79, -0.20, 1.35, 30, hop=0.02), troop(lambda k: o, 5, 0.55, -0.20, 1.25, 5)]


WORKING_PROCESSIONS = {name: within(make) for name, make in {
    "Derby": derby, "Velodrome": velodrome, "Skaters": skaters, "Maypole": maypole, "Hive": hive, "Sharks": sharks, "Koipond": koipond, "Sushibelt": sushibelt, "Toytrain": toytrain,
    "Broomsticks": broomsticks, "Sleigh": sleigh, "Vultures": vultures, "Biplanes": biplanes, "Butterflybush": butterflybush, "Swifts": swifts, "Hareandtortoise": hareandtortoise}.items()}
