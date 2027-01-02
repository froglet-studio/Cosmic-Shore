"""The nuclei: what stands at a cell's centre and shows who holds it. Each function returns a triangle soup about the
origin; `cell_parts` sizes it so its half-extent is the shipped nucleus's 391.911 units, which IS the control zone
(Cell measures the renderer's bounds). A nucleus has no collider, so every one of these can be flown through: leave
doors. No up: seat a form on the sphere's own figures, or let it be one body with an axis."""
from __future__ import annotations

import functools
import math

import numpy as np

import world as W
from . import mesh as M
from . import belongings, bitparts, callers, celebrities, creatures, crowdpleasers, curtaincalls, encores, fairground, fullhouse, gatherings, headliners, household, inventions, leadingparts, marvels, notables, novelties, occasions, oddities, openhouse, lodgers, outpatients, secondsitting, fishoutofwater, makeyourselfathome, feetunderthetable, halfprice, onthehouse, withextracare, iamnotsayingit, bendattheknees, stillorsparkling, ovations, pastimes, places, plainview, processions, redrawn, regulars, roundabouts, scenestealers, showstoppers, spectacles, standins, toybox, understudies, walkons, visitors, wild, working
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


CUBE = np.array([(x, y, z) for x in (1, -1) for y in (1, -1) for z in (1, -1)]) / math.sqrt(3)
AXES = np.vstack([np.eye(3), -np.eye(3)])


def bead(at, r, level=0):
    v, t = M.icosphere(level)
    return v[t] * r + np.asarray(at, float)


def polar(theta, a, r=1.0):
    """A point r from the centre, theta from +z and a round it."""
    return np.array([math.sin(theta) * math.cos(a), math.sin(theta) * math.sin(a), math.cos(theta)]) * r


def iris():
    """Six camera irises facing six ways, their blades half closed, each turning in its own rim."""
    t = np.arange(40) * 2 * math.pi / 40
    rim = math.radians(42)
    face = [M.tube([polar(rim, a, 0.965) for a in t], 0.05, 0.06, up=lambda q: q, closed=True)]
    n = 8
    for k in range(n):
        def blade(s, q, k=k):                                  # one edge lies along the opening, the other under the rim
            inner, outer = math.radians(22 + 17 * s ** 2.2), math.radians(41)
            th = inner + (outer - inner) * (q + 1) / 2
            return polar(th, k * 2 * math.pi / n + 1.05 * s + 0.42 * (q + 1) / 2, 0.972 - 0.055 * (1 - s))
        face.append(facing(M.sheet(blade, (0, 0.25, 0.5, 0.75, 1), (-1, 0, 1), 0.012)))
    face = M.join(*face)
    still = []                                                 # the frame's bars run between the rims, bowed out to the ball
    for i in range(8):
        for j in range(i):
            if np.linalg.norm(CUBE[i] - CUBE[j]) < 1.2:
                still.append(M.tube([W.unit(CUBE[i] * (1 - s) + CUBE[j] * s) * 0.985 for s in np.linspace(0, 1, 7)], 0.034, 0.03, up=lambda q: q))
        still.append(bead(CUBE[i] * 0.96, 0.05))
    axes = [(e, M.join(M.place(face, W.frame(e)), M.place(face, W.frame(-e)))) for e in np.eye(3)]
    return M.join(*still), [(None, tuple(e), rate, s) for (e, s), rate in zip(axes, (9, -7, 11))]


def storm():
    """A storm seen from space: bands of cloud wound in to an eye, the inner ones going round faster."""
    axis = (0, 1, 0)

    def shell(r, bands, wind, width):
        out = []
        for k in range(bands):
            def band(s, q, k=k):
                th = math.radians(14 + 152 * s)
                a = 2 * math.pi * k / bands + wind * (s - 0.5)
                w = width * math.sin(math.pi * (0.06 + 0.88 * s)) ** 0.7
                p = polar(th + q * w * 0.8, a + q * w, r - 0.03 * r * abs(q))
                return p[[0, 2, 1]]
            out.append(facing(M.sheet(band, np.linspace(0, 1, 19), (-1, 0, 1), lambda s, q: 0.012 + 0.03 * r * (1 - abs(q)))))
        return M.join(*out)
    still = M.join(*[M.tube([np.array([0.25 * math.cos(b), y, 0.25 * math.sin(b)]) for b in np.arange(28) * math.pi / 14], 0.028, 0.04, up=axis, closed=True)
                     for y in (0.965, -0.965)])
    return still, [(None, axis, 5, shell(0.985, 5, 4.2, 0.21)), (None, axis, 9, shell(0.70, 4, 4.6, 0.24)),
                   (None, axis, 17, shell(0.40, 3, 5.0, 0.32))]


def splash():
    """The instant after something fell in: six crowns of water and eight long drops leaving the middle."""
    out = [bead((0, 0, 0), 0.17, 1)]
    for d in AXES:
        F = W.frame(d)
        n = 9

        def cup(s, a):
            r = 0.13 + 0.27 * s ** 1.8
            return F @ np.array([r * math.cos(a), r * math.sin(a), 0.22 + 0.40 * s])

        for k in range(n):
            a = 2 * math.pi * k / n

            def panel(u, q, a=a):                              # from one point of the lip to the next, dipping between them
                return cup(u * (0.74 + 0.26 * q * q), a + math.pi / n * (1 + q))
            out.append(facing(M.sheet(panel, (0.12, 0.5, 0.8, 1), (-1, 0, 1), 0.016)))
            lip, way = cup(1, a), W.unit(cup(1, a) - cup(0.9, a))
            out.append(M.spike(lip - way * 0.03, lip + way * (0.09 + 0.05 * (k % 2)), 0.022, 4))
            out.append(bead(lip + way * (0.17 + 0.08 * (k % 2)), 0.026 + 0.012 * (k % 2)))
        out.append(M.tube([d * 0.16, d * 0.45, d * 0.70], 0.075, sides=6, taper=lambda t: 1.2 - 0.95 * t))
        out.append(bead(d * 0.915, 0.085, 1))
    for d in CUBE:
        out.append(M.tube([d * r for r in (0.15, 0.4, 0.62, 0.72)], 0.055, sides=5, taper=lambda t: 1.1 - 0.95 * t))
        out.append(M.spike(d * 0.86, d * 0.70, 0.045, 6))
        out.append(bead(d * 0.885, 0.06, 1))
    return M.join(*out)


def segments():
    """An orange with nothing left but the skins: nine segments eased apart, their pips still in."""
    out, n = [], 9
    for k in range(n):
        a = 2 * math.pi * k / n
        away = np.array([math.cos(a), 0, math.sin(a)]) * 0.115
        half = math.pi / n * 0.84
        side = []
        for e in (1, -1):
            b = a + e * half
            u = np.array([math.cos(b), 0, math.sin(b)])
            arc = [u * 0.87 * math.sin(th) + np.array([0, 0.985 * math.cos(th), 0]) for th in np.linspace(0.05, math.pi - 0.05, 17)]
            back = [u * 0.05 + np.array([0, y, 0]) for y in np.linspace(-0.80, 0.80, 7)]
            out.append(M.tube(np.array(arc + back) + away, 0.030, sides=4, closed=True, up=np.cross(u, (0, 1, 0))))
            side.append(np.array(arc) + away)
            if k == 0:                                         # one still has its skins on
                face = lambda s, q, u=u: u * (0.05 + (0.87 * math.sin(math.pi * s) - 0.05) * (q + 1) / 2) + np.array([0, 0.96 * math.cos(math.pi * s), 0]) + away
                out.append(facing(M.sheet(face, np.linspace(0.05, 0.95, 11), (-1, 1), 0.012)))
        for i in (3, 5, 7, 9, 11, 13):                         # threads across the back
            m = W.unit((side[0][i] + side[1][i]) / 2) * np.linalg.norm(side[0][i])
            out.append(M.tube([side[0][i], m, side[1][i]], 0.016, sides=3, up=lambda q: q))
        u = np.array([math.cos(a), 0, math.sin(a)])
        for y, r in ((0.16, 0.34), (-0.18, 0.32)):
            at = u * r + np.array([0, y, 0]) + away
            out.append(M.join(M.spike(at, at + np.array([0, 0.11, 0]), 0.034, 5), M.spike(at, at - np.array([0, 0.055, 0]), 0.034, 5)))
        for i in range(2, 15, 2):                              # the juice cells point in from the rind
            p = (side[0][i] + side[1][i]) / 2
            out.append(M.spike(p, p + (away * 3 - p) * 0.30, 0.020, 3))
    return M.join(*out)


def orrery():
    """A sun and six worlds, each on its own tilted wire, the near ones hurrying."""
    t = np.arange(48) * 2 * math.pi / 48
    hoop = lambda r, w: M.tube(np.column_stack([np.cos(t), np.sin(t), 0 * t]) * r, w, w * 1.3, up=(0, 0, 1), closed=True)
    v, f = M.icosphere(1)
    still = [v[f] * 0.13] + [M.spike(d * 0.12, d * 0.235, 0.034, 4) for d in v[:12]]
    still += [M.place(hoop(0.982, 0.030), W.frame(d)) for d in ((1, 0.15, 0.2), (-0.1, 0.2, 1), (0.15, 1, -0.2))]
    parts = []
    for i, (r, size, rate, tilt) in enumerate(((0.31, 0.050, 40, (0.2, 1, 0.1)), (0.43, 0.066, 27, (-0.3, 1, 0.25)), (0.555, 0.062, 19, (0.15, 1, -0.45)),
                                               (0.68, 0.115, 12, (0.5, 1, 0.3)), (0.80, 0.090, 8, (-0.55, 1, -0.2)), (0.895, 0.060, 5, (0.1, 1, 0.75)))):
        F = W.frame(W.unit(np.array(tilt, float)))
        a = i * 2.4
        at = np.array([math.cos(a), math.sin(a), 0]) * r
        s = [hoop(r, 0.013), v[f] * size + at]
        if i == 4:                                             # one has rings, one has a moon
            s.append(M.place(hoop(size * 1.55, 0.016), W.frame((0.4, 0.3, 1)), at))
        if i in (2, 3):
            s.append(bead(at + np.array([0, 0, size + 0.075]), 0.024))
            s.append(M.strut(at, at + np.array([0, 0, size + 0.07]), 0.008, sides=3))
        parts.append((None, tuple(F[:, 2]), rate, M.place(M.join(*s), F)))
    return M.join(*still), parts


def ladder():
    """Two strands and the rungs between, the whole long ladder wound up into a ball to fit."""
    turns, n = 3.4, 300
    s = np.linspace(0.075, 0.925, n)
    y = np.cos(math.pi * s)
    a = 2 * math.pi * turns * s
    path = np.column_stack([np.sqrt(1 - y * y) * np.cos(a), y, np.sqrt(1 - y * y) * np.sin(a)]) * 0.80
    path = W.resample(path, 0.040)
    along = W.unit(np.gradient(path, axis=0))
    out_ = W.unit(path - along * (path * along).sum(1, keepdims=True))
    side = np.cross(along, out_)
    b = np.arange(len(path)) * 2 * math.pi / 15.0
    A = path + 0.165 * (out_ * np.cos(b)[:, None] + side * np.sin(b)[:, None])
    # the second strand follows at less than half a turn: a wide groove and a narrow one
    B = path + 0.165 * (out_ * np.cos(b + 2.5)[:, None] + side * np.sin(b + 2.5)[:, None])
    out = [M.tube(A, 0.042, sides=4), M.tube(B, 0.042, sides=4)]
    for i in range(1, len(path) - 1, 2):
        m = (A[i] + B[i]) / 2
        out += [M.strut(A[i], m + (A[i] - m) * 0.10, 0.026, sides=3), M.strut(B[i], m + (B[i] - m) * 0.10, 0.026, sides=3)]
    return M.join(*out)


def bronchi():
    """A lung, a bush, a river from its mouth: one stem forking and forking until its tips make a ball."""
    levels = [(AXES, 0.25, 0.080)]
    for n, r, w, seed in ((20, 0.47, 0.055, 2), (62, 0.70, 0.036, 3), (190, 0.95, 0.021, 4)):
        levels.append((M.relaxed(n, seed, rounds=14, jitter=0.6), r, w))
    out = [bead((0, 0, 0), 0.085, 1)]
    out += [M.tube([d * 0.05, d * 0.16, d * 0.25], 0.085, sides=5) for d in AXES]
    for (p, r0, w0), (q, r1, w1) in zip(levels, levels[1:]):
        near = (q @ p.T).argmax(1)
        for d, k in zip(q, near):
            a = p[k] * r0                                      # it leaves along its parent, then bends to its own way
            bend = p[k] * (r0 + (r1 - r0) * 0.38) * 0.97
            out.append(M.tube([a, (a + bend) / 2, bend * 0.75 + d * r1 * 0.25, d * r1], w0, sides=4, taper=lambda t, k=w1 / w0: 1 - (1 - k) * t))
    out += [bead(d * 0.965, 0.034) for d in levels[-1][0]]
    return M.join(*out)


def stairwell():
    """Two flights of stairs winding round one well, so that whoever goes up never meets whoever comes down."""
    out, n, turns = [], 60, 1.9
    reach = lambda y: math.sqrt(max(0.0, 1 - y * y))
    for flight in (0, math.pi):
        rail, inner = [], []
        for i in range(n):
            s = i / (n - 1)
            y = -0.90 + 1.80 * s
            a = flight + 2 * math.pi * turns * s
            r1 = reach(y) * 0.93
            r0 = r1 * 0.50
            u, w = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
            half = r1 * math.pi * turns / n * 0.60             # open treads: the light comes down between them
            q = [u * r0 - w * half * 0.45, u * r1 - w * half, u * r1 + w * half, u * r0 + w * half * 0.45]
            tread = facing(M.skin([np.array(q) + [0, y - 0.014, 0], np.array(q) + [0, y + 0.014, 0]]))
            out.append(tread)
            top = u * r1 * 0.985 + np.array([0, y + 0.115, 0])
            top *= min(1, 0.985 / np.linalg.norm(top))
            rail.append(top)
            inner.append(u * r0 + np.array([0, y - 0.03, 0]))
            if i % 2 == 0:
                out.append(M.strut(u * r1 * 0.97 + np.array([0, y, 0]), top, 0.014, sides=3))
        out += [M.tube(rail, 0.030, sides=5), M.tube(inner, 0.035, 0.05, up=(0, 1, 0))]
    for y in (0.93, -0.93):
        r = 0.33
        out.append(M.tube([np.array([r * math.cos(b), y, r * math.sin(b)]) for b in np.arange(24) * math.pi / 12], 0.05, 0.05, up=(0, 1, 0), closed=True))
    return M.join(*out)


def nest():
    """Twigs, wound round by something with only its beak to do it, and three eggs."""
    rng = np.random.default_rng(12)
    axis = W.frame(W.unit(np.array([0.25, 1, 0.3])))
    out = []
    for i in range(330):
        y = rng.normal() * 0.30
        if abs(y) > 0.68:
            continue
        a, r = rng.uniform(0, 6.283), rng.uniform(0.70, 0.95)
        long_ = rng.uniform(0.30, 0.62)
        climb, dip = rng.normal() * 0.42, rng.uniform(-0.05, 0.03)
        line = []
        for s in (-1, -0.33, 0.33, 1):
            b = a + s * long_ / 1.6
            h = y + climb * s * 0.24
            q = math.sqrt(max(0.05, 1 - h * h)) * (r + dip * abs(s) + 0.05 * (s > 0.9))
            line.append([q * math.cos(b), q * math.sin(b), h])
        line = np.array(line)
        line *= np.minimum(1, 0.99 / np.linalg.norm(line, axis=1))[:, None]
        out.append(M.tube(line, rng.uniform(0.018, 0.034), sides=4, taper=lambda t: 1.1 - 0.7 * abs(2 * t - 1) ** 2))
    v, f = M.icosphere(1)
    for k in range(3):
        b = k * 2 * math.pi / 3 + 0.4
        egg = v[f] * (1, 1, 1.28) * 0.155
        out.append(M.place(egg, W.frame((math.cos(b), math.sin(b), 1.3)), np.array([math.cos(b), math.sin(b), -0.05]) * 0.195))
    return M.place(M.join(*out), axis)


def parasols():
    """Twelve beach umbrellas with their feet together, every other panel gone to the wind."""
    out = []
    for i, d in enumerate(M.icosphere(0)[0]):
        F = W.frame(d)
        n, wide = 8, 0.46
        rib = lambda s, a: F @ np.array([wide * s * math.cos(a), wide * s * math.sin(a), 0.965 - 0.17 * s ** 2.1])
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / n
            out.append(M.tube([rib(s, a) for s in (0.02, 0.35, 0.7, 1.0)], 0.017, sides=3, up=d))
            if k % 2 == 0:
                def panel(s, q, a=a, rib=rib):                 # cloth: it sags between its ribs and is cut in a curve at the edge
                    s = s * (1 - 0.10 * (1 - q * q))
                    return rib(0.04 + 0.96 * s, a + math.pi / n * (1 + q)) - d * 0.03 * s * (1 - q * q)
                out.append(facing(M.sheet(panel, (0, 0.4, 0.75, 1), (-1, 0, 1), 0.012)))
            out.append(M.strut(rib(0.55, a), d * 0.70, 0.009, sides=3))
        out += [M.strut(d * 0.10, d * 0.97, 0.022, sides=5), M.spike(d * 0.96, d * 1.0, 0.022, 5), bead(d * 0.70, 0.032)]
    out.append(bead((0, 0, 0), 0.12, 1))
    return M.join(*out)


def bismuth():
    """Hopper crystals: square terraces that grew fastest at their edges, so each one steps down into its own middle."""
    out = []

    def hopper(F, at, wide, steps, sink, tall):
        for i in range(steps):
            h = wide * (1 - i / (steps + 0.6))
            w = wide / (steps + 0.6) * 0.62
            c = [F @ np.array([x * h, y * h, tall - sink * i]) + at for x, y in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for a, b, e in zip(c, c[1:] + c[:1], (1, 0, 1, 0)):
                d = W.unit(b - a) * w * 0.5 * (1 if e else -1)
                out.append(M.strut(a - d, b + d, w, sink * 1.15, up=F[:, 2]))
    for e in AXES:
        F = W.frame(e)
        hopper(F, np.zeros(3), 0.47, 5, 0.075, 0.80)
        for x, y in ((1, 1), (-1, -1)):                        # smaller ones start on its corners, a little higher
            hopper(F, F @ np.array([x * 0.33, y * 0.33, 0]), 0.17, 3, 0.05, 0.87)
    for d in CUBE:
        F = np.column_stack([np.sign(d[0]) * np.eye(3)[0], np.sign(d[1]) * np.eye(3)[1], np.sign(d[2]) * np.eye(3)[2]])
        for a, b in ((0, 1), (1, 2), (2, 0)):                  # the frame between: edges of the cube it is trying to be
            p = F @ np.full(3, 0.53)
            out.append(M.strut(p, p - F[:, a] * 0.30, 0.055, 0.055, up=F[:, b]))
    return M.join(*out)


def pumice():
    """Stone that was froth when it set: a thin ball with holes of every size, each stopped by the ones beside it."""
    rng, at, wide = np.random.default_rng(3), [], []
    for d in W.unit(rng.normal(size=(6000, 3))):               # the largest hole that fits, from 0.36 down to a pinprick
        gap = min([np.linalg.norm(d - p) - w for p, w in zip(at, wide)], default=9.0) - 0.050
        most = 0.36 if len(at) < 60 else 0.17
        if gap > (0.20 if len(at) < 14 else 0.07):
            at.append(d)
            wide.append(min(gap, most))
    holes = [(p * 0.88, w * 0.92) for p, w in zip(at, wide)] + [(np.zeros(3), 0.78)]

    def solid(p):
        f = np.linalg.norm(p, axis=-1) - 0.98
        for c, k in holes:
            f = np.maximum(f, k - np.linalg.norm(p - c, axis=-1))
        return f
    return M.smooth(M.nets(solid, -1.09, 1.09, 0.063), 3)


def agate():
    """A stone cut into slices and the slices eased apart: ring inside ring in each, and quartz in the hollow."""
    out, n = [], 40
    a = np.arange(n) * 2 * math.pi / n
    for h in (-0.72, -0.26, 0.26, 0.72):
        edge = math.sqrt(0.985 ** 2 - (abs(h) + 0.05) ** 2)
        last, k = None, 0
        while edge - 0.135 * k > 0.16:                         # the bands keep the outline of the hollow they filled
            r = (edge - 0.135 * k) * (1 + (0.030 + 0.016 * k) * (np.sin(3 * a + 2.2 * h) + 0.6 * np.sin(5 * a - 1.7 * h))) / (1.05 + 0.02 * k)
            last = np.column_stack([r * np.cos(a), np.full(n, h), r * np.sin(a)])
            out.append(M.tube(last, 0.080 if k % 2 == 0 else 0.030, 0.085 if k % 2 == 0 else 0.05, up=(0, 1, 0), closed=True))
            k += 1
        for p in last[::4]:
            out.append(M.spike(p, p * (0.30, 1, 0.30), 0.036, 5, shoulder=0.5))
        for b in range(0, n, 8):                               # hairline cracks hold a slice's bands to one another
            q = np.array([math.cos(a[b] + h), 0, math.sin(a[b] + h)])
            out.append(M.strut(q * 0.20 + (0, h, 0), q * edge * 0.95 + (0, h, 0), 0.016, sides=3))
    return M.place(M.join(*out), W.frame(W.unit(np.array([0.35, 1.0, 0.2]))))


def nautilus():
    """A nautilus sawn down the middle: every room it lived in and walled off behind it."""
    out, grow, turns = [], 0.155, 3.05 * 2 * math.pi
    r = lambda a: math.exp(grow * (a - turns))
    at = lambda a, q: np.array([q * r(a) * math.cos(a), q * r(a) * math.sin(a), 0])
    inner = math.exp(-grow * 2 * math.pi)                      # the whorl before stands this far in

    def outer(s, q):                                           # the shell's back, rolled round the coil and in at both sides
        a = turns * s
        t, c = q * 1.55, at(a, 1)
        return c - c * 0.27 * (1 - math.cos(t)) + np.array([0, 0, 0.50 * r(a) * math.sin(t)])
    out.append(facing(M.sheet(outer, np.linspace(0, 1, 84), np.linspace(-1, 1, 9), lambda s, q: 0.008 + 0.024 * s)))
    a = 0.9
    while a < turns - 1.9:                                     # each wall bows back from the mouth
        def wall(s, q, a=a):
            half = 0.36 * r(a) * math.sin(math.pi * (0.10 + 0.80 * s))
            return at(a - 0.30 * math.sin(math.pi * s), (inner + (1 - inner) * s) * 0.985) + np.array([0, 0, q * half])
        out.append(facing(M.sheet(wall, (0, 0.25, 0.5, 0.75, 1), (-1, 0, 1), 0.008 + 0.014 * r(a))))
        a += 0.47
    s = M.join(*out)
    s = s - (s.max((0, 1)) + s.min((0, 1))) / 2                # its middle, not its first room, stands at the centre
    return M.place(s / np.linalg.norm(s, axis=2).max() * 0.99, W.frame(W.unit(np.array([0.5, 0.35, 1.0]))))


def husk():
    """A winter cherry's lantern after the frost: the paper gone, the veins left, and the berry still in it."""
    ribs, out = 10, []
    prof = lambda s: (0.80 * math.sin(math.pi * s ** 0.82) ** 0.75 + 0.02, 0.86 - 1.78 * s)
    pt = lambda s, a: np.array([prof(s)[0] * (1 + 0.07 * math.cos(ribs / 2 * a)) * math.cos(a), prof(s)[1], prof(s)[0] * (1 + 0.07 * math.cos(ribs / 2 * a)) * math.sin(a)])
    rng = np.random.default_rng(6)
    for k in range(ribs):
        a = 2 * math.pi * k / ribs
        out.append(M.tube([pt(s, a) for s in np.linspace(0.01, 0.995, 19)], 0.050 if k % 2 == 0 else 0.032, sides=5, up=lambda q: q, taper=lambda t: 1.15 - 0.5 * t))
        gap = 2 * math.pi / ribs
        for i in range(1, 10):                                 # side veins leave on a slant and meet halfway, never level
            s0 = i / 10.5
            m = pt(min(0.97, s0 + 0.075 + rng.uniform(-0.015, 0.02)), a + gap * (0.5 + rng.uniform(-0.08, 0.08)))
            out += [M.tube([pt(s0, a), (pt(s0 + 0.045, a + gap * 0.25)), m], 0.017, sides=3, up=lambda q: q),
                    M.tube([pt(s0 + 0.01, a + gap), (pt(s0 + 0.05, a + gap * 0.75)), m], 0.017, sides=3, up=lambda q: q)]
            if i < 9:
                out.append(M.tube([m, pt(min(0.985, s0 + 0.14), a + gap * (0.5 + rng.uniform(-0.2, 0.2)))], 0.012, sides=3, up=lambda q: q))
    out += [bead((0, 0.10, 0), 0.31, 2), M.tube([(0, 0.38, 0), (0.01, 0.6, 0), (0, 0.86, 0)], 0.05, sides=5),
            M.tube([(0, 0.84, 0), (0.03, 0.93, 0.02), (0.10, 0.985, 0.05)], 0.075, sides=5, taper=lambda t: 1 - 0.3 * t)]
    return M.join(*out)


def croziers():
    """Fern heads before they open: every frond still wound up on itself, with its leaflets wound up along it."""
    out = [bead((0, 0, 0), 0.13, 1)]
    dirs = M.relaxed(18, 9, rounds=30, jitter=0.3)
    for i, d in enumerate(dirs):
        x, y = W.tangent_pair(d)
        c, s = math.cos(i * 2.4), math.sin(i * 2.4)
        x = x * c + y * s
        t = np.linspace(0, 1, 40)
        a = 2 * math.pi * 1.9 * t
        coil = 0.215 * np.exp(-1.35 * t)
        eye = d * 0.745
        ring = eye + np.outer(coil * np.cos(a), x) + np.outer(coil * np.sin(a), d)
        foot = np.array([d * 0.10, d * 0.32 + x * 0.10, d * 0.55 + x * 0.205])
        line = np.vstack([foot, ring])
        out.append(M.tube(line, 0.062, sides=5, up=np.cross(d, x), taper=lambda u: 0.95 - 0.55 * u))
        w = np.cross(d, x)
        for k in range(1, 30, 2):                              # leaflets, shut like fists, down both sides
            p = ring[k]
            out_ = W.unit(p - eye)
            for e in (1, -1):
                out.append(M.spike(p + w * e * 0.012, p + w * e * (0.085 - 0.045 * t[k]) + out_ * 0.045 * (1 - 0.6 * t[k]), 0.020 * (1 - 0.4 * t[k]), 4))
    return M.join(*out)


def pollen():
    """A grain of dandelion pollen: high ridges fenced with spines, and open windows between them."""
    v1, t1 = M.icosphere(1)
    corners, edges = M.dual(t1, v1)
    out = []
    for i, j, _p, _q in edges:
        a, b = corners[i], corners[j]
        arc = [W.unit(a * (1 - s) + b * s) for s in np.linspace(0, 1, 6)]
        out.append(M.tube([q * 0.80 for q in arc], 0.040, 0.085, up=lambda q: q))
        out += [M.spike(q * 0.83, q * 0.995, 0.021, 4) for q in arc[:-1]]
        out.append(M.tube([q * 0.60 for q in arc], 0.022, 0.03, up=lambda q: q, sides=3))
    out += [M.tube([c * 0.56, c * 0.68, c * 0.80], 0.034, sides=4) for c in corners]
    return M.join(*out)


def linked():
    """Rings of smoke that can never be parted: every hoop goes through every other, and no two touch."""
    out, n = [], 48
    t = np.arange(n) * 2 * math.pi / n
    for lat, count, w in ((0.30, 5, 0.040), (0.72, 9, 0.034), (1.12, 9, 0.034), (1.42, 5, 0.030)):
        for k in range(count):                                 # fibres of the Hopf map, brought down to our three dimensions
            f = 2 * math.pi * k / count + lat
            q = np.column_stack([math.cos(lat) * np.cos(t + f), math.cos(lat) * np.sin(t + f), math.sin(lat) * np.cos(t), math.sin(lat) * np.sin(t)])
            p = q[:, :3] / (1 - 0.86 * q[:, 3:4])
            out.append((p, w))
    far = max(np.linalg.norm(p, axis=1).max() for p, _w in out)
    return M.join(*[M.tube(p / far * 0.97, w, closed=True, sides=5) for p, w in out])


def antlers():
    """Shed antlers, laid together one hooked in the next until they held as a ball."""
    out = []
    v = M.icosphere(0)[0]
    rng = np.random.default_rng(7)
    for i, d in enumerate(v):
        for e in (1, -1):
            x = W.unit(W.tangent_pair(d)[0] * math.cos(i * 1.7) + W.tangent_pair(d)[1] * math.sin(i * 1.7)) * e
            z = np.cross(d, x)
            beam = []
            for s in np.linspace(0, 1, 11):
                th = 0.10 + 1.12 * s
                q = d * math.cos(th) + x * math.sin(th) + z * e * 0.30 * math.sin(2.4 * s)
                beam.append(W.unit(q) * (0.72 + 0.20 * math.sin(math.pi * (0.15 + 0.7 * s))))
            out.append(M.tube(beam, 0.085, sides=6, taper=lambda t: 1.05 - 0.75 * t ** 1.3))
            out.append(bead(beam[0], 0.066))
            for s, long_ in ((1, 0.17), (4, 0.27), (6, 0.25), (8, 0.18)):
                p, on = beam[s], W.unit(beam[s + 1] - beam[s - 1])
                up = W.unit(p)
                side = np.cross(on, up) * (1 if s % 4 else -1)
                mid = p + (on * 0.30 + side * 0.75 + up * 0.10) * long_ * 0.6
                tip = mid + (on * 0.85 + side * 0.25 + up * 0.20) * long_ * (0.7 + 0.2 * rng.random())
                tip *= min(1, 0.99 / np.linalg.norm(tip))
                out.append(M.tube([p, mid, tip], 0.050, sides=5, taper=lambda t: 1.1 - 0.9 * t))
    return M.join(*out)


def shields():
    """The coat of one drifting cell of the sea: oval shields of chalk, spoked like wheels, each lapped under the next."""
    out = []
    for i, d in enumerate(M.relaxed(24, 11, rounds=60, jitter=0.2)):
        x, y = W.tangent_pair(d)
        c, s = math.cos(i * 1.9), math.sin(i * 1.9)
        x, y = x * c + y * s, y * c - x * s
        lean = 0.16
        n = 16
        a = np.arange(n) * 2 * math.pi / n

        def ring(f, h, a=a, x=x, y=y, d=d):
            p = np.outer(0.345 * f * np.cos(a), x) + np.outer(0.265 * f * np.sin(a), y)
            return W.unit(d * 0.93 + p) * (0.925 + h + lean * (p @ x))[:, None]
        rim, hub = ring(1.0, 0.0), ring(0.40, -0.035)
        out += [M.tube(rim, 0.046, 0.030, up=lambda q: q, closed=True, sides=4), M.tube(hub, 0.034, 0.05, up=lambda q: q, closed=True, sides=4)]
        out += [M.strut(hub[k], rim[k], 0.026, 0.018, up=d) for k in range(n)]
        out += [M.strut(hub[1], hub[9], 0.024, up=d), M.strut(hub[6], hub[14], 0.024, up=d)]
        low = ring(0.40, -0.035) - d * 0.12                    # a tube joins it to a second, smaller shield beneath
        out.append(M.tube(low, 0.03, 0.05, up=lambda q: q, closed=True, sides=4))
        out += [M.strut(hub[k], low[k], 0.018, sides=3) for k in range(0, n, 3)]
    return M.join(*out)


def rest(make):
    """A nucleus with working parts, as it stands before anything has turned."""
    still, moving = make()
    return M.join(still, *(part[3] for part in moving))


# Those with working parts. Each function returns the still body and its parts, [(the part it hangs from or None, the axis
# through the centre, degrees a second, triangles)]: NucleusMotion turns them in the game. A part stays inside the ball.
MOVING = {"Peel": peel, "Armillary": armillary, "Gears": gears, "PuzzleBall": puzzleball, "Turbine": turbine,
          "Iris": iris, "Storm": storm, "Orrery": orrery, **working.WORKING, **places.WORKING_PLACES, **wild.WORKING_WILD, **household.WORKING_HOUSEHOLD, **toybox.WORKING_TOYBOX, **processions.WORKING_PROCESSIONS, **roundabouts.WORKING_ROUNDABOUTS, **callers.WORKING_CALLERS, **fairground.WORKING_FAIRGROUND, **pastimes.WORKING_PASTIMES, **visitors.WORKING_VISITORS, **inventions.WORKING_INVENTIONS, **occasions.WORKING_OCCASIONS, **spectacles.WORKING_SPECTACLES, **marvels.WORKING_MARVELS, **novelties.WORKING_NOVELTIES, **oddities.WORKING_ODDITIES, **notables.WORKING_NOTABLES, **celebrities.WORKING_CELEBRITIES, **regulars.WORKING_REGULARS, **headliners.WORKING_HEADLINERS, **encores.WORKING_ENCORES, **ovations.WORKING_OVATIONS, **curtaincalls.WORKING_CURTAINCALLS, **standins.WORKING_STANDINS, **understudies.WORKING_UNDERSTUDIES, **walkons.WORKING_WALKONS, **bitparts.WORKING_BITPARTS, **crowdpleasers.WORKING_CROWDPLEASERS, **scenestealers.WORKING_SCENESTEALERS, **showstoppers.WORKING_SHOWSTOPPERS, **leadingparts.WORKING_LEADINGPARTS, **fullhouse.WORKING_FULLHOUSE, **openhouse.WORKING_OPENHOUSE, **lodgers.WORKING_LODGERS, **outpatients.WORKING_OUTPATIENTS, **secondsitting.WORKING_SECONDSITTING, **fishoutofwater.WORKING_FISHOUTOFWATER, **makeyourselfathome.WORKING_MAKEYOURSELFATHOME, **feetunderthetable.WORKING_FEETUNDERTHETABLE, **halfprice.WORKING_HALFPRICE, **onthehouse.WORKING_ONTHEHOUSE, **withextracare.WORKING_WITHEXTRACARE, **iamnotsayingit.WORKING_IAMNOTSAYINGIT, **bendattheknees.WORKING_BENDATTHEKNEES, **stillorsparkling.WORKING_STILLORSPARKLING}

NUCLEI = {"Radiolarian": radiolarian, "Gyroid": gyroid, "SeedHead": seedhead, "Windings": windings, "Bud": bud, "Druse": druse,
          "Chromatin": chromatin, "DesertRose": desertrose, "Peel": lambda: rest(peel), "Meander": meander,
          "Basalt": basalt, "Knot": knot, "Armillary": lambda: rest(armillary), "Shattered": shattered, "Rootball": rootball, "Cone": cone,
          "Gears": lambda: rest(gears), "PuzzleBall": lambda: rest(puzzleball), "Kusudama": kusudama, "Turbine": lambda: rest(turbine), "Suds": suds, "Flock": flock,
          "Scaffold": scaffold, "Ribcage": ribcage,
          "Iris": lambda: rest(iris), "Storm": lambda: rest(storm), "Splash": splash, "Segments": segments, "Orrery": lambda: rest(orrery),
          "Ladder": ladder, "Bronchi": bronchi, "Stairwell": stairwell, "Nest": nest, "Parasols": parasols,
          "Bismuth": bismuth, "Pumice": pumice, "Agate": agate, "Nautilus": nautilus, "Husk": husk, "Croziers": croziers, "Pollen": pollen,
          "Linked": linked, "Antlers": antlers, "Shields": shields,
          **{name: functools.partial(rest, make) for name, make in (working.WORKING | places.WORKING_PLACES | wild.WORKING_WILD
                                                                         | household.WORKING_HOUSEHOLD | toybox.WORKING_TOYBOX | processions.WORKING_PROCESSIONS | roundabouts.WORKING_ROUNDABOUTS | callers.WORKING_CALLERS | fairground.WORKING_FAIRGROUND | pastimes.WORKING_PASTIMES | visitors.WORKING_VISITORS | inventions.WORKING_INVENTIONS | occasions.WORKING_OCCASIONS | spectacles.WORKING_SPECTACLES | marvels.WORKING_MARVELS | novelties.WORKING_NOVELTIES | oddities.WORKING_ODDITIES | notables.WORKING_NOTABLES | celebrities.WORKING_CELEBRITIES | regulars.WORKING_REGULARS | headliners.WORKING_HEADLINERS | encores.WORKING_ENCORES | ovations.WORKING_OVATIONS | curtaincalls.WORKING_CURTAINCALLS | standins.WORKING_STANDINS | understudies.WORKING_UNDERSTUDIES | walkons.WORKING_WALKONS | bitparts.WORKING_BITPARTS | crowdpleasers.WORKING_CROWDPLEASERS | scenestealers.WORKING_SCENESTEALERS | showstoppers.WORKING_SHOWSTOPPERS | leadingparts.WORKING_LEADINGPARTS | fullhouse.WORKING_FULLHOUSE | openhouse.WORKING_OPENHOUSE | lodgers.WORKING_LODGERS | outpatients.WORKING_OUTPATIENTS | secondsitting.WORKING_SECONDSITTING | fishoutofwater.WORKING_FISHOUTOFWATER | makeyourselfathome.WORKING_MAKEYOURSELFATHOME | feetunderthetable.WORKING_FEETUNDERTHETABLE | halfprice.WORKING_HALFPRICE | onthehouse.WORKING_ONTHEHOUSE | withextracare.WORKING_WITHEXTRACARE | iamnotsayingit.WORKING_IAMNOTSAYINGIT | bendattheknees.WORKING_BENDATTHEKNEES | stillorsparkling.WORKING_STILLORSPARKLING).items()}, **places.PLACES, **wild.WILD, **household.HOUSEHOLD, **toybox.TOYBOX, **belongings.BELONGINGS, **plainview.PLAINVIEW, **creatures.CREATURES, **gatherings.GATHERINGS, **redrawn.AGAIN}
