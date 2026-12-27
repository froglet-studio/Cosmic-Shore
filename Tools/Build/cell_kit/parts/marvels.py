"""TWELVE MORE NUCLEI made as those in spectacles.py are: a snake in a basket, a sword in a stone, a bulb being changed, a submarine, a rope bridge, some knitting, a magnifying
glass, a puzzle cube, a wine press, a golf green, a ship in a bottle and the top of a mountain."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import UP, walker
from .gatherings import cone
from .household import ball
from .inventions import stone
from .pastimes import yaw
from .places import lathe, ring
from .processions import horse, lean, person, still, troop, within
from .roundabouts import ears, legs
from .spectacles import perched
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi
ACROSS = np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]])


def snake(way, thick, hood=0.0):
    """A snake along a line, head at the end; `hood` spreads a cobra's neck, seen from the front."""
    way = np.asarray(way, float); d = way[-1] - way[-2]; d = d / np.linalg.norm(d); side = np.cross(d, (0, 0, 1.0))
    side = side / np.linalg.norm(side) if np.linalg.norm(side) > 1e-6 else np.array([1.0, 0, 0]); up = np.cross(side, d); p = way[-1]
    s = [M.tube(way, thick, sides=7, taper=lambda t: 0.25 + 0.85 * min(1.0, 4 * t)), M.place(body([(-0.2 * thick, 0.55 * thick, 0.50 * thick, 0), (0.7 * thick, 0.85 * thick, 0.55 * thick, 0), (1.9 * thick, 0.45 * thick, 0.32 * thick, 0)], 8), np.column_stack([side, d, up]), p)]
    s += [M.strut(p + d * 1.8 * thick, p + d * 2.7 * thick + e * 0.35 * thick * side, 0.10 * thick, sides=3) for e in (-1, 1)] + [ball(p + d * 0.9 * thick + up * 0.42 * thick + e * 0.5 * thick * side, (0.17 * thick,) * 3, 0) for e in (-1, 1)]
    if hood:
        q = way[-3] * 0.75 + way[-2] * 0.25
        s.append(M.place(ball((0, 0, 0), (hood, 0.32 * thick, 1.5 * hood), 1), np.column_stack([side, np.cross((0, 0, 1.0), side), (0, 0, 1.0)]), q))
    return M.join(*s)


def snakecharmer():
    """He only knows the one tune, and it only knows the one dance."""
    z = -0.64
    s = [lathe([(0.17, z), (0.25, z + 0.12), (0.27, z + 0.26), (0.22, z + 0.38), (0.195, z + 0.38), (0.23, z + 0.26)], 22)] + [ring(r, 0.022, z + h, 26) for r, h in ((0.19, 0.03), (0.225, 0.09), (0.255, 0.15), (0.272, 0.21), (0.268, 0.28), (0.24, 0.345), (0.215, 0.385))]
    s += [snake([(0.07 * math.cos(9 * q) * (1 - q), 0.07 * math.sin(9 * q) * (1 - q) + 0.075 * math.sin(6 * q), z + 0.22 + 0.98 * q) for q in np.linspace(0, 1, 26)] + [(0.0, 0.03, z + 1.245), (0, 0.10, z + 1.26)], 0.105, 0.15)]
    s += [M.place(M.join(lathe([(0.25, -0.02), (0.25, 0.02), (0.05, 0.05)], 20), ball((0, 0, 0.06), (0.03,) * 3, 1)), lean(8, 62), (-0.36, -0.10, z + 0.23))]
    man = M.join(*person(0.03, 0.02), lathe([(0.030, 0.185), (0.052, 0.200), (0.050, 0.228), (0.020, 0.245)], 9) + np.array([0, 0.026, 0]), *(M.tube([(e * 0.015, 0.0, 0.03), (e * 0.095, 0.05, 0.035), (e * 0.02, 0.095, 0.022)], 0.034, sides=5) for e in (-1, 1)), M.tube([(0, 0.055, 0.170), (0, 0.13, 0.13), (0, 0.20, 0.10)], 0.012, sides=5), ball((0, 0.125, 0.133), (0.024, 0.030, 0.024), 1), lathe([(0.012, 0), (0.026, 0.03)], 8) @ lean(-115, 0).T + np.array([0, 0.195, 0.103]))
    s += [yaw(man * 1.7, math.pi, (0, 0.62, z)), box((-0.17, 0.48, z - 0.008), (0.17, 0.78, z + 0.004)), ring(0.98, 0.013, z, 60)]
    def small(k):
        if k % 4 == 3: return M.join(walker(None, 1.2), lathe([(0.10, 0.355), (0.12, 0.385), (0.09, 0.385)], 12), *(ball(on(0.055, a, 0.40), (0.032,) * 3, 1) for a in np.arange(4) * TAU / 4))
        return snake([(0.050 * math.sin(15 * q), -0.22 + 0.36 * q, 0.022 + 0.17 * max(0, q - 0.72) / 0.28) for q in np.linspace(0, 1, 20)] + [(0.028, 0.18, 0.20)], 0.042, 0.050)
    return still(*s), [troop(small, 13, 0.83, z, 1.1, 10)]


def swordinstone():
    """Everybody has had a go. The boy only wanted to borrow it."""
    z = -0.62; rng = np.random.default_rng(12)
    s = [stone((0, 0, z + 0.17), (0.40, 0.36, 0.24), 60, rng), stone((0.33, 0.20, z + 0.05), (0.17, 0.14, 0.10), 34, rng), stone((-0.36, -0.14, z + 0.05), (0.15, 0.17, 0.10), 34, rng)]
    c = z + 0.34; tilt = lean(0, 7)
    blade_ = outward(M.skin([np.array([(0, w, h), (t, 0, h), (0, -w, h), (-t, 0, h)]) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]) for w, t, h in ((0.058, 0.018, -0.12), (0.066, 0.020, 0.62))]))
    hilt = [M.tube([(-0.21, 0, 0.66), (-0.12, 0, 0.635), (0, 0, 0.63), (0.12, 0, 0.635), (0.21, 0, 0.66)], 0.048, sides=6), *(ball((e * 0.22, 0, 0.665), (0.035,) * 3, 1) for e in (-1, 1)), lathe([(0.026, 0.64), (0.032, 0.74), (0.026, 0.84)], 9), *(ring(0.030, 0.012, h, 12) for h in (0.68, 0.72, 0.76, 0.80)), ball((0, 0, 0.88), (0.050,) * 3, 1)]
    s += [M.place(M.join(blade_, *hilt), tilt, (0, 0, c))] + [M.strut(on(0.05, a, c + 0.01), on(0.24, a + 0.2, c - 0.035), 0.012, sides=3) for a in np.arange(5) * TAU / 5]
    s += [ring(0.58, 0.013, z, 44), ring(0.98, 0.013, z, 60)] + [M.join(M.strut(on(0.55, a, z), on(0.55, a, z + 0.62), 0.016, sides=4), outward(M.skin([np.array([on(0.55, a, z + 0.60) + d, on(0.55, a, z + 0.40) + d, on(0.55, a, z + 0.46) + d + on(0.10, a + math.pi / 2), on(0.55, a, z + 0.40) + d + on(0.19, a + math.pi / 2), on(0.55, a, z + 0.60) + d + on(0.19, a + math.pi / 2)]) for d in (-0.005 * on(1, a), 0.005 * on(1, a))]))) for a in np.arange(4) * TAU / 4 + 0.6]
    def knight(k):
        if k % 5 == 4: return walker(None, 0.9)
        kn = M.join(walker(None, 1.3), lathe([(0.052, 0.285), (0.056, 0.335), (0.038, 0.375), (0.006, 0.390)], 9) + np.array([0, 0.020, 0]), box((-0.030, 0.066, 0.318), (0.030, 0.080, 0.326)))
        if k % 5 == 0: return M.join(kn, *(blade((0, 0.02 - 0.012 * j, 0.385), (0, -0.05 - 0.03 * j, 0.45 - 0.03 * j), 0.022, (0, 0, 0.03), (1.0, 0, 0), 0.008, 5) for j in range(3)), M.strut((0.075, 0.07, 0.0), (0.075, 0.07, 0.60), 0.011, sides=4))
        shield = outward(M.slab(np.array([(-0.055, 0.06), (0, 0.075), (0.055, 0.06), (0.050, -0.02), (0, -0.085), (-0.050, -0.02)])[::-1], 0.012))
        return M.join(kn, M.place(shield, ACROSS, (-0.080, 0.03, 0.19)))
    return still(*s), [troop(knight, 15, 0.80, z, 1.0, 7)]


def lightbulb():
    """How many does it take? So far, nineteen."""
    z = -0.86
    s, c = [], z + 1.06
    glass = [(0.120, -0.30), (0.150, -0.22), (0.265, -0.06), (0.325, 0.12), (0.310, 0.28), (0.215, 0.42), (0.08, 0.485), (0.01, 0.49)]
    for a in np.arange(14) * TAU / 14: s.append(M.tube([on(r, a, c + h) for r, h in glass], 0.013, sides=3))
    s += [ring(r, 0.012, c + h, 40) for r, h in ((0.325, 0.12), (0.265, -0.06), (0.235, 0.40), (0.150, -0.22))]
    s += [lathe([(0.03, c - 0.62), (0.06, c - 0.58), (0.115, c - 0.55), (0.118, c - 0.31), (0.128, c - 0.30), (0.120, c - 0.29)], 18)] + [M.tube([on(0.124, b, c - 0.54 + 0.032 * b / TAU) for b in np.linspace(0, TAU * 6.4, 104)], 0.022, sides=4)]
    s += [lathe([(0.045, c - 0.30), (0.030, c - 0.12), (0.020, c - 0.10)], 8)] + [M.tube([(e * 0.02, 0, c - 0.12), (e * 0.07, 0, c + 0.02), (e * 0.13, 0, c + 0.16)], 0.013, sides=4) for e in (-1, 1)] + [M.tube([(-0.13 + 0.26 * q, 0.036 * math.sin(TAU * 9 * q), c + 0.16 + 0.036 * math.cos(TAU * 9 * q) + 0.05 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 72)], 0.014, sides=3)]
    s += [lathe([(0.20, z), (0.20, z + 0.05), (0.13, z + 0.10), (0.13, c - 0.60), (0.05, c - 0.60)], 18)]
    ladder = lambda a: [M.strut(on(0.62, a + e * 0.10, z), on(0.36, a + e * 0.14, z + 1.02), 0.018, sides=4) for e in (-1, 1)] + [M.strut(on(0.62 - 0.26 * q, a - 0.10 - 0.04 * q, z + 1.02 * q), on(0.62 - 0.26 * q, a + 0.10 + 0.04 * q, z + 1.02 * q), 0.012, sides=4) for q in np.linspace(0.08, 0.95, 10)]
    for k, a in enumerate((0.3, 2.4, 4.5)):
        s += ladder(a) + [yaw(M.join(*person(0.12, 0.03, "cap" if q < 0.5 else None), *(M.tube([(e * 0.02, 0, 0.12), (e * 0.028, 0.03, 0.065), (e * 0.028, 0.0 if e > 0 else 0.02, 0.0 if e > 0 else 0.03)], 0.024, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.03, 0.03, 0.215), (e * 0.05, 0.075, 0.25), (e * 0.045, 0.10, 0.30)], 0.015, sides=3) for e in (-1, 1))) * 1.1, a + math.pi / 2, on(0.62 - 0.26 * q + 0.055, a, z + 1.02 * q)) for q in ((0.12, 0.52, 0.88) if k != 1 else (0.30, 0.72))]
    s += [ring(0.68, 0.013, z, 44), ring(0.98, 0.013, z, 60)]
    moth = lambda k: M.join(M.strut((0, -0.05, 0), (0, 0.055, 0), 0.026, sides=6), *(blade((e * 0.010, 0.025, 0), (e * 0.115, 0.045 - 0.06 * j, 0.05 * math.sin(3 * k) + 0.02), 0.045, (0, 0, 0.012), (0, 1.0, 0), 0.007, 4) for e in (-1, 1) for j in (0, 1)), *(M.strut((e * 0.006, 0.05, 0.005), (e * 0.026, 0.090, 0.015), 0.005, sides=3) for e in (-1, 1)))
    def crew(k):
        if k % 3 == 2: return M.join(walker("cap", 1.2), M.strut((0.07, -0.22, 0.24), (0.07, 0.26, 0.24), 0.012, sides=3), M.strut((0.115, -0.22, 0.24), (0.115, 0.26, 0.24), 0.012, sides=3), *(M.strut((0.07, y, 0.24), (0.115, y, 0.24), 0.010, sides=3) for y in np.linspace(-0.18, 0.22, 7)))
        return walker("cap" if k % 2 else None, 1.2)
    return still(*s), [troop(crew, 12, 0.83, z, 1.0, 8), troop(moth, 11, 0.62, 0.42, 1.1, -24, lean(12, 9), bank=0.3, hop=0.12)]


def submarine():
    """Up periscope. That is a duck."""
    z = -0.06
    s = [body([(-0.74, 0.03, 0.03, z), (-0.62, 0.10, 0.11, z), (-0.40, 0.19, 0.20, z), (0.0, 0.23, 0.24, z), (0.36, 0.21, 0.22, z), (0.58, 0.13, 0.14, z), (0.68, 0.04, 0.05, z)], 16)]
    s += [M.place(lathe([(0.17, 0), (0.155, 0.22), (0.165, 0.23), (0.165, 0.25)], 16), np.diag([0.62, 1.0, 1.0]), (0, 0.02, z + 0.19)), M.tube([(0, 0.04, z + 0.42), (0, 0.04, z + 0.70), (0, 0.075, z + 0.74), (0, 0.13, z + 0.74)], 0.030, sides=7), M.strut((0, 0.125, z + 0.74), (0, 0.15, z + 0.74), 0.046, sides=8), M.strut((0.03, -0.06, z + 0.42), (0.03, -0.06, z + 0.66), 0.010, sides=4)]
    s += [M.join(M.place(lathe([(0.034, 0), (0.060, 0), (0.060, 0.022), (0.034, 0.022)], 14), ACROSS if e > 0 else np.array([[0, 0, -1.0], [-1.0, 0, 0], [0, 1.0, 0]]), (e * (0.215 - 0.03 * abs(y)), y, z + 0.05)), ball((e * (0.215 - 0.03 * abs(y)), y, z + 0.05), (0.018, 0.040, 0.040), 1)) for e in (-1, 1) for y in (-0.30, -0.10, 0.10, 0.30)]
    s += [M.tube([(0.236 * math.cos(b), y, z + 0.245 * math.sin(b)) for b in np.linspace(0, TAU, 25)], 0.012, sides=3) for y in (-0.20, 0.0, 0.20)]
    s += [outward(M.skin([np.array([(e * 0.02, -0.58, z + h * 0.08), (e * 0.02, -0.70, z + h * 0.08), (e * 0.02, -0.74, z + h * 0.27), (e * 0.02, -0.64, z + h * 0.27)]) for e in (-1, 1)])) for h in (-1, 1)] + [outward(M.skin([np.array([(e * 0.07, -0.56, z + q), (e * 0.07, -0.70, z + q), (e * 0.27, -0.73, z + q), (e * 0.27, -0.63, z + q)]) for q in (-0.012, 0.012)])) for e in (-1, 1)]
    s += [M.strut((0, -0.74, z), (0, -0.82, z), 0.035, sides=6)] + [blade((0, -0.79, z), (0.17 * math.cos(a), -0.79, z + 0.17 * math.sin(a)), 0.050, (0, 0, 0), (-0.8 * math.sin(a), 0.6, 0.8 * math.cos(a)), 0.012, 5) for a in np.arange(4) * TAU / 4]
    f = -0.72
    s += [M.join(*(M.tube([on(r, a, f) + np.array([0.05 * math.sin(3 * q + a), 0.04 * math.cos(4 * q), 0]) * q + np.array([0, 0, 0.36 * q * (0.7 + 0.3 * math.sin(7 * a))]) for q in np.linspace(0, 1, 6)], 0.030, 0.010, sides=4, taper=lambda t: 1.2 - 0.9 * t) for r in (0.55, 0.62))) for a in np.arange(9) * TAU / 9 + 0.2] + [ring(0.80, 0.014, f, 50)]
    s += [M.join(*person(0.0, 0.02, "cap")) * 1.1 + np.array([0, -0.03, z + 0.44])]
    rng = np.random.default_rng(3)
    s += [ball((rng.uniform(-0.05, 0.05), -0.88 + rng.uniform(-0.05, 0.05), z + 0.07 * k + 0.05), (0.022 + 0.006 * (k % 3),) * 3, 1) for k in range(7)]
    swim = body([(-0.10, 0.010, 0.014, 0), (-0.03, 0.026, 0.046, 0), (0.05, 0.026, 0.044, 0), (0.10, 0.008, 0.012, 0)], 7)
    swim = M.join(swim, outward(M.skin([np.array([(e * 0.006, -0.085, 0), (e * 0.006, -0.155, 0.055), (e * 0.006, -0.130, 0), (e * 0.006, -0.155, -0.055)]) for e in (-1, 1)])), outward(M.skin([np.array([(e * 0.005, 0.04, 0.035), (e * 0.005, -0.04, 0.085), (e * 0.005, -0.05, 0.035)]) for e in (-1, 1)])))
    duck = M.join(body([(-0.12, 0.012, 0.012, 0.075), (-0.06, 0.055, 0.045, 0.045), (0.03, 0.058, 0.050, 0.040), (0.09, 0.024, 0.026, 0.055)], 8), ball((0, 0.075, 0.125), (0.036, 0.040, 0.036), 1), cone((0, 0.105, 0.120), (0, 0.160, 0.112), 0.018, 5))
    diver = M.join(M.tube([(0, -0.10, 0), (0, 0.02, 0.005), (0, 0.08, 0.01)], 0.050, sides=6), ball((0, 0.115, 0.02), (0.034,) * 3, 1), M.strut((0, -0.05, 0.045), (0, 0.06, 0.05), 0.034, sides=6), *(M.join(M.tube([(e * 0.02, -0.10, 0), (e * 0.03, -0.17, -0.02 * e), (e * 0.03, -0.23, 0.02 * e)], 0.024, sides=4), blade((e * 0.03, -0.23, 0.02 * e), (e * 0.035, -0.31, 0.03 * e), 0.028, (0, 0, 0), (1.0, 0, 0), 0.008, 4), M.tube([(e * 0.03, 0.07, 0), (e * 0.06, 0.13, -0.02), (e * 0.04, 0.18, -0.01)], 0.016, sides=3)) for e in (-1, 1)))
    return still(*s), [troop(lambda k: swim * (0.8 + 0.35 * (k % 3)), 15, 0.76, -0.30, 1.2, 19, lean(8, -7), hop=0.12), troop(lambda k: diver * 1.15 if k % 3 == 0 else swim * 0.8, 9, 0.66, 0.30, 1.2, -13, lean(-7, 9), hop=0.10), troop(lambda k: duck * 1.1, 7, 0.60, 0.70, 1.0, 9)]


def ropebridge():
    """It said four at a time. It did not say four what."""
    z = -0.70; rng = np.random.default_rng(41); s = []
    for e in (-1, 1):
        rows = [np.array([on(r * rng.uniform(0.86, 1.10), TAU * k / 11, z + h) * (0.62, 1.0, 1.0) + (e * 0.66, 0, 0) for k in range(11)]) for r, h in ((0.30, 0), (0.25, 0.26), (0.27, 0.50), (0.23, 0.74), (0.26, 0.80))]
        s += [outward(M.skin(rows))] + [M.strut((e * 0.50, d, z + 0.76), (e * 0.50, d, z + 1.10), 0.034, sides=6) for d in (-0.13, 0.13)] + [M.strut((e * 0.50, -0.17, z + 1.07), (e * 0.50, 0.17, z + 1.07), 0.024, sides=5)]
        s += [M.join(M.strut((e * 0.70, 0.12, z + 0.78), (e * 0.70, 0.12, z + 0.90), 0.024, sides=5), *(cone((e * 0.70, 0.12, z + 0.86 + 0.09 * j), (e * 0.70, 0.12, z + 1.06 + 0.09 * j), 0.095 - 0.022 * j, 7) for j in range(3)))]
    sag = lambda x: z + 0.80 - 0.17 * (1 - (x / 0.50) ** 2)
    xs = np.linspace(-0.50, 0.50, 25)
    s += [M.tube([(x, d, sag(x)) for x in xs], 0.013, sides=4) for d in (-0.085, 0.085)] + [M.tube([(x, d * (1 + 0.5 * (x / 0.5) ** 2), sag(x) + 0.17 + 0.10 * (x / 0.5) ** 2) for x in xs], 0.013, sides=4) for d in (-0.095, 0.095)]
    s += [box((x - 0.013, -0.10, sag(x) + 0.004), (x + 0.013, 0.10, sag(x) + 0.018)) for i, x in enumerate(xs) if i not in (9, 17)] + [M.strut((x, d, sag(x)), (x, d * 1.1, sag(x) + 0.17 + 0.10 * (x / 0.5) ** 2), 0.007, sides=3) for x in xs[::2] for d in (-0.088, 0.088)]
    donkey = M.join(*horse(False)) * 0.55
    for x, who in ((-0.40, walker("cap", 0.95)), (-0.20, M.join(donkey, box((-0.06, -0.05, 0.13), (0.06, 0.04, 0.20)))), (0.03, walker(None, 0.95)), (0.27, M.join(walker("cap", 0.95), box((-0.045, -0.075, 0.12), (0.045, -0.022, 0.21))))):
        s += [yaw(who, -math.pi / 2, (x, 0, sag(x) + 0.018))]
    s += [M.tube([(-0.30 + 0.06 * q, 0.55 * q, z + 0.012) for q in np.linspace(-1.5, 1.5, 9)][1:-1], 0.10, 0.010, up=(0, 0, 1.0), sides=4), M.tube([(0.05 + 0.10 * math.sin(3 * q), 0.55 * q, z + 0.015) for q in np.linspace(-1.5, 1.5, 15)], 0.14, 0.010, up=(0, 0, 1.0), sides=4), ring(0.98, 0.013, z, 60)]
    croc = M.join(body([(-0.26, 0.006, 0.010, 0.030), (-0.12, 0.028, 0.026, 0.036), (0.0, 0.046, 0.032, 0.040), (0.10, 0.034, 0.026, 0.042), (0.15, 0.030, 0.020, 0.044), (0.27, 0.016, 0.010, 0.036)], 8), *(M.strut((0, y, 0.062), (0, y - 0.01, 0.085), 0.014, sides=3) for y in np.linspace(-0.16, 0.06, 7)), *(M.join(ball((e * 0.018, 0.135, 0.068), (0.012,) * 3, 0), *(M.tube([(e * 0.036, y, 0.035), (e * 0.075, y + 0.01, 0.030), (e * 0.080, y + 0.035, 0.004)], 0.016, sides=4) for y in (-0.08, 0.06))) for e in (-1, 1)))
    vulture = lambda k: perched(0.03 + 0.02 * math.sin(k)) * 1.5
    return still(*s), [troop(lambda k: croc * 1.1, 9, 0.80, z, 1.0, 8), troop(vulture, 7, 0.60, 0.72, 1.0, -15, lean(8, 6), bank=0.3)]


def knittingball():
    """It was going to be a scarf. It is still going to be a scarf."""
    z = -0.62; c = np.array([0, 0, z + 0.36]); rng = np.random.default_rng(23); s = [ball(c, (0.335,) * 3, 2)]
    for k in range(11):
        n = rng.normal(size=3); n /= np.linalg.norm(n); a = np.cross(n, (0.3, 0.5, 0.8)); a /= np.linalg.norm(a); b = np.cross(n, a)
        for o in (-0.055, 0.0, 0.055):
            r = math.sqrt(0.352 ** 2 - o * o); s.append(M.tube([c + n * o + r * (a * math.cos(t) + b * math.sin(t)) for t in np.linspace(0, TAU, 25)], 0.040, sides=4))
    for e in (-1, 1):
        a, b = np.array([e * -0.42, 0.24 * e, z + 0.12]), np.array([e * 0.46, -0.20 * e, z + 1.10]); d = (b - a) / np.linalg.norm(b - a)
        s += [M.strut(a + 0.05 * d, b, 0.032, sides=7), cone(a + 0.05 * d, a - 0.05 * d, 0.016, 7), ball(b, (0.055,) * 3, 1)]
    w = 0.16; cols = 9
    way = lambda q: np.array([0.30 + 0.35 * q, -0.30 - 0.22 * q, z + 0.80 - 1.25 * q + 0.50 * q * q])
    s += [M.tube([way(q) + np.array([0.5 * d, 0.8 * d, 0]) + np.array([0.014 * math.sin(j * math.pi + d * 60), 0, 0.0]) for j, q in enumerate(np.linspace(0, 1, 30))], 0.034, sides=4) for d in np.linspace(-w, w, cols)]
    s += [M.tube([way(1.0) + np.array([0.5 * w, 0.8 * w, 0]), (0.62, 0.22, z + 0.02), (0.42, 0.50, z + 0.02), (0.05, 0.58, z + 0.02), (-0.20, 0.40, z + 0.02), (-0.22, 0.20, z + 0.10)], 0.026, sides=4), ring(0.98, 0.013, z, 60)]
    cat = M.join(body([(-0.12, 0.022, 0.026, 0.115), (-0.03, 0.040, 0.042, 0.115), (0.07, 0.032, 0.036, 0.115)], 8), ball((0, 0.115, 0.165), (0.044, 0.040, 0.038), 1), *ears(0.110, 0.190, 0.018, 0.036, 0.018, 3), *legs(((0.055, -0.085), 0.024), 0.10, 0.004, 0.018, 0.035), M.tube([(0, -0.12, 0.125), (0, -0.17, 0.17), (0.01, -0.18, 0.25), (0.03, -0.16, 0.30)], 0.016, sides=4))
    wool = M.join(ball((0, 0, 0), (0.060,) * 3, 1), *(M.tube([0.063 * np.array([math.cos(t) * math.cos(q), math.cos(t) * math.sin(q), math.sin(t)]) for t in np.linspace(0, TAU, 13)], 0.012, sides=3) for q in (0.2, 1.2, 2.2)))
    def one(k):
        if k % 3 == 1: return M.join(cat * 1.3, wool + np.array([0, 0.26, 0.06]))
        if k % 3 == 2: return cat * 0.85
        return M.join(cat * 1.3, M.tube([(0, 0.20, 0.19), (0.03, 0.10, 0.27), (0.08, -0.05, 0.10), (0.03, -0.25, 0.02), (-0.03, -0.33, 0.02)], 0.012, sides=3))
    return still(*s), [troop(one, 13, 0.80, z, 1.0, 11)]


def magnifier():
    """It has got six legs. It has got a hat on. No, that is Colin."""
    z = -0.70; tilt = lean(-38, 0); c = np.array([0, 0.04, z + 0.98])
    glass = [M.tube([(0.42 * math.cos(t), 0.42 * math.sin(t), 0) for t in np.linspace(0, TAU, 49)], 0.055, sides=8), M.tube([(0, -0.44, 0), (0, -0.52, 0)], 0.045, sides=8), M.tube([(0, -0.52, 0), (0, -0.60, 0), (0, -0.80, 0), (0, -0.98, 0)], 0.085, sides=9, taper=lambda t: 0.85 + 0.35 * math.sin(math.pi * t)), ball((0, -0.99, 0), (0.046,) * 3, 1)]
    glint = [M.tube([(0.31 * math.cos(t), 0.31 * math.sin(t), 0.0) for t in np.linspace(1.9, 2.75, 9)], 0.026, 0.010, sides=4), M.tube([(0.31 * math.cos(t), 0.31 * math.sin(t), 0.0) for t in np.linspace(3.0, 3.2, 4)], 0.026, 0.010, sides=4)]
    s = [M.place(M.join(*glass, *glint), tilt, c)]
    bug = M.join(body([(-0.20, 0.03, 0.03, 0.12), (-0.10, 0.110, 0.095, 0.13), (0.03, 0.120, 0.100, 0.13), (0.10, 0.060, 0.060, 0.13)], 10), ball((0, 0.145, 0.13), (0.062, 0.050, 0.050), 1), M.tube([(0, y, 0.13 + h) for y, h in ((-0.20, 0.035), (-0.10, 0.100), (0.03, 0.106), (0.10, 0.068))], 0.010, sides=3), *(ball((e * x, y, h), (0.026, 0.026, 0.014), 1) for e in (-1, 1) for x, y, h in ((0.055, -0.10, 0.205), (0.065, 0.01, 0.210))), *(M.join(M.tube([(e * 0.10, y, 0.11), (e * 0.19, y + 0.5 * y, 0.14), (e * 0.24, y + 0.8 * y, 0.0)], 0.018, sides=4)) for e in (-1, 1) for y in (-0.11, -0.01, 0.075)), *(M.tube([(e * 0.02, 0.185, 0.15), (e * 0.06, 0.25, 0.20), (e * 0.10, 0.28, 0.17)], 0.010, sides=3) for e in (-1, 1)))
    s += [yaw(bug * 1.25, 0.25, (0, 0.08, z)), blade((0.05, 0.62, z + 0.0), (0.02, -0.02, z + 0.012), 0.26, (0, 0, 0.004), (1.0, 0, 0), 0.008, 7), ring(0.98, 0.013, z, 60)]
    ant = M.join(ball((0, -0.075, 0.060), (0.032, 0.046, 0.030), 1), ball((0, -0.010, 0.055), (0.020, 0.028, 0.019), 1), ball((0, 0.050, 0.062), (0.028, 0.028, 0.024), 1), *(M.join(*(M.tube([(e * 0.012, y, 0.052), (e * 0.052, y * 1.6, 0.075), (e * 0.072, y * 2.4, 0.003)], 0.008, sides=3) for y in (-0.022, 0.0, 0.020)), M.tube([(e * 0.010, 0.070, 0.075), (e * 0.028, 0.095, 0.110), (e * 0.036, 0.130, 0.095)], 0.006, sides=3)) for e in (-1, 1)))
    crawler = M.join(*(ball((0, 0.052 * j - 0.16, 0.036 + 0.030 * (1 + math.sin(1.25 * j))), (0.036,) * 3, 1) for j in range(7)), *(M.strut((e * 0.012, 0.155, 0.10), (e * 0.028, 0.175, 0.145), 0.006, sides=3) for e in (-1, 1)))
    snail = M.join(M.tube([(0, -0.13, 0.012), (0, 0.02, 0.018), (0, 0.10, 0.030), (0, 0.125, 0.075)], 0.036, sides=6), M.place(lathe([(0.012, -0.034), (0.058, -0.026), (0.075, 0), (0.058, 0.026), (0.012, 0.034)], 12), ACROSS, (0, -0.02, 0.095)), *(M.strut((e * 0.008, 0.125, 0.085), (e * 0.020, 0.145, 0.135), 0.006, sides=3) for e in (-1, 1)))
    look = M.join(walker("cap", 1.2), M.place(M.join(M.tube([(0.042 * math.cos(t), 0.042 * math.sin(t), 0) for t in np.linspace(0, TAU, 13)], 0.010, sides=4), M.strut((0, -0.044, 0), (0, -0.095, 0), 0.012, sides=4)), lean(60, 0), (0.03, 0.125, 0.235)))
    cast = (look, ant * 1.3, ant * 1.3, ant * 1.3, crawler * 1.2, snail * 1.3)
    return still(*s), [troop(lambda k: cast[k % 6], 18, 0.81, z, 1.0, 8)]


def puzzlecube():
    """There is a boy who does it in nine seconds. Nobody likes him."""
    z = -0.10; u = 0.235; s = []
    def cubie(i, j, k):
        c = np.array([i, j, k]) * u; h = u * 0.475; b = 0.80
        faces = [box(c - h, c + h)]
        for ax in range(3):
            if (i, j, k)[ax]:
                e = (i, j, k)[ax]; lo, hi = c - h * b, c + h * b; lo[ax], hi[ax] = sorted((c[ax] + e * h, c[ax] + e * (h + 0.016 + 0.014 * ((i + 2 * j + 5 * k) % 3)))); faces.append(box(lo, hi))
        return M.join(*faces)
    tall = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1.0]]); a = 0.62; top = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])
    body_ = [M.place(cubie(i, j, k), top if k == 1 else tall) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if (i, j, k) != (0, 0, 0) and not (k == 0 and i == 0 and j == 0)]
    s += [M.place(M.join(*body_), lean(20, -16), (0, 0, z + 0.10))]
    f = -0.74
    s += [lathe([(0.20, f), (0.18, f + 0.03), (0.05, f + 0.07), (0.05, f + 0.24), (0.12, f + 0.30)], 16), ring(0.52, 0.013, f, 40), ring(0.98, 0.013, f, 60)]
    small = M.join(*(box(np.array([i, j, k]) * 0.036 - 0.0165, np.array([i, j, k]) * 0.036 + 0.0165) for i in (-1, 0, 1) for j in (-1, 0, 1) for k in (-1, 0, 1) if abs(i) + abs(j) + abs(k) > 1))
    def solver(k): return M.join(walker("cap" if k % 2 else None, 1.25), M.place(small * 0.8, lean(20 * k, 31 * k), (0, 0.125, 0.215))) if k % 3 else M.join(walker(None, 1.25), *(M.tube([(e * 0.035, 0.02, 0.27), (e * 0.075, 0.03, 0.31), (e * 0.035, 0.035, 0.355)], 0.016, sides=3) for e in (-1, 1)))
    piece = lambda k: M.place(M.join(box((-0.045,) * 3, (0.045,) * 3), box((-0.034, -0.034, 0.045), (0.034, 0.034, 0.058)), box((0.045, -0.034, -0.034), (0.058, 0.034, 0.034))), lean(40 * k, 67 * k))
    return still(*s), [troop(solver, 14, 0.82, f, 1.0, 9), troop(piece, 11, 0.76, 0.36, 1.1, -14, lean(11, 8), hop=0.14)]


def winepress():
    """Socks off. It will be ready in four years."""
    z = -0.60; n = 22
    s = [M.join(*(outward(M.skin([np.array([on(r0, a - 0.135, z + h), on(r0, a + 0.135, z + h), on(r0 - 0.03, a + 0.135, z + h), on(r0 - 0.03, a - 0.135, z + h)]) for r0, h in ((0.44, 0.0), (0.50, 0.40))])) for a in np.arange(n) * TAU / n))] + [ring(0.455 + 0.05 * q, 0.026, z + 0.42 * q, 48, 0.040) for q in (0.22, 0.75)] + [lathe([(0.41, z + 0.02), (0.44, z + 0.20)], 30)]
    rng = np.random.default_rng(6)
    s += [ball(on(0.42 * math.sqrt((i + 0.5) / 64), i * 2.39996, z + 0.215 + rng.uniform(0, 0.03)), (0.040,) * 3, 0) for i in range(64)]
    def treader(k): return M.join(*person(0.115, 0.03 * math.sin(k), "cap" if k % 2 else None), M.tube([(-0.020, 0, 0.115), (-0.024, 0.045, 0.085), (-0.022, 0.015, 0.035)], 0.024, sides=4), M.strut((0.020, 0, 0.115), (0.022, 0, 0.0), 0.024, sides=4), *(M.tube([(e * 0.03, 0.01, 0.205), (e * 0.07, 0.03, 0.23), (e * 0.075, 0.03, 0.29)], 0.015, sides=3) for e in (-1, 1)))
    s += [yaw(treader(k) * 1.55, a + 1.4, on(0.25, a, z + 0.23)) for k, a in enumerate(np.arange(5) * TAU / 5)] + [treader(7) * 1.6 + np.array([0, 0, z + 0.235])]
    s += [M.strut(on(0.45, -math.pi / 2, z + 0.09), on(0.60, -math.pi / 2, z + 0.075), 0.034, sides=6), M.tube([on(0.59, -math.pi / 2, z + 0.075), on(0.63, -math.pi / 2, z + 0.055), on(0.64, -math.pi / 2, z + 0.02)], 0.020, sides=4), lathe([(0.055, z), (0.070, z + 0.055), (0.060, z + 0.055)], 12) + np.array([0, -0.645, 0])]
    for a in (0.7, 2.44, 3.9, 5.5):
        s += [M.strut(on(0.62, a, z), on(0.62, a, z + 0.95), 0.022, sides=5)]
    posts = [on(0.62, a, z + 0.95) for a in (0.7, 2.44, 3.9, 5.5)]
    for i in range(4):
        p, q = posts[i], posts[(i + 1) % 4]
        vine = [p + (q - p) * t + np.array([0.02 * math.sin(20 * t), 0.02 * math.cos(17 * t), -0.10 * math.sin(math.pi * t)]) for t in np.linspace(0, 1, 13)]
        s += [M.tube(vine, 0.018, sides=4)] + [blade(vine[j], vine[j] + np.array([0.05 * math.cos(3 * j), 0.05 * math.sin(3 * j), 0.07]), 0.042, (0, 0, 0), (math.sin(3 * j), -math.cos(3 * j), 0), 0.008, 4) for j in range(1, 12, 2)]
        for j in (4, 8): s += [ball(vine[j] + on(0.030 * (1 - m / 9), m * 2.4, -0.035 - 0.016 * m), (0.021,) * 3, 0) for m in range(8)]
    s += [ring(0.98, 0.013, z, 60)]
    bunch = M.join(*(ball((0.034 * math.cos(2.4 * m) * (1 - m / 13), 0.034 * math.sin(2.4 * m) * (1 - m / 13), -0.018 * m), (0.021,) * 3, 0) for m in range(11)))
    def picker(k):
        if k % 4 == 3: return M.place(M.join(lathe([(0.075, -0.13), (0.098, -0.05), (0.098, 0.05), (0.075, 0.13)], 14), *(ring(r, 0.010, h, 18) for r, h in ((0.084, -0.10), (0.098, -0.04), (0.098, 0.04), (0.084, 0.10)))), ACROSS, (0, 0, 0.098))
        return M.join(walker("cap" if k % 2 else None, 1.2), lathe([(0.060, 0), (0.085, 0.085), (0.070, 0.085)], 11) + np.array([0, -0.075, 0.13]), *(ball((0.035 * math.cos(m), -0.075 + 0.035 * math.sin(m), 0.225), (0.026,) * 3, 0) for m in range(6))) if k % 4 != 1 else M.join(walker(None, 1.2), bunch + np.array([0.02, 0.11, 0.19]))
    return still(*s), [troop(picker, 14, 0.82, z, 1.0, 9)]


def golfgreen():
    """In a minute. In a minute. Oh, bad luck."""
    z = -0.44; rng = np.random.default_rng(18)
    a = np.arange(40) * TAU / 40; edge = 0.60 + 0.07 * np.sin(2 * a + 0.6) + 0.04 * np.cos(3 * a)
    hole = lambda r: np.column_stack([r * np.cos(a), r * np.sin(a), 0 * a])
    top = lambda q, h: np.column_stack([q * edge * np.cos(a), q * edge * np.sin(a), 0 * a + h])
    s = [outward(M.skin([top(1.05, z - 0.09), top(1.03, z - 0.03), top(0.94, z + 0.005), top(0.5, z + 0.03), hole(0.062) + (0, 0, z + 0.035), hole(0.052) + (0, 0, z + 0.035), hole(0.052) + (0, 0, z - 0.06)]))]
    s += [ring(0.060, 0.016, z + 0.038, 24), M.strut((0, 0, z - 0.05), (0, 0, z + 1.12), 0.018, sides=6), outward(M.skin([np.array([(0.0, e * 0.006, z + 1.10), (0.0, e * 0.006, z + 0.84), (0.40, e * 0.006, z + 0.97)]) for e in (-1, 1)]))]
    path = [(0.44 - 0.36 * q, -0.30 + 0.25 * q + 0.10 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 9)]
    s += [ball((0.078, -0.060, z + 0.066), (0.034,) * 3, 1), *(ball((x, y, z + 0.034), (0.008,) * 3, 0) for x, y in path[1:-1])]
    putter = M.join(*person(0.14, 0.05, "cap"), *(M.tube([(e * 0.022, 0, 0.145), (e * 0.045, 0.012, 0.075), (e * 0.042, 0, 0.005)], 0.028, sides=4) for e in (-1, 1)), M.strut((0.005, 0.13, 0.20), (0.03, 0.17, 0.015), 0.008, sides=4), box((0.015, 0.155, 0.0), (0.075, 0.180, 0.022)))
    s += [yaw(putter * 1.75, 0.9, (0.50, -0.42, z + 0.0)), yaw(M.join(*person(0.13, 0.12), *(M.tube([(e * 0.022, 0, 0.135), (e * 0.030, 0.045, 0.085), (e * 0.028, 0, 0.005)], 0.028, sides=4) for e in (-1, 1))) * 1.55, -1.1, (-0.36, -0.10, z + 0.02))]
    bag = M.join(lathe([(0.040, 0), (0.048, 0.02), (0.044, 0.22), (0.052, 0.24), (0.036, 0.24)], 10), *(M.join(M.strut((0.02 * math.cos(t), 0.02 * math.sin(t), 0.22), (0.035 * math.cos(t), 0.035 * math.sin(t), 0.34 + 0.02 * math.sin(5 * t)), 0.007, sides=3), ball((0.040 * math.cos(t), 0.040 * math.sin(t), 0.35 + 0.02 * math.sin(5 * t)), (0.018, 0.018, 0.014), 0)) for t in np.arange(6) * TAU / 6), M.tube([(0.045, 0, 0.05), (0.090, 0, 0.12), (0.045, 0, 0.20)], 0.012, sides=4))
    s += [M.place(bag * 1.5, lean(-6, 10), (-0.44, 0.24, z + 0.02)), ring(0.98, 0.012, z - 0.06, 60)]
    s += [M.join(M.strut(p, p + (0, 0, 0.10), 0.028, sides=5), *(ball(p + (0.05 * math.cos(t), 0.05 * math.sin(t), 0.17 + 0.03 * math.sin(3 * t)), (0.066,) * 3, 1) for t in np.arange(4) * TAU / 4), ball(p + (0, 0, 0.24), (0.070,) * 3, 1)) for p in (np.array([x, y, z]) for x, y in ((0.05, 0.50), (0.24, 0.42)))]
    buggy = M.join(box((-0.07, -0.12, 0.05), (0.07, 0.13, 0.10)), box((-0.07, -0.05, 0.10), (0.07, 0.02, 0.14)), box((-0.08, -0.12, 0.33), (0.08, 0.10, 0.345)), *(M.strut((e * 0.065, y, 0.10), (e * 0.065, 0.9 * y, 0.33), 0.008, sides=3) for e in (-1, 1) for y in (-0.11, 0.10)), *(M.place(lathe([(0.042, -0.014), (0.042, 0.014)], 10), ACROSS, (e * 0.080, y, 0.042)) for e in (-1, 1) for y in (-0.08, 0.09)), *(M.join(*person(0.0, 0.01, "cap")) + np.array([e * 0.034, -0.02, 0.14]) for e in (-1, 1)), M.place(bag * 0.75, None, (0.0, -0.145, 0.06)))
    def golfer(k):
        if k % 4 == 0: return buggy * 1.15
        if k % 4 == 2: return M.join(walker(None, 1.2), M.place(bag * 0.75, lean(0, -30), (0.05, -0.05, 0.10)))
        return M.join(walker("cap", 1.2), M.strut((0.06, 0.09, 0.15), (0.075, -0.12, 0.31), 0.008, sides=3), box((0.065, -0.135, 0.30), (0.100, -0.115, 0.32)))
    return still(*s), [troop(golfer, 14, 0.84, z - 0.06, 1.0, 9), troop(lambda k: ball((0, 0, 0), (0.030,) * 3, 1), 7, 0.70, 0.40, 1.0, -40, lean(17, 12), hop=0.12)]


def shipinabottle():
    """Nobody will say how."""
    z = -0.28; ax = np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]])                                                                      # the bottle lies along x
    prof = [(0.02, -0.60), (0.22, -0.60), (0.315, -0.56), (0.335, -0.48), (0.335, 0.26), (0.30, 0.36), (0.16, 0.47), (0.105, 0.54), (0.10, 0.70), (0.125, 0.71), (0.125, 0.76)]
    at = lambda r, t, x: np.array([x, r * math.cos(t), r * math.sin(t)]) + np.array([0, 0, z + 0.37])
    s = [M.tube([at(r, t, x) for r, x in prof], 0.011, sides=3) for t in np.arange(16) * TAU / 16] + [M.tube([at(r, t, x) for t in np.linspace(0, TAU, 37)], 0.013, sides=3) for r, x in ((0.335, -0.48), (0.335, -0.11), (0.335, 0.26), (0.105, 0.54), (0.125, 0.735))]
    s += [M.place(lathe([(0.088, 0.66), (0.098, 0.80), (0.10, 0.90), (0.085, 0.91)], 12), ax, (0, 0, z + 0.37))]
    s += [M.join(box((x - 0.045, -0.24, z - 0.05), (x + 0.045, 0.24, z + 0.03)), *(box((x - 0.045, e * 0.24 - 0.05 * (e < 0), z + 0.03), (x + 0.045, e * 0.24 + 0.05 * (e > 0), z + 0.16)) for e in (-1, 1))) for x in (-0.36, 0.14)]
    sea = lambda x, y: z + 0.225 + 0.016 * math.sin(16 * x + 3 * y)
    xs, ys = np.linspace(-0.53, 0.24, 26), 0.300
    s += [outward(M.skin([np.array([(x, -ys, sea(x, -ys)), (x, 0, sea(x, 0)), (x, ys, sea(x, ys)), (x, 0.8 * ys, z + 0.17), (x, -0.8 * ys, z + 0.17)]) for x in xs]))]
    o = np.array([-0.13, 0, z + 0.22])
    hull = []
    for x in np.linspace(-0.27, 0.28, 9):
        q = x / 0.28; w = 0.080 * (1 - max(0, q) ** 2.4) ** 0.5 if q < 1 else 0.004; w = max(w * (1 - 0.35 * max(0, -q) ** 3), 0.004); d = 0.105 + 0.055 * abs(q) ** 2.2
        hull.append(np.array([(x, -w, d), (x, -0.9 * w, 0.05), (x, -0.3 * w, 0.0), (x, 0.3 * w, 0.0), (x, 0.9 * w, 0.05), (x, w, d)]) + o)
    s += [outward(M.skin(hull)), box(o + (-0.27, -0.055, 0.15), o + (-0.17, 0.055, 0.19)), M.strut(o + (0.26, 0, 0.155), o + (0.37, 0, 0.21), 0.010, sides=4)]
    for x, top in ((-0.17, 0.36), (0.0, 0.42), (0.16, 0.37)):
        s += [M.strut(o + (x, 0, 0.09), o + (x, 0, top), 0.012, sides=4)]
        for i, (h0, h1, w) in enumerate(((0.145, 0.255, 0.115), (0.262, 0.340, 0.085)) + (((0.346, 0.395, 0.055),) if top > 0.4 else ())):
            rows = [np.array([o + (x + 0.012 + 0.038 * math.sin(math.pi * q) + d + (0.012 if y == 0 else 0), y, h0 + (h1 - h0) * q) for y in (-w * (1.05 - 0.15 * q), 0, w * (1.05 - 0.15 * q))]) for d in (0, 0.007) for q in np.linspace(0, 1, 5)]
            loop_ = [np.vstack([rows[j], rows[5 + j][::-1]]) for j in range(5)]
            s += [outward(M.skin(loop_)), M.strut(o + (x + 0.008, -w, h1), o + (x + 0.008, w, h1), 0.008, sides=3)]
        s += [box(o + (x - 0.060, -0.003, top - 0.008), o + (x, 0.003, top + 0.018))]
    s += [ring(0.99, 0.012, z - 0.05, 60)]
    gull = lambda k: perched(0.06 + 0.05 * math.sin(2 * k)) * 1.25
    def looker(k): return M.join(walker("cap" if k % 2 else None, 1.2), *([M.strut((0.0, 0.06, 0.30), (0.0, 0.16, 0.31), 0.026, sides=6)] if k % 3 == 0 else [])) if k % 5 else M.join(walker("cap", 1.2), M.strut((0.04, 0.09, 0.19), (0.05, 0.38, 0.27), 0.010, sides=3), M.tube([(0.05, 0.38, 0.27), (0.065, 0.42, 0.275), (0.045, 0.43, 0.28)], 0.008, sides=3))
    return still(*s), [troop(looker, 15, 0.86, z - 0.05, 1.0, 8), troop(gull, 9, 0.62, 0.62, 1.0, -18, lean(10, 7), bank=0.3, hop=0.07)]


def mountaintop():
    """Because it is there. Also there is a shop."""
    z = -0.72; rng = np.random.default_rng(77); n = 15
    high = lambda r, a: z + 1.18 * (1 - r / 0.60) ** 1.15 * (1 + 0.16 * math.sin(3 * a + 7 * r) * (r / 0.6)) if r < 0.60 else z
    rows = [np.array([on(r * (1 + 0.09 * math.sin(3 * TAU * k / n + 9 * r) + rng.uniform(-0.05, 0.05)), TAU * k / n, high(r, TAU * k / n)) for k in range(n)]) for r in (0.60, 0.50, 0.40, 0.30, 0.20, 0.11, 0.045)]
    s = [outward(M.skin(rows))]
    top = z + 1.18 * (1 - 0.045 / 0.6) ** 1.15
    s += [M.strut((0, 0, top - 0.05), (0, 0, top + 0.36), 0.014, sides=4), outward(M.skin([np.array([(0, e * 0.005, top + 0.35), (0, e * 0.005, top + 0.21), (0.10, e * 0.005 + 0.012, top + 0.215), (0.22, e * 0.005, top + 0.235), (0.22, e * 0.005, top + 0.345), (0.10, e * 0.005 + 0.012, top + 0.36)]) for e in (-1, 1)]))]
    def climber(k): return M.join(*person(0.12, 0.06, "cap"), M.tube([(-0.02, 0, 0.12), (-0.03, 0.065, 0.10), (-0.028, 0.055, 0.035)], 0.026, sides=4), M.tube([(0.02, 0, 0.12), (0.026, 0.01, 0.06), (0.026, -0.025, 0.0)], 0.026, sides=4), box((-0.038, -0.060, 0.125), (0.038, -0.010, 0.225)), M.strut((0.045, 0.10, 0.17), (0.060, 0.13, 0.02), 0.007, sides=3), *([M.strut((-0.04, 0.09, 0.22), (-0.045, 0.13, 0.34), 0.008, sides=3), M.tube([(-0.045, 0.09, 0.335), (-0.045, 0.13, 0.345), (-0.045, 0.17, 0.32)], 0.008, sides=3)] if k % 2 else []))
    trail = []
    for q in np.linspace(0, 1, 13):
        a, r = 0.5 + TAU * 1.55 * q, 0.565 - 0.515 * q; trail.append((on(r + 0.030, a, high(r, a) + 0.0), a))
    s += [yaw(climber(k) * (1.18 if k < 12 else 1.0), a, p) for k, (p, a) in enumerate(trail)]
    s += [M.tube([0.65 * p0 + 0.35 * p1 + np.array([0, 0, 0.13]) if q == 0 else 0.5 * (p0 + p1) * 1.03 + np.array([0, 0, 0.09]) if q == 1 else 0.35 * p0 + 0.65 * p1 + np.array([0, 0, 0.13]) for q in (0, 1, 2)], 0.008, sides=3) for (p0, _), (p1, _) in zip(trail, trail[1:])]
    for a, r in ((3.6, 0.66), (4.15, 0.70), (5.3, 0.67)):
        p = on(r, a, z); s += [yaw(M.join(outward(M.skin([np.array([(-0.085, y, 0), (0.085, y, 0), (0, y, 0.135)]) for y in (-0.09, 0.09)])), M.strut((0, -0.12, 0.135), (0, 0.12, 0.135), 0.008, sides=3)), a, p)]
    s += [ring(0.98, 0.013, z, 60)]
    goat = M.join(body([(-0.085, 0.024, 0.030, 0.125), (0, 0.040, 0.042, 0.122), (0.075, 0.028, 0.036, 0.135)], 8), M.tube([(0, 0.065, 0.145), (0, 0.105, 0.195)], 0.036, sides=5), body([(0.090, 0.017, 0.019, 0.210), (0.120, 0.019, 0.021, 0.206), (0.165, 0.011, 0.012, 0.188)], 6), *(M.tube([(e * 0.011, 0.100, 0.224), (e * 0.030, 0.075, 0.285), (e * 0.045, 0.020, 0.300), (e * 0.048, -0.020, 0.270)], 0.015, sides=4, taper=lambda t: 1.35 - 0.9 * t) for e in (-1, 1)), *legs(((0.055, -0.060), 0.022), 0.115, 0.004, 0.018, 0.025))
    eagle = lambda k: perched(0.03) * 1.6
    return still(*s), [troop(lambda k: goat * (1.3 if k % 3 else 0.85), 13, 0.83, z, 1.0, 8), troop(eagle, 5, 0.52, 0.56, 1.0, -16, lean(9, 6), bank=0.35)]


WORKING_MARVELS = {k: within(f) for k, f in {"Snakecharmer": snakecharmer, "Swordinstone": swordinstone, "Lightbulb": lightbulb, "Submarine": submarine, "Ropebridge": ropebridge, "Knittingball": knittingball, "Magnifier": magnifier,
                                             "Puzzlecube": puzzlecube, "Winepress": winepress, "Golfgreen": golfgreen, "Shipinabottle": shipinabottle, "Mountaintop": mountaintop}.items()}
