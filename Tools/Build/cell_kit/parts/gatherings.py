"""NUCLEI OF WHAT PEOPLE PUT UP, LIGHT OR RIDE: pagodas, paper lamps, drums, barrels, baskets, marquees, palms, snowmen, camels, horses,
pumpkins, crowns, lighthouses, campfires, pianos and penny-farthings. Drawn for the landscapes, which are nearly all a place with somebody
busy in it. Drawn like those in belongings.py: out is up on all of them, and y is forward."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .creatures import body
from .household import ball, stood
from .places import lathe, ring
from .toybox import box
from .wild import blade
from .working import outward, spin

TAU = 2 * math.pi
UPRIGHT = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])           # a ring drawn flat, stood up along y


def cone(a, b, r, sides=5, shoulder=None):
    return outward(M.spike(a, b, r, sides, shoulder=shoulder))


def pyramid(half, z0, z1, top=0.0):
    """A square roof, its eaves half wide."""
    sq = lambda h, z: np.array([(-h, -h, z), (h, -h, z), (h, h, z), (-h, h, z)])
    return outward(M.skin([sq(half, z0), sq(half, z0 + 0.008), sq(max(top, 0.002), z1)]))


def wheel(r, at, w=0.016, n=20, spokes=8):
    """A spoked wheel standing along y."""
    at = np.asarray(at, float)
    return [M.place(ring(r, w, 0, n, w), UPRIGHT, at)] + [M.strut(at, at + r * np.array([0, math.cos(a), math.sin(a)]), 0.6 * w, sides=3) for a in np.arange(spokes) * TAU / spokes]


def fiveroofs():
    """Pagodas of five roofs, each a little smaller than the one under it."""
    s = [box((-0.13, -0.13, 0), (0.13, 0.13, 0.02))]
    for k in range(5):
        w, z = 0.088 - 0.013 * k, 0.02 + 0.075 * k
        s += [box((-w, -w, z), (w, w, z + 0.05)), pyramid(w * 1.72, z + 0.045, z + 0.085, w * 0.7)]
        for a in (1, 3, 5, 7):
            c, q = math.cos(a * TAU / 8), math.sin(a * TAU / 8)
            r = w * 1.72 * 1.41
            s.append(cone((c * r * 0.86, q * r * 0.86, z + 0.052), (c * r * 1.13, q * r * 1.13, z + 0.078), 0.012, 4))
    s += [cone((0, 0, 0.39), (0, 0, 0.50), 0.014, 5), ring(0.022, 0.008, 0.43, 8), ring(0.016, 0.007, 0.455, 8)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 13, 1201, foot=0.50, tall=0.46, size=(0.95, 1.15))


def paperlamps():
    """Paper lamps on their poles, round ones and long ones."""
    def lamp(wide, long):
        z = 0.30
        prof = [(0.030, z - long), (wide * 0.72, z - long * 0.72), (wide, z), (wide * 0.72, z + long * 0.72), (0.030, z + long)]
        s = [lathe([(0.012, 0.0), (0.012, z - long)], 6), lathe([(0.05, 0.0), (0.045, 0.014)], 8), lathe(prof, 12)]
        for k in (-0.75, -0.4, 0.0, 0.4, 0.75):
            s.append(ring(wide * math.sqrt(max(1 - k * k, 0)) * 1.0 + 0.006, 0.008, z + long * k, 14))
        s += [lathe([(0.036, z + long - 0.004), (0.036, z + long + 0.016)], 8), M.tube([(0, 0, z + long + 0.01), (0.016, 0, z + long + 0.035), (0, 0, z + long + 0.055), (-0.014, 0, z + long + 0.040)], 0.008, sides=3)]
        s += [M.strut((0.02 * math.cos(a), 0.02 * math.sin(a), z - long), (0.028 * math.cos(a), 0.028 * math.sin(a), z - long - 0.055), 0.007, sides=3) for a in np.arange(5) * TAU / 5]
        return M.join(*s)
    kinds = (lamp(0.105, 0.092), lamp(0.074, 0.120), lamp(0.090, 0.070))
    return stood(lambda i, rng: kinds[i % 3], 17, 1203, foot=0.50, tall=0.44, size=(0.9, 1.12))


def drums():
    """Drums, tall ones and flat ones, their sticks lying ready."""
    def drum(r, h, belly):
        s = [lathe([(r, 0.02), (r * belly, 0.02 + h / 2), (r, 0.02 + h)], 14), ring(r + 0.006, 0.018, 0.028, 16, 0.024), ring(r + 0.006, 0.018, 0.012 + h, 16, 0.024)]
        n = 8
        for k in range(n):
            a, b = k * TAU / n, (k + 0.5) * TAU / n
            q = r * max(belly, 1.0) + 0.006
            for c in (a, a + TAU / n):
                s.append(M.strut((q * math.cos(b), q * math.sin(b), 0.035), (q * math.cos(c), q * math.sin(c), 0.005 + h), 0.008, sides=3))
        for e in (-1, 1):
            p, d = np.array([e * 0.03, -r * 0.55, 0.036 + h]), np.array([e * 0.022, r * 1.5, 0.034])
            s += [M.strut(p, p + d, 0.010, sides=4), ball(p + d, (0.015,) * 3, 0)]
        return M.join(*s)
    kinds = (drum(0.115, 0.17, 1.0), drum(0.082, 0.26, 1.22), drum(0.14, 0.09, 1.0))
    return stood(lambda i, rng: kinds[i % 3], 17, 1205, foot=0.56, tall=0.30, size=(0.95, 1.15))


def barrels():
    """Barrels on their ends, and one or two that got away."""
    r = [(0.088, 0.0), (0.110, 0.07), (0.118, 0.14), (0.110, 0.21), (0.088, 0.28)]
    s = [lathe(r, 14)] + [ring(q + 0.004, 0.012, z, 16, 0.020) for q, z in ((0.094, 0.018), (0.112, 0.085), (0.112, 0.195), (0.094, 0.262))]
    s += [ring(0.080, 0.012, 0.282, 14, 0.014)] + [M.strut((q, -math.sqrt(0.0056 - q * q), 0.281), (q, math.sqrt(0.0056 - q * q), 0.281), 0.005, sides=3) for q in (-0.045, -0.015, 0.015, 0.045)]
    s += [M.strut((0, 0.112, 0.06), (0, 0.150, 0.06), 0.016, sides=5), M.strut((0, 0.136, 0.06), (0, 0.136, 0.088), 0.010, sides=4), ball((0, 0.118, 0.14), (0.014,) * 3, 0)]
    up = M.join(*s)
    over = M.place(up, np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0, -0.14, 0.122))
    return stood(lambda i, rng: over if i % 4 == 1 else up, 17, 1207, foot=0.55, tall=0.32, size=(0.95, 1.12))


def baskets():
    """Baskets with their handles up, and something in every one."""
    def basket(full):
        s = [lathe([(0.076, 0.0), (0.082, 0.01), (0.112, 0.105), (0.100, 0.105), (0.070, 0.02)], 14)]
        n = 11
        s += [M.strut((0.084 * math.cos(a), 0.084 * math.sin(a), 0.006), (0.117 * math.cos(a), 0.117 * math.sin(a), 0.108), 0.010, sides=3) for a in np.arange(n) * TAU / n]
        s += [ring(0.090 + 0.29 * z, 0.010, z, 12) for z in (0.035, 0.07)] + [ring(0.116, 0.020, 0.108, 14)]
        t = np.linspace(0, math.pi, 9)
        for d in (-0.010, 0.010):
            s.append(M.tube(np.column_stack([0.116 * np.cos(t), d * np.cos(4 * t), 0.105 + 0.175 * np.sin(t)]), 0.012, sides=4))
        if full == 0:
            s += [ball((0.058 * math.cos(a), 0.058 * math.sin(a), 0.112), (0.034,) * 3, 1) for a in np.arange(4) * TAU / 4] + [ball((0, 0, 0.140), (0.036,) * 3, 1)]
        elif full == 1:
            s += [M.tube([(0.04 * math.cos(a), 0.04 * math.sin(a), 0.06), (0.062 * math.cos(a), 0.062 * math.sin(a), 0.15), (0.095 * math.cos(a), 0.095 * math.sin(a), 0.205)], 0.030, sides=5, taper=lambda u: 1.0 - 0.45 * u) for a in np.arange(5) * TAU / 5 + 0.3]
        else:
            s += [ball((0.050 * math.cos(a), 0.050 * math.sin(a), 0.112), (0.030, 0.030, 0.040), 1) for a in np.arange(4) * TAU / 4] + [ball((0, 0, 0.128), (0.030, 0.030, 0.040), 1)]
        return M.join(*s)
    kinds = [basket(k) for k in range(3)]
    return stood(lambda i, rng: kinds[i % 3], 15, 1209, foot=0.58, tall=0.29, size=(1.0, 1.15))


def marquees():
    """Tents at a show, one centre pole or two, a pennant on each."""
    def tent(sides, r):
        a = np.arange(sides) * TAU / sides
        s = [lathe([(r, 0.0), (r, 0.115)], sides), lathe([(r * 1.10, 0.112), (r * 1.10, 0.122), (r * 0.48, 0.185), (0.010, 0.330)], sides)]
        for q in a:
            c, d = math.cos(q), math.sin(q)
            s += [M.strut((r * 1.02 * c, r * 1.02 * d, 0.0), (r * 1.02 * c, r * 1.02 * d, 0.115), 0.012, sides=3), M.strut((r * 1.08 * c, r * 1.08 * d, 0.117), (r * 1.55 * c, r * 1.55 * d, 0.0), 0.006, sides=3), M.strut((r * 1.10 * c, r * 1.10 * d, 0.124), (r * 0.48 * c, r * 0.48 * d, 0.188), 0.010, sides=3)]
            m = q + math.pi / sides
            s.append(cone((r * 1.04 * math.cos(m), r * 1.04 * math.sin(m), 0.116), (r * 1.06 * math.cos(m), r * 1.06 * math.sin(m), 0.078), 0.022, 3))
        s += [M.strut((0, 0, 0.32), (0, 0, 0.43), 0.009, sides=4), outward(M.slab(np.array([(0.0, 0.0), (0.0, 0.05), (0.095, 0.025)]), 0.008)[..., [0, 1, 2]] + np.array([0, 0, 0.375]))]
        return M.join(*s)
    kinds = (tent(10, 0.135), tent(8, 0.115))
    return stood(lambda i, rng: kinds[i % 2], 14, 1211, foot=0.52, tall=0.41, size=(0.98, 1.15))


def palms():
    """Palm trees, a few coconuts to each."""
    def palm(lean, seed):
        rng = np.random.default_rng(seed)
        way = np.array([math.cos(seed), math.sin(seed), 0.0])
        trunk = [way * lean * t * t + np.array([0, 0, 0.34 * t]) for t in np.linspace(0, 1, 6)]
        s = [M.tube(trunk, 0.034, sides=6, taper=lambda u: 1.25 - 0.5 * u), lathe([(0.06, 0.0), (0.03, 0.03)], 7)]
        for k in range(1, 6):
            t = k / 6.0
            s.append(ring(0.021 * (1.25 - 0.5 * t) + 0.003, 0.007, 0.34 * t, 8, c=tuple((way * lean * t * t)[:2])))
        top = trunk[-1]
        for k in range(8):
            a = k * TAU / 8 + rng.uniform(-0.2, 0.2)
            d = np.array([math.cos(a), math.sin(a), 0.0])
            s.append(blade(top, top + d * 0.185 + np.array([0, 0, -0.055 + rng.uniform(-0.03, 0.03)]), 0.034, (0, 0, 0.055), np.cross(d, (0, 0, 1.0)), 0.012, 6))
        s += [ball(top + np.array([0.028 * math.cos(a), 0.028 * math.sin(a), -0.024]), (0.019,) * 3, 1) for a in (0.5, 2.6, 4.7)]
        return M.join(*s)
    kinds = (palm(0.06, 1), palm(0.11, 3), palm(0.02, 5))
    return stood(lambda i, rng: kinds[i % 3], 15, 1213, foot=0.48, tall=0.42, size=(0.95, 1.15))


def snowpeople():
    """Snowmen with somebody's hat on."""
    def one(hat):
        s = [ball((0, 0, 0.085), (0.105, 0.105, 0.092), 2), ball((0, 0, 0.215), (0.074, 0.074, 0.068), 2), ball((0, 0, 0.312), (0.052,) * 3, 1), cone((0, 0.044, 0.312), (0.006, 0.118, 0.306), 0.013, 5), ring(0.050, 0.026, 0.268, 12, 0.020)]
        s.append(M.tube([(0.03, 0.045, 0.265), (0.045, 0.078, 0.225), (0.040, 0.080, 0.180)], 0.022, 0.010, sides=4))
        for e in (-1, 1):
            s += [ball((e * 0.019, 0.045, 0.328), (0.008,) * 3, 0), M.tube([(e * 0.065, 0, 0.23), (e * 0.13, 0.015, 0.275), (e * 0.18, 0.02, 0.265)], 0.012, sides=4), M.strut((e * 0.14, 0.016, 0.274), (e * 0.165, 0.03, 0.312), 0.008, sides=3), M.strut((e * 0.14, 0.016, 0.274), (e * 0.175, -0.01, 0.30), 0.008, sides=3)]
        s += [ball((0, 0.072 + 0.003 * k, 0.185 + 0.032 * k), (0.009,) * 3, 0) for k in range(3)]
        if hat:
            s += [lathe([(0.066, 0.350), (0.066, 0.358)], 12), lathe([(0.040, 0.356), (0.043, 0.420)], 10)]
        else:
            s += [lathe([(0.054, 0.334), (0.050, 0.362), (0.022, 0.392)], 10), ball((0, 0, 0.400), (0.018,) * 3, 0)]
        return M.join(*s)
    kinds = (one(True), one(False))
    return stood(lambda i, rng: kinds[i % 2], 14, 1215, foot=0.50, tall=0.42, size=(0.98, 1.15))


def beast(trunk, neck, head, leg, foot, stride, width):
    """Four legs, a trunk and a neck: what a horse and a camel share."""
    s = [body(trunk, 9), M.tube(neck[0], neck[1], sides=6, taper=neck[2]), body(head, 7)]
    for e in (-1, 1):
        for y, k in ((leg[0], 1), (leg[1], -1)):
            f = stride * e * k
            s.append(M.tube([(e * width, y, leg[2]), (e * width, y + 0.35 * f + 0.008 * k, leg[2] * 0.52), (e * width, y + f, 0.016)], foot, sides=5, taper=lambda u: 1.25 - 0.65 * u))
            s.append(lathe([(foot * 0.52, 0.0), (foot * 0.40, 0.022)], 6) + np.array([e * width, y + f, 0]))
    return s


def camels():
    """Camels with a load on, in no hurry."""
    s = beast([(-0.150, 0.020, 0.020, 0.235), (-0.11, 0.052, 0.050, 0.235), (0.0, 0.066, 0.056, 0.235), (0.10, 0.056, 0.050, 0.235), (0.145, 0.024, 0.024, 0.235)],
              ([(0, 0.115, 0.225), (0, 0.185, 0.205), (0, 0.215, 0.265), (0, 0.222, 0.345)], 0.052, lambda u: 1.25 - 0.55 * u), [(0.205, 0.016, 0.020, 0.360), (0.240, 0.021, 0.022, 0.357), (0.285, 0.014, 0.014, 0.346), (0.300, 0.008, 0.008, 0.343)], (0.095, -0.105, 0.215), 0.030, 0.030, 0.040)
    s += [ball((0, -0.010, 0.300), (0.040, 0.066, 0.056), 1), M.tube([(0, -0.145, 0.245), (0, -0.175, 0.200), (0, -0.165, 0.140)], 0.012, sides=4), ball((0, -0.165, 0.135), (0.012, 0.012, 0.018), 0)]
    for e in (-1, 1):
        s += [cone((e * 0.012, 0.212, 0.375), (e * 0.018, 0.204, 0.396), 0.008, 4), box((e * 0.095 - 0.026, -0.065, 0.190), (e * 0.095 + 0.026, 0.045, 0.275)), M.tube([(e * 0.095, 0.0, 0.277), (e * 0.052, 0.0, 0.330), (0, 0.0, 0.360)], 0.010, sides=3)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 13, 1217, foot=0.52, tall=0.40, size=(1.0, 1.15))


def horses():
    """Horses out for a trot, tails up."""
    s = beast([(-0.150, 0.022, 0.026, 0.232), (-0.115, 0.052, 0.054, 0.232), (-0.02, 0.054, 0.052, 0.222), (0.08, 0.054, 0.056, 0.228), (0.130, 0.026, 0.034, 0.240)],
              ([(0, 0.105, 0.245), (0, 0.155, 0.295), (0, 0.180, 0.345)], 0.062, lambda u: 1.25 - 0.55 * u), [(0.158, 0.016, 0.020, 0.366), (0.190, 0.023, 0.028, 0.356), (0.240, 0.015, 0.017, 0.322), (0.262, 0.012, 0.012, 0.308)], (0.095, -0.115, 0.205), 0.028, 0.062, 0.034)
    s += [blade((0, 0.170, 0.385), (0, 0.075, 0.262), 0.030, (0, -0.022, 0.014), (0, 0.6, -0.4), 0.016, 6), M.tube([(0, -0.145, 0.245), (0, -0.190, 0.262), (0, -0.220, 0.205), (0, -0.232, 0.130)], 0.030, sides=5, taper=lambda u: 0.55 + 1.6 * u * (1 - u) + 0.1 * (1 - u))]
    s += [cone((e * 0.013, 0.166, 0.380), (e * 0.016, 0.164, 0.412), 0.009, 4) for e in (-1, 1)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 14, 1219, foot=0.52, tall=0.41, size=(1.0, 1.15))


def pumpkins():
    """Pumpkins, and what is lit inside some of them looking out."""
    def pumpkin(flat, face):
        n, m = 32, 7
        t = np.arange(n) * TAU / n
        rows = []
        for k in range(m):
            h = -math.pi / 2 + math.pi * (k + 0.5) / m
            r = 0.142 * math.cos(h) * (0.84 + 0.24 * np.abs(np.cos(4 * t)) ** 0.7)
            rows.append(np.column_stack([r * np.cos(t), r * np.sin(t), 0 * t + 0.115 * flat * (1 + math.sin(h)) - 0.02 * flat * math.sin(h) ** 6 * np.sign(math.sin(h))]))
        s = [outward(M.skin(rows)), M.tube([(0, 0, 0.205 * flat), (0.006, 0, 0.245 * flat), (0.034, 0, 0.275 * flat)], 0.028, sides=5, taper=lambda u: 1.3 - 0.4 * u)]
        a = np.linspace(0, 1, 14)
        s.append(M.tube(np.column_stack([0.02 + 0.13 * a, 0.03 * np.sin(14 * a), 0.225 * flat + 0.02 * np.cos(14 * a) - 0.10 * a ** 2]), 0.008, sides=3))
        s.append(blade((0.03, 0, 0.23 * flat), (-0.05, 0.115, 0.215 * flat), 0.048, (0, 0, 0.02), (1, 0.4, 0), 0.010, 5))
        if face:
            z = 0.115 * flat
            for e in (-1, 1):
                s.append(M.place(cone((0, 0, 0), (0, 0, 0.044), 0.030, 3), at=(e * 0.052, 0.142, z + 0.014)))
            s.append(M.tube([(0.105 * math.sin(q), 0.158 * math.cos(q * 0.62), z - 0.020 - 0.032 * math.cos(q * 1.3) + (0.016 if j % 2 else 0)) for j, q in enumerate(np.linspace(-0.95, 0.95, 8))], 0.016, sides=4))
        return M.join(*s)
    kinds = (pumpkin(1.0, True), pumpkin(0.78, False), pumpkin(1.12, False))
    return stood(lambda i, rng: kinds[i % 3], 15, 1221, foot=0.58, tall=0.29, size=(0.9, 1.15))


def crowns():
    """Crowns, every one of them somebody's."""
    def crown(points, tall):
        r = 0.105
        n = points * 4
        t = np.arange(n) * TAU / n
        top = 0.062 + tall * (np.abs(((np.arange(n) % 4) - 2) / 2.0))
        q = lambda rr, z: np.column_stack([rr * np.cos(t), rr * np.sin(t), z if np.ndim(z) else 0 * t + z])
        s = [outward(M.skin([q(r, 0.0), q(r * 1.16, top), q(r * 1.08, top), q(r * 0.94, 0.02)], closed=True)), ring(r * 1.01, 0.018, 0.012, 16, 0.020), ring(r * 1.05, 0.014, 0.046, 16, 0.012)]
        for k in range(points):
            a = k * TAU / points
            c, d = math.cos(a), math.sin(a)
            s += [ball((r * 1.13 * c, r * 1.13 * d, 0.076 + tall), (0.018,) * 3, 0), ball((r * 1.08 * math.cos(a + TAU / points / 2), r * 1.08 * math.sin(a + TAU / points / 2), 0.030), (0.013, 0.013, 0.015), 0)]
        return s
    plain, arched = crown(8, 0.085), crown(6, 0.045)
    u = np.linspace(0, math.pi, 13)
    for a in (0.0, TAU / 4):
        arched.append(M.tube(np.column_stack([0.118 * np.cos(u) * math.cos(a), 0.118 * np.cos(u) * math.sin(a), 0.075 + 0.105 * np.sin(u) ** 0.8 - 0.02 * np.exp(-((u - math.pi / 2) / 0.35) ** 2)]), 0.020, 0.012, sides=4))
    arched += [ball((0, 0, 0.185), (0.024,) * 3, 1), M.strut((0, 0, 0.20), (0, 0, 0.25), 0.010, sides=4), M.strut((-0.018, 0, 0.23), (0.018, 0, 0.23), 0.010, sides=4)]
    arched.append(lathe([(0.096, 0.03), (0.092, 0.11), (0.055, 0.155), (0.012, 0.162)], 12))
    kinds = (M.join(*plain), M.join(*arched))
    return stood(lambda i, rng: kinds[i % 2], 16, 1223, foot=0.60, tall=0.26, size=(1.0, 1.2))


def lightkeepers():
    """Lighthouses on their rocks, the keeper's house beside each."""
    rng = np.random.default_rng(1225)
    s = [lathe([(0.062, 0.0), (0.052, 0.10), (0.042, 0.22), (0.038, 0.29)], 12), ring(0.053, 0.008, 0.105, 12, 0.026), ring(0.046, 0.008, 0.190, 12, 0.026), lathe([(0.060, 0.290), (0.060, 0.300)], 12)]
    s += [ring(0.058, 0.007, 0.325, 12)] + [M.strut((0.058 * math.cos(a), 0.058 * math.sin(a), 0.298), (0.058 * math.cos(a), 0.058 * math.sin(a), 0.326), 0.006, sides=3) for a in np.arange(8) * TAU / 8]
    s += [lathe([(0.026, 0.30), (0.026, 0.355)], 8)] + [M.strut((0.034 * math.cos(a), 0.034 * math.sin(a), 0.30), (0.034 * math.cos(a), 0.034 * math.sin(a), 0.358), 0.006, sides=3) for a in np.arange(6) * TAU / 6]
    s += [lathe([(0.044, 0.355), (0.034, 0.380), (0.010, 0.400)], 10), ball((0, 0, 0.408), (0.013,) * 3, 0)]
    for a in (0.0, math.pi):
        c, d = math.cos(a), math.sin(a)
        s.append(M.tube([(0.03 * c, 0.03 * d, 0.328), (0.19 * c, 0.19 * d, 0.336)], 0.018, sides=4, taper=lambda u: 0.8 + 2.4 * u))
    s += [box((0.062, -0.035, 0), (0.150, 0.035, 0.050)), outward(M.skin([np.array([(x, -0.042, 0.050), (x, 0.042, 0.050), (x, 0.0, 0.090)]) for x in (0.058, 0.154)])), box((0.125, -0.008, 0.07), (0.140, 0.008, 0.108))]
    for k in range(9):
        a = k * TAU / 9 + rng.uniform(-0.2, 0.2)
        q = rng.uniform(0.10, 0.17)
        s.append(ball((q * math.cos(a) + 0.03, q * math.sin(a), 0.004), (0.045, 0.036, rng.uniform(0.022, 0.045)), 0))
    one = M.join(*s)
    return stood(lambda i, rng: one, 13, 1227, foot=0.52, tall=0.41, size=(0.98, 1.15))


def campfires():
    """Campfires, a pot over some of them, logs drawn up to sit on."""
    def fire(pot):
        s = [ball((0.115 * math.cos(a), 0.115 * math.sin(a), 0.012), (0.028, 0.024, 0.020), 0) for a in np.arange(11) * TAU / 11]
        for k in range(5):
            a = k * TAU / 5 + 0.3
            s.append(M.strut((0.085 * math.cos(a), 0.085 * math.sin(a), 0.010), (-0.018 * math.cos(a), -0.018 * math.sin(a), 0.082), 0.022, sides=5))
        for k in range(7):
            a, long = spin(k, 7), (0.17, 0.12, 0.15)[k % 3]
            c, d = math.cos(a), math.sin(a)
            s.append(M.tube([(0.042 * c, 0.042 * d, 0.03), (0.055 * c - 0.012 * d, 0.055 * d + 0.012 * c, 0.03 + 0.45 * long), (0.030 * c + 0.012 * d, 0.030 * d - 0.012 * c, 0.03 + 0.78 * long), (0.026 * c, 0.026 * d, 0.03 + long)], 0.040, 0.020, sides=5, taper=lambda u: 1.1 - 1.0 * u))
        s.append(cone((0, 0, 0.03), (0.01, 0, 0.235), 0.036, 6, shoulder=0.35))
        for a in (0.2, 2.4, 4.4):
            c, d = 0.185 * math.cos(a), 0.185 * math.sin(a)
            s.append(M.strut((c - 0.055 * math.sin(a), d + 0.055 * math.cos(a), 0.024), (c + 0.055 * math.sin(a), d - 0.055 * math.cos(a), 0.024), 0.044, sides=7))
        if pot:
            s += [M.strut((0.13 * math.cos(a), 0.13 * math.sin(a), 0.0), (-0.015 * math.cos(a), -0.015 * math.sin(a), 0.375), 0.011, sides=4) for a in np.arange(3) * TAU / 3 + 0.5]
            s += [M.strut((0, 0, 0.345), (0, 0, 0.29), 0.006, sides=3), lathe([(0.030, 0.215), (0.050, 0.235), (0.044, 0.275), (0.050, 0.282)], 10)]
        return M.join(*s)
    kinds = (fire(True), fire(False))
    return stood(lambda i, rng: kinds[i % 2], 14, 1229, foot=0.53, tall=0.39, size=(1.0, 1.15))


def pianos():
    """Grand pianos with their lids up, and a stool to each."""
    edge = np.array([(-0.115, -0.10), (0.115, -0.10), (0.115, 0.015), (0.085, 0.075), (0.020, 0.095), (0.0, 0.165), (-0.060, 0.195), (-0.115, 0.165)])
    flat = lambda pts, z0, z1: outward(M.skin([np.column_stack([pts, np.full(len(pts), z)]) for z in (z0, z1)]))
    s = [flat(edge, 0.115, 0.160), box((-0.112, -0.145, 0.112), (0.112, -0.095, 0.132))]
    a = 0.75
    lid = np.column_stack([-0.115 + (edge[:, 0] + 0.115) * math.cos(a), edge[:, 1], 0.166 + (edge[:, 0] + 0.115) * math.sin(a)])
    n = np.array([-math.sin(a), 0, math.cos(a)]) * 0.010
    s += [outward(M.skin([lid, lid + n])), M.strut((0.085, 0.03, 0.16), (0.045, 0.03, 0.305), 0.008, sides=3)]
    s += [box((-0.105 + 0.0162 * k, -0.140, 0.1325), (-0.0925 + 0.0162 * k, -0.100, 0.1385)) for k in range(13)]
    s += [M.strut((x, y, 0.118), (x, y, 0.0), 0.026, sides=6, pinch=0.7) for x, y in ((-0.09, -0.085), (0.09, -0.085), (-0.06, 0.150))]
    s += [box((-0.052, -0.088, 0.165), (0.052, -0.080, 0.222)), box((-0.055, -0.232, 0.064), (0.055, -0.182, 0.078))] + [M.strut((x, y, 0.066), (x, y, 0.0), 0.012, sides=4) for x in (-0.046, 0.046) for y in (-0.222, -0.192)]
    one = M.join(*s) * np.array([1.08, 1.08, 1.12])
    return stood(lambda i, rng: one, 13, 1231, foot=0.55, tall=0.36, size=(1.0, 1.15))


def pennyfarthings():
    """Penny-farthings, one wheel enormous and one not."""
    s = wheel(0.150, (0, 0.045, 0.158), 0.014, 26, 14) + wheel(0.050, (0, -0.165, 0.058), 0.012, 12, 6)
    s += [M.tube([(0, 0.045, 0.335), (0, -0.045, 0.320), (0, -0.125, 0.235), (0, -0.165, 0.125), (0, -0.165, 0.058)], 0.018, sides=5)]
    s += [M.strut((e * 0.022, 0.045, 0.158), (e * 0.022, 0.045, 0.335), 0.012, sides=4) for e in (-1, 1)] + [M.strut((-0.022, 0.045, 0.335), (0.022, 0.045, 0.335), 0.014, sides=4)]
    s += [M.tube([(-0.100, 0.020, 0.315), (-0.085, 0.045, 0.345), (0, 0.055, 0.352), (0.085, 0.045, 0.345), (0.100, 0.020, 0.315)], 0.013, sides=4)] + [ball((e * 0.10, 0.018, 0.312), (0.012, 0.020, 0.012), 0) for e in (-1, 1)]
    s += [ball((0, -0.030, 0.345), (0.030, 0.048, 0.013), 1), ball((0, 0.045, 0.158), (0.026, 0.016, 0.016), 0), M.strut((0.0, 0.045, 0.158), (0.045, 0.045, 0.105), 0.009, sides=3), M.strut((0.0, 0.045, 0.158), (-0.045, 0.045, 0.211), 0.009, sides=3), box((0.036, 0.030, 0.099), (0.066, 0.060, 0.107)), box((-0.066, 0.030, 0.209), (-0.036, 0.060, 0.217))]
    one = M.join(*s)
    return stood(lambda i, rng: one, 13, 1233, foot=0.54, tall=0.37, size=(1.0, 1.15))


GATHERINGS = {"Fiveroofs": fiveroofs, "Paperlamps": paperlamps, "Drums": drums, "Barrels": barrels, "Baskets": baskets, "Marquees": marquees, "Palms": palms, "Snowpeople": snowpeople, "Camels": camels,
              "Horses": horses, "Pumpkins": pumpkins, "Crowns": crowns, "Lightkeepers": lightkeepers, "Campfires": campfires, "Pianos": pianos, "Pennyfarthings": pennyfarthings}
