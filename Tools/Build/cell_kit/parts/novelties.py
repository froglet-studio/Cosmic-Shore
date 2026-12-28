"""TWELVE MORE NUCLEI made as those in marvels.py are: an easel, an umbrella, a juggling octopus, a teapot, a cello, a bear with the honey, a camera on legs, a pair of scales, an
hourglass, a tin robot, a hermit crab and a magnet."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .callers import on
from .creatures import body
from .fairground import UP, walker
from .gatherings import cone
from .household import ball
from .occasions import mouse, seated
from .pastimes import yaw
from .places import lathe, ring
from .processions import lean, person, still, troop, within
from .roundabouts import ears, legs
from .spectacles import elephant, perched
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi
ROUND = np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]])          # a lathe laid so that its up is x
AHEAD = np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]])         # a lathe laid so that its up is y


def framed(w, h, t=0.012, edge=0.018):
    """A picture in its frame, standing across y."""
    return M.join(box((-w, -t / 2, -h), (w, t / 2, h)), *(M.strut((-w - edge / 2, 0, e * h), (w + edge / 2, 0, e * h), edge, t * 2.2, up=(0, 1.0, 0)) for e in (-1, 1)), *(M.strut((e * w, 0, -h), (e * w, 0, h), edge, t * 2.2, up=(0, 1.0, 0)) for e in (-1, 1)))


def easel():
    """It is coming along. Nobody has asked what as."""
    z = -0.72; c = z + 0.86; tip = lean(12, 0)
    pic = [box((-0.46, -0.015, -0.34), (0.46, 0.015, 0.34)), *(M.strut((-0.475, 0, e * 0.34), (0.475, 0, e * 0.34), 0.030, 0.045, up=(0, 1.0, 0)) for e in (-1, 1)), *(M.strut((e * 0.46, 0, -0.34), (e * 0.46, 0, 0.34), 0.030, 0.045, up=(0, 1.0, 0)) for e in (-1, 1))]
    for e in (-1, 1):                                                  # the same picture on both faces: a hill, a house, a sun and a tree
        y = e * 0.034
        pic += [M.slab(np.array([(-0.44, -0.32), (0.44, -0.32), (0.44, -0.14), (0.24, -0.04), (0.02, -0.10), (-0.20, -0.02), (-0.44, -0.12)]), 0.046) + np.array([0, y, 0])]
        pic += [box((-0.28, min(y, 2 * y), -0.06), (-0.10, max(y, 2 * y), 0.07)), M.slab(np.array([(-0.32, 0.07), (-0.06, 0.07), (-0.19, 0.17)]), 0.034) + np.array([0, 1.5 * y, 0])]
        pic += [M.place(lathe([(0.066, -0.024), (0.066, 0.024)], 14), AHEAD, (0.27, y, 0.20))] + [M.strut((0.27 + 0.080 * math.cos(a), y, 0.20 + 0.080 * math.sin(a)), (0.27 + 0.115 * math.cos(a), y, 0.20 + 0.125 * math.sin(a)), 0.020, sides=4) for a in np.arange(10) * TAU / 10]
        pic += [M.strut((0.10, y, -0.08), (0.10, y, 0.02), 0.020, sides=4), M.place(lathe([(0.074, -0.024), (0.074, 0.024)], 9), AHEAD, (0.10, y, 0.07))]
    s = [M.place(M.join(*pic), tip, (0, 0.075, c))]
    s += [M.strut((e * 0.10, -0.13, z + 1.42), (e * 0.44, 0.16, z), 0.034, sides=4) for e in (-1, 1)] + [M.strut((0, -0.14, z + 1.40), (0, -0.62, z), 0.034, sides=4), M.strut((-0.42, 0.13, z + 0.47), (0.42, 0.13, z + 0.47), 0.045, sides=4), M.strut((-0.14, -0.11, z + 1.32), (0.14, -0.11, z + 1.32), 0.032, sides=4), M.strut((0, -0.12, z + 1.20), (0, -0.12, z + 1.50), 0.030, sides=4)]
    painter = M.join(seated("cap"), box((-0.05, -0.05, -0.13), (0.05, 0.05, 0.0)), M.tube([(0.03, 0.02, 0.11), (0.05, 0.08, 0.14), (0.05, 0.12, 0.18)], 0.014, sides=3), M.strut((0.05, 0.11, 0.17), (0.05, 0.21, 0.27), 0.008, sides=3), M.place(lathe([(0.065, -0.004), (0.065, 0.004)], 11), lean(20, 0), (-0.055, 0.10, 0.10)), *(ball((-0.055 + 0.04 * math.cos(a), 0.10 + 0.04 * math.sin(a), 0.112 + 0.013 * math.sin(a)), (0.012, 0.012, 0.009), 0) for a in np.arange(5) * TAU / 5))
    s += [yaw(painter * 1.5, math.pi, (0.12, 0.58, z + 0.195)), ring(0.98, 0.013, z, 60)]
    tube_ = M.join(M.place(lathe([(0.012, 0), (0.030, 0.012), (0.034, 0.03), (0.034, 0.10)], 9), AHEAD, (0, 0.02, 0.036)), box((-0.036, -0.13, 0.028), (0.036, 0.025, 0.044)))
    def artist(k):
        if k % 4 == 3: return M.join(walker(None, 1.15), M.strut((0.075, -0.24, 0.22), (0.075, 0.12, 0.26), 0.022, sides=6), ball((0.075, 0.20, 0.27), (0.030, 0.085, 0.030), 1))
        if k % 4 == 1: return M.join(walker("cap", 1.15), M.place(framed(0.13, 0.10), np.array([[0, 1.0, 0], [-1.0, 0, 0], [0, 0, 1.0]]), (0.085, 0.02, 0.17)))
        if k % 4 == 2: return tube_ * 1.4
        return M.join(walker(None, 1.15), M.place(framed(0.10, 0.13), None, (0, 0.10, 0.17)))
    return still(*s), [troop(artist, 16, 0.83, z, 1.0, 8)]


def bigbrolly():
    """There is room for one more. There is always room for one more."""
    z = -0.70; top = z + 1.45; s = []
    dome = lambda q: (0.70 * math.sin(q), top - 0.46 * (1 - math.cos(q)) / (1 - math.cos(1.32)))
    n = 8
    for k in range(n):                                                 # eight panels, each pulled in between its ribs
        a0 = TAU * k / n
        rows = []
        for q in np.linspace(0.05, 1.32, 7):
            r, h = dome(q); w = np.linspace(0, TAU / n, 5); dip = 1 - 0.10 * (q / 1.32) ** 2 * np.sin(np.pi * w / (TAU / n))
            line = np.array([on(r * d, a0 + x, h + 0.05 * (1 - d) / 0.10 * (q / 1.32) ** 3) for x, d in zip(w, dip)])
            rows.append(np.concatenate([line, line[::-1] - np.array([0, 0, 0.016])]))
        s.append(outward(M.skin(rows)))
        s.append(M.tube([on(r, a0, h - 0.012) for r, h in (dome(q) for q in np.linspace(0.05, 1.36, 8))], 0.020, sides=4))
        s.append(M.strut(on(0.02, a0, z + 0.92), on(dome(0.75)[0], a0, dome(0.75)[1] - 0.015), 0.011, sides=3))
        s.append(ball(on(dome(1.36)[0], a0, dome(1.36)[1] - 0.012), (0.018,) * 3, 0))
    s += [M.strut((0, 0, z + 0.24), (0, 0, top + 0.03), 0.032, sides=7), cone((0, 0, top), (0, 0, top + 0.13), 0.022, 6), lathe([(0.036, z + 0.88), (0.036, z + 0.96)], 9)]
    s += [M.tube([(0, 0, z + 0.30)] + [(0.08 - 0.08 * math.cos(b), 0, z + 0.17 - 0.10 * math.sin(b)) for b in np.linspace(0, math.pi * 1.05, 11)], 0.052, sides=7)]
    dog = M.join(body([(-0.07, 0.030, 0.030, 0.036), (-0.02, 0.036, 0.042, 0.060), (0.03, 0.026, 0.034, 0.100)], 7), ball((0, 0.055, 0.150), (0.026, 0.034, 0.026), 1), cone((0, 0.075, 0.145), (0, 0.115, 0.138), 0.013, 5), *ears(0.045, 0.165), *(M.strut((e * 0.016, 0.035, 0.09), (e * 0.018, 0.055, 0.004), 0.016, sides=4) for e in (-1, 1)), M.tube([(0, -0.07, 0.02), (0.03, -0.12, 0.03), (0.05, -0.13, 0.07)], 0.011, sides=3))
    under = [seated, lambda: dog * 1.1, lambda: M.join(*person(0.105, 0.012, "cap"), *(M.strut((e * 0.02, 0, 0.11), (e * 0.022, 0, 0), 0.024, sides=4) for e in (-1, 1))) * 1.15]
    s += [yaw(under[k % 3]() * 1.25, a - math.pi / 2, on(0.30, a, z)) for k, a in enumerate(np.arange(9) * TAU / 9)] + [ring(0.44, 0.012, z, 40), ring(0.98, 0.013, z, 60)]
    rng = np.random.default_rng(9)
    drop = M.join(M.strut((0, 0, 0.03), (0, 0, 0.14), 0.007, sides=3), cone((0, 0, 0), (0, 0, 0.05), 0.012, 4))
    s += [M.place(drop, lean(0, 0), on(rng.uniform(0.70, 0.80), a, rng.uniform(z + 0.08, z + 0.98))) for a in np.arange(44) * 2.39996]
    duck = lambda t: M.join(body([(-0.12, 0.012, 0.012, 0.085), (-0.06, 0.055, 0.045, 0.060), (0.03, 0.058, 0.050, 0.055), (0.09, 0.024, 0.026, 0.075)], 8), ball((0, 0.075, 0.150), (0.036, 0.040, 0.036), 1), cone((0, 0.105, 0.146), (0, 0.160, 0.138), 0.018, 5), *(M.join(M.strut((e * 0.022, 0, 0.03), (e * 0.022, 0.02 * e * t, 0.004), 0.011, sides=3), box((e * 0.022 - 0.016, 0.02 * e * t - 0.005, 0), (e * 0.022 + 0.016, 0.02 * e * t + 0.04, 0.006))) for e in (-1, 1)))
    return still(*s), [troop(lambda k: duck(1) * (1.5 if k % 6 == 0 else 0.85), 18, 0.86, z, 1.0, 9)]


def octopus():
    """Nobody told it that three is enough."""
    z = -0.66; s = [M.place(M.join(ball((0, 0, 0.30), (0.215, 0.205, 0.285), 2)), lean(-14, 0), (0, -0.02, z + 0.33)), ball((0, 0.05, z + 0.32), (0.185, 0.165, 0.135), 2)]
    for e in (-1, 1): s += [ball((e * 0.125, 0.150, z + 0.42), (0.078, 0.062, 0.078), 1), M.place(M.join(ring(0.040, 0.014, 0.0, 14), lathe([(0.020, -0.014), (0.020, 0.016)], 8)), AHEAD, (e * 0.130, 0.212, z + 0.42))]
    hands = []
    for k in range(8):
        a = TAU * (k + 0.5) / 8; up = k in (0, 3, 4, 7)            # the four at the sides throw, the rest hold on
        w = lambda q: on(0.10 + (0.42 if up else 0.60) * q, a + 0.55 * math.sin(2.6 * q) * (-1 if k % 4 < 2 else 1), 0)
        way = [w(q) + np.array([0, 0, z + 0.22 - 0.42 * q * (1 - q) + (0.82 * q ** 1.7 if up else -0.19 * q)]) for q in np.linspace(0, 1, 13)]
        d = way[-1] - way[-2]; t = np.array([d[0], d[1], 0]); t = t / np.linalg.norm(t)
        curl = [way[-1] + (0.07 * math.sin(b)) * t * 1.2 + np.array([0, 0, 0.07 * (1 - math.cos(b)) + 0.02 * b]) for b in np.linspace(0.5, 4.4, 8)]
        arm = np.array(way + curl); s.append(M.tube(arm, 0.110, sides=7, taper=lambda q: 1.10 - 0.95 * q))
        for i in range(2, 15, 1):                                      # suckers along the under side
            q = i / 20; g = arm[i + 1] - arm[i - 1]; g = g / np.linalg.norm(g); n_ = np.array([0, 0, -1.0]) - g * -g[2]; n_ = n_ / np.linalg.norm(n_); side = np.cross(g, n_)
            s += [ball(arm[i] + n_ * 0.049 * (1.10 - 0.95 * q) + e * side * 0.022 * (1.1 - q), (0.013 * (1.2 - 0.8 * q),) * 3, 0) for e in (-1, 1)]
    s += [ring(0.98, 0.013, z, 60)]
    club = M.join(lathe([(0.012, -0.12), (0.014, -0.02), (0.034, 0.07), (0.026, 0.13), (0.008, 0.14)], 8))
    def thrown(k): return ball((0, 0, 0), (0.062,) * 3, 1) if k % 3 == 0 else (M.place(club, lean(65 * k, 0), (0, 0, 0)) if k % 3 == 1 else M.join(ring(0.070, 0.022, 0, 16)) @ lean(40 * k, 30).T)
    fish = lambda k: M.join(body([(-0.10, 0.010, 0.014, 0), (-0.03, 0.026, 0.046, 0), (0.05, 0.026, 0.044, 0), (0.10, 0.008, 0.012, 0)], 7), outward(M.skin([np.array([(e * 0.006, -0.085, 0), (e * 0.006, -0.155, 0.055), (e * 0.006, -0.130, 0), (e * 0.006, -0.155, -0.055)]) for e in (-1, 1)])))
    look = M.join(ball((0, 0, 0.05), (0.030, 0.030, 0.045), 1), *(M.tube([(0.02 * math.cos(b), 0.02 * math.sin(b), 0.02), (0.06 * math.cos(b), 0.06 * math.sin(b), 0.006), (0.09 * math.cos(b + 0.4), 0.09 * math.sin(b + 0.4), 0.012)], 0.014, sides=4, taper=lambda t: 1.2 - 0.8 * t) for b in np.arange(8) * TAU / 8), *(ball((e * 0.018, 0.026, 0.045), (0.010,) * 3, 0) for e in (-1, 1)))
    return still(*s), [troop(thrown, 12, 0.52, 0.60, 1.0, 26, lean(14, 6), hop=0.05), troop(lambda k: look * 1.2 if k % 3 == 0 else fish(k) * (0.8 + 0.2 * (k % 2)) + np.array([0, 0, 0.16 + 0.10 * (k % 3)]), 15, 0.86, z, 1.0, -9)]


def teapot():
    """There was already somebody in it."""
    z = -0.64; s = [lathe([(0.19, z), (0.22, z + 0.02), (0.20, z + 0.05), (0.31, z + 0.14), (0.385, z + 0.30), (0.37, z + 0.46), (0.28, z + 0.60), (0.19, z + 0.65)], 26)]
    s += [ring(0.20, 0.028, z + 0.66, 26), ring(0.392, 0.014, z + 0.31, 40), ring(0.345, 0.012, z + 0.505, 40), ring(0.350, 0.012, z + 0.21, 40)]
    s += [M.tube([(0.33, 0, z + 0.24), (0.47, 0, z + 0.27), (0.56, 0, z + 0.38), (0.61, 0, z + 0.54), (0.69, 0, z + 0.64)], 0.135, sides=9, taper=lambda t: 1.15 - 0.62 * t), M.tube([(-0.31, 0, z + 0.53), (-0.46, 0, z + 0.62), (-0.62, 0, z + 0.55), (-0.64, 0, z + 0.36), (-0.52, 0, z + 0.22), (-0.36, 0, z + 0.20)], 0.058, sides=7)]
    s += [M.place(ball((0, 0, 0), (0.048, 0.020, 0.048), 1), None, on(0.392, a, z + 0.40) * (1, 1, 1)) if False else yaw(M.join(*(ball((0.040 * math.cos(b), 0, 0.040 * math.sin(b)), (0.024, 0.014, 0.024), 0) for b in np.arange(5) * TAU / 5), ball((0, 0.006, 0), (0.018,) * 3, 0)), a - math.pi / 2, on(0.372, a, z + 0.405)) for a in np.arange(12) * TAU / 12 + TAU / 24]
    lid = M.join(lathe([(0.20, 0), (0.20, 0.018), (0.13, 0.070), (0.03, 0.095)], 22), lathe([(0.018, 0.09), (0.020, 0.115), (0.042, 0.145), (0.030, 0.175), (0.006, 0.185)], 12))
    s += [M.place(lid, lean(-34, 0), (0, -0.09, z + 0.80))]
    dorm = M.join(ball((0, 0, 0), (0.115, 0.105, 0.105), 2), cone((0, 0.07, -0.02), (0, 0.165, -0.035), 0.052, 8), ball((0, 0.166, -0.034), (0.016,) * 3, 0), *(M.join(M.place(lathe([(0.052, -0.009), (0.052, 0.009)], 12), AHEAD, (e * 0.092, -0.01, 0.092)), ball((e * 0.048, 0.088, 0.024), (0.014,) * 3, 0), M.tube([(e * 0.075, 0.03, -0.14), (e * 0.095, 0.12, -0.105), (e * 0.090, 0.150, -0.135)], 0.034, sides=5), *(M.strut((e * 0.03, 0.135, -0.03), (e * 0.13, 0.15, -0.045 + 0.03 * j), 0.005, sides=3) for j in range(3))) for e in (-1, 1)))
    s += [dorm * 1.1 + np.array([0, 0.055, z + 0.79]), ring(0.72, 0.012, z, 44), ring(0.98, 0.013, z, 60)]
    cup = M.join(lathe([(0.030, 0), (0.036, 0.008), (0.058, 0.045), (0.066, 0.085), (0.058, 0.085), (0.050, 0.050), (0.02, 0.020)], 12), M.tube([(0.060, 0, 0.072), (0.095, 0, 0.068), (0.090, 0, 0.034), (0.052, 0, 0.034)], 0.012, sides=4), lathe([(0.085, -0.006), (0.090, 0.002), (0.04, 0.004)], 14))
    s += [cup * 1.6 + np.array([0.80 - 0.085, 0, z + 0.01])] + [M.tube([(0.70, 0, z + 0.625), (0.715, 0, z + 0.45), (0.715, 0, z + 0.09)], 0.026, sides=5)]
    s += [M.tube([(0.05 * math.sin(5 * q + j) + e, -0.25 + 0.04 * math.cos(4 * q), z + 0.98 + 0.36 * q) for q in np.linspace(0, 1, 12)], 0.022, sides=3, taper=lambda t: 0.3 + 2.4 * t * (1 - t)) for j, e in enumerate((-0.10, 0.0, 0.10))]
    def guest(k):
        if k % 3 == 1: return M.join(mouse() * 1.3, cup * 0.75 + np.array([0, -0.01, 0.10]))
        if k % 3 == 2: return M.join(*(box((-0.040 * (1), -0.04, 0.052 * j), (0.040, 0.04, 0.052 * j + 0.040)) for j in range(3))) + np.array([0, 0, 0.004])
        return M.join(mouse() * 1.3, M.strut((0, -0.12, 0.112), (0, 0.10, 0.112), 0.012, sides=4), ball((0, 0.135, 0.112), (0.028, 0.044, 0.012), 1))
    return still(*s), [troop(lambda k: guest(k) * 1.15, 16, 0.89, z, 1.0, 8)]


def cello():
    """It has been in tune since about eleven."""
    z = -0.80; s = []; b0 = z + 0.12
    half = [(0.0, 0.0), (0.16, 0.015), (0.285, 0.10), (0.310, 0.24), (0.265, 0.36), (0.190, 0.42), (0.175, 0.52), (0.190, 0.60), (0.235, 0.66), (0.245, 0.77), (0.185, 0.88), (0.075, 0.925), (0.0, 0.93)]
    line = np.array([(x, h) for x, h in half] + [(-x, h) for x, h in half[-2:0:-1]])
    def plate(y, k=1.0): return np.array([(x * k, y, b0 + 0.46 + (h - 0.46) * k) for x, h in line])
    c = np.array([0, 0, b0 + 0.46])
    s.append(outward(M.skin([plate(-0.105, 0.86), plate(-0.080), plate(0.080), plate(0.105, 0.86)])))
    s += [M.tube([p + np.array([0, e * 0.084, 0]) for p in plate(0, 1.012)], 0.020, sides=4, closed=True) for e in (-1, 1)]
    y = 0.118
    s += [M.tube([(e * (0.105 + 0.020 * math.sin(TAU * q)), y - 0.004, b0 + 0.34 + 0.23 * q) for q in np.linspace(0, 1, 9)], 0.016, 0.018, sides=4) for e in (-1, 1)] + [ball((e * (0.105 + d), y - 0.002, b0 + h), (0.016, 0.012, 0.016), 0) for e in (-1, 1) for d, h in ((-0.018, 0.335), (0.018, 0.575))]
    s += [outward(M.skin([np.array([(-0.075, y - 0.02, b0 + 0.44), (0.075, y - 0.02, b0 + 0.44), (0.075, y + 0.0, b0 + 0.44), (-0.075, y + 0.0, b0 + 0.44)]), np.array([(-0.050, y + 0.035, b0 + 0.45), (0.050, y + 0.035, b0 + 0.45), (0.050, y + 0.052, b0 + 0.45), (-0.050, y + 0.052, b0 + 0.45)])]))]
    s += [outward(M.skin([np.array([(-w, y - 0.01, b0 + h), (w, y - 0.01, b0 + h), (w, y + 0.022, b0 + h), (-w, y + 0.022, b0 + h)]) for w, h in ((0.022, 0.07), (0.050, 0.33))]))]
    s += [outward(M.skin([np.array([(-w, 0.085, b0 + h), (w, 0.085, b0 + h), (w, 0.125, b0 + h), (-w, 0.125, b0 + h)]) for w, h in ((0.046, 0.62), (0.030, 1.36))])), outward(M.skin([np.array([(-0.026, 0.03, b0 + h), (0.026, 0.03, b0 + h), (0.026, 0.09, b0 + h), (-0.026, 0.09, b0 + h)]) for h in (0.90, 1.38)]))]
    s += [M.strut((x * 0.030, y + 0.018, b0 + 0.33), (x * 0.030, y + 0.054, b0 + 0.45), 0.006, sides=3) for x in (-1.0, -0.33, 0.33, 1.0)] + [M.strut((x * 0.030, y + 0.054, b0 + 0.45), (x * 0.018, 0.134, b0 + 1.38), 0.006, sides=3) for x in (-1.0, -0.33, 0.33, 1.0)]
    s += [M.tube([(0, 0.06 + 0.055 * (1 - 0.13 * q) * math.sin(q) , b0 + 1.44 + 0.055 * (1 - 0.13 * q) * (1 - math.cos(q)) - 0.0) for q in np.linspace(0, 6.6, 20)], 0.052, 0.030, sides=5), box((-0.028, 0.03, b0 + 1.36), (0.028, 0.095, b0 + 1.46))] + [M.join(M.strut((0, 0.06, b0 + h), (e * 0.095, 0.06, b0 + h + 0.01), 0.014, sides=4), ball((e * 0.108, 0.06, b0 + h + 0.012), (0.022, 0.010, 0.018), 0)) for e, h in ((-1, 1.37), (1, 1.39), (-1, 1.42), (1, 1.44))]
    s += [M.strut((0, 0, z), (0, 0, b0 + 0.02), 0.022, sides=5)]
    bow = M.join(M.tube([(-0.52 + 1.04 * q, 0, 0.050 - 0.034 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 9)], 0.018, sides=5), M.strut((-0.50, 0, 0), (0.50, 0, 0), 0.018, 0.006, up=(0, 1.0, 0)), box((0.44, -0.012, -0.006), (0.50, 0.012, 0.050)), box((-0.53, -0.009, -0.006), (-0.505, 0.009, 0.055)))
    s += [M.place(bow, np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]) @ lean(0, 0), (0.10, y + 0.062, b0 + 0.60)) @ np.eye(3)]
    s += [ring(0.36, 0.012, z, 36), ring(0.98, 0.013, z, 60)]
    small = lambda q: M.join(M.place(M.slab(np.array([(x * 0.30, h * 0.30) for x, h in line]), 0.040), lean(-12, 0), (0, 0.075, 0.03)), M.strut((0, 0.085, 0.29), (0, 0.045, 0.47), 0.014, sides=4))
    def player(k):
        if k % 4 == 3: return M.join(walker(None, 1.15), M.strut((0, 0.085, 0.19), (0, 0.15, 0.27), 0.010, sides=3), M.place(framed(0.05, 0.035, 0.006, 0.006), lean(-30, 0), (0, 0.15, 0.27)))
        if k % 4 == 1: return M.join(walker("cap", 1.15), M.place(M.slab(np.array([(x * 0.34, h * 0.36) for x, h in line]), 0.07), lean(8, 0), (0, -0.085, 0.10)), M.strut((0, -0.12, 0.42), (0, -0.14, 0.54), 0.045, sides=5))
        return M.join(seated(None, 1.25) + np.array([0, 0, 0.09]), box((-0.05, -0.05, 0), (0.05, 0.05, 0.115)), small(k), M.strut((-0.15, 0.115, 0.14), (0.20, 0.105, 0.17), 0.009, sides=3))
    return still(*s), [troop(player, 13, 0.82, z, 1.0, 7)]


def bee(size=1.0):
    return M.join(ball((0, 0, 0), (0.028, 0.044, 0.028), 1), *(M.tube([(0.030 * math.cos(b), y, 0.030 * math.sin(b)) for b in np.arange(8) * TAU / 8], 0.009, sides=3, closed=True) for y in (-0.016, 0.010)), ball((0, 0.052, 0.002), (0.019,) * 3, 0), *(blade((e * 0.008, 0.012, 0.024), (e * 0.075, -0.012 - 0.03 * j, 0.060 - 0.02 * j), 0.022, (0, 0, 0.004), (0, 1.0, 0), 0.006, 4) for e in (-1, 1) for j in (0, 1))) * size


def honeybear():
    """The bees have been told. The bees are coming."""
    z = -0.68
    s = [ball((0, -0.02, z + 0.31), (0.285, 0.265, 0.315), 2), ball((0, 0.045, z + 0.77), (0.195, 0.180, 0.175), 2), ball((0, 0.215, z + 0.725), (0.092, 0.095, 0.075), 2), ball((0, 0.305, z + 0.755), (0.034, 0.024, 0.026), 1)]
    for e in (-1, 1):
        s += [M.place(M.join(lathe([(0.075, -0.022), (0.075, 0.022)], 14)), AHEAD, (e * 0.150, 0.03, z + 0.925)), ball((e * 0.075, 0.200, z + 0.820), (0.020,) * 3, 1)]
        s += [M.tube([(e * 0.17, 0.05, z + 0.12), (e * 0.29, 0.24, z + 0.115), (e * 0.32, 0.40, z + 0.110)], 0.185, sides=9, taper=lambda t: 1.1 - 0.25 * t), M.place(lathe([(0.082, -0.03), (0.100, 0.0), (0.086, 0.034)], 12), AHEAD, (e * 0.325, 0.420, z + 0.125))] + [ball((e * 0.325 + 0.050 * math.cos(b), 0.455, z + 0.140 + 0.050 * math.sin(b)), (0.017, 0.012, 0.017), 0) for b in (0.3, 1.2, 2.0, 2.85)]
    s += [M.tube([(-0.235, 0.02, z + 0.53), (-0.33, 0.17, z + 0.42), (-0.22, 0.32, z + 0.34), (-0.13, 0.35, z + 0.32)], 0.130, sides=8, taper=lambda t: 1.1 - 0.25 * t)]
    s += [M.tube([(0.235, 0.02, z + 0.53), (0.36, 0.15, z + 0.55), (0.28, 0.28, z + 0.62), (0.12, 0.34, z + 0.62)], 0.125, sides=8, taper=lambda t: 1.1 - 0.30 * t), ball((0.10, 0.345, z + 0.625), (0.055, 0.045, 0.048), 1)]
    p = np.array([0, 0.40, z + 0.06])
    s += [lathe([(0.10, 0), (0.145, 0.05), (0.155, 0.16), (0.120, 0.26), (0.125, 0.29), (0.140, 0.295), (0.140, 0.325), (0.105, 0.325), (0.10, 0.28)], 18) + p] + [M.tube([on(0.143, a, 0.315) + p, on(0.158, a, 0.26) + p, on(0.160, a, 0.26 - d) + p], 0.034, sides=5, taper=lambda t: 0.8 + 0.5 * t) for a, d in ((0.4, 0.08), (1.2, 0.15), (1.9, 0.06), (2.9, 0.12))] + [M.tube([(0.10, 0.35, z + 0.60), (0.09, 0.36, z + 0.50), (0.08, 0.37, z + 0.40)], 0.026, sides=4)]
    s += [ring(0.55, 0.012, z, 40), ring(0.98, 0.013, z, 60)]
    def cub(k):
        t = 0.03 if k % 2 else -0.03
        b_ = M.join(body([(-0.13, 0.030, 0.034, 0.120), (-0.05, 0.062, 0.062, 0.120), (0.05, 0.056, 0.058, 0.122), (0.10, 0.030, 0.036, 0.135)], 8), ball((0, 0.135, 0.155), (0.046, 0.046, 0.043), 1), ball((0, 0.182, 0.142), (0.022, 0.024, 0.018), 0), *(ball((e * 0.034, 0.120, 0.195), (0.017, 0.008, 0.017), 0) for e in (-1, 1)), *legs(((0.055, -0.075), 0.036), 0.10, 0.006, 0.042, t))
        return M.join(b_, lathe([(0.026, 0), (0.038, 0.014), (0.038, 0.045), (0.028, 0.065), (0.036, 0.07), (0.036, 0.08)], 9) + np.array([0, -0.02, 0.178])) if k % 3 == 1 else b_
    return still(*s), [troop(lambda k: cub(k) * 1.15, 11, 0.82, z, 1.0, 8), troop(lambda k: bee(1.25), 15, 0.50, 0.42, 1.0, -30, lean(10, -8), hop=0.14)]


def bellowscamera():
    """Nobody move. Whoever that was, we will have to start again."""
    z = -0.70; c = z + 0.80; s = []
    sq = lambda w, y, h=c: np.array([(-w, y, h - w), (w, y, h - w), (w, y, h + w), (-w, y, h + w)])
    s += [box((-0.21, -0.30, c - 0.21), (0.21, -0.14, c + 0.21)), *(M.strut((-0.225, y, c + e * 0.215), (0.225, y, c + e * 0.215), 0.024, sides=4) for y in (-0.30, -0.14) for e in (-1, 1)), *(M.strut((e * 0.215, y, c - 0.225), (e * 0.215, y, c + 0.225), 0.024, sides=4) for y in (-0.30, -0.14) for e in (-1, 1))]
    s += [outward(M.skin([sq((0.185 - 0.075 * q) * (1.0 if i % 2 else 0.80), -0.13 + 0.36 * q) for i, q in enumerate(np.linspace(0, 1, 15))]))]
    s += [box((-0.155, 0.24, c - 0.155), (0.155, 0.28, c + 0.155)), M.place(lathe([(0.085, 0), (0.085, 0.05), (0.070, 0.055), (0.070, 0.13), (0.090, 0.135), (0.090, 0.165), (0.066, 0.165), (0.060, 0.12)], 20), AHEAD, (0, 0.27, c)), M.place(ball((0, 0, 0), (0.060, 0.060, 0.022), 1), AHEAD, (0, 0.40, c))]
    s += [M.strut((e * 0.10, -0.30, c - 0.235), (e * 0.10, 0.34, c - 0.235), 0.026, sides=4) for e in (-1, 1)] + [box((-0.13, -0.10, c - 0.275), (0.13, 0.12, c - 0.245))]
    for a in (math.pi / 2, math.pi / 2 + TAU / 3, math.pi / 2 - TAU / 3): s += [M.strut(on(0.07, a + e * 0.5, c - 0.27), on(0.36, a, z + 0.18), 0.022, sides=4) for e in (-1, 1)] + [M.strut(on(0.35, a, z + 0.20), on(0.46, a, z), 0.028, sides=4)]
    cloth = [np.array([(w * math.cos(b), y + 0.010 * math.sin(5 * b), h + v * math.sin(b)) for b in np.linspace(0, TAU, 15)[:-1]]) for y, w, v, h in ((-0.24, 0.235, 0.235, c + 0.01), (-0.33, 0.225, 0.235, c), (-0.44, 0.190, 0.240, c - 0.06), (-0.54, 0.130, 0.20, c - 0.12), (-0.57, 0.05, 0.10, c - 0.14))]
    s += [outward(M.skin(cloth))]
    s += [M.tube([(0, -0.44, z + 0.55), (0, -0.52, z + 0.44), (0, -0.50, z + 0.32)], 0.13, 0.11, sides=7)] + [M.tube([(e * 0.045, -0.50, z + 0.34), (e * 0.055, -0.46 - 0.06 * e, z + 0.18), (e * 0.055, -0.50 - 0.08 * e, z + 0.02)], 0.062, sides=6) for e in (-1, 1)] + [box((e * 0.055 - 0.032, -0.53 - 0.08 * e, z), (e * 0.055 + 0.032, -0.42 - 0.08 * e, z + 0.035)) for e in (-1, 1)]
    s += [M.tube([(0.10, -0.46, z + 0.56), (0.25, -0.40, z + 0.66), (0.31, -0.30, z + 0.86)], 0.045, sides=5), M.strut((0.315, -0.29, z + 0.80), (0.33, -0.27, z + 1.18), 0.020, sides=5), box((0.20, -0.32, z + 1.18), (0.46, -0.22, z + 1.21))]
    s += [cone((0.33 + 0.05 * math.cos(a), -0.27, z + 1.21), (0.33 + 0.20 * math.cos(a), -0.27 + 0.04 * math.sin(3 * a), z + 1.23 + 0.20 * math.sin(a)), 0.020, 4) for a in np.linspace(0.15, math.pi - 0.15, 9)]
    s += [ring(0.52, 0.012, z, 40), ring(0.98, 0.013, z, 60)]
    child = lambda h: M.join(*person(0.105, 0.0, h), *(M.strut((e * 0.022, 0, 0.11), (e * 0.024, 0, 0), 0.026, sides=4) for e in (-1, 1)))
    lady = M.join(*person(0.105, 0.004), lathe([(0.075, 0), (0.070, 0.02), (0.022, 0.125)], 11), lathe([(0.062, 0.272), (0.062, 0.280), (0.028, 0.285), (0.024, 0.315)], 11))
    gent = M.join(child(None), lathe([(0.048, 0.270), (0.048, 0.277), (0.028, 0.280), (0.030, 0.345)], 10))
    def sitter(k):                                                     # they face the camera as they go by
        who = (lambda: gent * 1.25, lambda: lady * 1.25, lambda: child("cap") * 0.85, lambda: M.join(child(None) * 0.7, child("cap") * 0.6 + np.array([0.10, 0, 0])))[k % 4]()
        return yaw(who, math.pi / 2)
    bird = lambda k: perched(0.03 + 0.03 * math.sin(2 * k)) * 1.2
    return still(*s), [troop(sitter, 18, 0.83, z, 1.0, 7), troop(bird, 7, 0.52, 0.66, 1.0, -18, lean(8, 7), bank=0.3)]


def weighingscales():
    """It says the mouse. They have checked it twice."""
    z = -0.74; t = 0.20; top = z + 1.36; s = []
    s += [lathe([(0.27, z), (0.27, z + 0.03), (0.20, z + 0.07), (0.09, z + 0.11), (0.050, z + 0.20), (0.062, z + 0.42), (0.034, z + 0.50), (0.030, top - 0.05)], 20), ball((0, 0, top + 0.07), (0.050,) * 3, 1), cone((0, 0, top + 0.10), (0, 0, top + 0.20), 0.026, 6), M.place(lathe([(0.062, -0.05), (0.062, 0.05)], 14), AHEAD, (0, 0, top))]
    end = lambda e: np.array([e * 0.58 * math.cos(t), 0, top + e * 0.58 * math.sin(t)])
    s += [M.tube([end(e) * q + np.array([0, 0, top]) * (1 - q) + np.array([0, 0, 0.035 * math.sin(math.pi * q)]) for q in np.linspace(0, 1, 8)], 0.052, sides=6, taper=lambda q: 1.15 - 0.55 * q) for e in (-1, 1)] + [M.strut((0, 0.055, top), (0.10 * math.sin(t), 0.055, top - 0.36), 0.014, sides=4)]
    pans = {}
    for e, drop in ((-1, 0.56), (1, 0.62)):
        h = end(e); g = h - np.array([0, 0, drop]); pans[e] = g; s += [ring(0.030, 0.012, 0, 12) @ lean(90, 0).T + h - np.array([0, 0, 0.03])]
        s += [M.strut(h - np.array([0, 0, 0.055]), g + on(0.245, a, 0.045), 0.011, sides=3) for a in np.arange(4) * TAU / 4 + 0.785] + [lathe([(0.06, 0), (0.17, 0.010), (0.250, 0.050), (0.262, 0.050), (0.17, -0.008), (0.05, -0.020)][::-1], 24) + g, ring(0.257, 0.018, g[2] + 0.050, 30, c=(g[0], g[1]))]
    s += [yaw(elephant() * 1.15, math.pi, pans[1] + np.array([0, 0.03, 0.012])), yaw(mouse() * 1.5, math.pi + 0.4, pans[-1] + np.array([0, 0, 0.010]))]
    weight = lambda q: M.join(lathe([(0.055, 0), (0.060, 0.008), (0.050, 0.085), (0.020, 0.10)], 12), M.tube([(0.028 * math.cos(b), 0, 0.098 + 0.040 * math.sin(b)) for b in np.linspace(0, math.pi, 8)], 0.012, sides=4)) * q
    s += [weight(1.5 - 0.22 * k) + on(0.42, 1.0 + 0.36 * k, z) for k in range(5)] + [ring(0.52, 0.012, z, 40), ring(0.98, 0.013, z, 60)]
    s += [yaw(M.join(walker(None, 1.2), M.strut((0.02, 0.09, 0.17), (0.02, 0.10, 0.27), 0.008, sides=3), box((-0.05, 0.10, 0.17), (0.05, 0.11, 0.27))), a + math.pi / 2, on(0.42, a, z)) for a in (3.6, 4.2, 5.6)]
    def next_up(k):
        if k % 4 == 0: return M.join(walker("cap", 1.2), M.place(weight(1.0), None, (0, 0.11, 0.12)))
        if k % 4 == 1: return perched() * 1.4 + np.array([0, 0, 0.02])
        if k % 4 == 2: return elephant() * 0.62
        return mouse() * 1.6
    return still(*s), [troop(next_up, 16, 0.83, z, 1.0, 8)]


def hourglass():
    """It has been five minutes for as long as anybody remembers."""
    z = -0.82; c = z + 0.80; s = []
    for e in (-1, 1): s += [lathe([(0.40, c + e * 0.74 - 0.030), (0.43, c + e * 0.74 - 0.012), (0.43, c + e * 0.74 + 0.012), (0.40, c + e * 0.74 + 0.030)], 28), lathe([(0.33, c + e * 0.70 - 0.012), (0.33, c + e * 0.70 + 0.012)], 24)]
    for a in np.arange(4) * TAU / 4 + 0.785: s += [lathe([(0.026, z + 0.07), (0.034, z + 0.16), (0.020, z + 0.24), (0.026, z + 0.52), (0.040, c), (0.026, c + 0.28), (0.020, c + 0.56), (0.034, c + 0.64), (0.026, c + 0.73)], 8) + on(0.375, a)]
    glass = lambda h: 0.030 + 0.255 * math.sin(min(1.0, abs(h) / 0.40) * math.pi / 2) ** 1.25 * (1.0 if abs(h) < 0.50 else 1 - 0.9 * (abs(h) - 0.50))
    s += [M.tube([on(glass(h), a, c + h) for h in np.linspace(-0.68, 0.68, 21)], 0.010, sides=3) for a in np.arange(12) * TAU / 12] + [ring(glass(h), 0.010, c + h, 28) for h in (-0.55, -0.30, 0.30, 0.55)] + [ring(0.040, 0.020, c, 14)]
    s += [lathe([(0.255, c - 0.685), (0.262, c - 0.62), (0.21, c - 0.55), (0.10, c - 0.42), (0.02, c - 0.33)], 18), lathe([(0.008, c - 0.40), (0.010, c - 0.02), (0.03, c + 0.02), (0.105, c + 0.10), (0.195, c + 0.20), (0.235, c + 0.27), (0.15, c + 0.23), (0.04, c + 0.17)], 18)]
    dig = lambda k: M.join(walker("cap" if k % 2 else None, 0.62), M.strut((0.03, 0.02, 0.09), (0.02, 0.12, 0.03), 0.007, sides=3), box((0.004, 0.115, 0.012), (0.036, 0.150, 0.030)))
    s += [yaw(dig(k), a + math.pi / 2, on(r, a, h)) for k, (a, r, h) in enumerate(((0.3, 0.155, c - 0.50), (2.1, 0.135, c - 0.475), (4.0, 0.16, c - 0.505), (1.2, 0.17, c + 0.235), (3.4, 0.16, c + 0.23)))]
    s += [ring(0.98, 0.013, z, 60)]
    barrow = M.join(outward(M.skin([np.array([(-w, 0.10 - 0.01 * w, h), (w, 0.10 - 0.01 * w, h), (w * 1.15, 0.10 + d, h), (-w * 1.15, 0.10 + d, h)]) for w, d, h in ((0.035, 0.09, 0.055), (0.060, 0.14, 0.120))])), cone((0, 0.17, 0.11), (0, 0.17, 0.185), 0.055, 8), M.place(lathe([(0.034, -0.008), (0.034, 0.008)], 10), ROUND, (0, 0.255, 0.034)), *(M.strut((e * 0.045, 0.255, 0.040), (e * 0.040, 0.05, 0.125), 0.010, sides=3) for e in (-1, 1)))
    def hand(k):
        if k % 3 == 0: return M.join(walker("cap", 1.1), barrow * 1.05)
        if k % 3 == 1: return M.join(walker(None, 1.1), M.strut((0.06, -0.12, 0.27), (0.06, 0.14, 0.16), 0.012, sides=3), box((0.035, 0.13, 0.12), (0.085, 0.145, 0.185)))
        return M.join(walker(None, 1.1), *(M.join(lathe([(0.026, 0), (0.036, 0.055), (0.012, 0.075)], 8) + np.array([e * 0.075, 0.03, 0.045]), M.strut((e * 0.075, 0.03, 0.10), (e * 0.045, 0.03, 0.16), 0.007, sides=3)) for e in (-1, 1)))
    return still(*s), [troop(hand, 15, 0.80, z, 1.0, 8)]


def robot():
    """It was made to help. It is waiting to be told with what."""
    z = -0.80
    def tin(big):
        s = [box((-0.25, -0.17, 0.46), (0.25, 0.17, 0.96)), box((-0.18, -0.14, 1.03), (0.18, 0.14, 1.32)), lathe([(0.075, 0.95), (0.075, 1.04)], 10)]
        s += [M.strut((e * 0.12, 0, 0.12), (e * 0.12, 0, 0.47), 0.130, sides=8) for e in (-1, 1)] + [box((e * 0.12 - 0.095, -0.13, 0), (e * 0.12 + 0.095, 0.21, 0.13)) for e in (-1, 1)]
        s += [M.place(lathe([(0.052, -0.02), (0.052, 0.03), (0.034, 0.030), (0.030, 0.012)], 12 if big else 7), AHEAD, (e * 0.082, 0.15, 1.21)) for e in (-1, 1)] + [M.strut((e * 0.18, 0, 1.18), (e * 0.225, 0, 1.18), 0.075, sides=6) for e in (-1, 1)]
        s += [M.strut((0, 0, 1.32), (0, 0, 1.44), 0.018, sides=4), ball((0, 0, 1.465), (0.034,) * 3, 1 if big else 0), box((-0.10, 0.13, 1.085), (0.10, 0.155, 1.125))]
        for e in (-1, 1):
            arm = [(e * 0.26, 0, 0.87), (e * 0.36, 0.02, 0.76), (e * 0.36, 0.16 if e > 0 else 0.05, 0.62 if e > 0 else 0.56)]
            s += [ball(arm[0], (0.070,) * 3, 1 if big else 0), M.tube(arm, 0.075, sides=7 if big else 4), M.tube([np.array(arm[2]) + np.array([0.062 * math.cos(b), 0.02 + 0.055 * math.sin(b) + 0.05, -0.02]) for b in np.linspace(-0.9 + 0.55, math.pi + 0.35, 9)], 0.034, 0.055, sides=4)]
        if big:
            s += [M.place(lathe([(0.085, 0), (0.085, 0.022), (0.070, 0.022), (0.066, 0.008)], 20), AHEAD, (-0.11, 0.165, 0.82)), M.strut((-0.11, 0.185, 0.82), (-0.065, 0.185, 0.865), 0.012, sides=4), box((0.02, 0.165, 0.77), (0.20, 0.180, 0.87)), *(M.strut((0.02 + 0.03 * j, 0.187, 0.78 + 0.02 * (j % 3)), (0.05 + 0.03 * j, 0.187, 0.78 + 0.02 * ((j + 1) % 3)), 0.010, sides=3) for j in range(6))]
            s += [ball((-0.15 + 0.10 * j, 0.175, 0.67), (0.030, 0.020, 0.030), 1) for j in range(4)] + [box((-0.17, 0.165, 0.50 + 0.035 * j), (0.17, 0.180, 0.515 + 0.035 * j)) for j in range(3)]
            s += [ball((e * x, e2 * 0.165, h), (0.013,) * 3, 0) for e in (-1, 1) for e2 in (-1, 1) for x, h in ((0.225, 0.49), (0.225, 0.93), (0.225, 0.71))]
            s += [M.strut((-0.075 + 0.03 * j, 0.158, 1.085), (-0.075 + 0.03 * j, 0.158, 1.125), 0.008, sides=3) for j in range(6)]
        s += [M.strut((0, -0.17, 0.74), (0, -0.30, 0.74), 0.034, sides=6)] + [M.tube([(e * 0.085 + 0.070 * math.cos(b), -0.31, 0.74 + 0.070 * math.sin(b)) for b in np.arange(12 if big else 6) * TAU / (12 if big else 6)], 0.026, 0.022, sides=4, closed=True) for e in (-1, 1)]
        return M.join(*s)
    s = [tin(True) * 1.0 + np.array([0, 0, z])]
    s += [yaw(M.join(walker("cap", 1.05), M.tube([(0.03, 0.05, 0.20), (0.02, 0.12, 0.24), (0.0, 0.16, 0.25)], 0.014, sides=3), M.strut((0, 0.16, 0.20), (0, 0.16, 0.34), 0.012, sides=4), box((-0.03, 0.15, 0.335), (0.03, 0.17, 0.365))), a + math.pi / 2, on(0.52, a, z)) for a in (0.7, 2.5, 4.4)]
    s += [ring(0.62, 0.012, z, 44), ring(0.98, 0.013, z, 60)]
    mini = tin(False) * 0.235
    windup = M.join(mouse() * 1.3, M.strut((0, -0.02, 0.09), (0, -0.02, 0.13), 0.012, sides=4), *(M.tube([(e * 0.024 + 0.020 * math.cos(b), -0.02, 0.150 + 0.020 * math.sin(b)) for b in np.arange(6) * TAU / 6], 0.009, sides=3, closed=True) for e in (-1, 1)))
    return still(*s), [troop(lambda k: windup if k % 3 == 2 else mini, 15, 0.82, z, 1.0, 9)]


def crabbody(size=1.0, big=False):
    """The front half of a hermit crab, y forward, its house to go on behind."""
    n = 1 if big else 0; q = 7 if big else 4
    s = [ball((0, 0.02, 0.085), (0.060, 0.075, 0.045), 1 + n), *(M.join(M.strut((e * 0.022, 0.075, 0.105), (e * 0.034, 0.105, 0.175), 0.014, sides=q), ball((e * 0.034, 0.106, 0.186), (0.018,) * 3, n)) for e in (-1, 1))]
    for e in (-1, 1):
        g = 1.25 if e > 0 else 0.90                                    # one claw is always the bigger
        s += [M.tube([(e * 0.045, 0.050, 0.075), (e * 0.105, 0.085, 0.090), (e * 0.080, 0.145, 0.085)], 0.032 * g, sides=q), ball((e * 0.070, 0.175, 0.085), (0.036 * g, 0.052 * g, 0.028 * g), 1), cone((e * (0.070 - 0.016), 0.200, 0.080), (e * 0.050, 0.200 + 0.075 * g, 0.080), 0.020 * g, q), cone((e * (0.070 + 0.020), 0.200, 0.092), (e * 0.088, 0.200 + 0.068 * g, 0.090), 0.014 * g, q)]
        s += [M.tube([(e * 0.045, y, 0.075), (e * (0.12 + 0.02 * j), y + 0.02 - 0.03 * j, 0.115), (e * (0.165 + 0.02 * j), y + 0.03 - 0.05 * j, 0.045), (e * (0.175 + 0.02 * j), y + 0.035 - 0.055 * j, 0.002)], 0.020, sides=q, taper=lambda t: 1.3 - 0.9 * t) for j, y in enumerate((0.035, 0.0, -0.035))]
        s += [M.tube([(e * 0.012, 0.085, 0.095), (e * 0.04, 0.17, 0.17), (e * 0.10, 0.24, 0.20)], 0.007, sides=3)]
    return M.join(*s) * size


def whelk(turns=3.2, sides=9, step=26):
    """A coiled shell, its mouth forward and its point up and back."""
    way, wide = [], []
    for q in np.linspace(0, 1, int(step * turns)):
        a = -math.pi / 2 + 0.3 + TAU * turns * q; k = 0.11 ** q
        way.append((0.115 * k * math.cos(a), 0.115 * k * math.sin(a), 0.03 + 0.34 * (1 - k))); wide.append(0.205 * k + 0.004)
    wide = np.array(wide)
    return M.tube(np.array(way), 1.0, sides=sides, taper=lambda t: float(np.interp(t, np.linspace(0, 1, len(wide)), wide)))


def hermitcrab():
    """It fits. The other one fitted too, but this one has a view."""
    z = -0.62; tilt = lean(52, 0)
    s = [M.place(crabbody(3.0, True), None, (0, 0.10, z)), M.place(whelk(3.4, 12, 30) * 2.75, tilt, (0, -0.07, z + 0.315))]
    s += [ring(0.70, 0.012, z, 44), ring(0.98, 0.013, z, 60)]
    tin = M.join(lathe([(0.075, 0), (0.080, 0.006), (0.075, 0.012), (0.075, 0.150), (0.080, 0.156), (0.075, 0.162)], 14), *(ring(0.077, 0.008, h, 14, sides=3) for h in (0.05, 0.075, 0.10)))
    cup = M.join(lathe([(0.040, 0), (0.050, 0.010), (0.080, 0.075), (0.088, 0.130), (0.076, 0.130), (0.040, 0.03)], 12), M.tube([(0.080, 0, 0.110), (0.130, 0, 0.100), (0.120, 0, 0.050), (0.070, 0, 0.050)], 0.015, sides=4))
    house = M.join(box((-0.065, -0.065, 0), (0.065, 0.065, 0.10)), outward(M.skin([np.array([(-0.080, y, 0.10), (0.080, y, 0.10), (0.0, y, 0.175)]) for y in (-0.075, 0.075)])), box((0.025, -0.03, 0.12), (0.050, -0.005, 0.195)))
    small = whelk(2.6, 6, 13)
    homes = (lambda: M.place(small, lean(52, 0), (0, -0.045, 0.130)), lambda: M.place(tin, lean(80, 0), (0, 0.0, 0.110)), lambda: M.place(small, lean(52, 0), (0, -0.045, 0.130)), lambda: M.place(cup, lean(125, 0), (0, -0.09, 0.115)), lambda: house * 1.0 + np.array([0, -0.045, 0.095]))
    size = lambda k: 1.25 - 0.072 * k                                  # they queue by size, the largest first
    return still(*s), [troop(lambda k: M.join(crabbody(), homes[k % 5]()) * size(k), 11, 0.80, z, 1.0, -7)]


def magnet():
    """Everything in the kitchen has gone to see it."""
    z = 0.02; R, w = 0.30, 0.085; rng = np.random.default_rng(31)
    arc = [(-R, 0, z - 0.34)] + [(R * math.cos(b), 0, z + 0.10 + R * math.sin(b)) for b in np.linspace(math.pi, 0, 17)] + [(R, 0, z - 0.34)]
    s = [M.tube(arc, 2 * w, 1.7 * w, up=(0, 1.0, 0), sides=4, turn=math.pi / 4)]
    s += [box((e * R - w * 0.92, -w * 0.78, z - 0.48), (e * R + w * 0.92, w * 0.78, z - 0.345)) for e in (-1, 1)] + [M.tube([(e * R + dx * w * 0.80, dy * w * 0.68, z - 0.335) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 0.020, sides=4, closed=True) for e in (-1, 1)]
    for k, h in enumerate((0.16, 0.27, 0.40)):                         # the lines nobody can see, from one pole round to the other
        for tw in (-0.75, 0.0, 0.75): s += [M.tube([((R + (0.03 * k)) * math.cos(b) * (1 + 0.10 * k * math.sin(b)), math.sin(tw) * h * math.sin(b), z - 0.49 - math.cos(tw) * h * math.sin(b)) for b in np.linspace(0, math.pi, 17)], 0.010, sides=3)]
    clip = M.tube([(0.020, 0.05, 0), (0.020, -0.055, 0), (0, -0.075, 0), (-0.020, -0.055, 0), (-0.020, 0.060, 0), (-0.004, 0.075, 0), (0.010, 0.060, 0), (0.010, -0.035, 0), (0, -0.048, 0), (-0.010, -0.035, 0), (-0.010, 0.035, 0)], 0.008, sides=4)
    nail = M.join(M.strut((0, -0.09, 0), (0, 0.06, 0), 0.016, sides=5), cone((0, 0.06, 0), (0, 0.095, 0), 0.009, 5), M.place(lathe([(0.020, -0.004), (0.020, 0.004)], 8), AHEAD, (0, -0.09, 0)))
    span = M.join(M.strut((0, -0.075, 0), (0, 0.070, 0), 0.022, 0.012, sides=4), *(M.tube([(0.030 * math.cos(b), e * 0.100 - e * 0.030 * math.sin(b) * -1.0, 0) for b in np.linspace(-0.9, math.pi + 0.9, 9)], 0.016, sides=4) for e in (-1, 1)))
    pan_ = M.join(M.place(lathe([(0.055, 0), (0.075, 0.028), (0.066, 0.028), (0.045, 0.008)], 14), None, (0, 0.06, 0)), M.strut((0, -0.01, 0.022), (0, -0.14, 0.030), 0.018, 0.010, sides=4))
    fork = M.join(M.strut((0, -0.12, 0), (0, 0.03, 0), 0.014, 0.009, sides=4), box((-0.026, 0.025, -0.004), (0.026, 0.045, 0.004)), *(M.strut((x, 0.04, 0), (x, 0.10, 0), 0.008, sides=3) for x in (-0.021, -0.007, 0.007, 0.021)))
    key = M.join(M.tube([(0.030 * math.cos(b), -0.085 + 0.030 * math.sin(b), 0) for b in np.arange(10) * TAU / 10], 0.013, sides=4, closed=True), M.strut((0, -0.057, 0), (0, 0.090, 0), 0.015, sides=4), box((0, 0.055, -0.005), (0.032, 0.068, 0.005)), box((0, 0.078, -0.005), (0.024, 0.090, 0.005)))
    kit = (clip, nail, span, fork, key, pan_)
    for e in (-1, 1):                                                  # what has got there already, on end all over the poles
        for k in range(13):
            a, d = k * 2.39996, rng.uniform(0.2, 1.1); way = np.array([math.cos(a) * d * 0.8, math.sin(a) * d, -1.0 + 0.55 * d]); way /= np.linalg.norm(way); side = np.cross(way, (0.3, 0.9, 0.2)); side /= np.linalg.norm(side)
            s.append(M.place(kit[k % 5], np.column_stack([side, way, np.cross(side, way)]), np.array([e * R + 0.055 * math.cos(a) * d, 0.050 * math.sin(a) * d, z - 0.475]) + way * 0.085))
    s += [ring(0.98, 0.013, -0.62, 60)]
    def drawn(k):
        if k % 2: return M.join(M.place(walker(None, 1.15), lean(20, 0), (0, 0, 0.0)), kit[(5, 2, 3)[k // 2 % 3]] * 1.25 + np.array([0.02, 0.24, 0.17]))
        return M.join(M.strut((0.02, -0.03, 0.25), (0.02, 0.05, 0.18), 0.014, sides=3), M.place(walker("cap", 1.15), lean(-14, 0)), kit[(0, 4, 1)[k // 2 % 3]] * 1.4 + np.array([0, -0.18, 0.12]))
    return still(*s), [troop(drawn, 14, 0.76, -0.62, 1.0, 8), troop(lambda k: kit[k % 5] @ lean(23 * k, 0).T * 1.15, 17, 0.80, 0.30, 1.0, 17, lean(10, -8), hop=0.18)]


WORKING_NOVELTIES = {k: within(f) for k, f in {"Easel": easel, "Bigbrolly": bigbrolly, "Octopus": octopus, "Teapot": teapot, "Cello": cello, "Honeybear": honeybear, "Bellowscamera": bellowscamera,
                                               "Weighingscales": weighingscales, "Hourglass": hourglass, "Robot": robot, "Hermitcrab": hermitcrab, "Magnet": magnet}.items()}
