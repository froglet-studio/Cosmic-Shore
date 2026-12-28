"""TWELVE MORE NUCLEI made as those in marvels.py are: a gumball machine, a toaster, a kangaroo, a frog who is king, a longship, a lion on a rock, a shoe with a family in it, an
accordion, a wheelbarrow, a circus cannon, a tuba and a boxing ring."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import mouse, seated
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, person, still, troop, within
from .roundabouts import ears, legs
from .spectacles import perched
from .toybox import box
from .working import outward

TAU = 2 * math.pi
AHEAD = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])         # a lathe laid so that its up is y
ROUND = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])          # a lathe laid so that its up is x


def wheel(r, w, spokes=6, sides=22):
    """A cart's wheel in the yz plane, its axle along x."""
    t = np.arange(sides) * TAU / sides
    return M.join(M.tube(np.column_stack([0 * t, r * np.cos(t), r * np.sin(t)]), w, w * 1.6, up=(1.0, 0, 0), closed=True, sides=4), M.place(lathe([(r * 0.16, -w), (r * 0.16, w)], 8), ROUND),
                  *(M.strut((0, 0, 0), (0, r * math.cos(a), r * math.sin(a)), w * 0.7, sides=4) for a in np.arange(spokes) * TAU / spokes))


def gumball():
    """One penny. You do not get to choose the colour, and that is the whole of the game."""
    z = -0.80; c = z + 1.02; r = 0.415
    s = [lathe([(0.30, z), (0.33, z + 0.03), (0.30, z + 0.10), (0.17, z + 0.15), (0.13, z + 0.22), (0.20, z + 0.30), (0.25, z + 0.33), (0.25, z + 0.62), (0.28, z + 0.65)], 20)]
    s += [M.tube([on(r * math.cos(b), a, c + r * math.sin(b)) for b in np.linspace(-1.02, 1.22, 13)], 0.017, sides=4) for a in np.arange(10) * TAU / 10]
    s += [ring(r * math.cos(b), 0.014, c + r * math.sin(b), 30) for b in (0.0, 0.62)]
    s += [lathe([(0.17, c + 0.375), (0.19, c + 0.40), (0.17, c + 0.44), (0.06, c + 0.48), (0.035, c + 0.50)], 18), ball((0, 0, c + 0.525), (0.038,) * 3, 1)]
    s += [ball((0.335 * math.cos(2.39996 * k) * math.sqrt((k % 26 + 0.6) / 26), 0.335 * math.sin(2.39996 * k) * math.sqrt((k % 26 + 0.6) / 26), c - 0.265 + 0.092 * (k // 26) + 0.055 * ((k % 26) / 26)), (0.050,) * 3, 1) for k in range(52)]
    s += [M.place(lathe([(0.085, 0), (0.085, 0.030), (0.070, 0.036)], 16), AHEAD, (0, 0.235, z + 0.50)), M.strut((-0.075, 0.285, z + 0.47), (0.075, 0.285, z + 0.53), 0.034, 0.030, sides=4), box((-0.065, 0.22, z + 0.335), (0.065, 0.30, z + 0.405)), box((-0.075, 0.30, z + 0.33), (0.075, 0.33, z + 0.36))]
    s += [ring(0.55, 0.012, z, 40), ring(0.98, 0.013, z, 60)]
    gum = lambda k: M.join(walker("cap" if k % 2 else None, 1.15), ball((0, 0.150, 0.225), (0.052 + 0.012 * (k % 3),) * 3, 1))
    coin = M.place(lathe([(0.075, -0.010), (0.075, 0.010)], 12), ROUND, (0.0, 0.17, 0.12))
    return still(*s), [troop(lambda k: M.join(walker(None, 1.15), coin) if k % 3 == 0 else gum(k), 17, 0.82, z, 1.0, 9), troop(lambda k: ball((0, 0, 0), (0.046,) * 3, 1), 14, 0.66, 0.10, 1.0, 26, lean(12, -10), hop=0.16)]


def slice_(size=1.0, thick=0.05):
    """A slice of bread standing across y, its foot at nothing."""
    half = [(0.42, 0.0), (0.43, 0.52), (0.50, 0.62), (0.50, 0.76), (0.40, 0.88), (0.18, 0.93)]
    p = np.array(half + [(-x, h) for x, h in half[::-1]]) * size
    return M.slab(p, thick)


def toaster():
    """It comes up when it is ready, and never when anybody is looking."""
    z = -0.62; L, w, h = 0.52, 0.27, 0.62
    side = [(-w, 0.06), (w, 0.06), (w + 0.03, 0.16), (w + 0.02, h - 0.12), (w - 0.08, h), (0.155, h), (0.155, h - 0.14), (0.065, h - 0.14), (0.065, h), (-0.065, h), (-0.065, h - 0.14), (-0.155, h - 0.14), (-0.155, h), (-w + 0.08, h), (-w - 0.02, h - 0.12), (-w - 0.03, 0.16)]
    low = [(-w, 0.06), (w, 0.06), (w + 0.03, 0.16), (w + 0.02, h - 0.14), (-w - 0.02, h - 0.14), (-w - 0.03, 0.16)]
    def run(sec, a, b): return outward(M.skin([np.array([(x, y, z + q) for y, q in sec]) for x in (a, b)]))
    s = [run(low, -L, L)]
    s += [run([(a, h - 0.15), (b, h - 0.15), (b, h - 0.02), ((a + b) / 2, h), (a, h - 0.02)], -L, L) for a, b in ((-w - 0.01, -0.155), (-0.065, 0.065), (0.155, w + 0.01))]
    s += [box((e * L - 0.035, -w - 0.045, z + 0.03), (e * L + 0.035, w + 0.045, z + h + 0.015)) for e in (-1, 1)] + [box((e * 0.40 - 0.06, f * 0.18 - 0.05, z), (e * 0.40 + 0.06, f * 0.18 + 0.05, z + 0.07)) for e in (-1, 1) for f in (-1, 1)]
    s += [box((L + 0.03, -0.025, z + 0.20), (L + 0.050, 0.025, z + 0.52)), box((L + 0.03, -0.085, z + 0.46), (L + 0.13, 0.085, z + 0.51)), M.place(lathe([(0.055, 0), (0.050, 0.05)], 12), ROUND, (L + 0.03, 0.14, z + 0.22))]
    s += [M.strut((-0.36 + 0.12 * k, w + 0.030, z + 0.18), (-0.36 + 0.12 * k, w + 0.024, z + 0.44), 0.020, 0.020, sides=4) for k in range(7)]
    s += [M.place(slice_(0.80, 0.070), lean(-4, 5), (0.02, 0.11, z + 0.45)), M.place(slice_(0.80, 0.070), lean(3, -7), (-0.02, -0.11, z + 0.66))]
    s += [M.tube([(-L, 0, z + 0.12), (-L - 0.12, 0, z + 0.10), (-L - 0.16, 0.12, z + 0.02), (-L - 0.10, 0.30, z + 0.012), (-L + 0.02, 0.46, z + 0.012)], 0.022, sides=5)]
    s += [ring(0.98, 0.013, z, 60)]
    jam = M.join(lathe([(0.070, 0), (0.078, 0.012), (0.078, 0.125), (0.062, 0.145)], 12), lathe([(0.074, 0.145), (0.074, 0.180)], 12), box((-0.045, 0.070, 0.035), (0.045, 0.084, 0.105)))
    egg = M.join(lathe([(0.050, 0), (0.022, 0.020), (0.018, 0.045), (0.050, 0.070), (0.058, 0.110)], 11), ball((0, 0, 0.135), (0.048, 0.048, 0.066), 1))
    def porter(k):
        if k % 4 == 0: return M.join(walker(None, 1.05), M.place(slice_(0.22, 0.028), lean(-78, 0), (0, -0.075, 0.262)))
        if k % 4 == 1: return jam
        if k % 4 == 2: return M.join(walker("cap", 1.05), M.strut((0.05, -0.13, 0.235), (0.05, 0.02, 0.225), 0.022, sides=5), M.strut((0.05, 0.02, 0.225), (0.05, 0.23, 0.215), 0.012, 0.044, up=(0, 0, 1.0), sides=4))
        return egg
    return still(*s), [troop(porter, 16, 0.83, z, 1.0, -8)]


def roo(joey=False, n=9):
    """A kangaroo sitting up, y forward, about 0.4 high."""
    s = [M.tube([(0, -0.085, 0.080), (0, -0.065, 0.135), (0, -0.020, 0.200), (0, 0.018, 0.255), (0, 0.032, 0.300), (0, 0.040, 0.335)], 1.0, sides=n, taper=lambda t: float(np.interp(t, (0, 0.2, 0.4, 0.6, 0.8, 1.0), (0.120, 0.165, 0.135, 0.098, 0.056, 0.050))))]
    s += [M.tube([(0, -0.10, 0.075), (0, -0.20, 0.034), (0, -0.30, 0.020), (0, -0.39, 0.030), (0, -0.45, 0.065)], 0.066, sides=max(5, n - 2), taper=lambda t: 1.15 - 0.80 * t)]
    s += [ball((0, 0.060, 0.350), (0.040, 0.052, 0.040), 1), M.tube([(0, 0.080, 0.345), (0, 0.120, 0.333), (0, 0.150, 0.328)], 0.046, 0.040, sides=max(5, n - 3), taper=lambda t: 1.15 - 0.45 * t), ball((0, 0.154, 0.334), (0.014, 0.010, 0.011), 0), *(ball((e * 0.034, 0.082, 0.362), (0.008, 0.011, 0.012), 0) for e in (-1, 1)), *(ball((e * 0.032, 0.036, 0.420), (0.017, 0.010, 0.052), 1 if n > 6 else 0) for e in (-1, 1))]
    for e in (-1, 1):
        s += [M.tube([(e * 0.062, -0.065, 0.120), (e * 0.078, 0.030, 0.105), (e * 0.074, -0.055, 0.032)], 0.066, sides=max(4, n - 3), taper=lambda t: 1.4 - 0.75 * t), M.tube([(e * 0.074, -0.070, 0.016), (e * 0.076, 0.030, 0.012), (e * 0.076, 0.105, 0.010)], 0.032, 0.022, sides=4)]
        s += [M.tube([(e * 0.040, 0.022, 0.255), (e * 0.052, 0.075, 0.215), (e * 0.036, 0.115, 0.225)], 0.020, sides=4)]
    if joey:
        s += [M.tube([(0.052 * math.cos(b), 0.030 + 0.040 * math.sin(b), 0.168) for b in np.arange(12) * TAU / 12], 0.014, sides=4, closed=True), ball((0, 0.045, 0.140), (0.050, 0.046, 0.044), 1), ball((0, 0.075, 0.205), (0.024, 0.030, 0.024), 1), ball((0, 0.103, 0.199), (0.012, 0.015, 0.011), 0), *(ball((e * 0.017, 0.062, 0.244), (0.008, 0.006, 0.026), 0) for e in (-1, 1))]
    return M.join(*s)


def kangaroo():
    """There is somebody else in there and they have an opinion about the driving."""
    z = -0.72
    s = [roo(True, 12) * 3.0 + np.array([0, 0.20, z]), ring(0.98, 0.013, z, 60)]
    s += [M.join(M.strut((0, 0, 0), (0, 0, 0.09), 0.030, sides=5), *(cone((0.02 * math.cos(b), 0.02 * math.sin(b), 0.04), (0.10 * math.cos(b), 0.10 * math.sin(b), 0.17 + 0.03 * (j % 2)), 0.016, 4) for j, b in enumerate(np.arange(9) * TAU / 9))) + on(0.60, a, z) for a in (0.35, 2.4, 3.6)]
    small = roo(False, 6)
    boxer = M.join(small, *(ball((e * 0.040, 0.130, 0.235), (0.030, 0.034, 0.030), 1) for e in (-1, 1)))
    return still(*s), [troop(lambda k: (boxer if k % 4 == 2 else small) * (0.72 if k % 3 else 0.92) + np.array([0, 0, 0.10 * abs(math.sin(1.9 * k))]), 13, 0.80, z, 1.0, 12)]


def frog(n=1, q=8):
    """A frog sitting, y forward, about 0.3 high."""
    s = [M.tube([(0, -0.16, 0.050), (0, -0.09, 0.090), (0, 0.02, 0.150), (0, 0.10, 0.190)], 0.200, 0.150, sides=q, taper=lambda t: 0.55 + 1.5 * t * (1.15 - t)), ball((0, 0.105, 0.190), (0.098, 0.086, 0.052), n), ball((0, 0.075, 0.125), (0.078, 0.066, 0.062), n)]
    for e in (-1, 1):
        s += [ball((e * 0.062, 0.095, 0.240), (0.034, 0.034, 0.034), n), ball((e * 0.070, 0.123, 0.246), (0.015, 0.010, 0.018), 0)]
        s += [M.tube([(e * 0.085, -0.12, 0.060), (e * 0.170, 0.015, 0.105), (e * 0.140, -0.10, 0.022)], 0.062, sides=max(4, q - 2), taper=lambda t: 1.25 - 0.55 * t), *(M.tube([(e * 0.140, -0.10, 0.018), (e * (0.175 + d), 0.03 - 0.4 * abs(d), 0.008)], 0.018, sides=3) for d in (-0.035, 0.0, 0.040))]
        s += [M.tube([(e * 0.085, 0.060, 0.120), (e * 0.125, 0.105, 0.065), (e * 0.110, 0.130, 0.014)], 0.034, sides=max(4, q - 3)), *(M.tube([(e * 0.110, 0.130, 0.012), (e * 0.110 + d, 0.180 - 0.3 * abs(d), 0.007)], 0.014, sides=3) for d in (-0.035, 0.0, 0.035))]
    return M.join(*s)


def crown(r, h, n=7, sides=14):
    """A crown standing on z."""
    s = [lathe([(r, 0), (r * 1.06, h * 0.22), (r * 0.94, h * 0.24)], sides)]
    return M.join(*s, *(cone(on(r * 0.98, a, h * 0.15), on(r * 1.22, a, h), r * 0.24, 4) for a in np.arange(n) * TAU / n), *(ball(on(r * 1.22, a, h * 1.03), (r * 0.10,) * 3, 0) for a in np.arange(n) * TAU / n))


def lily(r, n=16, gap=0.5):
    """A lily pad lying on z = 0, with its notch."""
    a = np.linspace(gap / 2, TAU - gap / 2, n)
    return M.slab(np.concatenate([[(0.18 * r, 0)], np.column_stack([r * np.cos(a), r * np.sin(a)])]), 0.018) @ np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]).T


def frogking():
    """He has been kissed twice and it has made no difference and he has asked them to stop."""
    z = -0.62
    s = [frog(2, 14) * 2.75 + np.array([0, -0.06, z + 0.045]), crown(0.150, 0.185) + np.array([0, 0.16, z + 0.715]), lily(0.66, 30) + np.array([0, 0, z + 0.02]), ring(0.98, 0.013, z, 60)]
    s += [M.strut((0.44, 0.35, z + 0.03), (0.40, 0.33, z + 0.88), 0.024, sides=6), ball((0.398, 0.329, z + 0.92), (0.046,) * 3, 1), *(M.strut((0.40, 0.33, z + 0.87), (0.40 + 0.055 * math.cos(b), 0.33 + 0.055 * math.sin(b), z + 0.94), 0.012, sides=3) for b in np.arange(4) * TAU / 4)]
    little = frog(0, 5) * 0.62
    bud = M.join(*(cone((0, 0, 0.02), on(0.09 if j % 2 else 0.05, b, 0.10 if j % 2 else 0.15), 0.030, 4) for j, b in enumerate(np.arange(8) * TAU / 8)))
    def court(k):
        if k % 3 == 2: return M.join(lily(0.13, 10) + np.array([0, 0, 0.012]), bud)
        return M.join(lily(0.15, 10) + np.array([0, 0, 0.012]), little + np.array([0, 0, 0.022])) if k % 3 else little + np.array([0, 0, 0.17])
    fly = M.join(ball((0, 0, 0), (0.020, 0.036, 0.018), 1), ball((0, 0.040, 0.002), (0.016,) * 3, 0), *(M.slab(np.array([(e * 0.012, 0.012), (e * 0.090, -0.004), (e * 0.080, -0.045), (e * 0.012, -0.012)]), 0.008) @ np.array([[1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]]).T + np.array([0, 0, 0.016]) for e in (-1, 1)))
    return still(*s), [troop(court, 13, 0.80, z, 1.0, 8), troop(lambda k: fly * 1.1, 11, 0.56, 0.42, 1.0, -34, lean(14, 6), hop=0.12)]


def longship():
    """They only want to see the monastery. They have all said so."""
    z = -0.40; L = 0.80; s = []
    t = np.linspace(-1, 1, 17)
    beam = lambda q: 0.225 * (1 - abs(q) ** 2.6) + 0.030
    rail = lambda q: z + 0.16 + 0.20 * abs(q) ** 3.2
    keel = lambda q: z - 0.10 + 0.26 * abs(q) ** 3.0
    rows = []
    for q in t:                                                        # a hull with a wall, open on top
        b, h, k = beam(q), rail(q), keel(q); m = (h + k) / 2
        out = [(-b, h), (-0.90 * b, m), (-0.03 * min(1, b / 0.05), k), (0.03 * min(1, b / 0.05), k), (0.90 * b, m), (b, h)]
        inn = [(0.82 * b, h - 0.008), (0.62 * b, m + 0.02), (0.0, min(m, k + 0.06)), (-0.62 * b, m + 0.02), (-0.82 * b, h - 0.008)]
        rows.append(np.array([(x, q * L, y) for x, y in out + inn]))
    s.append(outward(M.skin(rows)))
    s += [M.tube([(e * (beam(q) + 0.006), q * L, rail(q)) for q in t], 0.018, sides=4) for e in (-1, 1)]
    s += [M.tube([(0, 0.77, z + 0.22), (0, 0.86, z + 0.42), (0, 0.84, z + 0.60), (0, 0.80, z + 0.70), (0, 0.86, z + 0.76)], 0.052, sides=7, taper=lambda q: 1.2 - 0.3 * q), M.join(ball((0, 0.885, z + 0.765), (0.036, 0.062, 0.036), 1), cone((0, 0.92, z + 0.755), (0, 0.985, z + 0.735), 0.022, 5), *(cone((e * 0.018, 0.86, z + 0.79), (e * 0.030, 0.82, z + 0.86), 0.013, 4) for e in (-1, 1))), M.tube([(0, -0.77, z + 0.22), (0, -0.87, z + 0.44), (0, -0.84, z + 0.62), (0, -0.76, z + 0.66), (0, -0.74, z + 0.58), (0, -0.79, z + 0.55)], 0.044, sides=6, taper=lambda q: 1.2 - 0.7 * q)]
    s += [M.strut((0, 0, z - 0.02), (0, 0, z + 1.18), 0.036, sides=7), M.strut((-0.46, 0.02, z + 1.08), (0.46, 0.02, z + 1.08), 0.028, sides=6), M.slab(np.array([(0, 0.02), (-0.13, 0.05), (-0.13, -0.05)]), 0.012) @ lean(-90, 0).T + np.array([-0.02, 0, z + 1.20])]
    stripes = 7
    for k in range(stripes):                                           # a striped sail: every second cloth stands proud of the one beside it
        a, b = -0.44 + 0.88 * k / stripes, -0.44 + 0.88 * (k + 1) / stripes; d = 0.026 if k % 2 else 0.012
        cloth = [np.array([(x, y + 0.02 + 0.20 * math.sin(math.pi * v) * (1 - 0.5 * (x / 0.44) ** 2), z + 1.07 - 0.66 * v) for x, y in ((a, 0), (b, 0), (b, d), (a, d))]) for v in np.linspace(0, 1, 8)]
        s.append(outward(M.skin(cloth)))
    s += [M.strut((e * 0.44, 0.03, z + 0.41), (e * 0.17, -0.30, z + 0.17), 0.009, sides=3) for e in (-1, 1)] + [M.strut((0, 0, z + 1.14), (0, f * 0.76, z + 0.30), 0.009, sides=3) for f in (-1, 1)]
    for j, y in enumerate(np.linspace(-0.46, 0.46, 7)):
        for e in (-1, 1):
            b = beam(y / L)
            s += [M.place(lathe([(0.066, 0), (0.060, 0.014), (0.022, 0.020), (0.016, 0.032)], 11), ROUND if e > 0 else -ROUND @ np.diag([-1.0, 1.0, 1.0]), (e * (b + 0.010), y, rail(y / L) - 0.015))]
            s += [M.strut((e * 0.6 * b, y, rail(y / L) + 0.03), (e * (b + 0.30), y - 0.10, z - 0.13), 0.014, sides=4), M.strut((e * (b + 0.24), y - 0.08, z - 0.10), (e * (b + 0.36), y - 0.12, z - 0.17), 0.012, 0.044, sides=4)]
            if j % 2 == 0: s.append(yaw(M.join(*person(0.0, 0.03, None), *(cone((f * 0.026, 0.04, 0.160), (f * 0.052, 0.04, 0.200), 0.010, 4) for f in (-1, 1))) * 1.15, 0, (e * 0.5 * b, y, z + 0.08)))
    wave = lambda k: M.tube([(0, y, 0.030 * math.sin(6.0 * y / 0.17 + 1.6)) for y in np.linspace(-0.17, 0.17, 9)], 0.022, sides=4, taper=lambda q: 0.3 + 1.4 * math.sin(math.pi * q))
    fin = M.join(body([(-0.12, 0.010, 0.014, 0.02), (-0.05, 0.034, 0.036, 0.055), (0.03, 0.036, 0.038, 0.050), (0.09, 0.016, 0.016, 0.018)], 7), cone((0, -0.02, 0.08), (0, -0.065, 0.135), 0.020, 4), M.tube([(0, 0.08, 0.02), (0, 0.13, 0.005)], 0.012, sides=4), *(M.tube([(0, -0.115, 0.02), (e * 0.055, -0.155, 0.010)], 0.018, 0.010, sides=4) for e in (-1, 1)))
    return still(*s), [troop(lambda k: fin * 1.15 if k % 4 == 1 else wave(k), 16, 0.80, z - 0.10, 1.0, -9), troop(lambda k: perched(0.05) * 0.9, 5, 0.42, z + 1.05, 1.0, 22, lean(8, 6))]


def lion(big=True):
    """A lion standing, y forward, feet at nothing, about 0.36 high."""
    n, q = (1, 9) if big else (0, 6)
    s = [body([(-0.20, 0.036, 0.046, 0.215), (-0.12, 0.062, 0.068, 0.205), (0.0, 0.054, 0.062, 0.200), (0.10, 0.064, 0.078, 0.212), (0.17, 0.044, 0.056, 0.240)], q), *legs(((0.105, -0.135), 0.042), 0.180, 0.012, 0.046, 0.05)]
    s += [ball((0, 0.225, 0.285), (0.046, 0.050, 0.048), n), ball((0, 0.270, 0.270), (0.026, 0.028, 0.023), n), M.tube([(0, -0.20, 0.225), (0, -0.27, 0.19), (0, -0.30, 0.12), (0, -0.35, 0.11)], 0.014, sides=4), ball((0, -0.360, 0.112), (0.020, 0.030, 0.020), 0)]
    return s


def mane(r, n, y, h):
    """A mane: locks standing out round a face that looks along y."""
    return [cone((r * 0.55 * math.cos(a), y - 0.02, h + r * 0.55 * math.sin(a)), (r * (1.22 if j % 2 else 1.08) * math.cos(a), y - 0.055 - 0.02 * (j % 2), h + r * (1.22 if j % 2 else 1.08) * math.sin(a)), r * 0.46, 4) for j, a in enumerate(np.arange(n) * TAU / n)]


def lionrock():
    """All of this, and also that bit over there, which is really shade."""
    z = -0.70
    rock = lambda pts: outward(M.skin([np.array([(x, y, h) for x, y in p]) for h, p in pts]))
    ringed = lambda r, a0, dy, k=9: [(r * (1 + 0.10 * math.sin(3 * a + a0)) * math.cos(a), dy + r * (1 + 0.12 * math.cos(2 * a + a0)) * math.sin(a)) for a in np.arange(k) * TAU / k]
    s = [rock([(z, ringed(0.56, 0.3, -0.10)), (z + 0.16, ringed(0.50, 0.6, -0.11)), (z + 0.20, ringed(0.42, 1.0, -0.12))]), rock([(z + 0.19, ringed(0.36, 1.4, -0.14)), (z + 0.38, ringed(0.31, 1.9, -0.12)), (z + 0.41, ringed(0.26, 2.2, -0.12))])]
    slab_ = np.array([(-0.20, -0.36), (0.20, -0.36), (0.235, 0.05), (0.14, 0.42), (0.0, 0.52), (-0.14, 0.42), (-0.235, 0.05)])
    s += [M.place(outward(M.skin([np.column_stack([slab_ * f, np.full(7, h)]) for h, f in ((0.0, 0.86), (0.055, 1.0), (0.09, 0.95))])), lean(9, 0), (0, 0.0, z + 0.43))]
    big = M.join(*lion(), ball((0, 0.150, 0.262), (0.070, 0.055, 0.078), 1), *mane(0.082, 13, 0.196, 0.282), *mane(0.100, 13, 0.150, 0.262), M.tube([(0, 0.24, 0.275), (0, 0.295, 0.268)], 0.046, 0.038, sides=6), ball((0, 0.298, 0.282), (0.018, 0.010, 0.012), 0), *(ball((e * 0.022, 0.266, 0.306), (0.009,) * 3, 0) for e in (-1, 1)), *ears(0.215, 0.325, 0.034, 0.024, 0.016))
    s += [M.place(big * 2.0, lean(4, 0), (0, 0.0, z + 0.505)), ring(0.98, 0.013, z, 60)]
    lioness = M.join(*lion(False), *ears(0.215, 0.325, 0.030, 0.026, 0.014)); cub = lioness * 0.48
    grass = M.join(*(cone((0.03 * math.cos(b), 0.03 * math.sin(b), 0), (0.085 * math.cos(b), 0.085 * math.sin(b), 0.17 + 0.05 * (j % 3)), 0.012, 3) for j, b in enumerate(np.arange(8) * TAU / 8)))
    return still(*s), [troop(lambda k: (lioness * 0.95, cub + np.array([0.03, 0.05, 0]), grass, cub)[k % 4], 15, 0.81, z, 1.0, 7), troop(lambda k: perched(0.07) * 0.9, 6, 0.45, 0.66, 1.0, -20, lean(8, 6))]


def shoehouse():
    """She has asked the council, and the council has said that it is not a house, it is footwear."""
    z = -0.66; s = []
    # the boot's outline from the side as rows from the sole up: (height, back, front, half width)
    rows = [(0.06, -0.40, 0.56, 0.170), (0.14, -0.42, 0.60, 0.205), (0.26, -0.41, 0.58, 0.205), (0.36, -0.39, 0.44, 0.200), (0.44, -0.37, 0.20, 0.195), (0.56, -0.36, 0.10, 0.195), (0.76, -0.37, 0.08, 0.200), (0.94, -0.39, 0.09, 0.210)]
    def oval(h, b, f, w, n=18):
        c, r = (b + f) / 2, (f - b) / 2
        return np.array([(w * math.copysign(abs(math.cos(a)) ** 0.75, math.cos(a)), c + r * math.sin(a), z + h) for a in np.arange(n) * TAU / n])
    s.append(outward(M.skin([oval(*r) for r in rows])))
    s += [outward(M.skin([oval(0.0, -0.43, 0.61, 0.205), oval(0.065, -0.44, 0.63, 0.220)])), M.tube(oval(0.94, -0.40, 0.10, 0.215), 0.050, sides=5, closed=True)]
    top = z + 0.96; c = -0.15
    s += [outward(M.skin([np.array([(x, y, h) for x, y in ((-w, c - d), (w, c - d), (w, c + d), (-w, c + d))]) for h, w, d in ((top, 0.27, 0.32), (top + 0.03, 0.27, 0.32), (top + 0.36, 0.02, 0.22))])), box((0.06, c - 0.16, top + 0.12), (0.15, c - 0.07, top + 0.42)), box((0.045, c - 0.175, top + 0.42), (0.165, c - 0.055, top + 0.455))]
    s += [M.strut((-0.27 + 0.015, c + e * 0.33, top + 0.02), (0.27 - 0.015, c + e * 0.33, top + 0.02), 0.022, sides=4) for e in (-1, 1)]
    for j, (h, y) in enumerate(((0.44, 0.215), (0.53, 0.130), (0.63, 0.110), (0.73, 0.098), (0.83, 0.100))):  # laces, crossed
        s += [M.strut((-0.085, y, z + h), (0.085, y + 0.004, z + h + 0.075), 0.018, sides=4), M.strut((0.085, y, z + h), (-0.085, y + 0.004, z + h + 0.075), 0.018, sides=4)] + [ball((e * 0.090, y, z + h), (0.018,) * 3, 0) for e in (-1, 1)]
    for e in (-1, 1):                                                  # a door in the heel on one side, windows everywhere else
        s += [M.join(box((e * 0.212 - 0.012, y - 0.055, z + h - 0.055), (e * 0.212 + 0.012, y + 0.055, z + h + 0.055)), M.strut((e * 0.229, y - 0.07, z + h), (e * 0.229, y + 0.07, z + h), 0.010, sides=4), M.strut((e * 0.229, y, z + h - 0.07), (e * 0.229, y, z + h + 0.07), 0.010, sides=4), box((e * 0.215 - 0.03, y - 0.08, z + h - 0.085), (e * 0.215 + 0.03, y + 0.08, z + h - 0.065))) for y, h in ((-0.14, 0.52), (-0.14, 0.78), (0.24, 0.24))]
        s += [box((e * 0.212 - 0.012, -0.24, z + 0.07), (e * 0.212 + 0.012, -0.11, z + 0.31)), ball((e * 0.230, -0.13, z + 0.18), (0.011,) * 3, 0), box((min(e * 0.20, e * 0.32), -0.26, z), (max(e * 0.20, e * 0.32), -0.09, z + 0.045))]
    s += [ring(0.98, 0.013, z, 60)] + [yaw(walker(None, 0.95), a, (0.05 * i, 0.30 + 0.09 * i, z + 0.375 - 0.045 * i)) for i, a in ((0, 0.6), (2, -1.2))]
    pram = M.join(M.tube([(0, 0.02, 0.10), (0, 0.10, 0.105), (0, 0.19, 0.12)], 0.095, 0.075, sides=8), *(wheel(0.036, 0.008, 4, 9) + np.array([e * 0.05, y, 0.036]) for e in (-1, 1) for y in (0.06, 0.16)), M.strut((0, 0.02, 0.12), (0, -0.05, 0.17), 0.012, sides=4))
    hoop = M.tube([(0.07, 0.10 + 0.075 * math.cos(b), 0.075 + 0.075 * math.sin(b)) for b in np.arange(12) * TAU / 12], 0.010, sides=4, closed=True)
    kids = lambda k: (M.join(walker("cap", 0.95), pram + np.array([0, 0.13, 0])), walker(None, 0.80), M.join(walker("cap", 0.75), hoop), walker(None, 0.62), M.join(walker(None, 0.85), M.strut((0.03, 0.06, 0.12), (0.03, 0.05, 0.30), 0.005, sides=3), ball((0.03, 0.05, 0.345), (0.040, 0.040, 0.048), 1)))[k % 5]
    return still(*s), [troop(kids, 20, 0.82, z, 1.15, 9)]


def accordion():
    """It is breathing in. There is still time to leave."""
    z = -0.30; s = []; R0 = 0.62; n = 13; spread = 1.45
    w, h = 0.19, 0.30
    fold = lambda a, k: np.array([(math.sin(a) * (R0 + v), u, math.cos(a) * (R0 + v) - R0 + 0.12) for u, v in ((-k * w, -k * h), (k * w, -k * h), (k * w, k * h), (-k * w, k * h))])
    rows = [fold(-spread / 2 + spread * j / (2 * n), 1.0 if j % 2 == 0 else 0.80) for j in range(2 * n + 1)]
    s.append(outward(M.skin(rows)))
    for j in range(0, 2 * n + 1, 2):                                   # a bright edge along the crest of every fold
        s.append(M.tube(rows[j], 0.016, sides=4, closed=True))
    for e in (-1, 1):
        a = e * spread / 2; way = np.array([math.cos(a), 0, -math.sin(a)]) * e; up = np.array([math.sin(a), 0, math.cos(a)]); mid = up * R0 - np.array([0, 0, R0 - 0.12])
        T = np.column_stack([way, np.array([0, 1.0, 0]) , np.cross(way, np.array([0, 1.0, 0]))])
        hh = h * 1.10; ww = w * 1.10; sgn = np.sign(T[:, 2] @ up)
        put = lambda soup: M.place(soup, T, mid)
        s += [put(box((0.0, -ww, -hh), (0.17, ww, hh))), put(M.join(*(box((0.17, x - 0.03, -hh * 0.96), (0.185, x + 0.03, hh * 0.96)) for x in (-ww * 0.72, ww * 0.72))))]
        if e > 0:                                                      # keys on one end
            s += [put(M.join(box((0.03, ww, -hh * 0.98), (0.15, ww + 0.075, hh * 0.98)), *(box((0.045, ww + 0.075, -hh * 0.94 + q * hh * 0.145), (0.165, ww + 0.095, -hh * 0.94 + q * hh * 0.145 + hh * 0.120)) for q in range(13)), *(box((0.030, ww + 0.095, -hh * 0.94 + q * hh * 0.145 - hh * 0.045), (0.105, ww + 0.118, -hh * 0.94 + q * hh * 0.145 + hh * 0.035)) for q in (1, 2, 4, 5, 6, 8, 9, 11, 12))))]
        else:                                                          # buttons on the other
            s += [put(M.join(*(M.place(lathe([(0.017, 0), (0.015, 0.024)], 7), AHEAD, (0.045 + 0.042 * i, ww, -hh * 0.80 + q * hh * 0.20)) for i in range(3) for q in range(9))))]
        s += [put(M.tube([(0.185, 0, sgn * hh * 0.85), (0.27, 0, sgn * hh * 0.4), (0.27, 0, -sgn * hh * 0.4), (0.185, 0, -sgn * hh * 0.85)], 0.016, 0.060, up=(0, 1.0, 0), sides=4))]
    f = -0.70
    s += [ring(0.98, 0.013, f, 60), ring(0.60, 0.012, f, 44)]
    note = M.join(ball((0, 0, 0), (0.042, 0.018, 0.032), 1), M.strut((0.036, 0, 0), (0.036, 0, 0.19), 0.013, sides=4), M.tube([(0.036, 0, 0.19), (0.075, 0, 0.155), (0.085, 0, 0.115)], 0.018, sides=4, taper=lambda t: 1.3 - 0.9 * t))
    two = M.join(*(M.join(ball((x, 0, 0), (0.040, 0.018, 0.030), 1), M.strut((x + 0.034, 0, 0), (x + 0.034, 0, 0.17), 0.012, sides=4)) for x in (-0.07, 0.05)), M.strut((-0.040, 0, 0.165), (0.088, 0, 0.165), 0.018, 0.034, sides=4))
    pair = M.join(walker(None, 1.2), yaw(walker("cap", 1.2), math.pi, (0, 0.17, 0)), M.strut((0.045, 0.02, 0.21), (0.095, 0.08, 0.235), 0.015, sides=3), M.strut((0.045, 0.15, 0.21), (0.095, 0.08, 0.235), 0.015, sides=3))
    turn = lambda soup: soup @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])
    return still(*s), [troop(lambda k: yaw(pair, 0.7 * k), 11, 0.80, f, 1.0, 11), troop(lambda k: turn(two if k % 2 else note) * 1.05, 12, 0.72, 0.42, 1.0, -18, lean(10, -8), hop=0.10)]


def pumpkin(r, n=8):
    """A pumpkin sitting on z = 0."""
    t = np.arange(2 * n) * TAU / (2 * n); lobe = np.where(np.arange(2 * n) % 2, 1.0, 0.86)
    return M.join(outward(M.skin([np.column_stack([q * lobe * np.cos(t), q * lobe * np.sin(t), 0 * t + h]) for q, h in ((0.35 * r, 0.0), (0.92 * r, 0.32 * r), (r, 0.75 * r), (0.80 * r, 1.22 * r), (0.25 * r, 1.38 * r))])), M.tube([(0, 0, 1.33 * r), (0.04 * r, 0, 1.65 * r), (0.22 * r, 0, 1.85 * r)], 0.17 * r, sides=5))


def wheelbarrow():
    """It has been a very good year and there is only the one barrow."""
    z = -0.66; s = []
    def tray(y0, y1, y2, y3, w0, w1, h0, h1, t=0.030):                  # an open tray: floor and four walls
        lo = [(-w0, y0), (w0, y0), (w0, y1), (-w0, y1)]; hi = [(-w1, y2), (w1, y2), (w1, y3), (-w1, y3)]
        q = [outward(M.skin([np.array([(x, y, h) for x, y in lo]) for h in (h0, h0 + t)]))]
        for i in range(4):
            a, b, c, d = (*lo[i], h0), (*lo[(i + 1) % 4], h0), (*hi[(i + 1) % 4], h1), (*hi[i], h1); a, b, c, d = map(np.array, (a, b, c, d))
            m = np.cross(b - a, d - a); m = m / np.linalg.norm(m) * t
            q.append(outward(M.skin([np.array([a, b, c, d]), np.array([a, b, c, d]) + m])))
        q.append(M.tube([(x, y, h1) for x, y in hi], 0.034, sides=5, closed=True))
        return M.join(*q)
    s += [tray(-0.26, 0.26, -0.44, 0.46, 0.185, 0.330, z + 0.34, z + 0.64)]
    s += [M.strut((e * 0.175, -0.92, z + 0.50), (e * 0.105, 0.60, z + 0.235), 0.042, sides=5) for e in (-1, 1)] + [M.strut((e * 0.180, -0.95, z + 0.505), (e * 0.172, -0.80, z + 0.478), 0.064, sides=7) for e in (-1, 1)]
    s += [wheel(0.215, 0.034, 7, 24) + np.array([0, 0.60, z + 0.235]), M.strut((-0.125, 0.60, z + 0.235), (0.125, 0.60, z + 0.235), 0.034, sides=6)]
    s += [M.tube([(e * 0.160, -0.42, z + 0.40), (e * 0.200, -0.46, z + 0.02), (e * 0.190, -0.30, z + 0.016), (e * 0.150, -0.20, z + 0.35)], 0.032, sides=5) for e in (-1, 1)]
    for r, x, y, h, a in ((0.225, 0.02, 0.10, 0.44, 0), (0.165, -0.135, -0.235, 0.48, 14), (0.150, 0.150, -0.225, 0.49, -12), (0.115, 0.02, -0.13, 0.80, 6), (0.095, 0.17, 0.32, 0.57, 20), (0.090, -0.19, 0.28, 0.57, -20)):
        s.append(M.place(pumpkin(r, 9 if r > 0.14 else 7), lean(a, a / 2), (x, y, z + h)))
    s += [ring(0.98, 0.013, z, 60)]
    fork = M.join(M.strut((0.045, -0.02, 0.02), (0.045, 0.02, 0.33), 0.012, sides=4), *(M.strut((0.045 + d, 0.02, 0.33), (0.045 + d, 0.03, 0.42), 0.008, sides=3) for d in (-0.024, 0, 0.024)), M.strut((0.018, 0.02, 0.33), (0.072, 0.02, 0.33), 0.010, sides=3))
    sprout = M.join(pumpkin(0.075, 6), *(M.slab(np.array([(0, 0), (0.05, 0.05), (0, 0.13), (-0.05, 0.05)]), 0.008) @ lean(0, 90 * j).T + np.array([0, 0.02, 0.12]) for j in range(2)))
    crow = M.join(perched() * 1.1)
    def hand(k):
        if k % 4 == 0: return M.join(walker("cap", 1.1), pumpkin(0.075, 5) + np.array([0, 0.135, 0.165]))
        if k % 4 == 1: return sprout
        if k % 4 == 2: return M.join(walker(None, 1.1), fork)
        return crow
    return still(*s), [troop(hand, 17, 0.83, z, 1.0, -8)]


def circuscannon():
    """He has done this four hundred times and he has only ever been late once."""
    z = -0.66; s = []
    tilt = lean(-38, 0); at = np.array([0, -0.12, z + 0.40])
    gun = [(0.05, -0.34), (0.075, -0.325), (0.06, -0.29), (0.205, -0.26), (0.225, -0.12), (0.205, 0.10), (0.180, 0.50), (0.165, 0.80), (0.215, 0.83), (0.215, 0.90), (0.150, 0.90), (0.130, 0.62)]
    s += [M.place(M.join(lathe(gun, 20), *(lathe([(r, h - 0.018), (r + 0.020, h - 0.010), (r + 0.020, h + 0.010), (r, h + 0.018)], 20) for r, h in ((0.222, -0.10), (0.198, 0.22), (0.178, 0.55))), *(ball(on(0.190, a, h), (0.022,) * 3, 0) for h in (0.06, 0.385) for a in np.arange(12) * TAU / 12)), tilt, at)]
    axle = z + 0.32
    s += [wheel(0.315, 0.045, 10, 28) + np.array([e * 0.330, -0.12, axle]) for e in (-1, 1)] + [M.strut((-0.36, -0.12, axle), (0.36, -0.12, axle), 0.050, sides=6)]
    s += [M.tube([(e * 0.225, 0.10, axle + 0.10), (e * 0.225, -0.14, axle + 0.08), (e * 0.170, -0.50, z + 0.12), (e * 0.100, -0.72, z + 0.03)], 0.060, sides=5) for e in (-1, 1)]
    d = tilt @ np.array([0, 0, 1.0])
    man = M.join(M.strut((0, 0, 0.02), (0, 0, 0.17), 0.085, sides=7), ball((0, 0, 0.245), (0.062, 0.062, 0.066), 1), lathe([(0.070, 0.245), (0.070, 0.262), (0.056, 0.300), (0.022, 0.320)], 10), *(M.tube([(e * 0.040, 0, 0.14), (e * 0.105, 0.01, 0.19), (e * 0.085, 0.0, 0.33)], 0.026, sides=4) for e in (-1, 1)))
    s += [M.place(man, tilt, at + d * 0.80)]
    s += [ring(0.98, 0.013, z, 60)]
    net = lathe([(0.10, 0.145), (0.10, 0.160)], 10)
    clown = M.join(walker(None, 1.15), ball((0, 0.052, 0.283), (0.014,) * 3, 0), cone((0, 0.022, 0.315), (0, 0.010, 0.420), 0.030, 6), *(ball((e * 0.045, 0.018, 0.290), (0.022,) * 3, 0) for e in (-1, 1)), *(ball((e * 0.024, 0.045 * e * 0.5 + 0.03, 0.014), (0.022, 0.045, 0.014), 0) for e in (-1, 1)))
    flame = M.join(walker("cap", 1.1), M.strut((0.03, 0.09, 0.16), (0.03, 0.12, 0.33), 0.014, sides=4), cone((0.03, 0.12, 0.32), (0.03, 0.11, 0.41), 0.024, 5, 0.3))
    balls = M.join(ball((0, 0, 0.09), (0.090,) * 3, 1), clown * 0.82 + np.array([0, 0, 0.175]))
    bucket = M.join(walker("cap", 1.1), lathe([(0.032, 0), (0.048, 0.075), (0.038, 0.072)], 9) + np.array([0, 0.115, 0.115]))
    return still(*s), [troop(lambda k: (clown, flame, balls, bucket)[k % 4], 15, 0.81, z, 1.0, 9)]


def tuba():
    """It is asleep in there. You have to wake it up from this end."""
    z = -0.74; s = []
    s += [lathe([(0.050, z + 0.42), (0.070, z + 0.62), (0.105, z + 0.86), (0.165, z + 1.08), (0.270, z + 1.25), (0.420, z + 1.36), (0.425, z + 1.375), (0.262, z + 1.29), (0.140, z + 1.10), (0.080, z + 0.90)], 26) + np.array([0.13, 0, 0])]
    s += [M.tube([(0.13, 0, z + 0.44), (0.13, 0, z + 0.26), (0.08, 0, z + 0.13), (-0.03, 0, z + 0.08), (-0.14, 0, z + 0.13), (-0.19, 0, z + 0.26), (-0.19, 0, z + 0.70), (-0.17, 0, z + 0.82), (-0.10, 0, z + 0.87), (-0.03, 0, z + 0.82), (-0.01, 0, z + 0.72), (-0.01, 0, z + 0.34)], 0.110, sides=9, taper=lambda t: 1.15 - 0.55 * t)]
    s += [M.tube([(-0.01, 0.0, z + 0.36), (-0.01, 0.05, z + 0.28), (-0.02, 0.12, z + 0.28), (-0.02, 0.14, z + 0.36)], 0.045, sides=6)]
    for j in range(3):                                                 # three valves, one down
        x = -0.105 + 0.085 * j; dn = 0.045 if j == 1 else 0.0
        s += [lathe([(0.036, z + 0.34), (0.036, z + 0.60), (0.030, z + 0.62)], 10) + np.array([x, 0.145, 0]), M.strut((x, 0.145, z + 0.61), (x, 0.145, z + 0.70 - dn), 0.014, sides=4), lathe([(0.030, z + 0.70 - dn), (0.030, z + 0.72 - dn)], 9) + np.array([x, 0.145, 0])]
        s += [M.tube([(x, 0.18, z + 0.40), (x, 0.26, z + 0.40), (x, 0.28, z + 0.45), (x, 0.26, z + 0.50), (x, 0.18, z + 0.50)], 0.022, sides=5)]
    s += [M.tube([(-0.14, 0.145, z + 0.56), (-0.26, 0.16, z + 0.62), (-0.31, 0.19, z + 0.78), (-0.27, 0.27, z + 0.90), (-0.20, 0.33, z + 0.90)], 0.028, sides=6), M.place(lathe([(0.018, 0), (0.026, 0.03), (0.048, 0.055), (0.048, 0.065), (0.030, 0.055)], 10), lean(-80, 0), (-0.20, 0.33, z + 0.90))]
    s += [lathe([(0.22, z), (0.24, z + 0.02), (0.20, z + 0.045)], 20) + np.array([-0.03, 0, 0]), ring(0.60, 0.012, z, 44), ring(0.98, 0.013, z, 60)]
    m = mouse() * 1.25
    horn = M.place(lathe([(0.008, 0), (0.012, 0.09), (0.040, 0.135)], 8), lean(-70, 0), (0, 0.12, 0.085))
    drum = M.join(lathe([(0.046, 0.075), (0.046, 0.145)], 9) + np.array([0, 0.005, 0.015]), *(M.strut((e * 0.03, -0.01, 0.165), (e * 0.055, 0.03, 0.235), 0.007, sides=3) for e in (-1, 1)))
    flag = M.join(M.strut((0, 0, 0.05), (0, 0, 0.36), 0.010, sides=4), M.slab(np.array([(0, 0.0), (0, 0.10), (-0.15, 0.05)]), 0.008) @ np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]) + np.array([0, 0, 0.25]))
    note = M.join(ball((0, 0, 0), (0.018, 0.042, 0.032), 1), M.strut((0, 0.036, 0), (0, 0.036, 0.17), 0.012, sides=4), M.tube([(0, 0.036, 0.17), (0, 0.075, 0.135), (0, 0.085, 0.10)], 0.017, sides=4, taper=lambda t: 1.3 - 0.9 * t))
    return still(*s), [troop(lambda k: M.join(m, (horn, drum, flag)[k % 3]), 17, 0.82, z, 1.0, 9), troop(lambda k: note, 9, 0.36, z + 1.42, 1.0, -24, None, hop=0.04)]


def boxingring():
    """Round twelve. Neither of them can remember what it was about."""
    z = -0.55; w = 0.50; f = z + 0.24
    s = [box((-w - 0.06, -w - 0.06, f - 0.055), (w + 0.06, w + 0.06, f))] + [M.strut((e * (w - 0.04), g * (w - 0.04), z), (e * (w - 0.04), g * (w - 0.04), f - 0.05), 0.060, sides=5) for e in (-1, 1) for g in (-1, 1)] + [M.strut((e * w, g * w, z), (e * -w, g * w, f - 0.06), 0.018, sides=4) for e in (-1, 1) for g in (-1, 1)]
    s += [M.join(lathe([(0.030, f), (0.030, f + 0.42), (0.044, f + 0.43), (0.030, f + 0.47)], 9), box((-0.05, -0.05, f + 0.12), (0.05, 0.05, f + 0.38))) + np.array([e * w, g * w, 0]) for e in (-1, 1) for g in (-1, 1)]
    s += [M.strut(a, b, 0.016, sides=5) for h in (0.15, 0.25, 0.35) for a, b in (((-w, -w, f + h), (w, -w, f + h)), ((w, -w, f + h), (w, w, f + h)), ((w, w, f + h), (-w, w, f + h)), ((-w, w, f + h), (-w, -w, f + h)))]
    def boxer(punch):
        q = [M.tube([(0, 0, 0.27), (0, 0.02, 0.37), (0, 0.045, 0.47)], 0.150, 0.100, sides=9, taper=lambda t: 0.72 + 0.50 * t), ball((0, 0.075, 0.590), (0.056, 0.060, 0.064), 1), M.strut((0, 0.055, 0.48), (0, 0.065, 0.55), 0.050, sides=6), M.tube([(0, 0, 0.215), (0, 0, 0.285)], 0.165, 0.125, sides=9), *(ball((e * 0.056, 0.070, 0.590), (0.010, 0.016, 0.020), 0) for e in (-1, 1))]
        q += [M.tube([(e * 0.045, 0, 0.235), (e * 0.085, e * 0.05 + 0.035, 0.125), (e * 0.085, e * 0.085, 0.022)], 0.062, sides=6, taper=lambda t: 1.2 - 0.45 * t) for e in (-1, 1)] + [ball((e * 0.085, e * 0.085 + 0.022, 0.018), (0.030, 0.052, 0.020), 1) for e in (-1, 1)]
        reach = [[(0.085, 0.045, 0.460), (0.125, 0.140, 0.450), (0.070, 0.300 if punch else 0.190, 0.560 if punch else 0.520)], [(-0.085, 0.045, 0.460), (-0.135, 0.085, 0.370), (-0.060, 0.165, 0.470)]]
        for p in reach:
            q += [M.tube(p, 0.048, sides=6), ball(np.array(p[2]) + np.array([0, 0.035, 0.005]), (0.056, 0.064, 0.056), 1)]
        return M.join(*q)
    s += [yaw(boxer(True), 0.0, (0.02, -0.27, f)), yaw(boxer(False), math.pi, (-0.02, 0.27, f))]
    s += [yaw(M.join(walker(None, 1.5), M.strut((0.05, 0.03, 0.31), (0.09, 0.03, 0.42), 0.018, sides=4)), -math.pi / 2, (0.36, 0.0, f))]
    s += [lathe([(0.055, f), (0.055, f + 0.012), (0.012, f + 0.012), (0.012, f + 0.09), (0.055, f + 0.095), (0.055, f + 0.105)], 9) + np.array([e * 0.40, e * 0.40, 0]) for e in (-1, 1)]
    lamp = z + 1.28
    s += [lathe([(0.24, lamp), (0.10, lamp + 0.13), (0.035, lamp + 0.16)], 16), lathe([(0.10, lamp - 0.02), (0.10, lamp + 0.02)], 12), M.strut((0, 0, lamp + 0.15), (0, 0, lamp + 0.24), 0.016, sides=4), ring(0.98, 0.013, z, 60)]
    fan = lambda k: M.join(seated("cap" if k % 3 == 0 else None, 1.15), *(M.tube([(e * 0.035, 0.02, 0.145), (e * 0.075, 0.02, 0.20), (e * (0.05 + 0.02 * (k % 2)), 0.02, 0.275)], 0.016, sides=3) for e in (-1, 1)))
    inward = lambda soup: yaw(soup, math.pi / 2)
    card = M.join(walker(None, 1.15), M.strut((0.0, 0.03, 0.25), (0.0, 0.03, 0.33), 0.010, sides=3), box((-0.085, 0.022, 0.32), (0.085, 0.038, 0.45)))
    return still(*s), [troop(lambda k: card if k % 8 == 0 else inward(fan(k)), 24, 0.84, z, 1.0, 5)]


WORKING_ODDITIES = {k: within(f) for k, f in {"Gumball": gumball, "Toaster": toaster, "Kangaroo": kangaroo, "Frogking": frogking, "Longship": longship, "Lionrock": lionrock,
                                              "Shoehouse": shoehouse, "Accordion": accordion, "Wheelbarrow": wheelbarrow, "Circuscannon": circuscannon, "Tuba": tuba, "Boxingring": boxingring}.items()}
