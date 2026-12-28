"""TWELVE MORE NUCLEI made as those in headliners.py are: a brass diver, a bagpiper, a steamroller, a set of clockwork teeth, a stegosaurus,
a mermaid on her rock, a harpist, a piggy bank, a gondola, a camper van, a barrel organ and a shop till."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .celebrities import TAU, limb, soft
from .creatures import body
from .fairground import walker
from .gatherings import cone
from .household import ball
from .notables import profile
from .occasions import seated
from .oddities import AHEAD, ROUND, wheel
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at, person
from .solids import outward
from .spectacles import perched
from .sundries import flat
from .toybox import box

SIDES = (-1, 1)


def head(c, r, look=(0, 1.0, 0)):
    """A bare head with a nose, two ears and nothing else, about c."""
    c, look = np.array(c, float), np.array(look, float) / np.linalg.norm(look); e = np.cross(look, (0, 0, 1.0)); e /= np.linalg.norm(e)
    return M.join(ball(c, (r * 0.86, r * 0.94, r * 1.08), 2), ball(c + look * r * 0.95 - np.array([0, 0, r * 0.08]), (r * 0.17,) * 3, 0), *(ball(c + s * e * r * 0.86, (r * 0.18, r * 0.24, r * 0.28), 0) for s in SIDES))


def fish(size=1.0):
    return M.join(body([(-0.075, 0.006, 0.014, 0), (-0.02, 0.022, 0.048, 0), (0.04, 0.024, 0.044, 0), (0.09, 0.008, 0.014, 0)], 7), profile([(-0.07, 0.0), (-0.125, 0.050), (-0.105, 0.0), (-0.125, -0.050)], 0.010), profile([(-0.03, 0.04), (0.03, 0.04), (-0.02, 0.080)], 0.008)) * size


def coin(r=0.075, w=0.018):
    """A coin on its edge, y forward."""
    return M.join(M.place(lathe([(r, -w / 2), (r, w / 2)], 16), ROUND), M.place(ring(r * 0.94, w * 0.5, 0, 16, w * 1.7), ROUND), *(M.strut((0, -r * 0.35 * a, -r * 0.45 * b), (0, r * 0.35 * a, r * 0.45 * b), w * 1.9, w * 0.8) for a, b in ((1, 0), (0, 1)))) + np.array([0, 0, r])


def note():
    return M.join(ball((0, -0.030, 0), (0.014, 0.040, 0.028), 1), ball((0, 0.075, 0.020), (0.014, 0.040, 0.028), 1), M.strut((0, 0.005, 0), (0, 0.005, 0.165), 0.014), M.strut((0, 0.110, 0.02), (0, 0.110, 0.185), 0.014), M.strut((0, 0.0, 0.165), (0, 0.115, 0.185), 0.014, 0.036))


def diver():
    """He has been down there forty minutes and he has found his own watch."""
    z = -0.80; p = at(z); s = []
    s += [ball(p(0, 0, 1.180), (0.255, 0.255, 0.265), 3), lathe([(0.185, 0.905), (0.215, 0.920), (0.215, 0.960), (0.190, 0.975)], 20) + p(0, 0, 0)]
    for a, up, r in ((0, 0, 0.115), (math.pi / 2, 0, 0.085), (-math.pi / 2, 0, 0.085), (0, 52, 0.075)):       # the windows, barred
        g = [ring(r, 0.040, 0.262, 18, 0.060)] + [M.strut((-r, y, 0.290), (r, y, 0.290), 0.013) for y in (-r * 0.4, r * 0.4)] + [M.strut((x, -r, 0.284), (x, r, 0.284), 0.013) for x in (-r * 0.4, r * 0.4)] + [ball((r * math.cos(b), r * math.sin(b), 0.296), (0.015,) * 3, 0) for b in np.arange(6) * TAU / 6]
        s += [yaw(M.place(M.join(*g), AHEAD if not up else lean(up - 90, 0)), a) + p(0, 0, 1.185)]
    s += [lathe([(0.300, 0.785), (0.315, 0.800), (0.285, 0.860), (0.215, 0.915)], 20) * np.array([1.0, 0.82, 1.0]) + p(0, 0, 0)] + [ball(p(0.300 * math.cos(b), 0.246 * math.sin(b), 0.815), (0.022,) * 3, 0) for b in np.arange(12) * TAU / 12]
    s += [lathe([(0.180, 0.36), (0.235, 0.40), (0.225, 0.52), (0.250, 0.66), (0.262, 0.80)], 14) * np.array([1.0, 0.80, 1.0]) + p(0, 0, 0), ring(0.232, 0.040, 0, 20, 0.055) * np.array([1.0, 0.82, 1.0]) + p(0, 0, 0.50), box(p(-0.075, 0.185, 0.46), p(0.075, 0.225, 0.54))]
    heart = [(0, -0.085), (0.080, 0.005), (0.078, 0.055), (0.040, 0.075), (0, 0.045), (-0.040, 0.075), (-0.078, 0.055), (-0.080, 0.005)]
    s += [flat(heart, 0.060) + p(0, 0.240, 0.690)]
    for e in SIDES:
        s += [limb([p(e * 0.115, 0, 0.42), p(e * 0.150, 0.03, 0.24), p(e * 0.165, 0.0, 0.08)], 0.185, 0.15, 10), *(ring(0.090 - 0.004 * j, 0.022, 0, 12) + p(e * (0.150 + 0.006 * j), 0.018 - 0.008 * j, 0.24 - 0.055 * j) for j in range(3))]
        s += [body([(-0.13, 0.075, 0.050, 0.052), (0.04, 0.085, 0.058, 0.058), (0.17, 0.080, 0.046, 0.046), (0.20, 0.060, 0.030, 0.034)], 10) + p(e * 0.165, 0.01, 0), box(p(e * 0.165 - 0.090, -0.135, -0.020), p(e * 0.165 + 0.090, 0.215, 0.010)), M.strut(p(e * 0.165 - 0.09, 0.06, 0.075), p(e * 0.165 + 0.09, 0.06, 0.075), 0.035, 0.060)]
    s += [limb(soft([p(-0.255, 0, 0.745), p(-0.385, 0.03, 0.600), p(-0.330, 0.20, 0.520), p(-0.230, 0.32, 0.590)], 3), 0.140, 0.25, 9), ball(p(-0.215, 0.340, 0.605), (0.060, 0.065, 0.060), 1)]
    s += [limb(soft([p(0.255, 0, 0.745), p(0.420, 0.02, 0.700), p(0.500, 0.08, 0.860), p(0.515, 0.12, 0.985)], 3), 0.140, 0.25, 9), ball(p(0.520, 0.125, 1.020), (0.058, 0.050, 0.066), 1)] + [limb([p(0.495 + 0.025 * j, 0.13, 1.06), p(0.490 + 0.040 * j, 0.14, 1.125)], 0.026, 0.2, 5) for j in range(-1, 2)]
    s += [lathe([(0.075, 0), (0.078, 0.022)], 12) + p(-0.215, 0.360, 0.660), ring(0.095, 0.014, 0.010, 14) + p(-0.215, 0.360, 0.672)]
    s += [M.tube(soft([p(0.05, -0.225, 1.255), p(0.10, -0.420, 1.300), p(0.02, -0.520, 1.450), p(-0.12, -0.40, 1.560), p(-0.05, -0.22, 1.700)], 6), 0.045, sides=7)] + [M.tube([p(-0.19, 0.0, 0.52), p(-0.30, -0.10, 0.30), p(-0.42, -0.20, 0.06), p(-0.56, -0.28, 0.02)], 0.014, sides=4)]
    s += [ring(0.94, 0.013, z, 60), M.strut(p(0.265, -0.02, 0.36), p(0.275, 0.0, 0.52), 0.034, 0.022)] + [ball(p(0.16 + 0.05 * math.sin(2.3 * j), -0.10, 1.47 + 0.065 * j), (0.016 + 0.005 * (j % 3),) * 3, 1) for j in range(5)]
    weed = M.join(*(M.tube([(0.05 * i + 0.022 * math.sin(3.0 * t + i), 0.02 * math.cos(2 * t + i), 0.36 * t * (1 - 0.16 * abs(i))) for t in np.linspace(0, 1, 7)], 0.030, 0.010, taper=lambda t: 1.1 - 0.9 * t) for i in (-1, 0, 1)))
    star = M.join(ball((0, 0, 0.02), (0.035, 0.035, 0.020), 0), *(cone((0.02 * math.cos(b), 0.02 * math.sin(b), 0.016), (0.095 * math.cos(b), 0.095 * math.sin(b), 0.008), 0.026, 4) for b in np.arange(5) * TAU / 5))
    chest = M.join(box((-0.085, -0.055, 0), (0.085, 0.055, 0.070)), M.strut((-0.085, -0.055, 0.115), (0.085, -0.055, 0.115), 0.022, 0.100), *(ball((x, y, 0.075), (0.022, 0.022, 0.014), 0) for x, y in ((-0.05, 0.01), (0.0, 0.02), (0.05, 0.0))))
    return still(*s), [troop(lambda k: (weed, star, weed, chest)[k % 4] * 1.1, 16, 0.94, z, 1.0, 6), troop(lambda k: fish(1.25), 9, 0.70, -0.02, 1.0, -20, lean(0, 8), hop=0.10)]


def bagpiper():
    """It is one tune, and it is about a sheep, and there are nineteen verses."""
    z = -0.80; p = at(z); s = []
    for e in SIDES:
        s += [limb([p(e * 0.080, -0.02 + e * 0.05, 0.44), p(e * 0.090, 0.01 + e * 0.07, 0.24), p(e * 0.090, e * 0.09, 0.05)], 0.100, 0.35, 9), ring(0.050, 0.030, 0, 12, 0.040) + p(e * 0.090, 0.01 + e * 0.07, 0.235), body([(-0.06, 0.036, 0.030, 0.032), (0.04, 0.042, 0.030, 0.030), (0.13, 0.026, 0.018, 0.020)], 8) + p(e * 0.090, e * 0.09, 0)]
        s += [M.strut(p(e * 0.140, 0.01 + e * 0.07, 0.23), p(e * 0.150, 0.0 + e * 0.07, 0.14), 0.026, 0.012)]
    t = np.arange(44) * TAU / 44                                        # the kilt, in pleats
    pleat = lambda r, h, d: np.column_stack([(r + d * (np.arange(44) % 2)) * np.cos(t), 0.86 * (r + d * (np.arange(44) % 2)) * np.sin(t), 0 * t + h])
    s += [outward(M.skin([pleat(0.245, 0.33, 0.026), pleat(0.215, 0.44, 0.018), pleat(0.165, 0.60, 0.006)])) + p(0, 0, 0)]
    s += [box(p(-0.055, 0.170, 0.42), p(0.055, 0.222, 0.52)), *(cone(p(x, 0.205, 0.44), p(x, 0.225, 0.345), 0.018, 5) for x in (-0.035, 0, 0.035)), lathe([(0.168, 0.585), (0.172, 0.625)], 16) * np.array([1.0, 0.86, 1.0]) + p(0, 0, 0)]
    s += [lathe([(0.160, 0.62), (0.190, 0.78), (0.200, 0.90), (0.130, 0.975), (0.060, 0.990), (0.055, 1.03)], 14) * np.array([1.0, 0.76, 1.0]) + p(0, 0, 0), head(p(0, 0.015, 1.115), 0.105)]
    s += [ball(p(e * 0.050, 0.095, 1.090), (0.045, 0.042, 0.042), 1) for e in SIDES] + [lathe([(0.100, 1.165), (0.150, 1.205), (0.125, 1.245), (0.030, 1.262)], 16) + p(0.02, 0, 0), ball(p(0.02, 0, 1.275), (0.034,) * 3, 1), M.tube([p(0.12, 0.02, 1.215), p(0.15, 0.0, 1.32), p(0.13, -0.04, 1.40)], 0.026, 0.010)]
    s += [body([(-0.20, 0.050, 0.050, 0.735), (-0.08, 0.120, 0.125, 0.745), (0.08, 0.135, 0.140, 0.760), (0.22, 0.090, 0.090, 0.780), (0.29, 0.035, 0.035, 0.790)], 14) + p(-0.245, 0.03, 0)]                                              # the bag
    for i, (x, y, h) in enumerate(((-0.36, -0.26, 1.66), (-0.24, -0.33, 1.46), (-0.12, -0.36, 1.40))):
        a, b = p(-0.255 + 0.03 * i, 0.10, 0.860), p(x, y, h); u = b - a
        s += [M.strut(a, b, 0.026, sides=6)] + [M.strut(a + u * f, a + u * (f + 0.10), 0.048 + 0.006 * (f > 0.8), sides=8) for f in (0.12, 0.50, 0.90)] + [M.strut(a + u * 0.30, a + u * 0.32, 0.062, sides=8)]
    s += [M.tube(soft([p(-0.300, 0.02, 1.20), p(-0.250, -0.10, 1.15), p(-0.150, -0.14, 1.17)], 4), 0.014), M.strut(p(-0.215, 0.24, 0.87), p(-0.012, 0.125, 1.065), 0.024, sides=6)]
    s += [M.strut(p(-0.225, 0.315, 0.790), p(-0.050, 0.365, 0.470), 0.030, 0.030, sides=7), M.place(lathe([(0.016, 0), (0.042, 0.055)], 10), lean(180 + 8, -25), p(-0.050, 0.365, 0.475))]
    s += [limb(soft([p(0.185, 0, 0.905), p(0.290, 0.10, 0.735), p(0.120, 0.30, 0.620), p(-0.090, 0.350, 0.560)], 4), 0.088, 0.35, 8), limb(soft([p(-0.185, 0, 0.905), p(-0.400, 0.04, 0.800), p(-0.360, 0.24, 0.680), p(-0.180, 0.345, 0.680)], 4), 0.088, 0.35, 8), ball(p(-0.105, 0.360, 0.555), (0.038,) * 3, 1), ball(p(-0.160, 0.355, 0.675), (0.038,) * 3, 1)]
    s += [M.sheet(lambda u, v: p(0.150 + 0.05 * u - 0.06 * v, -0.165 - 0.03 * v + 0.03 * math.sin(9 * u), 0.94 - 0.52 * v) + np.array([0.11 * u, 0, 0]), np.linspace(-1, 1, 9), np.linspace(0, 1, 5), 0.016), ring(0.94, 0.013, z, 60)]
    thistle = M.join(M.tube([(0, 0, 0), (0.01, 0, 0.12), (0, 0, 0.23)], 0.016), ball((0, 0, 0.250), (0.040, 0.040, 0.038), 1), *(cone((0.02 * math.cos(b), 0.02 * math.sin(b), 0.275), (0.055 * math.cos(b), 0.055 * math.sin(b), 0.355), 0.013, 3) for b in np.arange(8) * TAU / 8), cone((0, 0, 0.27), (0, 0, 0.37), 0.014, 3), *(M.tube([(0, 0, 0.05), (e * 0.055, 0, 0.090), (e * 0.095, 0, 0.080)], 0.034, 0.008, taper=lambda t: 1.1 - 0.9 * t) for e in SIDES))
    sheep = M.join(ball((0, 0, 0.135), (0.072, 0.100, 0.070), 1), ball((0, 0.115, 0.180), (0.030, 0.042, 0.034), 1), *(M.strut((e * 0.034, y, 0.09), (e * 0.034, y, 0), 0.018) for e in SIDES for y in (-0.055, 0.055)), *(M.tube([(e * 0.02, 0.095, 0.20), (e * 0.060, 0.085, 0.215), (e * 0.070, 0.11, 0.185)], 0.018) for e in SIDES))
    dancer = M.join(walker(None, 1.35), lathe([(0.085, 0.10), (0.040, 0.20)], 10), *(M.tube([(e * 0.035, 0, 0.27), (e * 0.105, 0, 0.32), (e * 0.050, 0, 0.43)], 0.018) for e in SIDES))
    return still(*s), [troop(lambda k: (thistle, sheep, thistle, dancer)[k % 4] * 1.1, 16, 0.94, z, 1.0, 8), troop(lambda k: note(), 7, 0.62, 0.42, 1.0, -18, lean(10, 6), hop=0.08)]


def steamroller():
    """It has done the whole of the road to the coast, and it is nearly at the coast."""
    z = -0.60; p = at(z); s = []
    s += [M.place(lathe([(0.215, -0.23), (0.225, -0.22), (0.225, 0.22), (0.215, 0.23)], 28), ROUND, p(0, 0.62, 0.225)), M.place(lathe([(0.030, -0.27), (0.030, 0.27)], 8), ROUND, p(0, 0.62, 0.225))] + [M.strut(p(e * 0.255, 0.62, 0.225), p(e * 0.235, 0.62, 0.50), 0.030, 0.060) for e in SIDES] + [box(p(-0.25, 0.575, 0.475), p(0.25, 0.665, 0.520)), lathe([(0.055, 0.50), (0.045, 0.66)], 12) + p(0, 0.62, 0)]
    s += [M.place(lathe([(0.150, 0), (0.158, 0.02), (0.158, 0.70), (0.170, 0.71), (0.170, 0.86), (0.150, 0.875)], 20), AHEAD, p(0, -0.18, 0.600))] + [M.place(ring(0.160, 0.016, 0, 20), AHEAD, p(0, y, 0.600)) for y in (0.02, 0.22, 0.42)] + [M.place(lathe([(0.115, 0), (0.105, 0.025), (0.030, 0.035)], 14), AHEAD, p(0, 0.695, 0.600)), M.strut(p(-0.09, 0.735, 0.600), p(0.09, 0.735, 0.600), 0.018)]
    s += [lathe([(0.062, 0.73), (0.055, 0.78), (0.048, 1.08), (0.075, 1.11), (0.080, 1.16), (0.055, 1.17)], 14) + p(0, 0.60, 0), lathe([(0.050, 0.74), (0.055, 0.80), (0.025, 0.85), (0.012, 0.87)], 12) + p(0, 0.30, 0)]
    horse = [(0.0, 0.0), (0.05, 0.02), (0.07, 0.07), (0.12, 0.10), (0.10, 0.03), (0.105, -0.02), (0.085, -0.02), (0.08, 0.02), (0.01, 0.015 - 0.03), (0.005, -0.07), (-0.015, -0.07)]
    s += [profile([(y * 0.9 + 0.72, h * 0.9 + 0.80) for y, h in horse], 0.022) + p(0, 0, 0)]
    for e in SIDES:                                                     # the back wheels, the flywheel, the works
        s += [wheel(0.330, 0.030, 10, 30) + p(e * 0.255, -0.36, 0.330), M.place(ring(0.338, 0.016, 0, 30, 0.120), ROUND, p(e * 0.255, -0.36, 0.330))]
    s += [wheel(0.170, 0.022, 6, 24) + p(-0.235, 0.05, 0.830), M.place(lathe([(0.018, -0.26), (0.018, 0.12)], 8), ROUND, p(0, 0.05, 0.830)), M.place(lathe([(0.058, 0), (0.058, 0.20)], 12), AHEAD, p(0.05, 0.26, 0.800)), M.strut(p(0.05, 0.26, 0.800), p(0.05, 0.08, 0.830), 0.018), box(p(-0.03, 0.0, 0.74), p(0.10, 0.10, 0.85))]
    s += [box(p(-0.19, -0.62, 0.30), p(0.19, -0.18, 0.345)), box(p(-0.19, -0.20, 0.345), p(0.19, -0.16, 0.74)), box(p(-0.19, -0.66, 0.32), p(0.19, -0.62, 0.60)), *(box(p(min(e * 0.17, e * 0.195), -0.64, 0.32), p(max(e * 0.17, e * 0.195), -0.34, 0.56)) for e in SIDES)]
    s += [M.strut(p(e * 0.185, y, 0.55), p(e * 0.185, y, 1.13), 0.022) for e in SIDES for y in (-0.62, -0.18, 0.36)] + [body([(-0.76, 0.240, 0.012, 1.135), (-0.70, 0.250, 0.030, 1.145), (0.42, 0.250, 0.030, 1.145), (0.48, 0.240, 0.012, 1.135)], 12) + p(0, 0, 0)]
    s += [M.tube([p(e * 0.252, -0.76 + 1.24 * (i + t) / 10, 1.120 - 0.040 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 4)], 0.012, 0.050, up=(0, 0, 1.0)) for e in SIDES for i in range(10)]
    s += [M.place(ring(0.090, 0.016, 0, 18), lean(-55, 0), p(-0.03, -0.30, 0.800)), M.strut(p(-0.03, -0.30, 0.800), p(-0.03, -0.18, 0.62), 0.016), *(M.strut(p(-0.03, -0.30, 0.8), p(-0.03 + 0.085 * math.cos(b), -0.30 + 0.049 * math.sin(b), 0.8 + 0.070 * math.sin(b)), 0.010, sides=3) for b in np.arange(4) * TAU / 4)]
    s += [walker("cap", 1.75, 0.0) + p(-0.03, -0.46, 0.345), *(limb([p(-0.03 + e * 0.045, -0.44, 0.70), p(-0.03 + e * 0.085, -0.36, 0.72), p(-0.03 + e * 0.060, -0.31, 0.80)], 0.030, 0.2, 5) for e in SIDES)]
    s += [ball(p(0.02 * j, 0.60 - 0.085 * j, 1.22 + 0.055 * j), (0.042 + 0.014 * j,) * 3, 1) for j in range(4)] + [ring(1.02, 0.013, z, 60)]
    stripes = M.join(cone((0, 0, 0.012), (0, 0, 0.190), 0.052, 9), box((-0.062, -0.062, 0), (0.062, 0.062, 0.016)), ring(0.036, 0.014, 0.075, 9, 0.026))
    digger = M.join(walker("cap", 1.4), M.strut((0.075, 0.09, 0.30), (0.065, 0.10, 0.04), 0.013), M.slab(np.array([(0.035, 0.05), (0.095, 0.05), (0.090, -0.02), (0.065, -0.045), (0.040, -0.02)]), 0.010) + np.array([0, 0.10, 0.015]))
    flag = M.join(walker("cap", 1.4), M.strut((0.06, 0.03, 0.22), (0.13, 0.05, 0.48), 0.013), M.slab(np.array([(0.12, 0.47), (0.12, 0.34), (0.26, 0.36), (0.27, 0.48)]), 0.010) + np.array([0, 0.05, 0]))
    heap = M.join(*(ball((0.055 * math.cos(b), 0.055 * math.sin(b), 0.022), (0.040, 0.040, 0.032), 0) for b in np.arange(5) * TAU / 5), ball((0, 0, 0.055), (0.050, 0.050, 0.040), 0))
    return still(*s), [troop(lambda k: (stripes, digger, stripes, heap, flag)[k % 5] * 1.1, 15, 1.02, z, 1.0, 7)]


def teeth():
    """They were only meant to be in the glass overnight, and they have got out."""
    z = -0.50; p = at(z); s = []
    n = 14; a = np.linspace(-0.12, math.pi + 0.12, n)
    curve = lambda b, r=1.0: np.array([0.400 * r * math.cos(b), -0.12 + 0.52 * r * math.sin(b)])
    hinge = lean(24, 0)                                                 # the top set is open by this much
    def jaw(up):
        """One set about its own floor: the gum, and a row of teeth standing on it."""
        q = [M.tube([np.array([*curve(b), 0.0]) for b in np.linspace(-0.25, math.pi + 0.25, 25)], 0.165, 0.150, up=(0, 0, 1.0), sides=10)]
        for i, b in enumerate(a[:-1] + np.diff(a) / 2):
            mid = abs(i - (n - 2) / 2); w = 0.066 if mid < 1 else 0.056 if mid < 3 else 0.070; h = 0.160 if mid < 1 else 0.145 if mid < 3 else 0.120
            t = lathe([(0.80, 0.0), (1.0, 0.35), (0.98, 0.80), (0.66, 1.0)], 8) * np.array([w * 0.98, w * (0.62 if mid < 3 else 0.85), h])
            x, y = curve(b); q += [yaw(t, math.atan2(0.52 * math.sin(b), 0.40 * math.cos(b)) - math.pi / 2, (x, y, 0.055))]
            x, y = curve(b, 1.13); q += [ball((x, y, 0.035), (0.036, 0.036, 0.048), 1)]
        return M.join(*q)
    lower = jaw(False)
    s += [lower + p(0, 0, 0.26)]
    top = jaw(True) * np.array([1.0, 1.0, -1.0]); top = top[:, ::-1]
    s += [M.place(top + np.array([0, 0.40, 0.235]), hinge, p(0, -0.40, 0.310))]
    s += [M.place(lathe([(0.052, -0.45), (0.052, 0.45)], 12), ROUND, p(0, -0.36, 0.375)), *(M.place(lathe([(0.085, -0.02), (0.085, 0.02)], 14), ROUND, p(e * 0.44, -0.36, 0.375)) for e in SIDES)]
    s += [body([(-0.36, 0.230, 0.070, 0.225), (-0.10, 0.260, 0.080, 0.215), (0.20, 0.200, 0.060, 0.215)], 12) + p(0, 0, 0), M.tube(soft([p(0, -0.16, 0.30), p(0, 0.06, 0.375), p(0, 0.24, 0.375), p(0, 0.33, 0.330)], 4), 0.230, 0.070, sides=9, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.45 * t ** 3)]
    for e in SIDES:                                                     # the feet, and the key in the side
        s += [M.strut(p(e * 0.150, 0.0, 0.20), p(e * 0.165, 0.02, 0.06), 0.050, sides=7), body([(-0.14, 0.055, 0.030, 0.030), (0.02, 0.085, 0.044, 0.042), (0.16, 0.100, 0.044, 0.042), (0.24, 0.060, 0.026, 0.028)], 10) + p(e * 0.170, 0.02 + e * 0.05, 0)]
    s += [M.strut(p(0.46, -0.36, 0.375), p(0.62, -0.36, 0.375), 0.030, sides=7)] + [M.place(ring(0.060, 0.024, 0, 14), lean(90, 0), p(0.695, -0.36, 0.375 + e * 0.066)) for e in SIDES] + [ring(0.92, 0.013, z, 60)]
    brush = M.join(M.tube([(0, -0.17, 0.10), (0, 0.02, 0.115), (0, 0.17, 0.125)], 0.022, 0.016), *(M.strut((x, 0.09 + 0.022 * j, 0.128), (x, 0.09 + 0.022 * j, 0.175), 0.008, sides=3) for x in (-0.007, 0.007) for j in range(4)))
    tube = M.join(body([(-0.12, 0.065, 0.006, 0.040), (0.0, 0.050, 0.030, 0.040), (0.09, 0.036, 0.036, 0.040), (0.10, 0.018, 0.018, 0.040), (0.135, 0.020, 0.020, 0.040)], 9), M.tube([(0, 0.13, 0.04), (0.012, 0.17, 0.025), (0.0, 0.215, 0.016)], 0.022, sides=5))
    glass = M.join(lathe([(0.055, 0), (0.072, 0.165)], 12), ring(0.072, 0.012, 0.165, 12), M.strut((0.02, 0, 0.15), (0.075, 0, 0.265), 0.014), box((0.052, -0.012, 0.245), (0.076, 0.012, 0.300)))
    apple = M.join(ball((0, 0, 0.062), (0.066, 0.066, 0.060), 1), M.tube([(0, 0, 0.11), (0.01, 0, 0.145), (0.025, 0, 0.165)], 0.010), M.slab(np.array([(0.01, 0.135), (0.045, 0.165), (0.080, 0.150), (0.045, 0.130)]), 0.008))
    return still(*s), [troop(lambda k: (glass, brush, apple, tube)[k % 4] * 1.15, 14, 0.92, z, 1.0, 9)]


def stegosaurus():
    """It takes a while to get a message to the tail, and longer to get an answer."""
    z = -0.56; p = at(z); s = []
    s += [M.tube(soft([p(0, 0.86, 0.245), p(0, 0.72, 0.270), p(0, 0.52, 0.350), p(0, 0.26, 0.500), p(0, -0.04, 0.610), p(0, -0.32, 0.590), p(0, -0.58, 0.500), p(0.05, -0.84, 0.460), p(0.16, -1.06, 0.500)], 4), 0.40, 0.50, sides=16, up=(0, 0, 1.0), taper=lambda t: float(np.interp(t, (0, 0.05, 0.12, 0.25, 0.40, 0.52, 0.65, 0.78, 0.90, 1.0), (0.13, 0.26, 0.30, 0.42, 0.86, 1.08, 0.92, 0.50, 0.24, 0.09))))]
    s += [cone(p(e * 0.02, 0.86, 0.250), p(e * 0.005, 0.945, 0.215), 0.034, 6) for e in SIDES] + [ball(p(e * 0.054, 0.765, 0.305), (0.016, 0.020, 0.020), 1) for e in SIDES] + [M.strut(p(e * 0.050, 0.77, 0.225), p(e * 0.018, 0.90, 0.215), 0.012) for e in SIDES]
    spine = soft([p(0, 0.60, 0.385), p(0, 0.44, 0.480), p(0, 0.20, 0.690), p(0, -0.04, 0.845), p(0, -0.32, 0.800), p(0, -0.56, 0.620), p(0.05, -0.82, 0.510)], 3)
    m = len(spine)
    for i, q in enumerate(spine[:-1]):                                  # the plates, left and right by turns
        t = i / (m - 1); e = 1 if i % 2 else -1; k = 0.085 + 0.215 * math.exp(-((t - 0.54) / 0.25) ** 2); d = spine[i + 1] - q; g = math.atan2(d[2], -d[1])
        leaf = [(-0.36, 0.0), (0.36, 0.0), (0.60, 0.50), (0.42, 0.86), (0.0, 1.22), (-0.42, 0.80), (-0.58, 0.42)]
        ys = [(-(x * math.cos(g) - h * math.sin(g)) * k, (x * math.sin(g) + h * math.cos(g)) * k - 0.035) for x, h in leaf]
        s += [M.place(profile(ys, 0.026), lean(0, e * 14), q + np.array([e * (0.030 + 0.035 * k / 0.3), 0, 0]))]
    s += [cone(p(0.05 + e * 0.02 + 0.06 * j, -0.86 - 0.12 * j, 0.490 + 0.02 * j), p(0.05 + e * 0.200 + 0.06 * j, -0.98 - 0.13 * j, 0.680 + 0.02 * j), 0.034, 7) for e in SIDES for j in range(2)]
    for e in SIDES:
        s += [limb(soft([p(e * 0.150, -0.30, 0.58), p(e * 0.215, -0.22, 0.38), p(e * 0.205, -0.32, 0.17), p(e * 0.205, -0.29, 0.03)], 3), 0.220, 0.48, 10), limb(soft([p(e * 0.140, 0.24, 0.44), p(e * 0.235, 0.20, 0.30), p(e * 0.210, 0.25, 0.14), p(e * 0.215, 0.27, 0.03)], 3), 0.150, 0.38, 9)]
        s += [ball(p(e * 0.205 + 0.040 * j, y + 0.065 - 0.010 * abs(j), 0.024), (0.026, 0.030, 0.024), 0) for y in (-0.28, 0.28) for j in (-1, 0, 1)]
    s += [ring(1.08, 0.013, z, 60)]
    fern = M.join(*(M.tube([(0, 0, 0), (0.05 * math.cos(b), 0.05 * math.sin(b), 0.13), (0.145 * math.cos(b), 0.145 * math.sin(b), 0.150), (0.190 * math.cos(b), 0.190 * math.sin(b), 0.090)], 0.036, 0.008, up=(0, 0, 1.0), taper=lambda t: 0.5 + 0.9 * t * (1.6 - 1.5 * t)) for b in np.arange(6) * TAU / 6))
    cycad = M.join(lathe([(0.050, 0), (0.044, 0.05), (0.050, 0.09), (0.040, 0.14), (0.046, 0.17)], 9), *(M.tube([(0, 0, 0.16), (0.075 * math.cos(b), 0.075 * math.sin(b), 0.245), (0.165 * math.cos(b), 0.165 * math.sin(b), 0.215)], 0.032, 0.008, up=(0, 0, 1.0), taper=lambda t: 1.1 - 0.85 * t) for b in np.arange(8) * TAU / 8))
    small = M.join(body([(-0.20, 0.004, 0.006, 0.090), (-0.10, 0.026, 0.026, 0.095), (0.0, 0.052, 0.060, 0.105), (0.10, 0.026, 0.028, 0.080), (0.17, 0.012, 0.014, 0.060)], 8), *(M.strut((e * 0.035, y, 0.08), (e * 0.038, y, 0), 0.026) for e in SIDES for y in (-0.05, 0.06)), *(profile([(y - 0.022, 0.150 - 3.2 * y * y), (y + 0.022, 0.150 - 3.2 * y * y), (y, 0.215 - 4.5 * y * y)], 0.010) for y in (-0.09, -0.04, 0.01, 0.06)))
    egg = M.join(lathe([(0.095, 0), (0.080, 0.026), (0.036, 0.032)], 10), *(ball((0.036 * math.cos(b), 0.036 * math.sin(b), 0.056), (0.028, 0.028, 0.038), 1) for b in (0.3, 2.4, 4.5)))
    return still(*s), [troop(lambda k: (fern, small, cycad, small, egg)[k % 5] * 1.1, 15, 1.08, z, 1.0, 6)]


def mermaid():
    """She has only been combing it since the Tuesday, and there is a lot of it."""
    z = -0.72; p = at(z); s = []; rng = np.random.default_rng(5)
    for i in range(22):                                                 # the rock
        b = 2.399963 * i; r = 0.40 * math.sqrt((i + 0.5) / 22); h = 0.36 * (1 - (r / 0.42) ** 2) + 0.04
        q = M.icosphere(1); v = q[0] * (1 + 0.20 * rng.uniform(-1, 1, (len(q[0]), 1))); s += [outward(v[q[1]] * np.array([0.130, 0.130, 0.120 + 0.4 * h])) + p(r * math.cos(b), r * math.sin(b), h * 0.72)]
    hip = p(0, -0.02, 0.60)
    s += [M.tube(soft([hip + np.array([0, -0.06, 0.02]), hip + np.array([0.02, 0.12, 0.02]), hip + np.array([0.10, 0.36, -0.10]), hip + np.array([0.24, 0.50, -0.30]), hip + np.array([0.42, 0.50, -0.42]), hip + np.array([0.58, 0.38, -0.34]), hip + np.array([0.64, 0.24, -0.16])], 5), 0.290, 0.250, sides=12, up=(0, 0, 1.0), taper=lambda t: float(np.interp(t, (0, 0.15, 0.4, 0.75, 1.0), (0.80, 1.0, 0.78, 0.36, 0.14))))]
    fin = hip + np.array([0.64, 0.24, -0.16])
    for e in SIDES:
        s += [M.sheet(lambda u, v: fin + np.array([0.05 * u + e * 0.18 * v * (0.35 + 0.65 * u), -0.10 * u * 1.4 + 0.02 * math.sin(9 * v), 0.30 * u - 0.10 * v * u + 0.0]), np.linspace(0, 1, 6), np.linspace(0, 1, 5), 0.018)]
    s += [M.tube(soft([hip + np.array([0, -0.04, 0.02]), hip + np.array([-0.01, -0.07, 0.16]), hip + np.array([-0.02, -0.05, 0.30]), hip + np.array([-0.02, -0.03, 0.42])], 4), 0.215, 0.165, sides=12, up=(0, 1.0, 0), taper=lambda t: float(np.interp(t, (0, 0.4, 0.75, 1.0), (1.05, 0.78, 1.02, 0.60)))), M.strut(hip + np.array([-0.02, -0.03, 0.40]), hip + np.array([-0.02, -0.02, 0.50]), 0.066, sides=8)]
    s += [M.join(ball(hip + np.array([-0.02 + e * 0.052, 0.045, 0.310]), (0.048, 0.030, 0.044), 1), *(M.strut(hip + np.array([-0.02 + e * 0.052 + 0.04 * j, 0.070, 0.345]), hip + np.array([-0.02 + e * 0.052, 0.078, 0.275]), 0.008, sides=3) for j in (-1, 0, 1))) for e in SIDES]
    hd = hip + np.array([-0.02, 0.0, 0.590])
    s += [head(hd, 0.098), ball(hd + np.array([0, -0.030, 0.026]), (0.104, 0.098, 0.106), 2)]
    for i in range(11):                                                 # the hair, long, and to one side
        g = -1.0 + 2.0 * i / 10; o = hd + np.array([0.09 * math.sin(1.5 * g), -0.085 * math.cos(1.2 * g), 0.05])
        s += [M.tube(soft([o, o + np.array([0.05 * g - 0.04, -0.055, -0.14]), o + np.array([0.10 * g - 0.09, -0.075, -0.32]), o + np.array([0.13 * g - 0.16, -0.10 + 0.03 * math.sin(3 * g), -0.52]), o + np.array([0.15 * g - 0.25, -0.10, -0.66 + 0.05 * abs(g)])], 3), 0.042, sides=5, taper=lambda t: 1.15 - 0.85 * t)]
    s += [M.join(*(ball(hd + np.array([0.075 * math.cos(b), 0.075 * math.sin(b) - 0.01, 0.105]), (0.020, 0.020, 0.018), 0) for b in np.arange(8) * TAU / 8))]
    sh = hip + np.array([-0.02, -0.03, 0.385])
    s += [limb(soft([sh + np.array([-0.105, 0, 0]), sh + np.array([-0.250, 0.02, 0.02]), sh + np.array([-0.245, -0.02, 0.17]), sh + np.array([-0.150, -0.06, 0.24])], 4), 0.058, 0.35, 7), limb(soft([sh + np.array([0.105, 0, 0]), sh + np.array([0.200, 0.04, -0.10]), sh + np.array([0.170, 0.20, -0.06]), sh + np.array([0.115, 0.27, 0.06])], 4), 0.058, 0.35, 7)]
    s += [box(sh + np.array([-0.215, -0.080, 0.235]), sh + np.array([-0.090, -0.062, 0.265]))] + [M.strut(sh + np.array([-0.205 + 0.017 * j, -0.071, 0.235]), sh + np.array([-0.205 + 0.017 * j, -0.071, 0.175]), 0.008, sides=3) for j in range(7)]
    s += [M.place(M.join(ring(0.068, 0.016, 0, 16), lathe([(0.062, -0.005), (0.062, 0.005)], 14)), lean(80, 0), sh + np.array([0.110, 0.285, 0.160])), M.strut(sh + np.array([0.112, 0.275, 0.09]), sh + np.array([0.115, 0.270, 0.02]), 0.020)]
    s += [ring(r, 0.016, z + 0.02, 40) for r in (0.62, 0.74)] + [ring(0.94, 0.013, z, 60), perched() * 1.2 + p(-0.30, 0.14, 0.40)]
    seal = M.join(M.tube([(0, -0.17, 0.012), (0, -0.06, 0.045), (0, 0.05, 0.075), (0, 0.11, 0.150), (0, 0.145, 0.200)], 0.100, sides=8, taper=lambda t: 0.30 + 0.95 * math.sin(math.pi * (0.10 + 0.62 * t))), ball((0, 0.155, 0.205), (0.034, 0.046, 0.032), 1), *(M.tube([(e * 0.04, 0.05, 0.05), (e * 0.115, 0.08, 0.008)], 0.040, 0.010) for e in SIDES))
    boat = M.join(body([(-0.15, 0.030, 0.026, 0.050), (-0.05, 0.064, 0.042, 0.040), (0.07, 0.056, 0.042, 0.042), (0.17, 0.006, 0.026, 0.065)], 8), M.strut((0, 0.02, 0.06), (0, 0.02, 0.36), 0.012), profile([(0.035, 0.34), (0.15, 0.10), (0.035, 0.10)], 0.010), profile([(0.005, 0.32), (0.005, 0.10), (-0.13, 0.10)], 0.010))
    wave = M.join(*(M.tube([(0.10 * (i - 1), -0.12 + 0.24 * t, 0.025 + 0.030 * math.sin(TAU * t * 1.5 + i)) for t in np.linspace(0, 1, 8)], 0.018) for i in range(3)))
    return still(*s), [troop(lambda k: (boat, wave, seal, wave)[k % 4] * 1.1, 16, 0.94, z, 1.0, 7), troop(lambda k: fish(1.1) @ lean(25, 0).T, 6, 0.66, z + 0.12, 1.0, -16, hop=0.10)]


def harpist():
    """It has forty-seven strings and she is on the last one."""
    z = -0.74; p = at(z); s = []
    q = lambda y, h, x=0.0: p(x, y, h)                                  # the harp stands in the yz plane
    s += [M.tube(soft([q(0.52, 0.09), q(0.54, 0.50), q(0.53, 1.00), q(0.50, 1.36)], 4), 0.062, sides=9), *(M.strut(q(0.535, h), q(0.535, h + 0.035), 0.092, sides=9) for h in (0.14, 0.26, 1.18, 1.30)), lathe([(0.060, 1.36), (0.085, 1.41), (0.070, 1.47), (0.020, 1.50)], 12) + p(0, 0.50, 0)]
    neck = soft([q(0.50, 1.40), q(0.36, 1.34), q(0.22, 1.16), q(0.06, 1.10), q(-0.10, 1.20), q(-0.17, 1.16)], 5)
    s += [M.tube(neck, 0.052, 0.090, up=(1.0, 0, 0), sides=8), ball(q(-0.175, 1.145), (0.036, 0.050, 0.050), 1)]
    foot, top = q(0.42, 0.10), q(-0.15, 1.12)
    s += [M.tube([foot, foot + 0.5 * (top - foot), top], 0.250, 0.110, up=(0, 0.8, 0.45), sides=8, taper=lambda t: 1.05 - 0.62 * t), box(p(-0.15, 0.30, 0.0), p(0.15, 0.62, 0.10)), *(ball(p(e * 0.13, y, 0.012), (0.040,) * 3, 1) for e in SIDES for y in (0.31, 0.61))]
    nk = np.array(neck)
    for i in range(20):                                                 # the strings
        f = 0.05 + 0.88 * i / 19; a = foot + f * (top - foot) + np.array([0, 0.045, 0.03]); y = a[1] + 0.015 * (1 - f); k = int(np.argmin(abs(nk[:, 1] - y)))
        s += [M.strut(a, (0.0, y, nk[k][2] - 0.02), 0.007, sides=3)]
    st = -0.52                                                          # her stool, and her
    s += [lathe([(0.125, 0.385), (0.135, 0.40), (0.135, 0.435), (0.120, 0.445)], 16) + p(0.02, st, 0), *(M.strut(p(0.02 + 0.10 * math.cos(b), st + 0.10 * math.sin(b), 0.39), p(0.02 + 0.135 * math.cos(b), st + 0.135 * math.sin(b), 0.0), 0.026) for b in np.arange(4) * TAU / 4 + 0.78)]
    s += [M.tube(soft([p(0.02, st - 0.02, 0.48), p(0.02, st, 0.66), p(0.02, st + 0.02, 0.84), p(0.02, st + 0.03, 0.96)], 4), 0.260, 0.180, sides=12, up=(0, 1.0, 0), taper=lambda t: float(np.interp(t, (0, 0.35, 0.8, 1.0), (1.05, 0.76, 1.0, 0.40)))), M.strut(p(0.02, st + 0.03, 0.94), p(0.02, st + 0.04, 1.04), 0.060, sides=8), head(p(0.02, st + 0.06, 1.115), 0.095), ball(p(0.02, st + 0.025, 1.140), (0.098, 0.092, 0.098), 2), ball(p(0.02, st - 0.060, 1.215), (0.052,) * 3, 1)]
    knee = lambda e: (p(0.02 + e * 0.08, st + 0.02, 0.47), p(0.02 + e * 0.17, st + 0.28, 0.47), p(0.02 + e * 0.17, st + 0.33, 0.20))
    s += [M.sheet(lambda u, v: p(0.02 + (0.115 + 0.115 * v) * math.sin(1.45 * u), st + 0.02 + 0.30 * min(v * 2, 1.0) * math.cos(0.75 * u) + 0.022 * math.sin(15 * u) * v, 0.555 - 0.045 * min(v * 2, 1) - 0.44 * max(0, 2 * v - 1) - 0.06 * u * u * (1 - v)), np.linspace(-1, 1, 23), np.linspace(0, 1, 9), 0.026)]
    s += [body([(-0.05, 0.030, 0.020, 0.022), (0.05, 0.034, 0.022, 0.022), (0.11, 0.016, 0.012, 0.014)], 7) + p(0.02 + e * 0.09, st + 0.33, 0) for e in SIDES]
    for e, y, h in ((1, 0.06, 0.80), (-1, 0.00, 0.92)):
        s += [limb(soft([p(0.02 + e * 0.115, st + 0.03, 0.885), p(0.02 + e * 0.235, st + 0.16, 0.760), p(0.02 + e * 0.150, st + 0.36, h - 0.03), p(e * 0.040, y, h)], 4), 0.062, 0.45, 7)] + [limb([p(e * 0.035, y + 0.018 * j, h + 0.01 * j), p(e * 0.008, y + 0.045 + 0.022 * j, h + 0.02 * j)], 0.014, 0.2, 4) for j in range(3)]
    s += [ring(0.92, 0.013, z, 60)]
    chair = M.join(seated(None, 1.25) + np.array([0, 0, 0.115]), box((-0.055, -0.05, 0.10), (0.055, 0.06, 0.118)), *(M.strut((e * 0.045, y, 0.11), (e * 0.045, y, 0), 0.012) for e in SIDES for y in (-0.04, 0.05)), M.strut((0, -0.05, 0.12), (0, -0.065, 0.27), 0.090, 0.012, up=(0, 1.0, 0)))
    cat = M.join(body([(-0.06, 0.036, 0.034, 0.036), (0.0, 0.034, 0.052, 0.062), (0.04, 0.026, 0.034, 0.105)], 8), ball((0, 0.055, 0.155), (0.036, 0.034, 0.032), 1), *(cone((e * 0.020, 0.05, 0.175), (e * 0.026, 0.05, 0.212), 0.013, 4) for e in SIDES), *(M.strut((e * 0.016, 0.055, 0.09), (e * 0.016, 0.062, 0), 0.015) for e in SIDES), M.tube([(0, -0.06, 0.02), (0.05, -0.08, 0.02), (0.08, -0.02, 0.02)], 0.018))
    return still(*s), [troop(lambda k: cat if k % 5 == 2 else chair, 15, 0.92, z, 1.0, 6), troop(lambda k: note(), 9, 0.56, z + 1.36, 1.0, -18, lean(10, 5), hop=0.07)]


def piggybank():
    """There is four pounds and a button in there, and he knows about the button."""
    z = -0.62; p = at(z); s = []
    s += [ball(p(0, -0.02, 0.500), (0.375, 0.460, 0.350), 3), ball(p(0, 0.350, 0.560), (0.235, 0.205, 0.225), 2), M.place(lathe([(0.115, 0), (0.105, 0.12), (0.118, 0.135), (0.112, 0.160)], 18), AHEAD, p(0, 0.480, 0.530))]
    s += [M.place(lathe([(0.026, -0.006), (0.030, 0.016)], 9), AHEAD, p(e * 0.042, 0.632, 0.535)) for e in SIDES] + [M.tube([p(e * 0.09, 0.560, 0.425), p(e * 0.05, 0.590, 0.398), p(0, 0.595, 0.390)], 0.016) for e in SIDES]
    s += [M.join(ball(p(e * 0.120, 0.500, 0.665), (0.030, 0.026, 0.042), 1), M.tube([p(e * 0.165, 0.480, 0.725), p(e * 0.125, 0.510, 0.742), p(e * 0.085, 0.520, 0.725)], 0.014)) for e in SIDES]
    s += [M.place(flat([(-0.105, 0), (0.105, 0), (0.120, 0.10), (0.055, 0.235), (0.0, 0.200), (-0.085, 0.10)], 0.040), yaw(np.eye(3), -e * 0.55).T @ lean(-32, e * 26), p(e * 0.140, 0.330, 0.735)) for e in SIDES]
    for e in SIDES:
        for y in (0.23, -0.29):
            s += [M.strut(p(e * 0.195, y, 0.32), p(e * 0.205, y * 1.03, 0.045), 0.165, sides=12), M.strut(p(e * 0.205, y * 1.03, 0.045), p(e * 0.205, y * 1.03, 0.0), 0.180, sides=12), box(p(e * 0.205 - 0.010, y * 1.03 + 0.078, 0.0), p(e * 0.205 + 0.010, y * 1.03 + 0.098, 0.055))]
    s += [M.tube([p(0.055 * math.cos(2.4 * t) - 0.02, -0.470 - 0.026 * t, 0.560 + 0.055 * math.sin(2.4 * t)) for t in np.linspace(0, 5.2, 24)], 0.028, sides=6)]
    s += [M.strut(p(e * 0.034, -0.14, 0.848), p(e * 0.034, 0.10, 0.848), 0.024, 0.030) for e in SIDES] + [M.strut(p(-0.046, y, 0.848), p(0.046, y, 0.848), 0.024, 0.030) for y in (-0.15, 0.11)]
    s += [coin(0.170, 0.034) + p(0, -0.02, 0.800)]
    for g, (y, h) in enumerate(((-0.10, 0.46), (0.06, 0.52), (-0.24, 0.56), (-0.02, 0.66))):                     # flowers on his sides, as such pigs have
        for e in SIDES:
            c = np.array([e, 0.0, 0.0]); r = math.sqrt(max(0.02, 1 - ((y + 0.02) / 0.46) ** 2 - ((h - 0.50) / 0.35) ** 2)) * 0.375
            s += [ball(p(e * (r + 0.004), y, h), (0.012, 0.018, 0.018), 0), *(ball(p(e * r, y + 0.040 * math.cos(b), h + 0.040 * math.sin(b)), (0.014, 0.022, 0.022), 0) for b in np.arange(5) * TAU / 5 + g)]
    s += [ring(0.90, 0.013, z, 60)]
    stack = lambda n: M.join(*(lathe([(0.060, 0.026 * j), (0.064, 0.026 * j + 0.006), (0.064, 0.026 * j + 0.020), (0.060, 0.026 * j + 0.025)], 12) + np.array([0.008 * math.sin(2.1 * j), 0.008 * math.cos(1.7 * j), 0]) for j in range(n)))
    hammer = M.join(M.strut((0, -0.15, 0.035), (0, 0.10, 0.035), 0.024, sides=6), M.strut((-0.070, 0.10, 0.040), (0.045, 0.10, 0.040), 0.052, sides=8), M.strut((0.045, 0.10, 0.040), (0.095, 0.10, 0.030), 0.040, 0.016))
    button = M.join(*(lathe([(0.060, 0), (0.066, 0.010), (0.060, 0.020)], 14),), ring(0.056, 0.012, 0.022, 14), *(ball((0.018 * a, 0.018 * b, 0.022), (0.008,) * 3, 0) for a in SIDES for b in SIDES))
    saver = M.join(walker("cap", 1.3, 0.02), coin(0.075, 0.016) @ yaw(np.eye(3), 1.57) + np.array([0, 0.095, 0.115]))
    return still(*s), [troop(lambda k: (stack(6), coin(0.085), saver, stack(3), button, coin(0.085), hammer)[k % 7] * 1.1, 14, 0.90, z, 1.0, 8)]


def gondola():
    """It is a hundred yards and it is a hundred pounds and he does not do requests."""
    z = -0.46; p = at(z); s = []
    keel = lambda y: 0.055 + 0.30 * abs(y / 1.0) ** 3.4                 # it turns up at both ends
    ys = np.linspace(-0.96, 0.98, 29); wide = lambda y: 0.200 * max(0.03, 1 - abs(y / 1.0) ** 2.3) ** 0.75
    rings = []
    for y in ys:
        w, k = wide(y), keel(y)
        rings += [np.array([p(-0.45 * w, y, k - 0.045), p(0.45 * w, y, k - 0.045), p(w, y, k + 0.090), p(0.82 * w, y, k + 0.085), p(0.40 * w, y, k - 0.010), p(-0.40 * w, y, k - 0.010), p(-0.82 * w, y, k + 0.084), p(-w, y, k + 0.089)])]
    s += [outward(M.skin(rings))] + [M.tube([p(e * wide(y), y, keel(y) + 0.092) for y in ys], 0.018, 0.022, sides=5) for e in SIDES]
    s += [box(p(-0.13, y - 0.045, 0.130), p(0.13, y + 0.045, 0.150)) for y in (-0.44, 0.44)] + [M.sheet(lambda u, v: p(u * wide(v) * 0.86, v, keel(v) + 0.10 + 0.012 * (1 - u * u)), np.linspace(-1, 1, 5), np.linspace(a, b, 7), 0.014) for a, b in ((0.50, 0.94), (-0.92, -0.50))]
    f = 0.985                                                           # the comb on its bow
    s += [profile([(f - 0.02, 0.30), (f + 0.02, 0.44), (f + 0.02, 0.62), (f - 0.02, 0.72), (f + 0.05, 0.76), (f + 0.12, 0.70), (f + 0.13, 0.60), (f + 0.065, 0.62), (f + 0.055, 0.44), (f + 0.02, 0.28)], 0.022) + p(0, 0, 0)] + [box(p(-0.011, f + 0.045, h), p(0.011, f + 0.140, h + 0.024)) for h in (0.38, 0.43, 0.48, 0.53, 0.58)] + [box(p(-0.011, f - 0.060, 0.48), p(0.011, f + 0.03, 0.504))]
    s += [M.tube(soft([p(0, -0.94, 0.36), p(0, -1.02, 0.46), p(0, -1.02, 0.56), p(0, -0.96, 0.58)], 3), 0.030, sides=6, taper=lambda t: 1.1 - 0.5 * t)]
    s += [box(p(-0.145, -0.16, 0.13), p(0.145, 0.06, 0.20)), M.tube([p(0.150 * math.cos(b), -0.17 - 0.03 * math.sin(b), 0.20 + 0.170 * math.sin(b)) for b in np.linspace(0, math.pi, 11)], 0.030, sides=6), flat([(0.142 * math.cos(b), 0.155 * math.sin(b)) for b in np.linspace(0, math.pi, 9)], 0.024) + p(0, -0.165, 0.20)]
    s += [seated(None, 1.45) + p(-0.065, -0.08, 0.20), seated("cap", 1.45) + p(0.070, -0.08, 0.20)]
    st = -0.68; deck = keel(st) + 0.11                                   # him, with the oar
    s += [limb([p(0.03 + e * 0.040, st + e * 0.05, deck + 0.29), p(0.03 + e * 0.045, st + e * 0.075, deck + 0.15), p(0.03 + e * 0.045, st + e * 0.075, deck)], 0.060, 0.25, 7) for e in SIDES]
    s += [M.tube(soft([p(0.03, st, deck + 0.26), p(0.03, st + 0.01, deck + 0.40), p(0.03, st + 0.04, deck + 0.52), p(0.03, st + 0.05, deck + 0.575)], 3), 0.150, 0.105, sides=10, up=(0, 1.0, 0), taper=lambda t: float(np.interp(t, (0, 0.4, 0.8, 1), (0.86, 0.82, 1.0, 0.45)))), head(p(0.03, st + 0.065, deck + 0.655), 0.066), lathe([(0.125, 0), (0.125, 0.012), (0.062, 0.016), (0.058, 0.060), (0.050, 0.064)], 16) + p(0.03, st + 0.06, deck + 0.700), M.tube([p(0.0, st - 0.06, deck + 0.71), p(-0.02, st - 0.14, deck + 0.66), p(-0.01, st - 0.18, deck + 0.58)], 0.018, 0.006)]
    s += [M.place(ring(0.072, 0.010, 0, 14), None, p(0.03, st + 0.015 + 0.03 * (h - 0.4), deck + h)) for h in (0.34, 0.39, 0.44, 0.49)]
    a, b = p(0.10, st + 0.02, deck + 0.52), p(0.62, st + 0.34, -0.08); s += [M.strut(a - 0.12 * (b - a), b, 0.024, sides=6), M.strut(a + 0.66 * (b - a), b + 0.10 * (b - a), 0.075, 0.016)]
    s += [limb(soft([p(0.03 + e * 0.075, st + 0.04, deck + 0.525), p(0.03 + e * 0.145, st + 0.10, deck + 0.43), a + (0.03 + 0.05 * (e > 0)) * (b - a)], 3), 0.044, 0.3, 6) for e in SIDES] + [M.tube([p(0.20, st + 0.16, deck - 0.02), p(0.23, st + 0.17, deck + 0.13), p(0.18, st + 0.17, deck + 0.20)], 0.030)]
    s += [M.tube([(r * math.cos(t), r * math.sin(t), z - 0.02 + 0.014 * math.sin(k * t)) for t in np.arange(72) * TAU / 72], 0.015, up=(0, 0, 1.0), closed=True) for r, k in ((0.60, 9), (0.80, 12), (1.10, 15))]
    pole = M.join(lathe([(0.026, -0.05), (0.024, 0.42)], 8), ball((0, 0, 0.445), (0.034, 0.034, 0.030), 1), *(M.tube([(0.030 * math.cos(b), 0.030 * math.sin(b), 0.02 + 0.065 * b / 1.0) for b in np.linspace(o, o + 6.0, 13)], 0.018, 0.010) for o in (0.0,)))
    pigeon = perched() * 1.15
    mask = M.join(M.tube([(x, 0.05 - 1.6 * x * x, 0.13) for x in np.linspace(-0.09, 0.09, 7)], 0.012, 0.085, up=(0, 0, 1.0)), cone((0, 0.05, 0.13), (0, 0.17, 0.095), 0.028, 5), M.strut((0.09, 0.035, 0.12), (0.10, 0.03, -0.02), 0.012), *(M.tube([(x, 0.03, 0.17), (1.4 * x, 0.02, 0.24), (1.9 * x, 0, 0.275)], 0.026, 0.008) for x in (-0.05, 0.0, 0.05)))
    small = M.join(body([(-0.20, 0.006, 0.014, 0.085), (-0.12, 0.036, 0.024, 0.040), (0.0, 0.046, 0.024, 0.030), (0.12, 0.036, 0.024, 0.040), (0.20, 0.006, 0.014, 0.085)], 7), walker("cap", 0.75, 0.0) + np.array([0, -0.10, 0.05]), M.strut((0.02, -0.08, 0.20), (0.11, 0.02, -0.01), 0.010))
    return still(*s), [troop(lambda k: (pole, small, pole, pigeon + np.array([0, 0, 0.005]), mask)[k % 5] * 1.1, 15, 1.10, z, 1.0, 6)]


def campervan():
    """It does not do hills, so it is a very flat holiday."""
    z = -0.54; p = at(z); s = []
    def hull(y, k=1.0):                                                 # a loaf: round shoulders, a waist
        w = 0.275 * k
        return np.array([p(x * w / 0.275, y, h) for x, h in ((-0.225, 0.12), (0.225, 0.12), (0.268, 0.17), (0.275, 0.40), (0.250, 0.62), (0.205, 0.705), (0.10, 0.735), (-0.10, 0.735), (-0.205, 0.705), (-0.250, 0.62), (-0.275, 0.40), (-0.268, 0.17))])
    front = lambda y, d: np.column_stack([hull(y)[:, 0] * (1 - 0.5 * d), hull(y)[:, 1] - 0.10 * np.clip((hull(y)[:, 2] - z - 0.40) / 0.33, 0, 1), z + 0.42 + (hull(y)[:, 2] - z - 0.42) * (1 - d)])
    s += [outward(M.skin([front(-0.60, 0.12) * np.array([1, 0, 1]) + np.array([0, -0.60, 0]), front(-0.56, 0.02) * np.array([1, 0, 1]) + np.array([0, -0.56, 0]), hull(-0.44), hull(0.38), front(0.56, 0.02), front(0.62, 0.10)]))]
    s += [M.strut(p(e * 0.279, -0.54, 0.405), p(e * 0.279, 0.54, 0.405), 0.014, 0.022) for e in SIDES]
    v = [(0.285, 0.405), (0.15, 0.36), (0.0, 0.20)]                      # the V on its nose, a round badge in it
    s += [M.tube([p(e * x, 0.630 - 0.24 * max(0, x - 0.15), h) for x, h in v], 0.016, 0.026, up=(0, 1.0, 0)) for e in SIDES] + [M.place(ring(0.072, 0.016, 0, 18), AHEAD, p(0, 0.632, 0.345)), M.place(lathe([(0.066, 0), (0.060, 0.010)], 16), AHEAD, p(0, 0.622, 0.345))]
    for e in SIDES:
        s += [M.place(lathe([(0.056, 0), (0.060, 0.02), (0.050, 0.035), (0.020, 0.045)], 14), AHEAD, p(e * 0.185, 0.612, 0.270)), M.place(lathe([(0.022, 0), (0.018, 0.02)], 8), AHEAD, p(e * 0.215, 0.605, 0.365)), M.tube([p(e * 0.265, 0.45, 0.50), p(e * 0.340, 0.50, 0.53)], 0.012), M.place(lathe([(0.038, 0), (0.036, 0.012)], 10), AHEAD, p(e * 0.350, 0.495, 0.535))]
        pane = lambda x0, x1: [p(e * x, y, h) for x, y, h in ((0.281, x0, 0.445), (0.281, x1, 0.445), (0.258, x1, 0.625), (0.258, x0, 0.625))]
        s += [M.tube(pane(a, a + 0.190), 0.017, closed=True) for a in (-0.52, -0.29, -0.06, 0.17)] + [M.tube([p(e * 0.140 + 0.108 * a, 0.632 - 0.36 * max(0, h - 0.44), h) for a, h in ((-1, 0.445), (1, 0.445), (0.85, 0.620), (-1, 0.630))] if e > 0 else [p(-(0.140 + 0.108 * a), 0.632 - 0.36 * max(0, h - 0.44), h) for a, h in ((-1, 0.445), (1, 0.445), (0.85, 0.620), (-1, 0.630))], 0.017, closed=True)]
        for y in (0.36, -0.36):
            s += [M.place(lathe([(0.095, -0.035), (0.112, -0.025), (0.112, 0.025), (0.095, 0.035)], 18), ROUND, p(e * 0.245, y, 0.112)), M.place(lathe([(0.055, 0), (0.045, 0.018), (0.015, 0.024)], 12), ROUND if e > 0 else ROUND @ lean(180, 0), p(e * 0.280, y, 0.112)), M.tube([p(e * 0.276, y + 0.140 * math.cos(b), 0.115 + 0.140 * math.sin(b)) for b in np.linspace(0, math.pi, 10)], 0.018, 0.026)]
        s += [M.strut(p(e * 0.281, 0.06, 0.18), p(e * 0.281, 0.06, 0.40), 0.008), M.strut(p(e * 0.285, 0.10, 0.37), p(e * 0.285, 0.15, 0.37), 0.012)]
    s += [M.tube([p(0.255 * x, y - (0.03 if abs(x) == 1 else 0), 0.150) for x in (-1, -0.8, 0.8, 1)], 0.030, 0.044) for y in (0.665,)] + [M.tube([p(0.255 * x, -0.645, 0.150) for x in (-1, 1)], 0.030, 0.044)]
    s += [M.sheet(lambda u, v: p(0.185 * u, -0.40 + 0.62 * v, 0.760 + 0.225 * v), np.linspace(-1, 1, 3), np.linspace(0, 1, 3), 0.030)]                                                       # the roof, up
    s += [M.sheet(lambda u, v: p(e * 0.180, -0.38 + 0.58 * u, 0.735 + (0.012 + 0.222 * u) * v) + np.array([0.012 * math.sin(20 * u) * v * (1 - v) * 4, 0, 0]), np.linspace(0, 1, 15), np.linspace(0, 1, 4), 0.012) for e in SIDES] + [M.strut(p(x, 0.215, 0.735), p(x, 0.215, 0.965), 0.014) for x in (-0.17, -0.06, 0.06, 0.17)]
    board = body([(-0.42, 0.016, 0.004, 0.040), (-0.30, 0.062, 0.012, 0.012), (0.0, 0.082, 0.014, 0.0), (0.26, 0.062, 0.012, 0.010), (0.42, 0.006, 0.004, 0.055)], 10)
    s += [M.place(M.join(board, profile([(-0.36, -0.01), (-0.28, -0.01), (-0.37, -0.09)], 0.010)), lean(20.0, 0), p(-0.04, -0.09, 0.925)), ring(0.96, 0.013, z, 60)]
    tent = M.join(outward(M.skin([np.array([(-0.105, y, 0), (0.105, y, 0), (0.008, y, 0.180), (-0.008, y, 0.180)]) for y in (-0.13, 0.11)])), M.strut((0, -0.15, 0.185), (0, 0.13, 0.185), 0.012), *(M.strut((0, y, 0.18), (0, y * 1.75, 0), 0.007, sides=3) for y in (-0.14, 0.12)), flat([(-0.050, 0.004), (0.050, 0.004), (0, 0.105)], 0.010) + np.array([0, 0.118, 0]))
    fire = M.join(*(M.strut((0.075 * math.cos(b), 0.075 * math.sin(b), 0.010), (-0.02 * math.cos(b), -0.02 * math.sin(b), 0.050), 0.022, sides=5) for b in np.arange(5) * TAU / 5), cone((0, 0, 0.03), (0.01, 0, 0.170), 0.036, 6), *(cone((0.02 * math.cos(b), 0.02 * math.sin(b), 0.03), (0.045 * math.cos(b), 0.045 * math.sin(b), 0.120), 0.020, 5) for b in (0.6, 2.7, 4.8)))
    deck = M.join(M.sheet(lambda u, v: np.array([0.055 * u, -0.10 + 0.20 * v, 0.055 + 0.17 * (1 - v) ** 1.7 - 0.028 * math.sin(math.pi * v)]), np.linspace(-1, 1, 3), np.linspace(0, 1, 7), 0.010), *(M.strut((e * 0.062, -0.11, 0.235), (e * 0.062, 0.09, 0), 0.013) for e in SIDES), *(M.strut((e * 0.062, -0.08, 0), (e * 0.062, 0.10, 0.060), 0.013) for e in SIDES), seated(None, 1.05) + np.array([0, -0.01, 0.075]))
    gull = M.join(perched() * 1.1)
    return still(*s), [troop(lambda k: (tent, deck, fire, deck, gull)[k % 5] * 1.15, 14, 0.96, z, 1.0, 7)]


def barrelorgan():
    """It has eight tunes, and the monkey has asked for a different street."""
    z = -0.70; p = at(z); s = []
    s += [box(p(-0.250, -0.230, 0.360), p(0.250, 0.130, 0.960)), box(p(-0.280, -0.260, 0.955), p(0.280, 0.160, 0.995)), box(p(-0.280, -0.260, 0.325), p(0.280, 0.160, 0.365)), flat([(-0.28, 0.0), (0.28, 0.0), (0.27, 0.06), (0.15, 0.09), (0.09, 0.17), (0.0, 0.21), (-0.09, 0.17), (-0.15, 0.09), (-0.27, 0.06)], 0.040) + p(0, 0.13, 0.995)]
    for i in range(9):                                                  # the pipes, tallest in the middle
        x = -0.204 + 0.051 * i; h = 0.42 - 0.045 * abs(i - 4)
        s += [M.strut(p(x, 0.160, 0.500), p(x, 0.160, 0.500 + h), 0.044, sides=9), cone(p(x, 0.160, 0.500), p(x, 0.160, 0.440), 0.020, 8), box(p(x - 0.014, 0.176, 0.530), p(x + 0.014, 0.188, 0.548))]
    s += [box(p(-0.250, 0.130, 0.395), p(0.250, 0.200, 0.440)), *(ball(p(x, 0.204, 0.418), (0.014,) * 3, 0) for x in np.linspace(-0.21, 0.21, 8)), *(M.strut(p(e * 0.258, 0.15, 0.36), p(e * 0.258, 0.15, 0.97), 0.034, sides=8) for e in SIDES)]
    s += [wheel(0.260, 0.024, 10, 26) + p(e * 0.330, -0.05, 0.260) for e in SIDES] + [M.place(lathe([(0.018, -0.35), (0.018, 0.35)], 8), ROUND, p(0, -0.05, 0.260))] + [M.strut(p(e * 0.190, -0.05, 0.26), p(e * 0.190, -0.05, 0.34), 0.040, 0.060) for e in SIDES]
    s += [M.tube([p(e * 0.215, 0.10, 0.335), p(e * 0.215, -0.30, 0.340), p(e * 0.215, -0.52, 0.440)], 0.026) for e in SIDES] + [M.strut(p(-0.23, 0.12, 0.335), p(-0.23, 0.17, 0.0), 0.024), M.strut(p(0.23, 0.12, 0.335), p(0.23, 0.17, 0.0), 0.024)]
    s += [M.strut(p(0.25, -0.15, 0.62), p(0.335, -0.15, 0.62), 0.024, sides=6), M.strut(p(0.335, -0.15, 0.62), p(0.335, -0.26, 0.70), 0.022), M.strut(p(0.335, -0.26, 0.70), p(0.410, -0.26, 0.70), 0.028, sides=6)]
    m = np.array([0.300, -0.56])                                        # the man: bowler, moustache, waistcoat
    q = lambda x, y, h: p(m[0] + x, m[1] + y, h)
    s += [limb([q(e * 0.050, 0, 0.42), q(e * 0.058, 0.02, 0.22), q(e * 0.060, 0.0, 0.03)], 0.090, 0.25, 8) for e in SIDES] + [body([(-0.05, 0.034, 0.026, 0.028), (0.04, 0.038, 0.028, 0.028), (0.12, 0.024, 0.018, 0.018)], 7) + q(e * 0.060, 0.01, 0) for e in SIDES]
    s += [lathe([(0.105, 0.38), (0.135, 0.46), (0.140, 0.58), (0.130, 0.70), (0.070, 0.76), (0.045, 0.79)], 12) * np.array([1.0, 0.84, 1.0]) + q(0, 0, 0), head(q(0, 0.015, 0.865), 0.088), M.tube([q(-0.075, 0.075, 0.835), q(-0.03, 0.100, 0.838), q(0, 0.100, 0.848), q(0.03, 0.100, 0.838), q(0.075, 0.075, 0.835)], 0.026), lathe([(0.125, 0.920), (0.128, 0.932), (0.084, 0.936), (0.082, 0.985), (0.055, 1.020), (0.020, 1.030)], 16) + q(0, 0.01, 0)]
    s += [limb(soft([q(0.120, 0.0, 0.700), q(0.200, 0.10, 0.585), q(0.150, 0.24, 0.640), p(0.395, -0.265, 0.700)], 3), 0.066, 0.35, 7), limb(soft([q(-0.120, 0.0, 0.700), q(-0.190, 0.03, 0.57), q(-0.16, 0.14, 0.50), p(0.215, -0.51, 0.445)], 3), 0.066, 0.35, 7)]
    k = lambda x, y, h: p(-0.03 + x, -0.03 + y, 0.995 + h)              # the monkey, in its fez, with its cup
    s += [body([(-0.06, 0.060, 0.050, 0.055), (-0.01, 0.066, 0.078, 0.095), (0.03, 0.050, 0.060, 0.150)], 10) + k(0, 0, 0), ball(k(0, 0.045, 0.255), (0.070, 0.064, 0.068), 2), ball(k(0, 0.100, 0.238), (0.044, 0.034, 0.034), 1), *(M.join(ball(k(e * 0.076, 0.040, 0.262), (0.016, 0.026, 0.030), 1), ball(k(e * 0.024, 0.108, 0.272), (0.012,) * 3, 0), limb([k(e * 0.045, 0.0, 0.05), k(e * 0.085, 0.09, 0.085), k(e * 0.070, 0.10, 0.008)], 0.036, 0.3, 6)) for e in SIDES)]
    s += [lathe([(0.046, 0.310), (0.036, 0.375)], 12) + k(0, 0.035, 0), M.tube([k(0, 0.035, 0.375), k(0.03, 0.035, 0.385), k(0.055, 0.035, 0.345)], 0.008), limb(soft([k(-0.05, 0.02, 0.180), k(-0.130, 0.06, 0.150), k(-0.150, 0.15, 0.210)], 3), 0.030, 0.2, 6), limb(soft([k(0.05, 0.02, 0.180), k(0.140, 0.03, 0.210), k(0.150, 0.03, 0.320)], 3), 0.030, 0.2, 6), lathe([(0.026, 0.205), (0.036, 0.275)], 10) + k(-0.150, 0.165, 0), M.tube(soft([k(0, -0.06, 0.04), k(0.03, -0.17, 0.03), k(0.10, -0.24, 0.10), k(0.13, -0.19, 0.20), k(0.08, -0.17, 0.18)], 4), 0.022, sides=5)]
    s += [ring(0.92, 0.013, z, 60)]
    child = M.join(walker("cap", 1.05), *(M.tube([(e * 0.03, 0, 0.21), (e * 0.09, 0.02, 0.26), (e * 0.10, 0.02, 0.33)], 0.015) for e in SIDES))
    lady = M.join(walker(None, 1.35, 0.02), lathe([(0.100, 0.0), (0.085, 0.08), (0.040, 0.21)], 11), lathe([(0.070, 0.345), (0.068, 0.352), (0.034, 0.356), (0.028, 0.385)], 10) + np.array([0, 0.02, 0]))
    dog = M.join(body([(-0.09, 0.024, 0.026, 0.090), (0.0, 0.030, 0.032, 0.092), (0.07, 0.030, 0.034, 0.098)], 7), ball((0, 0.100, 0.160), (0.032, 0.040, 0.032), 1), cone((0, 0.12, 0.17), (0, 0.175, 0.215), 0.020, 5), *(M.strut((e * 0.018, y, 0.08), (e * 0.018, y, 0), 0.016) for e in SIDES for y in (-0.07, 0.06)), M.tube([(0, -0.09, 0.10), (0, -0.13, 0.15)], 0.012))
    return still(*s), [troop(lambda i: (lady, child, dog, child)[i % 4] * 1.1, 14, 0.92, z, 1.0, 8), troop(lambda i: note(), 8, 0.60, z + 1.28, 1.0, -18, lean(10, 5), hop=0.07)]


def till():
    """It is one and eleven three, and it has not been that since the king."""
    z = -0.62; p = at(z); s = []
    s += [box(p(-0.46, -0.34, 0.0), p(0.46, 0.34, 0.045)), box(p(-0.42, -0.32, 0.045), p(0.42, 0.28, 0.235)), box(p(-0.44, -0.33, 0.235), p(0.44, 0.30, 0.268))]
    side = [(-0.31, 0.265), (0.28, 0.265), (0.285, 0.345), (0.20, 0.44), (0.09, 0.53), (0.03, 0.66), (0.0, 0.80), (-0.05, 0.86), (-0.27, 0.86), (-0.31, 0.80)]
    s += [M.place(flat([(y, h) for y, h in side], 0.80), np.array([[0, 1.0, 0], [1.0, 0, 0], [0, 0, 1.0]]))[:, ::-1] + p(0, 0, 0)]
    s += [M.tube([p(e * 0.408, y, h) for y, h in side], 0.022, 0.030, closed=True) for e in SIDES]
    scroll = lambda c, r, t: M.tube([p(e_ * 0.412, c[0] + r * (1 - 0.10 * u) * math.cos(t + u), c[1] + r * (1 - 0.10 * u) * math.sin(t + u)) for u in np.linspace(0, 8.5, 24)], 0.013)
    for e_ in SIDES:
        s += [scroll((-0.14, 0.62), 0.125, 0.5), scroll((-0.06, 0.40), 0.090, 3.0), scroll((-0.23, 0.38), 0.060, 1.0)]
    slope = lambda u: p(0, 0.285 - 0.195 * u, 0.345 + 0.185 * u); up = np.array([0, 0.62, 0.78])
    for r in range(4):                                                  # the keys on their stalks
        for c in range(8):
            a = slope(0.06 + 0.27 * r) + np.array([-0.325 + 0.093 * c, 0, 0]); b = a + up * 0.085
            s += [M.strut(a, b, 0.016), M.place(lathe([(0.030, 0), (0.034, 0.008), (0.028, 0.018)], 10), lean(-30, 0), b)]
    s += [box(p(-0.36, -0.24, 0.86), p(0.36, -0.06, 0.90)), *(M.strut(p(e * 0.35, -0.15, 0.90), p(e * 0.35, -0.15, 1.13), 0.036, sides=8) for e in SIDES), *(M.strut(p(-0.36, y, 1.115), p(0.36, y, 1.115), 0.022) for y in (-0.23, -0.07)), flat([(-0.37, 1.13), (0.37, 1.13), (0.36, 1.17), (0.20, 1.19), (0.12, 1.27), (0.0, 1.30), (-0.12, 1.27), (-0.20, 1.19), (-0.36, 1.17)], 0.050) + p(0, -0.15, 0), M.place(ring(0.050, 0.014, 0, 14), AHEAD, p(0, -0.12, 1.215))]
    figure = {"1": ((0, 1),), "2": ((-1, 1, 1, 1), (1, 1, 1, 0), (1, 0, -1, 0), (-1, 0, -1, -1), (-1, -1, 1, -1)), "3": ((-1, 1, 1, 1), (1, 1, 1, -1), (-0.6, 0, 1, 0), (-1, -1, 1, -1)), "4": ((-1, 1, -1, 0), (-1, 0, 1, 0), (0.7, 1, 0.7, -1))}
    for j, d in enumerate("1234"):                                      # what it says it comes to
        x = -0.24 + 0.16 * j; s += [box(p(x - 0.066, -0.165, 0.93), p(x + 0.066, -0.145, 1.10)), M.strut(p(x, -0.155, 0.90), p(x, -0.155, 0.94), 0.020)]
        bars = ((0, 1, 0, -1),) if d == "1" else figure[d]
        s += [M.strut(p(x + 0.030 * a - (0.003 if a < c else 0), -0.138, 1.015 + 0.052 * b), p(x + 0.030 * c, -0.138, 1.015 + 0.052 * h), 0.013) for a, b, c, h in bars]
    s += [M.strut(p(0.40, -0.08, 0.50), p(0.470, -0.08, 0.50), 0.045, sides=9), M.tube([p(0.470, -0.08, 0.50), p(0.475, 0.06, 0.60), p(0.475, 0.12, 0.70)], 0.030, sides=6), M.strut(p(0.44, 0.13, 0.715), p(0.56, 0.13, 0.715), 0.046, sides=8)]
    d = 0.24                                                            # the drawer, open, with what there is
    s += [box(p(-0.38, 0.27, 0.065), p(0.38, 0.28 + d, 0.085)), box(p(-0.41, 0.28 + d, 0.055), p(0.41, 0.31 + d, 0.225)), ball(p(0, 0.325 + d, 0.145), (0.034, 0.024, 0.024), 1), *(box(p(x - 0.008, 0.27, 0.085), p(x + 0.008, 0.28 + d, 0.170)) for x in (-0.37, -0.19, 0.0, 0.19, 0.37))]
    s += [lathe([(0.040, 0.026 * j), (0.040, 0.026 * j + 0.021)], 10) + p(-0.28 + 0.187 * i + 0.006 * (j % 2), 0.35 + 0.095 * k, 0.086) for i in range(4) for k in range(2) for j in range(2 + (i + k) % 3)]
    s += [ring(0.94, 0.013, z, 60)]
    bag = M.join(outward(M.skin([np.array([(-0.060, -0.036, 0), (0.060, -0.036, 0), (0.060, 0.036, 0), (-0.060, 0.036, 0)]), np.array([(-0.068, -0.042, 0.165), (0.068, -0.042, 0.165), (0.068, 0.042, 0.165), (-0.068, 0.042, 0.165)])])), M.strut((-0.02, 0, 0.15), (-0.055, 0, 0.275), 0.034, sides=6), ball((0.028, 0, 0.185), (0.032,) * 3, 1), *(M.tube([(0.05, 0.02 * j, 0.15), (0.07 + 0.01 * j, 0.03 * j, 0.24)], 0.018, 0.006) for j in SIDES))
    shopper = M.join(walker(None, 1.4, 0.02), lathe([(0.085, 0.08), (0.042, 0.21)], 10), lathe([(0.066, 0.360), (0.064, 0.367), (0.034, 0.371), (0.030, 0.402)], 10) + np.array([0, 0.02, 0]), box((0.075, -0.025, 0.06), (0.125, 0.045, 0.13)), M.tube([(0.10, -0.015, 0.13), (0.10, 0.01, 0.175), (0.10, 0.035, 0.13)], 0.009))
    return still(*s), [troop(lambda k: (shopper, bag, shopper, coin(0.085))[k % 4] * 1.1, 14, 0.94, z, 1.0, 7)]


WORKING_ENCORES = {k: within(f) for k, f in {"Brassdiver": diver, "Bagpiper": bagpiper, "Steamroller": steamroller, "Falseteeth": teeth, "Stegosaurus": stegosaurus, "Mermaidrock": mermaid,
                                             "Harpist": harpist, "Piggybank": piggybank, "Gondolier": gondola, "Campervan": campervan, "Barrelorgan": barrelorgan, "Shoptill": till}.items()}
