"""It is a town, and none of it is from here.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hehadaplaceinwalesandheputeverythinginit"
SEED = 3741
NAME = "They Were Pulling It Down and He Said I Will Have It"
DESCRIPTION = "He had been looking for an island, and he wanted to build a town on it, and he looked for years. And then somebody asked him to sell a place for them, and it was five miles from his house. And it had not been anybody's for a long time, and there was a lady who had let it all grow, and she read to the dogs. And he bought it. And he put up a tower, and he painted it pink. And everywhere in the whole country they were pulling things down, and he had a telephone. And they said, we have got a ceiling, and it is on Monday. And he said, I will have it. And it came on a train, in a hundred bits, and it had Hercules on it, and he built a room underneath. And he had a colonnade from Bristol, and a front from a big house, and he had a dome, and it was only plywood, because he had run out. And he had windows painted on where there were not any, and a lady with a fish, cut out of iron. And he made the ones at the back smaller, so that they looked a long way off. And a man came to write a play, and it took him six days. And there was a boat, and it was stone, and it did not go anywhere. And he wore yellow stockings. And he called it a home for fallen buildings. And he was ninety when he stopped, and there was one more on the lorry."
SUBJECT = "Clough Williams-Ellis building Portmeirion in Wales from 1925 to 1975, the home for fallen buildings."
ORIGIN = {
    "maker": "a man in yellow stockings, with a telephone",
    "today": "he has got a ceiling coming on Monday",
    "needs": "one more, it is on the lorry",
}
WALLS, ROOFS, HILL = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
UP = np.array([0.0, 1.0, 0.0])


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


X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])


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


def build(w):
    P = lambda a, b, c: np.array([a, b, c], float)

    def ball(c, R, dom, part, s=42, th=13, col=None, keep=None):
        R = np.array(R if hasattr(R, "__len__") else (R, R, R), float)
        for q in W.fibonacci(max(8, int(12.6 * (R.mean() / s) ** 2))):
            if keep is None or keep(q):
                fill(w, c + q * R, q / R, W.tangent_pair(W.unit(q / R))[0], (s * 0.94, th, s * 0.94), col(q) if col else dom, part, 446, 1130)

    def rod(a, b, size, dom, part, step=44, band=0):
        a, b = np.array(a, float), np.array(b, float)
        L = np.linalg.norm(b - a)
        d = (b - a) / L
        k = max(1, round(L / step))
        n = Z if abs(d[2]) < 0.8 else UP
        for i in range(k):
            fill(w, a + d * L * (i + 0.5) / k, n, d, (size, size, L / k * 0.92), W.BLUE if band and i % band == band - 1 else dom, part, 446, 1130)

    def disc(c, n, R, dom, part, s=46, th=11, col=None):
        n = W.unit(np.array(n, float))
        a, b = W.tangent_pair(n)
        m = max(1, round(R / s))
        for h in range(m + 1):
            rr = R * h / m
            k = max(1, round(math.tau * rr / s))
            for i in range(k):
                v = a * math.cos(math.tau * i / k) + b * math.sin(math.tau * i / k)
                fill(w, c + v * rr, n, np.cross(n, v) if h else a, (s * 0.92, th, math.tau * rr / k * 0.92 if h else s), col(h / m) if col else dom, part, 446, 1130)
    def rows(c, R, s, th, part, col, keep=lambda q: True, ax=UP, sx=X):         # a ball or an egg, laid in rows like bricks
        R = np.array(R, float); sz = np.cross(sx, ax); n = max(4, round(math.pi * R.mean() / s))
        for m in range(n):
            ph = math.pi * (m + 0.5) / n; k = max(4, round(math.tau * R.mean() * math.sin(ph) / s))
            for i in range(k):
                a = math.tau * (i + 0.5 * (m % 2)) / k; l = np.array([math.sin(ph) * math.sin(a), math.cos(ph), -math.sin(ph) * math.cos(a)])
                if not keep(l): continue
                g = lambda v: sx * v[0] + ax * v[1] + sz * v[2]
                e = np.array([math.cos(ph) * math.sin(a), -math.sin(ph), -math.cos(ph) * math.cos(a)]) * R; fill(w, c + g(l * R), W.unit(g(l / R)), W.unit(g(e)), (math.tau * R.mean() * math.sin(ph) / k * 0.95, th, math.pi * np.linalg.norm(e) / n * 0.96), col(l, m, i), part, 446, 1130)
    def hd(c, R, f, skin, hair, part, long=0.0):
        c = np.array(c, float); f = W.unit(np.array(f, float)); s_ = W.unit(np.cross(UP, f)); u_ = np.cross(f, s_)
        ball(c, R, skin, part, max(26, R * 0.36), 12, lambda q: hair if q @ u_ > 0.45 or q @ f < -0.05 else skin)
        [ball(c + f * R * 0.95 + s_ * R * 0.36 * e + u_ * R * 0.14, R * 0.15, W.BLUE, part, 14, 11) for e in (-1, 1)]
        [fill(w, c + f * R * (1.04 - 0.06 * abs(e)) + s_ * R * 0.17 * e - u_ * R * (0.4 - 0.07 * abs(e)), f, s_, (R * 0.12, 12, R * 0.17), W.BLUE, part, 446, 1130) for e in (-1, 0, 1)]
        if long: [tube(w, [c + s_ * e * R * 0.95 + u_ * R * 0.3, c + s_ * e * R * 1.15 - u_ * R * long * 0.5, c + s_ * e * R * (1.0 + 0.3 * long) - u_ * R * long], [R * 0.24, R * 0.28, R * 0.1], hair, part, 7, 40) for e in (-1, 1)]
    # it was a home for fallen buildings, and it goes up a hill, and it goes all the way round
    for r in range(7):
        R = 430 + 84 * r; k = round(math.tau * R / 104)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; up_ = max(0, math.sin(a)); y = -560 + 190 * up_ + 24 * r * up_ + 12 * math.sin(4 * a + r); fill(w, P(math.cos(a) * R, y, math.sin(a) * R), W.unit(UP - 0.25 * P(math.cos(a), 0, math.sin(a)) * up_), P(-math.sin(a), 0, math.cos(a)), (79, 14, math.tau * R / k * 0.92), W.BLUE if (n * 3 + r) % 11 == 0 else HILL, "somebody had let it all grow", 446, 1130) if math.hypot(R, y) < 1110 else None
    def house(a0, R, y, W_, H, C_, kind, k_=1.0):
        a = math.radians(a0); o = P(math.cos(a), 0, math.sin(a)); t = P(-math.sin(a), 0, math.cos(a)); c = o * R + UP * y; z = 40 * k_; nx = max(2, round(W_ / z)); ny = max(2, round(H / z)); Dp = W_ * 0.8
        for sd, (nn, tt, off) in enumerate(((-o, t, Dp / 2), (t, o, W_ / 2), (-t, o, W_ / 2))):
            ww = W_ if sd == 0 else Dp; mx = max(2, round(ww / z))
            for i in range(mx):
                for j_ in range(ny):
                    x = -ww / 2 + ww * (i + 0.5) / mx; win = j_ % 2 == 1 and i % 2 == 1; fill(w, c + nn * off + tt * x + UP * H * (j_ + 0.5) / ny, nn, UP, (ww / mx * (0.55 if win else 0.93), 12, H / ny * 0.93), W.BLUE if win else C_, "a home for fallen buildings", 446, 1130)
        top = c + UP * H
        if kind == "gable":
            for e in (-1, 1): [fill(w, top + o * -e * Dp * 0.28 + UP * W_ * 0.16 + t * (-W_ / 2 + W_ * (i + 0.5) / nx), W.unit(UP - o * e * 0.62), t, (Dp * 0.68, 12, W_ / nx * 0.93), ROOFS if i % 4 else W.BLUE, "they were pulling it down and he said I will have it", 446, 1130) for i in range(nx)]
        elif kind == "dome":
            for m in range(5): p_ = math.radians(6 + 17 * m); rr = W_ * 0.56 * math.cos(p_); kk = max(5, round(math.tau * rr / (34 * k_))); [fill(w, top + (o * math.cos(v) + t * math.sin(v)) * rr + UP * W_ * 0.6 * math.sin(p_), W.unit((o * math.cos(v) + t * math.sin(v)) * math.cos(p_) + UP * math.sin(p_)), -o * math.sin(v) + t * math.cos(v), (W_ * 0.165, 11, math.tau * rr / kk * 0.9), W.BLUE if m == 1 else ROOFS, "a dome and it was only plywood", 446, 1130) for v in np.linspace(0, math.tau, kk, endpoint=False)]
            rod(top + UP * W_ * 0.6, top + UP * W_ * 0.95, 12, ROOFS, "a dome and it was only plywood", 30)
        elif kind == "tower":
            [fill(w, top + (o * math.cos(v) + t * math.sin(v)) * W_ * 0.42 + UP * 34, o * math.cos(v) + t * math.sin(v), UP, (W_ * 0.17, 14, 62), W.BLUE, "he put up a tower and he painted it pink", 446, 1130) for v in np.linspace(0, math.tau, 8, endpoint=False)]; [fill(w, top + UP * (76 + 34 * m) + (o * math.cos(v) + t * math.sin(v)) * W_ * (0.5 - 0.13 * m), W.unit(o * math.cos(v) + t * math.sin(v) + UP * 0.8), -o * math.sin(v) + t * math.cos(v), (44, 12, W_ * (0.4 - 0.1 * m)), ROOFS, "he put up a tower and he painted it pink", 446, 1130) for m in range(4) for v in np.linspace(0, math.tau, 7, endpoint=False)]
        elif kind == "arch":
            for i in range(5): x = (i - 2) * W_ * 0.42; tube(w, [c - o * (Dp / 2 + 70) + t * x, c - o * (Dp / 2 + 70) + t * x + UP * H * 0.6], [17, 15], WALLS, "he had a colonnade from Bristol", 7, 36, lambda t_, k: W.BLUE if t_ > 0.8 else WALLS)
            [fill(w, c - o * (Dp / 2 + 60) + t * W_ * 0.42 * (i - 1.5) + UP * (H * 0.6 + 24), UP, t, (90, 24, W_ * 0.39), ROOFS, "he had a colonnade from Bristol", 446, 1130) for i in range(4)]; [fill(w, top + UP * 12 + t * (-W_ / 2 + W_ * (i + 0.5) / nx) , UP, t, (Dp, 14, W_ / nx * 0.92), ROOFS, "he had a colonnade from Bristol", 446, 1130) for i in range(nx)]
    # he painted it pink, and he made the ones at the back smaller, so that they looked a long way off
    for a0, R, y, W_, H, C_, kind in ((-22, 740, -545, 190, 250, WALLS, "gable"), (6, 760, -520, 170, 300, WALLS, "arch"), (32, 780, -460, 160, 520, WALLS, "tower"), (56, 790, -390, 150, 230, ROOFS, "gable"), (76, 800, -360, 150, 330, WALLS, "dome"), (98, 800, -350, 170, 700, WALLS, "tower"), (120, 800, -370, 160, 260, WALLS, "gable"), (143, 790, -430, 180, 380, WALLS, "dome"), (168, 770, -510, 180, 290, ROOFS, "arch"), (196, 750, -545, 190, 440, WALLS, "tower")): house(a0, R, y, W_, H, C_, kind)
    # there was a boat, and it was stone, and it did not go anywhere
    c = P(330, -520, -620); f = W.unit(P(-0.95, 0, 0.2)); s_ = np.cross(UP, f)
    for m in range(4): [fill(w, c + f * (-220 + 440 * (i + 0.5) / 9) + s_ * e * (30 + 14 * m) * math.sin(math.pi * (0.1 + 0.84 * (i + 0.5) / 9)) ** 0.6 * 1.5 + UP * (30 * m), W.unit(s_ * e - UP * 0.4), f, (29, 14, 46), W.BLUE if m == 3 else WALLS if (i + m) % 4 else ROOFS, "a boat and it did not go anywhere", 446, 1130) for i in range(9) for e in (-1, 1)]
    for x, H in ((60, 300), (-90, 260)): rod(c + f * x + UP * 40, c + f * x + UP * H, 14, WALLS, "a boat and it did not go anywhere", 44); [fill(w, c + f * (x - 4) + UP * (H - 40 - 44 * m), s_, f, (40, 9, 60 + 34 * m), W.BLUE if m % 2 else ROOFS, "a boat and it did not go anywhere", 446, 1130) for m in range(4)]
    # he said, I will have it
    b = P(-270, -640, -660); g = W.unit(P(0.35, 0, -0.9)); man(w, b, UP, g, HILL, 1.9, ((0.9, 2.2), (1.3, 1.5)), 0.0, part="he said I will have it"); h = b + UP * 372; hd(h, 62, g, W.BLUE, ROOFS, "he said I will have it"); u = np.cross(UP, g)
    for e in (-1, 1): [fill(w, b + u * 38 * e + UP * (30 + 34 * m) + g * 34, g, UP, (52, 12, 30), ROOFS if m % 2 else W.BLUE, "he wore yellow stockings", 446, 1130) for m in range(3)]
    T_ = h + u * (-84) + g * 10; tube(w, [T_ + UP * 54, T_ + UP * 30, T_ - UP * 30, T_ - UP * 54], [34, 17, 17, 34], ROOFS, "he said I will have it", 7, 30)
    # there was one more on the lorry
    a_ = P(60, 640, -120); q = P(60, 330, -560)
    for i in range(4):
        for j_ in range(4): x = P(74 * (i - 1.5), -12 * (j_ % 2), 0) + P(0, 62 * (j_ - 1.5), 0); fill(w, P(80, 560, -540) + x + P(0, 0, 18 * ((i + j_) % 2)), W.unit(P(0.12 * (i - 1.5), 0.1 * (j_ - 1.5), -1)), UP, (62, 14, 54), (WALLS, ROOFS, W.BLUE)[(i + 2 * j_) % 3], "a ceiling with Hercules on it", 446, 1130)
    for i in range(-2, 3): fill(w, P(80 + 72 * i, 560 + 132 + 34 * (2 - abs(i)), -540), W.unit(P(0.42 * np.sign(i), 1, 0)), W.unit(P(1, -0.42 * np.sign(i), 0)), (40, 16, 70), ROOFS, "a ceiling with Hercules on it", 446, 1130)
    for e in (-1, 1): rod(P(80 + 170 * e, 720, -540), P(80, 880, -400), 10, W.BLUE, "a ceiling with Hercules on it", 46)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he said I will have it", "a boat and it did not go anywhere", "he put up a tower and he painted it pink", "a ceiling with Hercules on it")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "village": eye([-100, 200, -1000], [0, -200, 600], 80),
    "him": eye([-100, -250, -1750], [-200, -430, -650], 46),
    "boat": eye([250, -200, -1650], [300, -420, -600], 46),
}
PARTS = {"nucleus": "Weddingcake", "membrane": "Climbers", "cytoplasm": ("Leaf", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hollyhock", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Cherry", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.49},
    {"species": "Bramble", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "SeaPalm", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("EagleRay", "Time", 2), ("Pagurus", "Charge", 4), ("Harvestman", "Mass", 4), ("Stingray", "Mass", 2), ("Parthenope", "Space", 4))]
HIVES = []
