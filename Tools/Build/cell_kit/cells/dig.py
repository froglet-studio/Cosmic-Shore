"""Everything interesting is always under the spoil heap.
"""
import math

import numpy as np

import land
import world as W

KEY = "dig"
SEED = 1789
NAME = "Mostly It Is Pots"
DESCRIPTION = "Somebody has started to dig up this world a spoonful at a time. Five square trenches step down through the layers, with string pegged round them and ladders going in, and at the bottom of each something is coming to light. There is a floor of little tiles with a sun on it, a wall with its doorway, a hoard of jars, a stone face as big as a house and a ship that somebody was buried in. Fly down the steps, then up past the tents to where the earth is being tipped."
ORIGIN = {
    "maker": "a professor with a trowel, a hat and four hundred volunteers",
    "today": "old things here are hidden in caves or already standing (Bone Beds, The Hoard)",
    "needs": "a tidy square hole, and nobody in a hurry",
}
H = W.frame([0.52, 0.62, 0.59], [0.80, -0.60, -0.07])
G0 = 456.0
TOP = 170.0                                                      # how much earth lies on top of the old ground
HALF = 262.0                                                     # half the width of a trench at the top


def _sites():
    """Five trenches, spread as evenly as five can be, and which way each is squared up."""
    out = []
    for k, d in enumerate(([0, 1, 0], [0, -1, 0], [1, 0, 0], [-0.5, 0, 0.866], [-0.5, 0, -0.866])):
        d = H @ np.array(d, float)
        a, b = W.tangent_pair(d)
        t = 0.4 + 0.9 * k
        out.append((d, a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)))
    return out


SITES = _sites()


def place(k, x, y, h):
    """A point in trench k, x and y along the flat floor, h above it."""
    d, a, b = SITES[k]
    return d * (G0 + 8 + h) + a * x + b * y


def inside(p):
    """Which trench a point of the round ground falls in, if any."""
    for k, (d, a, b) in enumerate(SITES):
        if p @ d > 0 and max(abs(p @ a), abs(p @ b)) < HALF + 16:
            return k
    return -1


def trench(w, k):
    d, a, b = SITES[k]
    steps = 4
    for j in range(steps):                                       # each step is a layer, and each layer a colour
        half = HALF - 34 * j
        top = TOP - 44 * j - 24
        hue = (W.TEAMS[2], W.BLUE, W.TEAMS[1], W.TEAMS[2])[j]
        n = max(6, round(2 * half / 48))
        for s in range(4):
            o = (a, b, -a, -b)[s]
            t = np.cross(d, o)
            for i in range(n):
                x = (i + 0.5) / n * 2 * half - half
                sag = 0.0
                w.part = "face"
                c = d * (G0 + top - 21 - sag) + o * half + t * x
                w.plate(c, o, t, (39, 9, 2 * half / n * 0.94), hue)
                if j < steps - 1 and abs(x) < half - 30:
                    w.part = "tread"
                    w.plate(d * (G0 + top - 42) + o * (half - 17) + t * x, d, t, (25, 6, 2 * half / n * 0.94), W.BLUE)
    w.part = "bank"                                              # the turf, sloping up to the edge
    for s in range(4):
        o = (a, b, -a, -b)[s]
        t = np.cross(d, o)
        for i in range(13):
            x = (i - 6) * 2 * (HALF + 8) / 13
            hi = d * (G0 + TOP - 26) + o * (HALF + 10) + t * x
            out, side, R = HALF + 34 + 0.12 * abs(x), x * 1.06, G0 + TOP - 14
            lo = d * math.sqrt(R * R - out * out - side * side) + o * out + t * side
            v = lo - hi
            L = np.linalg.norm(v)
            n = max(1, round(L / 44))
            for q in range(n):
                w.plate(hi + v * (q + 0.5) / n, W.unit(np.cross(t, v)), v, (2 * HALF / 13 * 0.93, 8, L / n * 0.94), W.TEAMS[0] if q else W.BLUE)
    w.part = "string"                                            # squared up, and labelled
    for s in range(4):
        o = (a, b, -a, -b)[s]
        t = np.cross(d, o)
        for i in range(7):
            x = (i - 3) * HALF / 3
            p = d * (G0 + TOP - 6) + o * (HALF + 24) + t * x
            w.plate(p + d * 15, o, d, (7, 7, 46), W.TEAMS[1])
            if i < 6:
                w.plate(p + d * 34 + t * HALF / 6, o, t, (3, 3, HALF / 3 * 0.95), W.BLUE)
    w.part = "ladder"
    o, t = b, np.cross(d, b)
    foot, head = d * (G0 + 16) + o * 116 + t * -96, d * (G0 + TOP + 44) + o * 236 + t * -96
    v = head - foot
    for z in (-1, 1):
        for i in range(4):
            w.plate(foot + v * (i + 0.5) / 4 + t * 17 * z, W.unit(np.cross(v, t)), v, (6, 6, np.linalg.norm(v) / 4 * 0.95), W.TEAMS[0])
    for i in range(9):
        w.plate(foot + v * (i + 0.7) / 9.4, W.unit(np.cross(v, t)), t, (6, 6, 30), W.TEAMS[0])


def mosaic(w, k):
    """A floor somebody was proud of."""
    w.part = "find"
    for ring, (r, n) in enumerate(((22, 6), (44, 14), (66, 20), (88, 27), (110, 33), (132, 40))):
        for i in range(n):
            e = math.tau * (i + 0.5) / n
            x, y = r * math.cos(e), r * math.sin(e)
            ray = (12 * e / math.tau) % 1.0
            hue = W.TEAMS[2] if ring < 2 else W.TEAMS[1] if ring == 5 else W.TEAMS[2] if abs(ray - 0.5) < 0.40 - 0.085 * ring else W.TEAMS[0]
            t = place(k, -y, x, 0) - place(k, 0, 0, 0)
            w.plate(place(k, x, y, 4), SITES[k][0], t, (18, 8, math.tau * r / n * 0.88), hue)
    for i in range(-3, 4):
        for z in (-1, 1):
            w.plate(place(k, 46 * i, 152 * z, 4), SITES[k][0], SITES[k][1], (12, 7, 42), W.BLUE)


def house(w, k):
    """Walls to the knee, and one doorway that never fell."""
    d, a, b = SITES[k]
    w.part = "find"
    for (x0, y0, x1, y1, rows) in ((-130, -120, 130, -120, 2), (-130, 120, 20, 120, 3), (-130, -120, -130, 120, 4), (130, -120, 130, -10, 2), (0, -120, 0, -30, 2), (0, 50, 0, 120, 3)):
        p, q = place(k, x0, y0, 0), place(k, x1, y1, 0)
        L = np.linalg.norm(q - p)
        v = (q - p) / L
        n = round(L / 34)
        for r in range(rows):
            for i in range(n - (r % 2)):
                if (i * 5 + r * 3 + int(x0)) % 7 == 0 and r > 0:
                    continue
                w.plate(p + v * L * (i + 0.5 + 0.5 * (r % 2)) / n + d * (12 + 19 * r), np.cross(v, d), v, (17, 17, L / n * 0.93), W.TEAMS[2] if r % 2 else W.TEAMS[1])
    for z in (-1, 1):
        for h in range(5):
            w.plate(place(k, 66, 120 + 0 * z, 15 + 26 * h) + a * 34 * z, b, d, (22, 24, 24.5), W.TEAMS[0])
    for i in range(7):
        q = math.pi * (i + 0.5) / 7
        w.plate(place(k, 66, 120, 143) + a * 34 * math.cos(q) + d * 34 * math.sin(q), b, -a * math.sin(q) + d * math.cos(q), (22, 24, 15.5), W.TEAMS[0])
    for i in range(5):
        for j in range(4):
            if (i * 3 + j) % 4:
                w.plate(place(k, -108 + 24 * i, -92 + 24 * j, 3), d, a, (20, 5, 20), W.BLUE)


def jar(w, c, d, tall, hue, trim):
    a, b = W.tangent_pair(d)
    prof = ((0.03, 0.10), (0.20, 0.24), (0.40, 0.31), (0.60, 0.29), (0.77, 0.17), (0.90, 0.11))
    for j, (y, r) in enumerate(prof):
        m = 9 if r > 0.15 else 6
        y2, r2 = prof[j + 1] if j < 5 else (1.02, 0.15)
        lean = (r2 - r) / max(0.05, y2 - y)
        for i in range(m):
            q = math.tau * (i + 0.5 * (j % 2)) / m
            o = a * math.cos(q) + b * math.sin(q)
            v = W.unit(d + o * lean)
            w.plate(c + (d * (y + y2) / 2 + o * (r + r2) / 2) * tall, W.unit(np.cross(np.cross(d, o), v)), v, (math.tau * (r + r2) / 2 * tall / m * 0.86, 5, tall * math.hypot(y2 - y, r2 - r) * 0.94), trim if j in (2, 5) else hue)
    for z in (-1, 1):
        for q in (0.25, 0.75):
            w.plate(c + d * tall * (0.94 - 0.24 * q) + a * z * tall * (0.14 + 0.15 * math.sin(math.pi * q)), b, W.unit(d + a * z * (0.9 if q > 0.5 else -0.9)), (6, 6, tall * 0.16), trim)


def jars(w, k):
    w.part = "find"
    d, a, b = SITES[k]
    n = 0
    for x in range(-1, 3):
        for y in range(-1, 2):
            c = place(k, -34 + 68 * x, 74 * y + 18 * (x % 2), 0)
            lean = W.unit(d + a * 0.20 * math.sin(3 * x + y) + b * 0.20 * math.cos(2 * y + x))
            jar(w, c, lean, (112, 84, 98)[n % 3], W.TEAMS[(n * 2) % 3], W.TEAMS[(n * 2 + 1) % 3])
            n += 1


def face(w, k):
    """Asleep, on its back, up to the ears in clay."""
    w.part = "find"
    d, a, b = SITES[k]
    S = lambda x, y: 92 * math.sqrt(max(0.0, 1 - (x / 100) ** 2 - (y / 142) ** 2))
    P = lambda x, y, h=0.0: place(k, x, y, S(x, y) + h)
    for j in range(13):
        y = -132 + 22 * j
        half = 100 * math.sqrt(max(0.0, 1 - (y / 142) ** 2)) - 5
        n = max(2, round(2 * half / 23))
        for i in range(n):
            x = (i + 0.5) / n * 2 * half - half
            eye = abs(abs(x) - 38) < 25 and abs(y - 25) < 12
            mouth = abs(x) < 34 and abs(y + 62) < 12
            if eye or mouth or (abs(x) < 15 and -34 < y < 40):
                continue
            g = np.array([x / 100 ** 2, y / 142 ** 2, max(0.28, S(x, y) / 92) / 92])
            nrm = W.unit(a * g[0] + b * g[1] + d * g[2])
            w.plate(P(x, y), nrm, b, (2 * half / n * 0.92, 9, 21), W.TEAMS[1] if y < 88 else W.TEAMS[2])
    for z in (-1, 1):
        for i in range(5):                                       # shut eyes, a brow over each
            x = 38 * z + (i - 2) * 11
            w.plate(P(x, 22 - 5 * math.cos((i - 2) * 0.7), 6), d, a, (7, 12, 11), W.TEAMS[0])
            w.plate(P(x, 50 + 5 * math.cos((i - 2) * 0.7), 9), d, a, (10, 14, 11), W.TEAMS[2])
        w.plate(P(13 * z, -28, 14), W.unit(d + a * 0.6 * z), b, (15, 12, 18), W.TEAMS[1])
        for i in range(4):
            q = 0.6 + 0.6 * i
            w.plate(place(k, 106 * z + 9 * z * math.sin(q), 26 * math.cos(q * 1.1) + 4, 20), a, b, (22, 9, 19), W.TEAMS[2])
    for i in range(4):
        w.plate(P(0, 36 - 19 * i, 11 + 6 * i), d, b, (16, 20, 18), W.TEAMS[1])
    for i in range(5):
        w.plate(P((i - 2) * 13, -57 - 3 * abs(i - 2), 8), d, a, (9, 12, 13), W.TEAMS[2])
        w.plate(P((i - 2) * 11, -70 + 2 * abs(i - 2), 7), d, a, (9, 12, 11), W.TEAMS[2])


def ship(w, k):
    """Nothing left of her but the shape, and the rivets."""
    w.part = "find"
    d, a, b = SITES[k]
    L = 158
    for i in range(13):
        x = -L + 2 * L * i / 12
        half = 58 * math.sqrt(max(0.04, 1 - (x / L) ** 2)) * (1 - 0.1 * (x / L) ** 2)
        up = 26 + 46 * (abs(x) / L) ** 3
        for z in (-1, 1):
            pts = [place(k, x, z * half * math.sin(q), up * (1 - math.cos(q)) + 4 + 20 * (abs(x) / L) ** 3) for q in np.linspace(0.12, math.pi / 2 * 1.08, 4)]
            for p, q in zip(pts, pts[1:]):
                v = q - p
                w.plate((p + q) / 2, a, v, (9, 9, np.linalg.norm(v) * 0.94), W.TEAMS[0])
    for z in (-1, 0, 1):
        pts = []
        for i in range(17):
            x = -L * 1.04 + 2.08 * L * i / 16
            t = min(1, abs(x) / L)
            half = 63 * math.sqrt(max(0.0, 1 - t * t)) * (1 - 0.1 * t * t)
            h = 4 + 20 * t ** 3 - 9 if z == 0 else 36 + 66 * t ** 3
            pts.append(place(k, x, z * half, h))
        for p, q in zip(pts, pts[1:]):
            v = q - p
            if np.linalg.norm(v) > 2:
                w.plate((p + q) / 2, d if z == 0 else b, v, (12, 9, np.linalg.norm(v) * 0.94), W.TEAMS[2])
    for z in (-1, 1):                                            # the curl at each end
        pts = [place(k, z * (L * 1.05 + 20 * math.sin(q)), 0, 118 + 20 * math.cos(q) - 2 * q) for q in np.linspace(-1.2, 4.4, 9)]
        pts = [place(k, z * L * 1.02, 0, 40), place(k, z * L * 1.05, 0, 80)] + pts[::-1][-1:] + pts[1:]
        for p, q in zip(pts, pts[1:]):
            v = q - p
            if 6 < np.linalg.norm(v) < 60:
                w.plate((p + q) / 2, b, v, (13, 10, np.linalg.norm(v) * 0.92), W.TEAMS[2])
    for i, (x, y) in enumerate(((-40, 0), (0, 14), (0, -14), (42, 0), (75, 10))):
        jar(w, place(k, x, y, 12), d, 44, W.TEAMS[1], W.TEAMS[0])


def person(w, base, u, f, tall, hue, trim, stride=0.3, reach=(0.2, 0.2)):
    """Somebody, standing at base and facing f. `reach` is how far forward each arm is held, in radians from hanging down."""
    s = np.cross(u, f)
    q = tall / 100.0
    P = lambda x, y, z: base + (s * x + f * y + u * z) * q
    w.plate(P(0, 0, 60), f, u, (23 * q, 12 * q, 27 * q), hue)
    w.plate(P(0, 0, 88), f, u, (13 * q, 13 * q, 15 * q), trim)
    for x, sign in ((6.5, 1), (-6.5, -1)):
        a = stride * sign
        v = u * math.cos(a) - f * math.sin(a)
        w.plate(P(x, 0, 45) - v * 22 * q, np.cross(v, s), v, (10 * q, 10 * q, 42 * q), trim)
    for x, a in ((17, reach[0]), (-17, reach[1])):
        v = -u * math.cos(a) + f * math.sin(a)
        w.plate(P(x, 0, 73) + v * 17 * q, np.cross(v, s), v, (8 * q, 8 * q, 33 * q), hue)
    return P


def diggers(w):
    for k, (d, a, b) in enumerate(SITES):
        for i, (x, y, j) in enumerate(((196, 60, 3), (-196, -30, 3), (-60, 232, 2), (90, -232, 2), (262 + 60, 100, -1), (-262 - 60, -120, -1), (40, 262 + 62, -1))):
            top = TOP if j < 0 else TOP - 44 * j - 24 - 0
            p = d * (G0 + (top - (12 if j < 0 else -44 + 42))) + a * x + b * y
            f = W.unit(-a * x - b * y)
            hue, trim = W.TEAMS[(k + i) % 3], W.TEAMS[(k + i + 1) % 3]
            w.part = "digger"
            if j < 0:
                p = W.unit(p) * (G0 + TOP - 8)
                u = W.unit(p)
                f = W.unit(f - u * (f @ u))
                person(w, p, u, f, 88, hue, trim, 0.3, (0.6, 0.9))
                w.plate(p + u * 91, u, f, (34, 4, 34), W.TEAMS[2])      # the hat
            else:                                                # kneeling, brushing
                p = d * (G0 + 14 if j == 3 else G0 + 14) + a * x * 0.62 + b * y * 0.60
                w.plate(p + d * 7 - f * 9, d, f, (22, 12, 34), trim)
                w.plate(p + d * 31 + f * 3, W.unit(f - d * 0.5), W.unit(d + f * 0.55), (22, 14, 36), hue)
                w.plate(p + d * 55 + f * 17, f, d, (14, 14, 14), W.BLUE)
                w.plate(p + d * 64 + f * 17, d, f, (30, 4, 30), W.TEAMS[2])
                w.plate(p + d * 22 + f * 32, d, W.unit(f - d * 0.45), (7, 7, 34), hue)


def camp(w):
    """Tents, heaps, barrows, and a flag so that it can be found again."""
    spots = [c for c in W.fibonacci(40) @ H.T if inside(W.unit(c) * G0) < 0 and max(c @ s[0] for s in SITES) < 0.80]
    for n, c in enumerate(spots[:14]):
        a, b = W.tangent_pair(c)
        t = 1.3 * n
        a, b = a * math.cos(t) + b * math.sin(t), b * math.cos(t) - a * math.sin(t)
        g = c * (G0 + TOP - 14)
        hue = W.TEAMS[n % 3]
        if n % 3 == 0:                                           # a ridge tent
            w.part = "tent"
            for z in (-1, 1):
                for i in range(4):
                    for r in range(3):
                        f = (r + 0.5) / 3
                        w.plate(g + a * (i - 1.5) * 36 + b * z * 52 * (1 - f) + c * 96 * f, W.unit(b * z * 96 + c * 52), a, (34, 5, 34), hue if (i + r) % 2 else W.BLUE)
            for z in (-1, 1):
                w.plate(g + a * 76 * z + c * 52, a, c, (7, 7, 116), W.TEAMS[(n + 1) % 3])
        elif n % 3 == 1:                                         # a heap, with a barrow going up it
            w.part = "heap"
            for j in range(5):
                r = 84 * (1 - j / 5.2)
                m = max(4, round(math.tau * r / 34))
                for i in range(m):
                    e = math.tau * (i + 0.5 * (j % 2)) / m
                    o = a * math.cos(e) + b * math.sin(e)
                    w.plate(g + o * r + c * (17 * j + 7), W.unit(c + o * 0.9), np.cross(c, o), (25, 9, math.tau * r / m * 0.9), hue if j % 2 else W.BLUE)
            w.part = "digger"
            p = g + a * 112 + c * 4
            person(w, p, c, -a, 84, W.TEAMS[(n + 1) % 3], W.TEAMS[(n + 2) % 3], 0.5, (0.7, 0.7))
            q = p - a * 46 + c * 26
            w.plate(q, c, a, (30, 6, 42), hue)
            for z in (-1, 1):
                w.plate(q + b * 14 * z + c * 9, b, a, (15, 4, 44), hue)
                w.plate(q + a * 34 + b * 11 * z + c * 4, c, a, (4, 4, 32), W.BLUE)
            w.plate(q - a * 22 - c * 15, b, a, (15, 6, 15), W.BLUE)
        else:                                                    # a table of finds and a flag
            w.part = "tent"
            w.plate(g + c * 36, c, a, (46, 6, 104), W.BLUE)
            for x in (-1, 1):
                for z in (-1, 1):
                    w.plate(g + a * 44 * x + b * 17 * z + c * 16, a, c, (6, 6, 32), hue)
            w.part = "find"
            for i in range(3):
                jar(w, g + c * 40 + a * (i - 1) * 33, c, 32 + 7 * (i % 2), W.TEAMS[(n + i) % 3], W.TEAMS[(n + i + 1) % 3])
            w.part = "tent"
            p = g - a * 78
            for h in range(4):
                w.plate(p + c * (20 + 44 * h), a, c, (7, 7, 42), W.BLUE)
            for i in range(4):
                w.plate(p + c * (160 + 3 * math.sin(2 * i)) + a * (17 + 26 * i), W.unit(b + a * 0.4 * math.cos(2 * i)), a, (44 - 9 * i, 4, 24.5), hue)


def ground(w):
    """The grass on top, and the floors of the trenches."""
    A = H[:, 1]
    R = G0 + TOP - 18
    m = 56
    for j in range(m):
        q = math.pi * (j + 0.5) / m
        r = R * math.sin(q)
        n = max(4, round(math.tau * r / 44))
        for i in range(n):
            e = math.tau * (i + 0.5 * (j % 2)) / n
            o = H[:, 0] * math.cos(e) + H[:, 2] * math.sin(e)
            d = A * math.cos(q) + o * math.sin(q)
            if inside(d * R) >= 0:
                continue
            w.part = "grass"
            v = 0.5 + 0.5 * math.sin(5 * d[0] + 2) * math.cos(4 * d[1] - 3 * d[2])
            w.plate(d * R, d, np.cross(A, o), (32, 7, math.tau * r / n * 0.94), W.TEAMS[0] if v > 0.76 else W.BLUE)
            if (i + 3 * j) % 7 == 0:
                w.sow(d * (R + 5), d, (W.BED, W.CLIMB, W.LEDGE)[(i + j) % 3])
    for k in range(5):
        w.part = "floor"
        for x in range(-3, 4):
            for y in range(-3, 4):
                w.plate(place(k, 46 * x, 46 * y, -9), SITES[k][0], SITES[k][1], (43, 6, 43), W.BLUE)


def build(w):
    for k, thing in enumerate((mosaic, house, jars, face, ship)):
        thing(w, k)
        trench(w, k)
    diggers(w)
    camp(w)
    ground(w)
    land.first(w, "find", "digger", "ladder", "string", "tent", "heap", "face", "tread", "bank", "grass", "floor")


def look(p, t, fov=82, up=None):
    p, t = np.array(p, float), np.array(t, float)
    return {"pos": p.tolist(), "target": t.tolist(), "fov": fov, "up": (W.unit(p) if up is None else np.asarray(up)).tolist()}

def over(k, x, y, h, tx=0, ty=0, th=30, fov=84):
    return look(place(k, x, y, h), place(k, tx, ty, th), fov, SITES[k][0])


SHOTS = {
    "whole": {"azimuth": 38, "elevation": 40, "radius": 1000, "distance": 0.95, "centreOrigin": True, "fov": 60},
    "mosaic": over(0, 215, 175, 235),
    "face": over(3, 60, -225, 235, 0, 25, 40),
    "ship": over(4, -150, 205, 190),
    "jars": over(2, -230, -130, 190, 20, 0, 40),
    "house": over(1, 170, 235, 200, 10, 30, 40),
}
PARTS = {"nucleus": "Basalt", "membrane": "Contours", "cytoplasm": ("Dust", "clumps"), "sky": "Afterglow"}
FLORA = [
    {"species": "Clover", "element": "Space", "count": 6, "cap": 9, "sites": W.BED, "scale": 0.45},
    {"species": "Foxglove", "element": "Time", "count": 5, "cap": 8, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Barley", "element": "Mass", "count": 5, "cap": 8, "sites": W.LEDGE, "scale": 0.45},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Hare", "Space", 5), ("Beetle", "Mass", 6), ("Swallow", "Time", 5), ("Firefly", "Charge", 4))]
HIVES = []
