"""TWELVE MORE NUCLEI made as those in occasions.py are, drawn for cells whose middle can be seen: a skeleton in a museum, something hatching, a book that stands up, a cage with
the door open, a jeep, a greenhouse, an anatomy lesson, a coil throwing sparks, a hat with a rabbit in it, an ark, a lobster pot and a boiled egg."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import UP, walker
from .gatherings import beast, cone
from .household import ball, butterfly
from .pastimes import yaw
from .places import lathe, ring
from .processions import horse, lean, person, still, troop, within
from .roundabouts import ears, legs
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def giraffe():
    return M.join(*beast([(-0.11, 0.020, 0.024, 0.262), (-0.07, 0.044, 0.046, 0.255), (0.02, 0.050, 0.050, 0.270), (0.09, 0.044, 0.050, 0.292), (0.12, 0.022, 0.028, 0.310)], ([(0, 0.09, 0.300), (0, 0.145, 0.420), (0, 0.175, 0.545)], 0.044, lambda u: 1.25 - 0.55 * u),
                         [(0.155, 0.014, 0.018, 0.560), (0.185, 0.020, 0.022, 0.555), (0.245, 0.010, 0.012, 0.532)], (0.080, -0.075, 0.240), 0.024, 0.045, 0.028), *(M.strut((e * 0.012, 0.165, 0.570), (e * 0.014, 0.160, 0.605), 0.008, sides=3) for e in (-1, 1)), M.tube([(0, -0.10, 0.275), (0, -0.135, 0.190)], 0.009, sides=3))


def elephant():
    return M.join(body([(-0.16, 0.045, 0.050, 0.200), (-0.10, 0.092, 0.092, 0.200), (0.02, 0.098, 0.096, 0.200), (0.10, 0.070, 0.074, 0.220)], 9), ball((0, 0.150, 0.262), (0.062, 0.064, 0.070), 1), M.tube([(0, 0.20, 0.255), (0, 0.240, 0.190), (0, 0.245, 0.100), (0, 0.275, 0.060)], 0.040, sides=6, taper=lambda t: 1.15 - 0.6 * t),
                  *(M.place(outward(M.slab(np.array([(0, 0.05), (e * 0.08, 0.08), (e * 0.105, 0.01), (e * 0.06, -0.085), (0, -0.04)])[::e], 0.013)), None, (e * 0.048, 0.125, 0.272)) for e in (-1, 1)), *(M.tube([(e * 0.055, y, 0.16), (e * 0.055, y + 0.02 * e * q, 0.005)], 0.056, sides=6) for e in (-1, 1) for y, q in ((-0.09, 1), (0.065, -1))), *(M.tube([(e * 0.032, 0.195, 0.232), (e * 0.038, 0.250, 0.215)], 0.013, sides=4) for e in (-1, 1)))


def lizard(size=1.0):
    """A small two-legged one, y forward, tail out behind."""
    return M.join(body([(-0.34, 0.004, 0.004, 0.215), (-0.20, 0.018, 0.020, 0.195), (-0.07, 0.044, 0.052, 0.190), (0.03, 0.040, 0.046, 0.210), (0.09, 0.022, 0.028, 0.245)], 7), M.tube([(0, 0.07, 0.235), (0, 0.115, 0.285), (0, 0.120, 0.330)], 0.042, sides=6, taper=lambda t: 1.15 - 0.4 * t), body([(0.085, 0.022, 0.024, 0.345), (0.125, 0.030, 0.034, 0.348), (0.185, 0.021, 0.020, 0.335), (0.215, 0.012, 0.012, 0.330)], 7),
                  *(M.join(M.tube([(e * 0.036, -0.02, 0.18), (e * 0.044, 0.035 + 0.03 * e, 0.115), (e * 0.044, -0.02 + 0.05 * e, 0.055), (e * 0.044, 0.02 + 0.06 * e, 0.008)], 0.034, sides=5, taper=lambda t: 1.35 - 0.8 * t), M.strut((e * 0.044, 0.02 + 0.06 * e, 0.006), (e * 0.044, 0.075 + 0.06 * e, 0.006), 0.024, 0.010, sides=4), M.tube([(e * 0.034, 0.065, 0.215), (e * 0.040, 0.095, 0.180), (e * 0.034, 0.120, 0.190)], 0.011, sides=3)) for e in (-1, 1))) * size


def dinohall():
    """Do not touch. Everybody is standing where they would be stood on."""
    z = -0.52
    s = [box((-0.24, -0.86, z), (0.24, 0.80, z + 0.055))]
    back = [(0, -0.92, z + 0.30), (0, -0.70, z + 0.34), (0, -0.45, z + 0.50), (0, -0.20, z + 0.66), (0, 0.08, z + 0.68), (0, 0.28, z + 0.66), (0, 0.48, z + 0.80), (0, 0.64, z + 0.99), (0, 0.80, z + 1.05)]
    q = np.linspace(0, 1, len(back)); t = np.linspace(0, 1, 46)
    spine = np.column_stack([np.interp(t, q, [p[i] for p in back]) for i in range(3)])
    for k, p in enumerate(spine[:-1]):
        d = spine[k + 1] - p
        thick = 0.017 + 0.030 * math.exp(-((t[k] - 0.45) / 0.22) ** 2)
        s += [M.strut(p + 0.12 * d, p + 0.88 * d, 1.6 * thick, sides=5)] + ([M.strut(p + d / 2, p + d / 2 + np.array([0, -0.02, 0.030 + 1.3 * thick]), 0.013, sides=3)] if k < 38 else [])
    for y in np.linspace(-0.14, 0.24, 9):
        h = np.interp(y, [p[1] for p in back], [p[2] for p in back]); w = 0.165 * math.cos(2.9 * (y - 0.04))
        s += [M.tube([(e * 0.012, y, h), (e * w, y - 0.01, h - 0.07), (e * 1.05 * w, y - 0.03, h - 0.20), (e * 0.45 * w, y - 0.04, h - 0.31)], 0.015, sides=4) for e in (-1, 1)]
    for y, h in ((-0.20, 0.64), (0.27, 0.62)):
        s += [M.join(M.tube([(e * 0.02, y, z + h), (e * 0.115, y, z + h - 0.03)], 0.050, sides=5), M.tube([(e * 0.115, y, z + h - 0.03), (e * 0.130, y + 0.03 * e, z + 0.32)], 0.036, sides=5, taper=lambda u: 1.3 - 1.0 * u * (1 - u) * 2), *(M.strut((e * 0.130 + dx, y + 0.03 * e, z + 0.31), (e * 0.130 + dx, y, z + 0.10), 0.016, sides=4) for dx in (-0.014, 0.014)), *(M.strut((e * 0.130, y, z + 0.09), (e * 0.130 + dx, y + 0.07, z + 0.060), 0.016, sides=3) for dx in (-0.03, 0, 0.03))) for e in (-1, 1)]
    j = np.array([0, 0.80, z + 1.05])
    s += [M.place(M.join(body([(-0.03, 0.036, 0.040, 0.02), (0.05, 0.044, 0.040, 0.02), (0.15, 0.030, 0.022, 0.0)], 7), box((-0.030, 0.0, -0.052), (0.030, 0.145, -0.040)), *(M.strut((e * 0.022, y, -0.012), (e * 0.022, y, -0.034), 0.008, sides=3) for e in (-1, 1) for y in (0.08, 0.10, 0.12, 0.14))), lean(-14, 0), j)]
    s += [M.strut((0, y, z + 0.05), (0, y, z + h), 0.012, sides=4) for y, h in ((-0.62, 0.36), (0.05, 0.66), (0.60, 0.93))]
    s += [M.strut((e * 0.33, y, z), (e * 0.33, y, z + 0.12), 0.012, sides=4) for e in (-1, 1) for y in np.linspace(-0.62, 0.62, 6)] + [M.tube([(e * 0.33, y, z + 0.115 - 0.030 * math.sin(math.pi * u)) for u, y in zip(np.linspace(0, 5, 26) % 1.0001, np.linspace(-0.62, 0.62, 26))], 0.008, sides=3) for e in (-1, 1)]
    s += [ring(0.99, 0.012, z, 60)]
    def visitor(k):
        w = walker("cap" if k % 2 else None, 1.15)
        if k % 4 == 1: return M.join(w, M.join(*person(0.0, 0.0), *(M.tube([(e * 0.02, 0, 0), (e * 0.045, 0.045, -0.02), (e * 0.045, 0.05, -0.07)], 0.018, sides=4) for e in (-1, 1))) * 0.75 + np.array([0, 0.0, 0.268]))
        return walker(None, 0.8) if k % 4 == 2 else w
    return still(*s), [troop(visitor, 17, 0.88, z, 1.0, 6)]


def eggtooth():
    """Everybody has come back for this one."""
    z = -0.56; rng = np.random.default_rng(57)
    egg = lambda a, h: (0.33 * (1 - 0.16 * h) * math.sqrt(max(0, 1 - h * h)) * math.cos(a), 0.33 * (1 - 0.16 * h) * math.sqrt(max(0, 1 - h * h)) * math.sin(a), z + 0.46 + 0.42 * h)
    n = 26; jag = [0.10 + 0.115 * (k % 2) + 0.05 * math.sin(3 * k) for k in range(n)]
    rows = [np.array([egg(TAU * k / n, -0.985 + (jag[k] + 0.985) * u) for k in range(n)]) for u in (0, 0.10, 0.28, 0.50, 0.75, 1.0)]
    mid = np.array([0, 0, z + 0.46])
    s = [outward(M.skin(rows + [mid + 0.93 * (rows[-1] - mid), mid + 0.90 * (rows[2] - mid)]))]
    cap = [np.array([egg(TAU * k / n, jag[k] + (0.985 - jag[k]) * u) for k in range(n)]) for u in (0, 0.35, 0.7, 1.0)]
    s += [M.place(outward(M.skin([mid + 0.93 * (cap[0] - mid)] + cap)) - np.array([0, 0, z + 0.86]), lean(-9, 13), (0.02, 0.015, z + 1.17))]
    b = np.array([0, 0, z])
    s += [M.tube([b + p for p in ((0, 0.0, 0.40), (0, -0.02, 0.62), (0, 0.02, 0.82), (0, 0.04, 0.93))], 0.21, sides=9, taper=lambda t: 1.1 - 0.35 * t), ball(b + (0, 0.05, 0.98), (0.135, 0.145, 0.125), 2), body([(0.12, 0.095, 0.060, z + 0.965), (0.24, 0.080, 0.046, z + 0.950), (0.31, 0.050, 0.030, z + 0.945)], 8), *(ball(b + (e * 0.098, 0.12, 1.035), (0.036,) * 3, 1) for e in (-1, 1)), cone(b + (0, 0.29, 0.970), b + (0, 0.32, 1.02), 0.016, 4)]
    s += [M.join(M.tube([b + (e * 0.10, 0.05, 0.72), b + (e * 0.19, 0.16, 0.66), b + (e * 0.22, 0.27, 0.70)], 0.050, sides=5), *(cone(b + (e * 0.22 + d, 0.265, 0.70), b + (e * 0.22 + d, 0.315, 0.665), 0.012, 3) for d in (-0.018, 0, 0.018))) for e in (-1, 1)]
    for k in range(46):
        a, r = k * 2.39996, rng.uniform(0.34, 0.56)
        s.append(M.strut(on(r, a, z + 0.13 * (0.60 - abs(r - 0.45) * 4) + 0.02), on(r + rng.uniform(-0.08, 0.08), a + rng.uniform(0.45, 0.75), z + 0.13 * rng.uniform(0.2, 0.9) + 0.02), 0.020, sides=4))
    s += [M.place(ball((0, 0, 0), (0.092, 0.092, 0.118), 1), lean(20 * math.sin(k), 20 * math.cos(k)), on(0.42, a, z + 0.13)) for k, a in enumerate((0.5, 1.15, 2.5, 3.4, 4.3, 5.5))]
    s += [ring(0.99, 0.012, z, 60)]
    small = lizard()
    return still(*s), [troop(lambda k: small * (1.25 if k % 3 else 0.8), 11, 0.82, z, 1.0, 13)]


def storybook():
    """Once upon a time, and all of them at once."""
    z = -0.50; s = []
    for e in (-1, 1):
        prof = [(0.0, 0.055), (0.10, 0.105), (0.26, 0.105), (0.44, 0.075), (0.58, 0.060)]
        leaf = [(e * x, h) for x, h in prof] + [(e * x, 0.012 - 0.05 * x * (0.58 - x)) for x, _ in prof[::-1]]
        s += [outward(M.skin([np.array([(x, y, z + h) for x, h in leaf]) for y in (-0.40, 0.40)])), box((min(0, e * 0.62), -0.43, z - 0.004), (max(0, e * 0.62), 0.43, z + 0.012))]
        s += [box((min(e * 0.15, e * 0.52), y, z + 0.105), (max(e * 0.15, e * 0.52), y + 0.014, z + 0.112)) - np.array([0, 0, 0.012]) for y in np.linspace(-0.34, -0.10, 5)]
    f = z + 0.09
    s += [box((-0.20, 0.06, f), (0.20, 0.10, f + 0.30)), box((-0.055, 0.045, f), (0.055, 0.065, f + 0.13))] + [box((x - 0.022, 0.06, f + 0.30), (x + 0.022, 0.10, f + 0.345)) for x in (-0.15, -0.075, 0, 0.075, 0.15)]
    for x, y, h, r in ((-0.24, 0.08, 0.46, 0.075), (0.24, 0.08, 0.46, 0.075), (0.0, 0.21, 0.78, 0.095), (-0.13, 0.22, 0.60, 0.060), (0.14, 0.22, 0.64, 0.060)):
        c = np.array([x, y, f])
        s += [lathe([(r, 0), (r, h), (1.18 * r, h + 0.01), (1.18 * r, h + 0.05)], 10) + c, lathe([(1.25 * r, h + 0.05), (0.01, h + 0.05 + 3.1 * r)], 10) + c, M.strut(c + (0, 0, h + 3.0 * r), c + (0, 0, h + 0.08 + 3.4 * r), 0.007, sides=3), box(c + (0, -0.003, h + 0.03 + 3.4 * r), c + (0.055, 0.003, h + 0.07 + 3.4 * r)), box(c + (-0.018, -1.06 * r, h - 0.12), c + (0.018, -0.9 * r, h - 0.05))]
    stalk = [np.array([0.44 + 0.045 * math.cos(9 * q), -0.02 + 0.045 * math.sin(9 * q), f - 0.02 + 1.12 * q]) for q in np.linspace(0, 1, 26)]
    s += [M.tube(stalk, 0.034, sides=5, taper=lambda t: 1.3 - 0.7 * t)] + [blade(stalk[i], stalk[i] + np.array([0.13 * math.cos(2.4 * i), 0.13 * math.sin(2.4 * i), 0.05]), 0.045, (0, 0, 0.03), (-math.sin(2.4 * i), math.cos(2.4 * i), 0), 0.010, 5) for i in range(3, 25, 2)]
    s += [M.join(M.strut((x, y, f - 0.02), (x, y, f + 0.09), 0.022, sides=5), cone((x, y, f + 0.07), (x, y, f + 0.30), 0.075, 7), cone((x, y, f + 0.17), (x, y, f + 0.38), 0.055, 7)) for x, y in ((-0.44, 0.10), (-0.50, -0.06), (-0.40, 0.27), (-0.36, -0.08))]
    s += [ring(0.98, 0.012, z, 60)]
    goat = M.join(body([(-0.085, 0.022, 0.026, 0.115), (0, 0.036, 0.038, 0.112), (0.075, 0.024, 0.030, 0.125)], 8), M.tube([(0, 0.065, 0.13), (0, 0.105, 0.185)], 0.032, sides=5), body([(0.090, 0.016, 0.018, 0.200), (0.120, 0.018, 0.020, 0.196), (0.165, 0.010, 0.011, 0.180)], 6), cone((0, 0.150, 0.172), (0, 0.140, 0.130), 0.010, 4), *(M.tube([(e * 0.010, 0.100, 0.212), (e * 0.016, 0.080, 0.245), (e * 0.022, 0.050, 0.245)], 0.009, sides=3) for e in (-1, 1)), *legs(((0.055, -0.060), 0.020), 0.105, 0.004, 0.018, 0.025))
    wolf = M.join(body([(-0.11, 0.020, 0.024, 0.150), (-0.03, 0.036, 0.040, 0.145), (0.08, 0.034, 0.044, 0.150), (0.12, 0.022, 0.026, 0.170)], 8), body([(0.105, 0.026, 0.028, 0.195), (0.145, 0.030, 0.030, 0.196), (0.175, 0.014, 0.014, 0.186), (0.225, 0.009, 0.010, 0.180)], 7), *ears(0.130, 0.215, 0.016, 0.040, 0.010, 3), *legs(((0.075, -0.080), 0.022), 0.14, 0.004, 0.020, 0.035), M.tube([(0, -0.11, 0.155), (0, -0.17, 0.140), (0, -0.23, 0.095)], 0.026, sides=5))
    hood = M.join(walker(None, 1.0), cone((0, 0.0, 0.05), (0, 0.022, 0.225), 0.062, 7), ball((0, 0.010, 0.250), (0.042, 0.040, 0.044), 1), M.tube([(0.065, 0.05, 0.10), (0.065, 0.07, 0.145), (0.065, 0.09, 0.10)], 0.008, sides=3), box((0.040, 0.045, 0.065), (0.090, 0.095, 0.100)))
    pig = M.join(body([(-0.085, 0.030, 0.032, 0.090), (0, 0.048, 0.048, 0.092), (0.065, 0.036, 0.038, 0.098), (0.095, 0.020, 0.020, 0.095), (0.115, 0.018, 0.018, 0.093)], 8), *ears(0.060, 0.128, 0.016, 0.030, 0.012, 3), *legs(((0.045, -0.055), 0.026), 0.06, 0.004, 0.018, 0.02), M.tube([(0, -0.08, 0.10), (0.014, -0.10, 0.115), (-0.006, -0.11, 0.10)], 0.007, sides=3))
    puss = M.join(walker(None, 1.1), *ears(0.012, 0.272, 0.016, 0.034, 0.016, 3), M.tube([(0, -0.02, 0.12), (0, -0.09, 0.10), (0, -0.12, 0.17)], 0.014, sides=4), *(M.strut((e * 0.022, e * 0.05, 0.0), (e * 0.022, e * 0.02, 0.07), 0.046, sides=6) for e in (-1, 1)))
    cast = (hood, wolf, goat * 0.8, goat * 1.0, goat * 1.25, walker("witch", 1.25), pig, pig, pig, wolf, puss, M.join(walker("cap", 1.0), M.strut((0.05, 0.06, 0.0), (0.05, 0.06, 0.26), 0.010, sides=3)))
    return still(*s), [troop(lambda k: cast[k % len(cast)] * 1.1, len(cast), 0.84, z, 1.0, 10)]


def perched(up=0.0):
    """A small bird, y forward."""
    return M.join(body([(-0.13, 0.014, 0.006, 0.0), (-0.06, 0.020, 0.016, 0.010), (0.0, 0.040, 0.040, 0.030), (0.05, 0.028, 0.030, 0.052)], 7), ball((0, 0.070, 0.082), (0.030, 0.032, 0.029), 1), cone((0, 0.095, 0.080), (0, 0.130, 0.074), 0.010, 4), *((blade((e * 0.030, 0.03, 0.045), (e * 0.17, -0.02, 0.045 + up), 0.050, (0, 0, 0.018), (0, 1.0, 0), 0.008, 5) for e in (-1, 1)) if up else (blade((e * 0.038, 0.04, 0.045), (e * 0.020, -0.09, 0.015), 0.022, (e * 0.010, 0, 0), (0, 0.2, 1.0), 0.008, 5) for e in (-1, 1))))


def birdcage():
    """Somebody has left the door open. One of them likes it in there."""
    z = -0.72; r = 0.40
    s = [lathe([(r + 0.03, z), (r + 0.03, z + 0.05), (r, z + 0.06)], 26)] + [ring(r, 0.014, z + q, 36) for q in (0.40, 0.78)]
    for k, a in enumerate(np.arange(24) * TAU / 24):
        door = k in (17, 18, 19)
        arch = [on(r * math.cos(b), a, z + 0.78 + 0.34 * math.sin(b)) for b in np.linspace(0, 1.45, 7)]
        s += [M.tube([on(r, a, z + (0.52 if door else 0.05)), *arch], 0.010, sides=3)]
    s += [ball((0, 0, z + 1.13), (0.045, 0.045, 0.035), 1), M.tube([(0.075 * math.sin(b), 0, z + 1.225 - 0.075 * math.cos(b)) for b in np.linspace(0, TAU, 17)], 0.014, sides=4)]
    d0 = on(r, 16.5 * TAU / 24, z + 0.07); swing = on(0.33, 16.5 * TAU / 24 - 0.5)
    s += [M.strut(d0 + swing * q, d0 + swing * q + np.array([0, 0, 0.44]), 0.012, sides=3) for q in (0, 0.25, 0.5, 0.75, 1)] + [M.strut(d0 + (0, 0, h), d0 + swing + (0, 0, h), 0.012, sides=3) for h in (0, 0.22, 0.44)]
    s += [M.tube([(e * 0.13, 0, z + 0.98), (e * 0.13, 0, z + 0.42)], 0.008, sides=3) for e in (-1, 1)] + [M.strut((-0.15, 0, z + 0.42), (0.15, 0, z + 0.42), 0.018, sides=5), yaw(perched() * 1.75, 0.3, (0.01, 0, z + 0.425))]
    s += [yaw(perched() * 1.3, a, on(0.40, b, z + h)) for a, b, h in ((1.0, 4.45, 0.07), (-0.6, 2.2, 1.0 - 0.21))] + [yaw(perched() * 1.4, 0.8, (0, 0, z + 1.30)), lathe([(0.05, 0), (0.065, 0.05), (0.055, 0.05)], 10) + np.array([-0.22, 0.12, z + 0.06]), ring(0.62, 0.012, z, 44), ring(0.98, 0.012, z, 60)]
    flying = lambda k: perched(0.13 * math.sin(2.1 * k) + 0.035) * (1.15 + 0.2 * (k % 3 == 0))
    return still(*s), [troop(flying, 13, 0.80, -0.05, 1.15, 22, lean(14, 10), bank=0.25, hop=0.13), troop(flying, 9, 0.62, 0.42, 1.0, -26, lean(-9, 8), bank=0.25, hop=0.08), troop(lambda k: walker("cap" if k % 2 else None, 1.0) if k % 3 else M.join(walker(None, 1.0), M.strut((0.03, 0.06, 0.15), (0.05, 0.16, 0.34), 0.010, sides=3), M.place(lathe([(0.055, 0), (0.045, 0.05), (0.012, 0.12)], 9), lean(30, 0), (0.05, 0.16, 0.34))), 9, 0.84, z, 1.15, -9)]


def safarijeep():
    """Everybody on the left. No, the other left."""
    z = -0.50; w = 0.20
    s = [outward(M.skin([np.array([(x, y, z + h) for y, h in ((-0.42, 0.14), (0.42, 0.14), (0.44, 0.28), (0.40, 0.33), (0.12, 0.35), (0.10, 0.25), (-0.42, 0.25))]) for x in (-w, w)]))]
    for x in (-w - 0.03, w + 0.03):
        for y in (-0.28, 0.28):
            s += [M.place(lathe([(0.055, -0.045), (0.125, -0.045), (0.135, -0.025), (0.135, 0.025), (0.125, 0.045), (0.055, 0.045)], 16), np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]), (x, y, z + 0.135)), M.tube([(x, y - 0.17, z + 0.19), (x, y - 0.12, z + 0.29), (x, y + 0.12, z + 0.29), (x, y + 0.17, z + 0.19)], 0.10, 0.014, up=(1.0, 0, 0), sides=4)]
    s += [M.place(lathe([(0.115, -0.03), (0.125, 0), (0.115, 0.03)], 16), UP, (0, -0.455, z + 0.25)), *(ball((e * 0.13, 0.435, z + 0.27), (0.034, 0.018, 0.034), 1) for e in (-1, 1)), *(M.strut((x, 0.445, z + 0.17), (x, 0.445, z + 0.30), 0.010, sides=3) for x in np.linspace(-0.08, 0.08, 6)), box((-0.23, 0.45, z + 0.12), (0.23, 0.475, z + 0.16))]
    s += [M.strut((e * w * 0.95, 0.12, z + 0.35), (e * w * 0.88, 0.05, z + 0.56), 0.014, sides=4) for e in (-1, 1)] + [M.strut((-w * 0.88, 0.05, z + 0.56), (w * 0.88, 0.05, z + 0.56), 0.014, sides=4)] + [M.strut((e * w * 0.95, y, z + 0.25), (e * w * 0.95, y, z + 0.68), 0.016, sides=4) for e in (-1, 1) for y in (-0.40, -0.02)] + [box((-w - 0.02, -0.44, z + 0.68), (w + 0.02, 0.02, z + 0.700))]
    s += [M.strut((e * 0.18, y, z + 0.76), (e * 0.18, y + 0.0, z + 0.70), 0.010, sides=3) for e in (-1, 1) for y in (-0.40, -0.20, 0.0)] + [M.strut((e * 0.18, -0.42, z + 0.76), (e * 0.18, 0.0, z + 0.76), 0.012, sides=3) for e in (-1, 1)]
    s += [M.join(*person(0.0, 0.03, "cap")) * 1.3 + np.array([x, y, z + 0.25]) for x, y in ((-0.09, 0.0), (0.09, -0.02), (0.09, -0.26))]
    lens = M.join(*person(0.0, 0.03, "cap"), box((-0.030, 0.055, 0.115), (0.030, 0.090, 0.155)), M.strut((0, 0.085, 0.135), (0, 0.185, 0.135), 0.036, sides=7))
    s += [yaw(lens * 1.45, 1.3, (-0.05, -0.12, z + 0.70)), yaw(lens * 1.45, -1.6, (0.06, -0.30, z + 0.70)), box((-0.15, -0.42, z + 0.70), (-0.02, -0.28, z + 0.77))]
    s += [M.join(M.tube([(x, y, z), (x + 0.01, y, z + 0.30), (x - 0.02, y, z + 0.52)], 0.030, sides=5), *(M.tube([(x, y, z + 0.40), (x + 0.16 * math.cos(a), y + 0.16 * math.sin(a), z + 0.58)], 0.012, sides=3) for a in np.arange(5) * TAU / 5), lathe([(0.02, 0.56), (0.25, 0.585), (0.21, 0.635), (0.03, 0.66)], 12) + np.array([x, y, z])) for x, y in ((0.52, 0.10), (-0.50, -0.26))]
    s += [ring(0.66, 0.012, z, 44), ring(0.98, 0.012, z, 60)]
    zebra = M.join(*horse(False)) * 0.62
    lion = M.join(body([(-0.12, 0.024, 0.026, 0.150), (-0.02, 0.040, 0.042, 0.145), (0.09, 0.040, 0.048, 0.155)], 8), ball((0, 0.125, 0.195), (0.066, 0.034, 0.066), 1), ball((0, 0.155, 0.195), (0.034, 0.036, 0.034), 1), *legs(((0.08, -0.09), 0.026), 0.14, 0.004, 0.024, 0.035), M.tube([(0, -0.12, 0.165), (0, -0.18, 0.13), (0, -0.21, 0.18)], 0.010, sides=3), ball((0, -0.21, 0.19), (0.018,) * 3, 0))
    bird = M.join(ball((0, -0.01, 0.235), (0.058, 0.085, 0.060), 1), M.tube([(0, 0.055, 0.25), (0, 0.090, 0.33), (0, 0.085, 0.42)], 0.020, sides=5), ball((0, 0.095, 0.430), (0.018, 0.024, 0.017), 0), cone((0, 0.112, 0.428), (0, 0.145, 0.422), 0.009, 4), *(M.tube([(e * 0.022, 0, 0.20), (e * 0.022, 0.01 + 0.05 * e, 0.11), (e * 0.022, 0.08 * e, 0.005)], 0.013, sides=4) for e in (-1, 1)), *(blade((0, -0.08, 0.255), (d, -0.15, 0.27), 0.022, (0, 0, 0.02), (1.0, 0, 0), 0.008, 4) for d in (-0.03, 0, 0.03)))
    cast = (giraffe(), zebra, zebra, elephant(), elephant() * 0.6, bird, lion, bird)
    return still(*s), [troop(lambda k: cast[k % 8], 12, 0.83, z, 0.95, 9)]


def greenhouse():
    """It is raining out there and it is lovely in here."""
    z = -0.60; w, L, h, top = 0.34, 0.50, 0.42, 0.74
    s = [box((-w - 0.02, -L - 0.02, z), (w + 0.02, -L + 0.02, z + 0.10)), box((-w - 0.02, L - 0.02, z), (w + 0.02, L + 0.02, z + 0.10)), box((-w - 0.02, -L, z), (-w + 0.02, L, z + 0.10)), box((w - 0.02, -L, z), (w + 0.02, L, z + 0.10))]
    for y in np.linspace(-L, L, 9):
        s += [M.tube([(-w, y, z + 0.10), (-w, y, z + h), (0, y, z + top), (w, y, z + h), (w, y, z + 0.10)], 0.014 if abs(y) < L else 0.022, sides=4)]
    s += [M.strut((e * x, -L, z + q), (e * x, L, z + q), 0.016, sides=4) for x, q in ((w, h), (w / 2, (h + top) / 2)) for e in (-1, 1)] + [M.strut((0, -L, z + top), (0, L, z + top), 0.024, sides=4)] + [M.strut((x, e * L, z + 0.1), (x, e * L, z + top - (top - h) * abs(x) / w), 0.012, sides=3) for e in (-1, 1) for x in (-0.2, -0.09, 0.09, 0.2)] + [cone((0, e * L, z + top), (0, e * L, z + top + 0.10), 0.022, 5) for e in (-1, 1)]
    s += [M.place(M.join(box((-0.012, 0, 0), (0.0, 0.12, 0.005)), box((0.15, 0, 0), (0.162, 0.12, 0.005)), box((-0.012, 0, 0), (0.162, 0.012, 0.005)), box((-0.012, 0.11, 0), (0.162, 0.122, 0.005))), lean(0, 5), (0.03, y, z + top - 0.005)) for y in (-0.18, 0.22)]
    s += [box((e * 0.21 - 0.10, -0.46, z + 0.16), (e * 0.21 + 0.10, 0.46, z + 0.18)) for e in (-1, 1)] + [M.strut((e * 0.21 + d, y, z), (e * 0.21 + d, y, z + 0.16), 0.014, sides=4) for e in (-1, 1) for d in (-0.08, 0.08) for y in (-0.4, 0, 0.4)]
    for i, (e, y) in enumerate((e, y) for e in (-1, 1) for y in np.linspace(-0.39, 0.39, 6)):
        c = np.array([e * 0.21, y, z + 0.18]); s.append(lathe([(0.034, 0), (0.048, 0.065), (0.054, 0.065), (0.054, 0.080), (0.040, 0.080)], 9) + c); k = i % 4; p = c + (0, 0, 0.08)
        if k == 0: s += [M.strut(p, p + (0, 0, 0.13), 0.010, sides=4)] + [blade(p + (0, 0, 0.13), p + on(0.055, a, 0.155), 0.024, (0, 0, 0.012), (-math.sin(a), math.cos(a), 0), 0.008, 4) for a in np.arange(6) * TAU / 6] + [ball(p + (0, 0, 0.135), (0.018,) * 3, 0)]
        elif k == 1: s += [ball(p + (0, 0, 0.045), (0.042, 0.042, 0.060), 1), ball(p + (0.045, 0, 0.075), (0.020, 0.020, 0.028), 0), ball(p + (0, 0, 0.110), (0.016,) * 3, 0)]
        elif k == 2: s += [M.tube([p, p + on(0.045, a, 0.10), p + on(0.10, a, 0.06)], 0.016, sides=3, taper=lambda t: 1.3 - t) for a in np.arange(7) * TAU / 7]
        else: s += [M.strut(p, p + (0, 0, 0.17), 0.009, sides=3)] + [ball(p + on(0.026, 2.4 * j, 0.03 + 0.030 * j), (0.020,) * 3, 0) for j in range(5)]
    s += [M.join(M.tube([(0, 0.05, z), (0.02, 0.05, z + 0.30), (-0.01, 0.05, z + 0.52)], 0.026, sides=5), *(M.tube([(0, 0.05, z + 0.50), (0.10 * math.cos(a), 0.05 + 0.10 * math.sin(a), z + 0.57), (0.20 * math.cos(a), 0.05 + 0.20 * math.sin(a), z + 0.46)], 0.040, 0.010, sides=4, taper=lambda t: 1.3 - 1.0 * t) for a in np.arange(8) * TAU / 8)), ring(0.64, 0.012, z, 44), ring(0.98, 0.012, z, 60)]
    def gardener(k):
        g = walker("cap" if k % 2 else None, 1.15)
        if k % 3 == 0: return M.join(g, outward(M.skin([np.array([(-a, b, q), (a, b, q), (a, c, q), (-a, c, q)]) for a, b, c, q in ((0.040, 0.15, 0.24, 0.055), (0.068, 0.12, 0.29, 0.125))])), M.place(lathe([(0.034, -0.008), (0.034, 0.008)], 10), np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]), (0, 0.27, 0.034)), *(M.strut((e * 0.045, 0.06, 0.14), (e * 0.045, 0.26, 0.075), 0.010, sides=3) for e in (-1, 1)), ball((0, 0.20, 0.14), (0.050, 0.060, 0.045), 1))
        if k % 3 == 1: return M.join(g, lathe([(0.032, 0), (0.028, 0.055)], 8) + np.array([0.05, 0.10, 0.07]), M.strut((0.05, 0.12, 0.085), (0.05, 0.19, 0.135), 0.010, sides=4), M.tube([(0.05, 0.075, 0.12), (0.05, 0.10, 0.155), (0.05, 0.125, 0.12)], 0.007, sides=3))
        return M.join(g, M.strut((0.045, 0.05, 0.02), (0.045, 0.01, 0.34), 0.010, sides=4), *(M.strut((0.045 + d, 0.055, 0.0), (0.045 + d, 0.05, 0.045), 0.006, sides=3) for d in (-0.018, 0, 0.018)), M.strut((0.022, 0.05, 0.045), (0.068, 0.05, 0.045), 0.007, sides=3))
    return still(*s), [troop(gardener, 14, 0.82, z, 1.0, 8), troop(lambda k: butterfly(0.7 + 0.5 * math.sin(3 * k)) * 0.55, 9, 0.74, 0.22, 1.0, -17, lean(8, -10), hop=0.10)]


def anatomy():
    """The knee bone's connected to the thigh bone. Write that down."""
    z = -0.84; rng = np.random.default_rng(5)
    J = lambda p, r=0.030: ball(p, (r,) * 3, 1)
    B = lambda a, b, r=0.026: M.tube([a, 0.5 * (np.array(a) + b), b], r, sides=5, taper=lambda t: 1.35 - 1.5 * t * (1 - t) * 1.6)
    s = [ball((0, 0.01, z + 1.60), (0.115, 0.130, 0.125), 2), box((-0.055, 0.035, z + 1.435), (0.055, 0.125, z + 1.475)), box((-0.060, 0.03, z + 1.485), (0.060, 0.128, z + 1.510)), *(ball((e * 0.045, 0.115, z + 1.60), (0.032, 0.020, 0.032), 1) for e in (-1, 1))]
    s += [lathe([(0.030, 0), (0.038, 0.012), (0.030, 0.026)], 7) + np.array([0, -0.02 - 0.035 * math.sin(3.4 * q), z + 0.88 + 0.54 * q]) for q in np.linspace(0, 1, 17)]
    for k, q in enumerate(np.linspace(0, 1, 9)):
        w = 0.13 + 0.055 * math.sin(math.pi * (0.25 + 0.62 * q)); h = z + 1.36 - 0.30 * q
        s += [M.tube([(e * 0.02, -0.05, h), (e * w, -0.06, h - 0.015), (e * 1.08 * w, 0.02, h - 0.05), (e * 0.55 * w, 0.115, h - 0.075), (e * 0.018, 0.125, h - 0.060)], 0.015, sides=4) for e in (-1, 1)]
    s += [box((-0.020, 0.115, z + 1.04), (0.020, 0.135, z + 1.33)), *(M.tube([(e * 0.02, 0.10, z + 1.375), (e * 0.12, 0.06, z + 1.395), (e * 0.205, 0.0, z + 1.385)], 0.020, sides=4) for e in (-1, 1))]
    s += [M.tube([(e * 0.02, -0.04, z + 0.90), (e * 0.13, -0.03, z + 0.94), (e * 0.15, 0.03, z + 0.88), (e * 0.06, 0.07, z + 0.80), (e * 0.01, 0.06, z + 0.80)], 0.040, sides=5) for e in (-1, 1)]
    for e in (-1, 1):
        hip, knee, ank = (e * 0.11, 0, z + 0.85), (e * 0.105, 0.02, z + 0.46), (e * 0.10, 0, z + 0.075)
        s += [J(hip), B(hip, knee, 0.034), J(knee, 0.036), J(ank), B(knee, ank), M.strut((e * 0.125, 0.0, z + 0.43), (e * 0.118, -0.01, z + 0.09), 0.013, sides=4), *(M.strut((e * 0.10 + 0.3 * d, 0.0, z + 0.05), (e * 0.10 + d, 0.14, z + 0.015), 0.014, sides=3) for d in (-0.035, -0.012, 0.012, 0.035))]
        sh = (e * 0.215, -0.01, z + 1.36); el = (e * 0.27, -0.02, z + 1.08) if e < 0 else (0.40, 0.02, z + 1.22); wr = (-0.265, 0.05, z + 0.84) if e < 0 else (0.38, 0.05, z + 1.50)
        way = np.array([0, 0.15, -1.0]) if e < 0 else np.array([0, 0.1, 1.0])
        s += [J(sh), B(sh, el), J(el, 0.026), M.strut(np.array(el) + (0.012, 0, 0), np.array(wr) + (0.012, 0, 0), 0.017, sides=4), M.strut(np.array(el) - (0.012, 0, 0), np.array(wr) - (0.012, 0, 0), 0.015, sides=4), J(wr, 0.020), *(M.tube([wr, np.array(wr) + way * 0.07 + (d, 0, 0), np.array(wr) + way * 0.14 + (1.7 * d, 0.01, 0)], 0.011, sides=3) for d in (-0.030, -0.010, 0.010, 0.030))]
    s += [M.tube([(0, -0.16, z + 0.05), (0, -0.16, z + 1.80), (0, -0.08, z + 1.86), (0, 0.0, z + 1.80), (0, 0.01, z + 1.72)], 0.018, sides=5), *(M.strut((0, -0.16, z + 0.07), on(0.24, a, z + 0.03) - np.array([0, 0.16, 0]), 0.018, sides=4) for a in np.arange(5) * TAU / 5 + math.pi / 2 + 0.6)]
    s += [ring(0.52, 0.013, z, 44), ring(0.98, 0.013, z, 60)]
    bone = M.join(M.strut((-0.09, 0, 0), (0.09, 0, 0), 0.026, sides=6), *(ball((e * 0.095, d, 0), (0.024,) * 3, 1) for e in (-1, 1) for d in (-0.016, 0.016)))
    dog = M.join(body([(-0.08, 0.020, 0.020, 0.075), (0.0, 0.028, 0.028, 0.078), (0.06, 0.026, 0.028, 0.085)], 7), ball((0, 0.095, 0.115), (0.024, 0.032, 0.024), 1), *ears(0.085, 0.130, 0.014, 0.028, 0.010, 3), *legs(((0.05, -0.06), 0.017), 0.07, 0.004, 0.015, 0.03), M.tube([(0, -0.08, 0.085), (0, -0.11, 0.14)], 0.010, sides=3))
    def student(k):
        if k % 6 == 5: return M.join(dog * 1.45, bone * 0.8 + np.array([0, 0.19, 0.15]))
        return M.join(walker("cap" if k % 5 == 0 else None, 1.25), box((-0.045, 0.085, 0.165), (0.045, 0.100, 0.225)))
    return still(*s), [troop(student, 15, 0.80, z, 1.05, 8), troop(lambda k: M.place(bone, lean(30 * math.sin(k), 50 * math.cos(2 * k))), 11, 0.66, 0.35, 1.1, -13, lean(10, 9), hop=0.14)]


def teslacoil():
    """Stand there. No, there. Has anybody got a metal hat?"""
    z = -0.84; rng = np.random.default_rng(88)
    s = [box((-0.24, -0.24, z), (0.24, 0.24, z + 0.14)), lathe([(0.30, z + 0.14), (0.30, z + 0.17)], 20)] + [ring(0.24 + 0.012 * k, 0.014, z + 0.20 + 0.045 * k, 36, 0.010) for k in range(5)] + [M.strut(on(0.26, a, z + 0.16), on(0.31, a, z + 0.42), 0.018, sides=4) for a in np.arange(6) * TAU / 6]
    s += [lathe([(0.095, z + 0.17), (0.095, z + 1.12)], 16)] + [ring(0.100, 0.012, h, 18, 0.012) for h in np.linspace(z + 0.22, z + 1.08, 26)]
    top = z + 1.24
    s += [lathe([(0.055, z + 1.12), (0.055, top)], 10), M.tube([on(0.22, a, top) for a in np.linspace(0, TAU, 33)], 0.15, sides=10), lathe([(0.20, top - 0.02), (0.20, top + 0.02)], 20), lathe([(0.035, top + 0.02), (0.012, top + 0.17)], 8), ball((0, 0, top + 0.19), (0.032,) * 3, 1)]
    def bolt(a, b, wide, n):
        a, b = np.array(a, float), np.array(b, float); p = [a + (b - a) * q + rng.normal(0, wide, 3) * math.sin(math.pi * q) for q in np.linspace(0, 1, n)]
        return M.tube(p, 0.020, sides=3, taper=lambda t: 1.25 - 1.0 * t), p
    for k in range(9):
        a = k * TAU / 9 + 0.2; up = (0.55, 0.10, -0.22, 0.38, -0.10, 0.62, 0.0, 0.30, -0.30)[k]
        m, p = bolt(on(0.29, a, top + 0.02), on(0.86 - 0.25 * max(0, up), a + 0.25 * math.sin(5 * k), top + 0.62 * up), 0.055, 10); s.append(m)
        for i in (3, 5, 7): s.append(bolt(p[i], p[i] + (p[i] - p[0]) * 0.32 + rng.normal(0, 0.09, 3), 0.025, 5)[0])
    s += [bolt((0, 0, top + 0.2), (0.10 * e, 0.06, top + 0.50), 0.035, 7)[0] for e in (-1, 1)]
    s += [ring(0.56, 0.013, z, 44), ring(0.98, 0.013, z, 60)]
    def shocked(k):
        if k % 5 == 2: return M.join(walker(None, 1.25), *(M.tube([(e * 0.04, 0.02, 0.25), (e * 0.09, 0.05, 0.31), (e * 0.07, 0.06, 0.40)], 0.018, sides=3) for e in (-1, 1)), M.strut((0, 0, 0.36), (0, 0.0, 0.42), 0.012, sides=3), lathe([(0.17, 0.42), (0.11, 0.47), (0.015, 0.50)], 10))
        return M.join(walker(None, 1.25), *(M.strut((0.024 * math.cos(b), 0.020 + 0.024 * math.sin(b), 0.330), (0.075 * math.cos(b), 0.020 + 0.075 * math.sin(b), 0.405 - 0.02 * (j % 2)), 0.010, sides=3) for j, b in enumerate(np.arange(8) * TAU / 8)), M.strut((0, 0.02, 0.33), (0, 0.02, 0.43), 0.010, sides=3))
    return still(*s), [troop(shocked, 14, 0.80, z, 1.0, 8)]


def tophat():
    """Nothing in the hat. Nothing up the sleeves. Eleven more in the hat."""
    z = -0.66
    s = [lathe([(0.29, z + 0.03), (0.27, z + 0.25), (0.33, z + 0.60), (0.345, z + 0.60), (0.345, z + 0.63), (0.30, z + 0.63), (0.28, z + 0.45)], 28), lathe([(0.32, z), (0.34, z + 0.03)], 28), ring(0.285, 0.034, z + 0.16, 28, 0.10)]
    s += [M.tube([(0.44 * math.cos(a), 0.44 * math.sin(a), z + 0.625 + 0.030 * math.cos(2 * a)) for a in np.linspace(0, TAU, 45)], 0.21, 0.022, up=(0, 0, 1), sides=6)]
    b = np.array([0, 0, z + 0.55])
    s += [M.tube([b, b + (0, 0, 0.16), b + (0, 0.02, 0.28)], 0.27, sides=10, taper=lambda t: 1.1 - 0.42 * t), ball(b + (0, 0.05, 0.38), (0.115, 0.120, 0.110), 2), *(ball(b + (e * 0.040, 0.150, 0.345), (0.044, 0.036, 0.034), 1) for e in (-1, 1)), ball(b + (0, 0.180, 0.375), (0.018,) * 3, 0), *(ball(b + (e * 0.085, 0.100, 0.420), (0.024,) * 3, 1) for e in (-1, 1)), box(b + (-0.022, 0.155, 0.275), b + (0.022, 0.172, 0.320))]
    s += [blade(b + (0.050, 0.02, 0.45), b + (0.095, 0.0, 0.82), 0.052, (0.01, 0.02, 0), (1.0, 0, 0), 0.030, 7), M.tube([b + (-0.050, 0.02, 0.45), b + (-0.085, 0.0, 0.66), b + (-0.16, 0.08, 0.72), b + (-0.20, 0.16, 0.60)], 0.090, 0.026, up=(0, 1.0, 0), sides=6, taper=lambda t: 0.75 + 1.3 * t * (1 - t))]
    s += [M.join(M.tube([b + (e * 0.10, 0.06, 0.20), b + (e * 0.20, 0.20, 0.19), b + (e * 0.22, 0.31, 0.115)], 0.070, sides=6), ball(b + (e * 0.22, 0.33, 0.115), (0.045, 0.055, 0.032), 1)) for e in (-1, 1)] + [M.strut(b + (e * 0.03, 0.18, 0.355 + d), b + (e * 0.19, 0.17, 0.355 + 3 * d), 0.007, sides=3) for e in (-1, 1) for d in (-0.012, 0.012)]
    wand = M.join(M.strut((-0.26, 0, 0), (0.18, 0, 0), 0.026, sides=6), M.strut((0.18, 0, 0), (0.26, 0, 0), 0.032, sides=6), M.strut((-0.26, 0, 0), (-0.32, 0, 0), 0.032, sides=6))
    s += [yaw(wand, 0.9, (0.40, -0.36, z + 0.02)), ring(0.60, 0.012, z, 44), ring(0.98, 0.012, z, 60)]
    def pip(k, c):
        kind = k % 4; q = 0.050
        if kind == 0: p = [(0, q), (0.7 * q, 0), (0, -q), (-0.7 * q, 0)]
        elif kind == 1: p = [(0, -q), (q, 0.25 * q), (0.75 * q, 0.85 * q), (0.25 * q, 0.85 * q), (0, 0.45 * q), (-0.25 * q, 0.85 * q), (-0.75 * q, 0.85 * q), (-q, 0.25 * q)]
        elif kind == 2: p = [(0, q), (0.9 * q, -0.15 * q), (0.7 * q, -0.6 * q), (0.15 * q, -0.4 * q), (0.35 * q, -q), (-0.35 * q, -q), (-0.15 * q, -0.4 * q), (-0.7 * q, -0.6 * q), (-0.9 * q, -0.15 * q)]
        else: p = [(q * (0.62 + 0.38 * math.cos(3 * t + math.pi / 2 * 3)) * math.cos(t), q * (0.62 + 0.38 * math.cos(3 * t + math.pi / 2 * 3)) * math.sin(t)) for t in np.arange(18) * TAU / 18]
        return outward(M.slab(np.array(p) * (1, 1.15), 0.030)) + np.array(c)
    card = lambda k: M.place(M.join(box((-0.075, -0.105, -0.004), (0.075, 0.105, 0.004)), pip(k, (0, 0, 0))), UP) @ lean(18 * math.sin(2 * k), 28 * math.cos(3 * k)).T
    bunny = M.join(body([(-0.09, 0.030, 0.032, 0.075), (-0.03, 0.050, 0.056, 0.080), (0.04, 0.036, 0.042, 0.090)], 7), ball((0, 0.075, 0.135), (0.034, 0.042, 0.036), 1), *(blade((e * 0.014, 0.060, 0.16), (e * 0.022, 0.010, 0.265), 0.015, (0, -0.01, 0), (1.0, 0, 0), 0.010, 4) for e in (-1, 1)), ball((0, -0.10, 0.095), (0.022,) * 3, 0), *(M.tube([(e * 0.030, -0.04, 0.05), (e * 0.036, 0.01, 0.012)], 0.026, sides=4) for e in (-1, 1)), *(M.strut((e * 0.020, 0.05, 0.07), (e * 0.020, 0.075, 0.005), 0.016, sides=4) for e in (-1, 1)))
    return still(*s), [troop(card, 16, 0.78, 0.36, 1.0, 14, lean(11, -9), hop=0.12), troop(lambda k: bunny * 1.25, 11, 0.80, z, 1.0, 13, hop=0.03)]


def ark():
    """Two of everything. Somebody has counted the rabbits again."""
    z = -0.62; s = []
    rows = []
    for y in np.linspace(-0.62, 0.62, 13):
        q = y / 0.62; w = 0.27 * math.sqrt(max(0.0, 1 - 0.985 * abs(q) ** 3)); keel = z + 0.05 + 0.10 * abs(q) ** 3; rim = z + 0.40 + 0.13 * abs(q) ** 2.4
        rows.append(np.array([(-w, y, rim), (-1.04 * w, y, z + 0.30), (-0.80 * w, y, keel + 0.10), (-0.20 * w, y, keel), (0.20 * w, y, keel), (0.80 * w, y, keel + 0.10), (1.04 * w, y, z + 0.30), (w, y, rim), (0.82 * w, y, rim + 0.005), (0.70 * w, y, z + 0.34), (-0.70 * w, y, z + 0.34), (-0.82 * w, y, rim + 0.005)]))
    s += [outward(M.skin(rows))] + [M.tube([r[i] * (1.03, 1, 1) for r in rows], 0.014, sides=3) for i in (0, 1, 2, 5, 6, 7)]
    s += [box((-0.155, -0.30, z + 0.34), (0.155, 0.28, z + 0.62)), outward(M.skin([np.array([(-0.21, y, z + 0.60), (0.21, y, z + 0.60), (0.21, y, z + 0.63), (0, y, z + 0.83), (-0.21, y, z + 0.63)]) for y in (-0.35, 0.33)]))] + [box((e * 0.155 - 0.008, y - 0.035, z + 0.47), (e * 0.155 + 0.008, y + 0.035, z + 0.56)) for e in (-1, 1) for y in (-0.2, 0.0, 0.2)]
    s += [M.tube([(x, 0.0 + y, z + 0.72), (x, 0.03 + y, z + 0.95), (x, 0.06 + y, z + 1.12)], 0.048, sides=6, taper=lambda t: 1.2 - 0.45 * t) for x, y in ((-0.05, -0.02), (0.07, -0.12))] + [M.place(M.join(body([(0.035, 0.017, 0.020, 0.030), (0.07, 0.024, 0.026, 0.025), (0.15, 0.012, 0.014, -0.005)], 6), *(M.strut((e * 0.012, 0.045, 0.04), (e * 0.014, 0.04, 0.08), 0.008, sides=3) for e in (-1, 1))), None, (x0, y, z + 1.11)) for x0, y in ((-0.05, -0.02), (0.07, -0.12))]
    s += [M.join(walker(None, 1.15), M.tube([(0, 0.05, 0.215), (0, 0.075, 0.16), (0, 0.07, 0.12)], 0.050, sides=5, taper=lambda t: 1.1 - 0.9 * t), M.strut((0.06, 0.08, 0.0), (0.06, 0.08, 0.32), 0.012, sides=4)) + np.array([0, 0.42, z + 0.36]), yaw(perched() * 0.9, 1.0, (0, 0.30, z + 0.835)), yaw(perched() * 0.9, 2.2, (0, -0.30, z + 0.835))]
    a, b = np.array([0.24, -0.10, z + 0.36]), np.array([0.62, -0.34, z + 0.005]); side = np.cross(b - a, (0, 0, 1.0)); side = side / np.linalg.norm(side) * 0.075
    s += [outward(M.skin([np.array([p - side, p + side, p + side + (0, 0, 0.016), p - side + (0, 0, 0.016)]) for p in (a, b)]))] + [M.strut(a + (b - a) * q - side + (0, 0, 0.018), a + (b - a) * q + side + (0, 0, 0.018), 0.010, sides=3) for q in np.linspace(0.05, 0.95, 9)]
    s += [ring(0.68, 0.012, z, 44), ring(0.99, 0.012, z, 60)]
    zebra = M.join(*horse(False)) * 0.52
    camel = M.join(body([(-0.13, 0.026, 0.030, 0.205), (-0.03, 0.050, 0.050, 0.205), (0.08, 0.044, 0.046, 0.205), (0.13, 0.022, 0.026, 0.215)], 8), ball((0, -0.015, 0.262), (0.034, 0.052, 0.048), 1), M.tube([(0, 0.12, 0.21), (0, 0.185, 0.195), (0, 0.215, 0.27), (0, 0.225, 0.335)], 0.036, sides=6, taper=lambda t: 1.2 - 0.4 * t), body([(0.205, 0.018, 0.020, 0.345), (0.245, 0.022, 0.022, 0.345), (0.295, 0.014, 0.014, 0.335)], 7), *legs(((0.095, -0.095), 0.030), 0.19, 0.008, 0.026, 0.030))
    pig = M.join(body([(-0.085, 0.030, 0.032, 0.090), (0, 0.048, 0.048, 0.092), (0.065, 0.036, 0.038, 0.098), (0.115, 0.018, 0.018, 0.093)], 8), *ears(0.060, 0.128, 0.016, 0.030, 0.012, 3), *legs(((0.045, -0.055), 0.026), 0.06, 0.004, 0.018, 0.02))
    cast = (giraffe() * 0.85, elephant() * 0.95, zebra, camel * 0.85, pig, pig * 0.7)
    two = lambda k: M.join(cast[k % 6] + np.array([-0.085, 0, 0]), cast[k % 6] + np.array([0.085, -0.03, 0]))
    return still(*s), [troop(two, 9, 0.83, z, 0.85, 8)]


def lobster(size=1.0):
    return M.join(body([(-0.20, 0.050, 0.008, 0.035), (-0.165, 0.028, 0.018, 0.040), (-0.10, 0.034, 0.026, 0.045), (-0.02, 0.040, 0.036, 0.052), (0.06, 0.032, 0.032, 0.054), (0.10, 0.008, 0.008, 0.055)], 8), *(M.tube([(0.036 * math.cos(b), y, 0.045 + 0.030 * math.sin(b)) for b in np.linspace(0, math.pi, 7)], 0.008, sides=3) for y in (-0.14, -0.10, -0.06)),
                  *(M.join(M.tube([(e * 0.030, 0.05, 0.050), (e * 0.085, 0.085, 0.060), (e * 0.080, 0.145, 0.060)], 0.018, sides=4), M.place(M.join(ball((0, 0.045, 0), (0.030, 0.055, 0.016), 1), cone((-0.014, 0.075, 0), (-0.020, 0.140, 0), 0.016, 4), cone((0.018, 0.070, 0), (0.026, 0.125, 0), 0.010, 4)), None, (e * 0.080, 0.140, 0.060)), M.tube([(e * 0.010, 0.10, 0.060), (e * 0.05, 0.17, 0.12), (e * 0.12, 0.13, 0.17)], 0.006, sides=3), *(M.tube([(e * 0.030, y, 0.040), (e * 0.085, y - 0.01, 0.060), (e * 0.105, y - 0.02, 0.002)], 0.009, sides=3) for y in (-0.04, -0.005, 0.03))) for e in (-1, 1))) * size


def lobstercatch():
    """In is easy. They have been discussing out."""
    z = -0.52; L, r = 0.52, 0.34
    arch = lambda y, q=1.0: [(q * r * math.cos(b), y, z + 0.06 + q * 1.15 * r * math.sin(b)) for b in np.linspace(0, math.pi, 13)]
    s = [M.strut((x, -L, z + 0.035), (x, L, z + 0.035), 0.030, sides=4) for x in np.linspace(-r, r, 7)] + [M.strut((-r, y, z + 0.05), (r, y, z + 0.05), 0.034, sides=4) for y in (-L, 0, L)] + [M.tube(arch(y), 0.034, sides=5) for y in (-L, 0, L)]
    s += [M.strut((r * math.cos(b), -L, z + 0.06 + 1.15 * r * math.sin(b)), (r * math.cos(b), L, z + 0.06 + 1.15 * r * math.sin(b)), 0.016, sides=4) for b in np.linspace(0.10, math.pi - 0.10, 12)]
    for e in (-1, 1):
        hole = [np.array([0.11 * math.cos(b), e * (L - 0.20), z + 0.21 + 0.11 * math.sin(b)]) for b in np.linspace(0, TAU, 17)]; edge = [np.array([r * 0.97 * math.cos(b), e * L, z + 0.06 + max(0, 1.12 * r * math.sin(b))]) for b in np.linspace(0, TAU, 17)]
        s += [M.tube(hole, 0.020, sides=4)] + [M.strut(edge[i], hole[(i + d) % 16], 0.007, sides=3) for i in range(16) for d in (0, 2)]
    s += [M.tube([(0, 0, z + 0.45), (0.05, 0.02, z + 0.75), (-0.04, 0.0, z + 1.05), (0.02, 0, z + 1.32)], 0.014, sides=4), ball((0.02, 0, z + 1.37), (0.095, 0.095, 0.080), 2), M.strut((0.02, 0, z + 1.42), (0.02, 0, z + 1.60), 0.012, sides=4), box((0.02, -0.004, z + 1.52), (0.12, 0.004, z + 1.59)), ring(0.24, 0.012, z + 1.36, 32), ring(0.36, 0.010, z + 1.36, 36)]
    s += [yaw(lobster(1.25), 0.7, (-0.08, -0.08, z + 0.065)), yaw(lobster(1.05), -2.4, (0.10, 0.16, z + 0.065)), M.place(lobster(1.15), lean(62, 0), (0.0, L + 0.10, z + 0.27)), lobster(1.0) + np.array([0.03, -0.15, z + 0.485]), yaw(body([(-0.10, 0.006, 0.012, 0.0), (0, 0.016, 0.034, 0), (0.09, 0.006, 0.010, 0)], 6), 1.0, (0.0, 0.02, z + 0.24)), ring(0.98, 0.012, z, 60)]
    crab = M.join(ball((0, 0, 0.050), (0.062, 0.044, 0.026), 1), *(M.join(M.tube([(e * 0.050, 0.025, 0.05), (e * 0.090, 0.055, 0.075), (e * 0.065, 0.090, 0.085)], 0.014, sides=4), ball((e * 0.060, 0.100, 0.088), (0.022, 0.028, 0.014), 0), *(M.tube([(e * 0.050, y, 0.045), (e * 0.100, y - 0.01, 0.060), (e * 0.125, y - 0.015, 0.002)], 0.009, sides=3) for y in (-0.025, -0.005, 0.015)), M.strut((e * 0.018, 0.035, 0.065), (e * 0.020, 0.045, 0.095), 0.007, sides=3)) for e in (-1, 1)))
    return still(*s), [troop(lambda k: lobster(1.15) if k % 3 else yaw(crab, math.pi / 2) * 1.2, 13, 0.83, z, 1.0, 9)]


def boiledegg():
    """Four minutes exactly, and here come the soldiers."""
    z = -0.74
    s = [lathe([(0.24, z), (0.25, z + 0.03), (0.09, z + 0.08), (0.07, z + 0.24), (0.16, z + 0.34), (0.275, z + 0.46), (0.285, z + 0.62), (0.265, z + 0.62), (0.25, z + 0.48)], 26), ring(0.262, 0.016, z + 0.54, 28)]
    c = z + 0.70; egg = lambda h: 0.285 * math.sqrt(max(0, 1 - h * h)) * (1 - 0.10 * h); n = 28
    cut = [np.array([(egg(0.42) * math.cos(TAU * k / n), egg(0.42) * math.sin(TAU * k / n), c + 0.36 * 0.42 + 0.022 * (k % 2)) for k in range(n)])]
    s += [outward(M.skin([np.array([(egg(h) * math.cos(TAU * k / n), egg(h) * math.sin(TAU * k / n), c + 0.36 * h) for k in range(n)]) for h in (-0.98, -0.8, -0.5, -0.1, 0.25)] + cut + [cut[0] * (0.90, 0.90, 1), cut[0] * (0.86, 0.86, 1) - np.array([0, 0, 0.05])])), ball((0, 0, c + 0.13), (0.150, 0.150, 0.085), 2)]
    s += [M.tube([(0.10, -0.10, c + 0.17), (0.235, -0.215, c + 0.13), (0.265, -0.245, c - 0.02)], 0.055, sides=6, taper=lambda t: 1.0 + 0.4 * t - 0.3 * (1 - t))]
    lid = outward(M.skin([np.array([(egg(h) * math.cos(TAU * k / n), egg(h) * math.sin(TAU * k / n), 0.36 * h - 0.15 + (0.022 * (k % 2) if h < 0.43 else 0)) for k in range(n)]) for h in (0.42, 0.65, 0.85, 0.98)]))
    s += [M.place(lid, lean(158, 14), (0.42, 0.24, z + 0.20))]
    s += [M.place(M.join(box((-0.045, -0.035, -0.30), (0.045, 0.035, 0.24))), lean(-24, -9), (0.03, 0.07, c + 0.42)), M.place(M.join(ball((0, 0, 0), (0.062, 0.088, 0.022), 1), M.strut((0, 0.08, 0.004), (0, 0.42, 0.04), 0.026, 0.012, sides=4)), None, (-0.44, -0.20, z + 0.025))]
    s += [ring(0.60, 0.014, z, 44), ring(0.98, 0.014, z, 60)]
    def soldier(k):
        t = [box((-0.045, -0.028, 0.12), (0.045, 0.028, 0.38)), box((-0.050, -0.033, 0.355), (0.050, 0.033, 0.385)), *(M.tube([(e * 0.024, 0, 0.125), (e * 0.024, 0.055 * e + 0.02, 0.070), (e * 0.024, 0.065 * e, 0.006)], 0.020, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.045, 0, 0.27), (e * 0.075, -0.05 * e, 0.21), (e * 0.065, -0.085 * e + 0.02, 0.18)], 0.014, sides=3) for e in (-1, 1)), *(ball((e * 0.018, 0.030, 0.315), (0.009,) * 3, 0) for e in (-1, 1))]
        if k % 7 == 0: t += [lathe([(0.032, 0), (0.044, 0.030), (0.046, 0.095), (0.030, 0.115)], 9) + np.array([0, 0, 0.383]), M.strut((0.075, 0.05, 0.16), (0.075, 0.05, 0.60), 0.010, sides=4), box((0.075, -0.10, 0.50), (0.079, 0.05, 0.59))]
        elif k % 7 == 1: t += [M.place(lathe([(0.060, -0.030), (0.060, 0.030)], 11), None, (0, 0.085, 0.215)), M.strut((0.05, 0.04, 0.29), (0.01, 0.09, 0.25), 0.007, sides=3)]
        else: t += [M.strut((0.062, 0.0, 0.17), (0.075, -0.05, 0.47), 0.012, sides=4)]
        return M.join(*t)
    return still(*s), [troop(soldier, 14, 0.80, z, 1.0, 12)]


WORKING_SPECTACLES = {k: within(f) for k, f in {"Dinohall": dinohall, "Eggtooth": eggtooth, "Storybook": storybook, "Birdcage": birdcage, "Safarijeep": safarijeep, "Greenhouse": greenhouse, "Anatomy": anatomy, "Teslacoil": teslacoil,
                                               "Tophat": tophat, "Ark": ark, "Lobstercatch": lobstercatch, "Boiledegg": boiledegg}.items()}
