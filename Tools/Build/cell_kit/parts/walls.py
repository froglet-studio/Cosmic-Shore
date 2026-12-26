"""More membranes, drawn like those in membranes.py (which says what a wall function returns). All of these are quiet:
thin, dark and mostly open, for a world that is busy already. A line is 6 to 10 units wide in the game."""
from __future__ import annotations

import math

import numpy as np

import world as W
from . import mesh as M
from .membranes import RADIUS, SKY_UP, STILL, Pen, heading, outward, seated, spun, thicket


def upright(p, pole=0.5):
    """Up on the wall at p, and any way near the poles, where up points out of the cell."""
    return SKY_UP if abs(p[1]) < 0.93 else heading(p, pole)


def bulrushes():
    """Stands of bulrushes, every stand leaning with one wind."""
    rng = np.random.default_rng(301)
    stem = M.tube([(0, -170, 0), (3, -20, 0), (12, 150, 0)], 7, sides=3, up=(0, 0, 1), taper=lambda s: 1.2 - 0.5 * s)
    head = M.skin([M.loop(5, r)[:, [0, 2, 1]][::-1] + np.array([x, y, 0]) for x, y, r in ((9, 92, 5), (9.6, 98, 12), (11.6, 146, 12), (12, 152, 4))])
    blade = lambda e, h, w: outward(M.sheet(lambda s, q: [e * (4 + 46 * s ** 2.2) + q * w * (1 - s), -170 + h * s, 4 * e * s], (0, 0.45, 0.8, 1.0), (-1, 1), 3.0))
    piece = M.join(stem, outward(head), blade(1, 230, 8), blade(-1, 180, 7))
    d = []
    for p in M.relaxed(30, 301, rounds=14, jitter=0.8):
        u = np.cross(upright(p), p)
        for x in np.cumsum(rng.uniform(0.018, 0.045, int(rng.integers(5, 13)))):
            d.append(W.unit(p + W.unit(u) * (x - 0.18) + upright(p) * 0.03 * rng.normal()))
    d = np.array(d)
    n = len(d)
    k = rng.uniform(0.65, 1.35, n)
    R = spun(seated(d, np.array([upright(p) for p in d])), 0.10 * rng.normal(size=n))

    def turn(phase):
        a = 2 * math.pi * phase
        return np.column_stack([np.zeros((n, 2)), -0.07 + 0.07 * np.sin(a + d[:, 0] * 4 + d[:, 2] * 3)])
    return piece, d * RADIUS, R, np.repeat(k[:, None], 3, 1), turn


def lilypads():
    """Lily pads from underneath, notched, each with its ribs, crowding where the water is still."""
    rng = np.random.default_rng(303)
    pen, set_ = Pen(), []
    for p in W.unit(rng.normal(size=(2600, 3))):
        crowd = thicket(p[None], 303)[0]
        r = rng.uniform(0.045, 0.13) * (0.8 + 0.3 * crowd)
        if crowd < -0.15 or any(math.acos(min(1, p @ q)) < r + s + 0.012 for q, s in set_):
            continue
        set_.append((p, r))
        pen.sheet(p, heading(p, rng.uniform(0, 6.28)))
        a = np.linspace(0.22, 2 * math.pi - 0.22, 26)
        rim = np.column_stack([r * np.cos(a), r * np.sin(a)]) * (1 + 0.02 * np.sin(7 * a))[:, None]
        foot = np.array([r * 0.12, 0])
        pen.line(np.vstack([foot, rim, foot]), 6.5)
        for b in np.linspace(0.75, 2 * math.pi - 0.75, 7 if r > 0.08 else 5):
            pen.line([foot, [r * 0.86 * math.cos(b), r * 0.86 * math.sin(b)]], lambda s: 4.6 - 2.4 * s)
    return pen.done(40, bold=1.3)


def blossom():
    """Boughs in blossom, thin and crooked, five petals to a flower and some already let go."""
    rng = np.random.default_rng(305)
    pen = Pen()

    def flower(q, r):
        pen.sheet(q, heading(q, rng.uniform(0, 6.28)))
        a = np.linspace(0, 2 * math.pi, 31)
        f = r * (0.55 + 0.45 * np.abs(np.cos(2.5 * a)) ** 0.8)
        pen.line(np.column_stack([f * np.cos(a), f * np.sin(a)]), 6.0)
        for b in np.arange(5) * 2 * math.pi / 5:
            pen.line([[0, 0], [0.42 * r * math.cos(b), 0.42 * r * math.sin(b)]], 4.0)

    def bough(q, w, n, width, depth):
        line = [q]
        for i in range(n):
            w = W.unit(w + 0.42 * rng.normal() * np.cross(q, w) + 0.05 * SKY_UP)
            q = W.unit(q + w * 0.036)
            w = W.unit(w - q * (w @ q))
            line.append(q)
            if rng.random() < (0.16 if depth else 0.46):
                flower(W.unit(q + np.cross(q, w) * rng.choice([-1, 1]) * rng.uniform(0.022, 0.040)), rng.uniform(0.021, 0.034))
            if depth and i and rng.random() < 0.34:
                e = rng.choice([-1, 1]) * rng.uniform(0.6, 1.0)
                bough(q, W.unit(w * math.cos(e) + np.cross(q, w) * math.sin(e)), int(n * 0.55), width * 0.6, depth - 1)
        pen.world(line, lambda s: width * (1.1 - 0.7 * s))
        flower(q, 0.032)

    for p in M.relaxed(17, 305, rounds=20, jitter=0.6):
        bough(p, W.unit(heading(p, rng.uniform(0, 6.28))), int(rng.integers(11, 17)), 15.0, 2)
    return pen.done(23, bold=1.25)


def netting():
    """A trawl hung up to dry: square mesh pulled out of square, its head rope, its floats."""
    rng = np.random.default_rng(307)
    pen = Pen()
    for p in M.relaxed(9, 307, rounds=30, jitter=0.4):
        pen.sheet(p, upright(p))
        w, h, m = rng.uniform(0.36, 0.50), rng.uniform(0.34, 0.50), 0.062
        side, lean = rng.uniform(0, 6.28), rng.uniform(-0.25, 0.25)

        def hung(u, v):                                        # it sags between three pegs and gathers toward the foot
            u, v = np.asarray(u, float), np.asarray(v, float)
            deep = (h - v) / (2 * h)
            sag = 0.10 * np.abs(np.sin(1.5 * math.pi * (u / w + 1) / 2 * 2))
            return np.column_stack([u * (1 - 0.42 * deep) + lean * deep * h + 0.020 * np.sin(5 * v + side), v - sag * (1 - 0.6 * deep)])
        n, k = int(2 * w / m), int(2 * h / m)
        for i in range(-k, n + 1):
            for e in (1, -1):
                s = np.arange(0, k + 0.01, 0.5)
                u, v = (-w + (i + s) * m) * e, h - s * m
                keep = np.abs(u) <= w + 1e-9
                if keep.sum() > 2:
                    pen.line(hung(u[keep], v[keep]), 4.2)
        u = np.linspace(-w, w, 60)
        pen.line(hung(u, 0 * u + h), 11)
        for x in np.linspace(-w, w, 9)[1:-1]:
            c = hung([x], [h])[0]
            a = np.linspace(0, 2 * math.pi, 11)
            pen.line(c + 0.019 * np.column_stack([np.cos(a), 0.8 * np.sin(a)]), 9)
    return pen.done(60, bold=1.35)


def woodgrain():
    """The grain of a plank: long lines that part round every knot and close again behind it."""
    rng = np.random.default_rng(309)
    knots = [(p, rng.uniform(0.055, 0.12)) for p in M.relaxed(16, 309, rounds=14, jitter=0.8)]
    pen = Pen()
    for lat in np.linspace(-1.42, 1.42, 40):
        a = np.linspace(0, 2 * math.pi, 220)
        b = lat + 0.05 * np.sin(2 * a + 3 * lat) + 0.025 * np.sin(5 * a + 1.7 + 2 * lat)
        q = np.column_stack([np.cos(b) * np.cos(a), np.sin(b), np.cos(b) * np.sin(a)])
        for p, r in knots:
            north = W.unit(np.array([0, 1.0, 0]) - p * p[1])
            east = np.cross(north, p)
            x, y, near = q @ east, q @ north, (q @ p) > 0.3
            side = np.where(y >= 0, 1.0, -1.0)
            push = r * 1.15 * np.exp(-(x / (r * 2.3)) ** 2) * np.exp(-np.abs(y) / (r * 1.7)) * near
            q = W.unit(q + np.outer(side * push, north))
        cut = 0
        while cut < 219:                                       # no line of grain runs right round
            run = int(rng.integers(26, 95))
            if min(run, 219 - cut) > 6:
                pen.world(q[cut:cut + run], lambda s, k=rng.uniform(5.0, 8.5): 2.2 + k * math.sin(math.pi * min(1, max(0, s))) ** 0.6)
            cut += run + int(rng.integers(3, 11))
    for p, r in knots:
        pen.sheet(p, np.array([0, 1.0, 0]))
        for f in np.arange(0.22, 1.0, 0.26):
            a = np.linspace(0, 2 * math.pi, 26) + rng.uniform(0, 6)
            pen.line(np.column_stack([1.35 * r * f * np.cos(a), 0.80 * r * f * np.sin(a)]) * (1 + 0.05 * np.sin(3 * a))[:, None], 6.0)
    return pen.done(46, bold=1.25)


def citylights():
    """A town at night, all of it windows: the walls are too dark to see."""
    rng = np.random.default_rng(311)
    pane = M.join(*(M.place(M.slab(np.array([(x - 6.5, y - 8), (x + 6.5, y - 8), (x + 6.5, y + 8), (x - 6.5, y + 8)]), 5, 0.12), [[1, 0, 0], [0, 0, 1], [0, -1, 0]])
                    for x in (-8, 8) for y in (-9.5, 9.5)))
    d, up, size = [], [], []
    for p in M.relaxed(38, 311, rounds=16, jitter=0.7):
        y = W.unit(upright(p) - p * (p @ upright(p)))
        x = np.cross(y, p)
        wide, tall = int(rng.integers(2, 6)), int(rng.integers(4, 12))
        gx, gy, lit, k = rng.uniform(0.046, 0.058), rng.uniform(0.056, 0.070), rng.uniform(0.5, 0.9), rng.uniform(1.0, 1.45)
        for i in range(wide):
            for j in range(tall - (i in (0, wide - 1)) * int(rng.integers(0, 3))):
                if rng.random() < lit:
                    d.append(W.unit(p + x * (i - wide / 2) * gx + y * (j - tall / 2) * gy))
                    up.append(y)
                    size.append((k * (1.5 if rng.random() < 0.08 else 1.0), k, k))
    d = np.array(d)
    return outward(pane), d * RADIUS, seated(d, np.array(up)), np.array(size), STILL(len(d))


def knitting():
    """Somebody's knitting: squares of plain stitch, and the yarn going off to the next one."""
    rng = np.random.default_rng(313)
    pen = Pen()
    for p in M.relaxed(15, 313, rounds=30, jitter=0.4):
        pen.sheet(p, heading(p, rng.uniform(0, 6.28)))
        cols, rows, g = int(rng.integers(6, 11)), int(rng.integers(7, 13)), 0.038
        for i in range(cols):
            for j in range(rows - int(rng.integers(0, 3)) * (i % 3 == 0)):
                x, y = (i - cols / 2) * g, (j - rows / 2) * g * 0.80
                for e in (1, -1):                              # a stitch is a V of two fat strokes
                    pen.line([[x + e * 0.002, y], [x + e * g * 0.30, y + g * 0.42], [x + e * g * 0.40, y + g * 0.95]], lambda s: 6.0 + 5.0 * math.sin(math.pi * s))
        s = np.linspace(0, 1, 44)
        a = rng.uniform(5, 8) * s
        x0, y0, hand = cols / 2 * g, -rows / 2 * g, rng.choice([-1, 1])
        pen.line(np.column_stack([x0 + 0.30 * s + 0.035 * np.sin(a * 2), y0 + hand * 0.16 * np.sin(a) * s]), 6.5)
    return pen.done(34, bold=1.05)


def script():
    """Lines of handwriting, looped and joined, too far off to read."""
    rng = np.random.default_rng(317)
    pen = Pen()
    for p in M.relaxed(17, 317, rounds=26, jitter=0.5):
        pen.sheet(p, upright(p) + 0.35 * heading(p, rng.uniform(0, 6.28)))
        w, n = rng.uniform(0.17, 0.30), int(rng.integers(3, 6))
        for row in range(n):
            y, x = (n / 2 - row) * 0.092, -w + 0.05 * (row == 0)
            end = w * (rng.uniform(0.3, 0.8) if row == n - 1 else rng.uniform(0.88, 1.0))
            while x < end:
                word = [[x, y]]
                for _ in range(int(rng.integers(3, 9))):       # each letter one loop: short, tall, or below the line
                    up, k = rng.choice([1.0, 1.0, 1.0, 2.1, -1.5]), rng.uniform(0.85, 1.2)
                    s = np.linspace(0, 2 * math.pi, 9)[1:]
                    lx = x + 0.0200 * k * s / (2 * math.pi) + 0.0085 * np.sin(s) + 0.0050 * up * (1 - np.cos(s)) / 2
                    word += np.column_stack([lx, y + 0.0250 * up * (1 - np.cos(s)) / 2]).tolist()
                    x += 0.0200 * k
                pen.line(word, 5.4)
                x += 0.032
    return pen.done(11, bold=1.35)


def bats():
    """The bats going out, a ribbon of them that never quite ends."""
    rng = np.random.default_rng(319)
    body = M.join(M.spike((0, -7, 0), (0, 15, 0), 5, 4), M.spike((0, -5, 0), (0, -19, 0), 4.6, 4),
                  *(M.spike((e * 2.4, 11, 0), (e * 5.5, 22, 0), 2.2, 3) for e in (1, -1)))

    def wing(e):                                               # fingers hold the skin out; between them its edge is scalloped
        lead = np.array([(3, 8), (24, 20), (42, 13), (68, 0)], float)
        trail = np.array([(2, -8), (18, -5), (24, -16), (38, -7), (47, -16), (56, -6), (68, 0)], float)
        loop = np.vstack([lead, trail[::-1][1:]])
        c = np.array([24.0, 5.0])
        z = lambda q: 0.10 * abs(q[0])
        top = [np.array([[c[0], c[1], 3.4], [a[0], a[1], z(a)], [b[0], b[1], z(b)]]) for a, b in zip(loop, np.roll(loop, -1, 0))]
        low = [t[[0, 2, 1]] * (1, 1, 0) + np.array([[0, 0, -0.6], [0, 0, z(t[2])], [0, 0, z(t[1])]]) for t in top]
        s = np.array(top + low) * (e, 1, 1)
        return outward(s)
    piece = M.join(body, wing(1), wing(-1))
    d, along, size = [], [], []
    for p in M.relaxed(9, 319, rounds=20, jitter=0.6):
        q, w, bend = p, heading(p, rng.uniform(0, 6.28)), 0.0
        for _ in range(int(rng.integers(24, 40))):
            bend = 0.88 * bend + 0.06 * rng.normal()
            w = W.unit(w + np.cross(q, w) * bend)
            q = W.unit(q + w * 0.058)
            w = W.unit(w - q * (w @ q))
            for _k in range(int(rng.integers(1, 3))):
                d.append(W.unit(q + 0.055 * rng.normal(size=3)))
                along.append(w + 0.25 * rng.normal(size=3))
                size.append(rng.uniform(0.85, 1.9))
    d, n = np.array(d), len(d)
    own, beats = rng.uniform(0, 6.28, n), rng.integers(4, 7, n)

    def turn(phase):                                           # one solid cannot fold its wings: it rocks and pitches instead
        a = 2 * math.pi * phase * beats + own
        return np.column_stack([0.35 * np.sin(a), 0.75 * np.sin(a + 1.2), 0.10 * np.sin(2 * math.pi * phase + own)])
    return piece, d * RADIUS, seated(d, np.array(along)), np.repeat(np.array(size)[:, None], 3, 1), turn


def toadstools():
    """Toadstools in rings and rows, caps and gills and thin bent stems."""
    rng = np.random.default_rng(323)
    pen = Pen()
    for p in M.relaxed(26, 323, rounds=14, jitter=0.7):
        for x in np.cumsum(rng.uniform(0.045, 0.085, int(rng.integers(2, 6)))) - 0.14:
            pen.sheet(p, upright(p))
            h, r, bend, y0 = rng.uniform(0.05, 0.15), rng.uniform(0.028, 0.062), rng.uniform(-0.02, 0.02), -0.06 + 0.012 * rng.normal()
            s = np.linspace(0, 1, 7)
            for e in (1, -1):
                pen.line(np.column_stack([x + bend * s ** 2 + e * (0.0075 - 0.003 * s), y0 + h * s]), 5.2)
            top, a = np.array([x + bend, y0 + h]), np.linspace(0, math.pi, 17)
            tall = r * rng.uniform(0.65, 1.25)
            pen.line(top + np.column_stack([r * np.cos(a), tall * np.sin(a)]), 7.0)
            pen.line(top + np.column_stack([np.linspace(-r, r, 9), -0.10 * r * np.sin(np.linspace(0, math.pi, 9))]), 5.0)
            for u in np.linspace(-0.62, 0.62, 5):              # the gills, seen under the edge
                pen.line([top + (u * r, -0.004), top + (u * r * 0.45, 0.16 * tall)], 3.6)
            for u, v in ((-0.42, 0.52), (0.10, 0.72), (0.48, 0.42)):
                b = np.linspace(0, 2 * math.pi, 8)
                pen.line(top + (u * r, v * tall) + 0.11 * r * np.column_stack([np.cos(b), np.sin(b)]), 3.6)
    return pen.done(26, bold=1.35)


def zellige():
    """Star tiles: eight points and a cross between, whole in the middle of each panel and missing at the edges."""
    rng = np.random.default_rng(329)
    pen = Pen()
    for p in M.relaxed(17, 329, rounds=30, jitter=0.4):
        pen.sheet(p, heading(p, rng.uniform(0, 6.28)))
        g = 0.092
        for i in range(-3, 4):
            for j in range(-3, 4):
                if math.hypot(i, j) > rng.uniform(1.4, 2.9):
                    continue
                a = np.arange(17) * math.pi / 8
                r = np.where(np.arange(17) % 2 == 0, 0.5, 0.31) * g
                star = np.array([i * g, j * g]) + np.column_stack([r * np.cos(a), r * np.sin(a)])
                for side in zip(star, star[1:]):               # a bar to a side, so every point stays sharp
                    pen.line(side, 6.0)
                a, r = np.arange(9) * math.pi / 4 + math.pi / 8, 0.17 * g
                pen.line(np.array([i * g, j * g]) + np.column_stack([r * np.cos(a), r * np.sin(a)]), 4.0)
    return pen.done(17, bold=1.4)


def ivy():
    """Ivy going up: stems that fork and wander, a five-cornered leaf at every turn."""
    rng = np.random.default_rng(331)
    pen = Pen()
    shape = np.array([(0, 0), (0.55, -0.18), (0.95, 0.20), (0.58, 0.48), (0.62, 0.95), (0.25, 0.86), (0, 1.35),
                      (-0.25, 0.86), (-0.62, 0.95), (-0.58, 0.48), (-0.95, 0.20), (-0.55, -0.18), (0, 0)])

    def leaf(q, w, r):
        pen.sheet(q, w)
        pen.line(shape * r, 5.0)
        pen.line([[0, 0], [0, 1.0 * r]], 3.4)

    def stem(q, w, n, width, depth):
        line, e = [q], 1
        for i in range(n):
            w = W.unit(w + 0.34 * rng.normal() * np.cross(q, w) + 0.10 * upright(q))
            q = W.unit(q + w * 0.034)
            w = W.unit(w - q * (w @ q))
            line.append(q)
            e = -e
            out = np.cross(q, w) * e
            if rng.random() < 0.8:
                leaf(W.unit(q + out * 0.010), W.unit(out + 0.45 * w - 0.25 * upright(q)), rng.uniform(0.018, 0.034) * (1.1 - 0.4 * i / n))
            if depth and rng.random() < 0.16:
                stem(q, W.unit(w + 0.9 * out), int(n * 0.55), width * 0.7, depth - 1)
        pen.world(line, lambda s: width * (1.1 - 0.6 * s))

    for p in M.relaxed(24, 331, rounds=20, jitter=0.6):
        stem(p, W.unit(upright(p) - p * (p @ upright(p))), int(rng.integers(11, 19)), 9.0, 2)
    return pen.done(23, bold=1.3)


WALLS = {"Bulrushes": bulrushes, "Lilypads": lilypads, "Blossom": blossom, "Netting": netting, "Woodgrain": woodgrain, "CityLights": citylights,
         "Knitting": knitting, "Script": script, "Bats": bats, "Toadstools": toadstools, "Zellige": zellige, "Ivy": ivy}
