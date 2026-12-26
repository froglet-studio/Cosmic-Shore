"""NUCLEI FROM THE WILD, for the cells about animals and plants: most of those leave the middle open, so the nucleus is half of what
is seen. Still ones return their triangles, the one that moves (still, parts), as in working.py. Out is up on all of them."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .places import CORNERS, SIX, Z, lathe, ring, seat, wrap
from .working import UP, at, hoop, outward, spin

TWELVE = [W.unit(np.array(v, float)) for a in (-1, 1) for b in (-1.618, 1.618) for v in ((0, a, b), (a, b, 0), (b, 0, a))]


def lens(points, w, thick):
    """A flat leaf along a curve: each row is (centre, half width, side, normal)."""
    rows = [np.array([c - s * h, c - n * thick / 2, c + s * h, c + n * thick / 2]) for c, h, s, n in points]
    return outward(M.skin(rows))


def blade(foot, tip, half, bend, side, thick=0.014, n=6, shape=lambda t: math.sin(math.pi * min(1, 0.12 + 0.86 * t)) ** 0.8):
    """A leaf or feather from foot to tip, bowed along bend, half wide at its widest, flat across side."""
    foot, tip, out = np.asarray(foot, float), np.asarray(tip, float), []
    for t in np.linspace(0, 1, n):
        c = foot + (tip - foot) * t + np.asarray(bend) * 4 * t * (1 - t)
        way = W.unit((tip - foot) + np.asarray(bend) * 4 * (1 - 2 * t))
        s = W.unit(np.asarray(side) - way * (np.asarray(side) @ way))
        out.append((c, max(half * shape(t), 0.004), s, np.cross(way, s)))
    return lens(out, half, thick)


def clutch():
    """A clutch of eggs standing point inward in a ring nest of their own, speckled, no two quite alike in size."""
    rng, out = np.random.default_rng(601), []
    prof = [(0.03, 0.0), (0.085, 0.045), (0.135, 0.12), (0.155, 0.20), (0.145, 0.28), (0.10, 0.345), (0.035, 0.375)]
    for n in M.relaxed(17, 601, rounds=40, jitter=0.0):
        k, F = rng.uniform(0.86, 1.04), seat(n, rng.uniform(0, 6))
        egg = [lathe(prof, 12)]
        for _ in range(9):                                      # its speckles, raised
            i, a = rng.integers(2, 6), rng.uniform(0, 6.28)
            r, z = prof[i]
            p = np.array([r * math.cos(a), r * math.sin(a), z])
            egg.append(outward(M.spike(p * [0.9, 0.9, 1], p * [1.10, 1.10, 1], rng.uniform(0.014, 0.03), 5)))
        out.append(M.place(M.join(*egg) * k, F, n * (0.965 - 0.375 * k)))
    return M.join(*out)


def moon():
    """A small moon you can see through: the rims of its craters, large and small, and the ridges between them."""
    rng, out, spots = np.random.default_rng(603), [], []
    for r in [0.44, 0.36, 0.30] + [0.23] * 5 + [0.16] * 10 + [0.10] * 22:
        for _ in range(400):
            n = W.unit(rng.normal(size=3))
            if all(math.acos(np.clip(n @ m, -1, 1)) > (r + q) * 1.12 for m, q in spots):
                spots.append((n, r))
                break
    for n, r in spots:
        t = np.arange(int(12 + 40 * r)) * 2 * math.pi / int(12 + 40 * r)
        wob = 1 + 0.05 * np.sin(3 * t + rng.uniform(0, 6)) + 0.04 * np.sin(5 * t + rng.uniform(0, 6))
        put = lambda k, z, w, h: M.place(M.tube(wrap(np.column_stack([r * k * wob * np.cos(t), r * k * wob * np.sin(t), 0 * t + z]), 0.90), w, h, up=Z, closed=True), seat(n))
        out.append(put(1.0, 0.045, 0.06 * r + 0.018, 0.10))
        if r > 0.2:
            out.append(put(0.72, -0.01, 0.022, 0.03))
            out.append(M.place(M.place(outward(M.spike((0, 0, -0.03), (0, 0, 0.09), 0.17 * r, 6)), None, (0, 0, 0.90)), seat(n)))
    for i, (n, r) in enumerate(spots):
        for j, (m, q) in enumerate(spots[:i]):
            a = math.acos(np.clip(n @ m, -1, 1))
            if a < (r + q) + 0.20:
                s = np.linspace(r, a - q, 3)
                side = W.unit(m - n * (n @ m))
                out.append(M.tube([(n * math.cos(x) + side * math.sin(x)) * 0.90 for x in s], 0.026, 0.05, up=n))
    return M.join(*out)


def coral():
    """Staghorn coral growing outward from the middle, every branch forking and ending in a pale cup."""
    rng, out = np.random.default_rng(605), []
    tips = [(n * 0.26, n, 0.052) for n in TWELVE]
    out += [M.tube([n * 0.17, n * 0.27], 0.12, sides=5) for n in TWELVE]
    for step in range(4):
        new = []
        for p, d, w in tips:
            for k in range(2 if step != 2 else (1 if rng.random() < 0.45 else 2)):
                if len(new) > 118:
                    break
                e = W.unit(d + 0.62 * rng.normal(size=3) * (0.9 if k else 0.45) + 0.35 * W.unit(p))
                q = p + e * rng.uniform(0.15, 0.225)
                if np.linalg.norm(q) > 0.93 or any(np.linalg.norm(q - t[0]) < 0.115 for t in new):
                    continue
                out.append(M.tube([p, (p + q) / 2 + rng.normal(size=3) * 0.012, q], w * 1.25, sides=5, taper=lambda t: 1 - 0.25 * t))
                new.append((q, e, w * 0.86))
        tips = new
    out += [M.place(lathe([(0.55 * w, -0.012), (0.95 * w, 0.03), (0.6 * w, 0.028), (0.2 * w, 0.008)], 6), W.frame(d), p) for p, d, w in tips]
    return M.join(*out)


def bones():
    """Long bones crossed and a spine wound round them: what is left when something large has finished."""
    rng, out = np.random.default_rng(607), []
    def bone(a, b, w):
        a, b = np.asarray(a, float), np.asarray(b, float)
        F = W.frame(b - a)
        L = np.linalg.norm(b - a)
        s = [lathe([(w * r, L * z) for r, z in ((0.9, 0.0), (1.15, 0.04), (0.62, 0.16), (0.5, 0.5), (0.62, 0.84), (1.15, 0.96), (0.9, 1.0))], 7)]
        s += [outward(M.place(M.icosphere(1)[0][M.icosphere(1)[1]] * w * 1.12, None, (e * w * 0.95, 0, z * L))) for e in (-1, 1) for z in (0.0, 1.0)]
        return M.place(M.join(*s), F, a)
    for n in SIX[::2] + CORNERS[:4]:                            # each lies across the ball, off its middle
        s = W.tangent_pair(n)[0]
        s = s * math.cos(1.0) + np.cross(n, s) * math.sin(1.0)
        out.append(bone(n * 0.62 - s * 0.66, n * 0.62 + s * 0.66, 0.055))
    t = np.linspace(0, 1, 40)
    a = 2 * math.pi * 1.55 * t
    y = 0.80 * (2 * t - 1)
    q = np.sqrt(0.86 ** 2 - y ** 2 * 0.95)
    line = np.column_stack([q * np.cos(a), y, q * np.sin(a)])
    way = W.unit(np.gradient(line, axis=0))
    for p, d in zip(line, way):
        o = W.unit(p - d * (p @ d))
        F = np.column_stack([np.cross(o, d), o, d])
        out.append(M.place(M.join(lathe([(0.030, -0.030), (0.044, -0.024), (0.036, 0.0), (0.044, 0.024), (0.030, 0.030)], 7), outward(M.spike((0, 0.03, 0), (0, 0.125, -0.03), 0.016, 4)),
                                  *(outward(M.spike((e * 0.03, 0.01, 0), (e * 0.105, 0.035, -0.02), 0.013, 4)) for e in (-1, 1))) * 0.9, F, p))
    return M.join(*out)


def web():
    """Orb webs hung across the eight corners of a frame of twigs, a spider sitting on one of them."""
    rng, out = np.random.default_rng(609), []
    edge = [(a, b) for i, a in enumerate(SIX) for b in SIX[i + 1:] if abs(a @ b) < 0.1]
    for a, b in edge:
        s = np.linspace(0, 1, 7)[:, None]
        p = W.unit(a * (1 - s) + b * s) * 0.94 + rng.normal(size=(7, 3)) * 0.018
        p[0], p[-1] = a * 0.95, b * 0.95
        out.append(M.tube(p, 0.05, 0.05, sides=5))
    for i, c in enumerate(CORNERS):
        F, hub = seat(c, rng.uniform(0, 6)), rng.normal(size=2) * 0.04
        spokes, n = [], 13
        for k in range(n):
            a = spin(k, n, rng.uniform(-0.1, 0.1))
            d = np.array([math.cos(a), math.sin(a)])
            w3 = F @ np.array([d[0], d[1], 0.0])
            reach = min(0.94 * float(_edge(c, w3)), 0.86)
            spokes.append((d, reach))
            out.append(M.place(M.strut((*hub, 0.58), wrap(np.array([[*(d * reach), 0.0]]), 0.92)[0], 0.009, sides=3), F))
        for r in np.linspace(0.12, 0.90, 8):
            pts = [np.array([*hub, 0.58]) * (1 - r) + wrap(np.array([[*(d * q), 0.0]]), 0.92)[0] * r for d, q in spokes]
            out.append(M.place(M.tube(np.array(pts), 0.0085, sides=3, up=(0, 0, 1), closed=True), F))
        if i % 3 == 0:
            s = [lathe([(0.01, 0.03), (0.05, 0.045), (0.055, 0.085), (0.02, 0.125)], 8), outward(M.place(lathe([(0.01, 0.03), (0.03, 0.04), (0.03, 0.07), (0.01, 0.085)], 7), None, (0.07, 0, 0)))]
            for e in (-1, 1):
                s += [M.tube([(0.06, e * 0.02, 0.05), (0.06 + x * 0.5, e * 0.085, 0.11), (0.06 + x, e * 0.15, 0.02)], 0.013, sides=3) for x in (-0.12, -0.04, 0.04, 0.12)]
            out.append(M.place(M.place(M.join(*s), None, (*hub, 0.56)), F))
    return M.join(*out)


def _edge(c, d):
    """How far along the ball from corner direction c, heading d, to the great circle where an axis is nought."""
    best = 9.0
    for i in range(3):
        if c[i] * d[i] < 0:
            best = min(best, math.atan2(abs(c[i]), abs(d[i])))
    return best


def scallops():
    """Scallop shells, ribbed and round-eared, standing out all over like the roof of a grotto."""
    rng, out = np.random.default_rng(611), []
    for n in M.relaxed(22, 611, rounds=40, jitter=0.0):
        F, k, rays = seat(n, rng.uniform(0, 6.28)), rng.uniform(0.85, 1.08), 9
        us = np.linspace(-1.05, 1.05, rays * 2 + 1)
        f = lambda u, r: np.array([r * 0.33 * math.sin(u), -0.09 + 0.085 * math.sin(math.pi * min(1, r)) * math.cos(0.8 * u) + (0.016 if round((u + 1.05) / 2.10 * rays * 2) % 2 else -0.004) * r, 0.02 + r * 0.33 * math.cos(u)])
        shell = outward(M.sheet(f, us, np.linspace(0.10, 1.0, 5), 0.022))
        ear = box3(0.13, 0.03, 0.045, (0, -0.088, 0.035))
        out.append(M.place(M.join(shell, ear) * k, F, n * (0.95 - 0.35 * k)))
    return M.join(*out)


def box3(x, y, z, c):
    p = np.array([(-x, -y), (x, -y), (x, y), (-x, y)], float) / 2
    return outward(M.skin([np.column_stack([p, np.full(4, e * z / 2)]) + c for e in (-1, 1)]))


def tuft():
    """Tufts of grass growing out all round, bent over by their own length, a few in flower."""
    rng, out = np.random.default_rng(613), []
    for i, n in enumerate(M.relaxed(26, 613, rounds=30, jitter=0.3)):
        x, y = W.tangent_pair(n)
        foot = n * 0.40
        for k in range(8):
            a = spin(k, 8, rng.uniform(0, 1))
            d = x * math.cos(a) + y * math.sin(a)
            tip = n * rng.uniform(0.74, 0.93) + d * rng.uniform(0.08, 0.27)
            tip *= min(1, 0.96 / np.linalg.norm(tip))
            out.append(blade(foot + d * 0.018, tip, 0.016, n * 0.05 - d * 0.02, np.cross(n, d), 0.010, 5, lambda t: 1 - 0.9 * t ** 2))
        if i % 3 == 0:
            out.append(M.strut(foot, n * 0.86, 0.013, sides=3))
            out += [M.place(blade((0, 0, 0), (0.085 * math.cos(a), 0.085 * math.sin(a), 0.045), 0.022, (0, 0, 0.012), (-math.sin(a), math.cos(a), 0), 0.010, 4), W.frame(n), n * 0.86) for a in (spin(q, 6) for q in range(6))]
            out.append(M.place(outward(M.spike((0, 0, -0.01), (0, 0, 0.045), 0.024, 6)), W.frame(n), n * 0.86))
    return M.join(*out)


def acorns():
    """Acorns in their cups, on twigs with an oak leaf or two."""
    rng, out, r = np.random.default_rng(615), [], 0.50
    lobes = lambda t: (0.30 + 0.70 * math.sin(math.pi * t) ** 0.7) * (0.70 + 0.30 * math.cos(2 * math.pi * 3.5 * t))
    nodes = M.relaxed(20, 615, rounds=40, jitter=0.1)
    for i, n in enumerate(nodes):
        j = np.argsort(np.linalg.norm(nodes - n, axis=1))[1:3]
        out += [M.tube([n * r, W.unit(n + nodes[q]) * r * 1.05, nodes[q] * r], 0.022, sides=4) for q in j]
        x, y = W.tangent_pair(n)
        lean = W.unit(n + 0.25 * rng.normal() * x + 0.25 * rng.normal() * y)
        nut = [M.strut((0, 0, -0.10), (0, 0, 0.02), 0.022), lathe([(0.03, 0.0), (0.095, 0.03), (0.115, 0.085), (0.108, 0.11), (0.085, 0.10)], 10), lathe([(0.082, 0.085), (0.088, 0.14), (0.082, 0.22), (0.05, 0.275), (0.012, 0.31)], 10)]
        out.append(M.place(M.join(*nut) * rng.uniform(0.9, 1.1), seat(lean), n * 0.60))
        if i % 2:
            a = rng.uniform(0, 6.28)
            d = x * math.cos(a) + y * math.sin(a)
            out.append(blade(n * r, n * 0.74 + d * 0.36, 0.085, n * 0.05, np.cross(n, d), 0.014, 15, lobes))
    return M.join(*out)


def plumes():
    """A ball of plumes, each a curved quill with its vane cut into barbs, all lying the same way round."""
    rng, out = np.random.default_rng(617), []
    for n in M.relaxed(30, 617, rounds=40, jitter=0.1):
        lie = W.unit(np.cross(n, W.unit(np.array([0.3, 1.0, 0.2]))) + 0.25 * rng.normal(size=3))
        lie = W.unit(lie - n * (lie @ n))
        side, L = np.cross(n, lie), rng.uniform(0.52, 0.66)
        s = np.linspace(0, 1, 9)
        quill = [n * (0.56 + 0.36 * math.sin(1.5 * t)) + lie * L * (t ** 1.3 - 0.25) for t in s]
        quill = np.array([q * min(1, 0.95 / np.linalg.norm(q)) for q in quill])
        out.append(M.tube(quill, 0.022, sides=4, taper=lambda t: 1 - 0.7 * t))
        at_q = lambda t: np.array([np.interp(t, s, quill[:, i]) for i in range(3)])
        for t in np.linspace(0.24, 0.98, 9):
            for e in (-1, 1):
                w = 0.125 * math.sin(math.pi * min(1, (t - 0.12) * 1.08)) ** 0.6 + 0.012
                p = at_q(t)
                way = W.unit(at_q(min(1, t + 0.05)) - at_q(t - 0.05))
                tip = p + side * e * w + way * w * 0.75
                out.append(blade(p, tip * min(1, 0.985 / np.linalg.norm(tip)), 0.026, (0, 0, 0), way, 0.010, 3, lambda u: 1 - 0.75 * u))
    return M.join(*out)


def cactus():
    """Round cacti in a ring of rings, ribbed and spined, one in three in flower."""
    rng, out = np.random.default_rng(619), []
    for i, n in enumerate(M.relaxed(14, 619, rounds=40, jitter=0.0)):
        ribs, k, rows = 8, rng.uniform(0.88, 1.06), []
        t = np.arange(ribs * 2) * math.pi / ribs
        star = np.where(np.arange(ribs * 2) % 2, 0.80, 1.0)
        for r, z in ((0.05, 0.0), (0.125, 0.06), (0.158, 0.15), (0.145, 0.245), (0.09, 0.31), (0.02, 0.33)):
            rows.append(np.column_stack([r * star * np.cos(t), r * star * np.sin(t), 0 * t + z]))
        s = [outward(M.skin(rows))]
        for q in range(ribs):
            a = spin(q, ribs)
            for r, z, up in ((0.128, 0.065, -0.4), (0.158, 0.15, 0.0), (0.146, 0.245, 0.5)):
                p = np.array([r * math.cos(a), r * math.sin(a), z])
                for b in (-0.5, 0.0, 0.5):
                    d = W.unit(np.array([math.cos(a + b), math.sin(a + b), up + 0.3 * abs(b)]))
                    s.append(outward(M.spike(p * [0.94, 0.94, 1], p + d * 0.085, 0.0085, 3)))
        if i % 3 == 0:
            s += [blade((0, 0, 0.31), (0.09 * math.cos(a), 0.09 * math.sin(a), 0.385), 0.03, (0, 0, -0.01), (-math.sin(a), math.cos(a), 0), 0.012, 4) for a in (spin(q, 7) for q in range(7))]
        out.append(M.place(M.join(*s) * k, seat(n, rng.uniform(0, 6)), n * (0.95 - 0.385 * k)))
    return M.join(*out)


def jellies():
    """Jellyfish drifting round and round the middle on three levels, bells first, their arms streaming behind."""
    rng, parts = np.random.default_rng(621), []
    def jelly(k):
        bell = lathe([(0.115, 0.0), (0.150, 0.03), (0.150, 0.075), (0.115, 0.135), (0.05, 0.17), (0.01, 0.175)], 12)
        s = [bell, ring(0.145, 0.018, 0.0, 16)]
        for q in range(8):
            a, ph = spin(q, 8), rng.uniform(0, 6)
            r = 0.115 if q % 2 else 0.05
            L = rng.uniform(0.30, 0.48) if q % 2 else rng.uniform(0.22, 0.32)
            u = np.linspace(0, 1, 6)
            s.append(M.tube(np.column_stack([r * math.cos(a) * (1 - 0.35 * u) + 0.022 * np.sin(7 * u + ph), r * math.sin(a) * (1 - 0.35 * u) + 0.022 * np.cos(6 * u + ph), -L * u]), 0.014 if q % 2 else 0.036, sides=4, taper=lambda t: 1 - 0.75 * t))
        return M.join(*s) * k
    for y, r, n, rate, k in ((0.0, 0.70, 6, 9, 1.0), (0.52, 0.50, 4, -12, 0.85), (-0.52, 0.50, 4, -10, 0.85)):
        s = []
        for q in range(n):
            a = spin(q, n, y)
            body = jelly(k * rng.uniform(0.9, 1.05))
            sign = -1 if rate > 0 else 1                        # a positive rate turns toward a smaller angle
            th = a + sign * body[..., 2] / r
            rad = r + body[..., 0]
            s.append(outward(np.stack([rad * np.cos(th), body[..., 1] + y + 0.05 * math.sin(3 * a), rad * np.sin(th)], -1)))
        parts.append((None, UP, rate, M.join(*s)))
    return M.join(hoop(0.05, 0.30, 0.02), hoop(0.05, -0.30, 0.02)), parts


def jaws():
    """Two round jaws and four rows of teeth in each, facing one another across the middle."""
    out = []
    for e in (-1, 1):
        for i, (r, y, n, L) in enumerate(((0.86, 0.30, 26, 0.20), (0.74, 0.46, 22, 0.17), (0.60, 0.61, 17, 0.14), (0.44, 0.74, 12, 0.11))):
            out.append(hoop(r, e * y, 0.055, 0.06, 40))
            for k in range(n):
                a = spin(k, n, 0.3 * i + 0.1 * e)
                foot, tip = at(r, a, e * y), at(r - 0.10, a, e * (y - L * (1 if k % 2 else 0.8)))
                side = np.array([-math.sin(a), 0, math.cos(a)])
                out.append(blade(foot, tip, 0.045 * (1.1 - 0.12 * i), at(0.035, a), side, 0.036, 4, lambda t: 1 - 0.93 * t))
        out += [M.tube([at(0.88, spin(k, 8), e * 0.30), at(0.77, spin(k, 8), e * 0.47), at(0.46, spin(k, 8), e * 0.76)], 0.035, 0.05, up=at(1, spin(k, 8))) for k in range(8)]
    return M.join(*out)


def molecule():
    """A folded molecule: balls of three sizes on sticks, rings of six among them."""
    rng = np.random.default_rng(623)
    ball = lambda p, r: outward(M.place(M.icosphere(1)[0][M.icosphere(1)[1]] * r, None, p))
    out = []
    def hexes(n, R, turn):
        F = seat(n, turn)
        return [F @ np.array([R * math.cos(k * math.pi / 3), R * math.sin(k * math.pi / 3), 0]) + n * 0.74 for k in range(6)]
    rings = [hexes(n, 0.20, rng.uniform(0, 1)) for n in M.relaxed(11, 623, rounds=40, jitter=0.0)]
    for h in rings:
        for k in range(6):
            out += [ball(h[k], 0.058), M.strut(h[k], h[k - 1], 0.026, sides=5)]
            far = min(np.linalg.norm(h[k] - q) for g in rings if g is not h for q in g)
            if far > 0.24:                                      # a free corner carries a small ball
                p = h[k] + W.unit(h[k] + 1.2 * (h[k] - np.mean(h, 0))) * 0.15
                out += [ball(p * min(1, 0.95 / np.linalg.norm(p)), 0.038), M.strut(h[k], p * min(1, 0.95 / np.linalg.norm(p)), 0.018, sides=4)]
    c = [np.mean(h, 0) for h in rings]
    for i in range(len(rings)):
        for j in range(i):
            if np.linalg.norm(c[i] - c[j]) < 0.98:
                a, b = min(((p, q) for p in rings[i] for q in rings[j]), key=lambda s: np.linalg.norm(s[0] - s[1]))
                m = W.unit(a + b) * 0.72
                out += [M.strut(a, m, 0.026, sides=5), M.strut(m, b, 0.026, sides=5), ball(m, 0.078)]
    return M.join(*out)


def caps():
    """Toadstools with their feet together, gills underneath, rings on their stalks."""
    rng, out = np.random.default_rng(625), []
    for n in M.relaxed(19, 625, rounds=40, jitter=0.15):
        k, h, r = rng.uniform(0.8, 1.05), rng.uniform(0.36, 0.52), rng.uniform(0.13, 0.20)
        stalk = lathe([(0.036, 0.0), (0.026, 0.12), (0.022, h)], 7)
        cap = lathe([(0.02, h - 0.004), (r, h - 0.03), (r * 1.02, h - 0.012), (r * 0.86, h + 0.05), (r * 0.5, h + 0.092), (0.02, h + 0.11)], 14)
        gills = [M.strut((0.028 * math.cos(a), 0.028 * math.sin(a), h - 0.02), (r * 0.93 * math.cos(a), r * 0.93 * math.sin(a), h - 0.042), 0.008, 0.035, up=Z) for a in (spin(q, 16) for q in range(16))]
        s = M.join(stalk, cap, ring(0.045, 0.022, h * 0.68, 10, 0.012), *gills)
        out.append(M.place(s, seat(W.unit(n + 0.10 * rng.normal(size=3)), rng.uniform(0, 6)), n * (0.95 - h - 0.115)))
    return M.join(*out)


WILD = {"Clutch": clutch, "Moon": moon, "Coral": coral, "Bones": bones, "Web": web, "Scallops": scallops, "Tuft": tuft, "Acorns": acorns, "Plumes": plumes, "Cactus": cactus,
        "Jaws": jaws, "Molecule": molecule, "Caps": caps}
WORKING_WILD = {"Jellies": jellies}
