"""The nuclei: what stands at a cell's centre and shows who holds it. Each function returns a triangle soup about the
origin; `cell_parts` sizes it so its half-extent is the shipped nucleus's 391.911 units, which IS the control zone
(Cell measures the renderer's bounds). A nucleus has no collider, so every one of these can be flown through: leave
doors. No up: seat a form on the sphere's own figures, or let it be one body with an axis."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .membranes import thicket, tree


def net(points, tris, width, depth, radius=1.0, sides=4, pinch=1.0, bow=0.0):
    """The Voronoi net of a point set as bars on a sphere; depth looks away from the centre."""
    corners, edges = M.dual(tris, points)
    out = []
    for i, j, _p, _q in edges:
        a, b = corners[i] * radius, corners[j] * radius
        out.append(M.strut(a, b, width, depth, up=(a + b) / 2, sides=sides, pinch=pinch))
    del bow
    return np.concatenate(out)


def radiolarian():
    """Three glass shells, one inside another, joined by twelve spokes."""
    v2, t2 = M.icosphere(2)
    v1, t1 = M.icosphere(1)
    v0, t0 = M.icosphere(0)
    out = [net(v2, t2, 0.026, 0.05), net(v1, t1, 0.024, 0.036, 0.56), net(v0, t0, 0.022, 0.03, 0.24)]
    # pores of the inner shells face pores of the outer: the spokes run where twelve five-sided pores line up
    corners, edges = M.dual(t2, v2)
    ring = {}
    for i, j, p, q in edges:
        for s in (p, q):
            if s < 12:
                ring.setdefault(s, set()).update((i, j))
    for s in range(12):
        hub = v0[s] * 0.86
        out += [M.strut(hub, corners[c] * 0.985, 0.014, up=v0[s], sides=3) for c in sorted(ring[s])]
        out.append(M.tube([v0[s] * r for r in (0.22, 0.4, 0.86)], 0.03, sides=4, taper=lambda t: 0.6 + 0.4 * t))
    return M.join(*out)


def gyroid():
    """A ball of tunnels: the gyroid's own net, every passage joining three others and none of them level."""
    k = 2 * math.pi / 1.06

    def solid(p):
        x, y, z = (p[..., i] * k + 0.9 for i in range(3))
        g = np.sin(x) * np.cos(y) + np.sin(y) * np.cos(z) + np.sin(z) * np.cos(x)
        return np.maximum((0.98 - g) / (k * 1.2), np.linalg.norm(p, axis=-1) - 1)
    return M.smooth(M.nets(solid, -1.09, 1.09, 0.0625), 4)


def seedhead():
    """A dandelion clock: every seed on its own stalk, every parachute open."""
    v, _t = M.icosphere(2)
    ball, faces = M.icosphere(1)
    out = [ball[faces] * 0.13]
    for i, d in enumerate(v):
        F = W.frame(d)
        out.append(M.spike(d * 0.10, d * 0.90, 0.0095, sides=3))
        out.append(M.place(M.spike((0, 0, 0), (0, 0, 0.13), 0.024, sides=4), F, d * 0.115))
        for a in np.arange(7) * 2 * math.pi / 7 + i * W.GOLDEN:
            tip = F @ np.array([0.120 * math.cos(a), 0.120 * math.sin(a), 0.985])
            out.append(M.spike(d * 0.885, tip, 0.0085, sides=3))
    return M.join(*out)


def sightlines(soup, n=500, seed=2):
    """The share of sight lines from outside to a point inside (within 0.7 of the centre) that nothing blocks. A nucleus is
    where a cell is held: pilots lay their prisms in it, so it must not hide them."""
    rng = np.random.default_rng(seed)
    eye = W.unit(rng.normal(size=(n, 3))) * 3.0
    at = W.unit(rng.normal(size=(n, 3))) * 0.7 * rng.random((n, 1)) ** (1 / 3)
    a, e1, e2 = soup[:, 0], soup[:, 1] - soup[:, 0], soup[:, 2] - soup[:, 0]
    clear = 0
    for o, p in zip(eye, at):
        d = p - o
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        inv = 1 / np.where(np.abs(det) < 1e-12, np.inf, det)
        s = o - a
        u = (s * h).sum(1) * inv
        q = np.cross(s, e1)
        v = (q @ d) * inv
        t = (e2 * q).sum(1) * inv
        clear += not ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0) & (t < 1) & (det != 0)).any()
    return clear / n


def windings():
    """One cord wound round and round a ball, each turn leaning a little on the last."""
    turns, lean = 17, math.radians(65)
    n = turns * 46
    t = np.arange(n) / n * 2 * math.pi
    a, b = turns * t, -(turns - 1 - 12) * t
    # a circle leaning by `lean` whose lean goes round: it closes because both counts are whole
    x, y, z = np.cos(a), np.sin(a) * math.cos(lean), np.sin(a) * math.sin(lean)
    p = np.column_stack([x * np.cos(b) - y * np.sin(b), z, x * np.sin(b) + y * np.cos(b)])
    p = p * (0.955 + 0.035 * np.sin(a * 2 + b))[:, None]
    return M.tube(p, 0.062, 0.034, up=lambda q: q, sides=4, closed=True)


def bud():
    """A flower half open, worn down to its veins: two rows of lace petals, the inner still closing on itself."""
    out = []
    for R, count, turn, open_ in ((1.0, 7, 0.0, 1.0), (0.66, 5, 0.35, 0.5)):
        half = math.pi / count * 0.86
        for k in range(count):
            phi = turn + 2 * math.pi * k / count

            def petal(s, q, R=R, phi=phi, half=half, open_=open_):
                # s 0 at the foot, 1 at the tip; q -1..1 across. The outline is a leaf's, the tip turns out
                th = math.radians(168 - 140 * s)
                across = half * max(0.0, math.sin(math.pi * (0.05 + 0.95 * s) ** 0.9)) ** 0.62
                r = R * (0.88 + 0.06 * q * q * math.sin(math.pi * s) + 0.12 * open_ * max(0, s - 0.6) / 0.4)
                a = phi + q * across
                return np.array([r * math.sin(th) * math.cos(a), r * math.cos(th), r * math.sin(th) * math.sin(a)])
            up = lambda p: p
            along = np.linspace(0, 1, 17)
            out.append(M.tube([petal(s, 0) for s in along], 0.050 * R, 0.034 * R, up, taper=lambda t: 1.1 - 0.7 * t))
            for side in (-1, 1):
                out.append(M.tube([petal(s, side) for s in along], 0.036 * R, 0.028 * R, up, taper=lambda t: 1.1 - 0.4 * t))
                for s0 in np.linspace(0.06, 0.80, 8):
                    vein = [petal(s0 + 0.13 * q, side * q) for q in (0, 0.33, 0.67, 1)]
                    out.append(M.tube(vein, 0.018 * R, 0.022 * R, up, taper=lambda t: 1.2 - 0.5 * t))
    # stamens: what the petals keep
    for i in range(15):
        d = W.fibonacci(30)[i]
        tip = np.array([d[0] * 0.30, 0.14 + 0.16 * d[1], d[2] * 0.30])
        foot = np.array([d[0] * 0.07, -0.60, d[2] * 0.07])
        out.append(M.tube([foot, foot * 0.5 + tip * 0.35, tip], 0.02, sides=3))
        out.append(M.place(M.icosphere(0)[0][M.icosphere(0)[1]], None, tip, 0.042))
    return M.join(*out)


DOORS = W.unit(np.array([(1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1)], float))


def druse():
    """A geode broken open on four sides: a rough rind, and crystals crowding inward from it."""
    rng = np.random.default_rng(7)
    v, t = M.icosphere(3)
    rough = rng.uniform(0.955, 1.0, len(v))
    open_ = lambda d: (d @ DOORS.T).max(-1) > math.cos(math.radians(44))
    mid = W.unit(v[t].mean(1))
    keep = ~open_(mid)
    t = t[keep]
    outer, inner = v * rough[:, None], v * 0.90
    side = {}
    for a, b, c in t.tolist():
        for e in ((a, b), (b, c), (c, a)):
            if (e[1], e[0]) in side:
                del side[(e[1], e[0])]
            else:
                side[e] = 1
    rim = np.array(list(side))
    a, b = rim[:, 0], rim[:, 1]
    out = [outer[t], inner[t][:, ::-1], np.stack([outer[a], inner[b], outer[b]], 1), np.stack([outer[a], inner[a], inner[b]], 1)]
    seats = M.relaxed(260, 5)
    for d in seats:
        near = (d @ DOORS.T).max()
        if near > math.cos(math.radians(47.5)):
            continue
        big = rng.random() ** 2.2
        lean = W.unit(-d + rng.normal(size=3) * 0.20)
        length = 0.18 + 0.42 * big
        out.append(M.spike(d * 0.92, d * 0.92 + lean * length, 0.034 + 0.058 * big, sides=6, shoulder=0.72, turn=rng.uniform(0, 1)))
    return M.join(*out)


def hilbert(order):
    """The cells of a cube, in the order of Hilbert's curve."""
    n = 1 << order
    out = []
    for h in range(n ** 3):
        x = [0, 0, 0]
        for i in range(order * 3):
            if h >> (order * 3 - 1 - i) & 1:
                x[i % 3] |= 1 << (order - 1 - i // 3)
        t = x[2] >> 1
        for i in (2, 1):
            x[i] ^= x[i - 1]
        x[0] ^= t
        q = 2
        while q != n:
            p = q - 1
            for i in (2, 1, 0):
                if x[i] & q:
                    x[0] ^= p
                else:
                    t = (x[0] ^ x[i]) & p
                    x[0] ^= t
                    x[i] ^= t
            q <<= 1
        out.append(x)
    return np.array(out, float)


def chromatin():
    """What a real nucleus holds: one long thread folded into a ball without a knot, beaded all the way."""
    c = hilbert(2)
    c = (c - 1.5) / 1.5
    # the cube's cells pushed out into a ball
    m = np.abs(c).max(1, keepdims=True)
    c = c / np.linalg.norm(c, axis=1, keepdims=True) * m * (0.90 + 0.0 * m)
    for _ in range(3):                                         # Chaikin: round the corners
        q = np.empty((2 * len(c) - 2, 3))
        q[0::2], q[1::2] = c[:-1] * 0.75 + c[1:] * 0.25, c[:-1] * 0.25 + c[1:] * 0.75
        c = np.vstack([c[:1], q, c[-1:]])
    p = W.resample(c, 0.036)
    out = [M.tube(p, 0.062, sides=5)]
    for i in range(3, len(p) - 3, 6):                          # a bead every so often, like the histones
        F = W.frame(p[i + 1] - p[i - 1])
        rings = [M.loop(6, r) @ F.T + p[i] + F[:, 2] * z for r, z in ((0.05, -0.052), (0.082, -0.02), (0.082, 0.02), (0.05, 0.052))]
        out.append(M.skin(rings))
    return M.join(*out)


def desertrose():
    """A gypsum rose: thin round blades with cut rims, grown through one another in clusters, round a hollow."""
    rng = np.random.default_rng(12)
    out = []
    for d in M.relaxed(17, 3, rounds=30):
        e1, e2 = W.tangent_pair(d)
        turn = rng.uniform(0, math.pi)
        for j in range(3):                                     # three blades to a cluster, crossing on one line
            a = turn + j * math.pi / 3 + rng.normal() * 0.14
            side = e1 * math.cos(a) + e2 * math.sin(a)
            r = (0.34, 0.27, 0.22)[j] * rng.uniform(0.9, 1.12)
            k = 11
            t = np.arange(k) * 2 * math.pi / k + rng.uniform(0, 1)
            rim = r * rng.uniform(0.88, 1.06, k)[:, None] * np.column_stack([np.cos(t), 0.86 * np.sin(t)])
            lean = d + 0.22 * rng.normal() * np.cross(d, side)
            F = np.column_stack([side, W.unit(np.cross(lean, side)), W.unit(np.cross(side, np.cross(lean, side)))])
            out.append(M.place(M.slab(rim, 0.052, bevel=0.42), F, d * (0.985 - r * 0.86)))
    return M.join(*out)


def peel():
    """The rind of a fruit taken off in one ribbon, and a second ribbon wound the other way inside it."""
    out = []
    for R, turns, share, hand in ((0.985, 7, 0.34, 1), (0.58, 4, 0.24, -1)):
        gap = math.pi / turns                                 # polar angle between one turn and the next

        def rind(s, q, R=R, turns=turns, share=share, hand=hand, gap=gap):
            c = 0.06 + (math.pi - 0.12) * s
            half = gap * share / 2 * min(1, math.sin(c) * 2.4 + 0.12)
            th = min(math.pi, max(0.0, c + q * half))
            a = hand * 2 * math.pi * turns * s
            return [R * math.sin(th) * math.cos(a), R * math.cos(th), R * math.sin(th) * math.sin(a)]
        n = 34 * turns
        out.append(M.sheet(rind, np.linspace(0, 1, n), (-1, -0.35, 0.35, 1), lambda s, q: 0.012 if abs(q) == 1 else 0.05 * R))
    s = M.join(*out)
    return s if M.volume(s) > 0 else s[:, ::-1]


def meander():
    """A brain coral's ridges: a labyrinth over the ball with a floor you can see the inside through."""
    v, t, u = M.fingerprint(4, 6.5, 21, steps=700)

    def solid(p):
        r = np.linalg.norm(p, axis=-1)
        d = (p / np.maximum(r, 1e-6)[..., None]).reshape(-1, 3)
        w = np.empty(len(d))
        for k in range(0, len(d), 4000):
            c = d[k:k + 4000] @ v.T
            i = np.argpartition(-c, 4, axis=1)[:, :4]
            g = 1 / (1.0004 - np.take_along_axis(c, i, 1))
            w[k:k + 4000] = (u[i] * g).sum(1) / g.sum(1)
        w = w.reshape(r.shape)
        ridge = (0.12 - w) * 0.10
        return np.maximum(np.maximum(ridge, r - (0.955 + 0.045 * np.clip(w, 0, 1))), 0.80 - r)
    return M.smooth(M.nets(solid, -1.07, 1.07, 0.066), 4)


def basalt():
    """A causeway bent into a ball: six-sided columns standing outward, broken at steps, whole faces of them gone."""
    p = M.relaxed(210, 14, rounds=25)
    corners, edges = M.dual(M.hull(p), p)
    cell = {}
    for i, j, a, b in edges:
        for s in (a, b):
            cell.setdefault(s, set()).update((i, j))
    tall = thicket(p, 41)
    out = []
    for s, ring in cell.items():
        if tall[s] < 0.32:
            continue
        c = corners[sorted(ring)]
        x, y = W.tangent_pair(p[s])
        c = c[np.argsort(np.arctan2(c @ y, c @ x))]
        c = p[s] + (c - p[s]) * 0.90
        top = 0.80 + 0.20 * min(1.0, round(tall[s] * 5) / 5)
        crown = c * top
        solid = M.skin([c * 0.58, crown * 0.975, crown.mean(0) + (crown - crown.mean(0)) * 0.84])
        out.append(solid if M.volume(solid - solid.mean((0, 1))) > 0 else solid[:, ::-1])
    return M.join(*out)


def knot():
    """One rope tied in itself and pulled into a ball: it never ends and never touches."""
    t = np.arange(420) * 2 * math.pi / 420
    c = np.column_stack([np.cos(3 * t + 0.7), np.cos(4 * t + 0.2), np.cos(7 * t)])
    m = np.abs(c).max(1, keepdims=True)
    c = c / np.linalg.norm(c, axis=1, keepdims=True) * m * 0.93
    c = W.resample(np.vstack([c, c[:1]]), 0.045)[:-1]
    out = []
    for k in range(3):                                         # three strands laid together, twisting as they go
        n = len(c)
        T = W.unit(np.roll(c, -1, 0) - np.roll(c, 1, 0))
        X = W.unit(np.cross(T, c + 1e-6))
        Y = np.cross(T, X)
        a = 2 * math.pi * (np.arange(n) * round(n / 16) / n + k / 3)
        out.append(M.tube(c + 0.036 * (np.cos(a)[:, None] * X + np.sin(a)[:, None] * Y), 0.062, sides=4, closed=True, up=lambda q: q))
    return M.join(*out)


def armillary():
    """Rings within rings, each hung on two pivots from the one outside it and tipped its own way."""
    out = []
    F = np.eye(3)
    r = 0.985
    for k, tip in enumerate((0.0, 1.0, 1.25, 0.9, 1.3)):
        c, s = math.cos(tip), math.sin(tip)
        F = F @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])   # tip about the pivots it hangs from
        a = np.arange(48) * 2 * math.pi / 48
        circle = np.column_stack([np.cos(a), np.sin(a), 0 * a]) * r
        out.append(M.place(M.tube(circle, 0.135, 0.045, up=lambda q: q, closed=True), F))
        for b in a[::4]:                                       # the marks round its rim
            d = np.array([math.cos(b), math.sin(b), 0])
            out.append(M.place(M.strut(d * (r - 0.052), d * (r - 0.012), 0.022, 0.07, up=(0, 0, 1)), F))
        F = F @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])   # the next hangs a quarter turn round
        inner = r - 0.155
        if k < 4:
            for e in (1, -1):
                out.append(M.place(M.spike((e * (r - 0.01), 0, 0), (e * (inner - 0.03), 0, 0), 0.045, 6, shoulder=0.6), F))
        r = inner
    return M.join(*out)


def shattered():
    """A shell the moment after it broke: the pieces of one side still nearly fit, the other side is on its way out."""
    rng = np.random.default_rng(33)
    blow = W.unit(np.array([0.5, 0.45, 0.74]))
    out = []
    for n, R, thick in ((64, 0.80, 0.055), (30, 0.42, 0.045)):
        p = M.relaxed(n, n, rounds=6, jitter=0.9)
        corners, edges = M.dual(M.hull(p), p)
        cell = {}
        for i, j, a, b in edges:
            for s in (a, b):
                cell.setdefault(s, set()).update((i, j))
        for s, ring in cell.items():
            c = corners[sorted(ring)]
            side = float(p[s] @ blow)
            gone = max(0.0, side * 0.5 + 0.5) ** 1.8
            if rng.random() < 0.27 + 0.42 * gone:
                continue
            x, y = W.tangent_pair(p[s])
            c = c[np.argsort(np.arctan2(c @ y, c @ x))]
            c = c.mean(0) + (c - c.mean(0)) * (0.965 - 0.20 * gone)
            hub = c.mean(0)
            v = np.vstack([c * (R + thick / 2), W.unit(hub) * (R + thick / 2), c * (R - thick / 2), W.unit(hub) * (R - thick / 2)])
            k = len(c)
            tri = []
            for i in range(k):
                j = (i + 1) % k
                tri += [(i, j, k), (k + 1 + j, k + 1 + i, 2 * k + 1), (j, i, k + 1 + i), (j, k + 1 + i, k + 1 + j)]
            solid = v[np.array(tri)]
            m = hub * R
            q = rng.normal(size=3) * 0.75 * gone
            ang = np.linalg.norm(q) + 1e-9
            u = q / ang
            K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
            Q = np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
            solid = (solid - m) @ Q.T + m + p[s] * 0.30 * gone
            out.append(solid if M.volume(solid - solid.mean((0, 1))) > 0 else solid[:, ::-1])
    return M.join(*out)


def rootball():
    """What a strangler leaves when its tree has rotted away: roots that forked, met and held, round nothing."""
    p = M.relaxed(330, 51, rounds=6, jitter=1.0)
    crown = [int((p @ W.unit(np.array(q))).argmax()) for q in ((0.2, 1, 0.1), (-0.3, 0.9, 0.3), (0.1, 0.9, -0.45))]
    came, load = tree(p, crown, 51, stray=1.3)
    out = []
    kids = np.flatnonzero((came >= 0) & ((load > 1) | (np.arange(len(p)) % 3 == 0)))
    w = 0.021 * load ** 0.40
    for i in kids:
        j = came[i]
        a, b = p[j] * (0.985 - w[i] / 2), p[i] * (0.985 - w[i] / 2)
        mid = (a + b) / 2 * 1.012
        out.append(M.tube([a - (b - a) * 0.10, mid, b + (b - a) * 0.06], w[i], w[i] * 1.15, up=mid, sides=5, taper=lambda t: 1.08 - 0.2 * t))
    for k, i in enumerate(np.argsort(-load)[3:60:12]):          # a few that went through the middle
        a, b = p[i] * 0.95, W.unit(-p[i] + 0.7 * p[(i * 7 + 3) % len(p)]) * 0.95
        c = np.array([a * (1 - t) + b * t + 0.16 * math.sin(math.pi * t) * W.unit(np.cross(a, b) + 1e-6) * (-1) ** k for t in np.linspace(0, 1, 11)])
        out.append(M.tube(c, 0.055, sides=5, taper=lambda t: 1.1 - 0.7 * math.sin(math.pi * t) ** 0.7 * 0.6))
    return M.join(*out)


def cone():
    """A pine cone, dry and open: scales on their spirals, every one bent back from a hollow core."""
    n = 68
    out = []
    for i in range(n):
        y = 1 - 2 * (i + 0.8) / (n + 0.6)
        a = i * math.pi * (3 - math.sqrt(5))
        d = np.array([math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)])
        e = np.array([0, 1.0, 0]) - d * y
        up = W.unit(e) if np.linalg.norm(e) > 0.05 else W.tangent_pair(d)[0]
        side = np.cross(up, d)
        big = 0.72 + 0.28 * math.sqrt(1 - y * y)

        def scale(s, q, d=d, up=up, side=side, big=big):
            w = 0.128 * big * (0.35 + 0.65 * math.sin(math.pi * 0.62 * s) ** 1.2)
            return d * (0.52 + 0.44 * s) + side * q * w + up * big * (0.20 * s * s - 0.02 - 0.03 * abs(q))
        x = M.sheet(scale, (0, 0.4, 0.75, 1), (-1, 0, 1), lambda s, q: 0.018 + 0.045 * s * (1 - abs(q)) + 0.02 * s)
        out.append(x if M.volume(x - x.mean((0, 1))) > 0 else x[:, ::-1])
    return M.join(*out)


NUCLEI = {"Radiolarian": radiolarian, "Gyroid": gyroid, "SeedHead": seedhead, "Windings": windings, "Bud": bud, "Druse": druse,
          "Chromatin": chromatin, "DesertRose": desertrose, "Peel": peel, "Meander": meander,
          "Basalt": basalt, "Knot": knot, "Armillary": armillary, "Shattered": shattered, "Rootball": rootball, "Cone": cone}
