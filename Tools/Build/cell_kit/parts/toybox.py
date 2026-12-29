"""NUCLEI OUT OF A TOY BOX, the fourth set of things with names: crockery, boots, castles, fruit and vegetables, chessmen, anchors,
crabs and rockets, and three that go round. Large plain bodies on purpose: these are for cells whose own prisms hide half of the
middle, where a thing has to be known from the piece of it that shows. Drawn like those in household.py; out is up on all of them."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .household import ball, circling, stood
from .places import SIX, lathe, ring, seat
from .wild import blade
from .working import outward, spin


def box(lo, hi):
    """A plain box from its lowest corner to its highest."""
    (a, b, c), (d, e, f) = lo, hi
    return outward(M.skin([np.array([(a, b, z), (d, b, z), (d, e, z), (a, e, z)]) for z in (c, f)]))


def plate(points, y=0.0, thick=0.03):
    """A flat shape standing up: its outline as (x, z), star-shaped about its middle."""
    s = M.slab(np.array(points, float), thick)
    return outward(s) + np.array([0, y, 0])


def crockery():
    """Teapots and jugs and stacks of cups, feet together, as if a dresser had been turned inside out."""
    pot = M.join(lathe([(0.07, 0.0), (0.075, 0.02), (0.15, 0.08), (0.17, 0.17), (0.12, 0.27), (0.07, 0.30)], 12), lathe([(0.075, 0.30), (0.06, 0.34), (0.015, 0.36), (0.022, 0.385), (0.01, 0.41)], 10),
                 M.tube([(0.14, 0, 0.12), (0.21, 0, 0.17), (0.24, 0, 0.29), (0.28, 0, 0.31)], 0.045, sides=6, taper=lambda t: 1.3 - 0.6 * t), M.tube([(-0.12, 0, 0.26), (-0.24, 0, 0.27), (-0.25, 0, 0.14), (-0.145, 0, 0.09)], 0.026, sides=5))
    jug = M.join(lathe([(0.08, 0.0), (0.12, 0.08), (0.12, 0.16), (0.065, 0.30), (0.095, 0.42), (0.08, 0.42), (0.05, 0.30)], 12), M.tube([(-0.07, 0, 0.37), (-0.19, 0, 0.36), (-0.20, 0, 0.17), (-0.115, 0, 0.12)], 0.026, sides=5), plate([(0.07, 0.42), (0.15, 0.44), (0.08, 0.34)], 0, 0.05))
    cup = lambda z: M.join(lathe([(0.045, z), (0.075, z + 0.02), (0.10, z + 0.12), (0.085, z + 0.12), (0.05, z + 0.04)], 12), M.tube([(0.09, 0, z + 0.10), (0.15, 0, z + 0.09), (0.14, 0, z + 0.03), (0.08, 0, z + 0.03)], 0.018, sides=4))
    kinds = (pot, jug, M.join(lathe([(0.14, 0.0), (0.15, 0.02), (0.05, 0.012)], 14), cup(0.02), cup(0.15), cup(0.28)))
    return stood(lambda i, rng: kinds[i % 3], 17, 801, foot=0.42, tall=0.50, size=(0.95, 1.15))


def boots():
    """Boots, laced, every one standing out from the middle."""
    def boot(e):
        x = 0.085 * e
        leg = M.skin([np.array([(x + a * math.cos(t), 0.02 + b * math.sin(t) + sh, z) for t in np.arange(9) * 2 * math.pi / 9]) for z, a, b, sh in ((0.03, 0.055, 0.075, 0.0), (0.12, 0.052, 0.062, -0.01), (0.18, 0.056, 0.060, -0.02), (0.27, 0.070, 0.076, -0.02), (0.29, 0.055, 0.062, -0.02))])
        toe = M.skin([np.array([(x + a * math.cos(t), y, 0.035 + h * math.sin(t) * (1 if math.sin(t) > 0 else 0.06)) for t in np.arange(9) * 2 * math.pi / 9]) for y, a, h in ((-0.04, 0.052, 0.10), (0.08, 0.058, 0.090), (0.18, 0.066, 0.090), (0.25, 0.058, 0.070), (0.285, 0.025, 0.035))])
        laces = [M.strut((x - 0.03 * k, y, z - 0.012), (x + 0.03 * k, y, z + 0.012), 0.013, sides=3) for y, z in ((0.044, 0.215), (0.052, 0.170), (0.088, 0.130)) for k in (-1, 1)]
        return M.join(outward(leg), outward(toe), box((x - 0.06, -0.075, 0.0), (x + 0.066, 0.295, 0.028)), *laces, box((x - 0.055, -0.075, -0.03), (x + 0.055, 0.0, 0.002)))
    pair = [boot(e) - np.array([0.085 * e, 0.10, 0]) for e in (-1, 1)]
    return stood(lambda i, rng: pair[i % 2], 16, 803, foot=0.50, tall=0.30, size=(1.25, 1.5))


def castle():
    """Six castles on one small world, towers out, a flag on every one."""
    tooth = lambda r, z, n, w: [M.strut((r * math.cos(a), r * math.sin(a), z), (r * math.cos(a), r * math.sin(a), z + 0.035), w, w, sides=4) for a in (spin(k, n) for k in range(n))]
    tower = lambda x, y, r, h: [M.place(M.join(lathe([(r * 1.1, 0.40), (r, 0.46), (r, 0.40 + h), (r * 1.22, 0.43 + h), (r * 1.22, 0.47 + h)], 8), *tooth(r * 1.08, 0.465 + h, 6, r * 0.42)), None, (x, y, 0))]
    s = []
    for e in (-1, 1):
        for f in (-1, 1):
            s += tower(0.20 * e, 0.20 * f, 0.062, 0.24)
        s += [box((-0.17, 0.185 * e - 0.02, 0.40), (0.17, 0.185 * e + 0.02, 0.56)), box((0.185 * e - 0.02, -0.17, 0.40), (0.185 * e + 0.02, 0.17, 0.56))]
        s += [box((x - 0.018, 0.185 * e - 0.02, 0.555), (x + 0.018, 0.185 * e + 0.02, 0.595)) for x in (-0.09, 0.0, 0.09)]
    s += tower(0, 0, 0.095, 0.40)
    s += [M.strut((0, 0, 0.80), (0, 0, 0.99), 0.013, sides=4), plate([(0.0, 0.98), (0.12, 0.945), (0.0, 0.91)], 0, 0.012)]
    one = M.join(*s)
    return M.join(*(M.place(one, seat(n)) for n in SIX))


def fruitbowl():
    """Apples, pears, bananas and bunches of grapes, stalks outward."""
    leaf = blade((0.0, 0, 0.34), (0.13, 0.03, 0.40), 0.04, (0, 0, 0.02), (0, 1, 0), 0.012, 5)
    apple = M.join(lathe([(0.03, 0.03), (0.10, 0.01), (0.165, 0.09), (0.18, 0.19), (0.13, 0.29), (0.05, 0.30), (0.012, 0.25)], 12), M.tube([(0, 0, 0.25), (0.01, 0, 0.33), (0.035, 0, 0.39)], 0.02, sides=4), leaf)
    pear = M.join(lathe([(0.03, 0.01), (0.12, 0.03), (0.165, 0.12), (0.13, 0.23), (0.075, 0.33), (0.05, 0.40), (0.015, 0.42)], 12), M.tube([(0, 0, 0.41), (0.01, 0, 0.45), (0.04, 0, 0.49)], 0.02, sides=4), leaf + np.array([0, 0, 0.09]))
    def hand():
        s = [M.strut((0, 0, 0.36), (0, 0, 0.45), 0.05, sides=5)]
        for a in (-0.7, 0.0, 0.7):
            u = np.array([math.sin(a), math.cos(a) * 0.35, 0])
            s.append(M.tube([np.array([0, 0, 0.38]) + u * 0.02, np.array([0, -0.05, 0.27]) + u * 0.13, np.array([0, -0.04, 0.13]) + u * 0.17, np.array([0, 0.04, 0.02]) + u * 0.13], 0.075, sides=5, taper=lambda t: 0.55 + 1.8 * t * (1 - t)))
        return M.join(*s)
    def grapes(rng):
        s = [M.strut((0, 0, 0.28), (0, 0, 0.44), 0.02, sides=4), leaf + np.array([0, 0, 0.03])]
        for z, r, n in ((0.02, 0.0, 1), (0.08, 0.055, 3), (0.16, 0.085, 5), (0.24, 0.10, 6), (0.30, 0.04, 3)):
            s += [ball((r * math.cos(a), r * math.sin(a), z), 0.052) for a in (spin(k, n, z * 9) for k in range(n))]
        return M.join(*s)
    return stood(lambda i, rng: (apple, pear, hand(), grapes(rng))[i % 4], 19, 805, foot=0.42, tall=0.47, size=(0.95, 1.12))


def allotment():
    """Carrots, turnips, leeks and radishes pulled up by the roots, leaves outward."""
    def leaves(z, n, tall, lean, w, off=0.0):
        return [blade((0.012 * math.cos(a), 0.012 * math.sin(a), z), (lean * math.cos(a), lean * math.sin(a), z + tall), w, (0.03 * math.cos(a), 0.03 * math.sin(a), 0), (-math.sin(a), math.cos(a), 0), 0.012, 5) for a in (spin(k, n, off) for k in range(n))]
    carrot = M.join(lathe([(0.006, 0.0), (0.03, 0.10), (0.052, 0.22), (0.066, 0.31), (0.05, 0.34)], 8), *(ring(r, 0.012, z, 9, 0.010) for r, z in ((0.036, 0.13), (0.050, 0.22), (0.062, 0.29))), *leaves(0.33, 5, 0.22, 0.10, 0.035))
    turnip = M.join(lathe([(0.004, 0.0), (0.02, 0.07), (0.10, 0.13), (0.15, 0.22), (0.12, 0.31), (0.04, 0.34)], 11), *leaves(0.33, 4, 0.22, 0.13, 0.07))
    leek = M.join(lathe([(0.05, 0.03), (0.042, 0.10), (0.040, 0.32), (0.055, 0.36)], 8), *(M.tube([(0, 0, 0.05), (0.03 * math.cos(a), 0.03 * math.sin(a), 0.01), (0.06 * math.cos(a), 0.06 * math.sin(a), -0.03)], 0.010, sides=3) for a in (spin(k, 7) for k in range(7))), *leaves(0.34, 4, 0.22, 0.14, 0.05))
    radish = M.join(*(M.place(M.join(lathe([(0.004, 0.0), (0.012, 0.06), (0.06, 0.11), (0.065, 0.17), (0.02, 0.22)], 8), *leaves(0.21, 3, 0.20, 0.07, 0.05, k)), None, (0.10 * math.cos(spin(k, 3)), 0.10 * math.sin(spin(k, 3)), 0.05)) for k in range(3)))
    kinds = (carrot, turnip, leek, radish)
    return stood(lambda i, rng: kinds[i % 4], 23, 807, foot=0.40, tall=0.55, size=(0.92, 1.1))


def chessmen():
    """Chessmen of every rank standing back to back, on both sides at once."""
    foot = [(0.10, 0.0), (0.11, 0.03), (0.075, 0.06), (0.05, 0.10)]
    pawn = M.join(lathe([*foot, (0.032, 0.20), (0.06, 0.225), (0.03, 0.24)], 10), ball((0, 0, 0.275), 0.055))
    rook = M.join(lathe([*foot, (0.045, 0.24), (0.075, 0.28), (0.075, 0.33), (0.045, 0.33)], 10), *(M.strut((0.06 * math.cos(a), 0.06 * math.sin(a), 0.325), (0.06 * math.cos(a), 0.06 * math.sin(a), 0.365), 0.032, sides=4) for a in (spin(k, 5) for k in range(5))))
    bishop = M.join(lathe([*foot, (0.030, 0.27), (0.062, 0.29), (0.032, 0.31), (0.055, 0.35), (0.045, 0.40), (0.008, 0.45)], 10), ball((0, 0, 0.465), 0.02, 0))
    knight = M.join(lathe([*foot, (0.055, 0.13), (0.06, 0.15)], 10), M.tube([(-0.02, 0, 0.13), (-0.045, 0, 0.22), (-0.02, 0, 0.32), (0.05, 0, 0.35), (0.115, 0, 0.29)], 0.085, 0.055, up=(0, 1, 0), sides=6, taper=lambda t: 1.15 - 0.45 * t),
                    *(M.spike((-0.02, 0.018 * e, 0.35), (-0.035, 0.022 * e, 0.42), 0.016, 4) for e in (-1, 1)), *(M.strut((-0.06 - 0.01 * (k % 2), 0, 0.20 + 0.035 * k), (-0.095, 0, 0.215 + 0.035 * k), 0.024, 0.016, sides=4) for k in range(4)))
    king = M.join(lathe([*foot, (0.034, 0.32), (0.07, 0.34), (0.036, 0.36), (0.066, 0.45), (0.02, 0.48)], 10), M.strut((0, 0, 0.475), (0, 0, 0.57), 0.022, sides=4), M.strut((-0.035, 0, 0.53), (0.035, 0, 0.53), 0.022, sides=4))
    queen = M.join(lathe([*foot, (0.032, 0.30), (0.066, 0.32), (0.034, 0.34), (0.072, 0.44), (0.03, 0.42)], 10), *(ball((0.066 * math.cos(a), 0.066 * math.sin(a), 0.455), 0.017, 0) for a in (spin(k, 6) for k in range(6))), ball((0, 0, 0.45), 0.032, 0))
    kinds = (king, pawn, knight, queen, pawn, rook, bishop)
    return stood(lambda i, rng: kinds[i % 7], 27, 809, foot=0.42, tall=0.53, size=(0.92, 1.0))


def anchors():
    """Anchors on their chains, let go every way at once."""
    a = np.linspace(-0.15, math.pi + 0.15, 11)
    arm = np.column_stack([0.17 * np.cos(a), 0 * a, 0.42 + 0.17 * np.sin(a) * 1.0])
    s = [M.tube(arm, 0.05, 0.045, up=(0, 1, 0), sides=6, taper=lambda t: 0.6 + 1.6 * t * (1 - t)), M.strut((0, 0, 0.19), (0, 0, 0.60), 0.05, 0.042, sides=6), M.strut((-0.11, 0, 0.25), (0.11, 0, 0.25), 0.036, sides=6), *(ball((e * 0.115, 0, 0.25), 0.028, 0) for e in (-1, 1))]
    s += [plate([(e * 0.225, 0.45), (e * 0.175, 0.33), (e * 0.115, 0.43)], 0, 0.045) for e in (-1, 1)]
    link = lambda z, up: M.tube(np.array([(0.036 * math.cos(t), 0, z + 0.055 * math.sin(t)) if up else (0, 0.036 * math.cos(t), z + 0.055 * math.sin(t)) for t in np.arange(10) * math.pi / 5]), 0.018, sides=4, up=(0, 1, 0) if up else (1, 0, 0), closed=True)
    s += [link(0.155 - 0.078 * k, k % 2 == 0) for k in range(4)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 17, 811, foot=0.36, tall=0.60, size=(0.90, 1.02))


def crabs():
    """Crabs sitting on nothing, shells outward, claws up."""
    def crab(rng):
        s = [outward(M.skin([np.array([(a * math.cos(t), b * math.sin(t), z) for t in np.arange(12) * math.pi / 6]) for z, a, b in ((0.06, 0.07, 0.05), (0.09, 0.16, 0.10), (0.13, 0.185, 0.125), (0.18, 0.13, 0.09), (0.20, 0.05, 0.03))]))]
        for e in (-1, 1):
            for k in range(4):
                y = 0.05 - 0.05 * k
                s.append(M.tube([(e * 0.14, y * 0.8, 0.11), (e * 0.24, y * 1.5, 0.17 + 0.01 * k), (e * 0.29, y * 2.0, 0.05), (e * 0.30, y * 2.2, -0.03)], 0.028, sides=4, taper=lambda t: 1.1 - 0.75 * t))
            up = 0.10 if e * (1 if rng.random() < 0.5 else -1) > 0 else 0.0
            s.append(M.tube([(e * 0.12, 0.09, 0.12), (e * 0.23, 0.17, 0.15), (e * 0.20, 0.25, 0.20 + up)], 0.042, sides=5))
            c = np.array([e * 0.195, 0.245, 0.19 + up])
            s += [outward(M.spike(c, c + np.array([-e * 0.03, 0.06, 0.16]), 0.065, 6, shoulder=0.45)), outward(M.spike(c + np.array([e * 0.02, 0.02, 0.0]), c + np.array([e * 0.085, 0.09, 0.13]), 0.04, 5, shoulder=0.4))]
            s += [M.strut((e * 0.045, 0.10, 0.15), (e * 0.055, 0.12, 0.22), 0.014, sides=4), ball((e * 0.056, 0.122, 0.232), 0.022, 0)]
        return M.join(*s)
    return stood(lambda i, rng: crab(rng), 9, 813, foot=0.44, tall=0.38, size=(1.25, 1.4))


def rockets():
    """Rockets of the old kind, fins and a round window, leaving in every direction."""
    def rocket(rng):
        s = [lathe([(0.045, 0.10), (0.075, 0.13), (0.105, 0.24), (0.10, 0.36), (0.065, 0.47), (0.006, 0.575)], 10), lathe([(0.04, 0.05), (0.055, 0.05), (0.04, 0.12)], 8)]
        for k in range(3):
            t = spin(k, 3)
            f = plate([(0.07, 0.22), (0.18, 0.10), (0.185, 0.0), (0.075, 0.11)], 0, 0.02)
            s.append(M.place(f, np.array([[math.cos(t), -math.sin(t), 0], [math.sin(t), math.cos(t), 0], [0, 0, 1.0]])))
        s.append(M.place(ring(0.036, 0.018, 0, 10), np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]]).T @ np.eye(3), (0, 0.104, 0.33)))
        s += [M.spike((x, y, 0.06), (x * 1.6, y * 1.6, -0.12 - 0.05 * rng.random()), 0.022, 4) for x, y in ((0.02, 0), (-0.012, 0.02), (-0.012, -0.02))]
        return M.join(*s)
    return stood(lambda i, rng: rocket(rng), 17, 815, foot=0.38, tall=0.57, size=(0.88, 1.05))


def car(kind):
    """A toy car (0), a lorry (1) or a bus (2): y is ahead, z is up."""
    wheels = lambda ys, w: [M.place(lathe([(0.030, -0.014), (0.034, 0.0), (0.030, 0.014)], 8), np.array([[0, 0, 1], [1, 0, 0], [0, 1.0, 0]]), (e * w, y, 0.032)) for e in (-1, 1) for y in ys]
    if kind == 0:
        cab = outward(M.skin([np.array([(e * w, y, z) for e, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]) for z, w, y0, y1 in ((0.095, 0.050, -0.075, 0.045), (0.145, 0.040, -0.055, 0.015))]))
        return M.join(box((-0.056, -0.12, 0.03), (0.056, 0.12, 0.098)), cab, *wheels((-0.07, 0.07), 0.058))
    if kind == 1:
        return M.join(box((-0.056, 0.065, 0.03), (0.056, 0.14, 0.15)), box((-0.062, -0.15, 0.055), (0.062, 0.050, 0.19)), box((-0.03, -0.14, 0.03), (0.03, 0.07, 0.056)), *wheels((-0.11, -0.04, 0.10), 0.058))
    return M.join(box((-0.056, -0.15, 0.03), (0.056, 0.15, 0.215)), *(box((e * 0.060 - 0.006, y - 0.022, z), (e * 0.060 + 0.006, y + 0.022, z + 0.045)) for e in (-1, 1) for y in (-0.10, -0.035, 0.035, 0.10) for z in (0.075, 0.15)), *wheels((-0.09, 0.09), 0.058))


def traffic():
    """Toy cars, lorries and buses going round three ring roads."""
    rows = (((0.1, 1, 0.15), 0.74, 7, -11), ((0.95, 0.25, 0.3), 0.52, 4, 15), ((-0.3, 0.35, 0.9), 0.33, 2, -20))
    kinds = [car(k) * (1.12, 1.05, 0.95)[k] for k in range(3)]
    roads = []
    for ax, r, _n, _rate in rows:
        x, y = W.tangent_pair(W.unit(np.array(ax, float)))
        t = np.arange(48) * 2 * math.pi / 48
        for e in (-1, 1):
            roads.append(M.tube((r - 0.012) * (np.outer(np.cos(t), x) + np.outer(np.sin(t), y)) + 0.075 * e * W.unit(np.array(ax, float)), 0.022, sides=4, closed=True, up=ax))
        roads += [M.strut((r - 0.012) * o - 0.075 * W.unit(np.array(ax, float)), (r - 0.012) * o + 0.075 * W.unit(np.array(ax, float)), 0.014, sides=4) for o in (x * math.cos(a) + y * math.sin(a) for a in (spin(k, 24) for k in range(24)))]
    return M.join(*roads), circling(lambda k, i: kinds[(k * 2 + i) % 3], rows)


def satellites():
    """Satellites with their wings out, on three tilted ways round a small striped world."""
    def one(k):
        s = [M.strut((0, -0.05, 0), (0, 0.05, 0), 0.075, sides=6), M.strut((-0.29, 0, 0), (0.29, 0, 0), 0.014, sides=4), M.strut((0, 0.05, 0), (0, 0.13, 0), 0.010, sides=3)]
        for e in (-1, 1):
            s += [box((min(e * a, e * b), -0.055, -0.006), (max(e * a, e * b), 0.055, 0.006)) for a, b in ((0.075, 0.170), (0.185, 0.280))]
        dish = lathe([(0.008, 0.0), (0.045, 0.012), (0.062, 0.035), (0.052, 0.035), (0.02, 0.016)], 9)
        return M.join(*s, M.place(dish, np.diag([1.0, -1, -1]), (0, 0, -0.045)), M.strut((0, 0, -0.05), (0, 0, -0.10), 0.008, sides=3))
    world = [lathe([(r * 0.30, z * 0.30) for r, z in ((math.sin(a) + 1e-3, -math.cos(a)) for a in np.linspace(0.12, math.pi - 0.12, 9))], 16)] + [ring(0.305 * math.cos(a), 0.022, 0.305 * math.sin(a), 24, 0.022) for a in (-0.8, -0.3, 0.2, 0.7)]
    return M.join(*world), circling(lambda k, i: one(k) * 1.1, (((0.15, 1, 0.2), 0.85, 5, 17), ((0.9, 0.3, 0.35), 0.69, 4, -23), ((-0.45, 0.5, 0.75), 0.53, 3, 31)))


def carousel():
    """A fairground carousel: horses on poles under a striped roof, and a second row going faster inside."""
    def horse():
        body = [M.tube([(0, -0.10, 0.02), (0, 0.0, 0.0), (0, 0.09, 0.02)], 0.085, 0.09, sides=6, taper=lambda t: 0.85 + 0.6 * t * (1 - t)), M.tube([(0, 0.08, 0.03), (0, 0.13, 0.11), (0, 0.15, 0.15)], 0.055, sides=5, taper=lambda t: 1.2 - 0.4 * t), outward(M.spike((0, 0.125, 0.165), (0, 0.235, 0.11), 0.032, 5, shoulder=0.3)),
                M.tube([(0, -0.12, 0.03), (0, -0.18, 0.02), (0, -0.20, -0.07)], 0.03, sides=4)]
        body += [M.tube([(e * 0.028, y, -0.02), (e * 0.03, y + 0.06 * f, -0.09), (e * 0.03, y + 0.02 * f, -0.155)], 0.026, sides=4) for e in (-1, 1) for y, f in ((-0.08, -1), (0.07, 1))]
        return M.join(*body, M.strut((0, 0, -0.34), (0, 0, 0.42), 0.016, sides=5))
    to_y = np.array([[1.0, 0, 0], [0, 0, 1], [0, -1, 0]])                           # z up to the world's y up
    up = lambda s: M.place(s, to_y)
    def row(n, r, hop):
        out = []
        for k in range(n):
            a = spin(k, n)
            o, way = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            out.append(M.place(horse(), np.column_stack([np.cross(way, (0, 0, 1.0)), way, (0, 0, 1.0)]), o * r + np.array([0, 0, hop * (1 if k % 2 else -1)])))
        return M.join(*out)
    roof = [lathe([(0.74, 0.44), (0.76, 0.47), (0.10, 0.70), (0.09, 0.66), (0.70, 0.44)], 18), *(M.strut((0.74 * math.cos(a), 0.74 * math.sin(a), 0.455), (0.74 * math.cos(a), 0.74 * math.sin(a), 0.37), 0.07, 0.015, up=(math.cos(a), math.sin(a), 0), sides=4) for a in (spin(k, 18) for k in range(18))), lathe([(0.03, 0.66), (0.045, 0.74), (0.01, 0.84)], 8)]
    floor = [ring(0.72, 0.07, -0.40, 30, 0.04), ring(0.34, 0.05, -0.40, 20, 0.04), *(M.strut((0.34 * math.cos(a), 0.34 * math.sin(a), -0.40), (0.72 * math.cos(a), 0.72 * math.sin(a), -0.40), 0.04, sides=4) for a in (spin(k, 9) for k in range(9)))]
    post = [M.strut((0, 0, -0.42), (0, 0, 0.70), 0.10, sides=8), ring(0.09, 0.04, 0.0, 12), ring(0.09, 0.04, 0.25, 12), ring(0.09, 0.04, -0.25, 12)]
    return up(M.join(*post)), [(None, (0, 1, 0), -14, up(M.join(row(8, 0.62, 0.045), *roof, *floor))), (None, (0, 1, 0), -22, up(row(4, 0.27, 0.03) * np.array([1.0, 1, 0.94])))]


TOYBOX = {"Crockery": crockery, "Boots": boots, "Castle": castle, "Fruitbowl": fruitbowl, "Allotment": allotment, "Chessmen": chessmen, "Anchors": anchors, "Crabs": crabs, "Rockets": rockets}
WORKING_TOYBOX = {"Traffic": traffic, "Satellites": satellites, "Carousel": carousel}
