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

def nautilus(w):
    def tube(u, v):
        a = u * TAU * 2.15
        R = 455 * math.exp(0.066 * a)
        r = 30 + 0.20 * (R - 380)
        out = np.array([math.cos(a), 0, math.sin(a)])
        q = v * TAU
        return out * (R + r * math.cos(q)) + np.array([0, 1.25 * r * math.sin(q) + 60 * math.sin(a / 2), 0])
    surface(w, tube, 170, 18, lambda i, j: T[(i // 10) % 3] if i % 10 else N, 3, skip=lambda i, j: j in (4, 5) and i % 10)


def seafans(w):
    def fan(p, d, side, L, wd, depth, dom):
        w.rod([p, p + d * L], wd, wd * 0.7, 26, dom, fill=0.9)
        if depth:
            for m, k in ((-1, 0.86), (1, 0.80), (0, 0.7)):
                a = 0.44 * m
                fan(p + d * L * 1.04, W.unit(d * math.cos(a) + side * math.sin(a)), W.unit(side * math.cos(a) - d * math.sin(a)), L * k, wd * 0.72, depth - 1, dom)
    for i, d in enumerate(W.fibonacci(12)):
        s = W.tangent_pair(d)
        fan(d * 430, d, s[0] * math.cos(i) + s[1] * math.sin(i), 150, 13, 4, T[i % 3])


def whalefall(w):
    n = 46
    for i in range(n):
        a = i / n * TAU * 0.84
        f = math.sin(math.pi * min(1, (i + 4) / n)) ** 0.7
        out = np.array([math.cos(a), 0.25 * math.sin(a * 2), math.sin(a)])
        along = W.unit(np.array([-math.sin(a), 0.5 * math.cos(2 * a), math.cos(a)]))
        up = np.cross(along, W.unit(out))
        c = W.unit(out) * 960
        w.add(c, W.frame(along, W.unit(out)), (54 * f + 12, 46 * f + 10, 58), N)
        w.rod([c + W.unit(out) * 36, c + W.unit(out) * (60 + 90 * f)], 16, 8, 30, N)
        if 6 < i < 34:
            for m in (-1, 1):
                rib = [c - W.unit(out) * (330 * f * (1 - math.cos(t))) * 0.62 + up * m * (40 + 300 * f * math.sin(t)) for t in np.linspace(0.05, 2.5, 22)]
                w.rod(rib, 15, 9, 34, T[(i // 2) % 3], normal=W.unit(out), taper=lambda t: 1.2 - 0.7 * t)


def orbweb(w):
    for i, d in enumerate(OCTA + CUBE[:0]):
        s = Seat(d * 800, W.unit(d + 0.5 * OCTA[(i + 1) % 6]), i)
        for k in range(20):
            a = k * TAU / 20
            w.rod([s.polar(24, a), s.polar(330 + 30 * math.sin(3 * a), a)], 2, 2, 34, N)
        pts = [s.polar(30 + 285 * t, t * TAU * 13, 26 * (t - 1) ** 2) for t in np.linspace(0, 1, 760)]
        w.rod(pts, 4, 2.5, 21, T[i % 3])
        for k in range(26):
            t = w.rng.uniform(0.2, 1)
            w.add(s.polar(30 + 285 * t, t * TAU * 13, 9), W.frame(s.z), (7, 7, 7), N, W.SHIELDED)


def dandelion(w):
    for i, d in enumerate(W.fibonacci(9)):
        c, r = d * (760 + 70 * math.sin(i * 2)), 120 + 40 * math.sin(i * 1.3)
        ball(w, c, 24, 40, N)
        for q in W.fibonacci(110):
            w.rod([c + q * 34, c + q * r], 1.8, 1.8, 40, N, fill=0.95)
            u, v = W.tangent_pair(q)
            for k in range(6):
                o = u * math.cos(k * TAU / 6) + v * math.sin(k * TAU / 6)
                w.rod([c + q * (r + 3) + o * 3, c + q * (r + 22) + o * 21], 1.6, 1.6, 30, T[i % 3])


def radiolaria(w):
    for i, d in enumerate(OCTA):
        c = d * 800
        for r, n, dom in ((215, 260, T[i % 3]), (118, 100, N)):
            P = W.fibonacci(n)
            for a in range(n):
                near = np.argsort(((P - P[a]) ** 2).sum(1))[1:4]
                for b in near:
                    if a < b or a not in np.argsort(((P - P[b]) ** 2).sum(1))[1:4]:
                        w.rod([c + P[a] * r, c + P[b] * r], 6, 5, 60, dom, fill=0.86)
        for q in W.fibonacci(20):
            w.rod([c + q * 70, c + q * 330], 9, 9, 40, N if i % 2 else T[i % 3], taper=lambda t: 1.4 - 1.1 * t)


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


def volvox(w):
    for i, d in enumerate(OCTA):
        c = d * 790
        ball(w, c, 235, 420, T[i % 3], 15)
        for q in W.fibonacci(7):
            ball(w, c + q * 128, 54, 60, T[(i + 1) % 3])
            ball(w, c + q * 128, 22, 14, N)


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


def lotus(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 640, d, i * 0.4)
        for ring, (n, L, tilt) in enumerate(((6, 150, 0.45), (9, 215, 0.85), (12, 270, 1.2))):
            for k in range(n):
                a = (k + ring * 0.5) * TAU / n
                o, side = s.polar(1, a) - s.o, np.cross(s.z, s.polar(1, a) - s.o)
                def petal(u, v, o=o, side=side, L=L, tilt=tilt):
                    t = tilt * (0.35 + 0.65 * v)
                    b = (u - 0.5) * 2
                    wide = L * 0.33 * math.sin(math.pi * (0.08 + 0.92 * v) ** 0.8)
                    return s.o + o * (28 + L * v * math.sin(t)) + s.z * (L * v * math.cos(t) + 18 * b * b) + side * b * wide
                surface(w, petal, 4, 8, T[i % 3] if ring else N, 2)
        ball(w, s.o + s.z * 50, 30, 30, N)


def cones(w):
    for i, d in enumerate(W.fibonacci(9)):
        s = Seat(d * 800, W.unit(np.cross(d, W.fibonacci(9)[(i + 3) % 9])), i)
        for k in range(210):
            t = (k + 1) / 211
            r = 118 * math.sin(math.pi * t ** 0.8) + 12
            a = k * W.GOLDEN
            o = s.polar(1, a) - s.o
            w.plate(s.polar(r, a, (t - 0.5) * 420), W.unit(o + s.z * 0.8), W.unit(o - s.z * 0.55), (34 * (0.5 + r / 160), 5, 44 * (0.4 + r / 160)), T[i % 3] if k % 8 else N)


def moths(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 800, d, i * 0.9)
        for m in (-1, 1):
            for up, L, a0, a1 in ((1, 330, 0.10, 1.05), (-1, 235, 0.15, 1.2)):
                def wing(u, v, m=m, up=up, L=L, a0=a0, a1=a1):
                    a = a0 + (a1 - a0) * u
                    r = (24 + (L - 24) * v) * (1 - 0.20 * math.cos(u * TAU * 2) * v)
                    return s.p(m * r * math.cos(a), up * r * math.sin(a), 0.30 * r + 12 * math.sin(v * 6))
                def eye(a, b, up=up):
                    q = math.hypot((a - 4.5) / 1.7, (b - (9 if up > 0 else 7)) / 1.7)
                    return N if q < 1 else T[(i + 1) % 3] if q < 1.9 else T[i % 3]
                surface(w, wing, 10, 13 if up > 0 else 10, eye, 2)
            w.rod([s.p(m * (8 + 60 * t), 100 + 120 * t - 40 * t * t, 60 * t) for t in np.linspace(0, 1, 12)], 7, 3, 12, N)
        w.rod([s.p(0, -110, 0), s.p(0, 100, 0)], 26, 26, 24, N)


def plumes(w):
    for i, d in enumerate(W.fibonacci(10)):
        s = Seat(d * 440, d, i * 2.4)
        spine = [s.p(260 * math.sin(t * 2.2) * t, 60 * math.sin(3 * t + i), 640 * t * (1 - 0.18 * t)) for t in np.linspace(0, 1, 60)]
        w.rod(spine, 9, 9, 24, N, taper=lambda t: 1.3 - t)
        for k in range(4, 58):
            along = W.unit(spine[k + 1] - spine[k - 1])
            side = W.unit(np.cross(along, s.y))
            L = 105 * math.sin(math.pi * (k / 60) ** 0.7) + 12
            for m in (-1, 1):
                b = [spine[k] + (side * m * q + along * 0.62 * q * (0.6 + q / 160)) for q in np.linspace(9, L, 6)]
                w.rod(b, 6.5, 1.6, 26, T[i % 3] if (k // 5) % 4 else T[(i + 1) % 3], normal=s.y)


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


def urchins(w):
    for i, d in enumerate(W.fibonacci(11)):
        c, r = d * (800 + 60 * math.sin(i * 2.1)), 78 + 34 * math.sin(i * 1.7)
        ball(w, c, r, 120, T[i % 3])
        for k, q in enumerate(W.fibonacci(84)):
            L = r * (1.3 + 0.8 * (k % 3))
            w.rod([c + q * (r + 6), c + q * (r + L)], 4.5, 4.5, 34, T[i % 3] if k % 3 else N, W.DANGER if k % 3 == 2 else W.PLAIN, taper=lambda t: 1.5 - 1.1 * t)


def fiddleheads(w):
    for i, d in enumerate(W.fibonacci(12)):
        s = Seat(d * 430, d, i * 1.9)
        pts, h, p = [], math.pi / 2, np.array([0.0, 0.0])
        for k in range(120):
            pts.append(p.copy())
            h -= 0.012 + 0.0000105 * k ** 2.35
            p = p + np.array([math.cos(h), math.sin(h)]) * (8.6 - k * 0.045)
        P = [s.p(x, 0, z) for x, z in pts]
        w.rod(P, 20, 14, 13, T[i % 3], normal=s.y, taper=lambda t: 1.35 - t)
        for k in range(24, 116, 3):
            a = W.unit(P[k + 1] - P[k])
            for m in (-1, 1):
                w.rod([P[k] + s.y * m * 14, P[k] + s.y * m * (74 - k * 0.45) + a * 24], 9, 2, 20, N if k % 9 == 0 else T[i % 3], normal=np.cross(a, s.y))


def snowflakes(w):
    for i, d in enumerate(W.fibonacci(13)):
        s, R = Seat(d * 800, W.unit(d + 0.6 * w.rng.normal(size=3)), i), 170 + 70 * math.sin(i * 2.7)
        for k in range(6):
            a = k * TAU / 6
            w.rod([s.polar(16, a), s.polar(R, a)], 11, 6, 18, T[i % 3], normal=s.z)
            for q in (0.36, 0.56, 0.76):
                for m in (-1, 1):
                    e, b = s.polar(R * q, a), a + m * TAU / 6
                    o = s.polar(1, b) - s.o
                    w.rod([e + o * 12, e + o * R * (0.95 - q) * 0.95], 8, 5, 15, N if q == 0.56 else T[i % 3], normal=s.z)
        w.ring(s.o, s.z, R * 0.24, 9, 6, 6, N)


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


def kraken(w):
    head = np.array([0, 780.0, 0])
    s = Seat(head, (0, 1, 0))
    surface(w, lambda u, v: s.polar(190 * math.sin(math.pi * (0.12 + 0.8 * v)) ** 0.7, u * TAU, 300 * v - 60), 26, 14, lambda a, b: N if b % 5 == 4 else T[b % 3], 4)
    for k in range(8):
        a = k * TAU / 8
        pts = []
        for t in np.linspace(0, 1, 110):
            lat = math.pi / 2 - 0.22 - t * 2.35
            lon = a + 0.9 * math.sin(t * 5 + k) * t + 1.4 * t
            r = 700 + 170 * math.sin(t * 7 + k * 1.7) * t
            pts.append(r * np.array([math.cos(lat) * math.cos(lon), math.sin(lat), math.cos(lat) * math.sin(lon)]))
        w.rod(pts, 58, 30, 25, T[k % 3], normal=lambda p: p, taper=lambda t: 1.15 - 0.95 * t)
        for j in range(4, 100, 3):
            n = W.unit(pts[j])
            side = W.unit(np.cross(pts[j + 1] - pts[j], n))
            for m in (-1, 1):
                w.ring(pts[j] - n * 30 + side * m * 17 * (1.1 - j / 110), n, 11 * (1.15 - j / 110), 5, 5, 6, N)


def anemones(w):
    for i, d in enumerate(W.fibonacci(9)):
        s = Seat(d * 470, d, i)
        w.rod([s.p(0, 0, -30), s.p(0, 0, 130)], 90, 90, 22, T[i % 3], normal=s.x)
        for k in range(64):
            r, a = 82 * math.sqrt((k + 0.5) / 64), k * W.GOLDEN
            o = s.polar(1, a) - s.o
            L = 190 + 120 * (r / 82)
            pts = [s.polar(r, a, 140) + s.z * L * t * (1 - 0.35 * t * r / 82) + o * (r * 2.1 * t * t) + s.x * 26 * math.sin(t * 5 + i + k * 0.1) * t for t in np.linspace(0, 1, 12)]
            w.rod(pts, 8, 8, 24, lambda j, n, i=i: N if j == n - 1 else T[i % 3], taper=lambda t: 1.1 - 0.4 * t if t < 0.92 else 1.8)


def siphonophore(w):
    n = 150
    path = lambda t: (620 + 380 * t) * np.array([math.cos(t * TAU * 2.6) * math.cos(1.1 * math.sin(t * 9)), math.sin(1.1 * math.sin(t * 9)), math.sin(t * TAU * 2.6) * math.cos(1.1 * math.sin(t * 9))])
    w.rod([path(t) for t in np.linspace(0, 1, 700)], 10, 10, 20, N)
    for k in range(n):
        t = (k + 0.5) / n
        c, z = path(t), W.unit(path(t + 0.002) - path(t - 0.002))
        u, v = W.tangent_pair(z)
        for m in range(3):
            a = m * TAU / 3 + k * 0.7
            o = u * math.cos(a) + v * math.sin(a)
            if k % 5 < 3:
                q = Seat(c + o * 24, W.unit(o + z * 0.6))
                surface(w, lambda a, b, q=q: q.polar(6 + 22 * math.sin(1.5 * b + 0.1), a * TAU, 40 * b), 6, 2, T[(k // 5) % 3], 2)
            else:
                w.rod([c + o * 12 + W.unit(o - z * 0.3) * L + z * 10 * math.sin(L / 14) for L in np.linspace(0, 105, 14)], 3, 3, 13, T[(k // 5) % 3])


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


def peacock(w):
    for i, d in enumerate(OCTA[:3] + [-(OCTA[0] + OCTA[1] + OCTA[2])]):
        s = Seat(W.unit(d) * 470, W.unit(d), i * 1.1)
        for k in range(17):
            a = (k / 16 - 0.5) * 2.5
            dirv = s.z * math.cos(a) + s.x * math.sin(a)
            for ring, L in enumerate((610, 440, 280)):
                if ring and k % 2 == ring % 2:
                    continue
                L = L * (0.72 + 0.28 * math.cos(a))
                tip = s.o + dirv * L + s.y * (70 - 40 * ring)
                w.rod([s.o + dirv * 60, tip - dirv * 34], 4, 4, 30, T[(i + ring) % 3])
                side = W.unit(np.cross(dirv, s.y))
                for r, n, dom in ((30, 12, T[(i + ring) % 3]), (17, 8, N), (6, 4, T[(i + ring + 1) % 3])):
                    for q in range(n):
                        b = q * TAU / n
                        w.plate(tip + side * r * 0.75 * math.cos(b) + dirv * r * math.sin(b), s.y, dirv, (11, 2, 11), dom)


# key: (name, what a pilot does there, plants the game has, creatures the game has, what is missing)
LINEUP = {
    "nautilus": ("Nautilus", "Fly the chambers of a shell wound twice round the core", "Coral Bloom, Lantern, Reed", "Ammon, Copepod, Flashburst school", "nothing"),
    "seafans": ("Sea Fans", "Slalom between twelve branching fans", "Coral, Coral Bloom, Tendril", "Glasscud, Brittlestar, Ray", "Spanish dancer nudibranch (in the works)"),
    "whalefall": ("Whale Fall", "Thread the ribs of a giant that feeds a whole cell", "BeardLichen, PixieCup, Physarum", "Worm Colony, Brittlestar, Shark", "bone worm garden, hagfish"),
    "orbweb": ("Orb Webs", "Ride a spiral thread and take the dew", "Veil Lantern, Haircap", "Weaver, Dragonfly, Wisp", "moth that the webs catch"),
    "dandelion": ("Thistledown", "Burst through seed heads as big as a vessel's turn", "Spire, Rosette, Saxifrage", "Swift, Bee, Kite Tail flock", "drifting seed creature"),
    "radiolaria": ("Radiolaria", "Slip through a glass lattice to the shell inside it", "Spire, Star Moss, Lantern", "Spore, Glasscud, Copepod", "nothing"),
    "diatoms": ("Diatoms", "Skim glass boxes, stars and boats", "Quasicrystal, Star Moss", "Copepod, Salp, Wisp", "gliding diatom chain"),
    "volvox": ("Volvox", "Dive into a living globe with its young inside", "Lantern, Pixie Cup", "Spore, Tadpole, Volvox colony", "nothing"),
    "gillhall": ("Gill Hall", "Race the gills on the underside of great caps", "Reindeer Lichen, Pixie Cup", "Beetle, Rootvole, Wisp", "glowing fungi (14 designed, none in the game)"),
    "lotus": ("Lotus", "Drop into an opening flower and out between its petals", "Reed, Frond, Rosette", "Dragonfly, Heron, Tadpole", "nothing"),
    "cones": ("Cones", "Follow the two spirals of scales the opposite ways", "Pine, Star Moss, Haircap", "Beetle, Swift, Rootvole", "crossbill bird"),
    "moths": ("Moth Court", "Skim the wings and cross the eyespots", "Veil Lantern, Frond", "Wisp, Weaver, Heron", "moth, caterpillar"),
    "plumes": ("Plumes", "Surf the vane of a feather from quill to tip", "Haircap, Tendril", "Tern, Swift, Heron, Kite Tail flock", "nothing"),
    "curtains": ("Curtains", "Ride the folds of six hanging lights", "Reed, Beard Lichen, Tendril", "Ray, Salp, Hourglass Swarm", "nothing"),
    "urchins": ("Urchins", "The dangerous one, all needles and narrow gaps", "Cacti, Coral", "Brittlestar, Clawfish, Shark", "urchin that walks, sea otter hunter"),
    "fiddleheads": ("Fiddleheads", "Wind into an uncurling fern and back out", "Frond, Rock Tripe, Moss Campion", "Beetle, Dragonfly, Rootvole", "nothing"),
    "snowflakes": ("Snowfall", "Pick a line through thirteen six-armed crystals", "Glacier Mouse, Map Lichen, Rock Jasmine", "Tern, Glasscud, Whale", "ice fish"),
    "helix": ("Double Helix", "Take either strand; the rungs let you change over", "Tendril, Nerve", "Tadpole, Spore, Plume", "nothing"),
    "kraken": ("Kraken", "Eight arms hold the core; run the suckers", "Giant Kelp, Coral", "Clawfish, Nettle, QuadFish", "octopus (built in the lab, not in the game)"),
    "anemones": ("Anemones", "Push into the soft crowns to hide", "Coral Bloom, Tendril", "QuadFish, Brittlestar, Salp", "clownfish that lives in one crown"),
    "siphonophore": ("Siphonophore", "Chase one endless animal along its whole length", "Beard Lichen, Veil Lantern", "Lantern, Nettle, Glasscud", "nothing"),
    "sponge": ("Glass Sponge", "Down through a woven basket and out of its side", "Lantern, Reed", "Copepod, Salp, Glasscud", "pair of shrimp that never leave the basket"),
    "frogspawn": ("Frogspawn", "Weave through clutches of eggs, each with something in it", "Reed, Watershed", "Tadpole, Heron, Dragonfly", "frog"),
    "peacock": ("Peacock", "Cross four fans of eyes, ring by ring", "Rosette, Frond", "Tern, Heron, Spindle Swifts flock", "bird of paradise"),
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
