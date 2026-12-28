"""You can come out now. It is over. It has been over for ages.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theyforgottowriteitdownandnobodytoldtherussians"
SEED = 3988
NAME = "They Were at War for a Hundred Years and Nobody Said"
DESCRIPTION = "It is a town with a wall round it, and it was at war, it thinks, with the whole of Russia. And it used to be in Scotland and then it was in England, and then it was in Scotland, it was thirteen times. And so when they wrote things down they always said, England, and Scotland, and Berwick upon Tweed. And there was a war, and they wrote down who was having it, and they put Berwick. And then it was finished, and they wrote down who had finished it. And they forgot Berwick. And so it was just them. And it was a hundred and ten years. And then a man came from Russia, and he shook hands with the mayor, and it was all right. And the mayor said, you can tell the Russians that they can sleep in their beds now. And it is not even true, a man looked it up."
SUBJECT = "Berwick-upon-Tweed at war with Russia, Crimean War legend, border town walls, Mayor Robert Knox 1966, peace treaty"
ORIGIN = {
    "maker": "a mayor with a chain on, he is quite small",
    "today": "you can come out now, it is all over",
    "needs": "the bit of paper, and could somebody check it this time",
}
RUSSIA, WALL, MAYOR = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # they are shaking hands, that is the man from Russia and that is the mayor, and it is all right now
    PS = "they shook hands and it was all right"; FY = -810
    for (e, C, D2) in ((-1, RUSSIA, WALL), (1, MAYOR, WALL)):
        pts = [P(e * 940, 90, -330), P(e * 700, -180, -430), P(e * 420, -390, -560), P(e * 230, -430, -620)]
        tube(w, pts, [168, 156, 138, 118], C, PS, 13, 74, lambda t, k, C=C, D2=D2: W.BLUE if t > 0.84 else W.BLUE if k % 9 == 0 else C, th=14)
        hx = P(e * 96, -430, -640); ball(hx, P(130, 92, 100), C, PS, 44, 14)
        for g in range(4):
            for i in range(4): t = i / 3; fill(w, hx + P(-e * (66 + 62 * i), 48 - 36 * g + 6 * math.sin(t * 3), -96 + 26 * t * t), W.unit(P(-e * 0.2 * t, 0.1, -1)), W.unit(P(-e, -0.1, 0.25 * t)), (31, 34, 57), C, PS, 446, 1130) if (e > 0) == (g % 2 == 0) else None
        [fill(w, hx + P(-e * (24 + 48 * i), 90 + 12 * i, -40), W.unit(P(0, 0.5, -1)), W.unit(P(-e, 0.25, 0)), (40, 38, 50), C, PS, 446, 1130) for i in range(2)]
        [fill(w, P(e * (420 - 40 * i), -330 + 26 * i, -640 + 10 * i), W.unit(P(0, 0.4, -1)), UP, (24, 20, 24), D2 if D2 is not C else W.BLUE, PS, 446, 1130) for i in range(3)]
    # that is the list, it was who was in the war, and they forgot one, there is a gap
    PL = "they wrote down who had finished and they left one out"
    for i in range(13):
        for m in range(9):
            x = (i - 6) * 86; y = 430 + 74 * m; z = 210 - 250 * math.cos(m * 0.36) * 0.5 + 60 * abs(math.sin(m * 0.4)); q = P(x, y, z)
            if np.linalg.norm(q) > 1095 or np.linalg.norm(q) < 485 or abs(x) > 470: continue
            fill(w, q, W.unit(P(0, -0.15, -1)), X, (70, 11, 82), W.BLUE, PL, 446, 1130)
            if m in (2, 4, 6) and 1 < i < 11 and not (m == 2 and 3 < i < 10): fill(w, q + P(0, 0, -34), W.unit(P(0, -0.15, -1)), X, (30, 13, 40 + 26 * ((i * 5 + m) % 2)), (RUSSIA, WALL, MAYOR)[m // 2 - 1], PL, 446, 1130)
    for (y, z) in ((410, 60), (1010, 250)): [fill(w, P(x, y + math.sin(b) * 46, z + math.cos(b) * 46), P(0, math.sin(b), math.cos(b)), X, (50, 13, 88), W.BLUE if n % 3 == 0 else MAYOR, PL, 446, 1130) for x in [(i - 5.5) * 92 for i in range(12)] for n in range(6) for b in [math.tau * n / 6] if 490 < np.linalg.norm(P(x, y + math.sin(b) * 46, z + math.cos(b) * 46)) < 1090]
    q0 = P(150, 578, -40); [fill(w, q0 + P(12 * g, 40 * g, -26 * g), W.unit(P(-0.4, 0, -1)), W.unit(P(0.3, 1, -0.5)), (26 + 10 * g, 11, 46), MAYOR if g else RUSSIA, PL, 446, 1130) for g in range(4) if np.linalg.norm(q0 + P(12 * g, 40 * g, -26 * g)) > 490]
    # that is the town, it has got a wall right round it, and it has got points on
    PW = "it had got a wall round it, it had been taken thirteen times"
    pts = []
    for n in range(10): a = math.tau * n / 10 + 0.31; R = 830 if n % 2 == 0 else 620; pts.append(P(math.cos(a) * R, FY, math.sin(a) * R))
    for n in range(10):
        a_, b_ = pts[n], pts[(n + 1) % 10]; L = np.linalg.norm(b_ - a_); al = (b_ - a_) / L; nn = W.unit(np.cross(al, UP)); nn = nn if nn @ (a_ + b_) > 0 else -nn; k = max(1, round(L / 88))
        for i in range(k):
            for m in range(3): q = a_ + al * (L * (i + 0.5) / k) + UP * (40 + 74 * m); fill(w, q, W.unit(nn + UP * 0.2), al, (70, 16, L / k * 0.92), W.BLUE if (i + 2 * m + n) % 9 == 0 else WALL, PW, 446, 1130) if np.linalg.norm(q) < 1090 else None
            q = a_ + al * (L * (i + 0.5) / k) + UP * 268; fill(w, q, nn, al, (46, 26, L / k * 0.5), WALL if i % 2 else MAYOR, PW, 446, 1130) if np.linalg.norm(q) < 1090 else None
    # and those are the houses, and everybody in them thinks that there is a war on
    for i in range(24):
        a = i * W.GOLDEN; R = 120 + 480 * math.sqrt((i + 0.5) / 24); o = P(math.cos(a) * R, FY + 14, math.sin(a) * R); an = i * 0.9; u = P(math.cos(an), 0, math.sin(an)); v = P(-math.sin(an), 0, math.cos(an)); C = (RUSSIA, MAYOR)[i % 2]; PH = "they thought that there was a war on and nobody had come"
        [fill(w, o + s_ * 44 + UP * (34 + 62 * m), s_, UP, (80, 13, 58), W.BLUE if m and h2 % 2 == 0 else C, PH, 446, 1130) for m in range(2) for (h2, s_) in enumerate((u, -u, v, -v))]; [fill(w, o + u * e * 26 + UP * 158, W.unit(u * e + UP * 0.8), v, (66, 13, 94), WALL if i % 3 else W.BLUE, PH, 446, 1130) for e in (-1, 1)]
    # there is a man on the wall, he is still keeping a look out, he has been there for ages
    for (i, n) in enumerate((0, 2, 4, 6, 8)): p = pts[n]; c = P(p[0] * 0.93, FY + 236, p[2] * 0.93); f = W.unit(P(p[0], 0, p[2])); PG = "he was still keeping a look out, he had got a beard"; man(w, c, UP, f, (MAYOR, RUSSIA)[i % 2], 1.3, ((0.8, 1.5), (0.5, 0.2)), 0.1, part=PG); hd(c + UP * 255, 38, f, W.BLUE, WALL, PG, False); rod(c + f * 40 + UP * 40, c + f * 60 + UP * 400, 18, WALL, PG, 58, 3) if np.linalg.norm(c + f * 60 + UP * 400) < 1080 else None
    for r in range(12): R = 40 + 86 * r; k = max(5, round(math.tau * R / 92)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (80, 12, math.tau * R / k * 0.9), W.BLUE if (5 * n + r) % 14 == 0 else WALL if R > 700 and (n + r) % 2 else RUSSIA if (n + r) % 3 else MAYOR, "it was in Scotland and then it was in England", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY - 10, math.sin(a) * R)] if np.linalg.norm(q) < 1105]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "they shook hands and it was all right", "they wrote down who had finished and they left one out", "he was still keeping a look out, he had got a beard", "they thought that there was a war on and nobody had come")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "hands": eye([0, 0, -1950], [0, 0, 0], 80),
    "list": eye([-350, 700, -1700], [0, 640, 0], 50),
    "town": eye([850, 700, -1500], [0, -560, 0], 58),
}
PARTS = {"nucleus": "Clocks", "membrane": "Signals", "cytoplasm": ("Feather", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "NoddingMoss", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Muguet", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
    {"species": "BleedingHeart", "element": "Mass", "count": 3, "cap": 4, "sites": W.CLIMB, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Tarsier", "Charge", 4), ("Lemur", "Mass", 3), ("Hylobates", "Time", 4), ("Uroplatus", "Space", 4), ("Chlamydoselachus", "Charge", 4))]
HIVES = []
