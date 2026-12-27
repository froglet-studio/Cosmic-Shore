"""TWELVE MORE NUCLEI made as those in inventions.py are, one nameable thing and its company: a helter-skelter, a typewriter, a rocking horse, a jack-in-the-box, a sphinx,
a peacock, a mousetrap, a rocket with the count at three, a bandstand, a dome with its telescope out, a trampoline and a seesaw."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import UP, walker
from .gatherings import cone
from .household import ball
from .pastimes import yaw
from .places import lathe, ring
from .processions import horse, lean, person, still, troop, within
from .roundabouts import ears, legs
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def mouse():
    """y forward, feet at nothing."""
    return M.join(body([(-0.075, 0.014, 0.014, 0.026), (-0.03, 0.036, 0.034, 0.036), (0.03, 0.030, 0.029, 0.038), (0.075, 0.016, 0.015, 0.036), (0.098, 0.005, 0.005, 0.034)], 7), *(M.place(lathe([(0.026, -0.004), (0.026, 0.004)], 7), UP, (e * 0.026, 0.044, 0.074)) for e in (-1, 1)),
                  M.tube([(0, -0.07, 0.026), (0.02, -0.13, 0.014), (-0.01, -0.18, 0.020), (0.01, -0.22, 0.012)], 0.008, sides=3))


def seated(hat=None, size=1.0):
    """Somebody sitting on the ground, y forward."""
    return M.join(*person(0.03, 0.015, hat), *(M.tube([(e * 0.020, 0, 0.035), (e * 0.022, 0.075, 0.060), (e * 0.022, 0.125, 0.010)], 0.024, sides=4) for e in (-1, 1))) * size


def bench(w=0.30):
    return M.join(box((-w / 2, -0.03, 0.055), (w / 2, 0.035, 0.070)), box((-w / 2, -0.045, 0.095), (w / 2, -0.035, 0.150)), *(box((e * w * 0.42 - 0.008, -0.04, 0), (e * w * 0.42 + 0.008, 0.03, 0.055)) for e in (-1, 1)), *(box((e * w * 0.42 - 0.008, -0.045, 0.070), (e * w * 0.42 + 0.008, -0.036, 0.095)) for e in (-1, 1)))


def helterskelter():
    """Four times round on a mat."""
    z = -0.86
    s = [lathe([(0.29, z), (0.26, z + 0.30), (0.17, z + 1.22), (0.17, z + 1.26)], 16), lathe([(0.27, z + 1.26), (0.27, z + 1.30)], 16), lathe([(0.24, z + 1.52), (0.02, z + 1.76)], 16), M.strut((0, 0, z + 1.75), (0, 0, z + 1.90), 0.012, sides=4), box((0.0, -0.004, z + 1.82), (0.12, 0.004, z + 1.89))]
    s += [M.strut(on(0.22, a, z + 1.29), on(0.20, a, z + 1.54), 0.018, sides=4) for a in np.arange(8) * TAU / 8] + [ring(0.262, 0.010, z + 1.38, 24)] + [cone(on(0.23, a, z + 1.52), on(0.25, a, z + 1.46), 0.030, 4) for a in np.arange(12) * TAU / 12]
    turns, n = 3.6, 92
    way = [(on(0.325 - 0.07 * q + (0.22 * max(0, 0.08 - q) / 0.08), 0.6 + TAU * turns * q, z + 0.05 + 1.24 * q ** 0.94)) for q in np.linspace(0, 1, n)]
    s += [M.tube(way, 0.125, 0.016, up=(0, 0, 1), sides=4)] + [M.tube([p + np.array([p[0], p[1], 0]) / np.hypot(p[0], p[1]) * e + np.array([0, 0, 0.030]) for p in way], 0.014, 0.050, up=(0, 0, 1), sides=4) for e in (0.062,)]
    for q in (0.16, 0.33, 0.47, 0.62, 0.78, 0.92):
        i = int(q * (n - 1)); p, d = way[i], way[i - 1] - way[i]
        s.append(yaw(M.join(seated("cap" if i % 2 else None, 0.92), box((-0.045, -0.05, 0.0), (0.045, 0.13, 0.012))), math.atan2(d[1], d[0]) - math.pi / 2, p + np.array([0, 0, 0.012])))
    s += [box((-0.055, -0.300, z), (0.055, -0.255, z + 0.22)), ring(0.62, 0.014, z, 44), ring(0.98, 0.014, z, 60)] + [yaw(M.join(*person(z + 1.32, 0.02)), a, on(0.17, a - math.pi / 2)) for a in (0.4, 2.6)]
    mat = lambda k: M.join(walker("cap" if k % 3 == 0 else None, 1.25), M.tube([(0.055, 0.03, 0.10), (0.060, 0.03, 0.25)], 0.045, sides=6))
    return still(*s), [troop(mat, 13, 0.80, z, 1.0, 9), troop(lambda k: walker("cap" if k % 2 else None, 1.15), 6, 0.54, z, 1.0, -11)]


def typewriter():
    """Dear Sir. The bell has gone and it is time to push the carriage back."""
    z = -0.42
    s = [outward(M.skin([np.array([(-w, a, h), (w, a, h), (w, b, h), (-w, b, h)]) for w, a, b, h in ((0.50, -0.52, 0.34, z), (0.50, -0.52, 0.34, z + 0.09), (0.47, -0.16, 0.33, z + 0.20), (0.44, -0.10, 0.31, z + 0.40))]))]
    for r in range(4):
        for k in range(10):
            p = np.array([-0.40 + 0.085 * k + 0.022 * r, -0.47 + 0.085 * r, z + 0.13 + 0.035 * r])
            s += [M.strut(p - np.array([0, 0, 0.07]), p, 0.011, sides=3), lathe([(0.030, 0), (0.030, 0.014)], 8) + p]
    s += [box((-0.22, -0.545, z + 0.085), (0.22, -0.515, z + 0.110))]
    s += [M.tube([(0.17 * math.cos(b), -0.02 + 0.03 * math.sin(b), z + 0.38), (0.12 * math.cos(b), 0.02, z + 0.44), (0.05 * math.cos(b), 0.10, z + 0.47)], 0.009, sides=3) for b in np.linspace(0.2, math.pi - 0.2, 15)]
    top = z + 0.52
    drum = M.place(lathe([(0.075, -0.56), (0.075, 0.56)], 14), np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]), (0, 0.16, top))
    s += [drum, *(M.place(lathe([(0.055, -0.03), (0.055, 0.03)], 10), np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]]), (e * 0.62, 0.16, top)) for e in (-1, 1)), box((-0.55, 0.22, z + 0.40), (0.55, 0.30, z + 0.46)), M.tube([(-0.56, 0.10, top + 0.02), (-0.66, 0.0, top + 0.10), (-0.70, -0.06, top + 0.11)], 0.022, sides=5)]
    page = [np.array([0, 0.16 + 0.082 * math.cos(b), top + 0.082 * math.sin(b)]) for b in np.linspace(-0.6, 1.9, 7)] + [np.array([0, 0.19 + 0.05 * q, top + 0.09 + 0.52 * q]) for q in np.linspace(0.05, 1, 5)]
    s += [outward(M.skin([np.array([p + (-0.31, 0, 0), p + (0.31, 0, 0), p + (0.31, 0.012, 0), p + (-0.31, 0.012, 0)]) for p in page[6:]]))]
    s += [box((-0.25, 0.180 + 0.05 * q, top + 0.09 + 0.52 * q), (-0.25 + L, 0.196 + 0.05 * q, top + 0.105 + 0.52 * q)) for q, L in zip(np.linspace(0.12, 0.90, 7), (0.30, 0.48, 0.44, 0.50, 0.46, 0.38, 0.22))]
    s += [M.place(lathe([(0.11, -0.012), (0.11, 0.012)], 14), None, (e * 0.24, 0.10, z + 0.43)) for e in (-1, 1)] + [ring(0.72, 0.012, z, 48), ring(0.96, 0.012, z, 60)]
    def letter(k):
        return M.place(M.join(box((-0.075, -0.052, -0.005), (0.075, 0.052, 0.005)), M.strut((-0.072, 0.050, 0.007), (0, -0.008, 0.007), 0.008, sides=3), M.strut((0.072, 0.050, 0.007), (0, -0.008, 0.007), 0.008, sides=3)), lean(24 * math.sin(2 * k), 30 * math.cos(3 * k)))
    return still(*s), [troop(letter, 13, 0.86, 0.22, 1.15, 13, lean(10, 12), hop=0.12), troop(lambda k: walker("cap" if k % 2 else None, 1.2), 11, 0.84, z, 1.0, -8)]


def rockinghorse():
    """There and back, all afternoon."""
    z = -0.56
    big = M.join(*horse(False)) * 2.25
    bow = lambda x: [(x, 0.86 * math.sin(b), 0.98 - 0.98 * math.cos(b) + 0.02) for b in np.linspace(-0.82, 0.82, 17)]
    toy = [big + np.array([0, -0.06, 0.13])] + [M.tube(bow(e * 0.19), 0.045, 0.060, sides=4) for e in (-1, 1)] + [M.strut((-0.20, y, h), (0.20, y, h), 0.040, sides=5) for y, h in ((-0.40, 0.145), (-0.14, 0.05), (0.14, 0.05), (0.40, 0.145))]
    toy += [M.strut((e * 0.07, y, 0.17), (e * 0.17, 1.2 * y, 0.09), 0.030, sides=4) for e in (-1, 1) for y in (-0.28, 0.20)]
    toy += [M.place(M.join(*person(0.0, 0.05, "cap"), *(M.tube([(e * 0.03, 0, 0.0), (e * 0.082, 0.04, -0.03), (e * 0.080, 0.02, -0.12)], 0.026, sides=4) for e in (-1, 1))) * 1.7, None, (0, -0.06, 0.735)), M.tube([(0, 0.06, 0.82), (0, 0.24, 0.84), (0, 0.38, 0.86)], 0.010, sides=3), box((-0.09, -0.15, 0.715), (0.09, 0.04, 0.735))]
    s = [M.place(M.join(*toy), lean(-5, 0), (0, 0.03, z)), ring(0.76, 0.014, z, 48), ring(0.99, 0.014, z, 60)]
    small = lambda k: M.join(M.join(*horse(k % 2 == 0)) * 0.62 + np.array([0, 0, 0.022]), *(M.tube([(e * 0.032, 0.20 * math.sin(b), 0.24 - 0.24 * math.cos(b) + 0.012) for b in np.linspace(-0.9, 0.9, 9)], 0.014, 0.018, sides=4) for e in (-1, 1)))
    return still(*s), [troop(lambda k: M.place(small(k), lean(12 * math.sin(2.1 * k), 0)), 11, 0.80, z, 1.15, 12)]


def jackinthebox():
    """Everybody knew."""
    z = -0.80
    s = [box((-0.31, -0.31, z), (0.31, -0.285, z + 0.52)), box((-0.31, 0.285, z), (0.31, 0.31, z + 0.52)), box((-0.31, -0.285, z), (-0.285, 0.285, z + 0.52)), box((0.285, -0.285, z), (0.31, 0.285, z + 0.52)), box((-0.29, -0.29, z), (0.29, 0.29, z + 0.03))]
    s += [M.place(box((-0.31, 0, 0), (0.31, 0.62, 0.025)), lean(118, 0), (0, 0.31, z + 0.52))]
    for k in range(4):
        a = k * math.pi / 2
        star = [on(0.13 if i % 2 == 0 else 0.055, i * TAU / 10 + math.pi / 2) for i in range(10)]
        s += [yaw(M.place(outward(M.slab(np.array(star)[:, :2], 0.022)), np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]])) + np.array([0.318, 0, z + 0.26]), a), yaw(box((-0.31, -0.325, z + 0.48), (0.31, -0.305, z + 0.52)), a), yaw(box((-0.31, -0.325, z), (0.31, -0.305, z + 0.04)), a)]
    spring = [(0.17 * math.cos(b) + 0.06 * math.sin(b / 14), 0.17 * math.sin(b), z + 0.03 + 0.0235 * b) for b in np.linspace(0, TAU * 6.2, 118)]
    s += [M.tube(spring, 0.030, sides=4)]
    t = z + 0.94; c = np.array([0.02, 0, t])
    s += [lathe([(0.21, 0), (0.22, 0.03), (0.13, 0.20), (0.07, 0.24)], 14) + c, *(cone(c + on(0.13, a, 0.225), c + on(0.27, a, 0.150), 0.060, 4) for a in np.arange(9) * TAU / 9), ball(c + (0, 0, 0.38), (0.150, 0.150, 0.160), 2), ball(c + (0, -0.155, 0.37), (0.040,) * 3, 1), *(ball(c + (e * 0.058, -0.132, 0.43), (0.024,) * 3, 1) for e in (-1, 1)), M.tube([c + (x, -0.146 + 0.9 * x * x, 0.295 + 2.6 * x * x) for x in np.linspace(-0.085, 0.085, 9)], 0.018, sides=4)]
    for e, h in ((-1, 0.0), (0, 0.10), (1, 0.0)):
        tip = c + (e * 0.27, 0.02, 0.60 + h if e else 0.80)
        s += [M.tube([c + (e * 0.06, 0, 0.47), c + (e * 0.15, 0.01, 0.62 + 0.10 * (e == 0)), tip], 0.15, sides=7, taper=lambda q: 1.0 - 0.80 * q), ball(tip, (0.034,) * 3, 1)]
    s += [M.tube([c + (e * 0.12, 0, 0.15), c + (e * 0.27, -0.03, 0.08), c + (e * 0.36, -0.05, 0.24)], 0.062, sides=6) for e in (-1, 1)] + [ball(c + (e * 0.37, -0.05, 0.27), (0.045,) * 3, 1) for e in (-1, 1)]
    s += [M.strut((0.31, 0, z + 0.26), (0.40, 0, z + 0.26), 0.028, sides=5), M.strut((0.40, 0, z + 0.26), (0.40, 0, z + 0.40), 0.024, sides=5), ball((0.40, 0, z + 0.41), (0.036,) * 3, 1), ring(0.56, 0.014, z, 44), ring(0.98, 0.014, z, 60)]
    jump = lambda k: M.join(*person(0.115, -0.03 if k % 2 else 0.02, None if k % 3 else "cap"), *(M.tube([(e * 0.026, 0.09, 0.20), (e * 0.060, 0.07, 0.29), (e * 0.055, 0.03, 0.35)], 0.016, sides=3) for e in (-1, 1)), *(M.tube([(e * 0.020, 0, 0.12), (e * 0.035, 0.03, 0.06), (e * 0.030, -0.03, 0.012)], 0.024, sides=4) for e in (-1, 1)))
    return still(*s), [troop(jump, 13, 0.76, z, 1.25, 9)]


def sphinx():
    """It has a question and it can wait."""
    z = -0.44
    s = [box((-0.27, -0.66, z), (0.27, 0.56, z + 0.10)), box((-0.23, -0.60, z + 0.10), (0.23, 0.18, z + 0.14))]
    y = z + 0.14
    s += [body([(-0.58, 0.13, 0.10, y + 0.12), (-0.46, 0.20, 0.17, y + 0.17), (-0.22, 0.17, 0.155, y + 0.16), (0.02, 0.18, 0.18, y + 0.20), (0.16, 0.15, 0.17, y + 0.26), (0.20, 0.10, 0.12, y + 0.28)], 10)]
    s += [M.join(body([(-0.02, 0.050, 0.050, y + 0.05), (0.40, 0.046, 0.044, y + 0.044), (0.52, 0.052, 0.040, y + 0.040), (0.55, 0.036, 0.028, y + 0.034)], 7) + np.array([e * 0.13, -0.04, -0.04]), *(M.strut((e * 0.13 + d, 0.44, y + 0.008), (e * 0.13 + d, 0.515, y + 0.004), 0.018, sides=3) for d in (-0.022, 0, 0.022)), body([(-0.58, 0.05, 0.05, y + 0.05), (-0.40, 0.075, 0.12, y + 0.13), (-0.28, 0.055, 0.055, y + 0.05), (-0.14, 0.040, 0.034, y + 0.034)], 7) + np.array([e * 0.17, 0, -0.01])) for e in (-1, 1)]
    h = np.array([0, 0.15, y + 0.56])
    s += [ball(h, (0.105, 0.110, 0.135), 2), M.strut(h + (0, 0.01, -0.22), h + (0, 0.01, -0.08), 0.13, sides=8), ball(h + (0, 0.112, -0.015), (0.020, 0.024, 0.034), 1), M.strut(h + (-0.034, 0.100, -0.068), h + (0.034, 0.100, -0.068), 0.014, sides=4), M.strut(h + (0, 0.10, -0.12), h + (0, 0.125, -0.25), 0.036, 0.030, sides=5)] + [M.strut(h + (e * 0.022, 0.104, 0.035), h + (e * 0.070, 0.086, 0.035), 0.018, sides=4) for e in (-1, 1)]
    cloth = [np.array([(-w, -0.07, q), (-w * 0.92, 0.055, q), (-w * 0.55, 0.075, q), (-w * 0.55, 0.045, q), (-0.4 * w, -0.09, q)]) for w, q in ((0.215, -0.27), (0.225, -0.12), (0.165, 0.08), (0.09, 0.17))]
    s += [outward(M.skin([c * (e, 1, 1) + h for c in cloth])) for e in (-1, 1)] + [ball(h + (0, -0.01, 0.10), (0.115, 0.10, 0.075), 1), M.tube([h + (0, 0.095, 0.115), h + (0, 0.125, 0.165), h + (0, 0.105, 0.21), h + (0, 0.13, 0.235)], 0.020, sides=5)]
    s += [M.tube([(0.10, -0.60, y + 0.08), (0.28, -0.56, y + 0.03), (0.27, -0.36, y + 0.03), (0.24, -0.28, y + 0.05)], 0.030, sides=5), ring(0.76, 0.013, z, 48), ring(0.99, 0.013, z, 60)]
    s += [outward(M.skin([np.array([(px - w, py - w, z + q), (px + w, py - w, z + q), (px + w, py + w, z + q), (px - w, py + w, z + q)]) for w, q in ((r, 0), (0.75 * r, 0.27 * r), (0.71 * r, 0.27 * r), (0.46 * r, 0.62 * r), (0.42 * r, 0.62 * r), (0.02, 1.2 * r))])) for px, py, r in ((0.50, -0.42, 0.17), (-0.52, -0.38, 0.13), (-0.50, 0.12, 0.09))]
    camel = M.join(body([(-0.13, 0.026, 0.030, 0.205), (-0.03, 0.050, 0.050, 0.205), (0.08, 0.044, 0.046, 0.205), (0.13, 0.022, 0.026, 0.215)], 8), ball((0, -0.015, 0.262), (0.034, 0.052, 0.048), 1), M.tube([(0, 0.12, 0.21), (0, 0.185, 0.195), (0, 0.215, 0.27), (0, 0.225, 0.335)], 0.036, sides=6, taper=lambda t: 1.2 - 0.4 * t), body([(0.205, 0.018, 0.020, 0.345), (0.245, 0.022, 0.022, 0.345), (0.295, 0.014, 0.014, 0.335)], 7), *ears(0.205, 0.355, 0.014, 0.024, 0.008, 3), *legs(((0.095, -0.095), 0.030), 0.19, 0.008, 0.026, 0.030), M.tube([(0, -0.13, 0.21), (0, -0.16, 0.12)], 0.010, sides=3))
    rider = M.join(*person(0.285, 0.02, None))
    return still(*s), [troop(lambda k: M.join(camel, rider) if k % 2 == 0 else camel, 10, 0.84, z, 0.88, 9)]


def peacock():
    """He has been standing like that since Tuesday. They have seen it."""
    z = -0.66
    s = []
    for row, (n, r, w, off) in enumerate(((17, 1.18, 0.052, 0), (14, 0.94, 0.046, 0.5), (11, 0.70, 0.040, 0), (8, 0.48, 0.034, 0.5))):
        for k in range(n):
            a = math.pi * (0.03 + 0.94 * (k + 0.5 * (off > 0)) / (n - (0 if off else 1)))
            if a > math.pi * 0.98: continue
            d = np.array([math.cos(a), 0.0, math.sin(a)]); o = np.array([0, 0.03 + 0.030 * row, z + 0.32]); tip = o + d * r + np.array([0, 0.10 * (r / 1.18) ** 2, 0])
            s += [M.tube([o + d * 0.08, 0.5 * (o + tip) + np.array([0, -0.02, 0]), tip], 0.013, sides=3), blade(o + d * 0.35 * r + np.array([0, 0.035 * (r / 1.18) ** 2, 0]), tip - d * 0.03, 0.62 * w, (0, 0, 0), np.cross(d, (0, 1.0, 0)), 0.006, 5), M.place(outward(M.slab(np.column_stack([w * np.cos(np.arange(9) * TAU / 9), 1.45 * w * np.sin(np.arange(9) * TAU / 9)]), 0.012)), np.column_stack([np.cross(d, (0, 1.0, 0)), (0, -1.0, 0), d]), tip), ball(tip + np.array([0, -0.010, 0]) + d * 0.010, (0.40 * w, 0.016, 0.45 * w), 0)]
    bird = M.join(body([(-0.17, 0.040, 0.040, 0.31), (-0.08, 0.090, 0.085, 0.285), (0.04, 0.095, 0.095, 0.290), (0.13, 0.060, 0.070, 0.340), (0.16, 0.036, 0.045, 0.38)], 9), M.tube([(0, 0.12, 0.35), (0, 0.185, 0.46), (0, 0.165, 0.60), (0, 0.185, 0.69)], 0.066, sides=7, taper=lambda t: 1.25 - 0.55 * t), ball((0, 0.200, 0.715), (0.034, 0.046, 0.036), 1), cone((0, 0.235, 0.712), (0, 0.300, 0.695), 0.017, 4), *(M.join(M.strut((0, 0.19, 0.745), (0.020 * j, 0.175, 0.825), 0.005, sides=3), ball((0.020 * j, 0.175, 0.832), (0.011,) * 3, 0)) for j in (-2, -1, 0, 1, 2)), *(M.join(M.tube([(e * 0.045, 0.02, 0.22), (e * 0.045, 0.00, 0.11), (e * 0.045, 0.02, 0.008)], 0.018, sides=4), *(M.strut((e * 0.045, 0.01, 0.008), (e * 0.045 + d, 0.075, 0.005), 0.010, sides=3) for d in (-0.03, 0, 0.03))) for e in (-1, 1)))
    s += [M.place(bird * 1.12, np.diag([-1.0, -1.0, 1.0]), (0, 0.0, z))] + [ring(0.48, 0.013, z, 40), ring(0.92, 0.013, z, 60)]
    hen = lambda k: M.join(body([(-0.16, 0.012, 0.018, 0.155), (-0.06, 0.044, 0.044, 0.140), (0.04, 0.044, 0.046, 0.142), (0.09, 0.020, 0.026, 0.170)], 8), M.tube([(0, 0.07, 0.165), (0, 0.105, 0.225), (0, 0.10, 0.285)], 0.030, sides=5), ball((0, 0.110, 0.300), (0.020, 0.026, 0.021), 1), cone((0, 0.13, 0.298), (0, 0.170, 0.288), 0.010, 4), *(M.strut((0, 0.10, 0.315), (0.012 * j, 0.090, 0.350), 0.005, sides=3) for j in (-1, 0, 1)), *(M.tube([(e * 0.020, 0, 0.11), (e * 0.020, -0.012, 0.055), (e * 0.020, e * 0.02, 0.004)], 0.010, sides=3) for e in (-1, 1)))
    return still(*s), [troop(hen, 11, 0.70, z, 1.05, 9)]


def mousetrap():
    """They have had the cheese off it twice."""
    z = -0.36
    s = [box((-0.32, -0.60, z), (0.32, 0.60, z + 0.060))]; t = z + 0.06
    s += [M.tube([(0.050 * math.cos(b), 0, 0.050 * math.sin(b)) + np.array([x, 0, t + 0.055]) for b, x in zip(np.linspace(0, TAU * 6, 54), np.linspace(e * 0.08, e * 0.25, 54))], 0.018, sides=4) for e in (-1, 1)] + [M.strut((-0.29, 0, t + 0.055), (0.29, 0, t + 0.055), 0.022, sides=5)]
    a = math.radians(62); tip = np.array([0, -0.50 * math.cos(a), t + 0.055 + 0.50 * math.sin(a)])
    s += [M.tube([(-0.26, 0, t + 0.055), tip + (-0.26, 0, 0), tip + (0.26, 0, 0), (0.26, 0, t + 0.055)], 0.026, sides=5), M.strut((0, -0.56, t + 0.02), (0.0, 0.18, t + 0.075), 0.016, sides=4), box((-0.05, -0.58, t), (0.05, -0.53, t + 0.035)), box((-0.12, 0.16, t), (0.12, 0.40, t + 0.020))]
    wedge = np.array([(-0.17, 0.0), (0.17, -0.10), (0.17, 0.10)])
    c = np.array([0.0, 0.29, t + 0.02])
    s += [M.place(outward(M.slab(wedge, 0.19)), UP, c + (0, 0, 0.095)), *(ball(c + p, (r,) * 3, 1) for p, r in (((0.172, -0.03, 0.08), 0.030), ((0.172, 0.045, 0.13), 0.022), ((0.04, -0.066, 0.12), 0.028), ((0.09, -0.02, 0.19), 0.028)))]
    m = mouse()
    s += [yaw(m * 1.5, 2.5, (0.20, 0.52, t)), yaw(m * 1.5, -2.2, (-0.22, 0.50, t)), M.place(m * 1.35, lean(28, 0), (-0.02, 0.21, t + 0.225)), yaw(m * 1.4, 1.2, (0.17, -0.30, t)), ring(0.68, 0.013, z, 48), ring(0.98, 0.013, z, 60)]
    lookout = M.join(M.place(m * 1.4, lean(66, 0), (0, 0.0, 0.10)))
    s += [yaw(lookout, 0.3, (-0.18, -0.42, t))]
    bit = M.place(outward(M.slab(wedge * 0.42, 0.07)), UP, (0, 0.0, 0.165))
    return still(*s), [troop(lambda k: M.join(m * 1.45, bit) if k % 2 == 0 else m * 1.3, 13, 0.80, z, 1.0, 15), troop(lambda k: m * 0.8, 9, 0.62, z, 1.0, -20)]


def countdown():
    """Three."""
    z = -0.90
    s = [lathe([(0.30, z), (0.28, z + 0.07)], 18), lathe([(0.050, z + 0.13), (0.075, z + 0.20), (0.115, z + 0.24), (0.125, z + 0.55), (0.125, z + 1.05), (0.105, z + 1.10), (0.100, z + 1.34), (0.060, z + 1.55), (0.012, z + 1.72)], 14), ring(0.128, 0.016, z + 0.60, 20), ring(0.128, 0.016, z + 0.98, 20), ring(0.106, 0.014, z + 1.33, 18), M.strut((0, 0, z + 1.71), (0, 0, z + 1.82), 0.010, sides=4)]
    s += [yaw(outward(M.skin([np.array([(0.10, e * 0.010, z + 0.22), (0.27, e * 0.008, z + 0.08), (0.28, e * 0.008, z + 0.20), (0.115, e * 0.010, z + 0.46)]) for e in (-1, 1)])), a) for a in np.arange(4) * TAU / 4 + 0.4] + [ball(on(0.122, -math.pi / 2, z + q), (0.030, 0.014, 0.030), 1) for q in (0.75, 0.86)]
    g = np.array([0.36, 0, 0]); w = 0.075
    s += [M.strut(g + (a * w, b * w, z), g + (a * w, b * w, z + 1.45), 0.018, sides=4) for a in (-1, 1) for b in (-1, 1)] + [M.strut(g + (p[0] * w, p[1] * w, z + 0.145 * k), g + (q[0] * w, q[1] * w, z + 0.145 * (k + 1)), 0.010, sides=3) for k in range(10) for p, q in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]
    s += [M.join(box((0.12, -0.030, z + q), (0.30, 0.030, z + q + 0.018)), M.strut((0.13, 0.025, z + q + 0.075), (0.30, 0.025, z + q + 0.075), 0.008, sides=3)) for q in (0.52, 0.92, 1.24)] + [M.join(M.strut(g + (0, 0, z + 1.45), g + (0, 0, z + 1.58), 0.018, sides=4), M.strut(g + (0.10, 0, z + 1.55), g + (-0.28, 0, z + 1.55), 0.022, sides=4))]
    s += [yaw(M.join(*person(0.0, 0.03)), math.pi / 2, (0.24, 0, z + 0.96))]
    s += [ball(on(r, a, z + 0.09 + 0.03 * math.sin(5 * a)), (q,) * 3, 1) for k, a in enumerate(np.arange(11) * TAU / 11) for r, q in ((0.22 + 0.05 * (k % 2), 0.075 - 0.015 * (k % 3)),)]
    clock = M.join(box((-0.14, -0.018, 0.14), (0.14, 0.018, 0.40)), M.strut((0, 0, 0), (0, 0, 0.14), 0.024, sides=4), *(M.strut((x0, -0.026, h0), (x1, -0.026, h1), 0.024, sides=4) for x0, h0, x1, h1 in ((-0.05, 0.36, 0.05, 0.36), (-0.03, 0.27, 0.05, 0.27), (-0.05, 0.18, 0.05, 0.18), (0.05, 0.18, 0.05, 0.36))))
    s += [clock + np.array([-0.10, -0.46, z]), ring(0.62, 0.014, z, 44), ring(0.98, 0.014, z, 60)]
    def looker(k):
        if k % 4 == 3: return M.join(M.join(*(M.strut((0, 0, 0.17), on(0.07, a, 0), 0.010, sides=3) for a in np.arange(3) * TAU / 3)), box((-0.022, -0.045, 0.17), (0.022, 0.035, 0.215)), M.strut((0, 0.03, 0.192), (0, 0.075, 0.205), 0.028, sides=6))
        return M.join(*person(0.115, -0.02, "cap" if k % 2 else None), *(M.tube([(e * 0.020, 0, 0.12), (e * 0.022, 0.0, 0.06), (e * 0.024, 0, 0.006)], 0.024, sides=4) for e in (-1, 1)), *([M.tube([(0.026, 0.0, 0.205), (0.055, 0.05, 0.27), (0.06, 0.07, 0.33)], 0.015, sides=3)] if k % 3 == 0 else []))
    inwards = lambda k: yaw(looker(k), math.pi / 2)
    rail = [ring(0.70, 0.010, z + 0.09, 52)] + [M.strut(on(0.70, a, z), on(0.70, a, z + 0.10), 0.010, sides=3) for a in np.arange(26) * TAU / 26]
    return still(*s, *rail), [troop(inwards, 17, 0.80, z, 1.25, 5), troop(lambda k: yaw(looker(2 * k), math.pi / 2), 14, 0.93, z, 1.2, -4)]


def bandstand():
    """Sunday, three o'clock. They know four tunes."""
    z = -0.62; n = 8
    s = [lathe([(0.47, z), (0.47, z + 0.06)], n), lathe([(0.42, z + 0.06), (0.42, z + 0.14)], n)]; f = z + 0.14
    s += [M.strut(on(0.385, a, f), on(0.385, a, f + 0.56), 0.024, sides=5) for a in np.arange(n) * TAU / n] + [ring(0.385, 0.016, f + 0.13, n), ring(0.40, 0.024, f + 0.55, n, 0.034)] + [M.strut(on(0.385, a, f), on(0.385, a, f + 0.13), 0.008, sides=3) for a in np.arange(40) * TAU / 40]
    s += [M.tube([on(0.385, a + e * 0.02, f + 0.42), on(0.30 + 0.05, a + e * 0.18, f + 0.52), on(0.37, a + e * 0.32, f + 0.54)], 0.013, sides=3) for a in np.arange(n) * TAU / n for e in (-1, 1)]
    s += [lathe([(0.47, f + 0.57), (0.36, f + 0.68), (0.20, f + 0.80), (0.09, f + 0.94), (0.075, f + 0.94), (0.075, f + 1.01), (0.10, f + 1.02), (0.015, f + 1.16)], 16), ball((0, 0, f + 1.18), (0.026,) * 3, 1)] + [M.tube([on(0.475, a, f + 0.575), on(0.365, a, f + 0.69), on(0.205, a, f + 0.81), on(0.095, a, f + 0.945)], 0.014, sides=3) for a in np.arange(16) * TAU / 16] + [cone(on(0.465, a, f + 0.575), on(0.470, a, f + 0.525), 0.026, 4) for a in np.arange(32) * TAU / 32]
    stand = M.join(*(M.strut((0, 0, 0.02), on(0.04, a, 0), 0.007, sides=3) for a in np.arange(3) * TAU / 3), M.strut((0, 0, 0), (0, 0, 0.15), 0.008, sides=3), M.place(box((-0.045, -0.004, -0.03), (0.045, 0.004, 0.03)), lean(-25, 0), (0, 0, 0.17)))
    horn = M.join(M.tube([(0, 0.075, 0.215), (0, 0.13, 0.215), (0, 0.17, 0.215)], 0.014, sides=5), lathe([(0.008, 0), (0.014, 0.03), (0.040, 0.055)], 8) @ UP.T + np.array([0, 0.165, 0.215]))
    tuba = M.join(M.tube([(0.03, 0.05, 0.20), (0.05, 0.07, 0.10), (0.0, 0.08, 0.075), (-0.045, 0.07, 0.12), (-0.05, 0.06, 0.24)], 0.030, sides=6, taper=lambda t: 0.5 + 0.8 * t), lathe([(0.020, 0), (0.030, 0.04), (0.070, 0.085)], 10) + np.array([-0.05, 0.06, 0.23]))
    drum = M.join(M.place(lathe([(0.085, -0.035), (0.085, 0.035)], 12), UP, (0, 0.12, 0.17)), M.strut((0, 0.10, 0.01), (0, 0.13, 0.09), 0.012, sides=3))
    for k, thing in enumerate((horn, tuba, horn, drum, horn, tuba, horn)):
        a = 0.4 + TAU * k / 7
        s += [yaw(M.join(walker("cap", 1.05), thing), a - math.pi / 2, on(0.20, a, f))] + ([yaw(stand, a - math.pi / 2, on(0.335, a, f))] if k % 2 == 0 else [])
    s += [M.join(*person(0.115, 0.0), *(M.tube([(e * 0.03, 0, 0.205), (e * 0.075, 0.03, 0.25), (e * 0.07, 0.04, 0.31)], 0.015, sides=3) for e in (-1, 1)), *(M.strut((e * 0.02, 0, 0), (e * 0.02, 0, 0.12), 0.024, sides=4) for e in (-1, 1)), M.strut((0.07, 0.04, 0.31), (0.08, 0.06, 0.39), 0.006, sides=3), box((-0.045, -0.045, -0.03), (0.045, 0.045, 0.0))) + np.array([0, 0, f + 0.03])]
    s += [box((-0.09, -0.58, z), (0.09, -0.44, z + 0.045)), box((-0.09, -0.53, z + 0.045), (0.09, -0.42, z + 0.09)), ring(0.62, 0.013, z, 44), ring(0.98, 0.013, z, 60)]
    pair = lambda k: M.join(yaw(walker(None, 1.2, 0.03), 0, (0, -0.062, 0)), yaw(walker("cap", 1.25, 0.03), math.pi, (0, 0.062, 0)))
    return still(*s), [troop(lambda k: yaw(pair(k), 0.9 * k), 12, 0.80, z, 1.0, 13)]


def stargazers():
    """There is a queue, because there is only the one eyepiece."""
    z = -0.60
    s = [lathe([(0.50, z), (0.50, z + 0.05)], 20), lathe([(0.44, z + 0.05), (0.44, z + 0.36), (0.47, z + 0.37), (0.47, z + 0.40)], 20)]; f = z + 0.40
    dome = lambda t, p: (0.43 * math.cos(p) * math.cos(t), 0.43 * math.cos(p) * math.sin(t), f + 0.43 * math.sin(p))
    gap = 0.36
    for lo, hi in ((math.pi / 2 + gap, 3 * math.pi / 2 - gap), (-math.pi / 2 + gap, math.pi / 2 - gap)):
        t = np.linspace(lo, hi, 13)
        outer = [np.array([dome(a, p) for a in t]) for p in np.linspace(0, 1.02, 7)]
        s += [outward(M.skin([np.vstack([r, ((r - (0, 0, f)) * 0.95 + (0, 0, f))[::-1]]) for r in outer]))]
        s += [M.tube([np.array(dome(a, p)) * 1.0 for p in np.linspace(0, 1.02, 7)], 0.016, sides=3) for a in t[::3]] + [M.tube([dome(a, 0.02) for a in t], 0.024, sides=4)]
    tube = M.join(lathe([(0.105, -0.34), (0.105, 0.16), (0.125, 0.17), (0.125, 0.52), (0.140, 0.53), (0.140, 0.57)], 14), lathe([(0.045, -0.46), (0.045, -0.34)], 10), M.strut((0.135, 0, -0.25), (0.135, 0, 0.12), 0.034, sides=6), ring(0.110, 0.018, -0.10, 16))
    s += [M.place(tube, lean(-52, 0), (0, 0.06, f + 0.20)), M.strut((0, 0.06, z + 0.36), (0, 0.06, f + 0.12), 0.08, sides=8), *(M.strut((e * 0.14, 0.06, f - 0.03), (e * 0.13, 0.06, f + 0.22), 0.030, sides=5) for e in (-1, 1))]
    s += [yaw(box((-0.055, -0.455, z + 0.05), (0.055, -0.435, z + 0.24)), 0), *(yaw(box((-0.040, 0.435, z + 0.17), (0.040, 0.452, z + 0.27)), a) for a in np.arange(1, 8) * TAU / 8 + math.pi)]
    s += [ring(0.64, 0.013, z, 44), ring(0.98, 0.013, z, 60)]
    star = lambda r, p: M.place(outward(M.slab(np.array([on(r if i % 2 == 0 else 0.42 * r, i * TAU / 10)[:2] for i in range(10)]), 0.25 * r)), None, p)
    globe = lambda k: [star(0.052, (0, 0, 0)), star(0.036, (0, 0, 0)), M.join(ball((0, 0, 0), (0.050,) * 3, 1), M.place(ring(0.085, 0.010, 0, 20, 0.004), lean(24, 12))), star(0.045, (0, 0, 0)), outward(M.slab(np.array([(0.07 * math.cos(b), 0.07 * math.sin(b)) for b in np.linspace(0.9, TAU - 0.9, 13)] + [(0.018 + 0.055 * math.cos(b), 0.055 * math.sin(b)) for b in np.linspace(TAU - 1.25, 1.25, 11)]), 0.024))][k % 5]
    def person_(k):
        if k % 5 == 4: return M.join(*(M.strut((0, 0, 0.16), on(0.08, a, 0), 0.010, sides=3) for a in np.arange(3) * TAU / 3), M.strut((0, -0.07, 0.10), (0, 0.13, 0.27), 0.040, sides=7), M.strut((0, -0.10, 0.075), (0, -0.07, 0.10), 0.020, sides=5))
        return walker("cap" if k % 2 else None, 1.2)
    return still(*s), [troop(person_, 15, 0.80, z, 1.0, 6), troop(globe, 15, 0.74, 0.46, 1.0, 11, lean(9, -12), hop=0.13)]


def trampoline():
    """One at a time, it says."""
    z = -0.60; h = z + 0.26
    s = [ring(0.55, 0.050, h, 44), lathe([(0.45, h - 0.045), (0.45, h - 0.035)], 28)] + [M.strut(on(0.45, a, h - 0.04), on(0.535, a, h), 0.010, sides=3) for a in np.arange(44) * TAU / 44] + [M.tube([on(0.55, a - 0.13, h), on(0.57, a - 0.10, z + 0.03), on(0.57, a + 0.10, z + 0.03), on(0.55, a + 0.13, h)], 0.028, sides=5) for a in np.arange(8) * TAU / 8] + [M.strut(on(0.57, a, z), on(0.57, a, z + 0.74), 0.018, sides=5) for a in np.arange(8) * TAU / 8 + 0.39] + [ring(0.57, 0.010, z + 0.73, 40)]
    leap = {
        "star": lambda: M.join(ball((0, 0, 0.17), (0.036,) * 3, 1), M.strut((0, 0, 0), (0, 0, 0.12), 0.055, sides=6), *(M.tube([(e * 0.02, 0, 0.11), (e * 0.09, 0, 0.16), (e * 0.15, 0, 0.21)], 0.018, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.015, 0, 0.0), (e * 0.07, 0, -0.07), (e * 0.12, 0, -0.14)], 0.024, sides=4) for e in (-1, 1))),
        "tuck": lambda: M.join(ball((0, 0.04, 0.13), (0.036,) * 3, 1), M.tube([(0, 0.02, 0.09), (0, -0.05, 0.05), (0, -0.04, -0.03)], 0.058, sides=6), *(M.tube([(e * 0.022, -0.04, -0.03), (e * 0.024, 0.07, 0.03), (e * 0.024, 0.02, -0.06)], 0.026, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.03, 0.0, 0.08), (e * 0.042, 0.06, 0.03), (e * 0.036, 0.06, -0.02)], 0.016, sides=4) for e in (-1, 1))),
        "pike": lambda: M.join(ball((0, 0.02, 0.17), (0.036,) * 3, 1), M.strut((0, 0, 0), (0, 0.01, 0.12), 0.055, sides=6), *(M.tube([(e * 0.022, 0, 0.0), (e * 0.03, 0.10, 0.02), (e * 0.034, 0.20, 0.03)], 0.025, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.03, 0.0, 0.11), (e * 0.036, 0.09, 0.09), (e * 0.036, 0.17, 0.055)], 0.016, sides=4) for e in (-1, 1)))}
    for (x, y, q), name, t, a in (((0.0, 0.05, 1.30), "star", 0, 0.2), ((-0.24, -0.12, 0.92), "tuck", 60, 1.4), ((0.23, 0.13, 0.80), "pike", -20, 2.5), ((0.20, -0.22, 0.52), "star", 25, -0.6), ((-0.18, 0.24, 0.46), "tuck", -110, 0.0)):
        s += [M.place(leap[name]() * 1.55, yaw(np.eye(3)[None], a)[0].T @ lean(t, 0), (x, y, z + q))]
    s += [M.strut((e * 0.07, -0.80, z), (e * 0.07, -0.60, h), 0.018, sides=4) for e in (-1, 1)] + [M.strut((-0.07, -0.80 + 0.2 * q, z + 0.26 * q), (0.07, -0.80 + 0.2 * q, z + 0.26 * q), 0.014, sides=4) for q in (0.25, 0.5, 0.75)] + [ring(0.72, 0.013, z, 48), ring(0.98, 0.013, z, 60)]
    dog = M.join(body([(-0.08, 0.020, 0.020, 0.075), (0.0, 0.028, 0.028, 0.078), (0.06, 0.026, 0.028, 0.085)], 7), ball((0, 0.095, 0.115), (0.024, 0.030, 0.024), 1), *ears(0.085, 0.130, 0.014, 0.028, 0.010, 3), *legs(((0.05, -0.06), 0.017), 0.07, 0.004, 0.015, 0.03), M.tube([(0, -0.08, 0.085), (0, -0.11, 0.14)], 0.010, sides=3))
    return still(*s), [troop(lambda k: dog * 1.3 if k % 5 == 4 else walker("cap" if k % 2 else None, 1.25), 15, 0.85, z, 1.0, 11)]


def seesaw():
    """One elephant. How many mice?"""
    z = -0.52
    tip = 11.0; c, q = math.cos(math.radians(tip)), math.sin(math.radians(tip))
    piv = z + 0.27
    beam = lambda y, up=0.0: np.array([0, y * c - up * q, piv + y * q + up * c])
    s = [outward(M.skin([np.array([(x, -0.17, z), (x, 0.17, z), (x, 0.03, piv), (x, -0.03, piv)]) for x in (-0.16, 0.16)])), M.strut((-0.20, 0, piv), (0.20, 0, piv), 0.050, sides=8)]
    plank = M.place(box((-0.13, -0.90, 0.02), (0.13, 0.90, 0.055)), lean(tip, 0), (0, 0, piv))
    eleph = M.join(body([(-0.22, 0.06, 0.07, 0.27), (-0.14, 0.130, 0.130, 0.27), (0.02, 0.140, 0.135, 0.27), (0.13, 0.100, 0.105, 0.30), (0.17, 0.06, 0.06, 0.32)], 10), ball((0, 0.20, 0.36), (0.088, 0.090, 0.098), 2), M.tube([(0, 0.27, 0.35), (0, 0.33, 0.27), (0, 0.335, 0.17), (0, 0.375, 0.115), (0, 0.41, 0.14)], 0.058, sides=7, taper=lambda t: 1.15 - 0.65 * t), *(M.tube([(e * 0.045, 0.265, 0.315), (e * 0.055, 0.325, 0.285), (e * 0.05, 0.365, 0.31)], 0.018, sides=4, taper=lambda t: 1.2 - 0.9 * t) for e in (-1, 1)),
                  *(M.place(outward(M.slab(np.array([(0, 0.07), (e * 0.10, 0.11), (e * 0.15, 0.03), (e * 0.11, -0.10), (e * 0.03, -0.11), (0, -0.05)])[::e], 0.018)), None, (e * 0.070, 0.165, 0.375)) for e in (-1, 1)), *(M.tube([(e * 0.075, y, 0.22), (e * 0.075, y, 0.01)], 0.082, sides=7) for e in (-1, 1) for y in (-0.13, 0.09)), M.tube([(0, -0.215, 0.29), (0, -0.25, 0.20), (0.01, -0.245, 0.12)], 0.016, sides=4))
    s += [plank, M.place(eleph * 0.98, lean(tip, 0), beam(-0.60, 0.055))]
    m = mouse()
    for k in range(17):
        row, col = divmod(k, 3); s.append(M.place(yaw(m * 0.98, math.pi + 0.25 * math.sin(2 * k)), lean(tip, 0), beam(0.30 + 0.115 * row, 0.055) + np.array([(col - 1) * 0.082, 0, 0])))
    pile = beam(0.56, 0.115)
    s += [M.place(yaw(m, math.pi), lean(tip, 0), pile + np.array([x, y, up])) for x, y, up in ((-0.05, 0, 0), (0.05, 0.02, 0), (0, 0.14, 0.02), (0, 0.02, 0.065))]
    s += [ring(0.74, 0.013, z, 48), ring(0.98, 0.013, z, 60)]
    return still(*s), [troop(lambda k: m * 1.25, 21, 0.86, z, 1.0, 14), troop(lambda k: m * 0.9, 12, 0.52, z, 1.0, -18)]


WORKING_OCCASIONS = {k: within(f) for k, f in {"Helterskelter": helterskelter, "Typewriter": typewriter, "Rockinghorse": rockinghorse, "Jackinthebox": jackinthebox, "Sphinx": sphinx, "Peacock": peacock, "Mousetrap": mousetrap, "Countdown": countdown,
                                              "Bandstand": bandstand, "Stargazers": stargazers, "Trampoline": trampoline, "Seesaw": seesaw}.items()}
