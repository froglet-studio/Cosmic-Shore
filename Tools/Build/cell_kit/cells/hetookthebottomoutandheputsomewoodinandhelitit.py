"""Stand over there. When I blow this, do not come and look.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "hetookthebottomoutandheputsomewoodinandhelitit"
SEED = 3986
NAME = "He Had a Little Trumpet and He Blew It When It Was Going"
DESCRIPTION = "It is a chimney and it is as high as a cathedral and it is falling over. And there was a man in a flat cap, and he mended them, he went up on ladders, he tied them on himself. And then nobody wanted chimneys any more. And everybody else used dynamite. And he did not. He knocked a hole in the bottom, and he held it up with bits of telegraph pole, and he put all old tyres round it, and he had a bonfire. And everybody came to watch, and they had sandwiches. And when it started to crack he blew a hooter. And he ran. And it came down just where he said, there was a house on both sides. And he said, did you like that. And he had a steam roller in his garden, and he had made a pit shaft in it as well, and the council was cross."
SUBJECT = "Fred Dibnah, steeplejack of Bolton, felling mill chimneys by pit props and fire, flat cap, traction engine"
ORIGIN = {
    "maker": "a man in a flat cap, he is running",
    "today": "when I blow this, get yourself moving",
    "needs": "a bit more wood, and a cup of tea",
}
BRICK, FLAME, CAP = W.TEAMS[1], W.TEAMS[2], W.TEAMS[0]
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
    # that is the chimney, and it is as high as a cathedral, and the core is the bonfire, it is in the bottom of it
    PC = "it was as high as a cathedral and it was going over"; FY = -790
    def ax(y): t = max(0, (y - 250) / 850); return P(-250 * t * t, 0, 60 * t * t)
    for r in range(22):
        y = -740 + 84 * r; 
        if y > 1040: continue
        t = (y + 740) / 1780; R = 600 - 340 * t; R = R if abs(y) > 420 else max(R, math.sqrt(max(0, 505 ** 2 - y * y))); k = round(math.tau * R / 88); lean = W.unit(P(-0.6 * max(0, (y - 250) / 850), 1, 0.12 * max(0, (y - 250) / 850)))
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R) + ax(y); hole = 400 + 26 * math.sin(r * 2.1)
            if math.sin(a) < -0.1 and y < 430 + 50 * math.cos(n * 2.0) and abs(math.cos(a) * R) < hole: continue
            if np.linalg.norm(q) < 478 or np.linalg.norm(q) > 1100: continue
            crack = 460 < y and abs(math.cos(a) * R - 60 * math.sin(r * 1.3)) < 44 and math.sin(a) < 0
            if crack: continue
            fill(w, q, W.unit(P(math.cos(a), 0.15, math.sin(a))), lean, (math.tau * R / k * 0.93, 12, 79), W.BLUE if (3 * n + r) % 13 == 0 else CAP if r in (18, 20) else FLAME if r == 19 else BRICK, PC, 446, 1130)
    # he has knocked a hole in the bottom, and those are the bits of telegraph pole, and it is all on fire
    PP = "he held it up with telegraph poles and then he lit it"
    for i in range(7): x = -360 + 120 * i; z = -math.sqrt(max(0, 560 ** 2 - x * x)); [fill(w, P(x + math.cos(b) * 25, y, z + math.sin(b) * 25), P(math.cos(b), 0, math.sin(b)), UP, (30, 13, 76), W.BLUE if m % 4 == 2 else CAP, PP, 446, 1130) for m in range(3) for y in [FY + 50 + 82 * m] for b in [math.tau * n / 5 for n in range(5)] if np.linalg.norm(P(x, y, z)) > 520]
    for i in range(40):
        a = math.radians(-172 + 164 * ((i * 0.618) % 1)); R = 470 + 120 * ((i * 0.7549) % 1); h = 80 + 190 * ((i * 0.5698) % 1); q = P(math.cos(a) * R, FY + 30 + h * 0.8, math.sin(a) * R)
        if np.linalg.norm(q) < 520: continue
        fill(w, q, W.unit(P(math.cos(a), 0.1, math.sin(a))), W.unit(P(0.25 * math.sin(i * 3), 1, 0)), (44, 12, 92), W.BLUE if i % 5 == 0 else FLAME, PP, 446, 1130); fill(w, q + UP * 74, W.unit(P(math.cos(a), 0.1, math.sin(a))), W.unit(P(-0.3 * math.sin(i * 3), 1, 0)), (22, 12, 52), FLAME, PP, 446, 1130)
    for (x, z, m_) in ((-520, -520, 3), (520, -500, 2), (330, -700, 2)): [fill(w, P(x + math.cos(b) * 70, FY + 30 + 44 * m, z + math.sin(b) * 70), W.unit(P(math.cos(b), 0, math.sin(b))), UP, (46, 26, 38), W.BLUE if (n + m) % 4 == 0 else CAP, "and those are all old tyres, they make it go black", 446, 1130) for m in range(m_) for n in range(10) for b in [math.tau * n / 10]]
    # that is him, he has got a flat cap and a hooter, and he has blown it, and now he is running
    c = P(-170, FY + 14, -800); f = W.unit(P(-0.75, 0, -0.65)); u = W.unit(UP + f * 0.25); PF = "he blew his hooter and he ran and he was laughing"; man(w, c, u, f, CAP, 1.75, ((0.9, 1.0), (-0.8, 0.5)), 1.0, part=PF); hd(c + u * 343, 48, f, W.BLUE, CAP, PF, False); disc(c + u * 396 + f * 16, W.unit(u + f * 0.2), 72, FLAME, PF, 34, 18); h_ = c + u * 330 + f * 130; [fill(w, h_ + f * (g * 34) + (W.tangent_pair(f)[0] * math.cos(b) + W.tangent_pair(f)[1] * math.sin(b)) * (14 + 13 * g), W.tangent_pair(f)[0] * math.cos(b) + W.tangent_pair(f)[1] * math.sin(b), f, (18 + 9 * g, 12, 32), W.BLUE if g == 2 else FLAME, PF, 446, 1130) for g in range(3) for b in [math.tau * n / 6 for n in range(6)]]
    # there is a house on both sides, he said it would miss them, and it did
    for e in (-1, 1):
        o = P(e * 790, FY, 120); 
        for g in range(4):
            for m in range(4): [fill(w, o + P(-e * 100 * 1, 46 + 82 * m, (g - 1.5) * 90) * P(1, 1, 1), X * -e, UP, (84, 14, 78), W.BLUE if m % 2 and g % 2 else FLAME if m == 0 else CAP, "there was a house on both sides and it missed them", 446, 1130)]; 
        for s_ in (-1, 1): [fill(w, o + P(-e * 50 + e * 86 * g, 46 + 82 * m, s_ * 186), Z * s_, UP, (82, 14, 78), W.BLUE if m == 2 else CAP, "there was a house on both sides and it missed them", 446, 1130) for g in range(2) for m in range(4) if np.linalg.norm(o + P(-e * 50 + e * 86 * g, 46 + 82 * m, s_ * 186)) < 1090]
        [fill(w, o + P(-e * 80 + e * 84 * g, 390 + 46 * g, (h_2 - 2) * 88), W.unit(P(-e * 0.5, 1, 0)), Z, (92, 14, 84), W.BLUE if (g + h_2) % 4 == 0 else FLAME, "there was a house on both sides and it missed them", 446, 1130) for g in range(2) for h_2 in range(5) if np.linalg.norm(o + P(-e * 80 + e * 84 * g, 390 + 46 * g, (h_2 - 2) * 88)) < 1090]; [fill(w, o + P(-e * 20, 520 + 60 * m, 90), X * -e, UP, (60, 40, 56), BRICK, "there was a house on both sides and it missed them", 446, 1130) for m in range(2) if np.linalg.norm(o + P(-e * 20, 520 + 60 * m, 90)) < 1090]
    # and everybody has come to watch, and that is his steam engine
    for i in range(12): a = math.radians(30 + 11 * i); c = P(math.cos(a) * 820, FY + 14 + 40 * (i % 2), math.sin(a) * 820); f = W.unit(P(-math.cos(a), 0, -math.sin(a))); man(w, c, UP, f, (FLAME, CAP, BRICK)[i % 3], 1.35, ((1.0, 1.0), (0.2, 0.3)), 0.1, part="everybody came to watch and they had sandwiches"); hd(c + UP * 264, 40, f, W.BLUE, (CAP, BRICK, FLAME)[i % 3], "everybody came to watch and they had sandwiches", i % 2 == 0)
    o = P(560, FY + 150, -640); fx = W.unit(P(-0.9, 0, -0.45)); sx = P(-fx[2], 0, fx[0]); PE = "that is his steam engine and he has polished it"; tube(w, [o - fx * 60 + UP * 40, o + fx * 230 + UP * 40], [70, 70], CAP, PE, 11, 58, lambda t, k: W.BLUE if k % 4 == 0 else CAP, th=13); tube(w, [o + fx * 200 + UP * 120, o + fx * 200 + UP * 290], [26, 34], FLAME, PE, 7, 50, th=13)
    for e in (-1, 1): [fill(w, o + fx * dx_ + sx * e * 104 + UP * (R - 130) + (fx * math.cos(b) + UP * math.sin(b)) * R, W.unit(fx * math.cos(b) + UP * math.sin(b)), -fx * math.sin(b) + UP * math.cos(b), (44, 20, math.tau * R / k * 0.88), W.BLUE if n % 5 == 0 else FLAME, PE, 446, 1130) for (dx_, R, k) in ((-70, 126, 15), (200, 78, 10)) for n in range(k) for b in [math.tau * n / k]]
    for i in range(25):
        for j_ in range(25):
            q = P((i - 12) * 86, FY - 10 + 7 * math.sin(i * 1.7 + j_ * 2.3), (j_ - 12) * 86)
            if np.linalg.norm(q) < 1105: fill(w, q, W.unit(P(0.08 * math.sin(i * 2 + j_), 1, 0.08 * math.cos(j_ * 3))), Z, (80, 12, 80), W.BLUE if (3 * i + 5 * j_) % 19 == 0 else FLAME if (i * j_ + i) % 7 == 0 else CAP, "it was a yard and it was all puddles", 446, 1130)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "he blew his hooter and he ran and he was laughing", "that is his steam engine and he has polished it", "it was as high as a cathedral and it was going over", "there was a house on both sides and it missed them")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "chimney": eye([0, 100, -1950], [-40, 60, 0], 80),
    "fred": eye([-350, -400, -1850], [-160, -600, -760], 42),
    "engine": eye([950, -200, -1750], [440, -560, -560], 46),
}
PARTS = {"nucleus": "Campfires", "membrane": "Buoys", "cytoplasm": ("Ash", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "Hops", "element": "Time", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Carrot", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.4},
    {"species": "Strawberry", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.4},
    {"species": "Coneflower", "element": "Charge", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.46},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Firefish", "Charge", 4), ("Tursiops", "Time", 2), ("Octopus", "Mass", 4), ("Gallus", "Space", 4), ("SlipperLobster", "Mass", 4))]
HIVES = []
