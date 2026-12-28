"""What a story leaves in its open AIR, so that a cell with one great thing on top of its world is not bare on every other side.

    air.fill(w, "hat", "washing", hues=(a, b, c), shots=SHOTS, seed=n)

`richness.py` flies round the whole core. A cell whose subject stands at the top of the world leaves two views in three with nearly
nothing in them. `fill` finds the emptiest places (`setting.Empty`), hangs a big plain THING of the story in each, and threads two or
three long WAYS between them (a road, a line of washing, a train). Choose the thing from the cell's own first line. The things are
drawn large and in few prisms: they are for flying past, and the subject keeps the detail.

THINGS and WAYS below are the lists. A new one is a function `(k, a, b, c, i)` on a `Kit`, which lays plates and hoops in the frame of
the thing itself (x to its right, y ahead, z up, all in units of its size).
"""
from __future__ import annotations

import math

import numpy as np

import setting
import world as W

BLUE = W.BLUE
X, Y, Z = np.eye(3)


class Kit:
    """The frame of one thing: where it is, which way is up and ahead for it, and how big it is."""

    def __init__(self, w, at, up, ahead, size):
        self.w, self.at, self.size = w, np.asarray(at, float), size
        self.up = W.unit(up)
        self.ahead = W.unit(ahead - self.up * (ahead @ self.up))
        self.side = np.cross(self.up, self.ahead)

    def way(self, v):
        return self.side * v[0] + self.ahead * v[1] + self.up * v[2]

    def p(self, at, face, along, box, hue):
        """A plate: middle, face and long axis in the thing's own frame, (width, thickness, length) in units of its size."""
        f, g = W.unit(np.asarray(face, float)), np.asarray(along, float)
        g = W.unit(g - f * (g @ f))
        s = self.size
        self.w.plate(self.at + self.way(at) * s, self.way(f), self.way(g), (box[0] * s, max(box[1] * s, 6.0), box[2] * s), hue)

    def hoop(self, at, r, n, tall, hues, axis=Z, tilt=0.0, thick=0.12, turn=0.0, flat=1.0):
        """n plates in a ring round an axis. `tilt` leans them in to the axis at the top, `flat` squashes the ring."""
        axis = W.unit(np.asarray(axis, float))
        x = W.unit(np.cross(axis, Y if abs(axis[1]) < 0.9 else Z))
        y = np.cross(axis, x)
        for e in range(n):
            v = math.tau * (e + turn) / n
            o = x * math.cos(v) + y * math.sin(v) * flat
            q = W.unit(x * math.cos(v) * flat + y * math.sin(v))
            face = W.unit(q * math.cos(tilt) + axis * math.sin(tilt))
            up = axis * math.cos(tilt) - q * math.sin(tilt)
            self.p(np.asarray(at) + o * r, face, up, (math.tau * r / n * 0.94, thick, tall), hues[e % len(hues)])

    def rod(self, a, b, wide, hue, n=1):
        a, b = np.asarray(a, float), np.asarray(b, float)
        v = W.unit(b - a)
        f = np.cross(v, X if abs(v[0]) < 0.8 else Y)
        for i in range(n):
            self.p(a + (b - a) * (i + 0.5) / n, f, v, (wide, wide, float(np.linalg.norm(b - a)) / n * 0.95), hue)


def _ball(k, at, r, hues, rows=4, tile=0.42):
    for h in range(rows):
        q = math.pi * (h + 0.5) / rows - math.pi / 2
        k.hoop(np.asarray(at) + Z * r * math.sin(q), r * math.cos(q), max(5, round(math.tau * r * math.cos(q) / tile)), math.pi * r / rows * 0.94, hues, tilt=q, turn=0.5 * (h % 2))


# ---- things -------------------------------------------------------------------------------------------------------------------------

def cloud(k, a, b, c, i):
    setting.cloud(k.w, k.at - k.up * k.size * 0.3, k.up, k.size * 1.15, a, BLUE, i)


def gulls(k, a, b, c, i):
    for m, (x, y) in enumerate(((0, 0.5), (-0.8, -0.2), (0.8, -0.3), (-1.4, -0.9))):
        setting.gull(k.w, k.at + k.way((x, y, 0.15 * (-1) ** m)) * k.size, k.ahead, W.unit(k.up + k.side * 0.2 * (-1) ** m), k.size * 0.85, BLUE if m % 2 else a, b)


def kite(k, a, b, c, i):
    setting.kite(k.w, k.at + k.up * k.size * 0.4, W.unit(k.ahead + k.up * 0.3), k.up, k.size * 1.05, a, b, i)


def lantern(k, a, b, c, i):
    setting.lantern(k.w, k.at, k.up, k.size * 0.8, a, c)


def drop(k, a, b, c, i):
    setting.drop(k.w, k.at, -k.up, k.size * 0.6, a)


def parasol(k, a, b, c, i):
    setting.parasol(k.w, k.at, W.unit(k.up + k.side * 0.4), k.size * 0.95, a, b, i)


def flake(k, a, b, c, i):
    setting.flake(k.w, k.at, W.unit(k.ahead + k.up * 0.4), k.size, a, BLUE, 0.3 * i)


def leaf(k, a, b, c, i):
    setting.maple(k.w, k.at, W.unit(k.up + k.ahead * 0.7), k.ahead, k.size * 0.95, a)


def card(k, a, b, c, i):
    setting.card(k.w, k.at, k.ahead, W.unit(k.up + k.side * math.sin(i)), k.size, a, i % 4)


def burst(k, a, b, c, i):
    setting.burst(k.w, k.at, k.size * 1.1, a, BLUE, 22, -k.up, i)


def bell(k, a, b, c, i):
    setting.bell(k.w, k.at, k.up, k.side * 0.6 * (-1) ** i, k.size * 1.3, a, b)


def page(k, a, b, c, i):
    setting.page(k.w, k.at, W.unit(k.ahead + k.up * 0.5), k.up, k.size * 1.3, k.size * 1.7, a, seed=i)


def moth(k, a, b, c, i):
    setting.moth(k.w, k.at, k.ahead, k.up, k.size * 1.2, a, b, 0.3 + 0.3 * (i % 3))


def clock(k, a, b, c, i):
    """A pocket watch, face to you."""
    k.hoop((0, 0, 0), 0.8, 14, 0.24, (a,), axis=Y, thick=0.14)
    for e in range(12):
        v = math.tau * e / 12
        k.p((0.6 * math.sin(v), 0.02, 0.6 * math.cos(v)), Y, (math.sin(v), 0, math.cos(v)), (0.07, 0.08, 0.2 if e % 3 else 0.3), BLUE if e % 3 else b)
    for v, ln in ((0.5 * i, 0.42), (2.1 * i, 0.62)):
        k.p((ln / 2 * math.sin(v), 0.06, ln / 2 * math.cos(v)), Y, (math.sin(v), 0, math.cos(v)), (0.1, 0.08, ln), c)
    k.hoop((0, 0, 1.05), 0.16, 6, 0.1, (b,), axis=Y)


def dart(k, a, b, c, i):
    """A folded paper dart."""
    for q in (-1, 1):
        k.p((0.36 * q, -0.1, 0.12), (-0.25 * q, 0, 1), (-0.28 * q, 1, 0), (0.5, 0.06, 1.9), BLUE if q > 0 else a)
        k.p((0.06 * q, -0.1, -0.12), (q, 0, 0.2), (0, 1, 0.08), (0.42, 0.05, 1.8), a)
        k.p((0.72 * q, -0.75, 0.24), (-0.25 * q, 0, 1), Y, (0.34, 0.06, 0.55), b)


def balloon(k, a, b, c, i):
    """A hot air balloon with somebody's basket."""
    for h, (z, r, t) in enumerate(((-0.42, 0.36, -0.75), (-0.05, 0.66, -0.4), (0.34, 0.76, 0.0), (0.72, 0.6, 0.6), (0.98, 0.26, 1.2))):
        k.hoop((0, 0, z), r, 10 if h < 4 else 6, 0.42, (a, BLUE) if h % 2 else (a, b), tilt=t, turn=0.5 * (h % 2))
    for q in range(4):
        x, y = ((1, 1), (-1, 1), (1, -1), (-1, -1))[q]
        k.rod((0.24 * x, 0.24 * y, -0.62), (0.14 * x, 0.14 * y, -1.04), 0.05, BLUE)
    k.hoop((0, 0, -1.18), 0.19, 5, 0.26, (c,))


def islet(k, a, b, c, i):
    """A piece of country that has come away, with one house and one tree on it."""
    for h, (z, r, t) in enumerate(((0.0, 0.92, 0.35), (-0.3, 0.72, -0.35), (-0.62, 0.42, -0.6), (-0.9, 0.18, -0.5))):
        k.hoop((0, 0, z), r, (12, 9, 6, 4)[h], 0.36, (a, a, BLUE) if h == 0 else (b, BLUE), tilt=t, thick=0.16, turn=0.5 * (h % 2))
    k.hoop((0, 0, 0.17), 0.5, 7, 0.52, (a,), tilt=1.45)
    _house(k, (0.12, 0, 0.24), 0.46, c, b)
    k.rod((-0.42, 0.2, 0.2), (-0.42, 0.2, 0.55), 0.09, b)
    k.hoop((-0.42, 0.2, 0.66), 0.17, 5, 0.3, (a, c), tilt=0.5)


def _house(k, at, s, wall, roof):
    x, y, z = at
    for q in (-1, 1):
        k.p((x + 0.42 * q * s, y, z + 0.42 * s), X * q, Z, (0.9 * s, 0.1, 0.8 * s), wall)
        k.p((x, y + 0.46 * q * s, z + 0.42 * s), Y * q, Z, (0.78 * s, 0.1, 0.8 * s), wall if q < 0 else BLUE)
        k.p((x + 0.27 * q * s, y, z + 1.04 * s), (0.75 * q, 0, 1), Y, (0.72 * s, 0.1, 1.2 * s), roof)
    k.p((x, y + 0.54 * s, z + 0.3 * s), Y, Z, (0.26 * s, 0.06, 0.52 * s), roof)


def house(k, a, b, c, i):
    """A house on its way somewhere else, still smoking."""
    _house(k, (0, 0, -0.55), 1.15, a, b)
    k.rod((0.3, -0.25, 0.5), (0.3, -0.25, 1.0), 0.18, c)
    for g in range(4):
        k.p((0.3 - 0.16 * g, -0.45 - 0.32 * g, 1.12 + 0.1 * g), (0.2, 0.3, 1), Y, (0.18 + 0.06 * g, 0.1, 0.28), BLUE)


def boat(k, a, b, c, i):
    """A small boat with its sail up, and its own bit of wave."""
    for q in (-1, 1):
        for g in range(3):
            y = 0.52 * (g - 1)
            k.p((q * (0.3 - 0.17 * (g == 2) - 0.06 * (g == 0)), y, -0.5), (q, 0.45 * (g == 2), -0.45), (-0.3 * q * (g == 2), 1, 0), (0.36, 0.09, 0.52), a)
    k.p((0, -0.1, -0.62), Z, Y, (0.36, 0.08, 1.3), BLUE)
    k.rod((0, 0.05, -0.55), (0, 0.05, 1.0), 0.08, c, 2)
    for g in range(4):
        k.p((0, -0.1 - 0.17 * (3 - g) / 2 - 0.08, -0.22 + 0.32 * g), (1, 0.15, 0), Y, (0.3, 0.06, 0.95 - 0.23 * g), b if g % 2 else BLUE)
        if g < 3:
            k.p((0, 0.24 + 0.05 * (2 - g), -0.2 + 0.32 * g), (1, -0.15, 0), Y, (0.3, 0.06, 0.42 - 0.12 * g), b)
    for g in range(5):
        k.p((0.0, 0.5 * (g - 2), -0.86), (0, 0.4 * (-1) ** g, 1), X, (0.46, 0.09, 1.2), BLUE if g % 2 else c)


def star(k, a, b, c, i):
    """A star with five points, a little turned."""
    for e in range(5):
        v = math.tau * e / 5 + 0.2 * math.sin(i)
        o = np.array([math.sin(v), 0, math.cos(v)])
        s = np.array([math.cos(v), 0, -math.sin(v)])
        for q in (-1, 1):
            k.p(o * 0.62 + s * 0.11 * q, Y + s * 0.5 * q, o - s * 0.32 * q, (0.24, 0.12, 0.84), a if q > 0 else BLUE)
        k.p(o * 0.2, Y, s, (0.3, 0.2, 0.3), a)


def moon(k, a, b, c, i):
    """A new moon, with its nose."""
    for g in range(9):
        v = -1.9 + 3.8 * g / 8
        o = np.array([-math.cos(v), 0, math.sin(v)])
        t = np.array([math.sin(v), 0, math.cos(v)])
        wide = 0.5 * math.cos(v * 0.75) + 0.06
        for q in (-1, 1):
            k.p(o * (0.86 - wide * 0.4), Y * q + o * 0.35, t, (wide, 0.12, 0.42), a if g % 4 else BLUE)
    k.p((-0.28, 0, 0.02), Y, X, (0.16, 0.18, 0.3), c)


def hat(k, a, b, c, i):
    """A top hat, or a round one, that somebody has lost."""
    tall = 3 if i % 2 else 2
    k.hoop((0, 0, -0.34), 0.78, 13, 0.44, (a,), tilt=1.35)
    for h in range(tall):
        k.hoop((0, 0, -0.16 + 0.36 * h), 0.5 - (0.08 * h if tall == 2 else -0.02 * h), 9, 0.34, (b,) if h == 0 else (a, a, BLUE), tilt=0.0 if tall == 3 else 0.35 * h)
    k.hoop((0, 0, 0.04 + 0.36 * (tall - 1)), 0.24, 5, 0.42, (a,), tilt=1.5)


def sock(k, a, b, c, i):
    """One sock."""
    for h in range(5):
        k.hoop((0, 0.0, 0.85 - 0.3 * h), 0.27, 7, 0.28, (b,) if h in (0, 2) else (a, a, BLUE))
    for g in range(4):
        k.hoop((0, 0.16 + 0.28 * g, -0.62), 0.26 - 0.03 * (g == 3), 7, 0.27, (b,) if g == 3 else (a, a, BLUE), axis=Y)


def key(k, a, b, c, i):
    """A big door key."""
    k.hoop((0, 0, 0.72), 0.36, 10, 0.18, (a,), axis=Y, thick=0.2)
    k.rod((0, 0, 0.36), (0, 0, -1.0), 0.17, a, 4)
    k.hoop((0, 0, 0.28), 0.16, 6, 0.12, (b,))
    for g in range(3):
        k.p((0.22, 0, -0.55 - 0.2 * g), Y, X, (0.14, 0.13, 0.34 - 0.1 * (g == 1)), b)


def note(k, a, b, c, i):
    """Two quavers joined."""
    for q in (-1, 1):
        for h in range(3):
            k.p((0.42 * q - 0.16, 0, -0.62 + 0.12 * q + 0.15 * (h - 1)), Y, (1, 0, 0.25), (0.14, 0.24, 0.5 if h == 1 else 0.34), a)
        k.rod((0.42 * q + 0.08, 0, -0.56 + 0.12 * q), (0.42 * q + 0.08, 0, 0.72 + 0.12 * q), 0.09, a, 3)
    for h in range(2):
        k.p((0.08, 0, 0.74 - 0.26 * h), Y, (1, 0, 0.28), (0.17, 0.12, 0.98), b if h else a)


def letter(k, a, b, c, i):
    """An envelope with a stamp on."""
    for x in (-1, 0, 1):
        for z in (-1, 1):
            k.p((0.56 * x, 0, 0.26 * z), Y, X, (0.5, 0.08, 0.54), BLUE)
    for q in (-1, 1):
        k.p((0.41 * q, 0.08, 0.2), Y, (1, 0, -0.62 * q), (0.09, 0.06, 0.92), a)
        k.p((0.5 * q, 0.07, -0.3), Y, (1, 0, 0.5 * q), (0.07, 0.05, 0.6), a)
    k.p((0.6, -0.08, 0.32), Y, Z, (0.28, 0.06, 0.32), b)
    for h in range(3):
        k.p((-0.1, -0.08, 0.05 - 0.17 * h), Y, X, (0.06, 0.05, 0.8 - 0.16 * h), a)


def bucket(k, a, b, c, i):
    """A bucket, not spilling."""
    for h in range(3):
        k.hoop((0, 0, 0.32 - 0.34 * h), 0.58 - 0.09 * h, 10 - h, 0.33, (a, a, BLUE) if h else (b,), tilt=-0.25)
    k.hoop((0, 0, 0.3), 0.28, 6, 0.5, (c,), tilt=1.5)
    for e in range(7):
        v = math.pi * e / 6
        k.p((0.6 * math.cos(v), 0, 0.5 + 0.6 * math.sin(v)), (math.cos(v), 0, math.sin(v)), (-math.sin(v), 0, math.cos(v)), (0.09, 0.09, 0.3), BLUE)


def cup(k, a, b, c, i):
    """A cup and saucer, still warm."""
    k.hoop((0, 0, -0.56), 0.72, 12, 0.36, (b, BLUE), tilt=1.2)
    for h in range(3):
        k.hoop((0, 0, -0.38 + 0.3 * h), 0.34 + 0.09 * h, 9, 0.29, (a,) if h != 1 else (a, BLUE), tilt=-0.35)
    k.hoop((0, 0, 0.24), 0.26, 6, 0.44, (c,), tilt=1.5)
    k.hoop((0.66, 0, -0.06), 0.2, 6, 0.12, (a,), axis=Y)
    for q in (-1, 1):
        for g in range(3):
            k.p((0.16 * q + 0.07 * (-1) ** g, 0, 0.55 + 0.27 * g), Y, (0.3 * (-1) ** g, 0, 1), (0.1, 0.06, 0.27), BLUE)


def car(k, a, b, c, i):
    """A small car, going somewhere."""
    for q in (-1, 1):
        for g in range(3):
            k.p((0.4 * q, 0.56 * (g - 1), -0.1), X * q, Y, (0.36, 0.1, 0.54), a)
        for g in (-1, 1):
            k.hoop((0.48 * q, 0.55 * g, -0.36), 0.2, 7, 0.13, (BLUE, c), axis=X)
        k.p((0.33 * q, -0.1, 0.24), (q, 0, 0.3), Y, (0.34, 0.08, 0.82), BLUE)
    for g in range(3):
        k.p((0, 0.58 * (g - 1), 0.1), Z, Y, (0.76, 0.1, 0.55), a if g != 1 else BLUE)
    k.p((0, -0.1, 0.42), Z, Y, (0.6, 0.1, 0.78), b)
    for g in (-1, 1):
        k.p((0, 0.88 * g, -0.1), Y * g, X, (0.36, 0.1, 0.72), a)
        k.p((0.25 * g, 0.96, -0.04), Y, Z, (0.14, 0.08, 0.14), c)


def sheep(k, a, b, c, i):
    """A sheep, halfway over."""
    for g in range(4):
        r = (0.3, 0.44, 0.44, 0.3)[g]
        k.hoop((0, 0.32 * (g - 1.5), 0.08), r, (6, 9, 9, 6)[g], 0.31, (BLUE, BLUE, a), axis=Y, turn=0.5 * (g % 2), tilt=(-0.4, 0, 0, 0.4)[g])
    k.p((0, 0.86, 0.32), (0, 0.4, 1), Y, (0.3, 0.3, 0.42), b)
    for q in (-1, 1):
        k.p((0.22 * q, 0.74, 0.44), (0, 0, 1), X, (0.12, 0.07, 0.24), b)
        k.rod((0.2 * q, 0.42, -0.3), (0.2 * q, 0.86, -0.62), 0.11, b)
        k.rod((0.2 * q, -0.42, -0.3), (0.2 * q, -0.86, -0.62), 0.11, b)


def case(k, a, b, c, i):
    """A suitcase with a label on."""
    for q in (-1, 1):
        for x in (-1, 0, 1):
            k.p((0.5 * x, 0.2 * q, 0), Y * q, Z, (0.48, 0.09, 0.96), a if x else BLUE)
        k.p((0.76 * q, 0, 0), X * q, Z, (0.34, 0.09, 0.96), b)
        k.p((0, 0, 0.5 * q), Z * q, X, (0.34, 0.09, 1.46), a)
        k.p((0.2 * q, 0, 0.62), X, Z, (0.1, 0.09, 0.16), b)
    k.p((0, 0, 0.72), Z, X, (0.1, 0.09, 0.5), b)
    k.p((0.45, 0.28, 0.1), Y, (1, 0, 0.3), (0.26, 0.05, 0.4), c)


def boot(k, a, b, c, i):
    """A boot, by itself."""
    for h in range(4):
        k.hoop((0, -0.3, 0.78 - 0.31 * h), 0.3, 7, 0.3, (b,) if h == 0 else (a, a, BLUE))
    for g in range(3):
        k.p((0, -0.3 + 0.36 * g, -0.3 - 0.06 * g), (0, 0.4 * (g == 2), 1), Y, (0.5, 0.16, 0.35), a)
        for q in (-1, 1):
            k.p((0.27 * q, -0.3 + 0.36 * g, -0.5), X * q, Y, (0.34, 0.09, 0.35), a)
        k.p((0, -0.3 + 0.36 * g, -0.74), Z, Y, (0.62, 0.1, 0.35), b)


def pillow(k, a, b, c, i):
    """A pillow with a dent in it."""
    for x in range(3):
        for y in range(3):
            e = (x != 1) + (y != 1)
            for q in (-1, 1):
                k.p((0.5 * (x - 1), 0.42 * (y - 1), 0.2 * q * (1 - 0.3 * e)), ((x - 1) * 0.35, (y - 1) * 0.35, q), Y, (0.47, 0.1, 0.4), (a if e != 1 else BLUE) if q > 0 else b)
    for q in (-1, 1):
        for r in (-1, 1):
            k.p((0.82 * q, 0.7 * r, 0), Z, (q, r, 0), (0.16, 0.08, 0.24), c)


def duck(k, a, b, c, i):
    """A duck, sitting on nothing."""
    k.p((0, 0, -0.22), Z, Y, (0.62, 0.5, 1.1), a)
    k.p((0, -0.62, 0.0), (0, 0.6, 1), Y, (0.4, 0.14, 0.42), BLUE)
    for q in (-1, 1):
        k.p((0.36 * q, -0.08, -0.08), X * q, (0, 1, -0.25), (0.42, 0.1, 0.8), BLUE)
        k.p((0.24 * q, 0.62, 0.52), X * q, Y, (0.12, 0.06, 0.12), c)
    k.p((0, 0.46, 0.18), Y, Z, (0.32, 0.32, 0.4), a)
    k.p((0, 0.54, 0.52), Z, Y, (0.42, 0.4, 0.44), a)
    k.p((0, 0.9, 0.46), Z, Y, (0.28, 0.12, 0.32), b)


def candle(k, a, b, c, i):
    """A candle in a holder, alight."""
    k.hoop((0, 0, -0.72), 0.5, 10, 0.3, (b,), tilt=1.0)
    for h in range(3):
        k.hoop((0, 0, -0.44 + 0.34 * h), 0.2, 6, 0.33, (a, a, BLUE), turn=0.5 * (h % 2))
    k.hoop((0, 0, 0.68), 0.12, 5, 0.3, (c,), tilt=-0.4)
    k.hoop((0, 0, 0.92), 0.1, 5, 0.3, (c, BLUE), tilt=0.45)
    k.hoop((0.62, 0, -0.62), 0.16, 6, 0.12, (b,), axis=Y)


def toy(k, a, b, c, i):
    """A balloon on a string."""
    _ball(k, (0, 0, 0.4), 0.56, (a, a, a, BLUE), 5, 0.4)
    k.hoop((0, 0, -0.24), 0.09, 4, 0.13, (b,), tilt=0.5)
    for g in range(6):
        k.p((0.1 * math.sin(1.4 * g), 0, -0.42 - 0.24 * g), Y, (0.14 * math.cos(1.4 * g), 0, 1), (0.06, 0.06, 0.24), BLUE)


def teapot(k, a, b, c, i):
    """A teapot, in mid pour."""
    for h, (z, r, t) in enumerate(((-0.42, 0.44, -0.5), (-0.1, 0.56, 0.0), (0.22, 0.44, 0.6))):
        k.hoop((0, 0, z), r, 10, 0.32, (a, a, BLUE) if h == 1 else (a,), tilt=t, turn=0.5 * (h % 2))
    k.hoop((0, 0, 0.42), 0.2, 6, 0.22, (b,), tilt=1.1)
    k.p((0, 0, 0.58), Z, Y, (0.15, 0.15, 0.15), b)
    k.rod((0, 0.52, -0.16), (0, 0.98, 0.3), 0.2, a, 2)
    for e in range(5):
        v = -1.2 + 0.6 * e
        k.p((0, -0.6 - 0.3 * math.cos(v), 0.32 * math.sin(v)), (0, -math.cos(v), math.sin(v)), (0, math.sin(v), math.cos(v)), (0.13, 0.1, 0.22), b)


def button(k, a, b, c, i):
    """A coat button with the thread still in."""
    k.hoop((0, 0, 0), 0.78, 14, 0.26, (a,), axis=Y, thick=0.24)
    k.hoop((0, 0, 0), 0.46, 9, 0.32, (a, a, BLUE), axis=Y, tilt=1.4)
    for q in (-1, 1):
        k.p((0, 0.12, 0), Y, (q, 0, 1), (0.1, 0.1, 0.62), c)


def post(k, a, b, c, i):
    """A signpost that points three ways."""
    k.rod((0, 0, -1.0), (0, 0, 0.9), 0.13, BLUE, 5)
    for g in range(3):
        v = 2.0 * g + i
        o = np.array([math.cos(v), math.sin(v), 0])
        k.p(o * 0.46 + Z * (0.66 - 0.32 * g), np.cross(o, Z), o, (0.26, 0.09, 0.8), (a, b, c)[g])
        k.p(o * 0.94 + Z * (0.66 - 0.32 * g), np.cross(o, Z), o, (0.15, 0.08, 0.14), (a, b, c)[g])


def cog(k, a, b, c, i):
    """A cogwheel."""
    k.hoop((0, 0, 0), 0.68, 12, 0.26, (a,), axis=Y, thick=0.18)
    for e in range(9):
        v = math.tau * e / 9
        o = np.array([math.cos(v), 0, math.sin(v)])
        k.p(o * 0.88, o, Y, (0.24, 0.22, 0.28), a if e % 3 else b)
        if e % 3 == 0:
            k.p(o * 0.38, Y, o, (0.14, 0.12, 0.46), BLUE)
    k.hoop((0, 0, 0), 0.16, 6, 0.36, (b,), axis=Y)


def bed(k, a, b, c, i):
    """A bed that has floated off."""
    for q in (-1, 1):
        k.p((0, 0.92 * q, 0.02), Y * q, X, (0.7 if q < 0 else 0.44, 0.1, 1.0), c)
        for r in (-1, 1):
            k.rod((0.46 * q, 0.86 * r, -0.3), (0.46 * q, 0.86 * r, -0.72), 0.1, c)
    for g in range(5):
        k.p((0, 0.34 * (g - 1.8), -0.12 + 0.05 * (g % 2)), (0, 0.15 * (-1) ** g, 1), X, (0.33, 0.2, 1.0), a if g % 2 else b)
    k.p((0, -0.68, 0.12), Z, X, (0.32, 0.2, 0.7), BLUE)


def parcel(k, a, b, c, i):
    """A parcel tied up with string."""
    for f, g in ((X, Z), (Y, Z), (Z, Y)):
        for q in (-1, 1):
            for r in (-1, 1):
                o = np.cross(f, g)
                k.p(f * 0.62 * q + o * 0.37 * r, f, g, (0.5, 0.1, 1.2), a if r > 0 or f[2] else BLUE)
            k.p(f * 0.7 * q, f, g, (0.15, 0.08, 1.3), b)
    for q in (-1, 1):
        k.p((0.24 * q, 0, 0.86), (0, 1, 0), (q, 0, 0.6), (0.18, 0.12, 0.42), b)


def book(k, a, b, c, i):
    """A book, open and flying like a bird."""
    for q in (-1, 1):
        for g in range(3):
            v = 0.55 - 0.42 * g
            x = (0.22, 0.6, 0.96)[g]
            k.p((x * q, 0, (0.06, 0.2, 0.22)[g]), (-math.sin(v) * q, 0, math.cos(v)), Y, (0.38, 0.09, 1.3), BLUE)
            for h in range(3):
                k.p((x * q, 0.4 * (h - 1), (0.12, 0.26, 0.28)[g]), (-math.sin(v) * q, 0, math.cos(v)), X, (0.09, 0.05, 0.26), a)
        k.p((0.56 * q, 0, -0.02), (-0.3 * q, 0, 1), Y, (1.1, 0.08, 1.44), b)


def cone(k, a, b, c, i):
    """An ice cream, the right way up for the moment."""
    for h in range(4):
        k.hoop((0, 0, -0.82 + 0.28 * h), 0.09 + 0.12 * h, 4 + 2 * h, 0.29, (b, b, BLUE) if h % 2 else (b,), tilt=-0.4)
    _ball(k, (0, 0, 0.42), 0.46, (a, a, a, BLUE), 4, 0.36)
    k.p((0.24, 0, 0.98), X, (0.3, 0, 1), (0.2, 0.12, 0.6), c)


def camel(k, a, b, c, i):
    setting.camel(k.w, k.at - k.up * k.size * 0.2, k.ahead, k.up, k.size * 1.1, a, b, i)


def fish(k, a, b, c, i):
    """One big fish."""
    for g in range(5):
        r = (0.26, 0.44, 0.48, 0.36, 0.17)[g]
        k.hoop((0, 0.62 - 0.32 * g, 0), r, (6, 8, 8, 7, 5)[g], 0.31, (a, a, BLUE) if g % 2 else (a,), axis=Y, tilt=(0.6, 0.15, -0.1, -0.35, -0.5)[g], turn=0.5 * (g % 2))
    for q in (-1, 1):
        k.p((0, -0.98, 0.24 * q), X, (0, -1, 0.8 * q), (0.26, 0.09, 0.56), b)
        k.p((0.42 * q, 0.42, 0.16), X * q, Z, (0.15, 0.08, 0.15), c)
    k.p((0, 0.0, 0.6), X, (0, 1, -0.3), (0.3, 0.09, 0.5), b)


def pot(k, a, b, c, i):
    """A flower in a pot."""
    for h in range(2):
        k.hoop((0, 0, -0.76 + 0.32 * h), 0.3 + 0.07 * h, 8, 0.31, (b,), tilt=-0.2)
    k.hoop((0, 0, -0.24), 0.44, 9, 0.17, (b, BLUE))
    k.rod((0, 0, -0.26), (0, 0, 0.42), 0.09, BLUE, 2)
    for q in (-1, 1):
        k.p((0.24 * q, 0, 0.02), (-0.4 * q, 0, 1), (q, 0, 0.5), (0.2, 0.07, 0.42), c)
    k.hoop((0, 0.06, 0.62), 0.32, 7, 0.4, (a,), axis=Y, tilt=1.2, thick=0.08)
    k.p((0, 0.16, 0.62), Y, Z, (0.24, 0.14, 0.24), c)


def spoon(k, a, b, c, i):
    """A spoon."""
    k.rod((0, 0, -1.0), (0, 0, 0.3), 0.13, a, 4)
    for q in (-1, 0, 1):
        for h in range(3):
            k.p((0.26 * q, 0.1 * abs(q), 0.4 + 0.3 * h), (-0.45 * q, 1, 0.3 * (h - 1)), Z, (0.25, 0.1, 0.29 if q == 0 or h == 1 else 0.2), a if q else BLUE)


def lamp(k, a, b, c, i):
    """A street lamp that has come up by the root."""
    k.rod((0, 0, -1.05), (0, 0, 0.42), 0.13, b, 4)
    k.hoop((0, 0, -1.0), 0.26, 7, 0.2, (b,), tilt=0.8)
    k.hoop((0, 0, 0.66), 0.27, 6, 0.42, (c,), tilt=-0.25)
    k.hoop((0, 0, 1.0), 0.22, 6, 0.36, (a,), tilt=1.0)
    k.p((0, 0, 0.36), Z, X, (0.13, 0.1, 0.8), b)


def brolly(k, a, b, c, i):
    """An umbrella, up."""
    for h, (z, r, t) in enumerate(((0.62, 0.22, 1.2), (0.5, 0.52, 1.0), (0.28, 0.8, 0.75))):
        k.hoop((0, 0, z), r, 8, 0.36, (a, b), tilt=t, thick=0.08)
    k.rod((0, 0, 0.6), (0, 0, -0.75), 0.08, BLUE, 3)
    for e in range(5):
        v = math.pi * e / 4
        k.p((0.16 - 0.16 * math.cos(v), 0, -0.8 - 0.16 * math.sin(v)), Y, (math.sin(v), 0, -math.cos(v)), (0.1, 0.1, 0.15), c)


def anchor(k, a, b, c, i):
    """An anchor, with a bit of its chain."""
    k.rod((0, 0, 0.5), (0, 0, -0.75), 0.17, a, 3)
    k.rod((-0.42, 0, 0.36), (0.42, 0, 0.36), 0.14, b, 2)
    k.hoop((0, 0, 0.72), 0.2, 7, 0.13, (b,), axis=Y)
    for q in (-1, 1):
        for g in range(3):
            v = 0.32 + 0.42 * g
            k.p((0.72 * math.sin(v) * q, 0, -0.1 - 0.66 * math.cos(v)), Y, (math.cos(v) * q, 0, math.sin(v)), (0.2, 0.15, 0.34), a)
        k.p((0.68 * q, 0, 0.0), Y, (0.45 * q, 0, 1), (0.4, 0.12, 0.3), c)
    for g in range(3):
        k.hoop((0, 0, 0.98 + 0.26 * g), 0.14, 5, 0.1, (BLUE,), axis=X if g % 2 else Y)


def barrel(k, a, b, c, i):
    """A barrel, rolling."""
    for h in range(4):
        y = 0.4 * (h - 1.5)
        k.hoop((0, y, 0), 0.62 - 0.08 * (h in (0, 3)), 11, 0.38, (a, a, BLUE), axis=Y, tilt=0.18 * (h - 1.5) / 1.5)
    for q in (-1, 1):
        k.hoop((0, 0.42 * q, 0), 0.7, 12, 0.1, (b,), axis=Y)
        for g in (-1, 0, 1):
            k.p((0.32 * g, 0.74 * q, 0), Y * q, Z, (0.29, 0.08, 0.96 - 0.2 * abs(g)), c if g else BLUE)


def bicycle(k, a, b, c, i):
    """A bicycle with nobody on it."""
    for q in (-1, 1):
        k.hoop((0, 0.66 * q, -0.28), 0.46, 13, 0.1, (BLUE,), axis=X, thick=0.1)
        for g in range(3):
            v = math.pi * g / 3
            k.rod((0, 0.66 * q - 0.4 * math.cos(v), -0.28 - 0.4 * math.sin(v)), (0, 0.66 * q + 0.4 * math.cos(v), -0.28 + 0.4 * math.sin(v)), 0.05, BLUE)
    seat, crank, head = (0, -0.3, 0.32), (0, -0.06, -0.3), (0, 0.46, 0.34)
    for p, q in ((seat, crank), (crank, head), (seat, head), (seat, (0, -0.66, -0.28)), (crank, (0, -0.66, -0.28)), (head, (0, 0.66, -0.28))):
        k.rod(p, q, 0.11, a)
    k.p((0, -0.32, 0.44), Z, Y, (0.2, 0.11, 0.38), c)
    k.rod((-0.34, 0.42, 0.52), (0.34, 0.42, 0.52), 0.1, c, 2)
    for g in range(3):
        k.p((0.2 * (g - 1), 0.72, 0.36), Y, Z, (0.18, 0.1, 0.3), b)


def bottle(k, a, b, c, i):
    """A bottle with a note in it."""
    for h, (z, r) in enumerate(((-0.72, 0.36), (-0.36, 0.38), (0.0, 0.38), (0.32, 0.26), (0.62, 0.14))):
        k.hoop((0, 0, z), r, (8, 8, 8, 6, 5)[h], 0.32, (a, BLUE) if h < 3 else (a,), tilt=(0, 0, 0, 0.7, 0.05)[h], turn=0.5 * (h % 2))
    k.p((0, 0, 0.86), X, Z, (0.18, 0.18, 0.2), c)
    k.p((0, 0.42, -0.2), Y, Z, (0.4, 0.09, 0.42), b)


def broom(k, a, b, c, i):
    """A broom, on its own."""
    k.rod((0, 0.95, 0.12), (0, -0.25, 0), 0.12, b, 4)
    k.hoop((0, -0.34, 0), 0.17, 6, 0.2, (c,), axis=Y)
    for g in range(3):
        k.hoop((0, -0.54 - 0.24 * g, 0), 0.22 + 0.08 * g, 7 + g, 0.25, (a, a, BLUE), axis=Y, tilt=0.3, turn=0.5 * (g % 2))


def cactus(k, a, b, c, i):
    """A cactus in flower."""
    for h in range(5):
        k.hoop((0, 0, -0.75 + 0.36 * h), 0.26 if h < 4 else 0.16, 7, 0.34, (a, a, BLUE), tilt=0.7 if h == 4 else 0, turn=0.5 * (h % 2))
    for q, z in ((-1, -0.1), (1, 0.18)):
        k.rod((0.28 * q, 0, z), (0.62 * q, 0, z), 0.26, a)
        for g in range(2):
            k.hoop((0.7 * q, 0, z + 0.16 + 0.3 * g), 0.17, 6, 0.28, (a,), tilt=0.5 * g)
        k.p((0.7 * q, 0, z + 0.66), Z, Y, (0.2, 0.14, 0.2), c)
    for e in range(5):
        v = math.tau * e / 5
        k.p((0.17 * math.cos(v), 0.17 * math.sin(v), 0.94), (math.cos(v), math.sin(v), 1), (-math.sin(v), math.cos(v), 0), (0.2, 0.08, 0.18), c)


def chair(k, a, b, c, i):
    """A kitchen chair."""
    for q in (-1, 1):
        k.rod((0.4 * q, 0.4, -0.05), (0.44 * q, 0.44, -0.85), 0.14, a, 2)
        k.rod((0.4 * q, -0.4, 0.9), (0.44 * q, -0.44, -0.85), 0.14, a, 4)
    for g in range(3):
        k.p((0, 0.3 * (g - 1), 0.02), Z, X, (0.29, 0.13, 0.96), b if g % 2 else BLUE)
        k.p((0, -0.44, 0.34 + 0.24 * g), Y, X, (0.18, 0.1, 0.76), c if g % 2 else a)


def cheese(k, a, b, c, i):
    """A round cheese with a piece gone."""
    for h in range(2):
        for e in range(13):
            v = math.tau * (e + 1.5) / 16
            o = np.array((math.cos(v), math.sin(v), 0.0))
            k.p(o * 0.8 + Z * 0.27 * (2 * h - 1), o, Z, (0.3, 0.12, 0.5), a if (e + h) % 4 else b)
            if h and e % 2 == 0:
                k.p(o * 0.5 + Z * 0.55, Z, o, (0.36, 0.1, 0.62), a if e % 4 else BLUE)
    for v in (0.35, -0.35):
        o = np.array((math.cos(v), math.sin(v), 0.0))
        k.p(o * 0.42, np.cross(o, Z), o, (0.95, 0.09, 0.74), c)


def comb(k, a, b, c, i):
    """A comb."""
    k.p((-0.45, 0, 0.3), Y, X, (0.34, 0.16, 0.84), a)
    k.p((0.45, 0, 0.3), Y, X, (0.34, 0.16, 0.84), a)
    for g in range(9):
        k.p((0.21 * (g - 4), 0, -0.26 - 0.05 * (g % 2)), Y, Z, (0.12, 0.12, 0.74), c if g in (0, 8) else (b if g % 3 == 0 else BLUE))


def crab(k, a, b, c, i):
    """A crab, going sideways."""
    for g in range(-1, 2):
        k.p((0.36 * g, 0, 0.12 - 0.12 * abs(g)), (0.5 * g, 0, 1), Y, (0.38, 0.24, 0.74 - 0.12 * abs(g)), a if g else BLUE)
    for q in (-1, 1):
        for g in range(3):
            y = -0.32 + 0.26 * g
            k.p((0.7 * q, y * 1.2, 0.08), (-0.5 * q, 0, 1), (q, 0, 0.5), (0.13, 0.1, 0.4), a)
            k.p((0.94 * q, y * 1.4, -0.12), (q, 0, 0.3), (0.3 * q, 0, -1), (0.12, 0.1, 0.5), b)
        k.p((0.52 * q, 0.56, 0.1), Z, (0.6 * q, 1, 0), (0.18, 0.16, 0.42), a)
        for r in (-1, 1):
            k.p(((0.68 + 0.13 * r) * q, 0.95, 0.14), Z, (-0.25 * r * q, 1, 0), (0.17, 0.2, 0.46), c)
        k.p((0.16 * q, 0.38, 0.4), Y, Z, (0.13, 0.13, 0.34), b)


def crown(k, a, b, c, i):
    """A crown nobody is wearing."""
    k.hoop((0, 0, -0.32), 0.72, 12, 0.36, (a, a, b))
    k.hoop((0, 0, -0.56), 0.76, 12, 0.13, (BLUE,))
    for e in range(6):
        v = math.tau * e / 6
        o = np.array((math.cos(v), math.sin(v), 0.0))
        k.p(o * 0.76 + Z * 0.12, o - Z * 0.15, Z, (0.34, 0.12, 0.5), a)
        k.p(o * 0.82 + Z * 0.52, o, Z + np.cross(Z, o), (0.22, 0.2, 0.22), c)


def drum(k, a, b, c, i):
    """A drum and its two sticks."""
    k.hoop((0, 0, -0.1), 0.66, 12, 0.6, (a, BLUE))
    for q in (-1, 1):
        k.hoop((0, 0, -0.1 + 0.37 * q), 0.71, 12, 0.13, (b,))
    for g in (-1, 0, 1):
        k.p((0.36 * g, 0, 0.3), Z, Y, (0.34, 0.07, 1.16 - 0.26 * abs(g)), BLUE)
    for q in (-1, 1):
        k.rod((0.2 * q, 0.1, 0.42), (0.5 * q, -0.6, 0.86), 0.09, c, 2)
        k.p((0.16 * q, 0.18, 0.42), Z, Y, (0.18, 0.18, 0.18), c)


def feather(k, a, b, c, i):
    """One very big feather."""
    P = [np.array((0.16 * math.sin(2.2 * t), 1.9 * t - 1.0, 0.24 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 8)]
    for g in range(7):
        k.rod(P[g], P[g + 1], 0.09, c)
        if g:
            for q in (-1, 1):
                n = (0, 0.3, 0.44, 0.48, 0.44, 0.34, 0.2)[g]
                k.p((P[g] + P[g + 1]) / 2 + X * q * n * 0.55, (0.25 * q, 0, 1), (q, 0.75, 0), (0.22, 0.07, n * 1.15), a if g % 3 else b)


def flower(k, a, b, c, i):
    """A flower, open."""
    for e in range(8):
        v = math.tau * e / 8
        o = np.array((math.cos(v), math.sin(v), 0.0))
        k.p(o * 0.42 + Z * 0.4, Z - o * 0.5, o, (0.3, 0.09, 0.5), a)
        k.p(o * 0.78 + Z * 0.52, Z - o * 0.1, o, (0.34, 0.09, 0.32), a if e % 2 else BLUE)
    k.hoop((0, 0, 0.46), 0.17, 6, 0.24, (c,), tilt=0.5)
    k.rod((0, 0, 0.3), (0.1, 0, -0.95), 0.12, b, 4)
    for q in (-1, 1):
        k.p((0.3 * q, 0, -0.42 - 0.12 * q), (-0.5 * q, 0, 1), X, (0.28, 0.08, 0.52), b)


def ladder(k, a, b, c, i):
    """A ladder leaning on nothing."""
    for q in (-1, 1):
        k.rod((0.34 * q, -0.2, -1.0), (0.26 * q, 0.2, 1.0), 0.14, a, 5)
    for g in range(6):
        t = (g + 0.5) / 6
        k.p((0, -0.2 + 0.4 * t, -1.0 + 2.0 * t), Y, X, (0.13, 0.15, 0.62), c if g % 2 else b)


def mushroom(k, a, b, c, i):
    """A toadstool."""
    for h in range(3):
        k.hoop((0, 0, -0.75 + 0.3 * h), 0.24 - 0.03 * h, 6, 0.29, (BLUE,), turn=0.5 * (h % 2))
    for h in range(3):
        k.hoop((0, 0, (0.08, 0.34, 0.52)[h]), (0.76, 0.56, 0.24)[h], (12, 9, 5)[h], 0.36, (a, a, c) if h == 1 else (a,), tilt=(0.45, 0.95, 1.3)[h], turn=0.5 * (h % 2))
    k.hoop((0, 0, -0.02), 0.5, 9, 0.5, (b,), tilt=1.45)


def palm(k, a, b, c, i):
    """A palm tree, roots and all."""
    P = [np.array((0.3 * t * t, 0, -0.95 + 1.45 * t)) for t in np.linspace(0, 1, 6)]
    for g in range(5):
        k.hoop((P[g] + P[g + 1]) / 2, 0.16 - 0.012 * g, 5, 0.28, (b, BLUE), axis=P[g + 1] - P[g], tilt=-0.15)
    for e in range(7):
        v = math.tau * e / 7
        o = np.array((math.cos(v), math.sin(v), 0.0))
        for g in range(3):
            k.p(P[-1] + o * (0.22 + 0.29 * g) + Z * (0.14, 0.1, -0.12)[g], Z + o * (0.1, 0.55, 1.2)[g], o - Z * (0.1, 0.5, 1.1)[g], (0.24 - 0.04 * g, 0.07, 0.33), a)
    for q in (-1, 1):
        k.p(P[-1] + np.array((0.12 * q, 0.1, -0.08)), X, Z, (0.17, 0.17, 0.17), c)


def plane(k, a, b, c, i):
    """A small aeroplane, with two wings on each side."""
    for g in range(5):
        k.hoop((0, 0.62 - 0.36 * g, 0.02 * g), (0.2, 0.24, 0.23, 0.17, 0.1)[g], 6, 0.35, (a,) if g != 2 else (a, BLUE), axis=Y)
    for z in (-0.18, 0.36):
        for g in range(-2, 3):
            k.p((0.4 * g, 0.36, z), Z, X, (0.4, 0.08, 0.38), b if g % 2 else a)
    for q in (-1, 1):
        k.rod((0.66 * q, 0.36, -0.14), (0.66 * q, 0.36, 0.32), 0.07, c)
        k.p((0.26 * q, -0.94, 0.1), Z, X, (0.28, 0.07, 0.4), b)
        k.hoop((0.2 * q, 0.44, -0.46), 0.12, 6, 0.1, (BLUE,), axis=X)
    k.p((0, -0.94, 0.3), X, Z, (0.3, 0.07, 0.36), c)
    k.p((0, 0.86, 0), Y, (1, 0, 0.6), (0.13, 0.07, 0.8), c)


def pumpkin(k, a, b, c, i):
    """A pumpkin."""
    for h in range(4):
        q = (h - 1.5) * 0.62
        k.hoop((0, 0, 0.6 * math.sin(q)), 0.76 * math.cos(q), (8, 12, 12, 8)[h], 0.4, (a, b) if h in (1, 2) else (a, BLUE), tilt=q)
    k.rod((0, 0, 0.55), (0.1, 0, 0.95), 0.18, c, 2)
    k.p((0.34, 0, 0.68), Z, X, (0.3, 0.07, 0.4), c)


def scissors(k, a, b, c, i):
    """A pair of scissors, open."""
    for q in (-1, 1):
        d = W.unit(np.array((0.3 * q, 1.0, 0.0)))
        for g in range(3):
            k.p(d * (0.2 + 0.3 * g) + Z * 0.05 * q, Z, d, (0.2 - 0.045 * g, 0.08, 0.31), BLUE if g % 2 else b)
        k.rod(Z * 0.05 * q, -d * 0.42 + Z * 0.05 * q, 0.13, a)
        k.hoop(-d * 0.68, 0.26, 8, 0.15, (a,), axis=Z, thick=0.12)
    k.p((0, 0, 0), Z, Y, (0.2, 0.28, 0.2), c)


def shell(k, a, b, c, i):
    """A scallop shell, a little open."""
    for q in (-1, 1):
        for g in range(7):
            v = 0.36 * (g - 3)
            o = np.array((math.sin(v), 0.0, math.cos(v)))
            for h in range(3):
                bulge = (0.24, 0.32, 0.16)[h] * math.cos(0.7 * v)
                k.p(np.array((0, 0, -0.75)) + o * (0.34 + 0.44 * h) + Y * q * (bulge + 0.1 * h), Y * q + o * (-0.5, 0.0, 0.5)[h], o,
                    (0.33 * (0.34 + 0.44 * h), 0.1, 0.42), (a if g % 2 else b) if h < 2 else BLUE)
    k.p((0, 0, -0.74), Z, X, (0.5, 0.2, 0.62), c)


def sledge(k, a, b, c, i):
    """A sledge with somebody's hat left on it."""
    for q in (-1, 1):
        k.rod((0.36 * q, -0.85, -0.4), (0.36 * q, 0.6, -0.4), 0.12, c, 3)
        k.p((0.36 * q, 0.8, -0.26), (0, -0.7, 0.7), (0, 0.7, 0.7), (0.12, 0.12, 0.4), c)
        for y in (-0.6, 0.3):
            k.rod((0.36 * q, y, -0.36), (0.3 * q, y, -0.08), 0.1, b)
    for g in range(4):
        k.p((0.24 * (g - 1.5), -0.15, 0), Z, Y, (0.2, 0.1, 1.5), a if g % 2 else BLUE)
    k.hoop((0, -0.4, 0.22), 0.22, 7, 0.3, (b,), tilt=0.3)
    k.p((0, -0.4, 0.46), Z, Y, (0.18, 0.18, 0.18), c)


def snowman(k, a, b, c, i):
    """A snowman in a hat."""
    _ball(k, (0, 0, -0.55), 0.46, (BLUE, BLUE, a), 4, 0.32)
    _ball(k, (0, 0, 0.2), 0.31, (BLUE,), 3, 0.28)
    k.hoop((0, 0, 0.5), 0.34, 8, 0.2, (c,), tilt=1.4)
    k.hoop((0, 0, 0.68), 0.2, 6, 0.32, (c,))
    k.hoop((0, 0, -0.08), 0.32, 8, 0.15, (b,), tilt=0.3)
    k.rod((0, 0.32, 0.22), (0, 0.62, 0.2), 0.11, b)
    for q in (-1, 1):
        k.p((0.13 * q, 0.32, 0.36), Y, Z, (0.09, 0.09, 0.09), c)
        k.rod((0.42 * q, 0, -0.36), (0.95 * q, 0.1, 0.05), 0.08, b, 2)


def tent(k, a, b, c, i):
    """A small tent with the light on."""
    for q in (-1, 1):
        for y in range(3):
            for z in range(2):
                k.p((q * (0.56 - 0.36 * z), 0.5 * (y - 1), -0.38 + 0.5 * z), (q * 0.82, 0, 0.57), (-q * 0.57, 0, 0.82), (0.48, 0.08, 0.58), a if (y + z) % 2 else b)
        k.rod((0.3 * q, 0.78, -0.6), (0, 0.78, 0.3), 0.1, c)
    k.p((0, -0.76, -0.25), Y, Z, (0.62, 0.07, 0.72), BLUE)
    k.p((0, 0.2, -0.36), Y, Z, (0.26, 0.2, 0.4), c)
    k.p((0, 0, -0.68), Z, Y, (1.24, 0.08, 1.5), BLUE)


def tree(k, a, b, c, i):
    """A round tree with its bit of ground."""
    for h in range(3):
        k.hoop((0, 0, -0.6 + 0.26 * h), 0.13, 5, 0.25, (c,))
    _ball(k, (0, 0, 0.42), 0.56, (a, a, BLUE), 4, 0.36)
    k.hoop((0, 0, -0.78), 0.4, 8, 0.5, (b,), tilt=1.35)


def trumpet(k, a, b, c, i):
    """A trumpet."""
    k.rod((0, -0.85, 0.18), (0, 0.4, 0.18), 0.12, a, 4)
    for g in range(3):
        k.hoop((0, 0.52 + 0.17 * g, 0.18), (0.14, 0.24, 0.42)[g], (6, 7, 10)[g], (0.2, 0.22, 0.3)[g], (a,) if g < 2 else (a, b), axis=Y, tilt=(-0.2, -0.6, -1.0)[g])
    for e in range(3):
        v = math.pi / 2 + math.pi * (e + 0.5) / 3
        k.p((0, -0.42 + 0.22 * math.cos(v), -0.04 + 0.22 * math.sin(v)), (0, math.cos(v), math.sin(v)), (0, -math.sin(v), math.cos(v)), (0.12, 0.1, 0.22), b)
    k.rod((0, -0.4, -0.26), (0, 0.3, -0.26), 0.11, b, 2)
    for g in range(3):
        k.rod((0, -0.2 + 0.18 * g, -0.2), (0, -0.2 + 0.18 * g, 0.44), 0.12, c)
    k.hoop((0, -0.92, 0.18), 0.1, 5, 0.13, (c,), axis=Y)


def wheel(k, a, b, c, i):
    """A cartwheel, rolling along by itself."""
    k.hoop((0, 0, 0), 0.82, 16, 0.24, (a, a, BLUE), axis=X, thick=0.16)
    k.hoop((0, 0, 0), 0.18, 6, 0.4, (c,), axis=X)
    for e in range(8):
        v = math.tau * e / 8
        o = np.array((0, math.cos(v), math.sin(v)))
        k.rod(o * 0.22, o * 0.74, 0.12, b)


def windmill(k, a, b, c, i):
    """A small windmill."""
    for h in range(4):
        k.hoop((0, 0, -0.75 + 0.36 * h), 0.42 - 0.06 * h, 8, 0.35, (a, a, BLUE), tilt=0.16, turn=0.5 * (h % 2))
    k.hoop((0, 0, 0.56), 0.18, 6, 0.24, (c,), tilt=0.9)
    for e in range(4):
        v = math.tau * e / 4 + 0.4 + 0.3 * i
        o = np.array((math.cos(v), 0, math.sin(v)))
        t = np.cross(Y, o)
        for g in range(2):
            k.p(np.array((0, 0.46, 0.36)) + o * (0.26 + 0.38 * g) + t * 0.07, Y + t * 0.2, o, (0.24, 0.07, 0.36), b if g else c)


THINGS = {f.__name__: f for f in (cloud, gulls, kite, lantern, drop, parasol, flake, leaf, card, burst, bell, page, moth, clock, dart, balloon, islet, house,
                                  boat, star, moon, hat, sock, key, note, letter, bucket, cup, car, sheep, case, boot, pillow, duck, candle, toy, teapot,
                                  button, post, cog, bed, brolly, parcel, book, cone, camel, fish, pot, spoon, lamp,
                                  anchor, barrel, bicycle, bottle, broom, cactus, chair, cheese, comb, crab, crown, drum, feather, flower, ladder,
                                  mushroom, palm, plane, pumpkin, scissors, shell, sledge, snowman, tent, tree, trumpet, wheel, windmill)}


# ---- ways: (w, line, the up at a point, hues, i) ---------------------------------------------------------------------------------------

def _go(L, step):
    L = W.resample(np.asarray(L, float), step)
    return [(L[i], W.unit(L[i + 1] - L[i - 1]), W.unit(L[i])) for i in range(1, len(L) - 1)]


def road(w, L, a, b, c, i):
    """A road with a line down the middle, and nothing under it."""
    for g, (p, t, u) in enumerate(_go(L, 46)):
        s = np.cross(u, t)
        for q in (-1, 1):
            w.plate(p + s * 34 * q, u, t, (50, 13, 43), a)
            w.plate(p + s * 64 * q + u * 8, u, t, (11, 18, 43), b)
        if g % 2:
            w.plate(p + u * 6, u, t, (13, 14, 30), BLUE)


def river(w, L, a, b, c, i):
    """A river that has left the ground."""
    for g, (p, t, u) in enumerate(_go(L, 42)):
        s = np.cross(u, t)
        for q in (-1, 0, 1):
            w.plate(p + s * 40 * q + u * 9 * math.sin(1.1 * g + q), W.unit(u + t * 0.25 * math.cos(1.1 * g + q)), t, (37, 13, 40), BLUE if (g + q) % 5 == 0 else a)


def washing(w, L, a, b, c, i):
    """A line of washing."""
    P = _go(L, 40)
    for g, (p, t, u) in enumerate(P):
        p = p + u * 26 * math.cos(g * math.pi / 4) ** 2
        s = np.cross(u, t)
        w.plate(p, u, t, (8, 8, 38), BLUE)
        hue = (a, b, c)[(g // 2 + i) % 3]
        kind = (g // 2 + i) % 4
        if kind == 0:                                                         # a sheet
            for h in range(3):
                w.plate(p - u * (24 + 36 * h), W.unit(s + u * 0.18 * (-1) ** h), t, (34, 7, 38), hue)
        elif kind == 1 and g % 2:                                             # a shirt
            w.plate(p - u * 42, s, u, (46, 8, 66), hue)
            for q in (-1, 1):
                w.plate(p - u * 34 + t * 36 * q, s, W.unit(t * q - u * 0.7), (18, 8, 36), hue)
        elif kind == 2:                                                       # a sock
            w.plate(p - u * 26, s, u, (17, 9, 42), hue)
            w.plate(p - u * 52 + t * 8, s, t, (17, 9, 32), hue)
        elif kind == 3 and g % 2:                                             # trousers
            w.plate(p - u * 18, s, t, (28, 8, 44), hue)
            for q in (-1, 1):
                w.plate(p - u * 62 + t * 13 * q, s, u, (19, 8, 56), hue)


def train(w, L, a, b, c, i):
    """A train on its own rails."""
    P = _go(L, 44)
    for g, (p, t, u) in enumerate(P):
        s = np.cross(u, t)
        w.plate(p, u, s, (15, 9, 84), BLUE)
        for q in (-1, 1):
            w.plate(p + s * 27 * q + u * 10, u, t, (9, 11, 42), b)
    for g in range(2, len(P) - 1, 2):
        p, t, u = P[g]
        s = np.cross(u, t)
        hue = c if g + 2 >= len(P) - 1 else a
        for q in (-1, 1):
            w.plate(p + s * 32 * q + u * 58, s * q, t, (62, 9, 76), hue)
            for r in (-1, 1):
                w.plate(p + s * 39 * q + u * 66 + t * 19 * r, s * q, t, (24, 7, 23), BLUE)
        w.plate(p + u * 96, u, t, (76, 10, 80), b)
        if hue == c:
            w.plate(p + u * 122 + t * 20, t, u, (22, 22, 40), b)


def flags(w, L, a, b, c, i):
    """A string of pennants."""
    for g, (p, t, u) in enumerate(_go(L, 38)):
        p = p + u * 30 * math.cos(g * math.pi / 5) ** 2
        s = np.cross(u, t)
        w.plate(p, u, t, (8, 8, 36), BLUE)
        hue = (a, b, c)[g % 3]
        for h, r in enumerate((32, 21, 10)):
            w.plate(p - u * (16 + 21 * h), W.unit(s + u * 0.2 * (-1) ** g), t, (20, 7, r), hue)


def file(w, L, a, b, c, i):
    """A file of geese."""
    for g, (p, t, u) in enumerate(_go(L, 92)):
        s = np.cross(u, t)
        setting.gull(w, p + s * 34 * (-1) ** g, t, W.unit(u + s * 0.15 * (-1) ** g), 96, a if g % 2 else BLUE, b)
        w.plate(p + s * 34 * (-1) ** g + t * 62, u, t, (12, 12, 56), c)


def shoal(w, L, a, b, c, i):
    setting.shoal(w, L, 62, a, b, seed=i)


def steps(w, L, a, b, c, i):
    """Stepping stones, or stairs that have lost their house."""
    for g, (p, t, u) in enumerate(_go(L, 50)):
        s = np.cross(u, t)
        w.plate(p + u * 22 * math.sin(0.7 * g), u, s, (42, 16, 104), a if g % 3 else BLUE)
        w.plate(p + u * (22 * math.sin(0.7 * g) - 20) - t * 18, t, s, (24, 9, 96), b)


def trail(w, L, a, b, c, i):
    """Sparks behind something that has gone past."""
    P = _go(L, 44)
    for g, (p, t, u) in enumerate(P):
        k = (g + 1) / len(P)
        s = np.cross(u, t)
        for q in range(3):
            v = 2.1 * q + 0.7 * g
            w.plate(p + (u * math.cos(v) + s * math.sin(v)) * (16 + 20 * k), u * math.cos(v) + s * math.sin(v), t, (12 + 14 * k, 8, 38), (a, b, BLUE)[(g + q) % 3])


def fence(w, L, a, b, c, i):
    """A garden fence, keeping nothing in."""
    for g, (p, t, u) in enumerate(_go(L, 34)):
        s = np.cross(u, t)
        w.plate(p, s, u, (20, 9, 96), a if g % 4 else BLUE)
        w.plate(p + u * 56, s, u, (12, 8, 13), a)
        for h in (-1, 1):
            w.plate(p + u * 24 * h - s * 10, s, t, (13, 8, 33), b)


def rope(w, L, a, b, c, i):
    """A rope of two strands."""
    for g, (p, t, u) in enumerate(_go(L, 27)):
        s = np.cross(u, t)
        for q in range(2):
            v = 0.62 * g + math.pi * q
            o = u * math.cos(v) + s * math.sin(v)
            w.plate(p + o * 15, o, W.unit(t + np.cross(t, o) * 0.45), (22, 13, 31), a if q else BLUE)


WAYS = {f.__name__: f for f in (road, river, washing, train, flags, file, shoal, steps, trail, fence, rope)}


class Sky(setting.Empty):
    """The empty places of a cell that none of its pictures looks through: `shots` is the cell's own SHOTS, the first of them the main one."""

    def __init__(self, w, shots, keep):
        super().__init__(w)
        self.lines_of_sight = [(np.array(s["pos"], float), np.array(s["target"], float), keep * (1.7 if i == 0 else 1.0)) for i, s in enumerate(shots.values())]

    def open(self, p):
        p = np.atleast_2d(p)
        ok = np.ones(len(p), bool)
        for a, b, keep in self.lines_of_sight:
            v = b - a
            f = np.clip((p - a) @ v / (v @ v), 0, 1)
            ok &= np.linalg.norm(p - a - f[:, None] * v, axis=1) > keep
        return ok


def fill(w, thing, way=None, hues=None, shots=None, seed=0, n=34, ways=6, size=150.0, second=None):
    """Hang `n` of a thing (every third one the `second`) in the emptiest places, and thread `ways` lines of a way among them."""
    hues = tuple(hues or W.TEAMS)
    e = Sky(w, shots or {}, size * 1.15)
    if way:
        rng = np.random.default_rng(seed + 7)
        for i in range(ways):
            axis = W.unit(rng.normal(size=3))
            go = lambda q, axis=axis: np.cross(axis, q) + W.unit(q) * 70 * math.sin(float(np.linalg.norm(q)) / 90 + i)
            for L in e.lines(1, go, 1100, gap=92, apart=300, least=260):
                w.part = "air " + way
                WAYS[way](w, L[:-1] if len(L) > 3 else L, *hues, i)
    e.see()
    for i, p in enumerate(e.places(n, size, size * 1.9, 440 + size, 1155 - size * 1.05)):
        u = W.unit(p)
        t = np.cross(W.unit([math.sin(1.7 * i + seed), math.cos(2.3 * i), math.sin(0.9 * i + 1)]), u)
        name = second if second and i % 3 == 2 else thing
        lean = W.unit(u + W.unit(t) * 0.22 * math.sin(1.9 * i))
        k = Kit(w, p, lean, t, size * (0.82, 0.92, 0.74)[i % 3])
        w.part = "air " + name
        THINGS[name](k, *(hues[(i + j) % 3] for j in range(3)), i)
