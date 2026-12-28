"""People, animals and turned shapes that any cell can set down with one line. Drawn for the small worlds, where nearly every cell has somebody in it.

    from figures import fill, man, on, sit, tube
    def build(w):
        ball, hd, spin = on(w, "ball", "hd", "spin")          # the same functions, with w already given
        man(w, feet, UP, facing, DOM, 1.5, ((0.9, 0.4), (0.1, 0.3)), 0.3, part="that is him")
        hd(feet + UP * 1.5 * 196, 28 * 1.5, facing, W.BLUE, HAIR, "that is him")

Every prism goes through `fill`, which drops what would stand too near the core or too far out, so a figure at the edge loses a hand and not the build.
Somebody of size k is 196 k tall to the middle of the head, and the head is 28 k in radius. For six-legged and finned things see limbs.py.
"""
import functools
import math

import numpy as np

import things as T
import world as W

X, UP, Z = np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]), np.array([0.0, 0.0, 1.0])
NEAR, FAR = 446, 1130


def on(w, *names):
    """The named figures with w already given, in the order they were asked for."""
    got = tuple(functools.partial(globals()[n], w) for n in names)
    return got[0] if len(got) == 1 else got


def fits(c, near=462, far=1128):
    return near < np.linalg.norm(c) < far


def man(w, c, u, f, dom, k=1.0, arms=((0.3, 0.2), (0.3, 0.2)), stride=0.0, hat=None, part="man"):
    """Somebody. c is where the feet are, u is up, f is the way they face; k is how big. An arm is (forward, up)."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    w.part = part
    T.limb(w, [h(0, 68), h(2, 102), h(0, 142)], 27 * k, dom, 20 * k)
    for q in W.fibonacci(18):
        w.plate(h(4, 182) + q * 28 * k, q, W.tangent_pair(q)[0], (20 * k, 10 * k, 20 * k), W.BLUE if q @ f > 0.15 else dom)
    for i, e in enumerate((-1, 1)):
        go = stride * e
        T.limb(w, [h(0, 58, 11 * e), h(16 * go + 6 * abs(go), 32, 12 * e), h(34 * go, 5 + 16 * max(0.0, -go), 12 * e)], 12 * k, W.BLUE, 18 * k)
        x, y = arms[i]
        T.limb(w, [h(0, 134, 30 * e), h(26 * x, 134 + 34 * y - 16, 42 * e), h(66 * x, 134 + 66 * y, 44 * e)], 10 * k, dom, 18 * k)
    if hat is not None:
        for m in range(3):
            w.plate(h(-2, 222 + 19 * m), f, u, ((34 - 11 * m) * k, (34 - 11 * m) * k, 17 * k), hat if m != 1 else W.BLUE)


def beast(w, c, u, f, dom, k=1.0, legs=84, neck=(62, 74), ears=34, nose=40, tail=((-20, -10), (-26, -58)), horns=None, trim=None, part="beast", head_turn=0.0):
    """Something on four legs. c is the ground under its middle; neck is how far on and how far up its head is from its shoulders."""
    u = W.unit(u)
    f = W.unit(f - u * (f @ u))
    s = np.cross(u, f)
    h = lambda x, y, z=0.0: c + (f * x + u * y + s * z) * k
    trim = W.BLUE if trim is None else trim
    top = legs + 34
    w.part = part
    T.limb(w, [h(-84, top), h(-30, top - 6), h(26, top - 4), h(72, top + 6)], 36 * k, dom, 23 * k)
    a = (72 + neck[0], top + neck[1])
    T.limb(w, [h(76, top + 14), h((76 + a[0]) / 2 + 4, (top + a[1]) / 2 + 6), h(a[0] - 8, a[1] - 14)], 23 * k, dom, 20 * k)
    g = W.unit(f * math.cos(head_turn) + s * math.sin(head_turn))
    t = np.cross(u, g)
    o = h(*a)
    for q in W.fibonacci(30):
        w.plate(o + (g * (q @ X) * 38 + u * (q @ UP) * 31 + t * (q @ Z) * 28) * k, g * (q @ X) + u * (q @ UP) + t * (q @ Z), W.tangent_pair(g * (q @ X) + u * (q @ UP) + t * (q @ Z))[0], (18 * k, 10 * k, 18 * k), dom)
    T.limb(w, [o + (g * 30 - u * 7) * k, o + (g * (30 + nose * 0.6) - u * 15) * k, o + (g * (30 + nose) - u * 20) * k], 17 * k, trim, 17 * k)
    for e in (-1, 1):
        w.plate(o + (g * 26 + t * 25 * e + u * 10) * k, g * 0.5 + t * e, u, (11 * k, 11 * k, 11 * k), trim)
        m = max(1, round(ears / 22))
        for i in range(m):
            w.plate(o + (-g * 10 + t * (17 + 5 * i) * e + u * (34 + 22 * i)) * k, g, u + 0.25 * t * e, ((19 - 6 * i / m) * k, 10 * k, 21 * k), dom if i < m - 1 or m == 1 else trim)
        if horns is not None:
            for i in range(5):
                b = 0.45 * i
                w.plate(o + (-g * (6 + 44 * math.sin(b)) + t * 12 * e + u * (34 + 40 * (1 - math.cos(b)) + 22 * math.sin(b))) * k, t, u * math.cos(b) - g * math.sin(b), ((14 - 2 * i) * k, 12 * k, 19 * k), horns)
        for x, bend in ((-74, -13), (62, 5)):
            T.limb(w, [h(x, legs + 14, 21 * e), h(x + bend, legs * 0.5, 23 * e), h(x, 5, 23 * e)], 11 * k, dom, 18 * k)
            w.plate(h(x + 4, 1, 23 * e), u, f, (17 * k, 10 * k, 24 * k), trim)
    b = (-96, top + 6)
    p = [h(*b)] + [h(b[0] + x, b[1] + y) for x, y in tail]
    T.limb(w, p, 9 * k, dom, 17 * k)


def fill(w, p, n, al, size, dom, part, near=455.0, far=1155.0):
    if fits(p, near, far):
        w.part = part
        w.plate(p, n, al, size, dom)


def ring(w, c, ax, r, n, size, dom, part, tilt=0.0, skip=None):
    """A ring of plates that look outwards. size is (how thick, how tall)."""
    x, y = W.tangent_pair(ax)
    for i in range(n):
        g = math.tau * (i + 0.5) / n
        if skip is not None and skip(g):
            continue
        o = x * math.cos(g) + y * math.sin(g)
        fill(w, c + o * r, o + ax * tilt, ax - o * tilt, (math.tau * r / n * 0.88, size[0], size[1]), dom[i % len(dom)] if isinstance(dom, tuple) else dom, part)


def tube(w, pts, radii, dom, part, n=12, step=46.0, bands=None, th=16):
    """A thick thing with a bend in it. bands says what colour it is, by how far along and which plate round."""
    P = [np.array(p, float) for p in pts]
    q = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for t in np.linspace(0, 1, 12, endpoint=False):
            q.append((0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3), i + t))
    q.append((P[-1], len(P) - 1.0))
    L = [0.0]
    for (a, _), (b, _) in zip(q, q[1:]):
        L.append(L[-1] + np.linalg.norm(b - a))
    m = max(1, round(L[-1] / step))
    for k in range(m):
        s = L[-1] * (k + 0.5) / m
        i = min(len(q) - 2, int(np.searchsorted(L, s)) - 1)
        i = max(0, i)
        f = (s - L[i]) / max(1e-6, L[i + 1] - L[i])
        p = q[i][0] * (1 - f) + q[i + 1][0] * f
        u = q[i][1] * (1 - f) + q[i + 1][1] * f
        ax = W.unit(q[i + 1][0] - q[i][0])
        r = float(np.interp(u, range(len(radii)), radii))
        x = W.unit(np.cross(ax, np.array([0.35, 0.1, -0.93])))
        y = np.cross(ax, x)
        for e in range(n):
            g = math.tau * (e + 0.5 * (k % 2)) / n
            o = x * math.cos(g) + y * math.sin(g)
            fill(w, p + o * r, o, ax, (math.tau * r / n * 0.88, th, L[-1] / m * 0.88), dom if bands is None else bands(u / (len(P) - 1), e), part, 448.0, 1150.0)


def sit(w, c, f, dom, k, arms, part, face=True):
    """Somebody sitting down, legs over the edge. c is the seat."""
    f = W.unit(np.array(f, float))
    s = np.cross(UP, f)
    w.part = part
    T.limb(w, [c + UP * 12 * k, c + UP * 46 * k, c + UP * 84 * k], 27 * k, dom, 20 * k)
    for j, e in enumerate((-1, 1)):
        T.limb(w, [c + s * 15 * k * e + UP * 12 * k, c + (s * 17 * e + f * 58) * k + UP * 12 * k, c + (s * 18 * e + f * 66) * k - UP * 52 * k], 13 * k, dom, 19 * k)
        x, y = arms[j]
        T.limb(w, [c + (s * 30 * e + UP * 78) * k, c + (s * 44 * e + f * 26 * x + UP * (62 + 34 * y)) * k, c + (s * 44 * e + f * 66 * x + UP * (76 + 66 * y)) * k], 10 * k, dom, 18 * k)
    hd = c + UP * 124 * k + f * 3 * k
    for q in W.fibonacci(34):
        w.plate(hd + q * 29 * k, q, W.tangent_pair(q)[0], (17 * k, 11, 17 * k), W.BLUE if q @ f > 0.2 else dom)
    for e in (-1, 1):
        w.plate(hd + (f * 31 + s * 11 * e + UP * 5) * k + f * 6, f, s, (9 * k, 11, 9 * k), dom)
    return hd


def ball(w, c, R, dom, part, s=42, th=13, col=None, keep=None):
    """An egg of loose plates. R is one radius or three; keep(q) says which plates to lay and col(q) their colour. Under R 24 it cuts itself away."""
    R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
    for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
        if keep is None or keep(q):
            fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, NEAR, FAR)


def rod(w, a, b, size, dom, part, step=44, band=0):
    """A straight square rod in lengths of step; every band-th length is pale."""
    a, b = np.array(a, float), np.array(b, float)
    L = np.linalg.norm(b - a)
    d = (b - a) / L
    k = max(1, round(L / step))
    n = Z if abs(d[2]) < 0.8 else UP
    for i in range(k):
        fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, NEAR, FAR)


def disc(w, c, n, R, dom, part, s=46, th=11, col=None):
    """A flat round of plates facing n. col(0 to 1) is the colour from the middle out."""
    n = W.unit(np.array(n, float))
    a, b = W.tangent_pair(n)
    m = max(1, round(R / s))
    for h in range(m + 1):
        rr = R * h / m
        k = max(1, round(math.tau * rr / s))
        for i in range(k):
            v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
            fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, NEAR, FAR)


def rows(w, c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):
    """A ball or an egg laid in rows, like bricks: tidier than ball, for anything great. col(q, row, i) is the colour."""
    R = np.array(R, float)
    sz = np.cross(sx, ax)
    n = max(4, round(math.pi * R.mean() / s))
    turn = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
    for m in range(n):
        ph = math.pi * (m + 0.5) / n
        k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
        for i in range(k):
            a = math.tau * (i + 0.5 * (m % 2)) / k
            q = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
            if not keep(q):
                continue
            e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R
            size = (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96)
            fill(w, c + turn(q * R), W.unit(turn(q / R)), W.unit(turn(e)), size, col(q, m, i), part, NEAR, FAR)


def spin(w, c, prof, part, col, s=60, th=13, a0=0.0, a1=math.tau, ax=UP, sx=X):
    """A pot, a bell or a skirt, turned on a wheel round ax. prof is [(height, radius), ...]; col(piece, angle, i) is the colour, and None leaves a gap.

    -90 degrees is the front."""
    c = np.array(c, float)
    ax = W.unit(np.array(ax, float))
    sx = W.unit(np.array(sx, float) - ax * (np.array(sx, float) @ ax))
    sz = np.cross(sx, ax)
    for m in range(len(prof) - 1):
        (y0, r0), (y1, r1) = prof[m], prof[m + 1]
        L = math.hypot(y1 - y0, r1 - r0)
        nn = max(1, round(L / s))
        for v in range(nn):
            t = (v + 0.5) / nn
            y, r = y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
            k = max(3, round(r * (a1 - a0) / s))
            for i in range(k):
                a = a0 + (a1 - a0) * (i + 0.5) / k
                C = col(m, a, i)
                if C is None:
                    continue
                o = sx * math.cos(a) + sz * math.sin(a)
                size = (r * (a1 - a0) / k * 0.92, th, L / nn * 0.93)
                fill(w, c + o * r + ax * y, W.unit(o * (y1 - y0) - ax * (r1 - r0)), (o * (r1 - r0) + ax * (y1 - y0)) / L, size, C, part, NEAR, FAR)


def hd(w, c, R, f, skin, hair, part, long=0.0):
    """A head that looks along f, with eyes, a smile and hair; long is how far down the plaits hang, in heads."""
    c = np.array(c, float)
    f = W.unit(np.array(f, float))
    s = W.unit(np.cross(UP, f))
    u = np.cross(f, s)
    ball(w, c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u > 0.45 or q @ f < -0.05 else skin)
    for e in (-1, 1):
        ball(w, c + f * R * 0.95 + s * R * 0.36 * e + u * R * 0.14, R * 0.15, W.BLUE, part, 14, 11)
    for e in (-1, 0, 1):
        p = c + f * R * (1.04 - 0.06 * abs(e)) + s * R * 0.17 * e - u * R * (0.4 - 0.07 * abs(e))
        fill(w, p, f, s, (R * 0.12, 12, R * 0.17), W.BLUE, part, NEAR, FAR)
    if long:
        for e in (-1, 1):
            plait = [c + s * e * R * 0.95 + u * R * 0.3, c + s * e * R * 1.15 - u * R * long * 0.5, c + s * e * R * (1.0 + 0.3 * long) - u * R * long]
            tube(w, plait, [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40)


def dog(w, c, f, dom, k, col, part, tail=0.6, up=0.0):
    """A dog sitting down. c is the ground under it, col its ears and collar; tail is how high it wags and up how far it looks up."""
    s = np.cross(UP, f)
    ball(w, c + UP * 46 * k - f * 26 * k, 46 * k, dom, part, 20 * k, 12)
    tube(w, [c + UP * 62 * k, c + UP * 96 * k + f * 14 * k, c + UP * 132 * k + f * 24 * k], [42 * k, 35 * k, 27 * k], dom, part, 8, 34 * k, th=11)
    h = c + UP * 176 * k + f * 36 * k
    look = W.unit(f + UP * up)
    ball(w, h, 34 * k, dom, part, 18 * k, 12)
    ball(w, h + look * 44 * k - UP * 8 * k, 21 * k, dom, part, 15 * k, 10)
    lay = lambda p, n, al, size, C: fill(w, p, n, al, size, C, part, NEAR, FAR)
    lay(h + look * 70 * k, look, UP, (17 * k, 12, 14 * k), W.BLUE)
    for e in (-1, 1):
        lay(h + s * e * 41 * k + UP * 2 * k - f * 6 * k, W.unit(s * e + UP * 0.25), UP, (30 * k, 11, 52 * k), col)
        lay(h + look * 36 * k + s * e * 14 * k + UP * 15 * k, look, UP, (12 * k, 12, 14 * k), W.BLUE)
        lay(c + f * 44 * k + s * e * 19 * k + UP * 46 * k, f, UP, (20 * k, 20 * k, 84 * k), dom)
    for n in range(8):
        o = s * math.cos(math.tau * n / 8) + f * math.sin(math.tau * n / 8)
        lay(c + UP * 134 * k + f * 25 * k + o * 38 * k, o, UP, (26 * k, 11, 17 * k), W.BLUE if n % 4 == 0 else col)
    for n in range(3):
        lay(c - f * (76 + 20 * n) * k + UP * (34 + 34 * n * tail) * k, s, W.unit(-f + UP * 1.5 * tail), (15 * k, 15 * k, 34 * k), dom)


def horse(w, c, f, dom, k, mane, part, ph=0.0, neck=0.8):
    """A horse that is going somewhere. c is the ground under it, ph where it is in its stride, neck how high it holds its head."""
    s = np.cross(UP, f)
    lay = lambda p, n, al, size, C: fill(w, p, n, al, size, C, part, NEAR, FAR)
    back = [c + UP * 118 * k - f * 84 * k, c + UP * 124 * k - f * 28 * k, c + UP * 120 * k + f * 28 * k, c + UP * 128 * k + f * 78 * k]
    tube(w, back, [33 * k, 37 * k, 36 * k, 32 * k], dom, part, 8, 38 * k, th=12)
    nk = W.unit(f + UP * neck)
    a0 = c + UP * 150 * k + f * 92 * k
    tube(w, [a0, a0 + nk * 44 * k, a0 + nk * 86 * k], [25 * k, 20 * k, 18 * k], dom, part, 6, 38 * k, th=12)
    h = a0 + nk * 104 * k
    nose = W.unit(f - UP * 0.35)
    for g in range(3):
        lay(h + nose * (4 + 30 * g) * k, np.cross(nose, s), nose, ((36 - 6 * g) * k, (38 - 7 * g) * k, 28 * k), W.BLUE if g == 2 else dom)
    for e in (-1, 1):
        lay(h - nose * 4 * k + UP * 34 * k + s * e * 12 * k, nose, W.unit(UP + s * 0.2 * e), (12 * k, 11, 26 * k), dom)
    for g in range(4):
        lay(a0 + nk * (12 + 26 * g) * k + np.cross(nk, s) * 30 * k, s, nk, (28 * k, 14, 24 * k), mane)
    for at, e, late in ((-74, -1, 0.0), (-74, 1, 3.1), (70, -1, 2.0), (70, 1, 5.2)):
        sw = 0.45 * math.sin(ph + late)
        for g in range(2):
            p = c + f * (at + sw * (22 + 52 * (1 - g))) * k + s * e * 22 * k + UP * (72 - 48 * g) * k
            lay(p, s, W.unit(UP - f * sw * (1 if g == 0 else -0.3)), ((20 - 3 * g) * k, (20 - 3 * g) * k, 45 * k), W.BLUE if g else dom)
    for g in range(3):
        lay(c + UP * (124 - 26 * g) * k - f * (126 + 9 * g) * k, s, W.unit(UP - f * (0.7 - 0.3 * g)), (17 * k, 15 * k, 28 * k), mane)
