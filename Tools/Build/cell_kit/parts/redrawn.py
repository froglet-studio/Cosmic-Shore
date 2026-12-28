"""FOUR NUCLEI DRAWN AGAIN, 2026-12-27: Masks, Moon, Clutch and Coral, which could not be told at a glance beside the newer ones."""
from __future__ import annotations

import functools
import math

import numpy as np
from scipy.spatial import Delaunay

from . import mesh as M
from .household import ball
from .places import lathe, ring, seat
from .wild import blade
from .working import outward

TAU = 2 * math.pi


def inside(p, loop):
    """Which of p (n, 2) lie inside a closed loop (m, 2)."""
    a, b = loop, np.roll(loop, -1, 0)
    x, y = p[:, None, 0], p[:, None, 1]
    span = (a[None, :, 1] > y) != (b[None, :, 1] > y)
    with np.errstate(divide="ignore", invalid="ignore"):
        cut = (b[None, :, 0] - a[None, :, 0]) * (y - a[None, :, 1]) / (b[None, :, 1] - a[None, :, 1]) + a[None, :, 0]
    return (span & (x < cut)).sum(1) % 2 == 1


def shell(outline, holes, relief, step=0.052, deep=0.030):
    """A solid sheet cut to an outline with holes in it, raised by relief(x, y): a mask, or anything stamped out of one."""
    lo, hi = outline.min(0), outline.max(0)
    g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], step), np.arange(lo[1], hi[1], step)), -1).reshape(-1, 2)
    g[:, 0] += (np.round((g[:, 1] - lo[1]) / step) % 2) * step / 2
    edges = np.concatenate([outline, *holes])
    g = g[inside(g, outline) & (np.linalg.norm(g[:, None] - edges[None], axis=2).min(1) > step * 0.55)]
    for h in holes:
        g = g[~inside(g, h)]
    p = np.concatenate([edges, g])
    tri = Delaunay(p).simplices
    c = p[tri].mean(1)
    keep = inside(c, outline)
    for h in holes:
        keep &= ~inside(c, h)
    q = np.column_stack([p, relief(p[:, 0], p[:, 1])])[tri[keep]]
    e = 1e-3
    x, y = q[..., 0], q[..., 1]
    n = np.stack([(relief(x - e, y) - relief(x + e, y)) / (2 * e), (relief(x, y - e) - relief(x, y + e)) / (2 * e), np.ones_like(x)], -1)
    return M.thicken(q, n / np.linalg.norm(n, axis=-1, keepdims=True), deep)


def masks():
    """Carnival masks, cut right through at the eyes and the mouth: one laughs, one weeps, one has a beak, one is a cat, one is the sun."""
    bump = lambda x, y, cx, cy, sx, sy: np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    def mask(kind):
        t = np.arange(40) * TAU / 40
        w, h = 0.235, 0.300
        rim = np.column_stack([w * np.cos(t) * (1 + 0.13 * np.sin(t)), h * np.sin(t)])
        if kind == "cat":
            rim[:, 1] += 0.13 * (np.exp(-((np.abs(t - math.pi / 2) - 0.62) / 0.17) ** 2)) - 0.02
        elif kind == "sun":
            rim = np.column_stack([np.cos(t), np.sin(t)]) * (0.235 + 0.10 * (np.arange(40) % 4 == 0) + 0.02 * (np.arange(40) % 4 == 2))[:, None]
        elif kind == "half":
            rim = np.column_stack([0.275 * np.cos(t) * (1 + 0.10 * np.sin(t)), 0.02 + 0.135 * np.sin(t) + 0.05 * np.cos(t) ** 2 - 0.05 * np.exp(-(np.cos(t) / 0.25) ** 2) * (np.sin(t) < 0)])
        q = np.arange(12) * TAU / 12
        slant = {"laugh": 0.0, "weep": -0.35, "beak": 0.0, "cat": 0.45, "sun": 0.0, "half": 0.30}[kind]
        tall = {"laugh": 0.030, "weep": 0.030, "beak": 0.042, "cat": 0.036, "sun": 0.026, "half": 0.036}[kind]
        wide = 0.042 if kind == "beak" else 0.055
        ex, ey = (0.100, 0.065) if kind not in ("sun",) else (0.085, 0.045)
        eyes = [np.column_stack([e * ex + wide * np.cos(q), ey + tall * np.sin(q) + e * slant * wide * np.cos(q)]) for e in (-1, 1)]
        if kind == "laugh":                                                             # an eye that is shut with laughing
            eyes = [np.column_stack([e * ex + wide * np.cos(q), ey + 0.026 * np.cos(q * 0 + 0) * (1 - np.cos(q) ** 2) + 0.018 * np.sin(q)]) for e in (-1, 1)]
        holes = list(eyes)
        k = np.linspace(-1, 1, 9)
        if kind in ("laugh", "sun"):
            s = 1.0 if kind == "laugh" else 0.72
            holes.append(np.concatenate([np.column_stack([0.130 * s * k, -0.115 - 0.012 * s * (1 - k ** 2)]), np.column_stack([0.112 * s * k[::-1][1:-1], -0.120 - 0.098 * s * (1 - k[::-1][1:-1] ** 2)])]))
        elif kind == "weep":
            holes.append(np.concatenate([np.column_stack([0.105 * k, -0.200 + 0.070 * (1 - k ** 2)]), np.column_stack([0.085 * k[::-1][1:-1], -0.200 + 0.022 * (1 - k[::-1][1:-1] ** 2)])]))
        def relief(x, y):
            z = 0.12 * (1 - (x / 0.30) ** 2 - 0.55 * (y / 0.34) ** 2)
            z = z + 0.020 * (bump(x, y, -0.10, ey + 0.060, 0.07, 0.022) + bump(x, y, 0.10, ey + 0.060, 0.07, 0.022))
            if kind != "beak":
                z = z + (0.075 if kind != "cat" else 0.045) * bump(x, y, 0, -0.025, 0.030, 0.052)
            if kind == "laugh":
                z = z + 0.030 * (bump(x, y, -0.13, -0.05, 0.05, 0.04) + bump(x, y, 0.13, -0.05, 0.05, 0.04))
            return z
        s = [shell(rim, holes, relief)]
        lift = lambda c: np.column_stack([c, relief(c[:, 0], c[:, 1]) + 0.010])
        s += [M.tube(lift(np.concatenate([c, c[:1]])[:-1]), 0.013, 0.016, up=(0, 0, 1), closed=True, sides=4) for c in holes]
        if kind == "beak":
            s.append(M.tube([(0, 0.005, 0.10), (0, -0.015, 0.21), (0, -0.075, 0.31), (0, -0.165, 0.375)], 0.105, 0.115, up=(1, 0, 0), sides=8, taper=lambda u: 1.0 - 0.93 * u ** 0.9))
        elif kind == "cat":
            s += [M.tube([(e * 0.05, -0.055 - 0.02 * j, 0.115), (e * 0.17, -0.045 - 0.035 * j, 0.125), (e * 0.30, -0.02 - 0.055 * j, 0.09)], 0.009, sides=3) for e in (-1, 1) for j in range(3)] + [outward(M.spike((0, -0.045, 0.14), (0, -0.075, 0.185), 0.026, 4))]
        elif kind == "weep":
            s += [outward(M.spike((e * 0.115, z, 0.115), (e * 0.115, z + 0.055, 0.115), 0.017, 6, shoulder=0.35)) for e, z in ((1, -0.05), (-1, -0.02), (1, -0.13))]
        elif kind == "half":                                                            # plumes over the brow, a stick to hold it by
            s += [blade((0.03 * j, 0.13, 0.08), (0.085 * j, 0.36 - 0.016 * j * j, 0.05), 0.030, (0.02 * j, 0, 0.03), (1, 0, 0), 0.010, 6) for j in (-3, -2, -1, 0, 1, 2, 3)] + [M.strut((0.265, 0.02, 0.02), (0.30, -0.40, 0.02), 0.018, sides=5)]
        if kind in ("laugh", "weep", "cat"):
            s += [M.tube([(e * 0.235, 0.05, 0.02), (e * 0.30, 0.02, 0.0), (e * (0.28 + 0.03 * j), -0.10, -0.01), (e * (0.33 + 0.03 * j), -0.20 - 0.03 * j, 0.01)], 0.024, 0.006, sides=4) for e in (-1, 1) for j in (0, 1)]
        return M.join(*s)
    kinds = ("laugh", "beak", "half", "weep", "cat", "sun", "laugh", "weep", "beak", "half", "cat")
    made = {k: mask(k) for k in set(kinds)}
    out = []
    for i, n in enumerate(M.relaxed(len(kinds), 1301, rounds=60, jitter=0.0)):
        n = n / np.linalg.norm(n)
        up = np.array([0, 1.0, 0]) - n * n[1]                                            # every face the right way up, as they hang on a wall
        up = np.array([0, 0, 1.0]) if np.linalg.norm(up) < 0.25 else up / np.linalg.norm(up)
        up = up - n * (n @ up); up /= np.linalg.norm(up)
        out.append(M.place(made[kinds[i]] * 1.12, np.column_stack([np.cross(up, n), up, n]), n * 0.58))
    return M.join(*out)


def moon():
    """The month: eight moons round a full one, each lit a little further round than the last."""
    def lit(share, r):
        """The lit part of a moon seen from outside, share from 0 (new) to 1 (full): a slice of a ball between its edge and the shadow's."""
        v = np.linspace(-math.pi / 2, math.pi / 2, 13)
        a0, a1 = -math.pi / 2, -math.pi / 2 + math.pi * share
        rows = []
        for u in np.linspace(a0, a1, max(3, int(12 * share) + 2)):
            rows.append(np.column_stack([r * np.cos(v) * math.sin(u), r * np.sin(v), r * np.cos(v) * math.cos(u)]))
        g = np.array(rows)
        n = g / r
        tri = np.concatenate([np.stack([g[:-1, :-1], g[1:, :-1], g[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([g[:-1, :-1], g[1:, 1:], g[:-1, 1:]], 2).reshape(-1, 3, 3)])
        nor = np.concatenate([np.stack([n[:-1, :-1], n[1:, :-1], n[1:, 1:]], 2).reshape(-1, 3, 3), np.stack([n[:-1, :-1], n[1:, 1:], n[:-1, 1:]], 2).reshape(-1, 3, 3)])
        ok = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) > 1e-7
        return M.thicken(tri[ok], nor[ok], 0.12 * r)
    def craters(r, spots):
        s = []
        for a, b, q in spots:
            n = np.array([math.cos(b) * math.sin(a), math.sin(b), math.cos(b) * math.cos(a)])
            s.append(M.place(ring(q * r, 0.055 * r, 0, 12, 0.06 * r), seat(n), n * r * math.sqrt(1 - q * q) * 1.01))
        return s
    out, r = [], 0.215
    outline = lambda: ring(r * 0.985, 0.012, 0, 30)                                       # the rest of it, by earthshine
    for k, (share, back) in enumerate(((0.16, 0), (0.42, 0), (0.62, 0), (0.86, 0), (1.0, 0), (0.86, 1), (0.62, 1), (0.42, 1), (0.16, 1))):
        a = TAU * k / 9 + 0.35
        n = np.array([math.cos(a), 0.0, math.sin(a)])
        spots = [(-1.05, 0.25, 0.22), (-0.62, -0.42, 0.28), (-0.15, 0.40, 0.20), (0.10, -0.12, 0.30), (0.62, 0.28, 0.18), (0.75, -0.45, 0.20)]
        s = M.join(lit(share, r), *craters(r, [c for c in spots if c[0] + c[2] < -math.pi / 2 + math.pi * share]), outline())
        if back:
            s = (s * np.array([-1.0, 1, 1]))[:, ::-1]
        up = np.array([0, 1.0, 0])
        out.append(M.place(s, np.column_stack([np.cross(up, n), up, n]), n * 0.735 + np.array([0, 0.16 * math.sin(2 * a), 0])))
    rng = np.random.default_rng(1303)
    full = [(rng.uniform(-math.pi, math.pi), math.asin(rng.uniform(-0.95, 0.95)), q) for q in (0.42, 0.34, 0.30, 0.26, 0.24, 0.22, 0.20, 0.20, 0.17, 0.17, 0.15, 0.15, 0.13, 0.13, 0.11, 0.11)]
    out += [ball((0, 0, 0), (0.30,) * 3, 2), *craters(0.30, full)]
    for k in range(26):                                                                  # and the stars it goes by
        n = rng.normal(size=3); n /= np.linalg.norm(n)
        if abs(n[1]) < 0.55:
            continue
        p, h = n * rng.uniform(0.55, 0.90), rng.uniform(0.030, 0.055)
        out += [outward(M.spike(p, p + h * d, h * 0.22, 3)) for d in np.concatenate([np.eye(3), -np.eye(3)])]
    return M.join(*out)


def clutch():
    """A clutch of eggs on the day: some still speckled and whole, some with a crack going round, some with somebody looking out."""
    n_ = 14
    t = np.arange(n_) * TAU / n_
    prof = lambda z: 0.150 * math.sqrt(max(1 - ((z - 0.155) / (0.158 if z < 0.155 else 0.235)) ** 2, 0.0))
    zig = 0.225 + 0.030 * np.where(np.arange(n_) % 2, 1, -1)
    rng = np.random.default_rng(1305)
    loop = lambda z, k=1.0: np.column_stack([np.array([prof(q) for q in np.broadcast_to(z, n_)]) * k * np.cos(t), np.array([prof(q) for q in np.broadcast_to(z, n_)]) * k * np.sin(t), np.broadcast_to(z, n_)])
    def spots(top, count):
        s = []
        for _ in range(count):
            z, a, q = rng.uniform(0.05, top), rng.uniform(0, TAU), rng.uniform(0.013, 0.024)
            r = prof(z)
            n = np.array([math.cos(a), math.sin(a), 0.6 * (z - 0.155) / 0.2])
            s.append(M.place(lathe([(q, -0.004), (q * 0.8, 0.007), (q * 0.1, 0.008)], 6), seat(n / np.linalg.norm(n)), (r * math.cos(a), r * math.sin(a), z)))
        return s
    def whole():
        return M.join(outward(M.skin([loop(z) for z in (0.004, 0.03, 0.08, 0.14, 0.20, 0.26, 0.32, 0.365, 0.386)])), *spots(0.33, 16))
    def cup():
        rows = [loop(z) for z in (0.004, 0.03, 0.08, 0.14)] + [loop(zig)]
        inner = [loop(zig, 0.90), loop(0.14, 0.90), loop(0.09, 0.88)]
        return outward(M.skin(rows + inner))
    def lid():
        rows = [loop(zig, 0.90), loop(zig)] + [loop(z) for z in (0.30, 0.345, 0.375, 0.386)]
        return outward(M.skin(rows))
    def chick():
        s = [ball((0, 0, 0.165), (0.112, 0.112, 0.105), 1), ball((0, 0.012, 0.300), (0.080, 0.078, 0.076), 1), outward(M.spike((0, 0.082, 0.295), (0, 0.140, 0.285), 0.022, 4))]
        s += [ball((e * 0.034, 0.074, 0.322), (0.013,) * 3, 0) for e in (-1, 1)] + [outward(M.spike((x, 0, 0.365), (2.2 * x, -0.02, 0.430), 0.010, 3)) for x in (-0.014, 0, 0.014)]
        return M.join(*s, *(blade((e * 0.095, 0.0, 0.19), (e * 0.185, 0.03, 0.262), 0.036, (0, 0, 0.012), (0, 1, 0), 0.012, 5) for e in (-1, 1)))
    out = []
    for i, n in enumerate(M.relaxed(16, 1307, rounds=60, jitter=0.0)):
        kind, F = i % 4, seat(n, rng.uniform(0, TAU))
        if kind in (0, 2):
            s = whole()
        elif kind == 1:                                                                  # out, with the lid still on
            c, q = math.cos(0.32), math.sin(0.32)
            s = M.join(cup(), *spots(0.17, 7), chick(), M.place(lid() - np.array([0, 0, 0.23]), np.array([[1, 0, 0], [0, c, -q], [0, q, c]]), (0, -0.045, 0.372)) * np.array([1, 1, 1.0]))
        else:                                                                            # a crack all the way round, and a gap
            c, q = math.cos(0.20), math.sin(0.20)
            s = M.join(cup(), *spots(0.17, 7), M.place(lid() - np.array([0, 0, 0.23]), np.array([[c, 0, q], [0, 1, 0], [-q, 0, c]]), (0.0, 0, 0.275)), ball((0, 0, 0.17), (0.115,) * 3, 1))
        out.append(M.place(s * 0.98, F, n * 0.50))
    return M.join(*out)


def coral():
    """Staghorn coral: thick branches leaving one foot, forking and forking, every one ending in a blunt pale tip."""
    rng, out = np.random.default_rng(1309), []
    unit = lambda v: v / np.linalg.norm(v)
    tips = [(d * 0.16, unit(d), 0.105) for d in M.relaxed(13, 1309, rounds=60, jitter=0.0)]
    out.append(ball((0, 0, 0), (0.20, 0.20, 0.20), 1))
    taken = [t[0] for t in tips]
    for step in range(5):
        new = []
        for p, d, w in tips:
            forks = 1 if step == 0 else 2
            side = unit(np.cross(d, rng.normal(size=3)))
            for k in range(forks):
                e = unit(d + (0.0 if forks == 1 else (0.62 if k else -0.50)) * side + 0.30 * unit(p))
                long = (0.23, 0.19, 0.17, 0.145, 0.13)[step]
                q = p + e * long
                if np.linalg.norm(q) > 0.94 or any(np.linalg.norm(q - o) < 0.092 for o in taken):
                    q = p + e * long * 0.55                                              # no room: a stub
                    out.append(M.tube([p - e * 0.02, p + (q - p) * 0.6, q], w, sides=6, taper=lambda t: 1.0 - 0.45 * t ** 2))
                    continue
                mid = (p + q) / 2 + 0.10 * long * side * (1 if k else -1)
                out.append(M.tube([p - e * 0.02, mid, q], w, sides=6 if step < 3 else 5, taper=lambda t: 1.0 - 0.16 * t))
                new.append((q, e, w * 0.84)); taken.append(q)
                for _ in range(1 if step < 4 else 0):                                     # a cup on it
                    s, a = rng.uniform(0.2, 0.9), unit(np.cross(e, rng.normal(size=3)))
                    o = p + (q - p) * s + a * w * 0.42
                    out.append(outward(M.spike(o, o + (0.8 * a + 0.5 * e) * 0.030, 0.014, 4, shoulder=0.6)))
        tips = new
    out += [ball(p, (w * 0.62,) * 3, 0) for p, d, w in tips]
    return M.join(*out)


def fitted(make):
    """The same, as large as the ball allows."""
    @functools.wraps(make)
    def drawn():
        s = make()
        return s * (0.97 / np.linalg.norm(s.reshape(-1, 3), axis=1).max())
    return drawn


AGAIN = {name: fitted(make) for name, make in {"Masks": masks, "Moon": moon, "Clutch": clutch, "Coral": coral}.items()}
