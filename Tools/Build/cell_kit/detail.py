"""The SETTING of a cell: what lies on the core, hangs between the big things and passes the wing. The subject makes a cell
worth looking at; the setting makes it worth flying (richness.py measures it).

    Room(w)                                 # what is already laid, so that detail is put where there is room
    streams(field, apart, ...)              # evenly spaced lines that follow a direction field on the core: ripples, silk, frost, current
    wander(seed, fineness)                  # such a field: a slow random current with no poles the eye can find
    scatter(rng, n, apart)                  # directions no two of which are close
    falls(w, room, rng, ...)                # strings of small flakes hanging towards the core

These lay nothing with a look of its own. What a line is drawn as (a ridge of ooze, a thread, a crack) is the cell's to say,
because the ground is what tells two cells apart at speed: never give two cells the same one.
"""
from __future__ import annotations

import math

import numpy as np

import world as W


class Room:
    """Everything laid so far as balls, to ask whether a new thing fits. Call `see` after laying more."""

    def __init__(self, w):
        self.w = w
        self.see()

    def see(self):
        self.c = np.array(self.w.c, float).reshape(-1, 3)
        self.r = np.linalg.norm(np.array(self.w.s, float).reshape(-1, 3), axis=1) / 2
        self.sites = np.array([s[0] for s in self.w.sites], float).reshape(-1, 3)

    def free(self, p, gap, site_gap=None):
        """No prism's ball within `gap` of p, and no planting site within `site_gap` (gap by default)."""
        if len(self.c) and (np.linalg.norm(self.c - p, axis=1) - self.r).min() < gap:
            return False
        return not len(self.sites) or np.linalg.norm(self.sites - p, axis=1).min() >= (gap if site_gap is None else site_gap)


def wander(seed, fineness=1.6, waves=14, lean=None):
    """A smooth direction field on the unit sphere: f(d) is the way the current runs at d. `lean` is an axis it circles."""
    rng = np.random.default_rng(seed)
    K, phase = W.unit(rng.normal(size=(waves, 3))) * fineness, rng.uniform(0, math.tau, waves)
    A = W.unit(rng.normal(size=(waves, 3)))

    def f(d):
        v = (A * np.cos(K @ d + phase)[:, None]).sum(0) / math.sqrt(waves)
        if lean is not None:
            v = v + 1.4 * np.cross(lean, d)
        return W.unit(v - d * (v @ d))
    return f


def streams(field, apart, step=0.03, longest=60, shortest=8, tries=900, seed=1, stop=None):
    """Lines on the unit sphere that follow `field` and never come within `apart` radians of each other: [array of
    directions]. `stop(d)` ends a line, to keep it off a foot or a footprint."""
    rng = np.random.default_rng(seed)
    near = math.cos(apart)
    laid = np.zeros((0, 3))
    out = []
    for _ in range(tries):
        d = W.unit(rng.normal(size=3))
        if (len(laid) and (laid @ d).max() > near) or (stop and stop(d)):
            continue
        halves = []
        for way in (1, -1):
            p, line, was = d, [], None
            while len(line) < longest // 2:
                t = field(p) * way
                if was is not None and t @ was < 0.2:              # the field turns on itself here
                    break
                p, was = W.unit(p + t * step), t
                if (len(laid) and (laid @ p).max() > near) or (stop and stop(p)):
                    break
                if len(line) > 8 and (np.array(line[:-8]) @ p).max() > near:
                    break
                line.append(p)
            halves.append(line)
        line = halves[1][::-1] + [d] + halves[0]
        if len(line) >= shortest:
            out.append(np.array(line))
            laid = np.vstack([laid, line])
    return out


def scatter(rng, n, apart, ok=None, tries=6000):
    """Up to n directions at least `apart` radians from each other. `ok(d)` may refuse one."""
    out = np.zeros((0, 3))
    near = math.cos(apart)
    for _ in range(tries):
        d = W.unit(rng.normal(size=3))
        if (len(out) and (out @ d).max() > near) or (ok and not ok(d)):
            continue
        out = np.vstack([out, d])
        if len(out) >= n:
            break
    return out


def falls(w, room, rng, strands, lay, low=470.0, high=1130.0, apart=34.0, sway=26.0, gap=20.0):
    """Strings of small things hanging towards the core, each at a height of its own. `lay(at, up, k, i)` lays one flake."""
    for i in range(strands):
        d = W.unit(rng.normal(size=3))
        u, v = W.tangent_pair(d)
        a, r = rng.uniform(low, high - 240), rng.uniform(0, math.tau)
        for k in range(int(rng.integers(6, 15))):
            h = a + k * apart * rng.uniform(0.8, 1.25)
            p = d * h + (u * math.cos(r + k * 0.55) + v * math.sin(r + k * 0.8)) * sway
            if low <= h <= high and room.free(p, gap):
                lay(p, d, k, i)


def facet(w, corners, dom, lane=16.0, thick=3.6, gap=1.6, longest=52.0, inset=2.5, along=None, border=0.0, fill=True):
    """A flat, convex face laid in strips, for anything folded, cut or built of planes. The strips lie along `along` (the longest
    edge by default) and stop `inset` short of every edge, so two faces that share a crease do not clip. `dom` is a team, or a function
    of (lane, piece); lane -1 is the border. A `border` this wide runs along every edge: without one a slanting edge is a staircase; `fill=False` leaves only it, an open window. Big faces of one colour are what still reads from across the cell."""
    P = np.asarray(corners, float)
    turn = np.roll(P, -1, 0) - P
    n = np.cross(P[1] - P[0], P[-1] - P[0])
    if np.linalg.norm(n) < 1e-6:
        return
    n = W.unit(n)
    x = turn[np.linalg.norm(turn, axis=1).argmax()] if along is None else np.asarray(along, float)
    x = W.unit(x - n * (x @ n))
    y = np.cross(n, x)
    o = P.mean(0)
    Q = np.c_[(P - o) @ x, (P - o) @ y]
    E = np.roll(Q, -1, 0) - Q
    N = np.c_[-E[:, 1], E[:, 0]] / np.maximum(np.linalg.norm(E, axis=1), 1e-9)[:, None]     # into the face, for corners in turn
    lim = (N * Q).sum(1) + inset

    def lay(at, way, size, i, j):
        w.plate(o + x * at[0] + y * at[1], n, x * way[0] + y * way[1], size, dom(i, j) if callable(dom) else dom)

    if border:
        k = len(Q)
        inner = lim + border / 2
        ring = [np.linalg.solve(N[[i - 1, i]], inner[[i - 1, i]]) for i in range(k)]        # corners of the border's middle line
        for i in range(k):
            a, b = ring[i], ring[(i + 1) % k]
            way = b - a
            long = np.linalg.norm(way)
            if way @ E[i] <= 0 or long < border * 2:
                continue
            way = way / long
            a, long = a + way * (border * 0.8 + gap), long - 1.6 * border - 2 * gap         # the corners stay open, so two borders never clip
            m = max(1, math.ceil(long / longest))
            for j in range(m):
                if long / m - gap > 2:
                    lay(a + way * (j + 0.5) * long / m, way, (border, thick, long / m - gap), -1, j)
        lim = lim + border + gap
        inset = inset + border + gap

    if not fill:
        return

    def span(v):
        """The x range inside every edge at height v."""
        lo, hi = -np.inf, np.inf
        for (a, b), c in zip(N, lim):
            r = c - b * v
            if abs(a) < 1e-9:
                if r > 0:
                    return 0, 0
            elif a > 0:
                lo = max(lo, r / a)
            else:
                hi = min(hi, r / a)
        return lo, hi

    low, high = Q[:, 1].min() + inset, Q[:, 1].max() - inset
    lanes = max(1, round((high - low) / lane))
    step = (high - low) / lanes
    for i in range(lanes):
        v0, v1 = low + i * step + gap / 2, low + (i + 1) * step - gap / 2
        a, b = span(v0), span(v1)
        lo, hi = max(a[0], b[0]), min(a[1], b[1])
        if hi - lo < 5 or v1 - v0 < 1.5:
            continue
        m = max(1, math.ceil((hi - lo) / longest))
        long = (hi - lo) / m
        for j in range(m):
            lay((lo + (j + 0.5) * long, (v0 + v1) / 2), (1, 0), (v1 - v0, thick, long - gap), i, j)


def panes(points, outline, near=16):
    """The outline (a convex polygon in the plane, corners in turn) shared out among the points: each gets the part nearer to it than to any
    other. Convex pieces that meet along whole edges, as the cells of a wing do, ready for `facet`."""
    P, O = np.asarray(points, float), np.asarray(outline, float)
    out = []
    for i, p in enumerate(P):
        poly = O
        for j in np.argsort(((P - p) ** 2).sum(1))[1:near + 1]:
            n = P[j] - p
            c = n @ (P[j] + p) / 2
            d = c - poly @ n
            keep = []
            for k in range(len(poly)):
                a, b, da, db = poly[k], poly[(k + 1) % len(poly)], d[k], d[(k + 1) % len(poly)]
                if da >= 0:
                    keep.append(a)
                if (da >= 0) != (db >= 0):
                    keep.append(a + (b - a) * da / (da - db))
            poly = np.array(keep)
            if len(poly) < 3:
                break
        out.append(poly)
    return out


def paint(w, **parts):
    """Repaint a finished world by kind of thing: `paint(w, scale=A, belly=B)` gives every prism of a part one team and leaves its pale
    lines (BLUE) as they are. A value can be a function of (where, index). Call it last in `build`. An animal striped in all three teams
    vanishes among its own surroundings; in one colour with pale lines it is known from across the cell."""
    for name in parts:
        if name not in set(w.tag):
            raise KeyError(f"no part called {name}; there are {sorted(set(w.tag))}")
    for i, tag in enumerate(w.tag):
        if tag in parts and w.dom[i] != W.BLUE:
            to = parts[tag]
            w.dom[i] = to(w.c[i], i) if callable(to) else to
