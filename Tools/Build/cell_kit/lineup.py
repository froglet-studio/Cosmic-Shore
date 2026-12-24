#!/usr/bin/env python3
"""The LINEUP: cells not built yet, each drawn as a rough world so it can be judged by eye before anyone polishes it.

    python3 Tools/Build/cell_kit/lineup.py [key ...]      # one picture each and a contact sheet, in $CELL_LOOK_DIR

A row holds the name, one line of what a pilot does there, the plants and creatures the game already has for it, and
what it still LACKS (the brief for /flora and /fauna-maker). To build one, move its sketch into cells/<key>.py and take
it through the /cell-maker skill: the sketches here are neither flush nor balanced to the ship bar.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402

J, B, G, N = W.JADE, W.RUBY, W.GOLD, W.BLUE
T = W.TEAMS
OCTA = [np.array(v, float) for v in ((1, 0, 0), (0, 1, 0), (0, 0, 1), (-1, 0, 0), (0, -1, 0), (0, 0, -1))]
CUBE = [W.unit([a, b, c]) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
TAU = 2 * math.pi


class Seat:
    """A local frame standing at a place in the cell: p(x, y, z) with z along the axis."""

    def __init__(self, at, axis, spin=0.0):
        u, v = W.tangent_pair(axis)
        self.o, self.z = np.asarray(at, float), W.unit(axis)
        self.x = u * math.cos(spin) + v * math.sin(spin)
        self.y = np.cross(self.z, self.x)

    def p(self, x, y, z=0.0):
        return self.o + self.x * x + self.y * y + self.z * z

    def polar(self, r, a, z=0.0):
        return self.p(r * math.cos(a), r * math.sin(a), z)


def surface(w, f, nu, nv, dom, thick=2.0, fill=0.84, wrap=False, skip=None, kind=W.PLAIN):
    """Panes over a parametric surface f(u, v), u and v in 0..1. dom and skip may be functions of (i, j)."""
    for i in range(nu):
        for j in range(nv):
            if skip and skip(i, j):
                continue
            u, v, du, dv = (i + 0.5) / nu, (j + 0.5) / nv, 0.5 / nu, 0.5 / nv
            a = f(u + du, v) - f(u - du, v)
            b = f(u, v + dv) - f(u, v - dv)
            n = np.cross(a, b)
            la, lb = np.linalg.norm(a), np.linalg.norm(b)
            if la < 2 or lb < 2 or np.linalg.norm(n) < 1:
                continue
            w.plate(f(u, v), n, b, (la * fill, thick, lb * fill), dom(i, j) if callable(dom) else dom, kind)


def ball(w, c, r, n, dom, size=None, kind=W.PLAIN, thick=3):
    side = size or r * math.sqrt(4 * math.pi / n) * 0.74
    for d in W.fibonacci(n):
        w.plate(c + d * r, d, W.tangent_pair(d)[0], (side, thick, side), dom, kind)


# ── the sketches ─────────────────────────────────────────────────────────────────────────────


# What each form could be (agreed with Garrett, 2026-12-23, by its number on the first picture of 24): fallen fauna are
# 1 Nautilus, 3 Whale Fall, 12 Moth Court, 15 Urchins, 19 Kraken and 21 Siphonophore; 4 Orb Webs is built by living
# spiders; 8 Volvox is living fauna; the rest are living flora, 6 Radiolaria and 24 Peacock included.
# All 24 are cells now (cells/<key>.py), so the table is empty. The drawing tools above stay for the next lineup: sketch a
# concept in a function here, add its row, and draw it before building it.

# key: (name, what a pilot does there, plants the game has, creatures the game has, what is missing)
LINEUP = {}


def draw(keys, out):
    import look
    shots = {"whole": {"azimuth": 34, "elevation": 20, "radius": 1000, "distance": 0.80, "centreOrigin": True, "fov": 48}}
    paths = []
    for k in keys:
        w = W.World(len(k) * 7 + 3)
        globals()[k](w)
        v = w.by_domain()
        got, _g = look.shoot(w, shots, out, "lineup_" + k, size=(640, 420))
        paths += got
        print(f"{k:14} {len(w.c):6} prisms, {w.outside:4} outside, teams {[round(v[t] / max(1, max(v.values())), 2) for t in T]}", flush=True)
    return paths


if __name__ == "__main__":
    import tempfile
    keys = sys.argv[1:] or list(LINEUP)
    draw(keys, os.environ.get("CELL_LOOK_DIR", os.path.join(tempfile.gettempdir(), "cell_looks")))
