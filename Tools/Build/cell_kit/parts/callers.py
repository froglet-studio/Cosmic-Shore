"""SIXTEEN MORE NUCLEI WITH THEIR COMPANY GOING ROUND THEM, made as those in processions.py and roundabouts.py are: a bacterium and what has landed on
it, a space station, a bell and its bats, a mine, a piano and its dancers, a clam and some submarines, a volcano and some pterosaurs, the last tall
tree, a cauldron, a roundabout at rush hour, an island with the eights rowing round it, a toadstool, a scarecrow, a small world with rockets, a bath and a building site."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .creatures import body
from .gatherings import cone, pyramid, wheel
from .household import ball
from .places import lathe, ring, seat
from .processions import lean, person, posts, still, troop, within
from .roundabouts import ears, legs, stone
from .toybox import box
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def on(r, a, z=0.0):
    return np.array([r * math.cos(a), r * math.sin(a), z])


def out(soup, a, r=0.0, z=0.0, size=1.0):
    """Something drawn facing y, stood at angle a and looking away from the middle."""
    c, s = math.cos(a), math.sin(a)
    return M.place(soup * size, np.array([[s, c, 0], [-c, s, 0], [0, 0, 1.0]]), on(r, a, z))


def wing(root, joints, tail, e, thick=0.008):
    """Skin stretched from a shoulder over the fingers to the flank: root, the finger tips, where it ends."""
    root, tail, tips = np.asarray(root, float) * (e, 1, 1), np.asarray(tail, float) * (e, 1, 1), [np.asarray(p, float) * (e, 1, 1) for p in joints]
    edge = [tips[0]]
    for a, b in zip(tips, [*tips[1:], tail]):
        edge += [(a + b) / 2 * 0.88 + root * 0.12, b]
    tri = np.array([[root, a, b] for a, b in zip(edge, edge[1:])])
    n = np.cross(tri[0, 1] - tri[0, 0], tri[0, 2] - tri[0, 0])
    n = n / np.linalg.norm(n) * (1 if n[2] > 0 else -1)
    return [M.thicken(tri, np.broadcast_to(n, tri.shape), thick)] + [M.tube([root, (root + t) / 2 + np.array([0, 0, 0.012]), t], 0.012, sides=4, taper=lambda u: 1.2 - 0.8 * u) for t in tips]


def phagehunt():
    """A bacterium who was minding its own business, and a great many phages."""
    v, t = M.icosphere(1)
    phage = [outward(v[t] * np.array([0.052, 0.052, 0.064]) + np.array([0, 0, 0.215])), lathe([(0.018, 0.045), (0.018, 0.150)], 7), *(ring(0.022, 0.009, z, 7) for z in (0.065, 0.090, 0.115, 0.140)), lathe([(0.034, 0.030), (0.034, 0.045)], 6)]
    phage += [M.tube([(0.03 * math.cos(a), 0.03 * math.sin(a), 0.038), (0.092 * math.cos(a), 0.092 * math.sin(a), 0.100), (0.128 * math.cos(a), 0.128 * math.sin(a), 0.0)], 0.009, sides=3) for a in np.arange(6) * TAU / 6]
    one = M.join(*phage)
    germ = [body([(-0.44, 0.03, 0.03, 0), (-0.42, 0.11, 0.11, 0), (-0.35, 0.18, 0.18, 0), (-0.25, 0.21, 0.21, 0), (0.25, 0.21, 0.21, 0), (0.35, 0.18, 0.18, 0), (0.42, 0.11, 0.11, 0), (0.44, 0.03, 0.03, 0)], 16)]
    germ += [M.tube([(0.215 * math.cos(a), y, 0.215 * math.sin(a)), (0.29 * math.cos(a + 0.1), y + 0.02, 0.29 * math.sin(a + 0.1)), (0.35 * math.cos(a - 0.05), y + 0.05, 0.35 * math.sin(a - 0.05))], 0.011, sides=3) for k, y in enumerate(np.linspace(-0.30, 0.30, 8)) for a in np.arange(7) * TAU / 7 + 0.45 * k]
    germ += [M.tube([(0.05 * math.cos(b) + 0.045 * math.sin(11 * u), -0.43 - 0.36 * u, 0.05 * math.sin(b) + 0.045 * math.cos(11 * u + b)) for u in np.linspace(0, 1, 15)], 0.016, sides=4, taper=lambda u: 1.1 - 0.7 * u) for b in (0, 2.1, 4.2)]
    germ += [M.place(one * 0.95, seat(np.array([math.cos(a), 0, math.sin(a)])), (0.205 * math.cos(a), y, 0.205 * math.sin(a))) for a, y in ((0.7, -0.12), (1.6, 0.16), (2.7, -0.04), (4.3, 0.10), (5.5, -0.18))]
    return still(*germ), [troop(lambda k: M.place(one, lean(25 * (-1) ** k, 0)), 5, 0.74, 0.02, 1.15, 14, lean(16, 8), hop=0.08), troop(lambda k: M.place(one, lean(0, 30)), 4, 0.68, 0.05, 1.05, -18, lean(-52, 10), hop=0.05)]


def spacewalk():
    """A station a long way up, and everybody outside at once."""
    man = [body([(-0.045, 0.040, 0.030, 0.0), (0.0, 0.050, 0.036, 0.0), (0.050, 0.044, 0.032, 0.0)], 8), ball((0, 0.090, 0.0), (0.042, 0.042, 0.042), 1), box((-0.040, -0.040, 0.030), (0.040, 0.055, 0.070)), M.strut((0, 0.100, -0.018), (0, 0.100, -0.045), 0.045, sides=8)]
    man += [M.tube([(e * 0.045, 0.035, 0), (e * 0.095, 0.055 + 0.02 * e, -0.02), (e * 0.105, 0.105 + 0.02 * e, -0.045)], 0.024, sides=5) for e in (-1, 1)] + [M.tube([(e * 0.022, -0.040, 0), (e * 0.034, -0.100, -0.03 * e - 0.01), (e * 0.036, -0.160, 0.012 * e)], 0.027, sides=5) for e in (-1, 1)] + [ball((e * 0.036, -0.170, 0.012 * e - 0.008), (0.022, 0.018, 0.026), 0) for e in (-1, 1)]
    man += [M.tube([(0, -0.03, 0.05), (0.05, -0.12, 0.09), (-0.03, -0.20, 0.06), (0.02, -0.29, 0.02)], 0.006, sides=3)]
    one = M.join(*man)
    can = lambda p, q, r: M.tube([p, p + (q - p) * 0.06, p + (q - p) * 0.94, q], r, sides=11, taper=lambda t: 0.62 if t in (0.0, 1.0) else 1.0)
    X = lambda *p: np.array(p, float)
    s = [can(X(0, -0.34, 0), X(0, -0.03, 0), 0.105), can(X(0, 0.03, 0), X(0, 0.34, 0), 0.105), ball((0, 0, 0), (0.095,) * 3, 1), can(X(0.06, 0, 0), X(0.27, 0, 0), 0.080), can(X(-0.06, 0, 0), X(-0.27, 0, 0), 0.080), can(X(0, 0, -0.06), X(0, 0, -0.26), 0.070), lathe([(0.065, 0.06), (0.085, 0.10), (0.080, 0.15), (0.040, 0.18)], 8)]
    s += [ring(0.108, 0.010, 0, 12) @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float) + X(0, y, 0) for y in (-0.26, -0.18, -0.10, 0.10, 0.18, 0.26)]
    for y in (-0.44, 0.44):                                                               # arms, and the sun on them
        s += [M.strut((0, 0.75 * y, 0), (0, y * 1.02, 0), 0.030, sides=5), M.strut((-0.44, y, 0), (0.44, y, 0), 0.018, sides=4)]
        for e in (-1, 1):
            for d in (-1, 1):
                a, b = sorted((e * 0.05, e * 0.42)); c, f = sorted((y + d * 0.015, y + d * 0.115))
                s += [box((a, c, -0.004), (b, f, 0.004))] + [M.strut((e * u, c, 0.006), (e * u, f, 0.006), 0.007, sides=3) for u in np.linspace(0.05, 0.42, 7)]
    s += [M.place(lathe([(0.006, 0), (0.050, 0.014), (0.080, 0.042), (0.074, 0.042), (0.044, 0.022), (0.004, 0.012)], 12), lean(-30, 20), (0.0, 0.12, 0.17)), M.strut((0, 0.12, 0.09), (0, 0.12, 0.18), 0.010, sides=4), M.tube([(0.25, 0, 0.06), (0.36, 0.02, 0.19), (0.22, 0.12, 0.30), (0.16, 0.13, 0.27)], 0.018, sides=5)]
    return still(*s), [troop(lambda k: M.place(one, lean(0, 50 * k)), 5, 0.76, 0.12, 1.12, 9, lean(12, 5), hop=0.09), troop(lambda k: M.place(one, lean(40, 70 * k)), 4, 0.62, -0.34, 1.05, -12, lean(-10, 14), hop=0.06), troop(lambda k: M.place(one, lean(0, 100 * k)), 3, 0.52, 0.52, 1.0, 13, lean(-8, -6), hop=0.05)]


def bat(k=0):
    up = (0.075, -0.030, 0.035)[k % 3]
    s = [body([(-0.055, 0.010, 0.012, 0), (-0.02, 0.026, 0.028, 0), (0.030, 0.026, 0.028, 0.004), (0.055, 0.014, 0.016, 0.008)], 7), ball((0, 0.072, 0.014), (0.024, 0.026, 0.022), 1), *ears(0.070, 0.026, 0.013, 0.046, 0.012, 3)]
    for e in (-1, 1):
        s += wing((0.018, 0.035, 0.008), [(0.170, 0.075, up), (0.235, -0.015, up * 0.9), (0.150, -0.070, up * 0.45)], (0.014, -0.045, 0), e)
    return M.join(*s)


def belfry():
    """The big bell, and who it wakes."""
    three = [bat(k) for k in range(3)]
    bell = [lathe([(0.250, -0.16), (0.262, -0.145), (0.215, -0.06), (0.165, 0.04), (0.145, 0.15), (0.115, 0.205), (0.030, 0.225), (0.022, 0.212), (0.100, 0.190), (0.128, 0.145), (0.148, 0.04), (0.196, -0.06), (0.236, -0.15)], 26), *(ring(r, 0.012, z, 24) for r, z in ((0.232, -0.09), (0.176, 0.02), (0.150, 0.125))), M.strut((0, 0, 0.20), (0, 0, -0.17), 0.020, sides=5), ball((0, 0, -0.195), (0.050, 0.050, 0.046), 1)]
    s = [q + np.array([0, 0, 0.02]) for q in bell] + [M.strut((-0.40, 0, 0.29), (0.40, 0, 0.29), 0.060, sides=4), *(M.strut((x, 0, 0.23), (x, 0, 0.30), 0.024, sides=4) for x in (-0.05, 0.05)), *(M.strut((e * 0.36, f * 0.25, -0.42), (e * 0.36, f * 0.03, 0.29), 0.042, sides=4) for e in (-1, 1) for f in (-1, 1)), *(M.strut((e * 0.36, -0.17, -0.18), (e * 0.36, 0.17, -0.18), 0.030, sides=4) for e in (-1, 1)), *(M.strut((-0.36, f * 0.25, -0.40), (0.36, f * 0.25, -0.40), 0.036, sides=4) for f in (-1, 1))]
    s += [M.place(ring(0.17, 0.014, 0, 22, 0.022), np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float), (0.44, 0, 0.29))] + [M.strut((0.44, 0, 0.29), (0.44, 0.17 * math.cos(a), 0.29 + 0.17 * math.sin(a)), 0.012, sides=3) for a in np.arange(6) * TAU / 6] + [M.tube([(0.44, 0.17, 0.29), (0.44, 0.18, 0.0), (0.42, 0.17, -0.35), (0.40, 0.20, -0.62)], 0.012, sides=4)]
    s += [M.place(M.join(ball((0, 0, -0.05), (0.022, 0.020, 0.036), 1), ball((0, 0, -0.092), (0.016,) * 3, 0), *(blade((e * 0.012, 0, 0), (e * 0.018, 0, -0.080), 0.018, (e * 0.010, 0, 0), (0, 1, 0), 0.010, 4) for e in (-1, 1))), None, (x, 0, 0.262)) for x in (-0.31, -0.25, -0.18, 0.17, 0.24, 0.30)]      # asleep, so far
    return still(*s), [troop(lambda k: three[k % 3], 7, 0.72, 0.05, 1.05, 26, lean(14, 6), bank=0.35, hop=0.10), troop(lambda k: three[(k + 1) % 3], 6, 0.60, -0.36, 1.0, -31, lean(-12, 9), bank=0.4, hop=0.07), troop(lambda k: three[(k + 2) % 3], 6, 0.55, 0.46, 0.95, 34, lean(-10, 5), bank=0.4, hop=0.06)]


def minehead():
    """A seam nobody has got to the end of, and the tubs going round to help."""
    rng = np.random.default_rng(1701)
    heap = [stone((0, 0, -0.20), (0.32, 0.32, 0.18), 34, rng)] + [stone(on(r, a, z), (q, q, q * 0.8), 14, rng) for r, a, z, q in zip(rng.uniform(0.28, 0.42, 11), np.arange(11) * TAU / 11, rng.uniform(-0.31, -0.23, 11), rng.uniform(0.06, 0.11, 11))]
    for k, (a, tilt, h, r) in enumerate(((0, 0.03, 0.74, 0.085), (0.4, 0.42, 0.56, 0.064), (1.5, 0.50, 0.46, 0.056), (2.6, 0.36, 0.60, 0.066), (3.7, 0.56, 0.44, 0.055), (4.7, 0.40, 0.55, 0.060), (5.6, 0.62, 0.40, 0.050), (2.0, 0.85, 0.34, 0.044), (4.2, 0.90, 0.34, 0.044), (0.9, 0.95, 0.33, 0.042), (5.2, 1.0, 0.30, 0.040))):
        way = np.array([math.sin(tilt) * math.cos(a), math.sin(tilt) * math.sin(a), math.cos(tilt)])
        heap.append(outward(M.spike(way * 0.05 + np.array([0, 0, -0.16]), way * (0.05 + h) + np.array([0, 0, -0.16]), r, 6, shoulder=0.78)))
    side = [np.array([(e * w, y, z) for e in (-1, 1) for y in (-l, l)])[[0, 1, 3, 2]] for w, l, z in ((0.052, 0.085, 0.045), (0.078, 0.112, 0.150), (0.066, 0.100, 0.150), (0.042, 0.075, 0.060))]
    tub = [outward(M.skin(side))] + [M.strut((e * 0.083, -0.12, 0.150), (e * 0.083, 0.12, 0.150), 0.016, sides=4) for e in (-1, 1)] + [q for e in (-1, 1) for y in (-0.055, 0.055) for q in wheel(0.034, (e * 0.052, y, 0.034), 0.012, 10, 4)] + [M.strut((0, 0.085, 0.06), (0, 0.175, 0.06), 0.014, sides=4)]
    full = M.join(*tub, *(stone((x, y, z), (q,) * 3, 11, rng) for x, y, z, q in ((-0.03, -0.05, 0.150, 0.042), (0.03, 0.0, 0.158, 0.046), (-0.02, 0.055, 0.150, 0.040), (0.01, -0.02, 0.195, 0.034))))
    ride = M.join(*tub, *(p + np.array([0, -0.02, 0.085]) for p in person(0.0, 0.03, "cap")), M.strut((0.02, 0.0, 0.17), (0.09, 0.05, 0.30), 0.012, sides=4), M.tube([(0.065, 0.110, 0.285), (0.092, 0.055, 0.312), (0.090, -0.02, 0.300)], 0.016, sides=4, taper=lambda t: 0.4 + 2.2 * t * (1 - t)))
    rails = [ring(r, 0.012, -0.352, 60) for r in (0.712, 0.808)] + [M.strut(on(0.68, a, -0.366), on(0.84, a, -0.366), 0.030, 0.012, sides=4) for a in np.arange(40) * TAU / 40]
    lamps = [q for a in np.arange(5) * TAU / 5 + 0.3 for q in (M.strut(on(0.55, a, -0.36), on(0.55, a, 0.03), 0.016, sides=4), M.strut(on(0.55, a, 0.03), on(0.62, a, 0.03), 0.012, sides=4), lathe([(0.012, -0.075), (0.028, -0.062), (0.028, -0.022), (0.010, -0.005)], 7) + on(0.62, a, 0.015))]
    return still(*heap, *rails, *lamps), [troop(lambda k: ride if k % 4 == 1 else full, 12, 0.76, -0.342, 1.15, 13)]


def waltz():
    """A grand piano, somebody playing it, and the last dance."""
    lady = [lathe([(0.105, 0.0), (0.110, 0.012), (0.070, 0.085), (0.030, 0.165), (0.024, 0.185)], 12) + np.array([0, 0.045, 0]), M.tube([(0, 0.045, 0.175), (0, 0.055, 0.215), (0, 0.062, 0.250)], 0.040, 0.032, sides=6, taper=lambda t: 0.75 + 0.4 * t), ball((0, 0.075, 0.292), (0.028, 0.028, 0.033), 1), ball((0, 0.105, 0.300), (0.020,) * 3, 0)]
    man = [M.tube([(0, -0.055, 0.135), (0, -0.045, 0.200), (0, -0.040, 0.265)], 0.052, 0.038, sides=6, taper=lambda t: 0.85 + 0.35 * t), ball((0, -0.035, 0.315), (0.029, 0.029, 0.034), 1), *(M.tube([(e * 0.018, -0.055, 0.145), (e * 0.022, -0.058 - 0.02 * e, 0.07), (e * 0.022, -0.060 - 0.05 * e, 0.005)], 0.023, sides=5) for e in (-1, 1)), *(blade((e * 0.020, -0.075, 0.170), (e * 0.030, -0.115, 0.080), 0.018, (0, 0, 0), (1, 0, 0), 0.008, 4) for e in (-1, 1))]
    arms = [M.tube([(0.034, -0.035, 0.250), (0.100, 0.000, 0.262), (0.145, 0.015, 0.285)], 0.014, sides=4), M.tube([(0.030, 0.060, 0.245), (0.095, 0.045, 0.250), (0.148, 0.020, 0.288)], 0.012, sides=4), M.tube([(-0.034, -0.035, 0.250), (-0.075, 0.010, 0.225), (-0.030, 0.062, 0.205)], 0.014, sides=4), M.tube([(-0.030, 0.060, 0.245), (-0.075, 0.020, 0.262), (-0.040, -0.025, 0.268)], 0.012, sides=4)]
    pair = M.join(*lady, *man, *arms)
    turned = [M.place(pair, np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.0]])) for a in (0.2, 1.3, 2.6, 3.7, 5.1)]
    plan = np.array([(-0.20, -0.20), (0.20, -0.20), (0.205, 0.02), (0.170, 0.12), (0.090, 0.17), (0.040, 0.25), (-0.03, 0.32), (-0.13, 0.32), (-0.20, 0.25)])
    slab = lambda z0, z1, k=1.0: outward(M.skin([np.column_stack([plan * k, np.full(len(plan), z)]) for z in (z0, z1)]))
    lid = M.place(slab(0, 0.014, 1.02) + np.array([0.20, 0, 0]), np.array([[math.cos(0.75), 0, math.sin(0.75)], [0, 1, 0], [-math.sin(0.75), 0, math.cos(0.75)]]) @ np.eye(3), (-0.20, 0, 0.115))
    lid = lid if lid[..., 2].max() > 0.2 else M.place(slab(0, 0.014, 1.02) + np.array([0.20, 0, 0]), np.array([[math.cos(0.75), 0, -math.sin(0.75)], [0, 1, 0], [math.sin(0.75), 0, math.cos(0.75)]]), (-0.20, 0, 0.115))
    piano = [slab(0.0, 0.10), lid, M.strut((0.13, 0.04, 0.10), (0.05, 0.04, 0.33), 0.010, sides=4), box((-0.20, -0.275, -0.005), (0.20, -0.20, 0.035)), *(box((x, -0.268, 0.035), (x + 0.024, -0.205, 0.044)) for x in np.linspace(-0.19, 0.165, 13)), box((-0.11, -0.185, 0.10), (0.11, -0.175, 0.185)), *(lathe([(0.012, -0.24), (0.022, -0.20), (0.016, -0.10), (0.028, 0.0)], 7) + np.array([x, y, 0]) for x, y in ((-0.16, -0.17), (0.16, -0.17), (-0.09, 0.25)))]
    piano += [box((-0.08, -0.43, -0.10), (0.08, -0.35, -0.075)), *(M.strut((x, y, -0.24), (x, y, -0.10), 0.014, sides=4) for x in (-0.07, 0.07) for y in (-0.42, -0.36))] + [p * 1.35 + np.array([0, -0.40, -0.075]) for p in person(0.0, 0.055)] + [M.tube([(e * 0.03, -0.39, -0.06), (e * 0.035, -0.29, -0.06), (e * 0.035, -0.28, -0.23)], 0.026, sides=4) for e in (-1, 1)]
    floor = [ring(r, 0.012, -0.252, 52) for r in (0.50, 0.95)] + [M.strut(on(0.50, a, -0.256), on(0.95, a, -0.256), 0.010, sides=4) for a in np.arange(24) * TAU / 24]
    light = [M.strut((0, 0, 0.60), (0, 0, 0.90), 0.010, sides=4), ring(0.20, 0.014, 0.62, 24), ring(0.11, 0.012, 0.70, 18), ball((0, 0, 0.59), (0.026,) * 3, 0)] + [q for r, n, z in ((0.20, 10, 0.62), (0.11, 6, 0.70)) for a in np.arange(n) * TAU / n for q in (cone(on(r, a, z + 0.045), on(r, a, z + 0.095), 0.010, 4), M.strut(on(r, a, z), on(r, a, z + 0.045), 0.014, sides=5), cone(on(r, a, z), on(r, a, z - 0.075), 0.014, 4), M.strut(on(r, a, z), (0, 0, z + 0.12), 0.006, sides=3))]
    return still(*piano, *floor, *light), [troop(lambda k: turned[k % 5], 8, 0.73, -0.245, 1.10, -12)]


def pearldive():
    """A giant clam with a pearl as big as your house, and the submarines who have heard about it."""
    n, lobes = 25, 5
    def valve(sign):
        rows = []
        for u in np.linspace(0, 1, 8):
            t = np.linspace(-1.35, 1.35, n)
            r = 0.44 * math.sin(math.pi / 2 * u) ** 0.8 * (1 + 0.13 * u * np.cos(lobes * 2 * math.pi * (t + 1.35) / 2.7))
            h = 0.19 * np.cos(math.pi / 2 * u ** 1.3) * (1 + 0.10 * np.cos(lobes * 2 * math.pi * (t + 1.35) / 2.7))
            rows.append(np.column_stack([r * np.sin(t), r * np.cos(t), -h]))
        g = np.array(rows)
        s = M.sheet(lambda i, j: g[int(i), int(j)], range(8), range(n), 0.022)
        return outward(s)
    low = valve(1) + np.array([0, -0.18, 0.0])
    top = M.place(valve(1) * np.array([1, 1, -1.0]), lean(48, 0), (0, -0.18, 0.05))
    top = outward(top)
    sub = [body([(-0.150, 0.012, 0.012, 0), (-0.11, 0.045, 0.045, 0), (-0.03, 0.066, 0.064, 0), (0.07, 0.062, 0.060, 0), (0.125, 0.040, 0.040, 0), (0.145, 0.012, 0.012, 0)], 12), lathe([(0.040, 0.050), (0.036, 0.105), (0.026, 0.112)], 9), M.tube([(0, 0.01, 0.10), (0, 0.01, 0.170), (0, 0.045, 0.175)], 0.011, sides=5), *(M.place(ring(0.020, 0.008, 0, 9), np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]], float), (e * 0.064, y, 0.006)) for e in (-1, 1) for y in (-0.05, 0.01, 0.07))]
    sub += [blade((0, -0.150, 0), (0.058 * math.cos(a), -0.158, 0.058 * math.sin(a)), 0.018, (0, 0, 0), (-math.sin(a), 0.6, math.cos(a)), 0.008, 4) for a in np.arange(3) * TAU / 3] + [blade((e * 0.03, -0.105, 0), (e * 0.105, -0.140, 0), 0.026, (0, 0, 0), (0, 1, 0), 0.010, 4) for e in (-1, 1)] + [blade((0, -0.105, 0.03), (0, -0.140, 0.095), 0.024, (0, 0, 0), (0, 1, 0), 0.010, 4), cone((0, 0.140, -0.005), (0, 0.165, -0.008), 0.020, 6)]
    one = M.join(*sub)
    rng = np.random.default_rng(1705)
    bed = [stone(on(r, a, -0.30), (q, q, q * 0.6), 13, rng) for r, a, q in zip(rng.uniform(0.16, 0.42, 9), rng.uniform(0, TAU, 9), rng.uniform(0.07, 0.13, 9))]
    weed = [blade(on(r, a, -0.34), on(r * 1.05, a + 0.2, -0.34 + h), 0.030, on(0.05 * (-1) ** k, a + 1.5), (-math.sin(a), math.cos(a), 0), 0.008, 7) for k, (r, a, h) in enumerate(zip((0.46, 0.50, 0.42, 0.48, 0.44, 0.51, 0.47), (0.2, 0.5, 2.6, 2.9, 3.9, 4.9, 5.2), (0.62, 0.42, 0.40, 0.62, 0.50, 0.66, 0.44)))]
    air = [ball((0.02 + 0.05 * math.sin(3 * k), -0.02, 0.36 + 0.10 * k), (0.012 + 0.005 * k,) * 3, 0) for k in range(5)]
    return still(low, top, ball((0, 0.05, 0.02), (0.105,) * 3, 2), *bed, *weed, *air), [troop(lambda k: one, 5, 0.75, 0.06, 1.15, 15, lean(11, 6), hop=0.07), troop(lambda k: one, 3, 0.66, -0.42, 1.0, -17, lean(-7, 5), hop=0.03)]


def pterosaurs():
    """A volcano, clearing its throat, and the pterosaurs who nest on it."""
    def flyer(up):
        s = [body([(-0.085, 0.008, 0.010, 0), (-0.04, 0.026, 0.026, 0), (0.045, 0.030, 0.030, 0), (0.080, 0.016, 0.018, 0.006)], 7), M.tube([(0, 0.075, 0.005), (0, 0.120, 0.020), (0, 0.150, 0.040)], 0.022, sides=5), body([(0.140, 0.018, 0.020, 0.046), (0.180, 0.020, 0.020, 0.044), (0.240, 0.010, 0.010, 0.036), (0.310, 0.003, 0.004, 0.028)], 6), blade((0, 0.165, 0.055), (0, 0.070, 0.115), 0.022, (0, 0, 0.012), (0, 0, 1), 0.010, 4)]
        for e in (-1, 1):
            s += wing((0.020, 0.045, 0.012), [(0.200, 0.085, 0.045 + up), (0.340, -0.030, 0.030 + 1.6 * up)], (0.018, -0.070, 0), e) + [M.tube([(e * 0.014, -0.075, 0), (e * 0.030, -0.125, -0.006), (e * 0.028, -0.155, -0.004)], 0.009, sides=3)]
        return M.join(*s)
    three, rng = [flyer(u) for u in (0.05, -0.02, 0.02)], np.random.default_rng(1707)
    t = np.arange(26) * TAU / 26
    rough = [1 + 0.07 * np.sin(5 * t + k) + 0.05 * np.sin(9 * t - 2 * k) for k in range(8)]
    hill = outward(M.skin([np.column_stack([r * q * np.cos(t), r * q * np.sin(t), 0 * t + z]) for (r, z), q in zip(((0.50, -0.50), (0.47, -0.45), (0.33, -0.25), (0.22, -0.06), (0.155, 0.10), (0.130, 0.13), (0.095, 0.08), (0.02, 0.05)), rough)]))
    fire = [M.tube([on(0.13, a, 0.12), on(0.185, a + 0.10, 0.03), on(0.25, a - 0.05, -0.10), on(0.36, a + 0.08, -0.27), on(0.47, a, -0.42)], 0.040, 0.022, sides=5, taper=lambda u: 0.7 + 0.5 * u) for a in (0.4, 2.3, 4.4)]
    smoke = [ball((0.10 * math.sin(1.4 * k) * k / 5 + 0.03 * k, 0.07 * math.cos(1.9 * k) * k / 5, 0.20 + 0.105 * k), (0.060 + 0.017 * k,) * 3, 1) for k in range(6)]
    bombs = [stone(on(r, a, z), (q,) * 3, 11, rng) for r, a, z, q in ((0.20, 0.6, 0.33, 0.030), (0.28, 2.0, 0.28, 0.026), (0.22, 3.5, 0.42, 0.028), (0.30, 4.9, 0.34, 0.024), (0.17, 5.6, 0.50, 0.022))]
    trees = [q for a, r in zip(np.arange(13) * TAU / 13 + 0.2, np.tile((0.56, 0.62), 7)) for q in (M.tube([on(r, a, -0.52), on(r * 1.02, a + 0.03, -0.42)], 0.018, sides=4), *(blade(on(r * 1.02, a + 0.03, -0.42), on(r * 1.02, a + 0.03, -0.42) + np.array([0.075 * math.cos(b), 0.075 * math.sin(b), -0.012]), 0.016, (0, 0, 0.022), (-math.sin(b), math.cos(b), 0), 0.006, 4) for b in np.arange(5) * TAU / 5))]
    return still(hill, *fire, *smoke, *bombs, *trees, ring(0.66, 0.018, -0.525, 40)), [troop(lambda k: three[k % 3], 5, 0.68, 0.02, 1.05, 18, lean(13, 6), bank=0.3, hop=0.08), troop(lambda k: three[(k + 1) % 3], 4, 0.62, 0.36, 0.95, -23, lean(-10, 8), bank=0.35, hop=0.06)]


def sauropods():
    """The last tall tree for a hundred miles, and everybody who can reach it."""
    beast = lambda up: M.join(M.tube([(0.05, -0.44, 0.03), (0.02, -0.33, 0.08), (0, -0.20, 0.150), (0, -0.06, 0.180), (0, 0.06, 0.185), (0, 0.15, 0.210), (0, 0.22, 0.26 + 0.3 * up), (0, 0.27, 0.32 + 0.6 * up), (0, 0.32, 0.38 + up)], 0.150, 0.165, sides=8, taper=lambda t: 0.10 + 0.95 * math.exp(-((t - 0.44) / 0.17) ** 2) + 0.10 * t),
                               body([(0.300, 0.018, 0.020, 0.385 + up), (0.340, 0.028, 0.026, 0.390 + up), (0.395, 0.018, 0.015, 0.378 + up)], 7), *(M.tube([(e * 0.048, y, 0.150), (e * 0.056, y + 0.02 * e * k, 0.075), (e * 0.054, y + 0.05 * e * k, 0.0)], 0.044, sides=6, taper=lambda t: 1.15 - 0.35 * t) for e in (-1, 1) for y, k in ((0.080, 1), (-0.095, -1))))
    tall, low = beast(0.06), beast(-0.05)
    trunk = [M.tube([(0, 0, -0.42), (0.02, 0.0, -0.10), (-0.01, 0.02, 0.22), (0, 0, 0.46)], 0.090, sides=8, taper=lambda t: 1.35 - 0.75 * t)] + [M.tube([on(0.04, a, -0.34), on(0.15, a, -0.39), on(0.24, a + 0.2, -0.43)], 0.040, sides=5, taper=lambda t: 1.1 - 0.7 * t) for a in np.arange(6) * TAU / 6]
    trunk += [blade((0, 0, 0.45), (r * math.cos(a), r * math.sin(a), 0.45 + h), 0.050, (0, 0, 0.13), (-math.sin(a), math.cos(a), 0), 0.010, 8) for r, h, m, o in ((0.36, -0.10, 9, 0.0), (0.27, 0.14, 7, 0.3), (0.14, 0.28, 5, 0.6)) for a in np.arange(m) * TAU / m + o]
    trunk += [ball(on(0.075, a, 0.405), (0.030,) * 3, 0) for a in np.arange(5) * TAU / 5]
    eggs = [ring(0.115, 0.030, -0.415, 14) + on(0.36, 0.9)] + [ball(on(0.36, 0.9, -0.385) + on(0.050, b), (0.030, 0.030, 0.042), 1) for b in np.arange(4) * TAU / 4]
    fern = [blade(on(r, a, -0.43), on(r, a, -0.43) + np.array([0.10 * math.cos(b), 0.10 * math.sin(b), 0.075]), 0.016, (0, 0, 0.03), (-math.sin(b), math.cos(b), 0), 0.006, 4) for r, a in ((0.36, 2.4), (0.40, 3.6), (0.34, 5.0), (0.95, 0.4), (0.95, 2.7), (0.95, 4.8)) for b in np.arange(6) * TAU / 6]
    return still(*trunk, *eggs, *fern, ring(0.50, 0.012, -0.438, 40), ring(0.96, 0.012, -0.438, 52)), [troop(lambda k: (tall, low * 0.62, low)[k % 3], 6, 0.70, -0.425, 1.02, 7)]


def cauldron():
    """Something on the boil, and the cats who have been told it's supper."""
    def cat(k):
        s = [body([(-0.085, 0.022, 0.028, 0.088), (-0.04, 0.034, 0.036, 0.092), (0.040, 0.030, 0.034, 0.094), (0.080, 0.020, 0.024, 0.102)], 8), ball((0, 0.112, 0.128), (0.034, 0.032, 0.030), 1), *ears(0.110, 0.146, 0.018, 0.040, 0.013, 3), *legs(((0.058, -0.066), 0.020), 0.085, 0.004, 0.013, 0.030 * (-1) ** k), ball((0, 0.143, 0.118), (0.012, 0.010, 0.009), 0)]
        return M.join(*s, M.tube([(0, -0.085, 0.095), (0.01, -0.130, 0.130), (0, -0.140, 0.190), (0.02 * (-1) ** k, -0.120, 0.235)], 0.014, sides=4, taper=lambda t: 1.1 - 0.4 * t))
    pot = [lathe([(0.02, -0.25), (0.15, -0.23), (0.245, -0.14), (0.270, -0.03), (0.235, 0.075), (0.205, 0.105), (0.235, 0.130), (0.235, 0.145), (0.195, 0.145), (0.180, 0.110), (0.185, 0.085)], 22), lathe([(0.17, 0.070), (0.190, 0.085), (0.17, 0.095)], 16)] + [M.tube([on(0.16, a, -0.21), on(0.22, a, -0.29), on(0.21, a, -0.375)], 0.034, sides=5, taper=lambda t: 1.1 - 0.4 * t) for a in np.arange(3) * TAU / 3 + 0.4]
    pot += [M.place(ring(0.050, 0.014, 0, 12), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), (e * 0.300, 0, 0.0)) for e in (-1, 1)] + [ball(on(r, a, z), (q,) * 3, 1) for r, a, z, q in ((0.09, 0.3, 0.115, 0.048), (0.10, 2.0, 0.112, 0.040), (0.06, 3.6, 0.120, 0.055), (0.12, 4.9, 0.108, 0.032), (0.05, 1.0, 0.25, 0.034), (0.09, 4.0, 0.33, 0.026), (0.02, 2.8, 0.42, 0.020))]
    pot += [M.strut((0.06, 0.03, 0.06), (0.27, 0.13, 0.38), 0.018, sides=5)] + [M.strut(on(0.24, a, -0.375), on(0.05, a, -0.31), 0.030, sides=6) for a in np.arange(7) * TAU / 7] + [M.tube([on(r, a, -0.34), on(r + 0.03, a + 0.35, -0.26), on(r - 0.01, a + 0.6, -0.17)], 0.040, sides=4, taper=lambda u: 1.0 - 0.95 * u) for r, a in ((0.21, 0.0), (0.24, 1.1), (0.21, 2.2), (0.24, 3.2), (0.21, 4.3), (0.24, 5.3))]
    reek = [M.tube([(0.05 * math.cos(p) + 0.06 * u * math.sin(7 * u + p), 0.05 * math.sin(p) + 0.06 * u * math.cos(6 * u + p), 0.18 + 0.66 * u) for u in np.linspace(0, 1, 14)], 0.018, sides=4, taper=lambda u: 0.4 + 1.0 * math.sin(math.pi * u)) for p in (0.4, 2.5, 4.6)]
    hats = [lathe([(0.075, 0), (0.073, 0.010), (0.040, 0.012), (0.026, 0.080), (0.006, 0.145)], 10) * 1.2 + on(0.46, 5.6, -0.375), box((-0.07, -0.05, 0), (0.07, 0.05, 0.030)) + on(0.45, 2.0, -0.375), box((-0.066, -0.046, 0.030), (0.066, 0.046, 0.052)) + on(0.45, 2.0, -0.372)]
    two = [cat(0), cat(1)]
    toad = M.join(ball((0, 0, 0.030), (0.034, 0.042, 0.026), 1), *(ball((e * 0.020, 0.024, 0.056), (0.012,) * 3, 0) for e in (-1, 1)), *(M.tube([(e * 0.026, -0.020, 0.025), (e * 0.058, 0.0, 0.032), (e * 0.050, -0.034, 0.004)], 0.014, sides=4) for e in (-1, 1)))
    return still(*pot, *reek, *hats, ring(0.57, 0.012, -0.380, 40), ring(0.93, 0.012, -0.380, 52)), [troop(lambda k: two[k % 2], 9, 0.77, -0.378, 1.22, 15), troop(lambda k: toad, 6, 0.50, 0.32, 1.15, -20, lean(8, 4), hop=0.07)]


def rushhour():
    """A roundabout at a quarter to nine, with somebody important in the middle of it."""
    round_ = lambda r, ys, x: [q for e in (-1, 1) for y in ys for q in (M.strut((e * (x - 0.012), y, r), (e * (x + 0.010), y, r), 2 * r, sides=10),)]
    def shape(rows, w):
        return outward(M.skin([np.array([(-a * w, y, z0), (a * w, y, z0), (b * w, y, z1), (-b * w, y, z1)]) for y, z0, z1, a, b in rows]))
    car = M.join(shape([(-0.105, 0.025, 0.062, 1, 0.95), (-0.10, 0.018, 0.070, 1, 0.95), (0.095, 0.018, 0.062, 1, 0.95), (0.108, 0.025, 0.050, 0.95, 0.9)], 0.050), shape([(-0.080, 0.066, 0.070, 0.9, 0.8), (-0.055, 0.066, 0.108, 0.9, 0.75), (0.015, 0.066, 0.108, 0.9, 0.75), (0.050, 0.064, 0.068, 0.9, 0.8)], 0.048), *round_(0.021, (-0.064, 0.064), 0.044), *(ball((e * 0.032, 0.107, 0.043), (0.010,) * 3, 0) for e in (-1, 1)))
    bus = M.join(shape([(-0.165, 0.020, 0.190, 1, 1), (0.150, 0.020, 0.190, 1, 1), (0.165, 0.024, 0.180, 0.95, 0.95)], 0.054), *round_(0.028, (-0.105, 0.105), 0.048), *(box((min(e * 0.053, e * 0.059), y, z), (max(e * 0.053, e * 0.059), y + 0.040, z + 0.036)) for e in (-1, 1) for z in (0.078, 0.138) for y in np.linspace(-0.150, 0.100, 5)))
    van = M.join(shape([(-0.125, 0.020, 0.140, 1, 1), (0.045, 0.020, 0.140, 1, 1)], 0.052), shape([(0.045, 0.020, 0.112, 1, 0.9), (0.075, 0.020, 0.105, 1, 0.9), (0.105, 0.020, 0.062, 1, 0.95), (0.125, 0.022, 0.056, 0.95, 0.9)], 0.050), *round_(0.024, (-0.080, 0.078), 0.046))
    bike = M.join(*wheel(0.036, (0, -0.052, 0.036), 0.007, 11, 5), *wheel(0.036, (0, 0.052, 0.036), 0.007, 11, 5), *(M.strut(a, b, 0.008, sides=3) for a, b in (((0, -0.052, 0.036), (0, -0.018, 0.082)), ((0, -0.018, 0.082), (0, 0.036, 0.082)), ((0, 0.036, 0.095), (0, 0.052, 0.036)), ((0, 0.0, 0.036), (0, -0.018, 0.082)))), *(p + np.array([0, -0.018, 0.080]) for p in person(0.0, 0.05, "cap")), *(M.tube([(e * 0.012, -0.015, 0.085), (e * 0.020, 0.035, 0.070), (e * 0.018, 0.005, 0.030)], 0.012, sides=4) for e in (-1, 1)))
    steed = [body([(-0.115, 0.024, 0.028, 0.205), (-0.02, 0.050, 0.050, 0.205), (0.090, 0.034, 0.040, 0.225)], 9), M.tube([(0, 0.080, 0.235), (0, 0.125, 0.300), (0, 0.150, 0.340)], 0.056, sides=6, taper=lambda t: 1.2 - 0.5 * t), body([(0.135, 0.018, 0.022, 0.355), (0.170, 0.022, 0.024, 0.345), (0.225, 0.012, 0.013, 0.315)], 7), M.tube([(0, -0.110, 0.215), (0, -0.165, 0.225), (0, -0.190, 0.130)], 0.026, sides=4), *(M.tube([(e * 0.028, y, 0.190), (e * 0.030, y - 0.01, 0.090), (e * 0.030, y - 0.02, 0.002)], 0.022, sides=5) for e, y in ((-1, 0.070), (-1, -0.085), (1, -0.080))), M.tube([(0.028, 0.070, 0.195), (0.030, 0.140, 0.180), (0.030, 0.125, 0.110)], 0.022, sides=5)]
    steed += [p * 1.35 + np.array([0, -0.02, 0.240]) for p in person(0.0, 0.02)] + [blade((0, 0.01, 0.462), (0, 0.01, 0.490), 0.070, (0, 0, 0.0), (1, 0, 0), 0.024, 5), M.strut((0.04, 0.02, 0.36), (0.10, 0.14, 0.52), 0.012, sides=4)]
    s = [M.join(*steed) * 1.12 + np.array([0, 0, 0.02]), box((-0.09, -0.17, -0.13), (0.09, 0.17, 0.022)), box((-0.12, -0.20, -0.17), (0.12, 0.20, -0.13)), lathe([(0.34, -0.31), (0.33, -0.27), (0.27, -0.255), (0.10, -0.25)], 28), box((-0.15, -0.23, -0.26), (0.15, 0.23, -0.17))]
    s += [ball(on(0.30, a, -0.245), (0.028, 0.028, 0.026), 0) for a in np.arange(18) * TAU / 18] + [q for a in np.arange(4) * TAU / 4 + 0.6 for q in (M.tube([on(0.41, a, -0.315), on(0.41, a, 0.10), on(0.45, a, 0.145), on(0.52, a, 0.140)], 0.014, sides=5), ball(on(0.53, a, 0.130), (0.028, 0.028, 0.016), 0))]
    s += [ring(0.40, 0.020, -0.315, 40), ring(0.97, 0.016, -0.315, 60)] + [M.strut(on(0.665, a - 0.05, -0.318), on(0.665, a + 0.05, -0.318), 0.014, 0.008, sides=4) for a in np.arange(20) * TAU / 20]
    outer, inner = (bus, car, van, car, bike, car, bus, bike, car), (car, bike, van, car, bike)
    return still(*s), [troop(lambda k: outer[k], 9, 0.82, -0.306, 1.0, 11), troop(lambda k: inner[k], 5, 0.535, -0.306, 0.95, 19)]


def eights():
    """An island with a flagpole and a goose, and the eights going round it, in time."""
    boat = [body([(-0.31, 0.003, 0.010, 0.012), (-0.22, 0.020, 0.018, 0.0), (0, 0.030, 0.022, -0.002), (0.22, 0.020, 0.018, 0.0), (0.31, 0.003, 0.010, 0.012)], 9), cone((0, 0.305, 0.012), (0, 0.325, 0.012), 0.008, 4)]
    for i, y in enumerate(np.linspace(-0.165, 0.165, 6)):                                  # they face the way they came, except for the one who shouts
        e = 1 if i % 2 else -1
        boat += [M.place(M.join(*person(0.0, 0.05)) * 0.72, np.diag([-1.0, -1.0, 1.0]), (0, y, 0.012)), M.strut((e * -0.012, y - 0.045, 0.050), (e * 0.185, y - 0.085, 0.006), 0.008, sides=3), blade((e * 0.165, y - 0.081, 0.010), (e * 0.225, y - 0.093, 0.0), 0.014, (0, 0, 0), (0, 1, 0), 0.007, 4)]
    boat += [p * 0.72 + np.array([0, -0.230, 0.012]) for p in person(0.0, 0.03, "cap")]
    one, rng = M.join(*boat), np.random.default_rng(1711)
    isle = [stone((0, 0, -0.10), (0.33, 0.30, 0.13), 36, rng), stone((0.14, 0.06, -0.04), (0.18, 0.16, 0.12), 20, rng), M.tube([(0, 0, -0.02), (0, 0, 0.66)], 0.016, sides=5), ball((0, 0, 0.675), (0.020,) * 3, 0)]
    isle += [outward(M.sheet(lambda u, v: [0.30 * u, 0.035 * math.sin(6 * u) * u, 0.62 - 0.17 * v + 0.02 * math.sin(6 * u + 1)], np.linspace(0.02, 1, 10), (0, 0.5, 1), 0.010))]
    for x, y, z, k in ((-0.15, 0.10, 0.0, 1.0), (0.16, 0.08, 0.06, 1.25), (-0.12, -0.13, 0.0, 0.85)):   # willows
        isle += [M.tube([(x, y, z - 0.04), (x + 0.01, y, z + 0.13 * k), (x - 0.01, y, z + 0.24 * k)], 0.030 * k, sides=5, taper=lambda t: 1.2 - 0.5 * t)] + [M.tube([(x, y, z + 0.23 * k), (x + 0.075 * k * math.cos(a), y + 0.075 * k * math.sin(a), z + 0.27 * k), (x + 0.125 * k * math.cos(a), y + 0.125 * k * math.sin(a), z + 0.17 * k), (x + 0.130 * k * math.cos(a), y + 0.130 * k * math.sin(a), z + 0.05 * k)], 0.022, 0.012, sides=4, taper=lambda t: 1.1 - 0.7 * t) for a in np.arange(11) * TAU / 11]
    goose = M.join(body([(-0.06, 0.006, 0.008, 0.035), (-0.02, 0.026, 0.024, 0.026), (0.030, 0.022, 0.022, 0.026), (0.050, 0.008, 0.010, 0.032)], 7), M.tube([(0, 0.040, 0.034), (0, 0.055, 0.070), (0, 0.052, 0.098)], 0.013, sides=4), ball((0, 0.056, 0.104), (0.012, 0.015, 0.011), 0), cone((0, 0.066, 0.104), (0, 0.090, 0.100), 0.007, 3))
    isle += [goose * 1.3 + np.array([0.02, -0.20, 0.015])]
    sea = [M.tube([(r * math.cos(t), r * math.sin(t), -0.165 + 0.010 * math.sin(w * t)) for t in np.arange(54) * TAU / 54], 0.012, sides=3, closed=True) for r, w in ((0.42, 9), (0.92, 17))]
    buoys = [q for a in np.arange(12) * TAU / 12 for q in (ball(on(0.665, a, -0.155), (0.020, 0.020, 0.020), 0),)]
    return still(*isle, *sea, *buoys), [troop(lambda k: one, 4, 0.79, -0.135, 1.06, 14), troop(lambda k: goose, 7, 0.52, -0.170, 1.2, -9)]


def toadstool():
    """A house in a toadstool, its lamp lit, and the evening traffic of snails."""
    cap = [lathe([(0.03, 0.085), (0.20, 0.065), (0.385, 0.045), (0.420, 0.055), (0.415, 0.090), (0.340, 0.200), (0.210, 0.290), (0.07, 0.330), (0.006, 0.335)], 26)]
    cap += [M.place(lathe([(0.052 * k, -0.012), (0.050 * k, 0.010), (0.026 * k, 0.020)], 9), seat(np.array([math.cos(a) * n, math.sin(a) * n, 1.0])), on(r, a, z)) for r, a, z, n, k in ((0.0, 0, 0.335, 0.0, 1.1), (0.19, 0.3, 0.300, 0.5, 1.0), (0.20, 1.5, 0.295, 0.5, 0.8), (0.19, 2.6, 0.300, 0.5, 1.1), (0.20, 3.9, 0.295, 0.5, 0.9), (0.19, 5.1, 0.300, 0.5, 1.0), (0.355, 0.9, 0.180, 1.4, 1.0), (0.355, 2.1, 0.180, 1.4, 0.9), (0.355, 3.2, 0.180, 1.4, 1.1), (0.355, 4.5, 0.180, 1.4, 1.0), (0.355, 5.7, 0.180, 1.4, 0.9))]
    cap += [M.strut(on(0.13, a, 0.066), on(0.38, a, 0.040), 0.008, 0.030, up=(0, 0, 1), sides=4) for a in np.arange(26) * TAU / 26]
    stem = [lathe([(0.185, -0.36), (0.170, -0.28), (0.125, -0.10), (0.115, 0.08)], 18), out(M.join(box((-0.052, -0.02, 0), (0.052, 0.030, 0.125)), M.place(lathe([(0.052, -0.02), (0.052, 0.030)], 14), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float), (0, 0.0, 0.125)), ball((0.030, 0.036, 0.075), (0.010,) * 3, 0)), 1.2, 0.165, -0.345)]
    stem += [out(M.join(M.place(ring(0.040, 0.012, 0, 14), np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)), M.strut((-0.04, 0, 0), (0.04, 0, 0), 0.009, sides=4), M.strut((0, 0, -0.04), (0, 0, 0.04), 0.009, sides=4)), a, 0.142, z) for a, z in ((3.0, -0.12), (4.7, -0.05), (0.1, -0.03))] + [M.tube([on(0.27, 0.6, 0.24), on(0.28, 0.6, 0.38), on(0.29, 0.6, 0.42)], 0.030, sides=6), ball(on(0.31, 0.6, 0.475), (0.028,) * 3, 0), ball(on(0.35, 0.64, 0.545), (0.038,) * 3, 0), ball(on(0.41, 0.66, 0.63), (0.048,) * 3, 1)]
    spiral = lambda r0, turns: [(0.0 + 0.012 * u * 0, -0.012 + r0 * (1 - 0.88 * u) * math.cos(turns * TAU * u - 1.2), 0.086 + r0 * (1 - 0.88 * u) * math.sin(turns * TAU * u - 1.2)) for u in np.linspace(0, 1, 26)]
    snail = M.join(M.tube([(0, -0.125, 0.006), (0, -0.05, 0.020), (0, 0.040, 0.020), (0, 0.085, 0.040), (0, 0.105, 0.080)], 0.036, 0.030, sides=6, taper=lambda t: 0.25 + 1.0 * math.sin(math.pi * min(1, 0.12 + 0.60 * t))), M.tube(spiral(0.058, 2.3), 0.040, 0.034, sides=6, taper=lambda t: 1.15 - 0.85 * t), *(q for e in (-1, 1) for q in (M.tube([(e * 0.010, 0.105, 0.085), (e * 0.026, 0.125, 0.130)], 0.007, sides=3), ball((e * 0.026, 0.126, 0.135), (0.010,) * 3, 0))))
    lady = M.join(ball((0, 0, 0.0), (0.040, 0.046, 0.030), 1), ball((0, 0.045, 0.0), (0.020, 0.016, 0.016), 0), *(blade((e * 0.012, 0.01, 0.022), (e * 0.105, -0.035, 0.070), 0.026, (0, 0, 0.012), (0, 1, 0), 0.007, 5) for e in (-1, 1)))
    grass = [blade(on(r, a, -0.375), on(r + 0.02, a + 0.06, -0.375 + h), 0.010, on(0.012, a), (-math.sin(a), math.cos(a), 0), 0.005, 4) for r, a, h in zip(np.tile((0.24, 0.42, 0.50), 11), np.arange(33) * 2.399, np.tile((0.12, 0.17, 0.10, 0.20), 9))]
    small = [M.join(lathe([(0.016, 0), (0.012, 0.075)], 7), lathe([(0.010, 0.070), (0.052, 0.066), (0.044, 0.098), (0.006, 0.120)], 11)) * k + on(r, a, -0.375) for r, a, k in ((0.34, 2.3, 1.1), (0.42, 2.6, 0.75), (0.36, 4.3, 0.9), (0.40, 5.6, 1.2))]
    return still(*cap, *stem, *grass, *small, ring(0.56, 0.012, -0.378, 40), ring(0.93, 0.012, -0.378, 52)), [troop(lambda k: snail, 8, 0.76, -0.374, 1.25, 6), troop(lambda k: lady, 6, 0.60, 0.20, 1.15, -19, lean(12, 7), hop=0.07)]


def scarecrow():
    """A scarecrow, and how well it's working."""
    rng = np.random.default_rng(1713)
    def crow(up):
        s = [body([(-0.075, 0.010, 0.010, 0), (-0.03, 0.026, 0.026, 0), (0.035, 0.028, 0.028, 0), (0.065, 0.016, 0.018, 0.006)], 7), ball((0, 0.085, 0.014), (0.024, 0.027, 0.023), 1), cone((0, 0.104, 0.013), (0, 0.150, 0.008), 0.012, 4), blade((0, -0.065, 0), (0, -0.145, 0.004), 0.034, (0, 0, 0), (1, 0, 0), 0.008, 4)]
        for e in (-1, 1):
            s += [blade((e * 0.018, 0.020 - 0.012 * i, 0.012), (e * q, y, up * q / 0.2), 0.020, (0, 0, 0.018), (0, 1, 0), 0.007, 5) for i, (q, y) in enumerate(((0.205, 0.045), (0.220, 0.010), (0.205, -0.030), (0.165, -0.060)))]
        return M.join(*s)
    three = [crow(u) for u in (0.085, -0.035, 0.03)]
    sit = M.join(body([(-0.080, 0.008, 0.010, 0.030), (-0.03, 0.024, 0.028, 0.044), (0.020, 0.024, 0.032, 0.058), (0.040, 0.014, 0.018, 0.078)], 7), ball((0, 0.045, 0.100), (0.022, 0.025, 0.021), 1), cone((0, 0.062, 0.100), (0, 0.105, 0.094), 0.011, 4), *(M.strut((e * 0.010, 0, 0.0), (e * 0.010, 0, 0.030), 0.006, sides=3) for e in (-1, 1)))
    s = [M.strut((0, 0, -0.42), (0, 0, 0.30), 0.034, sides=5), M.strut((-0.40, 0, 0.14), (0.40, 0, 0.14), 0.028, sides=5), ball((0, 0, 0.345), (0.088, 0.082, 0.094), 2), lathe([(0.185, 0), (0.180, 0.012), (0.090, 0.018), (0.080, 0.110), (0.055, 0.135), (0.006, 0.130)], 14) + np.array([0, 0, 0.395])]
    s += [ball((e * 0.032, 0.076, 0.362), (0.013,) * 3, 0) for e in (-1, 1)] + [cone((0, 0.076, 0.338), (0, 0.150, 0.330), 0.015, 5), M.tube([(-0.040, 0.072, 0.310), (0, 0.084, 0.296), (0.040, 0.072, 0.310)], 0.008, sides=3)]
    s += [M.tube([(0, 0, 0.225), (0, 0, 0.08), (0, 0, -0.10)], 0.230, 0.120, up=(0, 1, 0), sides=10, taper=lambda t: 0.80 + 0.45 * t)] + [M.tube([(e * 0.09, 0, 0.165), (e * 0.24, 0, 0.140), (e * 0.355, 0, 0.125)], 0.075, sides=7, taper=lambda t: 0.9 + 0.35 * t) for e in (-1, 1)] + [M.tube([(e * 0.055, 0, -0.08), (e * 0.075, 0.01, -0.20), (e * 0.080, 0, -0.30)], 0.085, sides=7, taper=lambda t: 0.95 + 0.1 * t) for e in (-1, 1)]
    s += [M.strut((e * 0.35, 0, 0.125), (e * (0.44 + 0.02 * math.sin(k)), 0.05 * math.cos(1.05 * k), 0.120 + 0.05 * math.sin(1.05 * k)), 0.007, sides=3) for e in (-1, 1) for k in range(6)] + [M.strut((e * 0.080, 0, -0.29), (e * 0.080 + 0.045 * math.cos(1.05 * k), 0.045 * math.sin(1.05 * k), -0.385), 0.007, sides=3) for e in (-1, 1) for k in range(6)] + [box((-0.030, 0.062, y), (0.030, 0.076, y + 0.055)) for y in (0.02, -0.075)]
    s += [M.place(sit, lean(0, 0), (-0.27, 0, 0.175)), M.place(sit, np.diag([-1.0, -1.0, 1.0]), (0.25, 0, 0.175)), M.place(sit, np.array([[0.7, -0.7, 0], [0.7, 0.7, 0], [0, 0, 1]]), (0.02, 0, 0.520))]
    ears_ = [q for a, r in zip(np.arange(26) * 2.399, 0.20 + 0.27 * np.sqrt(np.arange(26) / 26)) for q in (M.tube([on(r, a, -0.44), on(r + 0.01, a, -0.26), on(r + 0.03, a + 0.05, -0.16)], 0.008, sides=3), M.tube([on(r + 0.03, a + 0.05, -0.17), on(r + 0.05, a + 0.08, -0.09)], 0.024, sides=5, taper=lambda t: 1.1 - 0.7 * t))]
    return still(*s, *ears_, ring(0.52, 0.014, -0.44, 40)), [troop(lambda k: three[k % 3], 6, 0.72, 0.02, 1.15, 21, lean(13, 5), bank=0.35, hop=0.08), troop(lambda k: three[(k + 1) % 3], 5, 0.58, 0.46, 1.05, -26, lean(-9, 7), bank=0.4, hop=0.05), troop(lambda k: three[(k + 2) % 3], 4, 0.70, -0.40, 1.05, 17, bank=0.3)]


def smallworld():
    """A very small world with a ring, a rose and a chair on it, and everybody's rockets."""
    rocket = lambda: M.join(M.tube([(0, y, 0) for y in (-0.105, -0.06, 0.0, 0.07, 0.12, 0.155)], 0.092, sides=10, taper=lambda t: (0.62, 0.90, 1.0, 0.80, 0.42, 0.04)[int(round(5 * t))]), *(blade((0.034 * math.cos(a), -0.055, 0.034 * math.sin(a)), (0.090 * math.cos(a), -0.150, 0.090 * math.sin(a)), 0.030, (0.02 * math.cos(a), 0, 0.02 * math.sin(a)), (0, 1, 0), 0.010, 5) for a in np.arange(3) * TAU / 3 + 0.5), M.place(ring(0.020, 0.008, 0, 10), None, (0, 0.040, 0.046)), M.tube([(0, -0.105, 0), (0.008, -0.170, 0.004), (0, -0.250, 0)], 0.050, sides=6, taper=lambda t: 1.0 - 0.95 * t), *(M.tube([(0.018 * math.cos(b), -0.110, 0.018 * math.sin(b)), (0.034 * math.cos(b), -0.200, 0.034 * math.sin(b))], 0.020, sides=4, taper=lambda t: 1.0 - 0.9 * t) for b in np.arange(3) * TAU / 3))
    one, R = rocket(), 0.25
    v, t = M.icosphere(3)
    rng = np.random.default_rng(1715)
    pits = rng.normal(size=(11, 3)); pits /= np.linalg.norm(pits, axis=1, keepdims=True); pits = pits[np.abs(pits[:, 2]) < 0.93]
    sink = sum(-0.035 * np.exp(-(np.arccos(np.clip(v @ p, -1, 1)) / 0.24) ** 2) + 0.016 * np.exp(-((np.arccos(np.clip(v @ p, -1, 1)) - 0.36) / 0.09) ** 2) for p in pits)
    globe = outward((v * (R + sink)[:, None])[t])
    tilt = lean(20, -14)
    hoops = [M.place(ring(r, w, 0, 56, 0.010), tilt) for r, w in ((0.355, 0.030), (0.410, 0.040), (0.462, 0.024))]
    rose = [M.tube([(0.02, 0, 0.24), (0.03, 0.01, 0.31), (0.02, 0, 0.38)], 0.012, sides=4), *(blade((0.025, 0.005, 0.30 + 0.02 * e), (0.025 + e * 0.060, 0.01, 0.325), 0.016, (0, 0, 0.01), (0, 1, 0), 0.006, 4) for e in (-1, 1)), *(ball((0.02 + 0.020 * math.cos(a), 0.020 * math.sin(a), 0.400), (0.024, 0.024, 0.026), 0) for a in np.arange(5) * TAU / 5), ball((0.02, 0, 0.415), (0.020,) * 3, 0)]
    chair = M.place(M.join(box((-0.035, -0.035, 0.040), (0.035, 0.035, 0.050)), box((-0.035, -0.042, 0.050), (0.035, -0.034, 0.125)), *(M.strut((x, y, -0.02), (x, y, 0.04), 0.009, sides=4) for x in (-0.028, 0.028) for y in (-0.03, 0.03))), seat(np.array([0.75, 0.2, 0.75])), np.array([0.75, 0.2, 0.75]) / np.linalg.norm([0.75, 0.2, 0.75]) * R)
    flag = [M.strut((-0.13, 0.05, 0.20), (-0.23, 0.09, 0.37), 0.009, sides=4), blade((-0.225, 0.088, 0.355), (-0.33, 0.12, 0.325), 0.030, (0, 0, 0.014), (0.3, 0, 1), 0.008, 5)]
    moon = [stone((0.40, 0.33, 0.40), (0.062,) * 3, 26, rng)]
    return still(globe, *hoops, *rose, chair, *flag, *moon), [troop(lambda k: one, 4, 0.72, 0.0, 1.10, 25, lean(24, 0), hop=0.05), troop(lambda k: one, 3, 0.68, 0.0, 1.0, -29, lean(-34, 24), hop=0.05)]


def bathtime():
    """A bath with feet, too many bubbles, and all the ducks."""
    t = np.arange(28) * TAU / 28
    oval = lambda a, b, z, lift=0.0: np.column_stack([a * np.cos(t), b * np.sin(t), z + lift * np.sin(t) ** 2 * (0.4 + 0.6 * (np.sin(t) < 0))])
    tub = [outward(M.skin([oval(0.10, 0.20, -0.20), oval(0.16, 0.29, -0.18), oval(0.205, 0.36, -0.06), oval(0.220, 0.39, 0.06, 0.07), oval(0.245, 0.415, 0.085, 0.07), oval(0.240, 0.410, 0.105, 0.07), oval(0.200, 0.365, 0.085, 0.07), oval(0.185, 0.335, 0.045, 0.0)]))]
    tub += [q for ex in (-1, 1) for ey in (-1, 1) for q in (M.tube([(ex * 0.12, ey * 0.22, -0.16), (ex * 0.165, ey * 0.265, -0.225), (ex * 0.150, ey * 0.255, -0.290)], 0.036, sides=5), ball((ex * 0.155, ey * 0.262, -0.300), (0.030, 0.034, 0.020), 0))]
    tub += [M.tube([(e * 0.055, 0.42, 0.04), (e * 0.055, 0.45, 0.16), (e * 0.04, 0.40, 0.21)], 0.020, sides=5) for e in (-1, 1)] + [M.tube([(0, 0.44, 0.17), (0, 0.44, 0.27), (0, 0.38, 0.30), (0, 0.32, 0.24)], 0.028, sides=6)] + [q for e in (-1, 1) for q in (M.strut((e * 0.055 - 0.035, 0.45, 0.19), (e * 0.055 + 0.035, 0.45, 0.19), 0.013, sides=4), M.strut((e * 0.055, 0.45 - 0.035, 0.19), (e * 0.055, 0.45 + 0.035, 0.19), 0.013, sides=4))]
    rng = np.random.default_rng(1717)
    foam = [ball((0.165 * r * math.cos(a), 0.30 * r * math.sin(a), 0.085 + 0.10 * (1 - r)), (q,) * 3, 1) for r, a, q in zip(np.sqrt(rng.uniform(0, 1, 21)), np.arange(21) * 2.399, rng.uniform(0.035, 0.070, 21))] + [ball((x, y, z), (q,) * 3, 1) for x, y, z, q in ((-0.05, -0.05, 0.36, 0.036), (0.10, 0.08, 0.44, 0.050), (-0.12, 0.14, 0.52, 0.032), (0.04, -0.12, 0.60, 0.044), (0.13, -0.02, 0.70, 0.026))]
    who = [ball((0, -0.24, 0.285), (0.058, 0.060, 0.066), 1), lathe([(0.070, 0), (0.078, 0.020), (0.050, 0.055), (0.006, 0.065)], 12) + np.array([0, -0.245, 0.320]), M.tube([(0.13, -0.17, 0.13), (0.22, -0.09, 0.22), (0.235, -0.06, 0.36)], 0.030, sides=5), M.strut((0.235, -0.115, 0.375), (0.235, 0.040, 0.385), 0.014, sides=4), box((0.215, 0.015, 0.385), (0.255, 0.075, 0.415))] + [ball((e * 0.045, 0.27, 0.165), (0.026, 0.020, 0.040), 0) for e in (-1, 1)]
    mat = [ring(0.55, 0.012, -0.322, 40), ring(0.92, 0.012, -0.322, 52)] + [M.tube([(r * math.cos(u), r * math.sin(u), -0.318 + 0.012 * math.sin(16 * u)) for u in np.arange(64) * TAU / 64], 0.010, sides=3, closed=True) for r in (0.67, 0.80)]
    duck = M.join(body([(-0.105, 0.006, 0.012, 0.085), (-0.07, 0.040, 0.034, 0.055), (0.0, 0.062, 0.048, 0.045), (0.055, 0.046, 0.042, 0.045), (0.080, 0.014, 0.020, 0.052)], 10), ball((0, 0.052, 0.125), (0.044, 0.045, 0.042), 1), blade((0, 0.090, 0.120), (0, 0.145, 0.120), 0.024, (0, 0, 0.004), (1, 0, 0), 0.012, 4), *(ball((e * 0.026, 0.084, 0.140), (0.008,) * 3, 0) for e in (-1, 1)), *(blade((e * 0.050, 0.030, 0.055), (e * 0.062, -0.065, 0.085), 0.024, (e * 0.010, 0, 0), (0, 0, 1), 0.012, 5) for e in (-1, 1)))
    return still(*tub, *foam, *who, *mat), [troop(lambda k: duck * (1.0 if k else 1.35), 9, 0.735, -0.325, 1.12, 12)]


def cranes():
    """A building site: one crane, half a tower, and lorries who must be going somewhere."""
    s = [q for z in np.linspace(-0.36, 0.12, 5) for q in (box((-0.20, -0.20, z), (0.20, 0.20, z + 0.016)),)] + [M.strut((x, y, -0.38), (x, y, 0.13 + (0.10 if (x + y) > 0 else 0.05)), 0.022, sides=4) for x in (-0.18, 0, 0.18) for y in (-0.18, 0, 0.18) if x or y]
    s += [box((-0.20, y, z + 0.016), (-0.185, y + 0.115, z + 0.105)) for z in (-0.36, -0.24) for y in (-0.19, -0.06, 0.07)] + [box((y, -0.20, z + 0.016), (y + 0.115, -0.185, z + 0.105)) for z in (-0.36, -0.24) for y in (-0.19, -0.06, 0.07)]
    def mast(p, q, w, n, up):                                                              # a lattice from p to q
        p, q = np.asarray(p, float), np.asarray(q, float)
        a = np.cross(q - p, up); a /= np.linalg.norm(a); b = np.cross(a, q - p); b /= np.linalg.norm(b)
        c = [w * (x * a + y * b) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        m = [M.strut(p + k, q + k, 0.010, sides=3) for k in c]
        for i in range(n):
            u, v = p + (q - p) * i / n, p + (q - p) * (i + 1) / n
            m += [M.strut(u + c[j], v + c[(j + 1) % 4], 0.007, sides=3) for j in range(4)]
        return m
    c = np.array([0.27, 0.0, 0.0])
    s += mast(c + (0, 0, -0.38), c + (0, 0, 0.50), 0.028, 12, (0, 1, 0.0)) + [box(c + (-0.05, -0.05, 0.50), c + (0.05, 0.05, 0.545)), box(c + (-0.045, -0.095, 0.545), c + (0.030, -0.035, 0.625))]
    s += mast(c + (0.20, 0, 0.575), c + (-0.62, 0, 0.575), 0.024, 13, (0, 0, 1)) + [M.strut(c + (0, 0, 0.545), c + (0, 0, 0.74), 0.018, sides=4), *(M.strut(c + (0, 0, 0.735), c + (x, 0, 0.60), 0.007, sides=3) for x in (-0.50, -0.26, 0.19)), box(c + (0.14, -0.045, 0.49), c + (0.21, 0.045, 0.555))]
    s += [M.strut((-0.20, e * 0.014, 0.55), (-0.20, 0, 0.36), 0.006, sides=3) for e in (-1, 1)] + [M.strut((-0.20, 0, 0.36), (-0.20 + dx, dy, 0.30), 0.005, sides=3) for dx in (-0.07, 0.07) for dy in (-0.05, 0.05)] + [box((-0.29, -0.06, 0.262), (-0.11, 0.06, 0.300))]
    s += [M.join(*person(0.06, 0.02, "cap"), *(M.strut((e * 0.016, 0, 0), (e * 0.014, 0, 0.07), 0.018, sides=4) for e in (-1, 1))) + np.array(p) for p in ((-0.09, 0.08, 0.136), (0.08, -0.09, 0.136), (-0.10, -0.10, 0.136))]
    drum = M.join(M.tube([(0, y, 0.105 + 0.12 * (0.08 - y) * 0.7) for y in (0.085, 0.04, -0.03, -0.105, -0.135)], 0.125, sides=10, taper=lambda u: 0.45 + 0.62 * math.sin(math.pi * min(1, 0.12 + 0.80 * u))), blade((0, -0.120, 0.10), (0, -0.185, 0.060), 0.022, (0, 0, 0), (1, 0, 0), 0.012, 4))
    base = M.join(box((-0.040, -0.150, 0.040), (0.040, 0.175, 0.056)), outward(M.skin([np.array([(-0.050, y, 0.035), (0.050, y, 0.035), (0.046, y, h), (-0.046, y, h)]) for y, h in ((0.100, 0.150), (0.155, 0.150), (0.180, 0.095), (0.188, 0.090))])), *(M.strut((e * 0.030, y, 0.030), (e * 0.056, y, 0.030), 0.058, sides=9) for e in (-1, 1) for y in (-0.120, -0.055, 0.135)))
    tip = M.join(outward(M.skin([np.array([(-a, y0, z), (a, y0, z), (a, y1, z), (-a, y1, z)]) for a, y0, y1, z in ((0.044, -0.140, 0.080, 0.060), (0.058, -0.175, 0.090, 0.130), (0.050, -0.165, 0.080, 0.130), (0.038, -0.135, 0.070, 0.075))])), *(stone((x, y, 0.125), (0.040, 0.046, 0.036), 12, np.random.default_rng(int(900 * abs(y)) + 1)) for x, y in ((-0.012, -0.11), (0.014, -0.045), (-0.010, 0.030))))
    mix, load = M.join(base, drum), M.join(base, tip)
    road = [ring(0.60, 0.014, -0.385, 44), ring(0.93, 0.014, -0.385, 56)] + [M.join(lathe([(0.030, 0), (0.030, 0.008), (0.018, 0.010), (0.006, 0.070)], 7)) + on(0.545, a, -0.385) for a in np.arange(16) * TAU / 16]
    return still(*s, *road), [troop(lambda k: mix if k % 2 else load, 8, 0.765, -0.380, 1.10, 10)]


WORKING_CALLERS = {name: within(make) for name, make in {
    "Phagehunt": phagehunt, "Spacewalk": spacewalk, "Belfry": belfry, "Minehead": minehead, "Waltz": waltz, "Pearldive": pearldive, "Pterosaurs": pterosaurs, "Sauropods": sauropods,
    "Cauldron": cauldron, "Rushhour": rushhour, "Eights": eights, "Toadstool": toadstool, "Scarecrow": scarecrow, "Smallworld": smallworld, "Bathtime": bathtime, "Cranes": cranes}.items()}
