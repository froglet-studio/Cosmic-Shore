#!/usr/bin/env python3
"""Plants for the dunes, the forests, the caves and the vents, drawn prism by prism (FigureFlora).

    python3 Tools/Build/wild_figures.py [species ...] [--elements]      # pictures, as fungi_figures.py makes them

Written into the game by author_figure_flora_assets.py. The crystal is at the origin and +y is the way the plant grows:
for a plant that HANGS (GlowThreads, Wisteria, Willow) a cell plants it on a ceiling with up pointing down, and +y is the fall.
"""
from __future__ import annotations

import math
import sys

import numpy as np

import fungi_figures
from flora_figure import TAU, Figure, polar
import world as W

UP = np.array([0.0, 1.0, 0.0])
ROOM = fungi_figures.ROOM


def walk(start, heading, steps, step):
    """Points and headings of a path that follows `heading(t)`, a unit vector for t in 0..1, `step(t)` long a step."""
    p, out = np.asarray(start, float), []
    for j in range(steps):
        t = (j + 0.5) / steps
        go, L = W.unit(heading(t)), step(t) if callable(step) else step
        out.append((p + go * L / 2, go, L, t))
        p = p + go * L
    return out


def strap(f, path, side, wide, lanes=1, thick=0.6, part="leaf", root=False, fill=0.9, keel=0.0, keep=None):
    """A leaf or petal laid along a walk: `lanes` plates side by side, folded up from the middle by `keel` radians."""
    for j, (c, go, L, t) in enumerate(path):
        x = W.unit(side - go * float(np.dot(side, go)))
        n = W.unit(np.cross(go, x))
        w = (wide(t) if callable(wide) else wide) / lanes
        for i in range(lanes):
            if keep and not keep(t, i):
                continue
            m = i - (lanes - 1) / 2
            tilt = keel * (0 if m == 0 else math.copysign(1, m))
            across = x * math.cos(tilt) + n * math.sin(tilt)
            f.plate(c + x * m * w * math.cos(keel) + n * abs(m) * w * math.sin(keel), W.unit(np.cross(go, across)), go,
                    (w * fill, thick, L * fill), part, root and j == 0)


# ── dunes ──

def marram():
    """Dune grass: a tuft of long thin blades that the wind has laid over one way, with three flower spikes above them."""
    f = Figure()
    n = 34
    for k in range(n):
        q = (k + 0.5) / n
        a, r = k * W.GOLDEN, 7.4 + 6.4 * math.sqrt(q)
        o = polar(1, a)
        lee = 0.5 + 0.5 * o[0]                             # 1 on the side the wind blows to
        tall = 0.72 + 0.28 * math.sin(2.3 * k + 0.4)
        lean, bend = 0.10 + 0.26 * q, (1.35 + 0.55 * lee) * (0.85 + 0.3 * math.sin(4.1 * k))
        spread = 0.30 * o[2] + 0.10 * math.sin(3.7 * k)

        def heading(t, o=o, lean=lean, bend=bend, spread=spread):
            th = bend * t ** 1.7
            return UP * math.cos(th) + np.array([math.sin(th), 0, spread * math.sin(th)]) + o * lean * (1 - t)
        m = 13
        path = walk(o * r - UP * 7.0, heading, m, 5.2 * tall)
        side = np.array([-0.35 * o[2], 0, 1.0])
        strap(f, path, side, lambda t: 2.1 * (1 - 0.78 * t ** 1.6), part="blade", root=True, thick=0.55, fill=0.93)
    for k, a in enumerate((0.7, 2.8, 4.9)):                # the flower spikes, tight and upright
        o = polar(1, a)
        path = walk(o * 6.9 - UP * 6.0, lambda t, o=o: UP + o * 0.10 + np.array([0.42 * t * t, 0, 0]), 15, 4.9 + 0.35 * k)
        for j, (c, go, L, t) in enumerate(path):
            if j < 10:
                f.plate(c, o, go, (0.9, 0.9, L * 0.9), "stalk", j == 0)
            else:
                g = math.sin(math.pi * (0.18 + 0.78 * (t - 0.66) / 0.34))
                x, y = W.tangent_pair(go)
                for i in range(4):
                    b = x * math.cos(i * TAU / 4 + j) + y * math.sin(i * TAU / 4 + j)
                    f.plate(c + b * (0.8 + 0.9 * g), W.unit(b - go * 0.25), W.unit(go + b * 0.25), (1.2 * g + 0.5, 0.7, L * 0.8), "seed")
    return f.finish(9.5, heart=ROOM)


def welwitschia():
    """The two-leaved ancient: a low woody bowl round the light, two endless leaves torn to ribbons that curl on the sand."""
    f = Figure()
    for ring, (r, y, n, tip) in enumerate(((8.6, -4.6, 18, 0.55), (10.8, -1.4, 22, 0.25))):    # the bowl
        for k in range(n):
            o = polar(1, (k + 0.5 * ring) * TAU / n)
            f.plate(o * r + UP * y, W.unit(o - UP * tip), W.unit(UP + o * tip), (TAU * r / n * 0.86, 1.1, 3.5), "bowl", ring == 0 and k % 2 == 0)
    n = 6
    for leaf_no in range(2):                               # each leaf is whole where it leaves the bowl and torn beyond
        for k in range(n):
            s = (k + 0.5) / n * 2 - 1
            ahead, across = polar(1, leaf_no * math.pi), polar(1, leaf_no * math.pi + math.pi / 2)
            a = s * 0.62
            o, side = ahead * math.cos(a) + across * math.sin(a), across * math.cos(a) - ahead * math.sin(a)
            key = k + 7 * leaf_no
            wave, tear = 0.5 * s + 1.4 * leaf_no, 0.75 * math.sin(2.9 * key + 0.6)
            curl = 5.6 + 1.4 * math.sin(1.7 * key)
            end = 0.62 + 0.10 * math.sin(3.1 * key)
            big = 1.0 + 0.24 * math.sin(2.1 * key + 1) + 0.18 * (1 - abs(s))

            def heading(t, o=o, side=side, wave=wave, tear=tear, curl=curl, end=end):
                roll = max(0.0, t - end) / (1 - end)
                pitch = 0.55 * (1 - t / 0.16) if t < 0.16 else 0.66 * math.sin(11.0 * (t - 0.16) + wave + 2.4 * key * max(0, t - 0.35)) * min(1, 5 * (t - 0.16)) - 0.10
                pitch = pitch * (1 - min(1, 2 * roll)) + curl * roll ** 1.4
                return (o + side * tear * max(0, t - 0.28) * 2.2) * math.cos(pitch) + UP * math.sin(pitch)
            start = ahead * math.sqrt(max(4.0, 12.6 ** 2 - (s * 15.0) ** 2)) + across * s * 15.0 + UP * 0.9
            path = walk(start, heading, 19, lambda t, big=big: big * (3.5 - 1.2 * max(0, t - 0.6) / 0.4))
            strap(f, path, side, lambda t: 5.4 + 2.6 * min(1, 2.4 * t) - 3.4 * max(0, t - 0.5), lanes=2, thick=0.7,
                  part="leaf", keel=0.12, fill=0.92, keep=lambda t, i, key=key: t < 0.80 or (i + key) % 2 == 0)
    for k in range(8):                                     # the cones, on short stalks round the rim
        o = polar(1, (k + 0.5) * TAU / 8)
        go = W.unit(UP + o * (0.10 if k % 2 else 0.42))
        base = o * 10.2 + UP * 2.2
        f.plate(base + go * 1.9, o, go, (0.8, 0.8, 3.2), "stalk")
        x, y = W.tangent_pair(go)
        for j in range(5):
            g = (0.9, 1.25, 1.25, 1.0, 0.6)[j]
            for i in range(3):
                b = x * math.cos(i * TAU / 3 + j * 1.05) + y * math.sin(i * TAU / 3 + j * 1.05)
                f.plate(base + go * (4.6 + 2.0 * j) + b * 1.0 * g, W.unit(b - go * 0.3), W.unit(go + b * 0.3), (1.7 * g, 0.7, 1.9), "cone")
    return f.finish(9.5, heart=ROOM)


# ── vents ──

def tube_worms():
    """A clump of giant tube worms: ringed white tubes leaning out from one foot, a feathered plume open at each mouth."""
    f = Figure()
    n = 11
    for k in range(n):
        q = (k + 0.5) / n
        a, r = k * W.GOLDEN, 9.6 + 8.4 * math.sqrt(q)
        o = polar(1, a)
        high = 58 - 34 * q + 5 * math.sin(2.1 * k)
        lean, wob = 0.08 + 0.52 * q, 0.16 * math.sin(1.3 * k)
        side = polar(1, a + math.pi / 2)
        steps = max(4, int(round(high / 5.4)))
        path = walk(o * r - UP * 8.0, lambda t, o=o, lean=lean, side=side, wob=wob: UP + o * lean * (0.5 + t) + side * wob * math.sin(5 * t), steps, 5.4)
        for j, (c, go, L, t) in enumerate(path):
            x, y = W.tangent_pair(go)
            R = 1.55 + 0.45 * t
            for i in range(5):                             # each ring flares a little over the next, like a stack of cups
                b = x * math.cos(i * TAU / 5 + 0.63 * (j % 2)) + y * math.sin(i * TAU / 5 + 0.63 * (j % 2))
                f.plate(c + b * R, W.unit(b - go * 0.10), W.unit(go + b * 0.10), (1.18 * R, 0.6, L * 0.86), "tube", j == 0 and k < 6)
        c, go, L, _t = path[-1]
        top = c + go * (L / 2)
        x, y = W.tangent_pair(go)
        s = 0.86 + 0.40 * (1 - q)
        f.plate(top + go * 6.5 * s, x, go, (0.9 * s, 0.9 * s, 11.0 * s), "quill")
        for lay, (m, h, r, tilt, long, wide) in enumerate(((7, 3.2, 2.9, 0.75, 5.0, 1.7), (8, 6.6, 3.5, 0.62, 5.4, 1.8), (8, 10.0, 3.2, 0.50, 5.2, 1.6), (7, 13.2, 2.5, 0.38, 4.8, 1.4), (5, 16.2, 1.6, 0.24, 4.2, 1.2))):
            for i in range(m):                             # the plume: a flame of filaments, each rank standing out of the one below
                b = x * math.cos((i + 0.5 * lay) * TAU / m) + y * math.sin((i + 0.5 * lay) * TAU / m)
                f.plate(top + (go * h + b * r) * s, W.unit(b - go * tilt), W.unit(go + b * tilt), (wide * s, 0.55, long * s), "plume")
    return f.finish(9.0, heart=ROOM)


# ── forests ──

def leaf(f, base, go, face, long, wide, veins=5, part="leaf", droop=0.55):
    """One broad leaf as its veins: pairs of plates that leave the rib forward and outward, longest a third of the way up."""
    p = np.asarray(base, float)
    side = W.unit(np.cross(go, face))
    for j in range(veins):
        t = (j + 0.5) / veins
        d = W.unit(go - face * droop * t * t)
        up = W.unit(np.cross(side, d))
        L = long / veins
        reach = wide / 2 * (0.62, 1.0, 0.92, 0.66, 0.40)[int(5 * t)] * 1.12
        ang = 0.92 - 0.50 * t                              # the veins close up toward the tip
        for m in (-1, 1):
            out = W.unit(side * m * math.cos(0.22) + up * math.sin(0.22))
            v = W.unit(d * math.cos(ang) + out * math.sin(ang))
            f.plate(p + v * (reach / 2 + 0.35), W.unit(np.cross(d, out) * m), v, (L * math.sin(ang + 0.10) * 0.94, 0.6, reach), part)
        p = p + d * L
    f.plate(p + d * (0.5 + 0.09 * long), up, d, (0.13 * wide, 0.6, 0.18 * long), part)


def leaf_spray():
    """The end of a bough: three twigs that part round the light, each carrying two broad veined leaves laid open to the sky."""
    f = Figure()
    for k in range(3):
        a = k * TAU / 3
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        path = walk(o * 7.6 - UP * 4.6, lambda t, o=o, side=side: o * (0.9 + 0.3 * t) + UP * (1.0 - 1.15 * t) + side * 0.25 * math.sin(4 * t), 4, 4.3)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, UP, go, (1.5 - 0.5 * t, 1.1, L * 0.9), "twig", j == 0)
        tip, go = path[-1][0] + path[-1][1] * 2.4, path[-1][1]
        leaf(f, tip, W.unit(go + UP * 0.10), UP, 18.0, 19.0)
        q = path[1][0]                                     # the second leaf fills the gap to the next twig
        d = W.unit(o * 0.42 + side * 0.95 + UP * 0.12)
        f.plate(q + d * 2.6 + UP * 0.5, UP, d, (0.9, 0.9, 3.0), "twig")
        leaf(f, q + d * 4.4 + UP * 0.6, d, UP, 17.0, 17.0)
    return f.finish(12.0, heart=ROOM)


def wisteria():
    """Wisteria: long tapering chains of blossom that hang from one knot of vine, each at its own length."""
    f = Figure()
    n = 9
    for k in range(9):                                     # the knot it hangs from
        o, side = polar(1, k * TAU / 9), polar(1, k * TAU / 9 + math.pi / 2)
        f.plate(o * 8.4 - UP * 3.0, W.unit(o - UP), W.unit(side + UP * 0.35), (2.0, 1.4, 5.0), "vine", k % 3 == 0)
    for k in range(n):
        q = (k + 0.5) / n
        a, r = k * W.GOLDEN, 7.6 + 13.4 * math.sqrt(q)
        o = polar(1, a)
        L = 74 - 34 * q + 9 * math.sin(2.2 * k + 1)
        top = o * r + UP * (1.0 - 3.0 * q)
        f.rod([o * 8.6 - UP * 2.0, (o * 8.6 + top) / 2 - UP * 1.6, top], 1.2, 1.2, 4.0, part="vine")
        m = int(round(L / 4.4))
        sway = polar(1, a + 1.1)
        for j in range(m):
            t = (j + 0.5) / m
            at = lambda t: top + UP * (1.5 + L * t) + sway * 1.9 * math.sin(3.0 * t + k) * t + o * 2.0 * t
            go = W.unit(at(t + 0.01) - at(t - 0.01))
            f.plate(at(t), o, go, (0.7, 0.7, L / m * 0.86), "rachis")
            g = min(1.0, 0.45 + 4.0 * t) * (1 - t) ** 0.62 * (1.12 - 0.4 * q)
            x, y = W.tangent_pair(go)
            petals = 5 if g > 0.62 else 4 if g > 0.36 else 3
            for i in range(petals):                        # a whorl of blossom, each floret cupped down the chain
                b = x * math.cos(i * TAU / petals + j * 0.63) + y * math.sin(i * TAU / petals + j * 0.63)
                f.plate(at(t) + b * (1.0 + 2.9 * g) + go * 0.5, W.unit(b + go * 0.5), W.unit(go - b * 0.5), (0.8 + 2.9 * g, 0.6, 1.5 + 2.1 * g), "floret")
    return f.finish(9.5, heart=ROOM)


def willow():
    """A willow's curtain: whips that spring out from the light, fall together and trail narrow leaves in pairs."""
    f = Figure()
    n = 17
    for k in range(n):
        q = (k + 0.5) / n
        a = k * W.GOLDEN
        o, side = polar(1, a), polar(1, a + math.pi / 2)
        out = 0.30 + 1.05 * q
        steps = 17 - (k * 5) % 6
        path = walk(o * 7.3 - UP * (1.0 + 3.0 * q), lambda t, o=o, side=side, out=out, k=k: UP * (0.35 + 1.6 * t ** 0.5) + o * out * 1.7 * (1 - t) ** 3.2 - UP * 0.75 * (1 - t) ** 9
                    + side * 0.13 * math.sin(6 * t + k), steps, 5.0)
        for j, (c, go, L, t) in enumerate(path):
            f.plate(c, o, go, (1.0 - 0.4 * t, 0.8 - 0.25 * t, L * 0.9), "whip", j == 0)
            if j < 2:
                continue
            turn = 0.6 * j
            x, y = W.tangent_pair(go)
            for m in (-1, 1):
                b = (x * math.cos(turn) + y * math.sin(turn)) * m
                d = W.unit(go * 1.0 + b * 0.42)
                f.plate(c + d * 3.3 + b * 0.8, W.unit(np.cross(d, np.cross(go, b))), d, (1.2, 0.5, 5.6 - 1.4 * t), "leaf")
    return f.finish(9.5, heart=ROOM)


def ivy():
    """Ivy laid flat on what it climbs: runners that wander and fork from one root, broad veined leaves lifted off the bark.
    +y is the way OUT of the wall. The mat bows back a little so that it hugs a trunk about a hundred and forty across."""
    f = Figure()
    lay = lambda p: np.array([p[0], -7.6 - (p[0] ** 2 + p[2] ** 2) / 260.0, p[2]])
    runs = []

    def run(p, a, steps, seed, turn, age, root):
        pts = []
        for j in range(steps):
            a += turn * math.sin(0.9 * j + seed) + 0.05 * turn
            q = p + polar(5.4, a)
            pts.append((lay(p), lay(q), age + (1 - age) * j / steps))
            if root and j == 3:
                run(q + polar(1.2, a + 0.95), a + 0.85, steps - 4, seed + 2.1, 0.36, 0.35, False)
            p = q
        runs.append((pts, root, seed))
    for k in range(4):
        a0 = k * TAU / 4 + 0.2
        run(polar(7.0, a0), a0, 10 + k % 2, 1.9 * k, 0.34, 0.0, True)
    for pts, root, seed in runs:                           # every stem first, so that a leaf yields to a stem
        for j, (u, v, t) in enumerate(pts):
            f.plate((u + v) / 2, UP, W.unit(v - u), (1.6 - 0.7 * t, 1.0, np.linalg.norm(v - u) * 0.9), "runner", root and j == 0)
    for pts, root, seed in runs:
        for j, (u, v, t) in enumerate(pts):
            if j % 2 == (0 if root else 1):
                continue
            go = W.unit(v - u)
            m = 1 if j % 4 < 2 else -1
            side = W.unit(np.cross(UP, go)) * m
            size = (1.85 - 0.70 * t) * (1.0 + 0.10 * math.sin(3 * j + seed))
            d = W.unit(side + go * 0.35)
            leaf(f, (u + v) / 2 + UP * (1.7 + 0.5 * (j % 3)) + d * 1.9, W.unit(d + UP * 0.10), W.unit(UP - d * 0.10), 8.8 * size, 8.8 * size, veins=4, droop=0.35)
    f.finish(9.5, heart=ROOM)
    f.foot = 9.0                                           # it stands on its middle: the edges bow past the trunk's side
    return f


# ── caves ──

def glow_threads():
    """Glow-worms' fishing lines: a silk roof and, under it, thirty beaded threads that hang straight down, no two alike."""
    f = Figure()
    n = 30
    seats = []
    for k in range(n):
        r = math.sqrt(8.2 ** 2 + (27.0 ** 2 - 8.2 ** 2) * (k + 0.5) / n)
        seats.append(polar(r, k * W.GOLDEN))
    for r, m, wide in ((9.0, 12, 2.0), (14.2, 18, 1.7), (19.4, 24, 1.5), (24.6, 28, 1.2)):         # the silk: broken rings
        for k in range(m):
            a = (k + 0.5 * (r > 12)) * TAU / m
            f.plate(polar(r, a, -5.2 + 0.0045 * r * r + 0.5 * math.sin(3 * a + r)), UP, W.unit(polar(1, a + math.pi / 2) + polar(0.45 * (-1) ** k, a)), (wide, 0.6, TAU * r / m * 0.82), "silk", r < 10 and k % 2 == 0)
    for k, o in enumerate(seats):
        q = (k + 0.5) / n
        L = (92 - 44 * q) * (0.52 + 0.48 * abs(math.sin(2.4 * k + 0.7)))
        m = max(3, int(round(L / 6.0)))
        top = o - UP * 1.2
        for j in range(m):
            y = 6.0 * j
            grow = 0.75 + 0.55 * (j / m)
            f.plate(top + UP * (y + 1.7), o, UP, (0.5, 0.5, 3.1), "thread")
            f.plate(top + UP * (y + 4.7), o, UP, (1.35 * grow, 1.35 * grow, 2.3), "bead")
    return f.finish(9.5, heart=ROOM)


def cave_flower():
    """A gypsum flower: thick fibrous petals pushed out of the rock from the root, that fan, split and curl over like horns."""
    f = Figure()
    tiers = ((7, 8.0, 6.6, 58.0, 9.4, 0.50, -7.0), (5, 7.6, 5.6, 46.0, 7.6, 0.02, -5.5), (3, 7.2, 4.4, 34.0, 5.6, -0.28, -4.0))
    for tier, (n, r0, turn, long, wide, lift, y0) in enumerate(tiers):
        for k in range(n):
            a = (k + 0.45 * tier) * TAU / n + 0.2 * tier
            o, side = polar(1, a), polar(1, a + math.pi / 2)
            key = k + 8 * tier
            twist = 0.26 * math.sin(1.7 * key + 0.5)
            fibres = 4 if tier == 0 else 3
            for i in range(fibres):                        # fibres run together, then each curls by itself
                s = i - (fibres - 1) / 2
                w = wide / fibres
                L = long * (1.0 + 0.10 * math.sin(2.7 * key) + 0.14 * math.sin(2.3 * i + key))
                own = turn * (1.0 + 0.10 * math.sin(3.7 * i + key))

                def heading(t, o=o, side=side, twist=twist, own=own, lift=lift, s=s):
                    th = lift + own * (0.16 * t + 0.84 * t ** 2.3)
                    return o * math.sin(th) + UP * math.cos(th) + side * (twist * t + 0.17 * s * (0.45 + 1.2 * t * t))
                m = 14 - 2 * tier
                path = walk(o * r0 + side * s * w * 0.80 + UP * y0, heading, m, lambda t, L=L, m=m: L / m * (1.32 - 0.64 * t))
                strap(f, path, side, lambda t, w=w: w * (0.78 + 0.62 * math.sin(math.pi * min(1, 0.1 + 0.8 * t)) - 0.42 * t ** 3), thick=0.8, part="petal", root=True, fill=0.92)
    for k in range(9):                                     # needles at the root
        o = polar(1, k * W.GOLDEN + 0.4)
        go = W.unit(o + UP * (0.05 + 0.10 * (k % 3)))
        f.plate(o * 13.0 - UP * 7.4 + go * 2.0, UP, go, (0.8, 0.8, 7.0 + 2 * (k % 3)), "needle")
    return f.finish(10.0, heart=ROOM)


# species -> (drawing, one line: the feature that names it, what a player reads)
SPECIES = {
    "Marram": (marram, "a tuft of long thin blades all laid over one way by the wind, with upright flower spikes",
        "Dune grass: a tuft of long thin blades the wind has laid over one way, with upright flower spikes above them. Each element is its own plant."),
    "Welwitschia": (welwitschia, "a low woody bowl whose two leaves are torn into ribbons that wave and curl on the sand",
        "The two-leaved ancient of the desert: a low woody bowl of cones whose leaves are torn into ribbons that wave and curl on the sand. Each element is its own plant."),
    "TubeWorm": (tube_worms, "a clump of ringed tubes leaning out from one foot, a feathered plume open at each mouth",
        "Giant tube worms from a sea-floor vent: a clump of ringed tubes leaning out from one foot, a feathered plume open at each mouth. Each element is its own plant."),
    "LeafSpray": (leaf_spray, "the end of a bough: three twigs parting round the light, six broad veined leaves laid open",
        "The end of a bough: three twigs parting round the light, six broad veined leaves laid open. Each element is its own plant."),
    "Wisteria": (wisteria, "long tapering chains of blossom hanging from one knot of vine",
        "Hanging blossom: long tapering chains of florets that fall from one knot of vine. Each element is its own plant."),
    "Willow": (willow, "a curtain of falling whips with narrow leaves in pairs",
        "A willow's curtain: whips that spring out from the light, fall together and trail narrow leaves in pairs. Each element is its own plant."),
    "Ivy": (ivy, "wandering, forking runners laid flat on what they climb, with broad veined leaves lifted off it",
        "A climber that lies flat on what it grows on: wandering, forking runners with broad veined leaves lifted off them. Each element is its own plant."),
    "GlowThreads": (glow_threads, "beaded threads hanging straight down from a silk roof, no two the same length",
        "Glow-worms' fishing lines: beaded threads hanging straight down from a silk roof, no two the same length. Each element is its own plant."),
    "CaveFlower": (cave_flower, "fibrous petals that arch out of the rock and curl over like horns",
        "A gypsum flower: fibrous petals pushed out of the rock that arch over and curl like horns. Each element is its own plant."),
}

HANGS = {"Wisteria", "Willow", "GlowThreads"}

if __name__ == "__main__":
    fungi_figures.HANGS = HANGS
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
