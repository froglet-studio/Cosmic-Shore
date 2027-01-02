"""It is a very big hoop and there are two men inside, and it is rolling.
"""
import math

import numpy as np

import land
import room
import things as T
import world as W

KEY = "ithadrocketsonitanditwasgoingtogoupthebeach"
SEED = 3758
NAME = "It Was Only Meant to Go in a Straight Line"
DESCRIPTION = "They wanted something that would run up a beach and knock a hole in a wall. And there were some men, and they had an office, and nobody was to know about it. And they made two wheels, and they were as high as a house, and there was a drum in the middle, and that was where it was going to be. And they put rockets all round the edges. And they took it to the seaside, in the middle of the night, so that it would be a secret. And in the morning there were all the people on the beach, with buckets. And they lit it. And it went down the ramp, and it was lovely. And then some of the rockets came off. And it went round in a big circle and it fell over in the sea. So they put on some more rockets. And they had a string on it, so that they could steer. And the generals came, and there was a man with a camera. And it came out of the water and it went up the sand, and it was going a hundred miles an hour, and all the rockets were going past people's ears. And it leaned a bit. And then it looked at the generals. And they ran. And there was a dog called Ammonia, and it ran after it, and it was the only one that did. And it went past, and it fell over on its side, and it all went off. And somebody said, well, I do not think that we will."
SUBJECT = "The Great Panjandrum, a rocket-propelled wheel tested on the beach at Westward Ho! in Devon in 1943 and 1944."
ORIGIN = {
    "maker": "some men with an office nobody was to know about",
    "today": "it has come out of the water and it is looking at the generals",
    "needs": "a longer piece of string",
}
WHEEL, ROCKETS, BEACH = W.TEAMS[1], W.TEAMS[0], W.TEAMS[2]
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
    # they made two wheels as high as a house, and there was a drum in the middle, and that is the core
    ax = W.unit(P(0.86, 0.10, -0.50)); u0 = W.unit(np.cross(ax, UP)); v0 = np.cross(u0, ax); v0 = v0 if v0[1] > 0 else -v0
    for e in (-1, 1):
        c = ax * 300 * e; R = 640
        for r in range(2): [fill(w, c + ax * (38 * (r * 2 - 1)) + (u0 * math.cos(v) + v0 * math.sin(v)) * R, u0 * math.cos(v) + v0 * math.sin(v), -u0 * math.sin(v) + v0 * math.cos(v), (70, 17, math.tau * R / 40 * 0.93), W.BLUE if (n + r) % 5 == 0 else WHEEL, "two wheels as high as a house", 446, 1130) for n, v in enumerate(np.linspace(0, math.tau, 40, endpoint=False))]
        for n in range(10):
            v = math.tau * (n + 0.5 * (e > 0)) / 10; o = u0 * math.cos(v) + v0 * math.sin(v); rod(c + o * 330, c + o * 624, 30, WHEEL, "two wheels as high as a house", 56, 3)
        for n in range(15):
            v = math.tau * n / 15; o = u0 * math.cos(v) + v0 * math.sin(v); t = (-u0 * math.sin(v) + v0 * math.cos(v)); q = c + o * 694 + ax * 20 * e; tube(w, [q + t * 74, q + t * 40, q - t * 50], [9, 25, 25], ROCKETS, "they put rockets all round the edges", 7, 36, lambda t_, k: W.BLUE if k == 1 else ROCKETS)
            if n % 5 != 2:
                for m in range(4): z = q - t * (92 + 46 * m) + o * (6 * m * m); (fill(w, z, o, t, (32 - 5 * m, 13, 42), W.BLUE if m == 0 else BEACH if m % 2 else ROCKETS, "it was lovely and then some of them came off", 446, 1130) if np.linalg.norm(z) < 1100 else None)
    # and some of the rockets came off, and they were going past people's ears
    for n in range(9):
        a = math.radians(-160 + 34 * n * 1.02); q = P(math.cos(a) * 900, 330 - 150 * (n % 4) + 40, math.sin(a) * 800); t = W.unit(P(-math.sin(a * 1.7), 0.5 * math.cos(2.3 * n), math.cos(a * 1.7)));
        if np.linalg.norm(q) > 1040 or (abs(q[0]) < 260 and q[2] < 0): continue
        tube(w, [q + t * 84, q + t * 46, q - t * 56], [10, 29, 29], ROCKETS, "it was lovely and then some of them came off", 8, 38, lambda t_, k: W.BLUE if k == 1 else ROCKETS); u = W.tangent_pair(t)[0]; [fill(w, q - t * (96 + 48 * m) + u * 34 * math.sin(m * 1.1 + n), u, t, (34 - 4 * m, 12, 43), W.BLUE if m % 3 == 0 else ROCKETS, "it was lovely and then some of them came off", 446, 1130) for m in range(6) if np.linalg.norm(q - t * (96 + 48 * m)) < 1090]
    # it went up the sand, and there were buckets
    for r in range(9):
        R = 300 + 92 * r; k = round(math.tau * R / 112)
        for n in range(k):
            a = math.tau * (n + 0.5 * (r % 2)) / k; q = P(math.cos(a) * R, -745 + 12 * math.sin(5 * a + r), math.sin(a) * R); sea = q[2] > 330 + 60 * math.sin(q[0] / 150)
            if np.linalg.norm(q) < 1112: fill(w, q + UP * (26 * math.sin(q[2] / 60) if sea else 0), W.unit(UP + (P(0, 0, 0.35 * math.cos(q[2] / 60)) if sea else 0 * UP)), P(-math.sin(a), 0, math.cos(a)), (86, 11, 105), (W.BLUE if n % 3 else WHEEL) if sea else W.BLUE if (n * 5 + r) % 11 == 0 else BEACH, "it was going to be at the seaside so it would be a secret", 446, 1130)
    for x, z in ((-560, -520), (640, -430), (-330, -760)): c = P(x, -730, z); tube(w, [c, c + UP * 66], [34, 50], ROCKETS, "there were all the people with buckets", 9, 32, lambda t, k: W.BLUE if t > 0.6 else ROCKETS); [fill(w, c + UP * (74 + 44 * math.sin(v)) + X * 50 * math.cos(v), Z, W.unit(X * -math.sin(v) + UP * math.cos(v)), (9, 9, 26), WHEEL, "there were all the people with buckets", 446, 1130) for v in np.linspace(0.15, math.pi - 0.15, 6)]
    # and it looked at the generals, and they ran
    for n, (x, z, h_, C_) in enumerate(((-190, -700, 3.7, WHEEL), (30, -790, 4.7, ROCKETS), (300, -700, 5.6, WHEEL), (-440, -640, 3.4, ROCKETS))):
        b = P(x, -720, z); g = P(math.cos(h_), 0, math.sin(h_)); s_ = np.cross(UP, g); ld = W.unit(UP + g * 0.2); man(w, b, ld, W.unit(g - ld * (g @ ld)), C_, 1.15, ((1.0, 2.5), (1.0, 2.4)), 1.2, part="it looked at the generals and they ran"); h = b + ld * 225; hd(h, 40, W.unit(g - s_ * 0.5 * (1 if n % 2 else -1)), W.BLUE, C_, "it looked at the generals and they ran"); tube(w, [h + UP * 24, h + UP * 46, h + UP * 60], [42, 58, 46], C_, "it looked at the generals and they ran", 9, 30, lambda t, k: W.BLUE if t < 0.3 else C_); [ball(b + ld * (120 + 22 * m) + g * 42 + s_ * 24, 9, W.BLUE, "it looked at the generals and they ran", 10, 7) for m in range(3)]
    # and there was a dog called Ammonia, and it was the only one that ran after it
    c = P(-640, -560, -330); f = W.unit(P(0.85, 0.12, 0.2)); u = np.cross(UP, f); tube(w, [c - f * 90, c, c + f * 84], [38, 42, 46], ROCKETS, "a dog called Ammonia and it ran after it", 9, 34, lambda t, k: W.BLUE if k == 2 else ROCKETS); hh = c + f * 142 + UP * 62; ball(hh, P(44, 40, 44), ROCKETS, "a dog called Ammonia and it ran after it", 22, 10); ball(hh + f * 50 - UP * 10, P(28, 20, 22), W.BLUE, "a dog called Ammonia and it ran after it", 15, 9); [fill(w, hh - f * 24 + u * 40 * e + UP * 22, u, W.unit(-f + UP * 0.4), (26, 10, 52), WHEEL, "a dog called Ammonia and it ran after it", 446, 1130) for e in (-1, 1)]; [tube(w, [c + f * 70 * z + u * 26 * e - UP * 26, c + f * (70 * z + 60 * z) + u * 28 * e - UP * 96], [15, 12], ROCKETS, "a dog called Ammonia and it ran after it", 6, 30) for e in (-1, 1) for z in (-1, 1)]; tube(w, [c - f * 100 + UP * 14, c - f * 150 + UP * 70], [11, 7], ROCKETS, "a dog called Ammonia and it ran after it", 5, 30)
    for i, d in enumerate(W.fibonacci(28)):
        w.sow(d * (440 if i % 2 else 1110), d if i % 2 else -d, (W.BED, W.LEDGE, W.CLIMB, W.WATER)[i % 4])
    land.first(w, "it looked at the generals and they ran", "two wheels as high as a house", "a dog called Ammonia and it ran after it", "they put rockets all round the edges")
    room.open_starts(w)


def eye(p, q, fov=92, up=UP):
    return {"pos": np.asarray(p, float).round(1).tolist(), "target": np.asarray(q, float).round(1).tolist(), "fov": fov, "up": np.asarray(up, float).round(4).tolist()}


SHOTS = {
    "whole": eye([-20, 60, -1168], [0, -20, 0], 124),
    "wheel": eye([-500, 60, -1900], [0, -40, 0], 60),
    "generals": eye([0, -300, -1750], [0, -540, -660], 50),
    "dog": eye([-500, -350, -1500], [-600, -540, -320], 46),
}
PARTS = {"nucleus": "Paddlesteamer", "membrane": "Kites", "cytoplasm": ("Star", "even"), "sky": "Pinpricks"}
FLORA = [
    {"species": "TableCoral", "element": "Space", "count": 3, "cap": 5, "sites": W.BED, "scale": 0.4},
    {"species": "Cooksonia", "element": "Mass", "count": 4, "cap": 6, "sites": W.LEDGE, "scale": 0.48},
    {"species": "SeaSquirt", "element": "Space", "count": 4, "cap": 6, "sites": W.CLIMB, "scale": 0.49},
    {"species": "Elkhorn", "element": "Mass", "count": 4, "cap": 6, "sites": W.BED, "scale": 0.4},
]
FAUNA = [{"species": s, "element": e, "count": c} for s, e, c in (
    ("Torpedo", "Space", 4), ("Cucumaria", "Charge", 4), ("Puffin", "Charge", 4), ("FeatherStar", "Mass", 4), ("Osprey", "Charge", 3))]
HIVES = []
