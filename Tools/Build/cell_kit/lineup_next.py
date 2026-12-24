#!/usr/bin/env python3
"""The SECOND LINEUP: more cells not built yet, drawn the same rough way as lineup.py so they can be judged by eye.

    python3 Tools/Build/cell_kit/lineup_next.py [key ...]      # a whole and a near picture each, in $CELL_LOOK_DIR

Every row states its ORIGIN first (what would leave this behind, by the /cell-maker section 3 table), then what a pilot
does there, the plants and creatures the game has for it, and what is missing. Nothing here has been picked by anyone
yet. To build one, move its sketch into cells/<key>.py and take it through /cell-maker: the sketches are neither flush
nor balanced to the ship bar.
"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world as W  # noqa: E402
from lineup import B, J, N, OCTA, T, TAU, Seat, ball, surface  # noqa: E402



# ── shapes the first lineup did not need ─────────────────────────────────────────────────────


def smooth(points, n):
    """n rows along a Catmull-Rom curve through `points` (rows of any width: a radius may ride along as a column)."""
    p = np.asarray(points, float)
    p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]])
    t = np.linspace(0, len(p) - 3 - 1e-9, n)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return 0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)


def loft(w, path, radius, dom, step=22, pane=22, thick=3, ref=None, squash=1.0, skip=None, count=None, fill=0.86, twist=0.0):
    """Rings of panes along a path. `radius` is a list the length of the path. dom and skip take (ring, k, rings, count)."""
    p = np.asarray(path, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    m = max(2, int(round(d[-1] / step)))
    at = np.linspace(0, d[-1], m + 1)
    q = np.column_stack([np.interp(at, d, p[:, i]) for i in range(3)])
    r = np.interp((at[1:] + at[:-1]) / 2, d, np.asarray(radius, float))
    ref = np.array([0.13, 0.9, 0.41]) if ref is None else W.unit(ref)
    for i in range(m):
        z = W.unit(q[i + 1] - q[i])
        x = W.unit(np.cross(z, ref))
        y = np.cross(z, x)
        n = count or max(5, int(round(TAU * r[i] / pane)))
        for k in range(n):
            if skip and skip(i, k, m, n):
                continue
            a = (k + 0.5 + twist * i) * TAU / n
            o = x * math.cos(a) * squash + y * math.sin(a)
            slope = (r[min(m - 1, i + 1)] - r[max(0, i - 1)]) / (2 * step)
            w.plate((q[i] + q[i + 1]) / 2 + o * r[i], W.unit(o - z * slope), W.unit(z + o * slope),
                    (2 * r[i] * math.sin(math.pi / n) * fill, thick, step * fill),
                    dom(i, k, m, n) if callable(dom) else dom)


def frames(path):
    """Unit tangents of a polyline."""
    p = np.asarray(path, float)
    return W.unit(np.gradient(p, axis=0))


# ── bodies: fallen or living ─────────────────────────────────────────────────────────────────


def seahorses(w):
    side = [(.40, .665, .026), (.33, .705, .020), (.255, .75, .024), (.175, .80, .058), (.09, .845, .076), (.0, .83, .060), (-.055, .74, .056),
            (-.035, .62, .098), (.01, .50, .132), (.035, .39, .138), (.02, .28, .104), (-.025, .18, .066), (-.06, .08, .050),
            (-.055, -.03, .040), (.0, -.11, .033), (.085, -.12, .027), (.135, -.055, .021), (.11, .015, .016), (.05, .015, .012), (.035, -.03, .009)]
    for i, d in enumerate(OCTA):
        s = Seat(d * 790, d, (0.35, 2.2, 1.1, 2.8, 0.2, 1.9)[i])
        H, dom = 760, T[i % 3]
        c = smooth(side, 160)
        P = np.array([s.p((x - .06) * H, (y - .40) * H, 0) for x, y, _ in c])
        loft(w, P, c[:, 2] * H * (.88 + .16 * (np.arange(160) % 9 < 2)), lambda a, k, m, n, q=dom, z=T[(i + 1) % 3]: N if a % 4 == 0 else (z if a % 4 == 2 and k % 3 == 0 else q),
             step=15, pane=20, ref=s.z, squash=1.16, thick=4)
        for k in range(13):                                 # the back fin, a fan
            y = .60 - k * .022
            b = s.p((-.135 + .02 * math.sin(k / 4)) * H, (y - .40) * H)
            w.rod([b, s.p((-.30 + .05 * abs(k - 6) / 6) * H, (y - .40 + .05 * (6 - k) / 6) * H)], 5, 3, 24, T[(i + 1) % 3], normal=s.z)
        for k in range(5):                                  # the crown
            a = 1.15 + k * .28
            b = np.array([.02, .925])
            w.rod([s.p((b[0] + .02 * math.cos(a) - .06) * H, (b[1] + .02 * math.sin(a) - .40) * H), s.p((b[0] + .085 * math.cos(a) - .06) * H, (b[1] + .085 * math.sin(a) - .40) * H)], 9, 6, 16, N, normal=s.z)
        for m in (-1, 1):                                   # the eyes
            ball(w, s.p(.06 * H, .435 * H, m * .072 * H), 17, 18, N)


def turtles(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 760, d, (0.5, 0.2, 2.3, 1.2, 0, 0.9)[i])
        dom, two = T[i % 3], T[(i + 1) % 3]
        A, L, H = 185, 235, 105
        cen = [(0, y) for y in (-.72, -.36, 0, .36, .72)] + [(m * .5, y) for m in (-1, 1) for y in (-.55, -.18, .18, .55)] + \
              [(.93 * math.cos(a), .93 * math.sin(a)) for a in np.arange(16) * TAU / 16]
        cen = np.array(cen)
        for q in W.fibonacci(1100):                          # the shell, tiled in shields
            if q[1] < 0.02:
                continue
            x, y, z = q[0], q[2], q[1]
            e = np.sort(np.hypot(cen[:, 0] - x, cen[:, 1] - y))
            seam = e[1] - e[0] < 0.055
            n = W.unit(s.x * x / A + s.y * y / L + s.z * z / H)
            w.plate(s.p(x * A, y * L, z * H - (4 if seam else 0)), n, W.unit(np.cross(n, s.x)), (14.2, 5, 14.2), N if seam else dom)
        for q in W.fibonacci(300):                          # the pale under-shell
            if q[1] < -0.25:
                w.plate(s.p(q[0] * A * .93, q[2] * L * .93, q[1] * 38), W.unit(s.z * q[1] * 4 + s.x * q[0] + s.y * q[2]), s.y, (24, 3, 24), N)
        for m in (-1, 1):                                   # flippers: long in front, short behind
            for y0, X, Y, wide, up in ((.62, 330, 60, 78, 60), (-.72, 130, -150, 60, 10)):
                def flip(u, v, m=m, y0=y0, X=X, Y=Y, wide=wide, up=up):
                    c = s.p(m * (120 + X * v ** .9), y0 * L + Y * math.sin(v * 2.4) - 150 * v * v * (y0 > 0), up * math.sin(v * 2.6))
                    return c + s.y * (u - .5) * wide * 2 * (1 - .82 * v ** 1.6)
                surface(w, flip, 5, 12 if y0 > 0 else 7, lambda a, b, dom=dom, two=two: two if (a + b) % 3 else dom, 4)
        c = [s.p(0, L * .92 + t * 150, 8 + 34 * math.sin(t * 2.2)) for t in np.linspace(0, 1, 20)]
        loft(w, c, 26 + 34 * np.sin(np.linspace(.2, 2.9, 20)) ** 1.0, lambda a, k, m, n, q=two: N if a in (4,) and k in (1, 2, n - 2, n - 3) else q, step=17, pane=19, ref=s.z)
        for k in range(9):                                 # the garden it carries
            a, r = k * W.GOLDEN, math.sqrt((k + .5) / 9) * .70
            x, y = r * math.cos(a), r * math.sin(a)
            base = s.p(x * A, y * L, H * math.sqrt(1 - r * r) + 8)
            up = W.unit(s.z + .35 * (s.x * x + s.y * y))
            h = 60 + 75 * ((k * 5) % 7) / 7
            w.rod([base, base + up * h], 8, 8, 18, N)
            for lay, (rr, dz) in enumerate(((44, 0), (31, 20), (17, 38))):      # a crown of flat leaf pads, no balloon
                rr *= .8 + .25 * (k % 3)
                m2 = max(4, int(rr * .32))
                for j in range(m2):
                    b = (j + .5 * lay) * TAU / m2
                    x2, y2 = W.tangent_pair(up)
                    o = x2 * math.cos(b) + y2 * math.sin(b)
                    w.plate(base + up * (h + dz) + o * rr * .62, W.unit(up + o * .45), o, (15, 4, rr * .72), T[(i + 2) % 3])


def jaw_line(t):
    a = t * TAU * .97 + 2.2
    return (650 + 190 * t) * W.unit(np.array([math.cos(a), .45 * math.sin(t * TAU * 1.9) + .10, math.sin(a)]))


def jaws(w):
    n, path = 13, jaw_line
    for i in range(n):
        t = (i + .3) / n
        s = Seat(path(t), path(t + .004) - path(t - .004))
        R, dom = 88 + 160 * t ** 1.1, T[i % 3]
        up = W.unit(s.o - s.z * np.dot(s.o, s.z))
        sx = np.cross(s.z, up)
        at = lambda a, r, z=0: s.o + sx * (1.0 * r * math.cos(a)) + up * (r * math.sin(a) * (1.05 if math.sin(a) > 0 else .92)) + s.z * (z - .30 * R * (1 - abs(math.cos(a))) * -1)
        for top in (0, 1):
            arc = np.linspace(.10, math.pi - .10, 60) + math.pi * top
            for r, hh, q in ((R * 1.12, R * .20, dom), (R * 1.32, R * .13, N)):
                w.rod([at(a, r) for a in arc], hh, R * .12, max(14, R * .16), q, normal=s.z)
            k = 15
            for row, back in ((0, 0), (1, .17)):
                for j in range(k):
                    a = .20 + (math.pi - .40) * (j + .5 * row + .25) / k + math.pi * top
                    L = R * (.40 - .20 * abs(2 * (j + .5) / k - 1)) * (1 - .35 * row)
                    b, tip = at(a, R * .99, back * R), at(a, R * .99 - L, back * R - .05 * R)
                    z = W.unit(tip - b)
                    for f0, f1, wd in ((.0, .30, 1), (.32, .60, .68), (.62, .97, .34)):
                        w.plate(b + z * L * (f0 + f1) / 2, s.z, z, (R * .17 * wd, 4, L * (f1 - f0)), N if row else dom, W.DANGER)


def trilobites(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 800, d, (.5, .9, 2.4, .3, 1.3, 2.0)[i])
        L, dom, two = 335, T[i % 3], T[(i + 1) % 3]
        def wide(v):                                        # a broad shield of a head, a body that narrows, a round tail
            if v < .26:
                return .72 * math.sqrt(max(0, 1 - ((.26 - v) / .27) ** 2))
            if v < .80:
                return .66 - .24 * ((v - .26) / .54) ** 1.5
            return .42 * math.sqrt(max(0, 1 - ((v - .80) / .205) ** 2))
        def f(u, v):
            x = 2 * u - 1
            q = wide(v) / .72
            h = L * q * (.20 * max(0, 1 - (x / .34) ** 2) ** .6 + .26 * (1 - x * x))
            y = (.5 - v) * 2 * L
            return s.p(x * wide(v) * L, y - 34 * abs(x) ** 2 * (v > .26), h - y * y / 1300)
        head, tail, nv = 11, 34, 42
        def paint(a, b):
            lobe = 6 <= a <= 9
            if b < head:
                return N if b == head - 1 or (lobe and b % 3 == 0) else (two if lobe else dom)
            if b >= tail:
                return N if lobe else two
            return (N if b % 2 else two) if lobe else dom
        surface(w, f, 16, nv, paint, 5, .86, skip=lambda a, b: head <= b < tail and b % 2 == 0 and not 6 <= a <= 9)
        for b in range(head, tail, 2):                      # every rib ends in a point
            for m in (0, 1):
                v = (b + 1.5) / nv
                p, q = f(m, v), f(.5 + (m - .5) * .8, v)
                z = W.unit(W.unit(p - q) - s.y * .8)
                w.rod([p + z * 5, p + z * 48], 11, 5, 22, N if b % 4 == 1 else dom, normal=s.z, taper=lambda t: 1.3 - .8 * t)
        for m in (-1, 1):
            e = f(.5 + m * .30, .15)
            for z in range(5):
                w.ring(e + s.z * (6 + z * 9), s.z, 31 - z * 4, 8, 5, 12, N)
            c = [f(.5 + m * .5, .25) + s.x * m * (4 + 34 * q) - s.y * (330 * q) - s.z * 40 * q for q in np.linspace(0, 1, 12)]
            w.rod(c, 20, 8, 28, two, W.DANGER, normal=s.z, taper=lambda t: 1.3 - t)
            c = [s.p(m * (40 + 190 * q ** 1.4), L + 6 + 190 * q, -80 - 70 * q * q) for q in np.linspace(0, 1, 16)]
            w.rod(c, 8, 6, 20, dom, taper=lambda t: 1.3 - .8 * t)


def back_line(t):
    a = t * TAU * 1.86
    return (690 + 190 * t + 40 * math.sin(a * 3)) * W.unit(np.array([math.cos(a), .95 * math.sin(a * .5 + .4) * math.cos(a * 1.07), math.sin(a)]))


def centipede(w):
    n = 118
    P = W.resample([back_line(t) for t in np.linspace(0, 1, 900)], 1)
    P = P[np.linspace(0, len(P) - 1, n + 1).astype(int)]
    Z = frames(P)
    gap = np.linalg.norm(P[1] - P[0])
    for k in range(n):
        c, z, up = (P[k] + P[k + 1]) / 2, Z[k], W.unit(P[k])
        x = W.unit(np.cross(z, up))
        up = np.cross(x, z)
        body = .62 + .38 * math.sin(math.pi * min(1, (k + 6) / 60)) if k < 54 else 1.0 - .42 * max(0, k - 80) / 38
        dom = T[(k // 6) % 3]
        for j in range(-2, 3):                              # the back plate, five panes to an arch
            a = j * .48
            o = x * math.sin(a) + up * math.cos(a)
            w.plate(c + o * 62 * body - up * 18, o, z, (28 * body, 9, gap * .80), N if j == 0 else dom)
        w.plate(c - up * 6, up, z, (50 * body, 8, gap * .72), N)
        if k in (0, n - 1):
            continue
        for m in (-1, 1):                                   # two legs, the wave running down them
            ph = k * .42 + (0 if m > 0 else .5)
            sw, lift = .55 * math.sin(ph), .30 * math.cos(ph)
            hip = c + x * m * 66 * body - up * 10
            knee = hip + (x * m * .95 + up * (.35 + lift) + z * sw * .6) * 88 * body
            foot = knee + (x * m * .62 - up * (.80 - lift) + z * sw) * 124 * body
            q = T[((k // 6) + 1) % 3]
            w.rod([hip, knee], 11 * body, 8, 36, q)
            w.rod([knee, foot], 8 * body, 6, 34, lambda a, b, q=q: q if a < b - 1 else N)
    for end, z0, L in ((0, -1, 300), (n, 1, 210)):          # feelers in front, long legs behind
        c, z, up = P[end], Z[end] * z0, W.unit(P[end])
        x = W.unit(np.cross(z, up))
        for m in (-1, 1):
            w.rod([c + z * L * q + x * m * (18 + 150 * q ** 1.5) + up * 60 * math.sin(q * 3) for q in np.linspace(0, 1, 24)], 9, 7, 22, N, taper=lambda t: 1.4 - t)
    c, z, up = P[0] - Z[0] * 30, -Z[0], W.unit(P[0])
    x = W.unit(np.cross(z, up))
    for m in (-1, 1):                                       # the fangs
        w.rod([c + x * m * (20 + 48 * math.sin(q * 2.7)) + z * 90 * q - up * 14 for q in np.linspace(0, 1, 10)], 14, 9, 17, B, W.DANGER, taper=lambda t: 1.4 - t)


def spiralworms(w):
    for i, d in enumerate(W.fibonacci(9)):
        s = Seat(d * 560, d, i * .8)
        ball(w, s.o - s.z * 30, 70, 70, N, thick=5)
        for m in (-1, 1):
            q = Seat(s.p(m * 62, 0, 36), W.unit(s.z + s.x * m * .30), i)
            w.ring(q.p(0, 0, 14), q.z, 24, 14, 6, 9, N)
            H, dom, two = 400 + 60 * math.sin(i * 2.3 + m), T[i % 3], T[(i + (1 if m > 0 else 2)) % 3]
            w.rod([q.p(0, 0, 10), q.p(0, 0, H)], 13, 13, 24, N, taper=lambda t: 1.2 - .7 * t)
            turns, k, a = 5.5, 0, 0.0
            while a < turns * TAU:
                t = a / (turns * TAU)
                R = 138 * (1 - t) ** .85 + 10
                z = 46 + (H - 46) * t
                o = q.polar(1, a) - q.o
                side = np.cross(q.z, o)
                lean = W.unit(o + q.z * .42)
                nn = W.unit(np.cross(lean, side))
                col = dom if int(a / TAU) % 2 == 0 else two
                w.plate(q.o + q.z * z + lean * R * .40, nn, lean, (9, 3, R * .46), col)
                w.plate(q.o + q.z * z + lean * R * .80, nn, lean, (13, 3, R * .30), col)
                w.plate(q.o + q.z * z + lean * (R * .98 + 7), nn, lean, (9, 4, 9), N)
                a += 17 / max(R, 24)


def clams(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 690, d, (.4, .9, 1.7, .2, .6, 2.6)[i])
        R, dom, two = 330, T[i % 3], T[(i + 1) % 3]
        for m in (-1, 1):
            tilt = .78
            zed = W.unit(s.z * math.cos(tilt) + s.y * m * math.sin(tilt))    # the valve's own up
            out = W.unit(s.y * m * math.cos(tilt) - s.z * math.sin(tilt))    # its bulge
            def valve(u, v, zed=zed, out=out, lift=0.0, m=m):
                a = (2 * u - 1) * 1.38
                fl = math.cos(a * 9.2)
                r = R * (.10 + .90 * v) * (1 - .10 * abs(a)) * (1 + .075 * fl * v)
                b = 120 * math.sin(math.pi * v ** .75) * math.cos(a * .8) + 30 * fl * v
                return s.p(0, 0, -150) + s.x * r * math.sin(a) + zed * r * math.cos(a) + out * (b + lift)
            surface(w, valve, 44, 11, lambda a, b, dom=dom, two=two: N if b % 4 == 3 else dom, 6, .86)
            lip = [valve(u, 1.0, lift=-14) + out * -10 for u in np.linspace(.01, .99, 150)]
            w.rod(lip, 22, 10, 15, lambda k, n, two=two: two if k % 3 else N, normal=zed)
            lip = [valve(u, .90, lift=-30) for u in np.linspace(.03, .97, 130)]
            w.rod(lip, 24, 6, 15, two, normal=out)
        c = s.p(0, 0, 40)
        for k, q in enumerate(W.fibonacci(130)):
            w.plate(c + q * 72, q, W.tangent_pair(q)[0], (16, 6, 16), N)


def wentletraps(w):
    for i, d in enumerate(W.fibonacci(6)):
        s = Seat(d * 790, W.unit(np.cross(d, W.fibonacci(6)[(i + 2) % 6]) + .15 * d), i)
        dom, two, turns, H = T[i % 3], T[(i + 1) % 3], 6.0, 760
        ribs = 92
        def c(t):
            g = (1 - t) ** 1.0
            rho = 118 * g + 6
            return s.polar(rho, t * turns * TAU, H * (1 - (1 - t) ** 1.55) - H / 2 + 20), 102 * g + 7
        for k in range(ribs):
            t = k / ribs
            p, r = c(t)
            z = W.unit(c(t + .002)[0] - c(t - .002)[0])
            n = max(7, int(r / 6.0))
            w.ring(p, z, r, 13 * (.45 + .55 * (1 - t)), 14 * (.5 + .5 * (1 - t)), n, N if k % 2 else dom)
            p2, r2 = c(t + .5 / ribs)
            if k % 2 == 0 and r2 > 14:
                m = max(6, int(r2 / 8))
                x, y = W.tangent_pair(z)
                gap = np.linalg.norm(c(t + 1 / ribs)[0] - p)
                for j in range(m):
                    a = j * TAU / m
                    o = x * math.cos(a) + y * math.sin(a)
                    w.plate(p2 + o * r2 * .93, o, z, (2 * r2 * math.sin(math.pi / m) * .7, 3, gap * .55), two)


def phages(w):
    g = (1 + 5 ** .5) / 2
    V = np.array([W.unit(v) for v in [(0, a, b * g) for a in (-1, 1) for b in (-1, 1)] + [(a, b * g, 0) for a in (-1, 1) for b in (-1, 1)] + [(a * g, 0, b) for a in (-1, 1) for b in (-1, 1)]])
    e = min(np.linalg.norm(V[0] - V[k]) for k in range(1, 12)) * 1.01
    F = [(a, b, c) for a in range(12) for b in range(a) for c in range(b) if max(np.linalg.norm(V[a] - V[b]), np.linalg.norm(V[b] - V[c]), np.linalg.norm(V[a] - V[c])) < e]
    E = [(a, b) for a in range(12) for b in range(a) if np.linalg.norm(V[a] - V[b]) < e]
    for i, d in enumerate(W.fibonacci(7)):
        s = Seat(d * 420, d, i)
        dom, two = T[i % 3], T[(i + 1) % 3]
        # turn the head so that a corner looks out along the axis
        F0 = W.frame(V[0])
        turn = np.column_stack([s.x, s.y, s.z]) @ F0.T
        X = V @ turn.T
        R, c = 168, s.p(0, 0, 505)
        for a, b in E:
            w.rod([c + X[a] * R, c + X[b] * R], 13, 11, 25, N, normal=W.unit(X[a] + X[b]))
        for a, b, k in F:
            m = 5
            for p in range(m):
                for q in range(m - p):
                    for up in ((1, 1), (2, 2)):
                        u, v = (p + up[0] / 3) / m, (q + up[1] / 3) / m
                        if u + v > .97 or (up[0] == 2 and p + q > m - 2):
                            continue
                        n = W.unit(X[a] + X[b] + X[k])
                        w.plate(c + (X[a] * (1 - u - v) + X[b] * u + X[k] * v) * R * .985, n, X[b] - X[a], (17, 4, 17), dom)
        w.ring(s.p(0, 0, 330), s.z, 42, 12, 10, 12, N)
        for k in range(16):                                 # the sheath, a six-started screw
            w.ring(s.p(0, 0, 130 + k * 12), s.z, 34, 9.5, 11, 9, two if k % 2 else dom)
        for r in (20, 42, 62):
            w.ring(s.p(0, 0, 112), s.z, r, 14, 12, 6 if r < 30 else 12, N)
        for k in range(6):
            a = k * TAU / 6
            hip, knee, foot = s.polar(66, a, 112), s.polar(250, a, 262), s.polar(345, a, 62)
            w.rod([hip, knee], 13, 11, 28, two, taper=lambda t: 1.2 - .3 * t)
            w.rod([knee, foot], 10, 9, 28, lambda j, n, two=two: N if j == n - 1 else two, taper=lambda t: 1.1 - .5 * t)
            w.rod([s.polar(58, a + .5, 104), s.polar(70, a + .5, 40)], 9, 9, 20, N, W.DANGER)


def baitball(w):
    ax = W.unit([.25, 1, .18])
    for k, d in enumerate(W.fibonacci(5200)):
        lon, lat = math.atan2(d[2], d[0]), math.asin(np.dot(d, ax))
        s = math.sin(3 * lon + 4.5 * lat)
        if abs(lat) > 1.22 or s < -.62:                     # open at both ends, and parted by three lanes
            continue
        lay = k % 3
        r = (560 + 95 * lay + 70 * s) * (1 + .10 * math.cos(lat * 2))
        z = W.unit(np.cross(ax, d) + (.45 - .22 * lay) * W.unit(ax - d * np.dot(ax, d)) + .06 * math.sin(k * 2.4) * d)
        lane = int(((3 * lon + 4.5 * lat + .9) / TAU) % 3)
        c = d * r
        side = W.unit(np.cross(d, z))
        w.plate(c, side, z, (13, 6, 27), T[lane])
        w.plate(c - z * 21, side, z, (8, 3, 11), N if lay else T[lane])
    for i in range(4):                                      # the hunters, bill first
        a = i * TAU / 4 + .4
        c = 960 * W.unit(np.array([math.cos(a), .45 * math.sin(a * 2 + 1), math.sin(a)]))
        z = W.unit(np.cross(ax, W.unit(c)) - .30 * W.unit(c))
        up = W.unit(W.unit(c) - z * np.dot(W.unit(c), z))
        P = [c + z * q for q in np.linspace(-190, 170, 50)]
        loft(w, P, 6 + 46 * np.sin(np.linspace(.12, 2.95, 50)) ** .8, lambda a, k, m, n: N, step=18, pane=18, ref=up, squash=.6)
        w.rod([c + z * 175, c + z * 320], 8, 8, 24, N, W.DANGER)
        for q in range(16):
            b = c + z * (120 - q * 17) + up * (18 + 30 * math.sin(.3 + q / 6))
            w.rod([b, b + up * (125 * math.sin(math.pi * (q + 2) / 18)) - z * 26], 14, 3, 24, T[i % 3], normal=np.cross(up, z))
        for m in (-1, 1):
            w.rod([c - z * 190, c - z * 265 + up * m * 105], 19, 5, 26, T[i % 3], taper=lambda t: 1.3 - .9 * t)


def skin_line(t):
    a = t * TAU
    return (775 + 150 * math.cos(3 * a)) * W.unit(np.array([math.cos(2 * a), .80 * math.sin(3 * a), math.sin(2 * a)]))


def shedskin(w):
    P = W.resample([skin_line(t) for t in np.linspace(.015, .965, 1500)], 27)
    Z = frames(P)
    m = len(P)
    for i in range(m):
        t = i / m
        r = 98 * min(1, .35 + 5 * t) * (1 - .80 * max(0, t - .55) / .45)
        up = W.unit(P[i])
        x = W.unit(np.cross(Z[i], up))
        up = np.cross(x, Z[i])
        n = max(6, int(round(TAU * r / 33)))
        band = (i // 7) % 3
        for k in range(n):
            a = (k + .5 * (i % 2)) * TAU / n
            o = x * math.sin(a) + up * math.cos(a)
            if math.cos(a) < -.80 and .1 < t < .8 and (i // 11) % 2 == 0:   # torn along the belly
                continue
            tilt = W.unit(o + Z[i] * .30)
            al = W.unit(Z[i] - tilt * np.dot(Z[i], tilt))
            sd = np.cross(tilt, al)
            q = N if math.cos(a) < -.55 else T[(band + (abs(math.sin(a)) < .42)) % 3]
            w.plate(P[i] + o * r, tilt, W.unit(al + sd), (18, 2.5, 18), q)
    c, z = P[0], -Z[0]                                      # the empty mask of the head
    up = W.unit(P[0])
    for m2, q in ((1, .5), (-1, -.4)):
        for a in np.linspace(-1.3, 1.3, 9):
            x = W.unit(np.cross(z, up))
            w.rod([c + (up * m2 * math.cos(a) + x * math.sin(a)) * 40, c + z * 120 + (up * m2 * (math.cos(a) + 1.1) + x * math.sin(a)) * 62, c + z * 215 + up * m2 * 120 + x * math.sin(a) * 28], 17, 4, 24, N if m2 < 0 else J)


# ── built and laid by living hands ───────────────────────────────────────────────────────────


def puffercircles(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 800, d, i * .3)
        dom, two, K = T[i % 3], T[(i + 1) % 3], 30
        bowl = lambda r, h: h - r * r / 1900 * 1.0
        for k in range(K):
            a = k * TAU / K
            for r0, r1, col, H, off, wide in ((222, 372, dom, 58, 0, 28), (128, 216, two, 40, .5, 20)):
                b = a + off * TAU / K
                nr = int((r1 - r0) / 18)
                for j in range(nr):
                    r = r0 + (j + .5) * (r1 - r0) / nr
                    h = H * math.sin(math.pi * (.10 + .80 * (j + .5) / nr))
                    o = s.polar(1, b) - s.o
                    sd = np.cross(s.z, o)
                    for m in (-1, 1):                       # each ridge a little roof
                        nn = W.unit(s.z * .55 + sd * m * .83)
                        w.plate(s.polar(r, b, bowl(r, h * .5)) + sd * m * wide * .30 * r / r1, nn, o, (h * .80 + 8, 3, 15), col)
                    if j == nr // 2:
                        w.plate(s.polar(r, b, bowl(r, h + 14)), s.z, o, (11, 11, 26), N)
        for r in range(18, 122, 13):                        # the raked heart, waves in the sand
            n = max(5, int(r * TAU / 17))
            for k in range(n):
                a = k * TAU / n
                w.plate(s.polar(r + 5 * math.sin(a * 7 + r * .12), a, 9 + 7 * math.sin(a * 5 + r * .16)), s.z, s.polar(1, a + math.pi / 2) - s.o, (7, 5, 14), N if (r // 13) % 2 else dom)
        w.ring(s.p(0, 0, bowl(386, 5)), s.z, 388, 9, 8, 90, N)


def weavernests(w):
    for i, d in enumerate(W.fibonacci(11)):
        s = Seat(d * 1130, -d, i * .9)
        L0, dom, two = 170 + 90 * (i % 3) / 2, T[i % 3], T[(i + 1) % 3]
        w.rod([s.p(8 * math.sin(z / 30), 0, z) for z in np.linspace(0, L0, 16)], 9, 9, 20, N)
        H, R = 300, 122
        g = lambda t: R * (math.sin(math.pi * min(1, t) ** 1.55) ** .85 * (1 - .05) + .06)
        at = lambda t, a, k=1.0: s.polar(g(t) * k, a, L0 + H * t)
        door = lambda t, a: abs((a - 0 + math.pi) % TAU - math.pi) < .42 and .52 < t < .80
        for m, col in ((1, dom), (-1, two)):
            for k in range(15):
                pts = [(t, k * TAU / 15 + m * t * 3.6) for t in np.linspace(.03, .985, 34)]
                run = []
                for t, a in pts + [(None, 0)]:
                    if t is None or door(t, a):
                        if len(run) > 2:
                            w.rod(run, 8.5, 4, 19, col, normal=lambda p: p - s.p(0, 0, L0 + H * .6))
                        run = []
                    else:
                        run.append(at(t, a, 1.0 if m > 0 else .955))
        tube = [s.p(82 + 62 * math.sin(q * 1.9), 0, L0 + H * .66 + 190 * q ** 1.3) for q in np.linspace(0, 1, 24)]
        z = frames(tube)
        for m in (-1, 1):                                   # the way in, a woven sleeve
            for k in range(8):
                pts = []
                for j, q in enumerate(np.linspace(0, 1, 24)):
                    x = W.unit(np.cross(z[j], s.y))
                    a = k * TAU / 8 + m * q * 3.4
                    pts.append(tube[j] + (x * math.cos(a) + s.y * math.sin(a)) * (46 + (0 if m > 0 else -3) + 9 * q * q))
                w.rod(pts, 7, 4, 18, dom if m > 0 else two)
        w.ring(tube[-1] + z[-1] * 6, z[-1], 57, 9, 7, 18, N)


def eggribbons(w):
    for i, d in enumerate(OCTA):
        s = Seat(d * 760, d, i * .7)
        dom, turns = T[i % 3], 3.7
        nu, a, U = 0, .0, []
        while True:                                         # panes of even length along a spiral that widens
            r = 34 + 78 * a / TAU
            if a > turns * TAU:
                break
            U.append(a)
            a += 17 / (r * 1.28)
        def at(a, v):
            r = 34 + 78 * a / TAU
            g = r / 320
            wave = math.sin(a * 6.5 + .5 * math.sin(a * 2.2 + i))
            return s.polar(r + v * v * 46 * (.4 + g) + v * wave * 46 * (.25 + g), a, -30 + 150 * v * (.65 + .45 * g) + v * 12 * math.cos(a * 13))
        for a in U:
            da = 17 / ((34 + 78 * a / TAU) * 1.28) / 2
            for j in range(6):
                v = (j + .5) / 6
                p = at(a, v)
                x, y = at(a + da, v) - at(a - da, v), at(a, v + 1 / 12) - at(a, v - 1 / 12)
                col = N if j == 5 else (T[(i + 1) % 3] if j == 4 else dom)
                w.plate(p, np.cross(x, y), y, (np.linalg.norm(x) * .84, 2.5, np.linalg.norm(y) * .84), col)


def bubblenet(w):
    n = 120
    for arm in range(3):
        for k in range(n // 1):
            t = (k + .5) / n
            a = t * TAU * 1.55 + arm * TAU / 3
            lat = -1.25 + 2.35 * t
            r = 560 + 330 * t + 26 * math.sin(k * 2.4)
            c = r * np.array([math.cos(lat) * math.cos(a), math.sin(lat), math.cos(lat) * math.sin(a)])
            R = 9 + 52 * t ** 1.25 * (.70 + .30 * math.sin(k * 1.9))
            m = int(10 + R * .75)
            ball(w, c, R, m, T[arm], thick=2.5)
            if R > 26:
                g = W.unit(np.array([.4, .8, .45]))
                w.plate(c + g * (R + 3), g, W.tangent_pair(g)[0], (R * .5, 3, R * .28), N)


# ── what a vessel left ───────────────────────────────────────────────────────────────────────


def flight(i, t):
    a = t * TAU
    tilt = i * TAU / 3
    lat = .62 * math.sin(3 * a + tilt) + .22 * math.sin(5 * a)
    r = 800 + 175 * math.sin(4 * a + tilt * 2) + 60 * math.sin(7 * a)
    return r * np.array([math.cos(lat) * math.cos(2 * a + tilt), math.sin(lat), math.cos(lat) * math.sin(2 * a + tilt)])


def contrails(w):
    for i in range(3):
        P = W.resample([flight(i, t) for t in np.linspace(0, 1, 3000)], 24)
        Z = frames(P)
        n = len(P)
        for k in range(n):
            t = k / n
            up = W.unit(P[k])
            x = W.unit(np.cross(Z[k], up))
            up = np.cross(x, Z[k])
            roll = 1.1 * math.sin(t * TAU * 4 + i)
            for c, wdt in ((.17 + .23 * i, .055), (.72 - .1 * i, .05)):     # two barrel rolls a flight
                u = (t - c) / wdt
                if abs(u) < 1:
                    roll += math.pi * 2 * (1 - math.cos(math.pi * (u + 1) / 2))
            o = x * math.cos(roll) + up * math.sin(roll)
            nn = np.cross(Z[k], o)
            fast = .5 + .5 * math.sin(t * TAU * 6 + i)
            gap, wd = 34 + 34 * fast, 30 - 12 * fast
            stolen = (k // 9) % 11 == 3
            for m in (-1, 1):
                w.plate(P[k] + o * m * gap, nn, Z[k], (wd, 5, 20), T[(i + 1) % 3] if stolen else T[i])
            if k % 14 == 0:
                w.plate(P[k], nn, o, (8, 4, gap * 1.1), N)


# ── living growth ────────────────────────────────────────────────────────────────────────────


def slimemould(w):
    n, hubs = 520, 9
    D = W.fibonacci(n) + w.rng.normal(size=(n, 3)) * .035
    D = W.unit(D)
    lon, lat = np.arctan2(D[:, 2], D[:, 0]), np.arcsin(np.clip(D[:, 1], -1, 1))
    X = D * (690 + 150 * np.sin(2 * lon + 1) * np.cos(2 * lat) + 60 * np.sin(5 * lat))[:, None]
    dist = np.linalg.norm(X[:, None] - X[None], axis=2)
    edge = {k: [] for k in range(n)}
    for a in range(n):                                      # relative neighbours: the net with no needless link
        for b in np.argsort(dist[a])[1:9]:
            if a < b or a not in np.argsort(dist[b])[1:9]:
                if not np.any(np.maximum(dist[a], dist[b]) < dist[a, b] * .985):
                    edge[a].append(int(b)), edge[int(b)].append(a)
    H = [int(np.argmin(np.linalg.norm(D - h, axis=1))) for h in W.fibonacci(hubs)]
    best, prev, own = np.full(n, 1e9), np.full(n, -1), np.zeros(n, int)
    todo = set(range(n))
    for k, h in enumerate(H):
        best[h], own[h] = 0, k
    order = []
    while todo:
        a = min(todo, key=lambda q: best[q])
        todo.discard(a)
        order.append(a)
        for b in edge[a]:
            if best[a] + dist[a, b] < best[b]:
                best[b], prev[b], own[b] = best[a] + dist[a, b], a, own[a]
    flow = np.ones(n)
    for a in reversed(order):
        if prev[a] >= 0:
            flow[prev[a]] += flow[a]
    done = set()
    for a in range(n):
        for b in edge[a]:
            if (b, a) in done:
                continue
            done.add((a, b))
            up = W.unit(X[a] + X[b])
            sd = W.unit(np.cross(up, X[b] - X[a]))
            c = [X[a] + (X[b] - X[a]) * q + sd * 13 * math.sin(q * math.pi * 2 + a) for q in np.linspace(0, 1, 9)]
            tree = prev[a] == b or prev[b] == a
            f = max(flow[a] if prev[a] == b else 0, flow[b] if prev[b] == a else 0)
            wd = 7 + 7.0 * f ** .52 if tree else 6
            q = T[own[a] % 3] if own[a] == own[b] else N
            w.rod(c, wd, max(5, wd * .55), 19, q, normal=up)
            if f > 14:
                for m in (-1, 1):
                    w.rod([p + sd * m * (wd * .5 + 6) for p in c], 5, 5, 19, N, normal=up)
    for k, h in enumerate(H):                               # the food each arm of it has reached
        s = Seat(X[h], D[h])
        for r in (18, 38, 58):
            w.ring(s.p(0, 0, 26 - r * .3), s.z, r, 16, 16, int(r / 3), T[(k + 1) % 3])


def braincoral(w):
    waves = [(W.unit(w.rng.normal(size=3)) * 11.5, w.rng.uniform(0, TAU)) for _ in range(30)]
    field = lambda d: sum(math.cos(np.dot(k, d) + p) for k, p in waves)
    g = (1 + 5 ** .5) / 2
    V = [W.unit(v) for v in [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(5):
        mid, G2 = {}, []
        def half(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid:
                V.append(W.unit(V[a] + V[b]))
                mid[k] = len(V) - 1
            return mid[k]
        for a, b, c in F:
            x, y, z = half(a, b), half(b, c), half(c, a)
            G2 += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
        F = G2
    f = [field(v) for v in V]
    at, link = {}, {}
    for t in F:                                             # the line where the field crosses nought is the ridge
        cut = []
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            if (f[a] > 0) != (f[b] > 0):
                k = (min(a, b), max(a, b))
                at[k] = W.unit(V[k[0]] + (V[k[1]] - V[k[0]]) * f[k[0]] / (f[k[0]] - f[k[1]]))
                cut.append(k)
        if len(cut) == 2:
            link.setdefault(cut[0], []).append(cut[1])
            link.setdefault(cut[1], []).append(cut[0])
    seen, laid = set(), {q: 0.0 for q in T}
    for k0 in link:
        if k0 in seen:
            continue
        run, k = [], k0
        while k is not None:
            seen.add(k)
            run.append(at[k])
            k = next((q for q in link[k] if q not in seen), None)
        run.append(run[0])
        p = np.array(run) * 600
        own = min(T, key=lambda q: laid[q])                  # the team with the least ridge so far takes this one
        laid[own] += np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
        rim = T[(T.index(own) + 1) % 3]
        for lay, (r, hgt, col) in enumerate(((500, 46, N), (556, 58, own), (622, 66, own), (676, 34, rim))):
            q = W.resample(p * r / 600, 30)
            for a, b in zip(q[:-1], q[1:]):
                c = (a + b) / 2
                L = np.linalg.norm(b - a)
                if L > 6:
                    w.plate(c, np.cross(b - a, c), b - a, (hgt, 15 - 2 * lay, L * .86), col)


def sunflowers(w):
    for i, d in enumerate(W.fibonacci(7)):
        root = d * 430
        s = Seat(d * 830, W.unit(d + .55 * W.unit(np.cross(d, [.2, 1, .1]))), i)
        dom, two = T[i % 3], T[(i + 1) % 3]
        stem = smooth([root, root + d * 180 - s.z * 26, s.o - s.z * 60, s.o - s.z * 14], 40)
        w.rod(stem, 24, 24, 26, two)
        for k, q in ((12, 1), (20, -1)):
            x = W.unit(np.cross(d, s.x)) * q
            surface(w, lambda u, v, p=stem[k], x=x: p + x * (16 + 135 * v) + d * (60 * math.sin(v * 2.4)) + np.cross(d, x) * (u - .5) * 92 * math.sin(math.pi * (.10 + .88 * v)), 4, 6, two, 3)
        for k in range(330):
            r, a = 8.6 * math.sqrt(k + .6), k * W.GOLDEN
            z = 24 - 16 * math.cos(r / 156 * 5.2)
            col = N if k < 55 else (two if (k // 1) % 13 in (0, 1, 2, 3) else N if k % 13 == 6 else T[(i + 2) % 3])
            w.plate(s.polar(r, a, z), s.z, s.polar(1, a) - s.o, (10.5, 8 + 10 * (r / 156), 11.5), col)
        for lay, (m, L, z0, up) in enumerate(((21, 168, 6, .24), (21, 185, -8, .02))):
            for k in range(m):
                a = (k + .5 * lay) * TAU / m
                o = s.polar(1, a) - s.o
                sd = np.cross(s.z, o)
                def ray(u, v, o=o, sd=sd, L=L, z0=z0, up=up):
                    x = (2 * u - 1) * 25 * math.sin(math.pi * (.14 + .84 * v)) ** .8
                    return s.o + o * (166 + L * v) + s.z * (z0 + L * (up * v - .22 * v * v) + .012 * x * x) + sd * x
                surface(w, ray, 2, 6, dom, 3)


def rose(w):
    s = Seat(np.zeros(3), W.unit([.55, .62, .56]), 0)
    n = 26
    for k in range(n):
        t = k / (n - 1)
        a0 = k * W.GOLDEN
        r = 455 + 520 * t ** .9
        reach = .42 + 1.52 * t ** .85                       # how far the rim has fallen away from the axis
        wide = 1.02 - .28 * t
        base = 2.72
        def petal(u, v, a0=a0, r=r, reach=reach, wide=wide, t=t):
            x = 2 * u - 1
            lip = max(0, v - .74) / .26
            th = base + (reach - base) * v * (1 - .10 * x * x * v)
            a = a0 + x * wide * (.55 + .45 * math.sin(math.pi * min(1, .15 + .80 * v))) * (1 if True else 0) / max(.62, math.sin(max(.3, th)) + .10)
            q = r + 30 * x * x - 0 * v + (30 + 78 * t) * lip * lip
            return s.polar(q * math.sin(th), a, q * math.cos(th))
        size = 44
        nv = int(r * abs(base - reach) / size)
        nu = max(6, int(r * wide * 1.5 / size))
        surface(w, petal, nu, nv, lambda a, b, k=k, nv=nv: N if b == nv - 1 else T[(k // 3) % 3], 5, .87)


def pitchers(w):
    for i, d in enumerate(W.fibonacci(9)):
        s = Seat(d * 505, W.unit(d + .22 * w.rng.normal(size=3)), i * 1.3)
        dom, two, H = T[i % 3], T[(i + 1) % 3], 420 + 50 * math.sin(i * 2)
        prof = smooth([(0, 26), (.10, 62), (.26, 98), (.42, 104), (.58, 84), (.72, 76), (.88, 92), (1, 120)], 60)
        P = np.array([s.p(70 * (1 - t) ** 2.4 - 0, 0, H * t) for t in prof[:, 0]])
        loft(w, P, prof[:, 1], lambda a, k, m, n, dom=dom, two=two: two if (k * 5 + a * 3) % 11 < 2 or a > m - 3 else dom, step=22, pane=23, ref=s.y,
             skip=lambda a, k, m, n: 2 <= a <= 6 and k < n * .24)
        for k in range(46):                                 # the ribbed lip
            a = k * TAU / 46
            c = s.polar(127, a, H + 10 + 26 * math.cos(a))
            o = s.polar(1, a) - s.o
            for q in (-1.0, -.15, .7, 1.5):
                e = o * math.cos(q) * 20 + s.z * math.sin(q) * 20
                w.plate(c + e, W.unit(e), np.cross(W.unit(e), s.polar(1, a + math.pi / 2) - s.o), (12, 5, 15), N if k % 2 else two)
        def lid(u, v):
            a = (u - .5) * 2.0
            r = 235 * v
            return s.p(-120, 0, H + 62) + (s.x * .84 + s.z * .54) * r * math.cos(a) * 1.05 + s.y * r * math.sin(a) * .86 + W.unit(s.z * .84 - s.x * .54) * (30 * math.sin(v * 2.6) - 22 * a * a * v)
        surface(w, lid, 9, 8, lambda a, b, dom=dom: N if a == 4 else dom, 5, skip=lambda a, b: b < 1)
        w.rod([s.p(-112, 0, H - 8), s.p(-140, 0, H + 34), s.p(-92, 0, H + 80)], 44, 14, 24, dom, normal=s.x)
        c = smooth([s.p(70, 0, 0), s.p(120, 0, -40), s.p(200, 20, 0), s.p(225, 40, 110), s.p(170, 60, 190)], 60)
        w.rod(c, 14, 14, 20, two, taper=lambda t: 1.2 - .6 * t)


def flytraps(w):
    for i, d in enumerate(W.fibonacci(8)):
        s = Seat(d * 735, d, i * 1.2)
        dom, two = T[i % 3], T[(i + 1) % 3]
        A, L = 215, 225
        for m in (-1, 1):
            op = .62 + .16 * math.sin(i * 1.7)
            e1 = W.unit(s.z * math.cos(op) + s.y * m * math.sin(op))
            nn = W.unit(s.y * m * math.cos(op) - s.z * math.sin(op))
            def lobe(u, v, e1=e1, nn=nn):
                x = 2 * u - 1
                y = L * v * (1 - .55 * abs(x) ** 2.6) ** .8
                return s.o + s.x * A * x * (1 - .10 * v) + e1 * y + nn * (62 * math.sin(math.pi * (v * .85)) * (1 - x * x * .8))
            surface(w, lobe, 17, 9, lambda a, b, dom=dom, two=two: dom if b >= 7 else (two if (a + b) % 5 else N), 5, .87)
            for k in range(17):                             # the lashes
                u = (k + .5 + (.25 if m > 0 else -.25)) / 17
                p, q = lobe(u, 1.0), lobe(u, .9)
                x = 2 * u - 1
                z = W.unit(e1 * 1.0 + s.x * x * .55 - nn * .25)
                w.rod([p + z * 6, p + z * 72 - nn * 8, p + z * 135 - nn * 42], 12, 6, 32, N, W.DANGER, normal=nn, taper=lambda t: 1.2 - .8 * t)
            for k in range(3):                              # the trigger hairs
                p = lobe(.32 + .18 * k, .42)
                w.rod([p - nn * 8, p - nn * 52], 5, 5, 22, N)
        w.rod([s.p(x, 0, -14) for x in np.linspace(-A * .92, A * .92, 20)], 26, 16, 25, dom)
        stem = smooth([d * 425, d * 520 + s.y * 22, s.p(-20, 0, -22)], 24)
        w.rod(stem, 34, 16, 24, dom, normal=s.y)
        for m in (-1, 1):
            surface(w, lambda u, v, m=m: d * 440 + s.x * m * (14 + 170 * v) + d * (110 * v - 60 * v * v) + s.y * (u - .5) * 92 * math.sin(math.pi * (.15 + .85 * v)), 3, 7, dom, 4)


def husks(w):
    for i, d in enumerate(W.fibonacci(8)):
        s = Seat(d * 1010, -d, i)
        dom, two, H, K = T[i % 3], T[(i + 1) % 3], 400, 10
        def at(t, a):
            r = 178 * math.sin(math.pi * min(1, .04 + .93 * t ** .78)) ** .72
            return s.polar(r * (1 + .10 * math.cos(a * 5)), a, H * t - 60)
        for k in range(K):
            a = k * TAU / K
            w.rod([at(t, a) for t in np.linspace(0, 1, 46)], 12 if k % 2 == 0 else 7, 8, 21, dom, normal=lambda p: p - s.p(0, 0, 120))
        n = 210                                             # the lace between the ribs
        pts = []
        for j in range(n):
            t = .07 + .86 * (j + .5) / n
            pts.append((t, j * W.GOLDEN))
        X = np.array([at(t, a) for t, a in pts])
        D = np.linalg.norm(X[:, None] - X[None], axis=2)
        for a in range(n):
            for b in np.argsort(D[a])[1:7]:
                if a < b and not np.any(np.maximum(D[a], D[b]) < D[a, b] * .99):
                    if D[a, b] < 75:
                        w.rod([X[a], X[b]], 3.6, 3.6, 30, N if (a + b) % 4 == 0 else dom, normal=lambda p: p - s.p(0, 0, 120))
        c = s.p(0, 0, 120)
        for q in W.fibonacci(170):
            w.plate(c + q * 82, q, W.tangent_pair(q)[0], (15.5, 7, 15.5), two)
        w.rod(smooth([s.p(0, 0, -60), s.p(20, 0, -110), s.p(60, 10, -150)], 14), 14, 14, 20, N)


def stiltroots(w):
    for i, d in enumerate(OCTA):
        s = Seat(d, d, i * .37)
        dom, two = T[i % 3], T[(i + 1) % 3]
        w.rod([s.p(18 * math.sin(z / 60), 12 * math.cos(z / 70), z) for z in np.linspace(700, 1000, 20)], 58, 50, 26, dom, normal=s.x, taper=lambda t: 1.1 - .5 * t)
        for k in range(15):
            a = k * W.GOLDEN
            far = .34 + .34 * ((k * 7) % 5) / 4
            z0 = 700 + 15 * (k % 8)
            tip = 432 * W.unit(d * math.cos(far) + (s.polar(1, a) - s.o) * math.sin(far))
            top = s.p(0, 0, z0) + (s.polar(1, a) - s.o) * 24
            o = s.polar(1, a) - s.o
            c = smooth([top, top + o * 95 + d * 26, tip + o * -20 + W.unit(tip) * 170 + o * 45, tip], 60)
            w.rod(c, 19, 15, 23, dom if k % 3 else two, normal=np.cross(o, d), taper=lambda t: 1.35 - .65 * t)
            if k % 2 == 0:                                  # a root's own roots
                b = c[30]
                t2 = 432 * W.unit(W.unit(b) + np.cross(d, o) * .26 * (1 if k % 4 else -1))
                w.rod(smooth([b, b + (t2 - b) * .35 + W.unit(b) * 34, t2], 30), 11, 9, 22, two, taper=lambda t: 1.2 - .5 * t)
        for k in range(8):                                  # the crown, in flat pads of leaf
            a = k * TAU / 8 + .2
            o = s.polar(1, a) - s.o
            e = s.p(0, 0, 985) + o * (150 + 55 * (k % 2)) + d * (30 * (k % 2) - 20)
            w.rod(smooth([s.p(0, 0, 915), s.p(0, 0, 960) + o * 70, e], 16), 15, 13, 24, dom, taper=lambda t: 1.2 - .5 * t)
            for j in range(44):
                r, b = 14 * math.sqrt(j + .5), j * W.GOLDEN
                x, y = W.tangent_pair(d)
                w.plate(e + (x * math.cos(b) + y * math.sin(b)) * r + d * (24 - r * r / 330), W.unit(d + .3 * (x * math.cos(b) + y * math.sin(b)) * r / 80), x * math.cos(b) + y * math.sin(b), (18, 4, 21), N if j % 9 == 4 else T[(i + 2) % 3])


def by(d, r, out, side, up, fov=60, look=(0, 0, 0)):
    """A camera beside the subject seated along `d` at `r`: out from the core, and across it by side and up."""
    s = Seat(np.asarray(d, float) * r, d)
    return {"pos": s.p(side, up, out).tolist(), "target": s.p(*look).tolist(), "fov": fov}


def ride(path, t, ahead, lift=0.0, fov=74):
    """A camera on a line, looking along it: what the pilot sees."""
    a, b = np.asarray(path(t), float), np.asarray(path(t + ahead), float)
    return {"pos": (a + W.unit(a) * lift).tolist(), "target": b.tolist(), "fov": fov}


NEAR = {
    "turtles": by(OCTA[2], 760, 470, 560, -260, 62),
    "seahorses": by(OCTA[2], 790, 640, 120, 60),
    "jaws": ride(jaw_line, .625, .13, 0, 82),
    "trilobites": by(OCTA[2], 800, 700, 380, 160, 58),
    "centipede": ride(back_line, .27, .10, 330, 72),
    "shedskin": ride(skin_line, .24, .045, 0, 88),
    "wentletraps": by(W.fibonacci(6)[2], 790, 640, 380, 120, 66),
    "clams": by(OCTA[2], 690, 560, 240, 260),
    "phages": by(W.fibonacci(7)[3], 700, 200, 620, 260),
    "spiralworms": by(W.fibonacci(9)[4], 860, 250, 420, 200),
    "baitball": by(OCTA[2], 700, 300, 500, 200),
    "puffercircles": by(OCTA[2], 800, 330, 300, 190),
    "weavernests": by(W.fibonacci(11)[5], 800, 60, 420, 160),
    "eggribbons": by(OCTA[2], 760, 430, 240, 180),
    "bubblenet": by(OCTA[2], 760, 300, 200, 100),
    "contrails": ride(lambda t: flight(0, t), .20, .05, 150, 80),
    "slimemould": by(OCTA[2], 700, 260, 300, 200),
    "braincoral": by(OCTA[2], 560, 260, 200, 200),
    "rose": {"pos": (W.unit([.55, .62, .56]) * 700 + np.array([-420, 160, 420])).tolist(), "target": [330, -60, -120], "fov": 84},
    "pitchers": by(W.fibonacci(9)[4], 900, 330, 240, 160),
    "husks": by(W.fibonacci(8)[3], 790, 100, 420, 170),
    "flytraps": by(W.fibonacci(8)[4], 830, 330, 300, 200),
    "stiltroots": by(OCTA[2], 620, 0, 420, 140),
    "sunflowers": by(W.fibonacci(7)[3], 830, 420, 260, 140),
}


def cameras(key):
    return {"whole": {"azimuth": 34, "elevation": 20, "radius": 1000, "distance": .90, "centreOrigin": True, "fov": 48}, "near": NEAR[key]}


# key: (name, what made it, what a pilot does there, plants the game has, creatures the game has, what is missing)
# Living and fallen follow the split Garrett agreed for the first lineup (2026-12-23); nobody has picked from this one yet.
LINEUP = {
    "turtles": ("World Turtles", "Living fauna: six giants, each with a garden rooted on its back", "Skim a shell, thread the garden, ride out along a flipper", "Rosette, Star Moss, Lantern", "Swift, Dragonfly, Glasscud", "a giant turtle (a small one is in the lab), and a plant that can root on a moving body"),
    "seahorses": ("Seahorses", "Fallen fauna: their crystals were taken and the ringed bodies stayed standing", "Run the back from crown to tail and out through the curl", "Giant Kelp, Coral, Tendril", "Copepod, Clawfish, Ray", "a seahorse (in the lab, not in the game)"),
    "jaws": ("Jaws", "Fallen fauna: only the jaws are left, each hunter bigger than the last", "Thread thirteen toothed gates that widen as you go", "Coral, Beard Lichen, Cacti", "Shark, Brittlestar, Clawfish", "a body that leaves one part behind and not the rest"),
    "trilobites": ("Trilobites", "Shed by living fauna: they grew, split their shells and swam on", "Slip in between the ribs and fly the hollow under the shell", "Star Moss, Map Lichen, Rock Tripe", "Beetle, Copepod, Plowsnout", "a trilobite, and a creature that sheds its shell as it grows"),
    "centipede": ("Centipede", "Living fauna: one animal, wrapped almost twice round the core", "Race the long back, or slalom the wave running down its legs", "Haircap, Reindeer Lichen, Frond", "Beetle, Weaver, Rootvole", "the centipede (the worm colony is the nearest thing in the game)"),
    "shedskin": ("Shed Skin", "Shed by living fauna: a serpent crawled out and left its skin whole", "Fly inside the skin from the tail to the open mouth", "Beard Lichen, Tendril, Frond", "Swift, Beetle, Wisp", "a giant that sheds a whole skin"),
    "wentletraps": ("Wentletraps", "Fallen fauna: empty shells, only the ribs still whole", "Corkscrew down a spiral stair of ribs", "Coral, Star Moss, Lantern", "Ammon, Copepod, Brittlestar", "a sea snail"),
    "clams": ("Giant Clams", "Living fauna: each pearl is the crystal that keeps it alive", "Dive between the lips, round the pearl and out", "Coral, Anemone, Reed", "Clawfish, Ray, Salp", "a giant clam that closes when a vessel comes near"),
    "phages": ("Phages", "Living fauna: landed on the core on six legs each", "Weave the legs, then circle the crystal heads", "Quasicrystal, Spire, Lantern", "Spore, Wisp, Nettle", "a phage (in the lab, not in the game)"),
    "spiralworms": ("Spiral Worms", "Living fauna: they never leave their tubes, and only the crowns show", "Spin down the coloured spiral of each crown", "Coral, Anemone, Reed", "Clawfish, Copepod, Shark", "a rooted worm that snaps into its tube when passed"),
    "baitball": ("Bait Ball", "Living fauna: thousands of small fish turning as one, with sailfish outside", "Join the current, or cut the shoal open", "Giant Kelp, Reed, Beard Lichen", "Shark, Tern, Whale", "a sailfish, and a small shoaling fish (the minnow is in the lab, not in the game)"),
    "puffercircles": ("Puffer Circles", "Built by living fauna: a small fish ploughs each ring to please a mate", "Skim the ridges like a record groove, in to the raked heart", "Coral, Star Moss, Rosette", "Ray, Clawfish, Brittlestar", "a pufferfish that builds"),
    "weavernests": ("Weaver Nests", "Built by living fauna: birds wove them, strand over strand", "Up the woven sleeve, round the chamber and out again", "Frond, Reed, Beard Lichen", "Swift, Tern, Heron", "a weaver bird that builds"),
    "eggribbons": ("Egg Ribbons", "Laid by living fauna: the Spanish Dancer sets its eggs in a ruffled spiral", "Follow the ribbon round and round into the middle", "Coral, Anemone, Veil Lantern", "Spanish Dancer, Salp, Ray", "a Spanish Dancer that lays"),
    "bubblenet": ("Bubble Net", "Built by living fauna: whales blew three rising spirals to herd their food", "Climb a spiral as the bubbles swell from beads to rooms", "Giant Kelp, Veil Lantern, Lantern", "Whale, Tern, Copepod", "whales that blow bubbles"),
    "contrails": ("Contrails", "Left by vessels: three pilots chased one another and the trails never faded", "Fly an old duel again, rolls, near misses, thefts and all", "Lantern, Veil Lantern, Tendril", "Swift, Tern, Wisp", "a way to keep a real match's trails as a cell"),
    "slimemould": ("Slime Mould", "Living flora: one net of veins, thickest where most of the food flows", "Pick a route like a road map, from side lanes to arteries", "Pixie Cup, Nerve, Haircap", "Beetle, Spore, Rootvole", "a plant that grows a net from food to food"),
    "braincoral": ("Brain Coral", "Living flora: one coral grown right round the core", "Race the winding canyons with walls on both sides", "Coral, Anemone, Star Moss", "Clawfish, Brittlestar, Ray", "a plant that grows as walls"),
    "rose": ("Rose", "Living flora: a single bloom with the core in its heart", "Slide between the petals, layer by layer, to the middle", "Rosette, Rock Jasmine, Moss Campion", "Bee, Dragonfly, Beetle", "a petal wide enough to fly along"),
    "pitchers": ("Pitchers", "Living flora: nine jugs, each with a window torn in its side", "Drop in at the ribbed lip and leave by the window", "Frond, Haircap, Lantern", "Bee, Wisp, Dragonfly", "a pitcher plant that swallows what lands in it"),
    "husks": ("Lantern Husks", "Living flora: the husk has withered to lace and the fruit hangs on inside", "Slip through the lace and orbit the fruit", "Beard Lichen, Veil Lantern, Tendril", "Wisp, Bee, Lantern", "a plant that keeps its veins when its skin withers"),
    "flytraps": ("Flytraps", "Living flora: every lash round the mouth is a sting", "Dare the open jaws and clear the lashes", "Cacti, Moss Campion, Haircap", "Bee, Wisp, Beetle", "a trap that shuts"),
    "stiltroots": ("Stilt Roots", "Living flora: six trees that stand clear of the core on their own roots", "Run the arcade of arches under every tree", "Reed, Beard Lichen, Coral", "Heron, Tadpole, Rootvole", "a plant that grows roots down from above"),
    "sunflowers": ("Sunflowers", "Living flora: seven heads, their seeds packed in crossing spirals", "Orbit the petals, or trace one spiral of seeds inward", "Rosette, Moss Campion, Frond", "Bee, Swift, Dragonfly", "a flower head that turns"),
}
FIRST_NUMBER = 25   # they carry on from the 24 of lineup.py's first picture


def draw(keys, out, size=(960, 630), only=None):
    import look
    paths = []
    for k in keys:
        w = W.World(len(k) * 7 + 3)
        globals()[k](w)
        v = w.by_domain()
        got, _g = look.shoot(w, cameras(k), out, "next_" + k, size=size, only=only)
        paths += got
        print(f"{k:14} {len(w.c):6} prisms, {w.outside:4} outside, teams {[round(v[t] / max(1, max(v[q] for q in T)), 2) for t in T]}", flush=True)
    return paths


if __name__ == "__main__":
    import tempfile
    draw(sys.argv[1:] or list(LINEUP), os.environ.get("CELL_LOOK_DIR", os.path.join(tempfile.gettempdir(), "cell_looks")))
