"""SIXTEEN MORE NUCLEI WITH THEIR COMPANY GOING ROUND THEM, made as those in processions.py are: a cow and the saucers that have come for
her, wagons round a fire, ships round a light, a dragon's castle, ants at a picnic, penguins round an igloo, squirrels round an oak, a circus
parade, a trawler and its gulls, a reef and its turtles, sheep and one dog, a marching band, a goldfish and some cats, a cheese and some mice, a
haunted house, and whales round an iceberg."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .creatures import body
from .gatherings import beast, cone, pyramid, wheel
from .household import ball
from .places import lathe, ring, seat
from .processions import TO_Y, lean, person, posts, still, troop, within
from .redrawn import shell
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def legs(at, top, foot, w, stride=0.03):
    """Four legs under a small animal: at is ((y front, y back), half width)."""
    (f, b), x = at
    return [M.tube([(e * x, y, top), (e * x, y + 0.4 * stride * e * k, top * 0.5), (e * x, y + stride * e * k, foot)], w, sides=4, taper=lambda t: 1.2 - 0.5 * t) for e in (-1, 1) for y, k in ((f, 1), (b, -1))]


def ears(y, z, x=0.02, high=0.05, r=0.014, sides=4):
    return [cone((e * x, y, z), (e * x * 1.35, y - 0.008, z + high), r, sides) for e in (-1, 1)]


def stone(c, r, n, rng):
    """A rough lump: the hull of n points near a ball."""
    v = rng.normal(size=(n, 3))
    p = np.asarray(c, float) + v / np.linalg.norm(v, axis=1, keepdims=True) * rng.uniform(0.82, 1.0, (n, 1)) * np.asarray(r, float)
    return outward(p[M.hull(p)])


def saucers():
    """A cow, off the ground, and the saucers that have come to see about her."""
    dome = [lathe([(0.02, -0.055), (0.090, -0.040), (0.170, -0.004), (0.172, 0.008), (0.095, 0.030), (0.080, 0.032)], 18), lathe([(0.078, 0.028), (0.070, 0.066), (0.045, 0.094), (0.006, 0.106)], 12), ring(0.172, 0.018, 0.002, 18)]
    dome += [ball((0.128 * math.cos(a), 0.128 * math.sin(a), 0.022), (0.013,) * 3, 0) for a in np.arange(9) * TAU / 9] + [M.strut((0, 0, 0.10), (0, 0, 0.145), 0.007, sides=3), ball((0, 0, 0.15), (0.012,) * 3, 0)]
    one = M.join(*dome)
    cow = [body([(-0.20, 0.050, 0.070, 0.02), (-0.14, 0.092, 0.095, 0.015), (0.02, 0.098, 0.100, 0.0), (0.14, 0.082, 0.092, 0.01), (0.20, 0.045, 0.060, 0.03)], 10), M.tube([(0, 0.18, 0.05), (0, 0.255, 0.095)], 0.10, sides=6), body([(0.235, 0.050, 0.052, 0.115), (0.29, 0.046, 0.046, 0.10), (0.365, 0.036, 0.034, 0.072), (0.385, 0.030, 0.026, 0.070)], 8)]
    cow += [M.tube([(e * 0.062, y, -0.03), (e * (0.075 + 0.02 * k), y + 0.05 * k * e, -0.13), (e * (0.070 + 0.03 * k), y + 0.10 * k * e + 0.02, -0.215)], 0.036, sides=5, taper=lambda t: 1.3 - 0.5 * t) for e in (-1, 1) for y, k in ((0.13, 1), (-0.13, -1))]
    cow += [M.tube([(e * 0.034, 0.250, 0.150), (e * 0.075, 0.250, 0.180), (e * 0.080, 0.262, 0.220)], 0.018, sides=4, taper=lambda t: 1.2 - 0.9 * t) for e in (-1, 1)] + [blade((e * 0.045, 0.245, 0.130), (e * 0.125, 0.225, 0.115), 0.022, (0, 0, 0.01), (0, 1, 0), 0.010, 4) for e in (-1, 1)]
    cow += [ball((0, -0.09, -0.085), (0.050, 0.055, 0.034), 1), M.tube([(0, -0.20, 0.06), (0.03, -0.27, 0.02), (0.02, -0.31, -0.08)], 0.014, sides=4), ball((0.02, -0.315, -0.10), (0.018, 0.018, 0.034), 0)]
    beam = [ring(r, 0.010, z, 26) for r, z in ((0.10, 0.62), (0.17, 0.42), (0.24, 0.20), (0.31, -0.04), (0.38, -0.30), (0.44, -0.52))]
    top = M.join(*dome) * 1.25 + np.array([0, 0, 0.74])
    grass = [lathe([(0.02, -0.66), (0.40, -0.58), (0.47, -0.55), (0.02, -0.535)], 18)] + [blade((q * math.cos(a), q * math.sin(a), -0.55), (q * 1.10 * math.cos(a), q * 1.10 * math.sin(a), -0.46), 0.014, (0, 0, 0), (-math.sin(a), math.cos(a), 0), 0.006, 4) for q, a in zip((0.12, 0.33, 0.22, 0.37, 0.28, 0.17, 0.35, 0.25), np.arange(8) * 2.4)]
    return still(M.place(M.join(*cow), lean(12, 14), (0, 0, -0.10)), *beam, top, *grass), [troop(lambda k: one, 5, 0.76, 0.10, 1.0, 16, lean(14, 5), hop=0.05), troop(lambda k: one, 4, 0.72, -0.18, 0.85, -21, lean(-22, 12), hop=0.05)]


def wagontrain():
    """Covered wagons drawn round the fire for the night, and not quite stopped."""
    cloth = []
    for y in np.linspace(-0.13, 0.13, 4):
        a = np.linspace(0, math.pi, 9)
        cloth.append((y, np.column_stack([0.074 * np.cos(a), 0 * a + y * 1.12, 0.150 + 0.105 * np.sin(a)])))
    hood = outward(M.skin([np.concatenate([p, p[::-1] * np.array([0.86, 1, 1]) - np.array([0, 0, 0.010])]) for _, p in cloth]))
    w = [hood, box((-0.066, -0.135, 0.085), (0.066, 0.135, 0.145)), *(q for e in (-1, 1) for y, r in ((-0.085, 0.066), (0.095, 0.052)) for q in wheel(r, (e * 0.080, y, r), 0.013, 14, 6)), *(M.strut((-0.08, y, r), (0.08, y, r), 0.012, sides=4) for y, r in ((-0.085, 0.066), (0.095, 0.052))), M.strut((0, 0.13, 0.085), (0, 0.42, 0.095), 0.012, sides=4)]
    ox = [body([(-0.075, 0.020, 0.026, 0.115), (-0.05, 0.036, 0.040, 0.112), (0.04, 0.036, 0.042, 0.112), (0.075, 0.018, 0.026, 0.118)], 7), body([(0.075, 0.020, 0.022, 0.128), (0.125, 0.012, 0.013, 0.105)], 6), *legs(((0.05, -0.05), 0.022), 0.095, 0.004, 0.017, 0.022), *(M.tube([(e * 0.014, 0.080, 0.145), (e * 0.045, 0.082, 0.160), (e * 0.050, 0.090, 0.185)], 0.009, sides=3) for e in (-1, 1))]
    w += [q + np.array([e * 0.050, 0.27, 0]) for e in (-1, 1) for q in ox] + [M.strut((-0.08, 0.32, 0.150), (0.08, 0.32, 0.150), 0.014, sides=4)] + [p * 0.9 + np.array([0, 0.13, 0.135]) for p in person(0, 0.02, "cap")]
    one = M.join(*w)
    fire = [M.strut((0.13 * math.cos(a), 0.13 * math.sin(a), -0.33), (-0.02 * math.cos(a), -0.02 * math.sin(a), -0.20), 0.040, sides=6) for a in np.arange(6) * TAU / 6] + [ball((0.19 * math.cos(a), 0.19 * math.sin(a), -0.335), (0.036, 0.036, 0.028), 0) for a in np.arange(12) * TAU / 12]
    fire += [M.tube([(0.05 * math.cos(t), 0.05 * math.sin(t), -0.26), (0.08 * math.cos(t + 0.6), 0.08 * math.sin(t + 0.6), -0.10), (0.03 * math.cos(t + 1.2), 0.03 * math.sin(t + 1.2), h)], 0.085, sides=5, taper=lambda u: 1.0 - 0.96 * u ** 1.3) for t, h in ((0, 0.16), (2.1, 0.06), (4.2, 0.26))]
    smoke = [M.tube([(0.05 * math.sin(3.2 * u + p) * (0.6 + 2.2 * u), 0.05 * math.cos(2.7 * u + p) * (0.6 + 2 * u), 0.24 + 0.62 * u) for u in np.linspace(0, 1, 14)], 0.020, sides=4, taper=lambda u: 0.5 + 0.9 * math.sin(math.pi * u)) for p in (0, 2.4)]
    folk = [M.place(M.join(*person(0.02, 0.05, "cap"), M.tube([(0.02, 0, 0.03), (0.03, 0.07, 0.03), (0.03, 0.075, -0.03)], 0.02, sides=4), M.tube([(-0.02, 0, 0.03), (-0.03, 0.07, 0.03), (-0.03, 0.075, -0.03)], 0.02, sides=4), M.strut((0, -0.05, -0.02), (0, 0.05, -0.02), 0.05, sides=6)) * 1.05, np.array([[-math.sin(a), -math.cos(a), 0], [math.cos(a), -math.sin(a), 0], [0, 0, 1.0]]), (0.34 * math.cos(a), 0.34 * math.sin(a), -0.31)) for a in np.arange(5) * TAU / 5 + 0.4]
    return still(*fire, *smoke, *folk, ring(0.94, 0.012, -0.352, 48), ring(0.62, 0.012, -0.352, 40)), [troop(lambda k: one, 7, 0.76, -0.345, 1.12, 8)]


def lightship():
    """A lighthouse on its rock, its two beams, and the ships that are glad of it."""
    ship = [body([(-0.18, 0.040, 0.030, 0.035), (-0.10, 0.052, 0.036, 0.030), (0.08, 0.050, 0.036, 0.030), (0.17, 0.020, 0.032, 0.040), (0.215, 0.004, 0.018, 0.058)], 9)]
    for y, h, w in ((-0.09, 0.27, 0.075), (0.01, 0.33, 0.090), (0.10, 0.28, 0.075)):
        ship += [M.strut((0, y, 0.04), (0, y, h + 0.03), 0.010, sides=4)] + [outward(M.sheet(lambda u, v, y=y, z0=z0, z1=z1, w=w: (u * w * (1.0 - 0.18 * v), y + 0.012 + 0.030 * math.sin(math.pi * v) * (1 - 0.4 * u * u), z0 + (z1 - z0) * v), np.linspace(-1, 1, 5), np.linspace(0, 1, 4), 0.007)) for z0, z1 in ((0.09, 0.09 + (h - 0.09) * 0.52), (0.10 + (h - 0.09) * 0.52, h))]
    ship += [M.strut((0, 0.17, 0.055), (0, 0.285, 0.105), 0.009, sides=4), blade((0, 0.12, 0.23), (0, 0.27, 0.10), 0.030, (0, 0, -0.01), (0, 0.6, 1), 0.006, 4)]
    one = M.join(*ship)
    rng = np.random.default_rng(1401)
    rock = [stone((0.27 * math.cos(a), 0.27 * math.sin(a), -0.52), (0.14, 0.14, 0.11), 14, rng) for a in np.arange(7) * TAU / 7] + [lathe([(0.22, -0.60), (0.29, -0.48), (0.17, -0.38)], 11)]
    tower = [lathe([(0.115, -0.40), (0.095, -0.10), (0.080, 0.16), (0.078, 0.22)], 14), *(ring(r, 0.030, z, 16, 0.018) for r, z in ((0.112, -0.30), (0.101, -0.14), (0.090, 0.02))), lathe([(0.125, 0.215), (0.125, 0.240)], 14), ring(0.122, 0.010, 0.300, 16), *posts(8, 0.122, 0.235, 0.305, 0.008), *posts(6, 0.062, 0.235, 0.375, 0.012), ball((0, 0, 0.305), (0.036, 0.036, 0.048), 1), lathe([(0.085, 0.372), (0.055, 0.425), (0.008, 0.465)], 12), ball((0, 0, 0.475), (0.016,) * 3, 0), box((0.075, -0.028, -0.40), (0.125, 0.028, -0.30))]
    ribs = [M.tube([(e * x, (0.145 * (x - 0.075) / 0.855) * math.cos(a) * 1.03, 0.305 + (0.145 * (x - 0.075) / 0.855) * math.sin(a) * 1.03) for x in (0.12, 0.92)], 0.008, sides=3) for e in (-1, 1) for a in np.arange(8) * TAU / 8]
    sea = [M.tube([(r * math.cos(t), r * math.sin(t), -0.455 + 0.014 * math.sin(w * t)) for t in np.arange(48) * TAU / 48], 0.012, sides=3, closed=True) for r, w in ((0.44, 9), (0.60, 11), (0.88, 15))]
    return still(*rock, *tower, *sea), [troop(lambda k: one, 6, 0.74, -0.455, 1.05, 10), (None, (0.0, 1.0, 0.0), -26, M.place(M.join(*ribs, *(ring(0.145 * k, 0.010, 0, 20) @ np.array([[0, 1.0, 0], [0, 0, 1.0], [1.0, 0, 0]]) + np.array([e * (0.075 + 0.855 * k), 0, 0.305]) for e in (-1, 1) for k in (0.35, 0.68, 0.99))), TO_Y))]


def dragons():
    """A castle that has dragons."""
    def dragon(k):
        spine = [(0.03 * math.sin(9 * y), y, 0.028 * math.cos(11 * y)) for y in np.linspace(-0.40, 0.20, 13)]
        s = [M.tube(spine, 0.080, 0.074, sides=7, taper=lambda t: 0.06 + 1.02 * math.sin(math.pi * min(1.0, 0.04 + 0.70 * t ** 1.35)) ** 1.0), M.tube([spine[-1], (0.02, 0.255, 0.045), (0, 0.300, 0.085)], 0.055, sides=6, taper=lambda t: 1.0 - 0.25 * t)]
        s += [body([(0.285, 0.026, 0.026, 0.098), (0.325, 0.034, 0.028, 0.098), (0.385, 0.020, 0.013, 0.090), (0.425, 0.014, 0.010, 0.088)], 7), body([(0.315, 0.022, 0.009, 0.070), (0.405, 0.012, 0.006, 0.052)], 5)]
        s += [M.tube([(e * 0.016, 0.300, 0.118), (e * 0.030, 0.255, 0.148), (e * 0.034, 0.215, 0.150)], 0.014, sides=4, taper=lambda t: 1.2 - 1.0 * t) for e in (-1, 1)] + [cone((p[0], p[1], p[2] + 0.030), (p[0], p[1] - 0.022, p[2] + 0.072), 0.012, 3) for p in spine[3:12]]
        for e in (-1, 1):
            root, elbow = np.array([e * 0.030, 0.10, 0.035]), np.array([e * 0.135, 0.150, 0.150])
            tips = [np.array([e * 0.345, 0.075, 0.165]), np.array([e * 0.300, -0.050, 0.125]), np.array([e * 0.195, -0.115, 0.080]), np.array([e * 0.050, -0.060, 0.025])]
            s += [M.tube([root, elbow], 0.022, sides=5), *(M.tube([elbow, (elbow + t) / 2 + np.array([0, 0, 0.018]), t], 0.013, sides=4, taper=lambda u: 1.1 - 0.7 * u) for t in tips[:3])]
            web = [tips[0], (tips[0] + tips[1]) / 2 * 0.90 + elbow * 0.10, tips[1], (tips[1] + tips[2]) / 2 * 0.90 + elbow * 0.10, tips[2], (tips[2] + tips[3]) / 2 * 0.92 + elbow * 0.08, tips[3]]
            tri = np.array([[elbow, a, b] for a, b in zip(web, web[1:])] + [[elbow, tips[3], root]])
            n = np.cross(tri[0, 1] - tri[0, 0], tri[0, 2] - tri[0, 0]); n = n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
            s.append(M.thicken(tri, np.broadcast_to(n, tri.shape), 0.008))
        s += [M.tube([(e * 0.035, y, -0.02), (e * 0.055, y - 0.03, -0.065), (e * 0.045, y - 0.065, -0.060)], 0.018, sides=4) for e in (-1, 1) for y in (0.11, -0.06)] + [blade((spine[0][0], -0.385, spine[0][2]), (spine[0][0], -0.475, spine[0][2]), 0.030, (0, 0, 0), (1, 0, 0), 0.010, 4)]
        return M.join(*s)
    one = dragon(0)
    keep = [box((-0.11, -0.11, -0.42), (0.11, 0.11, 0.08)), *(box((x - 0.022, y - 0.022, 0.08), (x + 0.022, y + 0.022, 0.125)) for x, y in ((-0.088, -0.088), (0, -0.088), (0.088, -0.088), (-0.088, 0), (0.088, 0), (-0.088, 0.088), (0, 0.088), (0.088, 0.088)))]
    for a, h, r in ((TAU / 8, 0.02, 0.060), (3 * TAU / 8, 0.12, 0.065), (5 * TAU / 8, -0.03, 0.058), (7 * TAU / 8, 0.07, 0.062)):
        c = np.array([0.24 * math.cos(a), 0.24 * math.sin(a), 0])
        keep += [lathe([(r * 1.15, -0.46), (r, -0.36), (r, h), (r * 1.25, h + 0.035), (r * 1.25, h + 0.055)], 11) + c, lathe([(r * 1.35, h + 0.055), (r * 0.7, h + 0.155), (0.006, h + 0.275)], 11) + c, blade(c + np.array([0, 0, h + 0.275]), c + np.array([0.09, 0.02, h + 0.30]), 0.022, (0, 0, 0.012), (0, 0, 1), 0.006, 4), box((-0.010, r - 0.006, -0.12), (0.010, r + 0.010, -0.05)) + c]
    for k in range(4):
        a, b = (2 * k + 1) * TAU / 8, (2 * k + 3) * TAU / 8
        p, q = 0.24 * np.array([math.cos(a), math.sin(a), 0]), 0.24 * np.array([math.cos(b), math.sin(b), 0])
        keep.append(M.strut(p + np.array([0, 0, -0.31]), q + np.array([0, 0, -0.31]), 0.040, 0.24, up=(0, 0, 1), sides=4))
        keep += [M.strut(p + (q - p) * t + np.array([0, 0, -0.20]), p + (q - p) * t + np.array([0, 0, -0.155]), 0.036, sides=4) for t in (0.32, 0.5, 0.68)]
    keep += [M.strut((0, 0, 0.08), (0, 0, 0.30), 0.012, sides=4), blade((0, 0, 0.27), (0.13, 0, 0.26), 0.035, (0, 0, 0.018), (0, 0, 1), 0.007, 5), lathe([(0.14, -0.72), (0.34, -0.55), (0.40, -0.46), (0.30, -0.42)], 13)]
    return still(*keep), [troop(lambda k: one, 4, 0.66, 0.05, 1.05, 17, lean(12, 6), bank=0.35, hop=0.08), troop(lambda k: one, 3, 0.60, 0.12, 0.90, -22, lean(-40, 16), bank=0.35, hop=0.05)]


def ant(k=0):
    s = [ball((0, -0.085, 0.060), (0.036, 0.052, 0.036), 1), ball((0, 0.0, 0.055), (0.020, 0.034, 0.020), 0), ball((0, 0.062, 0.066), (0.028, 0.030, 0.025), 1)]
    for e in (-1, 1):
        s += [M.tube([(e * 0.014, y, 0.052), (e * 0.062, y * 2.0 + 0.01 * f, 0.075), (e * 0.088, y * 2.9 + 0.02 * f, 0.004)], 0.009, sides=3) for y, f in ((0.022, 1), (0.0, -1), (-0.022, 1))]
        s += [M.tube([(e * 0.012, 0.085, 0.078), (e * 0.034, 0.110, 0.112), (e * 0.038, 0.150, 0.108)], 0.007, sides=3), cone((e * 0.010, 0.086, 0.058), (e * 0.004, 0.112, 0.052), 0.007, 3)]
    return M.join(*s)


def picnic():
    """A cake on a cloth, nobody looking, and two lines of ants."""
    crumb = lambda kind: {0: ball((0, 0.01, 0.135), (0.044, 0.044, 0.036), 1), 1: outward(M.skin([np.array([(-0.045, -0.02, z), (0.045, -0.02, z), (0.0, 0.075, z)]) for z in (0.110, 0.155)])), 2: ball((0, 0, 0.140), (0.030, 0.030, 0.032), 1)}[kind]
    kinds = [M.join(ant(), crumb(k)) for k in range(3)] + [ant()]
    cake = [lathe([(0.27, -0.215), (0.30, -0.200), (0.29, -0.190)], 22), lathe([(0.06, -0.31), (0.05, -0.215)], 10), lathe([(0.13, -0.325), (0.12, -0.305)], 14)]
    a = np.linspace(0.50, TAU - 0.12, 26)                                                # the slice that has gone already
    slab = lambda z0, z1, r: outward(M.skin([np.concatenate([[(0.0, 0.0, z)], np.column_stack([r * np.cos(a), r * np.sin(a), 0 * a + z])]) for z in (z0, z1)]))
    cake += [slab(-0.190, -0.105, 0.215), slab(-0.105, -0.085, 0.225), slab(-0.085, 0.000, 0.215), slab(0.000, 0.030, 0.232)]
    cake += [q for t in np.linspace(0.62, TAU - 0.25, 10) for q in (ball((0.185 * math.cos(t), 0.185 * math.sin(t), 0.052), (0.028,) * 3, 1), M.tube([(0.185 * math.cos(t), 0.185 * math.sin(t), 0.07), (0.180 * math.cos(t), 0.180 * math.sin(t), 0.105), (0.165 * math.cos(t), 0.165 * math.sin(t), 0.125)], 0.007, sides=3))]
    candle = [lathe([(0.016, 0.028), (0.016, 0.150)], 7) + np.array([-0.05, 0.0, 0]), lathe([(0.003, 0.15), (0.017, 0.180), (0.012, 0.205), (0.002, 0.245)], 6) + np.array([-0.05, 0, 0])]
    n, cloth = 13, []
    g = np.linspace(-0.44, 0.44, n)
    cloth.append(outward(M.sheet(lambda u, v: (u, v, -0.345 + 0.016 * math.sin(11 * u + 1) * math.sin(9 * v)), g, g, 0.012)))
    cloth += [M.tube([(x, v, -0.336 + 0.016 * math.sin(11 * x + 1) * math.sin(9 * v)) for v in g], 0.016, 0.008, sides=4) for x in g[1::3]] + [M.tube([(u, y, -0.336 + 0.016 * math.sin(11 * u + 1) * math.sin(9 * y)) for u in g], 0.016, 0.008, sides=4) for y in g[1::3]]
    return still(*cake, *candle, *cloth), [troop(lambda k: kinds[k % 4], 13, 0.80, -0.35, 1.15, 9), troop(lambda k: kinds[(k + 1) % 4], 9, 0.42, -0.325, 0.85, -12)]


def penguinmarch():
    """An igloo with a fish outside it, and everybody walking round in a line."""
    def bird(k):
        rock = 0.12 * (1 if k % 2 else -1)
        s = [lathe([(0.030, 0.012), (0.062, 0.040), (0.070, 0.100), (0.056, 0.165), (0.038, 0.205), (0.034, 0.222)], 10), ball((0, 0.008, 0.238), (0.041, 0.044, 0.040), 1), cone((0, 0.044, 0.238), (0, 0.098, 0.228), 0.014, 5), *(blade((e * 0.050, 0.0, 0.180), (e * 0.112, -0.02, 0.075), 0.022, (e * 0.018, 0, 0.012), (0, 1, 0), 0.010, 5) for e in (-1, 1)), blade((0, -0.050, 0.035), (0, -0.105, 0.008), 0.018, (0, 0, 0), (1, 0, 0), 0.010, 4)]
        s += [ball((e * 0.028, 0.030, 0.010 + 0.02 * (e * rock > 0)), (0.024, 0.040, 0.010), 0) for e in (-1, 1)]
        c, q = math.cos(rock), math.sin(rock)
        return M.place(M.join(*s), np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]]))
    two = [bird(0), bird(1)]
    snow = []
    for j in range(5):                                                                   # the dome in courses of blocks
        h0, h1 = j * 0.285, (j + 1) * 0.285 - 0.030
        n = (15, 14, 12, 9, 5)[j]
        for k in range(n):
            a0, a1 = TAU * (k + 0.5 * (j % 2)) / n + 0.022, TAU * (k + 1 + 0.5 * (j % 2)) / n - 0.022
            if j < 2 and abs((((a0 + a1) / 2) + math.pi) % TAU - math.pi) < 0.34:
                continue
            p = lambda r, a, h: (r * math.cos(h) * math.cos(a), r * math.cos(h) * math.sin(a), r * math.sin(h) - 0.34)
            snow.append(outward(M.skin([np.array([p(r, a0, h0), p(r, a1, h0), p(r, a1, h1), p(r, a0, h1)]) for r in (0.285, 0.335)])))
    porch = [M.strut((0.40, 0.125 * math.cos(a), -0.34 + 0.165 * math.sin(a)), (0.29, 0.125 * math.cos(a), -0.34 + 0.165 * math.sin(a)), 0.062, 0.050, up=(0, math.cos(a), math.sin(a)), sides=4) for a in np.linspace(0.15, math.pi - 0.15, 6)]
    fish = body([(-0.07, 0.003, 0.014, 0), (-0.03, 0.010, 0.022, 0), (0.02, 0.014, 0.026, 0), (0.06, 0.006, 0.010, 0)], 7)
    hole = [ring(0.075, 0.022, -0.345, 12, c=(0.50, 0.0)), M.place(M.join(fish, blade((0, -0.06, 0), (0, -0.115, 0), 0.026, (0, 0, 0), (0, 0, 1), 0.006, 4)), np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]]), (0.50, 0, -0.25))]
    floe = [lathe([(0.30, -0.56), (0.72, -0.42), (0.95, -0.37), (0.95, -0.352), (0.02, -0.350)], 17)]
    flag = [M.strut((0, 0, 0.0), (0, 0, 0.36), 0.012, sides=4), blade((0, 0, 0.33), (0, 0.15, 0.32), 0.040, (0, 0, 0.018), (0, 0, 1), 0.007, 5)]
    return still(*snow, *porch, *hole, *floe, *flag), [troop(lambda k: two[k % 2], 15, 0.80, -0.35, 1.18, 7)]


def oakchase():
    """An oak in leaf, and the squirrels who have been chasing each other round it since breakfast."""
    def squirrel(k):
        s = [body([(-0.075, 0.020, 0.024, 0.045), (-0.035, 0.034, 0.038, 0.045), (0.030, 0.026, 0.028, 0.050), (0.065, 0.016, 0.018, 0.058)], 8), body([(0.060, 0.018, 0.020, 0.075), (0.090, 0.025, 0.024, 0.075), (0.135, 0.009, 0.009, 0.062)], 7), *ears(0.080, 0.092, 0.013, 0.034, 0.008)]
        s += [M.tube([(0, -0.070, 0.050), (0, -0.130, 0.075), (0, -0.165, 0.130), (0, -0.215, 0.165), (0, -0.245, 0.135)], 0.066, 0.055, sides=7, taper=lambda t: 0.45 + 0.75 * math.sin(math.pi * min(1, 0.10 + 0.85 * t)))]
        return M.join(*s, *(M.tube([(e * 0.024, 0.045, 0.035), (e * 0.036, 0.085, 0.022), (e * 0.034, 0.130, 0.006)], 0.014, sides=4) for e in (-1, 1)), *(M.tube([(e * 0.030, -0.045, 0.035), (e * 0.040, -0.070, 0.022), (e * 0.036, -0.120, 0.006)], 0.018, sides=4) for e in (-1, 1)))
    one = squirrel(0)
    rng = np.random.default_rng(1409)
    trunk = [M.tube([(0, 0, -0.68), (0.012, 0, -0.45), (-0.01, 0.01, -0.15), (0.01, 0, 0.16), (0, 0, 0.36)], 0.21, sides=9, taper=lambda t: 1.35 - 0.95 * t + 0.4 * (1 - t) ** 6)]
    trunk += [M.tube([(0.07 * math.cos(a), 0.07 * math.sin(a), -0.60), (0.20 * math.cos(a), 0.20 * math.sin(a), -0.69), (0.33 * math.cos(a), 0.33 * math.sin(a), -0.73)], 0.085, sides=5, taper=lambda t: 1.1 - 0.9 * t) for a in np.arange(6) * TAU / 6 + 0.2]
    crown = []
    for a, h, q in [(k * 2.4, 0.18 + 0.07 * (k % 5), 0.34 - 0.03 * (k % 5)) for k in range(10)]:
        tip = np.array([q * math.cos(a), q * math.sin(a), h + 0.16])
        trunk.append(M.tube([(0, 0, h - 0.16), tip * np.array([0.5, 0.5, 1]) + np.array([0, 0, -0.08]), tip], 0.060, sides=5, taper=lambda t: 1.1 - 0.7 * t))
        for _ in range(4):
            c = tip + rng.normal(size=3) * np.array([0.065, 0.065, 0.055])
            crown.append(ball(c, rng.uniform(0.072, 0.112, 3), 1))
    hole = [M.place(ring(0.048, 0.024, 0, 10), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0.0, -0.082, 0.02)), *(M.tube([(0.09 * math.cos(a), 0.09 * math.sin(a), z), (0.16 * math.cos(a), 0.16 * math.sin(a), z + 0.02)], 0.022, sides=4) for a, z in ((1.0, -0.12), (4.0, -0.28)))]
    ladder = [M.tube([(0.16 * (1.25 - 0.4 * u) * math.cos(3 * TAU * u), 0.16 * (1.25 - 0.4 * u) * math.sin(3 * TAU * u), -0.56 + 0.70 * u) for u in np.linspace(0, 1, 44)], 0.022, sides=4)]   # the ivy they run on
    return still(*trunk, *crown, *hole, *ladder), [troop(lambda k: one, 4, 0.29, -0.40, 1.30, 38, lean(14, 0), bank=-0.25), troop(lambda k: one, 5, 0.62, -0.62, 1.30, -24, bank=0.0), troop(lambda k: one, 5, 0.62, 0.36, 1.2, 28, lean(18, 10), hop=0.05)]


def bigparade():
    """The circus come to town: elephants tail to trunk round the tent, with a ball for one of them."""
    def elephant(k):
        s = [body([(-0.17, 0.040, 0.050, 0.175), (-0.13, 0.082, 0.085, 0.175), (0.0, 0.092, 0.096, 0.180), (0.10, 0.074, 0.082, 0.190), (0.14, 0.045, 0.055, 0.200)], 10), ball((0, 0.175, 0.232), (0.062, 0.064, 0.066), 1)]
        s += [M.tube([(e * 0.052, y, 0.13), (e * 0.054, y + 0.018 * e * f, 0.06), (e * 0.054, y + 0.036 * e * f, 0.004)], 0.054, sides=7, taper=lambda t: 1.05 - 0.05 * t) for e in (-1, 1) for y, f in ((0.095, 1), (-0.105, -1))]
        s += [M.tube([(0, 0.215, 0.215), (0, 0.262, 0.165), (0, 0.285, 0.130), (0, 0.330, 0.128), (0, 0.352, 0.155)], 0.042, sides=6, taper=lambda t: 1.1 - 0.6 * t), M.tube([(0, -0.17, 0.20), (0, -0.215, 0.165), (0, -0.235, 0.135)], 0.014, sides=4)]
        s += [outward(M.sheet(lambda u, v, e=e: (e * (0.052 + 0.085 * u), 0.165 - 0.075 * u * (1 - 0.3 * v), 0.245 + 0.085 * v * (0.55 + 0.45 * math.sin(math.pi * u)) - 0.02 * u), np.linspace(0, 1, 5), np.linspace(-1, 0.8, 5), 0.010)) for e in (-1, 1)]
        s += [M.tube([(e * 0.028, 0.222, 0.198), (e * 0.036, 0.265, 0.180), (e * 0.032, 0.300, 0.192)], 0.013, sides=4, taper=lambda t: 1.1 - 0.7 * t) for e in (-1, 1)]
        s += [outward(M.sheet(lambda u, v: (0.100 * math.sin(1.25 * u), 0.085 * v, 0.182 + 0.103 * math.cos(1.25 * u)), np.linspace(-1, 1, 7), np.linspace(-1, 1, 3), 0.010)), cone((0, 0.165, 0.292), (0, 0.160, 0.385), 0.022, 5), blade((0, 0.160, 0.370), (0, 0.095, 0.430), 0.020, (0, 0, 0.012), (1, 0, 0), 0.008, 5)]
        return M.join(*s, *([p * 1.1 + np.array([0, -0.02, 0.275]) for p in person(0, 0.02)] if k % 2 else []))
    two = [elephant(0), elephant(1)]
    n = 16
    t = np.arange(n) * TAU / n
    tent = [outward(M.skin([np.column_stack([r * (1 + s * 0.03 * (np.arange(n) % 2)) * np.cos(t), r * (1 + s * 0.03 * (np.arange(n) % 2)) * np.sin(t), 0 * t + z]) for r, z, s in ((0.265, -0.36, 0), (0.265, -0.13, 0), (0.320, -0.145, 1), (0.312, -0.120, 1), (0.150, 0.040, 0), (0.050, 0.180, 0), (0.012, 0.250, 0))]))]
    tent += [M.tube([(r * 1.02 * math.cos(a), r * 1.02 * math.sin(a), z + 0.004) for r, z in ((0.312, -0.120), (0.150, 0.040), (0.050, 0.180), (0.012, 0.250))], 0.014, sides=4) for a in t[::2]] + [M.tube([(0.268 * math.cos(a), 0.268 * math.sin(a), z) for z in (-0.355, -0.14)], 0.016, sides=4) for a in t[::2]]
    tent += [M.strut((0, 0, 0.24), (0, 0, 0.40), 0.012, sides=4), blade((0, 0, 0.375), (0.13, 0, 0.365), 0.035, (0, 0, 0.018), (0, 0, 1), 0.007, 5)]
    lamps = [q for a in np.arange(8) * TAU / 8 + 0.2 for q in (M.tube([(0.31 * math.cos(a), 0.31 * math.sin(a), -0.12), (0.62 * math.cos(a), 0.62 * math.sin(a), -0.055), (0.93 * math.cos(a), 0.93 * math.sin(a), 0.10)], 0.007, sides=3), *(ball((r * math.cos(a), r * math.sin(a), z), (0.018,) * 3, 0) for r, z in ((0.45, -0.105), (0.62, -0.075), (0.78, -0.005))), M.strut((0.93 * math.cos(a), 0.93 * math.sin(a), -0.36), (0.93 * math.cos(a), 0.93 * math.sin(a), 0.12), 0.014, sides=4))]
    return still(*tent, *lamps, ring(0.45, 0.012, -0.362, 36), ring(0.93, 0.014, -0.362, 48)), [troop(lambda k: two[k % 2], 7, 0.69, -0.36, 0.98, 8)]


def gull(k=0):
    lift = 0.10 * math.sin(2.1 * k)
    s = [body([(-0.095, 0.008, 0.008, 0.004), (-0.04, 0.024, 0.024, 0.0), (0.025, 0.028, 0.028, 0.0), (0.070, 0.018, 0.018, 0.008)], 7), ball((0, 0.086, 0.014), (0.020, 0.024, 0.019), 0), cone((0, 0.104, 0.012), (0, 0.140, 0.004), 0.008, 4), blade((0, -0.08, 0.002), (0, -0.155, 0.0), 0.032, (0, 0, 0), (1, 0, 0), 0.007, 4)]
    return M.join(*s, *(M.tube([(e * 0.018, 0.022, 0.012), (e * 0.105, 0.045, 0.062 + 0.3 * lift), (e * 0.185, 0.005, 0.055 + 0.5 * lift), (e * 0.245, -0.050, 0.030 + 0.3 * lift)], 0.066, 0.010, up=(0, 0, 1), sides=4, taper=lambda t: 1.0 - 0.93 * t ** 1.6) for e in (-1, 1)))


def trawler():
    """A trawler coming home, and every gull on that coast."""
    three = [gull(k) for k in range(3)]
    hull = [body([(-0.34, 0.110, 0.070, -0.06), (-0.26, 0.135, 0.085, -0.07), (0.04, 0.135, 0.085, -0.07), (0.22, 0.090, 0.090, -0.050), (0.35, 0.012, 0.075, -0.015)], 11), M.tube([(0.0, -0.345, 0.0), (0.118, -0.32, 0.0), (0.142, -0.10, 0.008), (0.132, 0.10, 0.018), (0.080, 0.25, 0.040), (0, 0.375, 0.075), (-0.080, 0.25, 0.040), (-0.132, 0.10, 0.018), (-0.142, -0.10, 0.008), (-0.118, -0.32, 0.0)], 0.024, sides=4, closed=True)]
    hull += [box((-0.075, 0.02, 0.0), (0.075, 0.155, 0.135)), box((-0.095, 0.0, 0.135), (0.095, 0.175, 0.155)), *(box((x - 0.018, 0.150, 0.075), (x + 0.018, 0.162, 0.115)) for x in (-0.045, 0.0, 0.045)), lathe([(0.030, 0.15), (0.028, 0.235), (0.036, 0.245), (0.036, 0.258)], 9) + np.array([0, 0.05, 0])]
    hull += [M.strut((0, -0.03, 0.0), (0, -0.03, 0.42), 0.020, sides=5), M.strut((0, -0.02, 0.10), (0, -0.33, 0.31), 0.016, sides=4), M.tube([(0, -0.03, 0.41), (0, -0.18, 0.35), (0, -0.33, 0.315)], 0.007, sides=3), M.tube([(0, -0.03, 0.41), (0, 0.17, 0.25), (0, 0.36, 0.085)], 0.007, sides=3)]
    mesh_, rng = [], np.random.default_rng(1411)                                          # the net, full, on its way in
    bag = lambda h, a: (0.090 * math.sin(math.pi * min(1, 0.10 + 0.86 * h)) ** 0.7 * math.cos(a), -0.33 + 0.090 * math.sin(math.pi * min(1, 0.10 + 0.86 * h)) ** 0.7 * math.sin(a), 0.29 - 0.27 * h)
    mesh_ += [M.tube([bag(h, a + e * 1.6 * h) for h in np.linspace(0, 1, 9)], 0.008, sides=3) for a in np.arange(7) * TAU / 7 for e in (-1, 1)]
    mesh_ += [M.place(M.join(body([(-0.035, 0.004, 0.010, 0), (0.0, 0.010, 0.017, 0), (0.035, 0.004, 0.006, 0)], 5), blade((0, -0.03, 0), (0, -0.06, 0), 0.014, (0, 0, 0), (0, 0, 1), 0.005, 3)), seat(np.array([math.cos(q), math.sin(q), 0.4])), (0.035 * math.cos(q), -0.33 + 0.035 * math.sin(q), z)) for q, z in zip(rng.uniform(0, TAU, 9), np.linspace(0.08, 0.20, 9))]
    sea = [M.tube([(r * math.cos(t), r * math.sin(t), -0.115 + 0.022 * math.sin(w * t)) for t in np.arange(52) * TAU / 52], 0.013, sides=3, closed=True) for r, w in ((0.46, 8), (0.66, 11), (0.93, 15))]
    return M.place(still(*hull, *mesh_, *sea), None, (0, -0.10, 0)), [troop(lambda k: three[k % 3], 9, 0.72, 0.18, 1.0, 24, lean(12, 6), bank=0.35, hop=0.08), troop(lambda k: three[(k + 1) % 3], 7, 0.48, 0.44, 0.95, -30, lean(-14, 8), bank=0.4, hop=0.06), troop(lambda k: three[(k + 2) % 3], 5, 0.86, 0.0, 0.95, 19, lean(-8, 10), bank=0.3, hop=0.05)]


def turtlereef():
    """A coral head with a hundred small fish at home in it, and the turtles who come to be cleaned."""
    def turtle(k):
        s = [M.place(lathe([(0.03, -0.034), (0.118, -0.016), (0.140, 0.0), (0.125, 0.022), (0.080, 0.046), (0.012, 0.056)], 12), np.diag([0.86, 1.12, 1.0])), ball((0, 0.190, 0.008), (0.030, 0.042, 0.028), 1), M.tube([(0, 0.13, 0.0), (0, 0.17, 0.006)], 0.040, sides=5)]
        beat = 0.06 * math.sin(2.2 * k)
        s += [blade((e * 0.085, 0.095, -0.005), (e * 0.285, 0.010, 0.035 + beat), 0.040, (e * 0.02, 0.050, 0.02), (0, 1, 0), 0.012, 7) for e in (-1, 1)] + [blade((e * 0.070, -0.125, -0.005), (e * 0.125, -0.215, -0.012), 0.030, (e * 0.012, 0, 0), (1, 0.3, 0), 0.010, 5) for e in (-1, 1)]
        s += [M.tube([(0.86 * r * math.cos(a), 1.12 * r * math.sin(a), z + 0.004) for r, z in ((0.125, 0.022), (0.080, 0.046), (0.040, 0.053))], 0.008, sides=3) for a in np.arange(6) * TAU / 6 + 0.5] + [ring(0.082, 0.008, 0.047, 6) * np.array([0.86, 1.12, 1.0])]
        return M.join(*s)
    two = [turtle(0), turtle(1)]
    rng = np.random.default_rng(1413)
    head = [lathe([(0.14, -0.40), (0.24, -0.30), (0.20, -0.18), (0.06, -0.12)], 12)]
    for i, d in enumerate(M.relaxed(26, 1413, rounds=50, jitter=0.0)):
        if d[2] < -0.45:
            continue
        base = np.array([0, 0, -0.24]) + d * np.array([0.17, 0.17, 0.10])
        if i % 3 == 0:                                                                   # a plate, a finger bunch, a tube
            head += [M.tube([base, base + d * 0.14], 0.040, sides=5), M.place(lathe([(0.02, -0.012), (0.105, 0.010), (0.112, 0.022), (0.04, 0.012)], 11), None, base + d * 0.15)]
        elif i % 3 == 1:
            for _ in range(5):
                e = d + rng.normal(size=3) * 0.42; e /= np.linalg.norm(e); l = rng.uniform(0.15, 0.27)
                head += [M.tube([base, base + e * l * 0.6, base + e * l + np.array([0, 0, 0.02])], 0.038, sides=5, taper=lambda t: 1.1 - 0.35 * t), ball(base + e * l + np.array([0, 0, 0.02]), (0.017,) * 3, 0)]
        else:
            head += [M.place(M.join(lathe([(0.030, 0.0), (0.036, q), (0.026, q), (0.022, q - 0.04)], 8)), seat(d + np.array([0, 0, 0.5])), base + 0.045 * np.array([math.cos(g), math.sin(g), 0])) for g, q in ((0.3, 0.20), (2.4, 0.26), (4.5, 0.17))]
    def small(k):
        return M.join(body([(-0.030, 0.003, 0.010, 0), (0.0, 0.010, 0.022, 0), (0.030, 0.005, 0.009, 0)], 6), blade((0, -0.025, 0), (0, -0.056, 0), 0.018, (0, 0, 0), (0, 0, 1), 0.005, 3))
    f = small(0)
    return still(*head), [troop(lambda k: two[k % 2], 5, 0.68, 0.02, 1.05, 11, lean(16, 8), bank=0.3, hop=0.06), troop(lambda k: two[(k + 1) % 2], 3, 0.62, 0.05, 0.95, -14, lean(-42, 14), bank=0.3), troop(lambda k: f, 24, 0.40, 0.04, 1.0, 34, lean(10, -14), hop=0.09), troop(lambda k: f, 20, 0.36, 0.22, 1.0, -40, lean(-16, 12), hop=0.07)]


def sheepdog():
    """A pen with its gate open, a flock that has seen it, and one dog."""
    def sheep(k):
        rng = np.random.default_rng(1500 + k)
        s = [body([(-0.085, 0.040, 0.040, 0.120), (-0.04, 0.062, 0.062, 0.120), (0.045, 0.060, 0.060, 0.122), (0.085, 0.036, 0.038, 0.128)], 8), body([(0.080, 0.024, 0.028, 0.150), (0.115, 0.024, 0.027, 0.148), (0.160, 0.014, 0.016, 0.122)], 7), *legs(((0.055, -0.055), 0.032), 0.085, 0.003, 0.018, 0.020)]
        for d in M.relaxed(14, 1500, rounds=20, jitter=0.2):
            p = np.array([0, -0.005, 0.122]) + d * np.array([0.052, 0.078, 0.052])
            s.append(ball(p, (0.027 + 0.004 * rng.random(),) * 3, 0))
        return M.join(*s, *(blade((e * 0.020, 0.100, 0.162), (e * 0.060, 0.090, 0.142), 0.012, (0, 0, 0.004), (0, 1, 0), 0.007, 4) for e in (-1, 1)))
    def dog():
        s = [body([(-0.10, 0.020, 0.024, 0.085), (-0.05, 0.032, 0.036, 0.080), (0.05, 0.030, 0.036, 0.078), (0.10, 0.020, 0.026, 0.085)], 8), body([(0.105, 0.022, 0.022, 0.100), (0.140, 0.022, 0.020, 0.098), (0.195, 0.009, 0.009, 0.088)], 7), *ears(0.128, 0.115, 0.016, 0.030, 0.010), M.tube([(0, -0.10, 0.085), (0, -0.160, 0.060), (0, -0.215, 0.078)], 0.034, sides=5, taper=lambda t: 0.6 + 1.1 * t * (1 - t) + 0.1 * (1 - t))]
        return M.join(*s, *(M.tube([(e * 0.022, y, 0.065), (e * 0.028, y + 0.35 * r, 0.032), (e * 0.026, y + r, 0.004)], 0.018, sides=4) for e, y, r in ((-1, 0.08, 0.085), (1, 0.08, 0.040), (-1, -0.08, -0.080), (1, -0.08, -0.035))))
    three, d = [sheep(k) for k in range(3)], dog()
    fence, n = [], 12
    for k in range(n):
        a, b = TAU * k / n, TAU * (k + 1) / n
        p, q = 0.27 * np.array([math.cos(a), math.sin(a), 0]), 0.27 * np.array([math.cos(b), math.sin(b), 0])
        fence.append(M.strut(p + np.array([0, 0, -0.30]), p + np.array([0, 0, -0.10]), 0.022, sides=4))
        if k == 0:                                                                       # the gate, open
            q = p + 0.15 * np.array([math.cos(a + 0.5), math.sin(a + 0.5), 0])
            fence.append(M.strut(p + np.array([0, 0, -0.27]), q + np.array([0, 0, -0.14]), 0.010, sides=4))
        fence += [M.strut(p + np.array([0, 0, z]), q + np.array([0, 0, z]), 0.012, 0.022, up=(0, 0, 1), sides=4) for z in (-0.26, -0.20, -0.14)]
    thorn = [M.tube([(0, 0, -0.34), (0.03, 0.01, -0.10), (0.0, 0.03, 0.10), (0.08, 0.02, 0.26)], 0.060, sides=6, taper=lambda t: 1.2 - 0.7 * t)] + [M.tube([(0.0, 0.03, 0.08), tuple(np.array([q * math.cos(a), q * math.sin(a), h]) * np.array([0.55, 0.55, 1]) - np.array([0, 0, 0.05])), (q * math.cos(a) + 0.05, q * math.sin(a), h)], 0.030, sides=4, taper=lambda t: 1.1 - 0.7 * t) for a, q, h in ((0.2, 0.22, 0.30), (1.5, 0.18, 0.36), (2.8, 0.20, 0.27), (4.1, 0.17, 0.33), (5.3, 0.21, 0.24))]
    thorn += [ball((q * math.cos(a) + 0.05, q * math.sin(a), h + 0.03), (0.105, 0.095, 0.060), 1) for a, q, h in ((0.2, 0.22, 0.30), (1.5, 0.18, 0.36), (2.8, 0.20, 0.27), (4.1, 0.17, 0.33), (5.3, 0.21, 0.24))]
    hill = [lathe([(0.20, -0.50), (0.72, -0.37), (0.96, -0.315), (0.70, -0.302), (0.02, -0.300)], 20)]
    one = lambda k: d * 1.05 if k == 0 else three[k % 3] + np.array([0.05 * (-1) ** k, 0, 0])
    r, row = 0.72, []
    for k in range(12):                                                                  # the dog, a gap, the flock
        a = 0.0 if k == 0 else 0.62 + 0.43 * (k - 1)
        o, way = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
        row.append(M.place(one(k) * 1.12, np.column_stack([np.cross(way, (0, 0, 1.0)), way, (0, 0, 1.0)]), o * r + np.array([0, 0, -0.305])))
    return still(*fence, *thorn, *hill), [(None, (0.0, 1.0, 0.0), 11, M.place(M.join(*row), TO_Y))]


def marchingband():
    """A bandstand, and the band, who would rather walk."""
    def player(k):
        s = [lathe([(0.026, 0.105), (0.040, 0.125), (0.046, 0.200), (0.030, 0.222)], 8), ball((0, 0.004, 0.252), (0.026, 0.028, 0.030), 1), lathe([(0.030, 0.270), (0.036, 0.330), (0.034, 0.336)], 8), M.strut((0, 0.024, 0.276), (0, 0.056, 0.272), 0.044, 0.007, sides=4), blade((0, 0.018, 0.33), (0, 0.010, 0.400), 0.013, (0, 0.006, 0), (1, 0, 0), 0.010, 5)]
        s += [M.tube([(-0.018, 0, 0.11), (-0.020, 0.050, 0.075), (-0.020, 0.038, 0.012)], 0.024, sides=4), M.tube([(0.018, 0, 0.11), (0.020, 0.0, 0.055), (0.020, -0.020, 0.0)], 0.024, sides=4)]
        arm = lambda e, hand, bend: M.tube([(e * 0.040, 0, 0.205), bend, hand], 0.018, sides=4)
        if k == 0:                                                                       # the big drum
            s += [M.strut((-0.050, 0.105, 0.160), (0.050, 0.105, 0.160), 0.160, sides=14), *(M.place(ring(0.082, 0.014, 0, 14), np.array([[0, 0, 1.0], [1.0, 0, 0], [0, 1.0, 0]]), (x, 0.105, 0.160)) for x in (-0.048, 0.048)), arm(1, (0.085, 0.090, 0.165), (0.090, 0.020, 0.180)), arm(-1, (-0.085, 0.120, 0.200), (-0.095, 0.020, 0.210)), ball((-0.075, 0.125, 0.185), (0.020,) * 3, 0)]
        elif k == 1:                                                                     # trumpet
            s += [M.strut((0, 0.030, 0.250), (0, 0.130, 0.258), 0.012, sides=4), cone((0, 0.180, 0.262), (0, 0.105, 0.256), 0.034, 9), M.tube([(0, 0.05, 0.250), (0, 0.055, 0.228), (0, 0.105, 0.232), (0, 0.110, 0.255)], 0.009, sides=3), arm(1, (0.010, 0.080, 0.238), (0.070, 0.030, 0.180)), arm(-1, (-0.010, 0.080, 0.238), (-0.070, 0.030, 0.180))]
        elif k == 2:                                                                     # the bass horn, over everybody's head
            s += [M.tube([(0.02, 0.030, 0.245), (0.070, 0.050, 0.180), (0.055, 0.045, 0.100), (-0.055, 0.0, 0.100), (-0.075, -0.030, 0.200), (-0.050, -0.030, 0.310)], 0.030, sides=6, taper=lambda t: 0.5 + 0.9 * t), M.place(lathe([(0.014, -0.02), (0.030, 0.045), (0.085, 0.085), (0.080, 0.085), (0.02, 0.04)], 12), lean(-38, 0), (-0.045, -0.020, 0.325)), arm(1, (0.055, 0.060, 0.140), (0.080, 0.02, 0.170)), arm(-1, (-0.03, 0.055, 0.130), (-0.070, 0.02, 0.165))]
        elif k == 3:                                                                     # side drum
            s += [lathe([(0.052, 0.100), (0.052, 0.150)], 12) + np.array([0, 0.080, 0]), *(ring(0.053, 0.010, z, 12, c=(0, 0.080)) for z in (0.102, 0.150)), *(q for e in (-1, 1) for q in (arm(e, (e * 0.045, 0.070, 0.185), (e * 0.075, 0.010, 0.165)), M.strut((e * 0.045, 0.070, 0.185), (e * 0.012, 0.105, 0.155), 0.007, sides=3)))]
        else:                                                                            # the one in front, with the stick
            s += [arm(1, (0.075, 0.055, 0.330), (0.090, 0.020, 0.250)), arm(-1, (-0.060, 0.0, 0.130), (-0.085, -0.010, 0.175)), M.strut((0.075, 0.055, 0.200), (0.075, 0.055, 0.440), 0.010, sides=4), ball((0.075, 0.055, 0.450), (0.020,) * 3, 1)]
        return M.join(*s)
    five = [player(k) for k in range(5)]
    n = 8
    stand = [lathe([(0.26, -0.36), (0.26, -0.27), (0.25, -0.265)], n), lathe([(0.285, 0.050), (0.18, 0.130), (0.06, 0.205), (0.006, 0.250)], n), ring(0.275, 0.022, 0.045, n), ball((0, 0, 0.262), (0.026,) * 3, 1), *posts(n, 0.225, -0.27, 0.06, 0.018), ring(0.225, 0.014, -0.175, n), *posts(24, 0.222, -0.27, -0.175, 0.008), *(box((-0.045, -0.31 - 0.03 * j, -0.36), (0.045, -0.24 - 0.03 * j, -0.29 - 0.03 * j)) for j in range(2))]
    stand += [M.strut((x, y, -0.27), (x, y, -0.13), 0.007, sides=3) for x, y in ((0.09, 0.05), (-0.09, 0.05), (0, -0.10))] + [M.strut((x - 0.03, y, -0.125), (x + 0.03, y, -0.125), 0.045, 0.006, up=(0, 0.6, 0.8), sides=4) for x, y in ((0.09, 0.05), (-0.09, 0.05), (0, -0.10))]
    flags = [q for a in np.arange(8) * TAU / 8 + TAU / 16 for q in (M.tube([(0.28 * math.cos(a), 0.28 * math.sin(a), 0.045), (0.60 * math.cos(a), 0.60 * math.sin(a), 0.02), (0.93 * math.cos(a), 0.93 * math.sin(a), 0.12)], 0.007, sides=3), M.strut((0.93 * math.cos(a), 0.93 * math.sin(a), -0.36), (0.93 * math.cos(a), 0.93 * math.sin(a), 0.14), 0.014, sides=4), *(cone((r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z - 0.055), 0.020, 3) for r, z in ((0.42, 0.030), (0.54, 0.020), (0.66, 0.026), (0.78, 0.062))))]
    order = (4, 1, 1, 2, 3, 0, 1, 2, 3, 1, 2, 3)
    return still(*stand, *flags), [troop(lambda k: five[order[-k]], 12, 0.66, -0.36, 1.28, 12)]


def goldfishbowl():
    """One goldfish, going round, and five cats, going round."""
    def cat(k):
        s = [body([(-0.12, 0.026, 0.030, 0.105), (-0.06, 0.040, 0.044, 0.105), (0.05, 0.036, 0.040, 0.108), (0.11, 0.022, 0.028, 0.118)], 9), ball((0, 0.150, 0.138), (0.040, 0.038, 0.036), 1), *ears(0.150, 0.158, 0.024, 0.042, 0.015), ball((0, 0.186, 0.128), (0.016, 0.012, 0.012), 0)]
        s += [M.tube([(e * 0.026, y, 0.085), (e * 0.030, y + 0.35 * r, 0.045), (e * 0.028, y + r, 0.004)], 0.022, sides=5) for e, y, r in ((-1, 0.09, 0.060), (1, 0.09, -0.030), (-1, -0.09, -0.050), (1, -0.09, 0.030))]
        s += [M.tube([(0, -0.115, 0.115), (0, -0.175, 0.130), (0.01 * (-1) ** k, -0.205, 0.200), (0.03 * (-1) ** k, -0.190, 0.265), (0.02 * (-1) ** k, -0.155, 0.285)], 0.022, sides=5, taper=lambda t: 1.1 - 0.4 * t)]
        return M.join(*s, *(M.tube([(e * 0.014, 0.190, 0.128 - 0.004 * j), (e * 0.075, 0.195, 0.134 - 0.016 * j)], 0.005, sides=3) for e in (-1, 1) for j in (0, 1)))
    two = [cat(0), cat(1)]
    fish = [body([(-0.095, 0.010, 0.022, 0.0), (-0.04, 0.036, 0.050, 0.0), (0.035, 0.040, 0.055, 0.0), (0.085, 0.020, 0.026, 0.0)], 9), *(blade((0, -0.085, e * 0.006), (0.02, -0.215, e * 0.085), 0.042, (0.03, 0, 0), (0, 0.4, 1), 0.007, 6) for e in (-1, 1)), blade((0, 0.045, 0.045), (0, -0.055, 0.115), 0.036, (0, 0, 0.01), (0, 1, 0.2), 0.008, 5), *(blade((e * 0.034, 0.03, -0.015), (e * 0.105, -0.03, -0.050), 0.024, (0, 0, 0), (0, 1, 0), 0.007, 4) for e in (-1, 1)), *(ball((e * 0.030, 0.062, 0.018), (0.013,) * 3, 0) for e in (-1, 1))]
    swim = M.join(*fish)
    R, z0 = 0.31, 0.06
    glass = [ring(R * math.cos(h), 0.011, z0 + R * math.sin(h), 36) for h in (-0.95, -0.55, -0.15, 0.25, 0.62)] + [M.tube([(R * math.cos(h) * math.cos(a), R * math.cos(h) * math.sin(a), z0 + R * math.sin(h)) for h in np.linspace(-1.05, 0.78, 11)], 0.010, sides=3) for a in np.arange(10) * TAU / 10]
    glass += [ring(0.235, 0.030, z0 + 0.225, 30, 0.022), lathe([(0.13, z0 - 0.300), (0.16, z0 - 0.270), (0.20, z0 - 0.225), (0.05, z0 - 0.222)], 16)] + [ball((q * math.cos(a), q * math.sin(a), z0 - 0.215), (0.022,) * 3, 0) for q, a in zip(np.sqrt(np.linspace(0.05, 0.95, 16)) * 0.17, np.arange(16) * 2.4)]
    weed = [M.tube([(0.06 * math.cos(a) + 0.018 * math.sin(9 * u + a), 0.06 * math.sin(a) + 0.018 * math.cos(8 * u + a), z0 - 0.22 + l * u) for u in np.linspace(0, 1, 9)], 0.026, 0.008, sides=4, taper=lambda t: 1.0 - 0.75 * t) for a, l in ((0.4, 0.30), (2.5, 0.38), (4.6, 0.25))]
    table = [lathe([(0.42, -0.275), (0.42, -0.240)], 24), ring(0.42, 0.030, -0.258, 26), M.strut((0, 0, -0.28), (0, 0, -0.50), 0.060, sides=8), *(M.tube([(0.02 * math.cos(a), 0.02 * math.sin(a), -0.44), (0.15 * math.cos(a), 0.15 * math.sin(a), -0.50), (0.24 * math.cos(a), 0.24 * math.sin(a), -0.565)], 0.040, sides=5) for a in np.arange(4) * TAU / 4)]
    return still(*glass, *weed, *table, ring(0.92, 0.012, -0.57, 48)), [troop(lambda k: two[k % 2], 6, 0.68, -0.565, 1.45, 10), troop(lambda k: swim, 1, 0.175, z0 + 0.02, 0.92, -36, bank=0.1)]


def cheeseboard():
    """A cheese with holes in it under nobody's eye, and the mice, who have got a system."""
    def mouse(k):
        s = [body([(-0.075, 0.014, 0.016, 0.038), (-0.045, 0.038, 0.038, 0.044), (0.015, 0.036, 0.036, 0.044), (0.060, 0.022, 0.022, 0.046), (0.108, 0.005, 0.005, 0.036)], 9), *(M.place(lathe([(0.004, -0.006), (0.026, -0.004), (0.028, 0.004), (0.006, 0.0)], 9), lean(70, 0), (e * 0.027, 0.045, 0.083)) for e in (-1, 1)), M.tube([(0, -0.07, 0.036), (0.02, -0.125, 0.018), (-0.015, -0.185, 0.022), (0.01, -0.235, 0.045)], 0.011, sides=4, taper=lambda t: 1.2 - 0.8 * t), ball((0, 0.112, 0.036), (0.008,) * 3, 0)]
        s += [ball((e * 0.024, y, 0.008), (0.010, 0.018, 0.008), 0) for e in (-1, 1) for y in (0.040, -0.040)]
        if k % 2:
            s.append(outward(M.skin([np.array([(-0.036, -0.055, z), (0.036, -0.055, z), (0.0, 0.040, z)]) for z in (0.086, 0.124)])))
        return M.join(*s)
    two = [mouse(0), mouse(1)]
    R, h, step = 0.33, 0.21, 0.040
    a = np.linspace(0.42, TAU - 0.42, 30)
    outline = np.concatenate([[(0.0, 0.0)], np.column_stack([R * np.cos(a), R * np.sin(a)])])
    q = np.arange(11) * TAU / 11
    holes = [np.column_stack([x + r * np.cos(q), y + r * np.sin(q)]) for x, y, r in ((-0.18, 0.09, 0.050), (-0.05, 0.19, 0.034), (0.06, 0.12, 0.026), (-0.12, -0.14, 0.060), (0.05, -0.18, 0.036), (-0.24, -0.02, 0.026), (-0.075, 0.02, 0.028))]
    flat = lambda x, y: 0 * x
    cheese = [shell(outline, holes, flat, step=0.05, deep=h) + np.array([0, 0, -0.20])]
    cheese += [M.place(shell(np.array([(0.02, -h * 0.46), (R * 0.97, -h * 0.46), (R * 0.97, h * 0.46), (0.02, h * 0.46)]), [np.column_stack([x + r * np.cos(q), y + r * np.sin(q)]) for x, y, r in ((0.10, 0.02, 0.035), (0.22, -0.03, 0.045))], flat, step=0.05, deep=0.02), np.column_stack([(math.cos(b), math.sin(b), 0), (0, 0, 1.0), (math.sin(b), -math.cos(b), 0)]), (0.012, 0, -0.20)) for b in (0.40, -0.40)]
    wedge = outward(M.skin([np.array([(0.0, 0.0, z), (0.26, -0.085, z), (0.27, 0.0, z), (0.26, 0.085, z)]) for z in (-0.305, -0.10)])) + np.array([0.115, 0, 0])
    board = [lathe([(0.47, -0.345), (0.47, -0.310)], 26), ring(0.47, 0.030, -0.328, 28), box((0.44, -0.060, -0.342), (0.62, 0.060, -0.312)), M.place(ring(0.024, 0.014, 0, 9), None, (0.585, 0, -0.310))]
    knife = [M.strut((-0.05, -0.02, 0.24), (0.02, 0.01, -0.06), 0.012, 0.070, up=(1, 0, 0.2), sides=4), M.strut((-0.050, -0.02, 0.24), (-0.085, -0.035, 0.40), 0.038, sides=7)]
    return M.place(still(*cheese, wedge, *board, *knife), None, (0, 0.10, 0)), [troop(lambda k: two[k % 2], 11, 0.78, -0.245, 1.45, 13), troop(lambda k: two[(k + 1) % 2], 6, 0.555, -0.245, 1.15, -17)]


def haunted():
    """A house nobody has bought, and who lives there."""
    def ghost(k):
        n, t = 12, np.arange(12) * TAU / 12
        rows = [np.column_stack([r * np.cos(t), r * np.sin(t) - lag, 0 * t + z + (0.026 * np.where(np.arange(n) % 2, 1, -1) if j == 0 else 0)]) for j, (r, z, lag) in enumerate(((0.092, -0.150, 0.085), (0.078, -0.075, 0.045), (0.066, 0.010, 0.012), (0.062, 0.070, 0.0), (0.044, 0.112, 0.0), (0.012, 0.130, 0.0)))]
        s = [outward(M.skin(rows)), *(ball((e * 0.022, 0.054, 0.072), (0.013, 0.010, 0.020), 0) for e in (-1, 1)), ball((0, 0.060, 0.030), (0.013, 0.010, 0.018), 0), *(M.tube([(e * 0.052, 0.01, 0.025), (e * 0.100, 0.045, 0.045), (e * 0.115, 0.100, 0.030)], 0.034, sides=5, taper=lambda u: 1.0 - 0.45 * u) for e in (-1, 1))]
        return M.join(*s)
    one = ghost(0)
    house = [box((-0.17, -0.13, -0.42), (0.17, 0.13, -0.06)), box((-0.06, -0.17, -0.42), (0.06, -0.12, 0.05)), outward(M.skin([np.array([(-0.205, -0.165, -0.065), (0.205, -0.165, -0.065), (0.205, 0.165, -0.065), (-0.205, 0.165, -0.065)]), np.array([(-0.105, -0.085, 0.080), (0.105, -0.085, 0.080), (0.105, 0.085, 0.080), (-0.105, 0.085, 0.080)])])), box((-0.115, -0.095, 0.078), (0.115, 0.095, 0.094))]
    house += [box((0.075, -0.045, 0.0), (0.165, 0.045, 0.24)), M.place(pyramid(0.072, 0, 0.26), None, (0.12, 0, 0.235)), M.strut((0.12, 0, 0.48), (0.12, 0, 0.56), 0.008, sides=3), box((-0.135, 0.02, 0.05), (-0.095, 0.06, 0.19)), box((-0.145, 0.010, 0.19), (-0.085, 0.070, 0.205)), M.place(pyramid(0.082, 0, 0.13), None, (0, -0.145, 0.045))]
    for x, z, y in ((-0.11, -0.16, -0.131), (0.11, -0.16, -0.131), (-0.11, -0.31, -0.131), (0.11, -0.31, -0.131), (0.0, -0.03, -0.172), (0.12, 0.15, -0.046)):
        house += [M.tube([(x - 0.026, y, z - 0.038), (x + 0.026, y, z - 0.038), (x + 0.026, y, z + 0.022), (x, y, z + 0.045), (x - 0.026, y, z + 0.022)], 0.010, 0.014, sides=4, closed=True), M.strut((x - 0.026, y, z), (x + 0.026, y, z), 0.007, sides=3)]
    house += [box((-0.028, -0.182, -0.42), (0.028, -0.165, -0.30)), *(box((-0.07 - 0.012 * j, -0.20 - 0.03 * j, -0.42), (0.07 + 0.012 * j, -0.165, -0.40 + 0.012 - 0.014 * j)) for j in (0, 1))]
    hill = [lathe([(0.10, -0.70), (0.34, -0.54), (0.42, -0.45), (0.34, -0.418), (0.02, -0.415)], 14)]
    rng = np.random.default_rng(1421)
    tree = [M.tube([(-0.30, 0.10, -0.44), (-0.32, 0.12, -0.22), (-0.27, 0.10, -0.04)], 0.045, sides=5, taper=lambda t: 1.2 - 0.5 * t)] + [M.tube([(-0.30, 0.11, -0.14 + 0.03 * j), (-0.30 + 0.12 * math.cos(a), 0.11 + 0.10 * math.sin(a), -0.02 + 0.04 * j), (-0.30 + 0.17 * math.cos(a + 0.4), 0.11 + 0.17 * math.sin(a + 0.4), 0.09 + 0.02 * j)], 0.022, sides=4, taper=lambda t: 1.1 - 0.85 * t) for j, a in enumerate((0.8, 2.3, 3.6, 4.9))]
    stones = [q for x, y, w in ((0.27, -0.16, 0.2), (0.31, 0.05, -0.15), (0.20, 0.23, 0.1), (-0.12, 0.28, -0.1)) for q in (outward(M.slab(np.array([(-0.034, 0), (0.034, 0), (0.034, 0.065), (0.022, 0.092), (0, 0.10), (-0.022, 0.092), (-0.034, 0.065)]), 0.020)) @ np.array([[1, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]) @ np.array([[math.cos(w), 0, math.sin(w)], [0, 1, 0], [-math.sin(w), 0, math.cos(w)]]) + np.array([x, y, -0.43]),)]
    return still(*house, *hill, *tree, *stones), [troop(lambda k: one, 6, 0.72, 0.06, 1.25, 14, lean(16, 6), hop=0.07), troop(lambda k: one, 5, 0.62, 0.05, 1.10, -19, lean(-36, 14), hop=0.06), troop(lambda k: one, 4, 0.66, 0.0, 1.0, 23, lean(62, -20), hop=0.05)]


def whalewatch():
    """An iceberg, most of it below, and the whales it doesn't worry."""
    def whale(k):
        beat = 0.05 * math.sin(1.9 * k)
        rows = [(-0.30, 0.014, 0.012, 0.03 + beat), (-0.18, 0.036, 0.034, 0.012), (-0.04, 0.072, 0.070, 0.0), (0.10, 0.082, 0.078, 0.0), (0.21, 0.064, 0.056, 0.004), (0.285, 0.024, 0.020, 0.006)]
        s = [body(rows, 11), *(blade((e * 0.006, -0.290, 0.03 + beat), (e * 0.135, -0.365, 0.045 + 1.5 * beat), 0.036, (0, 0.025, 0), (0, 1, 0), 0.012, 6) for e in (-1, 1)), *(blade((e * 0.070, 0.105, -0.025), (e * 0.215, 0.010, -0.085), 0.034, (0, 0.030, 0), (0, 1, 0), 0.012, 6) for e in (-1, 1)), blade((0, -0.09, 0.055), (0, -0.135, 0.095), 0.022, (0, 0, 0), (0, 1, 0), 0.012, 4)]
        s += [M.tube([(0.062 * math.sin(a) * q, y, -0.070 * math.cos(a) * q - 0.004) for y, q in ((0.03, 1.12), (0.13, 1.12), (0.22, 0.84), (0.27, 0.42))], 0.008, sides=3) for a in np.linspace(-0.85, 0.85, 6)]
        return M.join(*s)
    three = [whale(k) for k in range(3)]
    rng = np.random.default_rng(1423)
    lump = lambda c, r, n: stone(c, r, n, rng)
    berg = [lump((0, 0, 0.36), (0.17, 0.15, 0.22), 26), lump((0.13, 0.05, 0.28), (0.11, 0.12, 0.13), 20), lump((-0.12, -0.05, 0.27), (0.12, 0.11, 0.11), 20), lump((0, 0, -0.05), (0.30, 0.27, 0.30), 34), lump((-0.09, 0.08, -0.32), (0.20, 0.18, 0.26), 26), lump((0.13, -0.07, -0.22), (0.17, 0.19, 0.24), 26)]
    sea = [M.tube([(r * math.cos(t), r * math.sin(t), 0.215 + 0.014 * math.sin(w * t)) for t in np.arange(48) * TAU / 48], 0.012, sides=3, closed=True) for r, w in ((0.40, 7), (0.62, 10), (0.90, 14))]
    boat = [body([(-0.07, 0.026, 0.018, 0.0), (0.0, 0.030, 0.020, 0.0), (0.085, 0.004, 0.014, 0.012)], 8) + np.array([0.52, 0, 0.225]), M.strut((0.52, 0, 0.23), (0.52, 0, 0.38), 0.008, sides=4), blade((0.52, 0.008, 0.25), (0.52, 0.008, 0.375), 0.036, (0, 0.015, 0), (0, 1, 0), 0.006, 4, shape=lambda t: 1.0 - 0.85 * t)]
    pen = [M.join(lathe([(0.014, 0), (0.020, 0.02), (0.014, 0.05), (0.004, 0.066)], 7), cone((0, 0.012, 0.052), (0, 0.032, 0.050), 0.005, 3)) + np.array(p) for p in ((0.13, 0.05, 0.405), (0.165, 0.02, 0.395), (0.10, 0.09, 0.40))]
    return still(*berg, *sea, *boat, *pen), [troop(lambda k: three[k % 3], 4, 0.62, 0.02, 1.05, 11, lean(10, 5), bank=0.2, hop=0.04), troop(lambda k: three[(k + 1) % 3], 4, 0.55, -0.32, 0.98, -14, lean(-14, 6), bank=0.25, hop=0.04), troop(lambda k: three[(k + 2) % 3], 3, 0.38, -0.66, 0.80, 18, bank=0.3)]


WORKING_ROUNDABOUTS = {name: within(make) for name, make in {
    "Saucers": saucers, "Wagontrain": wagontrain, "Lightship": lightship, "Dragons": dragons, "Picnic": picnic, "Penguinmarch": penguinmarch, "Oakchase": oakchase, "Bigparade": bigparade,
    "Trawler": trawler, "Turtlereef": turtlereef, "Sheepdog": sheepdog, "Marchingband": marchingband, "Goldfishbowl": goldfishbowl, "Cheeseboard": cheeseboard, "Haunted": haunted, "Whalewatch": whalewatch}.items()}
