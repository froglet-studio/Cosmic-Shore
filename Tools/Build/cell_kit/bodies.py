"""BODIES: the part every animal cell needs before its own detail.

    over(d, go, angle, r)            # a point reached by leaving direction d towards `go` and travelling `angle` round the core
    Body(path, wide, tall)           # a tapered body along path(s), s in 0..1, with its own back, belly and sides
        .frame(s)                    # centre, forward, back (away from the core), side
        .at(s, f, out)               # a point of the skin: f = 0 on the back, +-pi/2 on the sides, pi on the belly
        .lay(w, rows, pane, dom)     # its skin in panes that follow its length

These lay a plain skin only. Scales, feathers, plates and stripes are the cell's to add.
"""
from __future__ import annotations

import math

import numpy as np

import world as W


def over(d, go, angle, r):
    d = W.unit(np.asarray(d, float))
    go = W.unit(go - d * np.dot(go, d))
    return (d * math.cos(angle) + go * math.sin(angle)) * r


def bezier(P, n):
    """n points of the curve on any number of control points."""
    P = [np.asarray(p, float) for p in P]
    out = []
    for t in np.linspace(0, 1, n):
        q = P
        while len(q) > 1:
            q = [a * (1 - t) + b * t for a, b in zip(q[:-1], q[1:])]
        out.append(q[0])
    return np.array(out)


class Body:
    """`wide` and `tall` are half sizes: numbers, functions of s, or lists of (s, size). `back` is a fixed direction for the
    back, or None for "away from the core"."""

    def __init__(self, path, wide, tall=None, back=None):
        self.path = path
        self.wide = self._size(wide)
        self.tall = self._size(tall) if tall is not None else self.wide
        self.back = back

    @staticmethod
    def _size(x):
        if callable(x):
            return x
        if np.isscalar(x):
            return lambda s: float(x)
        k = np.asarray(x, float)
        return lambda s: float(np.interp(s, k[:, 0], k[:, 1]))

    def frame(self, s, h=0.004):
        c = self.path(s)
        z = W.unit(self.path(min(1, s + h)) - self.path(max(0, s - h)))
        o = c if self.back is None else self.back
        o = W.unit(o - z * np.dot(o, z))
        return c, z, o, np.cross(z, o)

    def out(self, s, f):
        """The direction the skin faces."""
        _c, _z, o, b = self.frame(s)
        return W.unit(o * math.cos(f) / self.tall(s) + b * math.sin(f) / self.wide(s))

    def at(self, s, f, out=0.0):
        c, _z, o, b = self.frame(s)
        p = c + o * self.tall(s) * math.cos(f) + b * self.wide(s) * math.sin(f)
        return p + self.out(s, f) * out if out else p

    def length(self, n=80):
        p = np.array([self.path(s) for s in np.linspace(0, 1, n)])
        return float(np.linalg.norm(np.diff(p, axis=0), axis=1).sum())

    def lay(self, w, rows, pane, dom, thick=5, skip=None, first=0.0, last=1.0, fill=0.87, stagger=0.0):
        """dom and skip take (s, f, row, k)."""
        for i in range(rows):
            s, ds = first + (last - first) * (i + 0.5) / rows, (last - first) * 0.5 / rows
            n = max(5, int(round(math.tau * math.sqrt((self.wide(s) ** 2 + self.tall(s) ** 2) / 2) / pane)))
            for k in range(n):
                f = ((k + 0.5 + stagger * (i % 2)) / n * math.tau + math.pi) % math.tau - math.pi
                if skip and skip(s, f, i, k):
                    continue
                x = self.at(s, f + math.pi / n) - self.at(s, f - math.pi / n)
                y = self.at(min(1, s + ds), f) - self.at(max(0, s - ds), f)
                w.plate(self.at(s, f), np.cross(x, y), y, (np.linalg.norm(x) * fill, thick, np.linalg.norm(y) * fill),
                        dom(s, f, i, k) if callable(dom) else dom)


def plots(w, kind, count, parts=None, apart=130.0, air=None):
    """`count` more planting sites, well apart: on the outward faces of the prisms of `parts`, or in open air between the two
    radii `air`. Call it last. A plant needs as many sites as its `count`, and grows best with as many as its `cap`."""
    have = [np.asarray(s[0], float) for s in w.sites]
    C = np.array(w.c)
    if air:
        cand = [(d * (air[0] + (air[1] - air[0]) * ((k * 0.618) % 1)), d) for k, d in enumerate(W.fibonacci(400))]
        cand = [(p, d) for p, d in cand if ((C - p) ** 2).sum(1).min() > 70.0 ** 2]
    else:
        cand = []
        for i, tag in enumerate(w.tag):
            if tag in parts:
                n = np.asarray(w.R[i])[:, 1]
                n = n if n @ C[i] > 0 else -n
                cand.append((C[i] + n * (w.s[i][1] / 2 + 8), n))
    laid = 0
    for k in np.random.default_rng(len(C)).permutation(len(cand)):
        p, n = cand[k]
        if laid == count:
            break
        if all(((p - q) ** 2).sum() > apart * apart for q in have):
            w.sow(p, n, kind)
            have.append(p)
            laid += 1
    return laid
