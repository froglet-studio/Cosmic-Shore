#!/usr/bin/env python3
"""A bat letting go, a mouse that sleeps half the year, and a wet dog."""
from __future__ import annotations

import math
import sys

import fungi_figures
from flora_figure import TAU, Figure
from holdfast_figures import NEAR, RIGHT, string
from margin_figures import P, body
from plains_figures import hose
from nursery_figures import lit, shell
from wild_figures import ROOM, UP
import world as W

np = W.np


def at(x, y, z=0.0):
    return RIGHT * float(x) + UP * float(y) + NEAR * float(z)


def shape(f, side, ox, oy, k, part, deep=6.0, step=4.7, holes=(), flip=1.0):
    """An outline at (ox, oy), k times its own size: tiles on both faces, a bright bar along every side."""
    side = [(ox + flip * k * x, oy + k * y) for x, y in side]
    def within(x, y):
        s, j = False, len(side) - 1
        near = 1e9
        for i in range(len(side)):
            (x0, y0), (x1, y1) = side[i], side[j]
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                s = not s
            L2 = (x1 - x0) ** 2 + (y1 - y0) ** 2 + 1e-9
            q = min(1.0, max(0.0, ((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / L2))
            near = min(near, math.hypot(x - x0 - q * (x1 - x0), y - y0 - q * (y1 - y0)))
            j = i
        return s and near > 3.5, near
    for (x0, y0), (x1, y1) in zip(side, side[1:] + side[:1]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / 8.0))
        for i in range(n):
            q = (i + 0.5) / n
            f.plate(at(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q), NEAR, W.unit(RIGHT * (x1 - x0) + UP * (y1 - y0)), (3.2, 6.0, L / n * 0.93), part)
    xs, ys = [p[0] for p in side], [p[1] for p in side]
    for i in range(int((min(xs) - ox) / step) - 1, int((max(xs) - ox) / step) + 2):
        for j in range(int((min(ys) - oy) / step) - 1, int((max(ys) - oy) / step) + 2):
            x, y = ox + step * i, oy + step * (j + 0.5)
            ok, near = within(x, y)
            if not ok or any(math.hypot(x - ox - flip * k * a, y - oy - k * b) < r for a, b, r in holes):
                continue
            for g in (-1.0, 1.0):
                f.plate(at(x, y, g * (2.6 + deep * min(1.0, near / 14.0))), NEAR * g, UP, (step * 0.94, 2.6, step * 0.94), part)


def bar(f, a, b, w, thick, part, step=6.0):
    """A straight line of tiles, flat to you."""
    L = float(np.linalg.norm(b - a))
    n = max(1, round(L / step))
    d = (b - a) / n
    for i in range(n):
        f.plate(a + d * (i + 0.5), NEAR, W.unit(d), (w, thick, L / n * 0.93), part)


def orb(f, x, y, z, r, part, thick=2.6):
    shell(f, at(x, y, z), UP, RIGHT, NEAR, r, r, r * 0.9, max(3, round(math.pi * r / 6.2)), max(6, round(TAU * r / 6.6)), part, thick=thick)


def chain(f, pts, w0, w1, part, thick=4.0, step=5.6, z=0.0):
    """A limb along a line of points, thinning from w0 to w1."""
    P = [at(p[0], p[1], p[2] if len(p) > 2 else z) for p in pts]
    L = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]
    T, n = sum(L), max(1, round(sum(L) / step))
    for i in range(n):
        s, k = T * (i + 0.5) / n, 0
        while k < len(L) - 1 and s > L[k]:
            s -= L[k]
            k += 1
        d = W.unit(P[k + 1] - P[k])
        q = (i + 0.5) / n
        f.plate(P[k] + d * s, W.unit(NEAR - d * float(NEAR @ d)), d, (w0 + (w1 - w0) * q, thick, T / n * 0.92), part)


def arrow(f, a, b, w=5.0, part="arrow"):
    """A plain solid arrow from a to b."""
    a, b = at(*a), at(*b)
    d = W.unit(b - a)
    e = W.unit(np.cross(d, NEAR))
    bar(f, a, b - d * 5.0, w, 3.6, part, 6.0)
    for s in (-1.0, 1.0):
        f.plate(b - d * 5.0 + e * 4.6 * s, NEAR, W.unit(d - e * 0.9 * s), (w * 0.86, 3.6, 14.0), part)


def puffs(f, cx, cy, cz, r, part, size=7.4):
    k = int(6 + 0.103 * r * r)
    for i in range(k):
        z = 1.0 - (2.0 * i + 1.0) / k
        q = 2.39996 * i
        o = at(math.sqrt(1 - z * z) * math.cos(q), z, math.sqrt(1 - z * z) * math.sin(q))
        f.plate(at(cx, cy, cz) + o * r, o, W.unit(np.cross(o, NEAR + UP * 0.3)), (size, 3.4, size), part)


def lets_go_to_leave():
    """How a bat takes off, in three pictures: hanging by its toes under a bough with its wings folded round it, letting go and falling with them half open, and flying off to the right with them spread wide."""
    f = Figure()
    chain(f, ((-104.0, 88.0), (-70.0, 82.0), (-34.0, 86.0), (0.0, 80.0), (20.0, 88.0)), 13.0, 6.0, "bough", 11.0, 7.4)
    chain(f, ((-4.0, 84.0), (14.0, 98.0), (24.0, 112.0)), 6.0, 3.4, "bough", 5.0)
    for x, y, a in ((30.0, 84.0, 1.9), (34.0, 96.0, 1.2), (30.0, 112.0, 0.5), (14.0, 110.0, -0.6)):
        for m, w in enumerate((6.0, 9.0, 5.0)):
            f.plate(at(x, y) + at(math.sin(a), math.cos(a)) * (5.4 * m), NEAR, at(math.sin(a), math.cos(a)), (w, 3.0, 5.2), "leaf")
    def head(c, u, k):
        """A bat's head seen from in front, u the way its ears point."""
        r = np.cross(u, NEAR)
        f.plate(c, NEAR, r, (13.0 * k, 12.0 * k, 15.0 * k), "head")
        f.plate(c - u * (8.0 * k), NEAR, r, (4.6 * k, 12.0 * k, 9.0 * k), "head")
        for g in (-1.0, 1.0):
            d = W.unit(u + r * 0.36 * g)
            f.plate(c + r * (5.4 * k * g) + u * (12.0 * k), NEAR, d, (7.6 * k, 4.0, 13.0 * k), "ear")
            f.plate(c + r * (4.0 * k * g) + u * (1.4 * k) + NEAR * (7.6 * k), NEAR, u, (3.4 * k, 3.0, 3.4 * k), "eye")
    X = -68.0                                                             # hanging
    for g in (-1.0, 1.0):
        chain(f, ((X + 4.0 * g, 78.0), (X + 5.0 * g, 66.0)), 3.4, 3.4, "foot", 4.0)
        for i in range(8):                                               # a folded wing down each side, its wrist lowest
            y = 60.0 - 6.4 * i
            f.plate(at(X + g * (10.0 + 3.6 * math.sin(math.pi * (i + 0.5) / 8)), y, 5.0), W.unit(NEAR + RIGHT * 0.5 * g), UP, (7.0 + 5.0 * math.sin(math.pi * (i + 0.5) / 8), 4.0, 6.0), "wing")
    for i, w in enumerate((9.0, 13.0, 15.0, 16.0, 15.0, 13.0)):
        f.plate(at(X, 62.0 - 7.0 * i), NEAR, RIGHT, (6.5, 12.0, w), "body")
    head(at(X, 11.0), -UP, 1.05)
    def wing(c, r, u, g, k, prof, part="wing"):
        """Strips from the shoulder out: (top, bottom) of each."""
        for i, (t, b) in enumerate(prof):
            f.plate(c + r * (g * k * (9.0 + 6.4 * i)) + u * (k * (t + b) / 2.0), W.unit(NEAR + r * 0.12 * g), u, (5.9 * k, 3.4, k * (t - b)), part)
            f.plate(c + r * (g * k * (9.0 + 6.4 * i)) + u * (k * (t + 1.6)), NEAR, r, (4.0 * k, 5.0, 6.2 * k), "arm")
    C = at(-28.0, -34.0)                                                  # letting go: head down, wings half open
    u = W.unit(at(0.36, -1.0)); r = np.cross(u, NEAR)
    for i, w in enumerate((8.0, 11.0, 13.0, 13.0, 12.0)):
        f.plate(C + u * (6.4 * (i - 3.0)), NEAR, r, (6.0, 11.0, w), "body")
    head(C + u * 20.0, u, 0.92)
    for g in (-1.0, 1.0):
        wing(C, r, u, g, 0.92, ((9.0, -13.0), (12.0, -18.0), (12.0, -13.0), (7.0, -19.0)))
        f.plate(C - u * 25.0 + r * (4.0 * g), NEAR, W.unit(-u + r * 0.3 * g), (3.0, 3.4, 9.0), "foot")
    for x in (-60.0, -47.0):                                             # it falls
        chain(f, ((x, -8.0), (x + 3.0, -26.0)), 2.6, 2.6, "fall", 3.0, 6.0)
    C = at(50.0, 16.0); u = W.unit(at(0.06, 1.0)); r = -np.cross(u, NEAR) if float(np.cross(u, NEAR) @ RIGHT) < 0 else np.cross(u, NEAR)   # away
    for i, w in enumerate((6.0, 10.0, 13.0, 14.0, 13.0)):
        f.plate(C + u * (6.4 * (i - 3.4)), NEAR, r, (6.0, 11.0, w), "body")
    head(C + u * 18.0, u, 0.95)
    for g in (-1.0, 1.0):
        wing(C, r, u, g, 1.0, ((8.0, -12.0), (13.0, -19.0), (19.0, -9.0), (25.0, -17.0), (24.0, -3.0), (18.0, -10.0), (10.0, 0.0)))
        f.plate(C - u * 27.0 + r * (4.0 * g), NEAR, W.unit(-u + r * 0.3 * g), (3.0, 3.4, 9.0), "foot")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def half_a_year_off():
    """How a jumping mouse spends its year, one picture over the other: above, summer, a sun and flowers and the mouse stretched out in a leap with its great hind feet behind it and a tail longer than itself; below, winter, snowflakes over a deep bed of snow and the same mouse curled in a ball in its nest under it."""
    f = Figure()
    for i in range(15):
        f.plate(at(-84.0 + 12.0 * i, -101.0 - 1.6 * (i % 2)), UP, RIGHT, (44.0, 9.0, 11.2), "ground")
    C = at(-4.0, -76.0)                                                   # curled up: a ball with its nose under its tail
    for i in range(9):
        x = -20.0 + 5.0 * i
        h = 2.0 * math.sqrt(max(0.0, 23.0 ** 2 - x * x))
        f.plate(C + at(x, 0.0), NEAR, UP, (4.7, 24.0, h * 0.8), "mouse")
    for i in range(13):                                                  # the tail wound round it
        a = -2.6 + 3.9 * i / 12
        d = at(math.sin(a), math.cos(a) * 0.8)
        f.plate(C + d * 16.0 + NEAR * 14.6 - UP * 2.0, NEAR, W.unit(np.cross(d, NEAR)), (3.6, 3.4, 5.4), "tail")
    f.plate(C + at(17.0, 13.0, 8.0), NEAR, UP, (11.0, 5.0, 11.0), "ear")
    for i in range(15):                                                  # the snow, sagging over the hollow
        x = -84.0 + 12.0 * i
        top = -38.0 + 3.0 * math.sin(0.8 * i)
        bot = -92.0 if abs(x + 2.0) > 46.0 else -50.0 + 4.0 * math.cos((x + 2.0) / 46.0 * math.pi / 2) - (16.0 if abs(x + 2.0) > 34.0 else 0.0)
        f.plate(at(x, (top + bot) / 2, -3.0), NEAR, UP, (11.3, 34.0, top - bot), "snow")
    for x, y, t in ((-76.0, -14.0, 0.2), (-46.0, -20.0, 0.6), (34.0, -18.0, 0.1), (66.0, -14.0, 0.4)):
        for m in range(3):
            d = at(math.sin(t + m * math.pi / 3), math.cos(t + m * math.pi / 3))
            f.plate(at(x, y, 3.6 * (m - 1)), NEAR, d, (3.2, 3.2, 19.0), "flake")
    # spring
    for i in range(15):
        f.plate(at(-84.0 + 12.0 * i, 9.0 - 1.6 * (i % 2)), UP, RIGHT, (44.0, 6.0, 11.2), "ground")
    e = W.unit(at(0.93, 0.36)); s = np.cross(e, NEAR); o = at(12.0, 58.0)
    for x, c, h in ((-22.0, -2.0, 12.0), (-16.0, -1.0, 18.0), (-10.0, 0.0, 21.0), (-4.0, 0.0, 21.0), (2.0, 0.0, 19.0), (8.0, 0.0, 16.0), (14.0, 1.0, 16.0), (20.0, 1.0, 15.0), (26.0, 0.0, 11.0), (32.0, -1.0, 7.0), (37.0, -1.6, 4.0)):
        f.plate(o + e * x + s * c, NEAR, s, (5.6 if x < 35 else 4.0, 20.0 if x < 18 else 12.0, h), "mouse")
    for g in (-1.0, 1.0):
        f.plate(o + e * (13.0 + 1.0 * g) + s * 14.0 + NEAR * (6.0 * g), NEAR, W.unit(s - e * 0.4), (12.0, 4.4, 13.0), "ear")
        f.plate(o + e * 23.0 + s * 3.4 + NEAR * (7.6 * g), NEAR, e, (3.6, 3.0, 3.6), "eye")
        for part, z, w0, w1, pts in (("leg", 11.0, 9.0, 5.0, ((-16.0, -4.0), (-27.0, -13.0 + g), (-38.0, -11.0 + g), (-54.0, -20.0 + 2.0 * g))), ("leg", 8.0, 4.6, 3.6, ((13.0, -6.0), (18.0, -14.0), (26.0, -15.0 - g)))):
            P = [o + e * a + s * b for a, b in pts]
            chain(f, tuple((float(q @ RIGHT), float(q @ UP), z * g) for q in P), w0, w1, part, 5.0)
        f.plate(o + e * 34.0 - s * 4.0 + NEAR * (6.0 * g), NEAR, W.unit(e * 0.3 - s + NEAR * 0.6 * g), (1.8, 1.8, 9.0), "whisker")
    P = [o + e * a + s * b for a, b in ((-24.0, 1.0), (-42.0, 8.0), (-60.0, 20.0), (-74.0, 36.0), (-78.0, 54.0))]
    chain(f, tuple((float(q @ RIGHT), float(q @ UP)) for q in P), 3.8, 2.6, "tail", 3.4)
    for x, h in ((56.0, 24.0), (76.0, 32.0), (-78.0, 20.0)):
        chain(f, ((x, 14.0), (x, 14.0 + h)), 3.6, 3.2, "stalk", 4.0)
        for m in range(5):
            d = at(math.sin(TAU * m / 5), math.cos(TAU * m / 5))
            f.plate(at(x, 21.0 + h) + d * 6.6, NEAR, d, (6.6, 3.4, 8.0), "petal")
    orb(f, 62.0, 100.0, 0.0, 10.0, "sun", 3.0)
    for i in range(10):
        d = at(math.sin(TAU * i / 10), math.cos(TAU * i / 10))
        f.plate(at(62.0, 100.0) + d * 19.0, NEAR, d, (3.6, 3.6, 9.0), "ray")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


def everyone_gets_some():
    """A wet dog shaking itself dry, side on: four legs braced wide, head twisted low with its ears flung out, and the water leaving it all round in curved rows of drops, with a puddle under it."""
    f = Figure()
    D = -24.0
    def low(x, y, z=0.0):
        return at(x, y + D, z)
    top = (6.0, 12.0, 14.0, 14.0, 13.0, 13.0, 14.0, 16.0, 17.0, 14.0)
    bot = (-10.0, -13.0, -11.0, -9.0, -9.0, -11.0, -14.0, -17.0, -17.0, -12.0)
    for i, (t, b) in enumerate(zip(top, bot)):                           # the body
        f.plate(low(-40.0 + 7.4 * i, -14.0 + (t + b) / 2), NEAR, UP, (6.9, 26.0, t - b), "body")
        for g in (0.0, 1.0):                                             # its coat stands up in points
            f.plate(low(-42.0 + 7.4 * i + 3.7 * g, -14.0 + t + 3.0), NEAR, W.unit(at(-0.45, 1.0)), (3.4, 5.0, 8.0), "fur")
    for x, foot, z in ((-34.0, -46.0, 11.0), (-30.0, -28.0, -11.0), (20.0, 32.0, 11.0), (17.0, 14.0, -11.0)):
        chain(f, ((x, -28.0 + D), ((x + foot) / 2 - (4.0 if x < 0 else 0.0), -44.0 + D), (foot, -62.0 + D)), 10.0, 6.4, "leg", 9.0, z=z)
        f.plate(low(foot + 3.0, -64.6, z), NEAR, RIGHT, (5.0, 9.0, 11.0), "leg")
    chain(f, ((-42.0, -6.0 + D), (-56.0, 6.0 + D), (-62.0, 24.0 + D)), 7.0, 4.0, "tail", 6.0)
    chain(f, ((24.0, -8.0 + D), (38.0, -2.0 + D)), 24.0, 21.0, "neck", 20.0)
    for i, (h, o) in enumerate(((22.0, 1.0), (24.0, 1.0), (21.0, 0.0), (12.0, -4.0), (11.0, -4.6), (10.0, -5.0))):     # the head
        f.plate(low(43.0 + 6.2 * i, 2.0 + o), NEAR, UP, (5.8, 22.0 if i < 3 else 13.0, h), "head")
    f.plate(low(77.0, -0.6), NEAR, UP, (5.0, 8.0, 6.0), "nose")
    f.plate(low(55.0, 5.0, 12.6), NEAR, UP, (4.4, 3.0, 4.4), "eye")
    for a, z in ((-0.6, 8.0), (2.75, 13.6)):                                # ears flung out
        d = at(math.sin(a) * 0.9, math.cos(a))
        for m, w in enumerate((8.0, 10.0, 7.0)):
            f.plate(low(48.0, 13.0, z) + d * (3.0 + 6.6 * m), NEAR, d, (w, 4.0, 6.2), "ear")
    for i in range(54):                                                  # the water: fat drops thrown every way, none in line
        a = -1.9 + 3.8 * ((i * 0.618034) % 1.0)
        u = 13.0 + 17.0 * (i * 7 % 4) + 2.0 * (i % 5)
        x0 = 4.0 + 46.0 * math.sin(a)
        c = low(x0 + u * math.sin(a), 4.0 + 6.0 * math.cos(a) + u * math.cos(a), 9.0 * math.sin(2.4 * i))
        d = at(math.sin(a), math.cos(a))
        f.plate(c, NEAR, d, (4.8, 4.6, 7.0), "drop")
        f.plate(c - d * 5.6, NEAR, d, (2.4, 2.6, 4.0), "drop")
    for i in range(9):                                                   # the puddle
        q = (i + 0.5) / 9
        f.plate(low(-56.0 + 112.0 * q, -70.0), UP, RIGHT, (52.0 * math.sin(math.pi * (0.1 + 0.8 * q)), 3.4, 11.6), "puddle")
    lit(f, clear=12.0, far=170.0)
    return f.finish(38.0, heart=8.0)


SPECIES = {
    "LetsGoToLeave": (lets_go_to_leave, "A bat taking off: hanging by its toes, falling with its wings half open, and flying away.", "It cannot run and it cannot jump, so it lets go. Each element is its own plant."),
    "HalfAYearOff": (half_a_year_off, "A jumping mouse in summer, leaping among flowers, and asleep in its nest under the winter snow.", "Awake for the good half. Each element is its own plant."),
    "EveryoneGetsSome": (everyone_gets_some, "A wet dog shaking itself dry, drops flying off it all round.", "It always comes and stands next to you first. Each element is its own plant."),
}

if __name__ == "__main__":
    fungi_figures.SPECIES = SPECIES
    sys.exit(fungi_figures.main(sys.argv[1:]))
