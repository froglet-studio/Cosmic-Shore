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
