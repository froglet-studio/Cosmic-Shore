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
    """The rind of a fruit taken off in one ribbon, and a second ribbon wound the other way inside it, slowly winding on."""
    def ribbon(R, turns, share, hand):
        gap = math.pi / turns                                 # polar angle between one turn and the next

        def rind(s, q):
            c = 0.06 + (math.pi - 0.12) * s
            half = gap * share / 2 * min(1, math.sin(c) * 2.4 + 0.12)
            th = min(math.pi, max(0.0, c + q * half))
            a = hand * 2 * math.pi * turns * s
            return [R * math.sin(th) * math.cos(a), R * math.cos(th), R * math.sin(th) * math.sin(a)]
        s = M.sheet(rind, np.linspace(0, 1, 34 * turns), (-1, -0.35, 0.35, 1), lambda s, q: 0.012 if abs(q) == 1 else 0.05 * R)
        return s if M.volume(s) > 0 else s[:, ::-1]
    return ribbon(0.985, 7, 0.34, 1), [(None, (0, 1, 0), 9, ribbon(0.58, 4, 0.24, -1))]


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
    """Rings within rings, each hung on two pivots from the one outside it, swinging there and carrying the rest."""
    rings, axis = [], None
    F = np.eye(3)
    r = 0.985
    for k, tip in enumerate((0.0, 1.0, 1.25, 0.9, 1.3)):
        c, s = math.cos(tip), math.sin(tip)
        F = F @ np.array([[1, 0, 0], [0, c, -s], [0, s, c]])   # tip about the pivots it hangs from
        out = []
        a = np.arange(48) * 2 * math.pi / 48
        circle = np.column_stack([np.cos(a), np.sin(a), 0 * a]) * r
        out.append(M.place(M.tube(circle, 0.135, 0.045, up=lambda q: q, closed=True), F))
        for b in a[::4]:                                       # the marks round its rim
            d = np.array([math.cos(b), math.sin(b), 0])
            out.append(M.place(M.strut(d * (r - 0.052), d * (r - 0.012), 0.022, 0.07, up=(0, 0, 1)), F))
        F = F @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]])   # the next hangs a quarter turn round
        inner = r - 0.155
        rings.append((axis, out))
        axis = F[:, 0]
        if k < 4:
            for e in (1, -1):
                out.append(M.place(M.spike((e * (r - 0.01), 0, 0), (e * (inner - 0.03), 0, 0), 0.045, 6, shoulder=0.6), F))
        r = inner
    return M.join(*rings[0][1]), [(k - 1 if k else None, ax, rate, M.join(*ring))
                                  for k, ((ax, ring), rate) in enumerate(zip(rings[1:], (8, -13, 19, -27)))]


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


def facing(s):
    """A solid wound outward whichever way it was drawn."""
    return s if M.volume(s - s.mean((0, 1))) > 0 else s[:, ::-1]


def gears():
    """Eight toothed wheels at a cube's corners, and eight more inside them. No three wheels there touch in a ring, so each
    can turn its three neighbours for ever; opposite wheels share a shaft and rightly turn it the same way."""
    teeth, shafts = 18, {}
    for d in np.array([(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)]) / math.sqrt(3):
        sense = 1 if np.prod(d) > 0 else -1
        near = d * (1, 1, -1)                                  # a neighbour: teeth of one kind of wheel point at it, gaps of the other
        F = W.frame(d, near - d * (near @ d))
        wheel, a, h = [], math.sqrt(1 / 3), math.sqrt(2 / 3)
        t = np.arange(36) * 2 * math.pi / 36
        wheel.append(M.tube(np.column_stack([np.cos(t), np.sin(t), 0 * t]) * (a - 0.10), 0.075, 0.085, up=(0, 0, 1), closed=True))
        for k in range(teeth):
            b = math.pi / 2 + (k + (0.5 if sense < 0 else 0)) * 2 * math.pi / teeth
            u = np.array([math.cos(b), math.sin(b), 0])
            wheel.append(M.strut(u * (a - 0.10), u * (a + 0.035), 0.095, 0.075, up=(0, 0, 1), sides=4, pinch=0.8))
        for b in t[::12] + 0.3:                                # three bowed spokes
            u, w = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0])
            wheel.append(M.tube([u * (a - 0.1) * s + w * 0.10 * math.sin(math.pi * s) for s in (0.1, 0.4, 0.7, 0.98)], 0.045, 0.05, up=(0, 0, 1)))
        wheel.append(M.skin([M.loop(8, r) + np.array([0, 0, z]) for r, z in ((0.06, -0.06), (0.085, -0.04), (0.085, 0.04), (0.06, 0.07))]))
        soup = M.place(M.join(*wheel), F, d * h)
        axis = d * sense
        shafts.setdefault(tuple(np.round(axis, 6)), []).extend([soup, soup * 0.46, M.strut(d * 0.1, d * h, 0.032, sides=5)])
    v, t = M.icosphere(1)
    return v[t] * 0.13, [(None, axis, 12, M.join(*parts)) for axis, parts in shafts.items()]


def pierced(holes, half, R, thick, points=22):
    """A ball's shell with a round hole cut at each direction: triangles between the holes' rims, none across one."""
    ring = [W.unit(math.cos(half) * d + math.sin(half) * (M.loop(points, 1.0) @ W.frame(d).T)) for d in holes]
    v = np.concatenate(ring)
    t = M.hull(v)
    t = t[~((t[:, 0] // points == t[:, 1] // points) & (t[:, 1] // points == t[:, 2] // points))]
    out = [v[t] * (R + thick / 2), v[t][:, ::-1] * (R - thick / 2)]
    for r in ring:                                             # the rim's own wall
        n = np.roll(r, -1, 0)
        out += [np.stack([r * (R + thick / 2), n * (R - thick / 2), r * (R - thick / 2)], 1),
                np.stack([r * (R + thick / 2), n * (R + thick / 2), n * (R - thick / 2)], 1)]
    return M.join(*out)


def puzzleball():
    """A carver's puzzle ball: ball loose inside ball inside ball, cut from one piece through round holes, still rolling."""
    v = M.icosphere(0)[0]
    q = np.linalg.qr(np.array([[1, 0.4, 0.2], [0, 1, 0.5], [0.3, 0, 1]]))[0]
    return pierced(v, math.radians(28.5), 0.96, 0.08), [
        (None, W.unit(np.array([1.0, 2, 0.5])), 7, pierced(v @ q, math.radians(28), 0.60, 0.07)),
        (None, W.unit(np.array([-1.0, 0.6, 2])), -11, pierced(v @ q @ q, math.radians(26), 0.28, 0.05))]


def kusudama():
    """Folded paper: twelve blossoms of five creased petals, their backs together."""
    out = []
    for d in M.icosphere(0)[0]:
        F = W.frame(d)
        for k in range(5):
            b = k * 2 * math.pi / 5
            u, w = np.array([math.cos(b), math.sin(b), 0]), np.array([-math.sin(b), math.cos(b), 0])

            def petal(s, q, u=u, w=w):                         # a trough: its crease runs out low, its two edges stand up
                wide = 0.112 * math.sin(math.pi * min(1.0, 0.10 + 0.86 * s)) ** 0.8
                return u * (0.05 + 0.52 * s) + w * q * wide + np.array([0, 0, 0.52 + 0.33 * s + 0.12 * abs(q) * (1 - s) + 0.10 * s * s])
            out.append(M.place(facing(M.sheet(petal, (0, 0.35, 0.7, 1), (-1, 0, 1), 0.022)), F))
        out.append(M.spike(d * 0.50, d * 0.78, 0.035, 5, shoulder=0.7))
    return M.join(*out)


def turbine():
    """Blades from pole to pole, each leaning on the air of the last, turning round a shaft that stands still."""
    out, blades, n = [], [], 9
    for k in range(n):
        def blade(s, q, k=k):
            th = math.radians(16 + 148 * s)
            r = 1.0 - 0.20 * (1 - q) * math.sin(math.pi * s) ** 0.6 - 0.02
            a = 2 * math.pi * k / n + 1.5 * (s - 0.5) + 0.20 * (1 - q) / 2
            return [r * math.sin(th) * math.cos(a), r * math.cos(th), r * math.sin(th) * math.sin(a)]
        blades.append(facing(M.sheet(blade, np.linspace(0, 1, 13), (-1, 0, 1), lambda s, q: 0.012 + 0.018 * (1 - abs(q)))))
    t = np.arange(28) * 2 * math.pi / 28
    for y, r, w in ((0.955, 0.27, 0.05), (0.80, 0.19, 0.035), (-0.955, 0.27, 0.05), (-0.80, 0.19, 0.035)):
        out.append(M.tube(np.column_stack([r * np.cos(t), 0 * t + y, r * np.sin(t)]), w, w * 1.4, up=(0, 1, 0), closed=True))
        for b in t[::7]:
            out.append(M.strut((0, y, 0), (r * math.cos(b), y, r * math.sin(b)), 0.03, up=(0, 1, 0)))
    out.append(M.tube([(0, y, 0) for y in (-0.995, -0.4, 0, 0.4, 0.995)], 0.07, sides=6, taper=lambda s: 1.3 - 0.8 * math.sin(math.pi * s)))
    return M.join(*out), [(None, (0, 1, 0), 14, M.join(*blades))]


def suds():
    """Soap froth with the films gone: only the edges where bubbles met, thick at the corners."""
    from scipy.spatial import Voronoi
    p = np.vstack([M.relaxed(26, 3, rounds=14) * 0.74, M.relaxed(7, 5, rounds=20) * 0.27])
    mirror = p / (p ** 2).sum(1, keepdims=True)
    vor = Voronoi(np.vstack([p, mirror * 0.98]))
    v = vor.vertices
    r = np.linalg.norm(v, axis=1)
    v = v * np.where(r > 0.95, 0.95 / np.maximum(r, 1e-9), 1)[:, None]
    seen = set()
    for (a, b), ridge in zip(vor.ridge_points, vor.ridge_vertices):
        if min(a, b) >= len(p) or -1 in ridge:
            continue
        for i, j in zip(ridge, ridge[1:] + ridge[:1]):
            seen.add((min(i, j), max(i, j)))
    out = []
    for i, j in sorted(seen):
        a, b = v[i], v[j]
        if np.linalg.norm(b - a) < 0.05:
            continue
        rim = min(np.linalg.norm(a), np.linalg.norm(b)) > 0.93
        line = [a * (1 - t) + b * t for t in np.linspace(0, 1, 7)]
        if rim:                                                # an outer edge follows the ball
            line = [W.unit(q) * 0.95 for q in line]
        out.append(M.tube(line, 0.062, sides=4, taper=lambda t: 0.42 + 0.95 * abs(2 * t - 1) ** 2.4))
    return M.join(*out)


def flock():
    """Birds turning together round nothing: the ball is only the way they fly."""
    from .membranes import current
    d = M.relaxed(330, 61, rounds=6, jitter=0.8)
    rng = np.random.default_rng(61)
    d = d[thicket(d, 61) + 0.2 * rng.normal(size=len(d)) > -0.55]
    side = lambda e, lift: facing(M.sheet(lambda s, q: [e * (0.012 + 0.10 * s), 0.018 * q * (1.5 - s) - 0.05 * s * s + 0.012, lift * math.sin(math.pi * 0.75 * s)],
                                          (0, 0.45, 1), (-1, 1), 0.007))
    body = M.join(M.spike((0, 0.012, 0), (0, 0.085, 0), 0.016, 4), M.spike((0, 0.014, 0), (0, -0.085, 0), 0.016, 4))
    beat = [M.join(body, side(1, z), side(-1, z)) for z in (0.055, 0.02, -0.03)]
    way = current(d, 61)
    out = []
    for i, p in enumerate(d):
        z = p
        y = W.unit(way[i] - z * (way[i] @ z) + 1e-6)
        bank = 0.5 * math.sin(4 * p[0] + 2 * p[1])
        F = np.column_stack([np.cross(y, z), y, z])
        c, s = math.cos(bank), math.sin(bank)
        F = F @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        out.append(M.place(beat[i % 3], F, p * rng.uniform(0.74, 0.97), 1.25))
    return M.join(*out)


def scaffold():
    """A climbing frame: bars and joints in a cube's order, inside two hoops, some bars never put in."""
    k = 0.345
    g = np.array([(x, y, z) for x in range(-3, 4) for y in range(-3, 4) for z in range(-3, 4)], float) * k
    keep = {tuple(np.round(p / k).astype(int)) for p in g if np.linalg.norm(p) < 0.93}
    ball = M.icosphere(0)[0][M.icosphere(0)[1]]
    out = []
    rng = np.random.default_rng(4)
    for a in sorted(keep):
        for e in np.eye(3, dtype=int):
            b = tuple((np.array(a) + e).tolist())
            mid = (np.array(a) + np.array(b)) / 2 * k
            if b in keep and rng.random() < 0.45 + 0.5 * np.linalg.norm(mid):
                out.append(M.strut(np.array(a) * k, np.array(b) * k, 0.036, sides=5))
        out.append(ball * 0.042 + np.array(a) * k)
    t = np.arange(56) * 2 * math.pi / 56
    for F in (W.frame((1, 1, 1)), W.frame((1, -1, 0.6))):
        out.append(M.place(M.tube(np.column_stack([np.cos(t), np.sin(t), 0 * t]) * 0.97, 0.05, 0.05, up=lambda q: q, closed=True), F))
    return M.join(*out)


def ribcage():
    """What is left of something very large: a bowed spine and the ribs that still hold its shape."""
    out, n = [], 14
    spine = lambda s: np.array([0, 0.90 * math.cos(math.radians(20 + 140 * s)) , -0.94 * math.sin(math.radians(20 + 140 * s))])
    for i in range(27):
        s = i / 26
        a, b = spine(max(0, s - 0.015)), spine(min(1, s + 0.015))
        big = 0.6 + 0.4 * math.sin(math.pi * s)
        up = W.unit(spine(s))
        out.append(M.strut(a, b, 0.16 * big, 0.12 * big, up=up, sides=6, pinch=0.8))
        out.append(M.spike(spine(s) * 0.99, spine(s) * 1.13, 0.042 * big, 4))
    for i in range(n):
        s = (i + 0.7) / (n + 0.4)
        at = spine(s)
        y = at[1]
        r = math.sqrt(max(0.05, 0.93 ** 2 - y * y))
        reach = 2.75 - 0.9 * abs(2 * s - 1) ** 2 - 0.25 * (i % 2)
        for e in (1, -1):
            t = np.linspace(0.04, reach, 15)
            line = np.column_stack([e * r * np.sin(t), y - 0.10 * np.sin(t / 2) ** 2 * (1 if y > 0 else -1), -r * np.cos(t)])
            out.append(M.tube(line, 0.078, 0.046, up=lambda q: q, sides=5, taper=lambda u: 1.15 - 0.75 * u ** 2))
    return M.join(*out)


def rest(make):
    """A nucleus with working parts, as it stands before anything has turned."""
    still, moving = make()
    return M.join(still, *(part[3] for part in moving))


# Those with working parts. Each function returns the still body and its parts, [(the part it hangs from or None, the axis
# through the centre, degrees a second, triangles)]: NucleusMotion turns them in the game. A part stays inside the ball.
MOVING = {"Peel": peel, "Armillary": armillary, "Gears": gears, "PuzzleBall": puzzleball, "Turbine": turbine}

NUCLEI = {"Radiolarian": radiolarian, "Gyroid": gyroid, "SeedHead": seedhead, "Windings": windings, "Bud": bud, "Druse": druse,
          "Chromatin": chromatin, "DesertRose": desertrose, "Peel": lambda: rest(peel), "Meander": meander,
          "Basalt": basalt, "Knot": knot, "Armillary": lambda: rest(armillary), "Shattered": shattered, "Rootball": rootball, "Cone": cone,
          "Gears": lambda: rest(gears), "PuzzleBall": lambda: rest(puzzleball), "Kusudama": kusudama, "Turbine": lambda: rest(turbine), "Suds": suds, "Flock": flock,
          "Scaffold": scaffold, "Ribcage": ribcage}
