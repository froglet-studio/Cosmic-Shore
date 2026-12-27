"""NUCLEI WITH LIFE IN THEM: owls, whales, tortoises, frogs, penguins, hedgehogs, elephants, seahorses and snails, then
fountains, water lilies, sunflowers, windmills, clouds, beehives and bird boxes. Drawn for the animal, wood and water cells that
still wore Suds, Meander or Bud. Drawn like those in belongings.py: out is up on all of them, and y is forward."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .household import ball, stood
from .places import lathe, ring
from .toybox import box
from .wild import blade
from .working import outward, spin

TAU = 2 * math.pi


def body(rows, sides=8):
    """A creature's trunk along y from (y, half width, half height, middle height) rows, tail to head."""
    t = np.arange(sides) * TAU / sides + math.pi / sides
    return outward(M.skin([np.column_stack([a * np.cos(t), 0 * t + y, c + b * np.sin(t)]) for y, a, b, c in rows]))


def owlery():
    """Owls on their posts, every one looking out."""
    def owl(turn):
        c, s = math.cos(turn), math.sin(turn)
        R = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1.0]])
        head = [ball((0, 0, 0), (0.082, 0.072, 0.066), 1)]
        for e in (-1, 1):
            head += [M.place(ring(0.030, 0.014, 0, 10, 0.012), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (e * 0.036, 0.066, 0.008)), ball((e * 0.036, 0.066, 0.008), (0.014,) * 3, 0),
                     outward(M.spike((e * 0.045, 0.02, 0.04), (e * 0.075, 0.01, 0.115), 0.022, 4))]
        head.append(outward(M.spike((0, 0.062, -0.004), (0, 0.092, -0.034), 0.014, 4)))
        s_ = [lathe([(0.030, 0.0), (0.030, 0.12)], 7), lathe([(0.046, 0.105), (0.048, 0.125)], 7), lathe([(0.03, 0.13), (0.075, 0.155), (0.092, 0.22), (0.080, 0.30), (0.055, 0.34)], 10), M.place(M.join(*head), R, (0, 0, 0.375))]
        for e in (-1, 1):
            s_ += [blade((e * 0.075, 0.0, 0.31), (e * 0.055, -0.06, 0.125), 0.050, (e * 0.03, 0, 0), (0, 1, 0), 0.02, 5), M.strut((e * 0.026, 0.04, 0.145), (e * 0.026, 0.066, 0.122), 0.020, sides=4)]
        s_.append(blade((0, -0.05, 0.19), (0, -0.075, 0.055), 0.036, (0, 0, 0), (1, 0, 0), 0.014, 4))
        return M.join(*s_)
    kinds = [owl(t) for t in (0.0, 0.7, -0.8, 0.2)]
    return stood(lambda i, rng: kinds[i % 4], 17, 1001, foot=0.50, tall=0.42, size=(0.95, 1.12))


def pod():
    """A pod of whales going round together, blowing."""
    trunk = body([(-0.30, 0.012, 0.022, 0.13), (-0.20, 0.034, 0.040, 0.115), (-0.05, 0.078, 0.075, 0.10), (0.10, 0.092, 0.082, 0.10), (0.22, 0.072, 0.062, 0.10), (0.29, 0.030, 0.026, 0.098)], 10)
    s = [trunk]
    for e in (-1, 1):
        s += [blade((e * 0.01, -0.29, 0.135), (e * 0.13, -0.37, 0.17), 0.042, (0, 0.02, 0), (0, 1, 0.2), 0.012, 5), blade((e * 0.075, 0.08, 0.075), (e * 0.19, -0.02, 0.03), 0.032, (0, 0.02, 0), (0, 1, 0), 0.012, 5)]
        s.append(ball((e * 0.072, 0.175, 0.105), (0.011,) * 3, 0))
        for k in (-1, 0, 1):
            a = np.array([0.0, 0.14, 0.17])
            s.append(M.tube([a, a + [e * 0.022, 0.008 * k, 0.10], a + [e * 0.075, 0.03 * k, 0.15], a + [e * 0.115, 0.05 * k, 0.12]], 0.013, sides=3, taper=lambda u: 0.8 + 0.6 * u))
    s.append(outward(M.spike((0, -0.06, 0.16), (0, -0.115, 0.205), 0.030, 4)))
    one = M.join(*s)
    return stood(lambda i, rng: one, 13, 1003, foot=0.56, tall=0.32, size=(1.0, 1.2))


def tortoises():
    """Tortoises plodding all over a small world, heads out."""
    t6 = np.arange(6) * TAU / 6
    shell = lathe([(0.135, 0.05), (0.150, 0.065), (0.135, 0.115), (0.085, 0.165), (0.028, 0.185)], 12) * np.array([1.0, 1.18, 1.0])
    s = [shell, ring(0.146, 0.022, 0.062, 18, 0.026) * np.array([1.0, 1.18, 1.0]), outward(M.spike((0, 0, 0.17), (0, 0, 0.212), 0.040, 6, shoulder=0.3))]
    for a in t6:
        c = np.array([0.098 * math.cos(a), 0.116 * math.sin(a), 0.142])
        s.append(outward(M.spike(c - [0, 0, 0.02], c + [0.026 * math.cos(a), 0.03 * math.sin(a), 0.030], 0.044, 6, shoulder=0.4)))
    s += [M.tube([(0, 0.14, 0.075), (0, 0.205, 0.10), (0, 0.235, 0.14)], 0.055, sides=6, taper=lambda u: 1.1 - 0.35 * u), ball((0, 0.258, 0.158), (0.036, 0.048, 0.032), 1), outward(M.spike((0, -0.15, 0.06), (0, -0.215, 0.035), 0.018, 4))]
    for e in (-1, 1):
        s.append(ball((e * 0.028, 0.275, 0.168), (0.009,) * 3, 0))
        for y, f in ((0.115, 0.045), (-0.115, -0.03)):
            s.append(M.tube([(e * 0.09, y, 0.075), (e * 0.155, y + f, 0.045), (e * 0.160, y + f, 0.0)], 0.055, sides=6, taper=lambda u: 1.1 - 0.15 * u))
    one = M.join(*s)
    return stood(lambda i, rng: one, 15, 1005, foot=0.60, tall=0.26, size=(1.05, 1.25))


def frogchorus():
    """Frogs sitting up on their leaves with their throats full."""
    def frog(full):
        s = [body([(-0.13, 0.04, 0.03, 0.055), (-0.07, 0.088, 0.060, 0.078), (0.03, 0.086, 0.062, 0.120), (0.10, 0.074, 0.046, 0.150), (0.155, 0.034, 0.020, 0.150)], 9), ball((0, 0.105, 0.098), (0.062 * full,) * 3, 1)]
        for e in (-1, 1):
            s += [ball((e * 0.048, 0.085, 0.195), (0.027, 0.027, 0.027), 1), ball((e * 0.056, 0.107, 0.200), (0.012,) * 3, 0),
                  M.tube([(e * 0.06, -0.09, 0.075), (e * 0.155, 0.0, 0.10), (e * 0.125, -0.115, 0.035), (e * 0.17, -0.02, 0.02)], 0.042, sides=5, taper=lambda u: 1.2 - 0.6 * u),
                  M.tube([(e * 0.072, 0.045, 0.10), (e * 0.115, 0.075, 0.055), (e * 0.105, 0.105, 0.018)], 0.030, sides=5, taper=lambda u: 1.1 - 0.35 * u)]
            for k in (-1, 0, 1):
                s += [M.strut((e * 0.17, -0.02, 0.018), (e * (0.195 + 0.012 * k), 0.055 - 0.022 * abs(k), 0.018), 0.012, sides=3), M.strut((e * 0.105, 0.105, 0.018), (e * 0.105 + 0.03 * k, 0.15, 0.018), 0.011, sides=3)]
        a = np.linspace(0.35, TAU - 0.35, 13) + math.pi / 2
        pad = M.slab(np.array([(0.225 * math.cos(t), 0.225 * math.sin(t)) for t in a] + [(0.0, 0.03)]), 0.014)
        s.append(outward(pad[..., [0, 2, 1]]))
        return M.join(*s)
    kinds = [frog(k) for k in (1.0, 1.35, 0.85)]
    return stood(lambda i, rng: kinds[i % 3], 14, 1007, foot=0.62, tall=0.26, size=(1.0, 1.2))


def huddle():
    """Penguins standing close, some with a chick on their feet."""
    def one(chick, look):
        s = [lathe([(0.05, 0.012), (0.085, 0.05), (0.095, 0.12), (0.078, 0.22), (0.050, 0.285)], 10), ball((0, 0, 0.315), (0.052, 0.054, 0.050), 1), outward(M.spike((0.03 * look, 0.040, 0.322), (0.075 * look, 0.118, 0.312), 0.017, 5)), outward(M.spike((0, -0.07, 0.05), (0, -0.125, 0.004), 0.030, 4))]
        for e in (-1, 1):
            s += [blade((e * 0.070, 0, 0.245), (e * 0.135, -0.01, 0.075), 0.034, (e * 0.02, 0, 0), (0, 1, 0), 0.014, 5), ball((e * 0.032, 0.04, 0.335), (0.009,) * 3, 0)]
            s += [M.strut((e * 0.036, 0.04, 0.012), (e * (0.036 + 0.014 * k), 0.118, 0.008), 0.018, sides=4) for k in (-1, 0, 1)]
        if chick:
            s += [ball((0, 0.105, 0.055), (0.040, 0.034, 0.048), 1), ball((0, 0.112, 0.112), (0.026,) * 3, 1), outward(M.spike((0, 0.13, 0.114), (0, 0.162, 0.118), 0.009, 4))]
        return M.join(*s)
    kinds = (one(True, 0), one(False, 1), one(False, -1), one(False, 0))
    return stood(lambda i, rng: kinds[i % 4], 21, 1009, foot=0.52, tall=0.37, size=(0.95, 1.12))


def fountains():
    """Fountains playing outward, three basins to each."""
    def fall(z, r0, r1, drop, n, w):
        return [M.tube([(r0 * math.cos(a), r0 * math.sin(a), z), ((r0 + 0.45 * (r1 - r0)) * math.cos(a), (r0 + 0.45 * (r1 - r0)) * math.sin(a), z + 0.045), (r1 * 0.94 * math.cos(a), r1 * 0.94 * math.sin(a), z - 0.2 * drop), (r1 * math.cos(a), r1 * math.sin(a), z - drop)], w, sides=3) for a in (spin(k, n, z) for k in range(n))]
    dish = lambda r, z, d: lathe([(0.03, z - d), (r * 0.7, z - d * 0.55), (r, z), (r * 0.94, z), (r * 0.62, z - d * 0.35), (0.028, z - d * 0.6)], 14)
    one = M.join(lathe([(0.075, 0.0), (0.05, 0.03), (0.03, 0.08), (0.028, 0.32), (0.018, 0.36)], 8), dish(0.205, 0.085, 0.065), dish(0.130, 0.205, 0.05), dish(0.072, 0.305, 0.035), *fall(0.355, 0.006, 0.055, 0.05, 6, 0.012), *fall(0.300, 0.068, 0.105, 0.09, 8, 0.012), *fall(0.200, 0.125, 0.175, 0.11, 10, 0.013))
    return stood(lambda i, rng: one, 13, 1011, foot=0.53, tall=0.37, size=(1.05, 1.22))


def waterlilies():
    """Water lilies open on their pads."""
    a = np.linspace(0.22, TAU - 0.22, 17)
    pad = lambda r: outward(M.slab(np.array([(r * math.cos(t), r * math.sin(t)) for t in a] + [(0.04, 0.0)]), 0.014)[..., [0, 2, 1]])
    s = [pad(0.27)]
    for n, r, z, w, off in ((9, 0.185, 0.085, 0.044, 0.0), (8, 0.135, 0.150, 0.040, 0.3), (6, 0.075, 0.185, 0.034, 0.1)):
        for k in range(n):
            t = spin(k, n, off)
            d = np.array([math.cos(t), math.sin(t), 0])
            s.append(blade(d * 0.02 + [0, 0, 0.02], d * r + [0, 0, z], w, d * 0.022 - np.array([0, 0, 0.018]), (-d[1], d[0], 0), 0.012, 5))
    s += [M.strut((0.018 * math.cos(t), 0.018 * math.sin(t), 0.03), (0.034 * math.cos(t), 0.034 * math.sin(t), 0.115), 0.009, sides=3) for t in (spin(k, 9) for k in range(9))]
    one = M.join(*s)
    bud = M.join(pad(0.16), M.tube([(0.05, 0, 0.0), (0.07, 0, 0.08), (0.06, 0, 0.13)], 0.016, sides=4), ball((0.06, 0, 0.17), (0.034, 0.034, 0.055), 1))
    return stood(lambda i, rng: bud if i % 4 == 3 else one, 13, 1013, foot=0.60, tall=0.28, size=(1.0, 1.2))


def sunheads():
    """Sunflowers, faces out, each on its bit of stalk."""
    face = [lathe([(0.02, -0.022), (0.082, -0.012), (0.094, 0.012), (0.060, 0.030), (0.02, 0.034)], 16)]
    for n, r, off in ((17, 0.205, 0.0), (17, 0.165, 0.18)):
        for k in range(n):
            t = spin(k, n, off)
            d = np.array([math.cos(t), math.sin(t), 0])
            face.append(blade(d * 0.078, d * r + [0, 0, 0.022 if off else -0.008], 0.024, (0, 0, 0.012), (-d[1], d[0], 0), 0.010, 4))
    for j in range(1, 24):
        t, r = j * 2.39996, 0.0155 * math.sqrt(j)
        face.append(outward(M.spike((r * math.cos(t), r * math.sin(t), 0.024), (r * math.cos(t), r * math.sin(t), 0.050), 0.0085, 3)))
    face = M.join(*face)
    lean = 0.28
    R = np.array([[1, 0, 0], [0, math.cos(lean), math.sin(lean)], [0, -math.sin(lean), math.cos(lean)]])
    s = [M.place(face, R, (0, 0.05, 0.32)), M.tube([(0, 0, 0), (0, -0.012, 0.12), (0, 0.0, 0.24), (0, 0.045, 0.305)], 0.024, sides=5)]
    s += [blade((0, 0, z), (e * 0.135, 0.02, z + 0.045), 0.042, (0, 0, 0.022), (0, 1, 0), 0.010, 5) for e, z in ((-1, 0.09), (1, 0.15))]
    one = M.join(*s)
    return stood(lambda i, rng: one, 12, 1015, foot=0.52, tall=0.38, size=(1.0, 1.15))


def mills():
    """Windmills with their sails set at every angle."""
    def mill(turn):
        s = [lathe([(0.092, 0.0), (0.086, 0.02), (0.062, 0.22), (0.072, 0.225), (0.072, 0.24)], 8), lathe([(0.066, 0.238), (0.052, 0.285), (0.012, 0.315)], 8), box((-0.022, 0.066, 0.0), (0.022, 0.092, 0.06)), box((-0.013, 0.062, 0.12), (0.013, 0.078, 0.15)), M.strut((0, 0.04, 0.265), (0, 0.112, 0.275), 0.022, sides=6)]
        for k in range(4):
            t = spin(k, 4, turn)
            d, e = np.array([math.cos(t), 0, math.sin(t)]), np.array([-math.sin(t), 0, math.cos(t)])
            hub = np.array([0, 0.108, 0.275])
            s.append(M.strut(hub, hub + d * 0.205, 0.012, sides=4))
            for q in (0.030, 0.060):
                s.append(M.strut(hub + d * 0.055 + e * q, hub + d * 0.20 + e * q, 0.007, sides=3))
            s += [M.strut(hub + d * r, hub + d * r + e * 0.062, 0.007, sides=3) for r in (0.055, 0.084, 0.113, 0.142, 0.171, 0.20)]
        s += [M.strut((0.0, -0.05, 0.27), (0, -0.16, 0.02), 0.012, sides=4)]
        return M.join(*s)
    kinds = [mill(t) for t in (0.2, 0.6, 1.0, 1.4)]
    return stood(lambda i, rng: kinds[i % 4], 15, 1017, foot=0.50, tall=0.40, size=(1.05, 1.2))


def showers():
    """Small clouds, each raining on nobody in particular."""
    rng = np.random.default_rng(7)
    puffs = [((0, 0, 0.30), 0.088), ((0.095, 0.01, 0.275), 0.068), ((-0.10, 0, 0.272), 0.072), ((0.045, 0.055, 0.265), 0.062), ((-0.045, -0.055, 0.262), 0.062), ((0.17, 0, 0.258), 0.044), ((-0.172, 0.01, 0.256), 0.046)]
    s = [ball(c, (r, r, r * 0.86), 1) for c, r in puffs]
    for _ in range(16):
        x, y, z = rng.uniform(-0.17, 0.17), rng.uniform(-0.055, 0.055), rng.uniform(0.03, 0.15)
        s.append(outward(M.spike((x, y, z), (x + 0.008, y, z + 0.052), 0.0095, 4)))
        s.append(outward(M.spike((x, y, z + 0.002), (x, y, z - 0.012), 0.0095, 4)))
    one = M.join(*s)
    return stood(lambda i, rng: one, 15, 1019, foot=0.52, tall=0.38, size=(1.0, 1.25))


def beehives():
    """Straw hives with their bees out."""
    coils = [(0.115, 0.03), (0.130, 0.062), (0.134, 0.096), (0.128, 0.130), (0.114, 0.164), (0.092, 0.196), (0.062, 0.224), (0.028, 0.244)]
    hive = [ring(r - 0.012, 0.038, z, 11, 0.036, sides=4) for r, z in coils] + [lathe([(0.105, 0.03), (0.118, 0.10), (0.095, 0.18), (0.03, 0.235)], 10), box((-0.15, -0.15, 0.0), (0.15, 0.17, 0.018)), box((-0.026, 0.108, 0.018), (0.026, 0.140, 0.050)), ball((0, 0, 0.262), (0.022,) * 3, 0)]
    bee = [ball((0, 0, 0), (0.017, 0.028, 0.016), 0), ball((0, 0.032, 0), (0.012,) * 3, 0)] + [blade((0, 0.006, 0.010), (e * 0.046, -0.012, 0.030), 0.014, (0, 0, 0), (0, 1, 0), 0.005, 4) for e in (-1, 1)]
    bee = M.join(*bee)
    where = [(0.17, 0.12, 0.13), (-0.19, 0.06, 0.20), (0.06, 0.20, 0.23), (-0.10, 0.19, 0.11), (0.13, -0.12, 0.27), (-0.08, -0.16, 0.30), (0.02, 0.06, 0.345)]
    s = hive + [M.place(bee, np.array([[math.cos(1.3 * k), -math.sin(1.3 * k), 0], [math.sin(1.3 * k), math.cos(1.3 * k), 0], [0, 0, 1.0]]), c) for k, c in enumerate(where)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 10, 1021, foot=0.53, tall=0.37, size=(1.1, 1.25))


def hedgehogs():
    """Hedgehogs, noses down, busy."""
    s = [body([(-0.15, 0.03, 0.03, 0.065), (-0.09, 0.092, 0.075, 0.095), (0.02, 0.105, 0.088, 0.105), (0.10, 0.074, 0.062, 0.088), (0.155, 0.040, 0.034, 0.066), (0.215, 0.011, 0.010, 0.052)], 10), ball((0, 0.220, 0.054), (0.013,) * 3, 0)]
    for j in range(80):
        v = 1 - (j + 0.5) / 80 * 1.05
        t = j * 2.39996
        q = np.array([math.sqrt(max(0, 1 - v * v)) * math.cos(t), math.sqrt(max(0, 1 - v * v)) * math.sin(t), v])
        c = np.array([0, -0.025, 0.10]) + q * [0.098, 0.125, 0.084]
        d = W.unit(q * [1.2, 0.8, 1.2] + np.array([0, -0.55, 0.12]))
        s.append(outward(M.spike(c - d * 0.01, c + d * 0.066, 0.0125, 3)))
    for e in (-1, 1):
        s += [ball((e * 0.030, 0.165, 0.086), (0.009,) * 3, 0), ball((e * 0.052, 0.108, 0.132), (0.022, 0.010, 0.022), 0)]
        s += [M.strut((e * 0.052, y, 0.05), (e * 0.060, y + 0.02, 0.0), 0.030, sides=5) for y in (0.085, -0.085)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 17, 1023, foot=0.61, tall=0.25, size=(1.05, 1.25))


def elephants():
    """Elephants going round the world trunk to tail, or some with their trunks up."""
    def one(up):
        trunk = [(0, 0.185, 0.20), (0, 0.235, 0.15), (0, 0.245, 0.08), (0, 0.270, 0.035)] if not up else [(0, 0.185, 0.20), (0, 0.250, 0.17), (0, 0.290, 0.22), (0, 0.270, 0.30)]
        s = [body([(-0.17, 0.045, 0.055, 0.195), (-0.12, 0.092, 0.092, 0.195), (0.0, 0.105, 0.100, 0.195), (0.085, 0.080, 0.085, 0.215), (0.12, 0.050, 0.060, 0.225)], 10), ball((0, 0.150, 0.240), (0.064, 0.066, 0.070), 1), M.tube(trunk, 0.052, sides=6, taper=lambda u: 1.15 - 0.68 * u),
             M.tube([(0, -0.165, 0.22), (0, -0.200, 0.16), (0, -0.195, 0.09)], 0.014, sides=4)]
        for e in (-1, 1):
            ear = np.array([(0.0, 0.0), (0.02, 0.062), (0.075, 0.075), (0.118, 0.035), (0.105, -0.035), (0.055, -0.090), (0.012, -0.05)])
            flap = outward(M.slab(ear * [1, 1], 0.012))
            R = np.array([[e * 0.80, 0, 0], [0, 1.0, 0], [0, 0, 1.0]]) if e > 0 else np.array([[-0.80, 0, 0], [0, -1.0, 0], [0, 0, 1.0]])
            R = R + np.array([[0, 0, 0], [-0.55, 0, 0], [0, 0, 0]])
            s += [outward(M.place(flap, R, (e * 0.050, 0.125, 0.245))), M.tube([(e * 0.032, 0.195, 0.195), (e * 0.045, 0.245, 0.165), (e * 0.045, 0.285, 0.185)], 0.017, sides=4, taper=lambda u: 1.15 - 0.85 * u), ball((e * 0.052, 0.190, 0.262), (0.008,) * 3, 0)]
            s += [M.tube([(e * 0.058, y, 0.17), (e * 0.060, y + f, 0.08), (e * 0.060, y, 0.0)], 0.062, sides=7, taper=lambda u: 1.05 - 0.15 * math.sin(math.pi * u)) for y, f in ((0.075, 0.01), (-0.115, -0.012))]
        return M.join(*s)
    kinds = (one(False), one(False), one(True))
    return stood(lambda i, rng: kinds[i % 3], 14, 1025, foot=0.55, tall=0.34, size=(1.0, 1.2))


def seahorses():
    """Seahorses, tails curled, upright and in no hurry."""
    t = np.linspace(0, 1, 13)
    tail = [(0, 0.050 + 0.040 * math.cos(a) * (1 - 0.07 * k), 0.050 + 0.040 * math.sin(a) * (1 - 0.07 * k)) for k, a in enumerate(np.linspace(-3.6, 1.2, 8))][::-1]
    path = np.array([(0, 0.055, 0.345), (0, 0.010, 0.355), (0, -0.030, 0.325), (0, -0.022, 0.275), (0, 0.022, 0.225), (0, 0.022, 0.170), (0, -0.012, 0.120)] + [(0, y - 0.03, z) for _x, y, z in tail])
    wide = np.interp(np.linspace(0, 1, 40), [0, 0.06, 0.12, 0.2, 0.32, 0.42, 0.55, 1], [0.8, 0.95, 0.75, 0.8, 1.35, 1.15, 0.6, 0.16])
    s = [M.tube(path, 0.062, 0.056, up=(1, 0, 0), sides=7, taper=lambda u: float(np.interp(u, np.linspace(0, 1, 40), wide))), M.tube([(0, 0.045, 0.342), (0, 0.095, 0.322), (0, 0.140, 0.308)], 0.026, sides=6, taper=lambda u: 1.0 - 0.25 * math.sin(math.pi * u)), blade((0, -0.018, 0.245), (0, -0.088, 0.215), 0.045, (0, 0, 0.012), (0, 0.2, 1), 0.010, 5)]
    for k, (y, z) in enumerate(((-0.005, 0.385), (-0.050, 0.355), (-0.062, 0.310), (0.0, 0.40), (0.028, 0.392))):
        c = np.array([0, 0.0, 0.335])
        d = W.unit(np.array([0, y, z]) - c)
        s.append(outward(M.spike(c + d * 0.02, c + d * 0.072, 0.012, 4)))
    s += [ball((e * 0.026, 0.040, 0.355), (0.012,) * 3, 0) for e in (-1, 1)]
    s += [ring(0.036 - 0.003 * abs(k - 2), 0.010, 0.17 + 0.026 * k, 10, 0.010, c=(0, 0.018)) for k in range(5)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 18, 1027, foot=0.50, tall=0.42, size=(0.95, 1.12))


def snailrace():
    """Snails, all of them in the lead."""
    turns = np.linspace(0, 2.6 * TAU, 34)
    r = 0.012 + 0.090 * (turns / turns[-1]) ** 1.25
    shell = np.column_stack([0.036 * (1 - turns / turns[-1]) + 0 * turns, -0.02 + r * np.sin(turns + 2.4), 0.150 + r * np.cos(turns + 2.4)])
    s = [M.tube(shell, 0.085, 0.085, up=(1, 0, 0), sides=6, taper=lambda u: 0.14 + 0.90 * u), M.tube([(0, -0.215, 0.012), (0, -0.12, 0.022), (0, 0.04, 0.032), (0, 0.150, 0.050), (0, 0.200, 0.105), (0, 0.225, 0.125)], 0.085, 0.048, up=(0, 0, 1), sides=6, taper=lambda u: 0.25 + 1.0 * math.sin(math.pi * min(1, 0.15 + 0.62 * u)))]
    for e in (-1, 1):
        s += [M.tube([(e * 0.016, 0.205, 0.125), (e * 0.032, 0.232, 0.175), (e * 0.040, 0.250, 0.205)], 0.012, sides=4), ball((e * 0.041, 0.252, 0.211), (0.013,) * 3, 0), M.strut((e * 0.012, 0.225, 0.112), (e * 0.022, 0.262, 0.108), 0.009, sides=3)]
    one = M.join(*s)
    return stood(lambda i, rng: one, 16, 1029, foot=0.59, tall=0.28, size=(1.0, 1.25))


def birdhouses():
    """Bird boxes on poles, one bird at every door."""
    def house(n):
        s = [M.strut((0, 0, 0), (0, 0, 0.15), 0.022, sides=6), box((-0.075, -0.060, 0.145), (0.075, 0.060, 0.160))]
        wall = [(-0.062, 0.158), (0.062, 0.158), (0.062, 0.265), (0.0, 0.325), (-0.062, 0.265)]
        s.append(outward(M.skin([np.array([(x, y, z) for x, z in wall]) for y in (-0.052, 0.052)])))
        for e in (-1, 1):
            q = np.array([(e * 0.0, 0.337), (e * 0.088, 0.252), (e * 0.088, 0.238), (e * 0.0, 0.322)])
            s.append(outward(M.skin([np.array([(x, y, z) for x, z in q]) for y in (-0.072, 0.074)])))
        s += [M.place(ring(0.022, 0.010, 0, 10, 0.012), np.array([[1.0, 0, 0], [0, 0, 1.0], [0, -1.0, 0]]), (0, 0.056, 0.252)), M.strut((0, 0.05, 0.205), (0, 0.108, 0.205), 0.010, sides=4)]
        x = 0.0 if n else 0.045
        z = 0.232 if n else 0.355
        y = 0.095 if n else 0.0
        s += [ball((x, y, z), (0.022, 0.034, 0.024), 1), ball((x, y + 0.028, z + 0.026), (0.017,) * 3, 1), outward(M.spike((x, y + 0.042, z + 0.026), (x, y + 0.064, z + 0.024), 0.007, 4)), blade((x, y - 0.025, z), (x, y - 0.078, z + 0.012), 0.013, (0, 0, 0), (1, 0, 0), 0.006, 4)]
        return M.join(*s)
    kinds = (house(1), house(0))
    return stood(lambda i, rng: kinds[i % 2], 17, 1031, foot=0.49, tall=0.42, size=(1.0, 1.15))


CREATURES = {"Owlery": owlery, "Pod": pod, "Tortoises": tortoises, "Frogchorus": frogchorus, "Huddle": huddle, "Fountains": fountains, "Waterlilies": waterlilies, "Sunheads": sunheads,
             "Mills": mills, "Showers": showers, "Beehives": beehives, "Hedgehogs": hedgehogs, "Elephants": elephants, "Seahorses": seahorses, "Snailrace": snailrace, "Birdhouses": birdhouses}
