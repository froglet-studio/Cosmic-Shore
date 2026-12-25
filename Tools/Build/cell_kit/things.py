"""Shared shapes for a cell full of things everybody knows: bottles, ducks, jars, skulls, flasks.

turned() makes anything that could come off a wheel, hull() any body that is longer than it is round, and choose() finds places for
them that keep clear of each other. See .claude/skills/cell-maker/PLACES.md, "Caves", for what makes such a thing read from afar.
"""
import math

import numpy as np

import world as W


def angle(a, b):
    """The angle between two directions, in radians."""
    return math.acos(float(np.clip(a @ b, -1, 1)))


def turned(w, foot, up, profile, colour, course=46, pane=52, thick=10, skip=None):
    """A thing off a wheel, in courses. profile = [(height, radius)]; colour(t, f) for t up the profile and f round it; skip(p) leaves a hole."""
    p = np.array(profile, float)
    walk = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    u, v = W.tangent_pair(up)
    n = max(2, int(round(walk[-1] / course)))
    for a in range(n):
        t = (a + 0.5) / n
        (h0, r0), (h1, r1), (h, r) = (tuple(np.interp(x * walk[-1], walk, p[:, j]) for j in (0, 1)) for x in (t - 0.5 / n, t + 0.5 / n, t))
        many = max(6, int(round(math.tau * r / pane)))
        for b in range(many):
            f = math.tau * (b + 0.5 * (a % 2)) / many
            o = u * math.cos(f) + v * math.sin(f)
            c = foot + up * h + o * r
            if skip and skip(c):
                continue
            go = W.unit(up * (h1 - h0) + o * (r1 - r0))
            w.plate(c, W.unit(o * (h1 - h0) - up * (r1 - r0)), go, (math.tau * r / many * 0.92, thick, math.hypot(h1 - h0, r1 - r0) * 0.93), colour(t, f))


def hull(w, c, go, up, shape, colour, pane=50, thick=12, skip=None):
    """A body in even courses along `go`. shape = [(along, half height, half width, lift)]."""
    side = np.cross(up, go)
    s = np.array(shape, float)
    span = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(s[:, :2], axis=0), axis=1))])
    n = max(2, int(round(span[-1] / pane)))
    look = lambda t: [float(np.interp(t * span[-1], span, s[:, j])) for j in range(4)]
    for a in range(n):
        x0, h0, w0, l0 = look(a / n)
        x1, h1, w1, l1 = look((a + 1) / n)
        x, h, b, lift = look((a + 0.5) / n)
        many = max(6, int(round(math.pi * (h + b) / pane)))
        for k in range(many):
            f = math.tau * (k + 0.5 * (a % 2)) / many
            q = c + go * x + up * (lift + h * math.cos(f)) + side * b * math.sin(f)
            if skip and skip(q):
                continue
            along = go * (x1 - x0) + up * (l1 - l0 + (h1 - h0) * math.cos(f)) + side * (w1 - w0) * math.sin(f)
            round_ = side * b * math.cos(f) - up * h * math.sin(f)
            w.plate(q, W.unit(np.cross(round_, along)), W.unit(along), (math.tau * np.linalg.norm(round_) / many * 0.92, thick, np.linalg.norm(along) * 0.92), colour)


def choose(want, gap, ok, seed=700):
    """`want` directions at least `gap` apart that pass ok(d)."""
    got = []
    for d in W.fibonacci(seed):
        if ok(d) and all(angle(d, g) > gap for g in got):
            got.append(d)
            if len(got) == want:
                break
    return got


def line(d, f):
    """A direction across the ground at d, turned by f."""
    u, v = W.tangent_pair(d)
    return u * math.cos(f) + v * math.sin(f)


def tube(w, pts, wide, deep, across, colour, course=42, pane=44, thick=11):
    """A hollow cloth tube along a path. `wide` and `deep` give its half sizes at t in 0..1, `across` points along its width."""
    pts = np.array(pts)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))])
    n = max(1, int(round(s[-1] / course)))
    for j in range(n):
        t = (j + 0.5) / n
        c, a, b = (np.array([np.interp(s[-1] * x, s, pts[:, k]) for k in range(3)]) for x in (t, max(0, t - 0.04), min(1, t + 0.04)))
        go = W.unit(b - a)
        x = W.unit(across - go * float(across @ go))
        y = np.cross(go, x)
        A, B = wide(t), deep(t)
        ph = np.linspace(0, math.tau, 181)
        q = np.stack([A * np.cos(ph), B * np.sin(ph)], 1)
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        m = max(5, int(round(L[-1] / pane)))
        for i in range(m):
            f = float(np.interp(L[-1] * (i + 0.5 * (j % 2)) / m, L, ph))
            o = W.unit(x * math.cos(f) / A + y * math.sin(f) / B)
            w.plate(c + x * A * math.cos(f) + y * B * math.sin(f), o, go, (L[-1] / m * 0.92, thick, s[-1] / n * 0.93), colour(t, f))


def local(d, m, go):
    """Where a direction falls on the flat sheet that touches the ball at m: x to the side, y along go. None behind it."""
    z = float(d @ m)
    return (float(d @ np.cross(m, go)) / z, float(d @ go) / z) if z > 0.4 else None


def rim(m, go, inside, reach=0.5, count=120):
    """Directions round the edge of an opening cut at m. `inside(x, y)` says what is hole; every edge must be seen from the middle."""
    side, out = np.cross(m, go), []
    for a in np.linspace(0, math.tau, count + 1)[:-1]:
        o = go * math.sin(a) + side * math.cos(a)
        r = next((r for r in np.linspace(0.005, reach, 300) if not inside(r * math.cos(a), r * math.sin(a))), reach)
        out.append(W.unit(m + o * r))
    return out


def box(w, c, a, b, n, size, colour, cut=()):
    """A box of plates, `size` along a, b and n. `cut` names faces to leave open: (axis, sign)."""
    axes, half = (a, b, n), [s / 2 for s in size]
    for i in range(3):
        j, k = (i + 1) % 3, (i + 2) % 3
        for e in (-1, 1):
            if (i, e) in cut:
                continue
            m, o = (max(1, int(round(size[q] / 48))) for q in (j, k))
            for x in range(m):
                for y in range(o):
                    w.plate(c + axes[i] * e * (half[i] - 6) + axes[j] * ((x + 0.5) / m - 0.5) * (size[j] - 14) + axes[k] * ((y + 0.5) / o - 0.5) * (size[k] - 14),
                            axes[i] * e, axes[j], ((size[k] - 14) / o * 0.92, 10, (size[j] - 14) / m * 0.92), colour)


def polygon(points):
    """A test for an opening drawn as a polygon: `hole(x, y, more)` is true inside it, or within `more` of its edge."""
    P = np.array(points, float)
    Q_ = np.roll(P, -1, 0)

    def hole(x, y, more=0.0):
        up = (P[:, 1] > y) != (Q_[:, 1] > y)
        with np.errstate(divide="ignore", invalid="ignore"):
            across = x < (Q_[:, 0] - P[:, 0]) * (y - P[:, 1]) / (Q_[:, 1] - P[:, 1]) + P[:, 0]
        if np.count_nonzero(up & across) % 2:
            return True
        e = Q_ - P
        t = np.clip(((np.array([x, y]) - P) * e).sum(1) / (e * e).sum(1), 0, 1)[:, None]
        return more > 0 and float(np.min(np.linalg.norm(P + e * t - (x, y), axis=1))) < more
    return hole
