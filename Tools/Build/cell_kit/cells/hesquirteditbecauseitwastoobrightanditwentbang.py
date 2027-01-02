"""Who did that? Nobody did that. The light has gone off again.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hesquirteditbecauseitwastoobrightanditwentbang"
SEED = 3966
NAME = "They Stayed Up to See Who Kept on Putting the Light Out"
DESCRIPTION = "It is an octopus and he has got his arms over the edge. And all of the lights kept going out, in the whole place, and all of the pumps stopped. And they had a man to look at it, and he said, there is nothing the matter with it. And it did it again the next night. And so they all got sleeping bags, and they lay down on the floor, and they waited. And it was him. He did not like the big light over his tank, it was too bright. And so he climbed up to the top and he squirted it. And it went bang. And he was only bored, it was winter and it was shut. And he threw a stone at the glass, and he juggled the hermit crabs, and they did not like that. And he moved all of his things round, to make it look better. And they moved the light up a bit. And they gave him a chess set."
SUBJECT = "Otto the octopus, Sea Star Aquarium Coburg Germany 2008, short circuit by squirting the spotlight, juggling hermit crabs"
ORIGIN = {
    "maker": "an octopus, he was not doing anything",
    "today": "the light has gone off again, has it, how funny",
    "needs": "a crab, no, not that one, he is juggling it",
}
TANK, LAMP, OTTO = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # it is the big light, and it was too bright, and the core is the bulb, and it has just gone bang
    FY = -790; PL = "it was too bright and it was on all night"
    for r in range(7):
        t = r / 6; y = 800 - 440 * t; R = 130 + 470 * t ** 0.8; k = max(9, round(math.tau * R / 92))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) < 1100: fill(w, q, W.unit(P(math.cos(a), 1.0, math.sin(a))), W.unit(P(math.cos(a), -0.95, math.sin(a))), (math.tau * R / k * 0.93, 15, 88), W.BLUE if (2 * n + r) % 11 == 0 else TANK if r == 6 else LAMP, PL, 446, 1130)
    rod(P(0, 830, 0), P(0, 1080, 0), 40, TANK, PL, 60, 2)
    for i in range(17):
        a = math.tau * i / 17; v = 0.42 * math.sin(i * 2.4) - 0.05; d = W.unit(P(math.cos(a), v, math.sin(a)))
        if d[2] < -0.75: continue
        T = W.unit(np.cross(d, UP)); U = np.cross(T, d)
        for g in range(5): q = d * (500 + 74 * g) + T * 30 * (-1) ** g; (fill(w, q, W.unit(U), W.unit(d + T * 0.8 * (-1) ** (g + 1) * -1), (34 - 5 * g, 15, 84), W.BLUE if g == 0 or i % 3 == 0 else LAMP, "it went bang and it was all dark", 446, 1130) if np.linalg.norm(q) < 1090 and q[1] < 330 else None)
    # that is his tank, and there he is, he has got out at the top a bit, and he is squirting it
    c = P(0, -590, -560); PT0 = "he climbed right up to the top and he squirted it"; hx, hz = 330, 210
    for m in range(5):
        y = FY + 40 + 74 * m
        for (n_, s2, H, L) in ((-Z, X, hz, hx), (Z, X, hz, hx), (X, Z, hx, hz), (-X, Z, hx, hz)):
            k = round(2 * L / 84)
            for i in range(k):
                q = P(c[0], y, c[2]) + n_ * H + s2 * (-L + (i + 0.5) * 2 * L / k)
                if np.linalg.norm(q) > 1100 or np.linalg.norm(q) < 470 or (n_[2] < 0 and 0 < m < 4 and 0 < i < k - 1): continue
                fill(w, q, n_, UP, (2 * L / k * 0.93, 15, 69), W.BLUE if m == 4 or (i + m) % 5 == 0 else TANK, "that is his tank and it had got rocks in", 446, 1130)
    h = P(0, -470, -590); ball(h + P(-60, 20, 0), P(104, 122, 100), OTTO, PT0, 36, 14); ball(h + P(-20, -70, -10), P(112, 74, 100), OTTO, PT0, 34, 14); [ball(h + P(-20 + e * 62, -44, -98), P(28, 31, 22), LAMP, PT0, 20, 13) for e in (-1, 1)]; [fill(w, h + P(-20 + e * 62, -44, -124), -Z, X, (12, 13, 32), OTTO, PT0, 446, 1130) for e in (-1, 1)]
    ARM = [([(-90, -90, -40), (-240, -40, -60), (-360, 0, -40), (-430, -90, -30), (-400, -210, -40)], 0), ([(60, -90, -40), (210, -30, -80), (350, -10, -70), (450, -110, -40), (430, -230, -30)], 0), ([(-50, -110, -70), (-120, -190, -150), (-60, -260, -200), (40, -250, -190)], 0), ([(20, -110, -70), (100, -180, -150), (200, -200, -190), (230, -110, -200)], 0), ([(-80, -80, 60), (-260, 40, 80), (-400, 160, 60), (-440, 290, 10)], 1), ([(60, -80, 60), (240, 50, 90), (400, 190, 60), (420, 330, 0)], 1)]
    for (pts, up) in ARM: tube(w, [h + P(*p) for p in pts], [40, 34, 28, 22, 14][:len(pts)], OTTO, PT0, 7, 38, lambda t, k: W.BLUE if k % 3 == 2 else OTTO)
    for i in range(16): t = i / 15; q = P(10, -540 + 0 * t, -700) * (1 - t) + P(60, -270, -430) * t + P(150, 190, -90) * math.sin(math.pi * t); r_ = 17 + 20 * t; (ball(q + P(8 * math.sin(i * 2), 0, 0), P(r_, r_, r_), W.BLUE if i % 2 else TANK, "he squirted it and it went bang", 20, 13) if np.linalg.norm(q) > 474 else None)
    # he is juggling the crabs, and they do not like it
    for i in range(7):
        a = math.pi * (i + 0.5) / 7; q = h + P(-440 * math.cos(a) * 1.0, 330 + 170 * math.sin(a), 10); 
        if abs(q[0]) < 400 and q[1] > -420 and q[1] < 420: q = q + P(math.copysign(1, q[0] + 0.1) * (440 - abs(q[0])), 60 * (i % 3), 0)
        ball(q, P(46, 30, 36), LAMP, "he juggled the crabs and they did not like it", 24, 13); [fill(w, q + P(e * (48 + 10 * g), -14 + 6 * g, (g - 1) * 26), W.unit(P(0.2 * e, 1, 0)), W.unit(P(e, -0.5, (g - 1) * 0.5)), (12, 12, 40), W.BLUE if g == 1 else LAMP, "he juggled the crabs and they did not like it", 446, 1130) for e in (-1, 1) for g in range(3)]; [ball(q + P(e * 60, 34, -20), P(20, 24, 16), LAMP, "he juggled the crabs and they did not like it", 17, 12) for e in (-1, 1)]
    # they are all in their sleeping bags, they are waiting to see who it is
    for i in range(7):
        a = math.radians((-162, 172, 140, 105, 68, 32, -4)[i]); d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); o = d * 700 + UP * (FY + 74); C = (LAMP, TANK)[i % 2]
        for g in range(6): rr = (40, 56, 66, 70, 72, 66)[g]; [fill(w, o - T * 170 + T * 62 * g + (d * math.cos(b) + UP * math.sin(b)) * rr, d * math.cos(b) + UP * math.sin(b), T, (math.tau * rr / 9 * 0.9, 14, 57), W.BLUE if g % 3 == 2 and n % 2 else C, "they slept on the floor and they waited for him", 446, 1130) for n in range(9) for b in [math.tau * n / 9]]
        hd(o + T * 246, 44, W.unit(UP - d * 0.6), W.BLUE, OTTO, "they slept on the floor and they waited for him", i % 3 == 0)
    c2 = P(690, FY + 14, -430); f2 = W.unit(P(-0.8, 0, -0.3)); man(w, c2, UP, f2, LAMP, 1.75, ((0.9, 2.9), (0.6, 2.6)), 0.1, part="he said there is nothing the matter with it"); hd(c2 + UP * 343, 50, f2, W.BLUE, TANK, "he said there is nothing the matter with it", False); [fill(w, c2 + P(-150, 40 + 58 * m, -60), f2, UP, (84, 60, 53), W.BLUE if m else TANK, "he said there is nothing the matter with it", 446, 1130) for m in range(2)]
    # and that is his chess set, it is his turn
    o = P(-560, FY + 50, -520); [fill(w, o + P((i - 1.5) * 52, 0, (j_ - 1.5) * 52), UP, X, (48, 34, 48), W.BLUE if (i + j_) % 2 else OTTO, "and they gave him a chess set so he would stop", 446, 1130) for i in range(4) for j_ in range(4)]; [rod(o + P((i - 1.5) * 52, 26, (j_ - 1.5) * 52), o + P((i - 1.5) * 52, 84, (j_ - 1.5) * 52), 22, TANK if j_ > 1 else LAMP, "and they gave him a chess set so he would stop", 30) for (i, j_) in ((0, 0), (2, 0), (1, 1), (3, 2), (1, 3), (0, 3))]
    for r in range(11): R = 50 + 90 * r; k = max(6, round(math.tau * R / 98)); [fill(w, q, UP, P(-math.sin(a), 0, math.cos(a)), (84, 11, math.tau * R / k * 0.9), W.BLUE if (n + 2 * r) % 6 == 0 else OTTO if (n + r) % 2 else TANK, "all of the pumps had stopped and it was quiet", 446, 1130) for n in range(k) for a in [math.tau * n / k] for q in [P(math.cos(a) * R, FY, math.sin(a) * R)] if np.linalg.norm(q) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he climbed right up to the top and he squirted it", "he squirted it and it went bang", "he juggled the crabs and they did not like it", "they slept on the floor and they waited for him", "and they gave him a chess set so he would stop")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "lamp": eye([0, 250, -1950], [0, -40, 0], 72),
    "otto": eye([150, -250, -1850], [0, -490, -600], 44),
    "asleep": eye([700, 1100, -1300], [0, -250, 0], 60),
}
PARTS = {"nucleus": "Lightship", "membrane": "Neurons", "cytoplasm": ("Drop", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "WindPine", "element": "Time", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Houseleek", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "MossCampion", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Llareta", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Stag", "Time", 2), ("Echidna", "Mass", 3), ("Lemur", "Mass", 3), ("Dimetrodon", "Charge", 2), ("Rupicola", "Space", 4))]
HIVES = []
