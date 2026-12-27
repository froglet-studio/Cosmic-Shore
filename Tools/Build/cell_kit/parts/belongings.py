"""NUCLEI OUT OF A TOWN AND THE COUNTRY ROUND IT, the fifth set of things with names: hats, books, gramophones, luggage, bells, bread
and chairs, then mountains, viaducts, corn, cattle and signposts. Drawn for the three hundred cells that still wore Peel or
Windings, most of them about people making, carrying and losing things. Drawn like those in toybox.py; out is up on all of them."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .household import ball, stood
from .places import lathe, ring
from .toybox import box, plate
from .wild import blade
from .working import outward, spin


def ellipse(rows, sides=14):
    """A lathe whose rings are ovals: rows are (half x, half y, z, shift in y)."""
    t = np.arange(sides) * 2 * math.pi / sides
    return outward(M.skin([np.column_stack([a * np.cos(t), b * np.sin(t) + sh, 0 * t + z]) for a, b, z, sh in rows]))


def hats():
    """Hats off: bowlers, top hats, sun hats, a witch's and a crown, every one thrown outward."""
    bowler = M.join(ellipse([(0.17, 0.21, 0.02, 0), (0.18, 0.22, 0.045, 0), (0.115, 0.145, 0.03, 0), (0.12, 0.15, 0.11, 0), (0.105, 0.13, 0.19, 0), (0.05, 0.065, 0.235, 0)]), ellipse([(0.122, 0.152, 0.045, 0), (0.127, 0.157, 0.05, 0), (0.127, 0.157, 0.085, 0), (0.12, 0.15, 0.09, 0)]))
    topper = M.join(ellipse([(0.17, 0.20, 0.035, 0), (0.18, 0.21, 0.055, 0), (0.108, 0.125, 0.03, 0), (0.10, 0.115, 0.18, 0), (0.122, 0.14, 0.35, 0), (0.11, 0.13, 0.36, 0)]), ellipse([(0.112, 0.13, 0.05, 0), (0.116, 0.134, 0.055, 0), (0.113, 0.13, 0.105, 0), (0.105, 0.12, 0.11, 0)]))
    t = np.arange(20) * math.pi / 10
    wave = 0.022 * np.sin(5 * t)
    brim = lambda r, z: np.column_stack([r * np.cos(t), r * np.sin(t), z + wave * (r > 0.2)])
    straw = M.join(outward(M.skin([brim(0.10, 0.02), brim(0.245, 0.0), brim(0.25, 0.018), brim(0.115, 0.045)])), lathe([(0.118, 0.03), (0.12, 0.09), (0.095, 0.145), (0.04, 0.165)], 14), ring(0.122, 0.022, 0.055, 18, 0.035),
                   *(blade((0.115 * e, -0.02, 0.05), (0.115 * e + 0.10 * e, -0.20, 0.0), 0.022, (0, 0, 0.02), (1, 0, 0), 0.01, 4) for e in (0.6, 1)))
    witch = M.join(lathe([(0.11, 0.03), (0.225, 0.015), (0.225, 0.03), (0.12, 0.05)], 16), M.tube([(0, 0, 0.03), (0, 0, 0.16), (0.015, 0, 0.28), (0.075, 0, 0.37), (0.15, 0, 0.36)], 0.22, sides=10, taper=lambda u: 1.0 - 0.93 * u ** 0.8), ring(0.112, 0.028, 0.065, 14, 0.035))
    crown = M.join(ring(0.13, 0.03, 0.03, 20, 0.05), *(M.spike((0.13 * math.cos(a), 0.13 * math.sin(a), 0.04), (0.165 * math.cos(a), 0.165 * math.sin(a), 0.22), 0.038, 4, shoulder=0.12) for a in (spin(k, 7) for k in range(7))),
                   *(ball((0.168 * math.cos(a), 0.168 * math.sin(a), 0.235), (0.022,) * 3, 0) for a in (spin(k, 7) for k in range(7))))
    kinds = (bowler, straw, topper, witch, straw, crown)
    return stood(lambda i, rng: kinds[i % 6], 15, 901, foot=0.56, tall=0.34, size=(1.0, 1.2))


def books():
    """Books let fall open, their pages fanned, and a shut one here and there."""
    def leafed(n):
        s = [M.strut((0, -0.16, 0.0), (0, 0.16, 0.0), 0.045, 0.03, up=(0, 0, 1), sides=4)]
        for e in (-1, 1):
            hard = np.array([(0.0, 0.0), (0.12, 0.035), (0.245, 0.06)])
            s.append(outward(M.skin([np.array([(e * x, -0.175, z), (e * x, 0.175, z), (e * x, 0.175, z + 0.016), (e * x, -0.175, z + 0.016)]) for x, z in hard])))
            for k in range(n):
                f = (k + 1) / (n + 0.3)
                lean = 0.10 + 1.25 * f
                curl = [(0.23 * u * math.cos(lean * u ** 0.6), 0.02 + 0.055 * math.sin(math.pi * u) + 0.23 * u * math.sin(lean * u ** 0.6)) for u in np.linspace(0.02, 1, 5)]
                s.append(outward(M.skin([np.array([(e * x, -0.16, z), (e * x, 0.16, z), (e * x, 0.16, z + 0.008), (e * x, -0.16, z + 0.008)]) for x, z in curl])))
        return M.join(*s)
    shut = M.join(box((-0.11, -0.16, 0.0), (0.11, 0.16, 0.016)), box((-0.11, -0.16, 0.084), (0.11, 0.16, 0.10)), box((-0.095, -0.15, 0.018), (0.10, 0.15, 0.082)), box((-0.118, -0.16, 0.0), (-0.10, 0.16, 0.10)))
    pile = M.join(shut, M.place(shut, np.array([[0.93, -0.36, 0], [0.36, 0.93, 0], [0, 0, 1.0]]), (0, 0, 0.105)), M.place(shut, np.array([[0.96, 0.28, 0], [-0.28, 0.96, 0], [0, 0, 1.0]]), (0, 0, 0.21), 0.85))
    kinds = (leafed(4), leafed(5), pile, leafed(3))
    return stood(lambda i, rng: kinds[i % 4], 14, 903, foot=0.56, tall=0.34, size=(1.0, 1.2))


def gramophones():
    """Gramophones, each on its box with a record under the needle, all playing outward."""
    t = np.arange(16) * math.pi / 8
    petal = 1 + 0.07 * np.cos(8 * t)
    way = [np.array(p, float) for p in ((0, -0.10, 0.20), (0, -0.15, 0.27), (0, -0.10, 0.36), (0, 0.0, 0.44), (0, 0.10, 0.52), (0, 0.13, 0.545))]
    wide = (0.014, 0.018, 0.030, 0.065, 0.165, 0.205)
    rows = []
    for i, (p, r) in enumerate(zip(way, wide)):
        d = W.unit(way[min(i + 1, 5)] - way[max(i - 1, 0)])
        u, v = np.array([1.0, 0, 0]), np.cross(d, [1.0, 0, 0])
        k = petal if i > 3 else np.ones(16)
        rows.append(p + np.outer(r * k * np.cos(t), u) + np.outer(r * k * np.sin(t), v))
    inner = [r + (r.mean(0) - r) * 0.10 for r in rows]
    horn = outward(M.skin(rows + inner[:2:-1]))
    one = M.join(box((-0.13, -0.13, 0.0), (0.13, 0.13, 0.12)), box((-0.145, -0.145, 0.0), (0.145, 0.145, 0.025)), lathe([(0.115, 0.13), (0.12, 0.137), (0.115, 0.144)], 18), lathe([(0.012, 0.14), (0.012, 0.16)], 6),
                 horn, M.tube([(0, -0.10, 0.205), (0.02, -0.04, 0.20), (0.03, 0.02, 0.155)], 0.016, sides=4), M.tube([(0.13, 0.0, 0.06), (0.18, 0, 0.06), (0.18, 0.0, 0.015), (0.21, 0, 0.015)], 0.015, sides=4))
    return stood(lambda i, rng: one, 13, 905, foot=0.44, tall=0.44, size=(1.0, 1.15))


def luggage():
    """Suitcases and trunks and a hat box, thrown up and still in the air."""
    def case(x, y, z, straps):
        rim = [(-x, 0, 0.0), (x, 0, 0.0), (x, 0, z), (-x, 0, z)]
        s = [box((-x, -y, 0), (x, y, z)), M.tube(rim, 0.02, up=(0, 1, 0), sides=4, closed=True), M.tube([(-0.055, 0, z), (-0.05, 0, z + 0.05), (0.05, 0, z + 0.05), (0.055, 0, z)], 0.022, sides=5)]
        for e in (-1, 1):
            for f in (-1, 1):
                s += [box((e * x - 0.02, f * y - 0.012, k - 0.02), (e * x + 0.02, f * y + 0.012, k + 0.02)) for k in (0.02, z - 0.02)]
            if straps:
                s.append(M.tube(np.array([(e * x * 0.55, -y, 0), (e * x * 0.55, y, 0), (e * x * 0.55, y, z), (e * x * 0.55, -y, z)]), 0.014, 0.034, up=(1, 0, 0), sides=4, closed=True))
        return M.join(*s)
    drum = M.join(lathe([(0.13, 0.0), (0.13, 0.17)], 18), lathe([(0.142, 0.16), (0.142, 0.21), (0.13, 0.22)], 18), M.tube([(-0.13, 0, 0.17), (-0.10, 0, 0.31), (0, 0, 0.35), (0.10, 0, 0.31), (0.13, 0, 0.17)], 0.014, sides=4))
    kinds = (case(0.20, 0.065, 0.26, True), case(0.15, 0.055, 0.20, False), drum, case(0.21, 0.115, 0.23, True), case(0.17, 0.06, 0.24, False))
    return stood(lambda i, rng: kinds[i % 5], 19, 907, foot=0.52, tall=0.34, size=(1.1, 1.3))


def bells():
    """A peal of bells let go at once, mouths out and clappers flying, each still on its yoke."""
    cup = [(0.03, 0.05), (0.075, 0.075), (0.10, 0.13), (0.115, 0.24), (0.145, 0.32), (0.195, 0.38), (0.175, 0.385), (0.125, 0.32), (0.09, 0.22), (0.06, 0.12)]
    one = M.join(lathe(cup, 16), ring(0.112, 0.014, 0.20, 16), ring(0.150, 0.014, 0.32, 16), box((-0.13, -0.03, 0.0), (0.13, 0.03, 0.045)), *(M.strut((e * 0.06, 0, 0.03), (e * 0.045, 0, 0.09), 0.022, sides=4) for e in (-1, 1)),
                 M.strut((0, 0, 0.12), (0.05, 0.02, 0.38), 0.018, sides=5), ball((0.055, 0.022, 0.41), (0.04, 0.04, 0.04)))
    return stood(lambda i, rng: one, 17, 909, foot=0.47, tall=0.42, size=(0.95, 1.2))


def peaks():
    """A small world all mountains: sharp ridged peaks with their own foothills, and valleys through to the middle."""
    def peak(i, rng):
        n = 14
        t = np.arange(n) * 2 * math.pi / n
        ridge = np.where(np.arange(n) % 2, 0.72, 1.08) * rng.uniform(0.85, 1.15, n)
        lean = rng.uniform(-0.03, 0.03, 2)
        rows = [np.column_stack([r * (1 + (ridge - 1) * k) * np.cos(t) + lean[0] * z / 0.5, r * (1 + (ridge - 1) * k) * np.sin(t) + lean[1] * z / 0.5, z + 0 * t + j * np.where(np.arange(n) % 2, -1, 1)]) for r, z, k, j in ((0.03, -0.03, 0, 0), (0.27, 0.0, 1, 0), (0.185, 0.08, 1.1, 0.010), (0.115, 0.17, 1.2, 0.022), (0.098, 0.20, 1.2, 0.022), (0.045, 0.295, 1.0, 0.010), (0.006, 0.37, 0, 0))]
        s = [outward(M.skin(rows))]
        for _ in range(2):
            a = rng.uniform(0, 6.28)
            c = np.array([0.20 * math.cos(a), 0.20 * math.sin(a), 0.0])
            s.append(outward(M.spike(c, c * 1.15 + [0, 0, rng.uniform(0.12, 0.18)], 0.10, 6, shoulder=0.05)))
        return M.join(*s)
    return stood(peak, 14, 911, foot=0.56, tall=0.37, size=(0.85, 1.2))


def viaducts():
    """Three viaducts, each going right round and over the next, arch after arch."""
    def round_(r, n, wide, deep):
        s, a = [], np.arange(n * 6) * 2 * math.pi / (n * 6)
        circle = lambda q: np.column_stack([q * np.cos(a), 0 * a, q * np.sin(a)])
        s.append(M.tube(circle(r), 0.030, wide, up=(0, 1, 0), sides=4, closed=True))
        for e in (-1, 1):
            s.append(M.tube(circle(r + 0.028) + [0, e * wide * 0.46, 0], 0.03, 0.012, up=(0, 1, 0), sides=4, closed=True))
        gap = 2 * math.pi / n
        for k in range(n):
            c = k * gap
            o = np.array([math.cos(c), 0, math.sin(c)])
            s.append(M.strut(o * (r - deep), o * (r - 0.01), 0.058, wide * 0.8, up=(0, 1, 0), sides=4))
            s.append(M.strut(o * (r - deep - 0.012), o * (r - deep + 0.012), 0.085, wide, up=(0, 1, 0), sides=4))
            arch = [(c + gap * u, r - 0.028 - (deep * 0.52) * (1 - math.sqrt(max(0, 1 - (2 * u - 1) ** 2)))) for u in np.linspace(0.08, 0.92, 9)]
            s.append(M.tube([(q * math.cos(b), 0, q * math.sin(b)) for b, q in arch], 0.036, wide * 0.8, up=(0, 1, 0), sides=4))
        return M.join(*s)
    turn = lambda s, z: M.place(s, np.column_stack([W.tangent_pair(W.unit(np.array(z, float)))[0], W.unit(np.array(z, float)), np.cross(W.tangent_pair(W.unit(np.array(z, float)))[0], W.unit(np.array(z, float)))]))
    return M.join(turn(round_(0.95, 20, 0.13, 0.22), (0.25, 1, 0.1)), turn(round_(0.70, 14, 0.12, 0.20), (1, 0.15, 0.35)), turn(round_(0.47, 9, 0.11, 0.17), (-0.3, 0.45, 1)))


def bakes():
    """A baker's morning: split loaves, plaits, buns, a pretzel and long sticks, all just out."""
    def loaf():
        rows = [np.array([(x, y, z) for x, z in [(0.10 * k * math.cos(t), 0.085 + (0.115 if math.sin(t) > 0 else 0.085) * k * math.sin(t)) for t in np.arange(12) * math.pi / 6]]) for y, k in ((-0.21, 0.45), (-0.18, 0.86), (-0.08, 1.0), (0.08, 1.0), (0.18, 0.86), (0.21, 0.45))]
        return M.join(outward(M.skin(rows)), *(blade((-0.05, y - 0.03, 0.198), (0.05, y + 0.03, 0.198), 0.018, (0, 0, 0.012), (0, 1, 0), 0.02, 5) for y in (-0.12, -0.04, 0.04, 0.12)))
    t = np.linspace(0, 1, 26)
    plait = M.join(*(M.tube(np.column_stack([0.055 * np.sin(2 * math.pi * (2.0 * t + k / 3)) * (0.4 + 2.4 * t * (1 - t)), 0.46 * (t - 0.5), 0.07 + 0.035 * np.sin(4 * math.pi * (2.0 * t + k / 3))]), 0.085, sides=6, taper=lambda u: 0.45 + 2.2 * u * (1 - u)) for k in range(3)))
    bun = M.join(lathe([(0.09, 0.0), (0.125, 0.03), (0.125, 0.07), (0.08, 0.125), (0.02, 0.14)], 14), *(M.strut((-0.085 * c, -0.085 * s_, 0.128), (0.085 * c, 0.085 * s_, 0.128), 0.026, 0.02, sides=4) for c, s_ in ((1, 0), (0, 1))))
    a = np.linspace(-0.30 * math.pi, 1.30 * math.pi, 26)
    curve = np.column_stack([0.17 * np.cos(a), 0.035 + 0 * a, 0.26 + 0.14 * np.sin(a)])
    ends = [np.array([(e * 0.10, 0.035, 0.147), (e * 0.02, 0.055, 0.20), (-e * 0.06, 0.035 + 0.02 * e, 0.30), (-e * 0.10, 0.045, 0.375)]) for e in (1, -1)]
    pretzel = M.join(M.tube(curve, 0.055, sides=6), *(M.tube(e, 0.045, sides=6) for e in ends))
    stick = M.join(M.tube([(0, 0, 0), (0.006, 0, 0.15), (0, 0, 0.33), (0.006, 0, 0.48)], 0.085, sides=8, taper=lambda u: 0.5 + 2.0 * u * (1 - u)), *(blade((-0.025, 0.040, z), (0.025, 0.040, z + 0.05), 0.012, (0, 0.006, 0), (0, 0, 1), 0.012, 4) for z in (0.10, 0.20, 0.30)))
    kinds = (loaf(), stick, bun, pretzel, plait, bun)
    return stood(lambda i, rng: kinds[i % 6], 22, 913, foot=0.48, tall=0.40, size=(1.05, 1.25))


def sheaves():
    """Sheaves of corn stooked up and tied round the waist, every ear pointing out."""
    def sheaf(i, rng):
        s = [ring(0.052, 0.022, 0.20, 12, 0.03), M.tube([(0.05, 0, 0.20), (0.10, 0.01, 0.17), (0.09, 0.02, 0.12)], 0.012, sides=3)]
        for k in range(17):
            a, r = k * 2.39996, 0.135 * math.sqrt((k + 0.5) / 17)
            o = np.array([math.cos(a), math.sin(a), 0])
            foot, waist, neck = o * r * 0.75, o * r * 0.32 + [0, 0, 0.20], o * r * 1.15 + [0, 0, 0.37]
            tip = o * r * 1.75 + [0, 0, 0.47 - 0.35 * r]
            s.append(M.tube([foot, waist, neck], 0.013, sides=3))
            s.append(outward(M.spike(neck, tip, 0.021, 5, shoulder=0.35)))
        return M.join(*s)
    return stood(sheaf, 21, 915, foot=0.42, tall=0.49, size=(0.95, 1.2))


def cattle():
    """Cows standing out all over, some with their heads down, one or two looking round."""
    def cow(down, look):
        side = lambda x, z: [(x * math.cos(t), z * math.sin(t)) for t in np.arange(8) * math.pi / 4 + math.pi / 8]
        trunk = M.skin([np.array([(u, y, c + v) for u, v in side(x, z)]) for y, x, z, c in ((-0.19, 0.04, 0.05, 0.245), (-0.17, 0.072, 0.085, 0.235), (-0.05, 0.092, 0.095, 0.215), (0.07, 0.08, 0.09, 0.225), (0.14, 0.055, 0.075, 0.245))])
        crest, head = (np.array([0, 0.24, 0.17]), np.array([0, 0.285, 0.07])) if down else (np.array([0.02 * look, 0.215, 0.31]), np.array([0.09 * look, 0.30, 0.285]))
        d = W.unit(head - crest)
        x = W.unit(np.cross(d, (0, 0, 1.0)))
        s = [outward(trunk), M.tube([(0, 0.10, 0.25), crest], 0.10, 0.11, sides=6, taper=lambda u: 1.0 - 0.3 * u), outward(M.spike(crest - d * 0.03, crest + d * 0.13, 0.055, 6, shoulder=0.3)), ball(crest + d * 0.105, (0.030, 0.030, 0.026), 0)]
        for e in (-1, 1):
            up = np.cross(x, d)
            s += [M.tube([crest + x * e * 0.035 + up * 0.02, crest + x * e * 0.085 + up * 0.05, crest + x * e * 0.075 + up * 0.105], 0.018, sides=4, taper=lambda u: 1.2 - 0.9 * u), blade(crest + x * e * 0.04, crest + x * e * 0.115 - d * 0.01, 0.022, (0, 0, 0), up, 0.012, 4)]
            for y, f in ((-0.145, -0.012), (0.105, 0.010)):
                s.append(M.tube([(e * 0.052, y, 0.20), (e * 0.054, y + f, 0.10), (e * 0.052, y, 0.0)], 0.038, sides=5, taper=lambda u: 1.35 - 0.6 * u))
        s += [M.tube([(0, -0.185, 0.29), (0, -0.225, 0.24), (0.01, -0.22, 0.12)], 0.014, sides=3), ball((0.01, -0.22, 0.10), (0.018, 0.018, 0.03), 0), ball((0, -0.09, 0.115), (0.04, 0.045, 0.03), 0)]
        return M.join(*s)
    kinds = (cow(True, 0), cow(False, 0), cow(True, 0), cow(False, 1), cow(False, -1))
    return stood(lambda i, rng: kinds[i % 5], 17, 917, foot=0.50, tall=0.36, size=(1.05, 1.3))


def signposts():
    """Signposts with four arms each, no two agreed about the way."""
    def post(i, rng):
        s = [M.strut((0, 0, 0), (0, 0, 0.50), 0.030, sides=6), ball((0, 0, 0.51), (0.028, 0.028, 0.028), 0), lathe([(0.05, 0.0), (0.045, 0.03), (0.02, 0.05)], 8)]
        a = rng.uniform(0, 6.28)
        for k in range(4):
            a += rng.uniform(1.1, 2.2)
            n, z = rng.uniform(0.17, 0.24), 0.445 - 0.085 * k
            arm = plate([(0.012, z - 0.030), (n - 0.045, z - 0.030), (n, z), (n - 0.045, z + 0.030), (0.012, z + 0.030)], 0, 0.018)
            c, q = math.cos(a), math.sin(a)
            s.append(M.place(arm, np.array([[c, -q, 0], [q, c, 0], [0, 0, 1.0]])))
        return M.join(*s)
    return stood(post, 21, 919, foot=0.40, tall=0.54, size=(0.95, 1.12))


def chairs():
    """Kitchen chairs, ladder backs and stools, as if everybody had stood up at once."""
    leg = lambda x, y, z0, z1, k=0.0: M.strut((x * (1 + k), y * (1 + k), z0), (x, y, z1), 0.024, sides=4)
    def chair(slats):
        s = [box((-0.10, -0.10, 0.19), (0.10, 0.10, 0.215)), *(leg(0.085 * e, 0.085 * f, 0.0, 0.20, 0.12) for e in (-1, 1) for f in (-1, 1)), *(M.strut((-0.088, 0.088 * f, 0.09), (0.088, 0.088 * f, 0.09), 0.015, sides=4) for f in (-1, 1))]
        s += [M.strut((0.088 * e, -0.088, 0.20), (0.088 * e, -0.135, 0.47), 0.024, sides=4) for e in (-1, 1)]
        if slats:
            s += [M.strut((-0.088, -0.095 - 0.045 * u, 0.21 + 0.25 * u), (0.088, -0.095 - 0.045 * u, 0.21 + 0.25 * u), 0.012, 0.042, up=(0, 0, 1), sides=4) for u in (0.30, 0.62, 0.94)]
        else:
            s += [M.strut((x, -0.09, 0.21), (x, -0.13, 0.44), 0.012, sides=4) for x in (-0.05, 0.0, 0.05)] + [M.strut((-0.11, -0.135, 0.455), (0.11, -0.135, 0.455), 0.02, 0.055, up=(0, 0, 1), sides=4)]
        return M.join(*s)
    stool = M.join(lathe([(0.09, 0.24), (0.10, 0.255), (0.09, 0.275)], 14), *(leg(0.055 * math.cos(a), 0.055 * math.sin(a), 0.0, 0.245, 0.75) for a in (spin(k, 3) for k in range(3))), ring(0.075, 0.013, 0.10, 12))
    kinds = (chair(True), chair(False), stool, chair(True), chair(False))
    return stood(lambda i, rng: kinds[i % 5], 21, 921, foot=0.44, tall=0.46, size=(1.0, 1.15))


BELONGINGS = {"Hats": hats, "Books": books, "Gramophones": gramophones, "Luggage": luggage, "Bells": bells, "Peaks": peaks, "Viaducts": viaducts,
              "Bakes": bakes, "Sheaves": sheaves, "Cattle": cattle, "Signposts": signposts, "Chairs": chairs}
