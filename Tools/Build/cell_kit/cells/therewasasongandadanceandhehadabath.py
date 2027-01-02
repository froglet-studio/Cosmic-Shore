"""Everybody, it is one, two, three, and stamp.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "therewasasongandadanceandhehadabath"
SEED = 3964
NAME = "They All Went to See Him and He Was Asleep Under the Water"
DESCRIPTION = "It is a hippo and he is in his bath. And nobody had ever seen one, not since the Romans. And he came all the way down the Nile on a boat, and he had an army with him, to look after him, and he had a lot of milk, he had his own cows. And his friend slept in with him, because if he did not he cried. And he had got a tank on the boat that was full of water. And they put on a special train. And ten thousand people came every day. And he was mostly asleep. And everybody was mad about it, and there was a song, it was the hippopotamus polka, and you could get him in silver. And then they got him a wife, and he did not like her. And then one day he got out, and he went for a walk, and they got him back with the keeper that he did not like. He chased him."
SUBJECT = "Obaysch the hippopotamus, London Zoo Regent's Park 1850, Hippopotamus Polka, Hamet Safi Cannana, Nile steamer Ripon"
ORIGIN = {
    "maker": "a hippo, he has just woken up, no, he has gone again",
    "today": "one, two, three, stamp, and mind his tail",
    "needs": "some milk, he has two cows",
}
HIPPO, TANK, DANCER = W.TEAMS[2], W.TEAMS[1], W.TEAMS[0]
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
    # it is a hippo, and he is in his bath, and the core is his tummy and it is full of milk
    PH = "he was mostly asleep and he was mostly under the water"; WY = -270
    for i in range(16):
        t = i / 15; x = -560 + 1120 * t; R = 500 * (max(0.02, 1 - (abs(x + 0) / 640) ** 2.6)) ** 0.5
        k = max(8, round(math.tau * R / 82))
        for n in range(k):
            b = math.tau * (n + 0.5 * (i % 2)) / k; q = P(x, math.sin(b) * R * 0.98 - 10, math.cos(b) * R * 1.02)
            if np.linalg.norm(q) < 470: q = q * 478 / np.linalg.norm(q)
            if (q[2] < -60 and math.hypot(q[0], q[1]) < 372) or q[1] < WY - 120: continue
            fill(w, q, W.unit(P(x / 640, math.sin(b), math.cos(b))), W.unit(P(1, 0, 0) - W.unit(P(x / 640, math.sin(b), math.cos(b))) * x / 700), (math.tau * R / k * 0.92, 11, 68), W.BLUE if (2 * n + 3 * i) % 15 == 0 else HIPPO, PH, 446, 1130)
    H = P(-690, -40, -300); hf = W.unit(P(-0.5, -0.1, -0.85)); hs = W.unit(np.cross(UP, hf)); tube(w, [P(-470, 0, -120), P(-600, -20, -210)], [300, 230], HIPPO, PH, 24, 60, lambda t, k: W.BLUE if k % 9 == 8 else HIPPO)
    ball(H, P(196, 176, 190), HIPPO, PH, 58, 13); M = H + hf * 236 - UP * 60
    if np.linalg.norm(M) > 940: M = M * 940 / np.linalg.norm(M)
    ball(M, P(172, 112, 132), HIPPO, PH, 48, 13, lambda q: W.BLUE if q[1] < -0.55 else HIPPO); [ball(M + hs * e * 66 + UP * 92 + hf * 40, P(27, 22, 27), DANCER, PH, 20, 13) for e in (-1, 1)]; [ball(H + hs * e * 104 + UP * 150 + hf * 60, P(44, 44, 40), HIPPO, PH, 26, 13) for e in (-1, 1)]; [fill(w, H + hs * e * (104 + 24 * g) + UP * (158 - 10 * abs(g)) + hf * 104, W.unit(hf + UP * 0.3), hs, (15, 14, 23), DANCER, "he has only got one eye open", 446, 1130) for e in (-1, 1) for g in (-1, 0, 1)]; [fill(w, H + hs * e * 140 + UP * (206 + 0 * g) - hf * 70, hf, W.unit(UP + hs * e * 0.6), (56, 21, 62), W.BLUE if g else HIPPO, PH, 446, 1130) for e in (-1, 1) for g in range(1)]
    # that is the water, and it is going round, and there is a lot of it on the floor
    for r in range(8):
        R = 610 + 0 * r - 0; R = 580 + 62 * r
        for n in range(round(math.tau * R / 90)):
            a = math.tau * n / round(math.tau * R / 90); q = P(math.cos(a) * R, WY - 40 + 20 * math.sin(r * 1.4 + a * 5), math.sin(a) * R)
            if r > 5 or np.linalg.norm(q - H) < 210 or np.linalg.norm(q - M) < 180 or abs(q[0]) < 560 and (q[2] / (510 * (1 - (abs(q[0]) / 640) ** 2.6) ** 0.5)) ** 2 < 1.05: continue
            fill(w, q, W.unit(P(-0.2 * math.cos(r * 1.4 + a * 5) * math.cos(a), 1, -0.2 * math.cos(r * 1.4 + a * 5) * math.sin(a))), P(-math.sin(a), 0, math.cos(a)), (57, 11, 82), W.BLUE if (n + r) % 3 == 0 else TANK, "it was full of water and he went to the bottom", 446, 1130)
    # it is a big round tank, and there are bars on it
    for m in range(6):
        R = 950; k = 62; y = WY - 420 + 78 * m
        for n in range(k):
            a = math.tau * (n + 0.5 * (m % 2)) / k; q = P(math.cos(a) * R, y, math.sin(a) * R)
            if np.linalg.norm(q) > 1105 or (math.sin(a) < -0.45 and m > 3 and False): q = q * 1095 / np.linalg.norm(q)
            fill(w, q, P(math.cos(a), 0, math.sin(a)), UP, (math.tau * R / k * 0.93, 17, 73), W.BLUE if m == 5 or (2 * n + 3 * m) % 11 == 0 else DANCER if m == 0 else TANK, "they made him a bath as big as a house", 446, 1130)
    # they are doing the polka, all of the way round, it is hop, step, close
    for i in range(20):
        a = math.tau * i / 20 + 0.08; R = 872; d = P(math.cos(a), 0, math.sin(a)); T = P(-math.sin(a), 0, math.cos(a)); hop = 30 * (i % 2); c = d * R + UP * (WY + 40 + hop)
        if np.linalg.norm(c - H) < 260 or np.linalg.norm(c - M) < 250: continue
        for (g, C) in ((-1, DANCER), (1, TANK)):
            p_ = c + T * g * 56; u = W.unit(UP + T * 0.2 * (-1) ** i); f2 = T * -g; man(w, p_, u, f2, C, 0.98, ((1.0, 1.9), (1.0, 2.6)), 0.5, part="and there was a dance and everybody did it"); hd(p_ + u * 192, 33, f2, W.BLUE, HIPPO, "and there was a dance and everybody did it", g < 0)
            if g < 0: [fill(w, p_ + u * (18 + 38 * m) + (d * math.cos(b) + T * math.sin(b)) * (74 - 20 * m), W.unit(d * math.cos(b) + T * math.sin(b) + u * 0.5), u, (math.tau * (74 - 20 * m) / 8 * 0.9, 12, 37), W.BLUE if n % 4 == 0 else C, "and there was a dance and everybody did it", 446, 1130) for m in range(2) for n in range(8) for b in [math.tau * n / 8]]
    # that is his friend, he sleeps with him, he has got a bottle
    c = P(150, WY + 20, -650); f = W.unit(P(-0.8, 0.1, -0.2)); sit(w, c, f, DANCER, 1.8, ((1.0, 1.9), (0.8, 1.2)), "he cried if his friend did not sleep there as well"); hd(c + UP * 220, 48, f, W.BLUE, TANK, "he cried if his friend did not sleep there as well", False); [fill(w, c + UP * (254 + 28 * m) + P(math.cos(b), 0, math.sin(b)) * (50 - 16 * m), W.unit(P(math.cos(b), 0.6 + m, math.sin(b))), P(-math.sin(b), 0, math.cos(b)), (30, 17, 37), W.BLUE if (n + m) % 3 == 0 else DANCER, "he cried if his friend did not sleep there as well", 446, 1130) for m in range(2) for n in range(7) for b in [math.tau * n / 7]]; q = c + f * 190 + UP * 120; rod(q, q + f * 100 + UP * 10, 40, W.BLUE, "he cried if his friend did not sleep there as well", 32); [fill(w, c + P((i - 1) * 74, -44, (j_ - 1) * 74), UP, X, (70, 34, 70), W.BLUE if (i + j_) % 3 == 0 else TANK, "he cried if his friend did not sleep there as well", 446, 1130) for i in range(3) for j_ in range(3)]
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "and there was a dance and everybody did it", "he cried if his friend did not sleep there as well", "he has only got one eye open")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "bath": eye([-350, 700, -1900], [0, -80, 0], 70),
    "face": eye([-900, 100, -1700], [-620, -100, -350], 46),
    "dance": eye([1300, 900, -1200], [100, -200, 0], 60),
}
PARTS = {"nucleus": "Cauldron", "membrane": "Fiddles", "cytoplasm": ("Note", "streams"), "sky": "Pinpricks"}
FLORA = [
    {"species": "GiantPad", "element": "Space", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
    {"species": "Liverwort", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.46},
    {"species": "SeaGrapes", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.46},
    {"species": "PipeCoral", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.8},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Phoenicopterus", "Space", 4), ("Sturgeon", "Mass", 4), ("SpiderCrab", "Time", 4), ("Osprey", "Charge", 3), ("Catfish", "Time", 4))]
HIVES = []
