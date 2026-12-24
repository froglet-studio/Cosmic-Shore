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


def diatoms(w):
    for i, d in enumerate(W.fibonacci(14)):
        s = Seat(d * 800, W.unit(w.rng.normal(size=3)), i)
        dom = T[i % 3]
        if i % 3 == 0:                                      # the pill box
            for z in (-28, 28):
                for r in range(30, 180, 24):
                    n = max(6, int(r * TAU / 26))
                    for k in range(n):
                        w.plate(s.polar(r, k * TAU / n, z), s.z, s.polar(1, k * TAU / n) - s.o, (17, 3, 17), dom if r % 48 else N)
            w.ring(s.o, s.z, 186, 50, 5, 44, dom)
        elif i % 3 == 1:                                    # the star
            for k in range(6):
                a = k * TAU / 6
                w.rod([s.polar(20, a), s.polar(200, a)], 26, 12, 17, lambda j, n, q=dom: N if j % 4 == 0 else q, normal=s.z)
        else:                                               # the boat
            for t in np.linspace(-1, 1, 34):
                h = 62 * (1 - t * t) ** 0.7
                w.rod([s.p(t * 210, -h - 3), s.p(t * 210, h + 3)], 7, 9, 18, dom, normal=s.z)
            w.rod([s.p(-222, 0, 12), s.p(222, 0, 12)], 9, 5, 18, N, normal=s.z)


def gillhall(w):
    for i, d in enumerate(W.fibonacci(8)):
        s = Seat(d * 640, d, i)
        R, dom = 190 + 50 * math.sin(i * 1.9), T[i % 3]
        dome = lambda u, v: s.polar(R * math.sin(1.5 * v + 0.05), u * TAU, 180 + 0.62 * R * math.cos(1.5 * v))
        surface(w, dome, 40, 9, lambda a, b: N if (a * 7 + b * 3) % 11 == 0 else dom, 4)
        for k in range(48):
            a = k * TAU / 48
            for r in (60, 95, 130, 165, 200):
                if r < R - 8 and (k % 2 == 0 or r > 95):
                    w.plate(s.polar(r, a, 178), W.unit(np.cross(s.z, s.polar(1, a) - s.o)), s.polar(1, a) - s.o, (26, 1.5, 30), N if k % 2 else dom)
        w.rod([s.p(0, 0, z) for z in (-190, 160)], 40, 40, 24, dom, normal=s.x)


def curtains(w):
    for i in range(6):
        d = OCTA[i]
        s = Seat(np.zeros(3), d, i)
        def sheet(u, v, i=i):
            a = u * TAU * 0.62 + i
            r = 560 + 330 * v + 55 * math.sin(a * 6 + i)
            lat = 0.35 + 0.16 * math.sin(a * 5) + 0.10 * v
            return s.polar(r * math.cos(lat), a, r * math.sin(lat))
        surface(w, sheet, 90, 7, lambda a, b, i=i: T[(i + b // 3) % 3] if b % 3 else N, 1.6, 0.74)


def helix(w):
    for i in range(3):
        s = Seat(np.zeros(3), OCTA[i], i)
        for m in (0, math.pi):
            pts = []
            for t in np.linspace(0, 1, 420):
                a, q = t * TAU * 0.96, t * TAU * 9 + m
                R = 790 + 105 * math.cos(q)
                pts.append(s.polar(R, a, 105 * math.sin(q) + 120 * math.sin(2 * a + i)))
            w.rod(pts, 20, 7, 24, T[(i + (m > 0)) % 3], normal=lambda p: p)
        for k in range(88):
            t = k / 88
            a, q = t * TAU * 0.96, t * TAU * 9
            c = s.polar(790, a, 120 * math.sin(2 * a + i))
            o = s.polar(790 + 90 * math.cos(q), a, 90 * math.sin(q) + 120 * math.sin(2 * a + i)) - c
            w.rod([c - o, c - o * 0.06], 8, 5, 40, N)
            w.rod([c + o * 0.06, c + o], 8, 5, 40, T[(i + 2) % 3])


def sponge(w):
    for i, d in enumerate(W.fibonacci(8)):
        s = Seat(d * 430, W.unit(d + 0.25 * w.rng.normal(size=3)), i)
        H = 560 + 70 * math.sin(i)
        rad = lambda t: 62 + 62 * math.sin(math.pi * min(1, t * 0.72 + 0.05))
        bend = lambda t: 90 * math.sin(t * 2.2 + i) * t
        at = lambda t, a: s.polar(rad(t), a, H * t) + s.x * bend(t)
        for k in range(12):
            a = k * TAU / 12
            w.rod([at(t, a) for t in np.linspace(0, 1, 30)], 6, 5, 26, T[i % 3])
            for m in (-1, 1):
                w.rod([at(t, a + m * t * 4.4) * 1.0 + W.unit(at(t, a + m * t * 4.4) - s.p(0, 0, H * t) - s.x * bend(t)) * 7 * m for t in np.linspace(0, 1, 44)], 4, 3, 20, N if m > 0 else T[i % 3])
        for t in np.linspace(0.03, 1, 20):
            w.ring(s.p(0, 0, H * t) + s.x * bend(t), s.z, rad(t) - 8, 4, 4, 22, T[i % 3])


def frogspawn(w):
    for i, d in enumerate(W.fibonacci(6)):
        c = d * 790
        for k, q in enumerate(W.fibonacci(16)):
            e = c + q * 150 + w.rng.normal(size=3) * 16
            ball(w, e, 58, 80, T[i % 3], 10, thick=2)
            curl = Seat(e, w.rng.normal(size=3))
            w.rod([curl.polar(24, a, 5 * a) for a in np.linspace(0, 4.4, 14)], 14, 12, 12, N, taper=lambda t: 1.3 - t)


# What each form could be (agreed with Garrett, 2026-12-23, by its number on the first picture of 24): fallen fauna are
# 1 Nautilus, 3 Whale Fall, 12 Moth Court, 15 Urchins, 19 Kraken and 21 Siphonophore; 4 Orb Webs is built by living
# spiders; 8 Volvox is living fauna; the rest are living flora, 6 Radiolaria and 24 Peacock included.
# The six fallen and Volvox are cells now (cells/<key>.py), so every row still here is a living plant.

# key: (name, what a pilot does there, plants the game has, creatures the game has, what is missing)
LINEUP = {
    "diatoms": ("Diatoms", "Skim glass boxes, stars and boats", "Quasicrystal, Star Moss", "Copepod, Salp, Wisp", "gliding diatom chain"),
    "gillhall": ("Gill Hall", "Race the gills on the underside of great caps", "Reindeer Lichen, Pixie Cup", "Beetle, Rootvole, Wisp", "glowing fungi (14 designed, none in the game)"),
    "curtains": ("Curtains", "Ride the folds of six hanging lights", "Reed, Beard Lichen, Tendril", "Ray, Salp, Hourglass Swarm", "nothing"),
    "helix": ("Double Helix", "Take either strand; the rungs let you change over", "Tendril, Nerve", "Tadpole, Spore, Plume", "nothing"),
    "sponge": ("Glass Sponge", "Down through a woven basket and out of its side", "Lantern, Reed", "Copepod, Salp, Glasscud", "pair of shrimp that never leave the basket"),
    "frogspawn": ("Frogspawn", "Weave through clutches of eggs, each with something in it", "Reed, Watershed", "Tadpole, Heron, Dragonfly", "frog"),
}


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
