"""TWELVE MORE NUCLEI made as those in marvels.py are: a rubber duck, a gorilla up a tower, a burger, a digger, a night bus, a drum kit, an anglerfish, a fire hydrant,
an armchair, a pram, a roller skate and a skull."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import seated
from .oddities import AHEAD, ROUND, wheel
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, person, still, troop, within
from .spectacles import perched
from .sundries import flat
from .toybox import box
from .working import outward

TAU = 2 * math.pi


def profile(points, thick, x=0.0):
    """A flat piece of any outline, seen from the side: points are (y, z), and it stands at x."""
    return yaw(flat(points, thick), math.pi / 2, (x, 0, 0))


def bar(a, b, y, z, w, h):
    """A plain beam from x = a to x = b."""
    return box((a, y - w / 2, z - h / 2), (b, y + w / 2, z + h / 2))


def rubberduck():
    """It has been round the world twice and it still floats the wrong way up in a small bath."""
    z = -0.52
    s = [body([(-0.66, 0.030, 0.030, z + 0.60), (-0.56, 0.130, 0.090, z + 0.50), (-0.42, 0.290, 0.180, z + 0.35), (-0.20, 0.410, 0.270, z + 0.28), (0.06, 0.440, 0.290, z + 0.28), (0.28, 0.370, 0.270, z + 0.30), (0.44, 0.200, 0.170, z + 0.33), (0.50, 0.060, 0.060, z + 0.34)], 24)]
    s += [ball((0, 0.20, z + 0.76), (0.255, 0.265, 0.250), 3), M.tube([(0, 0.11, z + 0.42), (0, 0.17, z + 0.66)], 0.50, sides=18)]
    s += [M.tube([(0, 0.40, z + 0.735), (0, 0.55, z + 0.755), (0, 0.67, z + 0.815)], 0.300, 0.090, sides=12, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.45 * t), M.tube([(0, 0.40, z + 0.670), (0, 0.53, z + 0.655), (0, 0.61, z + 0.665)], 0.250, 0.065, sides=12, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.45 * t)]
    s += [ball((e * 0.135, 0.400, z + 0.850), (0.046, 0.036, 0.066), 1) for e in (-1, 1)]
    for e in (-1, 1):                                                  # a wing, in three feathers
        s += [M.tube([(e * 0.385, 0.16, z + 0.36), (e * 0.470, -0.06, z + 0.37 + 0.035 * j), (e * 0.440, -0.26 - 0.05 * j, z + 0.40 + 0.075 * j)], 0.075, 0.190, sides=8, up=(0, 0, 1.0), taper=lambda t: 0.55 + 1.1 * t * (1.25 - t)) for j in range(3)]
    s += [ring(r, 0.012, z + 0.10, 60) for r in (0.62, 0.80, 0.98)]
    little = M.join(body([(-0.100, 0.010, 0.010, 0.085), (-0.055, 0.055, 0.040, 0.050), (0.0, 0.070, 0.050, 0.042), (0.060, 0.045, 0.036, 0.048), (0.080, 0.012, 0.012, 0.050)], 9), ball((0, 0.036, 0.120), (0.044, 0.046, 0.042), 1), cone((0, 0.070, 0.118), (0, 0.118, 0.122), 0.022, 5), *(ball((e * 0.026, 0.068, 0.136), (0.008,) * 3, 0) for e in (-1, 1)))
    bubble = ball((0, 0, 0), (0.030,) * 3, 1)
    return still(*s), [troop(lambda k: little * (1.2 if k % 5 else 1.7), 15, 0.89, z + 0.10, 1.0, 9), troop(lambda k: bubble * (0.7 + 0.35 * (k % 3)), 19, 0.72, z + 0.42, 1.0, -7, hop=0.16)]


def gorillatower():
    """He went up to see the sunrise and then there was all this fuss."""
    z = -0.96; s = []
    for a, h0, h1 in ((0.300, 0.0, 0.30), (0.235, 0.30, 0.72), (0.175, 0.72, 1.06), (0.105, 1.06, 1.20)):
        s += [box((-a, -a, z + h0), (a, a, z + h1)), box((-a - 0.018, -a - 0.018, z + h1 - 0.022), (a + 0.018, a + 0.018, z + h1))]
        s += [box((x - 0.012, -a - 0.014, z + h0), (x + 0.012, a + 0.014, z + h1 - 0.02)) for x in np.linspace(-a * 0.72, a * 0.72, 4)] + [box((-a - 0.014, y - 0.012, z + h0), (a + 0.014, y + 0.012, z + h1 - 0.02)) for y in np.linspace(-a * 0.72, a * 0.72, 4)]
    top = z + 1.20
    s += [lathe([(0.085, top), (0.070, top + 0.09), (0.030, top + 0.15), (0.014, top + 0.17), (0.006, top + 0.52)], 9)]
    o = np.array([0, 0.0, top - 0.10])                                 # he hangs on one side, one arm round the mast
    p = lambda *q: np.array(q) + o
    s += [M.tube([p(0.0, 0.215, -0.16), p(0.0, 0.225, 0.00), p(0.0, 0.215, 0.17), p(0, 0.200, 0.27)], 0.290, 0.210, sides=12, taper=lambda t: float(np.interp(t, (0, 0.35, 0.75, 1), (0.80, 0.95, 1.25, 0.80))))]
    s += [ball(p(0, 0.225, 0.385), (0.092, 0.100, 0.108), 2), ball(p(0, 0.215, 0.470), (0.058, 0.074, 0.050), 1), ball(p(0, 0.305, 0.355), (0.062, 0.050, 0.044), 1), M.strut(p(-0.066, 0.305, 0.420), p(0.066, 0.305, 0.420), 0.034, 0.030, sides=5), *(ball(p(e * 0.032, 0.322, 0.400), (0.012,) * 3, 0) for e in (-1, 1)), *(ball(p(e * 0.092, 0.215, 0.390), (0.018, 0.022, 0.028), 0) for e in (-1, 1))]
    s += [M.tube([p(-0.170, 0.205, 0.200), p(-0.200, 0.080, 0.300), p(-0.080, -0.020, 0.335), p(0.030, -0.050, 0.330)], 0.092, sides=8, taper=lambda t: 1.15 - 0.40 * t), ball(p(0.035, -0.040, 0.330), (0.050, 0.040, 0.044), 1)]
    s += [M.tube([p(0.170, 0.215, 0.200), p(0.330, 0.235, 0.290), p(0.390, 0.260, 0.480), p(0.375, 0.270, 0.580)], 0.092, sides=8, taper=lambda t: 1.15 - 0.40 * t), ball(p(0.375, 0.270, 0.605), (0.050, 0.044, 0.052), 1)]
    s += [M.tube([p(e * 0.080, 0.215, -0.140), p(e * 0.190, 0.300, -0.215), p(e * 0.150, 0.215, -0.330)], 0.112, sides=8, taper=lambda t: 1.1 - 0.40 * t) for e in (-1, 1)] + [ball(p(e * 0.150, 0.235, -0.350), (0.044, 0.070, 0.030), 1) for e in (-1, 1)]
    s += [ring(0.52, 0.012, z, 40)]
    blade = lambda x, y, zz, r: M.join(box((x - r, y - 0.005, zz - 0.010), (x + r, y + 0.005, zz + 0.010)), box((x - 0.010, y - 0.005, zz - r), (x + 0.010, y + 0.005, zz + r)))
    plane = M.join(body([(-0.150, 0.008, 0.012, 0.020), (-0.05, 0.026, 0.030, 0.006), (0.075, 0.038, 0.038, 0.0), (0.100, 0.026, 0.026, 0.0)], 8), box((-0.175, 0.010, 0.050), (0.175, 0.075, 0.058)), box((-0.160, -0.005, -0.036), (0.160, 0.060, -0.028)), box((-0.060, -0.150, 0.016), (0.060, -0.115, 0.022)), box((-0.004, -0.155, 0.016), (0.004, -0.115, 0.075)), *(M.strut((e * 0.120, 0.035, -0.03), (e * 0.120, 0.045, 0.05), 0.008, sides=3) for e in (-1, 1)), blade(0, 0.110, 0, 0.062), ball((0, -0.015, 0.042), (0.017,) * 3, 0))
    crowd = lambda k: M.join(walker("cap" if k % 3 == 0 else None, 0.95), M.strut((0.034, 0.02, 0.20), (0.050, 0.06, 0.30), 0.012, sides=3))
    return still(*s), [troop(lambda k: plane * 1.15, 6, 0.70, z + 1.42, 1.0, 34, lean(9, -7), bank=0.35, hop=0.10), troop(crowd, 14, 0.42, z, 1.0, -8)]


def burger():
    """Everything. No, everything."""
    z = -0.44
    seed = lambda a, b: 0.60 * np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), 0.62 * math.sin(b)])
    s = [lathe([(0.50, z), (0.60, z + 0.03), (0.62, z + 0.10), (0.59, z + 0.17)], 40)]
    t = np.arange(72) * TAU / 72
    leaf = lambda r, h, n, up: M.tube(np.column_stack([(r + 0.030 * np.cos(n * t)) * np.cos(t), (r + 0.030 * np.cos(n * t)) * np.sin(t), h + up * np.sin(n * t)]), 0.16, 0.022, up=(0, 0, 1.0), closed=True, sides=4)
    s += [leaf(0.60, z + 0.205, 11, 0.028), lathe([(0.57, z + 0.225), (0.62, z + 0.25), (0.62, z + 0.335), (0.57, z + 0.36)], 36)]
    sq = 0.560; slab = np.array([(-sq, -sq), (sq, -sq), (sq, sq), (-sq, sq)])
    s += [outward(M.skin([np.column_stack([slab, np.full(4, h)]) for h in (z + 0.365, z + 0.390)])) @ np.array([[math.cos(0.4), -math.sin(0.4), 0], [math.sin(0.4), math.cos(0.4), 0], [0, 0, 1.0]]).T]
    s += [cone(on(0.70, a + 0.4 + math.pi / 4, z + 0.385), on(0.735, a + 0.4 + math.pi / 4, z + 0.215), 0.070, 5) for a in np.arange(4) * TAU / 4]
    s += [lathe([(0.225, 0), (0.235, 0.022), (0.225, 0.044)], 18) + on(0.355, a, z + 0.395) for a in np.arange(5) * TAU / 5 + 0.2]
    s += [leaf(0.565, z + 0.460, 13, 0.024), lathe([(0.55, z + 0.480), (0.62, z + 0.510)] + [(0.63 * math.cos(b), z + 0.545 + 0.40 * math.sin(b)) for b in np.linspace(0.0, 1.45, 9)], 40)]
    for k in range(46):
        b = math.asin(0.28 + 0.70 * (k + 0.5) / 46); a = 2.39996 * k
        c = np.array([0.635 * math.cos(b) * math.cos(a), 0.635 * math.cos(b) * math.sin(a), z + 0.548 + 0.405 * math.sin(b)])
        s += [ball((0, 0, 0), (0.018, 0.034, 0.014), 0) @ np.array([[math.cos(a + k), math.sin(a + k), 0], [-math.sin(a + k), math.cos(a + k), 0], [0, 0, 1.0]]) + c]
    s = [q * 0.78 + np.array([0, 0, 0.22 * z]) for q in s]
    s += [M.strut((0.02, 0, z + 0.68), (0.03, 0, z + 1.12), 0.016, sides=5), flat([(0.03, z + 1.11), (0.27, z + 1.05), (0.20, z + 1.00), (0.27, z + 0.93), (0.03, z + 0.92)], 0.014), ring(0.98, 0.013, z, 60)]
    chip = lambda k: box((-0.030, -0.030, 0), (0.030, 0.030, 0.24 + 0.05 * (k % 3))) @ lean(6 * math.sin(k * 2.1), 7 * math.cos(k * 1.7)).T
    cup = M.join(lathe([(0.060, 0), (0.085, 0.20), (0.092, 0.205), (0.092, 0.222), (0.02, 0.230)], 14), M.tube([(0.01, 0, 0.22), (0.015, 0, 0.32), (0.055, 0, 0.35)], 0.014, sides=5))
    return still(*s), [troop(lambda k: M.join(walker("cap", 1.1), box((-0.075, 0.075, 0.150), (0.075, 0.185, 0.162)), cup * 0.42 + np.array([0, 0.13, 0.162])) if k % 6 == 0 else cup if k % 6 == 3 else chip(k), 24, 0.85, z, 1.0, 8)]


def digger():
    """There is a pipe down there somewhere. They will know when they have found it."""
    z = -0.50; s = []
    for e in (-1, 1):                                                  # its two tracks
        t = np.concatenate([np.linspace(-math.pi / 2, math.pi / 2, 9), np.linspace(math.pi / 2, 3 * math.pi / 2, 9)])
        path = np.array([(e * 0.235, (0.30 if k < 9 else -0.30) + 0.095 * math.cos(a), z + 0.115 + 0.095 * math.sin(a)) for k, a in enumerate(t)])
        s += [M.tube(path, 0.130, 0.030, up=(1.0, 0, 0), closed=True, sides=4)] + [M.place(lathe([(0.062, -0.045), (0.062, 0.045)], 10), ROUND, (e * 0.235, y, z + 0.112)) for y in (-0.30, -0.15, 0.0, 0.15, 0.30)]
        s += [box((e * 0.235 - 0.070, y - 0.012, z + 0.212), (e * 0.235 + 0.070, y + 0.012, z + 0.236)) for y in np.linspace(-0.27, 0.27, 9)]
    s += [bar(-0.18, 0.18, 0, z + 0.16, 0.34, 0.08), lathe([(0.17, z + 0.19), (0.17, z + 0.26)], 18)]
    s += [box((-0.245, -0.36, z + 0.26), (0.245, 0.20, z + 0.32)), body([(-0.40, 0.200, 0.120, z + 0.42), (-0.34, 0.300, 0.150, z + 0.43), (-0.06, 0.300, 0.150, z + 0.43)], 4), M.tube([(0.14, -0.22, z + 0.52), (0.14, -0.22, z + 0.66), (0.14, -0.26, z + 0.70)], 0.030, sides=6)]
    c0, c1 = z + 0.32, z + 0.80                                        # the cab: four posts, a roof and somebody in it
    s += [M.strut((x, y, c0), (x, y * 0.92, c1), 0.026, sides=4) for x in (-0.235, -0.03) for y in (-0.03, 0.22)] + [box((-0.260, -0.065, c1), (-0.005, 0.245, c1 + 0.030)), box((-0.235, -0.03, c0), (-0.03, 0.22, c0 + 0.05)), M.join(*person(0, 0.03, "cap")) * 1.7 + np.array([-0.135, 0.06, c0 + 0.05])]
    x = 0.11
    boom = [(x, 0.12, z + 0.38), (x, 0.30, z + 0.86), (x, 0.44, z + 1.03), (x, 0.60, z + 1.03)]
    s += [M.tube(boom, 0.075, 0.115, up=(1.0, 0, 0), sides=4, taper=lambda t: 1.15 - 0.35 * t), M.tube([(x, 0.52, z + 1.14), (x, 0.62, z + 1.02), (x, 0.76, z + 0.55)], 0.060, 0.095, up=(1.0, 0, 0), sides=4, taper=lambda t: 1.1 - 0.35 * t)]
    s += [M.strut((x, 0.24, z + 0.42), (x, 0.36, z + 0.80), 0.046, sides=7), M.strut((x, 0.34, z + 0.74), (x, 0.40, z + 0.94), 0.026, sides=6), M.strut((x, 0.36, z + 1.12), (x, 0.52, z + 1.14), 0.040, sides=6), M.strut((x, 0.67, z + 0.96), (x, 0.80, z + 0.66), 0.030, sides=6)]
    jaw = [(0.80, 0.55), (0.88, 0.42), (0.86, 0.26), (0.72, 0.20), (0.58, 0.24), (0.60, 0.29), (0.71, 0.26), (0.80, 0.31), (0.81, 0.41), (0.74, 0.53)]
    s += [profile([(y - 0.02, z + h) for y, h in jaw], 0.200, x)] + [cone((x + d, 0.575, z + 0.262), (x + d, 0.505, z + 0.295), 0.018, 4) for d in (-0.075, -0.025, 0.025, 0.075)]
    heap = [(0.10 * math.cos(k * 2.4) * math.sqrt(k), 0.62 + 0.055 * math.sin(k * 2.4) * math.sqrt(k), z + 0.020 + 0.11 * max(0, 1 - k / 9)) for k in range(12)]
    s += [ball(h, (0.050, 0.046, 0.042), 0) for h in heap] + [ring(0.98, 0.013, z, 60)]
    barrow = M.join(profile([(0.13, 0.17), (-0.09, 0.17), (-0.05, 0.075), (0.08, 0.075)], 0.110), M.place(lathe([(0.036, -0.010), (0.036, 0.010)], 9), ROUND, (0, 0.145, 0.036)), *(M.strut((e * 0.045, 0.14, 0.05), (e * 0.045, -0.19, 0.145), 0.012, sides=4) for e in (-1, 1)), ball((0, 0.01, 0.175), (0.045, 0.080, 0.035), 1))
    bollard = M.join(lathe([(0.050, 0), (0.050, 0.014), (0.036, 0.016), (0.010, 0.140)], 9))
    def gang(k):
        if k % 5 == 0: return M.join(barrow * 1.1 + np.array([0, 0.14, 0]), walker("cap", 1.15) + np.array([0, -0.11, 0]))
        if k % 5 in (2, 4): return bollard * 1.2
        return M.join(walker("cap", 1.15), M.strut((0.05, -0.02, 0.03), (0.05, 0.07, 0.30), 0.012, sides=4), flat([(-0.030, 0), (0.030, 0), (0.030, -0.075), (0, -0.095), (-0.030, -0.075)], 0.010) + np.array([0.05, -0.02, 0.05])) if k % 5 == 1 else seated("cap", 1.15)
    return still(*s), [troop(gang, 15, 0.86, z, 1.0, 8)]


def nightbus():
    """It goes everywhere. It takes its time about it, and everybody on it is asleep but one."""
    z = -0.52; L, w = 0.62, 0.215; s = []
    f0, f1, f2, top = z + 0.14, z + 0.50, z + 0.80, z + 1.12
    s += [box((-w, -L, f0), (w, L, f0 + 0.185)), box((-w - 0.006, -L, f1 - 0.050), (w + 0.006, L, f1 + 0.120)), box((-w, -L + 0.02, top - 0.075), (w, L - 0.01, top)), box((-w + 0.03, -L + 0.06, top), (w - 0.03, L - 0.07, top + 0.025))]
    posts = np.linspace(-L + 0.02, L - 0.02, 5); rows = np.linspace(-L + 0.10, L - 0.18, 6)
    s += [box((e * w - 0.013, y - 0.016, a), (e * w + 0.013, y + 0.016, b)) for e in (-1, 1) for y in posts for a, b in ((f0 + 0.1, f1), (f1 + 0.05, top - 0.02))]
    s += [box((x - 0.013, e * (L - 0.016) - 0.012, a), (x + 0.013, e * (L - 0.016) + 0.012, b)) for e in (-1, 1) for x in (0.0,) for a, b in ((f0 + 0.1, f1), (f1 + 0.05, top - 0.02))]
    s += [box((-0.120, L - 0.01, f1 - 0.015), (0.120, L + 0.022, f1 + 0.075)), box((-0.100, L, f0 + 0.015), (0.100, L + 0.030, f0 + 0.110)), *(ball((e * 0.155, L + 0.012, f0 + 0.065), (0.034, 0.022, 0.034), 1) for e in (-1, 1)), *(M.strut((e * w, L - 0.03, f0 + 0.26), (e * (w + 0.070), L + 0.02, f0 + 0.26), 0.012, sides=3) for e in (-1, 1)), *(box((e * (w + 0.070) - 0.022, L + 0.012, f0 + 0.20), (e * (w + 0.070) + 0.022, L + 0.028, f0 + 0.29)) for e in (-1, 1))]
    for y in (-0.38, 0.38):
        for e in (-1, 1):
            s += [M.place(M.join(lathe([(0.070, -0.040), (0.125, -0.034), (0.125, 0.034), (0.070, 0.040)], 18), lathe([(0.055, -0.052), (0.055, 0.052)], 8)), ROUND, (e * (w - 0.025), y, z + 0.125))]
    sit = lambda hat, y, x, f: M.join(M.join(*person(0.0, 0.045 if hat else 0.075, hat)) * 1.35, box((-0.055, -0.060, -0.070), (0.055, 0.050, -0.004)), box((-0.055, -0.075, -0.05), (0.055, -0.055, 0.12))) + np.array([x, y, f])
    s += [sit("cap" if (i + j) % 4 == 0 else None, y, x, f) for j, f in enumerate((f0 + 0.215, f1 + 0.165)) for i, y in enumerate(rows) for x in (-0.105, 0.105) if (i * 3 + j * 5 + (x > 0)) % 4 != 1]
    s += [ring(0.98, 0.013, z, 60)]
    lamp = M.join(M.strut((0, 0, 0), (0, 0, 0.34), 0.016, sides=5), M.tube([(0, 0, 0.33), (-0.025, 0, 0.385), (-0.075, 0, 0.375)], 0.013, sides=4), ball((-0.080, 0, 0.355), (0.030, 0.030, 0.020), 1))
    stop = M.join(M.strut((0, 0, 0), (0, 0, 0.30), 0.014, sides=5), M.place(lathe([(0.055, -0.008), (0.055, 0.008)], 14), AHEAD, (0, 0, 0.335)))
    return still(*s), [troop(lambda k: lamp if k % 3 == 0 else stop if k % 9 == 4 else walker("cap" if k % 2 else None, 1.1), 18, 0.86, z, 1.0, -16)]


def drumkit():
    """The neighbours have been so good about it."""
    z = -0.52
    def drum(r, h, lugs=8):
        return M.join(lathe([(r, 0), (r, h)], 26), *(ring(r + 0.006, 0.020, q, 26) for q in (0.006, h - 0.006)), *(M.strut(on(r + 0.014, a, 0.02), on(r + 0.014, a, h - 0.02), 0.012, sides=4) for a in np.arange(lugs) * TAU / lugs))
    def stand(x, y, h, r):
        return M.join(M.strut((x, y, z + 0.14), (x, y, z + h), 0.016, sides=5), *(M.strut((x, y, z + 0.20), (x + r * math.cos(a), y + r * math.sin(a), z), 0.013, sides=4) for a in np.arange(3) * TAU / 3 + 0.5))
    def cymbal(x, y, h, r, tip):
        return M.place(lathe([(r, 0), (r * 0.98, 0.006), (0.24 * r, 0.026), (0.20 * r, 0.050), (0.03, 0.062)], 26), lean(*tip), (x, y, z + h))
    kick = drum(0.300, 0.30, 10)
    s = [M.place(kick, AHEAD, (0, 0.10, z + 0.31)), M.place(ring(0.150, 0.020, 0, 24), AHEAD, (0, 0.415, z + 0.31))] + [M.strut((e * 0.26, 0.34, z + 0.20), (e * 0.38, 0.42, z), 0.018, sides=4) for e in (-1, 1)]
    star = [((0.110 if k % 2 == 0 else 0.046) * math.sin(k * TAU / 10), (0.110 if k % 2 == 0 else 0.046) * math.cos(k * TAU / 10)) for k in range(10)]
    s += [flat(star, 0.024) + np.array([0, 0.412, z + 0.31])]
    s += [M.place(drum(0.145, 0.175), lean(24, e * 8), (e * 0.165, 0.20, z + 0.665)) for e in (-1, 1)] + [M.strut((e * 0.03, 0.20, z + 0.60), (e * 0.165, 0.20, z + 0.72), 0.020, sides=4) for e in (-1, 1)]
    s += [drum(0.190, 0.30) + np.array([0.500, -0.06, z + 0.13])] + [M.strut((0.500 + 0.19 * math.cos(a), -0.06 + 0.19 * math.sin(a), z + 0.30), (0.500 + 0.21 * math.cos(a), -0.06 + 0.21 * math.sin(a), z), 0.014, sides=4) for a in np.arange(3) * TAU / 3 + 0.6]
    s += [M.place(drum(0.165, 0.095), lean(-5, 0), (-0.390, -0.10, z + 0.425)), stand(-0.390, -0.10, 0.425, 0.17)]
    s += [stand(-0.600, 0.16, 0.80, 0.18), cymbal(-0.600, 0.16, 0.700, 0.185, (0, 4)), M.place(lathe([(0.185, 0.034), (0.183, 0.028), (0.04, 0.010), (0.03, 0.0)], 26), lean(0, 4), (-0.600, 0.16, z + 0.655))]
    s += [stand(0.520, 0.30, 1.00, 0.18), cymbal(0.520, 0.30, 0.985, 0.255, (15, -14)), stand(-0.330, 0.44, 1.08, 0.18), cymbal(-0.330, 0.44, 1.060, 0.225, (14, 13))]
    o = np.array([0, -0.40, z])                                        # and him
    s += [lathe([(0.115, 0.27), (0.125, 0.30), (0.115, 0.325)], 16) + o, M.strut(o + np.array([0, 0, 0.0]), o + np.array([0, 0, 0.28]), 0.022, sides=6), *(M.strut(o + np.array([0, 0, 0.12]), o + on(0.13, a, 0.0), 0.013, sides=4) for a in np.arange(3) * TAU / 3)]
    s += [M.tube([o + np.array(q) for q in ((0, 0, 0.35), (0, 0.02, 0.48), (0, 0.045, 0.60))], 0.165, 0.110, sides=9, taper=lambda t: 0.80 + 0.35 * t), ball(o + np.array([0, 0.075, 0.735]), (0.066, 0.070, 0.078), 1), M.strut(o + np.array([0, 0.05, 0.60]), o + np.array([0, 0.07, 0.69]), 0.050, sides=6)]
    s += [cone(o + np.array([0.030 * math.cos(b), 0.070 + 0.030 * math.sin(b), 0.775]), o + np.array([0.120 * math.cos(b), 0.040 + 0.110 * math.sin(b), 0.875]), 0.034, 4) for b in np.arange(8) * TAU / 8]
    s += [M.tube([o + np.array(q) for q in ((e * 0.055, 0.02, 0.36), (e * 0.130, 0.20, 0.38), (e * 0.120, 0.24, 0.030), (e * 0.115, 0.33, 0.015))], 0.066, sides=6, taper=lambda t: 1.2 - 0.5 * t) for e in (-1, 1)]
    for q, tip in ((((-0.085, 0.05, 0.585), (-0.200, 0.09, 0.460), (-0.260, 0.20, 0.545)), (-0.370, 0.33, 0.545)), (((0.085, 0.05, 0.585), (0.215, 0.09, 0.700), (0.260, 0.20, 0.850)), (0.330, 0.34, 1.130))):
        s += [M.tube([o + np.array(j) for j in q], 0.046, sides=6), M.strut(o + np.array(q[2]) - 0.35 * (np.array(tip) - np.array(q[2])), o + np.array(tip), 0.014, sides=4), ball(o + np.array(q[2]), (0.028,) * 3, 0)]
    s += [ring(0.98, 0.013, z, 60)]
    fan = lambda k: M.join(walker("cap" if k % 3 == 0 else None, 1.15), *(M.tube([(e * 0.036, 0.02, 0.225), (e * 0.070, 0.03, 0.270), (e * 0.055, 0.04, 0.345)], 0.016, sides=3) for e in (-1, 1)))
    note = M.join(ball((0, 0, 0), (0.026, 0.034, 0.020), 1), M.strut((0, 0.028, 0), (0, 0.028, 0.125), 0.010, sides=3), M.tube([(0, 0.028, 0.125), (0, 0.060, 0.095), (0, 0.062, 0.060)], 0.014, sides=3))
    return still(*s), [troop(fan, 15, 0.86, z, 1.0, 7), troop(lambda k: note, 9, 0.70, z + 0.95, 1.2, -18, lean(8, 5), hop=0.12)]


def anglerfish():
    """That is a nice light, says everybody, once."""
    rows = [(-0.62, 0.030, 0.070, 0.02), (-0.50, 0.075, 0.110, 0.02), (-0.34, 0.200, 0.250, 0.01), (-0.12, 0.335, 0.400, 0.00), (0.08, 0.375, 0.440, 0.01)]
    s = [body(rows, 20)]
    jaw = lambda up: [np.column_stack([a * np.cos(t), 0 * t + y, c + b * np.sin(t)]) for t in [np.linspace(0, math.pi, 13) * up] for y, a, b, c in ((0.06, 0.375, 0.435, 0.01), (0.22, 0.350, 0.400, 0.02 + 0.05 * up), (0.38, 0.270, 0.310, 0.02 + 0.13 * up), (0.50, 0.150, 0.190, 0.02 + 0.20 * up))]
    def shell(up):                                                     # half a mouth, a wall and not a lump
        out = jaw(up); mid = lambda r, y: np.array([0, y, r[:, 2].mean()])
        inn = [(r - np.array([0, 0, 0.02 * up])) * np.array([0.86, 1.0, 1.0]) + np.array([0, 0, -0.035 * up]) for r in out]
        return outward(M.skin([np.concatenate([o, i[::-1]]) for o, i in zip(out, inn)]))
    s += [shell(1), shell(-1)]
    for up in (1, -1):
        rim = jaw(up)
        edge = [r[k] for r, k in ((rim[1], 0), (rim[2], 0))] + [rim[3][k] for k in (0, 2, 4, 6, 8, 10, 12)] + [r[12] for r in (rim[2], rim[1])]
        for j, p in enumerate(edge):
            p = np.array(p) * np.array([0.92, 0.97, 1.0]); tip = p + np.array([-0.12 * p[0], 0.045, 0]) + np.array([0, 0, -up * (0.150 if j % 2 else 0.095)])
            s += [cone(p + np.array([0, 0, up * 0.030]), tip, 0.024, 5)]
    s += [ball((e * 0.275, 0.200, 0.300), (0.070, 0.075, 0.080), 1) for e in (-1, 1)] + [ball((e * 0.330, 0.235, 0.320), (0.030, 0.032, 0.036), 1) for e in (-1, 1)]
    s += [M.tube([(0, 0.02, 0.42), (0, 0.06, 0.62), (0, 0.24, 0.76), (0, 0.46, 0.72), (0, 0.58, 0.56)], 0.040, sides=7, taper=lambda t: 1.2 - 0.7 * t), ball((0, 0.600, 0.480), (0.082, 0.082, 0.092), 2), *(cone((0.05 * math.cos(b), 0.60 + 0.05 * math.sin(b), 0.42), (0.10 * math.cos(b), 0.60 + 0.10 * math.sin(b), 0.33), 0.014, 3) for b in np.arange(6) * TAU / 6)]
    fin = lambda pts, x, th=0.022: profile(pts, th, x)
    s += [fin([(-0.58, 0.07), (-0.72, 0.26), (-0.88, 0.30), (-0.80, 0.10), (-0.86, 0.0), (-0.80, -0.12), (-0.88, -0.28), (-0.72, -0.22), (-0.58, -0.05)], 0), fin([(-0.14, 0.38), (-0.18, 0.55), (-0.28, 0.48), (-0.34, 0.54), (-0.41, 0.40), (-0.48, 0.40), (-0.46, 0.12), (-0.30, 0.24)], 0), fin([(-0.28, -0.24), (-0.34, -0.42), (-0.42, -0.34), (-0.50, -0.36), (-0.50, -0.09)], 0)]
    s += [M.tube([(e * 0.30, -0.12, -0.10), (e * 0.44, -0.22, -0.12), (e * 0.56, -0.34, -0.10)], 0.030, 0.190, up=(0, 0, 1.0), sides=6, taper=lambda t: 0.55 + 0.75 * t) for e in (-1, 1)]
    s += [cone(np.array([rows[i][1] * math.cos(a) * 0.97, rows[i][0], rows[i][3] + rows[i][2] * math.sin(a) * 0.97]), np.array([rows[i][1] * math.cos(a) * 1.13, rows[i][0] - 0.02, rows[i][3] + rows[i][2] * math.sin(a) * 1.13]), 0.022, 4) for i in (2, 3) for a in np.arange(9) * TAU / 9 + 0.35 * i]
    tiny = lambda k: M.join(body([(-0.085, 0.006, 0.010, 0), (-0.03, 0.020, 0.034, 0), (0.030, 0.026, 0.040, 0), (0.075, 0.010, 0.014, 0)], 7), profile([(-0.075, 0.008), (-0.135, 0.050), (-0.120, 0.0), (-0.135, -0.050), (-0.075, -0.008)], 0.010), *(ball((e * 0.024, 0.045, 0.010), (0.009,) * 3, 0) for e in (-1, 1)))
    return still(*s), [troop(tiny, 15, 0.90, 0.02, 1.15, 13, lean(12, 6), hop=0.10), troop(tiny, 9, 0.66, 0.60, 0.9, 20, lean(-6, 8), hop=0.06)]


def hydrant():
    """Every dog in the street has an opinion about it, and has left it there."""
    z = -0.62
    s = [lathe([(0.300, z), (0.300, z + 0.05), (0.205, z + 0.06), (0.195, z + 0.60), (0.260, z + 0.61), (0.260, z + 0.67), (0.215, z + 0.68), (0.200, z + 0.76), (0.150, z + 0.86), (0.070, z + 0.91), (0.060, z + 0.95)], 24), lathe([(0.055, 0), (0.055, 0.075)], 5) + np.array([0, 0, z + 0.94])]
    s += [ball(on(0.252, a, z + 0.06), (0.026, 0.026, 0.022), 0) for a in np.arange(8) * TAU / 8] + [ball(on(0.235, a, z + 0.68), (0.020, 0.020, 0.018), 0) for a in np.arange(8) * TAU / 8]
    cap = M.join(lathe([(0.105, 0.10), (0.105, 0.20), (0.135, 0.21), (0.135, 0.275), (0.100, 0.295)], 14), lathe([(0.042, 0.29), (0.042, 0.345)], 5))
    for a, k in ((0.0, 0.85), (math.pi, 0.85), (math.pi / 2, 1.12)):
        s += [yaw(M.place(cap * np.array([k, k, 1.0]), ROUND, (0, 0, 0)), a, (0, 0, z + (0.44 if k < 1 else 0.38)))]
    s += [M.tube([(0.225, 0.06, z + 0.36), (0.250, 0.14, z + 0.25), (0.215, 0.24, z + 0.23), (0.10, 0.285, z + 0.28)], 0.018, sides=4)]
    for j in range(5):                                                 # it leaks, straight up
        a = j * TAU / 5
        s += [M.tube([(0.10 * math.cos(a) * t, 0.10 * math.sin(a) * t, z + 1.00 + 0.40 * t) if t <= 1 else (0.10 * math.cos(a) * (1 + 2.2 * (t - 1)), 0.10 * math.sin(a) * (1 + 2.2 * (t - 1)), z + 1.40 + 0.10 * (t - 1) - 0.42 * (t - 1) ** 2) for t in np.linspace(0, 2.0, 9)], 0.034, sides=5, taper=lambda t: 1.15 - 0.55 * t)]
    s += [ring(0.98, 0.013, z, 60), ring(0.46, 0.010, z + 0.005, 36)]
    def dog(k):
        long = 0.025 * (k % 3); tall = 0.075 + 0.035 * ((k * 2) % 3)
        q = [body([(-0.12 - long, 0.030, 0.034, tall + 0.045), (-0.05, 0.044, 0.046, tall + 0.045), (0.05 + long, 0.050, 0.054, tall + 0.050), (0.10 + long, 0.030, 0.034, tall + 0.060)], 8)]
        q += [M.tube([(e * 0.030, y, tall + 0.03), (e * 0.032, y + 0.012 * e, tall * 0.5), (e * 0.032, y + 0.02 * e, 0.006)], 0.024, sides=4) for e in (-1, 1) for y in (0.06 + long, -0.09 - long)]
        h = np.array([0, 0.140 + long, tall + 0.125])
        q += [M.strut((0, 0.08 + long, tall + 0.065), h, 0.046, sides=6), ball(h, (0.038, 0.046, 0.036), 1), M.tube([h + np.array([0, 0.03, -0.006]), h + np.array([0, 0.095, -0.014])], 0.040, 0.034, sides=6, taper=lambda t: 1.05 - 0.4 * t), ball(h + np.array([0, 0.098, -0.004]), (0.012,) * 3, 0)]
        q += [M.slab(np.array([(e * 0.030, 0.030), (e * 0.052, 0.020), (e * 0.056, -0.045), (e * 0.036, -0.030)]), 0.030) + h if k % 2 else cone(h + np.array([e * 0.022, -0.012, 0.022]), h + np.array([e * 0.030, -0.016, 0.082]), 0.017, 4) for e in (-1, 1)]
        q += [M.tube([(0, -0.12 - long, tall + 0.06), (0, -0.18 - long, tall + 0.11), (0.02 * (-1) ** k, -0.19 - long, tall + 0.18)], 0.018, sides=4, taper=lambda t: 1.2 - 0.6 * t)]
        return M.join(*q)
    return still(*s), [troop(lambda k: dog(k) * 1.15, 11, 0.76, z, 1.0, 11)]


def armchair():
    """It is nobody's chair in particular. It is just that he is always in it."""
    z = -0.56
    pad = lambda lo, hi, r: M.join(*[box(np.array(lo) + np.array(d), np.array(hi) - np.array(d)) for d in ((0, r, r), (r, 0, r), (r, r, 0))])
    s = [pad((-0.37, -0.36, z + 0.10), (0.37, 0.34, z + 0.34), 0.030), pad((-0.265, -0.20, z + 0.33), (0.265, 0.385, z + 0.47), 0.034)]
    for e in (-1, 1):
        s += [pad((min(e * 0.27, e * 0.43), -0.34, z + 0.12), (max(e * 0.27, e * 0.43), 0.34, z + 0.56), 0.026), M.tube([(e * 0.355, -0.34, z + 0.585), (e * 0.355, 0.36, z + 0.585)], 0.200, 0.150, sides=14, up=(0, 0, 1.0)), M.place(lathe([(0.055, 0), (0.030, 0.020)], 12), AHEAD, (e * 0.355, 0.360, z + 0.585))]
        s += [M.tube([(e * 0.315, -0.26, z + 0.62), (e * 0.360, -0.22, z + 0.80), (e * 0.345, -0.26, z + 1.00)], 0.090, 0.200, sides=8, up=(0, 1.0, 0), taper=lambda t: 0.9 + 0.25 * t)]
        s += [lathe([(0.026, 0), (0.044, 0.045), (0.034, 0.110)], 10) + np.array([e * 0.33, y, z]) for y in (-0.30, 0.29)]
    back = [(-0.31, 0.30), (0.31, 0.30), (0.36, 0.75), (0.355, 0.98), (0.26, 1.07), (0.0, 1.115), (-0.26, 1.07), (-0.355, 0.98), (-0.36, 0.75)]
    s += [M.place(M.slab(np.array(back), 0.150, 0.06), lean(-9, 0), (0, -0.215, z + 0.02))]
    s += [ball(np.array([x, -0.245 - 0.16 * (h - 0.5) + 0.075, z + h]), (0.018, 0.012, 0.018), 0) for i, h in enumerate((0.66, 0.79, 0.92)) for x in np.linspace(-0.20, 0.20, 4 if i % 2 else 5)]
    o = np.array([0, 0.115, z + 0.47])                                 # the cat, who is asleep
    t = np.linspace(-0.5, 4.6, 12)
    s += [M.tube([o + np.array([0.115 * math.cos(b), 0.105 * math.sin(b), 0.078]) for b in t], 0.150, 0.150, sides=10, taper=lambda q: 0.70 + 1.25 * q * (1.1 - q))]
    h = o + np.array([0.150, 0.055, 0.135])
    s += [ball(h, (0.074, 0.070, 0.060), 1), ball(h + np.array([0.050, 0.040, -0.014]), (0.030, 0.028, 0.022), 0), cone(h + np.array([-0.030, -0.030, 0.035]), h + np.array([-0.040, -0.040, 0.115]), 0.030, 4), cone(h + np.array([0.035, -0.045, 0.030]), h + np.array([0.045, -0.060, 0.110]), 0.030, 4)]
    s += [M.tube([o + np.array(q) for q in ((-0.04, -0.12, 0.05), (0.10, -0.155, 0.05), (0.21, -0.07, 0.05), (0.23, 0.05, 0.045))], 0.042, sides=6, taper=lambda q: 1.15 - 0.45 * q)]
    s += [M.tube([(0.62, -0.20, z + 0.02), (0.62, -0.20, z + 1.02)], 0.022, sides=6), lathe([(0.12, 0), (0.12, 0.02), (0.02, 0.035)], 16) + np.array([0.62, -0.20, z]), lathe([(0.190, z + 0.95), (0.105, z + 1.20)], 20) + np.array([0.62, -0.20, 0]), ring(0.98, 0.013, z, 60)]
    ear = lambda k: [cone((e * 0.018, 0.045, 0.080), (e * 0.034, 0.030, 0.120), 0.020, 5) for e in (-1, 1)]
    mouse = lambda k: M.join(body([(-0.080, 0.022, 0.018, 0.026), (-0.030, 0.046, 0.042, 0.044), (0.030, 0.036, 0.034, 0.046), (0.085, 0.008, 0.008, 0.040)], 8), M.tube([(0, -0.08, 0.026), (0.02, -0.14, 0.012), (-0.01, -0.21, 0.020)], 0.009, sides=3), *(ball((e * 0.028, 0.020, 0.090), (0.024, 0.008, 0.024), 0) for e in (-1, 1)), *((M.place(flat([(-0.055, 0), (0.055, 0), (0.055, 0.060)], 0.046), lean(0, 0), (0, -0.01, 0.088)),) if k % 4 == 1 else ()))
    wool = M.join(ball((0, 0, 0.060), (0.060,) * 3, 1), M.tube([(0.03, -0.05, 0.02), (0.0, -0.12, 0.006), (0.03, -0.19, 0.006)], 0.010, sides=3))
    return still(*s), [troop(lambda k: wool if k % 7 == 3 else mouse(k) * 1.15, 21, 0.86, z, 1.0, 12)]


def pram():
    """There is somebody in it, and they are not going to sleep just because you have asked."""
    z = -0.56; s = []
    c = z + 0.62; w = 0.225
    rows = []                                                          # a deep hull, round at both ends, and a hood in five ribs
    for h, L, b in ((-0.26, 0.20, 0.60), (-0.20, 0.34, 0.80), (-0.10, 0.44, 0.95), (0.02, 0.50, 1.0), (0.06, 0.51, 1.02)):
        a = np.arange(28) * TAU / 28
        rows.append(np.column_stack([w * b * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** 0.7, L * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** 0.8, 0 * a + c + h]))
    s += [outward(M.skin(rows + [rows[4] * np.array([0.90, 0.94, 1.0])] + [rows[3] * np.array([0.88, 0.92, 1.0]) - np.array([0, 0, 0.04])]))]
    pivot = np.array([0, -0.06, c + 0.06])
    rib = lambda a, k=1.0: np.array([pivot + np.array([(w + 0.015) * k * math.cos(b), -0.43 * k * math.sin(b) * math.cos(a), 0.43 * k * math.sin(b) * math.sin(a)]) for b in np.linspace(0, math.pi, 13)])
    angles = np.linspace(0.05, 1.75, 6)
    s += [outward(M.skin([np.concatenate([rib(a), (rib(a, 0.93) + np.array([0, 0, 0.004]))[::-1]]) for a in angles])), *(M.tube(rib(a, 1.015), 0.018, sides=4) for a in angles)]
    s += [M.tube([(e * 0.20, 0.44, c + 0.02), (e * 0.20, 0.62, c + 0.12), (e * 0.20, 0.78, c + 0.26)], 0.022, sides=5) for e in (-1, 1)] + [M.strut((-0.22, 0.78, c + 0.26), (0.22, 0.78, c + 0.26), 0.036, sides=7)]
    for y, r in ((-0.34, 0.215), (0.32, 0.215)):
        s += [wheel(r, 0.018, 10, 26) + np.array([e * 0.270, y, z + r + 0.01]) for e in (-1, 1)] + [M.strut((-0.27, y, z + r + 0.01), (0.27, y, z + r + 0.01), 0.022, sides=5)]
    s += [M.tube([(e * 0.20, -0.34, z + 0.225), (e * 0.20, -0.42, z + 0.40), (e * 0.20, -0.20, z + 0.37), (e * 0.20, 0.16, z + 0.37), (e * 0.20, 0.40, z + 0.40), (e * 0.20, 0.32, z + 0.225)], 0.026, sides=5) for e in (-1, 1)]
    s += [ball((0, -0.12, c + 0.150), (0.090, 0.088, 0.092), 2), M.tube([(0, -0.10, c + 0.06), (0, 0.10, c + 0.045), (0, 0.36, c + 0.040)], 0.340, 0.110, sides=10, up=(0, 0, 1.0), taper=lambda t: 0.75 + 0.35 * t), *(ball((e * 0.034, -0.040, c + 0.165), (0.012,) * 3, 0) for e in (-1, 1)), ball((0, -0.032, c + 0.120), (0.022, 0.014, 0.018), 0), M.tube([(0, -0.10, c + 0.235), (0.03, -0.08, c + 0.268), (0.0, -0.06, c + 0.255)], 0.010, sides=3)]
    s += [M.tube([(e * 0.09, 0.00, c + 0.08), (e * 0.15, 0.06, c + 0.19), (e * 0.14, 0.08, c + 0.28)], 0.044, sides=6) for e in (-1, 1)] + [M.strut((0.14, 0.08, c + 0.27), (0.17, 0.12, c + 0.37), 0.014, sides=4), ball((0.18, 0.13, c + 0.41), (0.046,) * 3, 1), ring(0.98, 0.013, z, 60)]
    bear = M.join(ball((0, 0, 0.080), (0.056, 0.048, 0.062), 1), ball((0, 0.012, 0.170), (0.046, 0.044, 0.042), 1), *(ball((e * 0.036, 0.008, 0.208), (0.018, 0.012, 0.018), 0) for e in (-1, 1)), ball((0, 0.054, 0.162), (0.020, 0.018, 0.016), 0), *(M.tube([(e * 0.042, 0.01, 0.115), (e * 0.085, 0.035, 0.085)], 0.034, sides=5) for e in (-1, 1)), *(M.tube([(e * 0.030, 0.02, 0.036), (e * 0.045, 0.095, 0.024)], 0.040, sides=5) for e in (-1, 1)))
    block = box((-0.055, -0.055, 0), (0.055, 0.055, 0.110))
    duck = M.join(body([(-0.080, 0.008, 0.010, 0.085), (-0.03, 0.044, 0.036, 0.055), (0.04, 0.042, 0.036, 0.052), (0.065, 0.012, 0.012, 0.055)], 8), ball((0, 0.040, 0.115), (0.034,) * 3, 1), cone((0, 0.065, 0.112), (0, 0.110, 0.108), 0.016, 4), *(M.place(lathe([(0.026, -0.008), (0.026, 0.008)], 9), ROUND, (e * 0.045, y, 0.026)) for e in (-1, 1) for y in (-0.03, 0.045)))
    toys = [bear, duck, M.join(block, yaw(block * 0.8, 0.5, (0.01, 0, 0.110))), duck, walker(None, 1.15)]
    return still(*s), [troop(lambda k: toys[k % 5] * 1.1, 16, 0.86, z, 1.0, 9)]


def rollerskate():
    """One. The other is at the bottom of the hill already."""
    z = -0.52; s = []
    t = np.arange(20) * TAU / 20
    sole = lambda h, k=1.0: np.column_stack([(0.135 + 0.030 * np.sin(t)) * k * np.cos(t), 0.42 * k * np.sin(t) + 0.04, 0 * t + z + h])
    s += [outward(M.skin([sole(0.29), sole(0.34)])), box((-0.11, -0.36, z + 0.24), (0.11, -0.16, z + 0.30))]
    up = lambda h, y, a, b: np.column_stack([a * np.cos(t), y + b * np.sin(t), 0 * t + z + h])
    s += [outward(M.skin([sole(0.34, 0.98), up(0.42, 0.030, 0.140, 0.400), up(0.50, -0.020, 0.135, 0.330), up(0.57, -0.110, 0.125, 0.225), up(0.68, -0.165, 0.120, 0.165), up(0.84, -0.180, 0.128, 0.168), up(1.00, -0.180, 0.138, 0.180), up(1.03, -0.180, 0.146, 0.190), up(1.03, -0.180, 0.112, 0.150), up(0.90, -0.180, 0.105, 0.140)]))]
    s += [M.tube([(-0.075, y, h), (0.075, y + 0.012, h + 0.045)], 0.024, sides=5) for y, h in ((0.250, z + 0.475), (0.170, z + 0.520), (0.090, z + 0.570), (0.020, z + 0.640), (-0.005, z + 0.720), (-0.010, z + 0.800), (-0.005, z + 0.880))]
    s += [M.tube([(e * 0.01, 0.005, z + 0.925), (e * 0.090, 0.045, z + 0.985), (e * 0.125, 0.050, z + 0.925), (e * 0.020, 0.010, z + 0.915)], 0.020, sides=5) for e in (-1, 1)] + [M.tube([(0, 0.01, z + 0.92), (e * 0.055, 0.055, z + 0.85), (e * 0.085, 0.060, z + 0.77)], 0.018, sides=5) for e in (-1, 1)]
    for y in (-0.24, 0.27):
        s += [M.strut((-0.20, y, z + 0.115), (0.20, y, z + 0.115), 0.030, sides=6), profile([(y - 0.09, z + 0.30), (y + 0.09, z + 0.30), (y + 0.035, z + 0.10), (y - 0.035, z + 0.10)], 0.110)]
        s += [M.place(M.join(lathe([(0.080, -0.055), (0.113, -0.040), (0.113, 0.040), (0.080, 0.055)], 18), lathe([(0.034, -0.068), (0.034, 0.068)], 8)), ROUND, (e * 0.175, y, z + 0.115)) for e in (-1, 1)]
    s += [M.place(lathe([(0.055, -0.10), (0.070, 0.0)], 12), lean(-38, 0), (0, 0.45, z + 0.265))]
    for e in (-1, 1):                                                  # a wing at the ankle, in four feathers
        s += [M.tube([(e * 0.125, -0.20, z + 0.56 + 0.035 * j), (e * (0.22 + 0.02 * j), -0.32 - 0.02 * j, z + 0.60 + 0.085 * j), (e * (0.27 + 0.03 * j), -0.50 - 0.02 * j, z + 0.62 + 0.125 * j)], 0.030, 0.085, up=(0, 0, 1.0), sides=5, taper=lambda t: 0.6 + 1.2 * t * (1.2 - t)) for j in range(4)]
    s += [ring(0.98, 0.013, z, 60)]
    def skater(k):
        q = [M.join(*person(0.115, 0.050 + 0.03 * (k % 2), "cap" if k % 3 == 0 else None))]
        q += [M.tube([(0.020, 0, 0.125), (0.028, 0.035, 0.080), (0.022, 0.010, 0.030)], 0.026, sides=4), M.tube([(-0.020, 0, 0.125), (-0.040, -0.05, 0.085), (-0.060, -0.12, 0.060)], 0.026, sides=4)]
        q += [ball((x, y + d, h), (0.012, 0.012, 0.012), 0) for x, y, h in ((0.022, 0.010, 0.012), (-0.060, -0.125, 0.040)) for d in (-0.022, 0.022)]
        return M.join(*q) * 1.2
    return still(*s), [troop(skater, 15, 0.86, z, 1.0, 26)]


def skull():
    """Alas. No, nobody knew him, but somebody has been putting flowers in."""
    z = -0.60; s = []
    c = np.array([0, -0.06, z + 0.74])
    v, f = M.icosphere(3)
    p = v * np.array([0.415, 0.500, 0.420])                            # the dome, pressed in at the temples and the eyes
    for e in (-1, 1):
        d = np.linalg.norm((v - np.array([e * 0.40, 0.86, -0.30]) / np.linalg.norm([0.40, 0.86, 0.30])) * np.array([1.0, 0.8, 1.15]), axis=1)
        p = p * (1 - 0.42 * np.exp(-(d / 0.30) ** 4))[:, None]
        p[:, 0] -= e * 0.055 * np.exp(-np.linalg.norm((v - np.array([e * 0.95, 0.25, -0.15])) / 0.40, axis=1) ** 2)
    p[:, 2] = np.maximum(p[:, 2], -0.300)
    s += [outward(p[f]) + c]
    s += [M.tube([c + np.array([e * 0.045 + 0.150 * math.cos(b) * (1 if e > 0 else -1) + e * 0.115, 0.405 - 0.09 * abs(math.cos(b)) * (math.cos(b) > 0), -0.130 + 0.130 * math.sin(b)]) for b in np.arange(16) * TAU / 16], 0.078, sides=7, closed=True) for e in (-1, 1)]
    s += [M.tube([c + np.array(q) for q in ((e * 0.300, 0.270, -0.235), (e * 0.395, 0.120, -0.250), (e * 0.400, -0.060, -0.200))], 0.070, sides=7, taper=lambda t: 1.15 - 0.4 * t) for e in (-1, 1)]
    s += [M.tube([c + np.array(q) for q in ((0, 0.455, -0.060), (0, 0.500, -0.150))], 0.075, 0.055, sides=6), M.tube([c + np.array(q) for q in ((-0.055, 0.430, -0.330), (-0.062, 0.455, -0.250), (0, 0.490, -0.160), (0.062, 0.455, -0.250), (0.055, 0.430, -0.330))], 0.034, sides=5)]
    arch = lambda h, k=1.0: np.array([c + np.array([0.205 * k * math.cos(b), 0.140 + 0.300 * k * math.sin(b), h]) for b in np.linspace(-0.10, math.pi + 0.10, 15)])
    s += [M.tube(arch(-0.375), 0.095, 0.110, up=(0, 0, 1.0), sides=7), M.tube(arch(-0.615, 1.02), 0.090, 0.120, up=(0, 0, 1.0), sides=7)]
    s += [M.tube([c + np.array(q) for q in ((e * 0.215, 0.110, -0.620), (e * 0.300, -0.060, -0.560), (e * 0.330, -0.090, -0.380), (e * 0.335, -0.060, -0.240))], 0.085, 0.060, sides=7) for e in (-1, 1)]
    for h, g in ((-0.445, -1), (-0.545, 1)):
        s += [box((-0.024, -0.022, -0.040), (0.024, 0.022, 0.040)) @ np.array([[math.sin(b), -math.cos(b), 0], [math.cos(b), math.sin(b), 0], [0, 0, 1.0]]).T + c + np.array([0.208 * math.cos(b), 0.140 + 0.305 * math.sin(b), h]) for b in np.linspace(0.12, math.pi - 0.12, 11)]
    top = c + np.array([0, 0, 0.36])                                   # the flowers, out of the top
    for j in range(7):
        a = 2.39996 * j; tip = top + np.array([0.27 * math.sqrt(j / 6) * math.cos(a), 0.27 * math.sqrt(j / 6) * math.sin(a), 0.255 - 0.12 * j / 6])
        s += [M.tube([top + 0.15 * (tip - top) * np.array([1, 1, 0]), (top + tip) / 2 + np.array([0, 0, 0.03]), tip], 0.018, sides=4), ball(tip, (0.034, 0.034, 0.024), 1)]
        s += [ball((0, 0, 0), (0.046, 0.024, 0.010), 0) @ np.array([[math.cos(b), math.sin(b), 0], [-math.sin(b), math.cos(b), 0], [0, 0, 1.0]]) + tip + on(0.066, b, 0.004) for b in np.arange(6) * TAU / 6]
    s += [ring(0.98, 0.013, z, 60)]
    bird = lambda k: M.join(perched(), *(M.strut((e * 0.012, 0, 0.0), (e * 0.012, 0.004, -0.030), 0.007, sides=3) for e in (-1, 1))) + np.array([0, 0, 0.040])
    flower = M.join(M.strut((0, 0, 0), (0, 0, 0.15), 0.014, sides=4), ball((0, 0, 0.165), (0.026,) * 3, 0), *(ball(on(0.050, b, 0.165), (0.026, 0.026, 0.012), 0) for b in np.arange(6) * TAU / 6))
    return still(*s), [troop(lambda k: M.join(walker("witch" if k % 4 == 2 else None, 1.15), flower * 0.8 + np.array([0.04, 0.09, 0.12])) if k % 2 == 0 else bird(k) * 1.25, 16, 0.86, z, 1.0, 7)]


WORKING_NOTABLES = {k: within(f) for k, f in {"Rubberduck": rubberduck, "Gorillatower": gorillatower, "Burger": burger, "Digger": digger, "Nightbus": nightbus, "Drumkit": drumkit,
                                              "Anglerfish": anglerfish, "Hydrant": hydrant, "Armchair": armchair, "Pram": pram, "Rollerskate": rollerskate, "Skullgarden": skull}.items()}
