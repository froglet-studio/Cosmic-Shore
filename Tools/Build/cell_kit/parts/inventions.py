"""TWELVE MORE NUCLEI made as those in visitors.py are, one nameable thing and its company: a flytrap, a dandelion clock, a diving bell, a beaver lodge, a bat roost,
a chrysalis, a bonsai, an anvil, a potter's wheel, a sewing machine, a puppet show and a volcano."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import bat, on, out
from .creatures import body
from .fairground import UP, walker
from .gatherings import cone
from .household import ball
from .pastimes import gable, yaw
from .places import lathe, ring
from .processions import horse, koi, lean, person, still, troop, within
from .roundabouts import ears, legs, stone
from .toybox import box
from .visitors import ripples
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def spun(soup, rate):
    """A part that turns where it stands."""
    return None, (0.0, 1.0, 0.0), rate, still(soup)


def flytrap():
    """It can count to two. That is all it needs."""
    z = -0.62
    def lobe(open_, e):
        a = np.linspace(-0.12, math.pi + 0.12, 13)
        flat = M.join(outward(M.slab(np.column_stack([0.150 * np.cos(a), 0.165 * np.sin(a) + 0.018]), 0.020)), *(cone((0.146 * math.cos(b), 0.006, 0.160 * math.sin(b) + 0.018), (0.195 * math.cos(b), -0.030, 0.250 * math.sin(b) + 0.018), 0.011, 4) for b in np.linspace(0.22, math.pi - 0.22, 10)),
                      *(cone((x, -0.008, 0.075), (x, -0.050, 0.075), 0.005, 3) for x in (-0.045, 0.045)))
        flat = flat if e > 0 else M.place(flat, np.diag([-1.0, -1.0, 1.0]))
        return M.place(flat, lean(-e * open_, 0))
    fly = M.join(body([(-0.055, 0.010, 0.010, 0), (-0.02, 0.028, 0.026, 0), (0.025, 0.024, 0.024, 0.004), (0.045, 0.012, 0.012, 0.006)], 7), *(ball((e * 0.018, 0.055, 0.012), (0.017,) * 3, 0) for e in (-1, 1)), *(blade((e * 0.012, 0.010, 0.022), (e * 0.085, -0.085, 0.040), 0.028, (0, 0, 0.01), (e * 0.8, 0.6, 0), 0.006, 5) for e in (-1, 1)), *(M.strut((e * 0.015, y, -0.015), (e * 0.045, 1.6 * y, -0.050), 0.006, sides=3) for e in (-1, 1) for y in (-0.018, 0.004, 0.024)))
    s = [lathe([(0.17, z), (0.25, z + 0.26), (0.28, z + 0.26), (0.28, z + 0.33), (0.23, z + 0.33), (0.21, z + 0.28)], 20), ring(0.60, 0.014, z, 44), ring(0.95, 0.014, z, 60)]
    t = z + 0.30
    for k, (a, r, h, w) in enumerate(((0.3, 0.30, 0.46, 62), (1.5, 0.36, 0.30, 58), (2.6, 0.28, 0.58, 12), (3.9, 0.36, 0.36, 64), (5.1, 0.30, 0.50, 56), (0.9, 0.05, 0.86, 60))):
        tip = on(r, a, t + h)
        s += [M.tube([(0, 0, t), on(0.55 * r, a, t + 0.40 * h), tip], 0.075, 0.018, up=(-math.sin(a), math.cos(a), 0), sides=5, taper=lambda q: 0.6 + 0.9 * q * (1.2 - q)), yaw(M.place(M.join(lobe(w * 0.5, 1), lobe(w * 0.5, -1), M.strut((-0.13, 0, 0.0), (0.13, 0, 0.0), 0.034, sides=6)), lean(-28, 0)), a - math.pi / 2, tip)]
        if w < 20: s += [M.strut(tip + on(0.05, a, 0.17), tip + on(0.17, a + 0.4, 0.23), 0.007, sides=3), M.strut(tip + on(0.05, a, 0.17), tip + on(0.16, a - 0.3, 0.21), 0.007, sides=3)]
    s += [M.tube([(0, 0, t), (-0.02, 0.02, t + 0.6), (-0.05, 0.0, t + 1.06)], 0.018, sides=5)] + [yaw(M.join(*(blade((0, 0, 0), on(0.065, b, 0.02), 0.026, (0, 0, 0.012), (-math.sin(b), math.cos(b), 0), 0.007, 5) for b in np.arange(5) * TAU / 5), ball((0, 0, 0.012), (0.016,) * 3, 0)), k, p) for k, p in enumerate(((-0.05, 0, t + 1.07), (0.03, 0.06, t + 0.96), (-0.11, -0.05, t + 0.94)))]
    s += [M.place(fly * 1.1, None, on(0.30, 1.5, t + 0.42))]
    return still(*s), [troop(lambda k: fly, 9, 0.74, 0.02, 1.15, 26, lean(14, 8), bank=0.25, hop=0.10), troop(lambda k: fly, 6, 0.50, 0.52, 1.0, -31, lean(-10, 12), bank=0.25, hop=0.05), troop(lambda k: walker("cap" if k % 2 else None, 1.1), 11, 0.78, z, 1.0, 9)]


def dandelionclock():
    """It says about half past two."""
    z = -0.86
    rng = np.random.default_rng(61)
    def seed(n=7, long=0.17, spread=0.085):
        return M.join(M.strut((0, 0, 0), (0, 0, long), 0.006, sides=3), cone((0, 0, 0.012), (0, 0, -0.055), 0.013, 4), *(cone((0, 0, long), (spread * math.cos(b), spread * math.sin(b), long + 0.045), 0.0055, 3) for b in np.arange(n) * TAU / n))
    c = np.array([0, 0, 0.12]); s = [ball(c, (0.085,) * 3, 1), M.tube([(0, 0.0, 0.05), (0.03, 0.02, -0.25), (-0.02, 0, -0.55), (0, 0, z)], 0.044, sides=7)]
    for i in range(110):
        h = 1 - 2 * (i + 0.5) / 110; a = i * 2.39996
        p = np.array([math.sqrt(1 - h * h) * math.cos(a), math.sqrt(1 - h * h) * math.sin(a), h])
        if p[0] > 0.32 and p[2] > -0.45: continue
        x = np.cross((0.3, 0.8, 0.52), p); x /= np.linalg.norm(x)
        s.append(M.place(seed(7, 0.20, 0.075), np.column_stack([x, np.cross(p, x), p]), c + 0.12 * p))
    s += [M.tube([on(0.02, a, z + 0.02), on(0.22, a, z + 0.10), on(0.44, a, z + 0.03)], 0.075, 0.012, up=(-math.sin(a), math.cos(a), 0), sides=4, taper=lambda t: 0.5 + 1.1 * t * (1.3 - t)) for a in np.arange(7) * TAU / 7] + [cone(on(q, a, z + 0.08), on(q + 0.02, a + e * 0.16 / q * 0.3, z + 0.05), 0.022, 4) for a in np.arange(7) * TAU / 7 for q in (0.20, 0.32) for e in (-1, 1)]
    s += [ring(0.50, 0.012, z, 40), M.join(M.tube([on(0.40, 2.0, z), on(0.41, 2.0, z + 0.30)], 0.020, sides=5), lathe([(0.020, 0), (0.060, 0.03), (0.050, 0.10), (0.020, 0.13)], 9) + on(0.41, 2.0, z + 0.29))]
    def flyer(k):
        rider = [M.join(*person(-0.20, 0.03, "cap" if k % 2 else None)), M.strut((0, 0, -0.03), (0, 0.02, -0.10), 0.006, sides=3)] if k % 3 == 0 else []
        return M.join(M.place(seed(11, 0.20, 0.115), lean(8 * math.sin(k), 8 * math.cos(2 * k))), *rider)
    return still(*s), [troop(flyer, 13, 0.70, 0.16, 1.0, 12, lean(14, -16), hop=0.12), troop(lambda k: flyer(k + 1), 7, 0.52, 0.58, 0.9, 16, lean(8, -10), hop=0.06), troop(lambda k: flyer(k), 9, 0.62, -0.36, 0.9, 9, lean(-8, 10), hop=0.09)]


def divingbell():
    """Two of them, a lamp, and a sandwich."""
    z = -0.40
    s = [lathe([(0.36, z), (0.38, z), (0.38, z + 0.05), (0.345, z + 0.06), (0.32, z + 0.40), (0.25, z + 0.58), (0.10, z + 0.68), (0.05, z + 0.69), (0.05, z + 0.66), (0.22, z + 0.55), (0.29, z + 0.38), (0.32, z + 0.05)], 26)]
    s += [ball(on(q, a, h), (0.013,) * 3, 0) for q, h, n in ((0.350, z + 0.10, 18), (0.328, z + 0.36, 18)) for a in np.arange(n) * TAU / n]
    for a in np.arange(5) * TAU / 5 + 0.3:
        s += [out(M.join(M.place(ring(0.070, 0.026, 0, 16), lean(90, 0)), M.strut((-0.06, 0.005, 0), (0.06, 0.005, 0), 0.010, sides=3), M.strut((0, 0.005, -0.06), (0, 0.005, 0.06), 0.010, sides=3)), a, 0.338, z + 0.235)]
    s += [M.place(ring(0.050, 0.022, 0, 14), UP, (0, 0, z + 0.73))] + [M.place(ring(0.028, 0.012, 0, 8, sides=3), UP if k % 2 else lean(90, 0), (0, 0, z + 0.80 + 0.040 * k)) for k in range(13)]
    s += [M.tube([(0.20, 0, z + 0.60), (0.32, 0.05, z + 0.80), (0.24, 0.12, z + 1.05), (0.30, 0.10, z + 1.30)], 0.026, sides=6), ring(0.27, 0.030, z + 0.02, 24)]
    s += [q + np.array([e * 0.13, 0, z + 0.03]) for e in (-1, 1) for q in (M.join(*person(0, 0.03, "cap" if e > 0 else None)), *(M.tube([(x, 0, 0), (x, 0.05, -0.02), (x, 0.06, -0.12)], 0.022, sides=4) for x in (-0.02, 0.02)))]
    def helmeted(k=0):
        return M.join(walker(None, 1.2, 0.05), ball((0, 0.02, 0.305), (0.062,) * 3, 1), M.place(ring(0.030, 0.012, 0, 10), lean(90, 0), (0, 0.078, 0.305)), lathe([(0.055, 0.235), (0.050, 0.262)], 9), box((-0.035, -0.075, 0.17), (0.035, -0.035, 0.25)), *(ball((e * 0.024, 0.02, 0.010), (0.026, 0.040, 0.016), 0) for e in (-1, 1)))
    f = -0.74
    s += [helmeted() * 1.1 + np.array([0.20, 0.30, f]), M.tube([(0.20, 0.28, f + 0.36), (0.30, 0.10, f + 0.52), (0.12, 0.02, z + 0.02)], 0.014, sides=4), ring(0.66, 0.014, f, 44)]
    s += [M.join(*(cone((0, 0, 0), on(0.090, a, 0.008), 0.028, 4) for a in np.arange(5) * TAU / 5)) + on(r, a, f) for r, a in ((0.42, 3.4), (0.30, 4.6))] + [M.tube([on(r, a, f), on(r + 0.03, a, f + 0.14), on(r - 0.02, a, f + 0.27), on(r + 0.01, a + 0.05, f + 0.42)], 0.034, 0.008, sides=4, taper=lambda t: 1.1 - 0.8 * t) for r, a in ((0.52, 2.2), (0.56, 2.45), (0.50, 5.4), (0.55, 5.6), (0.34, 3.9))]
    s += [ball(on(0.46, a, z + 0.10 + h), (r,) * 3, 0) for a, h, r in ((0.7, 0.0, 0.018), (0.8, 0.12, 0.024), (0.65, 0.27, 0.030), (0.75, 0.44, 0.036), (4.0, 0.1, 0.02), (4.1, 0.25, 0.028))]
    fish = koi(0)
    return still(*s), [troop(lambda k: fish, 9, 0.74, -0.02, 0.85, 17, lean(10, 10), hop=0.10), troop(lambda k: fish, 6, 0.56, 0.42, 0.62, -23, lean(-8, 6), hop=0.05), troop(helmeted, 6, 0.60, f, 0.95, 8)]


def beaver(k=0, stick=True):
    s = [body([(-0.130, 0.020, 0.022, 0.030), (-0.09, 0.062, 0.056, 0.045), (0.0, 0.070, 0.062, 0.050), (0.075, 0.046, 0.046, 0.058), (0.100, 0.040, 0.042, 0.066), (0.150, 0.034, 0.032, 0.066), (0.180, 0.016, 0.016, 0.056)], 9), M.tube([(0, -0.115, 0.030), (0, -0.20, 0.022), (0, -0.30, 0.020)], 0.085, 0.014, sides=6, up=(0, 0, 1), taper=lambda t: 0.4 + 1.5 * t * (1.35 - t))]
    s += [ball((e * 0.032, 0.105, 0.105), (0.014,) * 3, 0) for e in (-1, 1)] + [box((-0.010, 0.170, 0.026), (0.010, 0.180, 0.048))] + [M.tube([(e * 0.045, y, 0.025), (e * 0.070, y + 0.02, -0.005), (e * 0.075, y + 0.05, -0.008)], 0.020, sides=4) for e in (-1, 1) for y in (-0.07, 0.05)]
    if stick: s += [M.tube([(-0.17, 0.175 + 0.02 * (-1) ** k, 0.040), (0, 0.178, 0.040), (0.20, 0.165, 0.048)], 0.020, sides=5), M.strut((0.12, 0.170, 0.045), (0.19, 0.215, 0.085), 0.010, sides=3), blade((0.19, 0.166, 0.048), (0.27, 0.13, 0.075), 0.026, (0, 0, 0.01), (0, 1, 0), 0.007, 4)]
    return M.join(*s)


def beaverlodge():
    """Planning permission was not sought."""
    z = -0.38
    rng = np.random.default_rng(67)
    s = [lathe([(0.40, z - 0.10), (0.43, z), (0.36, z + 0.16), (0.22, z + 0.32), (0.07, z + 0.40)], 16)]
    for i in range(84):
        a, h = i * 2.39996, (i % 14) / 14
        r = 0.45 * math.cos(1.25 * h) + 0.02
        p = on(r, a, z + 0.02 + 0.42 * math.sin(1.35 * h)); w = rng.uniform(-0.9, 0.9)
        d = np.array([-math.sin(a) * math.cos(w) - math.cos(a) * 0.5 * math.sin(w), math.cos(a) * math.cos(w) - math.sin(a) * 0.5 * math.sin(w), 0.85 * math.sin(w)]) * rng.uniform(0.10, 0.19)
        s.append(M.strut(p - d, p + d, rng.uniform(0.018, 0.034), sides=5))
    s += [M.tube([(0.02, 0, z + 0.38), (0.04, 0.01, z + 0.46)], 0.05, sides=6), *(ball((0.05 + 0.03 * k, 0.0, z + 0.52 + 0.08 * k), (0.026 + 0.010 * k,) * 3, 0) for k in range(3))]
    s += [*ripples(z, (0.56, 9), (0.70, 13), (0.97, 24), w=0.010)] + [M.strut(on(0.90 + 0.05 * math.sin(7 * a), a, z - 0.02), on(0.90, a, z + 0.22 + 0.08 * math.sin(5 * a)), 0.012, sides=3) for a in np.arange(26) * TAU / 26]
    sx, sy = -0.50, 0.30
    s += [lathe([(0.080, z), (0.070, z + 0.09), (0.018, z + 0.17)], 10) + np.array([sx, sy, 0]), M.strut((sx + 0.02, sy, z + 0.18), (sx + 0.34, sy + 0.30, z + 0.30), 0.090, sides=8), *(M.strut((sx + 0.34 * t, sy + 0.30 * t, z + 0.18 + 0.12 * t), (sx + 0.34 * t + dx, sy + 0.30 * t + dy, z + 0.34 + 0.12 * t), 0.018, sides=4) for t, dx, dy in ((0.7, -0.05, 0.08), (0.85, 0.09, -0.04), (0.98, 0.10, 0.10)))]
    sit = M.join(body([(-0.05, 0.05, 0.05, 0.07), (0.0, 0.066, 0.070, 0.085), (0.05, 0.045, 0.05, 0.10)], 8), M.tube([(0, 0, 0.10), (0, 0.02, 0.19)], 0.090, sides=8, taper=lambda t: 1.1 - 0.3 * t), body([(-0.02, 0.026, 0.026, 0.225), (0.02, 0.044, 0.040, 0.225), (0.07, 0.032, 0.028, 0.215), (0.09, 0.012, 0.012, 0.205)], 8), M.tube([(0, -0.04, 0.03), (0, -0.14, 0.01), (0, -0.22, 0.01)], 0.085, 0.014, sides=6, up=(0, 0, 1)), *(ball((e * 0.032, 0.005, 0.262), (0.013,) * 3, 0) for e in (-1, 1)), *(M.tube([(e * 0.045, 0.03, 0.15), (e * 0.05, 0.09, 0.14), (e * 0.02, 0.11, 0.15)], 0.022, sides=4) for e in (-1, 1)))
    s += [sit * 1.1 + np.array([0, 0.03, z + 0.39]), out(sit, 0.9, 0.47, z + 0.04, 0.8)]
    return still(*s), [troop(beaver, 8, 0.76, z, 1.05, 11), troop(lambda k: bat(k) * 0.6, 5, 0.60, 0.42, 1.0, -20, lean(8, 6), hop=0.05)]


def batroost():
    """Lights out was at dawn. Nobody is asleep."""
    rng = np.random.default_rng(71)
    s = []
    for up in (1, -1):
        s += [M.place(stone((0, 0, 0), (0.44, 0.44, 0.08), 46, rng), None, (0, 0, up * 0.80))]
        for i in range(17):
            a, r = i * 2.39996, 0.40 * math.sqrt((i + 0.3) / 17)
            h = (0.62 if i == 0 else 0.44) * (1 - 0.95 * r) * rng.uniform(0.65, 1.0) * (1.0 if up > 0 else 0.85)
            w = 0.052 * (0.6 + h)
            p = lathe([(1.5 * w, 0), (w, 0.10 * h), (1.12 * w, 0.22 * h), (0.72 * w, 0.40 * h), (0.80 * w, 0.52 * h), (0.40 * w, 0.78 * h), (0.10 * w, h)], 8)
            s.append(M.place(p, np.diag([1.0, -1.0, -1.0]) if up > 0 else None, on(r, a, up * 0.76)))
    s += [M.strut(on(0.30, a, 0.74), on(0.30, a, -0.74), 0.070, 0.070, sides=7) for a in (2.2, 4.4)] + [lathe([(0.10, 0), (0.06, 0.10), (0.05, 0.75), (0.06, 1.35), (0.10, 1.48)], 8) + on(0.30, a, -0.74) for a in (0.1,)]
    s += [ball((0, 0, h), (0.020, 0.020, 0.030), 0) for h in (0.06, -0.10)] + ripples(-0.70, (0.10, 5), (0.17, 7), w=0.008)
    hung = M.join(body([(-0.05, 0.010, 0.012, 0), (0.0, 0.034, 0.030, 0), (0.06, 0.030, 0.026, 0), (0.09, 0.012, 0.012, 0)], 7), ball((0, 0.105, 0.004), (0.024,) * 3, 0), *ears(0.110, 0.012, 0.012, 0.030, 0.011, 3), *(blade((e * 0.010, -0.045, 0.016), (e * 0.036, 0.085, 0.020), 0.030, (e * 0.02, 0, 0.012), (1, 0, 0), 0.010, 5) for e in (-1, 1)))
    s += [out(M.place(hung, np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])), a, r, 0.68) for a, r in ((0.5, 0.42), (1.0, 0.44), (1.5, 0.42), (2.9, 0.43), (3.4, 0.42), (5.2, 0.44), (5.7, 0.42))]
    return still(*s), [troop(lambda k: bat(k), 9, 0.68, 0.16, 1.35, 23, lean(14, 10), bank=0.30, hop=0.12), troop(lambda k: bat(k + 1), 8, 0.74, -0.24, 1.25, 19, lean(-10, 12), bank=0.30, hop=0.10)]


def chrysalis():
    """Don't help. It has to do this bit itself."""
    s = [M.tube([(-0.62, 0.0, 0.52), (-0.25, 0.03, 0.64), (0.10, -0.02, 0.60), (0.58, 0.02, 0.70)], 0.050, sides=7, taper=lambda t: 1.2 - 0.6 * t), M.tube([(0.10, 0, 0.60), (0.26, 0.10, 0.78), (0.36, 0.16, 0.86)], 0.024, sides=5)]
    def leaf(p, q, w): return M.join(blade(p, q, w, (0, 0, 0.03), (0, 1, 0.2), 0.012, 7), M.strut(p, q, 0.008, sides=3))
    s += [leaf((-0.40, 0.02, 0.60), (-0.66, 0.16, 0.76), 0.075), leaf((-0.20, 0.03, 0.64), (-0.26, -0.26, 0.78), 0.08), leaf((0.36, 0.16, 0.86), (0.52, 0.32, 0.80), 0.07), leaf((0.40, 0.0, 0.66), (0.56, -0.24, 0.74), 0.075)]
    case = [lathe([(0.012, -0.46), (0.060, -0.36), (0.080, -0.30), (0.092, -0.22), (0.112, -0.20), (0.128, -0.08), (0.142, -0.06), (0.150, 0.06), (0.140, 0.18), (0.120, 0.20), (0.075, 0.34), (0.030, 0.42), (0.016, 0.62)], 13)]
    case += [ball(on(0.146, a, 0.10), (0.016,) * 3, 0) for a in np.arange(11) * TAU / 11] + [cone(on(0.135, a, 0.17), on(0.185, a, 0.20), 0.022, 4) for a in np.arange(7) * TAU / 7]
    s += case
    wings = lambda q, up: [w for e in (-1, 1) for w in (blade((e * 0.02, 0.03, 0.0), (e * 0.34 * q, 0.13 * q, up), 0.120 * q, (0, 0.02, 0.02), (0, 1, 0), 0.010, 6), blade((e * 0.02, -0.02, 0.0), (e * 0.26 * q, -0.16 * q, up * 0.8), 0.105 * q, (0, -0.02, 0.02), (0, 1, 0), 0.010, 6), ball((e * 0.22 * q, 0.09 * q, up * 0.72 + 0.012), (0.026 * q, 0.026 * q, 0.010), 0))]
    fly = lambda up=0.12, q=1.0: M.join(body([(-0.14, 0.008, 0.008, 0), (-0.05, 0.020, 0.020, 0), (0.03, 0.024, 0.024, 0), (0.07, 0.010, 0.010, 0)], 7), ball((0, 0.080, 0.004), (0.018,) * 3, 0), *(M.tube([(e * 0.008, 0.09, 0.012), (e * 0.045, 0.16, 0.040), (e * 0.055, 0.17, 0.045)], 0.006, sides=3) for e in (-1, 1)), *wings(q, up))
    s += [M.place(fly(0.16, 1.15) * 1.25, lean(78, 0), (0, 0.17, 0.08))]
    def grub(k):
        x = [body([(-0.16 + 0.050 * i, 0.020, 0.020, 0.040 + 0.022 * abs(math.sin(0.9 * i + k))), (-0.14 + 0.050 * i, 0.036, 0.036, 0.045 + 0.022 * abs(math.sin(0.9 * i + k))), (-0.115 + 0.050 * i, 0.020, 0.020, 0.042 + 0.022 * abs(math.sin(0.9 * i + k)))], 7) for i in range(7)]
        return M.join(*x, ball((0, 0.200, 0.058), (0.036,) * 3, 1), *(cone((e * 0.016, 0.205, 0.085), (e * 0.030, 0.225, 0.135), 0.007, 3) for e in (-1, 1)))
    s += [ring(0.76, 0.030, -0.42, 56, 0.016), ring(0.56, 0.012, -0.42, 44)] + [blade(on(0.58, a, -0.42), on(0.95, a + 0.12, -0.44), 0.070, (0, 0, 0.015), (-math.sin(a), math.cos(a), 0), 0.010, 6) for a in np.arange(12) * TAU / 12]
    return still(*s), [troop(grub, 8, 0.76, -0.40, 1.05, 9), troop(lambda k: fly((0.14, -0.05, 0.05)[k % 3]), 7, 0.70, 0.18, 0.85, -17, lean(12, -10), bank=0.25, hop=0.12)]


def bonsai():
    """Two hundred years, and still told to sit up straight."""
    z = -0.52
    s = [outward(M.skin([np.array([(-a, -b, h), (a, -b, h), (a, b, h), (-a, b, h)]) for a, b, h in ((0.32, 0.21, z + 0.04), (0.38, 0.26, z + 0.16), (0.40, 0.28, z + 0.16), (0.40, 0.28, z + 0.19), (0.36, 0.24, z + 0.19), (0.35, 0.23, z + 0.16))])), *(box((x - 0.04, y - 0.04, z), (x + 0.04, y + 0.04, z + 0.05)) for x in (-0.26, 0.26) for y in (-0.15, 0.15)), ball((0, 0, z + 0.165), (0.34, 0.22, 0.045), 2)]
    t = z + 0.18
    trunk = [(0.08, 0, t - 0.02), (0.02, 0.02, t + 0.10), (-0.13, 0.03, t + 0.22), (-0.10, 0.0, t + 0.36), (0.06, -0.03, t + 0.46), (0.10, 0.0, t + 0.60), (0.02, 0.02, t + 0.74)]
    s += [M.tube(trunk, 0.120, sides=9, taper=lambda q: 1.25 - 0.95 * q)] + [M.tube([(0.07, 0, t + 0.05), on(0.10, a, t + 0.01) + np.array([0.07, 0, 0]), on(0.21, a + 0.2, t - 0.02) + np.array([0.07, 0, 0])], 0.045, sides=5, taper=lambda q: 1.2 - 0.9 * q) for a in (0.2, 1.4, 2.6, 3.7, 5.0)]
    rng = np.random.default_rng(73)
    for p, tip, r in (((-0.13, 0.03, t + 0.22), (-0.40, 0.08, t + 0.30), 0.15), ((-0.10, 0, t + 0.36), (0.02, 0.26, t + 0.44), 0.13), ((0.06, -0.03, t + 0.46), (0.36, -0.06, t + 0.50), 0.16), ((0.10, 0, t + 0.56), (-0.20, -0.10, t + 0.66), 0.13), ((0.0, 0, t + 0.40), (0.04, -0.27, t + 0.38), 0.12), ((0.02, 0.02, t + 0.72), (0.02, 0.02, t + 0.80), 0.17)):
        p, tip = np.array(p), np.array(tip)
        s += [M.tube([p, 0.5 * (p + tip) + np.array([0, 0, 0.03]), tip], 0.036, sides=5, taper=lambda q: 1.2 - 0.6 * q)]
        s += [ball(tip + np.array([0.62 * r * math.cos(b) * q, 0.62 * r * math.sin(b) * q, 0.03 + 0.04 * (1 - q)]), (0.50 * r, 0.50 * r, 0.26 * r), 1) for b, q in [(0, 0)] + [(b, 1) for b in np.arange(6) * TAU / 6 + r * 9]]
    s += [M.join(*(q for h, w in ((0, 0.052), (0.06, 0.042), (0.115, 0.032)) for q in (lathe([(0.55 * w, h), (0.55 * w, h + 0.045)], 4), lathe([(1.25 * w, h + 0.040), (0.5 * w, h + 0.066)], 4))), cone((0, 0, 0.17), (0, 0, 0.24), 0.008, 4)) * 1.1 + np.array([-0.24, -0.10, t]), M.join(*person(0.02, 0.05)) * 0.55 + np.array([0.24, 0.12, t]), stone((0.25, -0.12, t + 0.01), (0.06, 0.05, 0.05), 14, rng)]
    s += [ring(0.52, 0.014, z, 40), ring(0.95, 0.014, z, 60)]
    snips = M.join(*(q for e in (-1, 1) for q in (M.strut((e * 0.022, 0, 0), (-e * 0.012, 0, 0.12), 0.012, sides=4), cone((-e * 0.010, 0, 0.11), (-e * 0.034, 0, 0.25), 0.014, 4), M.place(ring(0.026, 0.009, 0, 9), lean(90, 0), (e * 0.034, 0, -0.022)))))
    def hand(k):
        tool = [snips + np.array([0.075, 0.06, 0.12])] if k % 3 == 0 else [M.join(M.strut((-0.04, 0, 0), (-0.028, 0, 0.42), 0.012, sides=4), M.strut((0.04, 0, 0), (0.028, 0, 0.42), 0.012, sides=4), *(M.strut((-0.038, 0, h), (0.038, 0, h), 0.009, sides=3) for h in (0.08, 0.17, 0.26, 0.35))) + np.array([0.075, 0.0, 0.05])] if k % 3 == 1 else [lathe([(0.030, 0), (0.036, 0.055), (0.030, 0.055)], 9) + np.array([0.055, 0.09, 0.115]), M.strut((0.055, 0.12, 0.13), (0.055, 0.20, 0.18), 0.012, sides=4)]
        return M.join(walker(None, 1.15, 0.05), lathe([(0.085, 0.285), (0.045, 0.312), (0.004, 0.345)], 9), *tool)
    return still(*s), [troop(hand, 10, 0.78, z, 1.05, 10)]


def anvil():
    """The queue is all horses."""
    z = -0.50
    s = [lathe([(0.20, z), (0.18, z + 0.04), (0.17, z + 0.24), (0.175, z + 0.25)], 14), ring(0.178, 0.020, z + 0.07, 22, 0.030), ring(0.174, 0.020, z + 0.20, 22, 0.030)]
    y = z + 0.25
    s += [outward(M.skin([np.array([(-a, -b, y + h), (a, -b, y + h), (a, b, y + h), (-a, b, y + h)]) for a, b, h in ((0.17, 0.11, 0), (0.16, 0.10, 0.05), (0.075, 0.060, 0.10), (0.075, 0.060, 0.15), (0.18, 0.085, 0.20), (0.18, 0.085, 0.27))])), M.tube([(0.17, 0, y + 0.225), (0.29, 0, y + 0.235), (0.40, 0, y + 0.262)], 0.115, 0.095, sides=9, taper=lambda t: 1.0 - 0.88 * t), box((-0.27, -0.055, y + 0.23), (-0.17, 0.055, y + 0.268))]
    top = y + 0.27
    shoe = lambda r=0.075: M.join(M.tube([(r * math.cos(b), r * math.sin(b) * 1.15, 0) for b in np.linspace(-0.95, math.pi + 0.95, 14)], 0.026, 0.014, up=(0, 0, 1), sides=4))
    s += [shoe() + np.array([0.02, 0, top + 0.008]), *(M.strut(on(0.07, a, top + 0.02) + np.array([0.02, 0, 0]), on(0.16 + 0.07 * (k % 3), a, top + 0.08 + 0.06 * (k % 4)) + np.array([0.02, 0, 0]), 0.008, sides=3) for k, a in enumerate(np.arange(17) * TAU / 17))]
    s += [M.place(M.join(M.strut((0, -0.10, 0), (0, 0.38, 0), 0.026, sides=6), box((-0.045, -0.15, -0.085), (0.045, -0.06, 0.085))), lean(-30, 0), (0.02, 0.06, top + 0.27))]
    smith = M.join(walker(None, 2.0, 0.03), M.tube([(0.07, 0.02, 0.36), (0.12, 0.07, 0.46), (0.05, 0.12, 0.56)], 0.040, sides=5), box((-0.06, 0.035, 0.10), (0.06, 0.055, 0.34)))
    s += [yaw(smith, math.pi) + np.array([0.02, 0.42, z]), M.join(lathe([(0.10, 0), (0.12, 0.17), (0.11, 0.17), (0.09, 0.02)], 14), ring(0.118, 0.012, 0.05, 16), ring(0.123, 0.012, 0.13, 16), M.strut((0, 0, 0.05), (0.07, 0.03, 0.30), 0.014, sides=4)) + np.array([-0.40, 0.10, z])]
    s += [box((-0.30, -0.46, z), (0.16, -0.24, z + 0.26)), lathe([(0.12, 0), (0.07, 0.10), (0.055, 0.40), (0.07, 0.42)], 10) + np.array([-0.16, -0.35, z + 0.26]), *(cone((x, -0.30, z + 0.26), (x + 0.02, -0.29, z + 0.26 + h), 0.030, 5) for x, h in ((0.0, 0.13), (0.06, 0.19), (0.11, 0.12))), *(ball((-0.16 + 0.03 * k, -0.35, z + 0.72 + 0.085 * k), (0.035 + 0.011 * k,) * 3, 0) for k in range(4))]
    s += [M.strut((0.34, -0.30, z), (0.34, -0.30, z + 0.52), 0.024, sides=5), M.strut((0.34, -0.42, z + 0.50), (0.34, -0.18, z + 0.50), 0.018, sides=4), *(M.place(shoe(0.045), UP, (0.345, -0.39 + 0.09 * k, z + 0.43)) for k in range(3)), ring(0.60, 0.014, z, 44), ring(0.98, 0.014, z, 60)]
    nag, foal = M.join(*horse(False)), M.join(*horse(False)) * 0.6
    return still(*s), [troop(lambda k: nag if k % 4 else foal, 9, 0.79, z, 1.0, 9)]


def potterswheel():
    """It was going to be a vase."""
    z = -0.52
    shapes = [[(0.05, 0), (0.09, 0.06), (0.085, 0.13), (0.040, 0.20), (0.055, 0.24), (0.040, 0.24)], [(0.045, 0), (0.050, 0.02), (0.105, 0.10), (0.095, 0.10), (0.035, 0.03)], [(0.06, 0), (0.065, 0.12), (0.060, 0.14), (0.050, 0.14)], [(0.03, 0), (0.075, 0.07), (0.080, 0.13), (0.045, 0.18), (0.030, 0.25), (0.050, 0.28), (0.036, 0.28)], [(0.05, 0), (0.092, 0.05), (0.095, 0.09), (0.045, 0.14), (0.020, 0.15), (0.018, 0.18), (0.006, 0.19)]]
    pot = lambda k: M.join(lathe(shapes[k % 5], 14), *([M.tube([(0.080, 0, 0.11), (0.135, 0, 0.12), (0.125, 0, 0.055), (0.078, 0, 0.04)], 0.014, sides=4)] if k % 5 in (0, 2) else []), *([M.tube([(-0.080, 0, 0.05), (-0.135, 0, 0.08), (-0.155, 0, 0.13)], 0.024, sides=5, taper=lambda t: 1.2 - 0.6 * t)] if k % 5 == 4 else []))
    s = [M.strut((e * 0.42, y, z), (e * 0.36, 0.7 * y, z + 0.44), 0.036, sides=4) for e in (-1, 1) for y in (-0.30, 0.30)] + [box((-0.38, -0.24, z + 0.42), (-0.24, 0.24, z + 0.46)), box((0.24, -0.24, z + 0.42), (0.38, 0.24, z + 0.46)), box((-0.24, 0.17, z + 0.42), (0.24, 0.24, z + 0.46)), box((-0.24, -0.24, z + 0.42), (0.24, -0.17, z + 0.46)), box((-0.16, -0.54, z + 0.28), (0.16, -0.38, z + 0.31)), *(M.strut((e * 0.13, -0.46, z), (e * 0.13, -0.46, z + 0.28), 0.030, sides=4) for e in (-1, 1))]
    thrower = M.join(*(q * 2.0 for q in person(0.0, 0.05)), *(M.tube([(e * 0.04, 0.02, 0.01), (e * 0.08, 0.16, 0.0), (e * 0.09, 0.19, -0.26)], 0.048, sides=5) for e in (-1, 1)), *(M.tube([(e * 0.055, 0.09, 0.19), (e * 0.17, 0.26, 0.24), (e * 0.125, 0.42, 0.33)], 0.030, sides=5) for e in (-1, 1)))
    s += [thrower + np.array([0, -0.46, z + 0.32]), pot(1) * 0.8 + np.array([0.31, 0.05, z + 0.46]), *(ball((-0.31 + dx, dy, z + 0.49), (0.045, 0.045, 0.036), 1) for dx, dy in ((0, 0.0), (0.02, 0.10)))]
    s += [ring(0.60, 0.014, z, 44), ring(0.97, 0.014, z, 60)]
    n = 26
    vase = lambda a, h: (0.135 + 0.030 * math.sin(6.0 * h) + 0.012 * math.sin(2 * a + 5 * h)) * (1.0 if h < 0.36 else 1.0 + 1.5 * (h - 0.36))
    hs = np.linspace(0, 0.44, 12)
    rows = [np.array([on(vase(a, h), a, z + 0.52 + h) for a in np.arange(n) * TAU / n]) for h in hs] + [np.array([on(vase(a, h) - 0.022, a, z + 0.52 + h) for a in np.arange(n) * TAU / n]) for h in hs[::-1][:-1]]
    w = [lathe([(0.21, z + 0.48), (0.21, z + 0.515), (0.19, z + 0.52)], 26), M.strut((0, 0, z + 0.05), (0, 0, z + 0.49), 0.040, sides=7), lathe([(0.27, z + 0.05), (0.28, z + 0.07), (0.27, z + 0.11), (0.05, z + 0.12)], 26), outward(M.skin(rows)), *(ball(on(0.275, a, z + 0.115), (0.018,) * 3, 0) for a in np.arange(5) * TAU / 5), *(M.strut(on(0.05, a, z + 0.13), on(0.26, a, z + 0.115), 0.016, sides=3) for a in np.arange(5) * TAU / 5)]
    def carrier(k): return M.join(walker("cap" if k % 2 else None, 1.15, 0.05), pot(k) * 0.95 + np.array([0, 0.03, 0.30]))
    return still(*s), [spun(M.join(*w), 70), troop(carrier, 11, 0.78, z, 1.0, 11), troop(pot, 7, 0.60, 0.46, 0.75, -13, lean(8, 6), hop=0.05)]


def sewingmachine():
    """The hem goes all the way round, and so, by now, does the machine."""
    z = -0.30
    s = [box((-0.40, -0.13, z), (0.40, 0.13, z + 0.07)), box((-0.37, -0.115, z + 0.07), (0.37, 0.115, z + 0.085))]
    s += [M.tube([(0.27, 0, z + 0.07), (0.27, 0, z + 0.30), (0.20, 0, z + 0.44), (0.02, 0, z + 0.46), (-0.20, 0, z + 0.44), (-0.28, 0, z + 0.36)], 0.120, 0.130, sides=9, taper=lambda t: 1.15 - 0.30 * t), M.tube([(-0.28, 0, z + 0.44), (-0.28, 0, z + 0.22)], 0.105, 0.100, sides=8), M.strut((-0.28, 0, z + 0.24), (-0.28, 0, z + 0.10), 0.014, sides=4), M.strut((-0.25, 0, z + 0.24), (-0.25, 0, z + 0.11), 0.018, sides=4), box((-0.31, -0.03, z + 0.098), (-0.20, 0.03, z + 0.108))]
    s += [lathe([(0.030, 0), (0.030, 0.012), (0.020, 0.014), (0.020, 0.085), (0.030, 0.087), (0.030, 0.10)], 10) + np.array([0.12, 0, z + 0.51]), M.tube([(0.12, 0.02, z + 0.57), (-0.05, 0.05, z + 0.54), (-0.22, 0.055, z + 0.47), (-0.27, 0.06, z + 0.30), (-0.28, 0.01, z + 0.13)], 0.006, sides=3)] + [ball((x, 0.068, z + 0.45), (0.022, 0.008, 0.012), 0) for x in (-0.10, 0.0, 0.10)] + [M.place(ring(0.028, 0.008, 0, 12), lean(90, 0), (0.27, 0.070, z + 0.24))]
    f = -0.74
    s += [q for e in (-1, 1) for q in (M.tube([(e * 0.34, -0.15, f), (e * 0.30, -0.02, f + 0.16), (e * 0.36, 0.0, f + 0.30), (e * 0.34, 0.0, z - 0.02)], 0.022, sides=5), M.tube([(e * 0.34, 0.15, f), (e * 0.30, 0.02, f + 0.16)], 0.022, sides=5), M.place(ring(0.055, 0.012, 0, 12), UP, (e * 0.33, 0.0, f + 0.30)))] + [box((-0.46, -0.20, z - 0.03), (0.46, 0.20, z)), M.strut((-0.31, 0, f + 0.16), (0.31, 0, f + 0.16), 0.016, sides=4), box((-0.13, -0.09, f + 0.09), (0.13, 0.09, f + 0.105)), *(M.strut((x, -0.09, f + 0.107), (x, 0.09, f + 0.107), 0.010, sides=3) for x in (-0.09, -0.03, 0.03, 0.09))]
    wheel = M.place(M.join(ring(0.13, 0.026, 0, 24), lathe([(0.030, -0.02), (0.030, 0.03)], 9), *(M.strut((0, 0, 0), on(0.13, a), 0.014, sides=4) for a in np.arange(5) * TAU / 5)), UP)
    s += [wheel + np.array([0.365, 0, z + 0.36]), M.strut((0.28, 0, z + 0.36), (0.38, 0, z + 0.36), 0.030, sides=6)]
    m = 72
    b = np.arange(m) * TAU / m
    fold = np.array([(0.80 * math.cos(q), 0.80 * math.sin(q), -0.05 + 0.035 * math.sin(9 * q)) for q in b])
    cloth = M.tube(fold, 0.010, 0.17, up=(0, 0, 1), closed=True, sides=4)
    hem = [M.tube(np.array([(0.812 * math.cos(q), 0.812 * math.sin(q), -0.05 + h + 0.035 * math.sin(9 * q)) for q in b]), 0.010, up=(0, 0, 1), closed=True, sides=3) for h in (-0.065, 0.065)]
    spots = [ball((0.806 * math.cos(q), 0.806 * math.sin(q), -0.05 + 0.035 * math.sin(9 * q)), (0.030,) * 3, 0) for q in b[::4]]
    s += [M.tube([(-0.28, 0.04, z + 0.095), (-0.34, 0.24, z + 0.10), (-0.42, 0.46, z + 0.17), (-0.50, 0.62, z + 0.24)], 0.16, 0.010, sides=4, up=(0, 0, 1)), ring(0.60, 0.014, f, 40)]
    reel = lambda k: M.join(M.place(lathe([(0.050, -0.06), (0.050, -0.045), (0.034, -0.040), (0.034, 0.040), (0.050, 0.045), (0.050, 0.06)], 12), UP, (0, 0, 0.05)), M.tube([(0, 0.0, 0.085), (0.02, -0.10, 0.03), (-0.02, -0.18, 0.004), (0.02, -0.25, 0.004)], 0.006, sides=3))
    mouse = M.join(body([(-0.07, 0.022, 0.024, 0.028), (-0.02, 0.036, 0.036, 0.036), (0.05, 0.022, 0.022, 0.034), (0.085, 0.006, 0.006, 0.028)], 7), *(ball((e * 0.022, 0.035, 0.070), (0.018, 0.007, 0.018), 0) for e in (-1, 1)), M.tube([(0, -0.07, 0.02), (0.03, -0.13, 0.03), (0, -0.19, 0.02)], 0.007, sides=3), M.strut((0.03, -0.02, 0.055), (0.03, 0.15, 0.085), 0.007, sides=3))
    return still(*s), [spun(M.join(cloth, *hem, *spots), 10), troop(lambda k: mouse if k % 2 else reel(k), 10, 0.60, f, 1.15, -12)]


def puppetshow():
    """That's the way to do it, apparently."""
    z = -0.58
    s = [box((-0.24, -0.17, z), (0.24, 0.17, z + 0.52))] + [box((x - 0.022, 0.17, z), (x + 0.022, 0.182, z + 0.50)) for x in np.linspace(-0.20, 0.20, 5)] + [box((e * 0.24 - (0 if e > 0 else 0.012), y - 0.025, z), (e * 0.24 + (0.012 if e > 0 else 0), y + 0.025, z + 0.50)) for e in (-1, 1) for y in (-0.11, 0.0, 0.11)]
    p = z + 0.52
    s += [box((-0.29, 0.12, p), (0.29, 0.25, p + 0.025)), *(box((e * 0.225 - 0.035, -0.17, p), (e * 0.225 + 0.035, 0.17, p + 0.42)) for e in (-1, 1)), box((-0.26, -0.17, p + 0.36), (0.26, 0.17, p + 0.42)), box((-0.24, -0.17, p), (0.24, -0.15, p + 0.36)), gable(0.26, 0.19, p + 0.42, p + 0.62)]
    s += [outward(M.slab(np.array([(x - 0.043, p + 0.40), (x + 0.043, p + 0.40), (x + 0.040, p + 0.33), (x, p + 0.295), (x - 0.040, p + 0.33)]), 0.014)) + np.array([0, 0.185, 0]) for x in np.linspace(-0.20, 0.20, 5)] + [M.tube([(e * 0.18, 0.15, p + 0.36), (e * 0.15, 0.17, p + 0.22), (e * 0.19, 0.16, p + 0.10), (e * 0.17, 0.17, p + 0.03)], 0.060, 0.030, sides=6) for e in (-1, 1)]
    s += [M.strut((0, 0, p + 0.60), (0, 0, p + 0.78), 0.012, sides=4), outward(M.slab(np.array([(0, p + 0.78), (0.13, p + 0.735), (0, p + 0.69)]), 0.010))]
    punch = M.join(lathe([(0.050, 0), (0.040, 0.08), (0.022, 0.12)], 9), ball((0, 0.01, 0.155), (0.038, 0.038, 0.042), 1), cone((0, 0.040, 0.155), (0, 0.090, 0.140), 0.012, 5), M.tube([(0, 0.0, 0.18), (0, -0.02, 0.25), (0, -0.07, 0.27)], 0.040, sides=6, taper=lambda t: 1.1 - 0.9 * t), M.strut((0.035, 0.01, 0.09), (0.10, 0.03, 0.13), 0.018, sides=4), M.strut((0.10, 0.03, 0.06), (0.10, 0.03, 0.28), 0.018, sides=5))
    croc = M.join(body([(-0.06, 0.024, 0.026, 0), (0.0, 0.034, 0.034, 0.01), (0.05, 0.026, 0.026, 0.02)], 7), M.place(outward(M.skin([np.array([(-w, y, -0.012), (w, y, -0.012), (w, y, 0.012), (-w, y, 0.012)]) for y, w in ((0.03, 0.028), (0.17, 0.016))])), lean(20, 0), (0, 0, 0.02)), M.place(outward(M.skin([np.array([(-w, y, -0.010), (w, y, -0.010), (w, y, 0.010), (-w, y, 0.010)]) for y, w in ((0.03, 0.028), (0.16, 0.016))])), lean(-14, 0)), *(cone((e * 0.018, y, 0.02 + 0.30 * y), (e * 0.018, y, -0.012 + 0.25 * y), 0.007, 3) for e in (-1, 1) for y in (0.08, 0.11, 0.14)), *(ball((e * 0.018, 0.045, 0.050), (0.013,) * 3, 0) for e in (-1, 1)))
    s += [yaw(punch, 0.9, (0.07, 0.17, p + 0.02)), yaw(croc, -1.2, (-0.12, 0.17, p + 0.12)), M.strut((-0.12, 0.17, p), (-0.12, 0.17, p + 0.10), 0.045, sides=6), *(M.tube([(-0.02 + 0.055 * k, 0.24, p + 0.035 - 0.022 * abs(k - 1)), (0.02 + 0.055 * k, 0.255, p + 0.035 - 0.022 * abs(k - 1))], 0.024, sides=5) for k in range(4))]
    child = lambda k: M.join(*person(0.02, 0.0, "cap" if k % 3 == 0 else None), *(M.tube([(e * 0.02, 0, 0.02), (e * 0.028, 0.06, 0.018), (e * 0.028, 0.10, 0.006)], 0.022, sides=4) for e in (-1, 1)), *([M.tube([(-0.034, 0.02, 0.11), (-0.06, 0.02, 0.18), (-0.05, 0.0, 0.24)], 0.014, sides=3)] if k % 2 else []))
    s += [yaw(child(i * 3 + j) * 0.95, math.pi + 0.25 * x) + np.array([0.15 * x, 0.36 + 0.13 * i, z]) for i in range(2) for j, x in enumerate((-1.5, -0.5, 0.5, 1.5))]
    dog = M.join(body([(-0.09, 0.022, 0.026, 0.075), (-0.02, 0.034, 0.034, 0.075), (0.05, 0.030, 0.034, 0.082)], 8), body([(0.05, 0.020, 0.022, 0.110), (0.085, 0.026, 0.026, 0.122), (0.125, 0.012, 0.012, 0.108)], 7), *ears(0.075, 0.140, 0.018, 0.032, 0.012), *legs(((0.040, -0.065), 0.020), 0.065, 0.004, 0.016, 0.04), M.tube([(0, -0.09, 0.085), (0, -0.12, 0.13), (0.01, -0.11, 0.17)], 0.012, sides=4), *(M.tube([(0.02 * math.sin(k), 0.125 - 0.0 * k, 0.10), (0.0, 0.14 + 0.02 * k, 0.07)], 0.014, sides=4) for k in range(2)))
    balloon = M.join(walker("cap", 1.0, 0.05), M.strut((0.03, 0.04, 0.17), (0.05, 0.0, 0.42), 0.005, sides=3), ball((0.05, 0, 0.485), (0.055, 0.055, 0.066), 1))
    s += [ring(0.64, 0.014, z, 44), ring(0.97, 0.014, z, 60)]
    return still(*s), [troop(lambda k: balloon if k % 3 == 0 else dog if k % 3 == 1 else walker(None, 1.25, 0.05), 12, 0.80, z, 1.1, 11)]


def volcano():
    """It is perfectly safe, says the man selling the hats."""
    z = -0.52
    n = 28
    a = np.arange(n) * TAU / n
    prof = ((0.62, 0.0), (0.52, 0.05), (0.38, 0.18), (0.26, 0.36), (0.185, 0.54), (0.160, 0.62), (0.125, 0.62), (0.100, 0.52), (0.02, 0.50))
    rows = [np.column_stack([r * (1 + 0.055 * (0.62 - h) * np.sin(9 * a) + 0.03 * np.sin(4 * a + 2)) * np.cos(a), r * (1 + 0.055 * (0.62 - h) * np.sin(9 * a) + 0.03 * np.sin(4 * a + 2)) * np.sin(a), 0 * a + z + h]) for r, h in prof]
    s = [outward(M.skin(rows))]
    for b, w in ((0.4, 0.060), (1.9, 0.048), (3.3, 0.064), (4.7, 0.050)):
        s.append(M.tube([on(0.13, b, z + 0.62), on(0.195, b + 0.05, z + 0.56), on(0.285, b - 0.10, z + 0.37), on(0.41, b + 0.12, z + 0.185), on(0.55, b, z + 0.06), on(0.66, b + 0.05, z + 0.01)], w, 0.040, sides=6, taper=lambda t: 0.9 + 0.7 * t))
    rng = np.random.default_rng(79)
    s += [M.tube([(0, 0, z + 0.52), (0.01, 0, z + 0.74), (-0.01, 0, z + 0.90)], 0.095, sides=8, taper=lambda t: 1.0 + 0.5 * t)] + [ball(on(q, b, z + h), (r, r, 0.82 * r), 1) for q, b, h, r in ((0.0, 0, 1.06, 0.15), (0.13, 0.3, 1.00, 0.115), (0.14, 1.7, 1.04, 0.12), (0.13, 3.0, 0.98, 0.11), (0.14, 4.3, 1.05, 0.125), (0.13, 5.4, 1.01, 0.11), (0.05, 2.0, 1.19, 0.11))]
    for i in range(11):
        b, r, h = i * 2.39996, rng.uniform(0.20, 0.44), rng.uniform(0.66, 1.0)
        p = on(r, b, z + h); s += [stone(p, (0.030, 0.030, 0.030), 9, rng), cone(p * np.array([0.92, 0.92, 1]) - np.array([0, 0, 0.012]), p * np.array([0.62, 0.62, 1]) - np.array([0, 0, 0.09]), 0.014, 4)]
    s += [M.join(M.tube([(0, 0, 0), (0.02, 0, 0.10), (0.05, 0, 0.19)], 0.020, sides=5), *(blade((0.05, 0, 0.19), (0.05 + 0.11 * math.cos(c), 0.11 * math.sin(c), 0.165), 0.024, (0, 0, 0.035), (-math.sin(c), math.cos(c), 0), 0.007, 5) for c in np.arange(6) * TAU / 6)) + on(0.60, b, z) for b in (1.2, 2.5, 5.4)]
    s += [ring(0.70, 0.014, z, 52), *ripples(z - 0.03, (0.97, 24))]
    def tourist(k):
        q = [walker("cap" if k % 2 else None, 1.2, 0.05)]
        if k % 3 == 0: q += [box((-0.028, 0.070, 0.265), (0.028, 0.100, 0.300)), M.place(lathe([(0.014, 0), (0.016, 0.022)], 8), lean(-90, 0), (0, 0.098, 0.283))]
        if k % 3 == 1: q += [M.strut((0.05, 0.05, 0.16), (0.05, 0.03, 0.38), 0.008, sides=3), lathe([(0.115, 0.36), (0.075, 0.405), (0.006, 0.43)], 8) + np.array([0.05, 0.03, 0])]
        if k % 3 == 2: q += [box((0.035, -0.06, 0.02), (0.065, 0.04, 0.095)), M.tube([(0.05, -0.04, 0.095), (0.05, -0.01, 0.12), (0.05, 0.02, 0.095)], 0.007, sides=3)]
        return M.join(*q)
    return still(*s), [troop(tourist, 14, 0.82, z, 1.0, 11)]


WORKING_INVENTIONS = {name: within(make) for name, make in {
    "Flytrap": flytrap, "Dandelionclock": dandelionclock, "Divingbell": divingbell, "Beaverlodge": beaverlodge, "Batroost": batroost, "Chrysalis": chrysalis, "Bonsai": bonsai,
    "Anvil": anvil, "Potterswheel": potterswheel, "Sewingmachine": sewingmachine, "Puppetshow": puppetshow, "Volcano": volcano}.items()}
