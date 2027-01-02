"""It is snowing, and she is on a tram, and the driver has got his head out.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "theytoldherthatitwouldputthedriveroff"
SEED = 3801
NAME = "She Thought of It on the Tram and Nobody Wanted One"
DESCRIPTION = "She was from Alabama, and she had come to look at New York. And it was winter, and it was the sort of snow that is half rain. And she was on a tram, and it was going very slowly, and she was cold. And she looked to see why. And the driver had got the window open. And he had got his head out, and there was ice in his eyebrows, and then he got out with a rag, and he wiped it, and he got in, and in one minute it was the same again. And everybody was just sitting there. And that was how it was done. And she thought, why does he not have an arm. And she got out her book, and she did a drawing, on her knee. And there was a handle on the inside, and you pulled it, and there was a rubber blade on the outside, and it went across, and there was a weight to bring it back. And you could take it off in the summer. And she went home and she had one made. And it worked. And she got a paper for it with a ribbon on. And she wrote to a company, and they wrote back. And they said that they did not think that there would be any money in it. And somebody else said that it would put the driver off, it going to and fro in front of him. And she put it in a drawer. And it was seventeen years, and the paper ran out. And then everybody had one. And they had two. And she lived to be eighty seven, and she used to go in cars. And if it rained she would look at it. And she would not say a word."
SUBJECT = "Mary Anderson, who invented the windscreen wiper after a snowy New York streetcar ride in the winter of 1902 to 1903."
ORIGIN = {
    "maker": "a lady from Alabama who had only come to look",
    "today": "it has gone across, and you can see out",
    "needs": "a rag, the driver has dropped his",
}
TRAM, LAMPS, SNOW = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # there was a rubber blade on the outside, and it went across
    pv = P(0, -640, -70); 
    for i in range(-8, 9):
        for m in range(-6, 9):
            q = P(96 * i + (48 if m % 2 else 0), 92 * m + 40, -60); v = q - pv; r = np.linalg.norm(v); a = math.degrees(math.atan2(v[1], v[0]))
            if abs(q[0]) > 800 or np.linalg.norm(q) < 450 or np.linalg.norm(q) > 1060: continue
            if 560 < r < 1190 and 38 < a < 142: continue
            fill(w, q + Z * 10 * math.sin(3 * i + 5 * m), W.unit(P(0.12 * math.sin(2 * i + m), 0.1 * math.cos(i + 3 * m), -1)), X, (87, 11 + 5 * ((i + m) % 3), 90), W.BLUE if (i * 2 + m) % 4 == 0 else SNOW, "it was the sort of snow that is half rain", 446, 1130)
    aa = math.radians(128); d = P(math.cos(aa), math.sin(aa), 0); s_ = P(-d[1], d[0], 0); [fill(w, pv + d * (60 + 74 * i) - Z * 40, -Z, d, (34 - 1.3 * i, 24, 68), LAMPS if i % 4 else W.BLUE, "there was a rubber blade on the outside and it went across", 446, 1130) for i in range(16) if 460 < np.linalg.norm(pv + d * (60 + 74 * i) - Z * 40) < 1100]; [fill(w, pv + d * (560 + 66 * i) - Z * 66 + s_ * 26, -Z, d, (22, 30, 60), TRAM, "there was a rubber blade on the outside and it went across", 446, 1130) for i in range(9)]; disc(pv - Z * 60, -Z, 56, LAMPS, "there was a rubber blade on the outside and it went across", 28, 24, lambda t: W.BLUE if t < 0.4 else LAMPS)
    for j_ in range(3): [fill(w, pv + P(math.cos(a), math.sin(a), 0) * (1000 + 34 * j_ - 60) - Z * (30 + 10 * j_), -Z, P(-math.sin(a), math.cos(a), 0), (16, 11, 78), W.BLUE if j_ == 1 else SNOW, "and you could see out", 446, 1130) for a in np.linspace(math.radians(44), math.radians(120), 15) if np.linalg.norm(pv + P(math.cos(a), math.sin(a), 0) * (1000 + 34 * j_ - 60)) < 1080]
    # she was on a tram, and it was going very slowly
    def frame(q, n_, t, L): fill(w, q, n_, t, (64, 38, L), W.BLUE if frame.i % 5 == 0 else TRAM, "she was on a tram and it was going very slowly", 446, 1130); frame.i += 1
    frame.i = 0
    for i in range(-8, 9): frame(P(98 * i, -590, -80), -Z, X, 92) if abs(98 * i) > 90 else None; frame(P(98 * i, 640 - 0.00022 * (98 * i) ** 2, -70), -Z, X, 92)
    for m in range(-5, 6): [frame(P(840 * e, 100 * m + 30, -70), -Z, UP, 94) for e in (-1, 1) if np.linalg.norm(P(840, 100 * m + 30, -70)) < 1080]
    for i in range(-7, 8): [fill(w, P(104 * i, -680 - 92 * m, -110 - 24 * m + 0.0002 * (104 * i) ** 2), W.unit(P(0, 0.1, -1)), X, (87, 16, 98), LAMPS if m == 1 and abs(i) > 4 else W.BLUE if (i + m) % 6 == 0 else TRAM, "she was on a tram and it was going very slowly", 446, 1130) for m in range(4) if np.linalg.norm(P(104 * i, -680 - 92 * m, -110)) < 1100]
    for e in (-1, 1): c = P(430 * e, -790, -230); disc(c, -Z, 92, LAMPS, "she was on a tram and it was going very slowly", 34, 13, lambda t: W.BLUE if t < 0.45 else LAMPS); [fill(w, c + P(math.cos(v), math.sin(v), 0) * 112 + Z * 8, P(math.cos(v), math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (56, 14, 66), TRAM, "she was on a tram and it was going very slowly", 446, 1130) for v in np.linspace(0, math.tau, 10, endpoint=False)]; [fill(w, c - Z * (80 + 74 * i) + P(math.cos(v), math.sin(v), 0) * (74 + 26 * i), P(math.cos(v), math.sin(v), 0), Z, (13, 11, 62), LAMPS, "she was on a tram and it was going very slowly", 446, 1130) for i in range(4) for v in np.linspace(i * 0.4, math.tau + i * 0.4, 7, endpoint=False) if np.linalg.norm(c - Z * (80 + 74 * i)) < 1080]
    # the driver had got his head out, and there was ice in his eyebrows
    b = P(700, 60, -330); g = W.unit(P(0.2, 0, -1)); tube(w, [P(760, -130, -90), P(740, -20, -190), P(710, 60, -290)], [96, 88, 66], LAMPS, "the driver had got his head out", 12, 44, lambda t, k: W.BLUE if k % 4 == 1 else LAMPS); h = P(690, 170, -370); hd(h, 74, g, W.BLUE, TRAM, "the driver had got his head out"); [fill(w, h + g * 74 + X * 28 * e + UP * 28, W.unit(g + UP * 0.3), X, (18, 24, 42), SNOW, "there was ice in his eyebrows", 446, 1130) for e in (-1, 1)]; [fill(w, h + g * 78 + X * 22 * (i - 1.5) - UP * (34 + 16 * (i % 2)), g, UP, (15, 13, 40), SNOW if i % 2 else W.BLUE, "there was ice in his eyebrows", 446, 1130) for i in range(4)]; tube(w, [h + UP * 44, h + UP * 104], [82, 84], TRAM, "the driver had got his head out", 11, 38, lambda t, k: W.BLUE if t < 0.4 else TRAM); fill(w, h + UP * 60 + g * 92, W.unit(UP + g * 0.4), X, (52, 11, 104), LAMPS, "the driver had got his head out", 446, 1130); tube(w, [P(640, 20, -330), P(560, 60, -430), P(520, 160, -470)], [32, 27, 20], LAMPS, "he got out with a rag", 7, 38); [fill(w, P(500 - 20 * i, 200 - 24 * i, -484), W.unit(P(0.2 * i, 0.3, -1)), X, (52, 10, 50), W.BLUE, "he got out with a rag", 446, 1130) for i in range(2)]
    # and she got out her book, and she did a drawing on her knee
    c = P(-420, -760, -600); [fill(w, c + P(66 * i, 0, 60 * j_), UP, X, (61, 16, 55), TRAM if (i + j_) % 2 else W.BLUE, "she got out her book and she did a drawing on her knee", 446, 1130) for i in range(-1, 2) for j_ in (0, 1)]; [fill(w, c + P(66 * i, 60 + 60 * m, 90), -Z, X, (56, 14, 61), TRAM if m else W.BLUE, "she got out her book and she did a drawing on her knee", 446, 1130) for i in range(-1, 2) for m in range(3)]; b = c + UP * 14; g = W.unit(P(0.45, 0, -0.9)); s_ = np.cross(UP, g); sit(w, b + UP * 30, g, LAMPS, 1.7, ((1.1, 1.4), (1.1, 1.3)), "she got out her book and she did a drawing on her knee"); h = b + UP * 240; hd(h, 52, g, W.BLUE, TRAM, "she got out her book and she did a drawing on her knee", True); disc(h + UP * 46, W.unit(UP + s_ * 0.2), 112, LAMPS, "she had come to look at New York", 34, 11, lambda t: W.BLUE if 0.4 < t < 0.7 else LAMPS); [ball(h + UP * 66 + P(math.cos(v) * 44, 10, math.sin(v) * 44), 26, SNOW if i % 2 else TRAM, "she had come to look at New York", 15, 9) for i, v in enumerate(np.linspace(0, math.tau, 5, endpoint=False))]
    q = b + g * 170 + UP * 132; nn = W.unit(-Z * 0.8 + UP * 0.6); uu = W.unit(UP - nn * nn[1]); s2 = np.cross(nn, uu); [fill(w, q + s2 * 44 * e + uu * 30 * z, nn, uu, (80, 12, 55), W.BLUE, "she got out her book and she did a drawing on her knee", 446, 1130) for e in (-1, 1) for z in (-1, 1)]; [fill(w, q + nn * 15 + P(0, 0, 0) + s2 * (-60 + 10 * i) + uu * (-40 + 14 * i), nn, W.unit(s2 * 0.6 + uu), (8, 10, 16), TRAM, "she got out her book and she did a drawing on her knee", 446, 1130) for i in range(6)]
    for i in range(150): a = i * 2.39996; R = 540 + 500 * ((i * 0.7549) % 1); q = P(math.cos(a) * R, -700 + 1500 * ((i * 0.5698) % 1), math.sin(a) * R); (fill(w, q, W.unit(P(math.sin(i), 1, math.cos(3 * i))), X, (24, 10, 24), SNOW if i % 3 else W.BLUE, "it was the sort of snow that is half rain", 446, 1130) if 520 < np.linalg.norm(q) < 1090 else None)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "the driver had got his head out", "there was ice in his eyebrows", "she got out her book and she did a drawing on her knee", "there was a rubber blade on the outside and it went across")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "driver": eye([600, 200, -1500], [670, 120, -350], 44),
    "drawing": eye([-300, -350, -1650], [-400, -570, -600], 42),
    "blade": eye([500, 400, -1700], [-100, 100, -60], 66),
}
PARTS = {"nucleus": "Gears", "membrane": "Gaslights", "cytoplasm": ("Snowflake", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GlacierMouse", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 1.4},
    {"species": "Poinsettia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "WindPine", "element": "Time", "count": 2, "cap": 3, "sites": W.BED, "scale": 0.35},
    {"species": "Spruce", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.43},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Waxwing", "Space", 3), ("Saiga", "Time", 4), ("Walrus", "Mass", 2), ("Siskin", "Charge", 4), ("Smilodon", "Space", 2))]
HIVES = []
