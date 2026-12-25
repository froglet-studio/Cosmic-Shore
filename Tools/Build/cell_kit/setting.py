"""Fill the EMPTY side of a cell. `richness.py` says how bare a cell is to fly; this finds where, and puts something there.

    e = Empty(w, lens=SHOTS_direction)      # lens: where the main picture is taken from, so that its view stays open
    e.places(n, gap, apart)                 # the n emptiest places, the emptiest first, none within `gap` of a prism
    e.trace(p, way, length, gap)            # a line from p along the field way(p), ended before it meets anything
    e.lines(n, way, length, gap, apart)     # n such lines from the emptiest places

and a few things to put there, each with the colours handed in: `feather`, `pondweed`, `eddy`, `page`, `waveform`, `bough`, `shoal`,
`scale`, `gull`, `swell`, `flake`, `card`, `burst`, `lantern`, `punched`, `seagrass`, `bubbles`, `meteor`, `cloud`, `sugar`, `biscuit`, `kite`,
`drop`, `marble`, `camel`, `reed`, `parasol`, `ink`, `clock`, `bell`, `lilypad`, `maple`, `moth`, `blossom`. They are made for
the cells that first needed them. Choose what the subject itself would leave in the air, and never the same for two neighbours.
"""
from __future__ import annotations

import math

import numpy as np
from scipy.spatial import cKDTree

import world as W

LOW, HIGH = 455.0, 1120.0


class Empty:
    def __init__(self, w, lens=None, wide=340.0):
        self.w, self.lens, self.wide = w, None if lens is None else W.unit(lens), wide
        self.more = []
        self.see()

    def see(self):
        """Look again, after laying more."""
        c = np.array(self.w.c, float).reshape(-1, 3)
        s = np.array(self.w.s, float).reshape(-1, 3)
        R = np.array(self.w.R, float).reshape(-1, 3, 3)
        a = R[:, :, 2] * (s[:, 2:3] * 0.36)                                   # a long prism is three balls along its length
        self.tree = cKDTree(np.concatenate([c, c + a, c - a]))

    def clear(self, p):
        """How far p is from the nearest prism, or from anything taken since."""
        p = np.atleast_2d(p)
        d = self.tree.query(p)[0]
        if self.more:
            d = np.minimum(d, cKDTree(np.array(self.more)).query(p)[0])
        return d

    def open(self, p):
        """True where the main picture does not look through."""
        p = np.atleast_2d(p)
        if self.lens is None:
            return np.ones(len(p), bool)
        t = p @ self.lens
        off = np.linalg.norm(p - t[:, None] * self.lens, axis=1)
        return (t < 0) | (off > self.wide)

    def places(self, n, gap=140.0, apart=260.0, low=LOW + 60, high=HIGH - 40, where=None):
        P = np.concatenate([W.fibonacci(420) * r for r in np.linspace(low, high, 7)])
        P = P[self.open(P)]
        if where is not None:
            P = P[[bool(where(p)) for p in P]]
        d = self.clear(P) if len(P) else np.zeros(0)
        out = []
        while len(out) < n and len(P):
            k = int(np.argmax(d))
            if d[k] < gap:
                break
            out.append(P[k])
            d = np.minimum(d, np.linalg.norm(P - P[k], axis=1) * gap / apart)
        return out

    def trace(self, p, way, length, gap=70.0, step=20.0, take=True):
        """Both ways from p along way(p), as far as there is room, `length` at most."""
        def half(sign):
            q, out = np.asarray(p, float), []
            for _ in range(int(length / 2 / step)):
                q = q + W.unit(way(q)) * step * sign
                r = np.linalg.norm(q)
                q = q / r * min(max(r, LOW), HIGH)
                if self.clear(q)[0] < gap or not self.open(q)[0]:
                    break
                out.append(q)
            return out
        L = half(-1)[::-1] + [np.asarray(p, float)] + half(1)
        if take:
            self.more += L[::3]
        return np.array(L)

    def lines(self, n, way, length, gap=70.0, apart=240.0, least=160.0):
        out = []
        for p in self.places(n * 2, gap * 1.3, apart):
            if len(out) == n:
                break
            if self.clear(p)[0] < gap:
                continue
            L = self.trace(p, way, length, gap, take=False)
            if (len(L) - 1) * 20 >= least:
                self.more += list(L[::3])
                out.append(L)
        return out


def _ends(L, step):
    L = W.resample(np.asarray(L, float), step)
    return L, [W.unit(L[min(i + 1, len(L) - 1)] - L[max(i - 1, 0)]) for i in range(len(L))]


def feather(w, L, face, wide, shaft, vane, part="feather", notch=9):
    """A feather along the line L, root first: a pale shaft and two vanes of barbs that lean toward the tip, with a split here and there."""
    L, T = _ends(L, 30)
    n = len(L)
    w.part = part + " shaft"
    w.rod(L, 13, 11, 30, shaft, normal=face, taper=lambda t: 1.2 - 0.85 * t, fill=0.95)
    w.part = part
    for i in range(2, n - 1):
        t = i / (n - 1)
        out = wide * min(1, 5 * (t - 0.06)) * (1 - max(0, (t - 0.72) / 0.28) ** 2) ** 0.5
        f = W.unit(face - T[i] * (face @ T[i]))
        s = np.cross(T[i], f)
        for m in (-1, 1):
            if (i + 4 * (m > 0)) % notch == 0 or out < 16:
                continue
            reach = out * (1.0 if m > 0 else 0.72)
            d = W.unit(s * m + T[i] * 0.55)
            k = 2 if reach > 62 else 1
            for h in range(k):
                c = L[i] + d * (9 + reach * (h + 0.5) / k) - f * (0.10 * reach * ((h + 0.5) / k) ** 2)
                w.plate(c, W.unit(f + d * 0.2 * (h + 0.5) / k), d, (24, 5, reach / k * 0.95), vane)


def pondweed(w, L, stem, needle, tip=W.BLUE, size=1.0, part="weed"):
    """A stem along L with a whorl of forked needles at every joint."""
    L, T = _ends(L, 29)
    w.part = part + " stem"
    w.rod(L, 13 * size, 13 * size, 29, stem, fill=0.94)
    w.part = part
    for j in range(1, len(L) - 1, 3):
        a, b = W.tangent_pair(T[j])
        near = size * (1 - 0.5 * j / len(L))
        for m in range(7):
            q = math.tau * (m + 0.5 * (j % 2)) / 7
            o = a * math.cos(q) + b * math.sin(q)
            v = np.cross(T[j], o)
            e = W.unit(o + T[j] * 0.45)
            w.plate(L[j] + e * (12 + 26 * near), v, e, (8, 8, 46 * near), needle)
            for f in (-1, 1):
                h = W.unit(e + v * 0.42 * f + T[j] * 0.35)
                w.plate(L[j] + e * (12 + 53 * near) + h * 23 * near, v, h, (6, 6, 40 * near), tip if (j // 3) % 4 == 0 else needle)


def eddy(w, c, axis, size, one, two, tall=60.0, turn=0.0, part="eddy"):
    """A small whirl: two winds wound into each other round an open eye."""
    x, y = W.tangent_pair(axis)
    w.part = part
    for g, dom in ((0, one), (1, two)):
        P = []
        for s in np.linspace(0, 1, 40):
            a = turn + math.pi * g + 4.6 * s
            P.append(c + (x * math.cos(a) + y * math.sin(a)) * size * (0.24 + 0.76 * s ** 1.15))
        w.rod(np.array(P), tall, 8, 34, dom, normal=lambda p: W.unit((p - c) - axis * ((p - c) @ axis)), taper=lambda t: 1.0 - 0.45 * t, fill=0.94)


def page(w, c, normal, up, wide, tall, ink, paper=W.BLUE, bend=0.5, lines=7, part="page", seed=0):
    """A sheet of paper turning over in the air, bent round one axis, with lines of print on it."""
    up = W.unit(up - normal * (up @ normal))
    s = np.cross(up, normal)
    rng = np.random.default_rng(seed)
    at = lambda u, v, lift=0.0: c + s * u * wide / 2 + up * v * tall / 2 - normal * (bend * tall * 0.30 * v * v - lift)
    m, n = 3, 6
    for j in range(n):
        v0, v1 = -1 + 2 * j / n, -1 + 2 * (j + 1) / n
        for i in range(m):
            u = -1 + 2 * (i + 0.5) / m
            a, b = at(u, v0), at(u, v1)
            f = W.unit(b - a)
            w.part = part
            w.plate((a + b) / 2, np.cross(s, f) if np.cross(s, f) @ normal > 0 else -np.cross(s, f), f, (wide / m * 0.95, 4, np.linalg.norm(b - a) * 0.94), paper)
    w.part = part + " print"
    for j in range(lines):
        v = 0.78 - 1.56 * j / (lines - 1)
        end = 0.82 if j % 4 != 3 else 0.1
        u = -0.82
        while u < end:
            word = rng.uniform(0.16, 0.42)
            if u + word > end + 0.1:
                break
            f = W.unit(at(0, v + 0.02) - at(0, v - 0.02))
            nn = np.cross(s, f)
            nn = nn if nn @ normal > 0 else -nn
            w.plate(at(u + word / 2, v) + nn * 9, nn, s, (tall / lines * 0.42, 6, word * wide / 2 * 0.95), ink)
            u += word + 0.09


def waveform(w, L, up, loud, dom, line=W.BLUE, tall=80.0, step=17.0, part="sound"):
    """Sound as it is drawn: upright bars along the line L, as tall as `loud(i)` (0 to 1), on one thin thread."""
    L, T = _ends(L, step)
    for i in range(1, len(L) - 1):
        u = up(L[i]) if callable(up) else up
        u = W.unit(u - T[i] * (u @ T[i]))
        h = 9 + tall * abs(loud(i))
        w.part = part
        w.plate(L[i], np.cross(T[i], u), u, (step * 0.52, 7, h), dom)


def bough(w, L, bark, leaf, turned, wide=20.0, part="bough", seed=0):
    """A bough along L with leaves on short stalks either side, each leaf two halves folded on its rib. `turned` is the colour of one in five."""
    L, T = _ends(L, 46)
    rng = np.random.default_rng(seed)
    w.part = part
    w.rod(L, wide, wide * 0.8, 46, bark, fill=0.94, taper=lambda t: 1.2 - 0.85 * t)
    w.part = part + " leaf"
    for i in range(1, len(L)):
        a, b = W.tangent_pair(T[i])
        for q in range(2):
            o = 2.4 * i + math.pi * q
            out = W.unit((a * math.cos(o) + b * math.sin(o)) + T[i] * 0.5)
            s = W.unit(np.cross(out, rng.normal(size=3)))
            n = np.cross(s, out)
            size = rng.uniform(50, 78)
            dom = turned if rng.random() < 0.2 else leaf
            for m in (-1, 1):
                w.plate(L[i] + out * (18 + size / 2) + s * m * size * 0.20 + n * size * 0.05, W.unit(n - s * m * 0.45), W.unit(out - s * m * 0.16), (size * 0.32, 6, size), dom)


def fish(w, c, ahead, up, size, body, fin):
    """A small fish: two flanks, a brow, a forked tail."""
    s = W.unit(np.cross(up, ahead))
    up = np.cross(ahead, s)
    for m in (-1, 1):
        w.plate(c + s * m * size * 0.10, W.unit(s * m + ahead * 0.05), ahead, (size * 0.40, 6, size * 0.62), body)
        w.plate(c - ahead * size * 0.56 + up * m * size * 0.17, s, W.unit(-ahead + up * m * 0.8), (size * 0.15, 5, size * 0.40), fin)
    w.plate(c + ahead * size * 0.44, up, ahead, (size * 0.17, size * 0.25, size * 0.20), fin)


def shoal(w, L, size, body, fin, across=46.0, every=62.0, part="shoal", seed=0):
    """Fish in file along L, three or four abreast, the whole file swaying together."""
    L, T = _ends(L, every)
    rng = np.random.default_rng(seed)
    w.part = part
    for i in range(len(L)):
        a, b = W.tangent_pair(L[i])
        for q in range(3):
            o = math.tau * q / 3 + 0.8 * i
            fish(w, L[i] + (a * math.cos(o) + b * math.sin(o)) * across + T[i] * rng.uniform(-16, 16), T[i], W.unit(L[i]), size * rng.uniform(0.75, 1.15), body, fin)


def scale(w, L, dom, tick, wide=13.0, part="scale"):
    """A graduated arc, as on an instrument: a thin band along L with a long mark across it at every fifth and a short one on one side between."""
    L, T = _ends(L, 34)
    w.part = part
    w.rod(L, wide, 7, 34, dom, normal=W.unit, fill=0.95)
    w.part = part + " mark"
    for i in range(1, len(L) - 1):
        r = W.unit(L[i])
        s = np.cross(T[i], r)
        h = 44 if i % 5 == 0 else 15
        for m in (-1, 1) if i % 5 == 0 else (1,):
            w.plate(L[i] + s * m * (wide / 2 + 6 + h / 2), r, s, (7, 7, h), tick)


def gull(w, c, ahead, up, size, wing, tip):
    s = W.unit(np.cross(up, ahead))
    up = np.cross(ahead, s)
    w.plate(c, up, ahead, (size * 0.16, size * 0.13, size * 0.62), wing)
    for m in (-1, 1):
        a = W.unit(s * m + up * 0.45 - ahead * 0.05)
        b = W.unit(s * m - up * 0.12 - ahead * 0.45)
        w.plate(c + a * size * 0.36, W.unit(up - s * m * 0.45), a, (size * 0.26, 6, size * 0.52), wing)
        k = c + a * size * 0.64
        w.plate(k + b * size * 0.32, W.unit(up + s * m * 0.12), b, (size * 0.17, 6, size * 0.60), tip)


def swell(w, L, up, dom, crest, rows=4, high=20.0, long=230.0, part="swell"):
    """A road of water along L: `rows` strips side by side that rise and fall together, white where they peak."""
    L, T = _ends(L, 36)
    for i in range(len(L) - 1):
        u = W.unit(up(L[i]))
        s = W.unit(np.cross(T[i], u))
        for q in range(rows):
            f = lambda j: math.tau * j * 36 / long + 0.7 * q
            y0, y1 = high * math.sin(f(i)), high * math.sin(f(i + 1))
            o = s * (q - (rows - 1) / 2) * 34
            A, B_ = L[i] + o + u * y0, L[i + 1] + o + u * y1
            t = W.unit(B_ - A)
            w.part = part
            w.plate((A + B_) / 2, np.cross(t, s), t, (30, 6, np.linalg.norm(B_ - A) * 0.94), crest if y0 > high * 0.72 else dom)


def flake(w, c, n, size, dom, tip=W.BLUE, turn=0.0, branch=(0.45, 0.72)):
    """A snowflake: six arms, two pairs of side needles on each, and a hexagon at the heart."""
    x, y = W.tangent_pair(n)
    for k in range(6):
        a = turn + math.tau * k / 6
        g, s = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
        w.plate(c + g * size * 0.60, n, g, (size * 0.10, 8, size * 0.76), dom)
        w.plate(c + (g * 0.866 + s * 0.5) * size * 0.17, n, W.unit(s * 0.866 - g * 0.5), (size * 0.09, 8, size * 0.15), tip)
        for t, h in zip(branch, (0.30, 0.20)):
            for m in (-1, 1):
                d = W.unit(g * 0.5 + s * m * 0.866)
                w.plate(c + g * size * t + d * size * (0.08 + h / 2), n, d, (size * 0.075, 7, size * h), tip)


def card(w, c, n, up, size, pip, sort=0, bend=0.3):
    """A playing card on its way down: a pale face a little bent, and three pips on either side, in the shape of its suit."""
    up = W.unit(up - n * (up @ n))
    s = np.cross(up, n)
    at = lambda u, v: c + s * u * size * 0.5 + up * v * size * 0.72 - n * bend * size * 0.45 * v * v
    for j in range(4):
        for i in range(2):
            a, b = at(i - 0.5, -1 + j / 2), at(i - 0.5, -0.5 + j / 2)
            f = W.unit(b - a)
            w.plate((a + b) / 2, np.cross(s, f), f, (size * 0.47, 5, np.linalg.norm(b - a) * 0.95), W.BLUE)
    for v in (-0.62, 0.0, 0.62):
        f = W.unit(at(0, v + 0.02) - at(0, v - 0.02))
        nn = np.cross(s, f)
        for m in (-1, 1):
            p = at(0, v) + nn * m * 10
            if sort % 2:                                                     # a diamond is one square on its corner, a club or a heart three squares
                w.plate(p, nn, W.unit(f + s), (size * 0.24, 7, size * 0.24), pip)
            else:
                for g in (f * 0.12, (s * 0.12 - f * 0.08), (-s * 0.12 - f * 0.08)):
                    w.plate(p + g * size, nn, f, (size * 0.18, 7, size * 0.18), pip)


def burst(w, c, size, dom, tip=W.BLUE, arms=34, fall=None, seed=0):
    """A firework a second after: arms of sparks flung out of one place, breaking up and starting to fall."""
    fall = W.unit(-c) if fall is None else fall
    for k, d in enumerate(W.fibonacci(arms)):
        for t in (0.30, 0.50, 0.70, 0.88, 1.04):
            p = c + d * size * t + fall * size * 0.26 * t ** 2.4
            g = W.unit(d + fall * 0.62 * t ** 1.4)
            w.plate(p, W.tangent_pair(g)[0], g, (size * (0.075 - 0.030 * t), 8, size * 0.145), tip if t > 1 else dom)


def lantern(w, c, up, R, dom, trim):
    """A paper lantern: ribs round a bellied skin, a cap, a foot and a tassel."""
    x, y = W.tangent_pair(up)
    for q, h in enumerate((-0.60, 0.0, 0.60)):
        r = R * math.sqrt(1 - 0.62 * h * h)
        for k in range(9):
            a = math.tau * (k + 0.5 * (q % 2)) / 9
            o = x * math.cos(a) + y * math.sin(a)
            w.plate(c + o * r + up * h * R, W.unit(o + up * h * 0.75), W.unit(up - o * h * 0.75), (math.tau * r / 9 * 0.88, 7, R * 0.56), dom)
    for m in (-1, 1):
        w.ring(c + up * m * R * 1.0, up, R * 0.50, R * 0.17, 9, 8, trim, face="out", fill=0.93)
    for k in range(3):
        w.plate(c - up * R * (1.32 + 0.34 * k), x if k % 2 else y, up, (R * 0.16, R * 0.16, R * 0.30), trim)


def punched(w, L, up, wide, dom, edge=W.BLUE, seed=0):
    """A strip of card with a tune punched in it: five tracks, and a hole wherever a tooth is to sound."""
    L, T = _ends(L, 34)
    rng = np.random.default_rng(seed)
    for i in range(len(L) - 1):
        t = W.unit(L[i + 1] - L[i])
        s = W.unit(np.cross(t, up(L[i])))
        n = np.cross(s, t)
        m = (L[i] + L[i + 1]) / 2
        for q in range(5):
            if 0 < i < len(L) - 2 and rng.random() < 0.30:
                continue
            w.plate(m + s * (q - 2) * wide / 5, n, t, (wide / 5 * 0.90, 6, np.linalg.norm(L[i + 1] - L[i]) * 0.92), dom)
        for g in (-1, 1):
            w.plate(m + s * g * (wide / 2 + 8), n, t, (9, 14, np.linalg.norm(L[i + 1] - L[i]) * 0.94), edge)


def seagrass(w, c, up, way, tall, dom, turned, seed=0, blades=6):
    """A tuft of long flat leaves from one root, all laid over by the same water."""
    rng = np.random.default_rng(seed)
    x, y = W.tangent_pair(up)
    for k in range(blades):
        a = math.tau * k / blades + rng.uniform(-0.3, 0.3)
        o = x * math.cos(a) + y * math.sin(a)
        h = tall * rng.uniform(0.62, 1.0)
        P = [c + o * (12 + 60 * t) + up * h * t * (1 - 0.18 * t) + way * h * (0.42 * t * t + 0.07 * math.sin(6 * t + k)) for t in np.linspace(0, 1, 10)]
        w.rod(np.array(P), 25, 6, 38, turned if k % 3 == 2 else dom, normal=W.unit(o * 0.6 + way), taper=lambda t: 1.1 - 0.75 * t ** 2, fill=0.94)


def bubbles(w, L, size, dom, rim=W.BLUE):
    """Air going up along L, each bubble bigger than the one below and flattened like a cap."""
    L, T = _ends(L, 20)
    s, i = 0.0, 0
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    while s < run[-1]:
        t = s / run[-1]
        R = size * (0.35 + 0.65 * t)
        j = int(np.searchsorted(run, s))
        z = T[min(j, len(T) - 1)]
        x, y = W.tangent_pair(z)
        c = L[min(j, len(L) - 1)] + (x * math.cos(2.4 * i) + y * math.sin(2.4 * i)) * size * 0.45
        w.ring(c, z, R, R * 0.24, 7, 9, rim, face="out", fill=0.92)
        w.ring(c + z * R * 0.36, W.unit(z), R * 0.74, R * 0.46, 7, 7, dom, face="axis", fill=0.84)
        s += 2.9 * R + 14
        i += 1


def meteor(w, L, wide, dom, head=W.BLUE):
    """A streak along L, broken where it burned unevenly, brightest and widest at the end."""
    L, T = _ends(L, 44)
    n = len(L) - 1
    for i in range(n):
        t = (i + 1) / n
        g = W.unit(L[i + 1] - L[i])
        w.plate((L[i] + L[i + 1]) / 2, W.unit(L[i]), g, (wide * (0.25 + 0.75 * t), 8, 44 * (0.80 + 0.15 * t)), dom)
    x, y = W.tangent_pair(T[-1])
    for k in range(5):
        o = x * math.cos(math.tau * k / 5) + y * math.sin(math.tau * k / 5)
        w.plate(L[-1] + T[-1] * wide * 0.75 + o * wide * 0.62, W.unit(o + T[-1] * 0.7), W.unit(T[-1] - o * 0.7), (wide * 0.70, 9, wide * 1.2), head)


def cloud(w, c, up, size, dom, under=W.BLUE, seed=0):
    """A fair weather cloud: five or six heaped domes over one flat foot."""
    rng = np.random.default_rng(seed)
    x, y = W.tangent_pair(up)
    a = rng.uniform(0, math.tau)
    x, y = x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a)
    lumps = [(np.zeros(3), 0.50)] + [(x * s * size * rng.uniform(0.48, 0.62) + y * size * rng.uniform(-0.12, 0.12), rng.uniform(0.32, 0.40)) for s in (-1, 1)]
    lumps += [(x * s * size * 0.98, rng.uniform(0.20, 0.26)) for s in (-1, 1)] + [(y * s * size * 0.40 + x * size * rng.uniform(-0.2, 0.2), 0.30) for s in (-1, 1)]
    for i, (o, r) in enumerate(lumps):
        r *= size
        for h, m in ((0.16, 11), (0.55, 9), (0.88, 5)):
            q = r * math.sqrt(1 - h * h)
            n = max(int(m * (0.6 + 0.8 * r / size)), 5)
            for k in range(n):
                b = math.tau * (k + 0.5 * (h > 0.5)) / n
                g = x * math.cos(b) + y * math.sin(b)
                p = o + g * q + up * r * h
                if any(np.linalg.norm(p - o2) < r2 * size * 0.96 for j, (o2, r2) in enumerate(lumps) if j != i):
                    continue
                face = W.unit(g * math.sqrt(1 - h * h) + up * h)
                w.plate(c + p, face, np.cross(up, g), (r * 0.42, 9, math.tau * q / n * 0.93), under if h < 0.3 else dom)


def sugar(w, c, n, R, dom):
    x, y = W.tangent_pair(n)
    for f, g in ((n, x), (x, y), (y, n)):
        for m in (-1, 1):
            w.plate(c + f * m * R * 0.86, f, g, (R * 1.5, R * 0.16, R * 1.5), dom)


def biscuit(w, c, n, R, dom, jam):
    """Two scalloped rounds with jam between, and a window cut in the top one."""
    x, y = W.tangent_pair(n)
    for m, lo in ((-1, 0.0), (1, 0.42)):
        w.ring(c + n * m * R * 0.20, n, R * 0.72, R * 0.40, 10, 14, dom, face="axis", fill=0.94)
        w.ring(c + n * m * R * 0.20, n, R * 1.03, R * 0.17, 10, 16, dom, face="axis", fill=0.72)
        if not lo:
            w.ring(c + n * m * R * 0.20, n, R * 0.30, R * 0.36, 10, 7, dom, face="axis", fill=0.9)
    w.ring(c, n, R * 0.62, R * 0.62, 9, 11, jam, face="axis", fill=0.92)


def kite(w, c, n, up, size, one, two, seed=0):
    """A diamond of four panes on two sticks, and a long tail tied with bows."""
    up = W.unit(up - n * (up @ n))
    s = np.cross(up, n)
    for a, b in ((0.0, 1), (0.0, -1)):
        for h0, h1, dom in ((0.05, 0.60, one if b > 0 else two), (-1.0, -0.05, two if b > 0 else one)):
            for q in range(3):
                t = (q + 0.5) / 3
                h = h0 + (h1 - h0) * t
                wide = 0.62 * (1 - (h / 0.62 if h > 0 else -h / 1.02))
                w.plate(c + up * h * size + s * b * wide * size * 0.52, W.unit(n - s * b * 0.24), up, (max(wide * size * 0.92, 6), 6, abs(h1 - h0) * size / 3 * 0.92), dom)
    P = [c - up * size * (1.05 + 1.9 * t) + s * size * 0.32 * math.sin(7 * t + seed) * t ** 0.5 + n * size * 0.25 * math.cos(5 * t + seed) * t for t in np.linspace(0, 1, 22)]
    w.rod(np.array(P), size * 0.05, size * 0.05, size * 0.21, W.BLUE, fill=0.94)
    for k in range(4, 22, 4):
        for m in (-1, 1):
            w.plate(P[k] + s * m * size * 0.12, n, W.unit(s * m + up * 0.35), (size * 0.12, 6, size * 0.17), one if k % 8 else two)


def drop(w, c, fall, R, dom, shine=W.BLUE):
    """A drop on its way: round below, drawn to a point above, and a short bright line where it has been."""
    fall = W.unit(fall)
    x, y = W.tangent_pair(fall)
    for h, r, n, lean in ((0.70, 0.62, 7, 0.9), (0.05, 0.98, 9, 0.05), (-0.70, 0.74, 7, -0.45), (-1.45, 0.36, 5, -0.42)):
        for k in range(n):
            a = math.tau * k / n + h
            o = x * math.cos(a) + y * math.sin(a)
            nn = W.unit(o + fall * lean)
            w.plate(c + fall * h * R + o * r * R, nn, W.unit(fall - nn * (fall @ nn)), (math.tau * r * R / n * 0.88, R * 0.12, R * 0.66), dom)
    w.plate(c - fall * R * 3.0, x, fall, (R * 0.16, R * 0.16, R * 1.6), shine)


def marble(w, c, n, R, twist, glass=W.BLUE):
    """A glass marble: three thin hoops for the glass, and a twist of coloured ribbon inside."""
    x, y = W.tangent_pair(n)
    for a in (n, W.unit(x * 0.86 + n * 0.5), W.unit(-x * 0.43 + y * 0.75 + n * 0.5)):
        w.ring(c, a, R, R * 0.12, R * 0.05, 20, glass, face="out", fill=0.96)
    for m in range(3):
        for i in range(9):
            t = -0.8 + 1.6 * (i + 0.5) / 9
            a = math.tau * m / 3 + 2.0 * t
            r = R * 0.66 * math.sqrt(1 - t * t)
            o = x * math.cos(a) + y * math.sin(a)
            s = np.cross(n, o)
            w.plate(c + n * t * R * 0.86 + o * r * 0.56, W.unit(s - n * 0.3), W.unit(n + s * 0.35), (r * 0.80, 7, R * 0.165), twist)


def camel(w, c, ahead, up, size, dom, load, step=0.0):
    """One of a train: a barrel, a hump under its load, a long neck carried in front, and legs in mid stride."""
    ahead = W.unit(ahead - up * (ahead @ up))
    s = np.cross(up, ahead)
    at = lambda f, h, b=0.0: c + (ahead * f + up * h + s * b) * size
    bar = lambda p, q, wide, dom_: w.plate((p + q) / 2, s, W.unit(q - p), (wide * size, wide * size * 0.8, np.linalg.norm(q - p) * 0.94), dom_)
    for m in (-1, 1):
        w.plate(at(0, 0, 0.13 * m), W.unit(s * m + up * 0.2), ahead, (0.34 * size, 0.05 * size, 0.78 * size), dom)
        w.plate(at(0.02, 0.05, 0.25 * m), W.unit(s * m + up * 0.1), ahead, (0.36 * size, 0.12 * size, 0.34 * size), load)
        for f, ph in ((0.32, 0), (-0.32, 1.8)):
            k = 0.16 * math.sin(step + ph + (math.pi if m > 0 else 0))
            bar(at(f, -0.20, 0.11 * m), at(f + k * 0.5, -0.50, 0.11 * m), 0.10, dom)
            bar(at(f + k * 0.5, -0.50, 0.11 * m), at(f + k, -0.86, 0.11 * m), 0.075, dom)
    w.plate(at(0.0, 0.27), up, ahead, (0.24 * size, 0.16 * size, 0.30 * size), dom)
    w.plate(at(0.0, 0.39), up, ahead, (0.14 * size, 0.10 * size, 0.16 * size), load)
    bar(at(0.41, 0.06), at(0.60, 0.00), 0.13, dom)
    bar(at(0.60, 0.00), at(0.74, 0.36), 0.10, dom)
    bar(at(0.71, 0.42), at(0.98, 0.36), 0.12, dom)
    bar(at(-0.42, 0.06), at(-0.50, -0.22), 0.035, dom)


def reed(w, L, leaf, head, wide=17.0, seed=0):
    """A bulrush: a round stem, blades that leave it low and arch over, and the brown velvet head with a spike on top."""
    n = len(L)
    w.part = "reed"
    w.rod(L, wide, wide * 0.8, 34, W.BLUE, normal=W.unit, taper=lambda t: 1.1 - 0.5 * t, fill=0.92)
    for k in range(4):
        i = int(n * (0.06 + 0.13 * k))
        g = W.unit(L[min(i + 1, n - 1)] - L[i])
        x, y = W.tangent_pair(g)
        a = 2.4 * k + seed
        o = x * math.cos(a) + y * math.sin(a)
        P, p, d = [], L[i] + o * wide, W.unit(g + o * 0.35)
        for q in range(11):
            P.append(p)
            d = W.unit(d + o * 0.05 - g * 0.013 * q)
            p = p + d * 31
        w.rod(np.array(P), wide * 1.5, 6, 32, leaf, normal=np.cross(g, o), taper=lambda t: 1.1 - 0.85 * t, fill=0.93)
    a, b = int(n * 0.76), int(n * 0.93)
    w.part = "reed head"
    for i in range(a, b):
        g = W.unit(L[i + 1] - L[i - 1])
        x, y = W.tangent_pair(g)
        r = 25 * math.sin(math.pi * (i - a + 0.9) / (b - a + 0.8)) ** 0.35
        for j in range(7):
            f = math.tau * (j + 0.5 * (i % 2)) / 7
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(L[i] + o * r, o, g, (math.tau * r / 7 * 0.88, 9, np.linalg.norm(L[i + 1] - L[i]) * 0.9), head)


def parasol(w, c, up, R, one, two, seed=0):
    """A paper parasol, open: eight ribs, cloth in two colours sagging between them, a fringe, and a crook to the handle."""
    x, y = W.tangent_pair(up)
    at = lambda t, f: c + (x * math.cos(f) + y * math.sin(f)) * R * math.sin(1.15 * t) / math.sin(1.15) + up * R * 0.95 * (math.cos(1.15 * t) - math.cos(1.15))
    w.part = "parasol"
    rows = 5
    for k in range(8):
        for i in range(rows):
            t = (i + 0.75) / (rows + 0.25)
            m = 1 if i < 2 else 2
            for j in range(m):
                f = math.tau * (k + (j + 0.5) / m) / 8 + seed
                p, q = at(t, f), at(t + 0.02, f)
                g, s = W.unit(q - p), W.unit(at(t, f + 0.01) - p)
                w.plate(p - up * 5 * (m - 1), np.cross(s, g), g, (np.linalg.norm(at(t, f + math.pi / 8 / m) - at(t, f - math.pi / 8 / m)) * 0.86, 6, R * 1.15 / rows * 0.88), one if k % 2 else two)
        f = math.tau * k / 8 + seed
        e = at(1.0, f + math.pi / 8)
        w.plate(e - up * 15, W.unit(e - c), up, (12, 5, 24), W.BLUE)
    w.part = "parasol stick"
    H = [c + up * (R * 0.52 - 21 * i) for i in range(int(R * 1.75 / 21))]
    o = x * math.cos(seed) + y * math.sin(seed)
    H += [H[-1] + o * 24 * (1 - math.cos(a)) - up * 24 * math.sin(a) for a in np.linspace(0.4, 3.0, 6)]
    w.rod(np.array(H), 9, 9, 22, W.BLUE, normal=y, fill=0.93)


def ink(w, L, dom, thin=W.BLUE, wide=70.0, seed=0):
    """A squirt of ink that has begun to spread: a rope of it, curling off to either side into hooks that curl again."""
    n = len(L)
    w.part = "ink"
    w.rod(L, 26, 17, 30, dom, normal=W.unit, taper=lambda t: 1.2 - 0.9 * t, fill=0.92)
    for i in range(3, n - 2, 3):
        t = i / n
        g = W.unit(L[i + 1] - L[i - 1])
        x, y = W.tangent_pair(g)
        a = 1.9 * i + seed
        o = x * math.cos(a) + y * math.sin(a)
        size = wide * (0.45 + 0.75 * math.sin(math.pi * min(1, 1.15 * t)))
        P, p, d = [], L[i] + o * 14, W.unit(o + g * 0.7)
        s = np.cross(g, o)
        for q in range(15):
            P.append(p)
            turn = 0.12 + 0.036 * q
            d = W.unit(d * math.cos(turn) + np.cross(s, d) * math.sin(turn))
            p = p + d * size * 0.30 * (1 - 0.045 * q)
        w.rod(np.array(P), 19, 10, 22, dom if i % 2 else thin, normal=s, taper=lambda u: 1.1 - 0.75 * u, fill=0.92)


def clock(w, c, face, up, size, case, hand, tick=W.BLUE, seed=0):
    """A chess clock: one box, two faces, a button over each, and one of the buttons down."""
    face = W.unit(face)
    up = W.unit(up - face * (up @ face))
    s = np.cross(up, face)
    w.part = "clock"
    for z in (-1, 1):                                                        # front and back, as frames round the two dials
        for m in (-1, 1):
            w.ring(c + s * m * size * 0.50 + face * z * size * 0.20, face, size * 0.40, size * 0.13, size * 0.05, 14, tick, face="axis")
            w.plate(c + s * m * size * 0.96 + face * z * size * 0.20, face, up, (size * 0.10, size * 0.06, size * 0.96), case)
        for u in (-1, 1):
            for q in range(4):
                w.plate(c + up * u * size * 0.50 + s * size * (-0.72 + 0.48 * q) + face * z * size * 0.20, face, s, (size * 0.12, size * 0.06, size * 0.45), case)
    for u in (-1, 1):
        for q in range(4):
            w.plate(c + up * u * size * 0.60 + s * size * (-0.75 + 0.50 * q), up, s, (size * 0.36, size * 0.05, size * 0.46), case)
    for m in (-1, 1):
        w.plate(c + s * m * size * 1.05, s, up, (size * 0.36, size * 0.05, size * 1.0), case)
        w.plate(c + s * m * size * 0.50 + up * size * (0.76 if (m > 0) == bool(seed % 2) else 0.69), up, s, (size * 0.17, size * 0.11, size * 0.26), hand)
        o = c + s * m * size * 0.50 + face * size * 0.17
        for a, long, fat in ((0.9 * seed + m, 0.30, 0.055), (2.6 * seed - m, 0.20, 0.075)):
            d = up * math.cos(a) + s * math.sin(a)
            w.plate(o + d * size * long * 0.5, face, d, (size * fat, size * 0.05, size * long), hand)


def bell(w, c, up, swing, size, dom, clapper, sound=W.BLUE):
    """A bell caught at the top of its swing, mouth out, with its clapper against the lip and the sound just leaving it."""
    a = W.unit(-up + swing)
    x, y = W.tangent_pair(a)
    for h, r, long, lean in ((-0.42, 0.24, 0.20, 0.9), (-0.22, 0.34, 0.26, 0.25), (0.06, 0.39, 0.28, 0.12), (0.34, 0.47, 0.28, 0.35), (0.56, 0.62, 0.20, 0.75)):
        n = max(7, int(math.tau * r * size / 34))
        w.part = "bell"
        for j in range(n):
            f = math.tau * j / n
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(c + a * h * size + o * r * size, W.unit(o - a * lean), W.unit(a + o * lean), (math.tau * r * size / n * 0.88, 9, long * size * 0.95), dom)
    s = W.unit(swing - a * (swing @ a)) if abs(W.unit(swing) @ a) < 0.99 else x
    w.part = "clapper"
    w.rod([c - a * size * 0.25, c + a * size * 0.25 + s * size * 0.18, c + a * size * 0.62 + s * size * 0.40], 13, 13, 30, clapper, normal=y)
    w.part = "peal"
    for k in (1, 2):
        for j in range(5 + 2 * k):
            f = (j - (4 + 2 * k) / 2) * 0.17
            o = a * math.cos(f) + s * math.sin(f)
            w.plate(c + a * size * 0.3 + o * size * (0.75 + 0.36 * k), np.cross(o, np.cross(a, s)), np.cross(np.cross(a, s), o), (7, 26, size * 0.17 * (0.75 + 0.36 * k) * 0.8), sound)


def lilypad(w, c, up, R, dom, rim, flower=None, turn=0.0):
    """A lily pad with its notch and a turned-up edge, trailing its stalk; every so often a bud beside it."""
    x, y = W.tangent_pair(up)
    for r, n, part in ((0.22, 6, "pad"), (0.50, 11, "pad"), (0.79, 17, "pad"), (0.98, 21, "pad rim")):
        for j in range(n):
            f = math.tau * (j + 0.5) / n
            if min(f, math.tau - f) * r < 0.17:
                continue
            o = x * math.cos(f + turn) + y * math.sin(f + turn)
            w.part = part
            lift = 0.06 * R if r > 0.9 else 0
            w.plate(c + o * R * r + up * lift, W.unit(up - o * (0.9 if r > 0.9 else 0)), o, (math.tau * R * r / n * 0.90, 7, R * (0.27 if r < 0.9 else 0.13)), rim if r > 0.9 else dom)
    w.part = "stalk"
    w.rod([c - up * (14 + 30 * i) + x * 26 * math.sin(0.55 * i + turn) for i in range(5)], 11, 10, 27, W.BLUE, normal=y, taper=lambda t: 1.1 - 0.4 * t)
    if flower:
        w.part = "bud"
        q = c + (x * math.cos(turn) + y * math.sin(turn)) * R * 0.75 + up * 26
        for j in range(7):
            f = math.tau * j / 7
            o = x * math.cos(f) + y * math.sin(f)
            w.plate(q + o * 24 + up * 14, W.unit(o - up * 0.5), W.unit(up + o * 0.5), (18, 7, 58), flower)


def maple(w, c, n, up, R, dom, vein=W.BLUE):
    """A maple leaf coming down: five points, a vein up each, and the stalk it let go by."""
    up = W.unit(up - n * (up @ n))
    s = np.cross(n, up)
    w.part = "maple leaf"
    for a, long, fat in ((0.0, 1.0, 0.40), (0.95, 0.86, 0.36), (-0.95, 0.86, 0.36), (1.95, 0.55, 0.26), (-1.95, 0.55, 0.26)):
        d = up * math.cos(a) + s * math.sin(a)
        e = np.cross(n, d)
        w.plate(c + d * R * (0.12 + long / 2), n, d, (R * 0.045, 9, R * long * 0.94), vein)
        for m in (-1, 1):
            for t, k in ((0.40, 1.0), (0.66, 0.70), (0.90, 0.36)):           # each side of a point is three blades, clear of the vein
                w.plate(c + d * R * (0.12 + long * t) + e * m * R * (0.035 + fat * k * 0.36), W.unit(n - e * m * 0.22), W.unit(d + e * m * 0.10), (R * fat * k * 0.66, 6, R * long * 0.23), dom)
    w.rod([c - up * R * 0.10, c - up * R * 0.40 + s * R * 0.05, c - up * R * 0.72 + s * R * 0.17], 8, 8, 24, vein, normal=n)


def moth(w, c, ahead, up, size, wing, body, beat=0.4):
    """A moth, broad in the wing, with a spot on each, and feelers like combs."""
    up = W.unit(up - ahead * (up @ ahead))
    s = np.cross(up, ahead)
    w.part = "moth body"
    for i in range(6):
        w.ring(c + ahead * size * (0.26 - 0.14 * i), ahead, size * (0.05, 0.085, 0.09, 0.07, 0.055, 0.035)[i], size * 0.12, 7, 6, body, face="out")
    w.part = "moth"
    for m in (-1, 1):
        d = W.unit(s * m * math.cos(beat) + up * math.sin(beat))
        n = W.unit(np.cross(ahead, d))
        for sweep, long, wide, k in ((0.42, 0.92, 0.17, 5), (-0.55, 0.62, 0.17, 4)):
            for i in range(k):
                a = sweep + (i - (k - 1) / 2) * 0.24
                e = W.unit(d * math.cos(a) + ahead * math.sin(a))
                long_ = long * (1 - 0.10 * abs(i - k + 1.5)) if sweep > 0 else long
                for t in (0.30, 0.60, 0.88):
                    w.plate(c + e * size * (0.10 + long_ * t), n, e, (size * wide * (0.45 + 0.85 * t), 6, size * long_ * 0.27), wing if not (t == 0.60 and i == k // 2) else W.BLUE)
        b = c + ahead * size * 0.34 + s * m * size * 0.05
        w.rod([b, b + W.unit(ahead + s * m * 0.7) * size * 0.20, b + W.unit(ahead + s * m * 1.0) * size * 0.42], size * 0.06, 5, size * 0.09, body, normal=up, taper=lambda t: 1.2 - 0.8 * t)


def blossom(w, c, up, R, dom, cup, tip=W.BLUE):
    """Gum blossom: a wooden cup, and out of it nothing but threads, each with a bead on the end."""
    x, y = W.tangent_pair(up)
    w.part = "gum cup"
    for h, r, lean in ((-0.34, 0.17, 0.7), (-0.12, 0.27, 0.2)):
        w.ring(c + up * h * R, up, r * R, R * 0.22, 8, 8, cup, face="out")
    w.part = "gum blossom"
    for k in range(26):
        t = (k + 0.5) / 26
        a, b = 2.39996 * k, 1.35 * math.sqrt(t)
        d = up * math.cos(b) + (x * math.cos(a) + y * math.sin(a)) * math.sin(b)
        w.plate(c + (x * math.cos(a) + y * math.sin(a)) * R * 0.20 * math.sqrt(t) + d * R * 0.55, W.tangent_pair(d)[0], d, (8, 8, R * 0.82), dom)
        w.plate(c + (x * math.cos(a) + y * math.sin(a)) * R * 0.20 * math.sqrt(t) + d * R * 1.04, d, W.tangent_pair(d)[0], (15, 11, 15), tip)
