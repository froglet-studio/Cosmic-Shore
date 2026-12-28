"""He is the best one in the world at doing statues, and it has snowed.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "itwasgonebythursdayandnobodydrewit"
SEED = 3795
NAME = "They Said That It Was the Best One He Ever Did"
DESCRIPTION = "He was eighteen, and he had not got any work. And his old master had died, and the old master's son was not very bright. And it was January. And it had never snowed like it, not in Florence, it was up to the door knobs, and the lions had got hats. And somebody came from the palace, running. And they said, he wants you. And he put on his boots, and he got his chisels, and he went. And the son was at the window in his dressing gown. And he said, I want a snow man. And the boy looked at him. And he was very proud, that boy, and he had a broken nose, and he did not like being laughed at. And there was a lot of snow. And he thought, well. And he went out into the yard, and he told them to make a pile. And they made one, as high as the balcony. And he walked round it. And then he started taking off the bits that he did not want. And it got dark, and they brought out some torches. And he had no gloves on. And nobody knows who it was, that he made. Nobody drew it. But they say that people came in off the street and stood there, and they stopped talking. And the son was very pleased, and he gave him his dinner, and he had him sit next to him. And it was cold all that week. And then it was Thursday, and it was a bit warmer, and there was a drip. It was on the end of the nose. And he was looking out of the window as well. And the next one he did in marble."
SUBJECT = "Michelangelo making a snowman for Piero de Medici in the courtyard of the Medici palace in Florence, January 1494."
ORIGIN = {
    "maker": "a boy with a broken nose, and he was very proud",
    "today": "it is Wednesday",
    "needs": "some gloves",
}
SNOW, PALACE, TORCH = W.TEAMS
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
    # nobody knows who it was, but this is as high as the balcony, and the core is his heart
    def sm(t, k): return W.BLUE if (k * 5 + int(t * 30)) % 13 == 0 else SNOW
    q_ = "it was the best one he ever did"
    for m in range(13):
        y = 520 - 84 * m; rx = (330, 500, 590, 600, 580, 560, 540, 530, 530, 540, 560, 580, 600)[m]; rz = (200, 300, 380, 450, 480, 480, 470, 460, 450, 440, 430, 420, 410)[m]; k = 34
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; q = P(math.cos(a) * rx, y, math.sin(a) * rz + 40)
            if (math.sin(a) < -0.45 and m > 0) or np.linalg.norm(q) < 470: continue
            fill(w, q, W.unit(P(math.cos(a) / rx, 0.0012 if m < 2 else 0, math.sin(a) / rz)), UP, (math.tau * (rx + rz) / 2 / k * 0.92, 7, 79), sm(m / 13, n), q_, 446, 1130)
    tube(w, [P(0, 500, 40), P(10, 600, 20), P(20, 660, 0)], [150, 112, 100], SNOW, q_, 14, 52, sm); h = P(30, 790, -30); ball(h, P(132, 166, 146), SNOW, q_, 52, 11, lambda q: W.BLUE if q[1] > 0.96 else SNOW); f = W.unit(P(-0.5, -0.1, -1)); s_ = np.cross(UP, f); [fill(w, h + f * (150 + 7 * i) + UP * (34 - 30 * i), W.unit(f + s_ * 0.3), UP, (30 + 5 * i, 24, 31), W.BLUE, q_, 446, 1130) for i in range(3)]; [(disc(h + f * 142 + s_ * 52 * e + UP * 26, W.unit(f + s_ * 0.4 * e), 22, PALACE, q_, 14, 10), fill(w, h + f * 146 + s_ * 52 * e + UP * 62, W.unit(f + UP * 0.4), s_, (22, 20, 62), W.BLUE, q_, 446, 1130)) for e in (-1, 1)]; fill(w, h + f * 146 - UP * 74, f, s_, (17, 13, 66), PALACE, q_, 446, 1130)
    for i in range(34): a = i * 2.39996; u = (i + 0.5) / 34; q = P(math.cos(a) * math.sqrt(1 - u * u), u, math.sin(a) * math.sqrt(1 - u * u)); (fill(w, h + q * P(156, 190, 170), q, W.tangent_pair(q)[0], (64, 24, 58), SNOW if i % 3 else W.BLUE, q_, 446, 1130) if (q @ f) < 0.62 and np.linalg.norm(h + q * P(156, 190, 170)) < 1070 else None)
    tube(w, [P(-480, 440, 20), P(-690, 180, -60), P(-700, -140, -160), P(-560, -400, -300)], [116, 104, 88, 70], SNOW, q_, 13, 56, sm); [tube(w, [P(-540, -430, -330) + X * 34 * j_, P(-500, -520, -370) + X * 30 * j_, P(-470, -580, -350) + X * 26 * j_], [22, 19, 13], SNOW if j_ % 2 else W.BLUE, q_, 6, 36) for j_ in range(-1, 3)]
    tube(w, [P(470, 440, 20), P(700, 240, -100), P(730, 40, -300), P(560, 200, -480)], [116, 104, 86, 66], SNOW, q_, 13, 56, sm); [tube(w, [P(540, 230, -500) + X * -30 * j_, P(500, 310, -540) + X * -30 * j_, P(470, 340, -480) + X * -30 * j_], [21, 18, 13], SNOW if j_ % 2 else W.BLUE, q_, 6, 36) for j_ in range(-1, 3)]
    # he had no gloves on, and he was taking off the bits that he did not want
    l0, l1 = P(-330, -860, -640), P(-250, -170, -560); d = W.unit(l1 - l0); [rod(l0 + X * 48 * e, l1 + X * 48 * e, 17, TORCH, "he was taking off the bits that he did not want", 60) for e in (-1, 1)]; [fill(w, l0 + d * 66 * i, -Z, X, (15, 13, 80), W.BLUE if i % 3 == 0 else TORCH, "he was taking off the bits that he did not want", 446, 1130) for i in range(1, 11)]
    b = l0 + d * 330 - Z * 60; man(w, b, UP, W.unit(P(0.15, 0, 1)), PALACE, 1.55, ((1.2, 2.4), (1.1, 1.8)), 0.5, part="he was taking off the bits that he did not want"); hd(b + UP * 304, 50, W.unit(P(0.7, 0.1, -0.7)), W.BLUE, TORCH, "he was taking off the bits that he did not want"); rod(b + P(80, 330, 40), b + P(120, 430, 20), 17, TORCH, "he was taking off the bits that he did not want", 40)
    for i in range(18): a = i * 2.4; q = P(-240 + 200 * math.cos(a) * ((i * 0.618) % 1), -820 + 420 * ((i * 0.7549) % 1), -700 + 60 * math.sin(a)); (fill(w, q, W.unit(P(math.sin(i), 1, math.cos(i))), X, (26, 18, 26), W.BLUE if i % 2 else SNOW, "he was taking off the bits that he did not want", 446, 1130) if np.linalg.norm(q) < 1090 else None)
    # and the son was at the window in his dressing gown
    for n in range(24):
        a = math.radians(-20 + 220 * n / 23); o = P(math.cos(a), 0, math.sin(a)); [fill(w, o * 960 + UP * (-560 + 104 * m), -o, UP, (math.radians(220 / 23) * 960 * 0.92, 7, 98), W.BLUE if m in (4, 9) else PALACE, "he was at the window in his dressing gown", 446, 1130) for m in range(10) if np.linalg.norm(o * 960 + UP * (-560 + 104 * m)) < 1090 and not (n % 4 == 2 and m in (2, 3, 6, 7))]
        if n % 4 == 2: [fill(w, o * 940 + UP * (-560 + 104 * mm - 40 * j_), -o, P(-math.sin(a), 0, math.cos(a)), (14, 12, 150), TORCH, "he was at the window in his dressing gown", 446, 1130) for mm in (3, 7) for j_ in (0, 2) if np.linalg.norm(o * 940 + UP * (-560 + 104 * mm)) < 1085]
    b = P(740, -230, -420); g = W.unit(P(-0.7, 0, -0.5)); [fill(w, b + P(66 * i, -10, 66 * j_), UP, X, (61, 15, 61), PALACE if (i + j_) % 2 else W.BLUE, "he was at the window in his dressing gown", 446, 1130) for i in (-1, 0, 1) for j_ in (-1, 0, 1)]; [tube(w, [b + P(66 * i, 0, -98), b + P(66 * i, 70, -98)], [16, 13], TORCH, "he was at the window in his dressing gown", 5, 34) for i in (-1, 0, 1)]; man(w, b, UP, g, TORCH, 1.3, ((1.1, 2.3), (1.1, 1.0)), 0.1, part="he was at the window in his dressing gown"); hd(b + UP * 255, 43, g, W.BLUE, PALACE, "he was at the window in his dressing gown", True)
    # it got dark and they brought out some torches, and people came in off the street and stood there
    for n in range(9):
        x = 60 + 105 * n if n < 7 else -640 - 110 * (n - 7); z = -690 + 0.00045 * x * x + 40 * (n % 2); b = P(x, -880 + 0.0001 * x * x, z); g = W.unit(P(-0.35, 0, 0.6) if x > 0 else P(0.4, 0, 0.4)); C_ = (PALACE, TORCH)[n % 2]
        if np.linalg.norm(b) > 1130: continue
        man(w, b, UP, g, C_, 1.2, ((1.2, 2.5), (0.4, 0.5)) if n % 2 else ((0.5, 0.5), (0.5, 0.5)), 0.1, part="people came in off the street and stood there"); hd(b + UP * 236, 40, W.unit(g + UP * 0.5), W.BLUE, C_, "people came in off the street and stood there", n % 3 == 0)
        if n % 2: t0 = b + np.cross(UP, g) * 60 + UP * 270 + g * 40; rod(t0, t0 + UP * 110, 14, PALACE, "it got dark and they brought out some torches", 44); [tube(w, [t0 + UP * 116 + P(math.cos(v), 0, math.sin(v)) * 14, t0 + UP * 160 + P(math.cos(v), 0, math.sin(v)) * 24, t0 + UP * 220], [16, 19, 4], TORCH if i % 3 else W.BLUE, "it got dark and they brought out some torches", 5, 32) for i, v in enumerate(np.linspace(0, math.tau, 4, endpoint=False))]
    for r in range(6): R = 340 + 122 * r; k = round(math.tau * R / 122); [fill(w, P(math.cos(a) * R, -890 + (330 if math.sin(a) > 0.1 else 0) + 12 * math.sin(5 * a + r), math.sin(a) * R), W.unit(UP + 0.1 * P(math.sin(5 * n), 0, math.cos(3 * n))), P(-math.sin(a), 0, math.cos(a)), (116, 9, math.tau * R / k * 0.92), W.BLUE if (n * 2 + r) % 6 == 0 else TORCH if r % 2 else SNOW, "it was up to the door knobs", 446, 1130) for n in range(k) for a in [math.tau * (n + 0.5 * (r % 2)) / k] if math.hypot(R, 890 - (330 if math.sin(a) > 0.1 else 0)) < 1112]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he was taking off the bits that he did not want", "he was at the window in his dressing gown", "people came in off the street and stood there", "it got dark and they brought out some torches")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chisel": eye([-100, -200, -1700], [-240, -420, -620], 44),
    "face": eye([-300, 600, -1700], [0, 620, -100], 50),
    "son": eye([550, -50, -1650], [700, -120, -430], 42),
}
PARTS = {"nucleus": "Heartbeat", "membrane": "Tracery", "cytoplasm": ("Snowflake", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Poinsettia", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Holly", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Spruce", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.43},
    {"species": "Cyclamen", "element": "Mass", "count": 3, "cap": 4, "sites": W.LEDGE, "scale": 0.35},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Bear", "Mass", 2), ("MuskOx", "Space", 2), ("Walrus", "Mass", 1), ("Wolf", "Time", 2), ("Elasmotherium", "Charge", 2))]
HIVES = []
