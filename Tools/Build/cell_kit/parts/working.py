"""NUCLEI WITH WORKING PARTS, the second ten (the first are in nuclei.py). Each function returns (the still body, its parts),
a part being (the part it hangs from or None, the axis through the centre, degrees a second, triangles). A part turns about
the centre and stays inside the ball, and nothing it passes may stand in its way: keep parts apart by radius or by height."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M

UP = (0, 1, 0)


def outward(s):
    """A solid wound outward whichever way it was drawn."""
    return s if M.volume(s - s.mean((0, 1))) > 0 else s[:, ::-1]


def hoop(r, y=0.0, w=0.03, h=None, n=40):
    """A level ring of radius r at height y."""
    t = np.arange(n) * 2 * math.pi / n
    return M.tube(np.column_stack([r * np.cos(t), 0 * t + y, r * np.sin(t)]), w, h or w * 1.3, up=UP, closed=True)


def at(r, a, y=0.0):
    return np.array([r * math.cos(a), y, r * math.sin(a)])


def turned(profile, sides=12):
    """A lathe's work: (radius, height) pairs from the bottom up."""
    return outward(M.skin([np.column_stack([r * np.cos(t), 0 * t + y, r * np.sin(t)]) for r, y in profile
                           for t in [np.arange(sides) * 2 * math.pi / sides]]))


def spin(k, n, off=0.0):
    return 2 * math.pi * k / n + off


def fish(length, bend=0.5):
    """A fish swimming level round the centre at radius 1: x is out, z is ahead. Its body lies along its own circle."""
    out = []
    rows = ((-0.50, 0.02, 0.05), (-0.34, 0.05, 0.10), (-0.05, 0.13, 0.19), (0.22, 0.14, 0.18), (0.42, 0.08, 0.10), (0.50, 0.02, 0.03))
    ring = lambda s, w, h: np.array([[w, 0, s], [0, h, s], [-w, 0, s], [0, -h * 0.85, s]]) * length
    out.append(outward(M.skin([ring(*r) for r in rows])))
    out.append(outward(M.skin([ring(-0.80, 0.012, 0.24), ring(-0.62, 0.014, 0.07), ring(-0.44, 0.02, 0.05)])))
    fin = lambda e: outward(M.sheet(lambda s, q: [length * e * (0.10 + 0.26 * s), -0.05 * length - 0.06 * length * s, length * (0.14 - 0.20 * s + q * 0.07 * (1 - 0.4 * s))], (0, 1), (-1, 1), 0.012 * length))
    back = outward(M.sheet(lambda s, q: [0, length * (0.12 + 0.17 * s), length * (0.10 - 0.18 * s + q * 0.13 * (1 - 0.5 * s))], (0, 1), (-1, 1), 0.014 * length))
    return M.join(*out, fin(1), fin(-1), back)


def swimming(s, r, a, y=0.0, lean=0.0):
    """That fish at angle a on a circle of radius r, bent round it."""
    c, k = math.cos(lean), math.sin(lean)
    s = s @ np.array([[c, k, 0], [-k, c, 0], [0, 0, 1]])
    th = a + s[..., 2] / r
    return np.stack([(r + s[..., 0]) * np.cos(th), s[..., 1] + y, (r + s[..., 0]) * np.sin(th)], -1)[:, ::-1]


def swings():
    """A chair swing at full speed: every seat flown out on its chains, and the pole they fly round."""
    still = [turned([(0.30, -0.93), (0.30, -0.88), (0.12, -0.80), (0.075, -0.4), (0.075, 0.62), (0.13, 0.70), (0.05, 0.78)], 10), hoop(0.33, -0.90, 0.05)]
    crown, seats = [turned([(0.10, 0.70), (0.40, 0.74), (0.42, 0.79), (0.16, 0.90), (0.03, 0.99)], 14), hoop(0.42, 0.745, 0.035)], []
    for n, r0, r1, y1 in ((16, 0.41, 0.905, 0.02), (9, 0.24, 0.62, -0.30)):
        for k in range(n):
            a = spin(k, n)
            top, seat = at(r0, a, 0.74), at(r1, a, y1)
            way = np.array([-math.sin(a), 0, math.cos(a)])
            hang = W.unit(seat - top)
            out = np.cross(way, hang)
            for e in (-1, 1):
                seats.append(M.strut(top + way * 0.022 * e, seat + way * 0.045 * e, 0.011, sides=3))
            F = np.column_stack([out, -hang, way])
            F = F if np.linalg.det(F) > 0 else F * [-1, 1, 1]
            seats.append(M.place(M.slab([(-0.045, -0.05), (0.045, -0.05), (0.045, 0.05), (-0.045, 0.05)], 0.022), F, seat))
            seats.append(outward(M.place(M.spike((0, 0.012, 0), (0, 0.125, 0), 0.036, 5, shoulder=0.6), F, seat)))
    return M.join(*still), [(None, UP, 26, M.join(*crown, *seats))]


def zoetrope():
    """A drum of slits turning round a ring of birds that turns the other way, so that the birds seem to fly on the spot."""
    still = [turned([(0.40, -0.84), (0.42, -0.80), (0.10, -0.72), (0.06, -0.62)], 12), M.tube([(0, -0.7, 0), (0, 0.7, 0)], 0.05, sides=6)]
    drum, n = [hoop(0.86, -0.44, 0.05, 0.07), hoop(0.86, 0.44, 0.05, 0.07)], 20
    for k in range(n):
        a = spin(k, n)
        drum.append(M.strut(at(0.86, a, -0.45), at(0.86, a, 0.45), 0.105, 0.028, up=at(1, a)))
    drum += [M.strut((0, -0.58, 0), at(0.86, spin(k, 5), -0.44), 0.035) for k in range(5)]
    birds = [hoop(0.52, 0, 0.018)]
    for k in range(12):
        a, beat = spin(k, 12), math.sin(spin(k, 12))
        wing = lambda e: outward(M.sheet(lambda s, q: [e * 0.19 * s, 0.13 * beat * s * s + 0.03 * s, 0.045 * q * (1.2 - s) - 0.05 * s], (0, 0.5, 1), (-1, 1), 0.012))
        bird = M.join(M.spike((0, 0, 0), (0, 0, 0.13), 0.026, 5), M.spike((0, 0, 0.004), (0, 0, -0.12), 0.026, 5), wing(1), wing(-1))
        F = np.column_stack([at(1, a), UP, np.cross(at(1, a), UP)])
        birds.append(M.place(bird, F, at(0.52, a, 0.10 * beat)))
        birds.append(M.strut(at(0.52, a), at(0.52, a, 0.10 * beat), 0.012, sides=3)) if abs(beat) > 0.3 else None
    birds += [M.strut((0, 0, 0), at(0.52, spin(k, 3)), 0.022) for k in range(3)]
    return M.join(*still), [(None, UP, 16, M.join(*drum)), (None, UP, -30, M.join(*birds))]


def tumblers():
    """The wheels of a combination lock on one spindle, each with its notch, each at its own number."""
    F = W.frame(W.unit(np.array([0.35, 0.25, 1.0])))
    ax, still, parts = F[:, 2], [], []
    R = F @ np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])               # a level ring's own up laid along the spindle
    still.append(M.strut(-ax * 0.97, ax * 0.97, 0.09, sides=6))
    for i, (h, rate) in enumerate(((-0.74, 9), (-0.44, -14), (-0.14, 21), (0.16, -6), (0.46, 31), (0.74, -11))):
        r = 0.985 * math.sqrt(1 - (abs(h) + 0.045) ** 2)
        gap = 0.34 if i % 2 else 0.26
        t = np.linspace(gap / 2, 2 * math.pi - gap / 2, 44)
        rim = lambda q, w, thick: M.tube(np.column_stack([q * np.cos(t), 0 * t + h, q * np.sin(t)]), w, thick, up=UP)
        s = [rim(r - 0.045, 0.09, 0.085), hoop(r * 0.60, h, 0.035, 0.05, 30), hoop(0.115, h, 0.05, 0.085, 12)]
        for k in range(6 + i % 3):                                     # numbers on the rim, spokes to the hub
            a = spin(k, 6 + i % 3, 0.5 + i)
            s.append(M.strut(at(0.10, a, h), at(r - 0.06, a, h), 0.035, 0.05, up=UP))
        for k in range(3):
            a = spin(k, 3, i)
            s.append(M.place(M.skin([M.loop(6, 0.055) + np.array([0, 0, z]) for z in (-0.045, 0.045)]), W.frame(UP), at(r * 0.60, a, h)))
        parts.append((None, tuple(ax), rate, M.place(M.join(*s), R)))
    return M.join(*still), parts


def cup(r):
    """Half a ball, hollow, its mouth to +z."""
    u = np.linspace(0.06, math.pi / 2, 5)
    t = np.arange(10) * 2 * math.pi / 10
    ring = lambda q, a: np.column_stack([q * math.sin(a) * np.cos(t), q * math.sin(a) * np.sin(t), 0 * t - q * math.cos(a)])
    return outward(M.skin([ring(r, a) for a in u] + [ring(r * 0.84, a) for a in u[::-1]], closed=False))


def windcups():
    """A weather mast with three storeys of cups, each storey turned the other way by the same wind."""
    still = [M.tube([(0, y, 0) for y in (-0.99, -0.3, 0.3, 0.99)], 0.06, sides=6, taper=lambda s: 1.5 - s), M.spike((0, 0.9, 0), (0, 1.0, 0), 0.03, 4)]
    still += [M.strut((0, -0.62, 0), at(0.62, spin(k, 3), -0.77), 0.035) for k in range(3)] + [hoop(0.62, -0.77, 0.04)]
    parts = []
    for i, (y, arm, r, n, rate) in enumerate(((0.62, 0.52, 0.17, 3, 44), (0.08, 0.73, 0.235, 4, -27), (-0.46, 0.60, 0.17, 3, 36))):
        s = [turned([(0.05, y - 0.06), (0.085, y - 0.03), (0.085, y + 0.03), (0.05, y + 0.06)], 8)]
        for k in range(n):
            a = spin(k, n, i * 0.7)
            way = np.array([-math.sin(a), 0, math.cos(a)]) * (1 if rate > 0 else -1)
            s += [M.strut(at(0.06, a, y), at(arm - r * 0.9, a, y), 0.035, sides=4), M.place(cup(r), W.frame(way), at(arm, a, y))]
        parts.append((None, UP, rate, M.join(*s)))
    return M.join(*still), parts


def moths():
    """A lantern left burning, and what comes to a lantern."""
    still = [turned([(0.10, -0.30), (0.17, -0.27), (0.17, -0.22), (0.10, -0.20)], 8), turned([(0.18, 0.20), (0.18, 0.23), (0.06, 0.33), (0.03, 0.34)], 8), M.icosphere(1)[0][M.icosphere(1)[1]] * (0.10, 0.15, 0.10)]
    still += [M.strut(at(0.145, spin(k, 8), -0.24), at(0.145, spin(k, 8), 0.22), 0.016, sides=3) for k in range(8)]
    t = np.arange(14) * 2 * math.pi / 14
    still.append(M.tube(np.column_stack([0.07 * np.cos(t), 0.40 + 0.07 * np.sin(t), 0 * t]), 0.018, sides=3, closed=True))
    still, parts, rng = [M.join(*still) * 1.45], [], np.random.default_rng(7)
    for i, (axis, rate) in enumerate((((0.1, 1, 0.2), 34), ((0.7, 0.8, -0.3), -25), ((-0.8, 0.7, 0.4), 19), ((0.2, 0.6, 0.9), -15), ((-0.3, 1, -0.7), 12))):
        F, s, n = W.frame(W.unit(np.array(axis, float))), [], 3 + i
        for k in range(n):
            a, r = spin(k, n, rng.uniform(0, 0.5)), min(0.83, 0.47 + 0.10 * i + rng.uniform(-0.03, 0.03))
            size, beat = 0.95 + 0.13 * i, rng.uniform(0.0, 0.8)
            c, q0 = math.cos(beat), math.sin(beat)
            wing = lambda e, z, reach, half, lift: outward(M.sheet(lambda s_, q: [e * reach * s_ * c, reach * s_ * q0, z + lift * s_ + q * half * math.sin(math.pi * (0.12 + 0.72 * s_))], (0, 0.3, 0.65, 0.9, 1), (-1, 0, 1), 0.010))
            moth = M.join(M.spike((0, 0, 0), (0, 0, 0.055), 0.018, 5), M.spike((0, 0, 0.003), (0, 0, -0.085), 0.020, 5), wing(1, 0.015, 0.16, 0.062, 0.05), wing(-1, 0.015, 0.16, 0.062, 0.05),
                          wing(1, -0.035, 0.11, 0.052, -0.055), wing(-1, -0.035, 0.11, 0.052, -0.055))
            here = np.array([math.cos(a), math.sin(a), 0])
            ahead = np.array([-math.sin(a), math.cos(a), 0]) * (1 if rate > 0 else -1)
            up = -here * 0.6 + np.array([0, 0, 0.8])                   # it leans in to the light
            s.append(M.place(moth, W.frame(ahead, up), here * r + np.array([0, 0, rng.uniform(-0.08, 0.08)]), size))
        parts.append((None, tuple(F[:, 2]), rate, M.place(M.join(*s), F)))
    return M.join(*still), parts


def koi():
    """Two rings of carp going round a pond that is not there, one over the other and the other way."""
    still = [hoop(0.965, 0, 0.035, n=56), hoop(0.60, 0.72, 0.028), hoop(0.60, -0.72, 0.028)]
    parts = []
    for y, r, n, size, rate, lean in ((0.24, 0.70, 5, 0.52, 13, 0.25), (-0.24, 0.70, 5, 0.52, -13, -0.25), (0.60, 0.40, 3, 0.34, -21, 0.4), (-0.60, 0.40, 3, 0.34, 21, -0.4), (0.0, 0.27, 3, 0.26, 30, 0)):
        one = fish(size)
        s = [outward(swimming(one, r, spin(k, n), y, lean)) for k in range(n)]
        if rate > 0:                                                   # W's turn about +y runs from z to x, against the angle here
            s = [outward(x * (1, 1, -1)) for x in s]
        parts.append((None, UP, rate, M.join(*s)))
    return M.join(*still), parts


def sails():
    """A windmill with a cross of sails at the front and another at the back, turning against each other."""
    still = [M.strut((0, 0, -0.52), (0, 0, 0.52), 0.12, sides=8), M.icosphere(1)[0][M.icosphere(1)[1]] * 0.15]
    t = np.arange(48) * 2 * math.pi / 48
    still.append(M.tube(np.column_stack([np.cos(t), np.sin(t), 0 * t]) * 0.965, 0.05, 0.06, up=(0, 0, 1), closed=True))
    still += [M.strut((math.cos(a) * 0.1, math.sin(a) * 0.1, 0), (math.cos(a) * 0.96, math.sin(a) * 0.96, 0), 0.03) for a in (0.4, 0.4 + math.pi * 2 / 3, 0.4 + math.pi * 4 / 3)]
    parts = []
    for z, rate in ((0.46, 17), (-0.46, -17)):
        s = [M.strut((0, 0, z - 0.05), (0, 0, z + 0.05), 0.20, sides=8)]
        for k in range(4):
            a = spin(k, 4, 0.3 if z > 0 else 0.0)
            u, v = np.array([math.cos(a), math.sin(a), 0]), np.array([-math.sin(a), math.cos(a), 0])
            deep = np.array([0, 0, 0.055 if z * rate > 0 else -0.055])
            spot = lambda x, w: u * x + v * w + np.array([0, 0, z]) + deep * (w / 0.13 - 0.5) * (1.3 - x)
            s.append(M.strut(u * 0.05 + [0, 0, z], u * 0.86 + [0, 0, z], 0.04))
            for w in (0.12, 0.23):
                s.append(M.tube([spot(x, w) for x in (0.22, 0.5, 0.84)], 0.020, sides=4))
            for x in np.linspace(0.22, 0.84, 9):
                s.append(M.strut(spot(x, 0.0), spot(x, 0.235), 0.018, sides=4))
        parts.append((None, (0, 0, 1), rate, M.join(*s)))
    return M.join(*still), parts


def auger():
    """A water screw climbing for ever inside a cage of staves, and never arriving."""
    still = [hoop(math.sqrt(1 - y * y) * 0.965, y, 0.04) for y in (-0.72, 0.0, 0.72)]
    for k in range(10):
        a = spin(k, 10)
        still.append(M.tube([0.965 * at(math.sin(th), a, math.cos(th)) for th in np.linspace(0.22, math.pi - 0.22, 15)], 0.032, 0.045, up=lambda p: p, sides=4))
    still += [hoop(0.965 * math.sin(0.22), y, 0.05, n=16) for y in (0.965 * math.cos(0.22), -0.965 * math.cos(0.22))]
    turns, blades = 2.6, []
    for off in (0,):
        def flight(s, q, off=off):
            y = -0.80 + 1.60 * s
            r = 0.10 + (0.86 * math.sqrt(1 - y * y) - 0.10) * q
            return at(r, 2 * math.pi * turns * s + off, y)
        blades.append(outward(M.sheet(flight, np.linspace(0, 1, 64), (0.62, 0.8, 1), 0.034)))
    screw = [M.tube([(0, y, 0) for y in (-0.93, 0, 0.93)], 0.12, sides=8)]
    for k in range(26):                                                # arms, for the flights are cut away near the shaft
        y = -0.78 + 1.56 * k / 25
        s, q = (y + 0.80) / 1.60, 0.10 + (0.86 * math.sqrt(1 - y * y) - 0.10) * 0.64
        a = 2 * math.pi * turns * s
        screw.append(M.strut((0, y, 0), at(q, a, y), 0.028, sides=4))
    return M.join(*still), [(None, UP, 20, M.join(*blades, *screw))]


def musicbox():
    """The drum of a musical box, its tune in pins, and the steel comb it plucks."""
    still, r, long = [], 0.50, 0.74
    for e in (-1, 1):                                                  # the two plates that carry it
        still += [M.tube([(e * 0.86, y, z) for y, z in ((-0.42, -0.24), (0.0, -0.10), (0.0, 0.10), (-0.42, 0.24))], 0.05, 0.07, up=(1, 0, 0)),
                  M.strut((e * 0.86, -0.42, -0.24), (e * 0.86, -0.42, 0.24), 0.05), M.strut((e * 0.76, 0, 0), (e * 0.90, 0, 0), 0.11, sides=6)]
    teeth = 31
    still.append(M.strut((-0.72, -0.60, 0.36), (0.72, -0.60, 0.36), 0.12, 0.10, up=UP))
    for k in range(teeth):                                             # long bass teeth at one end, short at the other
        x = -0.68 + 1.36 * k / (teeth - 1)
        base = 0.16 - 0.20 * (1 - k / (teeth - 1))
        still.append(M.strut((x, -0.60, 0.36), (x, -0.592, base - 0.16), 0.026, 0.022, up=UP, pinch=0.8))
    still += [M.strut((e * 0.70, -0.62, 0.36), (e * 0.86, -0.42, 0.22), 0.05) for e in (-1, 1)]
    lie = lambda s: s[..., [1, 0, 2]][:, ::-1]                          # a ring's own up laid along x
    drum = [lie(hoop(r, x, 0.045, 0.05)) for x in (-long, long)] + [lie(hoop(r, x, 0.018, n=32)) for x in (-0.37, 0, 0.37)]
    n = 24
    drum += [M.strut((-long, r * math.cos(spin(k, n)), r * math.sin(spin(k, n))), (long, r * math.cos(spin(k, n)), r * math.sin(spin(k, n))), 0.018, sides=4) for k in range(n)]
    drum += [M.strut((e * long, 0, 0), (e * long, r * math.cos(spin(k, 5)), r * math.sin(spin(k, 5))), 0.04) for e in (-1, 1) for k in range(5)]
    drum.append(M.strut((-0.80, 0, 0), (0.80, 0, 0), 0.05, sides=6))
    rng = np.random.default_rng(12)
    for k in range(n):                                                 # a tune: a phrase that climbs, falls and comes back
        for voice in range(3):
            x = 0.30 * math.sin(spin(k, n) * (1 + voice)) + 0.22 * (voice - 1) + 0.08 * rng.integers(-2, 3)
            u = np.array([0, math.cos(spin(k, n)), math.sin(spin(k, n))])
            drum.append(M.spike(u * (r - 0.005) + [x, 0, 0], u * (r + 0.075) + [x, 0, 0], 0.020, 4))
    return M.join(*still) * 0.98, [(None, (1, 0, 0), 14, M.join(*drum) * 0.98)]


def moire():
    """Two balls of slanted wire, one inside the other, turning opposite ways: where they cross, a third pattern moves that is
    in neither."""
    def ball(R, n, slant, w):
        out = []
        for k in range(n):
            th = np.linspace(0.30, math.pi - 0.30, 22)
            a = spin(k, n) + slant * np.log(np.tan(th / 2))
            out.append(M.tube(np.column_stack([np.sin(th) * np.cos(a), np.cos(th), np.sin(th) * np.sin(a)]) * R, w, w * 1.3, up=lambda p: p, sides=3))
        return out + [hoop(R * math.sin(0.30), e * R * math.cos(0.30), w * 1.6, n=24) for e in (-1, 1)]
    still = [M.tube([(0, y, 0) for y in (-0.99, 0, 0.99)], 0.05, sides=6)]
    return M.join(*still), [(None, UP, 8, M.join(*ball(0.965, 26, 0.55, 0.020))), (None, UP, -8, M.join(*ball(0.86, 26, -0.55, 0.020)))]


WORKING = {"Swings": swings, "Zoetrope": zoetrope, "Tumblers": tumblers, "Windcups": windcups, "Moths": moths, "Koi": koi, "Sails": sails,
           "Auger": auger, "MusicBox": musicbox, "Moire": moire}
