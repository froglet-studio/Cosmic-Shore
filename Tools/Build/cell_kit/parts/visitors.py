"""FOURTEEN MORE NUCLEI made as those in callers.py, fairground.py and pastimes.py are, one nameable thing and its company: a sandcastle, an igloo, a treasure
chest, a cuckoo clock, a washing line that turns, standing stones, a birdbath, dung beetles, an anthill, a microscope, a heart at work, a waterhole, a wedding cake
and a flowerpot."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on, out
from .creatures import body
from .fairground import UP, walker
from .gatherings import cone
from .household import ball
from .pastimes import gable, yaw
from .places import lathe, ring
from .processions import horse, koi, lean, person, still, troop, within
from .roundabouts import ears, legs, stone
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def ripples(z, *rows, w=0.011):
    """Rings of water: (radius, how many waves) each."""
    return [M.tube([(r * math.cos(b), r * math.sin(b), z + 0.010 * math.sin(k * b)) for b in np.arange(72) * TAU / 72], w, up=(0, 0, 1), closed=True, sides=4) for r, k in rows]


def tufts(z, r, n, high=0.08, off=0.0):
    return [M.join(*(blade((0, 0, 0), (0.05 * math.cos(b), 0.05 * math.sin(b), high), 0.012, (0, 0, 0), (-math.sin(b), math.cos(b), 0), 0.006, 3) for b in np.arange(4) * TAU / 4)) + on(r, a + off, z) for a in np.arange(n) * TAU / n]


def merlons(r, z, n, w=0.030, h=0.045):
    return [yaw(box((-w, -0.018, 0), (w, 0.018, h)), a + math.pi / 2, on(r, a, z)) for a in np.arange(n) * TAU / n]


def sandcastle():
    """Four buckets, one flag, and the tide is on its way."""
    z = -0.44
    s = [lathe([(0.47, z), (0.44, z + 0.05), (0.40, z + 0.06)], 28), lathe([(0.175, z + 0.05), (0.145, z + 0.62), (0.165, z + 0.63), (0.165, z + 0.67)], 18), *merlons(0.145, z + 0.67, 9)]
    for a in np.arange(4) * TAU / 4 + TAU / 8:
        s += [lathe([(0.105, 0), (0.082, 0.30), (0.096, 0.31), (0.096, 0.34)], 13) + on(0.34, a, z + 0.05), *(q + on(0.34, a, z + 0.39) for q in merlons(0.078, 0.0, 7, 0.018, 0.032))]
        b = a + TAU / 4
        s += [M.join(M.strut(on(0.34, a, z + 0.14), on(0.34, b, z + 0.14), 0.045, 0.19, up=(0, 0, 1)), *(M.strut(on(0.34, a) * (1 - t) + on(0.34, b) * t + np.array([0, 0, z + 0.23]), on(0.34, a) * (1 - t) + on(0.34, b) * t + np.array([0, 0, z + 0.27]), 0.045) for t in np.linspace(0.32, 0.68, 4)))]
    s += [M.strut((0, 0, z + 0.67), (0, 0, z + 1.02), 0.012, sides=4), outward(M.slab(np.array([(0.0, z + 1.02), (0.17, z + 0.95), (0.0, z + 0.87)]), 0.010))]
    s += [M.tube([(0.052 * math.cos(b), 0.245, z + 0.05 + 0.13 * math.sin(b) ** 0.6) for b in np.linspace(0.02, math.pi - 0.02, 9)], 0.020, sides=4)] + [ball(on(0.175 - 0.02 * h, a, z + 0.20 + h), (0.022, 0.022, 0.022), 0) for h in (0.0, 0.22) for a in np.arange(7) * TAU / 7 + 3 * h]
    s += [ring(0.52, 0.030, z, 44, 0.020), *ripples(z - 0.02, (0.94, 22))]
    pail = lambda q: M.join(lathe([(0.055, 0), (0.080, 0.13), (0.086, 0.13), (0.084, 0.142), (0.070, 0.142), (0.050, 0.02)], 12), M.tube([(0.080 * math.cos(b), 0, 0.140 + 0.085 * math.sin(b)) for b in np.linspace(0, math.pi, 8)], 0.008, sides=3))
    s += [pail(0) + on(0.62, 0.35, z), M.place(M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.016, sides=5), M.strut((-0.035, 0, 0.17), (0.035, 0, 0.17), 0.016, sides=4), outward(M.slab(np.array([(-0.045, 0.0), (0.045, 0.0), (0.040, -0.09), (0.0, -0.12), (-0.040, -0.09)]), 0.012))), lean(16, 8), on(0.60, 2.9, z + 0.10))]
    crab = M.join(M.place(lathe([(0.030, 0), (0.078, 0.022), (0.060, 0.050), (0.012, 0.064)], 11), None, (0, 0, 0.030), (1.15, 0.80, 1.0)), *(M.tube([(e * 0.070, y, 0.050), (e * 0.125, 1.5 * y, 0.075), (e * 0.155, 1.9 * y, 0.0)], 0.013, sides=3) for e in (-1, 1) for y in (-0.040, -0.012, 0.018)),
                  *(M.tube([(e * 0.060, 0.045, 0.055), (e * 0.105, 0.085, 0.085), (e * 0.080, 0.125, 0.105)], 0.020, sides=4) for e in (-1, 1)), *(cone((e * 0.080 + d, 0.120, 0.100), (e * 0.066 + 2.1 * d, 0.195, 0.125), 0.018, 5) for e in (-1, 1) for d in (-0.012, 0.012)), *(q for e in (-1, 1) for q in (M.strut((e * 0.024, 0.045, 0.080), (e * 0.028, 0.052, 0.118), 0.007, sides=3), ball((e * 0.028, 0.052, 0.124), (0.013,) * 3, 0))))
    return still(*s), [troop(lambda k: yaw(crab, math.pi / 2), 8, 0.76, z - 0.01, 1.05, 13)]


def igloo():
    """Somebody's in, and it smells of fish."""
    z, r, s = -0.34, 0.38, []
    for i, b in enumerate(np.linspace(0.0, 1.22, 6)):
        c, d = b + 0.03, b + 0.215
        n = max(6, int(15 * math.cos(b + 0.1)))
        for a in (np.arange(n) + 0.5 * (i % 2)) * TAU / n:
            if i < 3 and abs((a - math.pi / 2 + math.pi) % TAU - math.pi) < 0.38: continue
            g = 0.5 * TAU / n * 0.90
            s.append(outward(M.skin([np.array([on(q * math.cos(e), a + f * g, z + q * math.sin(e)) for f, e in ((-1, c), (1, c), (1, d), (-1, d))]) for q in (r - 0.045, r)])))
    s += [M.tube([(0.145 * math.cos(b), y, z + 0.215 * math.sin(b)) for b in np.linspace(0, math.pi, 10)], 0.095, 0.042, up=(0, 1, 0), sides=4) for y in (0.36, 0.465)] + [M.strut((-0.12, -0.12, z + 0.33), (-0.12, -0.12, z + 0.47), 0.050, sides=7)] + [ball((-0.12 + 0.03 * k, -0.12, z + 0.52 + 0.075 * k), (0.028 + 0.010 * k,) * 3, 1) for k in range(3)]
    s += [M.join(*person(0.02, 0.03)) * 1.1 + np.array([0, 0.40, z]), M.join(*person(0.0, 0.05, "cap")) * 1.5 + np.array([0.44, -0.34, z]), M.strut((0.45, -0.24, z + 0.10), (0.56, -0.08, z + 0.24), 0.008, sides=3), M.strut((0.56, -0.08, z + 0.24), (0.56, -0.08, z - 0.12), 0.004, sides=3), ring(0.065, 0.016, z, 14, c=(0.56, -0.08)), M.place(M.join(*koi(0)) * 0.55, lean(90, 0), (0.56, -0.08, z - 0.22))]
    s += [box((0.40, -0.46, z), (0.50, -0.36, z + 0.03)), ring(0.62, 0.016, z, 48), ring(0.96, 0.016, z, 60)] + [M.strut(on(q, a, z), on(q + 0.10, a + 0.10, z), 0.012, sides=3) for q, a in ((0.44, 2.6), (0.46, 3.6), (0.45, 0.3))]
    bear = M.join(body([(-0.150, 0.020, 0.024, 0.135), (-0.125, 0.056, 0.058, 0.130), (-0.03, 0.068, 0.066, 0.130), (0.07, 0.055, 0.056, 0.140), (0.110, 0.034, 0.038, 0.152)], 10), M.tube([(0, 0.085, 0.155), (0, 0.135, 0.178), (0, 0.170, 0.180)], 0.066, sides=6, taper=lambda t: 1.15 - 0.4 * t), body([(0.155, 0.030, 0.030, 0.182), (0.190, 0.028, 0.026, 0.178), (0.235, 0.014, 0.013, 0.166), (0.250, 0.010, 0.009, 0.165)], 7), *(ball((e * 0.026, 0.160, 0.212), (0.011,) * 3, 0) for e in (-1, 1)), *legs(((0.075, -0.095), 0.036), 0.115, 0.010, 0.040, 0.06), *(ball((e * 0.036, y + 0.07 * k * e + 0.012, 0.010), (0.020, 0.030, 0.012), 0) for e in (-1, 1) for y, k in ((0.075, 0.9), (-0.095, -0.9))))
    cub = lambda k: bear if k % 3 == 0 else bear * 0.55
    return still(*s), [troop(cub, 9, 0.79, z, 1.05, 12)]


def treasurechest():
    """It has been opened. It has been moved into."""
    z, s = -0.30, []
    s += [box((-0.34, -0.20, z), (0.34, -0.17, z + 0.26)), box((-0.34, 0.17, z), (0.34, 0.20, z + 0.26)), box((-0.34, -0.17, z), (-0.31, 0.17, z + 0.26)), box((0.31, -0.17, z), (0.34, 0.17, z + 0.26)), box((-0.31, -0.17, z), (0.31, 0.17, z + 0.03))]
    s += [box((x - 0.022, y0, z - 0.01), (x + 0.022, y1, z + 0.27)) for x in (-0.24, 0.24) for y0, y1 in ((0.20, 0.212), (-0.212, -0.20))] + [box((-0.045, 0.20, z + 0.15), (0.045, 0.222, z + 0.25)), ball((0, 0.225, z + 0.20), (0.014, 0.008, 0.018), 0)] + [M.place(ring(0.050, 0.012, 0, 12), UP, (e * 0.355, 0, z + 0.13)) for e in (-1, 1)]
    lid = [M.tube([(x, 0.20 * math.cos(b), 0.15 * math.sin(b)) for b in np.linspace(0, math.pi, 9)], w, 0.016, up=lambda p: (0, p[1] / 0.2, p[2] / 0.15 + 0.01), sides=4) for x, w in ((-0.24, 0.055), (0.24, 0.055))] + [M.strut((-0.34, 0.20 * math.cos(b), 0.15 * math.sin(b)), (0.34, 0.20 * math.cos(b), 0.15 * math.sin(b)), 0.070, 0.014, up=(0, math.cos(b), math.sin(b)), sides=4) for b in np.linspace(0.12, math.pi - 0.12, 8)]
    s += [M.place(M.join(*lid) + np.array([0, 0.20, 0]), lean(74, 0), (0, -0.20, z + 0.27))]
    rng = np.random.default_rng(43)
    s += [M.place(lathe([(0.030, 0), (0.030, 0.010)], 8), lean(*rng.uniform(-45, 45, 2)), (x, y, z + 0.23 + 0.07 * (1 - (x / 0.30) ** 2) + rng.uniform(0, 0.02))) for x, y in zip(rng.uniform(-0.28, 0.28, 42), rng.uniform(-0.14, 0.14, 42))] + [M.join(ring(0.055, 0.020, 0, 14, 0.030), *(cone(on(0.055, a, 0.01), on(0.062, a, 0.062), 0.016, 4) for a in np.arange(6) * TAU / 6)) + np.array([-0.20, 0.05, z + 0.30])] + [M.place(lathe([(0.030, 0), (0.030, 0.010)], 8), lean(20 * k, 9), (0.42 - 0.23 * k, 0.29 + 0.02 * k, z)) for k in range(4)]
    s += [M.place(ball((0, 0, 0), (0.105, 0.110, 0.130), 2), lean(-12, 0), (0.05, -0.02, z + 0.46)), *(q for e in (-1, 1) for q in (ball((0.05 + e * 0.050, 0.075, z + 0.42), (0.034,) * 3, 1), ball((0.05 + e * 0.050, 0.106, z + 0.422), (0.013,) * 3, 0)))]
    s += [M.tube([(0.05 + 0.07 * math.cos(a), 0.06 * math.sin(a), z + 0.36), (0.05 + 0.22 * math.cos(a), 0.17 * math.sin(a), z + 0.31 + h), (0.05 + 0.34 * math.cos(a), 0.29 * math.sin(a), z + 0.24), (0.05 + 0.40 * math.cos(a + 0.2), 0.35 * math.sin(a + 0.2), z + 0.08), (0.05 + 0.44 * math.cos(a + 0.45), 0.42 * math.sin(a + 0.45), z + 0.03 + 1.2 * h)], 0.050, sides=6, taper=lambda t: 1.15 - 0.95 * t) for a, h in ((0.15, 0.06), (0.95, 0.02), (1.75, 0.05), (2.6, 0.03), (3.3, 0.06))]
    s += [ring(0.52, 0.014, z - 0.01, 40)] + [M.tube([(x, y, z - 0.01), (x + 0.03, y, z + 0.11), (x - 0.02, y + 0.02, z + 0.22), (x + 0.02, y + 0.02, z + 0.34)], 0.030, 0.008, sides=4, taper=lambda t: 1.1 - 0.8 * t) for x, y in ((-0.44, -0.24), (-0.50, -0.16), (0.48, -0.20))] + [M.join(*(cone((0, 0, 0), on(0.085, a, 0.006), 0.026, 4) for a in np.arange(5) * TAU / 5)) + np.array(p) for p in ((-0.42, 0.30, z), (0.20, 0.44, z))]
    fish = M.join(*koi(0))
    return still(*s), [troop(lambda k: fish, 8, 0.78, -0.02, 0.95, 17, lean(12, -8), hop=0.10), troop(lambda k: fish, 5, 0.58, 0.42, 0.75, -21, lean(-8, 10), hop=0.05)]


def cuckooclock():
    """Four o'clock, and everybody comes out to say so."""
    s = [box((-0.21, -0.15, -0.24), (0.21, 0.13, 0.20)), gable(0.25, 0.20, 0.18, 0.46)] + [M.strut((e * 0.29, y, 0.19), (0, y, 0.49), 0.030, sides=4) for e in (-1, 1) for y in (-0.21, 0.21)]
    s += [M.place(ring(0.145, 0.024, 0, 28), lean(90, 0), (0, 0.140, -0.04)), *(M.strut((0.115 * math.sin(a), 0.142, -0.04 + 0.115 * math.cos(a)), (0.135 * math.sin(a), 0.142, -0.04 + 0.135 * math.cos(a)), 0.014, sides=3) for a in np.arange(12) * TAU / 12), M.strut((0, 0.150, -0.04), (0, 0.150, 0.065), 0.014, sides=4), M.strut((0, 0.156, -0.04), (0.070, 0.156, -0.080), 0.018, sides=4), ball((0, 0.158, -0.04), (0.018, 0.010, 0.018), 0)]
    s += [q for e in (-1, 1) for q in (M.place(box((0, -0.006, 0), (0.055, 0.006, 0.105)), np.array([[e * 0.35, -0.94, 0], [0.94, e * 0.35, 0], [0, 0, 1.0]]), (e * 0.058, 0.205, 0.205)),)] + [M.strut((0, 0.17, 0.245), (0, 0.34, 0.265), 0.010, sides=3)]
    s += [M.join(body([(-0.060, 0.010, 0.006, -0.012), (-0.02, 0.030, 0.030, 0), (0.025, 0.028, 0.030, 0.006), (0.055, 0.022, 0.022, 0.026), (0.080, 0.008, 0.008, 0.026)], 8), cone((0, 0.074, 0.034), (0, 0.120, 0.044), 0.009, 4), cone((0, 0.074, 0.020), (0, 0.112, 0.010), 0.009, 4), *(blade((e * 0.024, 0.015, 0.01), (e * 0.105, -0.035, 0.055), 0.026, (0, 0, 0.02), (0, 1, 0), 0.008, 4) for e in (-1, 1))) * 1.25 + np.array([0, 0.36, 0.295])]
    s += [M.join(*(blade((0, 0, 0), (0.10 * math.cos(a), 0, 0.10 * math.sin(a)), 0.030, (0, 0.01, 0), (-math.sin(a), 0, math.cos(a)), 0.010, 5) for a in np.linspace(0.1, math.pi - 0.1, 5))) + np.array([0, 0.225, 0.46])]
    s += [q for x, zz in ((-0.11, -0.80), (0.11, -0.62)) for q in (*(M.place(ring(0.013, 0.005, 0, 6, sides=3), UP if k % 2 else lean(90, 0), (x, 0.02, -0.25 - 0.030 * k)) for k in range(int((-0.25 - zz) / 0.030))), lathe([(0.012, 0), (0.042, 0.020), (0.046, 0.060), (0.038, 0.10), (0.030, 0.13), (0.008, 0.16)], 9) + np.array([x, 0.02, zz - 0.14]))]
    dancer = lambda k: M.join(walker("cap" if k % 2 else None, 1.35, 0.06), *([lathe([(0.105, 0.045), (0.060, 0.125), (0.040, 0.165)], 10)] if k % 2 == 0 else []))
    s += [ring(0.60, 0.050, -0.32, 48, 0.020), ring(0.34, 0.020, -0.32, 32, 0.016)] + [M.strut(on(0.24, a, -0.30), on(0.60, a, -0.32), 0.018, sides=4) for a in np.arange(8) * TAU / 8]
    swing = [M.strut((0, -0.02, -0.02), (0, -0.02, -0.56), 0.010, sides=4), M.place(lathe([(0.060, 0), (0.066, 0.008), (0.060, 0.016)], 16), lean(90, 0), (0, -0.01, -0.58))]
    s += [M.place(M.join(*swing), lean(0, -13))]
    bird = lambda k: M.join(body([(-0.085, 0.008, 0.006, 0), (-0.02, 0.026, 0.026, 0), (0.035, 0.024, 0.024, 0.004), (0.075, 0.007, 0.007, 0.006)], 7), *(blade((e * 0.020, 0.01, 0.01), (e * 0.170, -0.040, 0.055 * (-1) ** k), 0.036, (0, 0, 0.02), (0, 1, 0), 0.008, 4) for e in (-1, 1)))
    return still(*s), [troop(dancer, 10, 0.60, -0.30, 1.0, 16), troop(bird, 6, 0.62, 0.40, 1.15, -24, lean(12, 6), bank=0.3, hop=0.07)]


def washingline():
    """A good drying day."""
    s = [M.strut((0, 0, -0.72), (0, 0, 0.42), 0.040, sides=8), ring(0.10, 0.030, -0.72, 16), ring(0.55, 0.014, -0.72, 44), ring(0.95, 0.014, -0.72, 60), *tufts(-0.72, 0.66, 9), *tufts(-0.72, 0.86, 13, 0.07, 0.2)]
    s += [M.join(lathe([(0.11, 0), (0.14, 0.10), (0.13, 0.10), (0.10, 0.02)], 14), *(ball((0.07 * math.cos(a), 0.07 * math.sin(a), 0.10), (0.055, 0.045, 0.035), 0) for a in np.arange(4) * TAU / 4)) + np.array([0.34, 0.16, -0.72]), walker(None, 1.9, 0.02) + np.array([0.18, 0.30, -0.72])]
    s += [M.join(body([(-0.10, 0.028, 0.026, 0.040), (-0.02, 0.050, 0.044, 0.046), (0.05, 0.036, 0.036, 0.050)], 8), ball((0.01, 0.095, 0.055), (0.034, 0.032, 0.030), 1), *ears(0.090, 0.075, 0.018, 0.030, 0.012), M.tube([(0, -0.09, 0.035), (0.07, -0.12, 0.020), (0.10, -0.05, 0.018)], 0.018, sides=4)) + np.array([-0.32, 0.22, -0.72])]
    n, w = 4, []
    tip = lambda a, q: on(q, a, 0.02 + 0.40 * q)
    arms = np.arange(n) * TAU / n
    w += [M.strut((0, 0, 0.04), tip(a, 0.80), 0.024, sides=5) for a in arms] + [M.strut((0, 0, -0.18), tip(a, 0.40), 0.014, sides=4) for a in arms]
    lines = (0.32, 0.48, 0.64, 0.78)
    w += [M.strut(tip(a, q), tip(a + TAU / n, q), 0.007, sides=3) for a in arms for q in lines]
    def hang(kind, q, a, t, k=1.0):
        p0, p1 = tip(a, q), tip(a + TAU / n, q)
        way = (p1 - p0) / np.linalg.norm(p1 - p0); side = np.cross(way, (0, 0, 1.0)); at = p0 + (p1 - p0) * t
        R = np.column_stack([way, side, (0, 0, 1.0)])
        flap = lambda width, high, swing=0.05: M.tube([(0, swing * math.sin(2.2 * v) , -high * v) for v in np.linspace(0, 1, 5)], width, 0.010, up=(0, 1, 0), sides=4)
        if kind == "shirt":
            f = M.join(flap(0.15, 0.22), *(M.tube([(e * 0.070, 0, -0.012), (e * 0.125, 0.02, -0.07), (e * 0.130, 0.04, -0.14)], 0.050, 0.012, up=(0, 1, 0), sides=4) for e in (-1, 1)))
        elif kind == "legs":
            f = M.join(flap(0.12, 0.07, 0.01), *(M.tube([(e * 0.032, 0.0, -0.06), (e * 0.045, 0.03, -0.18), (e * 0.055, 0.05, -0.29)], 0.052, 0.012, up=(0, 1, 0), sides=4) for e in (-1, 1)))
        elif kind == "sock":
            f = M.join(*(M.tube([(e * 0.045, 0, 0), (e * 0.045, 0.01, -0.10), (e * 0.045 + 0.045, 0.01, -0.135)], 0.034, 0.014, up=(0, 1, 0), sides=5) for e in (-1, 1)))
        elif kind == "frock":
            f = M.join(M.tube([(0, 0.05 * math.sin(2 * v), -0.27 * v) for v in np.linspace(0, 1, 5)], 0.17, 0.012, up=(0, 1, 0), sides=4, taper=lambda t: 0.55 + 0.65 * t), M.strut((-0.075, 0, -0.03), (0.075, 0, -0.03), 0.040, 0.010, up=(0, 0, 1)))
        else:
            f = flap(0.30, 0.26, 0.07)
        return M.place(f * k, R, at)
    wash = [("sheet", 0.78, 0, 0.28), ("sheet", 0.78, 0, 0.68), ("shirt", 0.78, 1, 0.22), ("frock", 0.78, 1, 0.50), ("legs", 0.78, 1, 0.78), ("sock", 0.78, 2, 0.15), ("sock", 0.78, 2, 0.33), ("sock", 0.78, 2, 0.51), ("shirt", 0.78, 2, 0.76), ("sheet", 0.78, 3, 0.30), ("legs", 0.78, 3, 0.62), ("frock", 0.78, 3, 0.84),
            ("legs", 0.64, 0, 0.30), ("shirt", 0.64, 0, 0.70), ("sheet", 0.64, 2, 0.45), ("frock", 0.64, 3, 0.3), ("shirt", 0.64, 1, 0.45), ("sock", 0.48, 1, 0.5), ("sock", 0.48, 3, 0.5), ("shirt", 0.48, 0, 0.5)]
    w += [hang(kind, q, arms[i], t) for kind, q, i, t in wash]
    return still(*s), [(None, (0.0, 1.0, 0.0), 13, still(*w))]


def stonecircle():
    """Nobody knows what it's for. They come every year."""
    z = -0.44
    rng = np.random.default_rng(47)
    s = [M.place(stone((0, 0, 0), (0.17, 0.10, 0.060), 26, rng), None, (0, 0, z + 0.14)), *(stone((e * 0.10, 0, z + 0.045), (0.045, 0.06, 0.055), 12, rng) for e in (-1, 1))]
    s += [q for a in np.arange(3) * TAU / 3 + 0.5 for q in (*(yaw(outward(M.skin([np.array([(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)]) for w, d, h in ((0.050, 0.036, 0), (0.054, 0.040, 0.20), (0.044, 0.034, 0.46))])), a + math.pi / 2, on(0.30, a + e * 0.27, z)) for e in (-1, 1)), yaw(box((-0.145, -0.045, 0.46), (0.145, 0.045, 0.53)), a + math.pi / 2, on(0.29, a, z)))]
    for k, a in enumerate(np.arange(12) * TAU / 12):
        h = 0.34 + 0.03 * math.sin(5 * k)
        s += [yaw(outward(M.skin([np.array([(-w, -d, q), (w, -d, q), (w, d, q), (-w, d, q)]) for w, d, q in ((0.056, 0.036, 0), (0.060, 0.040, 0.5 * h), (0.048, 0.032, h))])), a + math.pi / 2, on(0.56, a, z))] if k != 7 else [M.place(outward(M.skin([np.array([(-w, -d, q), (w, -d, q), (w, d, q), (-w, d, q)]) for w, d, q in ((0.056, 0.036, 0), (0.048, 0.032, h))])), lean(-84, 20), on(0.52, a, z + 0.04))]
        if k not in (6, 7, 2): s += [yaw(M.strut((-0.150, 0, 0.37), (0.150, 0, 0.37 + 0.02 * (-1) ** k), 0.060, 0.045, sides=4), a + TAU / 24 + math.pi / 2, on(0.545, a + TAU / 24, z))]
    s += [ring(0.68, 0.014, z, 52), ring(0.97, 0.014, z, 60), *tufts(z, 0.44, 9, 0.07)]
    s += [ball((0, 0, 0.58), (0.115,) * 3, 2)] + [cone(on(0.135, a, 0.58), on(0.135 + 0.10 * (1 + (k % 2) * 0.6), a, 0.58), 0.022, 4) for k, a in enumerate(np.arange(14) * TAU / 14)] + [M.join(body([(-0.03, 0.022, 0.024, 0.03), (0.02, 0.020, 0.022, 0.045), (0.05, 0.008, 0.008, 0.06)], 6), cone((0, 0.045, 0.062), (0, 0.085, 0.058), 0.008, 4), cone((0, -0.025, 0.03), (0, -0.09, 0.015), 0.016, 4)) + np.array([0.29 * math.cos(0.5), 0.29 * math.sin(0.5), z + 0.53])]
    def monk(k):
        robe = lathe([(0.066, 0), (0.054, 0.10), (0.042, 0.175), (0.048, 0.205), (0.040, 0.245), (0.006, 0.285)], 9)
        torch = [M.strut((0.045, 0.045, 0.10), (0.055, 0.075, 0.30), 0.011, sides=4), cone((0.055, 0.075, 0.29), (0.052, 0.050, 0.385), 0.026, 6)]
        return M.join(robe, M.strut((0.030, 0.0, 0.165), (0.048, 0.055, 0.17), 0.024, sides=5), *(torch if k % 3 else [M.strut((0.045, 0.055, 0.0), (0.045, 0.055, 0.33), 0.010, sides=4), M.place(ring(0.028, 0.009, 0, 10), lean(90, 0), (0.045, 0.055, 0.355))]))
    return still(*s), [troop(monk, 13, 0.81, z, 1.0, 9)]


def sparrow(flap=0.0, up=0.0):
    s = [body([(-0.095, 0.018, 0.005, 0.035 + up), (-0.045, 0.018, 0.014, 0.040), (0.0, 0.040, 0.038, 0.048), (0.040, 0.034, 0.036, 0.062), (0.060, 0.026, 0.028, 0.082), (0.080, 0.010, 0.010, 0.085)], 9), cone((0, 0.074, 0.085), (0, 0.108, 0.080), 0.010, 4)]
    s += [M.strut((e * 0.014, 0.008, 0.014), (e * 0.016, 0.016, -0.028), 0.006, sides=3) for e in (-1, 1)]
    s += [blade((e * 0.032, 0.020, 0.060), (e * (0.036 + 0.12 * flap), -0.060 + 0.03 * flap, 0.052 + 0.08 * flap), 0.026, (0, 0, 0.014), (0, 0.4, 1) if flap < 0.2 else (0, 1, 0), 0.010, 5) for e in (-1, 1)]
    return M.join(*s) + np.array([0, 0, 0.028])


def birdbath():
    """One at a time, please. It has never been one at a time."""
    z = -0.60
    s = [lathe([(0.24, z), (0.24, z + 0.05), (0.17, z + 0.08), (0.090, z + 0.14), (0.070, z + 0.34), (0.095, z + 0.40), (0.070, z + 0.45), (0.12, z + 0.52), (0.36, z + 0.60), (0.43, z + 0.68), (0.43, z + 0.71), (0.39, z + 0.71), (0.32, z + 0.63), (0.05, z + 0.60)], 26)] + [M.strut(on(0.088, a, z + 0.15), on(0.066, a, z + 0.34), 0.022, sides=4) for a in np.arange(8) * TAU / 8]
    top = z + 0.71
    s += ripples(top - 0.02, (0.12, 6), (0.22, 8), (0.33, 10), w=0.009)
    s += [out(sparrow(0, 0.02 * (k % 2)), a + (math.pi if k % 3 == 0 else 0.4), 0, 0, 1.15) + on(0.41, a, top) for k, a in enumerate((0.2, 0.9, 1.3, 2.4, 3.3, 4.6, 5.0, 5.7))]
    s += [out(sparrow(0.9), 1.9, 0, 0, 1.3) + np.array([0.02, 0.0, top - 0.02])] + [ball((0.02 + q * math.cos(a), q * math.sin(a), top + h), (0.012,) * 3, 0) for q, h, n in ((0.16, 0.10, 9), (0.22, 0.17, 9), (0.13, 0.22, 7)) for a in np.arange(n) * TAU / n + h]
    s += [ring(0.50, 0.014, z, 40), ring(0.92, 0.014, z, 60), *tufts(z, 0.40, 8, 0.09), *tufts(z, 0.60, 11, 0.07, 0.3)] + [M.join(M.strut((0, 0, 0), (0.01, 0, 0.17), 0.010, sides=4), *(blade((0.01, 0, 0.17), (0.01 + 0.055 * math.cos(b), 0.055 * math.sin(b), 0.185), 0.020, (0, 0, 0.01), (-math.sin(b), math.cos(b), 0), 0.007, 4) for b in np.arange(7) * TAU / 7), ball((0.01, 0, 0.18), (0.018,) * 3, 0)) + on(0.44, a, z) for a in (0.6, 1.0, 2.8, 4.2, 4.5)]
    s += [M.join(M.place(lathe([(0.070, 0), (0.058, 0.035), (0.020, 0.062)], 9), None, (0, 0, 0.0)), M.tube([(0, 0.0, 0.012), (0, 0.07, 0.012), (0, 0.10, 0.050)], 0.024, sides=5), *(M.strut((e * 0.008, 0.10, 0.055), (e * 0.018, 0.115, 0.090), 0.005, sides=3) for e in (-1, 1))) + np.array([-0.30, 0.18, z])]
    return still(*s), [troop(lambda k: sparrow(0.95 if k % 2 else 0.6), 8, 0.74, 0.18, 1.25, 20, lean(10, 8), bank=0.3, hop=0.10), troop(lambda k: sparrow(), 9, 0.76, z, 1.15, -11, off=0.2)]


def beetleball():
    """Everybody has one. His is bigger."""
    rng = np.random.default_rng(53)
    r = 0.40
    v, t = M.icosphere(2)
    lump = v * (r * (1 + 0.045 * rng.normal(size=(len(v), 1))))
    s = [outward(lump[t]), *(M.strut(r * p * 1.0, r * p * 1.02 + 0.09 * np.cross(p, rng.normal(size=3)), 0.014, sides=3) for p in (q / np.linalg.norm(q) for q in rng.normal(size=(34, 3))))]
    def beetle(hind=0.0):
        q = [body([(-0.110, 0.030, 0.022, 0.040), (-0.085, 0.066, 0.050, 0.045), (-0.02, 0.078, 0.060, 0.045), (0.030, 0.066, 0.046, 0.042)], 10), body([(0.032, 0.062, 0.044, 0.040), (0.065, 0.060, 0.042, 0.038), (0.090, 0.040, 0.028, 0.032)], 9), M.place(lathe([(0.050, 0), (0.046, 0.014), (0.010, 0.022)], 9), None, (0, 0.115, 0.018)), M.strut((0, -0.10, 0.096), (0, 0.026, 0.092), 0.007, sides=3)]
        q += [cone((e * d, 0.150, 0.026), (e * 1.25 * d, 0.178, 0.028), 0.010, 4) for e in (-1, 1) for d in (0.012, 0.034)] + [cone((0, 0.115, 0.036), (0, 0.095, 0.105), 0.014, 5)]
        q += [M.tube([(e * 0.060, y, 0.030), (e * 0.115, y + dy, 0.055), (e * 0.140, y + 2.4 * dy, -0.004)], 0.016, sides=4) for e in (-1, 1) for y, dy in ((0.060, 0.035), (0.0, 0.005))] + [M.tube([(e * 0.055, -0.060, 0.035), (e * 0.105, -0.115, 0.055 + 0.6 * hind), (e * 0.060, -0.170, 0.010 + hind)], 0.016, sides=4) for e in (-1, 1)]
        return M.join(*q)
    top = beetle(0.0) * 1.7
    s += [M.place(top, lean(6, 0), (0, 0, r + 0.02))]
    s += [ring(0.60, 0.014, -0.42, 44), ring(0.96, 0.014, -0.42, 60), *tufts(-0.42, 0.50, 7, 0.10)]
    def pusher(k):
        q = 0.070 + 0.018 * (k % 3)
        w, u = M.icosphere(1)
        own = outward((w * (q * (1 + 0.06 * np.random.default_rng(k).normal(size=(len(w), 1)))))[u])
        b = M.place(beetle(0.06), np.diag([-1.0, -1.0, 1.0]) @ lean(-24, 0), (0, -0.075, 0.050))
        return M.join(b * 0.92, own + np.array([0, 0.065 + q, q]))
    return still(*s), [troop(pusher, 9, 0.78, -0.42, 1.05, 11)]


def anthill():
    """Four hundred thousand of them, and not one meeting."""
    z = -0.50
    s = [lathe([(0.44, z), (0.38, z + 0.10), (0.30, z + 0.26), (0.20, z + 0.44), (0.115, z + 0.58), (0.105, z + 0.60), (0.070, z + 0.59), (0.040, z + 0.50)], 22)]
    s += [M.place(ring(q, 0.016, 0, 12), np.column_stack([(-math.sin(a), math.cos(a), 0), np.cross((math.cos(a) * 0.88, math.sin(a) * 0.88, 0.47), (-math.sin(a), math.cos(a), 0)), (math.cos(a) * 0.88, math.sin(a) * 0.88, 0.47)]), on(r, a, h)) for a, r, h, q in ((1.3, 0.315, z + 0.24, 0.040), (3.2, 0.350, z + 0.16, 0.045), (5.2, 0.250, z + 0.36, 0.034), (0.1, 0.225, z + 0.40, 0.030))]
    def ant(load=0):
        q = [body([(-0.110, 0.010, 0.010, 0.050), (-0.080, 0.030, 0.028, 0.052), (-0.040, 0.024, 0.024, 0.050), (-0.018, 0.006, 0.006, 0.045)], 8), body([(-0.018, 0.008, 0.008, 0.045), (0.008, 0.018, 0.018, 0.048), (0.036, 0.007, 0.007, 0.050)], 7), body([(0.036, 0.014, 0.012, 0.050), (0.056, 0.024, 0.019, 0.052), (0.080, 0.013, 0.011, 0.047)], 7)]
        q += [M.tube([(e * 0.012, y, 0.045), (e * 0.055, y + dy, 0.066), (e * 0.080, y + 2.2 * dy, 0.0)], 0.009, sides=3) for e in (-1, 1) for y, dy in ((0.022, 0.024), (0.008, 0.002), (-0.006, -0.026))] + [M.tube([(e * 0.010, 0.072, 0.060), (e * 0.034, 0.098, 0.082), (e * 0.030, 0.130, 0.070)], 0.006, sides=3) for e in (-1, 1)]
        if load == 1: q += [blade((0, 0.080, 0.055), (0.0, -0.045, 0.215), 0.075, (0, 0.05, 0.02), (1, 0, 0), 0.010, 6)]
        if load == 2: q += [ball((0, 0.098, 0.075), (0.030, 0.040, 0.030), 1)]
        if load == 3: q += [M.tube([(-0.02, 0.085, 0.07), (0, 0.02, 0.13), (0.01, -0.07, 0.16)], 0.014, sides=4)]
        return M.join(*q)
    for k, (a, t) in enumerate((a, t) for a in np.arange(5) * TAU / 5 + 0.7 for t in (0.15, 0.50, 0.82)):
        lo, hi = on(0.435, a + 0.5 * t, z + 0.02), on(0.12, a + 0.5 * t, z + 0.585)
        p = lo * (1 - t) + hi * t; n = np.array([math.cos(a + 0.5 * t) * 0.87, math.sin(a + 0.5 * t) * 0.87, 0.50]); way = (hi - lo) / np.linalg.norm(hi - lo) * (1 if k % 4 else -1); way = way - n * (way @ n); way /= np.linalg.norm(way)
        s.append(M.place(ant((0, 1, 2)[k % 3]) * 1.15, np.column_stack([np.cross(way, n), way, n]), p + 0.012 * n))
    s += [ring(0.52, 0.014, z, 40), ring(0.93, 0.014, z, 60), M.join(M.strut((0, 0, 0), (0, 0, 0.13), 0.008, sides=3), box((0.0, -0.004, 0.075), (0.085, 0.004, 0.13))) + np.array([0, 0, z + 0.56]), *tufts(z, 0.60, 8, 0.17)]
    return still(*s), [troop(lambda k: ant(1 if k % 3 else (3, 2)[k % 2]), 13, 0.78, z, 1.35, 13), troop(lambda k: M.join(ant(0), *(blade((e * 0.012, 0.0, 0.065), (e * 0.13, -0.09, 0.10), 0.034, (0, 0, 0.02), (0, 1, 0), 0.007, 5) for e in (-1, 1))), 5, 0.50, 0.42, 1.15, -19, lean(10, 8), hop=0.05)]


def microscope():
    """Have a look. They have been looking at you."""
    z = -0.62
    s = [outward(M.skin([np.array([(-w, a, h), (w, a, h), (w, b, h), (-w, b, h)]) for w, a, b, h in ((0.22, -0.24, 0.26, z), (0.22, -0.24, 0.26, z + 0.05), (0.18, -0.22, 0.22, z + 0.08))])), M.tube([(0, -0.17, z + 0.07), (0, -0.24, z + 0.30), (0, -0.27, z + 0.58), (0, -0.18, z + 0.84), (0, -0.05, z + 0.92)], 0.090, 0.070, sides=8)]
    s += [box((-0.17, -0.22, z + 0.36), (0.17, 0.18, z + 0.385)), box((-0.14, -0.02, z + 0.386), (0.14, 0.05, z + 0.396)), *(M.strut((e * 0.10, -0.12, z + 0.39), (e * 0.07, 0.03, z + 0.402), 0.014, 0.008) for e in (-1, 1)), M.place(lathe([(0.070, 0), (0.072, 0.012), (0.060, 0.012), (0.010, 0.004)], 14), lean(-32, 0), (0, 0.02, z + 0.17)), M.strut((0, -0.02, z + 0.08), (0, 0.02, z + 0.17), 0.018, sides=5)]
    tube_ = [lathe([(0.030, -0.20), (0.034, -0.10), (0.052, -0.08), (0.060, 0.0), (0.060, 0.26), (0.046, 0.28), (0.046, 0.42), (0.066, 0.43), (0.066, 0.47), (0.040, 0.47)], 16)] + [M.place(lathe([(0.018, -0.13), (0.024, -0.06), (0.026, 0.0)], 9), lean(0, e * 58), (0, 0, -0.06)) for e in (-1, 1)] + [ball((0, 0, -0.07), (0.056,) * 3, 1)]
    s += [M.place(M.join(*tube_), lean(-16, 0), (0, -0.02, z + 0.64))] + [q for e in (-1, 1) for q in (M.strut((e * 0.04, -0.235, z + 0.24), (e * 0.105, -0.235, z + 0.24), 0.095, sides=14), M.strut((e * 0.04, -0.255, z + 0.60), (e * 0.095, -0.255, z + 0.60), 0.060, sides=12))]
    s += [ring(0.42, 0.014, z, 36), ring(0.94, 0.012, z, 60)] + [M.join(M.strut((-0.075, 0, 0), (0.075, 0, 0), 0.050, 0.006, sides=4), ball((0, 0, 0.008), (0.018, 0.018, 0.008), 0)) + np.array(p) for p in ((0.34, 0.12, z + 0.01), (0.36, 0.05, z + 0.02), (-0.33, 0.14, z + 0.01))]
    s += [walker(None, 1.1, 0.03) + np.array([-0.10, 0.10, z + 0.395]), walker("cap", 1.1, 0.0) + np.array([0.12, -0.12, z + 0.385])]
    def bug(k):
        if k % 4 == 0:                                                                                          # a slipper, all over hairs
            return M.join(body([(-0.120, 0.012, 0.012, 0), (-0.08, 0.044, 0.036, 0), (0.02, 0.054, 0.042, 0), (0.09, 0.034, 0.030, 0), (0.12, 0.010, 0.010, 0)], 9), *(M.strut((e * 0.045, y, 0), (e * 0.085, y - 0.02, 0.012 * (-1) ** i), 0.006, sides=3) for e in (-1, 1) for i, y in enumerate(np.linspace(-0.085, 0.085, 7))))
        if k % 4 == 1:                                                                                          # a bell on a spring
            return M.join(M.place(lathe([(0.012, -0.05), (0.052, 0.0), (0.058, 0.055), (0.068, 0.062), (0.045, 0.060)], 11), None), M.tube([(0.016 * math.cos(b), 0.016 * math.sin(b), -0.05 - 0.016 * b) for b in np.linspace(0, 10, 18)], 0.007, sides=3), *(M.strut(on(0.060, a, 0.065), on(0.080, a, 0.10), 0.006, sides=3) for a in np.arange(8) * TAU / 8))
        if k % 4 == 2:                                                                                          # an amoeba
            return M.join(ball((0, 0, 0), (0.066, 0.080, 0.028), 1), *(M.tube([(0, 0, 0), (0.07 * math.cos(a), 0.08 * math.sin(a), 0), (0.135 * math.cos(a + 0.3), 0.14 * math.sin(a + 0.3), 0)], 0.048, 0.034, sides=5, taper=lambda t: 1.2 - 0.8 * t) for a in np.arange(5) * TAU / 5 + 0.4), ball((0.01, 0.02, 0.030), (0.022,) * 3, 0))
        return M.join(*(M.place(outward(M.slab(np.array([(-0.016, -0.055), (0.016, -0.055), (0.016, 0.055), (-0.016, 0.055)]), 0.020)), lean(0, 0) @ np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0.020 * (i % 2) * 2, -0.105 + 0.035 * i, 0)) for i in range(7)))   # rods in a raft
    return still(*s), [troop(bug, 12, 0.76, 0.05, 1.15, 13, lean(10, -10), hop=0.10), troop(lambda k: bug(k + 2), 6, 0.55, 0.52, 0.9, -17, lean(-10, 6), hop=0.05)]


def heartbeat():
    """A hundred thousand times today, and it hasn't said a word about it."""
    s = [M.place(lathe([(0.004, -0.42), (0.10, -0.34), (0.20, -0.20), (0.255, -0.04), (0.250, 0.08), (0.19, 0.17), (0.09, 0.20)], 18), lean(0, 14), (0.03, 0, 0), (1.0, 0.82, 1.0)), ball((-0.17, 0.04, 0.12), (0.125, 0.120, 0.135), 1), ball((0.14, -0.05, 0.16), (0.115, 0.110, 0.100), 1)]
    s += [M.tube([(-0.01, 0, 0.14), (0.0, 0.01, 0.34), (0.06, 0, 0.47), (0.17, -0.03, 0.47), (0.22, -0.06, 0.34), (0.20, -0.14, 0.12), (0.16, -0.20, -0.20), (0.13, -0.22, -0.55)], 0.110, sides=10, taper=lambda t: 1.0 - 0.3 * t), *(M.tube([(x, 0, 0.50), (x + dx, 0.0, 0.62), (x + 2.2 * dx, 0, 0.72)], 0.042, sides=6) for x, dx in ((0.02, -0.03), (0.09, 0.0), (0.15, 0.03)))]
    s += [M.tube([(-0.03, 0.10, 0.12), (0.03, 0.11, 0.27), (0.10, 0.06, 0.34), (0.26, 0.03, 0.33)], 0.090, sides=9), M.tube([(0.07, 0.08, 0.32), (-0.08, 0.06, 0.36), (-0.27, 0.0, 0.34)], 0.070, sides=8), M.tube([(-0.20, 0.0, 0.16), (-0.21, 0.0, 0.34), (-0.19, 0.0, 0.56)], 0.085, sides=9), M.tube([(-0.20, 0.0, 0.05), (-0.19, -0.03, -0.18), (-0.18, -0.05, -0.50)], 0.075, sides=8)]
    s += [M.tube([(0.02, 0.20, 0.10), (0.07, 0.215, -0.04), (0.10, 0.185, -0.20), (0.115, 0.105, -0.33)], 0.022, sides=5, taper=lambda t: 1.2 - 0.7 * t), *(M.tube([(x, y, h), (x + dx, y - 0.005, h - 0.08), (x + 1.5 * dx, y - 0.05, h - 0.17)], 0.014, sides=4, taper=lambda t: 1.2 - 0.7 * t) for x, y, h, dx in ((0.05, 0.212, 0.0, 0.10), (0.07, 0.210, -0.05, -0.09), (0.09, 0.195, -0.15, 0.07), (-0.02, 0.205, 0.08, -0.10)))]
    disc = lathe([(0.020, -0.012), (0.046, -0.026), (0.066, -0.014), (0.068, 0.0), (0.066, 0.014), (0.046, 0.026), (0.020, 0.012)], 14)
    def cell_(k):
        if k % 5 == 4: return M.join(ball((0, 0, 0), (0.066,) * 3, 1), *(ball(0.060 * p, (0.020,) * 3, 0) for p in (np.array(q) / np.linalg.norm(q) for q in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1), (1, 1, 1), (-1, -1, 1), (1, -1, -1), (-1, 1, -1)))))
        return M.place(disc, lean(55 * math.sin(1.9 * k), 60 * math.cos(2.7 * k)))
    return still(*s), [troop(cell_, 17, 0.62, 0.0, 1.05, 24, lean(24, 0), hop=0.05), troop(lambda k: cell_(k + 2), 21, 0.80, 0.0, 1.05, -17, lean(-20, 14), hop=0.05)]


def waterhole():
    """Everybody drinks at five. Nobody eats anybody until six."""
    z = -0.46
    s = [M.place(M.tube([((0.34 + 0.05 * math.sin(3 * b)) * math.cos(b), (0.34 + 0.05 * math.sin(3 * b)) * math.sin(b), z) for b in np.arange(44) * TAU / 44], 0.050, 0.030, up=(0, 0, 1), closed=True, sides=5)), *ripples(z, (0.12, 5), (0.21, 7), w=0.009)]
    s += [M.tube([(0, 0, z - 0.02), (0.03, 0.01, z + 0.22), (-0.03, 0.0, z + 0.42), (0.02, 0.0, z + 0.60)], 0.075, sides=8, taper=lambda t: 1.4 - 0.7 * t)] + [M.tube([(-0.01, 0, z + 0.44), (0.5 * x, 0.5 * y, z + 0.60), (x, y, z + 0.72)], 0.036, sides=5, taper=lambda t: 1.1 - 0.6 * t) for x, y in ((0.28, 0.06), (-0.26, 0.12), (0.05, -0.28), (-0.06, 0.28), (-0.16, -0.20), (0.20, 0.22))]
    s += [M.place(ball((0, 0, 0), (q, q, 0.036), 1), None, (x, y, h)) for x, y, h, q in ((0.29, 0.06, z + 0.75, 0.17), (-0.28, 0.12, z + 0.74, 0.18), (0.05, -0.30, z + 0.76, 0.17), (-0.05, 0.30, z + 0.78, 0.16), (-0.02, 0.0, z + 0.86, 0.22), (0.21, 0.24, z + 0.83, 0.13), (-0.18, -0.20, z + 0.83, 0.15))]
    s += [M.join(body([(-0.03, 0.014, 0.016, 0), (0.02, 0.020, 0.020, 0.012), (0.045, 0.010, 0.010, 0.030)], 6), M.tube([(0, 0.035, 0.03), (0, 0.055, 0.05), (0, 0.08, 0.03)], 0.011, sides=4), *(blade((e * 0.012, 0, 0.01), (e * 0.016, -0.075, -0.015), 0.018, (e * 0.01, 0, 0), (0, 0, 1), 0.008, 4) for e in (-1, 1))) * 1.4 + np.array(p) for p in ((-0.02, 0.05, z + 0.94), (0.27, 0.04, z + 0.82))]
    s += [ring(0.98, 0.014, z, 60), *tufts(z, 0.45, 8, 0.13)]
    neck = [M.tube([(0, 0.085, 0.300), (0, 0.150, 0.430), (0, 0.185, 0.560)], 0.046, sides=6, taper=lambda t: 1.35 - 0.7 * t), body([(0.160, 0.018, 0.020, 0.585), (0.195, 0.022, 0.022, 0.580), (0.265, 0.011, 0.011, 0.550)], 7), *(q for e in (-1, 1) for q in (M.strut((e * 0.010, 0.180, 0.600), (e * 0.012, 0.176, 0.640), 0.007, sides=3), cone((e * 0.018, 0.165, 0.595), (e * 0.055, 0.155, 0.605), 0.011, 4)))]
    raffe = M.join(body([(-0.110, 0.030, 0.034, 0.262), (-0.03, 0.054, 0.050, 0.268), (0.07, 0.054, 0.056, 0.290), (0.105, 0.028, 0.034, 0.310)], 9), *neck, *legs(((0.070, -0.085), 0.030), 0.250, 0.004, 0.022, 0.05), M.tube([(0, -0.105, 0.280), (0, -0.140, 0.230), (0, -0.140, 0.160)], 0.009, sides=3))
    stripy = M.join(*horse(False), *(M.tube([(-0.050, y, 0.215), (0, y, 0.283), (0.050, y, 0.215)], 0.013, sides=3) for y in (-0.09, -0.04, 0.01, 0.06)))
    trunk = M.join(body([(-0.150, 0.045, 0.050, 0.225), (-0.10, 0.092, 0.092, 0.222), (0.02, 0.102, 0.100, 0.230), (0.10, 0.070, 0.074, 0.245)], 10), body([(0.09, 0.056, 0.060, 0.275), (0.14, 0.066, 0.068, 0.282), (0.19, 0.044, 0.048, 0.265)], 9), M.tube([(0, 0.185, 0.255), (0, 0.245, 0.190), (0, 0.250, 0.110), (0, 0.285, 0.060)], 0.042, sides=6, taper=lambda t: 1.2 - 0.6 * t), *(blade((e * 0.060, 0.125, 0.310), (e * 0.125, 0.075, 0.200), 0.062, (e * 0.02, 0, 0), (0, 1, 0.2), 0.012, 5) for e in (-1, 1)), *(cone((e * 0.034, 0.185, 0.235), (e * 0.045, 0.285, 0.235), 0.013, 5) for e in (-1, 1)), *legs(((0.065, -0.095), 0.055), 0.200, 0.004, 0.050, 0.05))
    return still(*s), [troop(lambda k: (raffe * 1.1, stripy * 0.95, trunk * 1.15, stripy * 0.95)[k % 4], 8, 0.76, z, 0.92, 10)]


def weddingcake():
    """Five tiers, and somebody's found out about it."""
    z, s, h = -0.52, [], 0.0
    s += [lathe([(0.10, z - 0.10), (0.08, z - 0.07), (0.08, z - 0.03), (0.48, z - 0.01), (0.49, z), (0.46, z)], 34)]
    tiers = [(0.40, 0.17), (0.31, 0.16), (0.225, 0.15), (0.145, 0.13)]
    y = z
    for i, (r, t) in enumerate(tiers):
        s += [lathe([(r, y), (r, y + t - 0.02), (r - 0.015, y + t)], 30), ring(r + 0.010, 0.030, y + 0.012, 36, 0.026)] + [M.tube([on(r + 0.012, a + q * g, y + t - 0.012 - 0.045 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 5)], 0.014, sides=3) for g in (TAU / (14 - 3 * i),) for a in np.arange(14 - 3 * i) * g] + [ball(on(r + 0.012, a, y + t - 0.012), (0.017,) * 3, 0) for a in np.arange(14 - 3 * i) * TAU / (14 - 3 * i)]
        y += t
    s += [M.tube([(0.095 * math.cos(b), -0.02, y + 0.18 * math.sin(b) + 0.02) for b in np.linspace(-0.1, math.pi + 0.1, 11)], 0.022, sides=5), *(ball((0.095 * math.cos(b), -0.02, y + 0.18 * math.sin(b) + 0.02), (0.026,) * 3, 0) for b in np.linspace(0, math.pi, 7)), M.join(lathe([(0.055, 0), (0.030, 0.07), (0.018, 0.10)], 10), *(p * 0.8 + np.array([0, -0.01, 0.005]) for p in person(0.03, 0.0))) + np.array([0.035, 0.02, y]), walker(None, 0.72, 0.0) + np.array([-0.035, 0.02, y])]
    rose = M.join(*(blade((0, 0, 0), (0.040 * math.cos(b), 0.040 * math.sin(b), 0.022), 0.022, (0, 0, 0.010), (-math.sin(b), math.cos(b), 0), 0.010, 4) for b in np.arange(6) * TAU / 6), ball((0, 0, 0.016), (0.018,) * 3, 0))
    s += [rose + on(r, a, h) for r, h, n in ((0.355, z + 0.17, 9), (0.268, z + 0.33, 7), (0.185, z + 0.48, 5)) for a in np.arange(n) * TAU / n + r * 9]
    s += [ring(0.97, 0.014, z - 0.10, 60)]
    def mouse(k):
        q = [body([(-0.075, 0.020, 0.018, 0.034), (-0.045, 0.038, 0.034, 0.040), (0.010, 0.034, 0.032, 0.042), (0.045, 0.024, 0.024, 0.048), (0.085, 0.006, 0.006, 0.042)], 9), *(M.place(lathe([(0.006, 0), (0.024, 0.005), (0.022, 0.011), (0.004, 0.008)], 9), lean(-70, 24 * e), (e * 0.022, 0.030, 0.084)) for e in (-1, 1)), M.tube([(0, -0.072, 0.030), (0.02, -0.12, 0.018), (-0.01, -0.17, 0.030), (0.01, -0.215, 0.060)], 0.009, sides=4), *(ball((e * 0.026, y, 0.008), (0.010, 0.018, 0.008), 0) for e in (-1, 1) for y in (0.035, -0.045))]
        slice_ = M.join(outward(M.skin([np.array([(-0.040, -0.040, h), (0.040, -0.040, h), (0.0, 0.055, h)]) for h in (0.0, 0.060)])), ball((0, -0.015, 0.070), (0.014,) * 3, 0))
        return M.join(*q, *([slice_ + np.array([0, -0.020, 0.078])] if k % 3 != 2 else []))
    s += [out(mouse(2), 2.2, 0, 0, 1.1) + on(0.36, 0.6, z + 0.17), out(mouse(2), 0.4, 0, 0, 1.0) + on(0.27, 3.9, z + 0.33)]
    return still(*s), [troop(mouse, 12, 0.76, z - 0.10, 1.25, 17)]


def flowerpot():
    """It's coming on nicely. They have had to get a longer ladder."""
    z = -0.66
    s = [lathe([(0.15, z), (0.215, z + 0.27), (0.245, z + 0.27), (0.250, z + 0.35), (0.215, z + 0.35), (0.205, z + 0.31), (0.01, z + 0.31)], 22), lathe([(0.20, z - 0.03), (0.26, z), (0.25, z + 0.015), (0.20, z)], 22)]
    s += [M.tube([(0, 0, z + 0.30), (0.03, 0, z + 0.60), (-0.02, 0.01, z + 0.90), (0.0, 0.03, z + 1.14)], 0.042, sides=7)]
    s += [q for x, y, h, a in ((0.02, 0, 0.52, 0.3), (0.0, 0, 0.66, 2.6), (-0.01, 0, 0.80, 4.4), (-0.015, 0, 0.90, 1.2)) for q in (blade((x, y, z + h), (x + 0.30 * math.cos(a), y + 0.30 * math.sin(a), z + h + 0.02), 0.095, (0, 0, 0.055), (-math.sin(a), math.cos(a), 0), 0.014, 7),)]
    f = [M.place(lathe([(0.02, -0.03), (0.105, -0.02), (0.115, 0.010), (0.085, 0.030), (0.01, 0.038)], 18))] + [blade((0.095 * math.cos(a), 0.095 * math.sin(a), 0), (q * math.cos(a), q * math.sin(a), 0.02), 0.036, (0, 0, 0.016), (-math.sin(a), math.cos(a), 0), 0.010, 5) for q, n, o in ((0.245, 17, 0.0), (0.205, 17, 0.18)) for a in np.arange(n) * TAU / n + o] + [ball((q * math.cos(b), q * math.sin(b), 0.036), (0.010,) * 3, 0) for q, b in ((0.010 * math.sqrt(3.4 * i), 2.4 * i) for i in range(1, 26))]
    s += [M.place(M.join(*f), lean(-62, 0), (0.0, 0.06, z + 1.20))]
    s += [M.strut((e * 0.050 + 0.0, 0.34, z), (e * 0.036, 0.055, z + 0.92), 0.014, sides=4) for e in (-1, 1)] + [M.strut((-0.047, 0.34 - 0.285 * t, z + 0.92 * t), (0.047, 0.34 - 0.285 * t, z + 0.92 * t), 0.012, sides=3) for t in np.linspace(0.07, 0.96, 12)]
    gnome = lambda k, size=1.0: M.join(*(M.tube([(e * 0.022, 0, 0.085), (e * 0.022, 0.05 * e * (k % 2 * 2 - 1) * 0.6, 0.012), (e * 0.022, 0.05 * e * (k % 2 * 2 - 1) * 0.6 + 0.030, 0.010)], 0.026, sides=4) for e in (-1, 1)), lathe([(0.044, 0.070), (0.050, 0.10), (0.034, 0.155)], 9), ball((0, 0.008, 0.180), (0.032,) * 3, 1), cone((0, 0, 0.190), (0, -0.030, 0.310), 0.040, 8), cone((0, 0.026, 0.172), (0, 0.040, 0.085), 0.028, 5)) * size
    s += [gnome(1, 1.1) + np.array([0, 0.14, z + 0.62]), M.strut((0.03, 0.12, z + 0.75), (0.05, 0.08, z + 0.92), 0.018, sides=4)]
    can = M.join(lathe([(0.036, 0), (0.038, 0.060), (0.030, 0.064)], 9), M.tube([(0, 0.034, 0.012), (0, 0.075, 0.050), (0, 0.090, 0.066)], 0.012, sides=4), M.place(lathe([(0.020, 0), (0.021, 0.008)], 8), lean(-50, 0), (0, 0.090, 0.066)), M.tube([(0, -0.034, 0.055), (0, -0.068, 0.045), (0, -0.036, 0.012)], 0.008, sides=3))
    rake = M.join(M.strut((0, 0, 0), (0, 0, 0.27), 0.010, sides=4), M.strut((-0.040, 0, 0.27), (0.040, 0, 0.27), 0.012, sides=4), *(M.strut((x, 0, 0.27), (x, 0.022, 0.255), 0.006, sides=3) for x in np.linspace(-0.036, 0.036, 5)))
    def party(k):
        tool = (can + np.array([0.068, 0.040, 0.045]), M.place(rake, lean(24, 0), (0.058, 0.050, 0.03)), M.join(M.tube([(0.040, 0.02, 0.12), (0.035, 0.10, 0.085)], 0.010, sides=3), *(p + np.array([0, 0.15, 0]) for p in (lathe([(0.035, 0.060), (0.060, 0.105), (0.050, 0.105), (0.02, 0.07)], 8), M.place(ring(0.028, 0.012, 0, 11), UP, (0, 0.075, 0.028)), ball((0, 0, 0.105), (0.044, 0.044, 0.030), 0)))))[k % 3]
        return M.join(gnome(k), M.tube([(0.040, 0.005, 0.140), (0.058, 0.030, 0.11)], 0.018, sides=4), M.tube([(-0.040, 0.005, 0.140), (-0.052, 0.030, 0.10)], 0.018, sides=4), tool)
    s += [ring(0.48, 0.014, z - 0.02, 40), ring(0.88, 0.014, z - 0.02, 60)] + [ball(on(0.36 + 0.04 * (k % 2), a, z), (0.030, 0.026, 0.018), 0) for k, a in enumerate(np.arange(9) * TAU / 9 + 0.2) if abs(a - 1.57) > 0.4]
    bee = lambda k: M.join(body([(-0.045, 0.008, 0.008, 0), (-0.015, 0.026, 0.026, 0), (0.02, 0.026, 0.026, 0), (0.042, 0.014, 0.014, 0)], 7), *(blade((e * 0.012, 0.0, 0.02), (e * 0.085, -0.03, 0.055), 0.026, (0, 0, 0.01), (0, 1, 0), 0.006, 4) for e in (-1, 1)), *(ring(0.026, 0.006, 0, 8, sides=3) @ np.array([[1.0, 0, 0], [0, 0, 1.0], [0, 1.0, 0]]) * 1.02 + np.array([0, y, 0]) for y in (-0.012, 0.014)))
    return still(*s), [troop(party, 9, 0.68, z - 0.02, 1.25, 13), troop(bee, 7, 0.46, 0.50, 1.15, -26, lean(12, 8), hop=0.06)]


WORKING_VISITORS = {name: within(make) for name, make in {
    "Sandcastle": sandcastle, "Igloo": igloo, "Treasurechest": treasurechest, "Cuckooclock": cuckooclock, "Washingline": washingline, "Stonecircle": stonecircle, "Birdbath": birdbath,
    "Beetleball": beetleball, "Anthill": anthill, "Microscope": microscope, "Heartbeat": heartbeat, "Waterhole": waterhole, "Weddingcake": weddingcake, "Flowerpot": flowerpot}.items()}
