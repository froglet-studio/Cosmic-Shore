"""TWELVE MORE NUCLEI made as those in leadingparts.py are: a troll under his bridge with three goats on it, a centipede and all of its boots, a sheep half way
through being shorn, a cat riding the vacuum cleaner, a flamingo taking the class, an octopus washing up, somebody fishing off the moon, nine mattresses and a pea,
a pig that has got wings, a mole and the lawn, somebody under a parachute with a cow, and a stork on his round."""
from __future__ import annotations

import math

import numpy as np

from . import mesh as M
from .bitparts import shoe
from .celebrities import limb, soft
from .creatures import body, outward
from .curtaincalls import around
from .encores import SIDES, head
from .fairground import walker
from .gatherings import cone
from .household import ball
from .occasions import seated
from .places import lathe, ring
from .processions import lean, still, troop, within
from .regulars import at
from .scenestealers import bird, leafy
from .showstoppers import EAST, floor
from .standins import trunk
from .sundries import flat
from .toybox import box
from .walkons import arms, cat, legs

AHEAD = lean(-90, 0)                                                      # a lathe's axis along y


def disc(r, h, n=14):
    """A plain round plate or drum about z, h either way."""
    return lathe([(r, -h), (r, h)], n)


def dots(q, x, y, h, r=0.014):
    """A pair of eyes."""
    return [ball(q(e * x, y, h), (r,) * 3, 0) for e in SIDES]


def pentacle(r, thick):
    """A star with five points, standing up."""
    return flat([((r if i % 2 == 0 else 0.44 * r) * math.sin(math.pi * i / 5), (r if i % 2 == 0 else 0.44 * r) * math.cos(math.pi * i / 5)) for i in range(10)], thick)


def cheerer(size=1.2, hat="hat"):
    """Somebody with both arms up."""
    return M.join(walker(hat, size), *(M.tube([(e * 0.03, 0, 0.15), (e * 0.085, 0.01, 0.19), (e * 0.075, 0.02, 0.28)], 0.017) for e in SIDES))


def goat(size=1.0, horns=1.0):
    """A goat, looking along y."""
    s = [body([(-0.200, 0.040, 0.050, 0.270), (-0.150, 0.080, 0.090, 0.260), (0, 0.090, 0.100, 0.250), (0.130, 0.078, 0.092, 0.265), (0.180, 0.045, 0.060, 0.290)], 11), M.tube(soft([(0, 0.13, 0.29), (0, 0.21, 0.36), (0, 0.24, 0.43)], 3), 0.095, sides=8, taper=lambda t: 1.1 - 0.3 * t)]
    s += [body([(0.18, 0.030, 0.034, 0.450), (0.23, 0.048, 0.050, 0.450), (0.31, 0.034, 0.034, 0.425), (0.36, 0.022, 0.022, 0.410)], 9), cone((0, 0.325, 0.400), (0, 0.330, 0.315), 0.020, 5), cone((0, -0.19, 0.30), (0, -0.27, 0.36), 0.026, 5)] + dots(lambda *v: np.array(v), 0.040, 0.260, 0.470, 0.012)
    s += [M.tube(soft([(e * 0.022, 0.215, 0.49), (e * 0.036, 0.20, 0.49 + 0.09 * horns), (e * 0.056, 0.11, 0.49 + 0.13 * horns), (e * 0.066, 0.05, 0.49 + 0.06 * horns)], 3), 0.030, sides=6, taper=lambda t: 1.0 - 0.75 * t) for e in SIDES] + [M.tube([(e * 0.040, 0.21, 0.455), (e * 0.095, 0.19, 0.435)], 0.026, 0.012) for e in SIDES]
    return M.join(*s, *(limb([(e * 0.050, y, 0.20), (e * 0.052, y + 0.01, 0.10), (e * 0.052, y, 0.0)], 0.044, 0.3, 6) for e in SIDES for y in (-0.13, 0.11))) * size


def threeofthem():
    """He was told to wait for the big one. He has now seen the big one."""
    z = -0.84; p = at(z); s = []; deck = lambda x: 0.30 + 0.30 * math.cos(0.5 * math.pi * x / 0.92); under = lambda x: math.sqrt(max(0.40 ** 2 - x * x, 0)) + (0.03 if abs(x) < 0.40 else 0)
    # the bridge: one arch of stone, its courses, a parapet with gaps
    xs = np.linspace(-0.80, 0.80, 17); s += [outward(M.skin([np.array([p(x, -0.20, under(x)), p(x, 0.20, under(x)), p(x, 0.20, deck(x)), p(x, -0.20, deck(x))]) for x in xs]))]
    s += [outward(M.skin([np.array([p(r * math.cos(t), y, 0.01 + r * math.sin(t)) for r, t in ((0.400, a + 0.03), (0.485, a + 0.03), (0.485, a + 0.32), (0.400, a + 0.32))]) for y in (0.185, 0.228)])) for a in np.linspace(0, math.pi - 0.35, 9)] + [box((x - 0.052, y - 0.024, deck(x) - 0.02), (x + 0.052, y + 0.024, deck(x) + 0.075)) + p(0, 0, 0) for x in np.linspace(-0.72, 0.72, 11) for y in (-0.178, 0.178)]
    # three goats going over, each bigger than the last
    s += [M.place(goat(k, h), EAST, p(x, 0, deck(x) - 0.004)) for x, k, h in ((0.60, 0.62, 0.4), (0.17, 0.86, 0.9), (-0.42, 1.16, 1.6))] + [ball(p(0.60, 0.075 * e, deck(0.6) + 0.18), (0.02,) * 3, 0) for e in SIDES]
    # the troll in the arch: up to the waist in it, both hands over the edge, a nose, ears, a tooth, hair like a hedge
    t = lambda x, y, h: p(0.02 + x, 0.33 + y, 0.05 + h); s += [ball(t(0, -0.02, 0.10), (0.200, 0.130, 0.170), 2), ball(t(0, 0.03, 0.335), (0.140, 0.125, 0.130), 2), M.place(ball((0, 0, 0), (0.044, 0.080, 0.042), 1), lean(-14, 0), t(0, 0.175, 0.325))] + dots(t, 0.056, 0.135, 0.390, 0.025) + [M.tube([t(e * 0.025, 0.142, 0.415), t(e * 0.095, 0.120, 0.445)], 0.020) for e in SIDES]
    s += [M.tube([t(0.085 * math.cos(a), 0.135 + 0.022 * abs(math.sin(a)), 0.275 + 0.030 * math.sin(a)) for a in np.linspace(math.pi, 0, 7)], 0.014)] + [cone(t(x, 0.145, 0.285), t(x, 0.160, 0.340), 0.014, 4) for x in (-0.050, 0.052)] + [cone(t(e * 0.12, 0.02, 0.345), t(e * 0.27, 0.0, 0.400), 0.040, 6) for e in SIDES] + [M.tube(soft([t(0.08 * math.cos(a), 0.02 + 0.05 * math.sin(a), 0.43), t(0.14 * math.cos(a), 0.03 + 0.09 * math.sin(a), 0.50), t(0.20 * math.cos(a), 0.05 + 0.12 * math.sin(a), 0.475)], 2), 0.034, sides=5, taper=lambda v: 1.0 - 0.8 * v) for a in around(9, 0.2)]
    s += arms(t, 0.095, *(((e * 0.16, 0.02, 0.20), (e * 0.34, 0.12, 0.34), (e * 0.30, -0.105, 0.56)) for e in SIDES)) + [M.tube([t(e * (0.27 + 0.03 * i), -0.09, 0.585), t(e * (0.27 + 0.03 * i), -0.15, 0.615), t(e * (0.27 + 0.03 * i), -0.185, 0.590)], 0.022) for e in SIDES for i in range(3)]
    # the stream, stones, bones, a sign and reeds
    s += [M.tube(soft([p(x, y, 0.028) for y, x in ((-0.60, 0.1 + d), (-0.30, d - 0.02), (0.05, d), (0.34, d + 0.03), (0.62, d - 0.05))], 4), 0.020, 0.014) for d in (-0.27, -0.13, 0.17, 0.30)] + [ball(p(x, y, 0.04), (r, 0.8 * r, 0.6 * r), 1) for x, y, r in ((-0.36, 0.42, 0.070), (0.38, 0.44, 0.080), (0.45, 0.33, 0.05), (-0.40, -0.40, 0.08), (0.36, -0.42, 0.07))]
    s += [M.strut(p(0.48, 0.42, 0), p(0.48, 0.42, 0.36), 0.026), box((0.36, 0.425, 0.24), (0.60, 0.450, 0.37)) + p(0, 0, 0)] + [M.strut(p(0.40 + 0.02 * i, 0.456, 0.335 - 0.030 * i), p(0.56 - 0.03 * i, 0.456, 0.335 - 0.030 * i), 0.010) for i in range(3)] + [M.tube(soft([p(x, y, 0), p(x + 0.01, y, 0.16), p(x + 0.03, y, 0.27)], 2), 0.018, taper=lambda t: 1.0 - 0.6 * t) for x, y in ((-0.44, 0.34), (-0.48, 0.38), (-0.42, 0.40), (0.42, -0.36), (0.47, -0.33))] + floor(z, 0.66)
    rock = M.join(ball((0, 0, 0.05), (0.09, 0.07, 0.06), 1), ball((0.07, 0.02, 0.03), (0.05, 0.05, 0.035), 1)); duck = M.join(ball((0, 0, 0.045), (0.045, 0.080, 0.045), 1), ball((0, 0.060, 0.120), (0.032,) * 3, 1), cone((0, 0.085, 0.118), (0, 0.130, 0.110), 0.014, 4), M.strut((0, 0.05, 0.07), (0, 0.06, 0.11), 0.028)); kid = goat(0.48, 0.3); tuft = M.join(*(cone((0.03 * math.cos(b), 0.03 * math.sin(b), 0), (0.075 * math.cos(b), 0.075 * math.sin(b), 0.13), 0.012, 4) for b in around(6)))
    return still(*s), [troop(lambda k: (kid, tuft, leafy(1.1), kid, duck, rock)[k % 6] * 1.15, 18, 0.92, z, 1.0, 5)]


def wheresthelastone():
    """It was going to pop out for milk. That was on Tuesday."""
    z = -0.84; p = at(z); s = []; n = 21
    # the body: a coil on the floor that gets up at the front; each part of it with a pair of legs, each leg with a boot
    c = soft([(-0.50, -0.30, 0.17), (-0.20, -0.47, 0.17), (0.20, -0.42, 0.17), (0.45, -0.14, 0.17), (0.36, 0.20, 0.17), (0.04, 0.32, 0.18), (-0.22, 0.17, 0.27), (-0.20, -0.02, 0.50), (-0.07, 0.03, 0.74), (0.02, 0.10, 0.90)], 24)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))]); at_ = lambda u: np.array([np.interp(u * d[-1], d, c[:, i]) for i in range(3)])
    for i, u in enumerate(np.linspace(0.0, 0.995, n)):
        o = at_(u); w = at_(min(u + 0.01, 1)) - at_(max(u - 0.01, 0)); w /= np.linalg.norm(w); side = np.cross(w, (0, 0, 1.0)); side /= np.linalg.norm(side); r = 0.098 if i else 0.075
        s += [ball(p(*o), (r,) * 3, 1), M.tube([p(*(o + 0.045 * w + 1.03 * r * (math.cos(t) * side + math.sin(t) * np.cross(side, w)))) for t in around(10)], 0.016, up=w, closed=True)]
        if i < 13:
            for e in SIDES:
                f = o + e * 0.215 * side; f[2] = 0.055; s += [M.tube([p(*(o + e * 0.07 * side)), p(*(o + e * 0.18 * side + np.array([0, 0, 0.015]))), p(*f)], 0.028)]
                if (i, e) != (9, 1): s += [M.place(M.join(shoe((0, 0, 0), 1.15), lathe([(0.026, 0.02), (0.032, 0.085)], 7)), np.column_stack([side, np.array([w[0], w[1], 0]) / math.hypot(w[0], w[1]), (0, 0, 1.0)]), p(f[0], f[1], 0.0))]
        elif i < 19: s += arms(p, 0.030, *((tuple(o + e * 0.07 * side), tuple(o + e * 0.17 * side + np.array([0, 0.05, 0.03])), tuple(o + e * (0.13 + 0.03 * (i % 2)) * side + np.array([0, 0.13, 0.05]))) for e in SIDES))
    # its face: spectacles pushed up, antennae, a frown; the boot that has no fellow held up
    q = lambda x, y, h: p(0.03 + x, 0.14 + y, 0.98 + h); s += [ball(q(0, 0, 0), (0.130, 0.120, 0.125), 2), ball(q(0, 0.125, -0.010), (0.022,) * 3, 1)] + [M.tube([q(e * 0.052 + 0.044 * math.cos(t), 0.118, 0.040 + 0.044 * math.sin(t)) for t in around(12)], 0.012, up=(0, 1.0, 0), closed=True) for e in SIDES] + dots(q, 0.050, 0.110, 0.040, 0.020) + [M.tube([q(0.050 * math.cos(t), 0.112, -0.070 + 0.022 * math.sin(t)) for t in np.linspace(0.2, math.pi - 0.2, 6)], 0.012)]
    s += [M.tube(soft([q(e * 0.05, 0, 0.11), q(e * 0.09, 0.0, 0.22), q(e * 0.17, 0.02, 0.27)], 3), 0.016) for e in SIDES] + [ball(q(e * 0.18, 0.02, 0.275), (0.026,) * 3, 1) for e in SIDES]
    s += [M.strut(q(0.10, 0.02, -0.16), q(0.25, 0.10, -0.02), 0.028), M.place(M.join(shoe((0, 0, 0), 1.9), lathe([(0.044, 0.03), (0.052, 0.15)], 9)), None, q(0.26, 0.10, -0.03))]
    # odd boots in a heap, a shoehorn, boxes
    s += [M.place(M.join(shoe((0, 0, 0), 1.3), lathe([(0.030, 0.02), (0.036, 0.10)], 8)), lean(a, b), p(x, y, h)) for x, y, h, a, b in ((0.02, -0.08, 0.03, 0, 0), (0.12, -0.05, 0.05, 40, 60), (0.06, -0.15, 0.05, -50, 20), (0.16, -0.14, 0.03, 0, 0), (0.09, -0.10, 0.13, 70, -40))]
    s += [box((-0.50, 0.30, h), (-0.30, 0.42, h + 0.075)) + p(0.02 * i, 0, 0) for i, h in enumerate((0.02, 0.115, 0.210))] + [box((-0.51, 0.29, h), (-0.29, 0.43, h + 0.018)) + p(0.02 * i, 0, 0) for i, h in enumerate((0.095, 0.190, 0.285))] + floor(z, 0.68)
    boot = M.join(shoe((0, 0, 0), 2.0), lathe([(0.046, 0.03), (0.056, 0.17)], 9), ring(0.056, 0.016, 0.17, 10)); carton = M.join(box((-0.08, -0.05, 0), (0.08, 0.05, 0.07)), box((-0.086, -0.056, 0.06), (0.086, 0.056, 0.085))); beetle = M.join(ball((0, 0, 0.050), (0.055, 0.080, 0.045), 1), ball((0, 0.085, 0.050), (0.030,) * 3, 1), *(M.tube([(e * 0.04, y, 0.045), (e * 0.090, 1.3 * y, 0.055), (e * 0.105, 1.5 * y, 0)], 0.011) for e in SIDES for y in (-0.05, 0, 0.05))); snail = M.join(body([(-0.10, 0.012, 0.008, 0.012), (0, 0.026, 0.016, 0.016), (0.09, 0.018, 0.016, 0.024)], 7), ball((0, -0.01, 0.075), (0.028, 0.060, 0.060), 2), *(M.strut((e * 0.010, 0.085, 0.035), (e * 0.022, 0.110, 0.085), 0.007) for e in SIDES))
    return still(*s), [troop(lambda k: (boot, beetle, carton, boot, snail)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def woolly(size=1.0, shorn=False):
    """A sheep looking along y, in its wool or out of it."""
    w = [body([(-0.15, 0.035, 0.045, 0.19), (-0.06, 0.060, 0.066, 0.185), (0.06, 0.056, 0.062, 0.185), (0.13, 0.030, 0.040, 0.20)], 9)] if shorn else [ball((0.055 * math.cos(b), y, 0.19 + 0.055 * math.sin(b)), (0.062, 0.062, 0.058), 1) for y in (-0.10, 0.0, 0.10) for b in around(4, 0.8)]
    return M.join(*w, ball((0, 0.185, 0.245), (0.040, 0.062, 0.044), 1), *(M.tube([(e * 0.03, 0.165, 0.265), (e * 0.085, 0.155, 0.245)], 0.026, 0.012) for e in SIDES), *(M.strut((e * 0.045, y, 0.14), (e * 0.045, y, 0), 0.026) for e in SIDES for y in (-0.09, 0.09))) * size


def halfway():
    """Going anywhere nice? he says. She says it depends how this comes out."""
    z = -0.86; p = at(z); s = []
    # her, sat up on a box: one half all wool, the other half none
    q = lambda x, y, h: p(x, 0.12 + y, 0.20 + h); s += [box((-0.26, -0.10, 0), (0.26, 0.34, 0.20)) + p(0, 0, 0)] + [M.strut(p(x, 0.345, 0.03), p(x, 0.345, 0.17), 0.012) for x in (-0.17, -0.06, 0.06, 0.17)]
    s += [M.tube([q(0, 0, 0.02), q(0, 0, 0.12), q(0, -0.01, 0.30), q(0, 0, 0.46), q(0, 0.01, 0.54)], 0.300, 0.270, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.85 + 0.25 * math.sin(2.6 * t) - 0.45 * max(t - 0.7, 0))]
    s += [ball(q(-0.06 - (0.125 + 0.02 * (i % 2)) * math.cos(a), 0.145 * math.sin(a), 0.06 + 0.105 * i), (0.082, 0.082, 0.075), 1) for i in range(5) for a in np.linspace(-1.2, 1.2, 4)] + [ball(q(-0.05, 0.02, 0.86), (0.07, 0.06, 0.05), 1), ball(q(0.02, 0.0, 0.875), (0.055, 0.055, 0.045), 1)]
    s += [ball(q(0, 0.03, 0.72), (0.100, 0.115, 0.130), 2), ball(q(0, 0.115, 0.665), (0.066, 0.070, 0.062), 1)] + dots(q, 0.048, 0.120, 0.765, 0.020) + [M.tube(soft([q(e * 0.08, 0.01, 0.78), q(e * 0.18, 0.02, 0.765), q(e * 0.23, 0.03, 0.70)], 2), 0.062, 0.024) for e in SIDES] + [M.tube([q(e * 0.026 * v, 0.180, 0.640 - 0.016 * v * v) for v in (0, 0.7, 1.4)], 0.010) for e in SIDES]
    s += [limb(soft([q(e * 0.12, 0.06, 0.42), q(e * 0.17, 0.17, 0.33), q(e * 0.09, 0.24, 0.27)], 3), 0.066, 0.3, 8) for e in SIDES] + [limb(soft([q(e * 0.11, 0.09, 0.05), q(e * 0.17, 0.26, 0.07), q(e * 0.18, 0.40, 0.10)], 3), 0.088, 0.35, 8) for e in SIDES] + [ball(q(e * 0.18, 0.415, 0.105), (0.034, 0.030, 0.042), 1) for e in SIDES]
    # the barber behind her: apron, moustache, comb and shears; a mirror held up by a boy
    b = lambda x, y, h: p(0.27 + x, -0.20 + y, h); s += [trunk(b(0, 0, 0.42), b(0, 0.01, 0.80), 0.230, 0.160, 0.05, 13), head(b(-0.01, 0.03, 0.92), 0.088, (-0.3, 0.95, 0)), lathe([(0.140, 0), (0.115, 0.44)], 13) + b(0, 0, 0.0)] + dots(b, 0.034, 0.115, 0.945, 0.013) + [M.tube(soft([b(0, 0.125, 0.885), b(e * 0.05, 0.125, 0.880), b(e * 0.10, 0.10, 0.915)], 3), 0.026, taper=lambda t: 1.0 - 0.7 * t) for e in SIDES] + [M.tube([b(0.088 * math.cos(t), 0.02 + 0.080 * math.sin(t), 0.955) for t in np.linspace(3.3, 6.1, 9)], 0.028)]
    s += arms(b, 0.062, ((-0.11, 0.02, 0.74), (-0.17, 0.16, 0.70), (-0.12, 0.24, 0.80)), ((0.11, 0.02, 0.74), (0.20, 0.14, 0.64), (0.06, 0.32, 0.62))) + [M.strut(b(-0.14, 0.24, 0.80), b(-0.28, 0.26, 0.86), 0.030, 0.012)] + [M.strut(b(-0.15 - 0.02 * i, 0.245, 0.80 + 0.009 * i), b(-0.145 - 0.02 * i, 0.25, 0.765 + 0.009 * i), 0.007) for i in range(7)] + [cone(b(0.05, 0.33, 0.62 + 0.012 * e), b(-0.13, 0.40, 0.64 + 0.030 * e), 0.018, 4) for e in SIDES]
    m = lambda x, y, h: p(-0.46 + x, 0.32 + y, h); s += [M.place(M.join(walker("hat", 1.9)), np.array([[0.7, 0.7, 0], [-0.7, 0.7, 0], [0, 0, 1.0]]), m(0, 0, 0)), M.strut(m(0.03, 0.04, 0.26), m(0.08, 0.06, 0.44), 0.024)] + [M.place(M.join(disc(0.110, 0.012, 18), ring(0.112, 0.026, 0, 18)), np.array([[0.7, 0, 0.7], [-0.7, 0, 0.7], [0, -1.0, 0]]), m(0.10, 0.07, 0.55))]
    # the fleece on the floor, a barber's pole, bottles on a shelf
    s += [ball(p(0.42 + 0.10 * math.cos(a), 0.30 + 0.08 * math.sin(a), h), (0.070, 0.070, 0.045), 1) for h, k in ((0.05, 6), (0.115, 4)) for a in around(k, h * 9)] + [lathe([(0.045, 0), (0.045, 0.75)], 10) + p(-0.46, -0.28, 0.02), ball(p(-0.46, -0.28, 0.83), (0.065,) * 3, 1), lathe([(0.075, 0), (0.055, 0.05)], 11) + p(-0.46, -0.28, 0), M.tube([p(-0.46 + 0.050 * math.cos(9 * t), -0.28 + 0.050 * math.sin(9 * t), 0.08 + 0.66 * t) for t in np.linspace(0, 1, 26)], 0.026)] + floor(z, 0.66)
    tub = M.join(lathe([(0.055, 0), (0.060, 0.12), (0.050, 0.125)], 10), M.strut((0.02, 0, 0.12), (0.045, 0, 0.23), 0.016), M.strut((-0.02, 0, 0.12), (-0.035, 0.01, 0.21), 0.014)); bale = M.join(ball((0, 0, 0.06), (0.085, 0.075, 0.06), 1), ball((0.04, 0.02, 0.12), (0.05,) * 3, 1), ball((-0.04, -0.01, 0.115), (0.05,) * 3, 1))
    return still(*s), [troop(lambda k: (woolly(1.0), woolly(1.0, True), woolly(1.0), bale, woolly(1.0, True), tub)[k % 6] * 1.10, 18, 0.92, z, 1.0, 5)]


def doingthehall():
    """It goes round by itself. He has never told anybody it stops for him."""
    z = -0.86; p = at(z); s = []
    # the machine: a drum with a bumper, wheels, brushes, a light and buttons
    s += [lathe([(0.46, 0.05), (0.52, 0.08), (0.52, 0.19), (0.46, 0.225), (0.02, 0.23)], 32) + p(0, 0, 0), M.tube([p(0.545 * math.cos(t), 0.545 * math.sin(t), 0.135) for t in np.linspace(0.35, math.pi - 0.35, 18)], 0.040, 0.075, up=(0, 0, 1.0)), lathe([(0.08, 0), (0.075, 0.018), (0.004, 0.022)], 16) + p(0, 0.38, 0.228)] + [ball(p(e * 0.16, 0.37, 0.238), (0.024, 0.024, 0.012), 1) for e in SIDES] + [M.place(disc(0.075, 0.028, 14), lean(0, 90), p(e * 0.36, 0, 0.07)) for e in SIDES]
    s += [M.strut(p(e * 0.38, 0.38, 0.05), p(e * 0.38 + 0.15 * math.cos(a), 0.38 + 0.15 * math.sin(a), 0.012), 0.016) for e in SIDES for a in around(5, 0.3)]
    # the cat, sat up on it, looking down on everybody: haunches, chest, paws, stripes, whiskers, tail straight up, a crown of a sort
    q = lambda x, y, h: p(x, -0.06 + y, 0.23 + h); s += [M.tube([q(0, -0.13, 0.03), q(0, -0.12, 0.14), q(0, -0.03, 0.32), q(0, 0.045, 0.48), q(0, 0.06, 0.58)], 0.350, 0.350, up=(1.0, 0, 0), sides=14, taper=lambda t: 0.92 + 0.10 * math.sin(3.1 * t) - 0.50 * t), ball(q(0, 0.09, 0.70), (0.155, 0.140, 0.130), 2), ball(q(0, 0.205, 0.665), (0.072, 0.050, 0.046), 1), ball(q(0, 0.252, 0.685), (0.017, 0.014, 0.012), 0)]
    s += [ball(q(e * 0.150, -0.06, 0.09), (0.090, 0.155, 0.100), 1) for e in SIDES] + [limb(soft([q(e * 0.075, 0.08, 0.36), q(e * 0.085, 0.16, 0.20), q(e * 0.080, 0.17, 0.03)], 3), 0.095, 0.15, 8) for e in SIDES] + [ball(q(e * 0.080, 0.205, 0.028), (0.052, 0.068, 0.030), 1) for e in SIDES] + [cone(q(e * 0.085, 0.075, 0.785), q(e * 0.125, 0.070, 0.935), 0.062, 6) for e in SIDES] + [ball(q(e * 0.062, 0.205, 0.735), (0.030, 0.016, 0.020), 1) for e in SIDES]
    s += [M.tube([q(e * 0.05, 0.225, 0.665 + 0.012 * i), q(e * 0.24, 0.20, 0.650 + 0.040 * i)], 0.007) for e in SIDES for i in (-1, 0, 1)] + [M.tube(soft([q(0, -0.28, 0.05), q(0.02, -0.38, 0.16), q(0, -0.36, 0.42), q(0.05, -0.34, 0.60), q(0.13, -0.33, 0.62)], 4), 0.080, sides=9, taper=lambda t: 1.0 - 0.35 * t)] + [M.tube([q(0.150 * w * math.cos(t), y - 0.150 * w * math.sin(t), h) for t in np.linspace(0.3, math.pi - 0.3, 9)], 0.024) for w, y, h in ((1.12, -0.09, 0.22), (1.00, -0.045, 0.32), (0.87, 0.0, 0.42))]
    s += [lathe([(0.066, 0), (0.070, 0.05), (0.060, 0.045), (0.058, 0)], 12) + q(0, 0.07, 0.820)] + [cone(q(0.064 * math.cos(b), 0.07 + 0.064 * math.sin(b), 0.862), q(0.076 * math.cos(b), 0.07 + 0.076 * math.sin(b), 0.930), 0.020, 4) for b in around(6)]
    # a sock on the way in, crumbs, a dog behind the sofa leg; the flex of something it has eaten
    s += [M.place(M.join(limb([(0, 0, 0), (0, 0.13, 0), (0.09, 0.17, 0)], 0.055, 0.1, 7), ring(0.032, 0.014, 0, 8)), None, p(-0.05, 0.56, 0.035)), M.tube(soft([p(0.30, -0.42, 0.06), p(0.44, -0.54, 0.03), p(0.24, -0.62, 0.03), p(0.02, -0.55, 0.03), p(-0.16, -0.63, 0.03)], 4), 0.018), box((-0.035, -0.02, 0), (0.035, 0.02, 0.05)) + p(-0.20, -0.65, 0.01)] + [M.strut(p(-0.20 + e * 0.015, -0.65, 0.06), p(-0.20 + e * 0.015, -0.65, 0.09), 0.010) for e in SIDES] + [ball(p(0.60 * math.cos(a), 0.60 * math.sin(a), 0.02), (0.016,) * 3, 0) for a in (0.2, 0.5, 0.8, 2.6, 2.9, 5.6)] + floor(z, 0.70)
    mouse = M.join(ball((0, 0, 0.055), (0.040, 0.066, 0.042), 1), ball((0, 0.066, 0.075), (0.028, 0.036, 0.028), 1), *(ball((e * 0.028, 0.050, 0.108), (0.022, 0.007, 0.024), 1) for e in SIDES), M.tube(soft([(0, -0.06, 0.04), (0.03, -0.11, 0.03), (-0.01, -0.16, 0.04)], 2), 0.010)); rider = M.join(lathe([(0.10, 0.01), (0.11, 0.02), (0.11, 0.050), (0.004, 0.058)], 14), mouse * 0.95 + np.array([0, -0.01, 0.045])); sock = M.join(limb([(0, 0, 0.17), (0, 0, 0.05), (0, 0.075, 0.03)], 0.056, 0.0, 7), ring(0.032, 0.016, 0.165, 9)); wool = M.join(ball((0, 0, 0.065), (0.062,) * 3, 1), *(M.tube([(0.066 * math.cos(t) * c, 0.066 * math.sin(t), 0.065 + 0.066 * math.cos(t) * d) for t in around(10)], 0.012, closed=True) for c, d in ((1, 0), (0.3, 0.95), (0.8, -0.6))))
    return still(*s), [troop(lambda k: (rider, sock, rider, wool, cat(1.0))[k % 5] * 1.15, 20, 0.92, z, 1.0, 9)]


def andbreathe():
    """Those who can't do the leg may do the neck."""
    z = -0.86; p = at(z); s = []
    # the flamingo: one leg, a body, a neck in a figure, wings joined over the top
    s += [M.strut(p(0.02, 0, 0.02), p(0.01, 0, 0.27), 0.030, sides=7), ball(p(0.01, 0, 0.28), (0.034,) * 3, 1), M.strut(p(0.01, 0, 0.28), p(0, -0.02, 0.56), 0.032, sides=7)] + [M.tube([p(0.02, 0, 0.022), p(0.02 + 0.14 * math.sin(a), 0.14 * math.cos(a), 0.020)], 0.034, 0.014, up=(0, 0, 1.0)) for a in (-0.6, 0, 0.6, math.pi)]
    s += [M.tube(soft([p(0.03, 0.0, 0.52), p(0.27, 0.10, 0.50), p(0.10, 0.10, 0.36), p(0.04, 0.06, 0.32)], 4), 0.032, sides=7), ball(p(0.265, 0.10, 0.495), (0.032,) * 3, 1), M.place(body([(-0.30, 0.02, 0.03, 0.08), (-0.20, 0.080, 0.070, 0.045), (-0.04, 0.140, 0.135, 0), (0.10, 0.120, 0.120, 0), (0.18, 0.055, 0.060, 0.01)], 13), lean(14, 0), p(0, 0.0, 0.64))]
    s += [M.tube(soft([p(0, 0.16, 0.68), p(0, 0.30, 0.76), p(0, 0.22, 0.92), p(0, 0.12, 1.04), p(0, 0.17, 1.17), p(0, 0.27, 1.15)], 5), 0.072, sides=9, taper=lambda t: 1.15 - 0.4 * t), ball(p(0, 0.285, 1.145), (0.050, 0.062, 0.050), 1), M.tube(soft([p(0, 0.33, 1.135), p(0, 0.40, 1.12), p(0, 0.43, 1.045)], 3), 0.056, sides=7, taper=lambda t: 1.0 - 0.65 * t)] + [M.tube([p(e * 0.030, 0.315 + d, 1.158 - 0.006 * abs(d) / 0.02) for d in (-0.02, 0, 0.02)], 0.010) for e in SIDES] + [M.tube([p(0.054 * math.cos(t), 0.275 + 0.054 * 0.4 * math.sin(t), 1.165 + 0.04 * math.sin(t)) for t in around(12)], 0.018, closed=True)]
    for e in SIDES:
        a = soft([(e * 0.12, -0.03, 0.70), (e * 0.36, -0.05, 0.86), (e * 0.30, -0.05, 1.12), (e * 0.030, -0.05, 1.34)], 4); s += [M.tube([p(*v) for v in a], 0.070, 0.036, sides=8, up=(0, 1.0, 0), taper=lambda t: 1.0 - 0.4 * t)] + [M.place(ball((0, 0, 0), (0.030, 0.014, 0.090), 1), lean(0, -e * (62 - 11 * i)), p(*(a[2 + i] + np.array([e * 0.052, -0.01, -0.045 + 0.012 * i])))) for i in range(8)]
    # a mat, a bell, incense, a roll; four of the class, each doing their best, one down
    s += [box((-0.20, -0.30, 0), (0.24, 0.34, 0.022)) + p(0, 0, 0), M.tube([p(-0.235, y, 0.045) for y in (-0.30, 0.34)], 0.055, sides=9)]
    for x, y, t, ok in ((-0.47, 0.22, 0.10, 1), (0.48, 0.20, -0.16, 1), (0.46, -0.30, 0.24, 1), (-0.44, -0.28, 0, 0)):
        R = lean(0, math.degrees(t)); q = lambda a, b, h, R=R, x=x, y=y: p(x, y, 0) + R @ np.array([a, b, h]) * 0.92; s += [lathe([(0.155, 0), (0.155, 0.014)], 14) + p(x, y, 0.004)]
        if ok: s += [trunk(q(0, 0, 0.27), q(0, 0, 0.47), 0.125, 0.090, 0.18, 10), head(q(0, 0.01, 0.545), 0.056)] + legs(q, 0.060, ((0.02, 0, 0.27), (0.012, 0.02, 0.14), (0, 0, 0.02)), ((-0.035, 0, 0.27), (-0.16, 0.05, 0.22), (-0.03, 0.05, 0.14))) + arms(q, 0.038, *(((e * 0.055, 0, 0.445), (e * 0.135, 0.01, 0.54), (e * 0.018, 0.0, 0.69)) for e in SIDES)) + dots(q, 0.020, 0.052, 0.560, 0.010)
        else: s += [M.place(M.join(trunk((0, 0, 0), (0, 0, 0.20), 0.125, 0.090, 0.18, 10), head((0, 0.01, 0.275), 0.056), *legs(lambda *v: np.array(v), 0.060, *(((e * 0.03, 0, 0), (e * 0.08, 0.12, -0.06), (e * 0.12, 0.08, -0.22)) for e in SIDES)), *arms(lambda *v: np.array(v), 0.038, *(((e * 0.055, 0, 0.17), (e * 0.16, 0.05, 0.19), (e * 0.22, 0.10, 0.27)) for e in SIDES))), lean(-86, 24), p(x, y - 0.04, 0.070))]
    s += floor(z, 0.68)
    roll = M.join(M.place(disc(0.055, 0.12, 12), lean(0, 90), (0, 0, 0.055)), *(M.place(ring(0.057, 0.012, 0, 12), lean(0, 90), (e * 0.06, 0, 0.055)) for e in SIDES)); flam = M.join(M.strut((0, 0, 0), (0, 0, 0.16), 0.012), M.tube([(0, 0, 0.15), (0.07, 0.02, 0.14), (0.01, 0.02, 0.09)], 0.011), ball((0, -0.01, 0.195), (0.040, 0.075, 0.042), 1), M.tube(soft([(0, 0.05, 0.20), (0, 0.10, 0.25), (0, 0.06, 0.31), (0, 0.09, 0.35)], 3), 0.020), ball((0, 0.10, 0.35), (0.018, 0.024, 0.018), 0), cone((0, 0.115, 0.348), (0, 0.145, 0.310), 0.012, 4)); sitting = M.join(seated(None, 1.3), *(M.tube([(e * 0.035, 0.02, 0.13), (e * 0.095, 0.05, 0.10), (e * 0.085, 0.10, 0.06)], 0.018) for e in SIDES)); gong = M.join(*(M.strut((e * 0.09, 0, 0), (e * 0.09, 0, 0.24), 0.016) for e in SIDES), M.strut((-0.11, 0, 0.235), (0.11, 0, 0.235), 0.018), M.place(disc(0.066, 0.008, 14), AHEAD, (0, 0, 0.135)), M.strut((0, 0, 0.23), (0, 0, 0.19), 0.008))
    return still(*s), [troop(lambda k: (flam, sitting, roll, flam, gong)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def plate(r=0.09):
    """A dinner plate, lying down."""
    return lathe([(0.55 * r, 0), (r, 0.16 * r), (r, 0.22 * r), (0.60 * r, 0.10 * r), (0.004, 0.09 * r)], 16)


def handsfull():
    """Many hands, they said, and all looked at the same person."""
    z = -0.86; p = at(z); s = []
    # the sink on its unit, with doors, taps, water and froth
    s += [box((-0.36, 0.06, 0), (0.36, 0.40, 0.30)) + p(0, 0, 0), box((-0.40, 0.03, 0.30), (0.40, 0.09, 0.44)) + p(0, 0, 0), box((-0.40, 0.38, 0.30), (0.40, 0.44, 0.44)) + p(0, 0, 0)] + [box((e * 0.37 - 0.035, 0.085, 0.30), (e * 0.37 + 0.035, 0.385, 0.44)) + p(0, 0, 0) for e in SIDES] + [box((x - 0.15, 0.40, 0.04), (x + 0.15, 0.420, 0.27)) + p(0, 0, 0) for x in (-0.17, 0.17)] + [ball(p(e * 0.05, 0.43, 0.17), (0.018,) * 3, 1) for e in SIDES]
    s += [ball(p(x, y, 0.42 + 0.02 * (i % 3)), (0.055 + 0.012 * (i % 2),) * 3, 1) for i, (x, y) in enumerate(((-0.26, 0.17), (-0.15, 0.28), (-0.05, 0.17), (0.06, 0.29), (0.16, 0.18), (0.26, 0.28), (-0.27, 0.32), (0.02, 0.23)))] + [ball(p(x, y, h), (r,) * 3, 1) for x, y, h, r in ((-0.12, 0.33, 0.60, 0.024), (0.20, 0.36, 0.56, 0.030), (0.10, 0.40, 0.68, 0.020))]
    # the octopus behind it: head, brow, a cap, eyes that have had enough
    o = lambda x, y, h: p(x, -0.16 + y, h); s += [M.tube([o(0, 0.05, 0.40), o(0, 0.05, 0.54), o(0, 0.02, 0.70), o(0, -0.05, 0.90), o(0, -0.11, 1.03)], 0.400, 0.360, up=(1.0, 0, 0), sides=16, taper=lambda t: 0.70 + 0.35 * math.sin(3.0 * t) - 0.10 * t), ball(o(0, -0.12, 1.02), (0.115, 0.115, 0.085), 2)] + [ball(o(e * 0.100, 0.165, 0.660), (0.052, 0.040, 0.050), 1) for e in SIDES] + [M.tube([o(e * 0.045, 0.200, 0.695), o(e * 0.100, 0.212, 0.690), o(e * 0.155, 0.180, 0.700)], 0.026) for e in SIDES] + [M.tube([o(0.045 * math.cos(t), 0.205, 0.535 + 0.022 * math.sin(t)) for t in np.linspace(0.1, math.pi - 0.1, 7)], 0.014)]
    # eight arms, and something in every one of them
    ends = (((-0.17, 0.07, 0.44), (-0.44, 0.10, 0.62), (-0.60, 0.16, 0.86), (-0.52, 0.18, 1.02)), ((0.17, 0.07, 0.44), (0.44, 0.10, 0.60), (0.62, 0.14, 0.82), (0.54, 0.16, 1.00)), ((-0.15, 0.10, 0.42), (-0.34, 0.24, 0.56), (-0.30, 0.38, 0.72), (-0.18, 0.40, 0.76)), ((0.15, 0.10, 0.42), (0.32, 0.24, 0.55), (0.30, 0.38, 0.52), (0.17, 0.42, 0.50)), ((-0.16, 0.0, 0.42), (-0.46, -0.02, 0.44), (-0.60, 0.10, 0.36), (-0.56, 0.24, 0.30)), ((0.16, 0.0, 0.42), (0.46, -0.02, 0.44), (0.62, 0.08, 0.38), (0.60, 0.22, 0.34)), ((-0.12, -0.08, 0.42), (-0.34, -0.22, 0.28), (-0.50, -0.20, 0.08), (-0.60, -0.08, 0.05)), ((0.12, -0.08, 0.42), (0.34, -0.22, 0.28), (0.50, -0.20, 0.08), (0.60, -0.08, 0.05)))
    s += [M.tube(soft([o(*v) for v in e], 5), 0.100, sides=9, taper=lambda t: 1.1 - 0.72 * t) for e in ends]
    s += [M.place(plate(0.130), lean(-72, 0), o(-0.50, 0.20, 1.06)), M.place(plate(0.115), lean(-60, 20), o(-0.15, 0.43, 0.78)), lathe([(0.020, 0), (0.024, 0.10), (0.072, 0.11), (0.066, 0.20), (0.004, 0.21)], 11) + o(0.54, 0.17, 1.00), M.strut(o(0.17, 0.43, 0.50), o(0.02, 0.45, 0.62), 0.020), M.tube([o(0.03, 0.45, 0.61), o(-0.03, 0.455, 0.655)], 0.066, sides=8)]
    s += [M.tube([o(-0.56 + 0.10 * u, 0.25 + 0.015 * math.sin(5 * u), h) for u in np.linspace(-1, 1, 7)], 0.012, 0.20, up=(0, 0, 1.0)) for h in (0.21,)] + [lathe([(0.10, 0), (0.125, 0.07), (0.112, 0.07), (0.004, 0.02)], 15) + o(0.60, 0.26, 0.32), M.strut(o(0.70, 0.30, 0.375), o(0.86, 0.38, 0.385), 0.024)]
    s += [M.tube(soft([p(e * 0.05, 0.05, 0.44), p(e * 0.05, 0.05, 0.52), p(e * 0.04, 0.14, 0.53), p(e * 0.04, 0.16, 0.50)], 3), 0.026) for e in SIDES] + [M.strut(p(e * 0.05 - 0.03, 0.05, 0.54), p(e * 0.05 + 0.03, 0.05, 0.54), 0.014) for e in SIDES]
    # what is done and what is still to do
    s += [plate(0.115) + p(-0.50 + 0.010 * math.sin(2.0 * i), 0.36, 0.02 + 0.026 * i) for i in range(6)] + [plate(0.105 - 0.002 * i) + p(0.50 + 0.022 * math.sin(1.3 * i), 0.36 + 0.012 * math.cos(1.7 * i), 0.02 + 0.026 * i) for i in range(11)] + floor(z, 0.68)
    pile = M.join(*(plate(0.082) + np.array([0.008 * math.sin(2 * i), 0, 0.022 * i]) for i in range(4))); mug = M.join(lathe([(0.045, 0), (0.050, 0.10), (0.042, 0.10), (0.004, 0.012)], 10), M.tube([(0.048, 0, 0.080), (0.090, 0, 0.070), (0.085, 0, 0.030), (0.048, 0, 0.022)], 0.013)); crab = M.join(ball((0, 0, 0.055), (0.066, 0.045, 0.034), 1), *(M.tube([(e * 0.05, y, 0.05), (e * 0.100, y * 1.4, 0.06), (e * 0.120, y * 1.6, 0)], 0.012) for e in SIDES for y in (-0.03, 0, 0.03)), *(M.tube([(e * 0.05, 0.03, 0.06), (e * 0.09, 0.05, 0.12), (e * 0.045, 0.05, 0.17)], 0.024) for e in SIDES), M.place(plate(0.066), None, (0, 0.05, 0.18))); spoon = M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.013), ball((0, 0, 0.205), (0.030, 0.012, 0.045), 1)); suds = M.join(*(ball((0.05 * math.cos(b), 0.05 * math.sin(b), 0.04 + 0.03 * (i % 2)), (0.040,) * 3, 1) for i, b in enumerate(around(4))))
    return still(*s), [troop(lambda k: (pile, crab, mug, suds, spoon, crab)[k % 6] * 1.15, 18, 0.92, z, 1.0, 5)]


def goodspot():
    """You want to be out here about four, before it gets light."""
    z = -0.90; p = at(z); s = []; o = p(0, 0, 0.92); R = 0.70
    # the moon, new, with a face to it; somebody on the bottom of it with a rod
    a = np.linspace(0.42 * math.pi, 1.68 * math.pi, 25); f = lambda t: math.sin(math.pi * t) ** 0.72; mid = lambda t: R * (1 - 0.215 * f(t))
    s += [M.tube([o + np.array([mid(t) * math.cos(b), 0, mid(t) * math.sin(b)]) for t, b in zip(np.linspace(0, 1, 25), a)], 0.150, 0.315, up=lambda v: (v - o), sides=12, taper=lambda t: max(f(t), 0.03))]
    m = lambda b, d, y: o + np.array([(R * 0.785 + d) * math.cos(b), y, (R * 0.785 + d) * math.sin(b)]); s += [M.tube(soft([m(2.86, -0.10, 0.050), m(3.05, -0.20, 0.018), m(3.20, -0.105, 0.045)], 3), 0.045)] + [ball(m(2.72, -0.06, e * 0.080), (0.024, 0.014, 0.030), 1) for e in SIDES] + [M.tube([m(3.36 + 0.10 * u, -0.05 - 0.05 * u * u, e * 0.082) for u in (-1, -0.4, 0.4, 1)], 0.014) for e in SIDES]
    k = o + np.array([0.05, 0, -0.415]); q = lambda x, y, h: k + np.array([x, y, h]); s += [trunk(q(-0.01, 0, 0.03), q(-0.04, 0, 0.27), 0.120, 0.150, 0.15, 11), head(q(-0.03, 0, 0.360), 0.070, (1.0, 0, 0)), M.place(M.join(lathe([(0.125, 0), (0.120, 0.012), (0.066, 0.016), (0.056, 0.075), (0.004, 0.085)], 13)), lean(0, 8), q(-0.035, 0, 0.395))] + arms(q, 0.045, *(((-0.03, e * 0.07, 0.24), (0.06, e * 0.09, 0.16), (0.14, e * 0.018, 0.20)) for e in SIDES)) + legs(q, 0.066, *(((0.0, e * 0.04, 0.05), (0.15, e * 0.06, 0.09), (0.21, e * 0.05, -0.06 - 0.04 * e)) for e in SIDES))
    s += [ball(q(0.235, e * 0.05, -0.085 - 0.04 * e), (0.050, 0.028, 0.024), 1) for e in SIDES] + [M.tube(soft([q(0.08, 0, 0.17), q(0.30, 0, 0.33), q(0.50, 0, 0.42), q(0.62, 0, 0.40)], 4), 0.018, taper=lambda t: 1.1 - 0.7 * t), M.strut(q(0.62, 0, 0.40), q(0.62, 0, -0.02), 0.009), pentacle(0.105, 0.036) + q(0.62, 0, -0.115), M.place(disc(0.030, 0.012, 10), AHEAD, q(0.14, -0.03, 0.18))]
    s += [ring(0.055, 0.014, 0, 12) + q(-0.20, 0, 0.10)] + [lathe([(0.044, 0), (0.055, 0.10), (0.046, 0.10), (0.004, 0.02)], 11) + q(-0.20, 0, 0.0), pentacle(0.044, 0.020) + q(-0.215, 0, 0.115), pentacle(0.040, 0.020) + q(-0.175, 0.01, 0.125)] + [cat(1.05) + q(-0.33, 0, 0.115)]
    # stars nobody has caught, on their threads from the top; under it all, a hill with a village asleep
    s += [ball(p(0.50 * math.cos(b), 0.34 * math.sin(b), 0.07), (0.170, 0.150, 0.085), 1) for b in around(8)] + [ball(p(0, 0, 0.09), (0.30, 0.24, 0.10), 2)] + [outward(M.skin([np.array([p(x - w, y0, 0.12), p(x + w, y0, 0.12), p(x + w, y0, 0.23), p(x, y0, 0.33), p(x - w, y0, 0.23)]) for y0 in (y - 0.07, y + 0.07)])) for x, y, w in ((0.30, 0.18, 0.065), (0.46, -0.05, 0.060), (-0.30, 0.22, 0.065), (0.24, -0.22, 0.060), (-0.36, -0.18, 0.060))] + [box((0.0, 0.18, 0.12), (0.09, 0.27, 0.34)) + p(0, 0, 0), cone(p(0.045, 0.225, 0.34), p(0.045, 0.225, 0.52), 0.070, 4)]
    s += [ring(0.94, 0.013, z, 60)]
    star = M.join(pentacle(0.105, 0.034) + np.array([0, 0, 0.125]), ball((0, 0, 0.125), (0.036, 0.030, 0.036), 1)); puff = M.join(*(ball((x, 0.0, h), (r, 0.8 * r, 0.8 * r), 1) for x, h, r in ((-0.08, 0.06, 0.05), (0, 0.08, 0.07), (0.08, 0.06, 0.05)))); owl = M.join(ball((0, 0, 0.115), (0.052, 0.046, 0.075), 1), ball((0, 0.005, 0.200), (0.048, 0.042, 0.040), 1), *(cone((e * 0.028, 0, 0.225), (e * 0.044, 0, 0.275), 0.014, 4) for e in SIDES), *(ball((e * 0.020, 0.040, 0.205), (0.014,) * 3, 0) for e in SIDES)); fir = M.join(M.strut((0, 0, 0), (0, 0, 0.06), 0.030, sides=6), *(lathe([(0.085 - 0.022 * j, 0.05 + 0.065 * j), (0.004, 0.15 + 0.065 * j)], 8) for j in range(3)))
    return still(*s), [troop(lambda k: (star, puff, star, owl, fir)[k % 5] * 1.12, 20, 0.92, z, 1.0, 4)]


def nineofthem():
    """She has not slept. She would like to speak to whoever does the vegetables."""
    z = -0.88; p = at(z); s = []
    # the bed, its four posts with knobs on, the pea, and what has been put on top of the pea
    s += [M.strut(p(e * 0.40, f * 0.27, 0), p(e * 0.40, f * 0.27, 1.28), 0.046, sides=8) for e in SIDES for f in SIDES] + [ball(p(e * 0.40, f * 0.27, 1.31), (0.044,) * 3, 1) for e in SIDES for f in SIDES] + [M.strut(p(e * 0.40, -0.27, 0.12), p(e * 0.40, 0.27, 0.12), 0.040, 0.07, up=(0, 0, 1.0)) for e in SIDES] + [M.strut(p(-0.40, f * 0.27, 0.12), p(0.40, f * 0.27, 0.12), 0.040, 0.07, up=(0, 0, 1.0)) for f in SIDES]
    s += [ball(p(0.0, 0.285, 0.190), (0.034,) * 3, 1)] + [ball(p(0, 0, 0.17), (0.36, 0.24, 0.02), 1)]
    for i in range(9):
        dx, dy, h = 0.020 * math.sin(2.1 * i), 0.014 * math.cos(1.6 * i), 0.215 + 0.088 * i; r = 0.036; bow = 0.030 * math.exp(-0.35 * i)
        s += [outward(M.skin([np.array([p(x + dx, y * w + dy, h + r * u + bow * math.cos(0.5 * math.pi * x / 0.37)) for y, u in ((-0.245, -0.7), (0.245, -0.7), (0.265, 0), (0.245, 0.7), (-0.245, 0.7), (-0.265, 0))]) for x, w in ((-0.36, 0.95), (-0.34, 1.0), (-0.17, 1.0), (0, 1.0), (0.17, 1.0), (0.34, 1.0), (0.36, 0.95))]))] + ([M.tube([p(x + dx, 0.272 + dy, h + bow * math.cos(0.5 * math.pi * x / 0.37) + 0.016 * (-1) ** j) for j, x in enumerate(np.linspace(-0.33, 0.33, 12))], 0.009)] if i % 2 else [ball(p(x + dx, 0.268 + dy, h + bow * math.cos(0.5 * math.pi * x / 0.37)), (0.013,) * 3, 0) for x in np.linspace(-0.27, 0.27, 5)])
    # her, sitting up in it with her hair down and her crown on, a candle, two pillows; a frog on a post
    q = lambda x, y, h: p(-0.10 + x, 0.02 + y, 0.985 + h); s += [trunk(q(0, 0, 0.0), q(0, 0, 0.25), 0.150, 0.110, 0.22, 12), head(q(0, 0.01, 0.335), 0.072), lathe([(0.050, 0), (0.054, 0.03), (0.046, 0.03), (0.044, 0)], 10) + q(0, 0.0, 0.395)] + [cone(q(0.049 * math.cos(b), 0.049 * math.sin(b), 0.420), q(0.056 * math.cos(b), 0.056 * math.sin(b), 0.470), 0.014, 4) for b in around(6)] + dots(q, 0.026, 0.068, 0.350, 0.012) + [M.tube(soft([q(e * (0.04 + 0.012 * i), -0.03, 0.39), q(e * (0.085 + 0.012 * i), -0.04, 0.30), q(e * (0.080 + 0.03 * i), -0.05, 0.14)], 3), 0.040, taper=lambda t: 1.0 - 0.6 * t) for e in SIDES for i in range(2)]
    s += arms(q, 0.044, ((-0.06, 0, 0.22), (-0.14, 0.07, 0.24), (-0.05, 0.08, 0.31)), ((0.06, 0, 0.22), (0.16, 0.05, 0.14), (0.24, 0.10, 0.19))) + [M.tube(soft([q(0.05, 0.02, 0.03), q(0.20, 0.03, 0.065), q(0.40, 0.03, 0.035)], 4), 0.33, 0.060, up=(0, 0, 1.0), sides=9), ball(q(-0.15, -0.04, 0.045), (0.105, 0.170, 0.048), 1), ball(q(-0.18, -0.06, 0.11), (0.075, 0.140, 0.055), 1)] + [lathe([(0.044, 0), (0.048, 0.010), (0.014, 0.014), (0.012, 0.085), (0.004, 0.088)], 10) + q(0.24, 0.10, 0.20), cone(q(0.24, 0.10, 0.285), q(0.24, 0.10, 0.335), 0.012, 5)]
    s += [M.strut(p(0.62, y, 0.0), p(0.42, y, 0.98), 0.024) for y in (-0.10, 0.10)] + [M.strut(p(0.62 - 0.20 * t, -0.10, 0.98 * t), p(0.62 - 0.20 * t, 0.10, 0.98 * t), 0.018) for t in np.linspace(0.08, 0.94, 9)] + [M.join(lathe([(0.05, 0), (0.06, 0.09), (0.052, 0.09), (0.004, 0.02)], 10), M.tube([(0.055, 0, 0.07), (0.10, 0, 0.06), (0.055, 0, 0.02)], 0.012)) + p(-0.10, 0.46, 0.01)] + [ball(p(-0.52 + e * 0.045, 0.24, 0.035), (0.034, 0.066, 0.030), 1) for e in SIDES] + floor(z, 0.66)
    pod = M.join(M.tube(soft([(-0.13, 0, 0.09), (-0.05, 0, 0.045), (0.05, 0, 0.045), (0.13, 0, 0.09)], 3), 0.060, 0.030, up=(0, 1.0, 0), sides=7, taper=lambda t: 0.3 + 0.9 * math.sin(math.pi * t)), *(ball((x, 0.012, 0.070), (0.026,) * 3, 1) for x in (-0.055, 0, 0.055))); maid = M.join(walker("hat", 1.2), ball((0, 0.055, 0.21), (0.080, 0.040, 0.045), 1)); mat = M.join(walker(None, 1.2), box((-0.13, -0.07, 0.27), (0.13, 0.07, 0.315)), *(M.strut((e * 0.03, 0, 0.16), (e * 0.07, 0, 0.27), 0.016) for e in SIDES)); candle = M.join(lathe([(0.052, 0), (0.056, 0.012), (0.018, 0.018), (0.016, 0.14), (0.004, 0.145)], 9), cone((0, 0, 0.14), (0, 0, 0.215), 0.016, 5)); pillow = M.join(ball((0, 0, 0.040), (0.095, 0.060, 0.040), 1), ball((0.01, 0, 0.105), (0.085, 0.056, 0.036), 1))
    return still(*s), [troop(lambda k: (pod, maid, candle, mat, pillow)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def wing(e, w0, span, q, up=0.45, n=7):
    """One feathered wing from w0, e the side it is on: an arm, long feathers and short ones over them."""
    a = soft([w0, (w0[0] + e * 0.42 * span, w0[1] + 0.05, w0[2] + up * span * 0.75), (w0[0] + e * span, w0[1] - 0.04, w0[2] + up * span)], 6); s = [M.tube([q(*v) for v in a], 0.085, 0.060, sides=8, up=(0, 0, 1.0), taper=lambda t: 1.0 - 0.55 * t)]
    for k, (m, l, w) in enumerate(((n, 0.44, 0.080), (n, 0.24, 0.075))):
        for i, t in enumerate(np.linspace(0.10, 1.0, m)):
            o = a[int(round(t * (len(a) - 1)))]; d = np.array([e * (0.15 + 0.62 * t * t), -1.0 + 0.25 * t, -0.18 + 0.10 * t]); d /= np.linalg.norm(d); g = l * span * (0.85 + 0.45 * math.sin(2.2 * t)); s += [M.tube([q(*(o + d * g * u + np.array([0, 0, 0.022 * k]))) for u in (0, 0.4, 0.8, 1.0)], w * span * 1.7, 0.016, up=(0, 0, 1.0), sides=6, taper=lambda v: 0.75 + 0.5 * v - 0.95 * max(v - 0.6, 0) * 2.0)]
    return s


def theysaidwhen():
    """A great many people have a great many things to do today."""
    z = -0.86; p = at(z); s = []; q = lambda x, y, h: p(x, y, 0.78 + h)
    # the pig, going up a little: barrel, snout, ears back, goggles, a tail with a curl in it, trotters out like a diver
    s += [M.place(body([(-0.36, 0.05, 0.06, 0.02), (-0.30, 0.150, 0.160, 0.01), (-0.14, 0.205, 0.205, 0), (0.06, 0.200, 0.200, 0), (0.22, 0.165, 0.170, 0.01), (0.30, 0.10, 0.11, 0.02)], 16), None, q(0, 0, 0)), ball(q(0, 0.36, 0.06), (0.150, 0.140, 0.140), 2), M.place(M.join(disc(0.070, 0.045, 13), *(ball((e * 0.026, 0, 0.048), (0.014, 0.018, 0.008), 1) for e in SIDES)), AHEAD, q(0, 0.50, 0.035))]
    s += [M.tube([q(e * 0.060 + 0.046 * math.cos(t), 0.478 - 0.10 * abs(0.060 + e * 0.046 * math.cos(t)), 0.130 + 0.046 * math.sin(t)) for t in around(12)], 0.018, up=(0, 1.0, 0), closed=True) for e in SIDES] + [M.tube([q(0.150 * math.sin(t), 0.36 + 0.120 * math.cos(t), 0.135) for t in np.linspace(0.75, 2 * math.pi - 0.75, 12)], 0.026)] + [cone(q(e * 0.075, 0.31, 0.170), q(e * 0.125, 0.18, 0.285), 0.058, 5) for e in SIDES] + [M.tube([q(0.075 * math.cos(t), 0.475 - 0.02 * abs(math.cos(t)), -0.035 - 0.026 * math.sin(t)) for t in np.linspace(0.2, math.pi - 0.2, 7)], 0.013)]
    s += [M.tube([q(0.040 * math.sin(9 * t), -0.37 - 0.14 * t, 0.05 + 0.040 * math.cos(9 * t)) for t in np.linspace(0, 1, 14)], 0.024)] + [limb(soft([q(e * 0.11, 0.20, -0.12), q(e * 0.13, 0.36, -0.17), q(e * 0.12, 0.52, -0.13)], 3), 0.090, 0.35, 8) for e in SIDES] + [limb(soft([q(e * 0.11, -0.22, -0.11), q(e * 0.13, -0.38, -0.16), q(e * 0.13, -0.54, -0.13)], 3), 0.100, 0.4, 8) for e in SIDES] + [ball(q(e * x, y, h), (0.034, 0.042, 0.034), 1) for e in SIDES for x, y, h in ((0.12, 0.535, -0.13), (0.13, -0.555, -0.128))]
    for e in SIDES: s += wing(e, (e * 0.12, 0.10, 0.15), 0.66, q)
    # the farm it has left: a barn, a sty with nobody in it, a fence, a tree, and a pole to hold it by
    s += [M.strut(p(0, -0.05, 0.02), q(0, -0.05, -0.19), 0.016), outward(M.skin([np.array([p(-0.42, y, 0.02), p(-0.14, y, 0.02), p(-0.14, y, 0.18), p(-0.19, y, 0.27), p(-0.28, y, 0.32), p(-0.37, y, 0.27), p(-0.42, y, 0.18)]) for y in (-0.42, -0.10)])), box((-0.33, -0.105, 0.02), (-0.23, -0.085, 0.15)) + p(0, 0, 0)] + [M.strut(p(-0.33, -0.08, a), p(-0.23, -0.08, b), 0.010) for a, b in ((0.02, 0.15), (0.15, 0.02))] + [box((0.16, -0.36, 0.02), (0.36, -0.20, 0.10)) + p(0, 0, 0), M.tube([p(0.26 + 0.11 * math.cos(t), -0.28, 0.10 + 0.08 * math.sin(t)) for t in np.linspace(0, math.pi, 7)], 0.17, 0.014, up=(0, 1.0, 0))]
    s += [M.strut(p(0.52 * math.cos(b), 0.52 * math.sin(b), 0), p(0.52 * math.cos(b), 0.52 * math.sin(b), 0.13), 0.022) for b in np.linspace(-0.8, 2.6, 13)] + [M.tube([p(0.52 * math.cos(b), 0.52 * math.sin(b), h) for b in np.linspace(-0.8, 2.6, 22)], 0.013) for h in (0.06, 0.105)] + [leafy(1.15) + p(0.30, 0.22, 0.01), M.place(walker("hat", 1.5), None, p(-0.18, 0.18, 0.01)), M.tube([p(-0.13, 0.18, 0.24), p(-0.06, 0.20, 0.30), p(0.0, 0.20, 0.39)], 0.022)] + floor(z, 0.66)
    pig = M.join(body([(-0.10, 0.030, 0.036, 0.105), (0, 0.060, 0.060, 0.100), (0.09, 0.044, 0.046, 0.105)], 9), ball((0, 0.115, 0.125), (0.040, 0.042, 0.038), 1), M.place(disc(0.018, 0.012, 8), AHEAD, (0, 0.160, 0.118)), *(cone((e * 0.022, 0.105, 0.150), (e * 0.036, 0.120, 0.185), 0.014, 4) for e in SIDES), *(M.strut((e * 0.032, y, 0.07), (e * 0.032, y, 0), 0.022) for e in SIDES for y in (-0.06, 0.06)), M.tube([(0.012 * math.sin(8 * t), -0.10 - 0.05 * t, 0.12 + 0.012 * math.cos(8 * t)) for t in np.linspace(0, 1, 8)], 0.008)); winged = M.join(pig, *(flat([(e * 0.02, 0.02), (e * 0.10, 0.10), (e * 0.17, 0.10), (e * 0.13, 0.03), (e * 0.07, -0.01)], 0.030) + np.array([0, 0, 0.14]) for e in SIDES)); hen = M.join(bird(1.4), cone((0, 0.07, 0.17), (0, 0.06, 0.21), 0.016, 4))
    return still(*s), [troop(lambda k: (cheerer(), pig, hen, cheerer(1.2, None), pig)[k % 5] * 1.12, 20, 0.92, z, 1.0, 5), troop(lambda k: winged * 1.1, 5, 0.74, 0.40, 1.0, -9, lean(8, 5), hop=0.03)]


def notthatone():
    """The lawn was his father's. So was the mole."""
    z = -0.84; p = at(z); s = []; g = lambda x, y: 0.20 * (1 - (x * x + y * y) / 0.60 ** 2)
    hill = lambda x, y, r: [lathe([(r, -0.03), (0.86 * r, 0.10 * r), (0.62 * r, 0.42 * r), (0.40 * r, 0.62 * r), (0.30 * r, 0.52 * r), (0.004, 0.50 * r)], 14) + p(x, y, g(x, y))] + [ball(p(x + 0.9 * r * math.cos(b), y + 0.9 * r * math.sin(b), g(x, y) + 0.02), (0.18 * r,) * 3, 0) for b in around(5, 9 * x)]
    # the lawn, in stripes; seven hills
    s += [lathe([(0.62, 0), (0.56, 0.035), (0.42, 0.110), (0.24, 0.170), (0.004, 0.200)], 30) + p(0, 0, 0)] + [M.tube([p(x, y, g(x, y) + 0.004) for y in np.linspace(-math.sqrt(0.30 - x * x), math.sqrt(0.30 - x * x), 9)], 0.060, 0.012, up=(0, 0, 1.0)) for x in np.linspace(-0.48, 0.48, 7)]
    for x, y, r in ((0.16, 0.24, 0.215), (-0.40, 0.26, 0.120), (0.44, -0.06, 0.120), (-0.06, -0.46, 0.120), (0.34, -0.36, 0.110), (-0.48, -0.10, 0.11), (-0.12, 0.50, 0.10)): s += hill(x, y, r)
    # the mole: velvet, hard hat with a lamp, spectacles, hands like spades, a flask
    m = lambda x, y, h: p(0.16 + x, 0.24 + y, g(0.16, 0.24) + 0.10 + h); s += [M.tube([m(0, 0, 0), m(0, 0, 0.14), m(0, 0.01, 0.28), m(0, 0.03, 0.40)], 0.240, sides=14, taper=lambda t: 1.0 + 0.10 * math.sin(3 * t) - 0.18 * t), ball(m(0, 0.035, 0.41), (0.110, 0.115, 0.100), 2), cone(m(0, 0.10, 0.40), m(0, 0.245, 0.375), 0.062, 9), ball(m(0, 0.245, 0.375), (0.026,) * 3, 1)] + [M.tube([m(e * 0.046 + 0.036 * math.cos(t), 0.150, 0.445 + 0.036 * math.sin(t)) for t in around(11)], 0.012, up=(0, 1.0, 0), closed=True) for e in SIDES] + dots(m, 0.044, 0.140, 0.445, 0.013)
    s += [M.place(M.join(lathe([(0.150, 0), (0.146, 0.014), (0.112, 0.018), (0.102, 0.075), (0.060, 0.115), (0.004, 0.125)], 15), M.tube([(0, 0.112 * math.cos(t), 0.02 + 0.112 * math.sin(t)) for t in np.linspace(0.1, math.pi - 0.1, 9)], 0.024)), lean(-6, 0), m(0, 0.02, 0.475)), M.place(M.join(disc(0.034, 0.020, 10)), AHEAD, m(0, 0.135, 0.545))]
    for e in SIDES: s += [limb(soft([m(e * 0.10, 0.02, 0.28), m(e * 0.20, 0.09, 0.27), m(e * 0.23, 0.13, 0.35)], 3), 0.080, 0.1, 8), M.place(ball((0, 0, 0), (0.066, 0.024, 0.060), 1), lean(0, e * 14), m(e * 0.24, 0.135, 0.390))] + [cone(m(e * (0.19 + 0.026 * i), 0.140, 0.425), m(e * (0.175 + 0.036 * i), 0.155, 0.505), 0.014, 4) for i in range(5)] + [M.tube([m(e * 0.03, 0.20, 0.375), m(e * 0.13, 0.20, 0.375 + 0.02 * i)], 0.006) for i in (-1, 1)]
    # him, behind it, with a mallet up, looking at another hill altogether; his slippers; a sign, a hose
    b = lambda x, y, h: p(-0.27 + x, -0.10 + y, g(-0.27, -0.10) + h); s += [trunk(b(0, 0, 0.34), b(0, 0.0, 0.70), 0.210, 0.150, 0.02, 13), head(b(-0.02, 0.01, 0.815), 0.086, (-0.85, 0.5, 0)), M.place(lathe([(0.105, 0), (0.090, 0.05), (0.004, 0.075)], 12), lean(0, -8), b(-0.01, 0, 0.860))] + legs(b, 0.094, *(((e * 0.055, 0, 0.36), (e * 0.075, 0.03, 0.19), (e * 0.080, 0, 0.03)) for e in SIDES)) + [shoe(b(e * 0.080, 0.0, -0.01), 1.4) for e in SIDES] + arms(b, 0.062, *(((e * 0.10, 0, 0.64), (e * 0.15, -0.02, 0.82), (e * 0.030 + 0.03, 0.0, 1.00)) for e in SIDES))
    s += [M.strut(b(0.02, 0, 0.92), b(0.13, 0.0, 1.26), 0.030, sides=7), M.place(disc(0.082, 0.125, 15), lean(0, 90 + 18), b(0.135, 0, 1.275))] + [M.place(ring(0.084, 0.020, 0, 15), lean(0, 108), b(0.135 + e * 0.09, 0, 1.275 - e * 0.03)) for e in SIDES] + [M.tube(soft([b(-0.095, 0.045, 0.79), b(-0.125, 0.03, 0.775), b(-0.10, 0.10, 0.775)], 2), 0.026)]
    s += [M.strut(p(0.44, 0.22, 0.05), p(0.44, 0.22, 0.31), 0.022), box((0.34, 0.225, 0.22), (0.54, 0.245, 0.33)) + p(0, 0, 0)] + [M.strut(p(0.37, 0.252, h), p(0.51, 0.252, h), 0.010) for h in (0.30, 0.25)] + [M.tube(soft([p(-0.50, 0.12, 0.10), p(-0.36, 0.08, 0.16), p(-0.40, -0.10, 0.15), p(-0.30, -0.24, 0.14), p(-0.36, -0.40, 0.09)], 4), 0.024)] + [ring(0.94, 0.013, z, 60)]
    molet = M.join(lathe([(0.115, 0), (0.085, 0.050), (0.045, 0.080), (0.004, 0.082)], 11), ball((0, 0, 0.115), (0.044, 0.044, 0.056), 1), cone((0, 0.03, 0.130), (0, 0.085, 0.122), 0.022, 5), *(ball((e * 0.062, 0.030, 0.090), (0.024, 0.010, 0.022), 0) for e in SIDES)); daisy = M.join(M.strut((0, 0, 0), (0, 0, 0.17), 0.011), ball((0, 0, 0.18), (0.022, 0.022, 0.014), 1), *(M.tube([(0.02 * math.cos(b), 0.02 * math.sin(b), 0.18), (0.070 * math.cos(b), 0.070 * math.sin(b), 0.195)], 0.028, 0.008, up=(0, 0, 1.0)) for b in around(8))); gnome = M.join(ball((0, 0, 0.065), (0.052, 0.046, 0.062), 1), ball((0, 0.01, 0.145), (0.036,) * 3, 1), cone((0, 0, 0.160), (0, -0.01, 0.275), 0.044, 8), cone((0, 0.032, 0.135), (0, 0.045, 0.060), 0.030, 5)); worm = M.join(M.tube(soft([(0, -0.05, 0), (0, -0.03, 0.10), (0, 0.04, 0.13), (0, 0.05, 0.19)], 3), 0.032, sides=7), ball((0, 0.05, 0.195), (0.022,) * 3, 1), lathe([(0.055, 0), (0.03, 0.022), (0.004, 0.024)], 8) + np.array([0, -0.05, 0]))
    return still(*s), [troop(lambda k: (molet, daisy, gnome, molet, worm)[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


def bessiewentfirst():
    """There was one parachute and she would not go without him."""
    z = -0.90; p = at(z); s = []; n = 14; top = 1.22; R = 0.62
    # the canopy, gored and hollow, with a hole at the top; its cords; the harness
    dome = lambda r, a, k: p(r * math.sin(a) * math.cos(k), r * math.sin(a) * math.sin(k), top - 0.02 + (r * math.cos(a) - R) * 0.78 + 0.45)
    for i in range(n):
        k0, k1 = 2 * math.pi * i / n + 0.025, 2 * math.pi * (i + 1) / n - 0.025; km = 0.5 * (k0 + k1)
        s += [outward(M.skin([np.array([dome(R, a, k0), dome(R + 0.028, a, km), dome(R, a, k1), dome(R - 0.028, a, k1), dome(R - 0.002, a, km), dome(R - 0.028, a, k0)]) for a in np.linspace(0.15, 1.42, 7)]))]
        s += [M.strut(dome(R - 0.01, 1.42, 2 * math.pi * i / n), p(0.06 * math.cos(km), 0.05 * math.sin(km) - 0.03, 0.80), 0.008)]
    s += [M.tube([dome(R, 0.15, k) for k in around(14)], 0.028, closed=True), M.tube([dome(R - 0.01, 1.42, k) for k in around(28)], 0.022, closed=True)]
    # him, holding on to her; her, not minding: a cow in a harness, bell, horns, udder, four feet hanging
    c = lambda x, y, h: p(x, y, 0.42 + h); s += [M.place(body([(-0.32, 0.05, 0.07, 0.03), (-0.27, 0.125, 0.130, 0.015), (-0.08, 0.160, 0.155, 0), (0.12, 0.145, 0.150, 0), (0.24, 0.095, 0.115, 0.02), (0.29, 0.05, 0.07, 0.03)], 14), lean(6, 0), c(0, 0, 0)), M.tube(soft([c(0, 0.22, 0.06), c(0, 0.32, 0.14), c(0, 0.36, 0.20)], 3), 0.150, sides=9, taper=lambda t: 1.1 - 0.3 * t)]
    s += [M.place(body([(-0.07, 0.050, 0.055, 0), (0.02, 0.080, 0.076, 0), (0.12, 0.060, 0.056, -0.02), (0.18, 0.066, 0.050, -0.03), (0.205, 0.040, 0.034, -0.03)], 11), None, c(0, 0.36, 0.215))] + dots(c, 0.066, 0.42, 0.255, 0.020) + [ball(c(e * 0.026, 0.568, 0.195), (0.013,) * 3, 0) for e in SIDES] + [M.tube(soft([c(e * 0.045, 0.34, 0.275), c(e * 0.105, 0.34, 0.300), c(e * 0.120, 0.35, 0.375)], 3), 0.032, taper=lambda t: 1.0 - 0.75 * t) for e in SIDES] + [M.tube([c(e * 0.07, 0.33, 0.245), c(e * 0.16, 0.32, 0.225)], 0.052, 0.018) for e in SIDES]
    s += [limb(soft([c(e * 0.095, y, -0.08), c(e * 0.115, y + 0.02 * e, -0.20), c(e * 0.115, y + 0.03 * e, -0.31)], 3), 0.080, 0.35, 8) for e in SIDES for y in (-0.21, 0.18)] + [ball(c(e * 0.115, y + 0.035 * e, -0.325), (0.036, 0.040, 0.026), 1) for e in SIDES for y in (-0.21, 0.18)] + [ball(c(0, -0.14, -0.160), (0.075, 0.075, 0.055), 1)] + [ball(c(e * 0.03, -0.14 + 0.03 * f, -0.215), (0.012, 0.012, 0.022), 0) for e in SIDES for f in SIDES] + [M.tube(soft([c(0, -0.31, 0.06), c(0.05, -0.40, 0.10), c(0.02, -0.46, 0.20)], 3), 0.022), ball(c(0.02, -0.465, 0.22), (0.028, 0.028, 0.045), 1)]
    s += [M.tube([c(0.172 * math.cos(t), y, 0.165 * math.sin(t)) for t in around(18)], 0.012, 0.045, up=(0, 1.0, 0), closed=True) for y in (-0.14, 0.09)] + [lathe([(0.032, 0), (0.022, 0.045), (0.004, 0.05)], 8) + c(0, 0.33, -0.02)] + [ball(c(e * x, y, h), (0.012, 0.055, 0.045), 1) for e, x, y, h in ((1, 0.155, -0.03, 0.02), (-1, 0.155, 0.02, 0.0), (1, 0.122, 0.19, 0.04), (-1, 0.140, -0.20, 0.04))]
    q = lambda x, y, h: p(x, -0.04 + y, 0.57 + h); s += [trunk(q(0, 0, 0.0), q(0, 0, 0.21), 0.130, 0.100, 0.18, 11), head(q(0, 0.02, 0.280), 0.060), M.place(lathe([(0.066, 0), (0.060, 0.035), (0.004, 0.058)], 11), lean(-8, 0), q(0, 0.01, 0.292))] + dots(q, 0.024, 0.074, 0.296, 0.012) + arms(q, 0.040, *(((e * 0.06, 0, 0.18), (e * 0.11, 0.06, 0.23), (e * 0.045, 0.02, 0.36)) for e in SIDES)) + legs(q, 0.060, *(((e * 0.05, 0.02, 0.01), (e * 0.17, 0.09, -0.06), (e * 0.19, 0.03, -0.20)) for e in SIDES)) + [shoe(q(e * 0.19, 0.03, -0.245), 1.1) for e in SIDES]
    # where they are going to come down: a pond, a field with a target nobody will hit, a stack
    s += [M.strut(p(0, -0.14, 0.02), c(0, -0.14, -0.19), 0.013)] + [ring(r, 0.030, z + 0.018, 26, 0.014) for r in (0.14, 0.27, 0.40)] + [lathe([(0.075, 0), (0.095, 0.07), (0.080, 0.13), (0.004, 0.19)], 10) + p(x, y, 0) for x, y in ((0.46, 0.22), (-0.44, -0.30), (-0.50, 0.14))] + floor(z, 0.62)
    chick = M.join(lathe([(0.100, 0.205), (0.085, 0.250), (0.045, 0.280), (0.004, 0.290)], 10), *(M.strut((0.095 * math.cos(b), 0.095 * math.sin(b), 0.21), (0, 0, 0.085), 0.006) for b in around(5)), ball((0, 0, 0.055), (0.036, 0.048, 0.036), 1), ball((0, 0.040, 0.090), (0.022,) * 3, 1), cone((0, 0.058, 0.090), (0, 0.085, 0.086), 0.008, 4)); cow = M.join(body([(-0.10, 0.040, 0.050, 0.125), (0, 0.050, 0.058, 0.125), (0.09, 0.036, 0.046, 0.135)], 9), ball((0, 0.135, 0.175), (0.030, 0.050, 0.032), 1), *(cone((e * 0.020, 0.115, 0.195), (e * 0.045, 0.115, 0.230), 0.010, 4) for e in SIDES), *(M.strut((e * 0.030, y, 0.09), (e * 0.030, y, 0), 0.020) for e in SIDES for y in (-0.07, 0.07)))
    return still(*s), [troop(lambda k: (cow, cheerer(), leafy(1.1), cow, cheerer(1.2, None))[k % 5] * 1.12, 20, 0.92, z, 1.0, 5), troop(lambda k: chick * 1.2, 7, 0.80, -0.20, 1.0, -8, hop=0.05)]


def signhere():
    """He has eleven more to do and nobody is ever in."""
    z = -0.86; p = at(z); s = []; q = lambda x, y, h: p(x, y, 0.80 + h)
    # the stork, flat out: body, neck, a great bill, legs out behind, a postman's cap
    s += [M.place(body([(-0.34, 0.02, 0.03, 0.03), (-0.24, 0.075, 0.075, 0.015), (-0.04, 0.125, 0.125, 0), (0.12, 0.110, 0.110, 0), (0.22, 0.055, 0.060, 0.01)], 14), None, q(0, -0.10, 0)), M.tube(soft([q(0, 0.08, 0.01), q(0, 0.20, 0.09), q(0, 0.32, 0.07), q(0, 0.42, 0.11)], 4), 0.085, sides=9, taper=lambda t: 1.15 - 0.45 * t), ball(q(0, 0.445, 0.125), (0.060, 0.072, 0.058), 2), cone(q(0, 0.490, 0.120), q(0, 0.780, 0.060), 0.036, 8)] + dots(q, 0.046, 0.480, 0.148, 0.015) + [M.place(M.join(lathe([(0.064, 0), (0.066, 0.045), (0.074, 0.070), (0.004, 0.080)], 12), M.place(ball((0, 0, 0), (0.050, 0.045, 0.008), 1), lean(-12, 0), (0, 0.075, 0.006))), None, q(0, 0.435, 0.168))]
    s += [M.tube(soft([q(e * 0.045, -0.28, -0.04), q(e * 0.050, -0.46, -0.05), q(e * 0.055, -0.66, -0.02)], 3), 0.022) for e in SIDES] + [ball(q(e * 0.051, -0.47, -0.05), (0.022,) * 3, 1) for e in SIDES] + [M.tube([q(e * 0.055, -0.655, -0.02), q(e * 0.055 + d, -0.755, -0.03)], 0.014) for e in SIDES for d in (-0.03, 0, 0.03)] + [flat([(-0.09, 0), (0.09, 0), (0.12, 0.02), (-0.12, 0.02)], 0.18) + q(0, -0.46, 0.015)]
    for e in SIDES: s += wing(e, (e * 0.08, 0.02, 0.06), 0.70, q, up=0.42)
    # the bundle, knotted over the bill, with somebody in it who has views; a label
    b = lambda x, y, h: q(x, 0.655 + y, -0.20 + h); s += [M.tube(soft([b(e * 0.012, 0, 0.275), b(e * 0.07, 0, 0.17), b(e * 0.145, 0, 0.03)], 3), 0.030, 0.050, up=(0, 1.0, 0), taper=lambda t: 0.6 + 0.8 * t) for e in SIDES] + [M.tube([b(-0.160, 0, 0.03), b(-0.120, 0, -0.045), b(0, 0, -0.085), b(0.120, 0, -0.045), b(0.160, 0, 0.03)], 0.190, 0.115, up=(0, 1.0, 0), sides=10, taper=lambda t: 0.55 + 0.55 * math.sin(math.pi * t)), ball(b(0, 0.055, 0.045), (0.068, 0.062, 0.066), 2), ball(b(0, 0.118, 0.038), (0.012,) * 3, 0), M.tube([b(0.0, 0.05, 0.108), b(0.018, 0.06, 0.135), b(0.0, 0.07, 0.142)], 0.012), ball(b(0, 0.115, 0.012), (0.020, 0.010, 0.016), 1)] + dots(b, 0.026, 0.110, 0.058, 0.011) + [cone(b(e * 0.02, 0, 0.285), b(e * 0.090, 0, 0.350), 0.026, 5) for e in SIDES]
    s += [limb([b(e * 0.06, 0.05, -0.01), b(e * 0.13, 0.09, 0.05), b(e * 0.12, 0.09, 0.11)], 0.032, 0.1, 6) for e in SIDES]
    # the roofs, chimneys with smoke and one with a nest on it; a letter box
    for x, y, w, h in ((-0.26, 0.10, 0.15, 0.16), (0.16, 0.24, 0.14, 0.12), (0.26, -0.18, 0.16, 0.18), (-0.18, -0.30, 0.14, 0.13)):
        s += [outward(M.skin([np.array([p(x - w, v, 0.01), p(x + w, v, 0.01), p(x + w, v, h), p(x, v, h + 0.8 * w), p(x - w, v, h)]) for v in (y - 0.12, y + 0.12)]))] + [outward(M.skin([np.array([p(x, v, h + 0.8 * w + 0.022), p(x + e * 1.18 * w, v, h - 0.13 * w), p(x + e * 1.18 * w, v, h - 0.13 * w - 0.022), p(x, v, h + 0.8 * w)]) for v in (y - 0.14, y + 0.14)])) for e in SIDES] + [box((x + 0.04, y - 0.03, h), (x + 0.10, y + 0.03, h + 0.95 * w)) + p(0, 0, 0), box((x - 0.03, y + 0.115, 0.01), (x + 0.03, y + 0.130, 0.10)) + p(0, 0, 0)]
    s += [M.tube([p(0.33 + 0.07 * math.cos(t), -0.18 + 0.07 * math.sin(t), 0.35) for t in around(10)], 0.040, closed=True), M.strut(p(0, -0.06, 0.02), q(0, -0.10, -0.11), 0.014)] + [ball(p(-0.19 + 0.02 * i, 0.10 - 0.02 * i, 0.35 + 0.055 * i), (0.026 + 0.006 * i,) * 3, 1) for i in range(3)] + floor(z, 0.62)
    pram = M.join(M.skin([np.array([(-0.045 * k, -0.09 * k, h), (0.045 * k, -0.09 * k, h), (0.045 * k, 0.09 * k, h), (-0.045 * k, 0.09 * k, h)]) for k, h in ((0.7, 0.07), (1.0, 0.13))]), M.tube([(0, -0.02 + 0.075 * math.cos(t), 0.13 + 0.075 * math.sin(t)) for t in np.linspace(0.5 * math.pi, 0, 5)], 0.090, 0.014, up=(0, 0.7, 0.7)), *(M.place(ring(0.030, 0.012, 0, 10), lean(0, 90), (e * 0.045, y, 0.032)) for e in SIDES for y in (-0.05, 0.05)), M.tube([(0, -0.085, 0.13), (0, -0.14, 0.17), (0, -0.17, 0.17)], 0.012)); stork = M.join(M.strut((0.012, 0, 0), (0.012, 0, 0.13), 0.010), M.strut((-0.012, 0, 0), (-0.012, 0, 0.13), 0.010), ball((0, -0.01, 0.165), (0.038, 0.070, 0.042), 1), M.tube([(0, 0.04, 0.18), (0, 0.065, 0.24), (0, 0.060, 0.28)], 0.022), ball((0, 0.065, 0.285), (0.022, 0.026, 0.022), 1), cone((0, 0.085, 0.283), (0, 0.170, 0.255), 0.012, 4)); parcel = M.join(ball((0, 0, 0.055), (0.066, 0.056, 0.055), 1), ball((0, 0.045, 0.080), (0.030,) * 3, 1), *(cone((0, -0.01, 0.10), (e * 0.045, -0.01, 0.155), 0.014, 4) for e in SIDES)); mum = M.join(walker("hat", 1.2), ball((0.01, 0.045, 0.165), (0.044, 0.024, 0.024), 1))
    return still(*s), [troop(lambda k: (pram, stork, mum, parcel, leafy(1.0))[k % 5] * 1.15, 20, 0.92, z, 1.0, 5)]


WORKING_FULLHOUSE = {n: within(f) for n, f in (("Threeofthem", threeofthem), ("Wheresthelastone", wheresthelastone), ("Halfway", halfway), ("Doingthehall", doingthehall), ("Andbreathe", andbreathe), ("Handsfull", handsfull),
                                               ("Goodspot", goodspot), ("Nineofthem", nineofthem), ("Theysaidwhen", theysaidwhen), ("Notthatone", notthatone), ("Bessiewentfirst", bessiewentfirst), ("Signhere", signhere))}
