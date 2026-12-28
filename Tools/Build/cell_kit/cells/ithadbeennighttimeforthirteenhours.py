"""He is the king, and he has come dressed as the sun, and he is fourteen.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadbeennighttimeforthirteenhours"
SEED = 3785
NAME = "He Was the Last One On and He Came Up Through the Floor"
DESCRIPTION = "It was a dance, and it was about the night. And it went on all night, so that was fair. And it began when it was dark, and it was three hours, and then it was another three hours. And there was a lady who was the moon, and she had gone out, because she was in love, and nobody could see. And there were some men being robbers, and there were some being witches, and there was a house on fire, and two people came out of it with a cat. And there were some people with no legs, and then they had got legs. And there was a dream. And the king was in it, and he had been in it already, he had been a flower, and he had been a fortune teller, and he had been cold. And he was fourteen. And his mother was watching, and all the cross dukes were watching, the ones who had chased him out of his bed when he was little. And it was the end of the night. And there was somebody who was the dawn, and she had a watering can with dew in. And they all looked. And he came up. And he was gold. He had gold on his shoes, and he had suns on his knees, and he had a big one on the front, and he had feathers on his head, and they were on fire, or they looked like it. And he put his foot out. And he did not smile. And everybody in the room had to put their hand up over their eyes. And he thought, I will keep this. And he did. He kept it for seventy two years."
SUBJECT = "Louis XIV dancing as Apollo the Rising Sun in the Ballet Royal de la Nuit in Paris on 23 February 1653."
ORIGIN = {
    "maker": "his mother, and a man who was good at suns",
    "today": "it is morning, and he has got his foot out",
    "needs": "some shade",
}
NIGHT, DUKES, SUN = W.TEAMS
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
    # he was the sun, and the core is what it feels like
    N = 24
    for n in range(N):
        a = math.tau * n / N + 0.13; o = P(math.cos(a), math.sin(a), 0); t = P(-math.sin(a), math.cos(a), 0)
        if o[1] < -0.86: continue
        if n % 2 == 0:
            for i in range(8): r = 500 + 74 * i; W_ = 104 * (1 - i / 8.6); fill(w, o * r - Z * 60, -Z, o, (W_, 13, 70), W.BLUE if i % 4 == 1 else SUN, "and he was gold", 446, 1130)
        else:
            for i in range(7): r = 496 + 66 * i; fill(w, o * r + t * 30 * math.sin(i * 1.15) - Z * 30, -Z, W.unit(o + t * 0.5 * math.cos(i * 1.15)), (66 * (1 - i / 9), 13, 66), DUKES if i in (2, 5) else SUN, "and he was gold", 446, 1130)
    # and he had come up through the floor, and he put his foot out
    b = P(0, -800, -640); g = P(0, 0, -1); man(w, b, UP, g, SUN, 1.75, ((1.0, 2.0), (1.0, 2.0)), 0.6, part="he put his foot out and he did not smile"); h = b + UP * 343; hd(h, 56, g, W.BLUE, DUKES, "he put his foot out and he did not smile", True)
    [fill(w, h + P(math.cos(v), math.sin(v), 0) * (92 + 26 * (i % 2)) - Z * -6, -Z, P(math.cos(v), math.sin(v), 0), (20, 11, 58 + 50 * (i % 2)), SUN if i % 2 else W.BLUE, "he had feathers on his head and they were on fire", 446, 1130) for i, v in enumerate(np.linspace(-0.25, math.pi + 0.25, 15))]; [fill(w, h + UP * (126 + 40 * m) + X * 40 * z + Z * 12, -Z, UP, (30, 11, 38), SUN if (m + z) % 2 else W.BLUE, "he had feathers on his head and they were on fire", 446, 1130) for m in range(2) for z in (-1, 0, 1)]
    [fill(w, b + UP * 172 + P(math.cos(v), -0.35, math.sin(v)) * 86, W.unit(P(math.cos(v), 0.6, math.sin(v))), W.unit(P(math.cos(v), -1, math.sin(v))), (34, 11, 72), SUN if i % 2 else W.BLUE, "he put his foot out and he did not smile", 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 12, endpoint=False))]; disc(b + UP * 255 - Z * 62, -Z, 38, W.BLUE, "he put his foot out and he did not smile", 18, 9); [fill(w, b + UP * 255 - Z * 58 + P(math.cos(v), math.sin(v), 0) * 58, -Z, P(math.cos(v), math.sin(v), 0), (14, 9, 32), DUKES, "he put his foot out and he did not smile", 446, 1130) for v in np.linspace(0, math.tau, 8, endpoint=False)]
    for m in range(3): [fill(w, P(math.cos(v) * (150 + 60 * m), -816 - 36 * m, -640 + math.sin(v) * (110 + 46 * m)), P(math.cos(v), 0.4, math.sin(v)), P(-math.sin(v), 0, math.cos(v)), (34, 12, 58), DUKES if m % 2 else NIGHT, "he came up through the floor", 446, 1130) for v in np.linspace(0, math.tau, 14 + 5 * m, endpoint=False)]
    # it had been night time, and it was clouds, and it had been thirteen hours
    for m in range(5):
        for n in range(26):
            a = math.radians(-14 + 208 * n / 25) if m > 1 else math.tau * n / 26; R = 640 + 86 * m; q = P(math.cos(a) * R, -560 - 40 * m + 40 * math.sin(4 * a + 2 * m) if m < 3 else -640 + 230 * (m - 2) + 60 * math.sin(5 * a + m), math.sin(a) * R); (ball(q, P(62, 40, 56), NIGHT, "it was about the night", 44, 10, lambda v: W.BLUE if v[1] > 0.7 else NIGHT, lambda v: v[1] > -0.3) if np.linalg.norm(q) < 1060 and not (q[2] < -420 and abs(q[0]) < 560) else None)
    for i in range(22): a = math.radians(196 - 212 * i / 21); q = P(math.cos(a) * 960, 90 + math.sin(a) * 830, 330 + 60 * (i % 3)); ([fill(w, q, -Z, P(math.cos(v), math.sin(v), 0), (17, 9, 88), W.BLUE if i % 2 else NIGHT, "it was about the night", 446, 1130) for v in (0, math.pi / 3, math.pi * 2 / 3)] if np.linalg.norm(q) < 1090 else None)
    # there was a lady who was the moon, and there was one who was the dawn, and she had a watering can
    def lady(b, g, C_, C2, k_, part):
        for m in range(5): R = (92, 80, 66, 50, 38)[m] * k_; [fill(w, b + UP * (24 + 46 * m) * k_ + P(math.cos(v), 0, math.sin(v)) * R, W.unit(P(math.cos(v), 0.3, math.sin(v))), UP, (math.tau * R / 10 * 0.88, 10, 43 * k_), C2 if m == 1 or i % 5 == 2 else C_, part, 446, 1130) for i, v in enumerate(np.linspace(0, math.tau, 10, endpoint=False))]
        tube(w, [b + UP * 236 * k_, b + UP * 290 * k_], [30 * k_, 42 * k_], C_, part, 8, 40); hd(b + UP * 344 * k_, 38 * k_, g, W.BLUE, C2 if C2 is not W.BLUE else C_, part, True)
    b = P(-430, -790, -520); g = W.unit(P(0.5, 0, -1)); lady(b, g, NIGHT, W.BLUE, 1.2, "there was a lady who was the moon"); h = b + UP * 412; [fill(w, h + UP * 40 + P(math.cos(v) * 88, math.sin(v) * 88 + 40, 0), P(math.cos(v), math.sin(v), 0), P(-math.sin(v), math.cos(v), 0), (22, 30 * math.sin((v + 2.9) / 2.66 * math.pi) + 10, 40), W.BLUE, "there was a lady who was the moon", 446, 1130) for v in np.linspace(-2.9, -0.24, 8)]
    b = P(430, -790, -520); g = W.unit(P(-0.5, 0, -1)); lady(b, g, DUKES, SUN, 1.2, "somebody was the dawn and she had a watering can"); q = b + P(-120, 330, -60); tube(w, [b + P(-40, 320, -20), q], [15, 13], DUKES, "somebody was the dawn and she had a watering can", 6, 34); tube(w, [q - UP * 60, q + UP * 10], [40, 34], W.BLUE, "somebody was the dawn and she had a watering can", 8, 34); tube(w, [q - X * 34 - UP * 40, q - X * 110 + UP * 10], [12, 18], W.BLUE, "somebody was the dawn and she had a watering can", 5, 32); [ball(q + P(-130 - 14 * i, -10 - 40 * i, 10 * math.sin(3 * i)), 9, NIGHT, "somebody was the dawn and she had a watering can", 8, 8) for i in range(4)]
    # all the cross dukes were watching, and they had to put their hands up over their eyes
    for n in range(12):
        x = -720 + 131 * n; b = P(x, -1010 + 0.00028 * x * x, -430 - 60 * (n % 2)); 
    for n in range(14):
        a = math.radians(-20 + 220 * n / 13); o = P(math.cos(a), 0, math.sin(a)); b = o * 850 - UP * 380 ; g = -o; C_ = (DUKES, DUKES, NIGHT)[n % 3]; man(w, b, UP, g, C_, 1.25, ((0.9, 2.5), (0.3, 0.4)), 0.2, part="all the cross dukes were watching") if np.linalg.norm(b) < 1080 else None; hd(b + UP * 246, 42, g, W.BLUE, C_, "all the cross dukes were watching", True); disc(b + UP * 280, UP, 62, C_, "all the cross dukes were watching", 28, 10); fill(w, b - UP * 24, UP, P(-math.sin(a), 0, math.cos(a)), (120, 14, 190), W.BLUE if n % 3 == 0 else DUKES, "all the cross dukes were watching", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he put his foot out and he did not smile", "there was a lady who was the moon", "somebody was the dawn and she had a watering can", "all the cross dukes were watching")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "king": eye([0, -350, -1700], [0, -470, -640], 46),
    "moon": eye([-500, -300, -1650], [-420, -520, -500], 44),
    "dukes": eye([0, 500, -1700], [0, -200, 400], 70),
}
PARTS = {"nucleus": "Candles", "membrane": "Festmasks", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Aurora", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.2},
    {"species": "GhostOrchid", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.41},
    {"species": "InkCap", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "MorningGlory", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.51},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("MoonMoth", "Time", 4), ("VampireSquid", "Mass", 4), ("Whale", "Space", 2), ("SeaAngel", "Charge", 4), ("Acherontia", "Mass", 4))]
HIVES = []
